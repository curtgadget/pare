#!/usr/bin/env python3
"""Count local JSONL usage after affirmative approval in the trusted host.

The host obtains the user's approval for this run and the exact file and range
list, including children, then pipes one JSON request to stdin. The approval
bit is the host's attestation. The reader cannot authenticate stdin's sender.
Keep the request out of argv, shell history, chat, and files.

Request fields: run (opaque string), approved (boolean), sources (list).
Each source has run (same opaque string), host ("codex" or "claude"), path
(absolute local path), and ranges. Each range has stage (integer slot 1–999)
and either turns (list of exact Codex turn IDs) or first and last (inclusive,
one-based physical Claude JSONL line numbers). Codex must scan the named file
to locate turn IDs. Only matching usage records contribute counts. Ranges within a file must be
disjoint. Supply sources in observation order when records repeat. The caller
maps stage slots to labels. The output contains only slots, counts, coverage,
and fixed reason codes.

For aggregate summaries, use the Python functions summarize(), render(),
save() and status() from the trusted host. Keep keys in private memory.
"""
import hashlib
import json
import os
import re
import secrets
import stat
import sys
from collections import defaultdict
from contextlib import contextmanager
from pathlib import Path
from typing import NamedTuple


class ScopeError(ValueError):
    pass


def require(condition):
    if not condition:
        raise ScopeError


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result)
        result[key] = value
    return result


def decode(data):
    result = json.loads(data, object_pairs_hook=unique_fields)
    require(isinstance(result, dict))
    return result


def identifier(value):
    return isinstance(value, str) and bool(value.strip())


def nonnegative(value):
    return type(value) is int and value >= 0


def validate_ranges(host, ranges):
    require(isinstance(ranges, list) and ranges)
    turns = set()
    for span in ranges:
        require(isinstance(span, dict))
        stage = span.get("stage")
        require(type(stage) is int and 1 <= stage <= 999)
        if host == "codex":
            require(set(span) == {"stage", "turns"} and isinstance(span["turns"], list) and span["turns"])
            for turn in span["turns"]:
                require(identifier(turn) and turn not in turns)
                turns.add(turn)
        else:
            require(set(span) == {"stage", "first", "last"})
            first, last = span["first"], span["last"]
            require(nonnegative(first) and nonnegative(last) and 1 <= first <= last)
    if host == "claude":
        ordered = sorted(ranges, key=lambda span: span["first"])
        require(all(prior["last"] < current["first"] for prior, current in zip(ordered, ordered[1:])))


def approved_sources(request):
    # Validate the whole request before opening even the first source.
    require(set(request) == {"approved", "run", "sources"} and identifier(request["run"]))
    sources = request["sources"]
    require(isinstance(sources, list) and sources)
    paths = set()
    for source in sources:
        require(isinstance(source, dict) and set(source) == {"run", "host", "path", "ranges"})
        require(source["run"] == request["run"] and source["host"] in ("codex", "claude"))
        path = source["path"]
        require(isinstance(path, str) and path.startswith("/") and "\0" not in path)
        require(all(part not in ("", ".", "..") for part in path.split("/")[1:]))
        require(path not in paths)
        paths.add(path)
        validate_ranges(source["host"], source["ranges"])
    return sources


def open_regular(path):
    """Walk exact components without following links, including ancestors."""
    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY") or os.open not in os.supports_dir_fd:
        raise OSError
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    parts = path.split("/")[1:]
    parent = os.open("/", directory_flags)
    try:
        for part in parts[:-1]:
            child = os.open(part, directory_flags, dir_fd=parent)
            os.close(parent)
            parent = child
        info = os.stat(parts[-1], dir_fd=parent, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode):
            raise OSError
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        try:
            opened = os.fstat(fd)
            if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(info, opened):
                raise OSError
            return os.fdopen(fd, "rb")
        except BaseException:
            os.close(fd)
            raise
    finally:
        os.close(parent)


class Counts(NamedTuple):
    input: int
    cache_creation: int
    output: int
    cache_reads: int


def codex_counts(usage):
    input_tokens = usage.get("input_tokens")
    cached = usage.get("cached_input_tokens")
    output = usage.get("output_tokens")
    reasoning = usage.get("reasoning_output_tokens", 0)
    require(all(map(nonnegative, (input_tokens, cached, output, reasoning))))
    require(cached <= input_tokens and reasoning <= output)
    return Counts(input_tokens - cached, 0, output, cached)


def claude_counts(usage):
    # Claude may omit nullable cache counters when caching is unused.
    cached = usage.get("cache_read_input_tokens")
    creation = usage.get("cache_creation_input_tokens")
    counts = Counts(usage.get("input_tokens"), 0 if creation is None else creation,
                    usage.get("output_tokens"), 0 if cached is None else cached)
    require(all(map(nonnegative, counts)))
    return counts


class Tally:
    def __init__(self, sources):
        self.issues = {span["stage"]: set() for source in sources for span in source["ranges"]}
        self.stages = defaultdict(set)
        self.responses = {}
        self.unfinished = set()

    def record(self, host, stage, response_id, usage, *, finished=None):
        if not identifier(response_id):
            self.issues[stage].add("incomplete_record")
            return
        key = (host, response_id)
        stages = self.stages[key]
        stages.add(stage)
        if not isinstance(usage, dict):
            self.issues[stage].add("incomplete_record")
            return
        try:
            counts = codex_counts(usage) if host == "codex" else claude_counts(usage)
        except ScopeError:
            self.issues[stage].add("invalid_counters")
            return
        previous = self.responses.get(key)
        if previous is not None and counts != previous:
            # Codex records are final. Claude streaming counters can grow.
            if host == "codex" or any(new < old for new, old in zip(counts, previous)):
                self.issues[stage].add("conflicting_counters")
        self.responses[key] = counts
        # A missing stop_reason in older records says nothing about a stream
        # already known to be open. Only a valid terminal update closes it.
        if finished is False:
            self.unfinished.add(key)
        elif finished is True:
            self.unfinished.discard(key)

    def report(self):
        stage_counts = defaultdict(list)
        for key, stages in self.stages.items():
            if len(stages) > 1:
                for stage in stages:
                    self.issues[stage].add("ambiguous_stage")
            elif key in self.responses:
                stage = next(iter(stages))
                if key in self.unfinished:
                    self.issues[stage].add("unfinished_message")
                stage_counts[stage].append(self.responses[key])
        results = []
        for stage, issues in sorted(self.issues.items()):
            counts = stage_counts[stage]
            if not counts and not issues:
                issues.add("no_supported_usage")
            results.append({
                "stage": stage,
                "coverage": ("partial" if issues else "complete") if counts else "unknown",
                "input_plus_output": sum(row.input + row.cache_creation + row.output for row in counts)
                if counts else None,
                "cache_reads": sum(row.cache_reads for row in counts) if counts else None,
                "reasons": sorted(issues),
            })
        coverages = {row["coverage"] for row in results}
        coverage = coverages.pop() if len(coverages) == 1 else "partial"
        return {"coverage": coverage, "stages": results, "reasons": []}


_DUPLICATE = object()


def codex_fields(pairs):
    # Defer duplicate-key errors until we know which fields are in scope.
    # Never silently select the last value of an ambiguous ID or counter.
    fields = {}
    for key, value in pairs:
        fields[key] = _DUPLICATE if key in fields else value
    return fields


def codex_record(event):
    require(isinstance(event, dict))
    kind = event.get("type")
    require(kind is not _DUPLICATE)
    if kind not in ("token_usage_record", "event_msg"):
        return None
    payload = event.get("payload")
    require(payload is not _DUPLICATE)
    if not isinstance(payload, dict):
        payload = {}
    if kind == "event_msg":
        require(payload.get("type") is not _DUPLICATE)
        if payload.get("type") != "token_usage_record":
            return None
    return payload


def read_codex(stream, ranges, tally):
    turns = {turn: span["stage"] for span in ranges for turn in span["turns"]}
    stages = set(turns.values())
    seen = set()
    for line in stream:
        try:
            payload = codex_record(json.loads(line, object_pairs_hook=codex_fields))
        except (ValueError, RecursionError):
            # No reliable envelope or turn to attribute the gap to.
            for stage in stages:
                tally.issues[stage].add("unreadable_event")
            continue
        if payload is None:
            continue
        turn = payload.get("turn_id")
        if not identifier(turn):
            for stage in stages:
                tally.issues[stage].add("missing_turn")
        elif turn in turns:
            seen.add(turn)
            tally.record("codex", turns[turn], payload.get("response_id"), payload.get("usage"))
    for turn in turns.keys() - seen:
        tally.issues[turns[turn]].add("missing_range")


def read_claude(stream, ranges, tally):
    # Skip bytes outside approved physical line ranges without decoding them.
    lines = enumerate(stream, start=1)
    for span in sorted(ranges, key=lambda span: span["first"]):
        stage = span["stage"]
        saw_assistant = False
        for number, line in lines:
            if number < span["first"]:
                continue
            try:
                event = decode(line)
            except (ValueError, RecursionError):
                tally.issues[stage].add("unreadable_event")
            else:
                if event.get("type") == "assistant":
                    saw_assistant = True
                    message = event.get("message")
                    if not isinstance(message, dict):
                        message = {}
                    finished = identifier(message["stop_reason"]) if "stop_reason" in message else None
                    tally.record("claude", stage, message.get("id"), message.get("usage"), finished=finished)
            if number == span["last"]:
                break
        else:
            tally.issues[stage].add("missing_range")
        if not saw_assistant:
            tally.issues[stage].add("no_supported_usage")


def unknown(reason):
    return {"coverage": "unknown", "stages": [], "reasons": [reason]}


def count(request):
    if not isinstance(request, dict):
        return unknown("invalid_request")
    if request.get("approved") is not True:
        return unknown("approval_required")
    try:
        sources = approved_sources(request)
    except ScopeError:
        return unknown("invalid_scope")
    tally = Tally(sources)
    for source in sources:
        read = read_codex if source["host"] == "codex" else read_claude
        try:
            with open_regular(source["path"]) as stream:
                read(stream, source["ranges"], tally)
        except (OSError, ValueError):
            for span in source["ranges"]:
                tally.issues[span["stage"]].add("source_unavailable")
    return tally.report()


# The trusted coordinator keeps the observations in memory. Only a validated
# aggregate may leave it. Neither status nor summarizing opens usage sources.
KINDS = ("start", "look", "decide", "plan", "check", "preview", "build",
         "trial", "code review", "fixes", "required checks")
EFFORTS = ("unknown", "none", "minimal", "low", "medium", "high", "xhigh", "max")
# No arbitrary host strings in storage. Show other known models in chat.
MODELS = ("unknown", "gpt-6.3-astra", "gpt-6.2-sol", "gpt-6", "fable", "opus", "sonnet", "haiku")
GAPS = ("missing", "overlap", "declined", "incomplete", "unavailable")


def duration(intervals):
    """Union of observed [start, end) intervals on one clock, in seconds."""
    total = 0
    through = 0
    for start, end in sorted(intervals):
        require(nonnegative(start) and nonnegative(end) and start <= end)
        total += max(0, end - max(through, start))
        through = max(through, end)
    return total


def token_rows(slots, host, reader):
    """Select at most one count per partition, never add two snapshots.

    A host row must attest that it covers only this slot and is disjoint
    from all other retained slots (including reader data). Ambiguous rows
    contribute no tokens. Reader rows come from one whole-set count().
    """
    candidates = defaultdict(list)
    for row in host:
        require(nonnegative(row["stage"]) and row["stage"] in slots)
        candidates[row["stage"]].append(row)
    local = {row["stage"]: row for row in reader["stages"]}
    require(len(local) == len(reader["stages"]) and local.keys() <= slots)
    for slot in slots:
        rows = candidates[slot]
        scoped = (len(rows) == 1 and rows[0].get("disjoint") is True
                  and rows[0]["coverage"] in ("complete", "partial"))
        row = rows[0] if scoped else local.get(slot)
        if row and row["coverage"] == "partial" and local.get(slot, {}).get("coverage") == "complete":
            row = local[slot]
        if row and row["coverage"] in ("complete", "partial"):
            require(nonnegative(row["input_plus_output"]) and nonnegative(row["cache_reads"]))
            yield slot, (row["input_plus_output"], row["cache_reads"],
                         None if row["coverage"] == "complete" else "incomplete")
        elif len(rows) > 1 or (rows and rows[0].get("disjoint") is not True):
            yield slot, (None, None, "overlap")
        elif "approval_required" in reader["reasons"]:
            yield slot, (None, None, "declined")
        else:
            yield slot, (None, None, "unavailable" if rows or row or reader["reasons"] else "missing")


def summarize(sessions, stages, *, checks=(), user=(), decisions=(), outcomes=None,
              host=(), reader=None, continuous=True):
    """Build a fresh report from the full observation set, never a delta.

    sessions, checks and user are lists of UTC second pairs. A missing end
    means interrupted, with no duration credited past the last checkpoint.
    stages are distinct slot rows with stage, kind, phase (0 before build),
    start, end, requested, checked and optional model and effort. decisions
    are submission keys and outcomes maps each verified defect to its latest
    disposition. Keys are ephemeral and never included in the result.
    """
    require(sessions and stages and type(continuous) is bool)
    slots = {s["stage"] for s in stages}
    require(len(slots) == len(stages))
    counts = dict(token_rows(slots, host, reader or {"stages": [], "reasons": []}))
    outcomes = {} if outcomes is None else outcomes
    require(all(value in ("fixed", "deferred", "open") for value in outcomes.values()))
    dispositions = list(outcomes.values())
    report = dict(continuous=continuous, decisions=len(set(decisions)), verified=len(outcomes),
                  fixed=dispositions.count("fixed"), deferred=dispositions.count("deferred"), stages=[])
    for label, spans in (("elapsed", sessions), ("checks", checks), ("user", user)):
        completed = [(a, b) for a, b in spans if b is not None]
        if len(completed) != len(spans):
            report["continuous"] = False
        report[label] = duration(completed) if completed or not spans else None
    for s in stages:
        seconds = None if s["end"] is None else duration([(s["start"], s["end"])])
        tokens, cached, gap = counts[s["stage"]]
        model, effort = s.get("model"), s.get("effort")
        report["stages"].append(dict(
            stage=s["stage"], phase=s["phase"], kind=s["kind"], seconds=seconds,
            requested=s["requested"], checked=s["checked"],
            model=model if model in MODELS else "unknown", effort=effort if effort in EFFORTS else "unknown",
            input_plus_output=tokens, cache_reads=cached, gap=gap))
    return validate_summary(report)


def validate_summary(report):
    """Closed schema for both writes and reads. Reject extra fields at any level."""
    counters = {"decisions", "verified", "fixed", "deferred"}
    times = {"elapsed", "checks", "user"}
    require(set(report) == counters | times | {"continuous", "stages"})
    require(type(report["continuous"]) is bool and all(nonnegative(report[k]) for k in counters))
    require(report["fixed"] + report["deferred"] <= report["verified"])
    require(all(report[k] is None or nonnegative(report[k]) for k in times))
    require(isinstance(report["stages"], list) and report["stages"])
    seen = set()
    for row in report["stages"]:
        require(set(row) == {"stage", "phase", "kind", "model", "effort", "seconds",
                             "requested", "checked", "input_plus_output", "cache_reads", "gap"})
        require(row["kind"] in KINDS and row["model"] in MODELS and row["effort"] in EFFORTS)
        require(all(nonnegative(row[k]) for k in ("stage", "phase", "requested", "checked")))
        require(1 <= row["stage"] <= 999 and row["stage"] not in seen)
        seen.add(row["stage"])
        require(row["seconds"] is None or nonnegative(row["seconds"]))
        require(row["gap"] is None or row["gap"] in GAPS)
        for key in ("input_plus_output", "cache_reads"):
            require(nonnegative(row[key]) if row["gap"] in (None, "incomplete") else row[key] is None)
    return report


def render(report):
    validate_summary(report)
    rows = report["stages"]
    gaps = []
    if not report["continuous"]:
        gaps.append("continuity")
    if any(s["seconds"] is None or s["checked"] < s["requested"] for s in rows):
        gaps.append("coverage")
    if any(s["model"] == "unknown" for s in rows):
        gaps.append("model")
    if any(s["gap"] for s in rows):
        gaps.append("usage")
    coverage = f"Partial · {', '.join(gaps)} missing" if gaps else "Complete"

    def seconds(value):
        return "Unknown" if value is None else f"{value}s"

    lines = [f"Run summary · {coverage}",
             f"Elapsed {seconds(report['elapsed'])} · waiting for checks {seconds(report['checks'])}"
             f" · waiting for you {seconds(report['user'])}",
             "Waits can overlap each other and other work.",
             "Decisions {decisions} · verified issues {verified} · fixed {fixed} · deferred {deferred}".format(**report)]
    measured = [s for s in rows if s["input_plus_output"] is not None]
    if measured:
        label = "Measured total" if "usage" not in gaps and report["continuous"] else "Partial total"
        lines.append(f"{label} · input excluding cache reads + output "
                     f"{sum(s['input_plus_output'] for s in measured)}"
                     f" · cache reads {sum(s['cache_reads'] for s in measured)}")
    for s in rows:
        label = (f"Phase {s['phase']} · " if s["phase"] else "") + s["kind"]
        model = "model unknown" if s["model"] == "unknown" else s["model"]
        effort = "effort unknown" if s["effort"] == "unknown" else s["effort"]
        lines.append(f"{label} · {model} · {effort} · requested {s['requested']}"
                     f" · checked {s['checked']} · {seconds(s['seconds'])}")
        if s["input_plus_output"] is None:
            lines.append(f"{label} · Unknown · {s['gap']}")
        else:
            extra = " · Partial · some records missing" if s["gap"] else ""
            lines.append(f"{label} · input excluding cache reads + output {s['input_plus_output']}"
                         f" · cache reads {s['cache_reads']}{extra}")
    return "\n".join(lines)


def require_absent(directory, name):
    try:
        os.stat(name, dir_fd=directory, follow_symlinks=False)
    except FileNotFoundError:
        return
    raise ScopeError


@contextmanager
def private_directory(create):
    """Anchor every operation to a checked directory, never follow a link."""
    home = Path.home()
    require(home.anchor == "/" and home != Path("/") and ".." not in home.parts)
    target = home / ".pare" / "usage"
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    directory = os.open("/", flags)
    path = Path("/")
    try:
        for part in target.parts[1:]:
            path /= part
            if create and path in (target.parent, target):
                try:
                    os.mkdir(part, 0o700, dir_fd=directory)
                except FileExistsError:
                    pass
            child = os.open(part, flags, dir_fd=directory)
            os.close(directory)
            directory = child
            info = os.fstat(child)
            if path in (home, target.parent, target):
                require(info.st_uid == os.getuid() and not info.st_mode & 0o022)
            if path == target:
                require(stat.S_IMODE(info.st_mode) == 0o700)
            require_absent(directory, ".git")
        yield directory
    finally:
        os.close(directory)


def read_summary(directory, key):
    require(isinstance(key, str) and re.fullmatch("[0-9a-f]{64}", key))
    before = os.stat(key, dir_fd=directory, follow_symlinks=False)
    require(stat.S_ISREG(before.st_mode))
    fd = os.open(key, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        require(os.path.samestat(before, info) and info.st_uid == os.getuid()
                and info.st_nlink == 1 and stat.S_IMODE(info.st_mode) == 0o600)
        data = decode(stream.read())
    require(set(data) == {"writer", "summary"} and re.fullmatch("[0-9a-f]{64}", data["writer"]))
    validate_summary(data["summary"])
    return data


# Missing facilities, stale writers and malformed data all fail closed.
STORAGE_ERRORS = (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError, ImportError)


def status(key):
    """Read with just the run key. Never create, lock, update or repair."""
    try:
        with private_directory(False) as directory:
            return read_summary(directory, key)["summary"]
    except STORAGE_ERRORS:
        return None


def save(report, ticket=None):
    """Coordinator only. Return (private run key, single-use writer token).

    Pass the latest pair on every replacement. Transfer ownership by saving
    once and handing the returned pair privately to the new coordinator.
    On failure return None and keep the summary in chat.
    """
    try:
        import fcntl
        require(ticket is None or (isinstance(ticket, tuple) and len(ticket) == 2))
        key = secrets.token_hex(32) if ticket is None else ticket[0]
        writer = secrets.token_hex(32)
        # Validate the actual bytes being written, independent of caller mutation.
        data = json.dumps({"writer": hashlib.sha256(writer.encode()).hexdigest(),
                           "summary": report}).encode()
        validate_summary(decode(data)["summary"])
        with private_directory(True) as directory:
            fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if ticket is not None:
                previous = read_summary(directory, key)
                verifier = hashlib.sha256(ticket[1].encode()).hexdigest()
                require(secrets.compare_digest(previous["writer"], verifier))
            else:
                require_absent(directory, key)
            temp = secrets.token_hex(32)
            fd = os.open(temp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600, dir_fd=directory)
            try:
                with os.fdopen(fd, "wb") as stream:
                    require(stat.S_IMODE(os.fstat(fd).st_mode) == 0o600)
                    stream.write(data)
                    stream.flush()
                    os.fsync(fd)
                os.replace(temp, key, src_dir_fd=directory, dst_dir_fd=directory)
            except BaseException:
                os.unlink(temp, dir_fd=directory)
                raise
        return key, writer
    except STORAGE_ERRORS:
        return None


def main():
    if sys.argv[1:] == ["--help"]:
        print(__doc__)
        return 0
    if len(sys.argv) != 1 or sys.stdin.isatty():
        print(json.dumps(unknown("private_stdin_required")))
        return 2
    try:
        request = decode(sys.stdin.buffer.read())
    except (OSError, ValueError, RecursionError):
        print(json.dumps(unknown("invalid_request")))
        return 2
    print(json.dumps(count(request)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

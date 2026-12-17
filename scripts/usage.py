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
one-based physical Claude JSONL line numbers). Ranges within a file must be
disjoint. Supply sources in observation order when records repeat. The caller
maps stage slots to labels. The output contains only slots, counts, coverage,
and fixed reason codes.
"""
import json
import os
import stat
import sys
from collections import defaultdict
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

    def record(self, host, stage, response_id, usage):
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

    def report(self):
        stage_counts = defaultdict(list)
        for key, stages in self.stages.items():
            if len(stages) > 1:
                for stage in stages:
                    self.issues[stage].add("ambiguous_stage")
            elif key in self.responses:
                stage_counts[next(iter(stages))].append(self.responses[key])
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


def codex_record(event):
    payload = event.get("payload")
    if not isinstance(payload, dict):
        payload = {}
    if (event.get("type") == "token_usage_record"
            or (event.get("type") == "event_msg" and payload.get("type") == "token_usage_record")):
        return payload
    return None


def read_codex(stream, ranges, tally):
    turns = {turn: span["stage"] for span in ranges for turn in span["turns"]}
    stages = set(turns.values())
    seen = set()
    for line in stream:
        try:
            payload = codex_record(decode(line))
        except (ValueError, RecursionError):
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
                    tally.record("claude", stage, message.get("id"), message.get("usage"))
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

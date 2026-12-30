import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

CLI = Path(__file__).resolve().parents[1] / "scripts" / "usage.py"
spec = importlib.util.spec_from_file_location("usage", CLI)
usage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(usage)
SECRET = "private-sentinel"
RUN = f"{SECRET}-run"
TURN = f"{SECRET}-turn"


def codex(response_id, turn=TURN, **changes):
    usage = dict(input_tokens=100, cached_input_tokens=30, output_tokens=40, reasoning_output_tokens=15)
    usage.update(changes)
    return {"type": "token_usage_record", "payload": {
        "response_id": response_id, "turn_id": turn, "usage": usage, "content": SECRET,
    }}


def claude(message_id, output, **changes):
    usage = dict(input_tokens=12, cache_creation_input_tokens=5, cache_read_input_tokens=18, output_tokens=output)
    usage.update(changes)
    return {"type": "assistant", "message": {"id": message_id, "usage": usage, "content": SECRET}}


class UsageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix=f"{SECRET}-")
        self.addCleanup(temp.cleanup)
        # macOS temporary paths can have a symlinked ancestor.
        self.directory = Path(temp.name).resolve()

    def source(self, name, host, events, *ranges):
        path = self.directory / name
        lines = (value if isinstance(value, bytes) else json.dumps(value).encode() for value in events)
        path.write_bytes(b"\n".join(lines) + b"\n")
        return {"host": host, "path": str(path), "run": RUN, "ranges": list(ranges)}

    def run_cli(self, *sources, approved=True, audit=False, args=(), raw=None, exit_code=0):
        command = [sys.executable, str(CLI), *args]
        if audit:
            # Start the real CLI under an audit hook that fails on any source
            # path or directory open. A denied run must never get that far.
            command = [sys.executable, "-c", '''
import os
import runpy
import sys

def audit(event, args):
    if event == "open":
        path = args[0]
        if isinstance(path, (str, bytes)) and ("private-sentinel" in os.fsdecode(path) or path == "/"):
            raise AssertionError("Unexpected source open")

sys.argv = sys.argv[1:]
sys.addaudithook(audit)
runpy.run_path(sys.argv[0], run_name="__main__")
''', str(CLI)]
        request = dict(run=RUN, approved=approved, sources=sources)
        result = subprocess.run(command, input=json.dumps(request).encode() if raw is None else raw,
                                capture_output=True, timeout=10)
        self.assertNotIn(SECRET.encode(), result.stdout + result.stderr)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.returncode, exit_code)
        return json.loads(result.stdout)

    def assert_stage(self, result, stage, coverage, total, cached, *reasons):
        row = next(row for row in result["stages"] if row["stage"] == stage)
        self.assertEqual(row, dict(stage=stage, coverage=coverage, input_plus_output=total,
                                   cache_reads=cached, reasons=sorted(reasons)))

    def test_cli_counts_both_hosts_and_deduplicates_across_files(self):
        repeated = f"{SECRET}-response"
        wrapped = {"type": "event_msg", "payload": {"type": "token_usage_record", **codex(repeated)["payload"]}}
        cumulative = {"type": "event_msg", "payload": {"type": "token_count", "info": {
            "total_token_usage": {"input_tokens": 999, "output_tokens": 999},
        }}}
        parent = self.source("parent", "codex", [codex(repeated), wrapped, cumulative,
                             codex("equal-totals"), codex("other-run", turn="outside")],
                             dict(stage=1, turns=[TURN]))
        child = self.source("child", "codex", [codex(repeated, turn="child-turn")],
                            dict(stage=1, turns=["child-turn"]))
        assistant = self.source("assistant", "claude", [
            b"\xff" + SECRET.encode(), claude(repeated, 2), claude(repeated, 8),
            claude(repeated, 8), claude("another-message", 8), claude("outside", 999),
        ], dict(stage=1, first=2, last=5), dict(stage=2, first=6, last=6))
        result = self.run_cli(parent, child, assistant)
        self.assertEqual(result["coverage"], "complete")
        # Codex 2 × (100 - 30 + 40). Claude 2 × (12 + 5 + 8).
        self.assert_stage(result, 1, "complete", 270, 96)
        self.assert_stage(result, 2, "complete", 1016, 18)
        report = usage.summarize([(1, 10)], [stage(), stage(2, "trial")], reader=result)
        self.assertIn("Measured total · input excluding cache reads + output 1286 · cache reads 114",
                      usage.render(report))

    def test_claude_stream_is_partial_until_its_own_terminal_event_is_in_scope(self):
        def event(key, output, stop):
            record = claude(key, output)
            record["message"]["stop_reason"] = stop
            return record

        events = [event("a", 1, None), event("b", 2, "tool_use"), event("a", 17, "end_turn")]
        for last, coverage, total, reads, issues in (
                (1, "partial", 18, 18, ["unfinished_message"]),
                (2, "partial", 37, 36, ["unfinished_message"]),
                (3, "complete", 53, 36, [])):
            with self.subTest(last=last):
                source = self.source("stream", "claude", events, dict(stage=1, first=1, last=last))
                self.assert_stage(self.run_cli(source), 1, coverage, total, reads, *issues)

    def test_claude_unapproved_update_and_legacy_record_cannot_close_a_stream(self):
        start, end = claude("a", 1), claude("a", 17)
        start["message"]["stop_reason"] = None
        end["message"]["stop_reason"] = "end_turn"
        source = self.source("gap", "claude", [start, end, claude("a", 9), end],
                             dict(stage=1, first=1, last=1), dict(stage=1, first=3, last=3))
        self.assert_stage(self.run_cli(source), 1, "partial", 26, 18, "unfinished_message")
        source["ranges"][1]["last"] = 4
        self.assert_stage(self.run_cli(source), 1, "complete", 34, 18)

    def test_codex_unrelated_content_and_other_turns_cannot_taint_coverage(self):
        unrelated = b'{"type":"response_item","payload":{"content":{"k":1,"k":2}}}'
        outside = (b'{"type":"event_msg","payload":{"type":"token_usage_record",'
                   b'"turn_id":"outside","usage":{"input_tokens":1,"input_tokens":2}}}')
        source = self.source("codex", "codex", [codex("ok"), unrelated, outside],
                             dict(stage=1, turns=[TURN]))
        self.assert_stage(self.run_cli(source), 1, "complete", 110, 30)

    def test_codex_bad_approved_usage_affects_only_its_stage(self):
        broken = (b'{"type":"token_usage_record","payload":{"turn_id":"second","response_id":"bad",'
                  b'"usage":{"input_tokens":1,"input_tokens":2,"output_tokens":1,"cached_input_tokens":0}}}')
        source = self.source("codex", "codex", [codex("ok"), codex("other", turn="second"), broken],
                             dict(stage=1, turns=[TURN]), dict(stage=2, turns=["second"]))
        report = self.run_cli(source)
        self.assert_stage(report, 1, "complete", 110, 30)
        self.assert_stage(report, 2, "partial", 110, 30, "invalid_counters")

    def test_codex_duplicate_turn_cannot_assign_usage_by_last_value(self):
        event = json.dumps(codex("ambiguous")).replace('"turn_id":', '"turn_id":"outside","turn_id":')
        source = self.source("codex", "codex", [codex("ok"), event.encode()], dict(stage=1, turns=[TURN]))
        self.assert_stage(self.run_cli(source), 1, "partial", 110, 30, "missing_turn")

    def test_conflicts_truncation_and_invalid_counters_reduce_coverage(self):
        codex_file = self.source("codex", "codex", [
            codex("reused"), codex("reused", output_tokens=45),
            codex("reused", input_tokens=-1), codex("reused", cached_input_tokens=101),
            codex("reused", reasoning_output_tokens=41), codex("bool", output_tokens=True),
            codex(None), codex("missing-turn", turn=None), b'{"bad":"' + SECRET.encode(),
        ], dict(stage=1, turns=[TURN, "missing-approved-turn"]))
        claude_file = self.source("claude", "claude", [
            claude("message", 20), claude("message", 12),
            claude("message", -1), claude(None, 900), {"type": "assistant", "message": {"id": SECRET}},
        ], dict(stage=2, first=1, last=6))
        result = self.run_cli(codex_file, claude_file)
        self.assertEqual(result["coverage"], "partial")
        self.assert_stage(result, 1, "partial", 115, 30, "conflicting_counters", "incomplete_record",
                          "invalid_counters", "missing_range", "missing_turn", "unreadable_event")
        self.assert_stage(result, 2, "partial", 29, 18, "conflicting_counters", "incomplete_record",
                          "invalid_counters", "missing_range")

    def test_ambiguous_stage_is_excluded_even_if_one_copy_is_incomplete(self):
        path = self.source("codex", "codex", [
            codex("shared"), codex("shared", turn="other", output_tokens=-1), codex("distinct"),
        ], dict(stage=1, turns=[TURN]), dict(stage=2, turns=["other"]))
        result = self.run_cli(path)
        self.assertEqual(result["coverage"], "partial")
        self.assert_stage(result, 1, "partial", 110, 30, "ambiguous_stage")
        self.assert_stage(result, 2, "unknown", None, None, "ambiguous_stage", "invalid_counters")

    def test_unknown_for_missing_and_unsupported_sources(self):
        missing = self.source("missing", "codex", [], dict(stage=1, turns=[TURN]))
        Path(missing["path"]).unlink()
        unsupported = self.source("unsupported", "claude", [{"type": "other", "message": SECRET}],
                                  dict(stage=2, first=1, last=1))
        result = self.run_cli(missing, unsupported)
        self.assertEqual(result["coverage"], "unknown")
        self.assert_stage(result, 1, "unknown", None, None, "source_unavailable")
        self.assert_stage(result, 2, "unknown", None, None, "no_supported_usage")

    def test_denied_cli_never_opens_a_source(self):
        source = self.source("file", "codex", [codex("hidden")], dict(stage=1, turns=[TURN]))
        for value in (False, None, "true", 1):
            with self.subTest(value=value):
                self.assertEqual(self.run_cli(source, approved=value, audit=True),
                                 dict(coverage="unknown", stages=[], reasons=["approval_required"]))

    def test_entire_request_rejected_before_open_on_mixed_run_or_overlapping_ranges(self):
        first = self.source("first", "codex", [codex("first")], dict(stage=1, turns=[TURN]))
        second = self.source("second", "claude", [claude("second", 4)], dict(stage=1, first=1, last=1))
        for invalid in (
            dict(second, run=f"{SECRET}-other-run"),
            dict(second, ranges=[dict(stage=1, first=1, last=4), dict(stage=2, first=4, last=5)]),
            dict(first, path=second["path"], ranges=[dict(stage=1, turns=[TURN]), dict(stage=2, turns=[TURN])]),
            dict(second, path=str(self.directory / ".." / "outside")),
            dict(second, path="relative"),
            dict(second, host="unsupported"),
            dict(second, ranges=[dict(stage=SECRET, first=1, last=1)]),
            first,
        ):
            with self.subTest(invalid=invalid):
                self.assertEqual(self.run_cli(first, invalid, audit=True),
                                 dict(coverage="unknown", stages=[], reasons=["invalid_scope"]))

    def test_refuses_terminal_symlink_symlink_ancestor_and_fifo(self):
        source = self.source("original", "codex", [codex("hidden")], dict(stage=1, turns=[TURN]))
        symlink = self.directory / "symlink"
        symlink.symlink_to(source["path"])
        ancestor = self.directory / "via-link"
        ancestor.symlink_to(self.directory, target_is_directory=True)
        fifo = self.directory / "pipe"
        os.mkfifo(fifo)
        for path in (symlink, ancestor / "original", fifo, self.directory):
            with self.subTest(path=path):
                result = self.run_cli(dict(source, path=str(path)))
                self.assert_stage(result, 1, "unknown", None, None, "source_unavailable")

    def test_invalid_cli_args_and_input_do_not_echo_secrets(self):
        result = self.run_cli(args=(SECRET,), exit_code=2)
        self.assertEqual(result["reasons"], ["private_stdin_required"])
        for raw in (b'{"approved":' + SECRET.encode(),
                    b'{"approved":false,"approved":true,"run":"' + SECRET.encode() + b'"}'):
            result = self.run_cli(raw=raw, exit_code=2)
            self.assertEqual(result["reasons"], ["invalid_request"])


def stage(slot=1, kind="build", **changes):
    return {**dict(stage=slot, kind=kind, phase=1, start=1, end=10,
                   requested=2, checked=2, model="gpt-6.3-astra", effort="high"), **changes}


def scoped(slot=1, **changes):
    return {**dict(stage=slot, coverage="complete", disjoint=True,
                   input_plus_output=13, cache_reads=3), **changes}


class SummaryTests(unittest.TestCase):
    def test_phase_review_overlaps_ci_and_keeps_child_usage_separate(self):
        stages = [stage(end=30), stage(2, "code review", start=10, end=25),
                  stage(3, "fixes", start=25, end=30)]
        report = usage.summarize([(1, 30), (10, 25)], stages, checks=[(7, 21)],
                                 host=[scoped(), scoped(2, input_plus_output=6), scoped(3)],
                                 outcomes={"regression": "fixed"})
        self.assertEqual((report["elapsed"], report["checks"], report["fixed"]), (29, 14, 1))
        text = usage.render(report)
        self.assertIn("Phase 1 · code review · input excluding cache reads + output 6", text)
        self.assertIn("Measured total · input excluding cache reads + output 32 · cache reads 9", text)

        partial = usage.summarize([(1, 30)], stages, host=[scoped(), scoped(3)])
        self.assertIn("Phase 1 · code review · Unknown · missing", usage.render(partial))
        self.assertIn("Partial total", usage.render(partial))

    def test_parallel_time_and_distinct_outcomes(self):
        report = usage.summarize(
            [(1, 12), (3, 10), (10, 15), (17, 20)],
            [stage(), stage(2, phase=2, start=3, end=15)],
            checks=[(8, 12), (1, 9), (2, 3)], user=[(1, 4), (3, 10)],
            decisions=[SECRET, SECRET, "another"], outcomes={SECRET: "fixed", "other": "deferred"},
            host=[scoped(), scoped(2)])
        self.assertEqual((report["elapsed"], report["checks"], report["user"]), (17, 11, 9))
        self.assertEqual([s["seconds"] for s in report["stages"]], [9, 12])
        text = usage.render(report)
        self.assertIn("Run summary · Complete", text)
        self.assertIn("Decisions 2 · verified issues 2 · fixed 1 · deferred 1", text)
        self.assertIn("Waits can overlap each other and other work.", text)
        self.assertIn("Measured total · input excluding cache reads + output 26 · cache reads 6", text)
        self.assertNotIn(SECRET, json.dumps(report))

    def test_interruption_keeps_only_observed_coverage(self):
        report = usage.summarize([(1, 10), (10, None)],
                                 [stage(kind="trial", end=None, checked=1)], checks=[(4, None)])
        self.assertEqual(report["elapsed"], 9)
        self.assertIsNone(report["checks"])
        text = usage.render(report)
        self.assertIn("Partial · continuity, coverage, usage missing", text)
        self.assertIn("trial · gpt-6.3-astra · high · requested 2 · checked 1 · Unknown", text)
        self.assertIn("Unknown · missing", text)
        with self.assertRaises(usage.ScopeError):
            usage.summarize([(2, 1)], [stage()])

    def test_lost_continuity_and_unlisted_labels_are_explicit(self):
        report = usage.summarize([(1, 10)], [stage(model=SECRET, effort=SECRET)],
                                 host=[scoped()], continuous=False)
        text = usage.render(report)
        self.assertIn("Partial · continuity, model missing", text)
        self.assertIn("model unknown · effort unknown", text)
        self.assertIn("Partial total", text)
        self.assertNotIn(SECRET, text)

    def test_no_consent_no_read_and_no_guessed_counts(self):
        with mock.patch.object(usage, "open_regular", side_effect=AssertionError):
            denied = usage.count({"approved": False})
            report = usage.summarize([(1, 10)], [stage(), stage(2, "required checks")],
                                     reader=denied, host=[scoped()])
        text = usage.render(report)
        self.assertIn("required checks · Unknown · declined", text)
        self.assertIn("Partial total · input excluding cache reads + output 13", text)

    def test_duplicate_and_unscoped_host_rows_are_excluded(self):
        report = usage.summarize([(1, 10)], [stage(), stage(2, "trial"), stage(3, "fixes")],
                                 host=[scoped(), scoped(), scoped(2, disjoint=False), scoped(3)])
        self.assertEqual([s["gap"] for s in report["stages"]], ["overlap", "overlap", None])
        self.assertIn("Partial total · input excluding cache reads + output 13", usage.render(report))
        with self.assertRaises(usage.ScopeError):
            usage.summarize([(1, 10)], [stage(), stage()])
        with self.assertRaises(usage.ScopeError):
            usage.summarize([(1, 10)], [stage()], host=[scoped(cache_reads=-1)])

    def test_select_one_source_per_slot_show_partial_and_cache(self):
        reader = {"stages": [scoped(input_plus_output=900), scoped(2, coverage="partial"),
                             scoped(3, input_plus_output=42)], "reasons": []}
        report = usage.summarize([(1, 10)], [stage(), stage(2, "trial"), stage(3, "fixes")],
                                 reader=reader, host=[scoped(), scoped(3, coverage="partial")])
        self.assertEqual([s["input_plus_output"] for s in report["stages"]], [13, 13, 42])
        self.assertIn("Partial total · input excluding cache reads + output 68 · cache reads 9",
                      usage.render(report))
        self.assertIn("Partial · some records missing", usage.render(report))


class StorageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.directory = self.home / ".pare" / "usage"
        env = mock.patch.dict(os.environ, HOME=str(self.home))
        env.start()
        self.addCleanup(env.stop)
        self.report = usage.summarize([(1, 10)], [stage(model=SECRET)], decisions=[SECRET])

    def test_status_never_creates_or_writes_and_old_owner_cannot_replace(self):
        self.assertIsNone(usage.status("0" * 64))
        self.assertFalse(self.directory.exists())
        ticket = usage.save(self.report)
        key, writer = ticket
        path = self.directory / key
        self.assertEqual(self.directory.stat().st_mode & 0o777, 0o700)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        before = path.stat().st_mtime_ns
        self.assertEqual(usage.status(key), self.report)
        self.assertEqual(path.stat().st_mtime_ns, before)
        for value in (SECRET, writer, key, str(self.home)):
            self.assertNotIn(value, path.read_text())
        transferred = usage.save(self.report, ticket)
        self.assertEqual(transferred[0], key)
        self.assertNotEqual(transferred[1], writer)
        final = usage.summarize([(1, 10)], [stage()], host=[scoped()])
        self.assertIsNotNone(usage.save(final, transferred))
        self.assertIsNone(usage.save(self.report, ticket))
        self.assertIsNone(usage.save(self.report, (key, key)))
        self.assertEqual(usage.status(key), final)
        self.assertEqual(list(self.directory.iterdir()), [path])

    def test_reject_checkout_links_and_insecure_modes(self):
        git = self.home / ".git"
        git.touch()
        self.assertIsNone(usage.save(self.report))
        git.unlink()
        self.directory.parent.mkdir()
        self.directory.symlink_to(self.home)
        self.assertIsNone(usage.save(self.report))
        self.directory.unlink()
        ticket = usage.save(self.report)
        path = self.directory / ticket[0]
        for target, mode in ((self.directory, 0o755), (path, 0o644)):
            original = target.stat().st_mode
            target.chmod(mode)
            self.assertIsNone(usage.status(ticket[0]))
            self.assertIsNone(usage.save(self.report, ticket))
            target.chmod(original)
        path.unlink()
        path.symlink_to(self.home / SECRET)
        self.assertIsNone(usage.save(self.report, ticket))
        self.assertIsNone(usage.status(ticket[0]))
        self.assertFalse((self.home / SECRET).exists())

    def test_busy_coordinator_leaves_snapshot_readable(self):
        import fcntl
        ticket = usage.save(self.report)
        with usage.private_directory(False) as directory:
            fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertIsNone(usage.save(self.report, ticket))
            self.assertEqual(usage.status(ticket[0]), self.report)
        self.assertIsNotNone(usage.save(self.report, ticket))

    def test_no_free_text_or_corrupt_snapshots_and_atomic_failure(self):
        for extra in (dict(content=SECRET), dict(model=SECRET), dict(checked=SECRET)):
            bad = dict(self.report, stages=[dict(self.report["stages"][0], **extra)])
            self.assertIsNone(usage.save(bad))
        ticket = usage.save(self.report)
        with mock.patch.object(os, "replace", side_effect=OSError(SECRET)):
            self.assertIsNone(usage.save(self.report, ticket))
        self.assertEqual(usage.status(ticket[0]), self.report)
        path = self.directory / ticket[0]
        path.write_text(SECRET)
        self.assertIsNone(usage.status(ticket[0]))
        self.assertIsNone(usage.status("../" + SECRET))
        self.assertIsNone(usage.save(self.report, ticket))
        self.assertEqual(path.read_text(), SECRET)


class SummaryContractTests(unittest.TestCase):
    def instructions(self, path):
        return " ".join((CLI.parents[1] / path).read_text().split())

    def test_earlier_reactions_follow_the_selected_finish(self):
        build = self.instructions("skills/build/SKILL.md")
        self.assertIn("Known fixes only”, add verified in-scope fixes to the list for the closing implementation PR", build)
        self.assertIn("Finish after phase checks”, record optional items as deferred", build)
        self.assertNotIn("If the plan has no tuning phase", build)

    def test_check_reuse_and_stale_proof(self):
        build = self.instructions("skills/build/SKILL.md")
        self.assertIn("affected checks, the riskiest relevant edge and all required checks", build)
        self.assertIn("unchanged inputs, target, configuration, operation and coverage", build)
        self.assertIn("independent reproduction", build)
        self.assertIn("unchanged siblings", build)
        self.assertIn("Revalidate changed heads and target evidence", self.instructions("shared/codex.md"))

    def test_closing_times_come_from_the_code_host_not_memory(self):
        home = self.instructions("shared/handing-on.md")
        self.assertIn("follow “After the last merge” below", home.split("**The home**")[0])
        self.assertIn("## After the last merge", home)
        closing = home.split("## After the last merge")[1].split("## Batches")[0]
        self.assertIn("even if token counting is off", closing)
        self.assertIn("Look up every phase's pull request again on the code host", closing)
        self.assertIn("Never fill a gap from memory", closing)
        self.assertIn("“After the last merge”", self.instructions("shared/rules.md"))
        # Promise only what the closing step can look up.
        readme = self.instructions("README.md")
        self.assertNotIn("where the time went", readme)
        self.assertNotIn("how long Pare waited for you", readme)
        self.assertIn("how long each pull request was open", readme)

    def test_one_owner_and_read_only_status(self):
        home = self.instructions("shared/handing-on.md")
        self.assertIn("one watcher per long check across all phases", home)
        self.assertIn("previous watcher stopped before the new one polls", home)
        self.assertIn("Never list keys, open logs", self.instructions("skills/status/SKILL.md"))
        rules = self.instructions("shared/rules.md")
        self.assertIn("offer once per run", rules)
        self.assertIn("Close even when counting was declined", rules)


if __name__ == "__main__":
    unittest.main()

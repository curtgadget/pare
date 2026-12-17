import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "scripts" / "usage.py"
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


if __name__ == "__main__":
    unittest.main()

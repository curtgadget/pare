"""Replay host observations through the same check the home session uses."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.merge_check import decide


ROOT = Path(__file__).resolve().parents[1]
HOME = (ROOT / "shared/handing-on.md").read_text(encoding="utf-8")
HEAD, BASE, NEW = "a" * 40, "b" * 40, "c" * 40
RUNNING = {"lint": "passed", "build": "running"}
PASSED = dict(RUNNING, build="passed")


def observation(**changes):
    live = dict(repo="owner/repo", pr=42, target="main", head=HEAD, merge_base=BASE,
                method="squash", deploys=False, phases=[3, 4], state="open", draft=False,
                mergeable=True, head_guard=True, review="complete", approvals=True,
                holds_clear=True, checks=RUNNING)
    live.update(changes)
    return live


def offer(**changes):
    return decide({"step": "offer", "live": observation(**changes)})


def recheck(original, active=True, **changes):
    return decide({"step": "recheck", "offer": original, "active": active,
                   "live": observation(**changes)})


class DirectMergeHost:
    """Two open PRs. No auto-merge, queue or required checks."""

    def __init__(self):
        self.heads = {42: HEAD, 43: HEAD}
        self.merged = []

    def merge(self, repo, pr, method, expected_head):
        if repo != "owner/repo" or method != "squash" or self.heads[pr] != expected_head:
            raise ValueError("rejected by host")
        self.merged.append(pr)
        return dict(repo=repo, pr=pr, target="main", head=self.heads.pop(pr),
                    state="merged", merge_commit="d" * 40, ready=[3, 5])


class MergeCheckTests(unittest.TestCase):
    def test_one_yes_waits_for_ordinary_checks_and_limits_the_handoff(self):
        host = DirectMergeHost()
        original = offer()
        self.assertEqual(original["mode"], "wait")
        self.assertEqual(recheck(original), original)
        self.assertFalse(host.merged)
        receipt = host.merge(**recheck(original, checks=PASSED))
        self.assertEqual(host.merged, [42])
        self.assertEqual(host.heads, {43: HEAD})
        self.assertEqual(decide(dict(step="confirm", offer=original, active=True, live=receipt)),
                         {"handoff": [3]})  # 4 still blocked, 5 never named

    def test_check_first_seen_during_wait_must_also_finish(self):
        original = offer(checks={"build": "running"})
        waiting = recheck(original, checks={"build": "passed", "test": "running"})
        self.assertEqual(waiting, dict(original, checks=["build", "test"]))
        self.assertEqual(original["checks"], ["build"])
        with self.assertRaisesRegex(ValueError, "missing check"):
            recheck(waiting, checks={"build": "passed"})
        finished = {"build": "passed", "test": "passed"}
        with self.assertRaises(ValueError):
            recheck(waiting, head=NEW, checks=finished)
        self.assertEqual(recheck(waiting, checks=finished)["expected_head"], HEAD)

    def test_push_after_final_read_is_rejected_by_host(self):
        host = DirectMergeHost()
        request = recheck(offer(), checks=PASSED)
        host.heads[42] = NEW
        with self.assertRaisesRegex(ValueError, "rejected by host"):
            host.merge(**request)
        self.assertFalse(host.merged)

    def test_changed_offer_or_interrupted_wait_stops(self):
        original = offer()
        for change in (dict(repo="other/repo"), dict(pr=43), dict(target="release"),
                       dict(head=NEW), dict(merge_base=NEW), dict(phases=[3, 4, 5]),
                       dict(method="merge"), dict(review="off"), dict(active=False),
                       dict(active="yes"), dict(deploys=True, destination="production")):
            with self.subTest(change), self.assertRaises(ValueError):
                recheck(original, checks=PASSED, **change)
        deploy = offer(deploys=True, destination="staging")
        with self.assertRaises(ValueError):
            recheck(deploy, checks=PASSED, deploys=True, destination="production")

    def test_merge_by_the_person_during_the_wait_goes_to_confirm(self):
        original = offer()
        with self.assertRaisesRegex(ValueError, "already merged"):
            recheck(original, checks=PASSED, state="merged")
        with self.assertRaisesRegex(ValueError, "closed or draft"):
            recheck(original, checks=PASSED, state="closed")
        receipt = dict(repo="owner/repo", pr=42, target="main", head=HEAD,
                       state="merged", merge_commit="d" * 40, ready=[3])
        confirm = dict(step="confirm", offer=original, active=True, live=receipt)
        self.assertEqual(decide(confirm), {"handoff": [3]})
        with self.assertRaisesRegex(ValueError, "different PR, target or head"):
            decide(dict(confirm, live=dict(receipt, head=NEW)))
        text = " ".join(HOME.split())
        self.assertIn("follow Recheck's “Already merged” rule instead", text)
        self.assertIn("The one exception is “already merged” during Recheck", text)
        self.assertIn("wait for the remaining checks on that head, then go to Confirm", text)
        self.assertIn("Unless every check passed (or none are configured), or if a different head was merged, start nothing", text)
        self.assertIn("wait inside the turn that got the yes", text)

    def test_missing_evidence_or_new_hold_blocks_both_decisions(self):
        for change in (dict(draft=True), dict(state="closed"), dict(state="merged"),
                       dict(mergeable=False), dict(mergeable=None), dict(head_guard=False),
                       dict(approvals=False), dict(holds_clear=False), dict(review=None),
                       dict(review="pending"), dict(review="incomplete"), dict(deploys=None),
                       dict(deploys=True), dict(head="abc123"), dict(phases=[3, 3])):
            with self.subTest(change):
                with self.assertRaises(ValueError):
                    offer(**change)
                with self.assertRaises(ValueError):
                    recheck(offer(), checks=PASSED, **change)
        for route in ("off", "skipped"):
            self.assertEqual(offer(review=route)["mode"], "wait")
            with self.assertRaises(ValueError):
                offer(review=route, approvals=False)

    def test_no_checks_needs_positive_evidence_and_an_immediate_offer(self):
        for checks, mode in (("none", "no-checks"), (PASSED, "now")):
            original = offer(checks=checks)
            self.assertEqual(original["mode"], mode)
            self.assertEqual(recheck(original, checks=checks)["expected_head"], HEAD)
            with self.assertRaises(ValueError):
                recheck(original, checks=RUNNING)
        for checks in ({}, None, "unknown", {"lint": "cancelled"}, {"build": "skipped"},
                       dict(RUNNING, lint="failed"), dict(PASSED, other="unavailable")):
            with self.subTest(checks), self.assertRaises(ValueError):
                offer(checks=checks)
        for checks in ("none", {"lint": "passed"}, {}, None, dict(PASSED, build="failed"),
                       dict(PASSED, build="cancelled"), dict(PASSED, build="unknown")):
            with self.subTest(checks), self.assertRaises(ValueError):
                recheck(offer(), checks=checks)

    def test_queued_or_unconfirmed_merge_cannot_dispatch(self):
        original = offer()
        receipt = DirectMergeHost().merge(**recheck(original, checks=PASSED))
        for changed in (dict(state="queued"), dict(state="open"), dict(state="closed"),
                        dict(merge_commit=None), dict(pr=43), dict(head=NEW),
                        dict(target="other"), dict(repo="other/repo"), dict(ready=None)):
            with self.subTest(changed), self.assertRaises(ValueError):
                decide(dict(step="confirm", offer=original, active=True,
                            live=dict(receipt, **changed)))
        with self.assertRaises(ValueError):
            decide(dict(step="confirm", offer=original, active=False, live=receipt))

    def test_home_example_and_ambiguous_inputs_on_stdin(self):
        example = HOME.split("```json", 1)[1].split("```", 1)[0]
        example = example.replace("<full head>", HEAD).replace("<full merge base>", BASE)
        command = [sys.executable, str(ROOT / "scripts/merge_check.py")]
        result = subprocess.run(command, input=example, text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["mode"], "wait")
        for invalid in ("{}", "bad", example.replace('"pr":42', '"pr":43,"pr":42')):
            result = subprocess.run(command, input=invalid, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")

    def test_one_home_retains_consent_and_terminal_fallback(self):
        text = " ".join(HOME.split())
        for term in ("fresh explicit yes", "one watcher here", "Stop on any push",
                     "Never save, resume or transfer permission", "No checks configured",
                     "Losing the session ends consent", "Never substitute a newer head or retry",
                     "terminal prompt", "Release needs separate permission"):
            self.assertIn(term, text)

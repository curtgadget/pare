import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("run_state", ROOT / "scripts/run_state.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


class RunStateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "run.json"
        (self.path.parent / "plan.md").write_text("Approved plan\n")
        self.state = run.initialize(self.path.parent / "plan.md", 3, "example/repo", "main", "chosen-model")

    def facts(self, state="merged", head="abc", when="2026-11-17T22:00:00Z"):
        return {"observed_at": when, "phases": [{"id": 1, "pr": {
            "url": "https://github.com/example/repo/pull/1", "state": state,
            "head": head, "draft": False, "merge_commit": "def" if state == "merged" else None}}]}

    def test_stale_writer_cannot_overwrite_newer_chat(self):
        run.write(self.path, self.state)
        current = run.write(self.path, self.state, expected=0)
        with self.assertRaisesRegex(ValueError, "stale revision"):
            run.write(self.path, self.state, expected=0)
        self.assertEqual(run.load(self.path), current)
        self.assertFalse(self.path.with_suffix(".json.lock").exists())

    def test_lock_and_existing_state_are_not_overwritten(self):
        run.write(self.path, self.state)
        with self.assertRaisesRegex(ValueError, "already exists"):
            run.write(self.path, self.state)
        lock = self.path.with_suffix(".json.lock")
        lock.touch()
        with self.assertRaisesRegex(ValueError, "another writer"):
            run.write(self.path, self.state, expected=0)
        self.assertTrue(lock.exists())

    def test_review_ready_does_not_clear_merge_or_release_hold(self):
        phase = self.state["phases"][0]
        phase["merge"] = {"status": "held", "reason": "Wait for store build"}
        phase["release"] = {"status": "held", "reason": "Store approval", "target": "next"}
        updated = run.reconcile(self.state, self.facts("open"))
        self.assertEqual(updated["phases"][0]["review"], "ready")
        self.assertEqual(updated["phases"][0]["merge"], phase["merge"])
        self.assertEqual(updated["phases"][0]["release"], phase["release"])

    def test_merge_does_not_imply_release_or_change_next_phase(self):
        self.state["phases"][1]["merge"] = {"status": "held", "reason": "User hold for phase 2"}
        updated = run.reconcile(self.state, self.facts())
        self.assertEqual(updated["phases"][0]["merge"]["status"], "merged")
        self.assertEqual(updated["phases"][0]["release"]["status"], "unknown")
        self.assertEqual(updated["phases"][1], self.state["phases"][1])

    def test_head_change_invalidates_commit_specific_evidence(self):
        phase = self.state["phases"][0]
        phase["implementation"] = "verified"
        phase["checks"] = {"commit": "old", "passed": ["tests"], "pending": ["release-only: store validation"]}
        phase["merge"] = {"status": "eligible", "reason": "CI passed"}
        updated = run.reconcile(self.state, self.facts("open"))["phases"][0]
        self.assertEqual(updated["implementation"], "building")
        self.assertEqual(updated["checks"]["passed"], [])
        self.assertEqual(updated["merge"]["status"], "unknown")
        self.assertIn("release-only: store validation", updated["checks"]["pending"])

    def test_old_or_unidentified_observations_are_rejected(self):
        updated = run.reconcile(self.state, self.facts())
        with self.assertRaisesRegex(ValueError, "older"):
            run.reconcile(updated, self.facts(when="2026-11-16T22:00:00Z"))
        facts = self.facts()
        facts["phases"][0]["pr"]["url"] += "2"
        with self.assertRaisesRegex(ValueError, "identity"):
            run.reconcile(updated, facts)

    def test_changed_head_rechecks_gates_even_without_saved_test_commit(self):
        updated = run.reconcile(self.state, self.facts("open"))
        phase = updated["phases"][0]
        phase["review"] = "approved"
        phase["merge"] = {"status": "eligible", "reason": "Reviewed"}
        phase["release"] = {"status": "ready", "reason": "Validated", "target": "next"}
        same = run.reconcile(updated, self.facts("open"))
        self.assertEqual(same["phases"][0]["review"], "approved")
        changed = run.reconcile(updated, self.facts("open", head="new"))["phases"][0]
        self.assertEqual(changed["review"], "ready")
        self.assertEqual(changed["merge"]["status"], "unknown")
        self.assertEqual(changed["release"]["status"], "unknown")

    def test_handoff_requires_predecessor_and_current_plan(self):
        with self.assertRaisesRegex(ValueError, "predecessor not merged"):
            run.handoff(self.state, self.path, 2)
        updated = run.reconcile(self.state, self.facts())
        prompt = run.handoff(updated, self.path, 2)
        self.assertIn("chosen-model", prompt)
        self.assertIn("def", prompt)
        self.assertIn("local only", prompt)
        (self.path.parent / "plan.md").write_text("Changed after approval")
        with self.assertRaisesRegex(ValueError, "plan missing or changed"):
            run.handoff(updated, self.path, 2)

    def test_uncertain_dispatch_cannot_duplicate_chat(self):
        self.state["phases"][0]["handoff"] = {"status": "dispatching", "authorization": "User turn 12",
            "attempt_id": "run-phase1-001", "requested_at": "2026-11-17T22:00:00Z", "target_host": "local", "target_path": "/tmp/checkout"}
        with self.assertRaisesRegex(ValueError, "dispatch uncertain"):
            run.handoff(self.state, self.path, 1)

    def test_missing_authorization_or_merge_evidence_is_invalid(self):
        self.state["phases"][0]["handoff"]["status"] = "dispatching"
        with self.assertRaisesRegex(ValueError, "authorization"):
            run.validate(self.state)
        self.state["phases"][0]["handoff"]["status"] = "none"
        self.state["phases"][0]["merge"]["status"] = "merged"
        self.state["phases"][0]["merge"]["reason"] = "Assumed"
        with self.assertRaisesRegex(ValueError, "observed merged PR"):
            run.validate(self.state)

    def test_refresh_plan_clears_old_commit_and_generates_page(self):
        self.state["plan_commit"] = "old-commit"
        run.write(self.path, self.state)
        (self.path.parent / "plan.md").write_text("Intentionally revised plan")
        candidate = self.path.parent / "candidate.json"
        candidate.write_text(json.dumps(self.state))
        self.assertEqual(run.main(["save", str(self.path), str(candidate), "--expected-revision", "0", "--refresh-plan"]), 0)
        self.assertIsNone(run.load(self.path)["plan_commit"])
        page = self.path.parent / "handoff.json"
        self.assertEqual(run.main(["handoff", str(self.path), "--phase", "1", "--page", str(page)]), 0)
        self.assertEqual(run.load(page)["handoff"]["phase"], 1)

    def test_closed_run_retains_release_monitoring_without_plan(self):
        self.state["monitoring"] = [{"owner_chat": "chat-1", "target": "run-url", "status": "running", "pending": ["health"]}]
        (self.path.parent / "plan.md").unlink()
        run.write(self.path, self.state)
        updated = run.reconcile(run.load(self.path), self.facts())
        run.write(self.path, updated, expected=0)
        self.assertEqual(run.load(self.path)["monitoring"], self.state["monitoring"])

    def drop(self, phase_id=1, reason="Energy is only asked behind Health sleep sync"):
        phase = self.state["phases"][phase_id - 1]
        phase["implementation"] = "dropped"
        phase["dropped_reason"] = reason
        return phase

    def test_dropped_phase_needs_reason_and_keeps_its_history(self):
        phase = self.drop()
        phase["checks"] = {"commit": "abc", "passed": ["tests"], "pending": []}
        self.state["phases"][1]["depends_on"] = []
        run.validate(self.state)
        phase["dropped_reason"] = "  "
        with self.assertRaisesRegex(ValueError, "dropped_reason"):
            run.validate(self.state)
        del phase["dropped_reason"]
        with self.assertRaisesRegex(ValueError, "dropped_reason"):
            run.validate(self.state)

    def test_reason_only_on_dropped_phase(self):
        self.state["phases"][0]["dropped_reason"] = "Changed my mind"
        with self.assertRaisesRegex(ValueError, "not dropped"):
            run.validate(self.state)

    def test_dependent_of_dropped_phase_must_be_re_decided(self):
        self.drop()
        with self.assertRaisesRegex(ValueError, "phase 2: depends on dropped phase 1"):
            run.validate(self.state)
        self.state["phases"][1]["depends_on"] = []
        run.validate(self.state)
        self.state["phases"][1]["depends_on"] = [1]
        self.drop(2, "Needs phase 1")
        self.state["phases"][2]["depends_on"] = []
        run.validate(self.state)

    def test_dropped_phase_cannot_pass_merge_or_release_gates(self):
        phase = self.drop()
        self.state["phases"][1]["depends_on"] = []
        phase["merge"] = {"status": "eligible", "reason": "CI passed"}
        with self.assertRaisesRegex(ValueError, "cannot be eligible or merged"):
            run.validate(self.state)
        phase["merge"] = {"status": "held", "reason": "Dropped in review"}
        phase["release"] = {"status": "ready", "reason": "Validated", "target": "next"}
        with self.assertRaisesRegex(ValueError, "cannot be ready or released"):
            run.validate(self.state)

    def test_reconcile_records_pr_but_never_revives_or_merges_dropped_phase(self):
        phase = self.drop()
        phase["checks"] = {"commit": "old", "passed": ["tests"], "pending": []}
        self.state["phases"][1]["depends_on"] = []
        updated = run.reconcile(self.state, self.facts("merged", head="new"))["phases"][0]
        self.assertEqual(updated["implementation"], "dropped")
        self.assertEqual(updated["pr"]["state"], "merged")
        self.assertEqual(updated["merge"]["status"], "unknown")
        self.assertEqual(updated["checks"], phase["checks"])

    def test_handoff_refuses_dropped_phase_and_starts_its_former_dependent(self):
        self.drop(reason="Energy view dropped")
        self.state["phases"][1]["depends_on"] = []
        with self.assertRaisesRegex(ValueError, "phase 1 was dropped: Energy view dropped"):
            run.handoff(self.state, self.path, 1)
        prompt = run.handoff(self.state, self.path, 2)
        self.assertIn("Build phase 2", prompt)
        self.assertIn("including main", prompt)

    def test_dropped_phase_survives_save_round_trip(self):
        run.write(self.path, self.state)
        self.drop()
        self.state["phases"][1]["depends_on"] = []
        saved = run.write(self.path, self.state, expected=0)
        self.assertEqual(run.load(self.path)["phases"][0]["dropped_reason"], saved["phases"][0]["dropped_reason"])

    def test_validate_succeeds_after_run_closes_without_plan(self):
        run.write(self.path, self.state)
        (self.path.parent / "plan.md").unlink()
        (self.path.parent / "brief.md").write_text("# Run\n\n## Outcome\nClosed.\n")
        self.assertEqual(run.main(["validate", str(self.path)]), 0)

    def test_validate_still_fails_when_plan_missing_on_open_run(self):
        run.write(self.path, self.state)
        (self.path.parent / "plan.md").unlink()
        (self.path.parent / "brief.md").write_text("# Run\n\n## Decisions\nOpen.\n")
        self.assertEqual(run.main(["validate", str(self.path)]), 1)


if __name__ == "__main__":
    unittest.main()

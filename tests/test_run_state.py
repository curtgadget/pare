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

    def test_original_schema_one_without_deployment_fields_round_trips(self):
        phase = self.state["phases"][0]
        release = {"status": "held", "target": "store", "reason": "Awaiting store approval"}
        phase["release"] = release
        saved = run.write(self.path, self.state)
        self.assertEqual(run.main(["validate", str(self.path)]), 0)
        self.assertEqual(run.load(self.path), saved)
        updated = run.reconcile(saved, self.facts())
        round_trip = run.write(self.path, updated, expected=saved["revision"])
        self.assertEqual(run.load(self.path), round_trip)
        self.assertEqual(round_trip["schema_version"], 1)
        self.assertEqual(round_trip["phases"][0]["release"], release)

    def deployment(self, automatic=False):
        phase = self.state["phases"][0]
        phase["implementation"] = "verified"
        phase["checks"] = {"commit": "abc", "passed": ["Local rehearsal as owner"], "pending": []}
        phase["review"] = "ready"
        phase["release"] = {
            "status": "held", "reason": "Check managed operator", "target": "managed-prod",
            "deploys_on_merge": automatic,
            "capabilities": [{"name": "switch identity", "identity": "operator", "artifact": "abc"}],
        }
        return phase

    def attest(self, phase):
        release = phase["release"]
        for item in release["capabilities"]:
            item["evidence"] = {**item, "target": release["target"], "verified": True, "ref": "provider/check/7"}
        release.update(status="ready", reason="Target checks passed")

    def test_owner_rehearsal_allows_review_and_separate_merge_but_cannot_clear_release(self):
        phase = self.deployment()
        phase["merge"] = {"status": "eligible", "reason": "Separate release"}
        run.validate(self.state)
        for status in ("ready", "released"):
            phase["release"]["status"] = status
            with self.assertRaisesRegex(ValueError, "target evidence for switch identity"):
                run.validate(self.state)
        self.attest(phase)
        run.validate(self.state)
        phase["release"]["status"] = "released"
        run.validate(self.state)

    def test_evidence_must_be_positive_and_match_every_assumption(self):
        phase = self.deployment()
        self.attest(phase)
        item = phase["release"]["capabilities"][0]
        proof = item["evidence"].copy()
        for key, wrong in (("identity", "owner"), ("target", "local"), ("artifact", "old"),
                           ("name", "connect"), ("verified", False), ("verified", 1), ("ref", " ")):
            with self.subTest(key=key):
                item["evidence"] = {**proof, key: wrong}
                with self.assertRaisesRegex(ValueError, "evidence"):
                    run.validate(self.state)
                del item["evidence"][key]
                with self.assertRaisesRegex(ValueError, "evidence"):
                    run.validate(self.state)

    def test_auto_deploy_holds_eligibility_but_records_an_observed_merge(self):
        phase = self.deployment(automatic=True)
        phase["merge"] = {"status": "eligible", "reason": "CI passed"}
        with self.assertRaisesRegex(ValueError, "target evidence"):
            run.validate(self.state)
        phase["merge"]["status"] = "held"
        merged = run.reconcile(self.state, self.facts())["phases"][0]
        self.assertEqual(merged["merge"]["status"], "merged")
        self.assertEqual(merged["release"]["status"], "held")
        self.attest(phase)
        phase["merge"]["status"] = "eligible"
        run.validate(self.state)
        phase["release"]["status"] = "held"
        with self.assertRaisesRegex(ValueError, "requires release readiness"):
            run.validate(self.state)

    def test_stale_commit_cannot_be_saved_as_ready_between_reconciliations(self):
        phase = self.deployment()
        self.attest(phase)
        run.write(self.path, self.state)
        phase["checks"]["commit"] = "new"
        with self.assertRaisesRegex(ValueError, "target evidence"):
            run.write(self.path, self.state, expected=0)
        phase["checks"]["commit"] = "abc"
        phase["pr"] = self.facts("open", head="new")["phases"][0]["pr"]
        with self.assertRaisesRegex(ValueError, "target evidence"):
            run.write(self.path, self.state, expected=0)
        self.assertEqual(run.load(self.path)["revision"], 0)

    def test_matching_proof_cannot_redefine_approved_requirements(self):
        self.deployment(automatic=True)
        run.write(self.path, self.state)
        for field in ("identity", "target", "artifact_kind"):
            with self.subTest(field=field):
                candidate = copy.deepcopy(self.state)
                phase = candidate["phases"][0]
                release = phase["release"]
                item = release["capabilities"][0]
                if field == "identity":
                    item["identity"] = "owner"
                elif field == "target":
                    release["target"] = "local"
                else:
                    phase["checks"]["commit"] = "new"
                    item.update(artifact_kind="build", artifact="old-build")
                self.attest(phase)
                phase["merge"] = {"status": "eligible", "reason": "Target checks passed"}
                run.validate(candidate)
                with self.assertRaisesRegex(ValueError, field + ".*revised plan"):
                    run.write(self.path, candidate, expected=0)
                self.assertEqual(run.load(self.path), self.state)

    def test_unknowns_can_be_filled_once_and_artifacts_can_advance(self):
        phase = self.deployment()
        release = phase["release"]
        item = release["capabilities"][0]
        release["target"] = item["identity"] = ""
        run.write(self.path, self.state)
        release["target"] = "managed-prod"
        item["identity"] = "operator"
        run.write(self.path, self.state, expected=0)
        for obj, key in ((item, "identity"), (release, "target")):
            original = obj[key]
            obj[key] = ""
            with self.assertRaisesRegex(ValueError, "revised plan"):
                run.write(self.path, self.state, expected=1)
            obj[key] = original
        item["artifact_kind"] = "commit"
        phase["checks"]["commit"] = item["artifact"] = "next"
        self.attest(phase)
        run.write(self.path, self.state, expected=1)

    def test_build_kind_cannot_revert_to_implicit_commit_or_use_a_fabricated_plan_hash(self):
        phase = self.deployment()
        item = phase["release"]["capabilities"][0]
        item["artifact_kind"] = "build"
        run.write(self.path, self.state)
        del item["artifact_kind"]
        with self.assertRaisesRegex(ValueError, "artifact_kind.*revised plan"):
            run.write(self.path, self.state, expected=0)
        self.state["plan_sha256"] = "1" * 64
        with self.assertRaisesRegex(ValueError, "match the revised plan"):
            run.write(self.path, self.state, expected=0)

    def test_merge_warning_is_recorded_once_and_reaches_handoff_until_cleared(self):
        self.deployment(automatic=True)
        merged = run.reconcile(self.state, self.facts())
        repeated = run.reconcile(merged, self.facts())
        phase = repeated["phases"][0]
        warning = "Phase 1 merged without confirmed release readiness"
        self.assertEqual(phase["merge"]["reason"].count(warning), 1)
        self.assertIn("switch identity", phase["merge"]["reason"])
        self.assertEqual(phase["release"]["reason"], "Check managed operator")
        run.write(self.path, repeated)
        page = self.path.parent / "handoff.json"
        self.assertEqual(run.main(["handoff", str(self.path), "--phase", "2", "--page", str(page)]), 0)
        card = run.load(page)["handoff"]
        for text in (card["release"], card["prompt"]):
            self.assertIn(warning, text)
            self.assertIn("managed-prod", text)
            self.assertIn("switch identity", text)
        self.attest(phase)
        cleared = run.reconcile(repeated, self.facts())
        self.assertNotIn(warning, run.handoff(cleared, self.path, 2))
        self.assertIn(warning, cleared["phases"][0]["merge"]["reason"])

    def test_phase_three_still_warns_about_phase_one_until_release_ready(self):
        self.deployment(automatic=True)
        merged = run.reconcile(self.state, self.facts())
        second = self.facts(head="second")
        second["phases"][0]["id"] = 2
        second["phases"][0]["pr"].update(url="https://github.com/example/repo/pull/2", merge_commit="ghi")
        merged = run.reconcile(merged, second)
        third = merged["phases"][2]
        self.assertEqual(third["depends_on"], [2])
        warning = "Phase 1 merged without confirmed release readiness"
        self.assertIn(warning, run.handoff(merged, self.path, 3))
        self.assertIn(warning, run.handoff_release(merged, third))
        self.attest(merged["phases"][0])
        self.assertNotIn(warning, run.handoff(merged, self.path, 3))
        self.assertNotIn(warning, run.handoff_release(merged, third))

    def test_separate_release_hold_does_not_warn_of_bypassed_merge(self):
        self.deployment()
        merged = run.reconcile(self.state, self.facts())
        self.assertNotIn("without confirmed", merged["phases"][0]["merge"]["reason"])
        self.assertNotIn("without confirmed", run.handoff(merged, self.path, 2))

    def test_released_artifact_is_history_when_pr_changes(self):
        phase = self.deployment()
        self.attest(phase)
        phase["release"]["status"] = "released"
        changed = run.reconcile(self.state, self.facts("merged", head="new"))
        self.assertEqual(changed["phases"][0]["release"], phase["release"])

    def test_changed_head_requires_only_affected_artifact_to_be_rechecked(self):
        phase = self.deployment(automatic=True)
        phase["release"]["capabilities"].append({"name": "sign", "identity": "ci",
                                                "artifact_kind": "build", "artifact": "digest-7"})
        self.attest(phase)
        phase["merge"] = {"status": "eligible", "reason": "CI and target passed"}
        same = run.reconcile(self.state, self.facts("open"))
        self.assertEqual(same["phases"][0]["release"], phase["release"])
        updated = run.reconcile(same, self.facts("open", head="new"))
        changed = updated["phases"][0]
        release = changed["release"]
        self.assertEqual(changed["merge"]["status"], "unknown")
        self.assertEqual(release["status"], "unknown")
        first, second = release["capabilities"]
        self.assertNotIn("evidence", first)
        self.assertEqual(second, phase["release"]["capabilities"][1])
        release["status"] = "ready"
        with self.assertRaisesRegex(ValueError, "switch identity"):
            run.validate(updated)
        first["artifact"] = "new"
        changed["checks"]["commit"] = "new"
        first["evidence"] = {**first, "target": release["target"], "verified": True, "ref": "provider/check/8"}
        run.validate(updated)
        second["identity"] = "other-ci"
        with self.assertRaisesRegex(ValueError, "target evidence for sign"):
            run.validate(updated)

    def test_incomplete_declarations_cannot_skip_gate(self):
        for patch in ({"deploys_on_merge": 1}, {"capabilities": []}, {"capabilities": [None]},
                      {"capabilities": [{"name": "connect"}]}, {"capabilities": None}):
            self.deployment()["release"].update(patch)
            with self.assertRaises(ValueError):
                run.validate(self.state)
        phase = self.deployment()
        phase["release"]["capabilities"][0]["identity"] = ""
        run.validate(self.state)
        self.attest(phase)
        with self.assertRaisesRegex(ValueError, "target evidence"):
            run.validate(self.state)

    def test_save_cannot_lose_a_requirement_by_replacing_release(self):
        phase = self.deployment(automatic=True)
        run.write(self.path, self.state)
        phase["release"]["deploys_on_merge"] = False
        with self.assertRaisesRegex(ValueError, "revised plan"):
            run.write(self.path, self.state, expected=0)
        phase["release"] = {"status": "ready", "target": "managed-prod", "reason": "CI passed"}
        with self.assertRaisesRegex(ValueError, "revised plan"):
            run.write(self.path, self.state, expected=0)
        self.assertEqual(run.load(self.path)["revision"], 0)
        candidate = self.path.parent / "candidate.json"
        candidate.write_text(json.dumps({**self.state, "plan_sha256": "1" * 64}))
        self.assertEqual(run.main(["save", str(self.path), str(candidate), "--expected-revision", "0"]), 1)
        (self.path.parent / "plan.md").write_text("Approved replacement without deployment")
        candidate.write_text(json.dumps(self.state))
        self.assertEqual(run.main(["save", str(self.path), str(candidate), "--expected-revision", "0",
                                   "--refresh-plan"]), 0)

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

    def test_finish_after_blank_header_lines_reaches_both_handoff_forms(self):
        plan = self.path.with_name("plan.md")
        finish = "Finish: Known fixes only · no tester or walkthrough clock."
        for index, (before, after) in enumerate((("", "\n"), ("\n", "\n"), (" \t\r\n", " \t\r\n\r\n"))):
            with self.subTest(before=before, after=after):
                plan.write_bytes(f"# Plan\n{before}Brief: ./brief.md\n{after}{finish}\r\n\n## Phase 1\n".encode())
                self.state["plan_sha256"] = run.digest(plan)
                prompt = run.handoff(self.state, self.path, 1)
                self.assertEqual(prompt.splitlines()[1], finish)
                state_path = plan.with_name(f"state-{index}.json")
                run.write(state_path, self.state)
                page = plan.with_name("handoff.json")
                self.assertEqual(run.main(["handoff", str(state_path), "--phase", "1", "--page", str(page)]), 0)
                self.assertEqual(run.load(page)["handoff"]["prompt"], prompt.replace(str(self.path), str(state_path)))

    def test_legacy_handoff_ignores_finish_text_outside_the_header(self):
        plan = self.path.parent / "plan.md"
        plan.write_text("# Plan\nBrief: ./brief.md\n\n## Phase 1\nFinish: Old prose\n")
        self.state["plan_sha256"] = run.digest(plan)
        prompt = run.handoff(self.state, self.path, 1)
        self.assertEqual(prompt, (
            f"Build phase 1 of {plan.resolve()}.\n"
            f"Read {self.path.resolve()} and reconcile live PR facts first; "
            f"plan SHA-256 {self.state['plan_sha256']}. Repository: example/repo; base: main including main.\n"
            "Build model: chosen-model. Confirm this exact plan is accessible in the target checkout; "
            "plan commit: local only—transfer the run files before starting.\n"
            "Build only. Merge: unknown (not evaluated). Release: unknown (not recorded). "
            "Read the ledger for monitoring ownership and scoped user decisions; "
            "creation does not authorize merging or release."
        ))

    def test_skip_refreshes_both_handoff_forms_and_keeps_deployment_requirements(self):
        plan = self.path.parent / "plan.md"
        phase = self.deployment(automatic=True)
        closing = self.state["phases"][2]
        closing["depends_on"] = [1]
        closing["checks"]["pending"] = ["Required checks", "Fix verified login issue"]
        self.state["monitoring"] = [{
            "owner_chat": "watcher", "target": "managed-prod", "status": "running", "pending": ["rollout"],
        }]
        plan.write_text("# Plan\nBrief: ./brief.md\nFinish: Focused walkthrough and fixes.\n")
        self.state["plan_sha256"] = run.digest(plan)
        self.state["plan_commit"] = "approved-plan"
        saved = run.write(self.path, run.reconcile(self.state, self.facts()))
        self.assertIn("Finish: Focused walkthrough and fixes.", run.handoff(saved, self.path, 3))

        new_finish = "Finish: Focused walkthrough and fixes · Walkthrough skipped. Fix verified login issue."
        plan.write_text(f"# Plan\nBrief: ./brief.md\n{new_finish}\n")
        with self.assertRaisesRegex(ValueError, "plan missing or changed"):
            run.handoff(saved, self.path, 3)

        candidate = self.path.with_name("candidate.json")
        saved["decisions"].append({
            "source": "Tester owner's user instruction",
            "decision": "Skip the walkthrough and keep the known fixes.",
            "phases": [3],
        })
        candidate.write_text(json.dumps(saved))
        self.assertEqual(run.main(["save", str(self.path), str(candidate), "--expected-revision", "0",
                                   "--refresh-plan"]), 0)
        updated = run.load(self.path)
        prompt = run.handoff(updated, self.path, 3)
        page = self.path.with_name("handoff.json")
        self.assertEqual(run.main(["handoff", str(self.path), "--phase", "3", "--page", str(page)]), 0)
        self.assertEqual(run.load(page)["handoff"]["prompt"], prompt)
        self.assertEqual(prompt.splitlines()[1], new_finish)
        self.assertIn("Phase 1 merged without confirmed release readiness", prompt)
        self.assertEqual(updated["phases"][0]["release"], phase["release"])
        self.assertEqual(updated["phases"][2], closing)
        self.assertEqual(updated["monitoring"], self.state["monitoring"])
        self.assertIsNone(updated["plan_commit"])
        self.assertEqual(updated["phases"][0]["release"]["status"], "held")
        updated["phases"][0]["release"]["status"] = "ready"
        with self.assertRaisesRegex(ValueError, "missing matching target evidence for switch identity"):
            run.validate(updated)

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
        phase = self.deployment()
        (self.path.parent / "plan.md").unlink()
        run.write(self.path, self.state)
        updated = run.reconcile(run.load(self.path), self.facts())
        run.write(self.path, updated, expected=0)
        self.assertEqual(run.load(self.path)["monitoring"], self.state["monitoring"])
        self.assertEqual(run.load(self.path)["phases"][0]["release"], phase["release"])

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

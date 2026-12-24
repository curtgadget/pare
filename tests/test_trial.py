"""Regressions in the written instructions. Live trial checks run separately."""

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def instructions(path):
    return " ".join((ROOT / path).read_text(encoding="utf-8").split())


CALLER = instructions("skills/trial/SKILL.md")
TESTER = instructions("shared/trial-contract.md")
RULES = instructions("shared/rules.md")
REVIEW = instructions("skills/check/SKILL.md")
LOOK = instructions("skills/look/SKILL.md")
PLAN = instructions("skills/plan/SKILL.md")
BUILD = instructions("skills/build/SKILL.md")


class VerificationTests(unittest.TestCase):
    def test_product_specific_source_reaches_fresh_builders(self):
        for source in ("package", "repository root", "VERIFY.md", "scripts",
                       ".agents/skills", ".claude/skills", "`verify`", "`run-<name>`"):
            self.assertIn(source, LOOK)
        self.assertIn("one authoritative tracked source per product", LOOK)
        self.assertIn("ignored or local-only", LOOK)
        phase, trial = PLAN.split("## Trial brief")
        self.assertIn("repo-relative setup path", phase)
        self.assertIn("known safe steps inline", phase)
        self.assertIn("tuning phase's Verify entry", trial)
        self.assertIn("safe setup steps inline if omitted", trial)
        self.assertIn("Omit this section on both shorter routes", trial)
        self.assertIn("Use the phase's Verify entry", BUILD)
        self.assertIn("prove a fallback or report the gap", BUILD)

    def test_only_the_closing_pr_persists_reusable_setup_before_review(self):
        handoff = BUILD.index("Pass newly proven setup steps")
        close = BUILD.index("**In the closing PR**", handoff)
        review = BUILD.index("**Review the phase diff.**", close)
        self.assertIn("Never record secrets, personal paths or unverified commands",
                      BUILD[handoff:close])
        for guard in ("documentation-only runs", "reported by merged phases",
                      "outside the run folder", "Correct proven errors",
                      "only when no suitable source exists", "never force-add",
                      "a real action and expected result", "Never restart a walkthrough"):
            self.assertIn(guard, BUILD[close:review])

    def test_setup_stays_with_the_caller_inside_one_deadline(self):
        setup = CALLER.index("product's Verify entry yourself")
        self.assertLess(CALLER.index("start one clock before any optional setup"), setup)
        self.assertLess(CALLER.index("Check driver access first"), setup)
        spawn = CALLER.index("Spawn one fresh")
        self.assertIn("within the same deadline or stop as incomplete", CALLER[setup:spawn])
        launch = CALLER.index("Start any server or device yourself", setup)
        self.assertIn("or use inline launch steps", CALLER[setup:launch])
        self.assertIn("merged phase PRs for proven setup corrections", CALLER[setup:launch])
        self.assertIn("working command and driver inline", CALLER[spawn:])
        self.assertIn("necessary non-secret inputs", CALLER[spawn:])
        self.assertIn("input files outside the checkout", CALLER[spawn:])
        self.assertIn("No setup file, credentials", CALLER[spawn:])
        self.assertIn("Never open verification instructions", TESTER)
        self.assertIn("Never reads source code, repository docs", TESTER)


class TrialContractTests(unittest.TestCase):
    def test_setup_can_exhaust_the_clock_before_dispatch(self):
        start = CALLER.index("start one clock before any optional setup")
        driver = CALLER.index("Check driver access first")
        spawn = CALLER.index("Spawn one fresh")
        self.assertLess(start, driver)
        self.assertLess(driver, spawn)
        self.assertIn("immediately on a stop, even in setup", CALLER[start:driver])
        self.assertIn("required driver or fresh tester is missing, stop as incomplete",
                      CALLER[driver:spawn])
        self.assertIn("including setup failure", CALLER)

    def test_primary_device_sets_one_limit(self):
        for text in (RULES, CALLER):
            self.assertIn("browser or CLI 5 minutes, simulator 20 minutes", text)
            self.assertIn("override", text)
        self.assertIn("Never reset it for the tester, a retry or another device", CALLER)
        self.assertIn("absolute UTC deadline and remaining seconds", CALLER)
        self.assertIn("absolute UTC deadline and remaining seconds", TESTER)
        self.assertIn("All devices share the same deadline", TESTER)
        self.assertIn("riskiest path first", TESTER)

    def test_waits_and_stall_limits_apply_to_both_roles(self):
        for text in (CALLER, TESTER):
            self.assertIn("before each action and after each return", text)
            self.assertIn("by time left", text)
            self.assertIn("90 seconds without progress", text)
            self.assertIn("first skip, deadline", text)
            self.assertIn("5–10 minutes or 2–3 failed waits", text)

    def test_skip_before_and_during(self):
        early = CALLER.split("start one clock", 1)[0]
        self.assertIn("Walkthrough skipped.", early)
        self.assertIn("without starting a clock or tester", early)
        self.assertIn("Walkthrough incomplete · {reason}. Checked {covered}. "
                      "Still untested · {remaining}.", CALLER)
        self.assertIn("request a partial return with no more testing", CALLER)
        self.assertIn("partial return, start no more work", TESTER)
        self.assertIn("Verdict: could not run", TESTER)
        self.assertIn("No second tester, substitute walkthrough or restart", CALLER)

    def test_blocked_action_and_late_success(self):
        self.assertIn("Interrupt safely when supported", CALLER)
        self.assertIn("Stop requested. Waiting for the current action to return.", CALLER)
        self.assertIn("actual overrun", CALLER)
        self.assertIn("Discard any late pass", CALLER)
        self.assertIn("Never turn a late success into a pass", TESTER)
        self.assertIn("Keep the cold verdict unchanged", CALLER)

    def test_partial_findings_survive_for_separate_verification(self):
        self.assertIn("send short updates to the caller", TESTER)
        self.assertIn("Keep findings even on interruption", TESTER)
        self.assertIn("completed observations and all findings received", CALLER)
        for text in (CALLER, TESTER):
            self.assertIn("without a checkpoint unknown", text)
        self.assertIn("Verify findings separately, even after a stop", CALLER)
        self.assertIn("Fixes and mandatory checks are outside", CALLER)
        self.assertIn("in chat without editing code", CALLER)
        self.assertNotIn("Follow up any item", CALLER)

    def test_tester_override_and_fallback_do_not_change_plan_review(self):
        choices = CALLER.split("first available tester model", 1)[1].split(
            "Check availability", 1)[0]
        self.assertRegex(choices, r"Pare trial model.*Pare reviewer model.*"
                                  r"strongest from .*Pare models.*session's model")
        self.assertIn("{requested} is unavailable. The tester used {actual}.", CALLER)
        self.assertIn("Model for the fresh tester only", RULES)
        self.assertIn("Pare reviewer model", REVIEW)
        self.assertNotIn("Pare trial model", REVIEW)
        self.assertIn("Leave reasoning effort under the person's control", RULES)

    def test_changing_default_needs_a_controlled_comparison(self):
        for condition in ("identical frozen tasks", "clean controls", "state error",
                          "extreme device or text sizing", "no missed known blockers",
                          "equal or better detection", "no added false alarms",
                          "measured cost improvement"):
            self.assertIn(condition, RULES)

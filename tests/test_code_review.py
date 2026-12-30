"""Guard the written review contract. See docs/codex-validation.md for live cases."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def instructions(path):
    return " ".join((ROOT / path).read_text(encoding="utf-8").split())


BUILD = instructions("skills/build/SKILL.md")
REVIEW = BUILD.split("8. **Review the phase diff.**")[1].split("9. Report")[0]


class PhaseReviewTests(unittest.TestCase):
    def test_project_review_precedes_optional_routes(self):
        self.assertIn("| `Pare code review` |", instructions("shared/rules.md"))
        self.assertIn("Pare code review: off", REVIEW)
        self.assertIn("Keep project requirements on every route", REVIEW)
        self.assertIn("without starting another", REVIEW)
        self.assertIn("skipped, stale or missing", REVIEW)
        order = [REVIEW.index(term) for term in (
            "completed independent project review", "thorough pass", "even one line",
            "skip documentation-only or purely mechanical", "lightweight pass")]
        self.assertEqual(order, sorted(order))

    def test_fresh_reader_and_limited_follow_up(self):
        self.assertIn("one fresh read-only subagent without conversation history", REVIEW)
        self.assertIn("shared/code-review.md", REVIEW)
        contract = instructions("shared/code-review.md")
        self.assertIn("git diff BASE...HEAD", contract)
        self.assertIn("git diff REVIEWED_HEAD HEAD", contract)
        self.assertIn("Never edit, post, approve or merge", contract)
        self.assertIn("Mark incomplete", contract)
        self.assertIn("follow-up diff once", REVIEW)
        self.assertIn("skipped (why), off, pending, incomplete and unavailable", REVIEW)

    def test_home_checks_live_review_before_offer_and_merge(self):
        home = instructions("shared/handing-on.md")
        self.assertIn("Hold the merge offer for any open regression", REVIEW)
        self.assertIn("Before offering and again before merging, check the live base and head", home)
        self.assertIn("required project approvals and CI separately", home)
        self.assertIn("confirmed regression from this phase", home)
        self.assertIn("Never carry approval forward", home)
        self.assertIn("review hold", instructions("skills/status/SKILL.md"))

    def test_review_setting_survives_a_fresh_phase(self):
        plan = instructions("skills/plan/SKILL.md")
        self.assertIn("starting message sets `Pare code review`", plan)
        self.assertIn("plan header after Shipping", plan)
        self.assertIn("header as the run message's setting", BUILD)

    def test_early_pr_and_retargeting_cannot_bypass_review(self):
        home = instructions("shared/handing-on.md")
        self.assertIn("missing or pending Build result", home)
        self.assertIn("match the target branch, merge base and head", home)
        contract = instructions("shared/code-review.md")
        self.assertIn("reviewed head is an ancestor", contract)
        self.assertIn("Otherwise compare the full current PR diff", contract)

    def test_reviewer_without_git_gets_a_saved_diff_or_reports_a_gap(self):
        self.assertIn("can run `git diff`", REVIEW)
        self.assertIn("save the full diff outside the repository", REVIEW)
        self.assertIn("Return incomplete if it is missing, unreadable or not for the supplied commits", instructions("shared/code-review.md"))

    def test_cleanup_waits_for_review_decisions_and_gets_checked(self):
        self.assertIn("Keep `plan.md` until review decisions are settled", REVIEW)
        self.assertIn("follow-up diff once, including cleanup", REVIEW)

    def test_accounting_is_only_for_the_coordinator(self):
        rules = instructions("shared/rules.md")
        self.assertIn("shared/coordinator.md", rules)
        self.assertIn("including children", rules)
        self.assertIn("Never discover logs", rules)
        self.assertNotIn("count(request)", rules)
        self.assertIn("count(request)", instructions("shared/coordinator.md"))
        self.assertNotIn("shared/coordinator.md", BUILD)

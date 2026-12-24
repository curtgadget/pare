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

    def test_accounting_is_only_for_the_coordinator(self):
        rules = instructions("shared/rules.md")
        self.assertIn("shared/coordinator.md", rules)
        self.assertIn("including children", rules)
        self.assertIn("Never discover logs", rules)
        self.assertNotIn("count(request)", rules)
        self.assertIn("count(request)", instructions("shared/coordinator.md"))
        self.assertNotIn("shared/coordinator.md", BUILD)

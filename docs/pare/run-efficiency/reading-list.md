# Pare 0.14.0 · Run efficiency

Base for this run is `main` at `cb206ec` (0.13.0, PR #17). Keep the whole change, including its handoff warnings, in every delivery path. The last published GitHub release, v0.12.0, is older than the base.

## How a user chooses and changes the finish

- `docs/pare/blind-review/brief.md` — why the single independent trial and the final tuning list were originally combined.
- `skills/decide/SKILL.md` 28–42, 115–135 — default under “Decided for you” and what reopening it does.
- `templates/page.js` 152–161, 194–238, 315–363 — preview phases, radio options, reopening, restored answers and submission.
- `scripts/build_page.py` 71–110, 174–212, 248–326 — constraints on choices, issue coverage and preview data.
- `shared/surfaces.md` — shared template, file and chat fallback, and the difference between saved and submitted choices.
- `skills/plan/SKILL.md` 29–40, 69–75, 154 onward — dependencies, trial scope and where reactions accumulate.
- `skills/preview/SKILL.md` 32–53 — where each phase's model, scope and release conditions must be visible.
- `skills/build/SKILL.md` 39–55, 66–129 — optional trial, mandatory acceptance, handling changed plans and closing the final phase.
- `skills/status/SKILL.md` — how unfinished checks and pending work are shown to the user.

## Work, time and evidence

- `skills/start/SKILL.md` 15–38 — invocation, new runs and where timing begins.

- `skills/trial/SKILL.md` 33–101 — setup, driver, cold context, model selection, stall limits and verification.
- `shared/trial-contract.md` 7–35, 55–70 — scope of a single attempt, evidence and incomplete coverage.
- `shared/rules.md` 43–55, 74–103, 113–145 — budgets, settings, sensitive material and what survives closure.
- `docs/harnesses.md` 195–211 — the cheaper-model experiment covered building and planning, without a live browser trial.
- `docs/runs.md` — older trial delays, false starts, and the reason for one pass.
- `shared/handing-on.md` 8–34, 60–75 — parallel work, owner decisions and merge checks.
- `shared/codex.md` 119–175, 225–241 — required deployment evidence, monitoring ownership and holds after closure.
- `scripts/run_state.py` 34–107, 121–174, 215–341, 385–395 — schema 1, dropped work, approved requirements, changed heads, warnings and handoffs. No usage counters at initialization.

## Compatibility and delivery

- `CHANGELOG.md` 6–37 — unreleased deployment checks, phase handoffs and the original trial feature.
- `skills/check/SKILL.md` 19–51, 62–65 — reviewer model and required release evidence are independent of the tester.
- `tests/test_run_state.py` 93–253, 374–459 — preserve matching proof, changed artifacts, warnings, monitoring, dropped phases and closed runs.
- `tests/test_pages.py`, `tests/browser.cjs` — shared rendering, restored state, submissions and package coverage.
- `scripts/pack.py` 16–22, 40–52 and `adapters/opencode/install.py` 25–28, 83–102 — packaged files, version agreement and installed shared resources. Never save measurements inside bundled folders.
- `.github/workflows/compatibility.yml` — current Python, JavaScript and browser checks on pull requests and main.
- `plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` — versioned manifests. `.github/ISSUE_TEMPLATE/bug.yml` 5–38 — keep how Pare was used and who reviewed the result.
- `docs/harnesses.md` 46–109, 135–186 — host installation, isolated adapter configuration and local checkout routes.
- `docs/guide.md` 51–105, 176–188 and `README.md` — user-facing defaults, model guidance, settings and deployment checks.

## Evidence from December 11–17

The local review covered six Codex runs, three Claude Code runs and one Antigravity run with independent attempts. Five led directly to fixes. One uncovered two deferred issues. One passed its tested path. Three were incomplete, including one followed by a separate reproduction. A broad mobile trial found two layout defects at device and text-size extremes.

Median elapsed tester time was 2.8 minutes in Codex and 15.6 in Claude Code. Tester shares of input plus output excluding cache reads were 1.0% and 4.6% respectively. Whole final phases accounted for 4.4% and 11.4%. The tester overlaps other work. Neither duration nor tokens equal guaranteed savings or dollars. The review required separate host logs, deduplication and judgment about phase boundaries. Pare did not collect these figures.

Codex records used `token_usage_record` with `payload.response_id`, `turn_id`, `model` and `usage`. Claude Code assistant messages used `message.id`, `message.model` and `message.usage`. Cache creation contributes to Claude input. Cache reads are separate. Treat these formats as observations, verify them again on authorized fresh sessions and report gaps for unfamiliar formats.

The ten runs are a convenience sample with several related efforts. Keep transcripts, per-project measurements and user-specific paths out of distributed files.

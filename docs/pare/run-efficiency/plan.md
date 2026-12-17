# Plan: Pare 0.14.0 · Choose how a run finishes
Brief: ./brief.md

Finish: Focused walkthrough and fixes · one browser attempt on the finish choice, including a changed selection · 5 minutes total with setup · gpt-6.3-astra tester · other devices left out. Required checks and fixes run separately.

Shipping: One integration branch, `codex/pare-0.14.0` in `curtgadget/pare`. On build approval start it at `cb206eccef2d13d72fabbc2e036818067582e27b` (complete unreleased 0.13.0). Verify ancestry and reconcile later main changes without replacing work. Use separate `codex/` phase branches and one PR each into integration. Take the approved plan files with phase 1 if saving is selected. Otherwise transfer the exact plan privately.

- **Dependencies.** Set the ledger base to integration and save the table’s dependencies explicitly before any dispatch. Check every prerequisite merge is in the target checkout, including both 2 and 3 in either order for phase 4. Use integration as the source of the plan until main catches up. Only start dependents after confirming merges on the host.
- **Parallel work.** For 2 and 3, the coordinating session serializes run record updates. Before the second merges, bring in the first, reapply only this phase’s facts to the latest record with revision checks and rerun affected checks.
- **Privacy.** Only stage this run’s reviewed files. Keep machine paths, host and chat IDs local. Carry the validated ledger across branches with relative paths and opaque local references in the tracked copy. Reconnect to actual sessions privately before any handoff, and pause on an unresolved reference. Inspect staged content before sharing.
- **Reactions.** Collect reactions by phase and location on “Tuning: run-efficiency” on GitHub when authorized. Until then use the Tuning list below, refreshing the ledger’s plan hash when that list changes.

- **Work accepted** when the phase checks below pass. **Ready for review** when the PR includes evidence, failed or pending checks and holds. **Merge eligible** requires current-head CI, independent approval on that head, resolved feedback and no conflicts. Ian handles non-main merges. Never infer permission from eligibility. See `.github/workflows/compatibility.yml:1–24` and `shared/handing-on.md:60–100`.
- **Before main** require one real end-to-end run with the assembled branch and record its commit and outcome on the integration PR. Recheck affected paths after changes. Require the same checks and Ian’s approval for main. This combined branch trial is **not done here before**. No automatic deployment on phase merge. Keep merging and publishing separate. Follow `docs/harnesses.md:88–109` for local packaging and verification.
- **Release held** for phase 5. A developer shell can have broader file access than an installed plugin. Target `macOS local installs`. Operations `count Codex usage` and `count Claude Code usage`, respectively as `Codex desktop user` and `Claude Code user`, each on its exact installed 0.14.0 candidate (immutable build digest per host). With specific permission, the operator of each host runs a disposable same-user chat, counts just that chat and checks the totals against its usage events, then verifies a denied read reveals nothing. Cite redacted results with role, operation, target and digest. Record both in the ledger as build evidence, initially missing. Retest any replaced artifact. A missing result keeps release held, and holds merge too if it deploys. Publishing always needs separate authorization (`shared/codex.md:118–175`).
- Bundled changes in phases 1–5 and any tuning fixes are **not tried since this change** on Claude Code, Codex/ChatGPT, OpenCode or Antigravity. Record each route separately. Protect all 0.13.0 behavior and release notes throughout (`CHANGELOG.md:6–15`). Use phase models below unless explicitly overridden. Effort remains the user’s setting.

## Phases at a glance

| # | What people get | Depends on | Alongside | Model |
| --- | --- | --- | --- | --- |
| 1 | One time limit and a stop request | none | none | strongest (gpt-6.3-astra) |
| 2 | Three ways to finish | 1 | 3 | middle (gpt-6.2-sol) |
| 3 | A private token count | 1 | 2 | middle (gpt-6.2-sol) |
| 4 | A run summary and fewer repeated checks | 2, 3 | none | strongest (gpt-6.3-astra) |
| 5 | A compatible 0.14.0 candidate | 4 | none | middle (gpt-6.2-sol) |
| 6 | Tuning | 1, 2, 3, 4, 5 | none | strongest (gpt-6.3-astra) |

## Phase 1: One time limit and a stop request

- Changes:
  - The caller starts one elapsed clock before optional setup. Set an absolute deadline for the primary task (browser or CLI 5 minutes, simulator 20, user override in minutes). Pass the remaining time and deadline inline. Setup, the tester and extra devices all draw from it. Check driver access first. Try the riskiest path first.
  - Check time before each action and after each return. Limit waits to time left. After 90 seconds without progress check for a blocker. Stop on the first of a skip, deadline or existing stall cutoff. Have the tester send short coverage and finding updates as it goes where supported. Request a partial return within time left, without more testing. Interrupt safely if supported. Otherwise report pending cancellation, stop dispatching and discard any late pass. State actual overrun if a host blocks. No second tester or substitute walkthrough.
  - “Skip the walkthrough” before setup records skipped. After starting, report incomplete, why, what ran and what remains, even for setup failure. Keep findings received and verify each separately. Mark work without a checkpoint unknown. The cold verdict stays “could not run” on interruption. Fixes and mandatory checks run separately. Standalone trial stays read-only.
  - Add `Pare trial model`. Resolve it before reviewer model, strongest or same-session fallback. Disclose unavailable overrides and actual selection. Preserve reviewer settings. Before any future default switch, compare identical frozen tasks, known defects and clean controls on both models outside real runs. Include a state error and extreme device or text sizing. Require no missed known blockers, equal or better detection, no added false alarms and measured cost improvement.
- Files: change `skills/trial/SKILL.md` for caller timing, cancellation and model choice, `shared/trial-contract.md` for tester timing and partial results, `shared/rules.md` for defaults. New `tests/test_trial.py` for contract regressions. Include approved run files with this PR.
- Relies on: `skills/trial/SKILL.md:33–111` preflight, one cold attempt and reproduction, `shared/trial-contract.md:7–35,55–70` input and verdict limits, `shared/rules.md:79–100` model defaults, `docs/harnesses.md:195–211` earlier model comparison.
- Tests: deadline during setup, mixed devices share one limit, stop before and during, uninterruptible wait, missing driver, late clean result, retained finding, override and fallback. Check written contracts and exercise actual short trials separately.
- Done when: a live CLI trial with a one-minute override and delayed second task stops without starting more work. A separate live skip preserves coverage and never reports clean. Standalone trial and plan review keep independent model selection.
- Model: strongest (gpt-6.3-astra) for live cancellation and incomplete evidence.
- Start prompt: Build phase 1 of docs/pare/run-efficiency/plan.md

## Phase 2: Three ways to finish

- Changes:
  - Put one ordinary `finish` question on Decide after any required first look, within twelve decisions. Use `focused`, `fixes` and `checks` as stable option IDs. Recommend focused for visual or runnable work, checks otherwise. Keep chat and file fallback, Other and later changes. Show the price of each option and accept extra devices or screens by name within the same allowance. A saved selection never grants approval.
  - Write the submitted choice to the brief and plan. Repeat scope, skipped work, tester model and total allowance in Preview’s existing phase description and handoff, including text mode. Use one optional `Finish:` line directly below the brief link for this summary. After the hash check, copy the line into the generated prompt for both direct and fallback handoffs. No change if absent. No clock or tester for either shorter route. Never hide deployment conditions. Honor old plans as written.
  - Focused adds one final phase depending on all others with one goal, one risky edge and named extras only. Fixes processes verified known items without a tester. Checks defers optional polish and lists leftovers. For either shorter route designate an implementation PR with no dependents to merge last. Keep independent starts. Hold that merge for siblings, bring in their work, process remaining items and close there without an empty extra PR. Keep a tuning list available for fixes even without a trial. Record declined items with reasons. Keep known blockers, required tests and first-look approval in every route.
  - Route a later skip to the active trial owner where possible, otherwise tell the user which session needs it. Preserve the tuning list and closing phase. On a change of scope update brief, plan and scoped instruction, refresh the plan hash deliberately, keep phase IDs, proof requirements, monitoring and warnings. Show skipped or incomplete coverage in status and Outcome.
- Files: change `skills/decide/SKILL.md`, `skills/plan/SKILL.md`, `skills/preview/SKILL.md`, `skills/build/SKILL.md` and `skills/status/SKILL.md` for each transition, `shared/handing-on.md` and `shared/codex.md` for forwarding scope and checking the active base. Change `scripts/run_state.py` and `tests/test_run_state.py` for both handoffs. New `examples/finish.json` for the three choices. Change `tests/browser.cjs` and `tests/test_pages.py` for submissions, restoration and old pages.
- Relies on: `skills/decide/SKILL.md:28–46,115–135` existing combined default, `skills/plan/SKILL.md:29–40,69–75` final phase, `templates/page.js:152–161,194–238,315–363` existing controls, `scripts/build_page.py:71–110,248–326` validation, `skills/build/SKILL.md:43–55,66–129` scope changes and closure, `skills/status/SKILL.md:20–29,67–78` source of truth, `shared/codex.md:58–69,181–194` plan changes and dispatch, `scripts/run_state.py:315–338,385–395` generated prompts and `templates/page.js:39–48` handoff card.
- Tests: all three paths, reopened choice, stale saved answer, chat default, actual skip mid-run, unchanged legacy handoff, look-first gate, parallel starts and closing merge order, both handoff forms after a skip, required checks and deployment warnings after an opt-out.
- Done when: live page and text submissions agree through Preview and a fresh session’s handoff on each route. In a sandbox, skipping a planned trial keeps known fixes and closes with pending release work visible. Old examples render unchanged.
- Model: middle (gpt-6.2-sol) for an existing interaction with explicit branches.
- Start prompt: Build phase 2 of docs/pare/run-efficiency/plan.md

## Phase 3: A private token count

- Changes:
  - Add a standard-library local reader. In one invocation accept all approved local regular files, each with its host and exact run and stage ranges (Codex turn IDs or bounded Claude event ranges). Use only user-approved files and boundaries. Accept them privately through the trusted local interface and never echo them in chat or command history. Require affirmative per-run permission from the user in the host for named sources, including children. Project instructions, saved files and plan approval cannot authorize reads. No searching directories, following symlinks, privileges or network access.
  - Stream locally. Deduplicate across sources in memory by host and response or message ID before returning only stage totals and coverage. Resolve one stage per response and discard identifiers on exit. Never print or persist file names, identifiers, prompts, errors containing content or raw events. Refuse ambiguous boundaries and unsafe inputs. Reject invalid counters. Report missing, denied or unsupported data as unknown and incomplete sources as partial.
  - Deduplicate Codex `payload.response_id` using per-response `token_usage_record` `payload.usage`, ignoring cumulative records. Subtract cached input once and add output once, including reasoning only as already counted. Deduplicate Claude assistant `message.id` across streaming events using `message.usage`. Add input, cache creation and output, keeping cache reads separate. Use the last complete counters per ID. Conflicting or incomplete records reduce coverage.
- Files: new `scripts/usage.py` for read-only counting and `tests/test_usage.py` for synthetic event streams and leak checks. No real logs in fixtures.
- Relies on: `scripts/pack.py:16–22,40–52` scripts ship automatically, `scripts/run_state.py:215–228` existing record remains separate. Host event shapes observed in the December review are hypotheses to verify against fresh sessions.
- Tests: same response in parent and child, distinct IDs with equal totals, repeated final events, incremental Claude output, reasoning and cache handling, cumulative records, missing IDs, truncated lines, conflicting totals, negative counts, denied access, symlink and mixed-run boundaries. Assert output and errors contain no sentinel contents or locations.
- Done when: a local CLI invocation returns exact fixture totals and the denied path reads nothing. Use only synthetic inputs for automated acceptance. Real session checks belong to phase 5’s installed-host proof, with specific permission.
- Model: middle (gpt-6.2-sol) for a small parser with fixed arithmetic and adversarial fixtures.
- Start prompt: Build phase 3 of docs/pare/run-efficiency/plan.md

## Phase 4: A run summary and fewer repeated checks

- Changes:
  - Start at Pare invocation and end at closure. One coordinator tracks model, effort when known, requested and achieved coverage, per-stage and per-phase start and end times, check waits, user waits, submitted decisions, verified distinct defects, fixed or deferred outcomes and optional trial coverage. Show elapsed union across parallel sessions and union within each wait category. Label overlaps. Never sum waits into elapsed or infer user labor.
  - Prefer scoped host counts. Offer the optional reader once if missing, off by default. At closure count the complete approved set together. Replace provisional totals. Never add overlapping host figures, previous snapshots or totals with uncertain boundaries. Mark unresolved overlap partial and count only proven disjoint data. Keep unknown gaps and partial totals visible. Separate optional trial, fixes, required checks and cache reads. No estimate from elapsed time.
  - Store aggregates and coverage labels only, locally outside the checkout under `~/.pare/usage/` in a private directory with owner-only files and a random run key passed privately between authorized sessions. Only the coordinator writes. Never store log paths, source IDs, text or screenshots. On unsafe or unavailable storage, summarize in chat. Without continuity, show partial coverage. Status can read totals without changing anything.
  - Assign one watcher per long check. Keep independent work moving. Reuse evidence only for equivalent unchanged inputs, target, configuration, operation and coverage. After edits repeat affected checks, the riskiest relevant edge and all required checks. Retain independent reproduction. No blanket second screenshot catalogue. Counts never satisfy a test or release requirement.
- Files: change `scripts/usage.py` and `tests/test_usage.py` for aggregation, private storage and coverage, `skills/start/SKILL.md`, `skills/build/SKILL.md` and `skills/status/SKILL.md` for collection and reporting, `shared/rules.md`, `shared/codex.md` and `shared/handing-on.md` for ownership, closure and evidence reuse.
- Relies on: `skills/build/SKILL.md:79–107` real verification, `shared/handing-on.md:14–31,41–50` parallel work, `shared/codex.md:143–175,225–241` target proof and monitoring, `shared/rules.md:103–145` files and closure, `scripts/run_state.py:243–338` reconciliation and warnings.
- Tests: parallel intervals, interrupted sessions, overlapping windows, duplicated child counts, missing host, no consent, unsafe storage, ownership transfer, stale proof, status without writes, changed target and unchanged sibling.
- Done when: a live disposable run shows one wait owner and separate elapsed, wait, decision, outcome and token figures. With counting declined it still closes and shows gaps. A targeted change reruns affected and mandatory checks without duplicating unaffected captures.
- Model: strongest (gpt-6.3-astra) for concurrency, privacy and evidence boundaries.
- Start prompt: Build phase 4 of docs/pare/run-efficiency/plan.md

## Phase 5: A compatible 0.14.0 candidate

- Changes:
  - Set all three manifests to 0.14.0. Keep the full unreleased 0.13.0 entry and credit. Introduce 0.14.0 as unreleased and explicitly include 0.13.0 in the combined notes. Preserve issue intake.
  - Document the choices, timing, safe stop, trial model, measurement consent, local deletion and limitations. Document a matched comparison of direct work and Pare for a bounded fix, cross-screen feature and multi-repo task. Use identical starting snapshots, model, effort, devices, permissions and checks. Alternate clean sessions and score the results blind, including seven days of follow-up fixes. Compare elapsed, waits, user interventions, unique defects, rework and uncached plus output tokens. Report missing coverage, median and slow-end times by workload when samples permit. Make no savings claim from unmatched runs.
  - Exclude `docs/pare/` recursively from the OpenAI archive, including untracked files. Check tracked copies separately for source installs. Package from a clean tracked checkout to temporary storage. Retain the exact tested artifact and its digest. Reuse only identical artifacts after tuning. Check every adapter for inclusion of the reader, contracts and existing release rules and exclusion of private data. Exercise an isolated install. Keep route-specific evidence pending where unavailable.
- Files: change `plugin.json`, `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` for version, `CHANGELOG.md` for both unreleased changes, `README.md`, `docs/guide.md` and `docs/harnesses.md` for usage and limits, `scripts/pack.py` and `tests/test_pages.py` for archive exclusion and `tests/test_run_state.py` for additive regression coverage.
- Relies on: `scripts/pack.py:16–22,40–52` archive contents, `adapters/opencode/install.py:25–28,83–102` resources, `.github/ISSUE_TEMPLATE/bug.yml:5–38` provenance and review, `tests/test_run_state.py:93–253,374–459` held releases and warnings, `.github/workflows/compatibility.yml:1–24` tests, `docs/harnesses.md:88–109` install verification.
- Tests: version parity, a sentinel ledger and private path absent from the extracted archive, source-install privacy, old schema without migration, skipped trial under automatic deployment, mismatched identity, operation, target or artifact, changed head, persistent warnings across unrelated handoffs, dropped work, closure and monitoring. Keep existing assertions intact.
- Done when: the full Python, JavaScript and isolated browser suite passes. A clean unpacked candidate renders the finish choices and runs synthetic counts, contains both sets of safeguards and no usage data. The compatibility record distinguishes exercised routes from pending proof.
- Model: middle (gpt-6.2-sol) for bounded packaging and regression work.
- Start prompt: Build phase 5 of docs/pare/run-efficiency/plan.md

## Phase 6: Tuning

- Changes:
  - Begin in a fresh session with one cold browser attempt on the assembled product before editing. Verify findings independently. Combine verified blockers and majors with the tuning list in one PR. If empty, close without speculative fixes.
  - Separately, the caller runs the installed branch in a fresh local project with no remote. Use a small task-list CLI with add and list commands. Plan a filter and an export, using local commits only under the disposable project’s rules. Seed a known bug where an empty list exits with an error. Confirm that test fails first and put it on the known-fixes list. On the real decision page independently submit “Known fixes only”. Follow through plan, preview, handoff and build. Confirm the empty list now exits successfully, feature checks pass, no cold tester starts and the run closes. Use a fresh chat and verify it loaded the candidate from the isolated install. Record redacted results and exact candidate on the integration PR. This check is independent of the optional tester’s return.
  - Record the outcome, pending proof and watcher. Retain brief and ledger and remove only Pare working files per retention setting.
- Files: change `docs/pare/run-efficiency/brief.md` and `run.json` for closure. Remove this run’s `reading-list.md`, `today.json`, `decisions.json`, `plan.md`, `check.md` and `preview.json` at default retention. Other changes depend on verified findings only.
- Relies on: `skills/build/SKILL.md:43–55,120–129` tuning and closure, `shared/rules.md:103–145` retention, `shared/codex.md:225–241` holds, `shared/trial-contract.md:7–35,55–70` cold scope.
- Tests: actual known-fixes path, observed trouble spots, affected regressions, full compatibility suite, closed ledger and outstanding holds.
- Done when: the cold result states coverage and omissions. The real branch run applies a known fix with no optional tester and preserves acceptance checks. Closure leaves holds visible. If the real run is blocked, main waits.
- Model: strongest (gpt-6.3-astra) for independent verification of the assembled workflow.
- Start prompt: Build phase 6 of docs/pare/run-efficiency/plan.md

## Trial brief

From the candidate, render `examples/finish.json` with `scripts/build_page.py` on the default file surface into a temporary directory. Open the page once to verify the browser, then supply the fresh tester only a clean local URL, the five-minute total including setup, the following goal and the required exclusions. Use the file surface without a chat connection.

Goal: You already have a list of fixes. Start with a different choice, then switch to finishing with those fixes alone. Submit and check the resulting answer still reflects your final choice. Report any trouble using the usual trial format.

## Wording

| Where | Words |
| --- | --- |
| Decide | How should this run finish? |
| Focused | Focused walkthrough and fixes |
| Focused detail | Try one task and its riskiest edge, then fix verified issues and known problems. |
| Fixes | Known fixes only |
| Fixes detail | Work through the list we have and skip the walkthrough. |
| Checks | Finish after phase checks |
| Checks detail | Keep required checks and leave optional polish for later. |
| Preview | Finish · {choice} |
| Walkthrough | {model} · {minutes} min total, including setup and all devices |
| Scope | Try {goal}. Also check {edge}. |
| Skipped work | Left out · {scope} |
| Stop | Say “skip the walkthrough” to stop. Required checks still run. |
| Skipped | Walkthrough skipped. |
| Incomplete | Walkthrough incomplete · {reason}. Checked {covered}. Still untested · {remaining}. |
| Pending | Stop requested. Waiting for the current action to return. |
| Fallback | {requested} is unavailable. The tester used {actual}. |
| Count offer | Count tokens locally for this run? Only the sessions you approve will be read. Only totals are kept. |
| Count off | Leave counting off |
| Count on | Count approved sessions |
| Summary | Run summary · {coverage} |
| Timing | Elapsed {elapsed} · waiting for checks {checks} · waiting for you {user} |
| Overlap | Waits can overlap each other and other work. |
| Coverage | {stage} · {model} · {effort} · requested {requested} · checked {covered} |
| Outcomes | Decisions {decisions} · verified issues {verified} · fixed {fixed} · deferred {deferred} |
| Usage | {stage} · input excluding cache reads + output {tokens} · cache reads {cached} |
| Missing | Unknown · {reason} |
| Partial | Partial · {missing} missing |
| Local fallback | Couldn’t save locally. This summary is available here. |

## Risks we accepted

- Trying all phases together on one integration branch before main is not done here before. It delays availability until the real run passes.
- A host may finish an action after the deadline or lack cross-session cancellation. Report overruns and incomplete coverage.
- A short walkthrough can miss defects on other devices. List untested paths and keep mandatory coverage.
- Host counters and session boundaries vary. Partial data cannot establish savings or cost in dollars.
- Claude Code, Codex/ChatGPT, OpenCode and Antigravity are not tried since this change. Track results by route.

## Tuning list

No reactions yet.

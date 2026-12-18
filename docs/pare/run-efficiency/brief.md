# Pare 0.14.0 · Choose how a run finishes

## What and why

People like the quality Pare produces and want control over how long it takes. In ten recent attempts, five walkthroughs led directly to fixes and three were incomplete. In the Codex and Claude Code samples, the tester accounted for 1.0% and 4.6% of input and output tokens excluding cache reads, while the whole final phase accounted for 4.4% and 11.4%. Make that last step a choice, limit repeated checks and show where the rest of the time went. We have no matched comparison against an unaided run, so these figures cannot establish savings.

## Decisions

| Decision | Answer | Decided by |
| --- | --- | --- |
| Starting point | Keep all of unreleased 0.13.0 at `cb206ec`, including deployment proof, warnings and handoffs. Add 0.14.0 on top. | Ian |
| Delivery | Try the complete change on one integration branch before main. Publishing stays separate. | Ian, submitted choice |
| Finish | Offer focused walkthrough and fixes, known fixes only, or finish after phase checks on the existing decision page. Repeat the choice and omissions in Preview. Recommend focused for runnable flows and visual work, phase checks for internal work. | Pare default |
| Scope | One user goal, its riskiest edge and named extras. Allow “skip the walkthrough” before or during the attempt. Preserve completed observations, missing coverage and required checks. | Pare default |
| Time | One limit across setup and all devices. Start at five minutes for browser or CLI and twenty for simulator. Additional devices never extend it without the user. Fixes and mandatory checks are separate. | Ian, submitted choice |
| Tester | Give the tester its own optional model setting. Keep the current default until a cheaper model catches the same known defects without extra false alarms. Leave plan reviewers and user effort settings alone. | Pare default |
| Repetition | Reuse equivalent current evidence. Retest affected paths and required coverage. Assign one owner per long check. | Pare default |
| Cost | Offer local counts for specifically authorized Codex and Claude Code sessions. Off by default. Use host totals where available and disclose gaps. | Ian, submitted choice |
| Summary | Show elapsed time, waits, decisions, outcomes, tokens and cache reads separately. Keep measurements outside the project and show unknowns honestly. | Pare default |
| This run | Large. Three plan reviewers and one focused trial with tuning at the end of this build. | Pare default |

## Turned down

- Host totals alone leave gaps on both primary tools.
- A fresh allowance per device can double the wait without a decision.
- Shipping phases directly to main exposes an incomplete workflow to people installing from source.

## Not doing

- No automatic log discovery, transcript storage, uploads, pricing estimates or claims about savings against other tools.
- No blanket switch to a cheaper tester, exhaustive tour of every screen, repeat cold attempts or extra approval page.
- No removal of required tests, visual approval, deployment checks, merge review or release holds. No migration of older runs.
- No publishing, tagging or automatic merge as part of planning or building.

## How we will know it worked

1. A fresh user can choose each finish and see the same scope through handoff, status and closure. A stopped test never appears as a pass.
2. A second device gets only the time remaining. Reports distinguish optional testing from fixes, waiting and required verification.
3. A known input yields the expected per-run counts without double counting. A denied or missing source leaves a usable summary. Private data stays out of the repo and package.
4. All 0.13.0 checks still pass. A real run with the integrated candidate demonstrates the workflow before main. The release stays held for any missing target proof.

## Outcome

On 2026-12-17, PRs #18, #20, #19, #21 and #22 brought the three finishes, shared walkthrough limit, optional private counts, run summaries and verification rules into the unreleased 0.14.0 candidate at `dd22a4d`. It retains the 0.13.0 safeguards. No decisions changed.

**Focused walkthrough and fixes.** In one desktop Chrome attempt within five minutes including setup, the tester switched from “Finish after phase checks” to “Known fixes only” and submitted offline. The answer and selected control both retained the final choice. Other devices and live chat submission were outside this walkthrough. No blockers, major findings or known tuning items remained. No Pare fixes were needed or deferred.

**Separate local run.** A fresh build chat verified the isolated OpenAI archive against the candidate. The decision page, Preview and handoff carried “Known fixes only” through a task CLI build without an optional tester. The failing empty-list check passed after the fix, alongside add, list, filter and JSON export checks. The project closed with local commits only. Carry the commit, digest and results in the ledger forward to the integration PR.

**Release held.** No rollout or watcher is active. The Codex desktop user and Claude Code user each need specific authorization to verify usage totals and a denied read on their exact installed macOS build. The Claude build digest is still unknown. Native routes remain open as listed in the compatibility record. Publishing requires separate approval.

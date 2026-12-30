# Changelog

One entry for each version, newest first. Every rule's reason, with the run
that showed it, is in [`docs/runs.md`](docs/runs.md).

## 0.15.0 (2026-12-29)

When only CI is running, one explicit yes can cover the wait, one
unchanged pull request and the named next phases. A push or interrupted
wait cancels approval. Pare leaves the merge to you if the host cannot
enforce the approved commit.

Pare reuses setup instructions per product. The closing PR preserves
newly proven steps for the next run. The cold tester still sees only
the running product and the task.

Build reuses an independent project review or requests one focused on
the phase's risk. It reports gaps and holds the merge offer for confirmed
regressions. `Pare code review: off` disables the optional pass. The private
summary separates code review from plan review.

Three runs on the trial build led to these fixes. In the Claude desktop app,
the wait stays in the turn that got your yes, because the app refuses to
start the next phase from a background wake-up. If you merge the pull
request yourself, Pare confirms it, lets the checks finish and then starts
the next phase. Reviewers that cannot run Git get a saved diff.

After the last merge, Pare tells you how long each pull request was open,
looked up on your code host. The README no longer promises a full account of
where the time went, because finished runs ended without one.

## 0.14.0 (2026-12-17)

Choose how a run finishes on the decision page. Preview repeats the choice
and what it leaves out. A focused walkthrough shares one time allowance across
setup and devices. You can skip it while keeping completed observations,
verified fixes and required checks. The tester has its own optional model setting.

Pare reuses current evidence for equivalent checks and keeps one owner for each
long check. The run summary separates elapsed time, waits, decisions, verified
outcomes and optional local token counts. Usage counting requires explicit
permission for each run and its named sources. The OpenAI archive excludes
project run folders.

This release also includes the deployment checks developed for 0.13.0.

## 0.13.0 (included in 0.14.0)

When deployment depends on a permission or provider feature, Pare compares
the test account with the one that will do the work. The preview shows
what evidence clears release and, if merging deploys, merge. The ChatGPT
and Codex ledger checks that each declared operation has a passing result
for the right target, identity and artifact. Existing runs need no migration.
The issue form now asks how Pare was used and who reviewed the work.
Thanks to [Scorpyop for the report](https://github.com/curtgadget/pare/issues/16).

## 0.12.1 (2026-12-12)

Pressing **Go ahead and build** on the preview page, or reporting a merge
confirmed on the code host, now immediately starts each newly unblocked phase
where the harness can open a visible session (Claude desktop, ChatGPT/Codex
with `create_thread`, Antigravity), removing the extra confirmation turn.
Terminal harnesses still hand over the start prompt instead of silently
spawning a hidden background helper. Never auto-merges or auto-releases, and
still waits for your look while a look-first phase 1 pull request is open.

## 0.12.0 (2026-12-12)

A fresh-eyes trial before tuning, and standalone as `/pare:trial`
(`pare-trial` in OpenCode). Any run with a runnable user-facing flow now
gets a final tuning phase by default—listed under "decided for you" on the
decision page so you can opt out—with a `Trial brief` in the plan. Tuning
spawns one fresh general-purpose subagent with no code context to try the
running product cold under `shared/trial-contract.md`, verifies any
blockers or majors against the live product, and fixes them alongside the
tuning list in one pull request before closing the run. Also fixes
`scripts/run_state.py validate` on closed runs whose `plan.md` has been
removed, and hardens trial launch, pacing, model selection, and stall
timeouts from three live runs across OpenCode, Antigravity, and Codex.

## 0.11.1 (2026-12-06)

In Antigravity, a page's card says "Click to open", and the short message
above it says the card is below. Pare no longer asks the session to open
the page in the built-in browser itself, which a run skipped.

## 0.11.0 (2026-12-03)

The look's picture of today is a record, `today.json`, that the page
builder draws and checks: each numbered problem sits under its step with
its evidence. The look shows it as soon as it is ready, and the decision
page opens with it, each problem saying where it is dealt with. The builder
refuses a page that leaves a problem out. A note box under the picture
says when it is wrong, and only the questions it touches are asked again.

## 0.10.0 (2026-11-29)

A public beta. Repeated batches are handed on like phases, from the recipe.
A phase waiting on a look or a yes still ends with something to press, and
a look is answered once. A plan says how a test build reaches a real
device. In a terminal, the offer at the go-ahead says when it would start a
helper. One table of what is proven where, a bug form, and a README for
someone new to Pare.

## 0.9.10 (2026-11-23)

The session where the plan was agreed hands every phase on; a phase started
from another session offers no merge and starts nothing.

## 0.9.9 (2026-11-21)

Antigravity support. A finished phase's report offers to merge it and start
the next phases.

## 0.9.7 (2026-11-20)

Phases that can be built side by side, and a step down when a model runs
out. A tidier README, and the licence changed from Apache 2.0 to MIT.

## 0.9.6 (2026-11-20)

A dropped phase is recorded, not deleted. Plans trace who records the data
they rely on, and a skill stops when Pare's shared rules are missing.

## 0.9.5 (2026-11-19)

In Claude, the page is always shown in the chat, with its pictures sent
first and lettered.

## 0.9.3 (2026-11-18)

Every phase names a model, and the `Pare models` setting says which of yours
is which.

## 0.9.2 (2026-11-17)

Four rules that disagreed are settled.

## 0.9.1 (2026-11-17)

The instructions pruned from about 11,600 words to 10,300, with no rule
added or dropped.

## 0.9.0 (2026-11-17)

`/pare:status`, painted looks chosen from real mock-ups, a tuning phase for
look-first work, and a model suggested for each phase.

## 0.8.0 (2026-11-17)

ChatGPT and Codex keep a saved record of each run, show pages as widgets,
and start each phase in a fresh chat.

## 0.7.0 (2026-11-15)

Work judged by looking asks about the look first, in pictures, and stops
after the first real screen.

## 0.6.0 (2026-11-15)

From the second real run: recipes for repeated work, reviewers on a named
model, and runs started from inside another.

## 0.5.0 (2026-11-14)

The run folder is working material: built pages go to a temporary folder,
and a finished run is closed, keeping only its brief.

## 0.4.2 (2026-11-14)

How Pare works in a terminal: pages open in the browser and answers are
pasted back.

## 0.4.1 (2026-11-14)

From the first real run and a cheaper-model test: a wording table, a
shipping line, and two reviewers on medium jobs.

## 0.3.2 (2026-11-13)

The Preview stage, and one page design for both the decisions and the plan.

## 0.2.1 (2026-11-13)

Runs in ChatGPT, Codex and OpenCode as well as Claude Code.

## 0.1.0 (2026-11-13)

First version: the start, look, decide, plan, check and build stages, three
reviewers and the decision page.

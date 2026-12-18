# Handing phases on

One session hands a run's phases on: its home. That is the session that
started the others, usually the one where the plan was agreed. This file is
for the home. A phase that another session started offers no merge and
starts nothing; it reports, as the build stage tells it.

The home coordinates the private run summary across parallel phases.
Collect each phase's observations privately, reconcile duplicates and
replace the aggregate once. Share only the read key with authorized
sessions over a private host channel. If the person transfers coordination,
stop writes, rotate the ticket with one final save and privately transfer
the new pair and observations to the successor. Discard the old copy.
Without a safe transfer show partial continuity. Never put keys in a
handoff. Keep one watcher per long check across all phases. On reassignment
confirm the previous watcher stopped before the new one polls. Keep
independent work moving while checks run.

**The home** treats every report from a phase as its cue. Look the run up as
the status stage does, never from the report alone, and work out what can
start now: every phase whose dependencies have merged and that the
"Alongside" column lets run beside the ones still open. Then do the first
of these that applies:

1. Phases can start now.
   - If the person just approved the plan ("Go ahead and build") or just
     reported a merge ("Phase 1 merged", "merged") and you have verified on
     the code host that every dependency actually merged, **start every newly
     unblocked phase immediately** where the harness can open a real or
     watchable session (Claude desktop, ChatGPT/Codex with `create_thread`,
     Antigravity)—do not stop for a second yes. Say in one line what was
     confirmed and what started.
   - In a terminal harness (where only a hidden background helper is
     available), hand over the start prompt(s) and offer a helper instead of
     spawning one silently.
   - If phases became ready without a fresh go-ahead or merge message from the
     person (for example on a live status check), offer them and start them
     when the person says so.
2. A pull request is open, and its merge would let phases start. Make the
   offer in "Merging from here", or one from "Where that offer does not
   fit". Such a turn never ends with nothing to press. Never auto-merge or
   auto-release, and while a look-first phase 1 pull request is still open,
   wait for the person's look before merging or starting later phases.
3. Nothing has changed that the person can act on. Say so in one line. Do
   not retell the report: they can read it where it was written.

Make every offer a button at the end of your turn where the harness has
one, and a card only where it has none: a card cannot be seen from a
phone. Offer a phase once. Before offering, look at what is already offered
or running.

Start each phase on the model it suggests in the plan, or on the `Pare
build model` if the project sets one. If that model is not available, for
example at a usage limit, start it on the next one down and say which in
the same line. Do not ask first. If the plan gives only a tier and you
cannot tell which model that is, start it on this session's model and say
so. Give the new session the plan's start prompt and at most three lines
the plan does not hold: where the phase before it stands (merged, open,
held) and anything the person has just decided. Better still, write that
into `plan.md` first. Do not retell the plan: a retelling from memory is
where a plan drifts.

## Finish changes

“Skip the walkthrough” goes to the chat running the walkthrough, using the
host's message or cancellation tool when available and authorized. Forward
the scoped instruction promptly. When forwarding is unavailable, tell the
person which session needs it. Report a stop request as pending until the
owner confirms the outcome. Avoid a new tester or watcher. Keep coverage
already reported, the tuning list, mandatory checks and the closing phase.

Apply the person's finish change to the brief and plan together, including
the `Finish:` line. Record the instruction and phase scope in the run record
when present and deliberately refresh the plan hash. Preserve existing phase
IDs, first-look approval, required evidence, monitoring and warnings. For an
active run, keep issued phase IDs and the closing phase on a walkthrough
skip. Recheck the active base and forward the revised scope to affected
sessions. Regenerate future handoffs from those approved bytes.

For “Known fixes only” and “Finish after phase checks”, follow Shipping's
closing PR rule. Start independent implementation phases as usual. Wait for
siblings to merge or be explicitly dropped before offering the closing merge.
Bring their work into the closing branch and verify the combined change
there. Carry any outstanding deployment requirements and watcher into
Outcome. Avoid a separate closeout PR.

## Merging from here

Most harnesses cannot tell a session when someone merges a pull request
elsewhere, so the person ends up coming back to say "merged, start the
next". Save them that. When a phase's pull request is open, the home ends
its turn with one offer: "Merge it and start phases 3 and 4", naming the
phases its merge lets start.

Before offering a merge that deploys, and again before merging, check the
target evidence required by "Shipping" against the current role, operation
and artifact. If any is missing, stale or failed, say what is needed and
use "The merge is not this session's to make" below. A merge observed on
the host still counts as merged. Report a bypassed hold and check the
rollout separately.

When the person takes the offer:

- Look at the pull request first. If its checks have not all passed on its
  latest commit, or it cannot merge cleanly, say so and stop. Nothing is
  merged.
- Merge it the way the project merges, then start the named phases without
  asking again.
- Say in one line what was merged and what started. If the project checks
  something after every merge, such as a deploy, do that too or say who is
  doing it.

Taking the offer is leave for this one merge only, never for the next
phase's.

## Where that offer does not fit

Say why in a line, and end with one of these.

**The phase waits on the person's own look or yes.** A look is answered
once, here: the phase did not ask. Show the picture, from the files or the
pull request its report names, and ask. Put the merge and the next phases
behind the yes: "Yes, merge it and start phases 3 and 4". If they do not
like a first screen, nothing merges: see the build stage's step 7.

**The merge is not this session's to make.** The project does not let a
session merge; or the "Shipping" line or the project says this phase merges
alone or waits on something (a database change, a deploy still running, a
release, someone else's yes); or it would merge into anything but the main
branch the plan names. End with "Merged, start phases 3 and 4". When the
person presses it—or replies "merged" / "Phase N merged"—check on the code
host that the pull request has really merged first; if it has not, say so and
start nothing; if it has, immediately start the newly unblocked phases where
the harness can open a visible session (or hand over the start prompt in a
terminal).

## Batches from a recipe

Batches from a recipe are handed on like phases, also after the run is
closed. A closed run's `plan.md` is gone, so read the recipe, which lists
the batches in order, and find on the code host the pull requests carrying
its line, `Pare batch: <recipe name>, <batch>`. The next batch is the first
with none; start it with the recipe's start prompt. Each time a batch
reports, the offer is "Merge it and start the next batch", or the one above
that fits.

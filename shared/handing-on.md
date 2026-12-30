# Handing phases on

One session hands a run's phases on: its home. That is the session that
started the others, usually the one where the plan was agreed. This file is
for the home. A phase that another session started offers no merge and
starts nothing; it reports, as the build stage tells it.

Follow the private summary rules in `shared/rules.md`. When the last
phase merges, follow “After the last merge” below.
Keep one watcher per long check across all phases. On reassignment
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
   - If the person says it merged while an accepted offer was still waiting
     on checks, follow Recheck's “Already merged” rule instead.
2. A pull request is open, and its merge would let phases start. Check
   "Merging from here" before any merge offer, including a first look.
   While held, name what clears the hold and offer only a safe next
   action under "Where that offer does not fit". Never merge without a
   fresh explicit yes to the exact offer. Release needs separate permission.
   Wait for first-look approval before merging or starting later phases.
3. Nothing has changed that the person can act on, which includes a phase
   still waiting on its own review, or on checks with no wait to offer.
   Say so in one line. Do
   not retell the report: they can read it where it was written.

The person often merges on the code host themselves. Look there again
before you call a pull request open, unmerged or ready, in any message.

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

Before offering and again before merging, check the live base and head,
Build's review result, required project approvals and CI separately.
Hold for a draft, a missing or pending Build result, pending project
review, missing required approval or a confirmed regression from this phase.
Require the PR's result to match the target branch, merge base and head.
Return changes to Build step 8. Never carry approval forward.
Disclose optional review gaps in the offer. A skipped review, green CI
or Pare's own findings cannot grant approval.

At both points, if merging deploys, verify Shipping evidence for the
current target, role, operation and artifact. Missing, stale or failed
proof holds merge. If someone merges anyway, report the bypass and
check rollout separately.

**Only the home** makes the offer. Use `python3 <Pare root>/scripts/merge_check.py`
at the three decisions below. Pipe one JSON object on stdin. It compares
observations locally. Only the home verifies facts and consent. On any
error, unknown or hold, stop, cancel approval and explain why. The one
exception is “already merged” during Recheck, below.

1. **Offer.** Supply fresh facts like these, with full commits.

   ```json
   {"step":"offer","live":{"repo":"owner/repo","pr":42,"target":"main",
    "head":"<full head>","merge_base":"<full merge base>","method":"squash",
    "deploys":true,"destination":"production","phases":[3],"state":"open","draft":false,
    "mergeable":true,"head_guard":true,"review":"complete","approvals":true,
    "holds_clear":true,"checks":{"build":"passed","test":"running"}}}
   ```

   - Require a clean merge and host enforcement of the expected head
     using the project's direct merge method. Otherwise leave it to the
     person. No queue, bypass, batch merge or host auto-merge.
   - `review` requires completed independent review of this diff or
     Build's documented optional `off` or `skipped` route. Verify all
     project reviews and required approvals separately. `holds_clear`
     requires project rules, Shipping, first look, sibling order,
     deployment evidence and all other merge holds satisfied. A saved
     `eligible` never suffices.
   - List **all** applicable checks and statuses on this head by unique
     identity, including ordinary CI even with no required checks.
     Use `"none"` only for confirmed absence of configured checks.
     Empty, partial, stale or inaccessible results are unknown.
   - Show the repository, PR, target branch, full head, method, deployment
     target (or say it does not deploy) and exact next phases. For `wait`,
     only CI may remain. Offer “Merge #42 when checks pass, then start
     phase 3. This merge deploys to production. Any push cancels approval.”
     For `now` or `no-checks`, offer an immediate merge instead. Say
     “No checks configured” for the latter.

2. **Recheck.** Require the person's fresh explicit yes to this offer
   in this session. One yes covers one PR, one attempt and only the
   named starts. Never save, resume or transfer permission.

   Check host events since the offer on acceptance and before acting.
   For `wait`, keep one watcher here after any previous watcher stops.
   Follow live changes until all checks pass. Stop on any push (including
   fixes, branch updates and pushes back to the old head), retarget,
   draft, conflict, failure, cancellation, lost check, changed terms,
   new hold, uncertainty or interruption. Losing the session ends consent.
   Never extend an immediate yes to wait.

   In the Claude desktop app, wait inside the turn that got the yes, with
   repeated foreground waits. A background wait wakes you in a new turn,
   where the app refuses to start sessions. If a start is refused, keep
   the merge, say the phase has not started and offer it as a button.

   Repeat the live checks on acceptance, when new checks appear and
   immediately before merging. Send
   `{"step":"recheck","offer":<latest output>,"active":true,"live":<fresh facts>}`.
   Set `active` only while that yes and uninterrupted ownership still hold.
   Start with the offer output. On `wait`, use that result as `offer` next
   time. Only the list of checks can grow. Losing that list cancels approval.
   Only a result with `expected_head` allows one direct call using that
   repo, PR, method and expected commit (GitHub REST `sha`). Never substitute
   a newer head or retry.

   “Already merged” means someone merged it first. Skip the merge call.
   If the host shows the offered head merged into the offered target, the
   yes still covers the named starts. Its terms still apply: wait for the
   remaining checks on that head, then go to Confirm. Unless every
   check passed (or none are configured), or if a different head was
   merged, start nothing, say so and ask.

3. **Confirm.** A rejected, queued, pending or uncertain result starts
   nothing. After success, verify the merge on the host. Keep `offer` from
   the final recheck input and verify `active` again. Send `step: confirm`
   with live `repo`, `pr`, `target`, `head`, `state`, `merge_commit` and
   `ready` (phase numbers still unstarted and
   unblocked after checking dependencies, Alongside, Shipping and holds).
   Start only the returned `handoff` phases once, without asking again.
   Use the normal visible session or terminal prompt above. Report the
   merge, starts, omissions and owner of any post-merge checks.

## Where that offer does not fit

Say why in a line, and end with one of these.

**The phase waits on the person's own look or yes.** A look is answered
once, here: the phase did not ask. Show the picture, from the files or the
pull request its report names, and ask. A yes to the look alone never
approves a merge. If they do not like a first screen, nothing merges.
See the build stage's step 7.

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

## After the last merge

Once every phase has merged or been dropped, tell the person how long the
pull requests took, even if token counting is off. Look up every phase's
pull request again on the code host, as the status stage does, and work
the times out with a command:

- from the first one opened to the last one merged
- for each phase, how long its pull request was open

Say that this leaves out planning and any building before a pull request
opened, and that an open one may be waiting on review, checks or the
person. Name any phase whose times you could not find. Never fill a gap
from memory.

## Batches from a recipe

Batches from a recipe are handed on like phases, also after the run is
closed. A closed run's `plan.md` is gone, so read the recipe, which lists
the batches in order, and find on the code host the pull requests carrying
its line, `Pare batch: <recipe name>, <batch>`. The next batch is the first
with none; start it with the recipe's start prompt. Each time a batch
reports, use the same merge rules with the named batch number in place
of the next phase.

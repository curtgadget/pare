---
name: build
description: Pare stage 6 of 6. Builds one phase of a Pare plan.md in a fresh session, verifies it against that phase's "done when" list, and reports briefly. Use when the user says "build phase N of path/to/plan.md" or asks to build from a Pare plan.
---

# Build: one phase, one fresh session

Pare root: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, the Pare root is the folder two levels above this skill's folder.
Paths written `<Pare root>/...` start there.

In ChatGPT/Codex, also read `<Pare root>/shared/codex.md` for the run ledger,
PR/release states and authorized fresh-chat handoffs. Keep those details in
that adapter rather than recreating a workflow in each chat.

Long sessions cost more than they appear to, because every turn re-reads
everything before it. A phase built in a fresh session that reads only the
brief and the plan costs a fraction of the same phase built at the end of a
long design conversation. It also proves the plan can stand on its own.

1. If this session already holds a long design conversation or an earlier
   phase, say so and suggest starting this phase fresh with its start prompt,
   in a new session or after clearing the context. Carry on here only if the
   person prefers that.

2. Read `<Pare root>/shared/rules.md`, `brief.md`, the "Phases at a
   glance" table and this phase's section of `plan.md`. Follow the project's
   own rules for branches, tests and deploys.

3. Before writing anything, find out where the phase before this one
   stands: merged, open, or not started. Follow the plan's "Shipping" line. If
   that line expects the earlier phase to be merged and it is not, say so and
   ask whether to wait or to build on top of it, with the cost of each. Do not
   stack quietly. In ChatGPT/Codex, reconcile `run.json` with live PR facts
   and the authoritative plan first. Distinguish a review-ready PR from its
   merge/release holds. Later scoped user instructions override earlier
   holds only for the phases they name.

4. Build the phase and write the tests it names. Use the plan's "Wording"
   for any text people will see.

5. When the plan turns out to be wrong, for example a "Relies on" fact is
   false:

   - If the fix is obvious and stays inside this phase, make it, and add one
     line to the phase in `plan.md`: "Changed while building: <what>, because
     <why>".
   - If it changes what people get, another phase, or a decision in
     `brief.md`, stop and ask, with your pick. When the answer changes later
     phases, rewrite those phases in `plan.md` now, in this phase's change.
     A note on this phase alone leaves the next fresh session building the
     old plan.

6. Decide small questions yourself as they come up. Collect the rest and ask
   them together at the end of the phase, unless one blocks you.

7. Verify every "Done when" line for real: run it and look at it. Report each
   as passed, failed or could not check. Never round up. When the phase
   changes what people see, show them: put a picture of the real screen in
   your report. A check that passes is not a look.

   If this is phase 1 of work judged by looking, stop here and wait for the
   person's reaction, and do not hand on. If they do not like it, the
   direction has changed: take what they said back to the look question in
   Decide. Do not go on to phase 2 and do not patch the look phase by phase.

   In ChatGPT/Codex, save phase facts, tested commit, remaining checks and
   monitoring ownership to `run.json`. Keep this ledger when closing the run;
   do not mark a release complete just because implementation is complete.

8. If this was the last phase, close the run as "Closing a run" in
   `<Pare root>/shared/rules.md` describes, in this phase's own change. Close
   it even if what it built is waiting on something outside the run.

9. Report in under 100 words: what works now, the "done when" results,
   anything you changed in the plan, and the next phase's start prompt, or
   that the run is closed. Then stop. The next phase starts fresh.

10. Handing on. If your harness can start a fresh session, offer once to
    start the next phase when the plan's "Shipping" line allows it, and do
    it when the person says so, never before. In ChatGPT/Codex use the
    ledger-generated handoff action and dispatch/recovery procedure in
    `shared/codex.md`, including detection of an already-started chat. Start it on the
    `Pare build model` if one is set. Give the new session the plan's start prompt
    and at most three lines the plan does not hold: where this phase stands
    (merged, open, held) and anything the person has just decided. Better
    still, write that into `plan.md` first. Do not retell the plan. The new
    session reads it, and a retelling from memory is where a plan drifts.

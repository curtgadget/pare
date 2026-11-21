---
name: build
description: Pare stage 6 of 6. Builds one phase of a Pare plan.md in a fresh session, verifies it against that phase's "done when" list, and reports briefly. Use when the user says "build phase N of path/to/plan.md" or asks to build from a Pare plan.
---

# Build: one phase, one fresh session

Pare root, written `<Pare root>` below: `${CLAUDE_PLUGIN_ROOT}`. If that is a
placeholder and not a real
folder, it is the folder two levels above this skill's folder. If
`<Pare root>/shared/rules.md` is not there, Pare is only partly installed:
stop and tell the person so, and do not carry on without it. In ChatGPT or
Codex, read `<Pare root>/shared/codex.md` first.

A phase built in a fresh session, reading only the brief and the plan, costs
a fraction of the same phase built at the end of a long conversation. It
also proves the plan can stand on its own.

1. If this session already holds a long design conversation or an earlier
   phase, say so and suggest starting this phase fresh with its start prompt,
   in a new session or after clearing the context. Carry on here only if the
   person prefers that.

2. Read `<Pare root>/shared/rules.md`, `brief.md`, the "Phases at a
   glance" table and this phase's section of `plan.md`. The project's own
   rules for branches, tests and deploys apply.

3. Before writing anything, find out where the phase before this one
   stands: merged, open, or not started. Follow the plan's "Shipping" line.
   If it expects the earlier phase to be merged and it is not, say so and
   ask whether to wait or to build on top of it, with the cost of each. Do
   not stack quietly.

   If this session is on a different model from the one the phase suggests,
   say so in one line and carry on. If the phase stalls or its checks keep
   failing on a cheaper model, stop and say it should restart one step up.

4. Build the phase and write the tests it names. Use the plan's "Wording"
   for any text people will see, and build to the picture the phase names,
   if it names one. Put this line in the pull request's description, so the
   run can be found later: `Pare: <run name>, phase N`.

5. When the plan turns out to be wrong, for example a "Relies on" fact is
   false:

   - If the fix is obvious and stays inside this phase, make it. If a later
     phase needs to know about it (a fact that turned out false, a decision
     that moved, a name another phase will look for), add one line to the
     phase in `plan.md`: "Changed while building: <what>, because <why>".
     Write no other notes there, since every fresh session reads them all.
     How you built it belongs in the pull request.
   - If it changes what people get, another phase, or a decision in
     `brief.md`, stop and ask, with your pick. When the answer changes later
     phases, rewrite those phases in `plan.md` now, in this phase's change,
     or the next fresh session builds the old plan.
   - If the person drops a phase, keep it in `plan.md` rather than deleting
     it or renumbering the rest: start its row in "Phases at a glance" and
     its section with "Dropped: <why>", and fix the "Depends on" of any
     phase that named it. In ChatGPT or Codex, record it in `run.json` too
     (see `codex.md`).

6. Decide small questions yourself as they come up. Collect the rest and ask
   them together at the end of the phase, unless one blocks you.

7. Verify every "Done when" line for real: run it and look at it. Report each
   as passed, failed or could not check. Never round up. When the phase
   changes what people see, put a picture of the real screen in your report
   or in the pull request. A check that passes is not a look. Do not save
   pictures into the run folder or commit them.

   When the phase reads data that something else records, exercise the
   real path that records it at least once: go through the screen or step
   as a person would, under the settings most people have, and see the data
   arrive. Rows written straight into the database or test fixtures show
   the reader works, not that the data will ever be there. If the real path
   cannot be run here, report that line as could not check and say why.

   If this is phase 1 of work judged by looking, stop here and wait for the
   person's reaction, and do not hand on. If they do not like it, the
   direction has changed: take what they said back to the look question in
   Decide. Do not go on to phase 2 and do not patch the look phase by phase.

   A reaction to something an earlier phase built is not this phase's work.
   Fix it here only if it is a line or two in a file you are already
   changing, or it blocks the person. Otherwise add it to the run's tuning
   list (see the Plan stage) and say so in one line. If the plan has no
   tuning phase, say that it is a piece of work of its own and offer to
   start it fresh.

8. If this was the last phase, close the run as "Closing a run" in
   `<Pare root>/shared/rules.md` describes.

9. Report in under 100 words: what works now, the "done when" results,
   anything you changed in the plan, and the next phase's start prompt, or
   that the run is closed. Then stop. The next phase starts fresh.

10. Handing on. When this phase is merged, or is waiting on something
    slow such as a deploy or a review, work out what can start now: every
    phase whose dependencies have merged and that the "Alongside" column
    lets run beside the ones still open. Name them all in one line. If your
    harness can start fresh sessions, offer once to start them, and do it
    when the person says so, never before.

    Merging from here. Most harnesses cannot tell a session when someone
    merges a pull request elsewhere, so the person ends up coming back to
    say "merged, start the next". Save them that. When this phase's pull
    request is open, end your report with one offer, as a button where the
    harness has one: "Merge it and start phases 3 and 4", naming the phases
    that its merge lets start. Leave the offer out, and say why in a line,
    when the project does not let a session merge, when the "Shipping" line
    or the project says this phase merges alone or waits on something (a
    database change, a deploy still running, a release, someone's yes), or
    when it would merge into anything but the main branch the plan names.

    When the person takes the offer:

    - Look at the pull request first. If its checks have not all passed on
      its latest commit, or it cannot merge cleanly, say so and stop.
      Nothing is merged.
    - Merge it the way the project merges, then start the named phases as
      above, without asking again.
    - Say in one line what was merged and what started. If the project
      checks something after every merge, such as a deploy, do that too or
      say who is doing it.

    Taking the offer is leave for this one merge only, never for the next
    phase's.

    Start each on the model that phase suggests in the plan, or on the
    `Pare build model` if the project sets one. If that model is not
    available, for example because a usage limit has been reached, start it
    on the next one down and say which in the same line. Do not ask first.
    If the plan gives only a tier and you cannot tell which model that is,
    start it on this session's model and say so. Give the new session the
    plan's start prompt and at most three lines the plan does not hold:
    where this phase stands (merged, open, held) and anything the person
    has just decided. Better still, write that into `plan.md` first. Do
    not retell the plan: a retelling from memory is where a plan drifts.

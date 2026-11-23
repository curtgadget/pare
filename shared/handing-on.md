# Handing phases on

One session hands a run's phases on: its home. That is the session that
started the others, usually the one where the plan was agreed. This file is
for the home. A phase that another session started offers no merge and
starts nothing; it reports, and the build stage tells it so.

**The home** treats every report from a phase as its cue. Look the run up as
the status stage does, never from the report alone, and work out what can
start now: every phase whose dependencies have merged and that the
"Alongside" column lets run beside the ones still open. Then do the first
of these that applies:

1. Phases can start now. Offer them, as buttons or cards where the harness
   has them, and start them when the person says so, never before.
2. A pull request is open, and its merge would let phases start. Make the
   offer in "Merging from here". Where that offer has to be left out, offer
   the phases it would start now, marked "after #12 merges", so the offer
   is waiting when the person comes back from merging. A phase checks its
   dependencies before it writes anything, so one started early does no
   harm.
3. Nothing has changed that the person can act on. Say so in one line. Do
   not retell the report: they can read it where it was written.

Offer a phase once. Before offering, look at what is already offered or
running.

Start each phase on the model it suggests in the plan, or on the `Pare
build model` if the project sets one. If that model is not available, for
example because a usage limit has been reached, start it on the next one
down and say which in the same line. Do not ask first. If the plan gives
only a tier and you cannot tell which model that is, start it on this
session's model and say so. Give the new session the plan's start prompt
and at most three lines the plan does not hold: where the phase before it
stands (merged, open, held) and anything the person has just decided.
Better still, write that into `plan.md` first. Do not retell the plan: a
retelling from memory is where a plan drifts.

## Merging from here

Most harnesses cannot tell a session when someone merges a pull request
elsewhere, so the person ends up coming back to say "merged, start the
next". Save them that. When a phase's pull request is open, the home ends
its turn with one offer, as a button where the harness has one: "Merge it
and start phases 3 and 4", naming the phases that its merge lets start.
Leave the offer out, and say why in a line, when the project does not let a
session merge, when the "Shipping" line or the project says this phase
merges alone or waits on something (a database change, a deploy still
running, a release, someone's yes), or when it would merge into anything
but the main branch the plan names.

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

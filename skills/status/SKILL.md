---
name: status
description: Shows where a Pare run stands, looked up live. Which phases are not started, being built, open, merged or waiting, what order to merge in, and what the next move is. Use when the user asks "where are we", "what's left", "what phases remain", "what order do I merge these", or asks about the progress of a Pare run. Changes nothing.
---

# Status: where the run stands

Pare root, written `<Pare root>` below: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, it is the folder two levels above this skill's folder. If
`<Pare root>/shared/rules.md` is not there, Pare is only partly installed:
stop and tell the person so, and do not carry on without it.

Status is never remembered and never saved, because a copy goes stale when
something merges elsewhere. It is looked up, every time, from the place that
knows.

1. Find the run. Use the one the person named. Otherwise look in the Pare
   folder for run folders whose `brief.md` has no "Outcome". One: use it.
   Several: give each a single line and the table for the one this session
   has been working on. Do not ask which.

   For an open or closed run with a privately supplied read key, call only
   `status(key)` in `<Pare root>/scripts/usage.py` and show available totals
   with `render(report)`. Label these as the last snapshot. If missing,
   say “Unknown · no local summary”. Never list keys, open logs, ask for
   counting, save or repair anything. A snapshot cannot establish live
   status, approval or deployment proof.

2. Read "Phases at a glance", "Shipping" and the optional `Finish:` line
   of `plan.md` from the run's active base (the ledger's `base_ref` in
   Codex, otherwise the integration or main branch named by Shipping).
   Check the latest base and any explicitly approved scope change before
   relying on a checkout. If `brief.md` has an "Outcome", say what was built,
   the finish and any skipped or incomplete coverage, and the outstanding
   holds from Outcome and the ledger. Use live release facts for work that
   was pending at closure, then stop.

3. Look each phase up where the truth is.

   - Ask the project's code host, through its command line tool or a
     connector, for pull requests whose description carries the line
     `Pare: <run name>, phase N`. Build writes that line.
   - A run started before that line existed has none. Match on the run's
     name and "phase N" in titles and branch names, and mark those rows
     "best guess".
   - With no code host to ask, use the repository itself: branches, and the
     history of the main branch. Say that this is all you could see.

   Do not answer from this conversation, from a hand-over note, or from any
   file that records where phases stand.

4. Show one table.

   | # | What people get | Model | Where it stands | Waiting on |

   "Where it stands" is one of: not started; being built (a branch, no pull
   request); open, with its number, and "draft", "checks failing" or
   "conflicts" if so; merged; dropped, with the reason the plan or the
   record gives. A dropped phase is finished business: leave it out of the
   merge order and the next move, and do not count it as left to do.
   "Waiting on" names who or what: you to merge, phase 2 to merge first, the
   checks, your reaction to the first screen. Show any review hold,
   open regression or gap in coverage for the live PR head separately
   from CI. For a closing PR, list sibling merges still required by
   Shipping. For a deployment hold, name
   the missing evidence and whether it also holds merge. Check the current
   target, role and artifact against the cited result before saying it cleared.

5. Under the table, three lines at most:

   - The next move, in one sentence. Only the home offers a merge under
     "Merging from here" in `<Pare root>/shared/handing-on.md`. Report any
     existing wait and its owner. Never take over a watcher or approval.
   - What can start now: phases whose dependencies have merged and that the
     plan's "Alongside" column lets run beside the ones still open. Say
     "nothing" if that is the answer.
   - If more than one pull request is open, the order to merge them in,
     taken from the plan's "Depends on" column, and which will need
     bringing up to date after the one before it merges. Apply any separate
     closing-merge order in Shipping without treating it as a start dependency.
   - Anything the "Shipping" line says is still held, such as a release or
     someone's approval. Merged is not released. If the run has a tuning
     list, say how many items are on it. Include the selected finish and
     coverage skipped or incomplete, including an outstanding stop when the
     owner has yet to return. Check with the recorded owner for the latest
     coverage and avoid polling their work yourself.

6. Change nothing. Status does not merge, close, start a phase or edit the
   plan. If every phase is merged or dropped and the run was never closed,
   say so and offer to close it.

In ChatGPT or Codex a run may also have a `run.json`. Read its holds and
pending checks into the "Waiting on" column, and show a phase whose
`implementation` is `dropped` as dropped, with its `dropped_reason`. Where
it disagrees with the code host about what is open or merged, the code host
is right: say the record is behind.

---
name: check
description: Pare stage 4 of 6. Has a few fresh reviewers, who have not seen the conversation, read the plan against the code once. Then fixes what is clear-cut and brings only real judgment calls back to the user. Use inside a Pare run, or alone to sanity-check an existing plan or design document before building.
---

# Check: fresh eyes, once

Pare root: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, the Pare root is the folder two levels above this skill's folder.
Paths written `<Pare root>/...` start there.

The author of a plan cannot see its gaps, because memory fills them in. A
reviewer with no memory of the conversation reads what the builder will read.
That is worth paying for once. It is not worth paying for again and again:
fresh readers never declare a long document finished, so every extra pass
returns more findings without making the build any safer.

1. Read `<Pare root>/shared/rules.md` if you have not this session.

2. Choose the reviewers. Use the project's `Pare reviewers` setting if there
   is one. Otherwise go by size:

   - Medium: `code-truth`, `build-ready`
   - Large: `code-truth`, `build-ready`, `smaller`

   The built-in ones are subagents named `pare:<name>`, or `pare-<name>` where
   agents carry no plugin prefix. If your harness has no named Pare reviewers,
   start a general-purpose subagent instead and tell it to read
   `<Pare root>/agents/<name>.md` before anything else. A project can list its
   own reviewers as well. They only need to follow
   `<Pare root>/shared/reviewer-contract.md`.

3. Start them all at once, in parallel. Give each only:

   - the full paths to `plan.md` and `brief.md`
   - the reading list: `reading-list.md`, the files the plan names, and
     anything in `Pare reviewer reading`
   - the full path to the reviewer contract

   Give them nothing from the conversation: no summary of what was discussed
   and no hint of what you expect them to find. If the subagent tool has a
   setting for inheriting the conversation, turn it off (in Codex,
   `fork_context: false` or `fork_turns: "none"`).

   Reviewers are the safety net, so run them on the strongest model you can,
   and name that model in every reviewer call. A reviewer left to inherit
   runs on whatever this session runs on, which is a cheaper model more often
   than you would think: a run started from a build session inherits the
   builder's. Use the `Pare reviewer model` if one is set. Otherwise, if your
   harness lets you choose a model for each subagent, choose the strongest
   one it offers. A cheaper model follows this process well but is wrong
   about the code more often, and the reviewers are what catches that.

   If the harness has no subagents, say so and skip this stage. Reviewing your
   own plan in the same context is not a fresh read, and calling it one would
   mislead the person.

4. When they are all back, verify before you believe. Open the file each
   finding cites and confirm it. Reviewers sound just as sure when they are
   wrong. Drop what does not hold and merge duplicates. Then follow up each
   reviewer's "Could not check" line yourself. Those are suspicions the
   reviewer could not settle, and some of them are real.

5. Sort what is left into three piles and act on each.

   - **Fixed**: there is one right answer. Change `plan.md` now.
   - **Your call**: a real trade-off in scope, cost or what people will see,
     or it reopens a decision the person made.
   - **Not doing**: true, but not worth it now. Say why in a line.

6. Write `check.md`: the three piles, one line per item, with which reviewer
   raised it, and which model the reviewers ran on. If that was not the
   strongest the harness offers, say so in the verdict, so the preview page
   carries it. For work judged by looking, add one line: the reviewers
   checked that the plan can be built, not that the result will be liked.
   Keep the reviewers' raw reports out of chat.

7. Re-check in two cases only, and once at most for each reviewer.

   - A blocker was fixed by changing how a phase works. Send the reviewer who
     raised it back over that phase.
   - A reviewer returned a full list, or said on its "More" line that it left
     findings out. A full list means it ran out of room, not out of faults.
     After fixing what it reported, send that reviewer back over the whole
     plan.

   Never run the full set again. Whatever is still open after that is written
   into `plan.md` under "Risks we accepted".

8. Inside a Pare run, go on to Preview. It shows the person the verdict, the
   three piles and the "your call" items on one page, so do not report them in
   chat first. If you are running alone, tell the person the verdict in one
   sentence, the count in each pile, and the "your call" items with your pick,
   then stop.

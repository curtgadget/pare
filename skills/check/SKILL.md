---
name: check
description: Pare stage 4 of 6. Has a few fresh reviewers, who have not seen the conversation, read the plan against the code once. Then fixes what is clear-cut and brings only real judgment calls back to the user. Use inside a Pare run, or alone to sanity-check an existing plan or design document before building.
---

# Check: fresh eyes, once

Pare root, written `<Pare root>` below: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, it is the folder two levels above this skill's folder. If
`<Pare root>/shared/rules.md` is not there, Pare is only partly installed:
stop and tell the person so, and do not carry on without it.

The author of a plan cannot see its gaps, because memory fills them in. A
reviewer with no memory of the conversation reads what the builder will read.
That is worth paying for once.

1. Read `<Pare root>/shared/rules.md` if you have not this session.

2. Choose the reviewers. Use the project's `Pare reviewers` setting if there
   is one. Otherwise go by size:

   - Medium: `code-truth`, `build-ready`
   - Large: `code-truth`, `build-ready`, `smaller`

   The built-in ones are subagents named `pare:<name>`, or `pare-<name>` where
   agents carry no plugin prefix. If your harness has no named Pare reviewers,
   start a general-purpose subagent instead and tell it to read
   `<Pare root>/agents/<name>.md` before anything else. Do not build a new
   helper from that file's header: the tools it lists are Claude Code's
   names, and a harness without them refuses to start the helper. A project's own
   reviewers only need to follow `<Pare root>/shared/reviewer-contract.md`.

3. Start them all at once, in parallel. Give each only:

   - the full paths to `plan.md` and `brief.md`
   - the reading list: `reading-list.md`, the files the plan names, and
     anything in `Pare reviewer reading`
   - the full path to the reviewer contract

   Give them nothing from the conversation: no summary of what was discussed
   and no hint of what you expect them to find. If the subagent tool has a
   setting for inheriting the conversation, turn it off (in Codex,
   `fork_context: false` or `fork_turns: "none"`).

   Name the model in every reviewer call: the `Pare reviewer model` if one is
   set, otherwise the strongest from `Pare models` or a single-family harness.
   In a multi-provider harness where neither `Pare reviewer model` nor
   `Pare models` is set, stay on this session's provider and model rather than
   guessing a model from another provider. A reviewer left to inherit runs on
   this session's model, which may be a builder's cheaper one, and a cheaper
   model is wrong about the code more often.

   If the harness has no subagents, say so and skip this stage. Reviewing your
   own plan in the same context is not a fresh read.

4. When they are all back, verify before you believe. Open the file each
   finding cites and confirm it. Reviewers sound just as sure when they are
   wrong. Drop what does not hold and merge duplicates. Then follow up each
   reviewer's "Could not check" line yourself. Some of those suspicions are
   real.

   If the files leave a required deployment capability unproven, put the
   condition for releasing in "Shipping", including a merge hold where
   merging deploys. Keep it there through re-checks. Review never runs a
   live probe or treats a missing result as a risk the person accepted.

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
     findings out. After fixing what it reported, send that reviewer back
     over the whole plan.

   Never run the full set again. Whatever is still open after that is written
   into `plan.md` under "Risks we accepted", except for unresolved
   deployment requirements, which stay on hold in "Shipping".

8. Inside a Pare run, go on to Preview, which shows the person all of this
   on one page, so do not report it in chat first. If you are running alone,
   tell the person the verdict in one sentence, the count in each pile, and
   the "your call" items with your pick, then stop.

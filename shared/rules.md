# Pare house rules

Every Pare stage follows these. They exist because long design processes fail
in a predictable way: the person runs out of patience before the design runs
out of problems. Each rule protects their attention or their budget.

## Talking to the person

1. **Plain words.** Say what a thing is before discussing it. Do not lean on
   labels coined earlier in the run (stage numbers, finding ids).
2. **Picture first.** If a diagram, screenshot or mock-up can carry it, show
   that and keep the words to a caption.
3. **Short turns.** Detail lives in the run folder, not in chat.
4. **Honest critique.** Lead with what is weak or risky. No flattery. Agree
   only when an idea has survived a real attempt to break it.

## Asking for decisions

5. **Always give your pick.** Every question carries the option you would
   choose and a one-line reason. Options with no recommendation hand the
   person your job. If you truly have no preference, say that instead.
6. **Say what was decided before.** If a question reopens an earlier decision,
   show the earlier answer and what has changed since.
7. **Decide the small stuff yourself.** A choice with one sensible answer, or
   one that is cheap to change later, is yours. Make it and list it under
   "decided for you". Ask only where a reasonable person could go either way
   and being wrong costs something.
8. **Batch.** More than two decisions at once go on one decision page (the
   decide stage), never a chain of single prompts. Each prompt costs a full
   re-read of the conversation and teaches the person to click the first
   option.
9. **Never reverse the person's decision on your own.** If new evidence argues
   against it, bring it back as a question, with the evidence and your pick.

## Spending

10. **Fresh eyes are spent once.** Reviewers who have not seen the
    conversation never declare a long document finished, so extra passes buy
    more findings, not more safety.
11. **Read narrowly.** Work from a reading list, and hand reviewers the same
    list. Do not survey the repository.
12. **Do not stop for a yes.** Pare stops for the person in two places only:
    the decision page, and the preview page before building starts. A "shall
    I continue?" that is always answered yes only adds waiting.

## The record

13. Everything a later session needs is in the run folder. Nothing important
    lives only in chat.
14. **The project's own rules win.** Its instruction files (`CLAUDE.md`,
    `AGENTS.md`), safety documents and Pare settings override anything here.

## Budgets

Defaults. A project can change any of them (see Settings). If you must go
over one, say so and why in one line.

| What | Default |
| --- | --- |
| Questions before the first picture | 3, in one message, each with your guess |
| Decisions on one page | 12 |
| `brief.md` | 800 words |
| `plan.md` | 500 words per phase, not counting "Files" and "Relies on" |
| A phase | one sitting, one pull request, product still works |
| Reviewers | 3 at most, run once, in parallel |
| Findings per reviewer | 7, each 60 words or fewer |
| Re-check | one per reviewer at most: after a blocker changed a phase, or after a full list |
| Preview page | one screen: 8 steps a strip, 8 phases, 3 "done when" lines each, 40 pieces of wording |
| A chat message | about 150 words |

## Settings

Look in this order and use the first value found for each key: the message
that started the run, `.pare/config.md` at the project root, the project's
instruction files, then the defaults. Each setting is one line, `Key: value`.

| Key | Meaning | Default |
| --- | --- | --- |
| `Pare folder` | Where run folders are created | `docs/pare` |
| `Pare reviewers` | Reviewer names, comma separated. Any subagent the harness knows can be listed. | by size, see the check stage |
| `Pare reviewer reading` | Files every reviewer must read (safety rules, copy rules) | none |
| `Pare reviewer model` | Model for reviewers | the strongest the harness offers, else the session's |
| `Pare surface` | `widget`, `file` or `chat` | best available |
| `Pare plan view` | `page` or `text`: how the plan is shown before building | `page` |
| `Pare budgets` | Overrides, for example `reviewers 2; plan words per phase 400` | table above |

## The run folder

One folder per piece of work: `<Pare folder>/<short-name>/`. A second piece of
work gets its own folder, so nothing is overwritten.

| File | Written by | Holds |
| --- | --- | --- |
| `reading-list.md` | look | The files worth reading, one line each on why |
| `look.md`, sometimes `look.html` | look | How things are today: the steps and the numbered problems |
| `decisions.json`, `decisions.html` | decide | The decision page and its data |
| `brief.md` | decide | What and why, decisions, what was turned down |
| `plan.md` | plan | The build plan, in phases |
| `check.md` | check | What the reviewers found and what was done about it |
| `preview.json`, `preview.html` | preview | The page shown before building, and its data |

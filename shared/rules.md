# Pare house rules

Every Pare stage follows these. Each one protects the person's attention or
their budget.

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
   choose and a one-line reason. If you truly have no preference, say that
   instead.
6. **Say what was decided before.** If a question reopens an earlier decision,
   show the earlier answer and what has changed since.
7. **Decide the small stuff yourself.** A choice with one sensible answer, or
   one that is cheap to change later, is yours. Make it and list it under
   "decided for you". Ask only where a reasonable person could go either way
   and being wrong costs something. How the work reaches the people who use
   it (a release that is being held, an update channel, a switch) is never
   small when there is more than one route: it reorders the build.
8. **Batch.** More than two decisions at once go on one decision page (the
   decide stage), never a chain of single prompts. Each prompt costs a full
   re-read of the conversation.
9. **Never reverse the person's decision on your own.** If new evidence argues
   against it, bring it back as a question, with the evidence and your pick.
10. **Show a look, never describe it.** A choice about how something looks
    carries a picture for every option, made from the person's real content.
    Where the look depends on artwork, the picture is a real mock-up, not a
    line drawing.
11. **Their decision is never handed to chance or to another tool.** "Let the
    generator choose" and "trust the skill" are not options you may offer.
    If a skill or tool the person asked for will make choices they would
    notice, read how it chooses, run it if you have to, and put what it
    would choose on the page as options beside others.

## Spending

12. **Fresh eyes are spent once.** Reviewers who have not seen the
    conversation never declare a long document finished, so extra passes buy
    more findings, not more safety.
13. **Read narrowly.** Work from a reading list, and hand reviewers the same
    list. Do not survey the repository.
14. **Do not stop for a yes.** Pare stops for the person in two places only:
    the decision page, and the preview page before building starts. Work
    judged by looking has a third: the first real screen, before the rest is
    built. A "shall I continue?" that is always answered yes only adds
    waiting.

## The record

15. Everything a later session needs is in the run folder. Nothing important
    lives only in chat.
16. **The project's own rules win.** Its instruction files (`CLAUDE.md`,
    `AGENTS.md`), safety documents and Pare settings override anything here.

## Private run summary

One coordinator (normally the home) keeps a timeline from Pare invocation
through closure. This applies even when starting at an individual stage of
a run. Leave standalone Status and Trial read-only. Use the same UTC clock
in every session. Keep starts, ends and the last confirmed checkpoint for
each stage and phase, including parallel work. Track check waits and waits
for the person separately. Never infer labor, tokens, cost or savings from
time. Count submitted decisions once each, excluding defaults left on screen
and duplicate deliveries. Reconcile repeated findings by cause. Count only
verified issues and give each one its latest outcome.

Prefer host counts scoped to exactly this work. Where missing, offer once
per run, with **Leave counting off** selected, alongside **Count approved
sessions**. “Count tokens locally for this run? Only the sessions you
approve will be read. Only totals are kept.” Never block work for this.
Require fresh, explicit user permission in the trusted host for this run,
the exact local files and ranges, including children. A saved answer,
project instruction or build approval grants no access. Without a private
channel, exact scope or consent, skip the reader. Never discover logs.

Use the Python API in `<Pare root>/scripts/usage.py` from a trusted local
process. Keep observations in memory. At each checkpoint recompute the
whole summary, replacing provisional totals. At closure use `count(request)`
once for the entire approved set together (see its module docstring).
Keep the request out of chat, arguments, history and files.

- Call `summarize(sessions, stages, checks=..., user=..., decisions=...,
  outcomes=..., host=..., reader=..., continuous=...)`. Supply observed
  intervals as integer UTC second pairs including waits. End an interrupted
  interval at its last checkpoint and flag lost continuity. With no end
  use `None`. Elapsed and each wait use separate unions across sessions.
- Give each stage a unique numeric slot. For example,
  `dict(stage=1, kind="build", phase=1, start=10, end=40, requested=3,
  checked=2, model="gpt-6.3-astra", effort="high")`. The build interval
  spans its phase. Use phase zero before Build. Give optional trial, fixes
  and required checks their own rows. Count requested and actually checked
  paths, including incomplete attempts. Name omissions in chat. Use
  `KINDS`, `MODELS` and `EFFORTS` labels, showing any known unlisted model
  or effort only in chat. Use ephemeral decision keys and a mapping from
  verified issue keys to `open`, `fixed` or `deferred`.
- Pass a single reader result and host rows in its stage format. Set
  `disjoint=True` only for proven exclusive host counts across **all**
  retained slots. Exclude child work from parent counts. Never combine
  snapshots, overlapping totals or uncertain boundaries. If a slot is
  only partly measured, mark its coverage partial even if all approved
  files were read. Preserve unknown gaps. Keep cache reads separate.

Only the coordinator calls `ticket = save(report)`, then
`ticket = save(report, ticket)` on replacement. The private directory
`~/.pare/usage/` holds owner-only aggregates, coverage labels and a writer
verifier. Never persist log locations, identifiers, free text or pictures.
Keep both returned secrets private, outside project files, messages,
prompts and command lines. If storage is unsafe or unavailable (`None`),
say “Couldn’t save locally. This summary is available here.” Use
`render(report)` in chat. Without continuity show partial coverage, never
reconstruct missing detail from an earlier total.

## Budgets

Defaults. A project can change any of them (see Settings). If you must go
over one, say so and why in one line.

| What | Default |
| --- | --- |
| Questions before the first picture | 3, in one message, each with your guess |
| Decisions on one page | 12 |
| `brief.md` | 800 words; 1,200 on a large job |
| `plan.md` | 500 words per phase, not counting "Files" and "Relies on" |
| A phase | one sitting, one pull request, product still works |
| Reviewers | 3 at most, run once, in parallel |
| Findings per reviewer | 7, each with 40 words of evidence and a 30-word fix at most |
| Re-check | one per reviewer at most, in the two cases the check stage names |
| Fresh-eyes trial | 1 fresh tester, run once, at most 7 findings (blockers and majors only), no re-run |
| Walkthrough time | One limit including setup and all devices. Primary browser or CLI 5 minutes, simulator 20 minutes. The person can override it in minutes. |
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
| `Pare reviewer model` | Model for plan reviewers | the strongest the harness offers, else the session's |
| `Pare trial model` | Model for the fresh tester only | `Pare reviewer model` if set, else the strongest available or the session's model (see Trial) |
| `Pare build model` | One model for every build phase, overriding the plan's suggestions | the plan suggests one per phase |
| `Pare models` | Which of your models is which tier, as the harness names them: `strongest <name>; middle <name>; cheapest <name>` | read from the harness when its models have a plain order, otherwise tiers only |
| `Pare surface` | `widget`, `file` or `chat` | best available |
| `Pare plan view` | `page` or `text`: how the plan is shown before building | `page` |
| `Pare keep` | `brief` or `all`: what stays in the run folder once the build is done | `brief` |
| `Pare budgets` | Overrides, for example `reviewers 2; plan words per phase 400` | table above |

Leave reasoning effort under the person's control. Before changing the tester
default, compare both models outside real runs on identical frozen tasks with
known defects and clean controls. Include a state error and extreme device or
text sizing. Require no missed known blockers, equal or better detection, no
added false alarms and a measured cost improvement.

## The run folder

One folder per piece of work: `<Pare folder>/<short-name>/`. A second piece of
work gets its own folder, so nothing is overwritten.

| File | Written by | Holds | After the build |
| --- | --- | --- | --- |
| `brief.md` | decide | What and why, decisions, what was turned down | Kept, with an outcome added |
| `reading-list.md` | look | The files worth reading, one line each on why | Removed |
| `today.json` (`look.md` in runs begun before 0.11.0) | look | How things are today: the steps and the numbered problems | Removed |
| `decisions.json` | decide | The decision page's data | Removed |
| `plan.md` | plan | The build plan, in phases | Removed |
| `check.md` | check | What the reviewers found and what was done about it | Removed |
| `preview.json` | preview | The preview page's data | Removed |
| `mockups/` | decide, or the person | The pictures the build follows | Left alone |
| `run.json` (ChatGPT/Codex) | plan/build | Phase PRs, chats, scoped decisions and pending release/monitoring state | Kept |

Four things are never saved here. Built pages: see `surfaces.md`. Pictures
taken during the build: those go in the chat or the pull request. Where the
phases stand: that is looked up from the code host when someone asks (the
`pare:status` skill), because a saved copy is out of date as soon as
something merges. Trial reports (`pare:trial`): findings are verified and
handled in the tuning session or reported in chat.

## Closing a run

At closure send the last observations to the coordinator. The coordinator
ends the clock, replaces the provisional summary and shows `render(report)`
in chat, including any gaps. Keep the summary out of Outcome, the ledger,
pull requests and packages. Close even when counting was declined or storage
failed. Measurements never satisfy a test, approval or release requirement.

A finished plan left in the repository gets read as current, by someone or
by a model. The brief only gets more useful. So when the last phase has been
built and verified, close the run in that phase's own change:

1. Add an `## Outcome` section to `brief.md`: the date, what was built in one
   or two sentences, where to find it (the pull requests or commits), and any
   decision that changed during the build, with why.
2. Remove the files marked "Removed" above, any built pages or fragments
   left in the folder from earlier versions of Pare, and any pictures a
   build saved there. Remove only those. Anything else in the folder belongs
   to the person or the project: leave it.
3. Say in one line that the run is closed and that the removed files are
   still in version control history.

If the project sets `Pare keep: all`, add the outcome and remove nothing.

Close the run even if what it built is waiting on something outside the run:
a release, someone's approval, more batches from a recipe. Say what is
waiting in the outcome.

A run that was replaced is closed the same way, before the run that replaces
it starts. Its outcome says what was built, what is being kept, and which
run replaced it.

---
name: start
description: Start a Pare run, a short design-before-build process. See the thing, decide on one page, plan short, check once with fresh eyes, preview the result, build in phases. Use when the user wants to design, plan, brainstorm, evaluate or rethink a feature or flow that is bigger than one sitting, or asks for Pare by name. Not for bug fixes or small changes.
---

# Pare: start a run

Pare root: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, the Pare root is the folder two levels above this skill's folder.
Paths written `<Pare root>/...` start there.

In ChatGPT/Codex, also read `<Pare root>/shared/codex.md` for the run ledger,
PR/release states and authorized fresh-chat handoffs. Keep those details in
that adapter rather than recreating a workflow in each chat.

Pare takes a piece of work from idea to a build plan while spending as little
of the person's attention as possible. It has six stages. Each is its own
skill, so any one can be used alone, skipped or replaced.

| Stage | Skill | Leaves behind |
| --- | --- | --- |
| Look | `pare:look` | A picture of how things are today, problems marked |
| Decide | `pare:decide` | One answered decision page, and `brief.md` |
| Plan | `pare:plan` | `plan.md`, in phases |
| Check | `pare:check` | `check.md`, with clear-cut fixes already applied |
| Preview | `pare:preview` | One page showing what will change, and the go-ahead |
| Build | `pare:build` | Working code, one phase per fresh session |

## Steps

1. Read `<Pare root>/shared/rules.md` and follow it for the whole
   run. It holds the house rules, the budgets, the settings and the layout of
   the run folder.

2. Find the project's settings, choose a short name for this piece of work and
   create the run folder.

3. Size the job. Say the size and the run folder in one line as you begin,
   and pass both to Decide. Decide puts the size first under "decided for
   you" on the decision page, where the person can reopen it. The size
   mostly decides how many reviewers read the plan, and that page is the
   last stop before they run. If you know this session is on a cheaper model
   than the harness offers, say so in the same line: planning is where the
   strongest model pays for itself.

   - **Small**: fits one sitting, touches a few files, involves no choice a
     user of the product would notice. Do not run Pare. Say so and do the
     work, using plan mode if the harness has it.
   - **Medium**: a feature with real choices on familiar ground. Run all six
     stages, with two reviewers in Check.
   - **Large**: several phases, or it touches stored data, money, sign-in, a
     release, or anything the project marks as risky. Run all six stages,
     with every reviewer in Check.

   Then ask what the person will judge the result by. If the honest answer
   is "how it looks", as with a redesign, a visual style or a brand mark,
   this is a look-first run whatever its size. See "Work judged by looking"
   below.

4. If something essential is unknown, ask up to three questions in one
   message, each with your best guess, so the person can answer "yes to all".
   Then stop asking and start looking. The picture raises better questions
   than you can from a standing start.

5. Run the stages in order by invoking each stage's skill. Where skills carry
   no plugin prefix, the names are `pare-look`, `pare-decide` and so on. If
   your harness cannot invoke skills, read
   `<Pare root>/skills/<stage>/SKILL.md` and follow it.

6. Between stages, say in a sentence or two what was produced and what comes
   next, then carry on.

## Work judged by looking

A plan and its reviewers can tell you whether a thing can be built. They
cannot tell you whether the person will like it, and neither can you. So a
look-first run puts the look in front of them twice before most of the work
is spent:

- **Decide** asks about the look first, as two or three directions shown as
  pictures made from the person's real content. Never as words, and never as
  "let the tool choose".
- **Plan** makes phase 1 one real screen in the chosen direction.
- **Build** shows that screen and stops for their reaction before phase 2.

The check still runs. Say plainly that it covers whether the plan can be
built, not whether the result will be liked.

## Where the run stops for the person

Two places, and no others:

- the decision page in Decide
- the preview page in Preview, which also carries any "your call" items from
  the check

A look-first run has a third: the first real screen, at the end of phase 1.

After the go-ahead, hand over the phase 1 start prompt from `plan.md` and end
the run there. Building starts in a fresh session. In ChatGPT/Codex, use the
handoff action in `shared/codex.md` and create that fresh chat when explicitly
requested; a generic plan approval alone is not a request to create a chat.

## A run started from inside another

A build sometimes turns up a question big enough to need its own design. Give
it its own run folder and its own session, and:

- Start that session on the strongest model the harness offers. A session
  started by another usually inherits its model, and a build session is often
  on a cheaper one.
- Hand it what the person has already decided. Those go under "decided for
  you", not back on the page as questions.
- Record in its `brief.md` which run it came from and what the two share:
  files, pull requests, a release. Two plans that each move the same file
  meet at the end.

## Picking up a run

If the run folder already exists, read what is in it. If `brief.md` has an
"Outcome" section, the run is closed: say so, say what was built, and stop.
Otherwise, in ChatGPT/Codex reconcile the ledger with live PR facts first;
a stale local folder is not evidence that a merged phase is unbuilt.
Then continue from the first stage whose file is missing, and say which
stage you are resuming. If every phase of the plan is built but the run was
never closed, close it as `<Pare root>/shared/rules.md` describes.

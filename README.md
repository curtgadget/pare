# Pare

Design before you build, without the paperwork.

Pare is a small set of agent skills for Claude Code, ChatGPT/Codex and
OpenCode. It takes a piece of work from idea to a checked build plan while
spending as little of your attention, and as few tokens, as it can. It is
for people who want a recommendation and a picture, not a 60-page design
document and 140 questions.

You answer on one page. Every decision arrives with a recommended answer
already selected and a reason beside it, so you change only what you disagree
with.

<img src="docs/images/decision-page.png" width="700" alt="A Pare decision page: two decisions, each with a recommended option already selected and a one-line reason, a list of small choices made for you, and one button to send your answers.">

## Start here

One command starts everything. Type `/pare:start` and say what you want, in a
sentence or as a link to an issue:

```text
/pare:start rethink the first-run setup; too many people quit on screen three
```

1. It looks, then shows you the decision page. Change what you disagree with
   and send. The first small choice listed is how big Pare thinks the job
   is, which sets how many reviewers read the plan. Reopen it if you
   disagree.
2. It plans, has the plan checked, and shows you the preview page. Press "Go
   ahead and build", or "Change this first" and say what.
3. It hands you a one-line prompt for each phase, such as
   `Build phase 1 of docs/pare/first-run/plan.md`. Start each phase in a fresh
   session. Where the tool can start sessions itself, a finished phase offers
   to start the next one.

For a small job it tells you to skip Pare and just build. Not installed yet?
[Install](#install) is next.

## Install

You need:

- **One of:** Claude Code, ChatGPT desktop or Codex in a local project
  session, or OpenCode.
- **Python 3.** A small script builds the pages, using only the standard
  library. Without Python, Pare fills the page template by hand.
- **Helper agents in your tool,** for the check stage. Without them Pare
  skips the check and says so.
- **A way for the agent to ask your code host about pull requests,** such as
  the GitHub command line, for `/pare:status`.

Pare is used daily on macOS, and its tests run on Linux. Windows has not been
tried.

Install the whole plugin, not single skills: the skills read shared rules,
reviewers and page templates from the rest of it, and stop if those are
missing.

### Claude Code

```sh
claude plugin marketplace add curtgadget/pare
claude plugin install pare@pare
```

Start a new session afterwards so the commands load. To update later:

```sh
claude plugin marketplace update pare
claude plugin update pare@pare
```

### ChatGPT desktop and Codex

Use a local project chat: Pare reads your project and runs its script, so a
cloud-only chat cannot run it.

```sh
codex plugin marketplace add curtgadget/pare
codex plugin add pare@pare
```

Open a new local project chat afterwards and pick `pare:start`, or ask for
Pare by name. To update later:

```sh
codex plugin marketplace upgrade pare
codex plugin add pare@pare
```

No `codex` command, or rather upload an archive in ChatGPT desktop? Both
routes, and how to check the install, are in
[the harness guide](docs/harnesses.md#chatgpt-desktop-and-codex).

### OpenCode

OpenCode has no plugin format, so an installer copies the pieces into place.
From a clone of this repository:

```sh
python3 adapters/opencode/install.py
```

[The harness guide](docs/harnesses.md#opencode) has the options and what has
been tested there.

## How it works

`/pare:start` runs six stages in order. Each stage is its own skill, so you
can also run one alone, skip one, or replace one.

| | Command | What you get |
| --- | --- | --- |
| **Start here** | `/pare:start` | Sizes the job and runs the six stages below, in order. This is the one to type. |
| 1. Look | `/pare:look` | One picture of how things are today, with the problems marked on it |
| 2. Decide | `/pare:decide` | The decision page above. The small choices are made for you and listed, so you can object. |
| 3. Plan | `/pare:plan` | A short build plan in phases, with the exact words people will see and how the phases ship |
| 4. Check | `/pare:check` | Fresh reviewers, who have not seen the conversation, read the plan against the code once. Clear-cut fixes are applied. Only real judgment calls come back to you. |
| 5. Preview | `/pare:preview` | One page showing what will change, before anything is built |
| 6. Build | `/pare:build` | One phase per fresh session, verified against its "done when" list |
| Any time | `/pare:status` | Which phases are built, open, merged or waiting, and what to merge next. Asking "where are we?" works too. |

Status is looked up from your code host each time, so it cannot be out of
date.

It stops for you twice: at the decision page, and at the preview page. The
preview shows today and after side by side, then the phases:

<img src="docs/images/preview-what-changes.png" width="700" alt="A Pare preview page: a summary, a button saying one question needs your answer, today and after paired row by row with problems marked and each step tagged changed, moved or removed, and the build listed as three phases.">

It ends with the one part of the page drawn to stand out: anything still yours
to decide, and the go-ahead.

<img src="docs/images/preview-go-ahead.png" width="700" alt="The end of a Pare preview page: one question left by the reviewers with a recommended answer selected, a one-line recap, a ticked box to save the plan files, and two buttons, Go ahead and build, and Change this first.">

When the work is judged by how it looks, such as a redesign, the look is the
first question and every option is a picture. Pare then builds one real
screen and stops a third time for your reaction, before it builds the rest.

<img src="docs/images/look-decision.png" width="700" alt="A Pare decision about a look: three directions for a home screen, each shown as a wide picture of the real first screen, with the recommended one selected and a reason under it.">

This is how the page looks in ChatGPT and in a browser. In Claude the
pictures arrive in the chat just above the page, each marked with a letter,
and the options name them.

In a terminal the pages open in your web browser, and the button copies
your answers for you to paste back. On a remote machine with no browser, Pare
asks the same questions as a short numbered list.

To try the pages without installing anything, open
[`examples/decisions.html`](examples/decisions.html),
[`examples/look.html`](examples/look.html) and
[`examples/preview.html`](examples/preview.html) in a browser.

## What happened when we used it

Pare's first real run was a four-phase feature in a web and phone app: an
interactive walkthrough for a complex editor.

- **46 minutes** from `/pare:start` to the go-ahead. About half of that was
  the person reading the two pages.
- **Three messages typed.** One was the decision page's answers and one was
  "go ahead".
- **One reviewer, four real faults**, one of which would have wiped a user's
  work. Three more things it could not confirm also turned out to be real.
- **The plan survived the build.** The builders hit 12 places where it was
  wrong or incomplete, fixed and recorded each one, and needed the person
  once.

For scale, here is the design stage of that first run beside the design stage of a
similar feature in the same codebase, done earlier with the heavier process
Pare grew out of (see [Where it comes from](#where-it-comes-from)).

| Design stage | Heavier process | Pare |
| --- | --- | --- |
| Working time | 7.3 hours | 0.5 hours |
| Times stopped to decide | 45 prompts | 2 pages |
| Reviewer runs | 28 | 1 |
| Words written to files | 39,000 | 5,900 |
| Tokens | 16 times as many | 1 |

This is one run of each, on different features, so read it as a direction and
not a benchmark. The build stages are not compared.

The fourth run failed, and it is the most useful one here. It was a
redesign of a personal site. Pare asked eleven questions. The only one about
the look came last, in words, and the answer Pare had pre-selected was to
let a design tool choose at random. Five phases were built before the person
saw a single screen, and they hated it. The reviewers had passed the plan,
correctly: it could be built. Nobody had asked the only question that
mattered in a way that could be answered.

The other runs, and where Pare turned out to be thin, are in
[`docs/runs.md`](docs/runs.md).

## The rules, and what is behind them

Each rule comes from something we measured or something that went wrong.
These are the ones that shape what you see:

| Rule | Where it comes from |
| --- | --- |
| Every question comes with a recommended answer and a reason | Asked one at a time with no recommendation, 134 of 144 prompts were answered with the first option, usually within a minute |
| Decisions are batched on one page | Every single prompt makes the model re-read the whole conversation |
| Small choices are made for you and listed | Most of those 144 prompts had one sensible answer |
| Fresh reviewers run once | Re-checking one plan found 12, then 19, then 22 problems. More passes find more; they do not converge. |
| How the work reaches people is always the person's decision | Pare picked an update route as a small choice. Six phases later the person reversed it, after work had gone into making that route possible. |
| A choice about a look is shown as pictures, and comes first | A redesign's direction was question 11 of 11, described in words. It was accepted on trust in five minutes and hated five phases later. |
| Where a run stands is looked up, never saved | "What phases are left?" and "what order do I merge these?" were asked in every run of three or more phases. Each session's own idea of the run was a copy, and the copies were stale. |

The full table is in
[`docs/runs.md`](docs/runs.md#the-rules-and-what-is-behind-them). The rules
every stage follows are in [`shared/rules.md`](shared/rules.md). The rest are
in the skill for the stage they govern.

## While a run is going

[Start here](#start-here) covers beginning a run. This is what happens after.

Each piece of work gets its own folder, `docs/pare/<short-name>/` by default.
While the build is going it holds the plan and the notes a fresh session
needs. When the last phase is built, Pare closes the run: it adds the outcome
to `brief.md`, the record of what was decided and what was turned down, and
removes the temporary planning files, which are by then out of date. In
ChatGPT and Codex the run's record, `run.json`, is kept as well. Everything
removed is still in version control history. To pick a run up again, run `/pare:start` on the
same work. To see where it stands, run `/pare:status`.

Any stage also works alone. `/pare:decide` is useful whenever several
decisions need your answer at once, and `/pare:check` will read any plan.

If you change your mind once the build has started, say so. Pare either
amends the run in place, when what is built still stands, or closes it as
"replaced by" and starts a new one that keeps your earlier answers.

## ChatGPT and Codex runs

Here Pare also keeps a small `run.json` beside the plan, so a fresh chat can
check phase pull requests, branches, tested commits and release holds
against current facts. Ready for review, allowed to merge and ready to
release are kept apart: a finished pull request can be ready for review
while its release is held. This record has not yet been through a whole run.
`/pare:status` works here as everywhere, and where the record and the code
host disagree, the code host is right.

Decision and preview pages share the original Pare design with Claude.
ChatGPT adds saved-choice restoration and submission through its chat bridge,
with a copy fallback if submission is unavailable. A **Start phase N in a fresh chat** action sends
a request back to the current chat. The agent creates the new chat only after
your explicit request, carrying the plan location and chosen build model.
The originating chat can continue monitoring an authorized deployment.

See [the Codex workflow](shared/codex.md) for ledger commands and recovery,
and [compatibility checks](docs/codex-validation.md) for what is tested.

## Which model to use where

Planning is a small part of a run's cost and most of its judgment. Building is
most of the cost and, with a clear plan, the least judgment. In the first run
planning was about a tenth of the tokens, and in the second about a sixth.

| Stage | Model | Why |
| --- | --- | --- |
| Look | Any capable model | It gathers and draws |
| Decide, Plan | The strongest you have | What to recommend, and being right about the existing code |
| Check | The strongest you have, for the reviewers | They are the safety net |
| Build | The plan suggests one for each phase | The strongest where a phase sets a look or carries the riskiest assumption, a cheaper one where the plan leaves little to judge |

Every phase names a tier: strongest, middle or cheapest. Where the tool has
one family of models, Pare adds the name. Where you have models from several
providers, as in OpenCode, there is no order Pare can read off a list, so it
asks once and you can save the answer as `Pare models`.
The runs behind this table are in
[`docs/runs.md`](docs/runs.md#which-model-to-use-where).

## When not to use it

- **Small jobs.** If it fits one sitting and involves no choice a user would
  notice, just build it. `/pare:start` will say so.
- **Emergencies.** Fix first, design after.
- **A video, an illustration, a piece of music.** Pare now handles work
  judged by looking when it is a product screen or a site: it shows
  directions as pictures and stops after one real screen. For work that is
  only a look, with nothing to plan or check behind it, make rough versions
  and react to them.
- **Harnesses without subagents.** The check needs a reviewer that has not
  seen the conversation. Without one, Pare skips the check and says so.

## How Pare differs from similar tools

Several tools now plan before building, and many of Pare's ideas are shared.
[Spec Kit](https://github.com/github/spec-kit) recommends an answer to each
question it asks. [Superpowers](https://github.com/obra/superpowers) makes
small calls itself and has one fresh reader check a design.
[gstack](https://github.com/garrytan/gstack) decides most questions by fixed
principles and saves matters of taste for the end. Superpowers and gstack
both show design options as pictures. Spec Kit marks work that can run in
parallel.

What Pare does that we have not found elsewhere, as of November 2026:

| | Pare | Others |
| --- | --- | --- |
| Answering | Every decision on one page in the chat, recommended answers already selected, one button sends them all | One question at a time, or a list in text; pictures in a separate browser tab |
| Before building | A picture of how things work today with the problems marked, then a page of today beside after, with the phases | Design options or a written plan; nothing shows today beside after |
| Afterwards | Only the brief is kept; the plan is removed once built | [Spec Kit](https://github.com/github/spec-kit) and [OpenSpec](https://github.com/Fission-AI/OpenSpec) keep specs as the lasting record by design |
| Size | About 12,600 words of instructions in total | Single planning skills of 5,000 to 8,000 words in some tools |

Every rule in Pare also comes with the failure on a real run that caused it
([`docs/runs.md`](docs/runs.md)).

Choose something else if you want:

- **A lasting spec** that records how the system works: Spec Kit or OpenSpec.
- **Test-first building** and a mature way of running many tasks:
  Superpowers.
- **Separate reviews** from a product, design and engineering point of
  view: gstack.
- **A team process** with many roles: [BMAD](https://github.com/bmad-code-org/BMAD-METHOD).

Pare is for one or two people who want to decide quickly, looking at
pictures, in the chat, and keep little paperwork afterwards. It has been
proven by one person on three projects; the tools above have many users.

## Settings

Optional. Put one line per setting in `.pare/config.md` at the project root,
or in the project's `CLAUDE.md` or `AGENTS.md`, or in the message that starts
the run.

```text
Pare folder: docs/design
Pare reviewers: code-truth, build-ready, smaller, release-safety
Pare reviewer reading: docs/SAFETY.md, docs/copy-rules.md
Pare reviewer model: opus
Pare build model: sonnet
Pare models: strongest <provider/model>; middle <provider/model>; cheapest <provider/model>
Pare surface: file
Pare plan view: text
Pare keep: all
Pare budgets: reviewers 2; plan words per phase 400
```

`release-safety` stands for a reviewer of your own (see
[Making it yours](#making-it-yours)). The three built in are `code-truth`,
`build-ready` and `smaller`.

The full list and the defaults are in [`shared/rules.md`](shared/rules.md).
Prefer text to pages? `Pare plan view: text` summarises the plan in the chat
with the same go-ahead question.

## Making it yours

Pare is meant to be taken apart.

- **Add a reviewer.** Write a subagent that follows
  [`shared/reviewer-contract.md`](shared/reviewer-contract.md) and add its
  name to `Pare reviewers`. A project-level agent works; it does not have to
  live in this plugin.
- **Replace a stage.** Each stage reads and writes plain files in the run
  folder (listed in `shared/rules.md`). Any skill that leaves the same files
  behind can stand in for it.
- **Change the pages.** The decision page and the preview page share one
  template, [`templates/page.html`](templates/page.html), and one script,
  [`templates/page.js`](templates/page.js).
  [`scripts/build_page.py`](scripts/build_page.py) fills them from a small
  JSON file into a single self-contained page. Pass `--template` to use your
  own; it must contain the `/*PARE_DATA*/` marker.
- **Run somewhere else.** What differs between harnesses (how a page is shown,
  how answers come back) is kept in
  [`shared/surfaces.md`](shared/surfaces.md).

## Layout

```text
.claude-plugin/   Claude Code plugin and marketplace manifests
.codex-plugin/    ChatGPT and Codex manifest (.agents/plugins/ is its catalog)
plugin.json       the portable manifest
adapters/         installers for harnesses with no plugin format (OpenCode)
docs/             how Pare runs in each harness, and this page's images
skills/           start, look, decide, plan, check, preview, build, status
agents/           the three built-in reviewers
shared/           house rules, reviewer contract, surfaces, the ChatGPT guide
templates/        the page behind the decision page and the preview page
scripts/          build_page.py, pack.py, run_state.py, screenshots.py (Python standard library only)
examples/         sample data for the pages, and the pages built from it
tests/            checks for the pages, the saved record and the browser behaviour
```

## Working on Pare

```sh
python3 scripts/build_page.py examples/decisions.json examples/decisions.html
python3 scripts/build_page.py examples/preview.json examples/preview.html
python3 scripts/build_page.py examples/look.json examples/look.html
python3 scripts/screenshots.py
python3 -m unittest discover -s tests
node --check templates/page.js
claude plugin validate .
```

`screenshots.py` remakes the images on this page from the example data, and
needs Chrome or Chromium. The browser checks in `tests/browser.cjs` need
Playwright; [`docs/codex-validation.md`](docs/codex-validation.md) has the
commands. An installed copy of Pare is a snapshot: after
changing files here, raise the version in the three manifests and run
`claude plugin update pare@pare`.

## Contributing

Pare changes after each real run. If something goes wrong on yours,
[open an issue](https://github.com/curtgadget/pare/issues) saying what you
asked for and what Pare did. To change Pare itself, see
[Working on Pare](#working-on-pare), run the tests, and keep it generic: no
names from your own projects.

## Where it comes from

Pare grew out of using Google's
[Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model)
(EGM), which builds on Dave Rensin's article "Elephants, Goldfish, and the New
Golden Age of Software Engineering". It is the "heavier process" in the
comparison above. Pare contains no text from EGM. It keeps these ideas from
it:

- reviewers that start with no memory of the conversation
- a design settled before code is written
- plain language, and critique before praise
- a written record of what was turned down and why
- a cap on how often anything is re-reviewed

And it changes these:

- it recommends an answer every time, where EGM forbids ranking options
- it batches decisions on one visual page, where EGM asks one per turn
- it runs two or three reviewers once, where a full EGM review runs about ten
  across five stages
- it writes a short brief and a short plan, with word budgets
- it shows the finished plan as a picture before anything is built
- it stops for the person twice, not after every stage

EGM is the better fit for a team that reviews design documents together. Pare
is for one or two people who need to get to a good plan quickly.

## Status

Version 0.9.7.

- **Proven in Claude Code:** twenty-three runs on real work, more than 100
  phases, on three models. Medium jobs with two reviewers and large ones
  with three. A trial phase before the build. The wording section, the
  shipping line and the release route as a decision. The look as the first
  decision, in pictures, and the stop after the first real screen. In
  Claude, pictures sent into the chat with the page under them: eight pages
  in three runs, every one answered from the page. A model suggested per
  phase. The tuning phase. Handing a phase on. Closing a run. A run started
  from inside another.
- **Observed in ChatGPT/Codex:** one run of four phases, with three fresh
  reviewers and both pages answered in the chat, before the saved record
  existed. See [validation details](docs/codex-validation.md).
- **Loads and runs one stage:** OpenCode.
- **Checked by a tool:** NVIDIA's SkillEvaluator loads every skill in six
  agent tools and passes each skill's security scan. One live trial was too
  small to measure anything.
- **Not yet proven on a real run:** phases marked to run side by side, and
  a model stepped down when one has run out. A skill stopping when the
  shared rules are missing. A dropped phase in the ChatGPT record.
  `/pare:status`, used once. The `Pare models` setting. Amending or
  replacing a run. A whole run in a terminal.

What goes wrong on each real run is fed back in here; see
[Contributing](#contributing) to report yours.

## Licence

Apache 2.0. See [`LICENSE`](LICENSE).

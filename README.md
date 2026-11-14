# Pare

Design before you build, without the paperwork.

Pare is a small set of agent skills that takes a piece of work from idea to a
build plan while spending as little of your attention, and as few tokens, as
it can. It is for people who want a recommendation and a picture, not a
60-page design document and 140 questions.

## How it works

Six stages. Each is its own skill, so you can run the whole thing, run one
stage alone, skip one, or replace one.

| Stage | Command | What you get |
| --- | --- | --- |
| Look | `/pare:look` | One picture of how things are today, with the problems marked on it |
| Decide | `/pare:decide` | One page with every decision, a recommended answer already selected for each. Change what you disagree with and send once. |
| Plan | `/pare:plan` | A short build plan in phases |
| Check | `/pare:check` | A few fresh reviewers read the plan against the code, once. Clear-cut fixes are applied. Only real judgment calls come back to you. |
| Preview | `/pare:preview` | One page showing today and after side by side, the phases, what the reviewers found and anything still yours to decide, which is the one part of the page drawn to stand out. Nothing is built until you say so. |
| Build | `/pare:build` | One phase per fresh session, verified against its "done when" list |

`/pare:start` sizes the job and runs the stages in order. For small jobs it
tells you to skip Pare and just build.

It stops for you in two places only: the decision page, and the preview page
before building starts.

To see both pages without installing anything, open
[`examples/decisions.html`](examples/decisions.html) and
[`examples/preview.html`](examples/preview.html) in a browser.

Prefer text to pages? Set `Pare plan view: text` and the plan is summarised in
the chat with the same go-ahead question.

## The rules it works by

All of them are in [`shared/rules.md`](shared/rules.md). The short version:

- Plain words, picture first, short turns.
- Every question comes with a recommended answer and a reason.
- Small choices are made for you and listed, so you can object.
- Decisions are batched on one page, never asked one at a time.
- Fresh reviewers run once. More passes find more, but do not make the build
  safer.
- Everything a later session needs is in the run folder.

## Install

Claude Code:

```
claude plugin marketplace add <path or repository of this folder>
claude plugin install pare@pare
```

Start a new session afterwards so the commands load.

ChatGPT desktop, Codex and OpenCode are covered in
[`docs/harnesses.md`](docs/harnesses.md), along with what has and has not
been tested in each.

## Use

```
/pare:start rethink the first-run setup; too many people quit on screen three
```

Each piece of work gets its own folder, `docs/pare/<short-name>/` by default,
holding the picture, the decision page, `brief.md`, `plan.md` and `check.md`.

## Settings

Optional. Put one line per setting in `.pare/config.md` at the project root,
or in the project's `CLAUDE.md` or `AGENTS.md`, or in the message that starts
the run.

```
Pare folder: docs/design
Pare reviewers: code-truth, build-ready, smaller, release-safety
Pare reviewer reading: docs/SAFETY.md, docs/copy-rules.md
Pare reviewer model: sonnet
Pare surface: file
Pare plan view: text
Pare budgets: reviewers 2; plan words per phase 400
```

The full list and the defaults are in [`shared/rules.md`](shared/rules.md).

## Making it yours

Pare is meant to be taken apart.

- **Add a reviewer.** Write a subagent that follows
  [`shared/reviewer-contract.md`](shared/reviewer-contract.md) and add its
  name to `Pare reviewers`. A project-level agent works; it does not have to
  live in this plugin.
- **Replace a stage.** Each stage reads and writes plain files in the run
  folder (listed in `shared/rules.md`). Any skill that leaves the same files
  behind can stand in for it.
- **Change the pages.** The decision page and the preview page are one
  self-contained file, [`templates/page.html`](templates/page.html), filled
  from a small JSON file by [`scripts/build_page.py`](scripts/build_page.py).
  Pass `--template` to use your own.
- **Run somewhere else.** What differs between harnesses (how a page is shown,
  how answers come back) is kept in
  [`shared/surfaces.md`](shared/surfaces.md).

## Layout

```
.claude-plugin/   Claude Code plugin and marketplace manifests
.codex-plugin/    ChatGPT and Codex manifest (.agents/plugins/ is its catalog)
plugin.json       the portable manifest
adapters/         installers for harnesses with no plugin format (OpenCode)
docs/             how Pare runs in each harness
skills/           start, look, decide, plan, check, preview, build
agents/           the three built-in reviewers
shared/           house rules, reviewer contract, surfaces
templates/        the page behind the decision page and the preview page
scripts/          build_page.py and pack.py (Python standard library only)
examples/         sample data for both pages, and the pages built from it
```

## Working on Pare

```
python3 scripts/build_page.py examples/decisions.json examples/decisions.html
python3 scripts/build_page.py examples/preview.json examples/preview.html
claude plugin validate .
```

An installed copy is a snapshot. After changing files here, raise the version
in `.claude-plugin/plugin.json` and run `claude plugin update pare@pare`.

## Where it comes from

Pare grew out of using Google's
[Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model)
(EGM), which builds on Dave Rensin's article "Elephants, Goldfish, and the New
Golden Age of Software Engineering". Pare contains no text from EGM. It keeps
these ideas from it:

- reviewers that start with no memory of the conversation
- a design settled before code is written
- plain language, and critique before praise
- a written record of what was turned down and why
- a cap on how often anything is re-reviewed

And it changes these:

- it recommends an answer every time, where EGM forbids ranking options
- it batches decisions on one visual page, where EGM asks one per turn
- it runs three reviewers once, where a full EGM review runs about ten across
  five stages
- it writes a short brief and a short plan, with word budgets
- it shows the finished plan as a picture before anything is built
- it stops for the person twice, not after every stage

EGM is the better fit for a team that reviews design documents together. Pare
is for one or two people who need to get to a good plan quickly.

## Status

Version 0.1.0. Not yet proven on a full piece of work. The first real run
will be measured for time, tokens and prompts, and what goes wrong will be
fed back in here.

## Licence

Apache 2.0. See [`LICENSE`](LICENSE).

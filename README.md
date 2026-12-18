# Pare

Pare plans the next piece of work with you before your coding agent builds
it. It shows you how things work today, puts every decision on one page with
its recommended answer already picked, has the plan checked by fresh eyes, and
shows you what will change before any code is written.

**Public beta.** This branch holds the unreleased 0.14.0 candidate, including
0.13.0. Pare has been shaped by about twenty-five real runs,
all by one person and nearly all in the Claude desktop app. If your first run
goes wrong, that is the most useful thing you can
[tell us](https://github.com/curtgadget/pare/issues/new?template=bug.yml).

<img src="docs/images/decision-page.gif" width="700" alt="A Pare decision page being answered: two picks are changed, a note is typed, and one button sends every answer back to the chat.">

On the last four jobs, getting from an idea to a checked plan took 32 to 66
minutes, and each needed two answers from the person: one decision page and
one go-ahead.

## Table of contents

- [How it works](#how-it-works)
- [Installation](#installation)
  - [Claude Code](#claude-code)
  - [ChatGPT and Codex](#chatgpt-and-codex)
  - [OpenCode](#opencode)
  - [Antigravity](#antigravity)
- [The basic workflow](#the-basic-workflow)
- [When not to use it](#when-not-to-use-it)
- [How Pare differs](#how-pare-differs)
- [Settings](#settings)
- [Contributing](#contributing)
- [License](#license)

## How it works

You start it with what you want:

```text
/pare:start rethink the first-run setup; too many people quit on screen three
```

Your agent doesn't start writing code. It first looks at how that part of your
product works today and shows it to you as one picture, each problem numbered
on its step with its evidence. The same picture opens the decision page,
and each problem says which question deals with it.

Then it asks what only you can decide, all on one page. Every question already
has its recommended answer selected, with the reason beside it, so you change
only what you disagree with and press send. The small choices it made itself
are listed underneath, where you can object to any of them.

It writes a short plan in phases. Reviewers who have not seen your
conversation check it against the code, once. Then you see the result on one
page: today beside after, the phases, and anything still yours to decide.
Nothing is built until you say go.

If a change depends on a permission or feature that can differ between
testing and deployment, the plan says what the deployment account must be
able to do and how to prove it. [Release waits for that evidence](docs/guide.md#deployment-checks).

For scale: on its first real job the design took 46 minutes, against 7.3
hours for a similar feature with the heavier process Pare grew out of. One
run of each, so read it as a direction. What happened on every run since is
in [docs/runs.md](docs/runs.md).

Each phase is built in a fresh session, and Pare tells you which phases can be
built at the same time. When a phase is ready, the session that started it
offers to merge it and start the phases that follow. In the Claude desktop
app that is the session where you agreed the plan, and the offer is one
button. In a terminal you start a phase by pasting its start prompt, and
that phase's own session makes the offer. When the last phase is done, Pare
keeps a short record of what was decided and removes the rest.

## Installation

You need Python 3 and one of the tools below. Install the whole plugin, not
single skills: the skills share rules, reviewers and page templates, and stop
if those are missing. How far Pare has been tried in each tool is in
[one table](docs/harnesses.md#what-has-been-tested).

### Claude Code

Proven in the Claude desktop app, where the pages show inside the chat. In a
terminal the pages open in your browser and you paste your answers back;
nobody has finished a whole run that way yet.

```sh
claude plugin marketplace add curtgadget/pare
claude plugin install pare@pare
```

Start a new session afterwards. To update:

```sh
claude plugin marketplace update pare
claude plugin update pare@pare
```

### ChatGPT and Codex

Use a local project chat; Pare reads your project and runs a small script.

```sh
codex plugin marketplace add curtgadget/pare
codex plugin add pare@pare
```

Open a new chat afterwards. To update, run `codex plugin marketplace upgrade pare`
and then the second command again. Other ways to install, including an
archive upload in ChatGPT desktop, are in [the harness guide](docs/harnesses.md#chatgpt-desktop-and-codex).

### OpenCode

From a clone of this repository:

```sh
python3 adapters/opencode/install.py
```

See [the harness guide](docs/harnesses.md#opencode) for the options.

### Antigravity

```sh
git clone https://github.com/curtgadget/pare.git ~/.gemini/config/plugins/pare
```

Start a new conversation, then use `/start`. To update, run
`git -C ~/.gemini/config/plugins/pare pull`. More in
[the harness guide](docs/harnesses.md#antigravity).

## The basic workflow

1. **start**: Sizes the job and runs the stages below in order. For a small
   job it tells you to skip Pare and just build.
2. **look**: One picture of how things work today, each problem numbered
   with its evidence. It opens the decision page.
3. **decide**: The decision page. Your recommended answers are already
   selected; the small calls are made for you and listed.
4. **plan**: A short plan in phases: what each changes, the exact words
   people will see, how the phases ship, and which model suits each.
5. **check**: Two or three reviewers who have not seen the conversation read
   the plan against the code, once. Clear fixes are made; only real judgment
   calls come back to you.
6. **preview**: One page of today beside after, then the go-ahead.
7. **build**: One phase per fresh session, checked against its own "done
   when" list. When work is judged by how it looks, the first phase is one
   real screen, and Pare stops for your reaction before the rest.

Choose a finish on the decision page. Preview repeats the choice and what it
leaves out. **Focused walkthrough and fixes** runs one fresh-eyes attempt on
the assembled product. **Known fixes only** applies fixes already verified.
**Finish after phase checks** closes after the required checks. You can say
“skip the walkthrough” even after it starts. Required checks and verified
fixes continue. [Finish choices and optional local usage counts](docs/guide.md#choose-how-to-finish)

**status** works at any point: which phases are built, open, merged or
waiting, and what can start now. Asking "where are we?" works too.
**trial** runs one fresh-eyes walkthrough of the running product cold, with
no code context, at the start of tuning or on its own.

Each stage is its own skill, so you can run one alone: `/pare:decide` whenever
several decisions need your answer, `/pare:check` on any plan, or `/pare:trial`
on any runnable build.

<img src="docs/images/preview-what-changes.png" width="700" alt="A Pare preview page: today and after paired row by row with problems marked, and the build listed as three phases.">

## When not to use it

- **Small jobs.** If it fits one sitting and involves no choice a user would
  notice, just build it.
- **Emergencies.** Fix first, design after.
- **Work that is only a look,** such as a video or an illustration. Make rough
  versions and react to them.
- **When you want a lasting spec** that records how the system works. Pare
  removes its plan once it is built. [Spec Kit](https://github.com/github/spec-kit)
  and [OpenSpec](https://github.com/Fission-AI/OpenSpec) keep one.

## How Pare differs

Recommending answers, reviewing with fresh eyes and showing designs as
pictures are now common; [Superpowers](https://github.com/obra/superpowers)
and [gstack](https://github.com/garrytan/gstack) do all three. What we have
not found elsewhere:

- **Every decision on one page, inside the chat,** answered with one button.
- **Today beside after,** shown as a page before anything is built.
- **Little left behind:** only the record of what was decided.

Pare is for one or two people who want to decide quickly and visually. Every
rule in it comes with the failure on a real run that caused it. The full
comparison is in [the guide](docs/guide.md#how-pare-differs-from-similar-tools).

## Settings

All optional. Put one line per setting in `.pare/config.md`, or in your
`CLAUDE.md` or `AGENTS.md`:

```text
Pare folder: docs/design
Pare reviewer model: opus
```

The full list, and how to add your own reviewers or replace a stage, are in
[the guide](docs/guide.md).

## Contributing

Pare changes after each real run. If something goes wrong on yours,
[open an issue](https://github.com/curtgadget/pare/issues/new?template=bug.yml) saying what you
asked for and what Pare did. To work on Pare itself, see
[the guide](docs/guide.md#working-on-pare).

## License

MIT. See [LICENSE](LICENSE).

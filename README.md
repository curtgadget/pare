# Pare

Pare helps you plan a change with your coding agent. You see how things work
today and answer the open questions on one page. Fresh reviewers check the
plan against your code before you decide whether to build it.

You also [choose how the build finishes](#choose-how-to-finish). Have a fresh
tester try a key task, fix only known issues, or stop after the required
checks. At the end, Pare shows how long each pull request was open.

**Public beta.** See [what's new in 0.14.0](CHANGELOG.md)
and [what's been tested in each tool](docs/harnesses.md#what-has-been-tested).

<img src="docs/images/decision-page.gif" width="700" alt="A Pare decision page being answered: two picks are changed, a note is typed, and one button sends every answer back to the chat.">

## Table of contents

- [How it works](#how-it-works)
- [Installation](#installation)
  - [Claude Code](#claude-code)
  - [ChatGPT and Codex](#chatgpt-and-codex)
  - [OpenCode](#opencode)
  - [Antigravity](#antigravity)
- [The basic workflow](#the-basic-workflow)
- [Choose how to finish](#choose-how-to-finish)
- [Time and token usage](#time-and-token-usage)
- [When not to use it](#when-not-to-use-it)
- [How Pare differs](#how-pare-differs)
- [Settings](#settings)
- [Contributing](#contributing)
- [License](#license)

## How it works

Start with what you want to change. Here's an example in Claude Code.

```text
/pare:start rethink the first-run setup; too many people quit on screen three
```

Your agent maps the current steps in one picture, marking each problem
and the evidence for it. The same picture opens the decision page, where
you can see which question deals with each problem.

Then it asks what only you can decide, all on one page. Where Pare has a
recommendation, it selects that answer and explains why. Change any picks,
add notes and send the page back. The small choices Pare made itself are
listed underneath, where you can object to any of them.

It writes a short plan in phases. Reviewers who have not seen your
conversation check it against the code. Preview shows today and after side
by side, the phases, your chosen finish and anything still yours to decide.
Nothing is built until you say go.

If a change depends on a permission or feature that can differ between
testing and deployment, the plan says what the deployment account must be
able to do and how to prove it. [Release waits for that evidence](docs/guide.md#deployment-checks).
If merging deploys the change, the merge waits too.

Each phase gets a fresh session. Where your tool can open visible sessions,
Pare starts the ready phases when you give the go-ahead. Merge a pull
request yourself and tell Pare, or [approve one merge while checks run](docs/guide.md#merging-while-checks-run).
Any push cancels that approval. Pare confirms the merge before starting
the named phases. In a terminal, paste each start prompt into a new session.
Publishing needs separate permission.

## Installation

You need Python 3 and one of the tools below. Install the whole plugin so
the skills can find their shared rules, reviewers and page templates.

### Claude Code

In the Claude desktop app, the pages appear in the chat. In a terminal,
the pages open in your browser and you paste your answers back.

```sh
claude plugin marketplace add curtgadget/pare
claude plugin install pare@pare
```

Start a new session and use `/pare:start`. To update Pare later, run both
commands below.

```sh
claude plugin marketplace update pare
claude plugin update pare@pare
```

### ChatGPT and Codex

Use a local project chat where Pare can read your project and run Python.

```sh
codex plugin marketplace add curtgadget/pare
codex plugin add pare@pare
```

Open a new chat and ask Pare to start. To update, run
`codex plugin marketplace upgrade pare` and then `codex plugin add pare@pare`
again. The [harness guide](docs/harnesses.md#chatgpt-desktop-and-codex)
also covers archive upload in ChatGPT desktop.

### OpenCode

Run the installer from a clone of this repository.

```sh
python3 adapters/opencode/install.py
```

Mention `@pare-start` to begin. See [the harness guide](docs/harnesses.md#opencode)
for the options.

### Antigravity

```sh
git clone https://github.com/curtgadget/pare.git ~/.gemini/config/plugins/pare
```

Start a new conversation, then use `/start`. To update, run
`git -C ~/.gemini/config/plugins/pare pull`. More in
[the harness guide](docs/harnesses.md#antigravity).

## The basic workflow

**Start** sizes the job. For small changes it suggests you just build.
For larger changes it runs six stages.

1. **Look** maps the current steps, problems and evidence in one picture.
2. **Decide** puts the questions and the choice of finish on one page.
3. **Plan** divides the work into phases and suggests a model for each.
4. **Check** gives fresh reviewers the plan and code. Pare fixes clear
   mistakes and brings judgment calls back to you.
5. **Preview** shows the proposed changes and asks for your go-ahead.
6. **Build** [reuses the project's setup steps](docs/guide.md#reuse-verification-steps),
   checks each phase against its acceptance criteria and
   [reviews its changes](docs/guide.md#phase-code-review) before offering
   a merge. For visual work, Pare builds one real screen and waits for
   your reaction before building the rest.

Ask “where are we?” or use `/pare:status` to see what can start and
what's waiting.
You can also use individual skills. Try `/pare:decide` for a set of decisions,
`/pare:check` on an existing plan or `/pare:trial` on a runnable build.

<img src="docs/images/preview-what-changes.png" width="700" alt="A Pare preview page: today and after paired row by row with problems marked, and the build listed as three phases.">

## Choose how to finish

On the decision page, answer **How should this run finish?** Preview
shows what your choice covers and what it leaves out.

| Finish | What happens |
| --- | --- |
| **Focused walkthrough and fixes** | A fresh tester tries one task and the step most likely to fail. Pare verifies the findings and fixes confirmed issues along with known problems. |
| **Known fixes only** | Pare skips the walkthrough and handles verified fixes in the last implementation pull request. |
| **Finish after phase checks** | Pare skips the walkthrough and records optional polish for later. |

The walkthrough defaults to **5 minutes in a browser or terminal** or
**20 minutes in a simulator**. Setup and all devices share that time.
You can change the limit or name extra screens on the decision page.
Fixes and required checks take additional time.

Say **“skip the walkthrough”** before or during the attempt. Pare keeps
what the tester already observed, records what remains untested and
continues with verified fixes. Every finish keeps required checks,
visual approvals and [deployment checks](docs/guide.md#deployment-checks).

## Time and token usage

After the last merge, Pare tells you in chat how long each pull request was
open, and the time from the first one opened to the last one merged. It looks
these times up on your code host. They leave out planning and any building
before a pull request opened.

**Local token counting is off by default.** In Codex and Claude Code, you
can approve specific sessions and ranges for one run. Approving the build
doesn't grant access to session files. Pare totals input and output tokens,
excluding cache reads. The [private summary](docs/guide.md#measure-a-run-locally)
lists cache reads separately, flags missing data and stays out of your
repository.

**How long does planning take?** In [four early Claude desktop runs](docs/runs.md#the-other-runs),
one person approved three plans after 32, 35 and 66 minutes. The fourth
preview was ready in 43 minutes, and approval came 48 minutes later.
These times exclude the build.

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

Pare is designed for one or two people who want to make decisions visually.

- **One decision page.** Review recommendations and send your answers
  together, in chat where supported or in a browser.
- **Today beside after.** Compare the current and proposed experience before
  you commit to the build.
- **A short record of decisions and outcomes.** Pare removes temporary
  planning files. ChatGPT and Codex also keep the phase and release record.

The guide [compares Pare with similar tools](docs/guide.md#how-pare-differs-from-similar-tools).

## Settings

Settings are optional. Put one line per setting in `.pare/config.md`,
`CLAUDE.md` or `AGENTS.md`. For example, you can choose a different model
for the walkthrough and the plan review.

```text
Pare folder: docs/design
Pare reviewer model: opus
Pare trial model: sonnet
```

Use model names your tool supports. See [how Pare picks a tester](docs/guide.md#choose-how-to-finish)
and [the full list of settings](docs/guide.md#settings).

## Contributing

Pare changes after each real run. If something goes wrong on yours,
[open an issue](https://github.com/curtgadget/pare/issues/new?template=bug.yml) saying what you
asked for and what Pare did. To work on Pare itself, see
[the guide](docs/guide.md#working-on-pare).

## License

MIT. See [LICENSE](LICENSE).

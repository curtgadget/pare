# Pare in each harness

Pare is one set of skills and reviewers. Nothing is forked per harness. What
differs is how it is installed, what the commands are called, how reviewers
are started, and where the decision page is shown.

## At a glance

| | Claude Code | ChatGPT desktop and Codex | OpenCode | Antigravity |
| --- | --- | --- | --- | --- |
| Install | plugin marketplace | plugin marketplace, or an uploaded archive | `adapters/opencode/install.py` | a clone in its plugin folder |
| Start a run | `/pare:start` | pick the Pare skill, or ask for it by name | mention `@pare-start` | `/start` |
| Stage names | `pare:look`, `pare:decide`, ... | `pare:look`, `pare:decide`, ... | `pare-look`, `pare-decide`, ... | `look`, `decide`, ... |
| Reviewers | named subagents `pare:code-truth`, ... | a general-purpose subagent told to read `agents/<name>.md` | named read-only subagents `pare-code-truth`, ... | a general-purpose subagent told to read `agents/<name>.md` |
| Trial | general-purpose subagent reading `shared/trial-contract.md` (`/pare:trial`) | general-purpose subagent with no history reading `shared/trial-contract.md` (`pare:trial`) | general-purpose subagent reading `shared/trial-contract.md` (`pare-trial`) | general-purpose helper reading `shared/trial-contract.md` (`trial`) |
| Decision page | in the desktop app, inside the chat, and Send returns the answers. A page there cannot carry embedded pictures, so they are sent into the chat first, lettered, and the page under them names each one. In a terminal, a file opened in the browser, answers pasted back. | inside the chat when the visualize skill and submission bridge are available; otherwise a browser page with answers pasted back. | a file opened in the browser, answers pasted back | an artifact that opens in the built-in browser, answers pasted back |
| Needs | nothing extra | a local executor (it reads files and runs Python) | Python 3 for the installer | Python 3 and Git |

In any terminal harness, a session with no browser to open (over SSH, in a
container) falls back to a numbered list in the chat. See
`shared/surfaces.md`.

## What has been tested

One word for each tool:

**Proven**: several whole runs with a person, from start to the last merged
phase, on real work. **Ran once**: one such run. **Loads**: the tool lists
Pare's skills and built a page; nobody has finished a run in it.

| Tool | Status | Note |
| --- | --- | --- |
| Claude desktop app | proven | About twenty-eight runs on real work, more than 120 phases, on four models. Both pages shown inside the chat and answered there; reviewers run as named subagents. The runs are in [`docs/runs.md`](runs.md). |
| Claude Code in a terminal | loads | On 2026-11-29 a dry run in Claude Code 2.1.314 (`claude -p`, a throwaway to-do project, a medium job), with nobody able to answer a permission prompt, went from `/pare:start` through the decision page, a two-phase plan, two fresh reviewers and the preview page to an accepted go-ahead in three turns, with each page's own answer text pasted back. Nothing was built. Making a temporary folder outside the project needs an approval there; with nobody to give one, the pages were built into a folder inside the project that git ignores, and the run said so. |
| ChatGPT desktop | proven | Two whole runs on real work: a four-phase phone feature (17–18 November 2026) and a seven-phase web and video feature (11–12 December 2026, 0.12.0) through the maintained `build_page.py` widgets, `run.json` (52 revisions), fresh reviewers, and a Phase 7 trial/closeout. See [Codex validation](codex-validation.md). |
| Antigravity | proven | Two whole runs on real work on Gemini models: a two-phase phone feature (21 November 2026) and a four-phase look-first layout redesign (11 December 2026, 0.12.0) with `today.json`, `decisions.json`, `preview.json`, parallel Phases 2 & 3, and a Phase 4 cold trial that caught and fixed three real majors. |
| Codex CLI | loads | Version 0.166, bundled with ChatGPT desktop: skills listed as `pare:<stage>`, and the decide stage ran once unattended up to the built page, choosing the inside-the-chat surface. Send was not pressed and no reviewer was run. |
| OpenCode | loads | Version 1.19 (loading also checked on 1.2): skills listed as `pare-<stage>` and the three reviewers as read-only subagents. Ran a full Pare planning-and-build run on Pare itself (`blind-review`, 2 phases) and a standalone live `pare-trial` on a phone app (6/6 real bugs reproduced). |

The Claude desktop app row was updated 2026-12-29. The others were last
checked 2026-12-12. The Codex CLI line was one unattended
run of the decide stage, on OpenAI models, in a throwaway project.

Update this table when a run is done. A tool counts as supported only after
a whole run.

## 0.15.0 trial build

Three runs built 20 phases with `0.15.0-rc.1` in the Claude desktop app
between December 24 and 27, 2026, through to their last merge. Codex ran
planning and build phases with it, but has not yet used the merge offer.
The fixes made after those runs have tests but no real run yet. OpenCode,
Antigravity and terminals have not run this version.

Pending: the macOS usage-count checks described below have not been repeated
for 0.15.0. The counting code is unchanged since 0.14.0; the lists of stage
and model names gained one entry each.

## 0.14.0 candidate compatibility

This table records the phase 5 checks before the combined run. See the
[integration PR](https://github.com/curtgadget/pare/pull/24) for later
results and the exact builds tested on each host.

| Route | Candidate coverage | Pending |
| --- | --- | --- |
| ChatGPT desktop / Codex OpenAI archive | Unpacked runtime, isolated browser with both submission bridges stubbed, synthetic Codex and Claude usage, and archive contents. | Live archive upload, native submissions and handoff, and installed Codex usage proof. |
| Codex marketplace | Clean tracked source inspection of manifest, catalog, runtime and run files. | Native marketplace install and run. |
| Claude Code marketplace | Clean tracked source inspection of manifests, catalog and runtime. | Native marketplace install and run, and installed Claude Code usage proof. |
| OpenCode | Installer run into a temporary config, with the installed files checked for the reader, contracts, release rules and absence of run data. | A live OpenCode run with this candidate. |
| Antigravity | Clean tracked source inspection for the clone route. | Native load, submission and run. |

The combined branch passed a real run before merge. For each macOS release
build, verify the installed Codex reader and Claude Code plugin separately.
Use fresh, authorized sessions to compare scoped counts with host usage
events and check that denied reads reveal nothing. Keep the proof redacted
and tied to the tested digest. A replaced artifact needs fresh proof for
that route.

## Claude Code

```
claude plugin marketplace add <path or repository>
claude plugin install pare@pare
```

Start a new session. Commands are `/pare:start`, `/pare:look` and so on.

Notes for the agent running Pare in the Claude desktop app:

- A session you start sits under yours in the sidebar, and you are told
  each time its turn ends. That is what makes the session where the plan
  was agreed the run's home; see `shared/handing-on.md`.
- A session started from a card is cut from the main branch. The card drops
  any branch you name, so the brief has to say where the plan files are.

## ChatGPT desktop and Codex

Use a local project chat. Pare reads project files and runs a small Python
script, so cloud-only sessions cannot run it. Check Python with
`python3 --version`.

**With the Codex command line:**

```sh
codex plugin marketplace add curtgadget/pare
codex plugin add pare@pare
```

For a private repository, Git on your machine needs access to it. If your
command line does not recognise `plugin`, update it first; see the
[command reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli#codex-plugin).

**With no `codex` on your PATH,** ChatGPT desktop on macOS carries its own
copy. With ChatGPT in `/Applications`:

```sh
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin marketplace add curtgadget/pare
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin add pare@pare
```

**Or upload an archive in ChatGPT desktop,** if your app offers it. Build it
from a clone:

```sh
git clone https://github.com/curtgadget/pare.git
cd pare
python3 scripts/pack.py --target openai --output /tmp/pare-pack
```

Then open **Plugins, Add, Upload plugin archive** and choose
`/tmp/pare-pack/pare-openai.zip`. To update, pull the clone, rebuild the
archive and upload it again.

**For candidate verification**, export a clean tracked snapshot and package
into a separate temporary directory:

```sh
scratch=$(mktemp -d)
mkdir "$scratch/source"
git archive HEAD | tar -x -C "$scratch/source"
python3 "$scratch/source/scripts/pack.py" --target openai --output "$scratch/artifacts"
shasum -a 256 "$scratch/artifacts/pare-openai.zip"
```

Unpack and test that archive. Keep the tested zip and digest together. Reuse
prior evidence only for identical artifacts. The OpenAI archive excludes the
whole `docs/pare/` tree, including local files under it. Source installs use the
tracked tree directly. Review its run records separately for machine paths,
session identifiers, transcripts and usage data before sharing a candidate.

**Check the install:**

```sh
codex plugin list --marketplace pare --json
```

The `installed` list should hold `pare@pare` with `enabled: true`. Open a
new local project chat after installing or updating; a chat already open
keeps the version it started with.

**What you will see:** the same cards and recommendation badges as in
Claude. Where the app shows pages inside the chat, answer there; the app may
ask you to confirm sending. In a terminal, the page opens in a browser and
you paste the answers back. With no browser, Pare asks as a numbered list.

Notes for the agent running Pare here:

- Read `shared/codex.md` for the saved record of a run, the separate review,
  merge and release states, and how a fresh chat is started. Every stage
  skill points there in one line; what differs in ChatGPT lives in that file
  and nowhere else.
- `pare:status` needs only a way to ask the code host about pull requests.
- Build widgets with `scripts/build_page.py ... --surface chatgpt`, then use
  the available visualize skill to display the fragment. Do not rebuild the
  template for each run. `templates/page.js` is shared with the other surfaces.

- `${CLAUDE_PLUGIN_ROOT}` is not filled in. Each skill says how to find the
  Pare root without it: two folders above the skill's own folder.
- There are no named Pare reviewers. Start a general-purpose subagent with no
  conversation history (`fork_context: false`, or `fork_turns: "none"`) and
  have it read `agents/<name>.md` first. If no such tool is available in the
  session, skip the check and say so.
- The decision page tries `window.openai.sendFollowUpMessage` when it is shown
  inside the chat. Otherwise use the file surface.

## OpenCode

OpenCode has no plugin bundles, so an installer places the pieces:

```
python3 adapters/opencode/install.py            # into ~/.config/opencode
python3 adapters/opencode/install.py --force    # replace an earlier install
python3 adapters/opencode/install.py --uninstall
```

It writes each skill (`pare-start`, `pare-look`, `pare-decide`, `pare-plan`,
`pare-check`, `pare-preview`, `pare-build`, `pare-status`, `pare-trial`) to
`<config>/skills/pare-<name>/`, a copy of Pare's shared files to
`<config>/skills/pare-start/pare/`, and the reviewers to
`<config>/agents/pare-<name>.md` as subagents that cannot edit, run commands
or fetch from the web. `pare-trial` runs via a fresh general-purpose subagent
reading `shared/trial-contract.md` rather than an agent file under `agents/`,
because the tester needs shell or browser tools to drive the running product.
It changes nothing else, including your permission settings. The shared files sit inside a skill folder because
OpenCode reads skill folders without asking and asks, or refuses when nobody
is there to answer, for any other folder outside the project. Set `OPENCODE_CONFIG_DIR`, or
pass `--config-dir`, to install somewhere other than the default.

The names carry a `pare-` prefix here because OpenCode has one flat list of
skills and agents, and already ships agents called `build` and `plan`.

OpenCode can hold models from several providers at once, and nothing in a
list of them says which is strongest. Pare's plans name a tier for each
phase (strongest, middle, cheapest). To have them name your models too, set
this once in `.pare/config.md` or `AGENTS.md`, with the names as
`opencode models` prints them:

```text
Pare models: strongest <provider/model>; middle <provider/model>; cheapest <provider/model>
```

## Antigravity

Clone the whole repository into Antigravity's plugin folder and start a new
conversation:

```sh
git clone https://github.com/curtgadget/pare.git ~/.gemini/config/plugins/pare
```

To update, run `git -C ~/.gemini/config/plugins/pare pull` and start a new
conversation. Asking Antigravity to install the skill from the repository
link also works; it does the same thing.

Notes for the agent running Pare here:

- Start a run with `/start`. The stages are `look`, `decide` and so on.
- The reviewer files' headers name Claude Code's tools. Do not build helpers
  from them; start a general-purpose helper told to read `agents/<name>.md`.
- Pages are artifacts. Open each in the built-in browser as well, so the
  person does not have to find the card; see `shared/surfaces.md`.
- A fresh session for a phase can be a helper, which is how phase 1 ran on
  the first real run.

## Cheaper models

Tested once, on 14 November 2026, with a mid-tier model doing each stage of a
real four-phase feature that the strongest model had already taken through
Pare. The reviewers stayed on the strongest model.

| Stage | Result |
| --- | --- |
| Build one phase from the existing plan | Passed. Full check and tests green, wording identical to the original because both took it from the plan. No browser was available, so checks in the running product were reported as not done. |
| Look and decide | Followed the procedure and produced a valid page with picks, reasons and "not checked" marks. Shallower: it missed the main insight the stronger model led with. |
| Plan | Followed the template exactly. Two reviewers each returned a full list of seven, 11 distinct findings, against four for the stronger model's plan. |

What to take from it: a cheaper model follows the process, and is wrong about
the code more often. Use the strongest model for Decide and Plan, keep the
reviewers on the strongest model whatever the session runs on, and build on
whatever model you like. One sample of each stage, so this is a pattern and
not a rate.

Seen again on real work, 14 and 15 November 2026. Sixteen phases of two plans
were built on a mid-tier model, one fresh session each, and all were merged
or parked for release. The second of those plans was also designed on the
mid-tier model, because its session was started by a build session and
inherited the model, and its three reviewers inherited it too. They still
found 11 gaps, and the plan built cleanly. But nobody chose that, which is
the point: the Check stage now names the reviewers' model in every call and
records it, and a run started from inside another is started on the strongest
model.

## Adding another harness

1. Add its manifest, or an installer under `adapters/<harness>/`.
2. Check the three things that vary: how the Pare root is found, how a
   subagent is started with no conversation history, and which surface in
   `shared/surfaces.md` it can use.
3. Do a whole run and add a row to the table above.

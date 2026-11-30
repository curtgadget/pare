# Launch: getting Pare ready to go public

## What and why

Pare has been private while it was shaped by about twenty-five real runs,
all by one person and nearly all in the Claude desktop app. The aim of this run is a
repository a stranger can find, install and get through a first run with,
and then an announcement. The four runs since 0.9.10 showed the design half
holds (all eight pages answered from the page, 32 to 66 minutes to a
go-ahead) and the build half still leaks: 12 of 23 phase starts were typed
by hand, and release steps broke in two runs. The path most strangers will
take, Claude Code in a terminal, has no whole run on record. So the work is:
put in the three lessons that have a counted failure, make the docs say
honestly what is proven where, tidy what a public repository shows, prove
the terminal path, go public quietly, and announce only after an outsider
has got through a run. The evidence is in `look.md`.

## Decisions

| Decision | Answer | Decided by |
| --- | --- | --- |
| How Pare reaches its first strangers | Public quietly once the fixes are in; two or three people asked to try it; announced after one of them gets through a run | Ian |
| What is proven in a terminal before the announcement | One whole run by Ian on real work, in Claude Code in a terminal, after an unattended dry run clears out crashes | Ian |
| Which lessons go in before launch | Three: repeated batches are handed on like phases; a phase waiting on a look or a yes still ends with something to press, and a look is answered once; a plan says how a test build reaches a real device | Ian |
| Version on launch day | 0.10.0, called a public beta. 1.0 after a few outside runs | Ian |
| History | Published as it is, all 33 commits. Confirmed on the preview page after learning that three commits from 17 November name the app the runs were on | Ian |
| Launch material | README reworked for a stranger, a recording scripted from the example pages, one draft announcement | Ian |
| Recording length | 20 to 40 seconds, playing in the README. First chosen as "about a minute"; changed on the preview page because a README can only play an image and a minute is unlikely to fit one | Ian |
| Size | Large: going public cannot be taken back. Three reviewers read the plan once | Pare |
| What the docs claim | One table of what is proven where, one plain word each: proven, ran once, loads | Pare |
| README headline number | The range across runs leads; the 46 minutes against 7.3 hours comparison stays lower down as one example | Pare |
| Versioning | A tag, a GitHub release and a short changelog made from the history | Pare |
| Bug reports | A form asking what was asked for, what Pare did, which tool, which version | Pare |
| Leftover branches | The two merged `codex/...` branches on GitHub and the stale local `claude/dazzling-curran-29e353` are deleted | Pare |
| Private product names | Stay out of everything public; runs are "a phone app", as now | Pare |
| This run's folder | Closed before the repository goes public, leaving this brief | Pare |
| Other tools | None added before launch. OpenCode is the answer for models from several providers and is marked "loads" until a whole run is done in it | Pare, after Ian asked |
| Extras | No website, no logo, no separate contributing file | Pare |
| The fault the terminal dry run found: at the go-ahead a terminal session offers to start phase 1 without saying it would be a helper, and promises a report it will not get | Fixed first, in phase 2 | Ian, 2026-11-29 |
| Which session hands on when the person starts a phase by pasting its start prompt | The one they started, as the build stage already says; the first session stops promising otherwise | Ian, 2026-11-29, on Pare's pick |

## Turned down

- **Announce the same day it goes public.** The first strangers would also
  be the audience, and nobody outside has run it.
- **Stay private and invite testers.** The install commands only work for a
  stranger once the repository is public; whether they work for an invited
  person on a private one was not checked.
- **An unattended dry run as the only terminal proof.** It catches crashes,
  not whether pasting answers back is bearable.
- **A fourth fix: move after-deploy checks and release work out of the
  session where the plan was agreed.** That session ran out of room in three
  of four runs and carried on from its summary without harm each time. It
  is a cost so far, not a failure. It goes into `docs/runs.md` as an
  observation, not a rule.
- **Launch 0.9.10 untouched.** Anyone in the desktop app would meet the
  typing problem already counted.
- **1.0.** A 1.0 is announced once, and the honest state is "proven by one
  person".
- **One squashed commit.** The history is the evidence that each rule
  followed a real failure, and a search of every commit found no keys or
  tokens.
- **Claude's plugin directory at launch.** Its safety scan and policy review
  were not checked. After the beta.
- **More tools (T3 Chat and others).** A chat-only product with no local
  files cannot run Pare; two of the four tools already listed have no whole
  run.

## Not doing

- New features, stages or reviewers.
- A fix for the long-lived session running out of room.
- Whole runs in Codex CLI or OpenCode. They are labelled, not proven.
- Posting the announcement. Ian posts it.

## How we will know it worked

- A person who has never seen Pare installs it from the public README and
  reaches a go-ahead without asking Ian anything.
- Ian's terminal run reaches its last merged phase, and the table of what is
  proven says so.
- On the next desktop-app run with repeated batches or a phase that waits on
  a look, the next start is a press, not a typed message.
- Every claim in the README and guide about what is tested matches the
  table.

## Outcome

2026-11-29. Pare is ready to go public as 0.10.0, a public beta. A
terminal dry run went from `/pare:start` to an accepted go-ahead with
nobody there; the three lessons and the fault that dry run found are in
Pare's instructions; one table says what is proven where, with a
changelog and a bug form; the README is written for a stranger, with a
recording of a decision page; the version is 0.10.0. Pull requests
curtgadget/pare#3 (phase 1), #4 (phase 3), #5 (phase 2), #6 (phase 4) and
phase 5's own, which closes this run.

Changed during the build:

- The dry run found one fault, in both of its runs, and left it unfixed.
  In a terminal, at the go-ahead, the session where the plan was agreed
  offered to start phase 1 itself without saying this is a helper the
  person cannot open or talk to, and promised to hand on when the phase
  reported back; a phase the person starts by pasting the start prompt
  never reports to it and counts itself the home. Ian's answer,
  2026-11-29: "fix the hand-on fault first, in phase 2". It was fixed
  there, and phase 2's own terminal dry run checked it.
- The guide's "Status" no longer lists handing on from the session where
  the plan was agreed as wholly unproven: two of the four runs after
  0.9.10 started every phase from a button there. The rules phase 2 added
  are listed as not yet tried on a real run.

Waiting outside the run: the quiet week before the announcement, below.
`announcement.md` beside this brief is Ian's draft to post.

### Done after the last merge

Done on 2026-11-29 by the session that handed the phases on, each on
Ian's yes:

1. The merged branches were deleted on GitHub: the two old ones
   (`codex/readme-chatgpt-codex-install`, `codex/chatgpt-workflow-support`)
   and the four this run left, so `main` is the only branch. The local
   branch `claude/dazzling-curran-29e353` was deleted too; the folder that
   had been its worktree was by then in use by phase 2's session, and was
   left for that session to give back.
2. `v0.10.0` was tagged on `main` and the release "Pare 0.10.0, a public
   beta" published, with the changelog entry.
3. The repository was made public.
4. In an empty `CLAUDE_CONFIG_DIR`, the README's two Claude Code install
   commands installed Pare 0.10.0, and `claude plugin details pare` listed
   eight skills, once with a GitHub key and once with none. The README's
   pictures and links answer for a visitor who is not signed in. The bug
   form was not looked at from there, because GitHub shows the "New issue"
   page only to someone signed in; Ian looks at it.

### Still to do

The quiet week: Ian's whole run in a terminal on real work, and two or
three people asked to try it, one of them in OpenCode. The table is
updated as each finishes. The announcement waits for one outside run.

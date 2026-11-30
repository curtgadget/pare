# Look: is Pare ready to go public? (2026-11-29)

Two things were looked at: the four whole runs since 0.9.10, and what a
stranger meets from finding the repository to reporting a problem.

## The four runs since 0.9.10

All in the Claude desktop app, one person, one phone app and its site. The runs are private, so they are numbered here, not named.

| Run | Start to go-ahead | Phases | How each next phase started |
| --- | --- | --- | --- |
| Run 1, a planning feature | 32 min | 6 | 5 starts, all by button |
| Run 2, a home-screen widget | 43 min to the page, go-ahead 48 min later | 5 | 4 starts, all by button, merge done in the session |
| Run 3, a library of articles | 35 min | 4, then 7 recipe batches | 10 starts, all typed |
| Run 4, a page on a marketing site | 66 min, the look reworked twice | 4 | 2 by button, 2 typed |

In runs 1 and 2 the session where the plan was agreed showed each phase's
real screens itself, from files the phase's report named.

All eight pages (four decision, four preview) showed in the chat and were
answered from the page. Reviewers ran on the strongest model every time.

## What a stranger meets, in order

1. **Finds the repository.** Private today. Description and topics are set,
   licence is MIT. No tag, no release, no changelog; version 0.9.10.
2. **Installs the plugin.** `claude plugin validate .` passes, the unit
   tests pass (run 2026-11-29). The README's install commands cannot be
   tried until the repository is public.
3. **First run, most likely in a terminal.** Pages open in a browser and
   answers are pasted back; phases are started by pasting a start prompt.
4. **Decides and previews.** Works: see the table above.
5. **Phases hand on.** Buttons in the desktop app; by hand elsewhere.
6. **The session where the plan was agreed** stays open as the run's home
   for the whole build.
7. **Release.**
8. **Reports a problem.** Issues are switched on. No template.

## Problems, worst first

1. **No whole run on record in a terminal, or by anyone but one person**
   (step 3). `docs/guide.md` "Status" counts twenty-five runs "in Claude
   Code"; every one read here was in the desktop app, which has in-chat
   pages, buttons and session starting that a terminal lacks.
   `docs/harnesses.md` line 34 says "Last checked 2026-11-14" and still
   lists one run. Codex CLI and OpenCode rows say "not yet" for a whole run.
   Checked: the docs and the four newest runs. Not checked: whether an
   unrecorded terminal run exists.
2. **Starting the next phase still falls to typing** (step 5): 12 of 23
   starts. Three causes, each seen in the transcripts:
   - Recipe batches are not phases, so `shared/handing-on.md` did not apply:
     7 typed "merge N, start the next" for batches.
   - When a phase waits on the person's look or someone's yes, the home
     answered the report with paragraphs and a table and offered nothing
     (run 3, 5 reports).
   - The look is answered in the phase's own session and the next phase
     starts from the home, so the person answers twice or the answer is
     relayed (3 of 4 runs).
   Also: a session card cannot be seen when the person is on their phone;
   a button can.
3. **The home session ran out of room in 3 of 4 runs** (step 6), after
   about 3.7, 6 and 16 hours, and carried on from a summary. It holds the
   design, every phase report, the after-deploy checks and then the release.
4. **Release steps broke in 2 of 4 runs** (step 7). A tester build took four
   tries (wrong checkout, an archive over the upload limit, project file
   order, a build number the phone already had), and the phone checklist did
   not say how the build reaches the phone: "is this a simulator walk or my
   real device?". An over-the-air update was refused for a file limit that
   an earlier run had pushed the app over. `skills/plan/SKILL.md` line 26
   already asks for real-device steps to be tried or marked; it did not
   catch either.
5. **Small things a public repository shows** (steps 1 and 8): no tag,
   release or changelog; two stale remote branches (`codex/...`) and one
   stale local branch; the "tested" table out of date; the README's headline
   number is one run against one run; old commits link to a private
   repository's issues; the author's e-mail address is on all 33 commits.
   Checked: no keys or tokens in any commit (searched for the usual
   prefixes, zero hits) and no private paths or product names in the files
   as they stand.

## Not looked at

- The ChatGPT, OpenCode and Antigravity paths beyond what their docs claim.
- What the plugin directory's own safety scan and policy review would say
  (`claude plugin validate` says it does not cover them).

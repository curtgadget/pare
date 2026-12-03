# How the look's picture reaches the person today

Looked at on 2026-12-03, in Pare 0.10.0. The counts come from the session
records of 30 looks that went on to a decision page, between 14 November
and 2 December, nearly all in the Claude desktop app.

## The steps

1. **Look gathers.** It reads the files on the path, walks the screens,
   pulls the numbers, and writes `reading-list.md`.
2. **It draws one picture, freehand.** Boxes in order or real screenshots,
   with every problem marked and numbered on its step
   (`skills/look/SKILL.md` step 3). 22 of the 30 were diagrams drawn in the
   chat; 8 were image files of marked-up screenshots.
3. **It shows the picture in the middle of its turn.** No stop follows.
4. **It should write up to five lines under the picture**: each numbered
   problem, worst first, with its evidence (step 5).
5. **It saves `look.md`**, which holds the problems and their evidence in
   words. The person is never shown this file, and it is removed when the
   run closes.
6. **It goes straight on to Decide** (step 6, and house rule 14: two stops
   only).
7. **The decision page lands under the picture.** Its data has a title, an
   intro, the decisions and the "decided for you" list
   (`examples/decisions.json`). The page is the last thing on screen.
8. **The preview page, three stages later, shows today again** as a strip of
   steps with their problems, beside after (`examples/preview.json`,
   `templates/page.js` lines 70 to 97).

## The problems, worst first

1. **The lines that explain the numbers are never written** (step 4).
   Checked: in 30 of 30 looks, no words came between the picture and the
   start of Decide. The instruction exists and has never been followed.
2. **The picture is never where the person stops** (step 7). Checked: the
   decision page arrived under it a median of 4 minutes 47 seconds later
   (25 measured, shortest 3 minutes 27 seconds), and the person said
   something in between in 1 of 30. The page's data has nowhere to carry
   the picture: `templates/page.js` draws a `today` strip only when the data
   has `phases`.
3. **Nothing checks the picture** (step 2). Checked: `scripts/build_page.py`
   knows decision, preview and hand-over pages only. Rough count, not
   checked by eye: of 23 drawn pictures, 4 had no numbered marks at all,
   and 13 of the 19 that did had fewer lines of explanation inside them
   than marks. The one read in full, this project's own launch look, had
   five marks, each with three to six words and no evidence.
4. **The evidence lives only in a file nobody is shown** (step 5). Checked:
   `look.md` is written by every look and listed as "Removed" in
   `shared/rules.md`.
5. **A picture sent as an image or opened as a file has no key at all**
   (step 3). Not checked: no run in a terminal is in the sample, and the 8
   image files were not opened.

## What already works

- The preview page already draws steps with a note and a problem each, and
  the builder already checks them. The same strip can open a decision page.
- A decision page already carries a note box on every decision and sends
  every note back in one message.
- In Claude, pictures too large for a page are already sent above it,
  lettered, with the page naming each one.

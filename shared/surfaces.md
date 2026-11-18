# Surfaces: where pictures and pages are shown

Use the first of these that your harness offers, unless the project's
`Pare surface` setting names one.

## 1. Widget

The harness can render HTML inside the conversation and gives the page a
function that sends text back to the chat. In the Claude desktop app this is
the visualize widget tool and its `sendPrompt` function. In the ChatGPT
desktop app it is the bundled visualize skill and
`window.openai.sendFollowUpMessage`. The page tries both, and one click
returns every answer.

Build with `--fragment` for Claude. For ChatGPT or Codex, read its visualize
skill and build with `--surface chatgpt`. Both give the same Pare layout and
controls, from `templates/page.html` and `templates/page.js`, and take the
same JSON and the same plain-text answers. Do not write a run-specific
template or swap in host-styled controls. A host changes how answers are
sent and saved, never the design.

In ChatGPT the page restores earlier choices for the same page data, and
offers the answers to copy if sending fails. Restored choices are never
approval. Only an answer the person really sends authorizes action, and the
host may still ask them to confirm it.

## 2. File

This is the surface for a terminal. Write the page to a temporary folder and
open it for the person: a browser or preview pane if the harness has one, a
file-sending tool, or the system's own command for opening a file.

| System | Command |
| --- | --- |
| macOS | `open <file>` |
| Linux | `xdg-open <file>` |
| Windows | `start "" <file>` |

On submit the page copies the answers to the clipboard and shows them in a
box, in case the browser blocks the clipboard. The person pastes them into
the chat.

Tell the person three things in one or two lines: that the page has opened in
their browser, the path to it in case it has not, and that the button copies
their answers for pasting back here.

If the command fails, or the session is on a remote machine with no browser
(a shell over SSH, a container, a server), do not keep trying. Give the path
to the page in case they can open it another way, and use the chat surface.

## 3. Chat

No page can be shown. List the decisions as a numbered list with your pick
first and marked, then "decided for you" as a short list, and ask for a reply
such as "all yours except 3b and 7c". The preview stage says what to give in
place of its page.

## Building the page

```
python3 <Pare root>/scripts/build_page.py <run>/decisions.json <temp>/decisions.html
python3 <Pare root>/scripts/build_page.py <run>/decisions.json <temp>/decisions.fragment.html --fragment
python3 <Pare root>/scripts/build_page.py <run>/decisions.json <scratch>/decisions.html --surface chatgpt
```

`--surface chatgpt` implies a fragment. Use the visualize skill's scratch
directory and its way of showing a page. A fragment carries its own styles
and script, so it needs no other Pare files. Use the full page, the first
command, when falling back to a browser.

Only the data file belongs in the run folder. The built page and the fragment
are throwaway copies: write them to a temporary folder (your harness's
scratch folder if it has one), never the run folder, or they end up committed
beside the data they duplicate. To see a page again later, build it again
from its data.

The preview page is built the same way from `preview.json`. One template,
`templates/page.html`, serves both; the script tells them apart by what is in
the data, checks it, and fills the template. If Python is not available, copy
the template, replace `/*PARE_DATA*/` with the JSON, and replace
`/*PARE_SCRIPT*/` with the contents of `templates/page.js`.

The same script builds the hand-over page from the data that
`scripts/run_state.py handoff --page` writes; see `shared/codex.md`.

## Pages with pictures of a look

If the chat cannot show a look decision's pictures at a size the person can
judge, open that page in the browser (the `file` surface), and say why.

## While a page is waiting

The page is where the person answers. Do not offer a shortcut in chat that
skips it. If your harness makes you end the turn with a question or a button,
make it point at the page ("Answer on the page above"), never a "go ahead"
that would bypass the questions on it.

## Pictures

The same order applies to the look stage's picture: an inline diagram if the
harness can draw one, otherwise an HTML, SVG or Mermaid file in the run
folder, otherwise a short indented outline in chat.

## What comes back

The page returns plain text in this shape. Ids match `decisions.json`.

```
Pare answers: <title>
d1 = a · <option label> (your pick)
d2 = b · <option label> (changed from: <label of your pick>)
d3 = other · note: <what they typed>
Reopen: <decided-for-you id>, <id>
```

The preview page returns the same lines under a different heading, with the
person's answer first:

```
Pare plan: <title>
Answer: go ahead | change first
c1 = a · <option label> (your pick)
Save plan files: yes | no
Note: <what they typed>
```

A note on any line is the person talking to you: read it before acting.

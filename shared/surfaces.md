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

In Claude you write the fragment out yourself as the tool's input, so the
page cannot carry embedded images. That does not send it anywhere else: see
"Pages with pictures". ChatGPT's tool takes the page by its path, so it has
no such limit.

In ChatGPT the page restores earlier choices for the same page data, and
offers the answers to copy if sending fails. Restored choices are never
approval. Only an answer the person really sends authorizes action, and the
host may still ask them to confirm it.

## 2. File

Build the full page into a temporary folder and put it in front of the
person by its path. How depends on where you are.

**In a desktop app,** use this only when there is no widget. A page sent
with the file-sending tool arrives as a small card that shows nothing until
it is clicked, so name the card and tell the person to click it. Do not use
the system's open command, a browser pane or a local server here. Each has
failed to show the page.

**In Antigravity,** save the page as an artifact. It appears as a small
card below your message, and under Artifacts in the side panel, and shows
nothing until it is clicked. The card's only words are the summary you give
the artifact when you save it, so make the summary ask for the click:
"Click to open: the decision page, 6 decisions, my picks selected", or
"Click to open: how it works today, 7 problems marked". The card comes
after all of your message, so keep the message to two or three lines and
end it with one that names the card and says it is below, such as "Click
the card below to open the decision page." Do not say the page is above, or
that you have opened it. Do not embed a whole page in the chat: an inline
embed clips past a few hundred pixels.

**In a terminal:** open it with the system's command.

| System | Command |
| --- | --- |
| macOS | `open <file>` |
| Linux | `xdg-open <file>` |
| Windows | `start "" <file>` |

On submit the page copies the answers to the clipboard and shows them in a
box, in case the clipboard is blocked. The person pastes them into the chat.

Tell the person three things in one or two lines: where the page is (the
card to click, or their browser), the path to it in case it is not, and that
the button copies their answers for pasting back here.

If they say they cannot see it, do not repeat what failed. Send it by the
other means, or fall to the chat surface. On a remote machine with no
browser (a shell over SSH, a container, a server), give the path and use the
chat surface.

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

The look's picture is built the same way from `today.json`, as a today page:
the steps with each numbered problem under its step, and nothing to answer.
On the decision page, `"today": "today.json"` makes the same picture open
the page, with a note box under it and each problem's place in the
decisions.

The same script builds the hand-over page from the data that
`scripts/run_state.py handoff --page` writes; see `shared/codex.md`.

## Pages with pictures

Pictures never send a page to a web browser or turn it into a file. In
ChatGPT the widget shows them inside the page.

In Claude, put the pictures in the chat and the page under them:

1. Make each picture with its letter drawn in a corner: A, B, C. A is
   kept for the look's own drawing or screenshots, when `today.json` names
   one; the options then start at B.
2. Send them with the file-sending tool, in one call, in order. Pictures
   sent this way show as pictures.
3. In the page data give each option `"picture": "A"` in place of `visual`.
   The page then says "Picture A, above this page".
4. Show the page as a widget straight after.

## While a page is waiting

The page is where the person answers. Show it last, and after it write one
or two lines at most, saying it is just above (in Antigravity, the card
below). A long message under a page pushes it out of sight.

If your harness makes you end the turn with a question and buttons, a button
may only help the person reach the page: "Show the page again", "I can't see
it". Never one that answers for them, such as "All your picks", "Yes, my
picks" or "Go ahead". People press the button they can see, sometimes before
they have seen the page.

## Pictures

The look stage's picture is the today page, shown as soon as the look is
ready, by the same surfaces in the same order: a widget, otherwise the full
page as a file (it has no button, so say only where it is), otherwise a
short indented outline in chat, each step with its numbered problems under
it. Its picture A, when there is one, goes in the chat just above it, as
with any page. The decision page opens with the same picture.

## What comes back

The page returns plain text in this shape. Ids match `decisions.json`.

```
Pare answers: <title>
Today note: <what they typed under the picture of today>
d1 = a · <option label> (your pick)
d2 = b · <option label> (changed from: <label of your pick>)
d3 = other · note: <what they typed>
Reopen: <decided-for-you id>, <id>
```

The `Today note:` line comes only when something was typed in the box under
the picture of today.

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

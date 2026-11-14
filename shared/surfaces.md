# Surfaces: where pictures and pages are shown

Harnesses differ in what they can show. Use the first of these that yours
offers, unless the project's `Pare surface` setting names one.

## 1. Widget

The harness can render HTML inside the conversation and gives the page a
function that sends text back to the chat. In the Claude desktop app this is
the visualize widget tool and its `sendPrompt` function. In the ChatGPT
desktop app it is the bundled visualize skill and
`window.openai.sendFollowUpMessage`. The page tries both.

This is the best surface: the person answers on the page and one click returns
everything.

Build the page with `--fragment` (see below) and pass the result to the widget
tool. The fragment has no document wrapper and picks up the host's colours.

## 2. File

Write the page into the run folder and open it for the person: a browser or
preview pane, a file-sending tool, or the system `open` command. On submit the
page copies the answers to the clipboard and shows them, and the person pastes
them into the chat.

## 3. Chat

No HTML is available. List the decisions as a numbered list with your pick
first and marked, then "decided for you" as a short list, and ask for a reply
such as "all yours except 3b and 7c".

## Building the page

```
python3 <Pare root>/scripts/build_page.py <run>/decisions.json <run>/decisions.html
python3 <Pare root>/scripts/build_page.py <run>/decisions.json <temp>/decisions.fragment.html --fragment
```

The fragment is a throwaway copy made only for showing inside the chat. Write
it to a temporary folder, never the run folder, or it ends up committed beside
the page it duplicates.

The preview page is built the same way from `preview.json`. One template,
`templates/page.html`, serves both; the script tells them apart by what is in
the data, checks it, and fills the template. Always
write the full page to the run folder as well, whichever surface you use, so
the record outlives the session. If Python is not available, copy the template
and replace the `/*PARE_DATA*/` marker with the JSON by hand.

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

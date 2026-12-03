# Reading list: the look's picture

Read these and no more. One line each on why.

| File | Why |
| --- | --- |
| `skills/look/SKILL.md` | Steps 3 to 6 are the subject: draw and number, show, write five lines under it, go on to Decide without asking. |
| `skills/decide/SKILL.md` | Step 5 says what the chat says beside the page; step 7 says how notes are read. The page's data has no place for the picture. |
| `skills/preview/SKILL.md` | Step 3 already reuses the look's picture as `today` steps with problems. The shape to share. |
| `shared/surfaces.md` | "Pages with pictures", "While a page is waiting", "Pictures", "What comes back". How a picture and a page are shown in each tool, and the text a page sends back. |
| `shared/rules.md` | Rule 14 (two stops only), the budgets table, and the run folder table that lists `look.md`. |
| `scripts/build_page.py` | Tells page kinds apart by their data and checks them. Knows decision, preview and hand-over pages; nothing for a look. |
| `templates/page.js` | Draws the `today` and `after` strip only when the data has `phases` (lines 70 to 97). The part to reuse. |
| `templates/page.html` | The styles the strip uses (`table`, `.p-problem`, `.p-num`, `.p-chip`). |
| `examples/decisions.json`, `examples/preview.json` | The shapes the skills point at. `examples/look.json` is something else: a decision page about a visual style. |
| `tests/test_pages.py`, `tests/browser.cjs` | Every example is built on both surfaces and checked for overflow at three widths. New data shapes need cases here. |
| `scripts/recording.cjs`, `scripts/screenshots.py` | Remake the README's recording and the guide's pictures from the examples. A taller decision page moves what they click. |
| `docs/runs.md` | Where the count behind a new rule goes. |
| `README.md` lines 41 to 56 and 131, `docs/guide.md` lines 111 to 112 and 196 to 216 | What the docs promise about the picture, and how a release is made (three manifests). |
| `CHANGELOG.md`, `plugin.json`, `.claude-plugin/`, `.codex-plugin/` | The version is in three manifests and one changelog. |

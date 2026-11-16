#!/usr/bin/env python3
"""Fill a Pare page from its data file.

usage: build_page.py DATA_JSON OUT_HTML [--fragment] [--template PATH]

Two kinds of page share one template. The kind is read from the data:

  a decision page   has "decisions"   (see examples/decisions.json)
                    a decision with "look": true is about how something
                    looks: every option must carry a picture in "visual"
  a preview page    has "phases"      (see examples/preview.json)

  --fragment   write only the part between the PARE:BEGIN and PARE:END
               markers, for harnesses that render HTML inside the chat
  --template   use a different page template (it must contain the
               /*PARE_DATA*/ marker)

Exits 1 if the data file is not usable. Warnings go to stderr and do not
stop the build. Standard library only.
"""
import json
import pathlib
import sys

MARK = "/*PARE_DATA*/"
BEGIN, END = "<!-- PARE:BEGIN -->", "<!-- PARE:END -->"
MAX_DECISIONS = 12
MAX_PHASES = 8
MAX_STEPS = 8
MAX_DONE = 3
MAX_SUMMARY_WORDS = 60
MAX_WORDING = 40
CHANGES = ("new", "changed", "moved", "removed", "same")
SIZES = ("small", "medium", "large")
DEFAULT_TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "templates" / "page.html"


def text(value):
    return str(value or "").strip()


class Report:
    def __init__(self):
        self.errors, self.warnings, self.seen = [], [], set()

    def claim(self, item_id, where):
        if not item_id:
            self.errors.append(f"{where}: missing id")
        elif item_id in self.seen:
            self.errors.append(f"{where}: id {item_id!r} is used twice")
        self.seen.add(item_id)


def check_decisions(decisions, r, noun="decision"):
    for n, d in enumerate(decisions, 1):
        where = f"{noun} {n}"
        if not isinstance(d, dict):
            r.errors.append(f"{where}: must be an object")
            continue
        r.claim(d.get("id"), where)
        if not text(d.get("question")):
            r.errors.append(f"{where}: missing question")
        options = d.get("options")
        if not isinstance(options, list) or len(options) < 2:
            r.errors.append(f"{where}: needs at least two options")
            continue
        if len(options) > 4:
            r.warnings.append(f"{where}: {len(options)} options is a lot to weigh; two or three is easier")
        ids = [o.get("id") for o in options if isinstance(o, dict)]
        if len(ids) != len(options) or not all(ids) or len(set(ids)) != len(ids):
            r.errors.append(f"{where}: every option needs its own id")
        if "other" in ids:
            r.errors.append(f"{where}: 'other' is reserved for the page's own \"Something else\" option")
        if any(not text(o.get("label")) for o in options if isinstance(o, dict)):
            r.errors.append(f"{where}: every option needs a label")
        if d.get("look"):
            if any(not text(o.get("visual")) for o in options if isinstance(o, dict)):
                r.errors.append(f"{where}: it is about a look, so every option needs a picture in 'visual'")
            if n != 1:
                r.warnings.append(f"{where}: a decision about the look goes first on the page")
            for o in options:
                words = (text(o.get("label")) + " " + text(o.get("detail"))).lower() if isinstance(o, dict) else ""
                if any(w in words for w in ("random", "let the tool", "let the skill", "let the generator", "let the model", "surprise me")):
                    r.errors.append(f"{where}: option {o.get('id')!r} hands the look to chance or to a tool; offer what it would choose, as a picture")
        picks = [o for o in options if isinstance(o, dict) and o.get("recommended")]
        if len(picks) > 1:
            r.errors.append(f"{where}: more than one option is marked recommended")
        elif not picks:
            r.warnings.append(f"{where}: no recommended option. Fine if you truly have no view; say so in its context.")
        elif not text(picks[0].get("why")):
            r.warnings.append(f"{where}: the recommended option has no 'why'")
    if len(decisions) > MAX_DECISIONS:
        r.warnings.append(f"{len(decisions)} decisions is over the budget of {MAX_DECISIONS}; decide more yourself or split the work")


def check_decision_page(data, r):
    decisions = data.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        r.errors.append("decisions must be a list with at least one item")
        decisions = []
    check_decisions(decisions, r)
    decided = data.get("decided", [])
    if not isinstance(decided, list):
        r.errors.append("decided must be a list")
        decided = []
    for n, m in enumerate(decided, 1):
        where = f"decided item {n}"
        if not isinstance(m, dict):
            r.errors.append(f"{where}: must be an object")
            continue
        r.claim(m.get("id"), where)
        if not text(m.get("what")):
            r.errors.append(f"{where}: missing 'what'")
        if not text(m.get("why")):
            r.warnings.append(f"{where}: no 'why'")
    return f"{len(decisions)} decisions, {len(decided)} decided for you"


def check_preview_page(data, r):
    if not text(data.get("summary")):
        r.warnings.append("no summary: say in a sentence or two what will be different")
    elif len(text(data.get("summary")).split()) > MAX_SUMMARY_WORDS:
        r.warnings.append(f"summary is over {MAX_SUMMARY_WORDS} words")
    for key in ("today", "after"):
        steps = data.get(key, [])
        if not isinstance(steps, list):
            r.errors.append(f"{key} must be a list")
            continue
        if not steps:
            r.warnings.append(f"no '{key}' steps: the before and after picture is the point of this page")
        if len(steps) > MAX_STEPS:
            r.warnings.append(f"{len(steps)} '{key}' steps is over the budget of {MAX_STEPS}; group them")
        for n, s in enumerate(steps, 1):
            if not isinstance(s, dict) or not text(s.get("label")):
                r.errors.append(f"{key} step {n}: needs a label")
            elif s.get("change") not in (None,) + CHANGES:
                r.errors.append(f"{key} step {n}: change must be one of {', '.join(CHANGES)}")
    if all(isinstance(data.get(k), list) and data.get(k) for k in ("today", "after")) and len(data["today"]) != len(data["after"]):
        r.warnings.append("'today' and 'after' have different lengths; list the same steps in the same order so each row lines up")
    if not text(data.get("change")):
        r.warnings.append("no 'change' headline: say the difference in a few words, for example \"5 screens to 2\"")
    phases = data.get("phases")
    if not isinstance(phases, list) or not phases:
        r.errors.append("phases must be a list with at least one item")
        phases = []
    if len(phases) > MAX_PHASES:
        r.warnings.append(f"{len(phases)} phases is over the budget of {MAX_PHASES}; the work may need splitting")
    for n, p in enumerate(phases, 1):
        where = f"phase {n}"
        if not isinstance(p, dict):
            r.errors.append(f"{where}: must be an object")
            continue
        r.claim(p.get("id"), where)
        if not text(p.get("name")):
            r.errors.append(f"{where}: missing name")
        if not text(p.get("gets")):
            r.warnings.append(f"{where}: no 'gets' line saying what people get from it")
        if p.get("size") not in (None,) + SIZES:
            r.errors.append(f"{where}: size must be one of {', '.join(SIZES)}")
        done = p.get("done", [])
        if not isinstance(done, list):
            r.errors.append(f"{where}: done must be a list")
        elif not done:
            r.warnings.append(f"{where}: no 'done' checks")
        elif len(done) > MAX_DONE:
            r.warnings.append(f"{where}: {len(done)} 'done' lines; keep the top {MAX_DONE} here and the rest in plan.md")
    wording = data.get("wording", [])
    if not isinstance(wording, list):
        r.errors.append("wording must be a list")
        wording = []
    for n, x in enumerate(wording, 1):
        if not isinstance(x, dict) or not text(x.get("where")) or not text(x.get("text")):
            r.errors.append(f"wording item {n}: needs 'where' and 'text'")
    if len(wording) > MAX_WORDING:
        r.warnings.append(f"{len(wording)} pieces of wording is over the budget of {MAX_WORDING}; show the ones people meet first")
    if "save" in data and not text(data.get("save")):
        r.errors.append("save must be a line of text saying what saving the plan files means, or be left out")
    calls = []
    check = data.get("check")
    if check is None:
        r.warnings.append("no 'check': the page will say the plan was not read by fresh reviewers")
    elif not isinstance(check, dict):
        r.errors.append("check must be an object or null")
    else:
        calls = check.get("calls", [])
        if not isinstance(calls, list):
            r.errors.append("check.calls must be a list")
            calls = []
        check_decisions(calls, r, noun="your-call item")
        for key in ("fixed", "notDoing"):
            if not isinstance(check.get(key, []), list):
                r.errors.append(f"check.{key} must be a list")
    if "decisions" in data:
        r.errors.append("a preview page takes its decisions from check.calls, not 'decisions'")
    return f"{len(phases)} phases, {len(calls)} your-call items"


def check(data):
    """Return (errors, warnings, one-line description) for a page's data."""
    r = Report()
    if not isinstance(data, dict):
        return ["the file must hold one JSON object"], [], ""
    if not text(data.get("title")):
        r.errors.append("missing title")
    described = check_preview_page(data, r) if "phases" in data else check_decision_page(data, r)
    return r.errors, r.warnings, described


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    fragment = "--fragment" in argv
    template_path = DEFAULT_TEMPLATE
    if "--template" in argv:
        i = argv.index("--template")
        if i + 1 >= len(argv):
            print("--template needs a path", file=sys.stderr)
            return 2
        template_path = pathlib.Path(argv[i + 1])
        args = [a for a in args if a != argv[i + 1]]
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    source, target = pathlib.Path(args[0]), pathlib.Path(args[1])

    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"cannot read {source}: {exc}", file=sys.stderr)
        return 1
    errors, warnings, described = check(data)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        return 1

    template = template_path.read_text(encoding="utf-8")
    if MARK not in template:
        print(f"{template_path} has no {MARK} marker", file=sys.stderr)
        return 1
    # "</" would end the surrounding script element early, so escape it.
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = template.replace(MARK, payload)
    if fragment:
        if BEGIN not in page or END not in page:
            print(f"{template_path} has no {BEGIN} / {END} markers", file=sys.stderr)
            return 1
        page = page.split(BEGIN, 1)[1].split(END, 1)[0].strip() + "\n"

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page, encoding="utf-8")
    print(f"wrote {target} ({described})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

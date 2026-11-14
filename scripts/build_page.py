#!/usr/bin/env python3
"""Fill the Pare decision page with a decisions file.

usage: build_page.py DECISIONS_JSON OUT_HTML [--fragment] [--template PATH]

  --fragment   write only the part between the PARE:BEGIN and PARE:END
               markers, for harnesses that render HTML inside the chat
  --template   use a different page template (it must contain the
               /*PARE_DATA*/ marker)

Exits 1 if the decisions file is not usable. Warnings go to stderr and do
not stop the build. Standard library only.
"""
import json
import pathlib
import sys

MARK = "/*PARE_DATA*/"
BEGIN, END = "<!-- PARE:BEGIN -->", "<!-- PARE:END -->"
MAX_DECISIONS = 12
DEFAULT_TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "templates" / "decision-page.html"


def check(data):
    """Return (errors, warnings) for a decisions document."""
    errors, warnings = [], []
    if not isinstance(data, dict):
        return ["the file must hold one JSON object"], warnings
    if not str(data.get("title", "")).strip():
        errors.append("missing title")
    decisions = data.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        errors.append("decisions must be a list with at least one item")
        decisions = []
    seen = set()

    def claim(item_id, where):
        if not item_id:
            errors.append(f"{where}: missing id")
        elif item_id in seen:
            errors.append(f"{where}: id {item_id!r} is used twice")
        seen.add(item_id)

    for n, d in enumerate(decisions, 1):
        where = f"decision {n}"
        if not isinstance(d, dict):
            errors.append(f"{where}: must be an object")
            continue
        claim(d.get("id"), where)
        if not str(d.get("question", "")).strip():
            errors.append(f"{where}: missing question")
        options = d.get("options")
        if not isinstance(options, list) or len(options) < 2:
            errors.append(f"{where}: needs at least two options")
            continue
        if len(options) > 4:
            warnings.append(f"{where}: {len(options)} options is a lot to weigh; two or three is easier")
        option_ids = [o.get("id") for o in options if isinstance(o, dict)]
        if len(option_ids) != len(options) or not all(option_ids) or len(set(option_ids)) != len(option_ids):
            errors.append(f"{where}: every option needs its own id")
        if "other" in option_ids:
            errors.append(f"{where}: 'other' is reserved for the page's own \"Something else\" option")
        if any(not str(o.get("label", "")).strip() for o in options if isinstance(o, dict)):
            errors.append(f"{where}: every option needs a label")
        picks = [o for o in options if isinstance(o, dict) and o.get("recommended")]
        if len(picks) > 1:
            errors.append(f"{where}: more than one option is marked recommended")
        elif not picks:
            warnings.append(f"{where}: no recommended option. Fine if you truly have no view; say so in its context.")
        elif not str(picks[0].get("why", "")).strip():
            warnings.append(f"{where}: the recommended option has no 'why'")

    if len(decisions) > MAX_DECISIONS:
        warnings.append(f"{len(decisions)} decisions is over the budget of {MAX_DECISIONS}; decide more yourself or split the work")

    decided = data.get("decided", [])
    if not isinstance(decided, list):
        errors.append("decided must be a list")
        decided = []
    for n, m in enumerate(decided, 1):
        where = f"decided item {n}"
        if not isinstance(m, dict):
            errors.append(f"{where}: must be an object")
            continue
        claim(m.get("id"), where)
        if not str(m.get("what", "")).strip():
            errors.append(f"{where}: missing 'what'")
        if not str(m.get("why", "")).strip():
            warnings.append(f"{where}: no 'why'")
    return errors, warnings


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
    errors, warnings = check(data)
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
    print(f"wrote {target} ({len(data['decisions'])} decisions, {len(data.get('decided', []))} decided for you)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

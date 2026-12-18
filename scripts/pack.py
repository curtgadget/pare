#!/usr/bin/env python3
"""Package Pare for harnesses that take an uploaded archive.

usage: pack.py --target openai --output DIR

Writes DIR/pare-openai.zip holding the runtime files only: the portable and
Codex manifests, skills, reviewers, shared rules, the decision page and its
script. Claude Code's manifests, the marketplace catalogs, project runs under
docs/pare/ and development files are left out. Standard library only.
"""
import json
import os
import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFESTS = ("plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json")
TARGETS = {
    "openai": {
        "files": ("plugin.json", ".codex-plugin/plugin.json", "LICENSE", "README.md"),
        "folders": ("skills", "agents", "shared", "templates", "scripts", "examples", "docs"),
    },
}


def versions():
    return {m: json.loads((ROOT / m).read_text())["version"] for m in MANIFESTS}


def main(argv):
    try:
        target = argv[argv.index("--target") + 1]
        output = pathlib.Path(argv[argv.index("--output") + 1])
    except (ValueError, IndexError):
        print(__doc__, file=sys.stderr)
        return 2
    if target not in TARGETS:
        print(f"unknown target {target!r}; known: {', '.join(TARGETS)}", file=sys.stderr)
        return 2
    found = versions()
    if len(set(found.values())) != 1:
        print(f"manifest versions differ: {found}", file=sys.stderr)
        return 1
    spec = TARGETS[target]
    paths = [ROOT / f for f in spec["files"]]
    for folder in spec["folders"]:
        for parent, directories, files in os.walk(ROOT / folder):
            directory = pathlib.Path(parent)
            directories[:] = sorted(name for name in directories if name != "__pycache__"
                                    and directory / name != ROOT / "docs" / "pare")
            for name in sorted(files):
                path = directory / name
                if path.is_file() and not path.is_symlink():
                    paths.append(path)
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"pare-{target}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            z.write(p, p.relative_to(ROOT).as_posix())
    print(f"wrote {archive} ({len(paths)} files, version {next(iter(found.values()))})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Install Pare into OpenCode, which has no plugin bundles of its own.

usage: install.py [--config-dir DIR] [--force] [--uninstall]

Writes these under the OpenCode config folder (default $OPENCODE_CONFIG_DIR,
else ~/.config/opencode):

  skills/pare-<stage>/       one skill per stage
  skills/pare-start/pare/    a copy of Pare's shared files
  agents/pare-<reviewer>.md  the reviewers, as read-only subagents

The shared files sit inside a skill folder on purpose. OpenCode lets a
session read skill folders without asking, and asks (or refuses, in a
non-interactive run) for any other folder outside the project.

It touches nothing else and refuses to overwrite unless --force is given.
--uninstall removes exactly those paths. Standard library only.
"""
import os
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLACEHOLDER = "${CLAUDE_PLUGIN_ROOT}"
# Not "skills": OpenCode would find those SKILL.md files and list each skill twice.
BUNDLE = ("agents", "shared", "templates", "scripts", "examples")
READ_ONLY = "permission:\n  edit: deny\n  bash: deny\n  webfetch: deny\n"


def split(text):
    """Return (frontmatter, body) of a markdown file with a --- header."""
    _, header, body = text.split("---", 2)
    return header.strip().splitlines(), body.lstrip("\n")


def field(header, key):
    for line in header:
        if line.startswith(key + ":"):
            return line.split(":", 1)[1].strip()
    return ""


def bundle_dir(config):
    return config / "skills" / "pare-start" / "pare"


def targets(config):
    skills = [config / "skills" / f"pare-{p.parent.name}" for p in sorted((ROOT / "skills").glob("*/SKILL.md"))]
    agents = [config / "agents" / f"pare-{p.stem}.md" for p in sorted((ROOT / "agents").glob("*.md"))]
    # config / "pare" is where version 0.2.0 put the shared files.
    return skills + agents + [config / "pare"]


def remove(paths):
    for p in paths:
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()


def main(argv):
    config = pathlib.Path(os.environ.get("OPENCODE_CONFIG_DIR") or "~/.config/opencode")
    if "--config-dir" in argv:
        config = pathlib.Path(argv[argv.index("--config-dir") + 1])
    config = config.expanduser().resolve()
    paths = targets(config)

    if "--uninstall" in argv:
        remove(paths)
        print(f"removed Pare from {config}")
        return 0
    existing = [p for p in paths if p.exists()]
    if existing and "--force" not in argv:
        print("already installed; use --force to replace:\n  " + "\n  ".join(map(str, existing)), file=sys.stderr)
        return 1
    remove(existing)

    bundle = bundle_dir(config)

    for source in sorted((ROOT / "skills").glob("*/SKILL.md")):
        header, body = split(source.read_text(encoding="utf-8"))
        skill_id = f"pare-{source.parent.name}"
        out = config / "skills" / skill_id / "SKILL.md"
        out.parent.mkdir(parents=True)
        text = f"---\nname: {skill_id}\ndescription: {field(header, 'description')}\n---\n\n{body}"
        out.write_text(text.replace(PLACEHOLDER, str(bundle)), encoding="utf-8")

    for folder in BUNDLE:
        shutil.copytree(ROOT / folder, bundle / folder, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("LICENSE", "NOTICE", "README.md"):
        shutil.copy2(ROOT / name, bundle / name)

    (config / "agents").mkdir(exist_ok=True)
    for source in sorted((ROOT / "agents").glob("*.md")):
        header, body = split(source.read_text(encoding="utf-8"))
        text = f"---\ndescription: {field(header, 'description')}\nmode: subagent\n{READ_ONLY}---\n\n{body}"
        (config / "agents" / f"pare-{source.stem}.md").write_text(text.replace(PLACEHOLDER, str(bundle)), encoding="utf-8")

    print(f"installed Pare into {config}: {len(paths) - 1} skills and reviewers, shared files in {bundle}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

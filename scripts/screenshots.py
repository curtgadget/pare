#!/usr/bin/env python3
"""Regenerate the README's screenshots from the example pages.

usage: screenshots.py [--chrome PATH]

Builds the example pages, opens them in headless Chrome and writes four
images to docs/images/:

  decision-page.png         the decision page, opening with Today
  preview-what-changes.png  the preview page, from the top to the phases
  preview-go-ahead.png      the preview page's "your call" and go-ahead region
  look-decision.png         a decision about a look, each option a picture

Run it after changing templates/page.html or the example data. It needs
Chrome or Chromium; pass --chrome, set CHROME, or have one on the PATH.
Standard library only.
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "images"
WIDTH = 820
SCALE = 2
CANDIDATES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome",
    "chromium",
    "chromium-browser",
)

# Each shot trims the page to the part worth showing, then reports its height.
TRIM = {
    "decision-page": "",
    "preview-what-changes": """
        var keep=document.querySelector('ol.p-phases'),n=keep.nextSibling;
        while(n){var next=n.nextSibling;n.remove();n=next}
    """,
    "preview-go-ahead": """
        var root=document.getElementById('pare'),act=document.getElementById('pare-act');
        Array.prototype.slice.call(root.children).forEach(function(c){if(c!==act)c.remove()});
        act.style.marginTop='0';
    """,
    "look-decision": """
        var keep=document.querySelector('fieldset'),n=keep.nextSibling;
        while(n){var next=n.nextSibling;n.remove();n=next}
    """,
}


def find_chrome(argv):
    if "--chrome" in argv:
        return argv[argv.index("--chrome") + 1]
    for candidate in (os.environ.get("CHROME"),) + CANDIDATES:
        if candidate and (os.path.exists(candidate) or shutil.which(candidate)):
            return candidate
    sys.exit("No Chrome or Chromium found. Pass --chrome PATH or set CHROME.")


def build(data_path, html_path):
    script = ROOT / "scripts" / "build_page.py"
    subprocess.run([sys.executable, str(script), str(data_path), str(html_path)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def prepare(html_path, trim):
    """Force the light theme, tighten the bottom margin, trim, and report the height in the title."""
    page = html_path.read_text(encoding="utf-8")
    page = page.replace("prefers-color-scheme:dark", "prefers-color-scheme:none")
    page = page.replace("padding:32px 16px 80px", "padding:32px 16px 32px")
    probe = "<script>(function(){%s document.title='H'+document.documentElement.scrollHeight})()</script>" % trim
    html_path.write_text(page.replace("</body>", probe + "</body>"), encoding="utf-8")


def chrome(binary, *args):
    base = [binary, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run"]
    return subprocess.run(base + list(args), capture_output=True, text=True, timeout=120)


def main(argv):
    binary = find_chrome(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        # The decision shot leaves out the last example decision so the page fits one image.
        # The two it keeps still account for every problem in Today, which the
        # builder checks; its record is read from beside the data file, so copy it too.
        decisions = json.loads((ROOT / "examples" / "decisions.json").read_text(encoding="utf-8"))
        decisions["decisions"] = decisions["decisions"][:2]
        (tmp / "decisions.json").write_text(json.dumps(decisions), encoding="utf-8")
        shutil.copy(ROOT / "examples" / decisions["today"], tmp / decisions["today"])
        sources = {
            "decision-page": tmp / "decisions.json",
            "preview-what-changes": ROOT / "examples" / "preview.json",
            "preview-go-ahead": ROOT / "examples" / "preview.json",
            "look-decision": ROOT / "examples" / "look.json",
        }
        for name, data in sources.items():
            page = tmp / (name + ".html")
            build(data, page)
            prepare(page, TRIM[name])
            url = page.as_uri()
            dom = chrome(binary, "--window-size=%d,900" % WIDTH, "--virtual-time-budget=2000", "--dump-dom", url).stdout
            match = re.search(r"<title>H(\d+)</title>", dom)
            if not match:
                sys.exit("could not measure %s" % name)
            height = int(match.group(1))
            target = OUT / (name + ".png")
            chrome(binary, "--window-size=%d,%d" % (WIDTH, height), "--force-device-scale-factor=%d" % SCALE,
                   "--virtual-time-budget=2000", "--screenshot=%s" % target, url)
            if not target.exists():
                sys.exit("Chrome did not write %s" % target)
            print("wrote %s (%d x %d at %dx)" % (target.relative_to(ROOT), WIDTH, height, SCALE))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

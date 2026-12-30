#!/usr/bin/env python3
"""Gives the support, legal and simple product pages the SSG Team look without changing their wording.

  python3 _build/restyle.py                    the pages in this repo (aioffices, mjudio-music)
  python3 _build/restyle.py ../app-sites       also every known app repo cloned in that folder

For each page it swaps the page's own <style> for the shared stylesheet and adds the app bar. Running it again is
safe, so run it after publishing a page from another generator (mjudio-music/tools/site/build_site.py does that).
Jekyll repos get _layouts/default.html instead. Copyright (c) 2026 SSG Team.
"""
import html
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from apps import APPS, MJUDIO  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HUB = "https://sang89vh.github.io"
BY_SLUG = {a["slug"]: a for a in APPS + [MJUDIO]}
NEUTRAL = ("#14161c", "#2f3546")
# repo folder: (app slug, or a name for apps without a store page; folder that holds the pages)
REPOS = {
    "afterward": ("afterward", ""), "aidic": ("aidic", ""), "bento-box-puzzle": ("bento-box-puzzle", ""),
    "calculator": ("calculator", "docs"), "ctrl-alt-defeat": ("Ctrl+Alt+Defeat", ""), "daisy-bunny": ("daisy-bunny", ""),
    "evacycle": ("eva-cycle", ""), "ironwall": ("ironwall", ""), "lantern-ridge": ("lantern-ridge", ""),
    "learn2scroll": ("scorequest", ""), "ledjio": ("ledjo", ""), "math-chirp": ("mathchirp", ""),
    "mathchirp": ("ChirpChirp", ""), "mjudio": ("mjudio", ""), "mjudio-remix": ("Mjudio Remix", ""),
    "mjudio-remix-pages": ("Mjudio Remix for Android", ""), "neon-cube-rush": ("neon-cube-rush", ""),
    "neon-unbound": ("neon-unbound", ""), "perlune-site": ("Perlune", ""), "smart-photo-organizer": ("Photo Organizer", ""),
    "tanktellect-arena": ("tanktellect-arena", ""),
}
JEKYLL = {"mjudio-remix-pages", "neon-cube-rush"}
BAR = re.compile(r'<div class="ssg-bar".*?<!-- /ssg-bar -->\n?', re.S)


def bar(key, home):
    app = BY_SLUG.get(key)
    a, b = app["colors"] if app else NEUTRAL
    name, url, image, right = key, home, "", ("SSG Team", "/")
    if app:
        name = app["name"]
        url = home if key == "mjudio" else f"/apps/{key}/"
        src = f'/icons/{app.get("icon", app.get("ios", "") + ".jpg")}'
        if key != "mjudio-music":  # its pages are localized, so the bar keeps to names there
            right = ("Get the app", url)
        if key == "mjudio":  # served from its own domain
            src, right = "/img/icon.jpg", ("SSG Team", HUB + "/")
        image = f'<img src="{src}" alt="" width="256" height="256">'
    return (f'<div class="ssg-bar" role="navigation" aria-label="SSG Team" lang="en" style="--a:{a};--b:{b}"><div>'
            f'<a class="ssg-app" href="{url}">{image}{html.escape(name)}</a>'
            f'<a class="ssg-home" href="{right[1]}">{right[0]}</a></div></div><!-- /ssg-bar -->\n')


def restyle(text, css_href, app_bar):
    text = BAR.sub("", text)
    if "<body" not in text:  # a bare fragment
        title = html.escape(re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S)[1]).strip())
        text = (f'<!DOCTYPE html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, '
                f'initial-scale=1">\n<title>{title}</title>\n</head>\n<body>\n{text.rstrip()}\n</body>\n</html>\n')
    text = re.sub(r"[ \t]*<style[^>]*>.*?</style>\n?", "", text, flags=re.S)
    if not re.search(r'<link[^>]*rel="stylesheet"', text):
        text = text.replace("</head>", f'<link rel="stylesheet" href="{css_href}">\n</head>', 1)
    return re.sub(r"(<body[^>]*>)\n?", lambda m: m[1] + "\n" + app_bar, text, count=1)


def fonts(prefix):
    return f'@import url("{prefix}fonts/fonts.css");\n'


def write(path, text):
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return 1
    return 0


def main():
    css = (HERE / "doc.css").read_text(encoding="utf-8")
    changed = write(ROOT / "assets/doc.css", fonts("") + css)
    for folder, key in (("aioffices", "aioffices"), ("mjudio-music", "mjudio-music")):
        for page in sorted((ROOT / folder).rglob("*.html")):
            changed += write(page, restyle(page.read_text(encoding="utf-8"), "/assets/doc.css", bar(key, f"/{folder}/")))
    for base in map(Path, sys.argv[1:]):
        for repo, (key, sub) in REPOS.items():
            root = base / repo / sub
            if not root.is_dir():
                print("missing:", root)
                continue
            changed += write(root / "style.css", fonts("" if repo == "mjudio" else "/assets/") + css)
            app_bar = bar(key, "/" if repo == "mjudio" else f"/{repo}/")
            if repo in JEKYLL:
                changed += write(root / "_layouts/default.html", (HERE / "jekyll.html").read_text(encoding="utf-8")
                                 .replace("@BAR@", app_bar).replace("@REPO@", repo))
                continue
            for page in sorted(root.rglob("*.html")):
                text = page.read_text(encoding="utf-8")
                if 'http-equiv="refresh"' in text:
                    continue
                href = "../" * (len(page.relative_to(root).parts) - 1) + "style.css"
                changed += write(page, restyle(text, href, app_bar))
    print(changed, "files written")


main()

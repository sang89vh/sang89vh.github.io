#!/usr/bin/env python3
"""Builds index.html, apps/<slug>/index.html and the /apps/ part of sitemap.xml from apps.py.

  python3 _build/build.py           write the pages
  python3 _build/build.py --check   exit 1 when a page on disk is out of date

GitHub Pages does not publish _build because the folder name starts with an underscore.
Copyright (c) 2026 SSG Team.
"""
import html
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from apps import APPS, CHANNELS, MJUDIO, MORE, PLAY, STORE, WEB  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://sang89vh.github.io"
EMAIL, PHONE = "sang89vh@icloud.com", "+84356054323"
esc = html.escape
BY_SLUG = {a["slug"]: a for a in APPS + [MJUDIO]}


def image_size(path):
    """Width and height of a WebP file, read from its header."""
    d = path.read_bytes()[:30]
    kind = d[12:16]
    if kind == b"VP8 ":
        return int.from_bytes(d[26:28], "little") & 0x3FFF, int.from_bytes(d[28:30], "little") & 0x3FFF
    if kind == b"VP8L":
        n = int.from_bytes(d[21:25], "little")
        return (n & 0x3FFF) + 1, (n >> 14 & 0x3FFF) + 1
    return int.from_bytes(d[24:27], "little") + 1, int.from_bytes(d[27:30], "little") + 1


def contrast_with_white(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
    return 1.05 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05)


def platforms(app):
    *rest, last = app["platforms"].split(", ")
    return f'{", ".join(rest)} and {last}' if rest else last


def href(app):
    return app.get("href", f'/apps/{app["slug"]}/')


def icon(app):
    return "/icons/" + app.get("icon", f'{app.get("ios")}.jpg')


def colors(app):
    return f'--a:{app["colors"][0]};--b:{app["colors"][1]}'


def shot(app, n, alt=None, lazy=True):
    src = f'/assets/shots/{app["slug"]}-{n}.webp'
    w, h = image_size(ROOT / src[1:])
    text = f'Screenshot: {app["shots"][n]}' if alt is None else alt
    return f'<img src="{src}" width="{w}" height="{h}" alt="{esc(text)}"{" loading=lazy" if lazy else ""}>'


def stores(app):
    out = []
    if app.get("ios"):
        out.append(("App Store", STORE + app["ios"]))
    if app.get("play"):
        out.append(("Google Play", PLAY + app["play"]))
    return out + app.get("extra_stores", [])


def store_links(app):
    items = "".join(f'<a href="{esc(u)}" aria-label="{esc(app["name"])} on {n}">{n}</a>' for n, u in stores(app))
    if app.get("related_store"):
        items += f'<a href="{esc(app["related_store"][1])}">Google Play (ChirpChirp)</a>'
    return f'<div class="stores">{items}</div>'


def link_list(links, name):
    return '<div class="links">' + "".join(f'<a href="{esc(u)}" aria-label="{esc(name)}: {esc(t)}">{esc(t)}</a>' for t, u in links) + "</div>"


def name_row(title, url, src):
    return (f'<div class="name"><img class="icon" src="{src}" alt="" width="256" height="256" loading="lazy">'
            f'<h3><a href="{esc(url)}">{esc(title)}</a></h3></div>')


def feature_card(app, row=False):
    posters = "".join(shot(app, n, "") for n in range(3 if row else 2))
    return (f'<li class="card feature{" row" if row else ""}" style="{colors(app)}"><div class="copy">{name_row(app["name"], href(app), icon(app))}'
            f'<p>{esc(app["line"])}</p>{store_links(app)}</div><div class="posters">{posters}</div></li>')


def small_card(app, kind):
    return (f'<li class="card {kind}"><div class="art" style="{colors(app)}">{shot(app, app.get("cover", 0), "")}</div>'
            f'{name_row(app["name"], href(app), icon(app))}<p>{esc(app["line"])}</p>{store_links(app)}</li>')


def channel_card(handle, name, text, _video):
    src = f"/assets/video/{handle}.webp"
    w, h = image_size(ROOT / src[1:])
    return (f'<li class="card channel"><div class="art"><img src="{src}" width="{w}" height="{h}" alt="" loading="lazy"></div>'
            f'{name_row(name, "https://www.youtube.com/@" + handle, f"/icons/yt-{handle}.jpg")}<p>{esc(text)}</p></li>')


def head(title, description, path, image, extra=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{BASE}{path}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE}{image}">
{extra}<link rel="preload" href="/assets/fonts/be-vietnam-pro-800-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/fonts/fonts.css">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<!-- Generated by _build/build.py from _build/apps.py. Edit those, not this file. -->
<a class="skip" href="#main">Skip to content</a>
"""


FOOTER = f"""<footer><div class="wrap">
<p>© 2026 SSG Team</p>
<div class="links"><a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:{PHONE}">{PHONE}</a><a href="/#support">Support &amp; privacy</a><a href="/sitemap.xml">Sitemap</a></div>
</div></footer>
</body>
</html>
"""


def section(anchor, title, body):
    return f'<section class="section wrap" id="{anchor}">\n<h2>{title}</h2>\n{body}\n</section>\n'


def cards(cls, items):
    return f'<ul class="grid {cls}">\n' + "\n".join(items) + "\n</ul>"


def home():
    pick = lambda *slugs: [BY_SLUG[s] for s in slugs]
    life = [a for a in APPS if a["section"] == "life"]
    lead = pick("aioffices", "scorequest")
    wall = pick("ledjo", "afterward", "daisy-bunny", "mjudio", "bento-box-puzzle", "eva-cycle", "aidic")
    listed = [MJUDIO] + APPS
    out = head("SSG Team (Sang89vh): Apps, Games and Videos",
               "Apps and games by SSG Team for iPhone, iPad, Mac, Android and Windows, with support and privacy pages.",
               "/", "/assets/og.png")
    out += """<header class="top"><div class="wrap"><a class="wordmark" href="/">SSG Team</a>
<nav aria-label="Main"><a href="#productivity-learning-life">Apps</a><a href="#kids">Kids</a><a href="#games">Games</a><a href="#youtube-channels">Videos</a><a href="#support">Support</a></nav></div></header>
<main id="main">
<div class="intro wrap">
<h1>Independent apps, games and videos</h1>
<p>SSG Team makes music tools, study and money apps, learning apps for children and arcade games for iPhone, iPad, Mac, Android and Windows.</p>
</div>
"""
    out += '<div class="wall">' + "".join(
        f'<a href="{href(a)}" aria-label="{esc(a["name"])}">{shot(a, 0, "", lazy=False)}</a>' for a in wall) + "</div>\n"
    out += section("music-creativity", "Music &amp; creativity", cards("two", [feature_card(a) for a in pick("mjudio", "mjudio-music")]))
    out += section("productivity-learning-life", "Productivity, learning &amp; life",
                   cards("two", [feature_card(a) for a in lead]) + "\n" + cards("four", [small_card(a, "app") for a in life if a not in lead]))
    out += section("kids", "Kids", cards("two", [feature_card(a) for a in APPS if a["section"] == "kids"]))
    out += section("games", "Games", cards("two", [small_card(a, "game") for a in APPS if a.get("wide")])
                   + "\n" + cards("", [feature_card(BY_SLUG["bento-box-puzzle"], row=True)]))
    out += section("youtube-channels", "YouTube channels", '<ul class="channels">\n' + "\n".join(channel_card(*c) for c in CHANNELS) + "\n</ul>")
    out += section("on-the-web", "On the web", '<ul class="rows">' + "".join(
        f'<li><h3><a href="{u}">{esc(n)}</a></h3><p>{esc(t)}</p></li>' for n, u, t in WEB) + "</ul>")
    out += section("more-projects", "More projects", '<ul class="rows">' + "".join(
        f'<li><h3><a href="{u}">{esc(n)}</a></h3><p>{esc(t)}</p>{link_list(l, n)}</li>' for n, u, t, l in MORE) + "</ul>")
    out += section("support", "Support &amp; privacy", '<ul class="rows slim">' + "".join(
        f'<li><h3><a href="{href(a)}">{esc(a["name"])}</a></h3>{link_list(a["links"], a["name"])}</li>' for a in listed if a["links"]) + "</ul>"
        + f'\n<p class="note">Need help with an app? Write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>')
    return out + "</main>\n" + FOOTER


def landing(app):
    wide = " wide" if app.get("wide") else ""
    cover = app.get("cover", 0)
    in_hero = [cover] if wide else [0, 1]
    gallery = [n for n in range(len(app["shots"])) if not (wide and n == cover)]
    label = {"App Store": "Download on the App Store", "Google Play": "Get it on Google Play"}
    buttons = "".join(f'<a class="button" href="{esc(u)}">{label[n]}</a>' for n, u in stores(app))
    facts = "".join(f"<li>{esc(f)}</li>" for f in ["For " + platforms(app)] + app["facts"])
    if app.get("related_store"):
        text, url = app["related_store"]
        facts += f'<li><a href="{esc(url)}" style="color:#fff">{esc(text)}</a></li>'
    nav = "".join(f'<a href="{esc(u)}">{t}</a>' for t, u in app["links"] if t in ("Privacy", "Support"))
    banner = f'<meta name="apple-itunes-app" content="app-id={app["ios"]}">\n' if app.get("ios") else ""
    out = head(f'{app["name"]} for {platforms(app)}', app["lead"], href(app), f'/assets/shots/{app["slug"]}-{cover}.webp', banner)
    out += f"""<div class="hero{wide}" style="{colors(app)}">
<header class="top"><div class="wrap"><a class="wordmark" href="/">SSG Team</a>
<nav aria-label="Main"><a href="/">All apps</a>{nav}</nav></div></header>
<div class="hero-body wrap">
<div class="hero-copy">
<p class="app-name"><img class="icon" src="{icon(app)}" alt="" width="256" height="256">{esc(app["name"])}</p>
<h1>{esc(app["headline"])}</h1>
<p class="lead">{esc(app["lead"])}</p>
<div class="buttons">{buttons}</div>
<ul class="facts">{facts}</ul>
</div>
<div class="hero-art">{"".join(shot(app, n, lazy=False) for n in in_hero)}</div>
</div>
</div>
<main id="main">
"""
    six = " six" if len(app["features"]) % 3 == 0 else ""
    out += section("features", "What it does", f'<ul class="features{six}">\n' + "\n".join(
        f"<li><h3>{esc(t)}</h3><p>{esc(d)}</p></li>" for t, d in app["features"]) + "\n</ul>"
        + (f'\n<p class="note">{esc(app["note"])}</p>' if app.get("note") else ""))
    out += ('<section class="section" id="screenshots">\n<div class="wrap section-head"><h2>Screenshots</h2></div>\n'
            f'<ul class="strip{wide}" tabindex="0" aria-label="Screenshots of {esc(app["name"])}" style="margin-top:1.5rem">'
            + "".join(f"<li>{shot(app, n)}</li>" for n in gallery) + "</ul>\n</section>\n")
    if app["links"]:
        out += section("help", "Help and policies", link_list(app["links"], app["name"]) + f'\n<p class="note">Questions or ideas? Write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>')
    same = [a for a in APPS if a["section"] == app["section"] and a is not app]
    if app["section"] == "music":
        same = [MJUDIO]
    start = APPS.index(app)
    same = sorted(same, key=lambda a: (APPS.index(a) - start) % len(APPS) if a in APPS else 0)[:3]
    out += section("more", "More from SSG Team", '<ul class="rows">' + "".join(
        f'<li><h3><a href="{href(a)}">{esc(a["name"])}</a></h3><p>{esc(a["line"])}</p></li>' for a in same) + "</ul>")
    return out + "</main>\n" + FOOTER


def sitemap():
    text = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    text = re.sub(rf"  <url><loc>{BASE}/apps/[^<]*</loc></url>\n", "", text)
    pages = "".join(f"  <url><loc>{BASE}{href(a)}</loc></url>\n" for a in APPS)
    first = f"  <url><loc>{BASE}/</loc></url>\n"
    assert first in text, "sitemap.xml has no home page entry"
    return text.replace(first, first + pages)


def main():
    for app in APPS + [MJUDIO]:
        for color in app["colors"]:
            assert contrast_with_white(color) >= 4.5, (app["slug"], color, contrast_with_white(color))
    pages = {"index.html": home(), "sitemap.xml": sitemap()}
    pages.update({f'apps/{a["slug"]}/index.html': landing(a) for a in APPS})
    stale = [p for p, text in pages.items() if not (ROOT / p).exists() or (ROOT / p).read_text(encoding="utf-8") != text]
    if "--check" in sys.argv:
        print("out of date:", stale or "none")
        sys.exit(bool(stale))
    for p in stale:
        (ROOT / p).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / p).write_text(pages[p], encoding="utf-8")
    print(f"{len(pages)} pages, {len(stale)} written")


main()

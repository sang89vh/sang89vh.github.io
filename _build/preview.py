#!/usr/bin/env python3
"""Local preview at http://127.0.0.1:8765/ with this repo at / and each app repo at /<repo>/, like the live site.

  python3 _build/preview.py [../app-sites]

The two Jekyll repos (neon-cube-rush, mjudio-remix-pages) are Markdown, so their pages do not render here.
Copyright (c) 2026 SSG Team.
"""
import http.server
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
REPOS = Path(sys.argv[1] if len(sys.argv) > 1 else HUB.parent / "app-sites").resolve()


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        clean = path.split("?")[0].split("#")[0]
        parts = [p for p in clean.split("/") if p not in ("", ".", "..")]
        base = HUB
        if parts and not (HUB / parts[0]).exists() and (REPOS / parts[0]).is_dir():
            base = REPOS / parts.pop(0)
            if base.name == "calculator":
                base /= "docs"
        elif parts and parts[0] == "img":  # mjudio is served from the root of its own domain
            base = REPOS / "mjudio"
        return str(base.joinpath(*parts)) + ("/" if clean.endswith("/") else "")

    def log_message(self, *args):
        pass


print("http://127.0.0.1:8765/")
http.server.ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()

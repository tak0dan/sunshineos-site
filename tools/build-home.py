#!/usr/bin/env python3
"""Builds the localised home pages (uk/index.html, es/index.html, fr/index.html) from index.html, the English source.
Each string of tools/i18n/<code>.json with an id home.NNN (and js.lx, demos) replaces the English fragment of the same id in tools/i18n/en.json,
in order. index.html itself only gets its generated blocks (hreflang, switcher) refreshed.
usage: python3 tools/build-home.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from l10n import root, LANGS, cat, localize_frame

src = (root / "index.html").read_text(encoding="utf-8")
en = cat("en")
KEYS = [k for k in en if k.startswith("home.") or k in ("js.lx",)]

def build(code):
    t = cat(code)
    out = src
    a = out.index("var DEMOS={"); b = out.index("};\nvar pre=") + 2
    out = out[:a] + t["demos"] + out[b:]
    for k in KEYS:
        n = out.count(en[k])
        if n < 1:
            sys.exit("NOT FOUND in index.html (%s): %s" % (k, en[k][:90]))
        out = out.replace(en[k], t[k])
    out = out.replace('<html lang="en"', '<html lang="%s"' % code, 1)
    # the page lives one level deeper
    out = out.replace("assets/", "../assets/").replace('"release.json"', '"../release.json"')
    out = out.replace('"./download/', '"../download/').replace('href="download/', 'href="../download/')
    out = localize_frame(out, code, "")
    d = root / code
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(out, encoding="utf-8")
    print(code + "/index.html written,", len(KEYS) + 1, "replacements")

(root / "index.html").write_text(localize_frame(src, "en", ""), encoding="utf-8")
for c, *_ in LANGS:
    if c != "en":
        build(c)

#!/usr/bin/env python3
"""Writes systemd/index.html and <lang>/systemd/index.html: the page that explains why Sunshine OS is systemd-only.
It reuses the frame (head, styles, header, footer) of the generated suns pages (the text is in tools/i18n/<lang>.json, ids systemd.*), so run tools/make-suns.py first.
The text is the website version of docs/SYSTEMD-ONLY.md in the SunshineOS repository; keep the two in step."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

import sys
sys.path.insert(0, os.path.join(ROOT, "tools"))
from l10n import LANGS, cat, prefix, localize_frame

for lang, *_ in LANGS:
    t = cat(lang)
    c = {"src": prefix(lang) + "suns/index.html", "out": prefix(lang) + "systemd/index.html", "title": t["systemd.title"], "back": t["systemd.back"], "html": t["systemd.html"]}
    src = open(os.path.join(ROOT, c["src"]), encoding="utf-8").read()
    head, rest = src.split('<main id="main">', 1)
    tail = rest.split("</main>", 1)[1]
    back = re.search(r'<a class="back" href="[^"]*">', rest).group(0)
    head = re.sub(r"<title>.*?</title>", "<title>%s · Sunshine OS</title>" % c["title"], head, count=1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*"', r'\1%s · Sunshine OS"' % c["title"], head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*"', r'\1%s"' % c["title"], head, count=1)
    page = "%s<main id=\"main\">\n<div class=\"inner art\">\n  %s&larr; %s</a>\n  <h1 class=\"h\" style=\"font-size:36px;font-weight:600;letter-spacing:-.03em\">%s</h1>%s</div>\n</main>%s" % (head, back, c["back"], c["title"], c["html"], tail)
    page = localize_frame(page, lang, "systemd/")
    out = os.path.join(ROOT, c["out"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(page)
    print("wrote", out, len(page), "bytes")

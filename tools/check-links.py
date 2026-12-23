#!/usr/bin/env python3
"""Checks every local link (href, src, srcset, preload, and the files the pages fetch) of the home, suns, editions and systemd pages in all
languages: the target file exists, #fragments exist as ids in the target, <html lang> matches the folder, every page names all languages
as hreflang alternates and a canonical URL that matches its place. usage: python3 tools/check-links.py (exit 1 on any problem)"""
import re, sys, pathlib
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from l10n import root, LANGS, CODES, prefix, url

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links = []; s.ids = set(); s.lang = None; s.canon = None; s.alt = {}
    def handle_starttag(s, tag, attrs):
        a = dict(attrs)
        if "id" in a: s.ids.add(a["id"])
        if tag == "html": s.lang = a.get("lang")
        if tag == "link" and a.get("rel") == "canonical": s.canon = a.get("href")
        if tag == "link" and a.get("rel") == "alternate" and a.get("hreflang"): s.alt[a["hreflang"]] = a.get("href")
        for k in ("href", "src", "poster"):
            if k in a and tag != "link" or (tag == "link" and k == "href" and a.get("rel") not in ("canonical", "alternate")):
                if a.get(k): s.links.append((tag, a[k]))
        if "srcset" in a:
            for part in a["srcset"].split(","):
                s.links.append((tag, part.strip().split(" ")[0]))

cache = {}
def parse(path):
    if path not in cache:
        p = P(); p.feed(path.read_text(encoding="utf-8")); cache[path] = p
    return cache[path]

bad = 0
def fail(m):
    global bad; bad += 1; print("FAIL", m)
count = 0
for code in CODES:
    for sub in ("", "suns/", "editions/", "systemd/"):
        f = root / prefix(code) / sub / "index.html"
        name = str(f.relative_to(root))
        if not f.exists(): fail("missing page " + name); continue
        p = parse(f)
        if p.lang != code: fail("%s: <html lang=%s>" % (name, p.lang))
        if p.canon != url(code, sub): fail("%s: canonical %s" % (name, p.canon))
        for c in CODES + ["x-default"]:
            want = url("en" if c == "x-default" else c, sub)
            if p.alt.get(c) != want: fail("%s: hreflang %s is %s, want %s" % (name, c, p.alt.get(c), want))
        for tag, href in p.links:
            u = urlsplit(href)
            if u.scheme or href.startswith(("mailto:", "data:", "javascript:")) or u.netloc: continue
            count += 1
            target = f if not u.path else (f.parent / unquote(u.path))
            target = pathlib.Path(str(target.resolve()))
            if target.is_dir(): target = target / "index.html"
            if not target.exists(): fail("%s: %s -> missing %s" % (name, href, target)); continue
            if u.fragment and target.suffix == ".html" and u.fragment not in parse(target).ids and not (target == f and u.fragment == "top"):
                fail("%s: %s -> no id #%s in %s" % (name, href, u.fragment, target.name))
print("checked %d local links in %d pages, %d problems" % (count, len(CODES) * 4, bad))
sys.exit(1 if bad else 0)

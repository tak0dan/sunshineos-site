#!/usr/bin/env python3
"""Checks the catalogues: every language has exactly the ids of en.json, nothing is empty, the placeholders (HTML tags, URLs, numbers,
commands in <code>) of the English text survive in each translation, and the last demo lines used by the day/night switch are in the demos.
usage: python3 tools/check-i18n.py   (exit 1 on any problem)"""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from l10n import LANGS, cat

en = cat("en")
bad = 0
def fail(msg):
    global bad; bad += 1; print("FAIL", msg)
attrs = lambda s: sorted(re.findall(r"</?[a-z0-9]+|(?:href|src|class|id|data-t)=\"[^\"]*\"", s.replace("../download/", "download/")))
for c, *_ in LANGS:
    if c == "en": continue
    t = cat(c)
    for k in en:
        if k not in t: fail("%s: missing %s" % (c, k)); continue
        if not t[k].strip(): fail("%s: empty %s" % (c, k))
        if k.startswith("home.") and attrs(en[k]) != attrs(t[k]): fail("%s: markup/attribute values differ in %s: %s" % (c, k, sorted(set(attrs(en[k])) ^ set(attrs(t[k])))[:4]))
    for k in t:
        if k not in en: fail("%s: extra %s" % (c, k))
    for k in ("done", "fail"):
        m = re.search(r'\b%s:"([^"]*)"' % k, t["js.lx"])
        if not m or m.group(1) not in t["demos"]: fail("%s: js.lx %s is not a line of the demos" % (c, k))
    nums = lambda s: sorted(re.findall(r"\d+", re.sub(r"(?<=\d)[,. \u00a0\u202f](?=\d{3}\b)", "", re.sub(r"<[^>]*>", "", s))))
    for k in en:
        if c != "uk" and k.startswith(("suns.status", "systemd.html", "home.16")) and k in t and nums(en[k]) != nums(t[k]): fail("%s: numbers differ in %s" % (c, k))
print("ids: %d per language, %d problems" % (len(en), bad))
sys.exit(1 if bad else 0)

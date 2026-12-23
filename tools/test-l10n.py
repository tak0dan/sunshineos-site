#!/usr/bin/env python3
"""Proves the Ukrainian text did not change when the localisation was generalised: the visible text, alt/title/aria-label/content values and
every Cyrillic string of the scripts of the regenerated uk pages must equal those of the same pages at a git revision (default: the commit
before the l10n branch, given with --rev). usage: python3 tools/test-l10n.py --rev <commit>"""
import re, subprocess, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
rev = sys.argv[sys.argv.index("--rev") + 1] if "--rev" in sys.argv else "HEAD"
def sig(h):
    h = re.sub(r"<!--langs-->.*?<!--/langs-->|<!--mlangs-->.*?<!--/mlangs-->|<!--hl-->.*?<!--/hl-->", "", h, flags=re.S)
    h = re.sub(r'<div class="langs[^>]*>.*?</div>', "", h, flags=re.S)
    h = re.sub(r'<a class="ib hide-s lang"[^>]*>[^<]*</a>|<a href="[^"]*" hreflang="en" lang="en">English</a>', "", h)  # the old single-language link
    cyr = sorted(set(re.findall(r'"[^"\n]*[\u0400-\u04ff][^"\n]*"', "".join(re.findall(r"<script[^>]*>(.*?)</script>", h, re.S)))))
    h = re.sub(r"<(script|style)\b.*?</\1>", "", h, flags=re.S)
    attrs = re.findall(r'\b(?:alt|title|aria-label|content|placeholder)="([^"]*)"', h)
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()
    return text, attrs, cyr
bad = 0
for p in ("uk/index.html", "uk/suns/index.html", "uk/editions/index.html", "uk/systemd/index.html"):
    old = subprocess.check_output(["git", "-C", str(root), "show", "%s:%s" % (rev, p)]).decode()
    new = (root / p).read_text(encoding="utf-8")
    (ot, oa, oc), (nt, na, nc) = sig(old), sig(new)
    ok = ot == nt and oa == na and set(oc) <= set(nc)
    print(("OK   " if ok else "FAIL ") + p, "text %d chars, %d attributes, %d Cyrillic script strings" % (len(nt), len(na), len(oc)))
    if not ok:
        bad += 1
        if ot != nt:
            i = next(i for i, (a, b) in enumerate(zip(ot, nt)) if a != b) if any(a != b for a, b in zip(ot, nt)) else min(len(ot), len(nt))
            print("  text differs near:", ot[i-40:i+60], "|||", nt[i-40:i+60])
        if oa != na: print("  attributes differ:", [x for x in oa if x not in na][:3], [x for x in na if x not in oa][:3])
        if not set(oc) <= set(nc): print("  script strings missing:", [x for x in oc if x not in nc][:3])
sys.exit(1 if bad else 0)

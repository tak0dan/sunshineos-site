#!/usr/bin/env python3
"""Regenerates every localised page in the right order: home pages, the suns article, the editions page (and editions.json), the systemd page.
usage: python3 tools/build-all.py"""
import subprocess, sys, pathlib
t = pathlib.Path(__file__).resolve().parent
for s in ("check-i18n.py", "build-home.py", "make-suns.py", "make-editions.py", "make-systemd.py"):
    r = subprocess.run([sys.executable, str(t / s)])
    if r.returncode:
        sys.exit(r.returncode)

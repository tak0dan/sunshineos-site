#!/usr/bin/env python3
"""Generates the article "The suns of Sunshine OS" (suns/index.html and <lang>/suns/index.html) in the look of the main pages: the same <style>,
header and footer are taken from index.html and uk/index.html (like tools/make-editions.py). The text is in tools/i18n/<lang>.json (ids suns.*); a picture for
a sun is used when assets/suns/<id>.jpg exists. usage: python3 tools/make-suns.py"""
import re, pathlib, html
root = pathlib.Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(root / "tools"))
from scale_css import scale_last_style
from l10n import LANGS, cat, prefix, up, localize_frame

SUNS = ["sol", "sirius", "betelgeuse", "capella", "polaris", "eirwen", "eliz", "priorus", "midra", "temple", "canopus"]
NAMES = {"eliz": "Eliz(Y3l4Z-4V3T4)"}   # sun names are never translated
MOONS = ["Luna", "Io", "Titan", "Europa", "Ganymede", "Triton", "Antares"]

def article(code):
    c = cat(code)
    suns = []
    for i in SUNS:
        s = {"id": i, "name": NAMES.get(i, i.capitalize()), "tag": c["suns.%s.tag" % i], "body": []}
        while "suns.%s.body.%d" % (i, len(s["body"])) in c:
            s["body"].append(c["suns.%s.body.%d" % (i, len(s["body"]))])
        if "suns.%s.after" % i in c:
            s["moons"] = [(m, c["suns.%s.moon.%s" % (i, m)]) for m in MOONS]
            s["after"] = c["suns.%s.after" % i]
        suns.append(s)
    return {"lead": c["suns.lead"], "suns": suns, "status_h": c["suns.status_h"], "status": c["suns.status"]}

def dimattr(name):
    try:
        from PIL import Image
        w, h = Image.open(root / "assets" / "suns" / name).size
        return ' width="%d" height="%d"' % (w, h)
    except Exception:
        return ""

def build(code):
    c = cat(code)
    t = {k: c["suns.ui." + k] for k in ("title", "desc", "back", "all", "moons", "cap_map", "cap_moons", "cap_logo", "cap_wall")}
    t.update(lang=code, home="../", editions="../editions/", assets=up(code, "suns/") + "assets/")
    a = article(code)
    src = (root / prefix(code) / "index.html").read_text(encoding="utf-8")
    style = re.search(r"<style>.*?</style>", src, re.S).group(0)
    header = re.search(r"<header class=\"nav\".*?</header>", src, re.S).group(0)
    footer = re.search(r"<footer>.*?</footer>", src, re.S).group(0)
    fonts = re.search(r"<link rel=\"preload\" href=\"(?:\.\./)?assets/fonts/geist-latin.woff2\".*?fonts.css\">", src, re.S).group(0)
    fonts = re.sub(r'(href)="(?:\.\./)?assets/', lambda m: '%s="%s' % (m.group(1), t["assets"]), fonts)
    themescript = re.search(r"<script>\ntry\{var t=localStorage.*?</script>", src, re.S).group(0)
    def fix(h):
        h = re.sub(r'(href|src)="(?:\.\./)?assets/', lambda m: '%s="%s' % (m.group(1), t["assets"]), h)
        h = h.replace('href="suns/"', 'href="./"').replace('href="#', 'href="../#')
        h = h.replace('class="nav" id="nav"', 'class="nav solid" id="nav"')
        return h
    header, footer = fix(header), fix(footer)
    footer = re.sub(r"<canvas id=\"fpx\"[^>]*></canvas>", "", footer)
    sections = []
    for s in a["suns"]:
        figs = []
        for suffix, cap in (("-map", t["cap_map"]), ("-moons", t["cap_moons"]), ("-logo", t["cap_logo"]), ("", t["cap_wall"])):
            ext = "png" if suffix == "-logo" else "jpg"
            if (root / "assets" / "suns" / (s["id"] + suffix + "." + ext)).exists():
                figs.append('<figure class="sf %s"><img src="%ssuns/%s%s.%s" alt="%s: %s" loading="lazy" decoding="async"%s><figcaption>%s</figcaption></figure>' % (suffix[1:] or "wall", t["assets"], s["id"], suffix, ext, html.escape(s["name"]), cap, dimattr(s["id"] + suffix + "." + ext), cap))
        fig = '<div class="sunfigs">%s</div>' % "".join(figs) if figs else ""
        body = "".join("<p>%s</p>" % p for p in s["body"])
        moons = ""
        if s.get("moons"):
            moons = '<h3>%s</h3><ul class="moonlist">%s</ul><p>%s</p>' % (t["moons"], "".join("<li><b>%s</b> %s</li>" % (html.escape(n), html.escape(d)) for n, d in s["moons"]), s["after"])
        sections.append('<section class="sun" id="%s"><h2>%s <span class="tg">%s</span></h2>%s%s%s</section>' % (s["id"], html.escape(s["name"]), html.escape(s["tag"]), fig, body, moons))
    page = '''<!doctype html>
<html lang="LANG" data-theme="sunrise">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>TITLE · Sunshine OS</title>
<meta name="description" content="DESC">
<meta property="og:site_name" content="Sunshine OS">
<meta property="og:title" content="TITLE · Sunshine OS">
<meta name="theme-color" content="#0e0a1a">
<link rel="icon" type="image/png" href="ASSETSfavicon.png">
<!--hl--><!--/hl-->
FONTS
THEMESCRIPT
STYLE
<style>
.art{max-width:46rem}
.art .lead{margin-top:16px;color:var(--text);font-size:18px;line-height:1.7}
.sun{border-top:1px solid var(--border-subtle);padding:40px 0;margin-top:32px}
.sun h2{display:flex;flex-wrap:wrap;align-items:baseline;gap:12px;font-size:30px;font-weight:600;letter-spacing:-.02em}
.sun h2 .tg{font-size:15px;font-weight:400;color:var(--text-secondary)}
.sun h3{margin-top:28px;font-size:18px;font-weight:600}
.sun p{margin-top:14px;color:var(--text-secondary);font-size:16px;line-height:1.75}
.sun code{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:14px}
.sunfigs{display:grid;grid-template-columns:2fr 1fr;gap:12px;margin:20px 0 0}.sf{margin:0}.sf img{width:100%;height:auto;display:block;border:1px solid var(--border-subtle)}.sf.map,.sf.moons{grid-column:1/-1}.sf.logo img{border:0;background:#1c1824;padding:12px;max-width:200px}.sf figcaption{margin-top:6px;font-size:13px;color:var(--text-secondary)}@media(max-width:640px){.sunfigs{grid-template-columns:1fr}}
.moonlist{margin:12px 0 0;padding-left:20px;color:var(--text-secondary);font-size:15px;line-height:1.75}
.moonlist li+li{margin-top:8px}.moonlist b{color:var(--text)}
.status{border-top:1px solid var(--border-subtle);padding:32px 0}
.status h2{font-size:22px;font-weight:600}.status p{margin-top:12px;color:var(--text-secondary);line-height:1.75}
.back{display:inline-flex;align-items:center;min-height:44px;margin-bottom:16px;color:var(--text-secondary);font-size:14px}
@media(min-width:1024px){
.art{max-width:none}
.art .lead{max-width:70rem;font-size:clamp(18px,1.3vw,28px)}
.sun{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);column-gap:clamp(32px,5vw,140px);align-items:start}
.sun>h2{grid-column:1/-1}
.sun>.sunfigs{grid-column:1;grid-row:2/span 40;margin-top:8px}
.sun>:not(h2):not(.sunfigs){grid-column:2}
.sun p,.moonlist{font-size:clamp(16px,1.05vw,24px)}
.status{max-width:70rem}
}
</style>
</head>
<body>
HEADER
<main id="main">
<div class="inner art">
  <a class="back" href="HOME#install">&larr; BACK</a>
  <h1 class="h" style="font-size:36px;font-weight:600;letter-spacing:-.03em">TITLE</h1>
  <p class="lead">LEAD</p>
  SECTIONS
  <div class="status"><h2>STATUSH</h2><p>STATUS</p><p><a class="btn secondary" href="EDITIONS">ALL</a></p></div>
</div>
</main>
FOOTER
</body>
</html>
'''
    for k, v in {"LANG": code, "TITLE": html.escape(t["title"]), "DESC": html.escape(t["desc"]), "ASSETS": t["assets"],
                 "FONTS": fonts, "THEMESCRIPT": themescript, "STYLE": style, "HEADER": header, "FOOTER": footer, "HOME": t["home"], "BACK": t["back"],
                 "LEAD": a["lead"], "SECTIONS": "\n  ".join(sections), "STATUSH": a["status_h"], "STATUS": a["status"], "EDITIONS": t["editions"], "ALL": t["all"]}.items():
        page = page.replace(k, v)
    out = root / prefix(code) / "suns"
    out.mkdir(parents=True, exist_ok=True)
    page = scale_last_style(localize_frame(page, code, "suns/"))
    (out / "index.html").write_text(page, encoding="utf-8")
    print("wrote", out / "index.html", len(page), "bytes")

for c, *_ in LANGS:
    build(c)

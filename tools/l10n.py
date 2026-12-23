"""Shared pieces of the localisation: the language list, the string catalogues (tools/i18n/<code>.json, flat id -> text, en.json is the
source), the language switcher, hreflang/canonical links and relative paths. Languages are data: to add one, add it to LANGS, add
tools/i18n/<code>.json with the same ids as en.json (python3 tools/check-i18n.py lists what is missing) and run python3 tools/build-all.py."""
import json, pathlib, re, html

root = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://tak0dan.github.io/sunshineos-site/"
# code, short label in the switcher, native name, og:locale
LANGS = [("en", "EN", "English", "en_US"), ("uk", "UA", "Українська", "uk_UA"), ("es", "ES", "Español", "es_419"), ("fr", "FR", "Français", "fr_FR")]
CODES = [l[0] for l in LANGS]

_cache = {}
def cat(code):
    if code not in _cache:
        _cache[code] = json.loads((root / "tools" / "i18n" / (code + ".json")).read_text(encoding="utf-8"))
    return _cache[code]

def prefix(code):
    return "" if code == "en" else code + "/"

def depth(code, sub):
    """how many directories deep a page lives: uk/suns/ is 2, suns/ is 1, the English home is 0"""
    return (0 if code == "en" else 1) + len([x for x in sub.split("/") if x])

def up(code, sub):
    return "../" * depth(code, sub)

def url(code, sub):
    return BASE + prefix(code) + sub

def head_links(code, sub):
    out = ['<link rel="canonical" href="%s">' % url(code, sub)]
    for c, _, _, _ in LANGS:
        out.append('<link rel="alternate" hreflang="%s" href="%s">' % (c, url(c, sub)))
    out.append('<link rel="alternate" hreflang="x-default" href="%s">' % url("en", sub))
    out.append('<meta property="og:locale" content="%s">' % dict((l[0], l[3]) for l in LANGS)[code])
    return "\n".join(out)

REMEMBER = ('<script>(function(){var d=document;d.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[data-l]");'
            'if(a)try{localStorage.setItem("sunshine-lang",a.getAttribute("data-l"))}catch(x){}});'
            'try{var l=localStorage.getItem("sunshine-lang");if(l&&l!==d.documentElement.lang){var a=d.querySelector(\'a[data-l="\'+l+\'"]\');'
            'if(a)location.replace(a.href+location.search+location.hash)}}catch(x){}})()</script>')

def switcher(code, sub, menu=False):
    label = html.escape(cat(code)["ui.lang"])
    items = []
    for c, short, native, _ in LANGS:
        href = up(code, sub) + prefix(c) + sub
        cur = ' aria-current="true"' if c == code else ""
        items.append('<a href="%s" hreflang="%s" lang="%s" data-l="%s" title="%s"%s>%s</a>' % (href, c, c, c, native, cur, short))
    cls = "langs" if menu else "langs hide-s"
    return '<div class="%s" role="group" aria-label="%s">%s</div>' % (cls, label, "".join(items)) + ("" if menu else REMEMBER)

def localize_frame(page, code, sub):
    """(re)writes the generated blocks of a page that lives at <code>/<sub>: hreflang/canonical, switcher, menu switcher"""
    for name, text in (("hl", head_links(code, sub)), ("langs", switcher(code, sub)), ("mlangs", switcher(code, sub, True))):
        pat = re.compile(r"<!--%s-->.*?<!--/%s-->" % (name, name), re.S)
        assert pat.search(page), "marker " + name
        page = pat.sub(lambda m: "<!--%s-->%s<!--/%s-->" % (name, text, name), page, count=1)
    return page

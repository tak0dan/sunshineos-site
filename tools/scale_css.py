"""Scales the pixel sizes of text, spacing and minimum heights in a CSS string by the page variable --k,
so that the type and the spacing grow on large screens (the media steps that set --k are in index.html).
usage (library): scale(css) and scale_last_style(html)"""
import re
PROPS = r"(font-size|padding(?:-top|-bottom|-left|-right)?|margin(?:-top|-bottom|-left|-right)?|gap|row-gap|column-gap|min-height|font)"
DECL = re.compile(r"(?<=[;{])(\s*)" + PROPS + r"(\s*:\s*)([^;}]+)")
PX = re.compile(r"(?<![\w.#-])(\d*\.?\d+)px")

def _val(prop, value):
    if "var(--k)" in value or "var(--c" in value:
        return value
    def one(m):
        n = float(m.group(1))
        return m.group(0) if n <= 1 else "calc(%spx*var(--k))" % m.group(1)
    if prop == "font":
        return PX.sub(one, value, count=1)
    return PX.sub(one, value)

def scale(css):
    return DECL.sub(lambda m: m.group(1) + m.group(2) + m.group(3) + _val(m.group(2), m.group(4)), css)

def scale_last_style(page):
    ms = list(re.finditer(r"<style>.*?</style>", page, re.S))
    m = ms[-1]
    return page[:m.start()] + scale(m.group(0)) + page[m.end():]

#!/usr/bin/env python3
"""Dependency-free checks for the static reference pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("index.html", "method.html", "assessment.html", "report.html")

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.headings = 0
        self.language = None
        self.theme = None
        self.domains = 0
        self.current = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag in ("a", "link") and "href" in a:
            self.links.append(a["href"])
        if tag == "script" and "src" in a:
            self.links.append(a["src"])
        if tag == "html":
            self.language = a.get("lang")
            self.theme = a.get("data-theme")
        if tag == "h1":
            self.headings += 1
        if tag == "details" and "domain" in a.get("class", "").split():
            self.domains += 1
        if tag == "a" and a.get("aria-current") == "page":
            self.current.append(a["href"])

def rgb(hex_color):
    return [int(hex_color[i:i+2],16)/255 for i in (0,2,4)]

def luminance(color):
    values = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb(color)]
    return .2126*values[0]+.7152*values[1]+.0722*values[2]

def ratio(a,b):
    l1,l2=sorted((luminance(a),luminance(b)),reverse=True)
    return (l1+.05)/(l2+.05)

pages = {}
for file in PAGES:
    text = (ROOT / file).read_text(encoding="utf-8")
    page = Page()
    page.feed(text)
    assert page.language == "en" and page.theme == "light", file
    assert page.headings == 1, file
    assert page.current == [file], (file,page.current)
    assert len(page.ids) == len(set(page.ids)), file
    assert not re.search(r"[\u0600-\u06ff]",text), f"Untranslated material in {file}"
    pages[file] = page

for file, page in pages.items():
    for href in page.links:
        parsed = urlsplit(href)
        if parsed.scheme or parsed.netloc:
            continue
        target = parsed.path or file
        assert (ROOT/target).is_file(), (file,href)
        if parsed.fragment:
            assert target in pages and parsed.fragment in pages[target].ids, (file,href)

assert pages["method.html"].domains == 10
assert pages["assessment.html"].domains == 10

css = (ROOT/"style.css").read_text(encoding="utf-8")
for selector in (":root", "[data-theme=dark]"):
    block = css.split(selector+"{",1)[1].split("}",1)[0]
    colors = dict(re.findall(r"--([\w-]+):#([0-9a-fA-F]{6})(?:;|$)",block))
    for fg,bg in (("ink","bg"),("ink","panel"),("body","panel"),("muted","bg"),("muted","panel"),("accent","bg"),("accent","panel"),("accent","accent-soft"),("green","green-bg"),("blue","blue-bg"),("warn","warn-bg"),("bad","bad-bg"),("neutral","neutral-bg")):
        result = ratio(colors[fg],colors[bg])
        assert result>=4.5, (selector,fg,bg,result)
    fg="ffffff" if selector==":root" else "241b17"
    assert ratio(fg,colors["accent"])>=4.5
print("PASS: four English pages, all local links, navigation, 10 assessment areas, and 28 contrast pairs.")

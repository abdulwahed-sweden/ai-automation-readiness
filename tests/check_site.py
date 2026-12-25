#!/usr/bin/env python3
"""Dependency-free checks for the static reference pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re
import hashlib

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("index.html", "method.html", "assessment.html", "report.html", "example.html")

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.stylesheets = []
        self.scripts = []
        self.headings = 0
        self.language = None
        self.theme = None
        self.domains = 0
        self.current = []
        self.main_nav = []
        self.in_main_nav = False
        self.text = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "nav" and a.get("aria-label") == "Main navigation":
            self.in_main_nav = True
        if tag == "a" and self.in_main_nav:
            self.main_nav.append(a["href"])
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "link" and a.get("rel") == "stylesheet":
            self.stylesheets.append(a["href"])
        if tag == "script" and "src" in a:
            self.scripts.append(a["src"])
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
    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_main_nav = False
    def handle_data(self, data):
        self.text.append(data)

def rgb(hex_color):
    return [int(hex_color[i:i+2],16)/255 for i in (0,2,4)]

def luminance(color):
    values = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb(color)]
    return .2126*values[0]+.7152*values[1]+.0722*values[2]

def ratio(a,b):
    l1,l2=sorted((luminance(a),luminance(b)),reverse=True)
    return (l1+.05)/(l2+.05)

# A browser must never reuse an asset from a different site release.
CSS_ASSET = "style.b5f637c.css"
JS_ASSET = "theme.3ace787.js"
for asset in (CSS_ASSET, JS_ASSET):
    data = (ROOT / asset).read_bytes()
    blob_id = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    assert asset.split(".")[1] == blob_id[:7], f"Update the asset filename and page references: {asset}"

pages = {}
for file in PAGES:
    text = (ROOT / file).read_text(encoding="utf-8")
    page = Page()
    page.feed(text)
    assert page.language == "en" and page.theme == "light", file
    assert page.headings == 1, file
    assert page.stylesheets == [CSS_ASSET], (file, page.stylesheets)
    assert page.scripts == [JS_ASSET], (file, page.scripts)
    assert page.current == [file], (file,page.current)
    assert tuple(page.main_nav) == PAGES, (file,page.main_nav)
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

css = (ROOT/CSS_ASSET).read_text(encoding="utf-8")
for selector in (":root", "[data-theme=dark]"):
    block = css.split(selector+"{",1)[1].split("}",1)[0]
    colors = dict(re.findall(r"--([\w-]+):#([0-9a-fA-F]{6})(?:;|$)",block))
    if selector == ":root":
        assert (colors["bg"], colors["alt"], colors["panel"]) == ("faf9f7", "f3f3f0", "ffffff")
    for fg,bg in (("ink","bg"),("ink","panel"),("body","panel"),("muted","bg"),("muted","panel"),("accent","bg"),("accent","panel"),("accent","accent-soft"),("green","green-bg"),("blue","blue-bg"),("warn","warn-bg"),("bad","bad-bg"),("neutral","neutral-bg")):
        result = ratio(colors[fg],colors[bg])
        assert result>=4.5, (selector,fg,bg,result)
    fg="ffffff" if selector==":root" else "241b17"
    assert ratio(fg,colors["accent"])>=4.5
# Example: check all figures and sections, without treating targets as results.
example = pages["example.html"]
assert all(x in example.ids for x in ("executive", "process", "inventory", "access", "gaps", "opportunities", "roadmap", "pilot", "evidence"))
assert all(f"e-{n:03}" in example.ids for n in range(1,7))
content = " ".join(" ".join(example.text).split())
for phrase in (
    "Fictional example. Not a real company or a real result.",
    "18: 14 technicians, 3 dispatchers, 1 manager",
    "90 reports in two weeks; 45 per week",
    "25 email, 15 phone, 5 SMS",
    "6 working hours", "2 working days",
    "20 minutes per report; 15 hours per week",
    "About 20 “when are you coming?” calls per week",
    "6 of 9", "1 hour", "above 5,000 SEK",
    "Ready for a limited pilot", "Prerequisites needed", "Not ready",
    "Duration: 6 weeks. One dispatcher.",
    "2 working hours", "12 minutes",
    "about 6 hours per week", "Assumption to test, not a promised result.",
    "Stop at once if an emergency is missed or customer data reaches the wrong person.",
    "Partially verified", "Contradicted", "Declared", "Unknown",
):
    assert phrase in content, phrase
assert 14 + 3 + 1 == 18
assert 25 + 15 + 5 == 45 == 90 / 2
assert 45 * 20 / 60 == 15
assert 45 * (20 - 12) / 60 == 6
for file in ("index.html", "report.html"):
    assert pages[file].links.count("example.html") >= 2, file
print("PASS: five English pages, all local links and navigation, 10 assessment areas, versioned assets, 28 contrast pairs, and fictional report figures and sections.")

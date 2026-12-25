#!/usr/bin/env python3
"""Dependency-free checks for the static reference pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re
import hashlib
import json
import struct
import xml.etree.ElementTree as ET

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
        self.meta = {}
        self.resources = []
        self.preloads = []
        self.canonical = []
        self.jsonld = []
        self.titles = []
        self.in_title = False
        self.in_jsonld = False
        self.json_buffer = ''
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                assert key not in self.meta, key
                self.meta[key] = a.get("content")
        if tag == "title":
            self.in_title = True
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_jsonld = True
            self.json_buffer = ""
        if tag == "link":
            rel = a.get("rel", "")
            if rel == "canonical":
                self.canonical.append(a["href"])
            elif rel in ("stylesheet", "icon", "preload"):
                self.resources.append(a["href"])
                if rel == "preload":
                    self.preloads.append((a["href"], a.get("as"), a.get("type"), "crossorigin" in a))
            else:
                assert rel not in ("preconnect", "dns-prefetch", "prefetch", "modulepreload"), rel
        if "src" in a:
            self.resources.append(a["src"])
        assert "srcset" not in a, "Unexpected srcset: review network behavior"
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
        if tag == "title":
            self.in_title = False
        if tag == "script" and self.in_jsonld:
            self.jsonld.append(json.loads(self.json_buffer))
            self.in_jsonld = False
        if tag == "nav":
            self.in_main_nav = False
    def handle_data(self, data):
        if self.in_title:
            self.titles.append(data)
        if self.in_jsonld:
            self.json_buffer += data
        else:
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
CSS_ASSET = "style.b65324f.css"
JS_ASSET = "theme.3ace787.js"
for asset in (CSS_ASSET, JS_ASSET):
    data = (ROOT / asset).read_bytes()
    blob_id = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    assert asset.split(".")[1] == blob_id[:7], f"Update the asset filename and page references: {asset}"

BASE = "https://abdulwahed-sweden.github.io/ai-automation-readiness/"
AUTHOR = "https://github.com/abdulwahed-sweden"
LATIN = "fonts/geist-latin-wght-normal.woff2"
LATIN_EXT = "fonts/geist-latin-ext-wght-normal.woff2"
META = {
  "index.html": [
    "AI Readiness Assessment: Free Guide for Businesses",
    "A free, evidence-based AI readiness assessment. Find the right problems, check your data and rules, and decide where automation or AI creates real value."
  ],
  "method.html": [
    "AI Readiness Assessment Method: 10 Areas to Check",
    "How to assess AI and automation readiness across ten areas, from processes and data to security and business value, with clear evidence rules."
  ],
  "assessment.html": [
    "AI Readiness Checklist and Interview Questions",
    "Interview questions and an evidence checklist for assessing whether a business is ready for automation or AI. Free to use, with no account needed."
  ],
  "report.html": [
    "AI Readiness Report Template (Free)",
    "A free AI readiness report template with seven sections: findings, process map, data, access rules, gaps, opportunities and an implementation roadmap."
  ],
  "example.html": [
    "AI Readiness Report Example: Property Maintenance",
    "See a completed AI readiness report for a fictional property maintenance company, with evidence, readiness decisions, a pilot plan and a roadmap."
  ]
}
SOCIAL = "social-preview.png"

def local_asset(path):
    parsed = urlsplit(path)
    assert not parsed.scheme and not parsed.netloc and not path.startswith("//"), path
    assert (ROOT / parsed.path).is_file(), path

for asset, digest in ((LATIN, "991445d78ae619a7378ff219385588c7811c88ab"), (LATIN_EXT, "ba90e209496d19069f05deeedac672fe02e1314e")):
    binary = (ROOT / asset).read_bytes()
    assert binary[:4] == b"wOF2"
    assert hashlib.sha1(f"blob {len(binary)}\0".encode() + binary).hexdigest() == digest
assert "SIL OPEN FONT LICENSE Version 1.1" in (ROOT / "fonts/LICENSE").read_text()
assert (ROOT / SOCIAL).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
assert struct.unpack(">II", (ROOT / SOCIAL).read_bytes()[16:24]) == (1200, 630)
assert set(ROOT.glob("style*.css")) == {ROOT / CSS_ASSET}, "Unused stylesheets must be removed"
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
    title, description = META[file]
    canonical = BASE if file == "index.html" else BASE + file
    assert page.titles == [title] and page.meta["description"] == description, file
    assert page.meta["author"] == "Abdulwahed Mansour" and "keywords" not in page.meta, file
    assert page.canonical == [canonical], file
    assert page.preloads == [(LATIN, "font", "font/woff2", True)], file
    assert "favicon.svg" in page.resources
    for resource in page.resources:
        local_asset(resource)
    assert page.meta["og:type"] == "website" and page.meta["og:url"] == canonical
    assert page.meta["og:title"] == title and page.meta["og:description"] == description
    assert page.meta["twitter:card"] == "summary_large_image"
    assert page.meta["twitter:title"] == title and page.meta["twitter:description"] == description
    assert page.meta["og:image"] == page.meta["twitter:image"] == BASE + SOCIAL
    assert page.meta["og:image:width"] == "1200" and page.meta["og:image:height"] == "630"
    assert len(page.jsonld) == 1, file
    data = page.jsonld[0]
    assert data["@context"] == "https://schema.org" and data["@type"] == ("WebSite" if file == "index.html" else "WebPage")
    assert data["url"] == canonical and data["description"] == description
    assert data["author"] == {"@type": "Person", "name": "Abdulwahed Mansour", "url": AUTHOR}
    assert not set(data) & {"aggregateRating", "review", "ratingValue"}
    assert AUTHOR in page.links and any("Created by" in part for part in page.text), file
    pages[file] = page

assert len({p.titles[0] for p in pages.values()}) == len(PAGES)
assert len({p.meta["description"] for p in pages.values()}) == len(PAGES)
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
locations = [n.text for n in ET.parse(ROOT / "sitemap.xml").findall("s:url/s:loc", ns)]
assert locations == [pages[file].canonical[0] for file in PAGES]
for url in locations:
    path = url.removeprefix(BASE) or "index.html"
    assert (ROOT / path).is_file(), url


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
assert not re.search(r"@import", css)
for resource in re.findall(r"url\(([^)]+)\)", css):
    local_asset(resource.strip("\"' "))
assert set(re.findall(r"url\(([^)]+)\)", css)) == {LATIN, LATIN_EXT}
faces = re.findall(r"@font-face\s*\{([^}]+)\}", css)
assert len(faces) == 2
for face in faces:
    assert 'font-family: "Geist"' in face and "font-weight: 100 900" in face
    assert "font-display: swap" in face and "unicode-range:" in face
rest = re.sub(r"@font-face\s*\{[^}]+\}", "", css)
assert all(int(x) <= 600 for x in re.findall(r"font-weight:\s*(\d+)", rest))
assert 'font-family:"Geist", Inter, "Segoe UI", Roboto, Arial, sans-serif' in rest
assert "text-wrap:balance" in rest and "letter-spacing:-.035em" in rest
assert "AI fits.</span>" in (ROOT / "index.html").read_text()
assert ".keep-together{white-space:nowrap}" in rest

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
    "Urgent faults answered within 1 hour", "6 of 9 all",
    "Uses the report text only, without addresses or access to other jobs.",
    "Starts once the emergency rule is written.",
    "Write the emergency rule: what counts as urgent, who answers, and who is on call.",
    "Fault report text only, without names, addresses or phone numbers.",
    "Version 1.0 · 15 January 2027", "Example assessor", "Process owner: Lead dispatcher",
    "Next review: after the 6-week pilot", "To be recorded after the pilot",
    "in parallel with the remaining work in steps 1 and 2",
):
    assert phrase in content, phrase
assert len(re.findall(r"\bUnknown\b", content)) == 4
assert "prepare the data and access prerequisites first" not in content
assert "The roadmap prioritises prerequisites before experimentation." not in content
assert 14 + 3 + 1 == 18
assert 25 + 15 + 5 == 45 == 90 / 2
assert 45 * 20 / 60 == 15
assert 45 * (20 - 12) / 60 == 6
for file in ("index.html", "report.html"):
    assert pages[file].links.count("example.html") >= 2, file
print("PASS: five pages; local assets and fonts, no external automatic resources, unique SEO metadata, JSON-LD, sitemap, navigation, contrast, typography and report checks.")

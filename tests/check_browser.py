#!/usr/bin/env python3
"""Optional real-browser regression checks (Playwright + Chromium; no site dependency)."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import re
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "browser-check-output"
PAGES = ("index.html", "method.html", "assessment.html", "report.html", "example.html")
WIDTHS = (360, 390, 768, 1024, 1440)

def verify_pdf(pdf):
    assert pdf.startswith(b"%PDF-")
    boxes = re.findall(rb"/MediaBox\s*\[\s*0\s+0\s+([0-9.]+)\s+([0-9.]+)\s*\]", pdf)
    assert boxes, "No page sizes found"
    for w, h in boxes:
        assert abs(float(w) - 595.28) < 3 and abs(float(h) - 841.89) < 3, (w, h)

OUT.mkdir(parents=True, exist_ok=True)
with ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=ROOT)) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as p:
            with p.chromium.launch() as browser:
                for width in WIDTHS:
                    context = browser.new_context(viewport={"width": width, "height": 900}, color_scheme="dark")
                    page = context.new_page()
                    requests = []
                    page.on("request", lambda r: requests.append(r.url))
                    for file in PAGES:
                        response = page.goto(origin + "/" + file, wait_until="networkidle")
                        assert response and response.ok, file
                        loaded = page.evaluate("""async () => {
                            await document.fonts.load('600 18px Geist', 'AI readiness');
                            await document.fonts.load('400 18px Geist', '\\u0100');
                            await document.fonts.ready;
                            return [...document.fonts].filter(f => f.family.replace(/["']/g, '') === 'Geist' && f.status === 'loaded').length;
                        }""")
                        assert loaded == 2, (width, file, loaded)
                        assert page.locator("html").get_attribute("data-theme") == "light"
                        assert page.locator("h1").evaluate("e => getComputedStyle(e).fontWeight") == "600"
                        assert page.locator("body").evaluate("e => getComputedStyle(e).fontFamily").strip('\"').startswith('Geist')
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, file)
                        if file == "index.html":
                            assert page.locator(".keep-together").evaluate("e => e.getClientRects().length") == 1
                            if width in (360, 1440):
                                page.screenshot(path=str(OUT / f"home-{width}-light.png"))
                        page.get_by_role("button", name="Switch to dark mode").click()
                        assert page.locator("html").get_attribute("data-theme") == "dark"
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, file, "dark")
                        if file == "example.html" and width in (360, 1440):
                            page.screenshot(path=str(OUT / f"example-{width}-dark.png"), full_page=True)
                        page.reload(wait_until="networkidle")
                        assert page.locator("html").get_attribute("data-theme") == "dark"
                        page.get_by_role("button", name="Switch to light mode").click()
                        if file in ("report.html", "example.html") and width == 1440:
                            page.emulate_media(media="print")
                            if file == "example.html":
                                assert page.get_by_text("Fictional example. Not a real company or a real result.").is_visible()
                            pdf = page.pdf(path=str(OUT / file.replace(".html", ".pdf")), format="A4", prefer_css_page_size=True)
                            verify_pdf(pdf)
                            page.emulate_media(media="screen")
                    assert all(url.startswith(origin + "/") for url in requests), requests
                    context.close()
    finally:
        server.shutdown()
print("PASS: browser fonts, five pages at five widths, light/dark/persistence, no external requests and real A4 PDFs.")

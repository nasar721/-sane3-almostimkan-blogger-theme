#!/usr/bin/env python3
"""Static quality checks for the Sane3 Almostimkan Blogger theme."""
from __future__ import annotations

import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "theme.xml"
NS = {"b": "http://www.google.com/2005/gml/b"}

def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"FAIL: {message}")

def unique(values: list[str], label: str) -> None:
    counts = Counter(values)
    duplicates = sorted(value for value, count in counts.items() if count > 1)
    require(not duplicates, f"duplicate {label}: {', '.join(duplicates)}")

source = THEME.read_text(encoding="utf-8")
root = ET.fromstring(source)

require(root.tag.endswith("html"), "root element must be html")
require(root.find(".//b:skin", NS) is not None, "missing Blogger skin")
require(root.find(".//b:section[@id='main']", NS) is not None, "missing main section")

sections = root.findall(".//b:section", NS)
widgets = root.findall(".//b:widget", NS)
section_ids = [node.get("id", "") for node in sections]
widget_ids = [node.get("id", "") for node in widgets]
require(all(section_ids), "every Blogger section must have an id")
require(all(widget_ids), "every Blogger widget must have an id")
require(all(re.fullmatch(r"[A-Za-z0-9]+", value) for value in section_ids),
        "Blogger section IDs must contain letters and numbers only")
require(all(re.fullmatch(r"[A-Za-z0-9]+", value) for value in widget_ids),
        "Blogger widget IDs must contain letters and numbers only")
unique(section_ids, "Blogger section IDs")
unique(widget_ids, "Blogger widget IDs")

for section in sections:
    maxwidgets = section.get("maxwidgets")
    require(maxwidgets is not None and maxwidgets.isdigit() and int(maxwidgets) > 0,
            f"section {section.get('id')} must have a positive maxwidgets value")
    require(section.get("showaddelement") in {"yes", "no"},
            f"section {section.get('id')} must define showaddelement as yes or no")

for widget in widgets:
    widget_type = widget.get("type", "")
    widget_id = widget.get("id", "")
    require(bool(widget_type), f"widget {widget_id} must define its type")
    require(widget_id.startswith(widget_type) and widget_id[len(widget_type):].isdigit(),
            f"widget ID {widget_id} must match its type followed by a numeric suffix")
    require(widget.get("version") in {"1", "2"},
            f"widget {widget_id} must declare a supported Blogger widget version")
    require(widget.get("visible") in {"true", "false"},
            f"widget {widget_id} must define visible as true or false")
    require(widget.get("locked") in {"true", "false"},
            f"widget {widget_id} must define locked as true or false")

html_ids = re.findall(r"\bid=['\"]([^'\"]+)['\"]", source)
unique(html_ids, "HTML id attributes")

for section in sections:
    for child in list(section):
        require(child.tag.endswith("widget"), f"section {section.get('id')} contains a non-widget child")

blog_widgets = [widget for widget in widgets if widget.get("type") == "Blog"]
require(len(blog_widgets) == 1, "exactly one Blog widget is required")
require(blog_widgets[0].get("id") == "Blog1", "Blog widget ID must remain Blog1")
require(any(section.get("id") == "main" and blog_widgets[0] in list(section) for section in sections),
        "Blog1 must be inside the main section")

required_sections = ["featured", "sidebar", "adtop", "adsidebar", "adbeforefooter",
                    "footerone", "footertwo", "footerthree", "sociallinks", "navlinks", "footerlinks"]
for section_id in required_sections:
    require(section_id in section_ids, f"missing expected section: {section_id}")

for marker, label in [
    ("id='dhikr-text'", "daily adhkar card"),
    ("id='ramadan-countdown'", "Ramadan countdown"),
    ("id='prayer-times'", "prayer times panel"),
    ("og:type", "Open Graph metadata"),
    ("name='twitter:card'", "Twitter card metadata"),
    ("prefers-reduced-motion", "reduced-motion support"),
    (":focus-visible", "visible keyboard focus"),
    ("https://api.aladhan.com/", "HTTPS AlAdhan API endpoint"),
    ("function requestJson(url)", "fetch availability guard"),
    ("window.fetch(url)", "guarded fetch call"),
    ("PageList1", "configurable Blogger page navigation"),
    ("name='robots'", "page-level robots directives"),
    ("https://schema.org/WebSite", "Schema.org WebSite microdata"),
    ("itemprop='name'", "structured site name"),
    ("href='/sitemap.xml'", "Blogger sitemap discovery link"),
    ("https://search.google.com/search-console", "Google Search Console shortcut"),
    ("https://search.google.com/test/rich-results", "Google rich-results testing shortcut"),
    ("id='main-content'", "skip-navigation target"),
    ("requestId!==prayerRequestId", "stale prayer-request protection"),
]:
    require(marker in source, f"missing {label}")

require("api.aladhan.com/v1/timingsByCity/" in source, "missing dated prayer-times endpoint")
require("api.aladhan.com/v1/hToG/1-9-1448" in source, "missing Ramadan date conversion endpoint")
require("payload.code===200" in source, "Ramadan response status must be validated")
require("invalid calendar date" in source, "Ramadan date must be calendar-validated")
require("window.clearInterval(intervalId)" in source, "countdown interval must stop at Ramadan")
require(source.count("if(requestId!==prayerRequestId)return;") == 2,
        "both stale prayer success and error responses must be ignored")
require(source.count("@media(max-width:720px)") == 1,
        "mobile breakpoint rules should be consolidated")
require("encodeURIComponent(city)" in source, "city parameter must be URL-encoded")
require("تعذر جلب التاريخ الهجري" in source, "Ramadan API failure message is missing")
require("تعذر تحميل المواقيت" in source, "prayer API failure message is missing")
require("navigator.clipboard" in source, "clipboard fallback logic is missing")

scripts = [
    node.text or ""
    for node in root.iter()
    if node.tag.endswith("script") and node.get("type") == "text/javascript"
]
require(bool(scripts), "missing inline JavaScript")

with tempfile.NamedTemporaryFile(mode="w", suffix=".js", encoding="utf-8") as js_file:
    js_file.write("\n".join(scripts))
    js_file.flush()
    subprocess.run(["node", "--check", js_file.name], check=True)

print(f"PASS: XML parsed; {len(sections)} Blogger sections, {len(widgets)} widgets, "
      f"{len(html_ids)} HTML IDs, and {len(scripts)} inline script(s) checked.")
print("PASS: Blogger structure, required components, HTTPS integrations, fallbacks, "
      "metadata, accessibility hooks, and JavaScript syntax.")
print("NOTE: This is static validation only; Blogger editor and live rendering still require a test blog.")

#!/usr/bin/env python3
"""Basic structural validation for a Blogger XML theme."""
from collections import Counter
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

path = Path(sys.argv[1] if len(sys.argv) > 1 else "source/theme.xml")
root = ET.parse(path).getroot()
widgets = [e for e in root.iter() if e.tag.endswith("widget")]
sections = [e for e in root.iter() if e.tag.endswith("section")]
includables = [e for e in root.iter() if e.tag.endswith("includable")]
widget_ids = [e.attrib.get("id") for e in widgets if e.attrib.get("id")]
section_ids = [e.attrib.get("id") for e in sections if e.attrib.get("id")]
duplicate_widget_ids = [k for k, v in Counter(widget_ids).items() if v > 1]
duplicate_section_ids = [k for k, v in Counter(section_ids).items() if v > 1]
print(f"XML_PARSE=PASS")
print(f"ROOT={root.tag}")
print(f"WIDGETS={len(widgets)}")
print(f"SECTIONS={len(sections)}")
print(f"INCLUDABLES={len(includables)}")
print(f"DUPLICATE_WIDGET_IDS={duplicate_widget_ids}")
print(f"DUPLICATE_SECTION_IDS={duplicate_section_ids}")
if duplicate_widget_ids:
    raise SystemExit("FAIL: duplicate Blogger widget IDs")
required = ("viewport", "canonical", "robots", "og:title", "twitter:card")
source = path.read_text(encoding="utf-8")
missing = [name for name in required if name not in source]
print(f"MISSING_SEO_MARKERS={missing}")
if missing:
    raise SystemExit("FAIL: missing SEO markers")
landmarks = ("skip-to-content", "role='complementary'", "role='contentinfo'", "<main ")
missing_landmarks = [name for name in landmarks if name not in source]
print(f"MISSING_ACCESSIBILITY_MARKERS={missing_landmarks}")
if missing_landmarks:
    raise SystemExit("FAIL: missing accessibility landmarks")

external_scripts = source.count("<script")
print(f"SCRIPT_TAGS={external_scripts}")
native_lazy_marker = "setAttribute('loading','lazy')" in source
decoding_marker = "setAttribute('decoding','async')" in source
print(f"NATIVE_LAZY_LOADING_MARKERS={native_lazy_marker and decoding_marker}")
if not (native_lazy_marker and decoding_marker):
    raise SystemExit("FAIL: native lazy-loading markers missing")

known_comment_duplicate = duplicate_section_ids == ["comments"]
print(f"KNOWN_COMMENTS_SECTION_DUPLICATE={known_comment_duplicate}")

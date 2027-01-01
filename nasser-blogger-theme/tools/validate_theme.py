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

secret_patterns = ("api_key=", "api-key=", "password=", "client_secret=", "access_token=")
secret_hits = [name for name in secret_patterns if name in source.lower()]
print(f"POTENTIAL_SECRET_MARKERS={secret_hits}")
if secret_hits:
    raise SystemExit("FAIL: potential secret markers found")

mixed_content_hits = ["http://" + host for host in ("fonts.googleapis.com", "fonts.gstatic.com", "cdnjs.cloudflare.com") if "http://" + host in source]
print(f"MIXED_CONTENT_MARKERS={mixed_content_hits}")
if mixed_content_hits:
    raise SystemExit("FAIL: mixed-content markers found")

safe_media_markers = ("max-width:100%", "overflow-x:auto", "overflow-wrap:anywhere")
missing_media_markers = [name for name in safe_media_markers if name not in source]
print(f"MISSING_SAFE_MEDIA_MARKERS={missing_media_markers}")
if missing_media_markers:
    raise SystemExit("FAIL: safe media markers missing")

rtl_markers = ("dir='rtl'", "class='rtl'", "direction:rtl")
missing_rtl_markers = [name for name in rtl_markers if name not in source]
print(f"MISSING_RTL_MARKERS={missing_rtl_markers}")
if missing_rtl_markers:
    raise SystemExit("FAIL: RTL markers missing")

comment_markers = ("id='comments'", "data:post.commentSrc", "comments-section")
missing_comment_markers = [name for name in comment_markers if name not in source]
print(f"MISSING_COMMENTS_MARKERS={missing_comment_markers}")
if missing_comment_markers:
    raise SystemExit("FAIL: comments markers missing")

ad_markers = ("adsbygoogle.js", "pagead2.googlesyndication.com", "AdSense")
missing_ad_markers = [name for name in ad_markers if name not in source]
print(f"MISSING_AD_MARKERS={missing_ad_markers}")
if missing_ad_markers:
    raise SystemExit("FAIL: ad markers missing")

article_markers = ("item-post", "post-body", "application/ld+json", "entry-title")
missing_article_markers = [name for name in article_markers if name not in source]
print(f"MISSING_ARTICLE_MARKERS={missing_article_markers}")
if missing_article_markers:
    raise SystemExit("FAIL: article markers missing")

media_markers = ("iframe", "video-frame", "post-body table", "post-body img")
missing_media_markers = [name for name in media_markers if name not in source]
print(f"MISSING_CONTENT_MEDIA_MARKERS={missing_media_markers}")
if missing_media_markers:
    raise SystemExit("FAIL: content media markers missing")

print(f"WIDGET_TYPE_INVENTORY={sorted(set(e.attrib.get('type', 'unknown') for e in widgets))}")
print(f"SECTION_INVENTORY={sorted(set(e.attrib.get('id', 'unknown') for e in sections))}")

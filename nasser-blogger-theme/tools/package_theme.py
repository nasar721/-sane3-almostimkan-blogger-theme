#!/usr/bin/env python3
"""Build a review archive without changing the source theme."""

from pathlib import Path
import zipfile

workspace = Path(__file__).resolve().parents[1]
output = workspace.parent / "nasser-blogger-theme-review.zip"

paths = [
    workspace / "source" / "theme.xml",
    workspace / "README.md",
    workspace / "docs" / "initial-audit.md",
    workspace / "tools" / "validate_theme.py",
    workspace / "tools" / "compare_theme.py",
    workspace / "tools" / "package_theme.py",
    workspace / "tools" / "development-manifest.json",
]

with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
    for path in paths:
        archive.write(path, path.relative_to(workspace.parent))

print(f"PACKAGE_CREATED={output}")

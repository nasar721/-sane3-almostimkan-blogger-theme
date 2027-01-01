#!/usr/bin/env python3
"""Report a safe, concise comparison between backup and working theme."""

from pathlib import Path
import difflib
import sys

workspace = Path(__file__).resolve().parents[1]
backup = workspace / "backup" / "theme-original-2026-12-27.xml"
working = workspace / "source" / "theme.xml"

if len(sys.argv) > 2:
    backup = Path(sys.argv[1])
    working = Path(sys.argv[2])

old = backup.read_text(encoding="utf-8").splitlines()
new = working.read_text(encoding="utf-8").splitlines()
diff = list(difflib.unified_diff(old, new, fromfile=str(backup), tofile=str(working), n=2))

print(f"BACKUP_LINES={len(old)}")
print(f"WORKING_LINES={len(new)}")
print(f"DIFF_OPERATIONS={len(diff)}")
print(f"CHANGED={old != new}")

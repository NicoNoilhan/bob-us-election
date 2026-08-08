#!/usr/bin/env python3
"""Validate a Bob's Campaign Trail chapter HTML file for structural correctness.

Usage: python3 scripts/validate_chapter.py <path-to-chapter.html>
"""
import os
import re
import sys


def validate(path):
    errors = []
    if not os.path.isfile(path):
        return [f"File not found: {path}"]
    html = open(path, encoding="utf-8").read()

    panel_count = len(re.findall(r'<section class="panel', html))
    if panel_count == 0:
        errors.append('No panels found (expected at least one <section class="panel">)')

    marker_ids = set(re.findall(r'data-fn="(\d+)"', html))
    footnote_ids = set(re.findall(r'id="fn-(\d+)"', html))
    if marker_ids != footnote_ids:
        missing_notes = marker_ids - footnote_ids
        orphan_notes = footnote_ids - marker_ids
        if missing_notes:
            errors.append(f"Footnote markers with no matching note: {sorted(missing_notes)}")
        if orphan_notes:
            errors.append(f"Footnotes with no matching marker: {sorted(orphan_notes)}")

    img_srcs = re.findall(r'<img[^>]+src="([^"]+)"', html)
    for src in img_srcs:
        if src.startswith("http"):
            continue
        resolved = os.path.normpath(os.path.join(os.path.dirname(path), src))
        if not os.path.isfile(resolved):
            errors.append(f"Missing image file: {src} (resolved to {resolved})")

    return errors


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: validate_chapter.py <path-to-chapter.html>")
        sys.exit(2)
    errs = validate(sys.argv[1])
    if errs:
        print(f"FAIL: {len(errs)} issue(s) in {sys.argv[1]}")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print(f"OK: {sys.argv[1]} passed validation")
    sys.exit(0)

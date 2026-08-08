#!/usr/bin/env python3
"""Unit tests for validate_chapter.py — run with: python3 scripts/test_validate_chapter.py"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_chapter import validate

GOOD_HTML = """
<html><body>
<section class="panel">
  <figure class="panel-frame"><img src="../assets/images/test.jpg" alt="test"></figure>
  <div class="speech-bubble"><p>Hello<sup class="fn-marker" data-fn="1">*</sup></p></div>
  <aside class="panel-footnotes"><ol><li id="fn-1">Note text</li></ol></aside>
</section>
</body></html>
"""

BAD_HTML_MISSING_FOOTNOTE = """
<html><body>
<section class="panel">
  <div class="speech-bubble"><p>Hello<sup class="fn-marker" data-fn="1">*</sup></p></div>
</section>
</body></html>
"""

BAD_HTML_NO_PANELS = "<html><body><p>Nothing here</p></body></html>"

BAD_HTML_MISSING_IMAGE = """
<html><body>
<section class="panel">
  <figure class="panel-frame"><img src="../assets/images/nonexistent.jpg" alt="missing"></figure>
  <div class="speech-bubble"><p>Hello<sup class="fn-marker" data-fn="1">*</sup></p></div>
  <aside class="panel-footnotes"><ol><li id="fn-1">Note text</li></ol></aside>
</section>
</body></html>
"""

BAD_HTML_ORPHAN_FOOTNOTE = """
<html><body>
<section class="panel">
  <figure class="panel-frame"><img src="../assets/images/test.jpg" alt="test"></figure>
  <div class="speech-bubble"><p>Hello</p></div>
  <aside class="panel-footnotes"><ol><li id="fn-1">Orphan note</li></ol></aside>
</section>
</body></html>
"""


def with_temp_html(content, fn):
    with tempfile.TemporaryDirectory() as d:
        images_dir = os.path.join(d, "assets", "images")
        os.makedirs(images_dir, exist_ok=True)
        open(os.path.join(images_dir, "test.jpg"), "w").write("fake")
        chapters_dir = os.path.join(d, "chapters")
        os.makedirs(chapters_dir, exist_ok=True)
        path = os.path.join(chapters_dir, "chapter-test.html")
        open(path, "w", encoding="utf-8").write(content)
        return fn(path)


def test_good_html_passes():
    errors = with_temp_html(GOOD_HTML, validate)
    assert errors == [], f"Expected no errors, got {errors}"
    print("PASS: test_good_html_passes")


def test_missing_footnote_fails():
    errors = with_temp_html(BAD_HTML_MISSING_FOOTNOTE, validate)
    assert any("no matching note" in e for e in errors), f"Expected missing-footnote error, got {errors}"
    print("PASS: test_missing_footnote_fails")


def test_no_panels_fails():
    errors = with_temp_html(BAD_HTML_NO_PANELS, validate)
    assert any("No panels" in e for e in errors), f"Expected no-panels error, got {errors}"
    print("PASS: test_no_panels_fails")


def test_missing_file_fails():
    errors = validate("/nonexistent/path.html")
    assert errors and "not found" in errors[0]
    print("PASS: test_missing_file_fails")


def test_missing_image_fails():
    errors = with_temp_html(BAD_HTML_MISSING_IMAGE, validate)
    assert any("Missing image file" in e for e in errors), f"Expected missing-image error, got {errors}"
    print("PASS: test_missing_image_fails")


def test_orphan_footnote_fails():
    errors = with_temp_html(BAD_HTML_ORPHAN_FOOTNOTE, validate)
    assert any("no matching marker" in e for e in errors), f"Expected orphan-footnote error, got {errors}"
    print("PASS: test_orphan_footnote_fails")


if __name__ == "__main__":
    test_good_html_passes()
    test_missing_footnote_fails()
    test_no_panels_fails()
    test_missing_file_fails()
    test_missing_image_fails()
    test_orphan_footnote_fails()
    print("All tests passed.")

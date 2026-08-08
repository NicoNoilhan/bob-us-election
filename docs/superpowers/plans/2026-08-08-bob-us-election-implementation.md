# Bob's Campaign Trail — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and deploy a 5-chapter static webcomic ("Bob's Campaign Trail") that teaches the US presidential election system in English, for Nicolas's 1ère AMC class, hosted on GitHub Pages at `NicoNoilhan/bob-us-election`.

**Architecture:** A dependency-free static site (plain HTML/CSS/vanilla JS, no build step, no backend). Each chapter is a standalone HTML page reading top-to-bottom as a vertical-scroll comic: alternating "panels" (an image or inline SVG in a comic-style frame, paired with a Bob speech bubble) with scroll-reveal animation and a scroll progress bar. Shared engine code (CSS + JS) lives once in `assets/` and every chapter page includes it. A small Python content pipeline (`scripts/fetch_images.py` + `scripts/image-manifest.json`) downloads and locally caches the real-world photos used in panels from the Pexels API, and `scripts/validate_chapter.py` structurally checks each finished chapter page (panel count, footnote/marker consistency, image files actually present) before it's considered done.

**Tech Stack:** HTML5, CSS3, vanilla JavaScript (IntersectionObserver), Python 3 (content pipeline + validator, stdlib only — no pip installs), GitHub Pages for hosting, `gh` CLI (already authenticated as NicoNoilhan) for repo/Pages operations.

## Global Constraints

- Dialogue and content are 100% English — no inline translation in the main text (per the approved design spec).
- Difficult terms get a footnote marker (`*`, numbered per-chapter starting at 1) with the French gloss in a small-print footnote block at the bottom of that panel — never a hover/click/JS-revealed hint.
- Static site only: no build step, no bundler, no backend, no runtime API calls from the deployed pages. All images are downloaded ahead of time into `assets/images/`.
- All internal links and asset references use **relative paths** (the site is served from a GitHub Pages *project* subpath: `https://niconoilhan.github.io/bob-us-election/`, not the domain root).
- Reuse Bob's existing brand identity: colors `--navy: #021B55`, `--orange: #FF7200`, `--blue: #6EC1E4`; existing pose assets `bob.png`, `bob-wave.png`, `bob-thinking.png`, `bob-celebrate.png`, `bob-present.png`, `bob-thumbsup.png` (sourced from `~/turboenglishbob-build/assets/bob/`).
- **Never commit the Pexels API key.** `scripts/fetch_images.py` reads it only from the `PEXELS_API_KEY` environment variable at content-authoring time; the deployed site never calls Pexels at runtime.
- Every chapter HTML file must pass `scripts/validate_chapter.py` before being committed.
- Repo: `~/bob-us-election` (already initialized, `main` branch, remote `origin` = `https://github.com/NicoNoilhan/bob-us-election.git`, design spec already committed at `docs/superpowers/specs/2026-08-08-bob-us-election-design.md`).

---

## Task 1: Repo scaffolding & shared brand assets

**Files:**
- Create: `assets/bob/bob.png`, `assets/bob/bob-wave.png`, `assets/bob/bob-thinking.png`, `assets/bob/bob-celebrate.png`, `assets/bob/bob-present.png`, `assets/bob/bob-thumbsup.png` (copied, not authored)
- Create: `assets/images/.gitkeep`
- Create: `scripts/image-manifest.json`
- Modify: `.gitignore` (already exists with `.DS_Store` rules)

**Interfaces:**
- Produces: `assets/bob/*.png` (consumed by every chapter's speech-bubble `<img class="bob-pose">`), `scripts/image-manifest.json` (consumed by Task 3's fetch script and appended to by Tasks 4–8)

- [ ] **Step 1: Copy Bob's pose assets into the new repo**

```bash
mkdir -p ~/bob-us-election/assets/bob
cp ~/turboenglishbob-build/assets/bob/bob.png \
   ~/turboenglishbob-build/assets/bob/bob-wave.png \
   ~/turboenglishbob-build/assets/bob/bob-thinking.png \
   ~/turboenglishbob-build/assets/bob/bob-celebrate.png \
   ~/turboenglishbob-build/assets/bob/bob-present.png \
   ~/turboenglishbob-build/assets/bob/bob-thumbsup.png \
   ~/bob-us-election/assets/bob/
ls -la ~/bob-us-election/assets/bob/
```

Expected: 6 PNG files listed.

- [ ] **Step 2: Create the empty images directory placeholder and manifest**

```bash
mkdir -p ~/bob-us-election/assets/images ~/bob-us-election/scripts
touch ~/bob-us-election/assets/images/.gitkeep
```

Write `scripts/image-manifest.json`:

```json
[]
```

- [ ] **Step 3: Commit**

```bash
cd ~/bob-us-election
git add assets/bob assets/images/.gitkeep scripts/image-manifest.json
git commit -m "chore: scaffold assets directories, copy Bob pose set"
git push
```

---

## Task 2: Shared reading engine (CSS + JS) and structural validator

**Files:**
- Create: `assets/css/style.css`
- Create: `assets/js/reader.js`
- Create: `scripts/validate_chapter.py`
- Test: `scripts/test_validate_chapter.py`

**Interfaces:**
- Produces: CSS classes `.chapter-page`, `.progress-bar`/`.progress-fill`, `.panel`/`.panel.is-visible`/`.panel--text-only`, `.panel-frame`/`.panel-frame--svg`, `.speech-bubble`/`.speech-bubble--large`/`.bob-pose`, `.fn-marker`, `.panel-footnotes`, `.chapter-nav`, `.chapter-header`/`.back-link` — all consumed by chapter pages built in Tasks 4–9.
- Produces: `reader.js` auto-initializes on `DOMContentLoaded` (no manual call needed by chapter pages beyond `<script src="../assets/js/reader.js"></script>`).
- Produces: `python3 scripts/validate_chapter.py <path-to-chapter.html>` — exit 0 + prints `OK: ...` if valid, exit 1 + prints each issue if not. Consumed by Tasks 4–8's verification steps.

- [ ] **Step 1: Write the failing test for the validator**

Create `scripts/test_validate_chapter.py`:

```python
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


if __name__ == "__main__":
    test_good_html_passes()
    test_missing_footnote_fails()
    test_no_panels_fails()
    test_missing_file_fails()
    print("All tests passed.")
```

- [ ] **Step 2: Run it to verify it fails**

```bash
cd ~/bob-us-election
python3 scripts/test_validate_chapter.py
```

Expected: `ModuleNotFoundError: No module named 'validate_chapter'` (the module doesn't exist yet).

- [ ] **Step 3: Implement `scripts/validate_chapter.py`**

```python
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
```

- [ ] **Step 4: Run the test to verify it passes**

```bash
cd ~/bob-us-election
python3 scripts/test_validate_chapter.py
```

Expected: four `PASS: ...` lines and `All tests passed.`

- [ ] **Step 5: Write `assets/css/style.css`**

```css
:root {
  --navy: #021B55;
  --orange: #FF7200;
  --blue: #6EC1E4;
  --paper: #FFF9F2;
  --ink: #171717;
}

* { box-sizing: border-box; }

html, body {
  margin: 0;
  padding: 0;
  background: var(--paper);
  color: var(--ink);
  font-family: 'Poppins', 'Muli', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  line-height: 1.6;
}

.progress-bar {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 6px;
  background: rgba(2, 27, 85, 0.1);
  z-index: 50;
}

.progress-fill {
  height: 100%;
  width: 0%;
  background: var(--orange);
  transition: width 0.1s linear;
}

.chapter-header {
  max-width: 640px;
  margin: 0 auto;
  padding: 32px 24px 16px;
  text-align: center;
}

.chapter-header h1 {
  color: var(--navy);
  font-size: clamp(24px, 4vw, 36px);
  margin: 8px 0 0;
}

.back-link {
  color: var(--navy);
  font-weight: 700;
  text-decoration: none;
  font-size: 0.9rem;
}

.back-link:hover { color: var(--orange); }

main {
  max-width: 640px;
  margin: 0 auto;
  padding: 16px 24px 32px;
}

.panel {
  opacity: 0;
  transform: translateY(24px);
  transition: opacity 0.5s ease, transform 0.5s ease;
  margin-bottom: 40px;
}

.panel.is-visible {
  opacity: 1;
  transform: translateY(0);
}

.panel-frame {
  position: relative;
  border: 4px solid var(--navy);
  border-radius: 4px;
  overflow: hidden;
  box-shadow: 6px 6px 0 rgba(2, 27, 85, 0.15);
  transform: rotate(-1deg);
  margin: 0 auto 16px;
  max-width: 560px;
  background: white;
}

.panel:nth-child(even) .panel-frame { transform: rotate(1deg); }

.panel-frame img,
.panel-frame svg {
  display: block;
  width: 100%;
  height: auto;
}

.panel-frame::after {
  content: '';
  position: absolute;
  inset: 0;
  background-image: radial-gradient(circle, var(--ink) 1px, transparent 1.4px);
  background-size: 6px 6px;
  opacity: 0.06;
  mix-blend-mode: multiply;
  pointer-events: none;
}

.panel-frame--svg svg { padding: 16px; background: white; }

.speech-bubble {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  max-width: 560px;
  margin: 0 auto;
  background: #fff;
  border: 3px solid var(--navy);
  border-radius: 16px;
  padding: 14px 18px;
}

.speech-bubble--large { padding: 24px 28px; }

.speech-bubble .bob-pose {
  width: 48px;
  height: 48px;
  flex-shrink: 0;
}

.speech-bubble p { margin: 0; font-size: 1.05rem; line-height: 1.5; }

.fn-marker { color: var(--orange); font-weight: 700; }

.panel--text-only .speech-bubble { max-width: 560px; }

.panel-footnotes {
  max-width: 560px;
  margin: 8px auto 0;
  font-size: 0.8rem;
  color: #555;
  border-top: 1px dashed #ccc;
  padding-top: 8px;
}

.panel-footnotes ol { margin: 0; padding-left: 18px; }

.chapter-nav {
  max-width: 640px;
  margin: 24px auto 64px;
  padding: 0 24px;
  display: flex;
  justify-content: space-between;
  gap: 12px;
}

.chapter-nav a {
  display: inline-block;
  padding: 10px 18px;
  border: 3px solid var(--navy);
  border-radius: 999px;
  text-decoration: none;
  color: var(--navy);
  font-weight: 700;
  background: #fff;
}

.chapter-nav a:hover { background: var(--navy); color: #fff; }

@media (max-width: 480px) {
  .speech-bubble p { font-size: 0.95rem; }
}
```

- [ ] **Step 6: Write `assets/js/reader.js`**

```javascript
function initScrollReveal() {
  const panels = document.querySelectorAll('.panel');
  if (!panels.length) return;
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.2 });
  panels.forEach((panel) => observer.observe(panel));
}

function initProgressBar() {
  const fill = document.querySelector('.progress-fill');
  if (!fill) return;
  const update = () => {
    const scrollable = document.documentElement.scrollHeight - window.innerHeight;
    const progress = scrollable > 0 ? (window.scrollY / scrollable) * 100 : 0;
    fill.style.width = progress + '%';
  };
  window.addEventListener('scroll', update, { passive: true });
  update();
}

document.addEventListener('DOMContentLoaded', () => {
  initScrollReveal();
  initProgressBar();
});
```

- [ ] **Step 7: Commit**

```bash
cd ~/bob-us-election
git add assets/css/style.css assets/js/reader.js scripts/validate_chapter.py scripts/test_validate_chapter.py
git commit -m "feat: add shared reading engine (CSS/JS) and chapter validator"
git push
```

---

## Task 3: Pexels image-sourcing pipeline

**Files:**
- Create: `scripts/fetch_images.py`

**Interfaces:**
- Consumes: `scripts/image-manifest.json` (list of `{"filename": ..., "query": ...}` objects, appended to by Tasks 4–8), environment variable `PEXELS_API_KEY`.
- Produces: downloads into `assets/images/<filename>`, appends attribution lines to `assets/images/CREDITS.md`. Idempotent — skips files that already exist on disk.

- [ ] **Step 1: Write `scripts/fetch_images.py`**

```python
#!/usr/bin/env python3
"""Download curated Pexels photos listed in scripts/image-manifest.json into assets/images/.

Requires the PEXELS_API_KEY environment variable to be set. Never hardcode
the key in this file — it must not be committed to this public repo.

Usage: PEXELS_API_KEY=xxxx python3 scripts/fetch_images.py
"""
import json
import os
import sys
import urllib.parse
import urllib.request

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
MANIFEST_PATH = os.path.join(SCRIPT_DIR, "image-manifest.json")
IMAGES_DIR = os.path.join(REPO_ROOT, "assets", "images")


def search_pexels(query, api_key):
    url = f"https://api.pexels.com/v1/search?query={urllib.parse.quote(query)}&per_page=1&orientation=landscape"
    req = urllib.request.Request(url, headers={"Authorization": api_key})
    with urllib.request.urlopen(req) as resp:
        data = json.load(resp)
    photos = data.get("photos", [])
    if not photos:
        raise RuntimeError(f"No Pexels results for query: {query!r}")
    photo = photos[0]
    return photo["src"]["large"], photo["photographer"], photo["url"]


def main():
    api_key = os.environ.get("PEXELS_API_KEY")
    if not api_key:
        print("ERROR: set the PEXELS_API_KEY environment variable before running this script.")
        sys.exit(1)

    os.makedirs(IMAGES_DIR, exist_ok=True)
    manifest = json.load(open(MANIFEST_PATH, encoding="utf-8"))
    credits_lines = []
    for entry in manifest:
        filename = entry["filename"]
        dest = os.path.join(IMAGES_DIR, filename)
        if os.path.isfile(dest):
            print(f"SKIP (already downloaded): {filename}")
            continue
        src_url, photographer, page_url = search_pexels(entry["query"], api_key)
        urllib.request.urlretrieve(src_url, dest)
        credits_lines.append(f"- {filename}: photo by {photographer} on Pexels ({page_url})")
        print(f"OK: {filename} <- {entry['query']!r} (photographer: {photographer})")

    if credits_lines:
        with open(os.path.join(IMAGES_DIR, "CREDITS.md"), "a", encoding="utf-8") as f:
            f.write("\n".join(credits_lines) + "\n")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Verify it runs cleanly against the (still-empty) manifest**

```bash
cd ~/bob-us-election
export PEXELS_API_KEY="<the Pexels API key on file in ~/.claude/CLAUDE.md>"
python3 scripts/fetch_images.py
```

Expected: no output (empty manifest, nothing to do) and exit code 0.

- [ ] **Step 3: Commit**

```bash
cd ~/bob-us-election
git add scripts/fetch_images.py
git commit -m "feat: add Pexels image-sourcing pipeline"
git push
```

---

## Task 4: Chapter 1 — "The Race Begins"

**Files:**
- Create: `chapters/chapter-1.html`
- Modify: `scripts/image-manifest.json` (append this chapter's entries)

**Interfaces:**
- Consumes: `assets/css/style.css`, `assets/js/reader.js`, `assets/bob/*.png` (Task 2/1), `scripts/fetch_images.py` + manifest (Task 3), `scripts/validate_chapter.py` (Task 2)
- Produces: `chapters/chapter-1.html`, referenced by `index.html` (Task 9) and by `chapters/chapter-2.html`'s "previous" link (Task 5)

**Content table** (pose / image or special / dialogue / footnote):

| # | Pose | Image (filename ← Pexels query, or SPECIAL) | Dialogue | Footnote |
|---|------|------|----------|----------|
| 1 | thinking | `ch1-badge.jpg` ← `press badge newsroom desk` | "Uh... guys? Someone just handed me a press badge that says 'ELECTION CORRESPONDENT.' I don't even have a driver's license. But okay — let's do this!" | — |
| 2 | present | `ch1-rally.jpg` ← `political rally crowd flags` | "First things first: in the US, two parties dominate the race — the Democrats (symbol: a donkey) and the Republicans (symbol: an elephant). Everyone else runs a much longer, much lonelier race." | — |
| 3 | wave | `ch1-constitution.jpg` ← `united states constitution document` | "Before anyone can run, the Constitution sets three rules. You must be a natural-born citizen*, at least 35 years old, and have lived in the US for at least 14 years. No exceptions — not even for me, and I've lived here zero years." | 1: "natural-born citizen = né(e) citoyen(ne) américain(e) (pas naturalisé(e))" |
| 4 | thinking | `ch1-voting-line.jpg` ← `voters line polling place` | "Next: winning your own party's nomination. Some states hold primaries** — basically a mini-election where party members vote. Other states hold caucuses*** — local meetings where people discuss and vote in person. All 50 states, one enormous scavenger hunt." | 2: "primary = élection interne où les électeurs inscrits dans un parti choisissent leur candidat" · 3: "caucus = réunion locale du parti où les militants discutent puis votent" |
| 5 | present | `ch1-winter-town.jpg` ← `snowy small town winter street` | "And it always starts the same way: Iowa's caucuses, then New Hampshire's primary — the first two contests in the whole country. Candidates practically live there for a year, shaking every hand in the state." | — |
| 6 | celebrate | `ch1-convention.jpg` ← `convention crowd confetti celebration` | "Win enough delegates**** state by state, and by summer you've got the number you need. Time for the National Convention — one giant party rally where the winner is officially crowned the nominee." | 4: "delegate = personne désignée pour représenter les électeurs d'un État à la convention du parti" |
| 7 | thumbsup | `ch1-handshake.jpg` ← `two people handshake stage` | "The nominee picks a running mate*****— together they're 'the ticket.' Fun fact: in 2020, Kamala Harris became the first Black and Indian-American woman on a major-party ticket, running as Biden's VP pick." | 5: "running mate = colistier/colistière, le candidat à la vice-présidence choisi par le candidat à la présidence" |
| 8 | wave | `ch1-road-sunset.jpg` ← `open road sunset travel` | "Okay! Parties: sorted. Candidate: chosen. But now comes the part that costs literally billions of dollars... Next stop: Money & Media. Wish me luck — and maybe a coffee." | — |

- [ ] **Step 1: Add this chapter's entries to `scripts/image-manifest.json`**

Replace the file's contents (it was `[]`) with:

```json
[
  {"filename": "ch1-badge.jpg", "query": "press badge newsroom desk"},
  {"filename": "ch1-rally.jpg", "query": "political rally crowd flags"},
  {"filename": "ch1-constitution.jpg", "query": "united states constitution document"},
  {"filename": "ch1-voting-line.jpg", "query": "voters line polling place"},
  {"filename": "ch1-winter-town.jpg", "query": "snowy small town winter street"},
  {"filename": "ch1-convention.jpg", "query": "convention crowd confetti celebration"},
  {"filename": "ch1-handshake.jpg", "query": "two people handshake stage"},
  {"filename": "ch1-road-sunset.jpg", "query": "open road sunset travel"}
]
```

- [ ] **Step 2: Fetch the images**

```bash
cd ~/bob-us-election
export PEXELS_API_KEY="<the Pexels API key on file in ~/.claude/CLAUDE.md>"
python3 scripts/fetch_images.py
ls assets/images/
```

Expected: 8 new `.jpg` files listed plus `CREDITS.md`.

- [ ] **Step 3: Write `chapters/chapter-1.html`**

Use this exact skeleton, with all 8 panels from the content table above following the two worked patterns below (with-footnote and without):

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Chapter 1 — The Race Begins | Bob's Campaign Trail</title>
<link rel="stylesheet" href="../assets/css/style.css">
</head>
<body class="chapter-page">
<div class="progress-bar"><div class="progress-fill"></div></div>
<header class="chapter-header">
  <a href="../index.html" class="back-link">← All chapters</a>
  <h1>Chapter 1 — The Race Begins</h1>
</header>
<main>

  <section class="panel">
    <figure class="panel-frame">
      <img src="../assets/images/ch1-badge.jpg" alt="A press badge on a newsroom desk">
    </figure>
    <div class="speech-bubble">
      <img class="bob-pose" src="../assets/bob/bob-thinking.png" alt="Bob">
      <p>Uh... guys? Someone just handed me a press badge that says "ELECTION CORRESPONDENT." I don't even have a driver's license. But okay — let's do this!</p>
    </div>
  </section>

  <section class="panel">
    <figure class="panel-frame">
      <img src="../assets/images/ch1-rally.jpg" alt="A political rally crowd waving flags">
    </figure>
    <div class="speech-bubble">
      <img class="bob-pose" src="../assets/bob/bob-present.png" alt="Bob">
      <p>First things first: in the US, two parties dominate the race — the Democrats (symbol: a donkey) and the Republicans (symbol: an elephant). Everyone else runs a much longer, much lonelier race.</p>
    </div>
  </section>

  <section class="panel">
    <figure class="panel-frame">
      <img src="../assets/images/ch1-constitution.jpg" alt="A copy of the United States Constitution">
    </figure>
    <div class="speech-bubble">
      <img class="bob-pose" src="../assets/bob/bob-wave.png" alt="Bob">
      <p>Before anyone can run, the Constitution sets three rules. You must be a natural-born citizen<sup class="fn-marker" data-fn="1">*</sup>, at least 35 years old, and have lived in the US for at least 14 years. No exceptions — not even for me, and I've lived here zero years.</p>
    </div>
    <aside class="panel-footnotes">
      <ol>
        <li id="fn-1"><sup>*</sup> natural-born citizen = né(e) citoyen(ne) américain(e) (pas naturalisé(e))</li>
      </ol>
    </aside>
  </section>

  <section class="panel">
    <figure class="panel-frame">
      <img src="../assets/images/ch1-voting-line.jpg" alt="Voters lining up outside a polling place">
    </figure>
    <div class="speech-bubble">
      <img class="bob-pose" src="../assets/bob/bob-thinking.png" alt="Bob">
      <p>Next: winning your own party's nomination. Some states hold primaries<sup class="fn-marker" data-fn="2">**</sup> — basically a mini-election where party members vote. Other states hold caucuses<sup class="fn-marker" data-fn="3">***</sup> — local meetings where people discuss and vote in person. All 50 states, one enormous scavenger hunt.</p>
    </div>
    <aside class="panel-footnotes">
      <ol>
        <li id="fn-2"><sup>**</sup> primary = élection interne où les électeurs inscrits dans un parti choisissent leur candidat</li>
        <li id="fn-3"><sup>***</sup> caucus = réunion locale du parti où les militants discutent puis votent</li>
      </ol>
    </aside>
  </section>

  <section class="panel">
    <figure class="panel-frame">
      <img src="../assets/images/ch1-winter-town.jpg" alt="A snowy small town street">
    </figure>
    <div class="speech-bubble">
      <img class="bob-pose" src="../assets/bob/bob-present.png" alt="Bob">
      <p>And it always starts the same way: Iowa's caucuses, then New Hampshire's primary — the first two contests in the whole country. Candidates practically live there for a year, shaking every hand in the state.</p>
    </div>
  </section>

  <section class="panel">
    <figure class="panel-frame">
      <img src="../assets/images/ch1-convention.jpg" alt="A crowd celebrating with confetti at a convention">
    </figure>
    <div class="speech-bubble">
      <img class="bob-pose" src="../assets/bob/bob-celebrate.png" alt="Bob">
      <p>Win enough delegates<sup class="fn-marker" data-fn="4">****</sup> state by state, and by summer you've got the number you need. Time for the National Convention — one giant party rally where the winner is officially crowned the nominee.</p>
    </div>
    <aside class="panel-footnotes">
      <ol>
        <li id="fn-4"><sup>****</sup> delegate = personne désignée pour représenter les électeurs d'un État à la convention du parti</li>
      </ol>
    </aside>
  </section>

  <section class="panel">
    <figure class="panel-frame">
      <img src="../assets/images/ch1-handshake.jpg" alt="Two people shaking hands on a stage">
    </figure>
    <div class="speech-bubble">
      <img class="bob-pose" src="../assets/bob/bob-thumbsup.png" alt="Bob">
      <p>The nominee picks a running mate<sup class="fn-marker" data-fn="5">*****</sup> — together they're "the ticket." Fun fact: in 2020, Kamala Harris became the first Black and Indian-American woman on a major-party ticket, running as Biden's VP pick.</p>
    </div>
    <aside class="panel-footnotes">
      <ol>
        <li id="fn-5"><sup>*****</sup> running mate = colistier/colistière, le candidat à la vice-présidence choisi par le candidat à la présidence</li>
      </ol>
    </aside>
  </section>

  <section class="panel">
    <figure class="panel-frame">
      <img src="../assets/images/ch1-road-sunset.jpg" alt="An open road at sunset">
    </figure>
    <div class="speech-bubble">
      <img class="bob-pose" src="../assets/bob/bob-wave.png" alt="Bob">
      <p>Okay! Parties: sorted. Candidate: chosen. But now comes the part that costs literally billions of dollars... Next stop: Money &amp; Media. Wish me luck — and maybe a coffee.</p>
    </div>
  </section>

</main>
<nav class="chapter-nav">
  <span></span>
  <a href="chapter-2.html">Next chapter →</a>
</nav>
<script src="../assets/js/reader.js"></script>
</body>
</html>
```

- [ ] **Step 4: Validate the chapter**

```bash
cd ~/bob-us-election
python3 scripts/validate_chapter.py chapters/chapter-1.html
```

Expected: `OK: chapters/chapter-1.html passed validation`

- [ ] **Step 5: Visually verify with a screenshot**

```bash
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless --disable-gpu --screenshot=/tmp/ch1-check.png --window-size=800,5200 "file://$(pwd)/chapters/chapter-1.html"
```

Read `/tmp/ch1-check.png` and confirm: all 8 panels render with visible images inside the navy comic-frame border, Bob's pose icon appears in each speech bubble, footnote text appears under panels 3, 4, 6, and 7, text is legible, no broken-image icons.

- [ ] **Step 6: Commit**

```bash
cd ~/bob-us-election
git add chapters/chapter-1.html scripts/image-manifest.json assets/images/
git commit -m "feat: add Chapter 1 — The Race Begins"
git push
```

---

## Task 5: Chapter 2 — "Money & Media"

**Files:**
- Create: `chapters/chapter-2.html`
- Modify: `chapters/chapter-1.html:` last line of `<nav class="chapter-nav">` — no change needed, already points to `chapter-2.html`
- Modify: `scripts/image-manifest.json` (append)

**Interfaces:** same as Task 4, plus this chapter introduces the `.panel-frame--svg` pattern for one custom inline SVG diagram (no Pexels image for that panel).

**Content table:**

| # | Pose | Image / SPECIAL | Dialogue | Footnote |
|---|------|------|----------|----------|
| 1 | thinking | `ch2-tv-static.jpg` ← `television static screen` | "Whoa. I turned on the TV for five minutes and saw eleven campaign ads. ELEVEN. Welcome to the most expensive show on earth: the general election campaign." | — |
| 2 | wave | **SVG: swing-state gauge** (see below) | "Here's the map that explains everything. Most states vote the same way every single time — 'red' for Republicans, 'blue' for Democrats. But a handful of 'purple' swing states* could genuinely go either way." | 1: "swing state / purple state = État-clé qui peut basculer d'un parti à l'autre, contrairement aux États 'rouges' ou 'bleus' toujours acquis à un camp" |
| 3 | present | `ch2-canvassing.jpg` ← `campaign volunteers door to door` | "So guess where all the money and the candidates' time go? Swing states. A voter in Pennsylvania might get five campaign visits; a voter in a 'safe' state might get zero. Democracy, but weirdly geographic." | — |
| 4 | thinking | `ch2-debate.jpg` ← `debate podium microphone stage` | "Then come the debates. Believe it or not, this tradition goes back to Abraham Lincoln, whose debate speeches made him famous decades before he became president. Every election since 1976, the two nominees have faced off on live TV." | — |
| 5 | wave | `ch2-money.jpg` ← `money dollars stack` | "Running a campaign costs a fortune, and most of it comes from groups called PACs and Super PACs**. A regular PAC can give money straight to a candidate, but only in small amounts. A Super PAC can raise and spend unlimited money — it just legally can't coordinate directly with the candidate's own campaign." | 2: "PAC (Political Action Committee) = comité qui collecte des fonds pour soutenir des candidats ; un Super PAC peut lever des sommes illimitées, mais sans coordination directe avec le candidat" |
| 6 | thinking | `ch2-newspaper.jpg` ← `person reading newspaper` | "And then there's me, trying to figure out what's even true. My editor gave me five words to remember: bias, clickbait, misinformation, disinformation, propaganda***. Basically: check your source before you believe the headline." | 3: "bias = parti pris ; misinformation = fausse information partagée sans le savoir ; disinformation = fausse information diffusée volontairement ; propaganda = propagande" |
| 7 | present | `ch2-protest-signs.jpg` ← `protest signs crowd` | "Every campaign also fights over 'the issues' — the economy, immigration, climate, and more. Candidates take different positions, and where they stand often decides which swing-state voters they can win over." | — |
| 8 | celebrate | `ch2-election-night.jpg` ← `election night crowd cheering` | "Ads, money, media, issues — all of it building up to one single day. The day the actual voting happens. Let's go see it in action." | — |

Panel 2's SVG (used in place of a `<figure class="panel-frame">` image):

```html
<figure class="panel-frame panel-frame--svg">
  <svg viewBox="0 0 400 120" role="img" aria-label="Diagram showing a spectrum from Republican red states to swing purple states to Democrat blue states">
    <rect x="0" y="40" width="140" height="40" fill="#d64545"/>
    <rect x="140" y="40" width="120" height="40" fill="#8b5fbf"/>
    <rect x="260" y="40" width="140" height="40" fill="#3b6fd6"/>
    <text x="70" y="100" text-anchor="middle" font-size="14" fill="#171717">RED STATES</text>
    <text x="200" y="100" text-anchor="middle" font-size="14" fill="#171717">SWING STATES</text>
    <text x="330" y="100" text-anchor="middle" font-size="14" fill="#171717">BLUE STATES</text>
    <polygon points="200,10 190,35 210,35" fill="#171717"/>
  </svg>
</figure>
```

- [ ] **Step 1: Append this chapter's entries to `scripts/image-manifest.json`**

Append these 7 objects to the existing JSON array (panel 2 needs no manifest entry — it's an inline SVG):

```json
{"filename": "ch2-tv-static.jpg", "query": "television static screen"},
{"filename": "ch2-canvassing.jpg", "query": "campaign volunteers door to door"},
{"filename": "ch2-debate.jpg", "query": "debate podium microphone stage"},
{"filename": "ch2-money.jpg", "query": "money dollars stack"},
{"filename": "ch2-newspaper.jpg", "query": "person reading newspaper"},
{"filename": "ch2-protest-signs.jpg", "query": "protest signs crowd"},
{"filename": "ch2-election-night.jpg", "query": "election night crowd cheering"}
```

- [ ] **Step 2: Fetch the images**

```bash
cd ~/bob-us-election
export PEXELS_API_KEY="<the Pexels API key on file in ~/.claude/CLAUDE.md>"
python3 scripts/fetch_images.py
```

Expected: 7 new files downloaded (previous chapter's files skipped).

- [ ] **Step 3: Write `chapters/chapter-2.html`**

Follow the exact same page skeleton as `chapters/chapter-1.html` (progress bar, header, `<main>`, nav, script tag), with:
- `<title>Chapter 2 — Money & Media | Bob's Campaign Trail</title>` and `<h1>Chapter 2 — Money & Media</h1>`
- The 8 panels from the content table above, using the same with-footnote / without-footnote patterns demonstrated in Task 4, substituting the SVG block above for panel 2 instead of an `<img>`
- `<nav class="chapter-nav">` with `<a href="chapter-1.html">← Previous chapter</a>` and `<a href="chapter-3.html">Next chapter →</a>`
- Footnote numbers 1, 2, 3 as shown in the content table (this chapter's own numbering, independent of Chapter 1's)

- [ ] **Step 4: Validate the chapter**

```bash
cd ~/bob-us-election
python3 scripts/validate_chapter.py chapters/chapter-2.html
```

Expected: `OK: chapters/chapter-2.html passed validation`

- [ ] **Step 5: Visually verify with a screenshot**

```bash
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless --disable-gpu --screenshot=/tmp/ch2-check.png --window-size=800,5200 "file://$(pwd)/chapters/chapter-2.html"
```

Read `/tmp/ch2-check.png` and confirm: the swing-state SVG diagram renders correctly inside its frame (3 colored bars + arrow + labels), all photo panels load, footnotes appear under panels 2, 5, 6.

- [ ] **Step 6: Commit**

```bash
cd ~/bob-us-election
git add chapters/chapter-2.html scripts/image-manifest.json assets/images/
git commit -m "feat: add Chapter 2 — Money & Media"
git push
```

---

## Task 6: Chapter 3 — "Election Day"

**Files:**
- Create: `chapters/chapter-3.html`
- Modify: `scripts/image-manifest.json` (append)

**Interfaces:** same as Task 4/5, plus this chapter introduces the `.panel--text-only` pattern (a panel with no image, just an enlarged speech bubble) for panel 2.

**Content table:**

| # | Pose | Image / SPECIAL | Dialogue | Footnote |
|---|------|------|----------|----------|
| 1 | thinking | `ch3-registration.jpg` ← `office desk registration form` | "Before you can vote, you have to register — and the rules change depending on the state. Some let you register the same day you vote; others want your name on the list a full 30 days early. You usually need proof of where you live and proof of who you are." | — |
| 2 | present | **TEXT-ONLY** | "Who's actually allowed to vote? Any US citizen 18 or older — with a catch. People in US territories like Puerto Rico, Guam, or the US Virgin Islands can vote locally, but not for President. Yes, really." | — |
| 3 | wave | `ch3-ballot-booth.jpg` ← `voting booth polling station` | "On the ballot, you're not just picking a president. Many states also ask you to vote directly on ballot measures* — an initiative (a law proposed by citizens themselves) or a referendum (a proposal sent to voters by the legislature)." | 1: "ballot measure = proposition soumise directement au vote des citoyens ; initiative = proposée par pétition citoyenne, referendum = proposée par les élus" |
| 4 | thinking | `ch3-mail-envelope.jpg` ← `mail envelope letter` | "You don't even have to show up in person. Absentee ballots** get mailed to registered voters who can't make it to a polling station, and a few states run their whole election by mail." | 2: "absentee ballot = bulletin de vote par correspondance" |
| 5 | present | `ch3-voted-sticker.jpg` ← `i voted sticker` | "By law, Election Day is always the same: the first Tuesday after the first Monday in November. Mark your calendars — well, mark an American's calendar, I don't think I'm eligible." | — |
| 6 | thinking | `ch3-results-board.jpg` ← `election night results studio` | "Here's the twist: because so many ballots now arrive by mail, counting can take days. So don't expect an answer the second the polls close — the real answer to 'who won' hides in a much stranger place. Follow me." | — |

Panel 2's text-only markup (used instead of a panel with `.panel-frame`):

```html
<section class="panel panel--text-only">
  <div class="speech-bubble speech-bubble--large">
    <img class="bob-pose" src="../assets/bob/bob-present.png" alt="Bob">
    <p>Who's actually allowed to vote? Any US citizen 18 or older — with a catch. People in US territories like Puerto Rico, Guam, or the US Virgin Islands can vote locally, but not for President. Yes, really.</p>
  </div>
</section>
```

- [ ] **Step 1: Append this chapter's entries to `scripts/image-manifest.json`**

```json
{"filename": "ch3-registration.jpg", "query": "office desk registration form"},
{"filename": "ch3-ballot-booth.jpg", "query": "voting booth polling station"},
{"filename": "ch3-mail-envelope.jpg", "query": "mail envelope letter"},
{"filename": "ch3-voted-sticker.jpg", "query": "i voted sticker"},
{"filename": "ch3-results-board.jpg", "query": "election night results studio"}
```

- [ ] **Step 2: Fetch the images**

```bash
cd ~/bob-us-election
export PEXELS_API_KEY="<the Pexels API key on file in ~/.claude/CLAUDE.md>"
python3 scripts/fetch_images.py
```

- [ ] **Step 3: Write `chapters/chapter-3.html`**

Same skeleton pattern as Tasks 4/5:
- `<title>Chapter 3 — Election Day | Bob's Campaign Trail</title>`, `<h1>Chapter 3 — Election Day</h1>`
- 6 panels per the content table, using the text-only pattern above for panel 2
- Nav: `<a href="chapter-2.html">← Previous chapter</a>` / `<a href="chapter-4.html">Next chapter →</a>`
- Footnotes 1, 2 as shown

- [ ] **Step 4: Validate**

```bash
cd ~/bob-us-election
python3 scripts/validate_chapter.py chapters/chapter-3.html
```

- [ ] **Step 5: Visually verify**

```bash
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless --disable-gpu --screenshot=/tmp/ch3-check.png --window-size=800,4200 "file://$(pwd)/chapters/chapter-3.html"
```

Confirm: panel 2 shows a larger centered speech bubble with no image frame above it; footnotes appear under panels 3 and 4.

- [ ] **Step 6: Commit**

```bash
cd ~/bob-us-election
git add chapters/chapter-3.html scripts/image-manifest.json assets/images/
git commit -m "feat: add Chapter 3 — Election Day"
git push
```

---

## Task 7: Chapter 4 — "The Electoral College"

**Files:**
- Create: `chapters/chapter-4.html`
- Modify: `scripts/image-manifest.json` (append)

**Interfaces:** same as prior tasks, plus a second custom SVG (elector bar chart) for panel 3, and two text-only panels (4 and 9).

**Content table:**

| # | Pose | Image / SPECIAL | Dialogue | Footnote |
|---|------|------|----------|----------|
| 1 | thinking | `ch4-capitol.jpg` ← `us capitol building washington` | "Plot twist nobody warned me about: when Americans vote for president, they're not actually voting for president. They're voting for electors* — real people who will cast the actual vote weeks later." | 1: "elector = grand électeur, membre du collège électoral qui vote officiellement pour élire le président" |
| 2 | present | `ch4-dc-building.jpg` ← `washington dc government building` | "Each state gets one elector per Senator and Representative it has in Congress. Add it all up nationwide and you get 538 electors total. To become President, you need more than half: 270." | — |
| 3 | wave | **SVG: elector bar chart** (see below) | "Not all states carry the same weight. California alone has 54 electors. Texas has 40. Tiny Alaska has just 3. Suddenly, campaigning in California and campaigning in Alaska are two very different jobs." | — |
| 4 | thinking | **TEXT-ONLY** | "In 48 states, it's winner-take-all: whoever gets the most votes in that state takes ALL its electors, even by one single vote. Only Maine and Nebraska split their electors more proportionally." | — |
| 5 | wave | `ch4-meeting-room.jpg` ← `formal meeting room wood paneling` | "In mid-December, the electors actually meet in their states and formally cast their votes. It sounds like a formality — and 99% of the time, it is." | — |
| 6 | thinking | `ch4-results-graphic.jpg` ← `election results map tv screen` | "But here's where it gets wild. In 2016, almost 3 million more Americans voted for Hillary Clinton than for Donald Trump. Trump still won — 304 electoral votes to 227 — because he won more of the right states." | — |
| 7 | thinking | `ch4-supreme-court.jpg` ← `supreme court building columns` | "It happened before, too. In 2000, the entire election came down to Florida — a margin of just 537 votes out of six million, and a Supreme Court decision that handed George W. Bush the presidency over Al Gore, despite Gore winning the popular vote nationwide." | — |
| 8 | present | `ch4-parchment.jpg` ← `old parchment document` | "Why does this weird system even exist? It's over 200 years old — a compromise the Founders made between a pure popular vote and letting Congress pick the president. Changing it now would take a constitutional amendment** — extremely hard to pull off." | 2: "constitutional amendment = amendement, modification officielle de la Constitution (procédure très exigeante)" |
| 9 | thinking | **TEXT-ONLY** | "So... is that fair? Should the person with the most votes always win? I genuinely don't know. But I do know one thing: whoever wins those 270 votes is about to have a very big day." | — |

Panel 3's SVG:

```html
<figure class="panel-frame panel-frame--svg">
  <svg viewBox="0 0 400 150" role="img" aria-label="Bar chart comparing electoral votes: California 54, Texas 40, Alaska 3">
    <text x="10" y="20" font-size="14" fill="#171717">Electoral votes by state</text>
    <rect x="10" y="35" width="216" height="24" fill="#021B55"/>
    <text x="236" y="52" font-size="14" fill="#171717">California — 54</text>
    <rect x="10" y="75" width="160" height="24" fill="#021B55"/>
    <text x="180" y="92" font-size="14" fill="#171717">Texas — 40</text>
    <rect x="10" y="115" width="12" height="24" fill="#021B55"/>
    <text x="32" y="132" font-size="14" fill="#171717">Alaska — 3</text>
  </svg>
</figure>
```

- [ ] **Step 1: Append this chapter's entries to `scripts/image-manifest.json`**

```json
{"filename": "ch4-capitol.jpg", "query": "us capitol building washington"},
{"filename": "ch4-dc-building.jpg", "query": "washington dc government building"},
{"filename": "ch4-meeting-room.jpg", "query": "formal meeting room wood paneling"},
{"filename": "ch4-results-graphic.jpg", "query": "election results map tv screen"},
{"filename": "ch4-supreme-court.jpg", "query": "supreme court building columns"},
{"filename": "ch4-parchment.jpg", "query": "old parchment document"}
```

- [ ] **Step 2: Fetch the images**

```bash
cd ~/bob-us-election
export PEXELS_API_KEY="<the Pexels API key on file in ~/.claude/CLAUDE.md>"
python3 scripts/fetch_images.py
```

- [ ] **Step 3: Write `chapters/chapter-4.html`**

Same skeleton pattern:
- `<title>Chapter 4 — The Electoral College | Bob's Campaign Trail</title>`, `<h1>Chapter 4 — The Electoral College</h1>`
- 9 panels per the content table, using the SVG block for panel 3 and the text-only pattern (from Task 6) for panels 4 and 9
- Nav: `<a href="chapter-3.html">← Previous chapter</a>` / `<a href="chapter-5.html">Next chapter →</a>`
- Footnotes 1, 2 as shown

- [ ] **Step 4: Validate**

```bash
cd ~/bob-us-election
python3 scripts/validate_chapter.py chapters/chapter-4.html
```

- [ ] **Step 5: Visually verify**

```bash
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless --disable-gpu --screenshot=/tmp/ch4-check.png --window-size=800,5800 "file://$(pwd)/chapters/chapter-4.html"
```

Confirm: the elector bar chart renders with 3 correctly-proportioned bars and labels; both text-only panels (4, 9) show without an image frame; footnote under panels 1 and 8.

- [ ] **Step 6: Commit**

```bash
cd ~/bob-us-election
git add chapters/chapter-4.html scripts/image-manifest.json assets/images/
git commit -m "feat: add Chapter 4 — The Electoral College"
git push
```

---

## Task 8: Chapter 5 — "The Winner Takes Office"

**Files:**
- Create: `chapters/chapter-5.html`
- Modify: `scripts/image-manifest.json` (append)

**Interfaces:** same as prior tasks. This is the last chapter — its "next" nav link points back to `../index.html` instead of a chapter-6.

**Content table:**

| # | Pose | Image | Dialogue | Footnote |
|---|------|------|----------|----------|
| 1 | present | `ch5-congress.jpg` ← `congress chamber capitol interior` | "Once the electors have voted, Congress meets in January to officially confirm the result. It's mostly ceremonial — Congress reads the count out loud and makes it official." | — |
| 2 | thinking | `ch5-gavel.jpg` ← `judge gavel wooden desk` | "Here's a weird footnote: sometimes an elector breaks ranks and votes for someone other than who won their state. They're called 'faithless electors'*. It's rare, and it has never once changed the outcome — but it's legal in most states." | 1: "faithless elector = grand électeur qui ne vote pas pour le candidat ayant remporté son État, contrairement à sa promesse" |
| 3 | celebrate | `ch5-inauguration.jpg` ← `inauguration crowd capitol steps` | "Then, on January 20th, it's Inauguration Day. The new president stands on the Capitol steps and takes the oath of office — promising, above everything else, to 'support the Constitution.'" | — |
| 4 | wave | `ch5-white-house.jpg` ← `white house washington exterior` | "One rule caps the whole story: no president can serve more than two four-year terms. That's the 22nd Amendment** — added in 1951, specifically so no one could do what Franklin D. Roosevelt did (four terms in a row)." | 2: "22e amendement = amendement de la Constitution (1951) limitant la présidence à deux mandats" |
| 5 | thumbsup | `ch5-flag-handshake.jpg` ← `american flag handshake` | "And whether the outgoing president likes the result or not, the power still changes hands peacefully. No army, no coup — just a ceremony, a speech, and a very long to-do list for the next four years." | — |
| 6 | celebrate | `ch5-capitol-sunset.jpg` ← `capitol building silhouette sunset` | "And that's it — from primaries to the Oval Office, that's how America picks a president. My press badge and I made it through in one piece. See you in four years... unless my editor sends me somewhere worse first." | — |

- [ ] **Step 1: Append this chapter's entries to `scripts/image-manifest.json`**

```json
{"filename": "ch5-congress.jpg", "query": "congress chamber capitol interior"},
{"filename": "ch5-gavel.jpg", "query": "judge gavel wooden desk"},
{"filename": "ch5-inauguration.jpg", "query": "inauguration crowd capitol steps"},
{"filename": "ch5-white-house.jpg", "query": "white house washington exterior"},
{"filename": "ch5-flag-handshake.jpg", "query": "american flag handshake"},
{"filename": "ch5-capitol-sunset.jpg", "query": "capitol building silhouette sunset"}
```

- [ ] **Step 2: Fetch the images**

```bash
cd ~/bob-us-election
export PEXELS_API_KEY="<the Pexels API key on file in ~/.claude/CLAUDE.md>"
python3 scripts/fetch_images.py
```

- [ ] **Step 3: Write `chapters/chapter-5.html`**

Same skeleton pattern:
- `<title>Chapter 5 — The Winner Takes Office | Bob's Campaign Trail</title>`, `<h1>Chapter 5 — The Winner Takes Office</h1>`
- 6 panels per the content table
- Nav: `<a href="chapter-4.html">← Previous chapter</a>` / `<a href="../index.html">Back to all chapters →</a>`
- Footnotes 1, 2 as shown

- [ ] **Step 4: Validate**

```bash
cd ~/bob-us-election
python3 scripts/validate_chapter.py chapters/chapter-5.html
```

- [ ] **Step 5: Visually verify**

```bash
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless --disable-gpu --screenshot=/tmp/ch5-check.png --window-size=800,4200 "file://$(pwd)/chapters/chapter-5.html"
```

Confirm: all 6 panels render, footnotes under panels 2 and 4, "next chapter" link reads "Back to all chapters →".

- [ ] **Step 6: Commit**

```bash
cd ~/bob-us-election
git add chapters/chapter-5.html scripts/image-manifest.json assets/images/
git commit -m "feat: add Chapter 5 — The Winner Takes Office"
git push
```

---

## Task 9: Cover page (chapter list) and responsive check

**Files:**
- Create: `index.html`
- Modify: `assets/css/style.css` (add cover-page-specific classes)

**Interfaces:**
- Consumes: `assets/css/style.css`, `assets/bob/bob-wave.png`, links to all 5 `chapters/chapter-N.html` files (Tasks 4–8)
- Produces: `index.html` — the site's entry point, linked to by every chapter's "back to all chapters" link

- [ ] **Step 1: Add cover-page CSS to `assets/css/style.css`**

Append to the end of the file:

```css
.cover-hero {
  max-width: 720px;
  margin: 0 auto;
  padding: 56px 24px 24px;
  text-align: center;
}

.cover-hero img { width: 96px; height: 96px; margin-bottom: 16px; }

.cover-hero h1 {
  color: var(--navy);
  font-size: clamp(28px, 5vw, 44px);
  margin: 0 0 12px;
}

.cover-hero p {
  font-size: 1.1rem;
  color: #333;
  max-width: 560px;
  margin: 0 auto;
}

.cover-list {
  max-width: 720px;
  margin: 0 auto;
  padding: 24px 24px 64px;
  display: grid;
  gap: 16px;
}

.cover-card {
  display: flex;
  align-items: center;
  gap: 16px;
  background: #fff;
  border: 3px solid var(--navy);
  border-radius: 16px;
  padding: 16px 20px;
  text-decoration: none;
  color: var(--ink);
  transition: transform 0.15s ease;
}

.cover-card:hover { transform: translateY(-2px); }

.cover-card-number {
  flex-shrink: 0;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: var(--orange);
  color: #fff;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}

.cover-card h2 { margin: 0 0 4px; font-size: 1.1rem; color: var(--navy); }
.cover-card p { margin: 0; font-size: 0.9rem; color: #555; }
```

- [ ] **Step 2: Write `index.html`**

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Bob's Campaign Trail — How the US Elects a President</title>
<link rel="stylesheet" href="assets/css/style.css">
</head>
<body class="chapter-page">
<div class="cover-hero">
  <img src="assets/bob/bob-wave.png" alt="Bob">
  <h1>Bob's Campaign Trail</h1>
  <p>Bob just got handed a press badge and no idea what he's doing. Follow him through all 5 chapters to find out exactly how the United States elects a president — from the first primary to Inauguration Day.</p>
</div>
<div class="cover-list">
  <a class="cover-card" href="chapters/chapter-1.html">
    <span class="cover-card-number">1</span>
    <span>
      <h2>The Race Begins</h2>
      <p>Parties, candidacy rules, primaries and caucuses, delegates, and the national convention.</p>
    </span>
  </a>
  <a class="cover-card" href="chapters/chapter-2.html">
    <span class="cover-card-number">2</span>
    <span>
      <h2>Money &amp; Media</h2>
      <p>Swing states, TV debates, PACs and Super PACs, and the fight over "the issues."</p>
    </span>
  </a>
  <a class="cover-card" href="chapters/chapter-3.html">
    <span class="cover-card-number">3</span>
    <span>
      <h2>Election Day</h2>
      <p>Voter registration, eligibility, ballots, and how people actually vote.</p>
    </span>
  </a>
  <a class="cover-card" href="chapters/chapter-4.html">
    <span class="cover-card-number">4</span>
    <span>
      <h2>The Electoral College</h2>
      <p>Electors, the 270 threshold, winner-take-all, and the elections of 2000 and 2016.</p>
    </span>
  </a>
  <a class="cover-card" href="chapters/chapter-5.html">
    <span class="cover-card-number">5</span>
    <span>
      <h2>The Winner Takes Office</h2>
      <p>Certifying the vote, Inauguration Day, the 22nd Amendment, and the peaceful transfer of power.</p>
    </span>
  </a>
</div>
</body>
</html>
```

- [ ] **Step 3: Verify every chapter link resolves and check mobile width**

```bash
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless --disable-gpu --screenshot=/tmp/index-check.png --window-size=800,900 "file://$(pwd)/index.html"
"$CHROME" --headless --disable-gpu --screenshot=/tmp/ch1-mobile-check.png --window-size=390,4000 "file://$(pwd)/chapters/chapter-1.html"
```

Read both screenshots. Confirm: the cover page lists all 5 chapters with correct numbers/titles, and at 390px width Chapter 1's panels, speech bubbles, and footnotes still read cleanly without horizontal overflow or clipped text.

- [ ] **Step 4: Commit**

```bash
cd ~/bob-us-election
git add index.html assets/css/style.css
git commit -m "feat: add cover page linking all 5 chapters"
git push
```

---

## Task 10: Deploy to GitHub Pages and verify live

**Files:** none (infrastructure-only task)

- [ ] **Step 1: Enable GitHub Pages for the repo, serving from the `main` branch root**

```bash
gh api repos/NicoNoilhan/bob-us-election/pages -X POST -f "source[branch]=main" -f "source[path]=/" 2>&1
```

Expected: JSON response describing the new Pages site (or, if Pages was already enabled by a previous attempt, a message that it already exists — either outcome is fine, proceed to Step 2).

- [ ] **Step 2: Wait for the first Pages build, then check status**

```bash
sleep 60
gh api repos/NicoNoilhan/bob-us-election/pages/builds/latest 2>&1
```

Expected: `"status": "built"`. If it shows `"building"`, wait another 30–60 seconds and re-check (Pages builds are not instant).

- [ ] **Step 3: Verify the live site**

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://niconoilhan.github.io/bob-us-election/
curl -s -o /dev/null -w "%{http_code}\n" https://niconoilhan.github.io/bob-us-election/chapters/chapter-1.html
curl -s -o /dev/null -w "%{http_code}\n" https://niconoilhan.github.io/bob-us-election/chapters/chapter-5.html
```

Expected: `200` for all three.

- [ ] **Step 4: Final end-to-end visual check on the live URL**

```bash
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless --disable-gpu --screenshot=/tmp/live-index-check.png --window-size=800,900 "https://niconoilhan.github.io/bob-us-election/"
```

Read the screenshot and confirm it matches the local version from Task 9 (images load from the GitHub Pages CDN, not broken).

- [ ] **Step 5: Update `README.md` with the live link and commit**

Add this line under the existing design-spec link in `README.md`:

```markdown
Live site: https://niconoilhan.github.io/bob-us-election/
```

```bash
cd ~/bob-us-election
git add README.md
git commit -m "docs: add live site link"
git push
```

# Bob US Election — design spec

## Context

Nicolas wants an educational webcomic starring Bob (the mascot from anglaisb2.com / TurboEnglishBob) that explains the US presidential election system in detail, in English, for a French **1ère AMC** class (Anglais Monde Contemporain — the bac spécialité track that studies the English-speaking world's institutions and current affairs). The goal is a resource with real pedagogical depth ("beaucoup d'info") but told with humor and a lively narrative ("du délire", "une histoire qui pétille") rather than a dry factsheet. It's hosted as a standalone static site on GitHub (account `NicoNoilhan`, repo `bob-us-election`), independent from the WordPress-hosted anglaisb2.com games.

## Concept

**"Bob's Campaign Trail"** — Bob is mistakenly issued a press badge as a rookie election correspondent and has to figure out, live, how an American becomes President — explaining each stage to the reader as he goes. Running gags: his nervousness, his running commentary to the camera (breaking the fourth wall), and his campaign-trail survival kit (coffee/donuts as "fuel"). This narrative frame carries the factual content without becoming a dry lecture.

## Chapters (content scope)

Five chapters, each its own page, navigable like Ponpon Mania's `/chapters` list:

1. **The Race Begins** — political parties, declaring candidacy, primaries vs. caucuses, early states (Iowa, New Hampshire), delegates, national conventions and the nominee.
2. **Money & Media** — campaign financing, PACs and Super PACs, televised debates, campaign advertising, why campaigns focus on swing states.
3. **Election Day** — voter registration, who is eligible to vote, ballots, early voting and mail-in voting, the popular vote counted state by state.
4. **The Electoral College** — how electoral votes are allocated per state, the 270-vote threshold, winner-take-all vs. Maine/Nebraska's proportional method, the 2000 and 2016 elections (popular-vote loser wins presidency).
5. **The Winner Takes Office** — faithless electors, Congress certifying the vote, Inauguration Day, the 22nd Amendment (two-term limit), the peaceful transfer of power.

## Visual & interaction system

- **Reading pattern**: vertical scroll per chapter (webtoon-style), not the exotic canvas page-turn engine from Ponpon Mania — simpler, more robust, trivially hostable as a static site.
- **Panels**: each scroll section pairs a real photo (US Capitol, polling booth, campaign rally, White House, flag — sourced via the Pexels API) styled with a comic-panel treatment (border frame, subtle halftone-dot overlay, slight rotation for a "pasted-in" feel) with a Bob speech-bubble/caption using his existing pose set (`bob.png`, `bob-wave.png`, `bob-thinking.png`, `bob-celebrate.png`, `bob-present.png`, `bob-thumbsup.png`).
- **Dialogue language**: 100% English, no inline translation — immersive, matching the expected level for 1ère AMC.
- **Footnotes**: difficult vocabulary, institutional terms, or idioms are marked with `*`/`**`/`***` inline, with the French gloss given in a small-print footnote block at the bottom of the panel/section (book-style footnote, not a hover/click hint) — keeps immersion but gives a safety net.
- **Navigation**: sticky progress bar per chapter, previous/next chapter links, a chapter-list landing page (cover page) as the entry point.
- **Responsive**: must read well on phone/tablet width (classroom use).
- **Animation**: scroll-reveal (fade/slide-in via IntersectionObserver) for panels as they enter the viewport — gives the "interactive BD" feel without canvas/WebGL complexity.

## Tech stack & hosting

- Plain static site: HTML/CSS/vanilla JS, no build step, no framework, no backend.
- Hosted on GitHub Pages, repo `NicoNoilhan/bob-us-election` (public). `gh` CLI is already authenticated as NicoNoilhan on this machine with `repo` + `workflow` scope, sufficient to create the repo, push, and enable Pages.

## Repo structure

```
/index.html                          — cover / chapter list page
/chapters/chapter-1.html … chapter-5.html
/assets/bob/*.png                    — Bob pose set, copied in from existing brand assets
/assets/images/*.jpg                 — curated Pexels photos, downloaded and credited
/assets/css/style.css                — shared styles (panels, footnotes, progress bar, nav)
/assets/js/reader.js                 — scroll-reveal + progress bar + chapter nav
/docs/superpowers/specs/2026-08-08-bob-us-election-design.md  — this file
/README.md
```

## Content production plan

For each chapter: write the factual script first (accurate, exam-relevant AMC content), then break it into panel-sized beats, then source/curate one Pexels photo per beat, then write Bob's in-character narration/reactions per panel, then identify which terms need a footnote and write the French gloss.

## Verification

- Open each chapter locally in a browser and screenshot-check: panel layout, image loading (no broken Pexels links), speech-bubble legibility, footnote markers resolve to the correct note.
- Check scroll-reveal animations trigger correctly and progress bar tracks scroll position.
- Check chapter-to-chapter navigation and the cover page's links to all 5 chapters.
- Check a mobile-width viewport (this will be read on phones/tablets in class).
- Once pushed, verify the live GitHub Pages URL loads correctly (Pages can take a minute or two to build after first enable).

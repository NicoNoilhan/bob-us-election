# Bob US Election — design spec

## Context

Nicolas wants an educational webcomic starring Bob (the mascot from anglaisb2.com / TurboEnglishBob) that explains the US presidential election system in detail, in English, for a French **1ère AMC** class (Anglais Monde Contemporain — the bac spécialité track that studies the English-speaking world's institutions and current affairs). The goal is a resource with real pedagogical depth ("beaucoup d'info") but told with humor and a lively narrative ("du délire", "une histoire qui pétille") rather than a dry factsheet. It's hosted as a standalone static site on GitHub (account `NicoNoilhan`, repo `bob-us-election`), independent from the WordPress-hosted anglaisb2.com games.

## Concept

**"Bob's Campaign Trail"** — Bob is mistakenly issued a press badge as a rookie election correspondent and has to figure out, live, how an American becomes President — explaining each stage to the reader as he goes. Running gags: his nervousness, his running commentary to the camera (breaking the fourth wall), and his campaign-trail survival kit (coffee/donuts as "fuel"). This narrative frame carries the factual content without becoming a dry lecture.

## Content grounding

Nicolas is the teacher of the 1ère AMC class this is built for, and his Google Drive holds his actual teaching materials on the US election unit (booklet, PPT, iCivics "Students Power Elections" pack, a Linguahouse worksheet on the Electoral College, and — most importantly — his "Final test US Elections 2024" assessment). A research pass over these files produced a chapter-by-chapter brief of exact facts, vocabulary, and tested content; the full brief is not duplicated here but should be re-derived (re-search his Drive for the same file set — see file names in the chapter notes below) before writing each chapter's script, so the comic reuses his students' existing vocabulary and stays aligned with what's actually assessed.

Decision on scope: keep 5 chapters, and make each an **enriched** version — i.e., include everything from Nicolas's own materials (so it stays 100% aligned with his class and final test) PLUS additional real-world depth his materials don't cover (PACs/Super PACs mechanics, faithless electors, the 2000 election as a second popular-vote/electoral-vote-split example, the 22nd Amendment named explicitly, Iowa/New Hampshire as first-in-the-nation contests). The comic is allowed to teach more than the minimum his materials cover.

## Chapters (content scope)

Five chapters, each its own page, navigable like Ponpon Mania's `/chapters` list:

1. **The Race Begins** — political parties (Democrats/donkey, Republicans/elephant), candidacy requirements (natural-born citizen, 35+, 14-year US residency — Article 2 §1), primaries vs. caucuses in each of the 50 states, *enriched:* Iowa/New Hampshire as first-in-the-nation contests, delegates, national conventions, the nominee + running mate ("the ticket"), the party platform. Reuse his exact vocabulary: caucus, delegate, primary, nominee/nomination (false-friend teaching point already used with his students), running mate, ticket, platform, incumbent, term of office.
2. **Money & Media** — swing/battleground/purple states (red vs. blue baseline), campaign staffing and spending, debate history (Lincoln-era origins, televised since 1976), *enriched:* PAC/Super PAC mechanics and campaign finance basics (only a passing mention in his materials — needs outside sourcing). Also weave in his media-literacy vocabulary (bias, clickbait, fake news, misinformation, propaganda) since it's part of his unit even if framed there as audience-side rather than campaign-side.
3. **Election Day** — voter registration (varies by state, proof of residency + proof of identity, same-day vs. 30-day-prior rules), eligibility (18+, exceptions, the 5 US territories that can't vote for president), ballots (candidates + ballot measures: initiative vs. referendum), voting methods (in-person, absentee/mail, all-mail states), Election Day date (first Tuesday after the first Monday of November). Reuse his vocabulary: proof of residency/identity, absentee ballot, polling station, ballot measure, initiative, referendum.
4. **The Electoral College** — electors (1 per Senator+Representative, 538 total, 270 to win), winner-take-all vs. Maine/Nebraska's proportional exception, the 2016 split (Clinton +3M popular votes, Trump wins 304-227) — his materials' primary worked example — *enriched:* the 2000 election (Bush v. Gore) as a second historical example. This chapter has the richest existing source material (a near-turnkey Linguahouse worksheet); lean on it directly, including its discussion-question register ("is this system fair?", "how could it be reformed?") for tone calibration.
5. **The Winner Takes Office** — Congress confirms the result in January, Inauguration Day on January 20th, the two-term limit (tested fact in his final exam), *enriched:* naming the 22nd Amendment explicitly, faithless electors (absent from his materials entirely), and the peaceful transfer of power as an explicit civic theme (implicit but unelaborated in his sources).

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
/scripts/fetch_images.py            — downloads curated Pexels photos from a manifest (API key via env var only, never committed)
/scripts/image-manifest.json        — {filename, query} list consumed by fetch_images.py
/scripts/validate_chapter.py        — structural validator (panel count, footnote/marker consistency, image files present)
/docs/superpowers/specs/2026-08-08-bob-us-election-design.md  — this file
/docs/superpowers/plans/2026-08-08-bob-us-election-implementation.md  — implementation plan
/README.md
```

## Content production plan

For each chapter: re-derive the relevant slice of Nicolas's Drive research brief (or re-search his Drive directly), write the factual script first (his class content + the agreed "enriched" additions), then break it into panel-sized beats, then source/curate one Pexels photo per beat, then write Bob's in-character narration/reactions per panel using his students' existing vocabulary where applicable, then identify which terms need a footnote (his class vocabulary + any enriched terms his students haven't seen) and write the French gloss.

Out of scope for this comic (present in his Drive materials but not part of the 5 chapters — noted so they aren't mistakenly folded in): the State of the Union address, Congress/legislative-branch basics, civic engagement beyond voting (protesting, campaign volunteering), general media-literacy-as-citizen-skill content, and policy "hot topics" (abortion, immigration, etc.) as standalone issues.

## Verification

- Open each chapter locally in a browser and screenshot-check: panel layout, image loading (no broken Pexels links), speech-bubble legibility, footnote markers resolve to the correct note.
- Check scroll-reveal animations trigger correctly and progress bar tracks scroll position.
- Check chapter-to-chapter navigation and the cover page's links to all 5 chapters.
- Check a mobile-width viewport (this will be read on phones/tablets in class).
- Once pushed, verify the live GitHub Pages URL loads correctly (Pages can take a minute or two to build after first enable).

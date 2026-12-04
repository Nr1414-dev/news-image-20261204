# news-image-20261204 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Nr1414-dev/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Nr1414-dev/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

One image summing up the world's news of **Friday 4 December 2026**, for make.fun's
[news-image-20261204](https://make.fun/bounty/news-image-20261204) bounty ($100, 50 places).
An AI judge that can see images compares entries two at a time; the 50 best win rates share the prize.

## Entry title (submission)

Friday, 4 December 2026: 40 stories, 7 drawn scenes, UTC timeline and a date check

## The image

A 1024×1024 "Modern Editorial News Atlas" (v7 spec, approved by the owner):
a blue ribbon masthead with the date as large as possible (the judge is
not told which day is judged), 3 hero stories as drawn flat-vector scenes
with full decks (headline + one-line summary + source), 4 vignette stories
the same way, a grid of 33 more headlines with inline sources, a UTC
timeline of 6 events, and a footer date-check with the region quota count.

**This build (TEMPLATE):** the layout is final, but the 40 stories are
CLEARLY DUMMY placeholders ("DUMMY HEADLINE", source "DUMMY WIRE") — the
real verified 4 Dec 2026 stories are filled in at the final lock
(5 Dec 08:00 WIB) by editing the story lists only; the layout code does
not change. No story from 1–3 Dec is used anywhere. The date
"FRIDAY, 4 DECEMBER 2026" is real and fixed.

## How it is built

- `render_template.py` (kept in the build folder, not shipped) draws the
  layout, all 7 scenes and all text locally with PIL (DejaVu Sans) from
  the story lists. No network, no randomness, no clock. The layout is
  parametric in the story lists and asserts its own invariants: Y-map
  64+256+176+288+160+80 = 1024, exactly 40 stories, quotas
  AM 9 / EU 9 / APAC 9 / MEA 6 / GTS 7, font floor 9px, zero banned words.
- `entry.png` is the rendered image (1024×1024, 40,029 bytes, well under
  the 1 MiB cap).
- `main.py` is stdlib-only and only copies `entry.png` to `/output/entry.png`
  — Pillow is not available at grading, and the rules explicitly allow a
  program that copies an image the repository holds. Running it twice
  writes byte-identical output.

## Verification (builder, by eye)

- Read the rendered PNG directly: date huge and readable, all 40 stories
  spelled correctly, no garbled text, 7 drawn scenes each a different flat
  composition in its region colour, timeline labels clear, footer
  date-check explicit.
- Two defects found and fixed in review: (1) grid headlines were truncated
  with "…" — fixed by shortening the dummy headline format (the spec rule:
  edit the headline shorter, never shrink the font); (2) the rocket scene
  painted past its 88px vignette box — fixed by rendering each scene on
  its own layer of exactly the box size, so nothing can overflow.
- Shrunk to 300 px: the date "FRIDAY, 4 DECEMBER 2026" and the 3 hero
  headlines are still readable; the grid bodies are small at that width
  (expected at this density, same as the placed covers).
- `main.py` run twice with different `MAKEFUN_OUTPUT_DIR` values → identical sha256.

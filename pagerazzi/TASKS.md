# Capture loop — purpose and tasks

## Purpose

An experiment: a small program that opens a web page in Chrome,
takes a screenshot of each page as it steps through the content,
and then turns the screenshots into a PDF and Markdown.

The program is designed to be generic — not built for one
website — but that is only claimed where it is tested: the
Kindle test link and a bundled local test page (Task 2). Other
sites may need a different page-turn step.

Implemented in Python with Playwright, with unit tests for the
parts that don't need a browser (file naming, page ordering,
"has the page changed?" detection, output checks).

Placement is settled (Task 1): `pagerazzi/`, one
self-contained folder per project in this repo. Decisions live
in this folder's `MEMORY.md`; measured facts in `CONTEXT.md`.

## Phase 1 — Capture screenshots

1. Take the URL to capture as a command-line argument (one URL
   per run).
2. Launch Chrome, visible on screen (headed), with a dedicated
   profile folder owned by this tool (`chrome-profile/`). On
   the first run the user signs in by hand; later runs reuse
   that sign-in. Do not use the default Chrome profile: current
   Chrome refuses automation on it, and it is locked while
   Chrome is running.
3. Open the URL once and wait for the page to load.
4. Repeat until a stop rule fires:
   - screenshot the visible viewport only (not the full page)
     and save it as the next `page-NNN.png`;
   - advance to the next page (page-turn step);
   - wait until the viewport differs from the last saved
     screenshot, up to a timeout (default 10 seconds).
5. Stop rules:
   - Clean stop (end reached): the viewport is still
     near-identical to the last screenshot after advancing,
     waiting, and one retry. "Near-identical" allows a
     tolerance (default: under 0.1% of pixels differ) so a
     clock, cursor or spinner doesn't count as a new page, and
     the retry covers a slow turn or a lost key press.
   - Safety cap: after 200 pages, stop anyway and report it as
     a cap stop, not a clean stop — more content may remain.
   - An optional per-site end check (for example an
     end-of-chapter marker) may sit next to the page-turn step
     for a specific site. There is none by default, and the
     generic loop must not depend on one.
6. Save screenshots in order to
   `output/screenshots/page-001.png`, `page-002.png`, and so
   on. If the output folder already contains page files, stop
   with an error instead of overwriting them. Every run ends
   by reporting how it stopped (clean, cap or error) and how
   many pages it saved.

All run outputs live under `output/`; only the placeholder
`output/.gitkeep` is tracked and everything else there is
gitignored, kept locally. Screenshots, outputs and
`chrome-profile/` are never committed (`.gitignore`): they may
hold copyrighted pages, account names and login cookies.

Everything is driven by the `Makefile` (`make help`):
`make setup|test|init-profile|capture|convert|run|verify|
canary|canary-local|validate|clean|clean-run|distclean`.
Cleanup goes through make, never hand-written deletes:
`clean` removes only `output/test-*` so `make local` can
rerun, `clean-run RUN_NAME=...` removes only that run's
screenshots/PDF/Markdown so it can rerun, and `distclean`
returns to scratch (`.venv`, `chrome-profile/`,
`__pycache__`, all of `output/` except `.gitkeep`), after
which `make setup` rebuilds. The Python scripts underneath
(`capture.py`, `convert.py`, `canary.py`, `verify.py`) remain
usable directly.

## Phase 2 — Convert screenshots to PDF and Markdown

Take the screenshots in `output/screenshots/`, in page order,
and produce (refusing to overwrite existing outputs unless
`--force`):

- `output/capture.pdf`: one PDF page per screenshot, in order;
- `output/capture.md`: OCR text (Tesseract, English `eng`),
  one `## Page N` section per screenshot, in order.

## Validation — the canary (every time)

Every validation must run a real canary, not only unit tests:
a few pages of the Kindle book through capture, PDF and
Markdown, checked end to end.

```bash
make validate   # = make test + make canary-local + make canary
```

`make canary` (`canary.py`) captures `--pages` (default 5)
pages of the Kindle test link with the signed-in dedicated
profile, converts them, and verifies screenshots = PDF pages
= `## Page N` sections, all non-empty, with wrong-screen
guards (sign-in / sync dialog in the OCR text). It writes to
a fresh `output/canary-<timestamp>/` folder
(`screenshots/`, `capture.pdf`, `capture.md`), so it never
overwrites another run. Because the book may open at its end,
the canary first steps back `pages-1` pages (Left Arrow), so
the forward capture ends where it started. A canary counts
as passing only on `CANARY PASS` with at least 2 pages.

---

## Tasks

### Task 1 — Decide the architecture and placement

Stack: Python + Playwright. Decide and record:

- placement: `pagerazzi/` in this repo (with README and a row
  in the root index), or its own repo;
- module layout (capture loop, per-site page-turn/end check,
  change detection, conversion kept separate);
- the dedicated-profile approach works: sign in once by hand,
  relaunch, confirm the sign-in is reused;
- change-detection settings: tolerance, wait timeout, retry.

Record decisions in this folder's `MEMORY.md` and any new facts
(for example Chrome profile behaviour) in this folder's
`CONTEXT.md`.

Done when: the decisions above are in `MEMORY.md`/`CONTEXT.md`,
the project skeleton with unit tests runs, `.gitignore` covers
`output/*` (except `output/.gitkeep`) and `chrome-profile/`,
and the sign-in-reuse check passes.

Status: done. Placement `pagerazzi/`; decisions in local
`MEMORY.md`, facts in local `CONTEXT.md`; skeleton runs (36 unit
tests passing); `.gitignore` covers all outputs/profile.
Sign-in reuse verified on fresh probe launches that opened the
book signed in — with the anomaly documented in `CONTEXT.md`
that the first relaunch after `--init-profile` once showed
the sign-in page, so reuse must be probed before capturing.

### Task 2 — Build the capture loop (Phase 1)

Build the program described in Phase 1. Test targets:

1. Kindle Cloud Reader (a convenient paginated test only —
   the program itself is not Kindle-specific):
   https://read.amazon.com/?asin=B0GYPG2W11&ref_=kwl_kr_iv_rec_1
   Whoever runs it needs their own Amazon sign-in, done by hand
   in `chrome-profile/` on the first run.
2. A local test page bundled with the project that shows a
   known number of pages and advances with the same page-turn
   step. This is what proves the loop works beyond Kindle;
   "generic" means both targets pass, nothing more (yet).

Done when: both targets capture every page in order and stop
cleanly with the unchanged-page rule; a run cut short by the
200-page cap and a re-run over a non-empty output folder are
each reported distinctly, with nothing overwritten.

Status: done. Local test page: 5 pages, clean stop; cap stop
and re-run refusal (exit 2, nothing overwritten) verified
distinctly. Kindle live run: 144 screenshots in order from
the synced position (print page 265 of 358) to the end
(358 of 358), clean stop. Known artifact of that run: its
first three screenshots are sync-dialog fade duplicates of
the start page (fourth is clean; dismissal now also waits
until the dialog is hidden).

### Task 3 — Build the converter (Phase 2)

Build the conversion in Phase 2: screenshots in,
`output/capture.pdf` and `output/capture.md` out. OCR engine:
Tesseract, language English (`eng`).

Done when, on the screenshots from Task 2:

- the PDF has exactly as many pages as there are
  screenshots, in the same order;
- the Markdown has exactly one `## Page N` section per
  screenshot, in order, and every non-blank page produces
  non-empty text;
- a recorded spot-check of the first, middle and last pages
  finds the text readable and on the right pages.

Status: done. Local run: 5 screenshots, 5 PDF pages, 5
Markdown sections in order, all non-empty. Kindle run: 144
screenshots, 144 PDF pages, 144 Markdown sections in order,
all non-empty; recorded spot-check of first/middle/last
sections found readable text on the right pages (endpoints
carry print pages 265 and 358). That run now lives at
`output/screenshots/` + `output/capture.pdf` +
`output/capture.md`; `make verify` on it passes 144 = 144 =
144.

### Task 4 — Canary, `output/` and Makefile

Add: (a) all run outputs under a tracked-placeholder
`output/` that never overwrites other contents; (b) a
`canary.py` real-canary test (see Validation above) run on
every validation; (c) a `Makefile` driving everything
(`make help`), with a `verify.py` CLI for the count check.

Done when: `make test`, `make canary-local` and
`make canary` pass, and this file, `CONTEXT.md`,
`README.md` and `RUNBOOK.md` describe `output/`, the canary
and the Makefile with observed results.

Status: done (observed). Outputs under `output/` with
`.gitkeep`/gitignore and no-overwrite (refusals exit 2);
`make test` 36 passed; `make canary-local` CANARY PASS
(5 = 5 = 5); live `make canary` CANARY PASS in
`output/canary-20261223-114056/`: rewound 4 pages, clean
stop with 3 pages (book opens at its end, so the 5-page cap
was not reached), 3 screenshots = 3 PDF pages = 3 Markdown
sections, each section 120+ OCR words, no sign-in/dialog.

### Task 5 — Cleanup through make

Interrupted runs kept needing hand-written deletes before a
rerun or a start-from-scratch. Add `make clean-run
RUN_NAME=...` (one run's outputs only) and `make distclean`
(scratch: `.venv`, `chrome-profile/`, `__pycache__`, all of
`output/` except `.gitkeep`) next to the existing `make
clean`, each a no-op when its paths are absent, and make
`README.md`/`RUNBOOK.md` teach only these targets.

Done when: unit tests (tmp-dir copies of the Makefile) prove
each target removes exactly its paths and nothing else, and
the docs name no hand-written cleanup.

Status: done (observed). `tests/test_makefile_clean.py`:
clean, clean-run and distclean each verified for exact
removal and absent-path no-op; `make help` lists all three;
README/RUNBOOK section E describe them.

---

## Defaults

Confirmed earlier, with review fixes applied (wait and stop
rules, dedicated profile, named outputs):

- URL is passed as a command-line argument, one URL per run.
- Driven by `make` (`make help`); variables `URL`, `RUN_NAME`,
  `PAGES`, `MAX_PAGES`, `LANG`.
- Outputs under `output/` (default screenshots
  `output/screenshots/page-001.png`, …); fresh names per run,
  never overwritten.
- Chrome headed (visible), viewport 1280×900, dedicated
  profile folder `chrome-profile/` (sign in once by hand;
  never the default Chrome profile).
- "Next page" presses the Right Arrow key (this turns the page
  on the Kindle test target); page-turn and any optional end
  check live together in one per-site place.
- After advancing, wait up to 10 seconds for the viewport to
  change; "unchanged" means under 0.1% of pixels differ, after
  one retry.
- Safety cap: 200 pages, reported as a cap stop.
- Re-run over existing page files: refuse; don't overwrite.
- Phase 2 outputs `output/capture.pdf` (stitched images) and
  `output/capture.md` (Tesseract OCR, English, `## Page N`
  sections); every validation runs `make validate`
  (tests + local canary + live Kindle canary).

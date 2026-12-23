# Pagerazzi capture loop

An experiment in two phases:

1. **Capture** — open a web page in Chrome, screenshot the
   visible viewport, turn to the next page, and repeat until
   the page stops changing (or a safety cap is hit).
2. **Convert** — stitch the screenshots into one PDF and read
   their text into Markdown with OCR.

The program is generic, but "generic" is only claimed where it
is tested: the bundled `testpage.html` (5 known pages) and a
Kindle Cloud Reader link used as a convenient real-world test.
Site-specific behaviour — how a page turns — lives in one place
(`captureloop/pageturn.py`); the default presses Right Arrow.

The governing spec is `TASKS.md`; decisions are in
`MEMORY.md`, measured facts in `CONTEXT.md`.

## Setup

Needs Python 3, Google Chrome, and Tesseract for OCR
(`brew install tesseract` on macOS; English data included).
Everything is driven by the `Makefile` — `make help` lists
every target:

```bash
make setup   # uv venv + deps + unit tests
make help    # all targets and variables
```

Playwright drives the installed Chrome, so there is no browser
download. Versions observed working are pinned in
`requirements.txt` and listed in `CONTEXT.md`. The scripts
underneath (`capture.py`, `convert.py`, `canary.py`,
`verify.py`) still work directly; the Makefile is the managed
way in. Step-by-step manual and Muse instructions are in
`RUNBOOK.md`.

## Run it

Local test page (no account needed):

```bash
make local
# Clean stop (end reached): 5 page(s) saved to output/test-screenshots/
# Converted 5 page(s): output/test.pdf + output/test.md
# VERIFY PASS: 5 screenshot(s) = 5 PDF page(s) = 5 Markdown section(s)
```

To rerun it, run `make clean` first: it removes only the
`output/test-*` files above (never a named run under
`output/`), which the no-overwrite rule below would refuse.

All run outputs live under `output/` by default:
`output/screenshots/page-001.png`, …, `output/capture.pdf`
and `output/capture.md`. Only the placeholder
`output/.gitkeep` is tracked; everything else in `output/`
is gitignored and kept locally. Neither step overwrites:
capture refuses a screenshots folder that already holds page
files, and convert refuses existing PDF/Markdown unless
`--force` is given. Cleanup is three make targets, each a
no-op when its paths are already absent: `make clean` (only
`output/test-*`), `make clean-run RUN_NAME=book1` (only that
run's screenshots, PDF and Markdown — the way to redo an
interrupted run), and `make distclean` (back to scratch:
`.venv`, `chrome-profile/`, caches and everything in
`output/` except `.gitkeep`; follow it with `make setup` and
a fresh sign-in). Confirm the capture and its Chrome window
have fully exited before cleaning — see `MEMORY.md`.

A page behind a login needs a one-time manual sign-in in the
tool's own Chrome profile (`chrome-profile/`). Current Chrome
refuses automation on the default profile — see `CONTEXT.md`
for the source — so the tool never touches your everyday
profile:

```bash
make init-profile
# sign in in the Chrome window, open the book where capture
# should start, then press Enter in the terminal
make run RUN_NAME=book1
make verify SHOTS=output/book1-screenshots \
  PDF=output/book1.pdf MD=output/book1.md
```

Validate any time with the canary — a few live pages through
the whole pipe (capture, PDF, Markdown, count checks) into a
fresh `output/canary-<timestamp>/` folder:

```bash
make validate   # tests + local canary + live Kindle canary
make canary     # just the live canary (5 pages by default)
```

The Kindle link is only a test target; use your own sign-in
and your own books, and respect the site's terms and copyright
— captured pages stay on your machine and are gitignored.

Observed output from the live test (capture started at the
book's synced position and ran to its end; that run now lives
at `output/screenshots/` + `output/capture.pdf` +
`output/capture.md`, verified 144 = 144 = 144):

```
Clean stop (end reached): 144 page(s) saved to screenshots/
Converted 144 page(s): capture.pdf + capture.md
```

Before a long capture, verify the dedicated profile still
opens signed in on a fresh launch: on one observed sequence
the first relaunch after `--init-profile` showed the sign-in
page again (see `CONTEXT.md`). Don't touch the Chrome window
while a capture runs — it needs the keyboard focus.

Every run reports how it stopped, for example (observed):

```
Cap stop (2-page safety cap; more content may remain): 2 page(s) saved to .../shots/
Error: screenshots already contains 5 page file(s); refusing to overwrite them...
```

Useful flags: `--out` (default `output/screenshots`),
`--max-pages` (default 200), `--wait-timeout` (default 10s),
`--tolerance` (default 0.001), `--headless`. Convert flags:
`--in`, `--pdf`, `--md` (defaults under `output/`), `--lang`,
`--force` (overwrite existing PDF/Markdown).

## How it works

- `captureloop/loop.py` — the loop, with no browser code: save
  page 1, advance, then poll until the viewport differs from
  the last saved screenshot (10s timeout). Still near-identical
  after one retry means the end; near-identical allows under
  0.1% of pixels to differ, so clocks and spinners don't count
  as new pages (`captureloop/imagediff.py`).
- `captureloop/browser.py` — Playwright glue: persistent
  context on `chrome-profile/`, 1280×900 viewport, screenshots
  of the visible viewport only.
- `captureloop/pageturn.py` — the only per-site step (Right
  Arrow by default), Kindle sync-dialog dismissal (click "No",
  then wait until hidden), plus an optional per-site end check,
  unused by default.
- `captureloop/convert.py` — Pillow writes the PDF; Tesseract
  writes the Markdown, one `## Page N` section per screenshot,
  in numeric page order (`captureloop/naming.py`). Existing
  outputs are refused unless forced.
- `Makefile` — the front door for every operation
  (`make help`). `canary.py` + `captureloop/canary.py` run the
  few-page live check (rewind, capture, convert, guards);
  `verify.py` + `captureloop/verify.py` check screenshots =
  PDF pages = Markdown sections for any run.
- Everything under `output/` except `.gitkeep`, plus
  `chrome-profile/`, is in `.gitignore`: they may hold
  copyrighted pages, account names and login cookies. Never
  commit them.

## Tests

```bash
make test        # unit tests, no browser
make validate    # + local canary + live Kindle canary
```

Observed: 45 passed; `make canary-local` CANARY PASS
(5 = 5 = 5); live `make canary` CANARY PASS (rewound 4,
clean stop at 3 pages from the book's end, 3 = 3 = 3). The suite covers naming/ordering, image
tolerance, the loop's clean/cap/re-run/slow-turn behaviour
against a fake site, page-turn/sync-dialog handling, CLI
output defaults, canary naming/guards/rewind, converter and
verify counts/order/no-overwrite, the Makefile cleanup
targets' exact-removal scope, plus a real Tesseract read.

## Try next

- A second real site, by changing only `pageturn.py`.
- Smarter Markdown: join hyphenated line breaks from OCR.
- A per-site end check (for example end-of-chapter) next to
  the page-turn step, where a site exposes one.

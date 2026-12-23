# Facts — capture loop

- **Stack (observed on the build machine):** Python 3.15.2,
  Playwright 1.66.1 driving the installed Google Chrome via
  `channel="chrome"` (no browser download), Pillow 13.0.0,
  NumPy 2.5.5, Tesseract 5.5.6 with English (`eng`) data from
  Homebrew. Pinned in `requirements.txt`; environment in
  `.venv` (created with `uv venv`).
- **Chrome profiles:** from Chrome 136, remote debugging (which
  Playwright relies on) is ignored on Chrome's default user
  data directory; a non-default directory must be given
  ([source](https://www.mosaicbrowser.com/blog/chrome-136-remote-debugging)).
  Hence the dedicated `chrome-profile/` folder and the one-time
  manual sign-in.
- **Kindle test target:** the Task 2 link opens Kindle Cloud
  Reader and needs the runner's own Amazon sign-in. It is only
  a convenient paginated test; the program is not
  Kindle-specific. Right Arrow turns its pages (observed
  behaviour to confirm on each run).
- **Viewport screenshots** are 1280×900 by default, visible
  viewport only, saved as `output/screenshots/page-001.png`, …
  The PDF/Markdown defaults are `output/capture.pdf` and
  `output/capture.md`; `output/` contents are gitignored
  apart from the tracked placeholder `output/.gitkeep`.
- **Driving it:** everything runs through the `Makefile`
  (`make help` lists setup/test/capture/convert/run/verify/
  canary/validate). The scripts underneath are `capture.py`,
  `convert.py`, `canary.py` and `verify.py`.
- **Canary (observed locally):** `make canary-local` runs the
  full capture -> PDF/Markdown -> verify pipe on
  `testpage.html` into a fresh `output/canary-<timestamp>/`
  and passes 5 screenshots = 5 PDF pages = 5 sections. The
  canary steps back `pages-1` pages first (Left Arrow) so a
  target opened at its end still yields a few pages and ends
  where it started.
- **Live canary (observed):** `make canary` against the
  Kindle link (book synced at its end): rewound 4 pages,
  captured forward to a clean stop with 3 pages (5-page cap
  not reached), CANARY PASS 3 = 3 = 3 in
  `output/canary-20261223-114056/`; every Markdown section
  had 120+ OCR words and carried the final print-page marker.
- **Kindle sync dialog (observed):** opening a book can show a
  "Most Recent Page Read" modal offering to jump to another
  device's page; it must be dismissed before page turns work.
- **Sign-in sequence (observed):** profile launches went
  signed-in (manual) → sign-in page → signed-in (manual, in
  capture window) → signed-in on fresh launch. The second
  step is unexplained; treat reuse as something to probe, not
  assume.
- **Live Kindle run (observed):** from the book's synced
  position (print page 265 of 358) to its end: 144 screenshots
  in order, clean stop, about 24 minutes (~10s per page).
  Conversion produced 144 PDF pages and 144 Markdown sections,
  all non-empty; spot-checked first/middle/last OCR sections
  were readable and on the right pages.

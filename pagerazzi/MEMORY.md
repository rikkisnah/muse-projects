# Decisions and lessons — capture loop

Decisions for this experiment. (Repo-root MEMORY.md is not
writable from the session that built this; if the project moves
to a numbered folder, fold these in there.)

- **Placement: `pagerazzi/` is a named exception.** Repo
  convention is numbered AIPI project folders, but this
  experiment doesn't involve the device. Decided by the project
  owner; revisit if it graduates from an experiment.
- **Dedicated Chrome profile, never the default.** Current
  Chrome refuses automation on the default profile (see
  CONTEXT.md), and the profile is locked while Chrome runs.
  The tool owns `chrome-profile/`; the user signs in once by
  hand (`--init-profile`).
- **Wait for change, don't sleep a fixed time.** After turning
  a page, poll until the viewport differs from the last saved
  screenshot (10s timeout). A fixed settle both wastes time and
  loses slow page turns.
- **"Unchanged" needs tolerance plus a retry.** Exact pixel
  equality never holds (clocks, cursors, spinners), and a single
  unchanged read can be a lost key press. Default: under 0.1%
  of pixels differ, confirmed after one retry.
- **"Generic" is claimed only where tested:** the Kindle test
  link and the bundled `testpage.html`. Site-specific behaviour
  (page turn, optional end check) is confined to
  `captureloop/pageturn.py`.
- **Outputs are never committed.** All run outputs live under
  `output/` (`screenshots/`, `capture.pdf`, `capture.md`);
  only the placeholder `output/.gitkeep` is tracked and the
  rest is gitignored, kept locally. `chrome-profile/` likewise:
  they may hold copyrighted pages, account names and cookies.
- **Re-runs refuse to overwrite** an output folder that already
  holds page files, and a safety-cap stop is reported
  distinctly from a clean stop.
- **Makefile is the front door** (owner's call: easier to
  manage and run). `make help` lists every operation; direct
  script calls stay documented as the layer underneath.
- **Every validation is a real canary:** `make validate` =
  unit tests + local canary + a few live Kindle pages through
  PDF/Markdown with counts verified (`canary.py`), each run
  in its own fresh `output/canary-<timestamp>/` folder. The
  canary rewinds first so an at-the-end book still gives a
  few pages and ends where it started.
- **Verify sign-in reuse with a fresh launch before capturing**
  (observed): after the `--init-profile` sign-in, the next
  launch still showed Amazon's sign-in page; after signing in
  in that window, later launches opened the book signed in.
  Cause not isolated — so probe first, don't assume.
- **Kindle's sync dialog blocks page turns** (observed): the
  reader can open with a "most recent page read" modal.
  `pageturn.dismiss_sync_dialog()` answers "No" (stay at the
  current page) right after navigation and waits until the
  dialog is hidden. Without that wait, the live run's first
  three screenshots were dialog-fade duplicates of the start
  page (the fourth was clean, so no content was lost).
- **Confirm the whole run has exited before cleaning up**
  (observed): a terminated capture left Chrome alive holding
  `chrome-profile/` ("Opening in existing browser session"),
  and the still-running loop kept saving pages after output
  files were deleted once. Check for processes carrying the
  `--user-data-dir=.../chrome-profile` marker first.

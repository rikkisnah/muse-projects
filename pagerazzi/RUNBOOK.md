# Runbook — pagerazzi capture loop

Everything runs through `make` (`make help` lists it all).
Two ways to use it: by hand in a terminal, or by pasting the
Muse prompt at the bottom into a Muse session opened in
this folder. The Python scripts (`capture.py`, `convert.py`,
`canary.py`, `verify.py`) still work directly underneath.

Outputs always live under `output/` (gitignored, local only).
Nothing overwrites: capture refuses a folder that already has
`page-*.png`, convert refuses an existing PDF/Markdown unless
`--force`. So every new run needs a new `RUN_NAME`.

---

## 1. Run it manually — with make

`make help` (same observed target list):

```text
make setup          one-time: venv + deps
make test           unit tests, no browser
make init-profile   one-time manual sign-in
make local          5-page local test -> output/test-*
make canary-local   canary pipe on testpage.html, no account
make canary         few live Kindle pages, verified
make capture        capture URL -> output/<RUN_NAME>-screenshots
make convert        screenshots -> PDF + Markdown
make run            capture + convert
make verify         screenshots = PDF pages = sections
make validate       test + canary-local + canary
make clean          remove output/test-* so make local can rerun
make clean-run      remove one run (RUN_NAME) so it can rerun
make distclean      scratch: .venv + profile + caches + all output/*
```

Variables: `URL='...' RUN_NAME=run1 PAGES=5 MAX_PAGES=200
LANG=eng`, plus overridable `SHOTS= PDF= MD=`.

### One-time setup (skip if `.venv/` already exists)

```bash
cd pagerazzi                       # this folder
brew install tesseract             # OCR, English included
make setup                         # uv venv + deps + tests
```

Needs Python 3 and Google Chrome. Chrome runs **visible**
(headed) at 1280x900, visible viewport only, driven by
Playwright against the installed Chrome (no download).

### A. Quick local test — no account, 5 known pages

```bash
make local
open output/test.pdf
cat  output/test.md
```

Expect `Clean stop ... 5 page(s)`, `Converted 5 page(s)` and
`VERIFY PASS: 5 = 5 = 5`. Re-running refuses (test outputs
exist); that's the no-overwrite rule working — run
`make clean` first, which removes only `output/test-*`
(never a named run under `output/`).

### B. One-time sign-in — only for pages behind a login

Uses this tool's own profile (`chrome-profile/`), never your
default Chrome profile. Do this once; later runs reuse it.

```bash
make init-profile
# Chrome opens -> sign in, open the page where capture
# should START, leave it there, press Enter in the terminal.
```

Before a long run, relaunch once and confirm it opens still
signed in (see CONTEXT.md — the first relaunch once showed
sign-in again).

### C. Canary — run this on every validation

```bash
make validate          # tests + local canary + live canary
make canary            # just the live one (PAGES=5 default)
make canary PAGES=3    # fewer pages
```

The canary captures a few pages of the Kindle test book,
converts them and checks counts and wrong-screen guards,
all in a fresh `output/canary-<timestamp>/` folder:

```text
CANARY PASS: 5 screenshot(s) = 5 PDF page(s) = 5 Markdown section(s) in output/canary-.../
```

It first steps back a few pages (Left Arrow), so a book that
opens at its end still yields a few pages and ends where it
started. Fail signs it catches for you: sign-in screen or
sync dialog in the OCR, count mismatches, empty sections.

### D. Full run

```bash
make run RUN_NAME=book1 'URL=https://...'
make verify SHOTS=output/book1-screenshots \
  PDF=output/book1.pdf MD=output/book1.md
open output/book1.pdf
```

- Clean stop = page stopped changing (end reached).
  Cap stop = hit `MAX_PAGES` (default 200); more may remain.
- **Don't touch the Chrome window while it runs** — it needs
  keyboard focus for the Right Arrow page-turn.
- Positions are whatever the page opens at (e.g. Kindle's
  synced last-read place). The tool doesn't rewind for you
  (only the canary steps back and returns).
- Kindle pace observed: ~10 s/page, so 200 pages is ~35 min.

The current finished run: `output/screenshots/` (144 pages),
`output/capture.pdf`, `output/capture.md` — e.g.
`make verify SHOTS=output/screenshots PDF=output/capture.pdf
MD=output/capture.md` prints `VERIFY PASS: 144 = 144 = 144`.

### E. Clean up — rerun one run, or start from scratch

First confirm the capture has fully exited and its Chrome
window is closed: a terminated run once left Chrome holding
`chrome-profile/` and still saving pages (see `MEMORY.md`).
Then pick the smallest cleanup that fits — all three are
no-ops when their paths are already absent:

```bash
make clean-run RUN_NAME=book1   # redo ONE run: only its
                                # screenshots + PDF + Markdown
make clean                      # redo `make local`: only
                                # output/test-*
make distclean                  # scratch: .venv,
                                # chrome-profile/, __pycache__
                                # and all output/* except
                                # .gitkeep (sign-in included)
make setup                      # after distclean only: rebuild,
                                # then sign in again (section B)
```

Never hand-write `rm -rf` for these paths, and never use
`git clean`/`git checkout` as cleanup: the targets above
encode exactly what may be deleted, and a git reset would
also discard uncommitted source changes.

Direct scripts, when you need flags make doesn't expose
(`--headless`, `--tolerance`, `--force`, ...):
`.venv/bin/python capture.py --help` etc.

---

## 2. Run it from Muse — copy-paste prompt

Open Muse in this folder, fill in the `<...>` values, paste:

```text
Read TASKS.md, README.md, RUNBOOK.md, CONTEXT.md and MEMORY.md
in this folder (pagerazzi/) first, then run the capture loop
for me via make. Do not rebuild it and do not change the spec.

URL: <paste URL here>
RUN: <canary | full | validate>
RUN_NAME: <e.g. run1>

Rules:
1. Drive everything with make: make test, make canary,
   make run RUN_NAME=... URL='...', make verify. Visible
   (headed) Chrome, dedicated chrome-profile/ — never my
   default Chrome profile.
2. Everything stays under output/. If a target folder or
   file already exists, stop and ask me — never overwrite,
   never delete, never use --force unless I say so. When I
   approve a redo, delete only via make clean-run
   RUN_NAME=... (or make clean / make distclean in RUNBOOK
   section E), never hand-written rm or git clean.
3. Run make test first. If any test fails, stop and show me.
4. If the page shows a sign-in screen, pause and tell me to
   sign in in the Chrome window and open the start page.
   Don't ask me for passwords or tokens, and never print
   account names, cookies, or book text back to me.
5. Canary/validate must end in CANARY PASS; a full run must
   pass make verify for its RUN_NAME.
6. While a long run goes, report status + ETA every
   3 minutes: pages saved so far, ~10 s/page on Kindle.
7. At the end report only: how it stopped (clean / cap /
   error) or CANARY PASS/FAIL, page count, and the full
   paths of the screenshots folder, the PDF and the
   Markdown. Update TASKS.md status if it changed.
   Do not commit or push.
```

Variants — swap the task line in, keep the rules:

- **Convert only:** "Screenshots are already in
  `output/<name>-screenshots/`. Run `make convert` and
  `make verify` for them."
- **Validate only:** "Run `make validate` and tell me if the
  canary passes (RUNBOOK.md section C)."

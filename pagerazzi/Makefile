# Pagerazzi capture loop — everything is driven from here.
# Run `make` or `make help` for the list. The Python scripts
# (capture.py, convert.py, canary.py, verify.py) stay usable
# directly; these targets are the managed front door.
#
# Outputs live under output/ and are never overwritten.
# Examples:
#   make canary
#   make run RUN_NAME=book2 URL="https://example.com/book"
#   make convert verify SHOTS=output/run1-screenshots \
#       PDF=output/run1.pdf MD=output/run1.md
#   make clean-run RUN_NAME=book2   # drop one run so it can rerun
#   make distclean                  # back to scratch, then make setup

PY        ?= .venv/bin/python
URL       ?= https://read.amazon.com/?asin=B0GYPG2W11&ref_=kwl_kr_iv_rec_1
RUN_NAME  ?= run1
SHOTS     ?= output/$(RUN_NAME)-screenshots
PDF       ?= output/$(RUN_NAME).pdf
MD        ?= output/$(RUN_NAME).md
PAGES     ?= 5
MAX_PAGES ?= 200
# LANG is also the shell's locale variable (en_US.UTF-8) and make
# imports the environment, so `?=` would pass the locale to
# tesseract, which wants codes like eng. Plain `=` beats the
# environment; `make convert LANG=deu` still overrides.
LANG      = eng
PROFILE   ?= chrome-profile
BOOK_FLAGS ?=

.PHONY: help setup test init-profile capture convert run verify \
        canary canary-local local validate clean clean-run distclean book

help:  ## list targets (default)
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | \
		awk -F':.*## ' '{printf "  make %-14s %s\n", $$1, $$2}'
	@echo
	@echo "  Vars: URL='...' RUN_NAME=run1 PAGES=5 MAX_PAGES=200 LANG=eng"
	@echo "        SHOTS=$(SHOTS) PDF=$(PDF) MD=$(MD)"

setup:  ## one-time: venv + deps (needs `brew install tesseract` too)
	command -v tesseract >/dev/null || \
		echo "note: tesseract missing -> brew install tesseract"
	uv venv .venv
	uv pip install --python .venv/bin/python -r requirements.txt
	$(PY) -m pytest -q

test:  ## unit tests, no browser
	$(PY) -m pytest -q

init-profile:  ## one-time manual sign-in for $(URL)
	$(PY) capture.py "$(URL)" --init-profile --profile $(PROFILE)

capture:  ## capture $(URL) -> $(SHOTS)
	$(PY) capture.py "$(URL)" --out $(SHOTS) \
		--max-pages $(MAX_PAGES) --profile $(PROFILE)

convert:  ## $(SHOTS) -> $(PDF) + $(MD)
	$(PY) convert.py --in $(SHOTS) --pdf $(PDF) --md $(MD) --lang $(LANG)

run: capture convert  ## full run: capture + convert

book:  ## one-stop: $(URL) -> rebuilt PDF+EPUB in Drive (BOOK_FLAGS=...)
	$(PY) book.py "$(URL)" --profile $(PROFILE) $(BOOK_FLAGS)

verify:  ## screenshots = PDF pages = Markdown sections
	$(PY) verify.py --in $(SHOTS) --pdf $(PDF) --md $(MD)

canary:  ## $(PAGES) live pages -> fresh output/canary-*/, verified
	$(PY) canary.py "$(URL)" --pages $(PAGES) --profile $(PROFILE)

canary-local:  ## same canary pipe on bundled testpage.html, no account
	$(PY) canary.py "file://$(CURDIR)/testpage.html" --pages $(PAGES)

local:  ## 5-page local test -> output/test-*
	$(PY) capture.py "file://$(CURDIR)/testpage.html" \
		--out output/test-screenshots
	$(PY) convert.py --in output/test-screenshots \
		--pdf output/test.pdf --md output/test.md
	$(PY) verify.py --in output/test-screenshots \
		--pdf output/test.pdf --md output/test.md

validate: test canary-local canary  ## full: tests + local canary + live canary

clean:  ## remove output/test-* so `make local` can rerun
	rm -rf output/test-screenshots output/test.pdf output/test.md

clean-run:  ## remove $(SHOTS) + $(PDF) + $(MD) so RUN_NAME can rerun
	@test -n "$(RUN_NAME)" || { echo "RUN_NAME is empty"; exit 1; }
	rm -rf $(SHOTS) $(PDF) $(MD)
	@echo "removed $(SHOTS) $(PDF) $(MD) (absent paths ignored)"

distclean:  ## scratch: remove .venv, $(PROFILE), caches, all output/* (keeps .gitkeep)
	rm -rf .venv $(PROFILE)
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	mkdir -p output
	find output -mindepth 1 ! -name .gitkeep -delete
	@echo "scratch: run make setup next"

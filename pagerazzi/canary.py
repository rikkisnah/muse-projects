#!/usr/bin/env python3
"""Canary: a few live pages through capture -> PDF/Markdown -> verify.

Usage:
    python canary.py [URL] [--pages 5] [--out-root output]

Run this on every validation. It captures a few pages of the
real target (default: the Kindle test link, signed-in profile),
converts them, and checks counts match (screenshots = PDF pages
= '## Page N' sections, all non-empty) plus wrong-screen guards
(sign-in / sync dialog in the OCR text).

Everything lands in a fresh output/canary-<timestamp>/ folder
(screenshots/, capture.pdf, capture.md) so no other run is
overwritten. To still get a few pages when the target opens at
its end, the canary first steps back (pages-1) pages, so the
forward capture ends where it started.

Exit codes: 0 CANARY PASS, 1 CANARY FAIL or error,
2 output folder already exists.
"""

import argparse
import sys
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError

from captureloop.browser import open_browser
from captureloop.canary import (DEFAULT_PAGES, DEFAULT_URL,
                                canary_dir_name, rewind,
                                text_guard_failures)
from captureloop.convert import (NoPagesError, OcrUnavailableError,
                                 OutputExistsError, convert_all)
from captureloop.loop import CaptureConfig, OutputNotEmptyError, run_capture
from captureloop.verify import verify_conversion


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", default=DEFAULT_URL,
                        help="URL to check (default: Kindle test link)")
    parser.add_argument("--pages", type=int, default=DEFAULT_PAGES,
                        help="pages to capture (default: 5)")
    parser.add_argument("--out-root", default="output",
                        help="parent for the canary folder (default: output)")
    parser.add_argument("--name", default=None,
                        help="folder name under --out-root "
                             "(default: canary-<timestamp>)")
    parser.add_argument("--profile", default="chrome-profile",
                        help="dedicated Chrome profile (default: chrome-profile)")
    parser.add_argument("--lang", default="eng",
                        help="Tesseract language (default: eng)")
    parser.add_argument("--no-rewind", action="store_true",
                        help="capture from the opening page, no step-back")
    parser.add_argument("--headless", action="store_true",
                        help="run Chrome hidden (default: visible)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.pages < 2:
        print("Error: --pages must be at least 2", file=sys.stderr)
        return 1

    canary_dir = Path(args.out_root) / (args.name or canary_dir_name())
    shots_dir = canary_dir / "screenshots"
    pdf_path = canary_dir / "capture.pdf"
    md_path = canary_dir / "capture.md"
    if canary_dir.exists():
        print(f"Error: {canary_dir} already exists; refusing to "
              "overwrite it. Pick another --name.", file=sys.stderr)
        return 2

    try:
        config = CaptureConfig(max_pages=args.pages)
        with open_browser(profile_dir=args.profile,
                          headless=args.headless) as session:
            session.goto(args.url)
            if not args.no_rewind:
                moved = rewind(take_screenshot=session.screenshot,
                               turn_back=session.turn_back,
                               steps=args.pages - 1)
                print(f"Rewound {moved} page(s) before capturing.")
            result = run_capture(take_screenshot=session.screenshot,
                                 turn_page=session.turn,
                                 out_dir=str(shots_dir), config=config)
        print(f"Capture: {result.status} stop, "
              f"{result.pages_saved} page(s) saved to {shots_dir}/")

        count = convert_all(in_dir=str(shots_dir), out_pdf=str(pdf_path),
                            out_md=str(md_path), lang=args.lang)
        print(f"Converted {count} page(s): {pdf_path} + {md_path}")

        check = verify_conversion(shots_dir=str(shots_dir),
                                  pdf_path=str(pdf_path),
                                  md_path=str(md_path))
        failures = text_guard_failures(
            md_path.read_text(encoding="utf-8"))
        if result.pages_saved < 2:
            failures.append(
                f"only {result.pages_saved} page(s) captured; "
                "a canary needs at least 2 (target at its end?)")
    except OutputNotEmptyError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except (OutputExistsError, NoPagesError, OcrUnavailableError,
            PlaywrightError, OSError, ValueError) as exc:
        print(f"CANARY FAIL: {exc}", file=sys.stderr)
        return 1

    if failures:
        for failure in failures:
            print(f"CANARY FAIL: {failure}", file=sys.stderr)
        return 1
    print(f"CANARY PASS: {check.screenshots} screenshot(s) = "
          f"{check.pdf_pages} PDF page(s) = {check.sections} "
          f"Markdown section(s) in {canary_dir}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())

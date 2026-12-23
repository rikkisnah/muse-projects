#!/usr/bin/env python3
"""Pagerazzi capture loop, Phase 1: screenshot each page of a URL.

Usage:
    python capture.py URL [--out output/screenshots] [--max-pages 200]
    python capture.py URL --init-profile   # one-time manual sign-in

Chrome opens with a dedicated profile (chrome-profile/) so pages
behind a login work after the one-time sign-in. Every run ends by
reporting how it stopped (clean, cap or error) and the page count.
Exit codes: 0 clean/cap, 2 output folder not empty, 1 other error.
"""

import argparse
import sys

from playwright.sync_api import Error as PlaywrightError

from captureloop.browser import init_profile, open_browser
from captureloop.loop import CaptureConfig, OutputNotEmptyError, run_capture


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="URL to capture (one per run)")
    parser.add_argument("--out", default="output/screenshots",
                        help="output folder (default: output/screenshots)")
    parser.add_argument("--profile", default="chrome-profile",
                        help="dedicated Chrome profile (default: chrome-profile)")
    parser.add_argument("--max-pages", type=int, default=200,
                        help="safety cap on pages (default: 200)")
    parser.add_argument("--wait-timeout", type=float, default=10.0,
                        help="seconds to wait for a page change (default: 10)")
    parser.add_argument("--tolerance", type=float, default=0.001,
                        help="differing-pixel share counted as unchanged "
                             "(default: 0.001, i.e. 0.1%%)")
    parser.add_argument("--headless", action="store_true",
                        help="run Chrome hidden (default: visible)")
    parser.add_argument("--init-profile", action="store_true",
                        help="open the URL for a one-time manual sign-in, "
                             "then exit without capturing")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    try:
        if args.init_profile:
            init_profile(args.url, profile_dir=args.profile)
            print(f"Profile ready in {args.profile}; sign-in will be reused.")
            return 0

        config = CaptureConfig(max_pages=args.max_pages,
                               wait_timeout=args.wait_timeout,
                               tolerance=args.tolerance)
        with open_browser(profile_dir=args.profile,
                          headless=args.headless) as session:
            session.goto(args.url)
            result = run_capture(take_screenshot=session.screenshot,
                                 turn_page=session.turn,
                                 out_dir=args.out, config=config)
    except OutputNotEmptyError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except (PlaywrightError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if result.status == "clean":
        print(f"Clean stop (end reached): {result.pages_saved} "
              f"page(s) saved to {args.out}/")
    else:
        print(f"Cap stop ({args.max_pages}-page safety cap; more content "
              f"may remain): {result.pages_saved} page(s) saved to {args.out}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())

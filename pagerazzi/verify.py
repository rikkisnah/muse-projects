#!/usr/bin/env python3
"""Check one converted run: screenshots = PDF pages = sections.

Usage:
    python verify.py [--in output/screenshots]
                     [--pdf output/capture.pdf]
                     [--md output/capture.md]

Exit codes: 0 verified, 1 mismatch or missing output.
"""

import argparse
import sys

from captureloop.verify import verify_conversion


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="in_dir", default="output/screenshots",
                        help="folder with page-NNN.png files "
                             "(default: output/screenshots)")
    parser.add_argument("--pdf", default="output/capture.pdf",
                        help="PDF to check (default: output/capture.pdf)")
    parser.add_argument("--md", default="output/capture.md",
                        help="Markdown to check (default: output/capture.md)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        check = verify_conversion(shots_dir=args.in_dir,
                                  pdf_path=args.pdf, md_path=args.md)
    except (OSError, ValueError) as exc:
        print(f"VERIFY FAIL: {exc}", file=sys.stderr)
        return 1
    print(f"VERIFY PASS: {check.screenshots} screenshot(s) = "
          f"{check.pdf_pages} PDF page(s) = {check.sections} "
          f"Markdown section(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

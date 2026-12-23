#!/usr/bin/env python3
"""Pagerazzi capture loop, Phase 2: screenshots -> PDF + Markdown.

Usage:
    python convert.py [--in output/screenshots]
                      [--pdf output/capture.pdf]
                      [--md output/capture.md] [--lang eng] [--force]

Reads page-NNN.png files in page order, writes one PDF page per
screenshot and OCR text (Tesseract) under one '## Page N' heading
per screenshot. Existing outputs are never overwritten unless
--force is given.
Exit codes: 0 converted, 2 output already exists, 1 other error.
"""

import argparse
import sys

from captureloop.convert import (NoPagesError, OcrUnavailableError,
                                 OutputExistsError, convert_all)


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="in_dir", default="output/screenshots",
                        help="folder with page-NNN.png files "
                             "(default: output/screenshots)")
    parser.add_argument("--pdf", default="output/capture.pdf",
                        help="output PDF (default: output/capture.pdf)")
    parser.add_argument("--md", default="output/capture.md",
                        help="output Markdown (default: output/capture.md)")
    parser.add_argument("--lang", default="eng",
                        help="Tesseract language (default: eng)")
    parser.add_argument("--force", action="store_true",
                        help="overwrite the PDF/Markdown if they exist "
                             "(default: refuse)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    try:
        count = convert_all(in_dir=args.in_dir, out_pdf=args.pdf,
                            out_md=args.md, lang=args.lang,
                            force=args.force)
    except OutputExistsError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except (NoPagesError, OcrUnavailableError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Converted {count} page(s): {args.pdf} + {args.md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

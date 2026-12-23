"""Measurable checks for a converted run (shared by canary/tests).

verify_conversion() asserts the Task 3 bar for one folder of
screenshots and its PDF/Markdown: PDF page count equals the
screenshot count, Markdown has exactly one '## Page N' section
per screenshot in order, and every section has non-empty text.
Raises ValueError with a clear message on any mismatch.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

from .naming import find_pages, page_number

HEADING = re.compile(r"^## Page (\d+)\s*$", flags=re.M)


@dataclass(frozen=True)
class VerifyResult:
    screenshots: int
    pdf_pages: int
    sections: int


def verify_conversion(*, shots_dir, pdf_path, md_path):
    """Check one conversion run; return a VerifyResult."""
    pages = find_pages(shots_dir)
    if not pages:
        raise ValueError(f"no page-NNN.png screenshots in {shots_dir}")
    pdf_pages = len(PdfReader(str(pdf_path)).pages)
    if pdf_pages != len(pages):
        raise ValueError(
            f"PDF has {pdf_pages} page(s) but there are "
            f"{len(pages)} screenshot(s)")

    text = Path(md_path).read_text(encoding="utf-8")
    parts = HEADING.split(text)[1:]
    pairs = list(zip(parts[::2], parts[1::2]))
    numbers = [int(n) for n, _ in pairs]
    expected = [page_number(p) for p in pages]
    if numbers != expected:
        raise ValueError(
            f"Markdown sections {numbers} do not match "
            f"screenshot pages {expected}")
    empty = [n for n, body in pairs if not body.strip()]
    if empty:
        raise ValueError(f"Markdown section(s) empty for page(s): {empty}")
    return VerifyResult(screenshots=len(pages), pdf_pages=pdf_pages,
                        sections=len(pairs))

"""Phase 2: screenshots in page order -> PDF + Markdown.

Defaults live under output/ (output/capture.pdf, output/capture.md).

The PDF holds one page per screenshot (Pillow). The Markdown
holds OCR text under one '## Page N' heading per screenshot
(Tesseract, English by default). The OCR callable is injectable
so the structure can be unit-tested without Tesseract.
"""

import shutil
import subprocess
from pathlib import Path

from PIL import Image

from .naming import find_pages, page_number

DEFAULT_LANG = "eng"


class NoPagesError(RuntimeError):
    """No page-NNN.png screenshots were found to convert."""


class OcrUnavailableError(RuntimeError):
    """The tesseract command is not installed or not on PATH."""


class OutputExistsError(RuntimeError):
    """An output file already exists; refusing to overwrite it."""


def ocr_page(path, *, lang=DEFAULT_LANG):
    """Read the text of one screenshot with Tesseract."""
    if shutil.which("tesseract") is None:
        raise OcrUnavailableError(
            "tesseract not found on PATH; install it (brew install tesseract)"
        )
    result = subprocess.run(
        ["tesseract", str(path), "stdout", "-l", lang],
        capture_output=True, text=True, check=True,
    )
    return result.stdout.strip()


def make_pdf(pages, out_pdf):
    """Write one PDF page per screenshot, in the given order."""
    images = [Image.open(p).convert("RGB") for p in pages]
    try:
        images[0].save(out_pdf, save_all=True, append_images=images[1:])
    finally:
        for image in images:
            image.close()


def make_markdown(pages, out_md, *, ocr=ocr_page):
    """Write OCR text under one '## Page N' section per screenshot."""
    lines = []
    for path in pages:
        lines.append(f"## Page {page_number(path)}")
        lines.append("")
        lines.append(ocr(path))
        lines.append("")
    Path(out_md).write_text("\n".join(lines), encoding="utf-8")


def convert_all(*, in_dir, out_pdf, out_md, lang=DEFAULT_LANG, ocr=None,
                force=False):
    """Convert every page file in in_dir; return the page count.

    Existing outputs are never overwritten unless force=True, so
    a re-run cannot clobber a previous run's PDF/Markdown (pick
    other names, move them, or pass force). Other files already
    in the output folder are left untouched.
    """
    pages = find_pages(in_dir)
    if not pages:
        raise NoPagesError(f"no page-NNN.png files in {in_dir}")
    out_pdf, out_md = Path(out_pdf), Path(out_md)
    if not force:
        existing = [p for p in (out_pdf, out_md) if p.exists()]
        if existing:
            names = ", ".join(str(p) for p in existing)
            raise OutputExistsError(
                f"refusing to overwrite existing output(s): {names}; "
                "pick other names or pass --force"
            )
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    if ocr is None:
        def ocr(path):
            return ocr_page(path, lang=lang)
    make_pdf(pages, out_pdf)
    make_markdown(pages, out_md, ocr=ocr)
    return len(pages)

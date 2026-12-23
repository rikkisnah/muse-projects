import shutil

import pytest
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader

from captureloop.convert import (NoPagesError, OutputExistsError,
                                 convert_all, ocr_page)
from captureloop.naming import page_number


def make_page(directory, number, colour):
    path = directory / f"page-{number:03d}.png"
    Image.new("RGB", (120, 80), colour).save(path)
    return path


def fake_ocr(path):
    return f"text of page {page_number(path)}"


def test_convert_counts_and_order(tmp_path):
    shots = tmp_path / "screenshots"
    shots.mkdir()
    for number, colour in [(3, (0, 0, 255)), (1, (255, 0, 0)), (2, (0, 255, 0))]:
        make_page(shots, number, colour)
    out_pdf = tmp_path / "capture.pdf"
    out_md = tmp_path / "capture.md"

    count = convert_all(in_dir=shots, out_pdf=out_pdf, out_md=out_md,
                        ocr=fake_ocr)

    assert count == 3
    assert len(PdfReader(str(out_pdf)).pages) == 3
    md = out_md.read_text(encoding="utf-8")
    headings = [md.index(f"## Page {n}") for n in (1, 2, 3)]
    assert headings == sorted(headings)
    assert "text of page 2" in md


def test_convert_refuses_to_overwrite_existing_output(tmp_path):
    shots = tmp_path / "screenshots"
    shots.mkdir()
    make_page(shots, 1, (255, 0, 0))
    out_pdf = tmp_path / "capture.pdf"
    out_md = tmp_path / "capture.md"
    out_md.write_text("keep me", encoding="utf-8")

    with pytest.raises(OutputExistsError):
        convert_all(in_dir=shots, out_pdf=out_pdf, out_md=out_md,
                    ocr=fake_ocr)

    # Nothing is written when refusing: old file intact, no PDF.
    assert out_md.read_text(encoding="utf-8") == "keep me"
    assert not out_pdf.exists()


def test_convert_force_overwrites_existing_outputs(tmp_path):
    shots = tmp_path / "screenshots"
    shots.mkdir()
    make_page(shots, 1, (255, 0, 0))
    out_pdf = tmp_path / "capture.pdf"
    out_md = tmp_path / "capture.md"
    out_pdf.write_bytes(b"junk")
    out_md.write_text("junk", encoding="utf-8")

    count = convert_all(in_dir=shots, out_pdf=out_pdf, out_md=out_md,
                        ocr=fake_ocr, force=True)

    assert count == 1
    assert len(PdfReader(str(out_pdf)).pages) == 1
    assert "text of page 1" in out_md.read_text(encoding="utf-8")


def test_convert_refuses_empty_folder(tmp_path):
    with pytest.raises(NoPagesError):
        convert_all(in_dir=tmp_path, out_pdf=tmp_path / "x.pdf",
                    out_md=tmp_path / "x.md", ocr=fake_ocr)


@pytest.mark.skipif(shutil.which("tesseract") is None,
                    reason="tesseract not installed")
def test_real_ocr_reads_rendered_text(tmp_path):
    image = Image.new("RGB", (900, 220), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    draw.text((30, 70), "HELLO PAGE", fill=(0, 0, 0),
              font=ImageFont.load_default(size=72))
    path = tmp_path / "page-001.png"
    image.save(path)
    assert "HELLO" in ocr_page(path)

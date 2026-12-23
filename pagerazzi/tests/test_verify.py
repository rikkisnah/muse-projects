import pytest
from PIL import Image

from captureloop.convert import convert_all, make_pdf
from captureloop.naming import page_number
from captureloop.verify import verify_conversion


def make_page(directory, number, colour):
    path = directory / f"page-{number:03d}.png"
    Image.new("RGB", (120, 80), colour).save(path)
    return path


def fake_ocr(path):
    return f"text of page {page_number(path)}"


def converted(tmp_path):
    shots = tmp_path / "screenshots"
    shots.mkdir()
    pages = [make_page(shots, n, (n * 40, 0, 0)) for n in (1, 2)]
    pdf, md = tmp_path / "capture.pdf", tmp_path / "capture.md"
    convert_all(in_dir=shots, out_pdf=pdf, out_md=md, ocr=fake_ocr)
    return shots, pdf, md, pages


def test_verify_passes_on_good_conversion(tmp_path):
    shots, pdf, md, _ = converted(tmp_path)
    result = verify_conversion(shots_dir=shots, pdf_path=pdf, md_path=md)
    assert (result.screenshots, result.pdf_pages,
            result.sections) == (2, 2, 2)


def test_verify_rejects_pdf_page_mismatch(tmp_path):
    shots, pdf, md, pages = converted(tmp_path)
    make_pdf(pages[:1], pdf)
    with pytest.raises(ValueError, match="PDF has 1 page"):
        verify_conversion(shots_dir=shots, pdf_path=pdf, md_path=md)


def test_verify_rejects_missing_markdown_section(tmp_path):
    shots, pdf, md, _ = converted(tmp_path)
    md.write_text("## Page 1\n\ntext of page 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="do not match"):
        verify_conversion(shots_dir=shots, pdf_path=pdf, md_path=md)

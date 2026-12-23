import pytest

from captureloop.naming import (find_pages, page_filename, page_number,
                                sorted_page_paths)


def test_page_filename_pads_to_three_digits():
    assert page_filename(1) == "page-001.png"
    assert page_filename(12) == "page-012.png"
    assert page_filename(1000) == "page-1000.png"


def test_page_filename_rejects_zero():
    with pytest.raises(ValueError):
        page_filename(0)


def test_page_number_parses_and_rejects():
    assert page_number("screenshots/page-007.png") == 7
    assert page_number("notes.txt") is None
    assert page_number("page-7.jpg") is None


def test_ordering_is_numeric_not_lexical():
    paths = ["page-010.png", "page-002.png", "page-001.png"]
    names = [p.name for p in sorted_page_paths(paths)]
    assert names == ["page-001.png", "page-002.png", "page-010.png"]


def test_find_pages_ignores_other_files(tmp_path):
    (tmp_path / "page-002.png").write_bytes(b"x")
    (tmp_path / "page-001.png").write_bytes(b"x")
    (tmp_path / "readme.txt").write_text("hi")
    names = [p.name for p in find_pages(tmp_path)]
    assert names == ["page-001.png", "page-002.png"]


def test_find_pages_missing_directory(tmp_path):
    assert find_pages(tmp_path / "nope") == []

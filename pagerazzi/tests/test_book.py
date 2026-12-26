import io
from types import SimpleNamespace

import pytest
from PIL import Image

import book
from book import (derive_metadata, detect_skip, merge_segments,
                  parse_asin, slugify, stage_capture)


def png(rgb):
    buf = io.BytesIO()
    Image.new("RGB", (60, 40), rgb).save(buf, format="PNG")
    return buf.getvalue()


def save(directory, n, data):
    directory.mkdir(parents=True, exist_ok=True)
    p = directory / f"page-{n:03d}.png"
    p.write_bytes(data)
    return p


def test_slugify_title_friendly():
    assert slugify("Secrets of Mental Math") == "secrets-of-mental-math"
    assert slugify("AI Data Center Network Design and Technologies") == \
        "ai-data-center-network-design-and-technologies"
    long = slugify("A Very Long Title That Keeps Going And Going "
                   "With Many More Words Than Anyone Needs Ever")
    assert len(long) <= 60 and not long.endswith("-")


def test_parse_asin_forms():
    assert parse_asin("https://read.amazon.com/?asin=B000Q80SM6") == "B000Q80SM6"
    assert parse_asin("https://www.amazon.com/dp/B0GYPG2W11") == "B0GYPG2W11"
    assert parse_asin("https://example.com/none") == "book"


def test_detect_skip_finds_contents():
    md = "\n".join([
        "## Page 1", "COVER ART",
        "## Page 2", "About This eBook",
        "## Page 3", "Title Page",
        "## Page 4", "Copyright stuff",
        "## Page 5", "Contents", "Chapter 1 12", "Chapter 2 40",
        "## Page 6", "Chapter 3 80", "Chapter 4 120", "Index 300",
        "## Page 7", "Foreword", "Real prose starts here now.",
    ])
    assert detect_skip(md) == [1, 2, 3, 5, 6]


def test_derive_metadata_from_front_pages():
    md = "\n".join([
        "## Page 1", "cover",
        "## Page 2", "About This eBook text",
        "## Page 3", "Secrets of Mental Math", "",
        "Arthur Benjamin", "Michael Shermer",
        "## Page 4", "Copyright 2006 by Arthur Benjamin",
    ])
    title, author = derive_metadata(md)
    assert title == "Secrets of Mental Math"
    assert author and "Arthur Benjamin" in author


class FakeState:
    def __init__(self):
        self.marked = {}

    def done(self, stage):
        return False

    def mark(self, stage, **kw):
        self.marked[stage] = kw


def test_capture_reuses_finished_shots(tmp_path, monkeypatch):
    # A run that captured everything but failed the late completeness
    # gate leaves shots + converted files: re-verify, don't recapture.
    work = tmp_path
    save(work / "shots", 1, png((255, 255, 255)))
    (work / "capture.md").write_text(
        "Page 1 of 2 • 0%\nPage 2 of 2 • 100%\n")
    (work / "capture.pdf").write_bytes(b"%PDF-fake")
    monkeypatch.setattr(book, "verify_conversion",
                        lambda **kw: SimpleNamespace(screenshots=1))
    state = FakeState()
    stage_capture(SimpleNamespace(yes=True), state, work)
    assert state.marked["capture"]["pages"] == 1
    assert state.marked["capture"]["total"] == 2


def test_capture_rejects_unconverted_shots(tmp_path):
    save(tmp_path / "shots", 1, png((255, 255, 255)))
    with pytest.raises(SystemExit):
        stage_capture(SimpleNamespace(yes=True), FakeState(), tmp_path)


def test_merge_segments_drops_overlap(tmp_path):
    a, b, c, d = png((255, 0, 0)), png((0, 255, 0)), png((0, 0, 255)), png((9, 9, 9))
    s1, s2 = tmp_path / "s1", tmp_path / "s2"
    save(s1, 1, a); save(s1, 2, b); save(s1, 3, c)
    save(s2, 1, c); save(s2, 2, d)  # seg2 starts by repeating seg1's last page
    merged = merge_segments([s1, s2], tmp_path / "out")
    assert [p.name for p in merged] == ["page-001.png", "page-002.png",
                                        "page-003.png", "page-004.png"]
    assert merged[3].read_bytes() == d

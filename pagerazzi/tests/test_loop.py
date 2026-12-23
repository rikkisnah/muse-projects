from io import BytesIO

import pytest
from PIL import Image

from captureloop.loop import (CaptureConfig, OutputNotEmptyError,
                              run_capture)
from captureloop.naming import find_pages

FAST = CaptureConfig(wait_timeout=0.05, poll_interval=0.005)


def png(colour, size=(60, 40)):
    buffer = BytesIO()
    Image.new("RGB", size, colour).save(buffer, format="PNG")
    return buffer.getvalue()


class FakeSite:
    """Frames advance on turn(); past the end the frame stops changing."""

    def __init__(self, frames):
        self.frames = frames
        self.pos = 0

    def screenshot(self):
        return self.frames[min(self.pos, len(self.frames) - 1)]

    def turn(self):
        self.pos += 1


def run(site, tmp_path, **overrides):
    config = CaptureConfig(**{**FAST.__dict__, **overrides})
    return run_capture(take_screenshot=site.screenshot, turn_page=site.turn,
                       out_dir=tmp_path, config=config)


def test_clean_stop_at_end_of_content(tmp_path):
    site = FakeSite([png((255, 0, 0)), png((0, 255, 0)), png((0, 0, 255))])
    result = run(site, tmp_path)
    assert result.status == "clean"
    assert result.pages_saved == 3
    assert [p.name for p in find_pages(tmp_path)] == [
        "page-001.png", "page-002.png", "page-003.png"]


def test_cap_stop_is_reported_distinctly(tmp_path):
    class EndlessSite:
        def __init__(self):
            self.shade = 0

        def screenshot(self):
            return png((self.shade, self.shade, self.shade))

        def turn(self):
            self.shade = (self.shade + 60) % 256

    result = run(EndlessSite(), tmp_path, max_pages=3)
    assert result.status == "cap"
    assert result.pages_saved == 3


def test_refuses_to_overwrite_existing_pages(tmp_path):
    existing = tmp_path / "page-001.png"
    existing.write_bytes(b"keep me")
    site = FakeSite([png((1, 2, 3))])
    with pytest.raises(OutputNotEmptyError):
        run(site, tmp_path)
    assert existing.read_bytes() == b"keep me"


def test_slow_page_turn_still_captured(tmp_path):
    class SlowSite(FakeSite):
        def __init__(self, frames):
            super().__init__(frames)
            self.pending = 0

        def turn(self):
            super().turn()
            self.pending = 3  # polls that still show the old frame

        def screenshot(self):
            if self.pending > 0:
                self.pending -= 1
                return self.frames[min(self.pos - 1, len(self.frames) - 1)]
            return super().screenshot()

    site = SlowSite([png((9, 9, 9)), png((240, 240, 240))])
    result = run(site, tmp_path, wait_timeout=2.0, poll_interval=0.005)
    assert result.status == "clean"
    assert result.pages_saved == 2


def test_change_within_tolerance_counts_as_unchanged(tmp_path):
    first = Image.new("RGB", (100, 100), (0, 0, 0))
    second = first.copy()
    second.putpixel((0, 0), (255, 255, 255))  # 0.01% of pixels

    def to_png(image):
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return buffer.getvalue()

    site = FakeSite([to_png(first), to_png(second)])
    result = run(site, tmp_path)
    assert result.status == "clean"
    assert result.pages_saved == 1

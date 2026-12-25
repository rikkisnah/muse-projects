from io import BytesIO

import pytest
from PIL import Image

from captureloop.loop import (CaptureConfig, OutputNotEmptyError,
                              estimate_cap, rewind_to_start, run_capture)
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


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def sleep(self, seconds):
        self.t += seconds

    def monotonic(self):
        return self.t


def test_dead_first_turn_recovers_without_full_timeout(tmp_path):
    """Observed live: the first Right Arrow per page appears to be a
    no-op, which used to burn the whole 10s wait on every page."""
    clock = FakeClock()

    class DeadFirstTurnSite(FakeSite):
        def __init__(self, frames):
            super().__init__(frames)
            self.turns = 0

        def turn(self):
            self.turns += 1
            if self.turns % 2 == 0:
                super().turn()

    site = DeadFirstTurnSite([png((255, 0, 0)), png((0, 255, 0)),
                               png((0, 0, 255))])
    config = CaptureConfig(wait_timeout=10.0, turn_timeout=1.0,
                           max_turn_attempts=4, poll_interval=0.25)
    result = run_capture(take_screenshot=site.screenshot,
                         turn_page=site.turn, out_dir=tmp_path,
                         config=config, sleep=clock.sleep,
                         monotonic=clock.monotonic)
    assert result.status == "clean"
    assert result.pages_saved == 3
    assert clock.t <= 8.0  # old behaviour: >= 20s of waits


def test_loading_spinner_is_not_saved_as_a_page(tmp_path):
    """Kindle shows a near-blank spinner while fetching the next
    chunk; saving it (and then seeing no change) falsely declares
    the end of the book."""
    clock = FakeClock()
    spinner = Image.new("RGB", (1280, 900), (255, 255, 255))
    for x in range(630, 640):
        for y in range(440, 460):
            spinner.putpixel((x, y), (0, 0, 0))
    frames = [png((255, 0, 0)), None, png((0, 0, 255))]
    spinner_bytes = _png_bytes(spinner)
    frames[1] = spinner_bytes

    class SpinnerSite(FakeSite):
        def __init__(self):
            super().__init__(frames)
            self.polls_on_spinner = 0

        def screenshot(self):
            if self.pos == 1 and self.polls_on_spinner < 6:
                self.polls_on_spinner += 1
                return spinner_bytes
            if self.pos == 1:
                self.pos = 2
            return super().screenshot()

    site = SpinnerSite()
    config = CaptureConfig(wait_timeout=5.0, turn_timeout=0.5,
                           max_turn_attempts=4, poll_interval=0.1)
    result = run_capture(take_screenshot=site.screenshot,
                         turn_page=site.turn, out_dir=tmp_path,
                         config=config, sleep=clock.sleep,
                         monotonic=clock.monotonic)
    assert result.status == "clean"
    assert result.pages_saved == 2
    assert (tmp_path / "page-002.png").read_bytes() == frames[2]


def _png_bytes(image):
    buf = __import__("io").BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def test_estimate_cap_scales_with_book_size():
    assert estimate_cap(None) == 1000
    assert estimate_cap(100) == 600
    assert estimate_cap(358) == 816
    assert estimate_cap(1000) == 2100


def test_rewind_to_start_stops_at_first_page(tmp_path):
    clock = FakeClock()
    site = FakeSite([png((255, 0, 0)), png((0, 255, 0)), png((0, 0, 255))])
    site.pos = 2

    def back():
        site.pos = max(0, site.pos - 1)

    config = CaptureConfig(wait_timeout=1.0, turn_timeout=0.2,
                           max_turn_attempts=3, poll_interval=0.05)
    moved = rewind_to_start(take_screenshot=site.screenshot,
                            turn_back=back, config=config,
                            sleep=clock.sleep, monotonic=clock.monotonic)
    assert moved == 2
    assert site.pos == 0

"""Canary helpers: naming, guards, rewind, CLI defaults."""

from datetime import datetime
from io import BytesIO

from PIL import Image

import canary
from captureloop.canary import (canary_dir_name, rewind,
                                text_guard_failures)


def png_bytes(colour):
    buffer = BytesIO()
    Image.new("RGB", (120, 80), colour).save(buffer, format="PNG")
    return buffer.getvalue()


def test_canary_dir_name_is_timestamped():
    name = canary_dir_name(datetime(2026, 12, 23, 11, 30, 5))
    assert name == "canary-20261223-113005"


def test_guard_flags_sign_in_and_dialog():
    assert text_guard_failures("Please Enter your password") == [
        "sign-in screen detected in OCR text"]
    assert text_guard_failures("Most Recent Page Read ...") == [
        "sync dialog detected in OCR text"]
    assert text_guard_failures("Ordinary book text.") == []


def test_canary_cli_defaults():
    args = canary.build_parser().parse_args([])
    assert args.pages == 5
    assert args.out_root == "output"
    assert args.profile == "chrome-profile"
    assert "read.amazon.com" in args.url


class FakeSite:
    """Pages 0..n-1; turn_back moves left, clamped at 0."""

    def __init__(self, n, start):
        self.frames = [png_bytes((i * 50, 0, 0)) for i in range(n)]
        self.pos = start

    def screenshot(self):
        return self.frames[self.pos]

    def back(self):
        self.pos = max(0, self.pos - 1)


def test_rewind_steps_back_and_clamps_at_start():
    site = FakeSite(n=5, start=4)
    moved = rewind(take_screenshot=site.screenshot,
                   turn_back=site.back, steps=3,
                   wait_timeout=0.05, poll_interval=0.0,
                   sleep=lambda _s: None)
    assert moved == 3 and site.pos == 1

    stuck = FakeSite(n=5, start=0)
    moved = rewind(take_screenshot=stuck.screenshot,
                   turn_back=stuck.back, steps=3,
                   wait_timeout=0.05, poll_interval=0.0,
                   sleep=lambda _s: None)
    assert moved == 0 and stuck.pos == 0

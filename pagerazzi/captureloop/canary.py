"""Canary helpers: fresh output naming and text guards.

A canary is a few-page live run (default: the Kindle test link)
through the whole pipeline -- capture, convert, verify -- into
a fresh output/canary-<timestamp>/ folder. It proves the real
target still works (profile signed in, page turns, OCR) without
overwriting any other run. See canary.py for the CLI.
"""

import time
from datetime import datetime
from io import BytesIO

from PIL import Image

from .imagediff import is_near_identical

DEFAULT_URL = ("https://read.amazon.com/"
               "?asin=B0GYPG2W11&ref_=kwl_kr_iv_rec_1")
DEFAULT_PAGES = 5

# OCR phrases that mean the capture grabbed the wrong screen.
# Checked case-insensitively; the text itself is never printed.
SIGN_IN_MARKERS = ("enter your password", "sign in to your account")
DIALOG_MARKERS = ("most recent page read",)


def canary_dir_name(now=None):
    """Timestamped folder name, e.g. canary-20261223-113000."""
    now = now or datetime.now()
    return now.strftime("canary-%Y%m%d-%H%M%S")


def text_guard_failures(markdown_text):
    """Return failure labels for wrong-screen OCR, [] if clean."""
    lowered = markdown_text.lower()
    failures = []
    if any(marker in lowered for marker in SIGN_IN_MARKERS):
        failures.append("sign-in screen detected in OCR text")
    if any(marker in lowered for marker in DIALOG_MARKERS):
        failures.append("sync dialog detected in OCR text")
    return failures


def _load(png_bytes):
    image = Image.open(BytesIO(png_bytes))
    image.load()
    return image.convert("RGB")


def rewind(*, take_screenshot, turn_back, steps, wait_timeout=10.0,
           tolerance=0.001, poll_interval=0.5,
           sleep=time.sleep, monotonic=time.monotonic):
    """Step back up to `steps` pages; return pages actually moved.

    Lets a canary capture a few pages even when the target opens
    at its end (e.g. Kindle synced to the last page). Capturing
    forward the same number of pages lands back at the start
    position. Stops early if the page stops changing (start).
    """
    moved = 0
    for _ in range(steps):
        before = _load(take_screenshot())
        turn_back()
        deadline = monotonic() + wait_timeout
        changed = False
        while True:
            if not is_near_identical(before, _load(take_screenshot()),
                                     tolerance=tolerance):
                changed = True
                break
            if monotonic() >= deadline:
                break
            sleep(poll_interval)
        if not changed:
            break
        moved += 1
    return moved

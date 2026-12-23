"""The capture loop, kept free of browser code for testability.

The caller injects take_screenshot() (returns PNG bytes of the
visible viewport) and turn_page(). The loop saves page 1, then
repeatedly advances and waits until the viewport differs from the
last saved screenshot. It stops cleanly when the page stays
near-identical after advancing, waiting and one retry, or stops
at the safety cap and reports that distinctly.
"""

import time
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from PIL import Image

from .imagediff import DEFAULT_TOLERANCE, is_near_identical
from .naming import find_pages, page_filename


@dataclass(frozen=True)
class CaptureConfig:
    max_pages: int = 200
    wait_timeout: float = 10.0
    poll_interval: float = 0.5
    tolerance: float = DEFAULT_TOLERANCE
    retries: int = 1


@dataclass(frozen=True)
class CaptureResult:
    status: str  # "clean" (end reached) or "cap" (safety cap hit)
    pages_saved: int


class OutputNotEmptyError(RuntimeError):
    """The output folder already holds page files; refusing to overwrite."""


def _load(png_bytes):
    image = Image.open(BytesIO(png_bytes))
    image.load()
    return image.convert("RGB")


def _save(out_dir, number, png_bytes):
    (Path(out_dir) / page_filename(number)).write_bytes(png_bytes)


def run_capture(*, take_screenshot, turn_page, out_dir,
                config=CaptureConfig(), sleep=time.sleep,
                monotonic=time.monotonic):
    """Run the loop and return a CaptureResult."""
    if config.max_pages < 1:
        raise ValueError(f"max_pages must be at least 1, got {config.max_pages}")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    existing = find_pages(out_dir)
    if existing:
        raise OutputNotEmptyError(
            f"{out_dir} already contains {len(existing)} page file(s); "
            "refusing to overwrite them. Clear the folder or pick another."
        )

    first = take_screenshot()
    _save(out_dir, 1, first)
    saved = 1
    last_image = _load(first)

    while saved < config.max_pages:
        changed = _advance_until_changed(
            take_screenshot=take_screenshot, turn_page=turn_page,
            last_image=last_image, config=config,
            sleep=sleep, monotonic=monotonic,
        )
        if changed is None:
            return CaptureResult(status="clean", pages_saved=saved)
        raw, last_image = changed
        saved += 1
        _save(out_dir, saved, raw)

    return CaptureResult(status="cap", pages_saved=saved)


def _advance_until_changed(*, take_screenshot, turn_page, last_image,
                           config, sleep, monotonic):
    """Advance and poll for a changed viewport; retry once if unchanged."""
    for _attempt in range(config.retries + 1):
        turn_page()
        deadline = monotonic() + config.wait_timeout
        while True:
            raw = take_screenshot()
            image = _load(raw)
            if not is_near_identical(last_image, image,
                                     tolerance=config.tolerance):
                return raw, image
            if monotonic() >= deadline:
                break
            sleep(config.poll_interval)
    return None

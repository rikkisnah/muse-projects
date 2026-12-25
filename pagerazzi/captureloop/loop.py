"""The capture loop, kept free of browser code for testability.

The caller injects take_screenshot() (returns PNG bytes of the
visible viewport) and turn_page(). The loop saves page 1, then
repeatedly advances and waits until the viewport differs from the
last saved screenshot. It stops cleanly when the page stays
near-identical after advancing, waiting and one retry, or stops
at the safety cap and reports that distinctly.
"""

import math
import time
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from .imagediff import DEFAULT_TOLERANCE, is_near_identical
from .naming import find_pages, page_filename

BLANK_INK = 0.0015


def _ink_ratio(image):
    """Share of non-white pixels in the content area (spinner check)."""
    small = np.asarray(image.convert("L").resize((320, 225)))
    return float((small[18:205, 25:295] < 200).mean())


@dataclass(frozen=True)
class CaptureConfig:
    max_pages: int = 200
    wait_timeout: float = 10.0
    poll_interval: float = 0.25
    tolerance: float = DEFAULT_TOLERANCE
    retries: int = 1  # legacy; superseded by max_turn_attempts
    # Per-turn wait. Live Kindle runs measured a near-constant
    # 10.5s/page under the old single long wait: the first turn
    # per page appears to be swallowed, so each advance now gets
    # several short attempts instead of one long one.
    turn_timeout: float | None = None
    max_turn_attempts: int = 6
    settle_timeout: float = 2.0


@dataclass(frozen=True)
class CaptureResult:
    status: str  # "clean" (end reached) or "cap" (safety cap hit)
    pages_saved: int
    stats: dict = field(default_factory=dict)


def estimate_cap(total_pages):
    """Safety cap sized to the book, never a silent truncation.

    Screenshots run ~1.45x the printed page count in the
    observed two-column viewport; 2x + 100 leaves generous
    headroom while still stopping a runaway loop. The clean
    stop, not this cap, is the normal terminator.
    """
    if not total_pages or total_pages <= 0:
        return 1000
    return max(600, math.ceil(total_pages * 2) + 100)


def _turn_timeout(config):
    if config.turn_timeout is not None:
        return config.turn_timeout
    return min(2.5, config.wait_timeout)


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

    started = monotonic()
    counters = [0, 0]  # turns, polls
    first = take_screenshot()
    counters[1] += 1
    _save(out_dir, 1, first)
    saved = 1
    last_image = _load(first)

    def stats():
        return {"turns": counters[0], "polls": counters[1],
                "elapsed": round(monotonic() - started, 3)}

    while saved < config.max_pages:
        changed = _advance_until_changed(
            take_screenshot=take_screenshot, turn_page=turn_page,
            last_image=last_image, config=config,
            sleep=sleep, monotonic=monotonic, counters=counters,
        )
        if changed is None:
            return CaptureResult(status="clean", pages_saved=saved,
                                   stats=stats())
        raw, last_image = changed
        saved += 1
        _save(out_dir, saved, raw)

    return CaptureResult(status="cap", pages_saved=saved, stats=stats())


def rewind_to_start(*, take_screenshot, turn_back, config=CaptureConfig(),
                    max_turns=2000, sleep=time.sleep,
                    monotonic=time.monotonic):
    """Turn back until the viewport stops changing; return pages moved.

    Lets a capture start from the beginning of the book even
    when the reader opens at a synced mid-book position.
    """
    counters = [0, 0]
    last_image = _load(take_screenshot())
    moved = 0
    while moved < max_turns:
        changed = _advance_until_changed(
            take_screenshot=take_screenshot, turn_page=turn_back,
            last_image=last_image, config=config,
            sleep=sleep, monotonic=monotonic, counters=counters,
        )
        if changed is None:
            break
        _, last_image = changed
        moved += 1
    return moved


def _advance_until_changed(*, take_screenshot, turn_page, last_image,
                           config, sleep, monotonic, counters=None):
    """Advance and poll for a changed, settled viewport.

    Each turn gets a short wait; several turns are tried before
    declaring the end. A changed frame must then hold still
    for one poll (animation settled) before it is returned.
    """
    if counters is None:
        counters = [0, 0]
    turn_timeout = _turn_timeout(config)
    # A near-blank frame after a turn is the reader's loading
    # spinner, not a page: keep polling (no extra turns) until
    # real content arrives or this deadline accepts it as a
    # genuinely blank page.
    loading_deadline = monotonic() + max(config.wait_timeout, 10.0)
    for _attempt in range(config.max_turn_attempts):
        turn_page()
        counters[0] += 1
        deadline = monotonic() + turn_timeout
        while True:
            raw = take_screenshot()
            counters[1] += 1
            image = _load(raw)
            if not is_near_identical(last_image, image,
                                     tolerance=config.tolerance):
                if (_ink_ratio(image) < BLANK_INK
                        and monotonic() < loading_deadline):
                    sleep(config.poll_interval)
                    continue
                settle_deadline = monotonic() + config.settle_timeout
                while monotonic() < settle_deadline:
                    sleep(config.poll_interval)
                    raw2 = take_screenshot()
                    counters[1] += 1
                    image2 = _load(raw2)
                    if is_near_identical(image, image2,
                                         tolerance=config.tolerance):
                        return raw2, image2
                    raw, image = raw2, image2
                return raw, image
            if monotonic() >= deadline:
                break
            sleep(config.poll_interval)
    return None

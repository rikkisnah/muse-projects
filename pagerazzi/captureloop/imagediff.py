"""Compare two viewport screenshots.

A pixel counts as differing when any colour channel moves by more
than a small epsilon, so rendering noise does not count as change.
The capture loop treats two screenshots as the same page when the
differing share stays within tolerance (default 0.1%), which keeps
clocks, cursors and spinners from looking like a new page.
"""

import numpy as np

DEFAULT_TOLERANCE = 0.001
CHANNEL_EPSILON = 8


def differing_pixel_ratio(first, second, *, channel_epsilon=CHANNEL_EPSILON):
    """Return the share of pixels (0.0-1.0) that differ between two images."""
    if first.size != second.size:
        return 1.0
    a = np.asarray(first.convert("RGB"), dtype=np.int16)
    b = np.asarray(second.convert("RGB"), dtype=np.int16)
    differing = np.any(np.abs(a - b) > channel_epsilon, axis=2)
    return float(differing.mean())


def is_near_identical(first, second, *, tolerance=DEFAULT_TOLERANCE):
    """True when the differing share is at or below tolerance."""
    return differing_pixel_ratio(first, second) <= tolerance

"""Reader-footer completeness checks for a finished capture.

Kindle Cloud Reader footers carry either a printed page
("Page 139 of 358 - 34%") or a location ("Location 4,210 of
8,449"). Parsed in order across a run, they prove the capture
started at the beginning, advanced monotonically, and reached
the real end -- the evidence that a book is complete rather
than truncated by a safety cap or a mid-book start.
"""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Footer:
    current: int
    total: int
    percent: int | None
    kind: str  # "page" or "location"


_PAGE = re.compile(r"Page\s+([\d,]+)\s+of\s+([\d,]+)", re.IGNORECASE)
_LOCATION = re.compile(r"Location\s+([\d,]+)\s+of\s+([\d,]+)", re.IGNORECASE)
_PERCENT = re.compile(r"(\d+)\s*%")


def _int(text):
    return int(text.replace(",", ""))


def parse_footer(text):
    """Parse one footer line; return a Footer or None."""
    if not text:
        return None
    match = _PAGE.search(text)
    kind = "page"
    if match is None:
        match = _LOCATION.search(text)
        kind = "location"
    if match is None:
        return None
    pct = _PERCENT.search(text)
    return Footer(current=_int(match.group(1)), total=_int(match.group(2)),
                  percent=int(pct.group(1)) if pct else None, kind=kind)


def _fraction(footer):
    if footer.percent is not None:
        return footer.percent / 100.0
    return footer.current / footer.total if footer.total else 0.0


def check_locations(samples):
    """Return completeness issues for footers in capture order.

    An empty list means: starts at the beginning, never goes
    backwards, no suspicious printed-page gaps, and ends at
    the book's total. Printed-page jumps of 2 are normal in
    two-column view (one viewport covers ~1.4 printed pages);
    jumps beyond 3 are flagged as gaps.
    """
    samples = [s for s in samples if s is not None]
    # Drop OCR digit-loss outliers: a footer whose printed percent
    # flatly disagrees with its current/total was misread (for
    # example location 1660 read as 160 while showing 50%).
    samples = [s for s in samples if s.percent is None or
               abs(s.current - s.percent / 100.0 * s.total)
               <= max(40, 0.04 * s.total)]
    if not samples:
        return ["no footer locations read"]
    issues = []
    first, last = samples[0], samples[-1]
    if _fraction(first) > 0.02:
        issues.append(
            f"does not start at the beginning (first footer "
            f"{first.current} of {first.total})")
    for prev, cur in zip(samples, samples[1:]):
        if cur.current < prev.current:
            issues.append(
                f"location decreases ({prev.current} -> {cur.current})")
        if cur.kind == "page" and cur.current - prev.current > 3:
            issues.append(
                f"gap: printed page jumps {prev.current} -> {cur.current}")
    # Locations name the START of the final viewport, so a
    # complete book legitimately ends at ~97-99% by location;
    # printed pages must reach the last page (or the one before
    # it, which the same viewport still shows).
    if last.kind == "page":
        complete = last.current >= last.total - 1
    else:
        complete = _fraction(last) >= 0.97
    if not complete:
        issues.append(
            f"incomplete: ends at {last.current} of {last.total}")
    return issues

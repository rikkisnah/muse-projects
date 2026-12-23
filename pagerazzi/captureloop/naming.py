"""Screenshot file naming and page ordering.

Pages are saved as page-001.png, page-002.png, ... Ordering is always
by the number in the name, never by string sort, so page-1000.png
still follows page-999.png.
"""

import re
from pathlib import Path

PAGE_PATTERN = re.compile(r"^page-(\d+)\.png$")


def page_filename(number):
    """Return the file name for a 1-based page number."""
    if number < 1:
        raise ValueError(f"page numbers start at 1, got {number}")
    return f"page-{number:03d}.png"


def page_number(path):
    """Return the page number encoded in a path, or None if not a page file."""
    match = PAGE_PATTERN.match(Path(path).name)
    return int(match.group(1)) if match else None


def sorted_page_paths(paths):
    """Return the page files among paths, ordered by page number."""
    numbered = [(page_number(p), Path(p)) for p in paths]
    pages = [(n, p) for n, p in numbered if n is not None]
    return [p for _, p in sorted(pages, key=lambda item: item[0])]


def find_pages(directory):
    """Return all page files in a directory, ordered by page number."""
    directory = Path(directory)
    if not directory.is_dir():
        return []
    return sorted_page_paths(directory.iterdir())

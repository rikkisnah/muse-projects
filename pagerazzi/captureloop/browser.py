"""Playwright/Chrome glue for the capture loop.

Chrome is launched with a dedicated profile folder owned by this
tool (default chrome-profile/). Current Chrome refuses automation
on the default profile, and that profile is locked while Chrome
runs, so the user signs in once by hand in the dedicated profile
and later runs reuse it. The installed Google Chrome is used
(channel="chrome"), so no browser download is needed.
"""

from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import sync_playwright

from . import pageturn

DEFAULT_VIEWPORT = {"width": 1280, "height": 900}


class BrowserSession:
    """Screenshot/turn callables expected by captureloop.loop."""

    def __init__(self, page):
        self.page = page

    def goto(self, url):
        self.page.goto(url, wait_until="load", timeout=60_000)
        # Per-site preparation (e.g. Kindle sync dialog); no-op
        # on sites that do not show one.
        pageturn.dismiss_sync_dialog(self.page)

    def dismiss_dialogs(self, timeout_ms=5000):
        return pageturn.dismiss_sync_dialog(self.page, timeout_ms=timeout_ms)

    def screenshot(self):
        pageturn.dismiss_if_present(self.page)
        # Visible viewport only (Playwright default is full_page=False).
        return self.page.screenshot()

    def turn(self):
        pageturn.turn_page(self.page)

    def turn_back(self):
        pageturn.turn_back(self.page)


@contextmanager
def open_browser(*, profile_dir, headless=False, viewport=None):
    """Launch Chrome with the dedicated profile and yield a session."""
    profile_dir = Path(profile_dir)
    profile_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        context = playwright.chromium.launch_persistent_context(
            str(profile_dir),
            channel="chrome",
            headless=headless,
            viewport=viewport or DEFAULT_VIEWPORT,
            # Playwright's default is sandbox off (--no-sandbox),
            # which Chrome greets with an "unsupported flag" banner.
            chromium_sandbox=True,
        )
        try:
            page = context.pages[0] if context.pages else context.new_page()
            yield BrowserSession(page)
        finally:
            context.close()


def init_profile(url, *, profile_dir):
    """Open the URL for a one-time manual sign-in, then close.

    The browser stays open until the user presses Enter here, so
    the sign-in lands in the dedicated profile for later runs.
    """
    with open_browser(profile_dir=profile_dir) as session:
        session.goto(url)
        print("Chrome is open with the dedicated profile.")
        print("Sign in in that window, then press Enter here to close it.")
        input()

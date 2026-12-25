"""The per-site step: how to advance to the next page.

Everything site-specific lives in this one place so the capture
loop stays generic. The default presses Right Arrow, which turns
the page in Kindle Cloud Reader and in the bundled test page.

A site may also provide an explicit end check (for example an
end-of-chapter marker). There is none by default and the generic
loop must not depend on one; it stops when the page stops
changing. To add one, implement end_marker_present() for that
site next to its turn_page().
"""


def dismiss_sync_dialog(page, *, timeout_ms=5000):
    """Dismiss Kindle's 'most recent page' sync dialog if present.

    Kindle Cloud Reader can open with a modal offering to jump
    to the most recent page read on another device. It blocks
    page turns, so answer 'No' (stay here) before capturing.
    After clicking, wait for the dialog to leave the viewport:
    its fade-out otherwise looks like page changes and pollutes
    the first screenshots (observed on the live Kindle run).
    Returns True when a dialog was dismissed. Sites without the
    dialog simply time out and capture proceeds.
    """
    button = page.get_by_role("button", name="No", exact=True)
    try:
        button.wait_for(state="visible", timeout=timeout_ms)
        button.click()
    except Exception:  # noqa: BLE001 - no dialog is the normal case
        return False
    try:
        button.wait_for(state="hidden", timeout=timeout_ms)
    except Exception:  # noqa: BLE001 - clicked; fade wait is best effort
        pass
    return True


def dismiss_if_present(page):
    """Dismiss the sync dialog only if it is already visible.

    Cheap enough to call before every screenshot: rewinding to
    the start makes Kindle show the dialog again mid-capture,
    where it silently blocks every page turn.
    """
    try:
        button = page.get_by_role("button", name="No", exact=True)
        if not button.is_visible():
            return False
        button.click()
        try:
            button.wait_for(state="hidden", timeout=2000)
        except Exception:  # noqa: BLE001 - clicked; fade wait best effort
            pass
        return True
    except Exception:  # noqa: BLE001 - sites without the dialog
        return False


def turn_page(page):
    """Advance the Playwright page by one page."""
    page.keyboard.press("ArrowRight")


def turn_back(page):
    """Go back one page (canary rewind; Left Arrow on Kindle)."""
    page.keyboard.press("ArrowLeft")


def end_marker_present(page):
    """Optional per-site end-of-content check. Default: none."""
    return False

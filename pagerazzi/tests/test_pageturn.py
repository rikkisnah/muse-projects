from captureloop.pageturn import (dismiss_sync_dialog,
                                  end_marker_present, turn_page)


class FakeKeyboard:
    def __init__(self):
        self.pressed = []

    def press(self, key):
        self.pressed.append(key)


class FakeLocator:
    def __init__(self, visible):
        self.visible = visible
        self.clicked = False
        self.waits = []

    def wait_for(self, *, state, timeout):
        self.waits.append(state)
        if state == "visible" and not self.visible:
            raise TimeoutError("not visible")
        if state == "hidden" and self.visible and not self.clicked:
            raise TimeoutError("still visible")

    def click(self):
        self.clicked = True


class FakePage:
    def __init__(self, locator):
        self.keyboard = FakeKeyboard()
        self.locator = locator
        self.role_queries = []

    def get_by_role(self, role, *, name, exact):
        self.role_queries.append((role, name, exact))
        return self.locator


def test_turn_page_presses_right_arrow():
    page = FakePage(FakeLocator(visible=False))
    turn_page(page)
    assert page.keyboard.pressed == ["ArrowRight"]


def test_dismiss_sync_dialog_clicks_no_when_visible():
    locator = FakeLocator(visible=True)
    page = FakePage(locator)
    assert dismiss_sync_dialog(page) is True
    assert locator.clicked
    assert locator.waits == ["visible", "hidden"]
    assert page.role_queries == [("button", "No", True)]


def test_dismiss_sync_dialog_is_noop_when_absent():
    locator = FakeLocator(visible=False)
    page = FakePage(locator)
    assert dismiss_sync_dialog(page) is False
    assert not locator.clicked


def test_no_end_marker_by_default():
    assert end_marker_present(FakePage(FakeLocator(visible=False))) is False

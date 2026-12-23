from captureloop import browser


class FakeContext:
    def __init__(self, page):
        self.pages = [page]
        self.closed = False

    def close(self):
        self.closed = True


class FakeChromium:
    def __init__(self, context):
        self.context = context
        self.launch_kwargs = None

    def launch_persistent_context(self, user_data_dir, **kwargs):
        self.launch_kwargs = kwargs
        return self.context


class FakePlaywrightFactory:
    def __init__(self, playwright):
        self.playwright = playwright

    def __enter__(self):
        return self.playwright

    def __exit__(self, *exc):
        return False


class FakePlaywright:
    def __init__(self, chromium):
        self.chromium = chromium


def test_open_browser_enables_chromium_sandbox(monkeypatch, tmp_path):
    # Playwright's default (chromium_sandbox=False) launches Chrome
    # with --no-sandbox, which Chrome flags with an "unsupported
    # command-line flag" banner. The sandbox must stay on.
    context = FakeContext(page=object())
    chromium = FakeChromium(context)
    monkeypatch.setattr(
        browser, "sync_playwright",
        lambda: FakePlaywrightFactory(FakePlaywright(chromium)))

    with browser.open_browser(profile_dir=tmp_path / "profile"):
        pass

    assert chromium.launch_kwargs["chromium_sandbox"] is True
    assert context.closed

from captureloop.completeness import (Footer, check_locations,
                                      parse_footer)


def test_parse_printed_page_footer():
    f = parse_footer("1 minute left in chapter Page 139 of 358 • 34%")
    assert f == Footer(current=139, total=358, percent=34, kind="page")


def test_parse_location_footer():
    f = parse_footer("Location 4,210 of 8,449 • 49%")
    assert f == Footer(current=4210, total=8449, percent=49, kind="location")


def test_parse_garbage_returns_none():
    assert parse_footer("just some text") is None


def test_complete_run_has_no_issues():
    samples = [Footer(1, 10, 0, "page"), Footer(2, 10, 10, "page"),
               Footer(4, 10, 33, "page"), Footer(6, 10, 55, "page"),
               Footer(8, 10, 77, "page"), Footer(10, 10, 100, "page")]
    assert check_locations(samples) == []


def test_incomplete_and_gap_flagged():
    samples = [Footer(1, 10, 0, "page"), Footer(6, 10, 55, "page"),
               Footer(8, 10, 77, "page")]
    issues = check_locations(samples)
    assert any("gap" in i for i in issues)
    assert any("incomplete" in i for i in issues)


def test_location_end_and_ocr_digit_drop_tolerated():
    # Final viewport starts before the last location (98% shown),
    # and one footer lost a digit to OCR (1660 read as 160, but
    # its 50% gives it away): neither means the book is incomplete.
    samples = [Footer(1, 3441, 0, "location"),
               Footer(1641, 3441, 49, "location"),
               Footer(160, 3441, 50, "location"),
               Footer(1677, 3441, 50, "location"),
               Footer(3355, 3441, 98, "location")]
    assert check_locations(samples) == []


def test_not_at_beginning_flagged():
    samples = [Footer(140, 358, 39, "page"), Footer(358, 358, 100, "page")]
    assert any("beginning" in i for i in check_locations(samples))

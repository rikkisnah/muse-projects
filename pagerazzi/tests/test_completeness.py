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


def test_location_front_matter_then_page_series():
    # Kindle shows Location footers on the cover/front screens,
    # then printed Page footers from page 1. Mixing the two kinds'
    # raw counters (location 2 -> page 1) is not a decrease.
    samples = [Footer(1, 26345, 0, "location"),
               Footer(2, 26345, 0, "location"),
               Footer(1, 10, 0, "page"), Footer(2, 10, 10, "page"),
               Footer(4, 10, 33, "page"), Footer(6, 10, 55, "page"),
               Footer(8, 10, 77, "page"), Footer(10, 10, 100, "page")]
    assert check_locations(samples) == []


def test_page_straggler_then_location_series():
    samples = [Footer(1, 10, 0, "page"),
               Footer(1, 3441, 0, "location"),
               Footer(1700, 3441, 50, "location"),
               Footer(3355, 3441, 98, "location")]
    assert check_locations(samples) == []


def test_first_printed_page_with_front_matter_percent():
    # Front matter used Location footers; printed page 1 already
    # shows 4% (percent counts everything before it). Page 1 of N
    # is the beginning regardless of that percent.
    samples = [Footer(2, 6032, 0, "location"),
               Footer(312, 6032, 4, "location"),
               Footer(1, 401, 4, "page"), Footer(2, 401, 5, "page"),
               Footer(3, 401, 5, "page"), Footer(401, 401, 100, "page")]
    issues = check_locations(samples)
    assert not any("beginning" in i for i in issues)
    assert not any("decreases" in i for i in issues)


def test_final_viewport_at_100_percent_is_complete():
    # Trailing blank printed pages never render: the last viewport
    # starts at 520 of 522 but Kindle reports 100%.
    samples = [Footer(1, 522, 0, "page"), Footer(2, 522, 0, "page"),
               Footer(4, 522, 1, "page"), Footer(519, 522, 100, "page"),
               Footer(520, 522, 100, "page")]
    issues = check_locations(samples)
    assert not any("incomplete" in i for i in issues)


def test_not_at_beginning_flagged():
    samples = [Footer(140, 358, 39, "page"), Footer(358, 358, 100, "page")]
    assert any("beginning" in i for i in check_locations(samples))

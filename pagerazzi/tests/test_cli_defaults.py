"""CLI defaults: every run output lives under output/ by default."""

import capture
import convert
import verify


def test_capture_default_out_is_output_screenshots():
    args = capture.build_parser().parse_args(["https://example.com"])
    assert args.out == "output/screenshots"


def test_convert_defaults_are_under_output():
    args = convert.build_parser().parse_args([])
    assert args.in_dir == "output/screenshots"
    assert args.pdf == "output/capture.pdf"
    assert args.md == "output/capture.md"
    assert args.force is False


def test_verify_defaults_are_under_output():
    args = verify.build_parser().parse_args([])
    assert args.in_dir == "output/screenshots"
    assert args.pdf == "output/capture.pdf"
    assert args.md == "output/capture.md"

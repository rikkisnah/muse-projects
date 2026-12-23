from PIL import Image

from captureloop.imagediff import differing_pixel_ratio, is_near_identical


def solid(colour, size=(100, 100)):
    return Image.new("RGB", size, colour)


def test_identical_images_have_zero_ratio():
    assert differing_pixel_ratio(solid((10, 20, 30)), solid((10, 20, 30))) == 0.0


def test_half_changed_image():
    first = solid((0, 0, 0))
    second = solid((0, 0, 0))
    for x in range(50):
        for y in range(100):
            second.putpixel((x, y), (255, 255, 255))
    assert differing_pixel_ratio(first, second) == 0.5


def test_single_pixel_is_within_default_tolerance():
    first = solid((0, 0, 0))
    second = solid((0, 0, 0))
    second.putpixel((0, 0), (255, 255, 255))
    assert differing_pixel_ratio(first, second) == 0.0001
    assert is_near_identical(first, second)


def test_large_change_is_not_near_identical():
    assert not is_near_identical(solid((0, 0, 0)), solid((255, 255, 255)))


def test_small_colour_noise_is_ignored():
    # Every channel moves by 5, under the epsilon of 8: no change.
    assert differing_pixel_ratio(solid((100, 100, 100)),
                                 solid((105, 95, 100))) == 0.0


def test_size_mismatch_counts_as_total_change():
    assert differing_pixel_ratio(solid((0, 0, 0), (10, 10)),
                                 solid((0, 0, 0), (20, 20))) == 1.0

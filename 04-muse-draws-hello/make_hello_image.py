#!/usr/bin/env python3
"""Make a 128 x 128 "Hello, world!" picture the AIPI Lite's screen can show.

The device's `display.draw_url` command takes a baseline (not progressive)
JPEG. One the same size as the screen looks best.

    python make_hello_image.py                  # writes hello.jpg
    python make_hello_image.py "Hi, Ada!" out.jpg
"""

import sys

from PIL import Image, ImageDraw, ImageFont

SIZE = 128                      # the AIPI Lite's screen, in pixels
BACKGROUND = (16, 24, 48)       # dark blue
TEXT = (255, 255, 255)
ACCENT = (255, 196, 0)          # yellow


def load_font(points):
    """A scalable font if this Pillow has one built in, else the tiny default."""
    try:
        return ImageFont.load_default(size=points)
    except TypeError:           # Pillow older than 10.1
        return ImageFont.load_default()


def make(text, path):
    image = Image.new("RGB", (SIZE, SIZE), BACKGROUND)
    draw = ImageDraw.Draw(image)

    # A sun in the corner, so it is obvious the picture arrived in colour.
    draw.ellipse((84, -20, 148, 44), fill=ACCENT)

    # One word per line, centred, in the largest size that fits.
    words = text.split()
    for points in range(34, 8, -2):
        font = load_font(points)
        boxes = [draw.textbbox((0, 0), word, font=font) for word in words]
        widest = max(right - left for left, top, right, bottom in boxes)
        line = max(bottom for left, top, right, bottom in boxes) + 4
        if widest <= SIZE - 12 and line * len(words) <= SIZE - 40:
            break
    y = 40 + (SIZE - 40 - line * len(words)) // 2
    for word, (left, top, right, bottom) in zip(words, boxes):
        draw.text(((SIZE - (right - left)) // 2 - left, y), word, font=font, fill=TEXT)
        y += line

    # progressive=False is the important part: the device cannot decode
    # progressive JPEGs.
    image.save(path, "JPEG", quality=90, progressive=False, optimize=False)
    print(f"Wrote {path} ({SIZE} x {SIZE}, baseline JPEG)")


if __name__ == "__main__":
    make(sys.argv[1] if len(sys.argv) > 1 else "Hello, world!",
         sys.argv[2] if len(sys.argv) > 2 else "hello.jpg")

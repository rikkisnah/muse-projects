#!/usr/bin/env python3
"""Show "Hello, <name>!" on the screen of an AIPI Lite / Lite EVO.

Needs the firmware built from this folder's patch (see README.md): it adds
the `>hello` console command this script sends.

    python say_hello.py            # Hello, world!
    python say_hello.py Ada        # Hello, Ada!
"""

import sys
import time

import serial
from serial.tools import list_ports

ESPRESSIF_VID = 0x303A
BAUD = 115200
NAME_MAX = 40   # MUSE_HELLO_NAME_MAX in the firmware


def find_port():
    ports = [p.device for p in list_ports.comports() if p.vid == ESPRESSIF_VID]
    if not ports:
        sys.exit("No device found on USB. Use a cable that carries data, and "
                 "close anything else using the port.")
    return ports[0]


def open_link(port):
    """Open the port without restarting the device (see 01-hello-world)."""
    link = serial.Serial(port, BAUD, timeout=0.2)
    try:
        import termios
        attrs = termios.tcgetattr(link.fd)
        attrs[2] &= ~termios.HUPCL
        termios.tcsetattr(link.fd, termios.TCSANOW, attrs)
    except (ImportError, AttributeError, OSError):
        pass
    return link


def main():
    name = " ".join(sys.argv[1:])
    if len(name) > NAME_MAX or "\n" in name:
        sys.exit(f"The name must be one line of at most {NAME_MAX} characters.")

    link = open_link(find_port())
    try:
        link.reset_input_buffer()
        link.write(f">hello={name}\n".encode() if name else b">hello\n")
        deadline = time.monotonic() + 3
        pending = b""
        while time.monotonic() < deadline:
            pending += link.read(4096)
            if b"@hello ok" in pending:
                print(f"The screen now says: Hello, {name or 'world'}!")
                return
    finally:
        link.close()
    sys.exit("The device did not answer `>hello`. It is probably running the "
             "standard firmware; build and flash the one in this folder.")


if __name__ == "__main__":
    main()

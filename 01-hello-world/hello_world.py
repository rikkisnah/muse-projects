#!/usr/bin/env python3
"""Hello world for the AIPI Lite / Lite EVO running the Muse Gadgets firmware.

Finds the device on USB, asks it for its status over the serial console and
prints a short summary. Read-only: nothing on the device is changed.

    python hello_world.py                 # auto-detect the port, ask once
    python hello_world.py --watch 30      # keep asking for 30 seconds
    python hello_world.py --json          # print the full reply
    python hello_world.py --port /dev/cu.usbmodem101
"""

import argparse
import json
import sys
import time

import serial
from serial.tools import list_ports

ESPRESSIF_VID = 0x303A  # the ESP32-S3's built-in "USB JTAG/serial debug unit"
BAUD = 115200
REPLY_TIMEOUT_S = 5.0
SECRET_KEYS = ("token", "key", "secret", "password", "ssid")


def find_port():
    """Return the serial port of the first Espressif USB device."""
    ports = [p.device for p in list_ports.comports() if p.vid == ESPRESSIF_VID]
    if not ports:
        sys.exit("No device found on USB. Use a cable that carries data, and "
                 "close anything else using the port (browser installer tab, "
                 "serial monitor).")
    return ports[0]


def open_link(port):
    """Open the serial port in a way that does not restart the device.

    The board's reset circuit is wired to the serial control lines (DTR and
    RTS). Two things matter: leave both lines at pyserial's defaults when
    opening, and stop the operating system from dropping DTR when the port is
    closed (the HUPCL flag), because that drop is what restarts the chip.
    """
    link = serial.Serial(port, BAUD, timeout=0.2)
    try:
        import termios
        attrs = termios.tcgetattr(link.fd)
        attrs[2] &= ~termios.HUPCL
        termios.tcsetattr(link.fd, termios.TCSANOW, attrs)
    except (ImportError, AttributeError, OSError):
        pass  # Windows has no termios; the device may restart on close there
    return link


def ask_status(link):
    """Send `>status` and return the parsed `@status {...}` reply, or None.

    The same port also carries the firmware's log, so every line that is not
    the reply is skipped.
    """
    link.reset_input_buffer()
    link.write(b">status\n")
    deadline = time.time() + REPLY_TIMEOUT_S
    pending = b""
    while time.time() < deadline:
        pending += link.read(4096)
        *lines, pending = pending.split(b"\n")
        for raw in lines:
            line = raw.decode("utf-8", "replace").strip()
            if line.startswith("@status "):
                return json.loads(line[len("@status "):])
    return None


def redact(value, key=""):
    """Replace anything that looks like a credential or network name."""
    if isinstance(value, dict):
        return {k: redact(v, k) for k, v in value.items()}
    if isinstance(value, str) and value and any(s in key.lower() for s in SECRET_KEYS):
        return "<redacted>"
    return value


def summary(status):
    """One line describing the parts of the status most people care about."""
    device = status.get("device", {})
    wifi = device.get("wifi", {})
    return (f"battery {device.get('battery', '?')}%  "
            f"wifi {wifi.get('state', '?')}  "
            f"paired {'yes' if device.get('link', {}).get('paired') else 'no'}  "
            f"muse {device.get('hatch', {}).get('state', '?')}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", help="serial port (default: auto-detect)")
    parser.add_argument("--watch", type=float, default=0, metavar="SECONDS",
                        help="keep asking every 3 seconds for this long")
    parser.add_argument("--json", action="store_true",
                        help="print the full status reply")
    args = parser.parse_args()

    port = args.port or find_port()
    link = open_link(port)
    try:
        status = ask_status(link)
        if status is None:
            sys.exit(f"{port} is open but did not answer `>status`. "
                     "Is it running the Muse firmware?")

        device = status.get("device", {})
        print(f"Hello, world! I am {device.get('name', 'a Muse gadget')}, "
              f"an {status.get('board', 'unknown board')} "
              f"on firmware {device.get('fw', '?')}.")
        print(f"  {summary(status)}")
        if args.json:
            print(json.dumps(redact(status), indent=2))

        started = time.time()
        while time.time() - started < args.watch:
            time.sleep(3)
            status = ask_status(link)
            if status:
                print(f"  +{time.time() - started:3.0f}s  {summary(status)}")
    finally:
        link.close()


if __name__ == "__main__":
    main()

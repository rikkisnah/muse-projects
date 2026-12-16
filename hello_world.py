#!/usr/bin/env python3
"""Hello world for the AIPI Lite EVO running the Muse Gadgets firmware.

Finds the device on USB, sends the firmware's `>status` console command and
prints what the device says about itself. Read-only: nothing is written to
the device.

Usage:
    pip install -r requirements.txt
    python hello_world.py            # auto-detect the port
    python hello_world.py /dev/cu.usbmodem101
"""

import json
import sys
import time

import serial
from serial.tools import list_ports

ESPRESSIF_VID = 0x303A  # "USB JTAG/serial debug unit" on the ESP32-S3
BAUD = 115200
TIMEOUT_S = 5.0
SECRET_KEYS = ("token", "key", "secret", "password")


def find_port():
    ports = [p.device for p in list_ports.comports() if p.vid == ESPRESSIF_VID]
    if not ports:
        sys.exit("No AIPI device found on USB. Check the cable (it must carry "
                 "data) and that no other app, such as a browser flasher tab, "
                 "holds the port.")
    return ports[0]


def get_status(port):
    """Send `>status` and return the parsed `@status {...}` reply."""
    link = serial.Serial()
    link.port = port
    link.baudrate = BAUD
    link.timeout = 0.2
    link.dtr = False  # leave the control lines alone so the board is not reset
    link.rts = False
    link.open()
    try:
        link.reset_input_buffer()
        link.write(b">status\n")
        deadline = time.time() + TIMEOUT_S
        pending = b""
        while time.time() < deadline:
            pending += link.read(4096)
            *lines, pending = pending.split(b"\n")
            for raw in lines:
                line = raw.decode("utf-8", "replace").strip()
                if line.startswith("@status "):
                    return json.loads(line[len("@status "):])
    finally:
        link.close()
    sys.exit(f"{port} is open but did not answer `>status` within "
             f"{TIMEOUT_S:.0f}s. Is it running the Muse firmware?")


def redact(value, key=""):
    """Hide anything that looks like a credential before printing."""
    if isinstance(value, dict):
        return {k: redact(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v, key) for v in value]
    if isinstance(value, str) and any(s in key.lower() for s in SECRET_KEYS):
        return "<redacted>"
    return value


def main():
    port = sys.argv[1] if len(sys.argv) > 1 else find_port()
    status = get_status(port)
    print(f"Hello, world! {status.get('board', 'Device')} answered on {port}")
    print(json.dumps(redact(status), indent=2))


if __name__ == "__main__":
    main()

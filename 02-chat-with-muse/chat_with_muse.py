#!/usr/bin/env python3
"""Type a message to your Muse through an AIPI Lite / Lite EVO on USB.

The device posts the text to Muse as a typed turn and streams the reply back
over its serial console, so this computer needs no token and no network setup.

    python chat_with_muse.py                       # asks Muse to say hello
    python chat_with_muse.py "What is 6 times 7?"
    python chat_with_muse.py --face happy          # only change the face
"""

import argparse
import json
import sys
import time

import serial
from serial.tools import list_ports

ESPRESSIF_VID = 0x303A
BAUD = 115200
MAX_MESSAGE_BYTES = 480   # one console line; longer text needs ">chat+=" pieces
ACK_S = 3                 # the device confirms it has the line
SENT_S = 90               # ... and that Muse has it (includes connecting)
REPLY_S = 5 * 60          # how long to wait for the reply to finish
FACES = ("idle", "listening", "thinking", "speaking", "error", "happy")
DEFAULT_MESSAGE = "Reply with exactly these two words and nothing else: Hello, world!"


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


def chat_frames(link):
    """Yield every `@chat {json}` line from the device as a dict, forever.

    The port also carries the firmware's log, so other lines are skipped.
    Yields None when nothing arrived, so the caller can check its deadline.
    """
    pending = b""
    while True:
        chunk = link.read(4096)
        if not chunk:
            yield None
            continue
        pending += chunk
        *lines, pending = pending.split(b"\n")
        for raw in lines:
            line = raw.decode("utf-8", "replace").strip()
            at = line.find("@chat {")
            if at >= 0:
                try:
                    yield json.loads(line[at + len("@chat "):])
                except ValueError:
                    pass  # a garbled line: ignore it


def wait_for(stream, wanted, seconds):
    """Return the next chat frame of type `wanted`; stop on an error frame."""
    deadline = time.monotonic() + seconds
    for frame in stream:
        if frame is None:
            if time.monotonic() > deadline:
                sys.exit(f"\nNo '{wanted}' from the device within {seconds}s. Is "
                         "Muse connected? Run 01-hello-world to check.")
        elif frame.get("type") == "error":
            sys.exit(f"\nMuse said: {frame.get('text', 'error')}")
        elif frame.get("type") == wanted:
            return frame


def escape(data):
    """Newlines and tabs would end the console line early, so spell them out."""
    return (data.replace(b"\\", b"\\\\").replace(b"\n", b"\\n")
                .replace(b"\r", b"\\r").replace(b"\t", b"\\t"))


def chat(link, message):
    """Send `message` to Muse and return the reply, printing it as it arrives."""
    data = message.encode("utf-8")
    if len(data) > MAX_MESSAGE_BYTES:
        sys.exit(f"Message too long ({len(data)} bytes, limit {MAX_MESSAGE_BYTES}).")

    link.reset_input_buffer()
    stream = chat_frames(link)   # one reader for the whole turn, so no line is lost
    link.write(b">chat=" + escape(data) + b"\n")
    wait_for(stream, "ack", ACK_S)
    wait_for(stream, "sent", SENT_S)

    streamed, final = [], []
    deadline = time.monotonic() + REPLY_S
    for frame in stream:
        if frame is None:
            if time.monotonic() > deadline:
                sys.exit("\nThe reply stopped coming.")
            continue
        kind = frame.get("type")
        if kind == "text":            # a piece of the reply, as Muse writes it
            streamed.append(frame.get("text", ""))
            print(frame.get("text", ""), end="", flush=True)
        elif kind == "final":         # the whole reply, sent if pieces were lost
            final.append(frame.get("text", ""))
        elif kind == "error":
            sys.exit(f"\nMuse said: {frame.get('text', 'error')}")
        elif kind == "done":
            print()
            return "".join(final or streamed)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("message", nargs="*", help="what to say to Muse")
    parser.add_argument("--face", choices=FACES,
                        help="show this face on the screen and stop")
    parser.add_argument("--port", help="serial port (default: auto-detect)")
    args = parser.parse_args()

    link = open_link(args.port or find_port())
    try:
        if args.face:
            link.write(f">face={args.face}\n".encode())
            print(f"Face set to {args.face}.")
            return
        message = " ".join(args.message) or DEFAULT_MESSAGE
        print(f"You:  {message}")
        print("Muse: ", end="", flush=True)
        chat(link, message)
    finally:
        link.close()


if __name__ == "__main__":
    main()

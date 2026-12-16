#!/usr/bin/env python3
"""Hello world for a Linux Muse gadget: the machine says hello to your Muse.

Run this ON the gadget (a Raspberry Pi or other Linux computer with the Muse
Linux Device SDK installed and paired). It needs no token of its own: the
`musegadget` service already holds the pairing, and this script hands it a
message to deliver. The message shows up in your Muse chat.

    python3 hello_from_gadget.py
    python3 hello_from_gadget.py "The washing machine has finished."
"""

import platform
import shutil
import subprocess
import sys


def send_to_muse(message):
    """Deliver `message` to Muse through the local musegadget service."""
    if shutil.which("musegadget") is None:
        sys.exit("`musegadget` is not installed here. This script runs on a "
                 "Linux Muse gadget, not on the computer you develop on. See "
                 "README.md for the install steps.")
    done = subprocess.run(["musegadget", "send-user-msg", message],
                          capture_output=True, text=True)
    if done.returncode != 0:
        sys.exit(f"musegadget could not send it: {done.stderr.strip() or done.stdout.strip()}")


def main():
    message = " ".join(sys.argv[1:]) or f"Hello, world! This is {platform.node()}."
    send_to_muse(message)
    print(f"Sent to Muse: {message}")


if __name__ == "__main__":
    main()

# 01 · Hello world

The smallest useful program for an AIPI Lite or Lite EVO running the Muse
Gadgets firmware: find the device on USB, ask it how it is doing, print the
answer.

It is read-only. Nothing on the device is changed.

## What you need

- An AIPI Lite or Lite EVO with the Muse firmware installed
  ([install guide](https://muse.aipi.com/guide.html))
- A USB-C cable that carries data, plugged straight into the computer
- Python 3.9 or later

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python hello_world.py
```

```
Hello, world! I am MuseGadget-XXXXXX, an AIPI Lite on firmware 1.0.4.
  battery 100%  wifi connecting  paired yes  muse Offline
```

Options:

| Option | What it does |
|--------|--------------|
| `--watch 30` | Keep asking every 3 seconds for 30 seconds |
| `--json` | Print the device's full reply (network name and credentials hidden) |
| `--port /dev/cu.usbmodem101` | Use this port instead of auto-detecting |

## Why the first line says "Offline"

Opening the serial port restarts the device, so the first answer always
comes from a device that has only just booted. Use `--watch` to see it come
up; on a working setup it reaches Muse in about 15 seconds:

```
  +  3s  battery 100%  wifi connected  paired yes  muse Can't connect
  + 10s  battery 100%  wifi connected  paired yes  muse Connecting
  + 13s  battery 100%  wifi connected  paired yes  muse Connected
```

## How it works

The device's USB port is a serial console. The firmware treats any line that
starts with `>` as a command and answers with a line that starts with `@`.
Everything else on the port is the firmware's log.

1. **Find the port.** Look for a USB serial device with Espressif's vendor ID
   (`0x303A`). On a Mac it appears as `/dev/cu.usbmodem…`.
2. **Send `>status`.**
3. **Read lines until one starts with `@status`**, skipping the log lines.
   The rest of that line is JSON.

The reply looks like this (shortened):

```json
{
  "board": "AIPI Lite",
  "device": {
    "name": "MuseGadget-XXXXXX",
    "fw": "1.0.4",
    "battery": 100,
    "wifi":  { "state": "connected" },
    "hatch": { "state": "Connected" },
    "link":  { "paired": true }
  }
}
```

The command set is documented in the firmware's
[serial contract](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/docs/FIRMWARE_CONTRACT.md).

## If it does not work

| Message | Likely cause |
|---------|--------------|
| `No device found on USB` | Charge-only cable, device off, or another program holds the port (close the browser installer tab or serial monitor) |
| `did not answer >status` | The device is still on the original AIPI system, not the Muse firmware |
| `Permission denied` on Linux | Add yourself to the `dialout` group, then log in again |

## Things to try next

- Print a warning when the battery is below 20%.
- Make `--watch` stop by itself as soon as Muse says `Connected`.
- Send `>tts?` and print the text-to-speech settings.

# CLAUDE.md

> `AGENTS.md` is a symlink to `CLAUDE.md` (Claude Code and Codex CLI are used
> interchangeably), so the two are always identical. **Edit `CLAUDE.md` only;
> never replace the symlink with a regular file.**

Guidance for coding agents working in this repository.

## What this repo is

Experiments with an **AIPI Lite EVO** (ESP32-S3 handheld with a 128x128 TFT,
microphone and speaker) running Meta's **Muse Gadgets** firmware. The host
machine talks to it over USB serial from Python.

## Files to read first

| File | Purpose |
|------|---------|
| `CONTEXT.md` | Device facts, how it connects, the serial console commands, links |
| `TASKS.md` | What is done, what is next |
| `MEMORY.md` | Decisions and lessons learned that are not obvious from the code |

Keep these three current: update `TASKS.md` when work starts or finishes, and
add to `MEMORY.md` when something surprising is learned.

## Commands

```bash
source ~/.venvs/rikkisnah/bin/activate
pip install -r requirements.txt   # pyserial
python hello_world.py             # auto-detects the device
python hello_world.py /dev/cu.usbmodem101
```

## Rules for working with the device

- **Read-only by default.** `>status` and `>tts?` are safe. Do not send
  commands that change the device (`>sdk.token=`, `>tts.url=`, `>tts.key=`,
  `>tts.clear`) and do not flash firmware unless the user asks for that
  specific action.
- **Never print or commit secrets.** The serial boot log contains the Wi-Fi
  name and part of the SDK token (`mgst_…`). Redact before showing output or
  writing it to a file.
- **One program per port.** Only one process can hold the serial port. Close
  browser flasher tabs and serial monitors before running scripts.
- **Do not toggle DTR/RTS** when opening the port unless a reset is intended;
  `hello_world.py` shows how to open it without resetting the board.
- There is **no Python SDK** for this device. Do not invent one. Anything
  beyond the serial console means custom firmware in C with ESP-IDF.

## Git

Commit or push only when the user asks.

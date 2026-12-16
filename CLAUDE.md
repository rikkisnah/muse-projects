# CLAUDE.md

> `AGENTS.md` is a symlink to `CLAUDE.md` (Claude Code and Codex CLI are used
> interchangeably), so the two are always identical. **Edit `CLAUDE.md` only;
> never replace the symlink with a regular file.**

Guidance for coding agents working in this repository.

## What this repo is

A set of small projects for the **AIPI Lite EVO** (ESP32-S3 handheld with a
128x128 TFT, microphone and speaker) running Meta's **Muse Gadgets** firmware.
The repo is meant to be **shared with people outside**, so everything in it is
written for a reader who has never seen the device.

## Layout

- One numbered folder per project: `01-hello-world/`, `02-…/`, and so on.
- Each folder is self-contained: its code, its own `requirements.txt` if it
  needs one, and a `README.md` that explains what it does, how to run it, how
  it works and what to try next.
- The root `README.md` is the index. **When a project is added, add a row to
  its Projects table**, and add any new public documentation to its links
  table.

## Writing for outside readers

- Link to public documentation for every claim about the device or firmware.
- No personal details: write the device name as `MuseGadget-XXXXXX`, and never
  include a Wi-Fi name, IP address, token or local path under a home folder.
- Example output in READMEs must come from a real run, with those details
  replaced.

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
cd 01-hello-world
pip install -r requirements.txt   # pyserial
python hello_world.py             # auto-detects the device
python hello_world.py --watch 30  # follow it while it connects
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
- **Opening the serial port restarts the device**, even with DTR and RTS off.
  It needs about 15 seconds to reconnect to Muse, so hold one connection open
  rather than reopening it, and do not judge its state from the first reply.
- There is **no Python SDK** for this device. Do not invent one. Anything
  beyond the serial console means custom firmware in C with ESP-IDF.

## Git

Commit or push only when the user asks.

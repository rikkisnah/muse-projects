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

- **Always point to public documentation.** Every fact about the device,
  firmware or SDK must carry a link to a public page (AIPI's site, the SDK on
  GitHub, Espressif's docs). If a fact was measured here instead, say so
  ("observed") rather than leaving it unsourced. Never cite a local path, a
  private note or this conversation as a source.
- **This repo is where the knowledge lives.** When something new is learned
  about the device, write it into `CONTEXT.md` (facts) or `MEMORY.md`
  (lessons and decisions) in the same piece of work.
- No personal details: write the device name as `MuseGadget-XXXXXX`, and never
  include a Wi-Fi name, IP address, token or local path under a home folder.
- Example output in READMEs must come from a real run, with those details
  replaced.

## Files to read first

| File | Purpose |
|------|---------|
| `CONTEXT.md` | The knowledge base: device, firmwares, SDK, serial console, tokens, building, backup, extending. Each section lists its public sources |
| `TASKS.md` | What is done, what is next |
| `MEMORY.md` | Decisions and lessons learned that are not obvious from the code |

Keep these three current: update `TASKS.md` when work starts or finishes, and
add to `MEMORY.md` when something surprising is learned.

## Commands

```bash
source ~/.venvs/rikkisnah/bin/activate && pip install pyserial

python 01-hello-world/hello_world.py              # is the device there?
python 01-hello-world/hello_world.py --watch 30   # follow it while it starts
python 02-chat-with-muse/chat_with_muse.py "hi"   # a typed turn with Muse
python 03-hello-firmware/say_hello.py Ada         # needs project 03's firmware
python 04-muse-draws-hello/make_hello_image.py    # needs Pillow
```

Firmware (see `03-hello-firmware/README.md` and `CONTEXT.md` section 7):

```bash
cd ~/esp/muse-gadget-sdk/esp32          # AIPI's fork, outside this repo
tools/muse/board.sh build aipi          # log: /tmp/muse_build_aipi.log
tools/muse/board.sh flash aipi
```

Local setup that is deliberately **not** in this repo:

| What | Where |
|------|-------|
| ESP-IDF v6.0.1 | `~/esp/esp-idf-v6` |
| SDK checkout (AIPI's fork) | `~/esp/muse-gadget-sdk`, branches `hello-world` (project 03, flashed) and `hello-linux` (project 05) |
| Full flash backups (contain credentials) | `~/esp/backups/` |
| SDK token | `~/.config/muse-gadget/sdk_token` |

## Rules for working with the device

- **Read-only by default.** `>status`, `>tts?`, `>face=` and `>chat=` change
  nothing stored on the device (`>chat=` does send a real turn to the user's
  Muse). Do not send commands that change settings (`>sdk.token=`,
  `>tts.url=`, `>tts.key=`, `>tts.clear`) unless the user asks.
- **Flashing needs the user's say-so and a verified backup.** Take a full
  flash backup with esptool and check it with `verify-flash` first
  (`CONTEXT.md` section 8). Never run `erase-flash`: it wipes pairing.
- **Never commit a backup, a token or a build directory.** They hold
  credentials or are large; `.gitignore` covers the usual names.
- **Never print or commit secrets.** The serial boot log contains the Wi-Fi
  name and part of the SDK token (`mgst_…`). Redact before showing output or
  writing it to a file.
- **One program per port.** Only one process can hold the serial port. Close
  browser flasher tabs and serial monitors before running scripts.
- **Open the serial port the way `01-hello-world/hello_world.py` does**:
  default control lines, then clear `HUPCL`. Forcing DTR and RTS off, or
  closing without clearing `HUPCL`, restarts the device, and it then needs
  about 15 seconds to reach Muse again.
- **Use one reader per conversation.** Several `@` lines often arrive in one
  chunk; a second reader loses whatever the first had buffered.
- There is **no pip package** for this device. Do not invent one. The real
  options are the serial console, the SDK's Python tools in
  `esp32/tools/muse/`, and custom firmware in C with ESP-IDF.

## Git

Commit or push only when the user asks.

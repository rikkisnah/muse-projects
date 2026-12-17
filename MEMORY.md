# MEMORY.md

Lessons and decisions that are not obvious from the code. Facts about the
device live in `CONTEXT.md`; this file is for the things that cost time to
find out, and for why the repo is the way it is. Newest first.

## 2026-12-16

### Lessons

- **The device is the "AIPI Lite EVO"**, not "API LiteEVO". Searching for the
  wrong spelling finds nothing; the right one finds everything.
- **Check the device is plugged in before concluding anything.** With no
  data cable or with the device off, the computer shows no serial port at
  all, which looks the same as "unsupported device".
- **"Muse SDK" means three different things** (firmware source, Python tools
  for the firmware, Linux gadget package). Ask which one before answering.
  See `CONTEXT.md` section 3.
- **Nothing here uses an API from AIPI.** AIPI's own platform (XDC) is the
  original system that the Muse firmware replaces. AIPI's only role now is
  publishing a fork of the Muse SDK adapted to the hardware.
- **A wrong lesson, corrected:** it first looked as though opening the serial
  port always restarts the device. It does not. The first script forced the
  DTR and RTS lines off, and that is what restarted it. Opening with default
  lines and clearing `HUPCL` leaves the device running. The SDK's `chat.py`
  showed the right way. The wrong version was briefly published in this
  repo's docs and then fixed.
- **That restart made a healthy device look broken.** Every check caught it
  in its first seconds, when it reports `Offline` and `Can't reach Muse's
  server`. Watching for 30 seconds showed it connects in about 13. Do not
  judge the device from one reading taken right after a restart.
- **Read with one reader per conversation.** `ack` and `sent` arrived in one
  chunk of bytes; a second reader started from an empty buffer and waited 90
  seconds for a line that had already come.
- **The existing firmware could already do more than its contract lists.**
  `>chat=` and `>face=` are in the source but not in the firmware contract
  document. Read `muse_input.c` before deciding something needs new firmware.
- **Muse can be asked what a gadget offers.** "List the names of the
  commands my gadget offers you" is the quickest check that a new command
  registered, and "tell me exactly what the command returned" gives the raw
  result.
- **A full backup with esptool on a Mac worked in a few minutes**, despite
  AIPI's guide warning that the browser-based backup on a Mac is slow and
  may fail. Verify by region: everything matches except `nvs`, which the
  device rewrites at each start, so a whole-image mismatch is expected and
  not a sign of a bad backup.
- **Check compatibility before the first flash.** Comparing the backup with
  the new build showed the same partition table, plain (unencrypted)
  settings storage, and Secure Boot and flash encryption both off. That is
  what made it safe to expect pairing to survive, and it did.
- **The version number does not identify the build.** AIPI's fork builds as
  `1.0.4`, the same as AIPI's release. Use `>hello` to tell them apart.
- **The first firmware build takes about 15 minutes** (2,189 steps); the
  ESP-IDF download and tool install take about another 10.
- **The device and the computer can be on different networks.** Anything the
  device must download, such as a picture for `display.draw_url`, needs a
  public address. A local web server on the computer will not do.
- **The boot log and backups leak secrets**: the Wi-Fi name and the start of
  the SDK token in the log, the Wi-Fi password and device credentials in a
  backup. Redact output; never commit a backup.

- **"Note sent" and then nothing means Muse is waiting for approval.** The
  owner asked by voice for a sunrise drawing and saw only `NOTE SENT`. Muse
  had put an approval card in the phone app. The device timed out with
  `NO REPLY FROM MUSE`, and every later message queued behind it. Check the
  Muse app before debugging the device.
- **The approval for a created picture cannot be made permanent.** The card
  is for the shell command Muse uses to upload the image, it is "approve
  once" only, and it returns for each new picture. Muse first said "Allow
  always" would work and then corrected itself; this repo's docs repeated
  the first answer for about an hour before being fixed. Pictures already
  online need no card. Treat Muse's description of its own app as a lead to
  check, not as fact.
- **Do not promise what was not tested the way it will be used.** Drawing
  was tested by typing, with a ready-made picture, and then suggested as a
  voice request for Muse to invent a picture. That path has an approval
  step and takes minutes.
- **Testing through the device competes with the owner using it.** A typed
  test turn was `INTERRUPTED` and another refused as `BUSY WITH A VOICE
  TURN` because the owner was talking to the device. Listen to the log
  read-only first to see whether a turn is in progress.
- **When a reply is slow, listen rather than resend.** Each resend ends the
  turn before it. Reading the log passively showed the real sequence:
  `busy`, the gadget command, then the reply.

### Decisions

- **The repo is for sharing with outside people.** One numbered folder per
  project, each self-contained with its own README. The root README is the
  index.
- **Every fact points to a public document**, or is marked "observed" if it
  was measured here. Decided by the owner on 2026-12-16.
- **This repo holds the knowledge.** What is learned goes into `CONTEXT.md`
  or this file, not into private notes. Decided by the owner on 2026-12-16.
- **Projects 01 and 02 stay read-only** so anyone can run them without risk.
  Only project 03 changes the device.
- **Firmware changes are kept as patch files**, not as a copy of the SDK.
  The SDK is large, Apache-licensed and moves; a patch against a named
  commit is small and shows exactly what was added.
- **The SDK checkout, ESP-IDF, backups and the token live outside the
  repo** (`~/esp/` and `~/.config/muse-gadget/`). `.gitignore` blocks `*.bin`
  and token files as a second line of defence.
- **Each script repeats the few lines that find and open the port** instead
  of sharing a module, so a reader can copy one file and have it work.
- **Project 05 is published although untested on hardware**, with that
  stated at the top of its README, because it is the only pure-Python use of
  the SDK and the owner asked for hello worlds beyond USB.
- **`AGENTS.md` is a symlink to `CLAUDE.md`.** Edit `CLAUDE.md` only.
- **Licence: MIT** for this repo's code. The patches modify Apache-2.0 code.

### State of the owner's device

- Running a self-built firmware from AIPI's fork (commit `7eb644e`) plus
  project 03's patch, flashed 2026-12-16. Pairing, Wi-Fi and token survived.
- A verified full backup of the previous firmware (AIPI's Muse build 1.0.4)
  was taken first and is kept outside the repo.

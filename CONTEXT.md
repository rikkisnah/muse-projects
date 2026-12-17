# CONTEXT.md

The knowledge base for this repo: what the device is, how to talk to it, how
to build firmware for it, and where each fact comes from. Every section ends
with its public sources. Anything marked **observed** was measured on a real
device on 2026-12-16 rather than read in documentation.

## 1. The device

- **Product:** AIPI Lite EVO, sold as an AI character device. The firmware
  calls the board `AIPI Lite`; the Lite and the Lite EVO run the same build.
- **Chip:** ESP32-S3R8 (QFN56, revision v0.2 **observed**), 8 MB octal PSRAM,
  16 MB quad-SPI flash.
- **Screen:** 128 x 128 TFT, no touch.
- **Audio:** one MEMS microphone, one 4 Ω 2 W speaker, ES8311 codec, 16 kHz.
- **Buttons:** two. The bottom-right one is push-to-talk; the other opens a
  two-button menu.
- **Radio:** 2.4 GHz Wi-Fi (b/g/n) and Bluetooth LE.
- **Power:** USB-C and a battery.
- **Name:** `MuseGadget-XXXXXX`. The six characters are the end of the
  chip's hardware address; it is also the Bluetooth name.

Sources:
[product page](https://aipi.com/products/aipi-lite-evo) ·
[overview and specifications](https://aipi.com/pages/aipi-lite-evo) ·
[board settings in the SDK](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/devices/sdkconfig.muse-aipi)

## 2. Two firmwares

| | Original AIPI system | Muse Gadgets firmware |
|---|---|---|
| Made by | AIPI | Meta's open-source SDK, packaged by AIPI |
| Set up through | AIPI's XDC character platform | The Muse phone app |
| Source available | No | Yes (Apache 2.0) |
| Used in this repo | No | Yes |

- Installing Muse replaces the original system. It is done in Chrome or Edge
  from AIPI's installer page and needs an SDK token.
- It is reversible: AIPI's restore page puts back either a backup file or a
  fresh AIPI system.
- AIPI states that installing from their page does not void the hardware
  warranty. The SDK's own README warns that custom firmware can brick boards.
- AIPI's Muse build is available in the US and Canada only.
- Version **observed** from AIPI's installer: `1.0.4`. A build made from
  AIPI's fork also reports `1.0.4` (**observed**; it comes from the fork's
  `version.txt`), so the version number does not tell the two apart. Meta's
  upstream documents `999.0.0` for self-built firmware.
- Over-the-air updates are switched on for this board. An official update
  could therefore replace a build you flashed yourself. This has not been
  seen happening here; it follows from the SDK's settings and notes.

Sources:
[Muse on AIPI](https://muse.aipi.com/) ·
[install guide](https://muse.aipi.com/guide.html) ·
[restore page](https://muse.aipi.com/restore.html) ·
[AIPI's fork of the SDK](https://github.com/aipi-cloud/muse-gadget-sdk)

## 3. What "the SDK" is

There are three things people call the Muse SDK. Only the first two matter
for this device.

1. **ESP32 Device SDK.** The firmware source, in C and C++ on ESP-IDF v6.0.1.
   This is what runs on the device. AIPI's fork adds the 128-pixel screens,
   the USB token command and text-to-speech setup.
2. **The SDK's Python tools** in `esp32/tools/muse/`. They run on your
   computer and talk to the device over USB. `chat.py` is both a command and
   an importable library (`Board(port).status()`, `Board(port).chat(text)`).
   `ports.py` finds boards, `monitor.py` captures the log, `avatar.py`
   replaces the on-screen character.
3. **Linux Device SDK** (`musegadget` Python package). This turns a
   Raspberry Pi or other Linux machine into a gadget of its own. It does not
   control an AIPI device and does not run on macOS.

There is no `pip install` package for controlling an AIPI device. From a
computer you either use the serial console (section 5) or build firmware
(section 7).

Sources:
[SDK overview](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/README.md) ·
[ESP32 SDK README](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/README.md) ·
[ESP32 agent guide](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/AGENTS.md) ·
[Python tools](https://github.com/aipi-cloud/muse-gadget-sdk/tree/main/esp32/tools/muse) ·
[upstream SDK from Meta](https://github.com/facebookincubator/muse-gadget-sdk)

## 4. Connecting over USB

- The device appears as Espressif **"USB JTAG/serial debug unit"**, vendor ID
  `0x303a`, product ID `0x1001`. This is the chip's own USB, not a separate
  bridge chip. Its USB serial number is the chip's hardware address.
- macOS: `/dev/cu.usbmodem…` (the number depends on the USB socket).
  Linux: `/dev/ttyACM…`, and the user must be in the `dialout` group.
- 115200 baud. The port carries the firmware's log and accepts commands.
- Only one program can hold the port. Close the browser installer tab and
  any serial monitor first.
- With no data cable or with the device off, no port exists at all.

**Opening the port can restart the device (observed).** The reset circuit is
wired to the DTR and RTS control lines:

- Opening with both lines forced off restarts it.
- Closing the port drops DTR, which also restarts it, unless the `HUPCL`
  flag is cleared first.
- Opening with default lines and clearing `HUPCL` does not restart it. The
  SDK's tools do this, and so does every script in this repo.

After a restart the device joins Wi-Fi in about 3 seconds and reaches Muse in
about 13 to 15 (**observed**). Until then it reports `Offline`, then
`Can't connect`, then `Connecting`.

Sources:
[identifying a board](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/AGENTS.md#identify-the-board-first) ·
[`chat.py`, `_keep_lines_on_close`](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/tools/muse/chat.py)

## 5. The serial console

A line starting with `>` is a command. Replies start with `@`. Single
characters without `>` act as bench keys.

| Command | Reply | Changes the device? | Tested here |
|---------|-------|---------------------|-------------|
| `>status` | `@status {json}`: board, firmware, battery, Wi-Fi, pairing, Muse link | No | Yes |
| `>chat=TEXT` | `@chat {json}` lines: `ack`, `sent`, `text`…, `message_done`, `done` | No (sends a turn to Muse) | Yes |
| `>chat+=TEXT` | `@chat ack` | No; adds a piece of a long message | No |
| `>chat.cancel` | none | No; abandons the turn | No |
| `>face=NAME` | none, or `@face.error` | No; `boot idle listening thinking speaking error off happy` | Yes (`happy`) |
| `>power` | `@power {json}`: battery meter | No | No |
| `>power.reset` | `@power {json}` | Restarts the battery meter | No |
| `>nap` | none | Sleeps and leaves Wi-Fi | No |
| `>sdk.token?` | `@sdk.token set` or `unset` | No | No |
| `>sdk.token=mgst_…` | `@sdk.token ok restart` | **Yes**: stores the token and restarts | No |
| `>tts?` | `@tts {json}` | No | No |
| `>tts.url=`, `.key=`, `.model=`, `.voice=`, `>tts.clear` | `@tts.… ok` | **Yes**: text-to-speech settings | No |

Bench keys: `d` and `u` press and release the talk button, `a` and `s` are
the menu's Down and Select, `m` plays a built-in sound, `z` and `w` sleep and
wake the screen, `p` sends a screenshot (bench builds only).

Notes:

- `>status` reports the Wi-Fi network name. Hide it before sharing output.
- The Muse link appears in status as `hatch`. `hatch.state` is the one to
  watch: `Connected` means Muse is reachable.
- The stock firmware has no console command that shows text you choose.
  Project 03 adds one: `>hello` or `>hello=NAME`, answered with `@hello ok`
  (**observed** working).
- Replies from Muse are text. The device speaks them only if a
  text-to-speech service is configured with the `>tts.*` commands.

Sources:
[firmware contract](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/docs/FIRMWARE_CONTRACT.md) ·
[console code, `muse_input.c`](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/components/muse/muse_input.c)

## 6. Tokens, pairing and secrets

- Every gadget needs an **SDK token** to pair. It starts with `mgst_` and is
  48 characters long. Get one from gadgets.muse.ai after agreeing to the
  Gadget SDK Terms.
- On AIPI's build the token is not compiled in. The installer page writes it
  over USB with `>sdk.token=` and it is kept in the device's settings storage
  (NVS). Reflashing the firmware keeps it.
- The SDK describes the token as an identifier rather than a password. If it
  leaks, revoke it on gadgets.muse.ai and set a new one.
- Pairing happens in the Muse phone app: Settings > Devices, turn on
  Developer mode, add the device, press the device's button to confirm.
- Pairing has no manufacturer verification. Do it on a network you trust.
- **The boot log prints the Wi-Fi name and the first characters of the
  token.** A full flash backup contains the Wi-Fi password and device
  credentials. Never put either in a public place.
- Keep a token for building firmware outside any repository, for example in
  `~/.config/muse-gadget/sdk_token` with owner-only permissions.

Sources:
[SDK tokens](https://gadgets.muse.ai/settings/sdk-tokens) ·
[Gadget SDK Terms](https://gadgets.muse.ai/sdk-terms) ·
[pairing and security notes](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/README.md#4-set-it-up-with-muse)

## 7. Building and flashing firmware

Requirements: macOS or Linux, about 3 GB of disk, and ESP-IDF **v6.0.1
exactly**.

```bash
brew install cmake ninja dfu-util python3          # macOS
git clone -b v6.0.1 --recursive https://github.com/espressif/esp-idf.git ~/esp/esp-idf-v6
~/esp/esp-idf-v6/install.sh esp32s3
git clone https://github.com/aipi-cloud/muse-gadget-sdk.git ~/esp/muse-gadget-sdk
cd ~/esp/muse-gadget-sdk/esp32
tools/muse/board.sh build aipi                     # result in build-muse-aipi/
tools/muse/board.sh flash aipi
```

- `board.sh` finds ESP-IDF in `~/esp/esp-idf-v6` by itself. For another
  location set `IDF_EXPORT` to its `export.sh`.
- The build log goes to `/tmp/muse_build_aipi.log`.
- Use AIPI's fork for this device, not Meta's upstream.
- Flashing writes the bootloader, partition table and app. Settings storage
  is left alone, so pairing, Wi-Fi and the token survive.
  `idf.py erase-flash` wipes everything, pairing included.
- Builds are signed with a development key in the repo and never enable
  Secure Boot, so the device can always be flashed again.
- If you change a board's settings file, delete the build directory, or the
  old generated settings win.
- A simulator in `esp32/simulator/` runs the screen UI on a computer with no
  device.

Flash layout (**observed**, identical to the SDK's `partitions_muse.csv`):

| Name | Offset | Size | Holds |
|------|--------|------|-------|
| bootloader | `0x0` | 64 KB | Start-up code |
| partition table | `0x10000` | 4 KB | This table |
| `nvs` | `0x11000` | 48 KB | Settings: Wi-Fi, pairing, token |
| `otadata` | `0x1d000` | 8 KB | Which app slot is active |
| `phy_init` | `0x1f000` | 4 KB | Radio calibration |
| `ota_0` | `0x20000` | 4 MB | App slot 1 |
| `ota_1` | `0x420000` | 4 MB | App slot 2 |
| `prod_data`, `prod_bak` | `0x820000` | 4 KB each | Manufacturing data |

Sources:
[ESP32 SDK README](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/README.md) ·
[flashing notes](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/AGENTS.md#flash) ·
[ESP-IDF v6.0.1 setup](https://docs.espressif.com/projects/esp-idf/en/v6.0.1/esp32s3/get-started/linux-macos-setup.html) ·
[partition table](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/partitions_muse.csv)

## 8. Backing up and restoring

A full backup is a copy of all 16 MB of flash, taken with esptool:

```bash
python -m esptool -p PORT -b 460800 read-flash 0 0x1000000 backup.bin
```

- On a Mac this took about 3 minutes and produced exactly 16,777,216 bytes
  (**observed**). AIPI's guide warns that the browser-based backup on a Mac
  can take 30 minutes or fail; esptool did not have that problem here.
- Check it with `verify-flash`. Everything should match except the `nvs`
  settings area, which the device rewrites each time it starts (**observed**).
- Restore with `write-flash 0 backup.bin`, or use AIPI's restore page.
- AIPI's restore page notes that a device restored from a backup file can
  lose its saved identity and need its serial number written back by AIPI
  support.
- The backup contains credentials. Keep it private.

Sources:
[restore page](https://muse.aipi.com/restore.html) ·
[install guide](https://muse.aipi.com/guide.html) ·
[esptool documentation](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/)

## 9. Extending the firmware

**A command Muse can call.** Muse calls a gadget's commands by name. Two
places must agree:

1. Advertise it in `build_register_json()` in `main/noise_control.cpp` with
   `add_command(commands, "name", "description", required, optional)`. Muse
   reads the description to decide when to call it.
2. Handle it in `on_ws_command()` in `main/app.c`. Return
   `{"ok": true, "payload": {...}}` or `command_error(code, message)`.

Rules from the SDK: validate parameters yourself, never block (slow work
goes in its own task), and keep the list small because the whole
registration must fit in 8 KB.

Commands this board offers Muse on the standard firmware (**observed**, by
asking Muse to list them): `device.discover`, `device.health`,
`display.draw_url`, `display.show_animation`. Project 03 adds `hello.say`.

Results **observed** when Muse called them:

| Command | Returned |
|---------|----------|
| `hello.say` with `name: "Ada"` | `{"ok":true,"shown":"Hello, Ada!"}` |
| `display.draw_url` with a 128 x 128 JPEG | `{"bytes":4839,"format":"jpeg","height":128,"ms":690,"ok":true,"scale":1,"width":128}` |
| `device.health` | Battery percent and USB power state, among others |

`display.draw_url` accepts a baseline (not progressive) JPEG or raw RGB565.
The device downloads the address itself, so it must be reachable from the
internet. The picture hides the character until `display.show_animation` or
a press of the talk button.

**A console command.** Add a branch to `console_command()` in
`components/muse/muse_input.c`.

**Putting text on the screen.** `muse_state_set_caption("...")` sets the
line of text under the character, `muse_state_make_happy()` plays the happy
reaction, and `muse_state_set_asleep(false)` wakes the screen. Captions are
limited to 400 characters and converted to plain ASCII.

Project 03 uses all three.

Sources:
[adding a command](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/AGENTS.md#adding-a-command) ·
[`muse_state.h`](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/components/muse/muse_state.h) ·
[adding a board](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/devices/README.md)

## 10. How a turn behaves, and approvals

All **observed** on 2026-12-16; no public page describing this was found.

- A voice note or typed message is acknowledged by Muse's server within a
  fraction of a second (`sent`). The reply comes separately and can take
  from two seconds to several minutes.
- **Muse can stop for approval.** When a request makes Muse act (call a
  gadget command, run something), it can show an approval card in the Muse
  app and wait. Nothing reaches the gadget until the card is answered.
- While Muse waits, it does not answer later messages either. A trivial
  typed message sent during such a wait was answered about 100 seconds
  later, immediately after the pending gadget command ran.
- On the device, a voice turn in this state shows
  `NOTE SENT - WAITING FOR MUSE`, then gives up and logs
  `NO REPLY FROM MUSE`. The request is not lost: Muse still carries it out
  once approved.
- **Not every card can be remembered.** A card for a shell command is tied
  to that exact command and offers "approve once" only. Other kinds of card
  can offer "Allow always", and standing permissions are listed under
  Settings > Permissions in the Muse app. This is Muse's own account,
  corrected by it after the owner found no "remember" option.
- **What triggers a card for the gadget:** calling a gadget command with
  ready inputs (`display.draw_url` with an address that is already online,
  `hello.say`, `device.health`) did not. Asking Muse to create a picture
  did, every time, because Muse uploads the image with a shell command
  before it can give the gadget an address.
- Only one turn runs at a time on the device. A new turn ends the previous
  one, which reports `INTERRUPTED`; a typed turn during a voice turn gets
  `BUSY WITH A VOICE TURN`.
- `hatch.state` in `>status` can also read `Saved`, meaning the link is
  configured but not yet tested since start; it moves on to `Connecting`
  and `Connected`.
- The screen sleeps by itself after the time set in `sleep` (120 seconds
  here). The log shows `sleeping (auto-sleep)`.
- To follow a turn from a computer, read the log without opening the port
  for writing; the SDK shows how.

Sources:
[read-only log capture](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/AGENTS.md#monitor) ·
[turn handling, `muse_chat_session.cpp`](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/components/muse/muse_chat_session.cpp)

## 11. The Linux Device SDK

A separate Python program, `musegadget`, that makes a Linux computer a
gadget. It is not used to control an AIPI device.

- Runs on Raspberry Pi OS Bullseye or later, Debian 11 or later, Ubuntu
  22.04 or later; needs Bluetooth LE for pairing and Python 3.9 or later.
  macOS is not supported.
- Installed with the SDK's `install.sh --sdk-token mgst_…` into
  `/opt/musegadget`, as a system service.
- Built-in commands: `system.run`, `file.read`, `file.write`,
  `device.health`. Muse gets the same access as the account it is installed
  for, including sudo if that account has it.
- Gadget to Muse: `musegadget send-user-msg "text"` posts a message into the
  Muse chat with no credentials in the calling program.
- Muse to gadget: add a spec to `COMMAND_SPECS` and a branch in
  `Executor.run`, both in `linux/src/musegadget/executor.py`.
- Its tests run on any computer, macOS included (**observed**: 20 passed
  with project 05's patch applied). Nothing here has been run on a real
  Linux gadget yet.

Sources:
[Linux SDK README](https://github.com/facebookincubator/muse-gadget-sdk/blob/main/linux/README.md) ·
[Linux agent guide](https://github.com/facebookincubator/muse-gadget-sdk/blob/main/linux/AGENTS.md) ·
[`executor.py`](https://github.com/facebookincubator/muse-gadget-sdk/blob/main/linux/src/musegadget/executor.py)

## 12. Community

- Muse Gadgets Discord: https://discord.gg/3bhjCkZdd6
- AIPI support: see https://aipi.com/pages/manual

# 03 · Hello firmware

Change the device's firmware so it can show **"Hello, world!"** on its own
screen. This is the first project that builds the Muse Gadgets SDK and
flashes the device.

The change adds one greeting that can be triggered two ways:

| Trigger | How | Who uses it |
|---------|-----|-------------|
| `>hello` or `>hello=NAME` on the USB console | `python say_hello.py Ada` | You, from a computer |
| `hello.say` command, optional `name` | Ask your Muse: *"Say hello to Ada on my gadget"* | Muse |

Both wake the screen, write `Hello, NAME!` under the character and play its
happy reaction.

> **This replaces the firmware on your device.** Pairing, Wi-Fi and the SDK
> token are kept. You can go back at any time; see
> [Going back](#going-back). Flashing is at your own risk.

## What you need

- Projects [01](../01-hello-world/) and [02](../02-chat-with-muse/) working
- macOS or Linux, about 3 GB of free disk, and 20 to 30 minutes for the
  first build
- [ESP-IDF v6.0.1](https://docs.espressif.com/projects/esp-idf/en/v6.0.1/esp32s3/get-started/linux-macos-setup.html),
  exactly that version

## 1. Install the tools

```bash
brew install cmake ninja dfu-util python3      # macOS; on Linux see the ESP-IDF page above
git clone -b v6.0.1 --recursive --depth 1 --shallow-submodules \
    https://github.com/espressif/esp-idf.git ~/esp/esp-idf-v6
~/esp/esp-idf-v6/install.sh esp32s3
```

## 2. Get the SDK and apply the change

Use AIPI's fork: it has this board's screens and setup commands.

```bash
git clone https://github.com/aipi-cloud/muse-gadget-sdk.git ~/esp/muse-gadget-sdk
cd ~/esp/muse-gadget-sdk
git checkout -b hello-world 7eb644e            # the commit the patch was made against
git apply /path/to/muse-projects/03-hello-firmware/hello-world.patch
```

## 3. Back up the device first

```bash
. ~/esp/esp-idf-v6/export.sh
mkdir -p ~/esp/backups && chmod 700 ~/esp/backups
python -m esptool -p /dev/cu.usbmodem101 -b 460800 \
    read-flash 0 0x1000000 ~/esp/backups/aipi-before-hello.bin
```

It takes a few minutes and must produce a file of exactly 16,777,216 bytes.
The file contains your Wi-Fi password and device credentials, so keep it
private and never commit it.

## 4. Build and flash

```bash
cd ~/esp/muse-gadget-sdk/esp32
tools/muse/board.sh build aipi                 # log in /tmp/muse_build_aipi.log
tools/muse/board.sh flash aipi
```

The device restarts by itself and reconnects to Muse in about 15 seconds.
There is nothing to pair again.

## 5. Say hello

```bash
cd /path/to/muse-projects/03-hello-firmware
pip install -r requirements.txt
python say_hello.py            # Hello, world!
python say_hello.py Ada        # Hello, Ada!
```

Then ask your Muse, by voice on the device or with project 02. This goes
over Wi-Fi, not the cable:

```
$ python ../02-chat-with-muse/chat_with_muse.py "Call the hello.say command on my gadget with name Ada, then tell me exactly what the command returned."
Muse: It returned: `{"ok":true,"shown":"Hello, Ada!"}`
```

## What the patch changes

[`hello-world.patch`](hello-world.patch) adds 56 lines to five files in the
SDK's `esp32` directory:

| File | What is added |
|------|---------------|
| `components/muse/muse_state.h` and `.c` | `muse_state_say_hello(name)`: wake the screen, set the caption, play the happy reaction |
| `components/muse/muse_input.c` | The `>hello` console command, answering `@hello ok` |
| `main/noise_control.cpp` | Tells Muse that a `hello.say` command exists, with its description and optional `name` parameter |
| `main/app.c` | Runs `hello.say` when Muse calls it, after checking `name` is a string of at most 40 characters |

The pattern to remember: **a command Muse can call lives in two places that
must use the same name** — it is advertised in `noise_control.cpp` and
handled in `app.c`. Muse reads the description you write to decide when to
call it. The SDK's guide to this is
[Adding a command](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/AGENTS.md#adding-a-command).

The screen functions used are declared in
[`muse_state.h`](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/components/muse/muse_state.h).

## Going back

Any of these removes the change:

- **AIPI's Muse build:** run the installer again at
  [muse.aipi.com](https://muse.aipi.com/).
- **Your backup:**
  `python -m esptool -p PORT -b 460800 write-flash 0 ~/esp/backups/aipi-before-hello.bin`
- **The original AIPI system:** use the
  [restore page](https://muse.aipi.com/restore.html).

The firmware never enables Secure Boot, so the device can always be flashed
again ([flashing notes](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/AGENTS.md#flash)).

## Good to know

- A build made from AIPI's fork reports the same version as AIPI's own
  (`1.0.4` when this was written), so `>status` cannot tell you which one is
  running. `python say_hello.py` can: only the patched build answers.
- Over-the-air updates are on for this board, so an official update could
  replace your build. If the greeting stops working one day, flash again.
- The build keeps its generated settings in `build-muse-aipi/`. After
  changing a settings file, delete that directory before building again.
- Never run `idf.py erase-flash` unless you mean to start from nothing: it
  wipes pairing, Wi-Fi and the token.
- The patch is made against one commit of the SDK. If it no longer applies
  to a newer one, the five edits are small enough to redo by hand.

## Things to try next

- Add a `color` parameter, or a second line of text.
- Make `hello.say` return the battery level along with the greeting.
- Add a command that reads one of the device's buttons.
- Try the SDK's [simulator](https://github.com/aipi-cloud/muse-gadget-sdk/tree/main/esp32/simulator)
  to test screen changes without flashing.

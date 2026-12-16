# CONTEXT.md

Background for anyone (human or agent) picking up this repo.

## The device

- **Product:** AIPI Lite EVO. Reports itself as board `AIPI Lite`.
- **Chip:** ESP32-S3, 16 MB flash, PSRAM present.
- **Peripherals:** 128x128 TFT, one MEMS microphone, one speaker (ES8311
  codec), two buttons (power, and right button = push-to-talk), USB-C.
- **Radio:** 2.4 GHz Wi-Fi and Bluetooth LE.
- **Firmware:** Muse Gadgets firmware (AIPI's fork), version `1.0.4` as of
  2026-12-16. This replaced the stock AIPI/XDC system.
- **Name:** `MuseGadget-XXXXXX`, where the six characters are unique to each
  device (this is also its Bluetooth name).

## How it connects to the Mac

- USB shows up as Espressif **"USB JTAG/serial debug unit"**, vendor ID
  `0x303a`, product ID `0x1001`.
- Serial port: `/dev/cu.usbmodem101` (the number can change with the USB
  port used). 115200 baud works.
- The port carries the firmware log and accepts console commands.
- **Opening the port restarts the device.** After a restart it joins Wi-Fi in
  about 3 seconds and reaches Muse in about 15.

## Serial console

Lines starting with `>` are commands; replies start with `@`.

| Command | Effect | Safe? |
|---------|--------|-------|
| `>status` | Replies `@status {json}` with board, firmware, battery, Wi-Fi, pairing, link state | Yes, read-only |
| `>tts?` | Replies `@tts {json}` with text-to-speech settings | Yes, read-only |
| `>tts.url=`, `>tts.key=`, `>tts.model=`, `>tts.voice=`, `>tts.clear` | Change text-to-speech settings | Changes the device |
| `>sdk.token=mgst_…` | Stores a new SDK token and restarts | Changes the device |

There is no documented command to show text on the screen or to speak a
chosen phrase. Only `>status` has been tested here.

## What "SDK" means for this device

- The Muse Gadgets SDK is **C on ESP-IDF v6.0.1**, plus a Python package
  (`musegadget`) that is for **Linux gadgets such as a Raspberry Pi**, not for
  driving this device from a Mac.
- Custom behaviour on the device (new commands, drawing on the display) means
  building firmware: in the SDK's `esp32` directory,
  `tools/muse/board.sh build aipi`.
- SDK tokens come from `https://gadgets.muse.ai/settings/sdk-tokens`.
- Pairing is done in the Muse phone app (Settings > Devices, Developer mode).

## State observed on 2026-12-16

- Paired: yes. SDK token stored: yes. Text-to-speech: not configured.
- It connects to Muse normally. The `Offline` and `Can't reach Muse's server`
  messages appear only in the first seconds after a restart; a 30-second
  watch showed `Connected` from about 13 seconds on.

## Links

- Product: https://aipi.com/products/aipi-lite-evo
- Muse on AIPI (install, guide, restore): https://muse.aipi.com/
- Restore stock firmware: https://muse.aipi.com/restore.html
- AIPI fork of the SDK: https://github.com/aipi-cloud/muse-gadget-sdk
- Serial command contract: https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/docs/FIRMWARE_CONTRACT.md
- Upstream SDK: https://github.com/facebookincubator/muse-gadget-sdk

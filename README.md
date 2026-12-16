# Muse projects for the AIPI Lite EVO

Small, self-contained projects for the
[AIPI Lite EVO](https://aipi.com/products/aipi-lite-evo), a pocket ESP32-S3
device with a screen, microphone and speaker, running Meta's open-source
[Muse Gadgets](https://github.com/facebookincubator/muse-gadget-sdk) firmware.

Each folder is one project with its own README. Start at the top.

## Projects

| # | Project | What you learn | Language |
|---|---------|----------------|----------|
| 01 | [Hello world](01-hello-world/) | Find the device on USB and ask it for its status | Python |
| 02 | [Chat with Muse](02-chat-with-muse/) | Send a typed message to your Muse through the device and read the reply | Python |
| 03 | [Hello firmware](03-hello-firmware/) | Build the SDK, add your own command, flash it, and show "Hello, world!" on the screen | C, Python |
| 04 | [Muse draws hello](04-muse-draws-hello/) | Ask Muse to put a picture on the screen over Wi-Fi: no cable, no custom firmware | Python (optional) |
| 05 | [Linux gadget hello](05-linux-gadget-hello/) | The Python side of the SDK: make a Raspberry Pi or Linux box a gadget that greets Muse and is greeted back | Python |

| | Needs the USB cable | Changes the device | Tested on a real device |
|---|---|---|---|
| 01 | Yes | No | Yes |
| 02 | Yes | No | Yes |
| 03 | To flash, and for `say_hello.py`; Muse reaches the new command over Wi-Fi | **Replaces the firmware** | Yes |
| 04 | No | No | Yes |
| 05 | No (no AIPI device at all) | Installs a service on a Linux machine | **No**, unit tests only |

## Before you start

1. Install the Muse firmware on the device: follow AIPI's
   [install guide](https://muse.aipi.com/guide.html). It needs Chrome or Edge
   and an SDK token from
   [gadgets.muse.ai](https://gadgets.muse.ai/settings/sdk-tokens).
2. Pair the device in the Muse phone app.
3. Plug it into your computer with a USB-C data cable.

The original AIPI system can be put back at any time from the
[restore page](https://muse.aipi.com/restore.html).

## Good to know

- **There is no `pip install` package for the device.** From a computer you
  talk to it over a USB serial console. Projects 01 and 02 do that with
  nothing but `pyserial`.
- **The SDK is the firmware.** It is C on ESP-IDF, with Python helper tools.
  Showing your own text on the screen means changing it, which project 03
  walks through.
- **The serial log contains your Wi-Fi name and part of your SDK token.**
  Hide them before sharing output. The projects here do this for you.
- **[CONTEXT.md](CONTEXT.md) is the reference.** It collects what is known
  about the device, the serial console, tokens, building, backing up and
  extending the firmware, with a public source for each section.

## Public documentation

| Topic | Link |
|-------|------|
| The device | [AIPI Lite EVO overview](https://aipi.com/pages/aipi-lite-evo) |
| Muse on AIPI | [muse.aipi.com](https://muse.aipi.com/) · [install guide](https://muse.aipi.com/guide.html) · [restore](https://muse.aipi.com/restore.html) |
| Firmware for this device | [aipi-cloud/muse-gadget-sdk](https://github.com/aipi-cloud/muse-gadget-sdk) |
| Serial console commands | [Firmware contract](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/docs/FIRMWARE_CONTRACT.md) |
| Building ESP32 firmware | [ESP32 SDK README](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/README.md) · [agent guide](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/AGENTS.md) |
| The SDK's Python tools | [`esp32/tools/muse`](https://github.com/aipi-cloud/muse-gadget-sdk/tree/main/esp32/tools/muse) |
| ESP-IDF v6.0.1 | [Setup on macOS and Linux](https://docs.espressif.com/projects/esp-idf/en/v6.0.1/esp32s3/get-started/linux-macos-setup.html) |
| Backing up and flashing | [esptool documentation](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/) |
| Community | [Muse Gadgets Discord](https://discord.gg/3bhjCkZdd6) |
| Upstream SDK from Meta | [facebookincubator/muse-gadget-sdk](https://github.com/facebookincubator/muse-gadget-sdk) |
| Linux Device SDK (Python) | [Linux README](https://github.com/facebookincubator/muse-gadget-sdk/blob/main/linux/README.md) |
| SDK tokens and terms | [Tokens](https://gadgets.muse.ai/settings/sdk-tokens) · [Gadget SDK Terms](https://gadgets.muse.ai/sdk-terms) |

## Licence

[MIT](LICENSE). Use the code however you like. The patch in project 03
modifies the Muse Gadgets SDK, which is under the
[Apache License 2.0](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/LICENSE).

## Disclaimer

A personal, unofficial project. Not affiliated with or endorsed by AIPI or
Meta. Flashing firmware is at your own risk.

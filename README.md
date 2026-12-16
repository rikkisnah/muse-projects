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

- **There is no Python SDK for the device itself.** From a computer, you talk
  to it over a USB serial console that reports status and takes a few
  settings. That is what the Python projects here use.
- **Showing your own text or graphics on the screen needs custom firmware**,
  written in C with ESP-IDF using the Muse Gadgets SDK.
- **The serial log contains your Wi-Fi name and part of your SDK token.**
  Hide them before sharing output. The projects here do this for you.

## Public documentation

| Topic | Link |
|-------|------|
| The device | [AIPI Lite EVO overview](https://aipi.com/pages/aipi-lite-evo) |
| Muse on AIPI | [muse.aipi.com](https://muse.aipi.com/) · [install guide](https://muse.aipi.com/guide.html) · [restore](https://muse.aipi.com/restore.html) |
| Firmware for this device | [aipi-cloud/muse-gadget-sdk](https://github.com/aipi-cloud/muse-gadget-sdk) |
| Serial console commands | [Firmware contract](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/docs/FIRMWARE_CONTRACT.md) |
| Building ESP32 firmware | [ESP32 SDK README](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/README.md) |
| Upstream SDK from Meta | [facebookincubator/muse-gadget-sdk](https://github.com/facebookincubator/muse-gadget-sdk) |
| SDK tokens and terms | [Tokens](https://gadgets.muse.ai/settings/sdk-tokens) · [Gadget SDK Terms](https://gadgets.muse.ai/sdk-terms) |

## Licence

[MIT](LICENSE). Use the code however you like.

## Disclaimer

A personal, unofficial project. Not affiliated with or endorsed by AIPI or
Meta. Flashing firmware is at your own risk.

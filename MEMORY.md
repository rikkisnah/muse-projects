# MEMORY.md

Decisions and lessons that are not obvious from the code. Newest first.

## 2026-12-16

- **The device name is "AIPI Lite EVO"**, not "API LiteEVO". Searching for the
  wrong spelling finds nothing.
- **There is no Python SDK for this device.** The `musegadget` Python package
  is for Linux gadgets (Raspberry Pi). From a Mac, the only documented
  interface is the USB serial console.
- **The serial console cannot display text or speak a phrase.** A real
  on-screen "Hello, world" needs custom firmware (C, ESP-IDF).
- **Opening the serial port restarts the device**, even with DTR and RTS off.
  The first `>status` reply therefore always says `Offline`; it reaches
  `Connected` about 13 seconds later. This looked like a connection fault
  until a 30-second watch showed otherwise.
- **The repo is for sharing with outside people.** One numbered folder per
  project, each with its own README; root README is the index and carries the
  links to public docs. Keep personal details (device ID, Wi-Fi name) out.
- **The boot log leaks secrets**: Wi-Fi name and the first characters of the
  SDK token. Redact before sharing or saving output.
- **The device only appears on USB when powered and on a data cable.** With
  nothing attached, the Mac shows no `/dev/cu.usbmodem*` port at all.
- **Decision:** keep the hello world read-only (`>status` only) so it can be
  run at any time without changing the device.

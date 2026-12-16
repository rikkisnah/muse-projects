# TASKS.md

## Done

- [x] 2026-12-16: Identify the device (AIPI Lite EVO on Muse Gadgets firmware)
- [x] 2026-12-16: Confirm it is reachable over USB serial from the Mac
- [x] 2026-12-16: `hello_world.py`: send `>status`, print the reply

## Next

- [ ] Confirm the device reaches Muse's server after boot (`hatch.state` in
      `>status` should leave `Offline`); if not, check Wi-Fi and pairing in
      the Muse app
- [ ] Decide the next goal: stay on the serial console, or build custom
      firmware to show "Hello, world" on the screen

## Ideas

- [ ] Set up ESP-IDF v6.0.1 and build the stock `aipi` profile unmodified
- [ ] Add a custom firmware command that draws text on the display
- [ ] Small Python monitor that tails the serial log with secrets redacted
- [ ] Try `>tts?` and document the reply

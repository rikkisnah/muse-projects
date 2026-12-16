# TASKS.md

## Done

- [x] 2026-12-16: Identify the device (AIPI Lite EVO on Muse Gadgets firmware)
- [x] 2026-12-16: Confirm it is reachable over USB serial from the Mac
- [x] 2026-12-16: `hello_world.py`: send `>status`, print the reply
- [x] 2026-12-16: Restructure as a set of shareable projects: `01-hello-world/`
      with its own README, root README as index with public doc links
- [x] 2026-12-16: Confirm the device reaches Muse after boot (it does, in
      about 15 seconds)
- [x] 2026-12-16: Add MIT licence

## Next

- [ ] Pick project 02: stay on the serial console, or build custom firmware
      to show "Hello, world" on the screen

## Ideas

- [ ] Set up ESP-IDF v6.0.1 and build the stock `aipi` profile unmodified
- [ ] Add a custom firmware command that draws text on the display
- [ ] Small Python monitor that tails the serial log with secrets redacted
- [ ] Try `>tts?` and document the reply

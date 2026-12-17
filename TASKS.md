# TASKS.md

## Done

- [x] 2026-12-16: Identify the device (AIPI Lite EVO on Muse Gadgets firmware)
- [x] 2026-12-16: 01 Hello world: `>status` over USB
- [x] 2026-12-16: Repo laid out as shareable numbered projects; MIT licence
- [x] 2026-12-16: Fix 01 so opening the port no longer restarts the device
- [x] 2026-12-16: 02 Chat with Muse: typed turns over USB, tested
- [x] 2026-12-16: Install ESP-IDF v6.0.1, clone AIPI's fork, build `aipi`
- [x] 2026-12-16: Full flash backup taken and verified region by region
- [x] 2026-12-16: 03 Hello firmware: `>hello` and `hello.say`, flashed, both
      paths tested (console answered; Muse called the command over Wi-Fi)
- [x] 2026-12-16: 04 Muse draws hello: `display.draw_url`, tested
- [x] 2026-12-16: 05 Linux gadget hello: script and patch written, unit
      tests pass
- [x] 2026-12-16: `CONTEXT.md` rewritten as the knowledge base with public
      sources per section

- [x] 2026-12-16: Diagnose "note sent, nothing happens": Muse was waiting
      for approval in the app; documented in project 04 and `CONTEXT.md`

## Next

- [ ] Look at the screen while running `03-hello-firmware/say_hello.py` and
      confirm the greeting reads well (nobody has seen it yet: the commands
      report success, but the screen was not in view)
- [ ] Add photos of the screen to the READMEs of 03 and 04
- [ ] Run project 05 on a real Linux machine and remove its "untested" note
- [ ] Decide whether to keep the self-built firmware or return to AIPI's

## Ideas

- [ ] Show text without the approval card: a firmware command such as
      `display.show_text` (title and a few lines), so "put my next meeting
      on the gadget" needs no image upload
- [ ] A small script that makes a picture, pushes it to a public address
      and prints the sentence to say to Muse

- [ ] Spoken hello: configure text-to-speech with `>tts.*` so replies are
      read aloud
- [ ] Hello from a button: a firmware change that sends a message to Muse
      when a button is pressed
- [ ] Bench build with screenshots (`MUSE_BENCH=1`) so the screen can be
      captured over USB for the READMEs
- [ ] Try the SDK's desktop simulator for screen changes without flashing
- [ ] A terminal chat loop on top of project 02
- [ ] Long messages in project 02 with `>chat+=`
- [ ] Small Python monitor that tails the serial log with secrets redacted
- [ ] Replace the on-screen character with `tools/muse/avatar.py`
- [ ] Offer the `hello.say` patch upstream as an example

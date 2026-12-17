# 04 · Muse draws hello

Ask your Muse to put a "Hello, world!" picture on the device's screen. The
request travels the way the SDK is designed to work: you talk to Muse, Muse
calls a command on your gadget over Wi-Fi, and the gadget acts. **No USB
cable and no custom firmware are needed.**

```
you ──► Muse ──► (internet) ──► gadget: display.draw_url ──► screen
```

![The picture: Hello, world! in white on dark blue with a yellow sun](hello.jpg)

## What you need

- The device paired and connected to Muse (project
  [01](../01-hello-world/) shows `muse Connected`)
- Nothing else for the quick version; Python 3.9 or later to make your own
  picture

## The quick version

Hold the talk button on the device, or type in the Muse app, and say:

> Draw this image on my gadget:
> https://raw.githubusercontent.com/rikkisnah/muse-projects/main/04-muse-draws-hello/hello.jpg

The picture replaces the character on the screen. Because this picture is
already online, Muse draws it without asking for approval. To bring the
character back, press the talk button or ask:

> Show the animation on my gadget again.

If you prefer to type from a computer, [project 02](../02-chat-with-muse/)
sends the same request:

```bash
python ../02-chat-with-muse/chat_with_muse.py "Draw this image on my gadget: https://raw.githubusercontent.com/rikkisnah/muse-projects/main/04-muse-draws-hello/hello.jpg"
```

## Approvals: why "nothing happens" when Muse makes the picture

There are two different requests here, and they behave differently:

| You ask | What Muse does | Approval card |
|---------|----------------|---------------|
| "Draw this image: `https://…`" (already online) | Calls the gadget's `display.draw_url` directly | No |
| "Draw a sunrise" (Muse creates it) | Creates the image, **uploads it with a shell command**, then calls `display.draw_url` | **Yes, every time** |

The card for a shell command is tied to that exact command and offers
"approve once" only. There is no "remember" option, so it comes back for
every new picture. Muse described this as a limitation of the app that it
cannot switch off.

Until you answer the card, nothing reaches the gadget. On the device it
looks like this:

1. You speak. The screen says `NOTE SENT - WAITING FOR MUSE`.
2. Nothing else happens. After a while the device gives up waiting and its
   log shows `NO REPLY FROM MUSE`.
3. Other requests seem stuck too, because Muse is still waiting for you.

Open the Muse app and approve; the picture then appears.

Ways around it:

- **Use pictures that are already online.** Make them yourself with
  `make_hello_image.py`, put them at a public address, and give Muse the
  address. No card.
- **Keep the phone nearby** when asking Muse to invent a picture.
- **Skip pictures for text.** A firmware command that shows text, like
  `hello.say` in [project 03](../03-hello-firmware/), needs no upload.

Other kinds of card (for example for browsing or mail) can offer "Allow
always", and the Muse app lists standing permissions under Settings >
Permissions.

All of this was **observed** on 2026-12-16, and the explanation of the card
was given by Muse itself when asked. No public page documenting approvals
was found.

Even when approved, a picture Muse creates takes a minute or more. A
sunrise drawn this way came back as a 128 x 128 JPEG of 2,896 bytes, drawn
in 888 ms.

## Make your own picture

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python make_hello_image.py                       # writes hello.jpg
python make_hello_image.py "Hi, Ada!" ada.jpg
```

Then put the file anywhere with a public web address (a public GitHub repo
works: use the `raw.githubusercontent.com` address) and give Muse that
address. The device downloads the picture itself, so the address must be
reachable from the internet, not just from your computer.

## What the device accepts

The gadget tells Muse about a command called `display.draw_url`. For this
board its rules are:

| Rule | Value |
|------|-------|
| Screen | 128 x 128 pixels, colour |
| Format | **Baseline** JPEG. Progressive JPEGs are not decoded |
| Size | Same as the screen looks best; larger ones are shrunk by 2, 4 or 8 |
| Address | `http://` or `https://`; plain `http://` uses the least device memory |
| Alternative format | Raw RGB565, high byte first, 256 bytes per row |

`make_hello_image.py` saves with `progressive=False` for that reason. The
SDK has a more general converter,
[`image_for_display.py`](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/tools/image_for_display.py).

## Other things Muse can already do with the gadget

These commands are built into the standard firmware. Ask in plain words;
Muse picks the command from its description.

| Ask Muse | Command it calls |
|----------|------------------|
| "How is my gadget's battery?" | `device.health` |
| "What devices are on my home network?" | `device.discover` |
| "Draw this image on my gadget: …" | `display.draw_url` |
| "Show the animation again." | `display.show_animation` |

To see the list your own gadget offers:

> List the names of the commands my gadget offers you.

Where these are defined in the firmware:
[`build_register_json()` in `noise_control.cpp`](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/main/noise_control.cpp).
To add a command of your own, see [project 03](../03-hello-firmware/).

## If it does not work

| What happens | Likely cause |
|--------------|--------------|
| The screen says `NOTE SENT - WAITING FOR MUSE` and stays there | An approval card is waiting in the Muse app. Expected every time Muse creates the picture itself |
| Muse says it has no such gadget or command | The device is offline; check with project 01 |
| Muse reports a fetch or decode error | The address is not public, or the JPEG is progressive |
| The picture is cut off | It is larger than 128 x 128 and not square |

## Things to try next

- Ask Muse to make a picture itself and draw it: "Draw a tiny sunrise on my
  gadget."
- Generate a picture with today's date and have Muse show it each morning.
- Draw a QR code.

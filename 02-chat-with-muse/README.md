# 02 · Chat with Muse

Type a message to your Muse from Python and read the answer, with the device
as the go-between. The reply also appears on the device's screen.

```
$ python chat_with_muse.py
You:  Reply with exactly these two words and nothing else: Hello, world!
Muse: Hello, world!

$ python chat_with_muse.py "What is 6 times 7? Answer with just the number."
You:  What is 6 times 7? Answer with just the number.
Muse: 42
```

Your computer needs no token and no account setup: the device is already
paired, so it sends the text to Muse for you and passes the reply back down
the USB cable. Nothing is flashed and no setting on the device is changed.

## What you need

- Everything from [01 · Hello world](../01-hello-world/), working
- The device connected to Muse (project 01 shows `muse Connected`)

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python chat_with_muse.py                      # asks Muse to say hello
python chat_with_muse.py "your message here"
python chat_with_muse.py --face happy         # only change the face
```

`--face` takes `idle`, `listening`, `thinking`, `speaking`, `error` or `happy`.

Each message is a real turn with your Muse, the same as speaking to it, so it
shows up in your Muse conversation history.

## How it works

The firmware's serial console has a `chat` command. The conversation over the
cable looks like this:

| Direction | Line | Meaning |
|-----------|------|---------|
| computer → device | `>chat=What is 6 times 7?` | Send this as a typed turn |
| device → computer | `@chat {"type":"ack","bytes":19}` | The device has the line |
| device → computer | `@chat {"type":"sent","bytes":19}` | Muse has the message |
| device → computer | `@chat {"type":"text","text":"42"}` | A piece of the reply; there can be many |
| device → computer | `@chat {"type":"message_done"}` | That message is finished |
| device → computer | `@chat {"type":"done","complete":true}` | The turn is over |

An `{"type":"error","text":"..."}` line can arrive at any point, for example
`BUSY WITH A VOICE TURN` if someone is holding the talk button.

Two details in the script are worth copying into your own code:

- **Read with one reader for the whole turn.** `ack` and `sent` often arrive
  in the same chunk of bytes. If you start a fresh read for each one, the
  second line is thrown away with the first reader's leftovers and you wait
  for a line that already came.
- **Escape the message.** A newline would end the console line early, so
  newlines, tabs and backslashes are written as `\n`, `\t` and `\\`.

This script sends one line of up to 480 bytes. Longer messages are sent in
pieces with `>chat+=` followed by a final `>chat=`; the SDK's own
[`chat.py`](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/tools/muse/chat.py)
does that, checks for lost lines and can be imported as a library
(`Board(port).chat("...")`). The firmware side is described in the
[ESP32 agent guide](https://github.com/aipi-cloud/muse-gadget-sdk/blob/main/esp32/AGENTS.md).

## If it does not work

| Message | Likely cause |
|---------|--------------|
| `No 'ack' from the device` | The firmware is too old for serial chat, or another program holds the port |
| `No 'sent' from the device` | The device is not connected to Muse; check with project 01 |
| `Muse said: MUSE NOT SET UP` | The device is not paired; pair it in the Muse app |
| `Muse said: BUSY` or `BUSY WITH A VOICE TURN` | A voice turn or another chat is in progress; try again |
| `Muse said: INTERRUPTED` | Another turn started before this one finished, for example someone pressed the talk button |
| `Muse said: CAN'T REACH MUSE` | The chat connection was down for a moment; wait a few seconds and try again |
| `ack` and `sent` arrive, then nothing for minutes | Muse is busy, often waiting for you to approve an earlier request in the Muse app. See [project 04](../04-muse-draws-hello/#approvals-why-nothing-happens-the-first-time) |

## Things to try next

- Ask Muse for the weather and print only the temperature.
- Send the output of a command: `python chat_with_muse.py "Summarise: $(uptime)"`.
- Make a loop that reads lines from the keyboard, for a terminal chat.
- Support long messages with `>chat+=`.

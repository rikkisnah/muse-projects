# 05 · Linux gadget hello

A hello world for the other half of the Muse Gadgets SDK: the **Linux Device
SDK**, which is written in Python and turns a Raspberry Pi or any Linux
computer into a Muse gadget of its own. No AIPI device and no USB cable are
involved.

It shows both directions:

| Direction | What | File |
|-----------|------|------|
| Gadget → Muse | The machine sends "Hello, world!" into your Muse chat | [`hello_from_gadget.py`](hello_from_gadget.py) |
| Muse → gadget | Muse calls a new `hello.say` command on the machine | [`hello-linux.patch`](hello-linux.patch) |

> **Status: not yet run on real hardware.** The author had no Linux gadget to
> hand. The patch's unit tests pass (20 of 20, run on macOS with pytest), and
> the script was checked only as far as its "not installed" message. The
> steps below follow the SDK's own documentation. If you run it, please
> report what happens.

> **Read this first.** A Linux gadget gives Muse the same access to the
> machine as the account you install it for. Its built-in `system.run`
> command runs shell commands. Use a spare machine or an account without
> sudo. See the SDK's
> [Linux README](https://github.com/facebookincubator/muse-gadget-sdk/blob/main/linux/README.md).

## What you need

- A Raspberry Pi 3B+, 4, 5 or Zero 2 W, or another Linux computer with
  Bluetooth LE
- Raspberry Pi OS Bullseye or later, Debian 11 or later, or Ubuntu 22.04 or
  later; Python 3.9 or later
- An account with sudo for the install
- An [SDK token](https://gadgets.muse.ai/settings/sdk-tokens) and the Muse
  phone app

macOS is not supported as a gadget.

## 1. Install and pair

On the Linux machine, as the account Muse should use:

```bash
curl -fsSL https://raw.githubusercontent.com/facebookincubator/muse-gadget-sdk/main/linux/install.sh -o install.sh
less install.sh                         # read it before running it
bash install.sh --sdk-token mgst_…
```

When the installer says pairing is open, add the device in the Muse app
(Settings > Devices, with Developer mode on). It appears as
`MuseGadgetXXXXXX`. Check it afterwards:

```bash
sudo musegadget info                    # name, node id, pairing state
sudo systemctl status musegadget
```

## 2. Gadget → Muse

Copy `hello_from_gadget.py` to the machine and run it:

```bash
python3 hello_from_gadget.py
python3 hello_from_gadget.py "The washing machine has finished."
```

The message appears in your Muse chat. The script holds no credentials: it
runs `musegadget send-user-msg`, which passes the text to the already-paired
service over a local socket. This is the building block for any "tell me
when…" project: a sensor, a cron job, a webhook.

## 3. Muse → gadget

The patch adds a `hello.say` command, with an optional `name`, that returns a
greeting and the machine's hostname.

```bash
git clone https://github.com/facebookincubator/muse-gadget-sdk.git
cd muse-gadget-sdk
git apply /path/to/muse-projects/05-linux-gadget-hello/hello-linux.patch
cd linux
bash install.sh --from .                # install your changed copy
```

Muse sees the new command once the service restarts. Then ask it:

> Use hello.say on my Linux gadget to greet Ada.

Expected result: `{"greeting": "Hello, Ada!", "from": "<hostname>"}`.

### What the patch changes

Two edits in `linux/src/musegadget/executor.py`, plus three tests:

```python
COMMAND_SPECS = {
    ...
    "hello.say": {
        "description": "Hello world: returns a greeting from this machine, with its hostname.",
        "required": {},
        "optional": {
            "name": {"type": "string", "description": 'Who to greet, up to 40 characters. Defaults to "world".'},
        },
    },
}
```

```python
# in Executor.run
if command == "hello.say":
    return say_hello(params)
```

It is the same idea as the firmware command in
[project 03](../03-hello-firmware/): describe the command so Muse knows when
to call it, then handle it. Here both halves are in one Python file. The
SDK's guide is
[Adding a command](https://github.com/facebookincubator/muse-gadget-sdk/blob/main/linux/AGENTS.md#adding-a-command).

To run the tests without a gadget, from the `linux` directory:

```bash
python3 -m venv .venv && .venv/bin/pip install pytest .
.venv/bin/python -m pytest tests/test_executor.py
```

## Good to know

- Commands that touch the machine must run in a child process as the chosen
  account, not as root. `hello.say` touches nothing, so it does not need to.
- A message from the gadget is at most 256 KB.
- `musegadget send-user-msg --session-id <uuid> "…"` posts into a side chat
  instead of the main one.
- To remove everything: `bash install.sh --uninstall` (add `--purge` to
  forget the pairing).

## Things to try next

- Send the machine's temperature every morning with cron.
- Add a command that returns the last line of a log file.
- Read the SDK's complete example,
  [`pebble_ring_bridge.py`](https://github.com/facebookincubator/muse-gadget-sdk/blob/main/linux/examples/pebble_ring_bridge.py),
  a webhook listener that forwards notes to Muse.

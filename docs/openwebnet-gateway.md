# OpenWebNet, the gateway's own protocol

A MyHOME installation is not only the SCS bus. Most installations also have an **IP gateway**
(a BTicino/Legrand box such as the F454, or a software server such as MyHOME_Suite) that sits on
the SCS bus on one side and on the home network on the other, and speaks a different, open
protocol called **OpenWebNet**. This page is about that gateway protocol, not about the SCS bus
itself (see [the SCS bus](scs-bus.md) for that). It is general knowledge about the protocol,
published by BTicino itself and by the community; nothing here is specific to any one
installation.

## It is not telnet

OpenWebNet looks a little like telnet because both are plain text over a raw TCP connection, but
they are not the same thing. Telnet is a terminal protocol with its own option negotiation
(window size, echo mode, and so on); OpenWebNet has none of that. It is just lines of ASCII text
on a socket, normally **TCP port 20000**. In Python, a plain `socket.create_connection((host,
20000))` is enough: no telnet library, no special handshake beyond what is described below.

## Frames

Every frame starts with `*` and ends with `##`. The two shapes that matter here:

* **Command/event**: `*WHO*WHAT*WHERE##`, e.g. `*1*1*15##` turns lighting point 15 on.
* **Dimension** (request or reply with a measured value): `*#WHO*WHERE*DIMENSION*value...##`.

`WHO` says the domain: `1` lighting, `2` automation (shutters), `4` heating, `5` alarm, `6`/`7`
video door entry, `13` gateway management, `18` energy, and more. `WHERE` is the point or group
address, set up when the installation was configured. `WHAT` is the state or command; for
lighting `0` is off, `1` is on, `2`-`10` are dimmer levels.

## Sessions

Opening a connection and sending one of three frames chooses what the session is for:

| Frame | Session | What it can do |
|---|---|---|
| `*99*0##` | Command | Send commands, and get their replies |
| `*99*1##` | **Monitor** (event) | Only receive events that happen on the bus. Cannot send a command: nothing in the protocol lets it |
| `*99*9##` | Command + event | Both |

`tools/owmonitor.py` in this repository only ever opens a monitor session, by design: it has no
code path that can send a command.

## Logging in

Right after connecting, the gateway sends `*#*1##` as a greeting. Two schemes exist:

* **OPEN (legacy, numeric password).** The gateway sends a challenge `*#nnnnnnnnn##` (a random
  number). The client runs a published algorithm (`own_hash` in `owmonitor.py`) on the password
  and the challenge and sends `*#result##` back. The documented factory default password on many
  installations is **12345**; if an installation still uses it, that is the one thing worth
  fixing before anything else, exactly like a router left on `admin`/`admin`.
* **SHA based (newer firmware).** The gateway answers with `*98*1##` (or `*98*2##` for SHA-256)
  instead of a numeric challenge, and expects an HMAC exchange. `owmonitor.py` recognises this
  and stops: it only supports the legacy OPEN scheme for now.

## What a gateway says when nobody touches anything

Even an idle installation is not silent. On the systems this project has listened to, two things
repeat on their own, roughly every 20 to 25 seconds:

* a `WHO 13` (gateway management) frame, which looks like a keep alive or clock tick from the
  gateway itself;
* a handful of dimension replies (`*#...`) from a few devices reporting their own state, as if
  they were being polled or were announcing themselves periodically.

So if you connect a monitor session and see frames without touching a single switch, that is
expected, not a sign that someone else is operating the installation.

## Exploring your own installation

`tools/owmonitor.py`:

1. Opens a monitor session and logs in with the OPEN scheme, once; it stops rather than retry if
   the gateway refuses.
2. Writes every frame to a log file, raw and in plain words: what kind of device, which address,
   which command or value (lighting, shutters, heating, alarm, buttons, energy, gateway clock).
   What it cannot name is printed as `unknown`, with the numbers. Frames of `WHO 1022` are in that
   group: they are not in the public documents.
3. Can build a small local map from `WHO`/`WHERE` to names you choose, with `--learn names.json
   --ask`: the first time it sees a new address it asks you what it is, and remembers your answer
   for next time. That file is yours, lives only on your computer, and is never part of this
   repository.

```
python tools/owmonitor.py <gateway IP> --seconds 300 --learn my-house.json --ask
```

Use it only on an installation you own or have explicit permission to look at. A monitor session
cannot send a command, by construction, but reading an installation you do not have permission
for is still not something to do with this tool.

# Panels and MyHOME_Suite

Notes from the BTicino guides (MyHOME_Up guide, automation guide R G9499/1), the F454 sheet and Legrand's OpenWebNet documents. Check the current datasheet before buying or replacing anything: product codes change.

## Sizing the bus

* Total absorption below 600 mA: E49 supply. Between 600 and 1200 mA: E46ADCN.
* Above 1200 mA, or large installations: separate segments, each with its own supply, joined with F422 interfaces in "physical expansion" mode. At most 4 interfaces (5 segments) and never two in parallel on the same bus.
* 250 m from the supply to the farthest device, 500 m of cable in total. Half of that with UTP5.
* Place the supply near the middle of the line.

## DIN modules mentioned in the guides

| Code | What it is |
|---|---|
| E46ADCN, E49 | power supplies |
| F411U1, F411U2 | relay actuators (lights, shutters) |
| F411/4 | 4 independent relays |
| F418U2 | 2 channel dimmer |
| F415, F416U1, F417U2 | DIN dimmers |
| F413N | 0-10 V output |
| F401 | shutters with position memory |
| F522, F523 | actuators with measurement and load control |
| F422 | SCS/SCS interface |
| F454 | audio/video web server and gateway, 18-27 V, 125 mA max |
| MH202 | scenario programmer, also works as gateway |
| MyHOMEServer1 | current server for MyHOME_Up |

## Configuring

1. **Physical**: configurator plugs in the device (A, PL, M, G).
2. **App** (MyHOME_Up, Home + Project) with MyHOMEServer1.
3. **MyHOME_Suite** on a PC, through the web server. BTicino distributes it for free; several users report the download is hard to find today. Do not get it from third party download sites.

Save the project read from the installation before writing a new one.

## Passwords

A web server has more than one. The **OPEN password** is numeric and is the one MyHOME_Suite and OpenWebNet clients use; the factory value is 12345 and should be changed. The **web pages** have their own user and administrator credentials, set in the configuration software; the F454 manual describes a reset that sends a code by email, so it needs the email address to have been configured.

## OpenWebNet

If the installation already has a gateway (F454, MyHOMEServer1, MH202), you may not need this board at all: talk to the gateway on TCP port 20000.

* Command: `*WHO*WHAT*WHERE##`. Example: `*1*1*12##` switches on light 12.
* Status request: `*#WHO*WHERE##`.
* Replies: `*#*1##` accepted, `*#*0##` rejected.
* WHO: 0 scenarios, 1 lighting, 2 automation (shutters), 4 heating, 5 alarm, 7 video, 13 gateway, 15 and 25 CEN buttons, 18 energy.
* Authentication: numeric password on older gateways, HMAC on newer ones.

OpenWebNet is the gateway's protocol. The bytes on the bus are different.

The official documents are on [Legrand's developer site](https://developer.legrand.com/local-interoperability/).

## Looking at a gateway without touching it

`tools/owmonitor.py` opens a *monitor* session on a MyHOME gateway (OpenWebNet, TCP port 20000) and writes every event to a log. A monitor session only listens: the script has no code that sends a command. It logs in once with the OPEN password (typed at the prompt, never stored) and stops if the gateway refuses or asks for the newer SHA login. Only use it on a system you own or may look at.

    python tools/owmonitor.py 192.168.1.x --seconds 120

What a gateway of the kind this project looks at does on its own: about every 22 seconds a frame of the gateway group (WHO 13), followed by bursts of status frames from the same few devices. That is why a bus that nobody touches is not silent. A log of a few minutes was matched with the oscilloscope captures.

# Ordering from JLCPCB

**Measure your bus first** (see [measurements](measurements.md)). Revision 1.2 has not been built yet.

## Files in `production/`

* `gerbers-jlcpcb.zip`: the bare board. 2 layers, 1.6 mm, black solder mask like the renders.
* `bom-jlcpcb.csv` and `cpl-jlcpcb.csv`: assembly, top side.
* `hand-soldered.csv`: parts left out of the assembly on purpose. Buy them and solder them yourself: the bus terminal and its plug, the UART header, the isolated converter, three SMD inductors, the 100 µF capacitor, the resettable fuse, the TVS and the 2512 resistor. The holes and pads are on the board.

## Before confirming

1. In JLCPCB's placement preview check pin 1 of every IC and the cathode of diodes and LEDs. Rotation corrections are in `hardware/rotations.json`, but the preview is the last chance.
2. Check stock: `python hardware/prices.py 5`.

## What the price is made of

Estimate for 5 boards, not a quote (late 2026). Most of it is fixed:

| | USD |
|---|---|
| Bare boards | about 5 to 10 |
| Assembly setup (Standard, probably required by the ESP32 module) | about 25 |
| Stencil | about 8 to 16 |
| Extended part fee, 9 parts at about 3 | about 27 |
| Components, 5 boards | about 27 |
| Shipping | 20 and more |

Things that lower it: fewer unique extended parts (done: from 21 to 9), soldering the big parts yourself (done), more boards per order (the fixed part is split). Things that do not: fewer components, the price of which is a small share.

## Bring up

1. USB only: PWR LED on, the ESP32 shows up as a serial port.
2. Bus side only, from a 27 V supply limited to 50 mA: BUS ON LED, about 30 mA in total, 5 V on the converter output.
3. Pull the bus down briefly through 100 to 470 Ω and watch `CMP` and GPIO3.
4. On the real bus: decode telegrams, then check picture and audio on a video system with the board plugged and unplugged.
5. Check `GATE` while the firmware sends test pulses.

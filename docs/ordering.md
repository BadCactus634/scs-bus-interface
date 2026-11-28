# Ordering from JLCPCB

**Measure your bus first** (see [measurements](measurements.md)). Revision 1.0 has not been built yet.

## Files in `production/`

* `gerbers-jlcpcb.zip`: upload for the bare board. 2 layers, 1.6 mm. Black solder mask looks like the renders.
* `bom-jlcpcb.csv` and `cpl-jlcpcb.csv`: for assembly, top side.
* `hand-soldered.csv`: the bus terminal J1, the UART header J3 and the terminal plug. They are through hole and not in the assembly files: buy them and solder them yourself.

## Before confirming

1. In JLCPCB's placement preview check pin 1 of U1 to U7, Q1, and the cathode of every diode and LED. The rotation corrections were computed against JLCPCB's own footprints (`hardware/rotations.json`), but the preview is the last chance.
2. Check stock again: `python hardware/prices.py 5`.

## Cost

Estimate, not a quote (late 2026): components about 5.5 USD per board; 21 extended parts with a loading fee each; the ESP32 module will probably require Standard assembly. For 5 assembled boards expect roughly 140 to 210 USD before shipping and VAT. JLCPCB lets you assemble only 2 of the 5 boards.

## Bring up

1. Look at the board. USB only: PWR LED on, the ESP32 shows up as a serial port.
2. Bus side only, from a 27 V supply limited to 50 mA: BUS ON LED, about 6 mA, 3.3 V at the output of U1.
3. Pull the supply down briefly through 100 to 470 Ω and watch `CMP` and GPIO3.
4. On the real bus with **TX EN open**: decode telegrams. On a video system, check picture and audio with the board plugged and unplugged.
5. Check `GATE` while the firmware sends test pulses, then close TX EN.

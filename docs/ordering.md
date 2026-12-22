# Ordering from JLCPCB

Revision 2.3 has not been built yet: the first order is a prototype run. Five bare boards is the minimum, of which
only two need to be assembled.

If the board is going on a video door entry system, [measure it](measurements.md) before ordering: the result can
still change the hardware.

## Files in `production/`

| File | What |
|---|---|
| `gerbers-jlcpcb.zip` | the bare board, drill file included |
| `bom-jlcpcb.csv` | parts JLCPCB mounts: everything except the bus socket J1 and the UART header J3 |
| `cpl-jlcpcb.csv` | where they go |

## Step by step

1. Go to jlcpcb.com, sign in, **Add gerber file** and upload `gerbers-jlcpcb.zip`.
2. Check the preview: 85.6 x 30.8 mm, 4 layers, with the notch in one corner.
3. Board options: quantity 5, thickness 1.6 mm, PCB colour black, silkscreen white, surface finish LeadFree HASL, outer copper 1 oz. Leave the rest as proposed.
4. Switch on **PCB Assembly**: assembly side **Both sides**, quantity 5, or 2 if you only want two boards populated (the others come bare, and you save their
   parts). Choose **Standard**: Economic only does one side.
   Standard asks for at least 70 x 70 mm, so JLCPCB adds two edge rails to a smaller board: accept them (on the long sides) and snap them off.
5. **Next**, then upload `bom-jlcpcb.csv` as BOM and `cpl-jlcpcb.csv` as CPL.
6. In the part list every line must be matched and in stock: 46 lines. The through hole converter U8
   is soldered by hand by JLCPCB, for a small labour fee. The bus socket J1 is not in the list: you solder it. J3 stays empty.
7. **Placement preview**: this is the step that matters. Check pin 1 of U1 to U8 and Q1, the cathode bar of the diodes and of the TVS D2, the polarity of
   the LEDs and of the capacitor C16, and that J2 (USB) points out of the board. If a part is turned, rotate it in the preview.
   Look at both sides: U1 to U5 and Q1 are on the back, and rotations on the back are the easiest thing to get wrong.
8. Product description: electronic development board, hobby use. Add to cart, choose shipping, pay. Wait for their engineering check and answer if they ask about a part.

## What to buy separately

The bus terminal, socket and plug: 2 poles, 5.08 mm pitch, the very common 2EDG family, usually sold
as a pair. Take the **right angle (90 degrees)** socket, not the straight one (LCSC: socket C441204,
plug C440880, about 0.20 USD for the two; pairs sold online are the same thing). Solder the two pins of the socket into J1 with its mouth towards the board edge; the
plug is the part you screw the two wires into. 3.81 mm terminals look the same and do not fit.

**A WiFi antenna**: the board does not work over WiFi without one. Either a 2.4 GHz stick-on antenna with an
IPEX 1 (U.FL) plug, inside the case, or an IPEX 1 to RP-SMA female bulkhead cable plus an RP-SMA male 2.4 GHz antenna,
outside the panel. See [WiFi antenna](board.md#wifi-antenna).

## What the price is made of

Estimate for 5 boards, not a quote (late 2026). Most of it is fixed:

| | USD |
|---|---|
| Bare boards, 4 layers | see the quote |
| Assembly setup, Standard, both sides (25 for one side) | about 51 |
| Stencil | about 8 to 16 |
| Extended part fees, about 3 for each extended part type | about 63 (21 types) |
| Hand soldering of the through hole parts | about 5 |
| Components, 5 boards | about 55 (the converter alone is about 24) |
| Shipping | 20 and more |

Check stock before ordering: `python hardware/prices.py 5`.

## Case

Print `case/case-base.stl` and `case/case-lid.stl` yourself (PETG or ASA), or order them from a 3D printing service (JLC3DP takes the same STL files). See [case](case.md).

## Bring up

1. Antenna connected, USB only: PWR LED on, the ESP32 shows up as a serial port.
2. Bus side only, from a 27 V supply limited to 50 mA: BUS ON LED, about 30 mA in total, 5 V on the converter output.
3. Pull the bus down briefly through 100 to 470 Ω and watch `CMP` and GPIO3.
4. On the real bus: decode telegrams, then check picture and audio on a video system with the board plugged and unplugged.
5. Check `GATE` while the firmware sends test pulses, and compare the depth of your pulses with those of the other devices.

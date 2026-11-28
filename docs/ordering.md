# Ordering from JLCPCB

Revision 1.3 has not been built yet: the first order is a prototype run. Five assembled boards is the minimum.

## Files in `production/`

| File | What |
|---|---|
| `gerbers-jlcpcb.zip` | the bare board, drill file included |
| `bom-jlcpcb.csv` | parts JLCPCB mounts |
| `cpl-jlcpcb.csv` | where they go |
| `hand-soldered.csv` | parts you buy and solder yourself |

## Step by step

1. Go to jlcpcb.com, sign in, **Add gerber file** and upload `gerbers-jlcpcb.zip`.
2. Check the preview: 80 x 62 mm, 2 layers.
3. Board options: quantity 5, thickness 1.6 mm, PCB colour black, silkscreen white, surface finish LeadFree HASL, outer copper 1 oz. Leave the rest as proposed.
4. Switch on **PCB Assembly**: assembly side **Top**, quantity 5. Choose **Standard** if Economic refuses the ESP32 module.
5. **Next**, then upload `bom-jlcpcb.csv` as BOM and `cpl-jlcpcb.csv` as CPL.
6. In the part list every line must be matched and in stock: 36 lines. The parts of `hand-soldered.csv` are not in the BOM on purpose.
7. **Placement preview**: this is the step that matters. Check pin 1 of U1 to U7 and Q1, the cathode bar of the diodes, the polarity of the LEDs, and that J2 (USB) and J4 (Qwiic) point out of the board. If a part is turned, rotate it in the preview.
8. Product description: electronic development board, hobby use. Add to cart, choose shipping, pay. Wait for their engineering check and answer if they ask about a part.

Buy the parts of `hand-soldered.csv` (LCSC accepts the same codes). The bus terminal also needs its plug.

## Solder yourself

Bus terminal J1 and UART header J3, the converter U8, the inductors L1 to L4, the capacitor C16 (mind the polarity), the fuse F1, the TVS D2 (mind the cathode) and the resistor R13. The converter body goes over its printed outline, pin 1 on the square pad.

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

Check stock before ordering: `python hardware/prices.py 5`.

## Case

Print `case/case-base.stl` and `case/case-lid.stl` yourself, or order them from a 3D printing service (JLC3DP takes the same STL files). See [case](case.md).

## Bring up

1. USB only: PWR LED on, the ESP32 shows up as a serial port.
2. Bus side only, from a 27 V supply limited to 50 mA: BUS ON LED, about 30 mA in total, 5 V on the converter output.
3. Pull the bus down briefly through 100 to 470 Ω and watch `CMP` and GPIO3.
4. On the real bus: decode telegrams, then check picture and audio on a video system with the board plugged and unplugged.
5. Check `GATE` while the firmware sends test pulses, and compare the depth of your pulses with those of the other devices.

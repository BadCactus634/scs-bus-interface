# Changelog

## Licence

* 18 December 2026: licence changed from MIT to non commercial (PolyForm Noncommercial 1.0.0 for software, CC BY-NC-SA 4.0 for hardware and documentation).

## 2.3 (not built yet)

The bus front end is unchanged.

* JP1: cut it and the board takes no supply for the logic side from the bus, only from the USB. No copper under the cut on the next layer.
* Silkscreen: letters at least 1 mm high with strokes of 0.15 mm, as JLCPCB asks; no holes through the texts any more. `layout_checks.py` now
  checks size, pads, holes, parts and other texts.
* Case: the lid was in the way of the hook of the bus plug, so the plug could not go in. Fixed, and the check now uses the real shape of the plug.

## 2.2 (never built)

The bus front end is unchanged.

* The WiFi module is now the ESP32-C3-WROOM-02U: same chip and same GPIOs, but with a U.FL connector instead of the
  printed antenna. An antenna, inside the case or outside the panel, is now always needed.
* Placement around the module, routing and USB position redone.
* Case: a blind hole for an RP-SMA socket next to the USB opening.
* `sim/supply.py` also checks heavy WiFi traffic: it needs a bus of at least 22 V.

## 2.1 (never built)

The bus front end (input, receiver, transmitter, isolator) is unchanged.

* Qwiic connector and its pull ups removed.
* The UART header is no longer fitted: J3 is five bare holes, marked with the 50 mA it can give.
* R27 from 100 to 47 ohm, 0.75 W: with 100 ohm the supply from the bus would collapse at 20 V with WiFi always listening.
* New `sim/supply.py`: the ESP32 fed by the bus alone, from 18 to 27 V.
* Case: no opening for the Qwiic connector.

## 2.0 (never built)

Same circuit as 1.3, new board and new case.

* Board from 80 x 62 to 85.6 x 30.8 mm (4960 to about 2520 mm2): parts on both sides, 4 layers, two holes instead of four.
* A notch in one corner takes the bus plug, so it no longer sticks out.
* New case: two DIN modules, clips on a TH35 rail, no screws. The stepped shape and the terminal in a corner notch come from the case of
  Edoardo's gateway; the geometry is new.
* `hardware/outline.py` holds what board and case share, and `layout_checks.py` checks it.
* `fab.py` handles parts on the back; `fab.sh` makes all the production files.
* The bridge rectifier's courtyard now includes its pads.

## 1.3 (never built)

* From Edoardo's gateway board (mebb-it/scs-esp32), who simulated the front end: the receiver dividers R4 to R7 are
  now 0.1 % (with 1 % the threshold could miss a 2.8 V pulse), and the transmitter has a 50 mA PTC (F2) and R13 is
  82 ohm 2 W, so a shorted MOSFET cannot burn the resistor. The simulation checks both (38 checks).
* Silkscreen redone: name next to the bus terminal, smaller test point labels, superfluous texts
  removed; revision, waveform, author and features on the back.
* Bus terminal changed from 3.81 to 5.08 mm pitch (2EDG family), easy to find and cheap. Its socket is no longer fitted by JLCPCB:
  buy socket and plug as a pair and solder the two pins.
* Ground stitching on the logic side was missing (8 vias instead of about 150): fixed, plus a via next
  to the USB ESD protection. `layout_checks.py` now checks both.
* Production files: JLCPCB now mounts the through hole parts too.
* Receive threshold moved to about 1.45 V below idle (R5 4.99 k), after measuring a real system. The simulation now includes the measured pulse shape.
* Fixed the converter footprint: its body outline was mirrored with respect to the pins. The converter moved up 2 mm.
* Case: posts that hold the board down, USB opening that takes a plug.

## 1.2 (not built yet)

Powered from the bus through an isolated converter, always on. TX enable jumper, 3V3 link and bus power jumper removed. USB-C programs the ESP32-C3. Bigger board (80 x 62 mm), snap-fit case, cheaper to assemble (fewer extended parts, big parts soldered by hand).

## 1.0 (not built yet)

First revision: isolated receive and transmit front end, ESP32-C3, USB-C, UART header, Qwiic, three buttons, four LEDs.

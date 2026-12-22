# Changelog

## Licence

* 18 December 2026: licence changed from MIT to non commercial (PolyForm Noncommercial 1.0.0 for software, CC BY-NC-SA 4.0 for hardware and documentation).

## 1.3 (not built yet)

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

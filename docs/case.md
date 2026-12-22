# Case

`case/case.py` builds a DIN rail case with build123d: two modules (35 mm) wide, 90 mm high, 58 mm deep, in two parts, no screws. STL and STEP files are in `case/`.

![Closed](images/case.png)

![Open](images/case-open.png)

* **On the front**: light holes for BUS, PWR, ACT and USR, and pin holes for RESET, BOOT and USER (a straightened paper clip, at least 25 mm long).
* **Bus terminal**: the plug sits in a pocket at the bottom right, flush with the case. Wires come in from below, screws face you. No need to open the case to connect it.
* **USB-C**: on the top end. The opening takes the body of a plug up to 12.4 x 7.1 mm.
* **UART pads**: inside, take the lid off.
* **Antenna**: next to the USB opening there is a blind 6.6 mm hole for an RP-SMA socket. The last 0.4 mm is closed: drill it only if you want the antenna outside. A stick-on antenna goes inside instead. See [WiFi antenna](board.md#wifi-antenna).
* **Rail**: TH35, 7.5 mm deep. Hook the top first, then push the bottom until it clicks. To remove it, pull the tab at the bottom down with a screwdriver.
* **Lid**: four bumps click into the side walls. There is a slot at the top end to pry it off.

## Printing

Both STL files are already the right way up. PETG or ASA (not PLA: the case gets warm and the latch must flex), 0.4 mm nozzle, 0.2 mm layers, 4 perimeters.

* `case-base.stl`: no supports, about 3 h 30. The slicer warns about long bridges on the back: they are up to 24 mm and hidden. If you use a brim, outside only: inside it would block the latch.
* `case-lid.stl`: face down, supports on the bed only (they hold the two shoulders), about 2 h.

## What was checked, and what was not

Checked in CAD (`python case.py board.step`, with the board exported by `hardware/render.py`): case, board with its parts, plug and rail do not touch; the latch has 2 mm of travel and needs 1.5. By calculation the latch strains about 1.5 % at full travel.

**Not printed yet**, so the fit of the lid, the latch on a rail and the flush plug are to be tried. Plug and socket come from the manufacturer's drawings (KF2EDGK-5.08-2P and KF2EDGR-5.08-2P); the unbranded 2EDG 5.08 pairs sold online are within 0.2 mm of them. How high the plug sits in the socket is not on the drawings: it was worked out by fitting one side view into the other. The lid leaves room for the hook on top of the plug, also while it bends.

The room for the RP-SMA socket and its cable was checked on the drawing only, not with a real one.

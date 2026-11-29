# Case

`case/case.py` builds a two part snap-fit case with build123d. The base has four pins that go through the board's mounting holes. The lid has four posts that hold the board down on them and clicks into four windows. No screws, no supports. STL and STEP files are in `case/`.

* Outside 84.2 x 66.2 mm, 20.8 mm high closed. The height is set by the converter (12 mm).
* Openings for the bus terminal (left), USB-C (bottom, wide enough for the plug) and Qwiic (top).
* Holes in the lid for the three buttons (2.6 mm, use a pin) and the four LEDs (1.8 mm).
* The UART header has no opening: to use it, leave the lid off or cut a notch.
* Print the base as it is and the lid with its outer face on the bed. PETG or ASA, 0.2 mm layers, 3 perimeters.

The case was checked against the 3D model of the board (no interference), not on a real board. Snap tolerances are a first guess. The bus terminal opening (12.5 mm wide) was not checked against a real 5.08 mm plug: have the plug in hand before printing. Check that 84 x 66 x 21 mm fits your wall box: a round box or a three module box may be too narrow.

# Case

`case/case.py` builds a two part snap-fit case with build123d: a base with four pins that go through the board's mounting holes, and a lid that clicks into four windows. No screws, no supports. STL and STEP files are in `case/`.

* Outside 84.2 x 66.2 mm, 20.8 mm high closed. The height is set by the converter (12 mm) and the bus terminal.
* Openings for the bus terminal (left), USB-C (bottom) and Qwiic (top).
* Holes in the lid for the three buttons (2.6 mm, use a pin) and the four LEDs (1.8 mm).
* Print in PETG or ASA, 0.2 mm layers, 3 perimeters. Tolerances are a first guess: print the lid first and check the snap.

Check that it fits your wall box before printing. The case is not tested on a real board yet.

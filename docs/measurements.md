# Measurements

Published sources disagree on how deep the pulses are. Measure your own bus before ordering.

## Setup (NI VirtualBench or any scope with 10x probes)

1. Power the bus as usual. Set the multimeter to DC and measure each bus wire against the protective earth of a socket. A normal SELV bus floats: you read about 0 V. If one wire is already earthed, use that wire as scope ground.
2. Probe set to **10x**, and the same attenuation selected in the software, coupling **DC**.
3. Ground clip on one bus wire (call it B), probe tip on the other (A). Never clip the ground to both wires, and never to anything at mains voltage.
4. Trigger: falling edge, single shot for pulses; normal mode while someone presses a button or rings the bell.
5. Save screenshots and CSV exports from the application. Put them in a folder that is not committed.

## What to measure

| # | Measure | Settings | Notes |
|---|---|---|---|
| 1 | Idle voltage | DC, 5 V/div | expected 24 to 28 V |
| 2 | Pulse depth | AC, 1 V/div, 20 µs/div | ring the bell or send a command; from idle to the lowest point |
| 3 | Pulse width at half depth | cursors | expected about 34 µs |
| 4 | Spacing between pulses | 20 µs/div | multiples of 104 µs |
| 5 | Rise and fall time | 2 µs/div | |
| 6 | Overshoot above idle after a pulse | AC, 500 mV/div | |
| 7 | Noise at idle | AC, 100 mV/div, 20 MHz limit off | peak to peak |
| 8 | Signal during a video call | AC, 500 mV/div, 100 ns/div, FFT | video door entry only |
| 9 | Signal during an audio call | same | |
| 10 | Bus under load | a 1.5 kΩ 1 W resistor across the bus (about 18 mA) for a few minutes | idle voltage drop; picture still fine? This is what the on board converter will draw |

For the whole call take one long capture (at least 100 ms, 1 MS/s or more): it can be decoded later.

## What the numbers mean for the board

* Pulse depth below about 2 V: raise R7 (4.7 k towards 5.1 k) so the threshold sits closer to idle.
* Noise above 1 V peak to peak: lower R7.
* With the fitted values the threshold sits about 1 V under the idle level at 27 V.

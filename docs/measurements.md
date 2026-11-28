# Measurements

Published sources disagree on how deep the pulses are. Measure your own bus.

## Care

* Bus terminals only (SELV). Never the mains side of the power supply.
* The oscilloscope probe ground is earthed. To keep the bus floating use **two x10 probes**, one per wire, leave both ground clips off the bus and look at CH1 minus CH2. A battery powered scope with nothing else connected can use one probe.
* Do not short the two wires with a clip.

## What to measure

| # | Measure | How |
|---|---|---|
| 1 | Idle voltage | DC |
| 2 | Pulse depth, from idle to bottom | ring the bell or send a command |
| 3 | Pulse width at half depth | cursors |
| 4 | Shortest distance between pulses | expected 104 µs |
| 5 | Fall and rise time | 2 µs/div |
| 6 | Overshoot above idle after a pulse | |
| 7 | Noise at idle | AC, 100 mV/div |
| 8 | Signal during a video call | AC, 500 mV/div, 100 ns/div, FFT if available |
| 9 | Signal during an audio call | as above |

Save a screenshot of each and one long capture of a whole call (at least 100 ms at 1 MS/s): it can be decoded later.

## What the numbers mean for the board

* Pulse depth below about 2 V: raise `R7` (4.75 k) towards 4.99 k so the threshold sits closer to idle.
* Noise above 1 V peak to peak: lower `R7`.
* The threshold is `1 - (R7/(R6+R7)) / (R5/(R4+R5))` of the bus voltage, about 6.5 % with the fitted values.

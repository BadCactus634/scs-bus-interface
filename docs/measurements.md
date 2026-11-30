# Measurements

## What was measured (28 November 2026)

A MyHOME automation bus (a friend's house), NI VirtualBench, 10x probe, AC coupled, 1 V/div, 1 ms/div. **Not** a video door entry system: that one is still to be measured.

| What | Result |
|---|---|
| Idle voltage | 27 V |
| Pulse depth, below idle | 2.8 to 4.3 V, median 3.7 V, depending on which device is sending |
| Bounce above idle after a pulse | about 1.4 V, gone in a few hundred µs |
| Noise at idle | within -0.15 to +0.4 V |
| Pulse width | 34 to 46 µs, resolution 10 µs (peak detect) |
| Spacing | whole multiples of 104 µs |
| Frame length | about 7.5 ms, as expected for 7 bytes at 9600 baud |

A 12 ms record of one frame burst (55 pulses) was exported and replayed into the simulation (`sim/replay.py` does it with any capture): all 55 pulses are seen, and still 55 when the signal is scaled to 70 %. Not measured yet: finer edges, the video door entry (idle level, pulses, the video carrier during a call), the bus under load.

The raw exports are in [`captures/`](captures/): `myhome-1.csv` and `myhome-2-auto.csv` (NI VirtualBench, peak detect, AC coupled, 12 ms each). To replay them into the receiver model: `python sim/replay.py docs/captures/myhome-1.csv docs/captures/myhome-2-auto.csv`.

The receiver was adjusted to these numbers (R5, revision 1.3). Devices on this bus also talk by themselves: see [Panels and MyHOME_Suite](myhome.md).

## Setup (NI VirtualBench or any scope with 10x probes)

1. Power the bus as usual. Set the multimeter to DC and measure each bus wire against the protective earth of a socket. A normal SELV bus floats: you read about 0 V. If one wire is already earthed, use that wire as scope ground.
2. Probe set to **10x**, and the same attenuation selected in the software.
3. Ground clip on one bus wire (call it B), probe tip on the other (A). Never clip the ground to both wires, and never to anything at mains voltage.
4. To see telegrams: **AC** coupling, 1 V/div, trigger on the falling edge at **-1 V**, noise reject on, 1 ms/div for a whole frame. With DC coupling the trigger level has to sit just under the idle voltage (about 25.5 V), not lower.
5. Single shot catches one frame and stops. Normal mode shows one after the other. Only buttons that command another device put something on the bus.
6. Export the capture as CSV (the icon next to the camera, or the File menu) and keep it out of the repository.

## What to measure

| # | Measure | Settings | Notes |
|---|---|---|---|
| 1 | Idle voltage | DC, 5 V/div | expected 24 to 28 V |
| 2 | Pulse depth | AC, 1 V/div | from idle to the lowest point |
| 3 | Pulse width at half depth | 20 µs/div, cursors | expected about 34 µs |
| 4 | Spacing between pulses | 50 µs/div | multiples of 104 µs |
| 5 | Rise and fall time | 2 µs/div | |
| 6 | Bounce above idle after a pulse | AC, 500 mV/div | |
| 7 | Noise at idle | AC, 100 mV/div, no bandwidth limit | peak to peak |
| 8 | Signal during a video call | AC, 500 mV/div, 100 ns/div, FFT | video door entry only, the main open question |
| 9 | Signal during an audio call | same | |
| 10 | Bus under load | a 1 kΩ 2 W resistor across the bus (27 mA, 0.7 W, it gets warm) for a few minutes | idle voltage drop; picture and audio still fine? This is about the average draw of the board. Check first that the power supply has that much to spare |

## What the numbers mean for the board

The receive threshold sits about 1.45 V below the idle level (R5 4.99 k, R7 4.7 k). In simulation every pulse from 2 V deep is seen.

* Pulses shallower than 2 V: lower R5 (towards 4.87 k) so the threshold moves closer to idle.
* Noise or video signal that causes false pulses: raise R5 back to 5.1 k (threshold about 1.9 V, pulses must then be at least 2.5 V).

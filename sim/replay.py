"""Replay a capture from an NI VirtualBench (CSV export, peak detect, AC coupled) into the front end.

usage: python replay.py capture.csv [more.csv ...]

The record is turned back into a bus waveform (the lowest value of each time slot where a pulse
is, the middle of the slot elsewhere), played through the model of the receiver at 100 %, 70 %
and 55 % of its amplitude, and the pulses the comparator output shows are counted against the
pulses in the capture. The threshold for a pulse is 1.5 V below the idle level.
"""
import sys
from pathlib import Path

import numpy as np

import check


def load(path):
    rows, data = [], False
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        f = line.split(";")
        data = data or f[0] == "Data"
        if data and len(f) > 4 and f[2].isdigit() and f[3]:
            rows.append((int(f[2]), float(f[3].replace(",", ".")), float(f[4].replace(",", "."))))
    d = np.array(rows, float)
    return (d[:, 0] - d[0, 0]) / 1e9, d[:, 1], d[:, 2]       # seconds, lowest, highest per slot


def main(paths):
    for path in paths:
        t, lo, hi = load(path)
        h, edges = np.histogram(hi, bins=400)
        idle = edges[h.argmax()]
        low = lo - idle < -1.5
        n = int((np.diff(low.astype(int)) == 1).sum())
        volts = np.where(low, lo, (lo + hi) / 2) - idle
        t = t + 1e-3
        pwl = "PWL(0 0 " + " ".join(f"{a:.9f} {-b:.4f}" for a, b in zip(t, volts)) + ")"
        for scale in (1.0, 0.7, 0.55):
            for offset in (-0.005, 0.005):
                s = check.run(OTHER=pwl, AMP=scale, VOS=offset, VREST=27, TSTOP=f"{t[-1] * 1e3 + 0.5:.2f}m")
                found = [p for p in check.pulses(s["t"], s["rx"] < 0.8) if p[0] > 0.5e-3]
                print(f"{Path(path).name}: amplitude x{scale}, comparator offset {offset * 1e3:+.0f} mV: "
                      f"{len(found)} of {n} pulses")


if __name__ == "__main__":
    main(sys.argv[1:])

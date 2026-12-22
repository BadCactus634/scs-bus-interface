"""Run the front end through ngspice and check it against the requirements.

usage: python check.py            (set NGSPICE if ngspice_con is not found)
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
NGSPICE = os.environ.get("NGSPICE") or shutil.which("ngspice_con") or str(
    Path.home() / "tools/ngspice/Spice64/bin/ngspice_con.exe")

# component values used in the schematic
VALUES = dict(L="100u", RDAMP="1k", RTOP="100k", RSIG="4.99k", RREF="4.7k",
              CSIG="220p", CREF="10u", RHYS="1Meg", COS="1n", ROS="100k",
              RTX="86", LTX="10u")   # R13 82 ohm plus F2 (3.6 ohm at least)

# bench conditions, changed by each test
BASE = dict(VREST="27", AMP="0", NOISE="0", FNOISE="5e6", RBUS="22",
            OTHER="DC 0", TERM="Va busp ja 0\nVb jb 0 0", ILOAD="6m",
            VOS="0", TX="DC 0", VT="1.7", VH="0.4", VTO="1.0",
            STEP="0.2u", TSTOP="2m")


def run(**changes):
    p = {**VALUES, **BASE, **changes}
    text = (HERE / "frontend.cir").read_text()
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp, "out.txt")
        p["OUT"] = out.as_posix()
        for key, value in p.items():
            text = text.replace("{{%s}}" % key, str(value))
        cir = Path(tmp, "run.cir")
        cir.write_text(text)
        r = subprocess.run([NGSPICE, "-b", cir.name], cwd=tmp,
                           capture_output=True, text=True, timeout=600)
        if not out.exists():
            sys.exit(r.stdout + r.stderr)
        d = np.loadtxt(out)
    names = ["vp", "rx", "gate", "drain", "s", "ref", "bus"]
    sig = {n: d[:, 2 * i + 1] for i, n in enumerate(names)}
    sig["t"] = d[:, 0]
    return sig


def pulses(t, low):
    """(start, width) of every stretch where the boolean array is true."""
    edges = np.diff(low.astype(int))
    starts, stops = t[1:][edges == 1], t[1:][edges == -1]
    return [(a, stops[stops > a][0] - a) for a in starts if (stops > a).any()]


def train(n, start, width=34e-6, period=104e-6):
    """PWL source with n pulses, 2 us edges."""
    pts = [(0, 0)]
    for k in range(n):
        a = start + k * period
        pts += [(a, 0), (a + 2e-6, 1), (a + width, 1), (a + width + 2e-6, 0)]
    return "PWL(" + " ".join(f"{x:.9f} {y}" for x, y in pts) + ")"


results = []


def check(name, ok, detail):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")


def rx_case(name, **kw):
    s = run(OTHER=train(10, 1e-3), TSTOP="2.3m", **kw)
    found = [p for p in pulses(s["t"], s["rx"] < 0.8) if p[0] > 0.5e-3]
    widths = [w * 1e6 for _, w in found]
    ok = len(found) == 10 and all(22 <= w <= 55 for w in widths)
    span = f"{min(widths):.1f}-{max(widths):.1f} us" if widths else "none"
    check(name, ok, f"{len(found)}/10 pulses, width {span}")


def measured(starts, depth, over, tau=150e-6, width=34e-6, edge=2e-6):
    """The shape seen on a real 2 wire video system (28 Nov 2026): a dip of about 3 V under
    idle, then a bounce above idle that dies out. PWL of volts under idle."""
    def left(t, since):                       # bounce still there, volts under idle
        return -over * math.exp(-(t - since) / tau)

    pts, since = [(0, 0)], None
    for k, a in enumerate(starts):
        if since is not None:
            t = since + 15e-6
            while t < a - 1e-6:
                pts.append((t, left(t, since)))
                t += 25e-6
        pts += [(a, 0 if since is None else left(a, since)), (a + edge, depth),
                (a + width, depth), (a + width + edge, -over)]
        since = a + width + edge
    pts += [(since + t, left(since + t, since)) for t in (25e-6, 75e-6, 150e-6, 300e-6, 900e-6)]
    return "PWL(" + " ".join(f"{x:.9f} {y:.4f}" for x, y in pts) + ")"


def measured_case(name, depth, over, **kw):
    # five frame bytes: a dense one (every bit a pulse) and sparse ones, as on the screen
    bits = [1, 0, 1, 0, 0, 1, 0, 1, 0, 0] + [1] * 20 + [1, 0, 0, 0, 0, 0, 0, 0, 1, 0] * 2
    starts = [1e-3 + i * 104e-6 for i, v in enumerate(bits) if v]
    s = run(OTHER=measured(starts, depth, over), AMP=1,
            TSTOP=f"{starts[-1] * 1e3 + 1:.2f}m", **kw)
    found = [p for p in pulses(s["t"], s["rx"] < 0.8) if p[0] > 0.5e-3]
    widths = [w * 1e6 for _, w in found]
    ok = len(found) == len(starts) and all(22 <= w <= 55 for w in widths)
    span = f"{min(widths):.1f}-{max(widths):.1f} us" if widths else "none"
    check(name, ok, f"{len(found)}/{len(starts)} pulses, width {span}")


def main():
    # receiver across the whole range, comparator offset +-5 mV included
    for vrest in (20, 27, 28):
        for amp in (3, 6):
            for vos in (-0.005, 0.005):
                rx_case(f"RX bus {vrest} V pulse {amp} V offset {vos*1e3:+.0f} mV",
                        VREST=vrest, AMP=amp, VOS=vos)
    rx_case("RX terminals swapped", AMP=4,
            TERM="Va 0 ja 0\nVb jb busp 0")

    # the measured shape, and a weaker and a stronger version of it
    for depth, over in ((3.0, 1.2), (2.0, 1.2), (3.0, 2.0), (4.0, 1.5)):
        for vos in (-0.005, 0.005):
            measured_case(f"RX measured shape, dip {depth} V bounce {over} V offset "
                          f"{vos*1e3:+.0f} mV", depth, over, VREST=27, VOS=vos)

    for f in (1e6, 5e6):
        s = run(NOISE="0.5", FNOISE=f, TSTOP="1m", STEP="0.02u")
        n = len([p for p in pulses(s["t"], s["rx"] < 0.8) if p[0] > 0.3e-3])
        check(f"RX no false pulse, 1 Vpp at {f/1e6:.0f} MHz", n == 0, f"{n} pulses")

    # the dividers are 0.1 %: weakest pulse with every tolerance at the unfavourable end
    for tag, top, sig, ref in (("threshold high", 1.001, 0.999, 1.001), ("threshold low", 0.999, 1.001, 0.999)):
        for vos in (-0.005, 0.005):
            rx_case(f"RX 3 V pulse, dividers 0.1 % {tag}, offset {vos*1e3:+.0f} mV", AMP=3, VOS=vos,
                    RTOP=f"{100e3 * top:.0f}", RSIG=f"{4990 * sig:.1f}", RREF=f"{4700 * ref:.1f}")

    # F2 has up to 50 ohm after soldering: the pulse must still pull the bus down enough
    one = "PWL(0 0 1m 0 1.0001m 3.3 1.035m 3.3 1.0351m 0)"
    s = run(TX=one, RTX="132", TSTOP="1.4m")
    drop = (s["vp"][(s["t"] > 0.9e-3) & (s["t"] < 1e-3)].mean()
            - s["vp"][(s["t"] > 1.005e-3) & (s["t"] < 1.03e-3)].mean())
    check("TX pulse with F2 at 50 ohm still deep enough", drop >= 2.8, f"bus drop {drop:.1f} V")
    for volts in (27, 30):
        amps = volts / (82 + 50)
        check(f"Q1 shorted at {volts} V: current is above F2 trip (150 mA) even with F2 at 50 ohm", amps > 0.15,
              f"{amps * 1000:.0f} mA, R13 {amps ** 2 * 82:.1f} W until F2 opens")

    # transmitter, buffer thresholds and MOSFET threshold at both extremes
    corners = [("low", "1.2", "0.4", "0.6"), ("high", "1.9", "0.4", "2.0")]
    for tag, vt, vh, vto in corners:
        one = "PWL(0 0 1m 0 1.0001m 3.3 1.035m 3.3 1.0351m 0)"
        s = run(TX=one, VT=vt, VH=vh, VTO=vto, TSTOP="1.4m")
        on = pulses(s["t"], s["drain"] < s["vp"] - 3)
        w = sum(w for _, w in on) * 1e6
        drop = (s["vp"][(s["t"] > 0.9e-3) & (s["t"] < 1e-3)].mean()
                - s["vp"][(s["t"] > 1.005e-3) & (s["t"] < 1.03e-3)].mean())
        check(f"TX 35 us pulse ({tag} corner)", 30 <= w <= 42,
              f"on {w:.1f} us, bus drop {drop:.1f} V with {BASE['RBUS']} ohm source")

        stuck = "PWL(0 0 1m 0 1.0001m 3.3)"
        s = run(TX=stuck, VT=vt, VH=vh, VTO=vto, TSTOP="2m")
        on = s["t"][(s["gate"] > float(vto)) & (s["t"] > 1e-3)]
        last = (on.max() - 1e-3) * 1e6 if on.size else 0
        check(f"TX stuck high releases ({tag} corner)", 40 <= last <= 200,
              f"released after {last:.0f} us")

        s = run(TX=burst_source(), VT=vt, VH=vh, VTO=vto, TSTOP="2.1m")
        on = [p for p in pulses(s["t"], s["gate"] > float(vto)) if p[0] > 0.9e-3]
        widths = [w * 1e6 for _, w in on]
        ok = len(on) == 8 and all(30 <= w <= 40 for w in widths)
        check(f"TX 8 bits in a row ({tag} corner)", ok,
              f"{len(on)}/8, width {min(widths, default=0):.1f}-{max(widths, default=0):.1f} us")

    # idle current drawn from the bus, with 6 mA on the 3V3 side
    s = run(TSTOP="1m")
    idle_extra = 2 * s["vp"][-1] / 105e3 * 1e3
    check("idle draw under 10 mA", 6 + idle_extra <= 10, f"{6 + idle_extra:.1f} mA")
    check("bus side regulator keeps headroom at 20 V", run(VREST="20", TSTOP="40m",
          STEP="5u")["vp"][-1] - 0.7 - 6 > 6, "input above 6 V")

    print(f"\n{sum(results)}/{len(results)} passed")
    return 0 if all(results) else 1


def burst_source():
    pts = [(0, 0)]
    for k in range(8):
        a = 1e-3 + k * 104e-6
        pts += [(a, 0), (a + 1e-7, 3.3), (a + 34e-6, 3.3), (a + 34.1e-6, 0)]
    return "PWL(" + " ".join(f"{x:.9f} {y}" for x, y in pts) + ")"


if __name__ == "__main__":
    sys.exit(main())

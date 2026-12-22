"""Can the bus alone feed the ESP32? Bus, line, R27, L4 and C16 into the isolated converter.

usage: python supply.py

The converter is a constant power load (75 % efficient when lightly loaded, off under 8.5 V). The radio sends
short bursts on top of its average current. Currents are at 5 V, from the ESP32-C3 data sheet.
"""
import sys

R27, L4, L4_DCR, C, LINE = 47, 10e-3, 46.7, 88e-6, 10
BURST, EFFICIENCY, DT = 335, 0.75, 5e-6
# average current without bursts, burst length and period in ms
LOADS = {"modem sleep": (35, 2, 100), "always listening": (95, 2, 100), "always listening, 50 mA on J3": (145, 2, 100),
         "heavy traffic, sending 20 % of the time": (95, 2, 10)}
# lowest bus voltage each load has to work at
REQUIRED = {"modem sleep": 18, "always listening": 18, "always listening, 50 mA on J3": 22,
            "heavy traffic, sending 20 % of the time": 22}


def run(volts, load, seconds=0.6):
    average, length, period = load
    i = v = heat = 0.0
    on, resets, lowest, start, peak, n = False, 0, 99.0, 0.0, 0.0, 0
    for step in range(int(seconds / DT)):
        t = step * DT
        if not on and v > 9:
            on = True
        elif on and v < 8.5:
            on, resets = False, resets + 1
        burst = t > 0.15 and t * 1e3 % period < length
        power = (average + (BURST - 95 if burst else 0)) * 5e-3 / EFFICIENCY if on else 0
        i = max(0.0, i + DT / L4 * (volts - 0.4 - v - i * (R27 + L4_DCR + LINE)))
        v += DT / C * (i - power / max(v, 5))
        if t < 0.15:
            start = max(start, i)
        elif t > 0.2:
            lowest, peak, heat, n = min(lowest, v), max(peak, i), heat + i * i * R27, n + 1
    return resets, lowest, start * 1e3, peak * 1e3, heat / n


def main():
    good = True
    for name, load in LOADS.items():
        for volts in (18, 20, 22, 27):
            resets, lowest, start, peak, heat = run(volts, load)
            needed = volts >= REQUIRED[name]
            good &= not (needed and resets)
            result = "converter drops out" if resets else (
                f"{lowest:.1f} V at the converter, bus {start:.0f} mA at start, {peak:.0f} mA peak, R27 {heat:.2f} W")
            print(f"{'ok  ' if not resets else 'FAIL' if needed else 'no  '} {volts} V, {name}: {result}")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())

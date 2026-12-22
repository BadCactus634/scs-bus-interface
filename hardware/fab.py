"""BOM and placement files for JLCPCB assembly.

usage: python fab.py   (after `cad kicad_pcb export ... --to pos -o ../production/raw`)

JLCPCB counts rotations from its own footprint of each part, which is not always KiCad's.
The corrections are in rotations.json. A polarised part that is not listed there is looked
up with easyeda2kicad and compared pad by pad with the footprint on the board.
"""
import csv
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from parts import BLOCKS

HERE = Path(__file__).parent
OUT = HERE.parent / "production"
CACHE = HERE / "rotations.json"
# JLCPCB mounts every part on the board, through hole ones included, except the bus socket (two pins,
# sold together with its plug for less than JLCPCB asks to fit it) and the UART header, left as bare holes.
SOLDERED_BY_YOU = ("J1", "J3")
# electrolytic capacitors: their rotation has to be checked like the other polarised parts
POLARISED = ("C16",)
# these have no polarity to get wrong and their footprints are centred
SYMMETRIC = ("R", "C", "L", "F", "SW")


def pads(path):
    text = path.read_text(encoding="utf-8")
    found = {}
    for m in re.finditer(r'\(pad\s+"?([^"\s()]*)"?\s+\w+\s+\w+\s+\(at\s+([-\d.]+)\s+([-\d.]+)', text):
        found.setdefault(m.group(1), []).append((float(m.group(2)), float(m.group(3))))
    # pads sharing a number (a tab and a pin, shield legs) do not say where pin n is
    return {k: v[0] for k, v in found.items() if k and len(v) == 1}


def reference_footprint(lcsc, folder):
    base = Path(folder, lcsc)
    subprocess.run([sys.executable, "-m", "easyeda2kicad", "--symbol", "--footprint",
                    f"--lcsc_id={lcsc}", f"--output={base}"],
                   capture_output=True, text=True, timeout=120)
    found = list(base.with_suffix(".pretty").glob("*.kicad_mod"))
    if not found:
        return None
    points = pads(found[0])
    symbol = base.with_suffix(".kicad_sym").read_text(encoding="utf-8")
    names = {m.group(2): m.group(1) for m in re.finditer(
        r'\(name\s+"?([^"\s)]*)"?.*?\(number\s+"?([^"\s)]+)"?', symbol, re.S)}
    # diodes and LEDs: KiCad numbers the cathode 1, JLCPCB's LEDs often number the anode 1
    if set(names) == {"1", "2"} and names["1"] == "A" and names["2"] in ("K", "C"):
        points = {"1": points["2"], "2": points["1"]}
    return points


def board_footprint(name):
    lib, part = name.split(":")
    folder = HERE / "lib" / (f"{lib}.pretty" if lib in ("lcsc", "scs") else f"footprints/{lib}.pretty")
    return pads(folder / f"{part}.kicad_mod")


def turn(x, y, angle):
    """Rotate counterclockwise on screen (y down)."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return x * c + y * s, -x * s + y * c


def compare(jlc, ours):
    """[rotation offset, x shift, y shift] between JLCPCB's footprint and ours."""
    keys = sorted(set(jlc) & set(ours))
    mean = lambda p, i: sum(p[k][i] for k in keys) / len(keys)

    def error(angle):
        return max(math.dist(turn(jlc[k][0] - mean(jlc, 0), jlc[k][1] - mean(jlc, 1), angle),
                             (ours[k][0] - mean(ours, 0), ours[k][1] - mean(ours, 1)))
                   for k in keys)

    angle = min((0, 90, 180, 270), key=error)
    if error(angle) > 0.8:
        raise SystemExit(f"footprints differ by {error(angle):.2f} mm, check by hand")
    tx, ty = turn(mean(jlc, 0), mean(jlc, 1), angle)
    return [angle, round(mean(ours, 0) - tx, 3), round(mean(ours, 1) - ty, 3)]


def symmetric(ref):
    return ref.startswith(SYMMETRIC) and ref not in POLARISED


def corrections(parts):
    known = json.loads(CACHE.read_text())
    with tempfile.TemporaryDirectory() as tmp:
        for ref, (_, footprint, lcsc) in sorted(parts.items()):
            if symmetric(ref) or lcsc in known:
                continue
            jlc = reference_footprint(lcsc, tmp)
            if jlc is None:
                raise SystemExit(f"{ref} {lcsc}: no reference footprint; add it to rotations.json")
            known[lcsc] = compare(jlc, board_footprint(footprint))
            CACHE.write_text(json.dumps(known, indent=2) + "\n")
    return known


def main():
    parts = {ref: (value, footprint, lcsc) for block in BLOCKS.values()
             for ref, _, footprint, value, lcsc, _ in block if lcsc and ref not in SOLDERED_BY_YOU}
    with open(OUT / "raw" / "scs-interface-pos.csv", newline="") as f:
        positions = {row["Ref"]: row for row in csv.DictReader(f)}
    fix = corrections(parts)

    groups = {}
    for ref, (value, footprint, lcsc) in parts.items():
        groups.setdefault((lcsc, value, footprint.split(":")[1]), []).append(ref)
    with open(OUT / "bom-jlcpcb.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (lcsc, value, footprint), refs in sorted(groups.items(), key=lambda g: g[1][0]):
            w.writerow([value, ",".join(refs), footprint, lcsc])

    with open(OUT / "cpl-jlcpcb.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for ref in sorted(parts):
            row, lcsc = positions[ref], parts[ref][2]
            x, y, angle = float(row["PosX"]), float(row["PosY"]), float(row["Rot"])
            offset, sx, sy = (0, 0, 0) if symmetric(ref) else fix[lcsc]
            back = row["Side"] == "bottom"
            if back:                                        # JLCPCB turns a part as seen from its own side
                angle = 180 - angle
            dx, dy = turn(sx, sy, angle)
            w.writerow([ref, f"{x + (-dx if back else dx):.3f}mm", f"{y - dy:.3f}mm", "Bottom" if back else "Top",
                        int(round(angle + offset)) % 360])  # the pos file has y up

    print(f"{len(parts)} parts, {len(groups)} BOM lines")


if __name__ == "__main__":
    main()

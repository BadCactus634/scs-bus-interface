"""What DRC does not check: isolation distance, ground stitching and board against schematic.

usage: cad run layout_checks.py
"""
import math
import sys

from cad import kicad_pcb, kicad_sch

from outline import BARRIER, BUTTONS, HOLES, LEDS, X0, sheet

BUS = {"BUS_A", "BUS_B", "PTC_OUT", "AC1", "AC2", "VBUS", "BGND", "SUP_D", "SUP_IN", "3V3B", "LED4_A", "PWR_D", "PWR_L", "CONV_IN",
       "SIG", "REF", "CMP_OUT", "TX_B", "OS", "BUF_OUT", "GATE", "TX_L", "TX_PTC", "DRAIN"}
MINIMUM = 3.0
STITCHING = {"GND": 100, "BGND": 100}     # vias: a ground with only the routing vias is not stitched
ESD_PADS = {("U5", "2"): 2.0}             # mm to the nearest via of the same net

board = kicad_pcb.read("scs-interface.kicad_pcb")
sch = kicad_sch.read("scs-interface.kicad_sch")


def dense(ring, half=0.0):
    """Points every 0.1 mm along an outline, each with the copper half width around it."""
    out = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        n = max(1, int(math.dist(a, b) / 0.1))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, half) for i in range(n)]
    return out


points = {True: [], False: []}
for pad in board.pads:
    if pad.net and not pad.net.startswith("unconnected"):
        points[pad.net.lstrip("/") in BUS] += dense([tuple(p) for p in pad.polygon])
for track in board.tracks:
    side = track.net.lstrip("/") in BUS
    for a, b in zip(track.points, track.points[1:]):
        points[side] += dense([tuple(a), tuple(b)], track.width / 2)
for via in board.vias:
    points[via.net.lstrip("/") in BUS].append((*via.at, via.diameter / 2))
for zone in board.zones:
    if zone.net:
        for fill in zone.fills:
            points[zone.net.lstrip("/") in BUS] += dense([tuple(p) for p in fill])

# only points near the barrier can be the closest pair
left = [p for p in points[True] if p[0] > X0 + BARRIER - 6]
right = [p for p in points[False] if p[0] < X0 + BARRIER + 6]
gap, where = min((math.dist(a[:2], b[:2]) - a[2] - b[2], a[:2]) for a in left for b in right)
print(f"isolation: {gap:.2f} mm (minimum {MINIMUM}) at {where[0]:.1f}, {where[1]:.1f}")

want = {(p.ref, p.number): p.net for p in sch.pins if not p.ref.startswith("#")}
have = {(p.part, p.number): p.net for p in board.pads if p.number}
different = [k for k in sorted(set(want) | set(have)) if (want.get(k) or "") != (have.get(k) or "")
             and not str(want.get(k) or have.get(k)).startswith("unconnected")]
for k in different[:20]:
    print(k, "schematic:", want.get(k), "board:", have.get(k))
print(f"board against schematic: {len(different)} differences over {len(have)} pads")
weak = []
for net, wanted in STITCHING.items():
    count = sum(v.net.lstrip("/") == net for v in board.vias)
    print(f"stitching {net}: {count} vias (minimum {wanted})")
    if count < wanted:
        weak.append(net)
for (part, number), reach in ESD_PADS.items():
    pad = next(p for p in board.pads if p.part == part and p.number == number)
    near = min(math.dist(pad.at, v.at) for v in board.vias if v.net == pad.net)
    print(f"{part}.{number}: ground via at {near:.2f} mm (maximum {reach})")
    if near > reach:
        weak.append(part)
# what the case has a hole for: the board must have it exactly there
CASE = {"SW1": BUTTONS["RESET"], "SW2": BUTTONS["BOOT"], "SW3": BUTTONS["USER"], "D10": LEDS["BUS"], "D8": LEDS["PWR"],
        "D9": LEDS["ACT"], "D11": LEDS["USR"], "H1": HOLES[0], "H2": HOLES[1]}
places = {p.ref: p.at for p in board.parts}
moved = [ref for ref, spot in CASE.items() if math.dist(places[ref], sheet(*spot)) > 0.01]
print("case: buttons, LEDs and holes", f"NOT where outline.py says: {moved}" if moved else "where outline.py says")
sys.exit(0 if not moved and gap >= MINIMUM - 0.01 and not different and not weak else 1)

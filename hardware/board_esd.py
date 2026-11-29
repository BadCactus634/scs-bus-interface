"""A ground via right next to the ESD protection, where the grid left none.  usage: cad run board_esd.py

A discharge goes to ground through the ground pad of the protection: the longer the path to the
plane, the higher the voltage the USB lines see.
"""
import math

from cad import kicad_pcb
from cad.kicad_pcb import inside
from kicode.board_types import Via
from kicode.geometry import Vector2
from kicode.util.units import from_mm

from board_stitch_rules import free

B = "scs-interface.kicad_pcb"
PADS = [("U5", "2")]
NEAR = 2.0                      # mm, a via closer than this is good enough

board = kicad_pcb.read(B)
taken = [v.at for v in board.vias]
wanted = []
for part, number in PADS:
    pad = next(p for p in board.pads if p.part == part and p.number == number)
    ground = [v.at for v in board.vias if v.net == pad.net]
    if min(math.dist(pad.at, v) for v in ground) <= NEAR:
        continue
    fills = [fill for zone in board.zones if zone.net == pad.net and zone.layer == "F.Cu" for fill in zone.fills]
    ring = [(0.32 * math.cos(k * math.pi / 4), 0.32 * math.sin(k * math.pi / 4)) for k in range(8)]
    candidates = sorted(((pad.at[0] + i / 10, pad.at[1] + j / 10) for i in range(-30, 31) for j in range(-30, 31)),
                        key=lambda c: math.dist(c, pad.at))
    for c in candidates:
        if (any(all(inside((c[0] + dx, c[1] + dy), fill) for dx, dy in ring) for fill in fills)
                and free(board, c, taken, gap=0.2)):
            wanted.append((pad.net, c))
            taken.append(c)
            print(f"{part}.{number}: via at {math.dist(c, pad.at):.2f} mm")
            break
    else:
        print(f"{part}.{number}: no room")

with kicad_pcb.edit(B) as b:
    nets = {n.name: n for n in b.get_nets()}
    vias = []
    for net, (x, y) in wanted:
        via = Via()
        via.position = Vector2.from_xy_mm(round(x, 3), round(y, 3))
        via.diameter = from_mm(0.6)
        via.drill_diameter = from_mm(0.3)
        via.net = nets[net]
        vias.append(via)
    if vias:
        b.create_items(vias)
    b.refill_zones()

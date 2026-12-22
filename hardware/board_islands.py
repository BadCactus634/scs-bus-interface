"""One via for every pour island that has none.  usage: cad run board_islands.py"""
import math

from cad import kicad_pcb
from cad.kicad_pcb import inside
from kicode.board_types import Via
from kicode.geometry import Vector2
from kicode.util.units import from_mm

from board_stitch_rules import free

B = "scs-interface.kicad_pcb"
board = kicad_pcb.read(B)
taken = [v.at for v in board.vias]
wanted = []
SIDE = {"front": "F.Cu", "back": "B.Cu", "top": "F.Cu", "bottom": "B.Cu", "both": ""}
for zone in board.zones:
    if not zone.net or zone.layer not in ("F.Cu", "B.Cu"):
        continue
    for fill in zone.fills:
        if any(v.net == zone.net and inside(v.at, fill) for v in board.vias):
            continue
        pads = [p.at for p in board.pads if p.net == zone.net and SIDE[p.side] in ("", zone.layer) and inside(p.at, fill)]
        if not pads:
            continue
        xs, ys = [p[0] for p in fill], [p[1] for p in fill]
        candidates = [(min(xs) + i * 0.1, min(ys) + j * 0.1)
                      for i in range(int((max(xs) - min(xs)) * 10) + 1)
                      for j in range(int((max(ys) - min(ys)) * 10) + 1)]
        candidates.sort(key=lambda c: min(math.dist(c, p) for p in pads))
        ring = [(0.32 * math.cos(k * math.pi / 4), 0.32 * math.sin(k * math.pi / 4)) for k in range(8)]
        for c in candidates:
            if (all(inside((c[0] + dx, c[1] + dy), fill) for dx, dy in ring)
                    and free(board, c, taken, gap=0.2)):
                wanted.append((zone.net, c))
                taken.append(c)
                break
        else:
            print("no room for a via near", pads, zone.net)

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
    print(len(vias), "island vias", [(n, round(x, 1), round(y, 1)) for n, (x, y) in wanted])

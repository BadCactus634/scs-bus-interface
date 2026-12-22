"""A ground via right next to the ESD protection, before the signals take its place.  usage: cad run board_esd.py

A discharge goes to ground through the ground pad of the protection: the longer the path to the
plane, the higher the voltage the USB lines see.
"""
import math

from cad import kicad_pcb
from kicode.board_types import BoardLayer, Track, Via
from kicode.geometry import Vector2
from kicode.util.units import from_mm

from board_stitch_rules import free

B = "scs-interface.kicad_pcb"
PADS = [("U5", "2"), ("C15", "2")]     # and its capacitor, which the tracks around would wall in
NEAR = 2.0                      # mm, the via must be closer than this

board = kicad_pcb.read(B)
wanted = []
for part, number in PADS:
    pad = next(p for p in board.pads if p.part == part and p.number == number)
    around = [(pad.at[0] + i / 20, pad.at[1] + j / 20) for i in range(-40, 41) for j in range(-40, 41)]
    spot = min((c for c in around if (c[0] == pad.at[0] or c[1] == pad.at[1]) and free(board, c, [], gap=0.2)),
               key=lambda c: math.dist(c, pad.at), default=None)
    if spot is None or math.dist(spot, pad.at) > NEAR:
        raise SystemExit(f"{part}.{number}: no room for a via within {NEAR} mm")
    wanted.append((pad, spot))
    print(f"{part}.{number}: via at {math.dist(spot, pad.at):.2f} mm")

with kicad_pcb.edit(B) as b:
    nets = {n.name: n for n in b.get_nets()}
    items = []
    for pad, (x, y) in wanted:
        via, track = Via(), Track()
        via.position = track.end = Vector2.from_xy_mm(round(x, 3), round(y, 3))
        via.diameter, via.drill_diameter = from_mm(0.6), from_mm(0.3)
        track.start = Vector2.from_xy_mm(*pad.at)
        track.width = from_mm(0.5)
        track.layer = BoardLayer.BL_B_Cu if pad.side == "bottom" else BoardLayer.BL_F_Cu
        via.net = track.net = nets[pad.net]
        items += [via, track]
    b.create_items(items)

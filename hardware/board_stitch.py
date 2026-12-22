"""Solid SMD connection on the pours and stitching vias.  usage: cad run board_stitch.py"""
from cad import kicad_pcb
from kicode.board_types import Via, ZoneConnectionStyle, ZoneType
from kicode.geometry import Vector2
from kicode.util.units import from_mm

from board_stitch_rules import free
from outline import BARRIER, H, W, sheet

B = "scs-interface.kicad_pcb"
DIA, DRILL, PITCH = 0.6, 0.3, 1.8
AREAS = {"BGND": (*sheet(1, 1), *sheet(BARRIER - 2.6, H - 1)), "GND": (*sheet(BARRIER + 2.6, 1), *sheet(W - 1, H - 1))}

board = kicad_pcb.read(B)


with kicad_pcb.edit(B) as b:
    nets = {n.name.lstrip("/"): n for n in b.get_nets()}
    zones = b.get_zones()
    for z in zones:
        if z.type == ZoneType.ZT_COPPER:
            z.proto.copper_settings.connection.zone_connection = ZoneConnectionStyle.ZCS_PTH_THERMAL
    b.update_items(zones)
    taken = [v.at for v in board.vias]
    vias = []
    for net, (x0, y0, x1, y1) in AREAS.items():
        y = y0
        while y <= y1:
            x = x0
            while x <= x1:
                if free(board, (x, y), taken):
                    via = Via()
                    via.position = Vector2.from_xy_mm(round(x, 3), round(y, 3))
                    via.diameter = from_mm(DIA)
                    via.drill_diameter = from_mm(DRILL)
                    via.net = nets[net]
                    vias.append(via)
                    taken.append((x, y))
                x += PITCH
            y += PITCH
    if vias:
        b.create_items(vias)
    b.refill_zones()
    print(len(vias), "stitching vias")

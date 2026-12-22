"""No-copper areas: isolation barrier and antenna.  usage: cad run board_keepout.py"""
from cad import kicad_pcb
from kicode.board_types import Zone, ZoneType, ZoneConnectionStyle, BoardLayer
from kicode.geometry import PolygonWithHoles, PolyLine, PolyLineNode
from kicode.util.units import from_mm

from outline import ANTENNA, BARRIER, BARRIER_HALF, H, sheet

B = "scs-interface.kicad_pcb"


def polygon(points):
    line = PolyLine()
    for x, y in points:
        line.append(PolyLineNode.from_xy(from_mm(x), from_mm(y)))
    line.closed = True
    shape = PolygonWithHoles()
    shape.outline = line
    return shape


def box(x0, y0, x1, y1):
    return polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


# pads of the isolator reach into the barrier; tracks and vias must not
AREAS = {"isolation barrier": (*sheet(BARRIER - BARRIER_HALF, 0), *sheet(BARRIER + BARRIER_HALF, H)),
         "antenna": (*sheet(*ANTENNA[:2]), *sheet(*ANTENNA[2:]))}

with kicad_pcb.edit(B) as b:
    have = {z.name for z in b.get_zones()}
    zones = []
    for name, shape in AREAS.items():
        if name in have:
            continue
        keep = Zone()
        keep.type = ZoneType.ZT_RULE_AREA
        keep.layers = [BoardLayer.BL_F_Cu, BoardLayer.BL_In1_Cu, BoardLayer.BL_In2_Cu, BoardLayer.BL_B_Cu]
        keep.outline = box(*shape)
        keep.name = name
        keep.proto.rule_area_settings.keepout_copper = True
        keep.proto.rule_area_settings.keepout_tracks = True
        keep.proto.rule_area_settings.keepout_vias = True
        zones.append(keep)
    if zones:
        b.create_items(zones)

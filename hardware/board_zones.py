"""Ground pours on all four layers, one per side of the isolation barrier.  usage: cad run board_zones.py"""
from cad import kicad_pcb
from kicode.board_types import Zone, ZoneType, ZoneConnectionStyle, BoardLayer
from kicode.geometry import PolygonWithHoles, PolyLine, PolyLineNode
from kicode.util.units import from_mm

from outline import BARRIER, BARRIER_HALF, H, W, sheet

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


with kicad_pcb.edit(B) as b:
    if not [z for z in b.get_zones() if z.type == ZoneType.ZT_COPPER]:
        nets = {n.name.lstrip("/"): n for n in b.get_nets()}
        zones = []
        for net, shape in (("BGND", box(*sheet(0.4, 0.4), *sheet(BARRIER - BARRIER_HALF - 0.05, H - 0.4))),
                           ("GND", box(*sheet(BARRIER + BARRIER_HALF + 0.05, 0.4), *sheet(W - 0.4, H - 0.4)))):
            for layer, name in ((BoardLayer.BL_F_Cu, "front"), (BoardLayer.BL_In1_Cu, "inner 1"),
                                (BoardLayer.BL_In2_Cu, "inner 2"), (BoardLayer.BL_B_Cu, "back")):
                z = Zone()
                z.type = ZoneType.ZT_COPPER
                z.layers = [layer]
                z.outline = shape
                z.net = nets[net]
                z.name = f"{net} {name}"
                z.clearance = from_mm(0.25)
                z.min_thickness = from_mm(0.25)
                zones.append(z)
        b.create_items(zones)
    b.refill_zones()

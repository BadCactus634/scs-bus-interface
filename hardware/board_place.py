"""Outline and placement of the board, both sides.  usage: cad run board_place.py"""
import math

from cad import kicad_pcb
from kicode.board_types import BoardArc, BoardLayer, BoardSegment
from kicode.geometry import Angle, Vector2
from kicode.util.units import from_mm

from outline import corners, sheet

# ref: (x, y, angle) in the frame of outline.py. Connectors, buttons, LEDs, converter and module sit where the
# case wants them; the small parts were placed by a search on wire length and on the distance of each capacitor
# from its pin, then checked by hand.
TOP = {
    "C1": (7.25, 11.25, 270), "C16": (29, 5, 0), "D1": (13, 9.7, 270), "D2": (12.25, 3.05, 180),
    "D8": (49.6, 22.2, 90), "D9": (55.4, 22.2, 90), "D10": (38.6, 22.2, 90), "D11": (61.2, 22.2, 90),
    "D12": (19.5, 10.5, 0), "F1": (22.25, 21.5, 90), "F2": (27.25, 24.75, 180), "H1": (3.6, 3.6, 0),
    "H2": (82, 3.6, 0), "J1": (19.2, 25.4, 270), "J2": (81.95, 24.6, 90), "J3": (49.1, 28.6, 90),
    "J4": (82, 11.5, 90), "L1": (11.75, 16.4, 90), "L2": (18.5, 16.25, 90), "L3": (25.75, 12.5, 90),
    "L4": (19.75, 5, 0), "R13": (25.75, 19.25, 90), "SW1": (49.6, 15.6, 90), "SW2": (55.4, 15.6, 90),
    "SW3": (61.2, 15.6, 90), "TP2": (36.25, 25.25, 270), "TP3": (31.75, 23.5, 270), "TP4": (30, 18.25, 0),
    "TP5": (33, 20, 0), "U6": (69.5, 21.5, 0), "U7": (71, 11, 0), "U8": (37.38, 3.5, 0),
}
# on the back a part is its footprint mirrored top to bottom, then turned
BACK = {
    "C2": (10.5, 6.75, 90), "C3": (29.5, 26.25, 180), "C4": (30.25, 17.25, 90), "C5": (26, 18.25, 0),
    "C6": (39.75, 14.5, 90), "C7": (32.75, 5.25, 90), "C8": (48.25, 13, 0), "C9": (42.5, 12.25, 90),
    "C10": (67, 23.75, 0), "C11": (66.5, 20.5, 90), "C12": (67.25, 7.75, 90), "C13": (64.25, 8.5, 180),
    "C14": (65, 13.5, 270), "C15": (71.2, 23.25, 90), "C17": (38.5, 5.75, 180), "C18": (51, 5.75, 0),
    "D3": (14, 8.75, 90), "D4": (35.5, 10.25, 0), "D5": (31.75, 13.5, 90), "D6": (22.75, 11, 0),
    "D7": (70.75, 27.6, 0), "D13": (52.25, 9, 180), "Q1": (26.75, 11, 180), "R1": (11.75, 16.75, 90),
    "R2": (18.5, 16.5, 90), "R3": (11, 9.75, 180), "R4": (32.75, 25.75, 270), "R5": (29.25, 28.25, 180),
    "R6": (32.75, 18.25, 270), "R7": (33.5, 21, 0), "R8": (33.5, 23, 180), "R9": (36.75, 20.5, 270),
    "R10": (35, 12.75, 0), "R11": (28, 8, 180), "R12": (28.5, 6, 0), "R14": (50.75, 16, 180), "R15": (80, 25, 90),
    "R16": (76.75, 20.25, 90), "R17": (62.75, 15, 90), "R18": (56.75, 16, 270), "R19": (74.25, 16.75, 90),
    "R20": (64.25, 10.5, 0), "R21": (50, 20.5, 270), "R22": (61.75, 20.5, 180), "R23": (77.5, 16.5, 90),
    "R24": (73.5, 11.75, 0), "R25": (68, 16.75, 180), "R26": (38.75, 20.5, 270), "R27": (17.5, 7.5, 90),
    "TP1": (14.75, 18.25, 90), "TP6": (24.75, 7.25, 270), "TP7": (61, 4.5, 180), "TP8": (56.25, 21.75, 180),
    "U1": (7.25, 8.75, 270), "U2": (27.75, 22.25, 180), "U3": (31.75, 9.25, 90), "U4": (45, 17, 180),
    "U5": (74.3, 23.6, 180),
}


def edge(b):
    """The outline as lines and arcs."""
    points, items = corners(), []

    def add(kind, **where):
        item = kind()
        item.layer = BoardLayer.BL_Edge_Cuts
        for name, p in where.items():
            setattr(item, name, Vector2.from_xy_mm(*sheet(*p)))
        item.attributes.stroke.width = from_mm(0.1)
        items.append(item)

    ends = []
    for i, (x, y, r) in enumerate(points):
        before, after = points[i - 1], points[(i + 1) % len(points)]
        toward = [((q[0] - x) / math.dist(q[:2], (x, y)), (q[1] - y) / math.dist(q[:2], (x, y))) for q in (before, after)]
        a, c = [(x + r * u, y + r * v) for u, v in toward]
        centre = (x + r * (toward[0][0] + toward[1][0]), y + r * (toward[0][1] + toward[1][1]))
        d = math.dist(centre, (x, y))
        mid = (centre[0] + (x - centre[0]) * r / d, centre[1] + (y - centre[1]) * r / d)
        add(BoardArc, start=a, mid=mid, end=c)
        ends.append((a, c))
    for i, (a, c) in enumerate(ends):
        add(BoardSegment, start=c, end=ends[(i + 1) % len(ends)][0])
    b.create_items(items)


with kicad_pcb.edit("scs-interface.kicad_pcb") as b:
    if b.get_copper_layer_count() != 4:
        b.set_enabled_layers(4, [layer for layer in b.get_enabled_layers()
                                 if layer not in (BoardLayer.BL_F_Cu, BoardLayer.BL_B_Cu)])
    footprints = {f.reference_field.text.value: f for f in b.get_footprints()}
    missing = set(footprints) ^ (set(TOP) | set(BACK))
    if missing:
        raise SystemExit(f"not placed, or not on the board: {sorted(missing)}")
    flip = [footprints[r] for r in BACK if footprints[r].layer == BoardLayer.BL_F_Cu]
    if flip:
        b.flip_items(flip)
        footprints = {f.reference_field.text.value: f for f in b.get_footprints()}
    for ref, (x, y, angle) in {**TOP, **BACK}.items():
        f = footprints[ref]
        f.position = Vector2.from_xy_mm(*sheet(x, y))
        f.orientation = Angle.from_degrees(angle)
    b.update_items(list(footprints.values()))
    if not any(s.layer == BoardLayer.BL_Edge_Cuts for s in b.get_shapes()):
        edge(b)

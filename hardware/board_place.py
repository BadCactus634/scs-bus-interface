"""Outline, placement and antenna keepout of the board.  usage: cad run board_place.py"""
from cad import kicad_pcb
from kicode.board_types import BoardRectangle, BoardLayer
from kicode.geometry import Angle, Vector2
from kicode.util.units import from_mm

X0, Y0, W, H = 100, 88, 80, 62

# ref: (x, y, angle)
AT = {
    # bus side, input chain
    "J1": (111.2, 125, -90), "F1": (112, 118.6, 0), "L1": (118, 119, 0), "R1": (118, 115.4, 0),
    "L2": (118, 131, 0), "R2": (118, 134.6, 0), "D1": (123.3, 125, 180), "D2": (130, 125, 90),
    "TP1": (130, 119, 0), "TP2": (130, 131.5, 0), "H1": (104, 92, 0), "H2": (104, 146, 0),
    # bus side supply
    "D3": (113, 108, 0), "R3": (117.5, 108, 0), "C1": (122.5, 108, 0), "U1": (127.5, 108, 0),
    "C2": (132, 108, 90),
    # receiver
    "R4": (123, 113, 0), "R5": (127, 113, 0), "C3": (131, 113, 0), "R6": (123, 116, 0),
    "R7": (127, 116, 0), "C4": (134.5, 112.5, 90), "U2": (136, 119, 0), "R8": (131.5, 116, 90),
    "R9": (140.5, 114.5, 90), "C5": (140.5, 119, 90), "TP3": (129.8, 103.4, 0),
    "TP4": (134.6, 103.4, 0), "TP5": (140, 108, 0),
    # transmitter
    "C6": (139.5, 133, 90), "R10": (137, 133, 90), "D4": (134, 132, 90), "D5": (134, 137, 90),
    "U3": (139, 137.5, 0), "C7": (140, 141.5, 90), "R11": (134, 141.5, 90),
    "R12": (131.5, 141.5, 90), "Q1": (128.5, 141, 0), "D6": (128.5, 136, 0),
    "L3": (123, 141, 0), "R13": (116, 141, 0), "F2": (109.6, 141, 0), "TP6": (134, 146, 0),
    # barrier
    "U4": (143.5, 125, 180), "C9": (140.2, 128.8, 0), "C8": (147.2, 128.8, 0), "R14": (148.9, 126.6, 0),
    # module and its parts
    "U7": (169, 118, -90), "C12": (168.5, 108.5, 0), "C13": (172.5, 108.5, 0),
    "R20": (164.5, 108.5, 90), "R17": (162, 108.5, 90), "C14": (159.5, 108.5, 90),
    "SW1": (151.4, 105.0, 0), "SW2": (151.4, 113.0, 0), "R18": (162, 128.4, 0), "R19": (158, 128.4, 0),
    "D8": (157.8, 118, 0), "R21": (160.8, 118, 0), "D9": (157.8, 121.5, 0), "R22": (160.8, 121.5, 0),
    # usb and power
    "J2": (162, 146.35, 0), "U5": (162, 137.5, 90), "R15": (155.2, 143, 90), "R16": (168.8, 143, 90),
    "D7": (172, 139.35, 0), "C10": (176.8, 134, 90), "U6": (170.5, 133, 0), "C11": (163, 131, 90),
    "J3": (149.5, 134, 0), "TP7": (153.5, 147, 0), "TP8": (155.4, 134, 0),
    "SW3": (151.4, 121.0, 0),
    "D11": (157.8, 125, 0),
    "R25": (160.8, 125, 0),
    "D10": (111.5, 113.2, 0),
    "R26": (115.5, 113.2, 0),
    "J4": (168.7, 91.6, 180),
    "R23": (160.4, 110.8, 0),
    "R24": (160.4, 113.4, 0),
    "C15": (165.3, 137.8, 90),
    "D12": (112.6, 92.4, 0), "R27": (112.4, 98.4, 0), "L4": (118.6, 98.2, 0),
    "C16": (127.8, 94, 0), "C17": (119.5, 92.2, 0), "U8": (135.72, 93.5, 0), "C18": (158.5, 98, 90),
    "D13": (163, 97, 90),
    "H3": (176, 92, 0), "H4": (176, 146, 0),
}

with kicad_pcb.edit("scs-interface.kicad_pcb") as b:
    footprints = {f.reference_field.text.value: f for f in b.get_footprints()}
    missing = set(footprints) - set(AT)
    if missing:
        raise SystemExit(f"not placed: {sorted(missing)}")
    for ref, (x, y, angle) in AT.items():
        f = footprints[ref]
        f.position = Vector2.from_xy_mm(x, y)
        f.orientation = Angle.from_degrees(angle)
    b.update_items(list(footprints.values()))
    if not any(s.layer == BoardLayer.BL_Edge_Cuts for s in b.get_shapes()):
        edge = BoardRectangle()
        edge.layer = BoardLayer.BL_Edge_Cuts
        edge.top_left = Vector2.from_xy_mm(X0, Y0)
        edge.bottom_right = Vector2.from_xy_mm(X0 + W, Y0 + H)
        edge.attributes.stroke.width = from_mm(0.1)
        b.create_items(edge)

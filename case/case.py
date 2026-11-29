"""Two part snap-fit case for the SCS interface board, printable without supports
(print the lid with its outer face on the bed).

usage: python case.py     (build123d)    writes case-base.stl/.step and case-lid.stl/.step

Board coordinates are KiCad's (origin top left of the 80 x 62 mm board, y down); the case is
centred on the board with y up. Numbers marked "board" come from scs-interface.kicad_pcb.
"""
from build123d import *

PW, PH, PT = 80.0, 62.0, 1.6          # board
CLR, WALL, FLOOR, STAND = 0.5, 1.6, 1.6, 3.0
ABOVE = 13.0                          # free height over the board: tallest part is the converter, 12 mm
IW, IH = PW + 2 * CLR, PH + 2 * CLR
OW, OH = IW + 2 * WALL, IH + 2 * WALL
ZB = FLOOR + STAND                    # underside of the board
ZT = ZB + PT                          # top of the board
HB = ZT + ABOVE                       # top of the base walls
LID, LIP, LIPGAP = 1.6, 3.0, 0.15


def at(x, y):
    """Board point (KiCad x, y measured from the board's top left corner) to case xy."""
    return x - PW / 2, PH / 2 - y


# (board x, board y) of the 3.2 mm mounting holes, buttons and LEDs
HOLES = [(4, 4), (4, 58), (76, 4), (76, 58)]
BUTTONS = [(51.4, 17), (51.4, 25), (51.4, 33)]            # RESET, BOOT, USER
LEDS = [(57.8, 30), (57.8, 33.5), (57.8, 37), (11.5, 25.2)]  # PWR, ACT, USR, BUS ON

# openings in the walls: (wall, centre along the wall, width, height above the board top)
TERMINAL = ("left", at(0, 37)[1], 12.5, 13.0)    # J1, wire side faces the left wall (10.2 mm wide, 5.08 mm pitch)
USB = ("bottom", at(62, 0)[0], 12.5, 5.2, 1.9)   # J2, wide enough for the plug overmold
QWIIC = ("top", at(68.7, 0)[0], 8.5, 4.8)        # J4
WINDOWS = [("bottom", -12.0), ("bottom", 8.0), ("top", -12.0), ("top", 8.0)]  # snap windows


def opening(spec, extra=0.0):
    wall, c, w, h, *below = spec
    z0, z1 = ZT - (below[0] if below else 0.4), ZT + h
    if wall in ("left", "right"):
        sx, sy, px, py = 2 * WALL + 2.5 + extra, w, (-1 if wall == "left" else 1) * (OW / 2 - WALL / 2), c
    else:
        sx, sy, px, py = w, 2 * WALL + 2.5 + extra, c, (-1 if wall == "bottom" else 1) * (OH / 2 - WALL / 2)
    return Pos(px, py, (z0 + z1) / 2) * Box(sx, sy, z1 - z0)


MIN = (Align.CENTER, Align.CENTER, Align.MIN)


def base():
    p = Box(OW, OH, HB, align=MIN) - Pos(0, 0, FLOOR) * Box(IW, IH, HB, align=MIN)
    for x, y in HOLES:                           # standoffs with a pin through the mounting hole
        cx, cy = at(x, y)
        p += Pos(cx, cy, FLOOR) * Cylinder(3.2, STAND, align=MIN)
        p += Pos(cx, cy, FLOOR) * Cylinder(1.45, STAND + PT + 0.4, align=MIN)
    for spec in (TERMINAL, USB, QWIIC):
        p -= opening(spec)
    for wall, x in WINDOWS:
        y = (-1 if wall == "bottom" else 1) * (OH / 2 - WALL / 2)
        p -= Pos(x, y, HB - 1.6) * Box(6, WALL + 1, 1.4)
    return p


def lid():
    lw, lh = IW - 2 * LIPGAP, IH - 2 * LIPGAP
    p = Box(OW, OH, LID, align=MIN)
    p += Pos(0, 0, -LIP) * Box(lw, lh, LIP, align=MIN) - Pos(0, 0, -LIP) * Box(lw - 2.6, lh - 2.6, LIP, align=MIN)
    for x, y in HOLES:                           # posts that hold the board down on the standoffs
        cx, cy = at(x, y)
        drop = HB - ZT - 0.1
        p += Pos(cx, cy, -drop) * Cylinder(2.75, drop, align=MIN)
        p -= Pos(cx, cy, -drop) * Cylinder(1.65, 1.2, align=MIN)
    for wall, x in WINDOWS:                      # snap bumps, 0.35 mm into the windows
        y = (-1 if wall == "bottom" else 1) * (lh / 2 + 0.25)
        p += Pos(x, y, -1.5) * Box(5, 0.5, 1.0)
    for spec in (TERMINAL, USB, QWIIC):          # keep the lip out of the connector openings
        p -= Pos(0, 0, -HB) * opening(spec, 1.0)
    for x, y in BUTTONS:
        cx, cy = at(x, y)
        p -= Pos(cx, cy, 0) * Cylinder(1.3, LID, align=MIN)
    for x, y in LEDS:
        cx, cy = at(x, y)
        p -= Pos(cx, cy, 0) * Cylinder(0.9, LID, align=MIN)
    return p


if __name__ == "__main__":
    b, l = base(), lid()
    for name, part in (("base", b), ("lid", l)):
        export_stl(part, f"case-{name}.stl")
        export_step(part, f"case-{name}.step")
        bb = part.bounding_box()
        print(name, f"{bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, {part.volume / 1000:.1f} cm3,",
              "solids:", len(part.solids()))
    print(f"outer {OW:.1f} x {OH:.1f}, height closed {HB + LID:.1f} mm")

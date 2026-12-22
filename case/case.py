"""DIN rail case for the SCS interface board: two modules wide, base and lid, no screws.

usage: python case.py [board.step]     (build123d; writes case-base and case-lid, .stl and .step)

With board.step (made by ../hardware/render.py) it only checks that nothing touches the board and its parts,
the bus plug and a TH35 rail.

Case frame, mm: X along the module (0 = bottom end, where the bus wires enter; it points up on the wall),
Y across it (35 = two modules), Z from the rail towards who looks at it (0 = front face of the rail).
Board positions come from ../hardware/outline.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hardware"))
sys.dont_write_bytecode = True
import outline as pcb
from build123d import *

L, WIDE = 90.0, 35.0                    # DIN 43880: 17.5 mm per module
WALL, FLOOR, LID = 1.6, 2.0, 1.6
SHOULDER, FRONT, BACK = 43.5, 54.0, -4.0
HEAD = (22.75, 67.25)                   # the raised part that shows through the 46 mm slot of a panel
RIM = SHOULDER - LID                    # top of the base walls
BX, BY = (L - pcb.W) / 2, (WIDE - pcb.H) / 2   # board corner in the case
ZT = 28.0                               # components face of the board
ZB = ZT - pcb.T
RAIL = (27.5, 62.5)                     # TH35 rail, flanges 1 to 1.5 mm thick

# bus plug KF2EDGK-5.08-2P in its socket KF2EDGR-5.08-2P, see plug()
PLUG_X, PLUG_Y = BX + pcb.NOTCH_X, WIDE - BY - pcb.BUS_PLUG_Y
HOOK_TOP = 10.7                         # above the board: the hook of the plug, that goes over the socket
HOOK_ROOM = 11.8                        # and what it needs while it climbs over the lip of the socket
POCKET_FLOOR, POCKET_Y, POCKET_WALL = ZT - 0.8, 13.1, 1.4
POCKET_X = PLUG_X - 0.3


def at(x, y):
    """Board point to case X, Y."""
    return BX + x, WIDE - BY - y


def box(x0, y0, z0, x1, y1, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def rod(x, y, z0, z1, d):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def rounded(x0, x1, z0, z1, r=2.0):
    """Block over the full width with rounded upright edges."""
    b = box(x0, 0, z0, x1, WIDE, z1)
    return fillet(b.edges().filter_by(Axis.Z), r)


def plug(lift=0.0):
    """The plug in place, as on the drawings (KF2EDGK-5.08 and the no name 2EDG ones, 0.2 mm apart); lift is how far the hook is bent up.

    10.16 wide, body 15.2 high and 9.2 long, 18.9 with the part inside the socket. The drawings do not show the
    two parts together: the height over the board (0.2 mm) comes from fitting one side view into the other.
    """
    z, x1 = ZT + 0.2, PLUG_X - 0.3
    x0, y0, y1 = x1 - 9.7, PLUG_Y - 5.08, PLUG_Y + 5.08
    p = box(x0 + 0.5, y0, z, x1, y1, z + 15.2) + box(x0, y0 + 0.5, z + 1, x1 - 5, y1 - 0.5, z + 12)
    for y in (PLUG_Y - 2.54, PLUG_Y + 2.54):
        p -= box(x0 - 1, y - 1.9, z + 2.6, x0 + 6, y + 1.9, z + 7)      # wire
        p -= rod(x0 + 5.1, y, z + 12, z + 16, 4)                        # screw
    return p + box(x1 - 1, PLUG_Y - 3.5, ZT + 7.9 + lift, x1 + 5.2, PLUG_Y + 3.5, ZT + HOOK_TOP + lift)


# snap bumps of the lid, X centre and side; the long side walls bend, there is no hook to break
SNAPS = [(18.5, 0), (18.5, 1), (78.0, 0), (78.0, 1)]
LEDGES = [(9.2, 0, 13.8, 1.8), (52.2, 0, 56.8, 1.8), (80.2, 0, 85.6, 1.8), (9.7, 29.0, 13.8, 30.8),
          (60.2, 29.0, 64.8, 30.8), (1.5, 15.6, 7.0, 17.9)]    # under the board, board coordinates


def base():
    p = rounded(0, L, BACK, RIM)
    p += rounded(0, L, BACK, SHOULDER) & box(0, 0, 0, POCKET_X, POCKET_Y + POCKET_WALL, SHOULDER)
    p -= box(WALL, WALL, FLOOR, L - WALL, WIDE - WALL, 60)
    p -= box(66, WALL, -2, L - WALL, WIDE - WALL, FLOOR)

    # board supports, and the pocket that takes the bus plug: open to the end (wires) and to the front (screws)
    for x0, y0, x1, y1 in LEDGES:
        (a, d), (c, b) = at(x0, y0), at(x1, y1)
        b, d = (WALL if y1 == pcb.H else b), (WIDE - WALL if y0 == 0 else d)
        p += box(a, b, 1, c, d, ZB)
    p += box(0.5, 0.5, 1, POCKET_X, POCKET_Y + POCKET_WALL, SHOULDER) & rounded(0, L, BACK, SHOULDER)
    # hollow under the pocket, open on one side: its floor is an 8 mm bridge
    p -= box(WALL, WALL, FLOOR, POCKET_X - WALL, POCKET_Y + POCKET_WALL + 1, POCKET_FLOOR - WALL)
    p -= box(-1, WALL, POCKET_FLOOR, POCKET_X + 1, POCKET_Y, 60)

    # on the top end: the USB opening takes the body of a plug
    usb = at(0, pcb.USB_Y)[1]
    p -= fillet(box(L - 3, usb - 6.2, ZT - 1.9, L + 1, usb + 6.2, ZT + 5.2).edges().filter_by(Axis.X), 2)
    # place for an RP-SMA socket: a blind hole, drill through the last 0.4 mm if you want the antenna outside
    p -= Pos(L - WALL + 0.6 - 1, 20.6, ZT + 7) * Rot(0, 90, 0) * Cylinder(3.3, 3.2)
    for i in range(6):                                    # air: cold in at the bottom end, warm out at the top
        y = 8.75 + 3.5 * i
        p -= box(L - 3, y - 0.8, 7, L + 1, y + 0.8, 21)
        if y > POCKET_Y + 2.5:
            p -= box(-1, y - 0.8, 7, 3, y + 0.8, 21)

    # windows for the snap bumps: blind, so the sides stay clean
    for x, side in SNAPS:
        y0, y1 = (WALL - 0.9, WALL + 1) if side == 0 else (WIDE - WALL - 1, WIDE - WALL + 0.9)
        p -= box(x - 3.4, y0, RIM - 3.05, x + 3.4, y1, RIM - 1.25)
    p -= box(L - WALL - 0.2, WIDE / 2 - 4, RIM - 0.9, L + 1, WIDE / 2 + 4, RIM + 1)      # to pry the lid off

    # rail: fixed tooth on top, spring latch at the bottom, two ribs inside the hat of the rail
    p -= box(RAIL[0] - 0.3, -1, BACK - 1, RAIL[1] + 0.2, WIDE + 1, 0)
    p += box(RAIL[1] - 1.6, 0, BACK, RAIL[1] + 1, WIDE, -1.7)
    for x in (34, 53):
        p += box(x, 0, BACK, x + 3, WIDE, 0.5)
    p += box(WALL, WALL, 0.8, RAIL[0] - 0.3, WIDE - WALL, 2.4)
    p -= box(WALL, WALL, BACK - 1, RAIL[0] - 1.9, WIDE - WALL, 0.8)
    p -= box(RAIL[0] - 3, 10.3, BACK - 1, RAIL[0] + 1, 24.7, 0)
    p -= box(-1, 13.0, BACK - 1, 3, 22.0, 0.2)
    return p + latch()


def latch():
    """Printed in place, flat on the bed: a stiff C frame on one thin beam that bends in the layer plane."""
    z0, z1 = BACK, -0.5
    p = box(1, 1, z0, 15, 5, 1.2)                         # anchor, joined to the wall and to the floor
    p -= box(-1, -1, z0 - 1, 7, 6, 0.8)
    p += box(10.2, 4.5, z0, 11.8, 29, z1)                 # beam
    p += box(4.0, 28.4, z0, 18.6, 32.6, z1)               # frame
    p += box(4.0, 13.6, z0, 8.0, 32.6, z1) + box(14.6, 11.0, z0, 18.6, 32.6, z1)
    p += box(18, 11.0, z0, RAIL[0] - 0.7, 24.0, z1)
    nose = box(RAIL[0] - 2, 11.0, z0, RAIL[0] + 1.5, 24.0, -1.7)
    p += chamfer(nose.edges().filter_by(Axis.Y).group_by(Axis.Z)[0].sort_by(Axis.X)[-1], 1.6)
    tab = box(-7.0, 14.0, z0, 5, 21.0, z1)
    tab = fillet(tab.edges().filter_by(Axis.Z).group_by(Axis.X)[0], 1.5)
    return p + tab - box(-5.2, 15.5, z0 - 1, -2.4, 19.5, z1 + 1)   # slot for the screwdriver


def label(text, x, y, size, align, bold=False):
    """Text engraved on the front, upright when the module is on the wall."""
    t = Text(text, font_size=size, font="Bahnschrift", font_style=FontStyle.BOLD if bold else FontStyle.REGULAR,
             align=(align, Align.CENTER))
    return extrude(Pos(x, y, FRONT - 0.4) * Rot(0, 0, -90) * t, 1)


def lid():
    p = rounded(0, L, RIM, SHOULDER)
    head = rounded(*HEAD, RIM, FRONT, 1.2)
    p += chamfer(head.faces().sort_by(Axis.Z)[-1].edges(), 0.8)
    p -= box(HEAD[0] + WALL, WALL, 0, HEAD[1] - WALL, WIDE - WALL, FRONT - LID)
    p -= box(-1, -1, 0, POCKET_X + 0.5, POCKET_Y + POCKET_WALL + 0.2, 60)
    # closes the gap above the bus socket, but for the hook of the plug
    p += box(POCKET_X + 0.7, WALL + 0.2, ZT + HOOK_ROOM, POCKET_X + 1.9, POCKET_Y + POCKET_WALL, RIM + 0.5)

    # lip and bumps
    gap = 0.15
    for x, side in SNAPS:
        y = WALL + gap if side == 0 else WIDE - WALL - gap
        inward = 1 if side == 0 else -1
        ys = sorted((y, y + 1.6 * inward))
        p += box(x - 5.5, ys[0], RIM - 3.6, x + 5.5, ys[1], RIM + 0.5)
        profile = Polyline((y, RIM - 2.95), (y - 0.55 * inward, RIM - 2.4), (y - 0.55 * inward, RIM - 1.9),
                           (y, RIM - 1.35), close=True)
        bump = extrude(Plane.YZ * make_face(profile), 3, both=True)
        p += Pos(x, 0, 0) * bump
    p -= box(POCKET_X, PLUG_Y - 5.2, ZT, PLUG_X + 5.2, POCKET_Y, ZT + HOOK_ROOM)     # the lip near the hook

    # what holds the board down: two pins through its holes, two posts
    for x, y in pcb.HOLES:
        cx, cy = at(x, y)
        p += rod(cx, cy, ZT + 0.15, RIM + 0.5, 5.5) + rod(cx, cy, ZB + 0.3, ZT + 1, pcb.HOLE_D - 0.35)
    cx, cy = at(pcb.BARRIER, 28.4)
    p += box(cx - 1.4, cy - 1.6, ZT + 0.15, cx + 1.4, cy + 1.6, FRONT - 1)
    p += rod(*at(74.4, 28.4), ZT + 0.15, RIM + 0.5, 4)

    # light and pin guides
    for name, (x, y) in pcb.LEDS.items():
        cx, cy = at(x, y)
        p += rod(cx, cy, ZT + 1.4, FRONT - 1, 4.4)
        p -= rod(cx, cy, 0, 60, 2.0)
        p -= label(name, cx, cy - 2.4, 3.2, Align.MIN)
    for name, (x, y) in pcb.BUTTONS.items():
        cx, cy = at(x, y)
        p += rod(cx, cy, ZT + 2.4, FRONT - 1, 4.6)
        p -= rod(cx, cy, 0, 60, 2.2)
        p -= label(name, cx, cy + 2.6, 3.2, Align.MAX)
    p -= label("SCS", HEAD[0] + 8.2, WIDE - 4.0, 9.0, Align.MIN, True)
    return p


def check(parts, board_file):
    """Overlaps, in mm3, with the board and its parts, the plug and the rail."""
    board = import_step(board_file)
    low = min(s.bounding_box().min.Z for s in board.solids() if s.bounding_box().size.X > 80)
    solids = [Pos(BX, BY, ZB - low) * s for s in board.solids()]
    rail = box(RAIL[0], -5, -1, RAIL[0] + 5, 40, 0) + box(RAIL[1] - 5, -5, -1, RAIL[1], 40, 0)
    rail += box(RAIL[0] + 4, -5, -7.5, RAIL[0] + 5, 40, 0) + box(RAIL[1] - 5, -5, -7.5, RAIL[1] - 4, 40, 0)
    things = {"plug": [plug()], "plug, hook up": [plug(0.9)], "rail": [rail], "board": solids}
    bad = 0
    for name, part in parts.items():
        for what, group in things.items():
            common = part & Compound(group)
            hits = [f"{k.volume:.2f} at board {k.center().X - BX:.1f}, {WIDE - BY - k.center().Y:.1f}, "
                    f"{k.center().Z - ZT:.1f} over it" for k in (common.solids() if common else []) if k.volume > 1e-3]
            bad += len(hits)
            print(f"  {name} / {what}: overlaps {hits or 'none'}", flush=True)
    common = parts["base"] & parts["lid"]
    v = sum(s.volume for s in common.solids()) if common else 0
    print(f"  base / lid: overlap {v:.3f} mm3")
    return bad or v > 1e-3


if __name__ == "__main__":
    here = Path(__file__).parent
    parts = {"base": base(), "lid": lid()}
    if len(sys.argv) > 1:
        sys.exit(bool(check(parts, sys.argv[1])))
    for name, part in parts.items():
        flat = part if name == "base" else Rot(180, 0, 0) * part      # as printed: the lid on its face
        flat = Pos(0, 0, -flat.bounding_box().min.Z) * flat
        export_stl(flat, str(here / f"case-{name}.stl"), tolerance=0.02)
        export_step(part, str(here / f"case-{name}.step"))
        size = part.bounding_box().size
        print(name, f"{size.X:.1f} x {size.Y:.1f} x {size.Z:.1f} mm, {part.volume / 1000:.1f} cm3, solids: "
              f"{len(part.solids())}, valid: {part.is_valid}")

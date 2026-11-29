"""Silkscreen: labels as filled outlines on both sides, the A8 waveform and the isolation line.

usage: python silkscreen.py     (needs fontTools; run after the board is routed)
The font is Bahnschrift, shipped with Windows; set SILK_FONT to use another one.
"""
import os
import re
import uuid
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
BOARD = HERE / "scs-interface.kicad_pcb"
FONT = os.environ.get("SILK_FONT", "C:/Windows/Fonts/bahnschrift.ttf")
TAG = "51150000"  # first group of every uuid made here, so a second run replaces them

# text, x, y (baseline centre or start), cap height mm, anchor, weight, tracking
LABELS = [
    ("SCS", 102.0, 104.0, 4.0, "start", 700, 0.06),
    ("INTERFACE", 102.0, 106.9, 1.7, "start", 600, 0.06),
    ("SCS BUS", 105.0, 117.4, 1.5, "middle", 600, 0.08),
    ("BUS", 140.6, 149.0, 1.2, "end", 600, 0.1),
    ("LOGIC", 145.9, 149.0, 1.2, "start", 600, 0.1),
    ("USB", 171.0, 148.9, 1.3, "middle", 600, 0.1),
    ("UART", 149.6, 131.6, 1.2, "middle", 600, 0.1),
    ("5V", 151.2, 134.6, 1.2, "start", 400, 0.05),
    ("3V3", 151.2, 137.14, 1.2, "start", 400, 0.05),
    ("GND", 151.2, 139.68, 1.2, "start", 400, 0.05),
    ("TXD", 151.2, 142.22, 1.2, "start", 400, 0.05),
    ("RXD", 151.2, 144.76, 1.2, "start", 400, 0.05),
    ("RESET", 151.4, 109.4, 1.2, "middle", 400, 0.1),
    ("BOOT", 151.4, 117.4, 1.2, "middle", 400, 0.1),
    ("PWR", 159.3, 116.7, 1.2, "middle", 400, 0.08),
    ("ACT", 159.3, 120.4, 1.2, "middle", 400, 0.08),
    ("USR", 159.3, 124.0, 1.2, "middle", 400, 0.08),
    ("USER", 151.4, 125.4, 1.2, "middle", 400, 0.1),
    ("BUS ON", 113.5, 111.2, 1.2, "middle", 400, 0.08),
    ("QWIIC", 168.7, 99.0, 1.2, "middle", 600, 0.1),
    # test points: for whoever debugs the board, so smaller than the rest
    ("V+", 130.0, 117.3, 1.0, "middle", 400, 0.05),
    ("0V", 130.0, 133.9, 1.0, "middle", 400, 0.05),
    ("SIG", 129.8, 105.9, 1.0, "middle", 400, 0.05),
    ("REF", 134.6, 105.9, 1.0, "middle", 400, 0.05),
    ("CMP", 138.6, 108.5, 1.0, "end", 400, 0.05),
    ("GATE", 132.4, 146.5, 1.0, "end", 400, 0.05),
    ("GND", 153.5, 149.1, 1.0, "middle", 400, 0.05),
    ("3V3", 155.4, 132.3, 1.0, "middle", 400, 0.05),
]

# Back side. Coordinates are as seen looking at the back (mirrored when written).
BACK = [
    ("SCS INTERFACE", 158.5, 106.0, 2.8, "middle", 600, 0.06),
    ("REV 1.3", 158.5, 109.8, 1.4, "middle", 400, 0.18),
    ("DESIGNED BY", 158.5, 137.0, 1.2, "middle", 400, 0.12),
    ("STEFANO ROSSI", 158.5, 141.8, 2.2, "middle", 600, 0.06),
    ("ESP32-C3  WIFI + BLE", 119.5, 106.0, 1.4, "middle", 600, 0.06),
    ("READS AND WRITES THE SCS BUS", 119.5, 110.0, 1.4, "middle", 400, 0.06),
    ("ISOLATED FROM THE BUS", 119.5, 114.0, 1.4, "middle", 400, 0.06),
    ("POWERED BY THE BUS OR USB", 119.5, 118.0, 1.4, "middle", 400, 0.06),
    ("FUSE AND SURGE PROTECTION", 119.5, 122.0, 1.4, "middle", 400, 0.06),
    ("USB-C  UART  QWIIC 3V3", 119.5, 126.0, 1.4, "middle", 400, 0.06),
]
MIRROR = 280.0  # x on the board = MIRROR - x as seen from the back


class Flatten(BasePen):
    """Glyph outlines as polygons."""

    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.contours, self.points = [], []

    def _moveTo(self, p):
        self.points = [p]

    def _lineTo(self, p):
        self.points.append(p)

    def _qCurveToOne(self, c, p):
        a = self.points[-1]
        for i in range(1, 7):
            t = i / 6
            self.points.append(tuple((1 - t) ** 2 * a[k] + 2 * (1 - t) * t * c[k] + t * t * p[k]
                                     for k in (0, 1)))

    def _curveToOne(self, c1, c2, p):
        a = self.points[-1]
        for i in range(1, 9):
            t = i / 8
            self.points.append(tuple((1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * c1[k]
                                     + 3 * (1 - t) * t * t * c2[k] + t ** 3 * p[k] for k in (0, 1)))

    def _closePath(self):
        if len(self.points) > 2:
            self.contours.append(self.points)
        self.points = []

    _endPath = _closePath


def area(c):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) / 2


def contains(ring, p):
    odd = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]):
            if p[0] < a[0] + (p[1] - a[1]) / (b[1] - a[1]) * (b[0] - a[0]):
                odd = not odd
    return odd


def solid(contours):
    """KiCad polygons have no holes: join each hole to its outline with a zero width slit."""
    depth = [sum(contains(o, c[0]) for o in contours if o is not c) for c in contours]
    shapes = []
    for i, outer in enumerate(contours):
        if depth[i] % 2:
            continue
        ring = list(outer)
        for j, hole in enumerate(contours):
            if depth[j] != depth[i] + 1 or not contains(outer, hole[0]):
                continue
            h = list(hole)
            if (area(h) > 0) == (area(ring) > 0):
                h.reverse()
            a, b = min(((a, b) for a in range(len(ring)) for b in range(len(h))),
                       key=lambda ab: (ring[ab[0]][0] - h[ab[1]][0]) ** 2
                       + (ring[ab[0]][1] - h[ab[1]][1]) ** 2)
            ring = ring[:a + 1] + h[b:] + h[:b + 1] + ring[a:]
        shapes.append(ring)
    return shapes


fonts = {}


def font(weight):
    if weight not in fonts:
        f = TTFont(FONT)
        if "fvar" in f:
            f = instantiateVariableFont(f, {"wght": weight, "wdth": 100})
        fonts[weight] = f
    return fonts[weight]


def text(label, x, y, cap, anchor, weight, tracking):
    f = font(weight)
    glyphs, cmap = f.getGlyphSet(), f.getBestCmap()
    scale = cap / f["OS/2"].sCapHeight
    track = tracking * f["OS/2"].sCapHeight
    advance, placed = 0, []
    for ch in label:
        name = cmap[ord(ch)]
        placed.append((name, advance))
        advance += glyphs[name].width + track
    width = (advance - track) * scale
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    shapes = []
    for name, offset in placed:
        pen = Flatten(glyphs)
        glyphs[name].draw(pen)
        shapes += solid([[(x + (offset + px) * scale, y - py * scale) for px, py in c]
                         for c in pen.contours])
    return shapes


def ident():
    return TAG + str(uuid.uuid4())[8:]


def polygon(points, layer="F.SilkS"):
    pts = " ".join(f"(xy {x:.4f} {y:.4f})" for x, y in points)
    return (f'\t(gr_poly (pts {pts}) (stroke (width 0) (type solid)) (fill yes) '
            f'(layer "{layer}") (uuid "{ident()}"))\n')


def line(a, b, width=0.18, layer="F.SilkS"):
    return (f'\t(gr_line (start {a[0]:.3f} {a[1]:.3f}) (end {b[0]:.3f} {b[1]:.3f}) '
            f'(stroke (width {width}) (type solid)) (layer "{layer}") (uuid "{ident()}"))\n')


def waveform(x, y, bit, height, layer):
    """The byte that opens every SCS telegram, A8, as it looks on the wire.

    Start bit, eight data bits LSB first, stop bit. A zero is a dip for a third of the bit.
    """
    bits = [0] + [(0xA8 >> i) & 1 for i in range(8)] + [1]
    points = [(x, y)]
    for i, value in enumerate(bits):
        a = x + i * bit
        if value == 0:
            points += [(a, y), (a, y + height), (a + bit / 3, y + height), (a + bit / 3, y)]
    points.append((x + len(bits) * bit, y))
    return [line((MIRROR - a[0], a[1]), (MIRROR - b[0], b[1]), 0.25, layer)
            for a, b in zip(points, points[1:]) if a != b]


def main():
    board = BOARD.read_text(encoding="utf-8")
    # drop what an earlier run added
    board = re.sub(r'(?ms)^\t\(gr_(?:poly|line)\b(?:(?!^\t\)).)*?\(uuid "' + TAG + r'[^"]*"\)\s*\)\n',
                   "", board)
    # references and values stay on the fabrication layers only
    board, hidden = re.subn(
        r'(\(property "Reference" "[^"]*"\s*\(at [^)]*\)(?:\s*\(unlocked yes\))?\s*\(layer "F\.SilkS"\))'
        r'(?!\s*\(hide yes\))', r"\1 (hide yes)", board)

    items = []
    for label in LABELS:
        items += [polygon(p) for p in text(*label)]
    for label in BACK:
        items += [polygon([(MIRROR - x, y) for x, y in p], "B.SilkS") for p in text(*label)]
    items += waveform(150.0, 112.5, 1.7, 1.8, "B.SilkS")
    y = 89.0
    while y < 147.0:
        if not (118.5 < y < 130.0 or 86.5 < y < 100.5):  # isolator and converter
            items.append(line((143.5, y), (143.5, min(y + 1.2, 147.0))))
        y += 2.2

    end = board.rstrip().rfind(")")
    BOARD.write_text(board[:end] + "".join(items) + ")\n", encoding="utf-8")
    print(f"{len(items)} silkscreen items, {hidden} references hidden")


if __name__ == "__main__":
    main()

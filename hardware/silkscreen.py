"""Silkscreen: labels as filled outlines on both sides, the A8 waveform and the isolation line.

usage: python silkscreen.py     (needs fontTools; run after the board is routed)
       python silkscreen.py --boxes   (before: writes where the texts are to tmp/silk.json)
The font is Bahnschrift, shipped with Windows; set SILK_FONT to use another one.
"""
import json
import os
import re
import sys
import uuid
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from outline import BARRIER, H, W, X0, sheet

HERE = Path(__file__).parent
BOARD = HERE / "scs-interface.kicad_pcb"
FONT = os.environ.get("SILK_FONT", "C:/Windows/Fonts/bahnschrift.ttf")
TAG = "51150000"  # first group of every uuid made here, so a second run replaces them

# text, x, y (baseline centre or start, in the frame of outline.py), cap height mm, anchor, weight, tracking, width
# JLCPCB prints letters from 1 mm high with strokes from 0.15 mm: layout_checks.py verifies it
LABELS = [
    ("SCS INTERFACE", 22.6, 29.9, 1.9, "start", 700, 0.05),
    ("SCS BUS", 14.2, 19.9, 1.0, "start", 600, 0.06),
    ("BUS", 43.4, 11.75, 1.0, "end", 600, 0.1),
    ("LOGIC", 46.6, 11.75, 1.0, "start", 600, 0.08),
    ("RESET", 49.6, 20.3, 1.0, "middle", 500, 0.06),
    ("BOOT", 55.4, 20.3, 1.0, "middle", 500, 0.06),
    ("USER", 61.2, 20.3, 1.0, "middle", 500, 0.06),
    ("BUS ON", 39.0, 20.4, 1.0, "middle", 500, 0.05),
    ("PWR", 49.6, 24.9, 1.0, "middle", 500, 0.06),
    ("ACT", 55.4, 24.9, 1.0, "middle", 500, 0.06),
    ("USR", 61.2, 24.9, 1.0, "middle", 500, 0.06),
    ("5V", 49.10, 26.6, 1.0, "middle", 650, 0.04, 75),
    ("3V3", 51.64, 26.6, 1.0, "middle", 650, 0.04, 75),
    ("GND", 54.18, 26.6, 1.0, "middle", 650, 0.04, 75),
    ("TX", 56.72, 26.6, 1.0, "middle", 650, 0.04, 75),
    ("RX", 59.26, 26.6, 1.0, "middle", 650, 0.04, 75),
    ("5V 3V3", 61.6, 28.2, 1.0, "start", 500, 0.02),      # what the bus can spare for something on the header
    ("MAX 50mA", 61.6, 29.8, 1.0, "start", 500, 0.02),
    ("ANT", 81.6, 11.2, 1.1, "middle", 600, 0.08),
    ("USB", 82.0, 18.7, 1.1, "middle", 600, 0.08),
    ("CUT = USB", 36.0, 15.2, 1.0, "middle", 500, 0.05),   # JP1
    ("POWER ONLY", 36.0, 16.7, 1.0, "middle", 500, 0.05),
    # test points: for whoever debugs the board
    ("REF", 31.4, 18.2, 1.0, "start", 500, 0.03),
    ("CMP", 31.7, 20.6, 1.0, "end", 500, 0.03),
    ("SIG", 33.1, 23.9, 1.0, "start", 500, 0.03),
    ("0V", 37.5, 25.7, 1.0, "start", 500, 0.03),
]

# Back side: x is where the text sits on the board, it is mirrored when written.
BACK = [
    ("SCS INTERFACE", 76.3, 10.75, 1.5, "middle", 600, 0.05),
    ("REV 2.3", 76.3, 12.95, 1.1, "middle", 500, 0.15),
    ("DESIGNED BY", 15.6, 2.0, 1.0, "middle", 500, 0.08),
    ("STEFANO ROSSI", 15.6, 4.0, 1.3, "middle", 600, 0.05),
    ("ISOLATED WIFI BLE", 55.0, 24.6, 1.0, "middle", 500, 0.05),
    ("BUS OR USB POWER", 55.0, 26.2, 1.0, "middle", 500, 0.05),
    ("V+", 14.75, 20.9, 1.0, "middle", 500, 0.03),
    ("GATE", 24.7, 5.6, 1.0, "middle", 500, 0.03),
    ("GND", 58.4, 4.8, 1.0, "middle", 500, 0.03),
    ("3V3", 58.6, 22.1, 1.0, "middle", 500, 0.03),
]
MIRROR = 2 * X0 + W  # x on the sheet = MIRROR - x as seen from the back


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


def font(weight, wide=100):
    if (weight, wide) not in fonts:
        f = TTFont(FONT)
        if "fvar" in f:
            f = instantiateVariableFont(f, {"wght": weight, "wdth": wide})
        fonts[weight, wide] = f
    return fonts[weight, wide]


def text(label, x, y, cap, anchor, weight, tracking, wide=100):
    f = font(weight, wide)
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


def boxes():
    """Where every text is, for the checks and for the stitching vias."""
    out = []
    for side, labels in (("top", LABELS), ("bottom", BACK)):
        for label, x, y, *style in labels:
            points = [p for shape in text(label, *sheet(x, y), *style) for p in shape]
            bar = [p[0] for shape in text("I", 0, 0, *style) for p in shape]
            # centred texts only on the back, so mirroring them does not move the box
            assert side == "top" or style[1] == "middle"
            out.append({"text": label, "side": side, "cap": style[0], "stroke": max(bar) - min(bar),
                        "box": [f(p[i] for p in points) for f in (min, max) for i in (0, 1)]})
    (HERE / "tmp").mkdir(exist_ok=True)
    (HERE / "tmp" / "silk.json").write_text(json.dumps(out))


def main():
    board = BOARD.read_text(encoding="utf-8")
    # drop what an earlier run added
    board = re.sub(r'(?ms)^\t\(gr_(?:poly|line)\b(?:(?!^\t\)).)*?\(uuid "' + TAG + r'[^"]*"\)\s*\)\n',
                   "", board)
    # references and values stay on the fabrication layers only
    board, hidden = re.subn(
        r'(\(property "Reference" "[^"]*"\s*\(at [^)]*\)(?:\s*\(unlocked yes\))?\s*\(layer "[FB]\.SilkS"\))'
        r'(?!\s*\(hide yes\))', r"\1 (hide yes)", board)

    items = []
    for label, x, y, *style in LABELS:
        items += [polygon(p) for p in text(label, *sheet(x, y), *style)]
    for label, x, y, *style in BACK:
        x, y = sheet(x, y)
        items += [polygon([(MIRROR - px, py) for px, py in p], "B.SilkS") for p in text(label, MIRROR - x, y, *style)]
    items += waveform(MIRROR - sheet(43.0, 0)[0], sheet(0, 28.2)[1], 1.1, 1.6, "B.SilkS")
    x, y = sheet(BARRIER, 10.8)              # below the converter, which straddles the barrier
    while y < sheet(0, H - 1)[1]:
        items.append(line((x, y), (x, min(y + 1.2, sheet(0, H - 0.6)[1]))))
        y += 2.2

    end = board.rstrip().rfind(")")
    BOARD.write_text(board[:end] + "".join(items) + ")\n", encoding="utf-8")
    print(f"{len(items)} silkscreen items, {hidden} references hidden")


if __name__ == "__main__":
    boxes() if "--boxes" in sys.argv else main()

"""Where a stitching via fits."""
import json
import math
from pathlib import Path

from cad.kicad_pcb import inside

import outline
from outline import sheet

DIA, GAP = 0.6, 0.35
HOLES = [sheet(*h) for h in outline.HOLES]
PEGS = [sheet(79.35, outline.USB_Y - 2.89), sheet(79.35, outline.USB_Y + 2.89)]     # locating pegs of the USB connector
NOTCH = (*sheet(0, outline.NOTCH_Y - 0.9), *sheet(outline.NOTCH_X + 0.9, outline.H))

# a hole through a letter is hard to read: no stitching under the texts (silkscreen.py --boxes writes them)
TEXTS = [t["box"] for t in json.loads(Path(__file__).with_name("tmp").joinpath("silk.json").read_text())]


def near_segment(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def free(board, p, taken, gap=GAP):
    reach = DIA / 2 + gap
    if any(x0 - 0.25 < p[0] < x1 + 0.25 and y0 - 0.25 < p[1] < y1 + 0.25 for x0, y0, x1, y1 in TEXTS):
        return False
    if any(math.dist(p, h) < 2.6 for h in HOLES) or any(math.dist(p, h) < 0.95 for h in PEGS) or inside_box(p, NOTCH):
        return False
    for pad in board.pads:
        ring = pad.polygon
        points = ring[0] if ring and isinstance(ring[0][0], (list, tuple)) else ring
        if not points:
            points = [pad.at]
        if math.dist(p, pad.at) < 0.1 or (len(points) > 2 and inside(p, points)):
            return False
        if any(near_segment(p, points[i - 1], points[i]) < reach for i in range(len(points))):
            return False
    for track in board.tracks:
        if any(near_segment(p, a, b) < reach + track.width / 2
               for a, b in zip(track.points, track.points[1:])):
            return False
    return all(math.dist(p, v) >= DIA + gap for v in taken)


def inside_box(p, box):
    return box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]

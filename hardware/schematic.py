"""Draw scs-interface.kicad_sch from parts.py.  usage: cad run schematic.py"""
import os
import re
import shutil
from pathlib import Path

from cad import kicad_sch
from kicode.geometry import Vector2
from kicode.schematic_types import (GlobalLabel, NoConnectMarker, SchematicText,
                                    SchematicLabelSpinStyle as Spin)

from parts import BLOCKS, FLAGS

HERE = Path(__file__).parent
os.chdir(HERE)
NAME = "scs-interface"

# where each block starts on the A2 sheet, mm, and its width
PLACES = {
    "1 Bus input": (25, 40, 3), "2 Bus side supply": (140, 40, 2),
    "3 Receiver": (225, 40, 3), "4 Transmitter": (340, 40, 3),
    "5 Isolation": (25, 195, 2), "6 USB and power": (110, 195, 3),
    "7 ESP32-C3": (250, 195, 3), "8 LEDs, header, test points, holes": (420, 195, 2),
    "9 Expansion (I2C or UART)": (500, 195, 2),
    "10 Power from the bus (isolated)": (470, 40, 3),
}

LM393_UNITS = {1: ("1", "2", "3"), 2: ("5", "6", "7"), 3: ("4", "8")}

SYMBOL_TABLE = """(sym_lib_table
  (version 7)
  (lib (name "scs")(type "KiCad")(uri "${KIPRJMOD}/lib/scs.kicad_sym")(options "")(descr ""))
  (lib (name "lcsc")(type "KiCad")(uri "${KIPRJMOD}/lib/lcsc.kicad_sym")(options "")(descr ""))
%s)
"""
STOCK = ["Device", "Connector", "Connector_Generic", "Comparator", "74xGxx",
         "Transistor_FET", "Regulator_Linear", "Power_Protection", "Switch",
         "Mechanical", "Jumper", "power"]


def grid(v):
    return round(v / 1.27) * 1.27


def tables(folder="${KICAD10_SYMBOL_DIR}"):
    rows = "".join(
        f'  (lib (name "{n}")(type "KiCad")(uri "{folder}/{n}.kicad_sym")'
        f'(options "")(descr ""))\n' for n in STOCK)
    Path("sym-lib-table").write_text(SYMBOL_TABLE % rows)


def local_copies():
    """The headless KiCad has no stock libraries: copy them from the installed one while drawing."""
    source = Path(os.environ.get("KICAD_SYMBOLS", Path.home() /
                  "AppData/Local/Programs/KiCad/10.0/share/kicad/symbols"))
    Path("lib/stock").mkdir(exist_ok=True)
    for name in STOCK:
        shutil.copyfile(source / f"{name}.kicad_sym", f"lib/stock/{name}.kicad_sym")
    tables("${KIPRJMOD}/lib/stock")


def set_fields(path):
    """Value, footprint and LCSC code, written in the file (over IPC this times out)."""
    wanted = {ref: (value, footprint, lcsc)
              for parts in BLOCKS.values()
              for ref, _, footprint, value, lcsc, _ in parts}
    text = path.read_text(encoding="utf-8")
    pieces = re.split(r"(?m)^(?=	\(symbol$)", text)
    done = set()
    for i, piece in enumerate(pieces):
        ref = re.search(r'\(property "Reference" "([^"]+)"', piece)
        if not ref or ref.group(1) not in wanted or "(lib_id" not in piece:
            continue
        value, footprint, lcsc = wanted[ref.group(1)]
        piece = re.sub(r'(\(property "Value" )"[^"]*"', lambda m: f'{m.group(1)}"{value}"', piece, 1)
        piece = re.sub(r'(\(property "Footprint" )"[^"]*"', lambda m: f'{m.group(1)}"{footprint}"', piece, 1)
        if lcsc and '(property "LCSC"' not in piece:
            at = re.search(r"\(at ([-\d.]+) ([-\d.]+)", piece)
            field = (f'\t\t(property "LCSC" "{lcsc}" (at {at.group(1)} {at.group(2)} 0) '
                     '(hide yes) (effects (font (size 1.27 1.27))))\n')
            where = piece.index('\t\t(property "Reference"')
            piece = piece[:where] + field + piece[where:]
        pieces[i] = piece
        done.add(ref.group(1))
    missing = set(wanted) - done
    if missing:
        raise SystemExit(f"fields not set for {sorted(missing)}")
    path.write_text("".join(pieces).replace('(paper "A4")', '(paper "A2")'), encoding="utf-8")


def main():
    local_copies()
    target = Path(NAME + ".kicad_sch")
    if target.exists():
        target.unlink()
    with kicad_sch.edit(str(target)) as s:
        page = s.get_page_settings()
        items, markers = [], []
        flag_at = [25.0, 330.0]
        for block, parts in BLOCKS.items():
            x0, y0, columns = PLACES[block]
            title = SchematicText()
            title.position = Vector2.from_xy_mm(grid(x0), grid(y0 - 15))
            title.value = block
            items.append(title)
            column, y = 0, [float(y0)] * columns
            for ref, symbol, footprint, value, lcsc, pins in parts:
                column = min(range(columns), key=lambda k: y[k])
                big = len(pins) > 8
                at = Vector2.from_xy_mm(grid(x0 + column * 36), grid(y[column] + (30 if big else 0)))
                placed = s.place_symbol_from_library(symbol, at, reference=ref)
                height = 0.0
                seen = set()
                units = [placed]
                if symbol == "Comparator:LM393":
                    for unit, dy in ((2, 25), (3, 50)):
                        units.append(s.place_symbol_from_library(
                            symbol, Vector2.from_xy_mm(grid(x0 + column * 36), grid(y[column] + dy)),
                            reference=ref, unit=unit))
                for unit, item in enumerate(units, 1):
                    for pin in item.definition.pins:
                        if len(units) > 1 and pin.number not in LM393_UNITS[unit]:
                            continue
                        height = max(height, abs(pin.position.y) / 1e6)
                        if pin.number not in pins:
                            continue
                        end = item.position + pin.position
                        if (end.x, end.y) in seen:
                            continue
                        seen.add((end.x, end.y))
                        net = pins[pin.number]
                        if net is None:
                            mark = NoConnectMarker()
                            mark.position = end
                            markers.append(mark)
                            continue
                        label = GlobalLabel()
                        label.position = end
                        label.text.value = net
                        dx, dy = pin.position.x, pin.position.y
                        if abs(dx) >= abs(dy) and dx != 0:
                            label.spin_style = Spin.SLSS_LEFT if dx < 0 else Spin.SLSS_RIGHT
                        else:
                            label.spin_style = Spin.SLSS_UP if dy < 0 else Spin.SLSS_BOTTOM
                        items.append(label)
                y[column] += max(height * 2, 8) + 20 + (50 if symbol == "Comparator:LM393" else 0) \
                    + (30 if big else 0)
        for n, net in enumerate(FLAGS):
            at = Vector2.from_xy_mm(grid(flag_at[0] + n * 25), grid(flag_at[1]))
            flag = s.place_symbol_from_library("power:PWR_FLAG", at, reference=f"#FLG{n+1:02d}")
            label = GlobalLabel()
            label.position = flag.position + flag.definition.pins[0].position
            label.text.value = net
            label.spin_style = Spin.SLSS_BOTTOM
            items.append(label)
        s.create_items(items + markers)

    set_fields(target)
    tables()
    print("drawn", sum(len(parts) for parts in BLOCKS.values()), "parts")


if __name__ == "__main__":
    main()

#!/bin/sh
# Rebuild the board from the schematic: placement, routing, pours, checks.
set -e
cd "$(dirname "$0")"
rm -f scs-interface.kicad_pcb
mkdir -p tmp
python silkscreen.py --boxes
for step in board_import board_place board_keepout board_esd board_route board_zones board_stitch board_islands; do
    echo "== $step"
    cad run $step.py | grep -E "NOT|FAIL|warnings:|vias|OK:|no room" || true
done
python silkscreen.py
rm -rf __pycache__
cad kicad_pcb drc scs-interface.kicad_pcb | grep -v silk_
cad run layout_checks.py

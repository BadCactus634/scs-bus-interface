#!/bin/sh
# Production files for JLCPCB, from the checked board: gerbers, drill, BOM and placement.
set -e
cd "$(dirname "$0")"
rm -rf ../production/gerbers
cad kicad_pcb export scs-interface.kicad_pcb --to gerbers -o ../production/gerbers
cad kicad_pcb export scs-interface.kicad_pcb --to drill -o ../production/gerbers
cad kicad_pcb export scs-interface.kicad_pcb --to pos -o ../production/raw
python fab.py
python -c "import shutil; shutil.make_archive('../production/gerbers-jlcpcb', 'zip', '../production/gerbers')"

"""Ground pads that no pour reaches.  usage: cad run board_last.py"""
from cad import kicad_pcb
from cad.kicad import route

with kicad_pcb.edit("scs-interface.kicad_pcb") as b:
    result = route(b, [("U4.5", "C9.2"), ("C5.2", "C3.2")], layers={"F.Cu": 1, "B.Cu": 1.2}, via_cost=1)
    b.refill_zones()
print("\n".join(result.human_lines()))

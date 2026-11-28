from cad import kicad_pcb, kicad_sch

(netlist,) = kicad_sch.export("scs-interface.kicad_sch", "netlist", "tmp").written
with kicad_pcb.edit("scs-interface.kicad_pcb") as b:
    print(b.import_netlist(str(netlist)).report)
b = kicad_pcb.read("scs-interface.kicad_pcb")
seen = {}
for p in b.pads:
    seen.setdefault(p.part, []).append((p.number, p.at))
for ref, pads in sorted(seen.items()):
    xs = [a[0] for _, a in pads]; ys = [a[1] for _, a in pads]
    x0, y0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    print(ref, "padspan %.1f x %.1f" % (max(xs) - min(xs), max(ys) - min(ys)),
          "pad1 rel centre", [(round(a[0]-x0,2), round(a[1]-y0,2)) for n, a in pads if n == "1"][:1])

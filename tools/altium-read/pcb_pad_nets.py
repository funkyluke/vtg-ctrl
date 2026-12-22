import sys, json
from altium_monkey import AltiumPcbDoc
b=AltiumPcbDoc.from_file(sys.argv[1])
print('failures', b.section_read_failures(), b.unreadable_streams())
nets=[n.name for n in b.nets]
out={}
for p in b.pads:
    if p.component_index is None or p.component_index<0 or p.component_index>=len(b.components): continue
    c=b.components[p.component_index]
    net = nets[p.net_index] if p.net_index is not None and 0<=p.net_index<len(nets) else None
    out[f"{c.designator}.{p.designator}"]=net
json.dump(out,open(sys.argv[2],'w'),indent=0)
for k in sorted(out):
    if k.split('.')[0] in ('U2','U3','C1','C2','C3','C4','C5','C6','R7'): print(k,out[k])

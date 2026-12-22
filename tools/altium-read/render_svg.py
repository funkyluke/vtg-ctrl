import sys
from altium_monkey import AltiumSchDoc
for f in sys.argv[2:]:
    s=AltiumSchDoc(f)
    svg=s.to_svg()
    if isinstance(svg,bytes): svg=svg.decode()
    out=sys.argv[1]+'/'+f.split('/')[-1].replace('.SchDoc','.svg')
    open(out,'w').write(svg); print(out,len(svg))

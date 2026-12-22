import sys, json
from altium_monkey import AltiumDesign
d = AltiumDesign.from_prjpcb(sys.argv[1])
nl = d.to_netlist()
j = nl.to_json()
if not isinstance(j,(str,bytes)): j=json.dumps(j,indent=1,default=str)
open(sys.argv[2],'w' if isinstance(j,str) else 'wb').write(j)

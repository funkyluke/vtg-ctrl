import sys, json, collections
d=json.load(open(sys.argv[1])); pcb=json.load(open(sys.argv[2]))
S=[frozenset(f"{t['designator']}.{t['pin']}" for t in n['terminals']) for n in d['nets']]
g=collections.defaultdict(set)
for k,v in pcb.items():
    if v: g[v].add(k)
P={frozenset(v) for v in g.values()}
S=set(S)
print('sch groups',len(S),'pcb groups',len(P),'identical groups',len(S&P))
for s in sorted(S-P, key=lambda x:sorted(x)): print(' sch only:',sorted(s)[:12])
for s in sorted(P-S, key=lambda x:sorted(x)): print(' pcb only:',sorted(s)[:12])

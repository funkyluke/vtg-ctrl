import sys, json, collections
d=json.load(open(sys.argv[1])); sheet=sys.argv[2]
comps={c['component_id']:c for c in d['components'] if c['source_page']['source_sheet_file']==sheet}
pins=collections.defaultdict(list)
for n in d['nets']:
    for t in n['terminals']:
        if t['component_id'] in comps:
            pins[t['component_id']].append((t['pin'],t.get('pin_name'),n['name']))
for cid,c in sorted(comps.items(), key=lambda x:x[1]['designator']):
    print(f"{c['designator']:6} {c['value']!s:28} {c['footprint']!s:28} {c['parameters'].get('Comment','')}")
    for p in sorted(pins[cid], key=lambda x:(len(x[0]),x[0])):
        print(f"        pin {p[0]:4} {str(p[1]):12} -> {p[2]}")

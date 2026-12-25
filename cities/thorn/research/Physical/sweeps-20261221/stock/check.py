"""Independent metadata checks for scan.py. No mesh replay."""
import csv, json, sys, math
from collections import defaultdict, Counter
from pathlib import Path

site,report=map(Path,sys.argv[1:])
def table(key):
    with (report/(key+'.tsv')).open() as f:
        return list(csv.DictReader(f,delimiter='\t'))
def load(path):return json.loads(path.read_bytes())
def check(a,b):
    if a!=b:raise ValueError((a,b))

stock=table('stock')
rows={(q['scope'],q['key']):q for q in stock}
summary=load(report/'summary.json')
rooms=load(site/'atlas/rooms/index.json')
index={'outside':None,**{r['shell']:r for r in rooms.values()}}
totals=defaultdict(Counter)
materials=defaultdict(Counter)
for region,r in index.items():
    atlas=site/'atlas' if r is None else site/'atlas/rooms'/region/'atlas'
    model=load(atlas/'city.json')
    scope='exterior' if r is None else 'rooms'
    t=Counter()
    for key,*rest in model['layout']:
        if key=='Land':continue
        piece=model['pieces'][key]
        q=rows[region,key]
        t.update(placed=1,hulls=len(piece['hulls']),sockets=len(piece['sockets']))
        for level,prefix in [('0','near_'),('1','mid_')]:
            count=Counter()
            for m,offset,n in piece[level]:
                if 'cut' in piece or 'seams' in piece:raise ValueError('legacy unsplit stock only')
                val={prefix+'tri':n//3,prefix+'shapes':math.ceil(n/60000)}
                count.update(val)
                materials[m].update(val)
            for k,v in count.items():check(int(q[k]),v)
            t.update(count)
    totals[scope].update(t)
    if r:
        check(r['boxes'],t['hulls'])
        check(r['triangles'],[t['near_tri'],t['mid_tri']])
for scope,cost in totals.items():
    for k,v in cost.items():check(summary['totals'][scope][k],v)
for row in table('materials'):
    for field,v in materials.pop(row['material']).items():check(v,int(row[field]))
check(len(materials),0)
check(len(rows),len(stock))
check(len(set(s['stockSHA256'] for s in stock)),summary['fingerprints'])
check(len(table('cameras')),len(load(site/'atlas/views.json')))
print('Verified layout triangle, ordinary shape and material counts, all registered room counts, atlas coverage and fingerprints.',len(index),len(rows))

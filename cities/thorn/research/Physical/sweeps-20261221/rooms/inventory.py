"""Validate the existing geometry and navigation receipts. No baking or Recast build."""
from pathlib import Path
from hashlib import sha256
from collections import Counter, defaultdict
from statistics import median
import json,csv
site=Path('/workspace/freeze/work/Thorn')
root=site/'atlas/rooms'
def read(p): return json.loads(p.read_bytes())
def digest(paths):
    h=sha256()
    for p in paths:
        with p.open('rb') as f:
            for data in iter(lambda:f.read(1048576),b''):h.update(data)
    return h.hexdigest()
def single(p):return digest([p])
def save(p,d):Path(p).write_text(json.dumps(d,indent=1)+'\n')
jobs=read(root/'index.json')
review=root/'Review'
occupied=read(review/'occupied.json')
empty=read(review/'roomcheck/index.json')['rooms']
entrances=read(review/'entrances.json')['doors']
rows=[]
for host,room in jobs.items():
    key=room['shell']
    folder=root/key
    atlas=folder/'atlas'
    paths=[atlas/n for n in ('city.json','city0.bin','city1.bin')]
    model=read(paths[0])
    rev=digest(paths)
    assert rev==room['revision'] and room==read(folder/'room.json'),key
    occ=occupied.get(key)
    stations=empty[key]
    report=read(review/'roomcheck'/stations['report'])
    assert rev==stations['revision']==report['revision'],key
    if occ:assert occ['revision']==rev,key
    assert read(atlas/'views.json')==room['views']
    pieces=[model['pieces'][r[0]] for r in model['layout']]
    for lev in (0,1):
        words=paths[1+lev].stat().st_size
        assert all(off%32==0 and n%3==0 and off+n*32<=words
                   for p in pieces for _,off,n in p[str(lev)])
    batches=[[g for p in pieces for g in p[str(lev)] if g[2]] for lev in (0,1)]
    tris=[sum(n//3 for _,_,n in level) for level in batches]
    boxes=sum(len(p['hulls']) for p in pieces)
    assert tris==room['triangles'] and boxes==room['boxes'],(key,tris,boxes,room['triangles'],room['boxes'])
    prog=room.get('programme',{})
    trade=prog.get('trade',room.get('kind'))
    tradition=prog.get('tradition','ship')
    walls=prog.get('walls',[])
    arch=tradition+' / '+(' × '.join(str(len(v)) for v in walls[0][:2])+' / '+str(len(walls))+' levels' if walls else key)
    clear=read(folder/'clearance.json') if (folder/'clearance.json').exists() else {}
    if clear:assert clear['revision']==rev
    doors=[d for d in entrances.values() if d.get('shell')==key]
    area='Vessel' if not walls else 'Fort' if key.startswith('HomeThorn_Moth') else 'Canal' if key.startswith('HomeThorn_Canal') else 'Civic and trade'
    rows.append(dict(host=host,shell=key,area=area,archetype=arch,tradition=tradition,trade=trade,
        near=tris[0],mid=tris[1],batchesNear=len(batches[0]),batchesMid=len(batches[1]),
        collisionBoxes=boxes,collisionTris=12*boxes,lights=len(room['lights']),refs=len(pieces),
        atlasBytes=sum(p.stat().st_size for p in paths),cameras=len(room['views']),
        emptyClear=stations['ok'],emptyStations=stations['stations'],
        occupiedClear=occ['clear'] if occ else None,occupiedStations=len(occ['stations']) if occ else 0,
        occupiedObjects=len(occ['objects']) if occ else 0,doors=len(doors),
        clearance=clear.get('status'),revision=rev,viewSha=single(atlas/'views.json'),
        routeReport=stations['report'],routeSha=single(review/'roomcheck'/stations['report'])))
with open('rooms.csv','w') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys())
    writer.writeheader();writer.writerows(rows)
def stat(block):
    d=dict(rooms=len(block))
    for field in ('near','mid','collisionBoxes','collisionTris','batchesNear','batchesMid','refs','atlasBytes','lights','cameras','emptyStations','occupiedStations','occupiedObjects','doors'):
        d[field]=sum(r[field] for r in block)
    for field in ('occupiedClear','emptyClear','clearance'):
        d[field]=dict(Counter(str(r[field]) for r in block))
    d['midRatio']=round(d['mid']/d['near'],4)
    d['range']={k:[min(r[k] for r in block),median(r[k] for r in block),max(r[k] for r in block)] for k in ('near','mid','collisionBoxes','batchesNear')}
    d['keys']=[r['host'] for r in block]
    return d
def group(by):
    groups=defaultdict(list)
    for r in rows:groups[r[by]].append(r)
    return {k:stat(v) for k,v in sorted(groups.items())}
summary={'source':str(root),'provenance':{str(p.relative_to(root)):single(p) for p in (root/'index.json',review/'occupied.json',review/'roomcheck/index.json',review/'entrances.json',review/'locks.json')},
         'scope':'Frozen compact layout. Recorded navigation only. Independent triangle and box sums from placed atlas references. Batches are pre-export material groups, no NIF or runtime claims.',
         'all':stat(rows),'byArea':group('area'),'byArchetype':group('archetype'),'byTradition':group('tradition')}
save('inventory.json',summary)
print(summary['all'])
print(len(summary['byArchetype']),'archetypes')

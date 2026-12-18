"""Replay local walking segments against both LODs of an arbitrary compose plan.
Run from the repository with a JSON plan containing walk = [{id, points}].
A repeated first/last point closes a loop. Use linear ramps for stair flights.
"""
from pathlib import Path
import argparse, hashlib, json, sys
from itertools import product
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'kits').exists():
    for part in ('kits/core','kits/materials','kits/blackwood','targets/skyrim-se','targets/skyrim-argonia'):
        sys.path.append(str(ROOT/part))
import compose,settlement,headroom
from fabric import Fabric,frame

CUBE=np.array(list(product([-.5,.5],repeat=3)))
SIDES=np.array([[i,j,k] for a,b,c,d in [(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)]
                for i,j,k in [(a,b,c),(c,d,a)]])

def segments(walk):
    found=set()
    if not walk:raise ValueError('No route supplied')
    for path in walk:
        key=path['id']
        if not isinstance(key,str) or not key or key in found:raise ValueError('Expected unique route name')
        found.add(key)
        pts=np.asarray(path['points'],float)
        if pts.ndim!=2 or pts.shape[1]!=3 or len(pts)<2 or not np.isfinite(pts).all():
            raise ValueError('Expected at least two XYZ points')
        for i,(p,q) in enumerate(zip(pts,pts[1:])):
            if np.linalg.norm((q-p)[:2])<.001:raise ValueError('Split a load transition into separate paths')
            yield f'{key}/{i+1}',p,q

def pack(layout,stock,meta,lod):
    raw={}
    parts={'visual':[],'collision':[]}
    for i,(k,x,y,z,a,g,u,v,w) in enumerate(layout):
        if k not in raw:
            f=Fabric(k,lod,profile='game')
            stock[k](f)
            pieces=[v[:,:3].reshape(-1,3,3) for v in f.pack(meta).values()]
            boxes=[(CUBE*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[SIDES] for h in f.hulls]
            raw[k]={s:np.concatenate(ts) for s,ts in [('visual',pieces),('collision',boxes)] if ts}
        for s,t in raw[k].items():
            world=(t*[u,v,w])@frame(a).T+[x,y,z]
            parts[s].append((f'{i}/{g}/{k}',world))
    return parts

def sweep(parts,routes,limit=.235):
    if not 0<limit<=.32 or not parts or not routes:raise ValueError('Need testable paths and surface')
    scene=EmbreeScene()
    owners=[]
    meshes=[]
    failures=[]
    for name,tri in parts:
        meshes.append(TriangleMesh(scene,np.ascontiguousarray(tri,dtype='f')))
        owners.append(name)
        lo=tri.min((0,1));hi=tri.max((0,1))
        for key,p,q in routes:
            if np.any(hi<np.minimum(p,q)-[.46,.46,0]) or np.any(lo>np.maximum(p,q)+[.46,.46,1.84]):continue
            hit=headroom.test(tri,p,q)
            if hit:failures.append(dict(path=key,obstacle=name,**hit))
    columns=0;worst=None
    for key,p,q in routes:
        count=max(201,1+int(np.ceil(np.linalg.norm((q-p)[:2])/.025)))
        origins=np.linspace(p,q,count)
        origins[:,2]+=.38
        hits=scene.run(origins.astype('f'),np.tile([0,0,-1],(count,1)).astype('f'),output=1)
        void=hits['geomID']<0
        err=np.abs(hits['tfar']-.38)
        j=int(np.argmax(np.where(void,-1,err)))
        columns+=count
        if not void[j] and (not worst or err[j]>worst['deviation']):
            worst=dict(path=key,deviation=float(err[j]),owner=owners[int(hits['geomID'][j])])
        bad=np.flatnonzero(void|(err>limit))
        if len(bad):
            i=int(bad[0])
            failures.append(dict(path=key,columns=len(bad),missing=int(void.sum()),
                                 first=(origins[i]-[0,0,.38]).tolist(),
                                 owner=None if void[i] else owners[int(hits['geomID'][i])]))
    return dict(segments=len(routes),columns=columns,worst=worst,failures=failures)

def run(plan):
    data=plan.read_bytes();spec=json.loads(data)
    meta=ROOT/('kits/materials/scales.json' if (ROOT/'kits').exists() else 'materials/index.json')
    layout=compose.compile_plan(spec)
    stock=settlement.registry(layout)
    paths=list(segments(spec['walk']))
    result=dict(plan=hashlib.sha256(data).hexdigest(),placements=len(layout),lods=[])
    for lod in [0,1]:
        parts=pack(layout,stock,json.loads(meta.read_bytes()),lod)
        result['lods'].append({k:sweep(p,paths) for k,p in parts.items()})
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan',type=Path)
    report=run(parser.parse_args().plan)
    print(json.dumps(report,indent=2))
    sys.exit(int(any(s['failures']for level in report['lods'] for s in level.values())))

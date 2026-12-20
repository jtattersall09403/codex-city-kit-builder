"""Run named sections of the actual public way through the two roomcheck sweeps."""
from pathlib import Path
import json
from math import sin,cos
import numpy as np
import shapely as sh
from shapely.strtree import STRtree
import roomcheck


def lines(p,roads):
    walks={name:[[x,y,0] for x,y in line] for name,(_,line) in roads.items()}
    x,y=p['quay']
    walks.update(Bridge=[[-15.8,-76,0],[x-2.5,-76,0]],
                 Quay=[[x-2.5,y-30,0],[x-2.5,y+30,0]])
    for vessel,dy in [('Queen',12),('Packet',-12)]:
        walks[vessel]=[[x+u,y+dy,z] for u,z in [(-2.5,0),(-.12,0),(.9,-.48),(19.12,-.48)]]
    for b in p['buildings']:
        d=b['d']*1.6-.103
        walks['door/'+b['id']]=[[b['x']+sin(b['a'])*(d+t),b['y']-cos(b['a'])*(d+t),b['z']] for t in (2.25,.62)]
    return walks


def sweep(atlas,model,walks,mode):
    # Index triangles by variable-sized groups. The final collision and foot
    # checks use all original triangles in a conservative XY envelope.
    tri=roomcheck.geometry(atlas,model,mode)
    bins=[tri[j:j+256] for j in range(0,len(tri),256)]
    low=np.array([v.min(axis=(0,1)) for v in bins])
    high=np.array([v.max(axis=(0,1)) for v in bins])
    tree=STRtree(sh.box(low[:,0],low[:,1],high[:,0],high[:,1]))
    result={}
    for name,points in walks.items():
        line=sh.LineString([p[:2] for p in points])
        ids=tree.query(line.buffer(1.1),predicate='intersects')
        region=np.concatenate([bins[i] for i in sorted(ids)])
        a,b,c,d=line.bounds
        lo=region.min(1)
        hi=region.max(1)
        pick=(hi[:,0]>=a-1)&(hi[:,1]>=b-1)&(lo[:,0]<=c+1)&(lo[:,1]<=d+1)&(lo[:,2]<2.3)&(hi[:,2]>-1.2)
        trial=roomcheck.direct(region[pick],{name:points})[name]
        result[name]=trial
        if not trial['supported'] or not trial['clear']:
            print(mode,name,trial,flush=True)
    return result


def check(root):
    atlas=root/'atlas'
    model=roomcheck.read(atlas/'city.json')
    walks=lines(roomcheck.read(root/'survey/plan.json'),roomcheck.read(root/'survey/roads.json'))
    results={mode:sweep(atlas,model,walks,mode) for mode in ('collision','render')}
    failed={k:[n for n,t in r.items() if not t['supported'] or not t['clear']] for k,r in results.items()}
    receipt=dict(sources=roomcheck.digest([atlas/'city.json',atlas/'city0.bin',root/'survey/roads.json',root/'survey/plan.json']),
                 lines=walks,results=results,failed=failed,
                 scope='Direct named sweeps. Full door-to-door navigation and follower paths require separate checks.')
    roomcheck.save(root/'Review/thorn-walks.json',receipt)
    print('Lines',len(walks),failed)
    return not any(failed.values())


if __name__=='__main__':raise SystemExit(0 if check(Path.cwd()) else 1)

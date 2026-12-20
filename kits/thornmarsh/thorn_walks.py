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
    if 'fort' in p:
        import watchboat
        x,y=p['fort']['x'],p['fort']['y']
        def add(key,points):
            walks['fort/'+key]=[[x+u,y+v,h] for u,v,h in points]
        add('river',[(0,0,0)]+list(watchboat.PATH))
        for key,u,v in [('shrine',-4,4.25),('workbench',6.4,-4.57),('stone',3.8,-4.57),
                        ('merchant',7.75,-4.62),('captain',6.15,4.75),('toll',-16.2,-4.45),
                        ('drill',11.812,4.729),('release',-9,-6.5),('wait',-11,-6.5)]:
            add(key,[(u,0,0),(u,v,0)])
    for i,(x,y) in enumerate(p['paddies'],1):
        walks[f'harvest/{i}']=[[x+1.02,y+off,z] for off,z in
                              ((-8.06,0),(-7.44,.219),(-6.38,.055))]
    x,y=p['hist']
    walks['Hist']=[[x,y-6.3,0],[x,y-4.37,0]]
    walks['First burning']=[[-57.9,-64.35,0],[-57.9,-65.49,0]]
    walks['Nine precinct']=[[-83,-66.75,0],[-83,-67.78,0]]
    for name,(x,y,turn) in p['stations'].items():
        for side,role in ((1,'attendant'),(-1,'buyer')):
            walks[f'stall/{name}/{role}']=[[x-sin(turn*np.pi/2)*d*side,
                                         y+cos(turn*np.pi/2)*d*side,0] for d in (1.63,1.12)]
    for b in p['buildings']:
        d=b['d']*1.6-.103
        walks['door/'+b['id']]=[[b['x']+sin(b['a'])*(d+t),b['y']-cos(b['a'])*(d+t),b['z']] for t in (2.25,.62)]
        if b.get('place')=='fort-thornmoth':
            walks['door/'+b['id']].insert(0,[b['x'],p['fort']['y'],0])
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
        # Boat wells can lie below the survey deck and wall walks above it.
        # Keep the full actor height and a step of floor search at both ends.
        z=np.asarray(points)[:,2]
        top=z.max()+roomcheck.HEIGHT
        bottom=z.min()-roomcheck.STEP
        pick=(hi[:,0]>=a-1)&(hi[:,1]>=b-1)&(lo[:,0]<=c+1)&(lo[:,1]<=d+1)&(lo[:,2]<=top)&(hi[:,2]>=bottom)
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

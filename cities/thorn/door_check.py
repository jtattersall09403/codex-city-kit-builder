"""Probe the shared Thorn leaf, hardware coverage, closed proxy and seats in local metres."""
import argparse
import json
import os
from pathlib import Path
from unittest.mock import patch

import numpy as np

from fabric import Fabric
from finish_fit import batch,pack
from hip_check import trace
from master_trial import verify
from pell_bearing import insertion
from pell_check import cast,mm
import roomcheck
from solids import exterior
import streets
from thorn_lens import camera,digest


def front(parts,x,z):
    """First opaque hit with face culling. Codes are wood 1, iron 2 and bronze 3."""
    mesh=np.concatenate([a[:,:,:3] for a in parts.values()])
    tags=np.repeat([{'iron':2,'bronze':3}.get(m,1) for m in parts],
                   [len(a) for a in parts.values()]).astype('u1')
    a,b,c=mesh.transpose(1,0,2)
    use=np.cross(b-a,c-a)[:,1]<0
    y,ids=cast(mesh[use],x,z)
    kind=np.zeros(len(x),'u1')
    if use.any():
        kind[ids>=0]=tags[use][ids[ids>=0]]
    return y,kind


def sample(parts,hulls):
    """Full nominal leaf at 1 mm pitch, cell centres inset 0.5 mm."""
    x,z=np.meshgrid(np.arange(-739.5,740),np.arange(.5,2280))
    x=x.ravel().astype('f')
    z=z.ravel().astype('f')
    y,tag=front(parts,x/1000,z/1000)
    collision=cast(hulls,x/1000,z/1000)[0]
    row=dict(samples=len(tag),missingVisual=int((tag==0).sum()),
             missingProxy=int((~np.isfinite(collision)).sum()),
             missingInside3mm=int(((tag==0)&(abs(x)<737)&(z>3)&(z<2277)).sum()))
    for i,m in enumerate(('wood','iron','bronze'),1):
        sel=tag==i
        ok=sel&np.isfinite(collision)
        row[m]=dict(visibleMM2=int(sel.sum()),collisionMiss=int((sel&~ok).sum()),
                    aheadOfProxyMM=mm(1000*(collision[ok]-y[ok])))
    area=lambda sel:int(((tag==3)&sel).sum())
    row['pinMM2']=[area((abs(x-s*(200+147*j))<20)&(abs(z-h)<20))
                   for s in (-1,1) for h in (320,1810) for j in range(4)]
    # Crop below the pivot to measure the drop itself.
    row['lowerRingMM2']=[area((abs(x-s*141)<77)&(z>=975)&(z<1088)) for s in (-1,1)]
    return row,(y,tag)


def compare(a,b):
    y0,t0=a
    y1,t1=b
    ok=(t0>0)&(t1>0)
    result=dict(commonMM2=int(ok.sum()),farMinusNearMM=mm(1000*(y1[ok]-y0[ok])))
    for index,name in enumerate(('wood','iron','bronze'),1):
        both=(t0==index)&(t1==index)
        union=int(((t0==index)|(t1==index)).sum())
        result[name]=dict(iou=round(int(both.sum())/union,6) if union else None,
                          commonMM2=int(both.sum()),farMinusNearMM=mm(1000*(y1[both]-y0[both])))
    return result


def joints(parts):
    """Find the deepest return in ±6 mm about each nominal plank join."""
    edges=np.arange(-4,5)*146.
    x=edges[:,None]+np.arange(-24,25)/4
    def scan(h):
        along=np.r_[x.ravel(),edges-73,edges+73]
        y=front(parts,along/1000,np.full_like(along,h))[0]*1000
        if not np.isfinite(y).all():
            raise ValueError('Gap through leaf')
        a,b=np.split(y[len(x.ravel()):],2)
        return np.round((y[:x.size].reshape(x.shape).max(1)-(a+b)/2).astype(float),3).tolist()
    return {str(h):scan(h) for h in (.6,1.42,2.07)}


def seat(a,b,x,z):
    """Probe the inner 9 × 9 mm about a fastener at 1 mm pitch."""
    if not len(a) or not len(b):
        return None
    u,v=np.meshgrid(np.arange(-4,5),np.arange(-4,5))
    h=insertion(a,b,x+u/1000,z+v/1000)
    return dict(samples=h.size,positive=int((h>0).sum()),overlapMM=mm(h[np.isfinite(h)]))


def pivot_mask(bronze):
    """Weld matching corners, then isolate the short axle from the hanging ring."""
    parent=list(range(len(bronze)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    seen={}
    for i,triangle in enumerate(bronze[:,:,:3]):
        for v in triangle:
            k=tuple(np.round(v*1e6).astype(int))
            parent[root(i)]=root(seen.setdefault(k,i))
    # Rings cross the pivot axis, but their full component cannot fit in
    # the 24 mm cylinder surrounding the pin centre.
    inside=(((abs(bronze[:,:,0])-.141)**2+(bronze[:,:,2]-1.114)**2)<.024**2).all(1)
    outside={root(i) for i in np.flatnonzero(~inside)}
    return np.array([root(i) not in outside for i in range(len(bronze))],dtype=bool)


def seats(parts):
    wood=np.concatenate([t for m,t in parts.items() if m in ('oak','endgrain')])
    iron=parts['iron']
    bronze=parts.get('bronze',np.empty((0,3,8)))
    pivot=pivot_mask(bronze)
    pins=[(s*(.2+.147*j),z) for s in (-1,1) for z in (.32,1.81) for j in range(4)]
    return dict(pinToStrap=[seat(bronze,iron,x,z) for x,z in pins],
                strapToWood=[seat(iron,wood,x,z) for x,z in pins],
                plateToWood=[seat(iron,wood,s*.12,1.075) for s in (-1,1)],
                pivotToPlate=[seat(bronze[pivot],iron,s*.141,1.114) for s in (-1,1)],
                ringToPivot=[seat(bronze[~pivot],bronze[pivot],s*.141,1.114) for s in (-1,1)])


def run(src,materials,detailed):
    model,streams=pack(src)
    p=model['pieces']['Leaf']
    local=dict(model,layout=[['Leaf',0,0,0,0,'local',1,1,1]])
    hulls=roomcheck.geometry(src,local,'collision')
    result=dict(script=digest(Path(__file__)),materials=digest(materials),detailed=detailed,
                atlas=[digest(src/k) for k in ('city.json','city0.bin','city1.bin')],
                hulls=p['hulls'],quantity=sum(r[0]=='Leaf' for r in model['layout']))
    frames=[]
    for level,key in enumerate(('near','far')):
        f=Fabric('Leaf',level,profile='game')
        if detailed:
            streets.leaf(f,detailed=True)
        else:
            streets.leaf(f)
        with patch.dict(os.environ,KEEP_BURIED='1'):
            full=f.pack(json.loads(materials.read_bytes()),detail='site')
        parts=batch(p,level,streams)
        verify(f,full if level else exterior(full),p,parts)
        row,frame=sample(parts,hulls)
        frames.append(frame)
        row['seats']=seats({m:t.reshape(-1,3,8) for m,t in full.items()})
        row['jointsMM']=joints(parts)
        row['culling']={}
        for name,eye,aim in [('front',[0,-3.7,1.6],[0,0,1.14]),
                             ('low',[-.37,-.48,.69],[0,-.09,1.09]),
                             ('high',[.61,-.74,2.11],[.25,-.06,1.75]),
                             ('side',[1.11,-.35,1.08],[.11,-.13,1.05]),
                             ('back',[.52,3.8,1.68],[0,.08,1.14])]:
            row['culling'][name]=trace(parts,eye,camera(eye,aim,36,384,288))
        result[key]=row
    result['change']=compare(*frames)
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('atlas',type=Path)
    cli.add_argument('materials',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--detailed',action='store_true')
    args=cli.parse_args()
    args.output.write_text(json.dumps(run(args.atlas,args.materials,args.detailed),indent=1,allow_nan=False)+'\n')

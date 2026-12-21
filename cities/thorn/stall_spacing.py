"""Retest installed market clearances after the awning grew beyond the posts."""
from pathlib import Path
import json

import numpy as np
from clearance import triangles
from fabric import frame
from finish_fit import pack, batch
from headroom import HEIGHT, RADIUS
from thorn_lens import digest


def spacing(atlas,cut):
    model,streams=pack(atlas)
    cache={}
    def faces(row):
        k,x,y,z,a,_,*scale=row
        if k not in cache:
            b=batch(model['pieces'][k],cut,streams)
            cache[k]=np.concatenate([v[:,:,:3] for v in b.values() if len(v)])
        return cache[k] @ (frame(a)*np.array(scale or [1.,1.,1.])).T + (x,y,z)
    stations={}
    pieces=model['pieces']
    cloth=batch(pieces['GrainSale'],cut,streams)
    # All madder and high wicker, including the hems. Omit any counter weave.
    cover=np.concatenate([cloth[k][:,:,:3] for k in ['madder','wicker']])
    cover=cover[cover[:,:,2].max(1)>1.]
    if cover[:,:,2].min()<=HEIGHT:
        raise ValueError('Low cloth')
    _,x,y,z,_=next(s for s in pieces['GrainSale']['sockets'] if s[0]=='attendant')
    person=np.array([RADIUS,RADIUS,HEIGHT/2])
    for row in model['layout']:
        if row[0]!='GrainSale':
            continue
        _,u,v,w,a,site,*scale=row
        if any(x!=1 for x in scale):
            raise ValueError(row)
        c=(cover@frame(a).T)+(u,v,w)
        lo=c.min((0,1))-.05
        hi=c.max((0,1))+.05
        # Include the rollers and their ends in the exclusion.
        lo[2]=min(lo[2],w+2.25)
        owner=faces(row)
        high=owner[owner[:,:,2].max(1)>=lo[2]]
        lo[:2]=np.minimum(lo[:2],high[:,:,:2].min((0,1))-.05)
        hi=np.maximum(hi,high.max((0,1))+.05)
        stations[site]=(row,(lo+hi)/2,(hi-lo)/2,
                        frame(a)@np.array([x,y,z+HEIGHT/2])+(u,v,w))
    if len(stations)!=4:
        raise ValueError('Check the market programme')
    checked=0
    for row in model['layout']:
        if not pieces[row[0]][str(cut)]:
            continue
        t=faces(row)
        checked+=len(t)
        low,high=t.min((0,1)),t.max((0,1))
        for site,(own,c,r,at) in stations.items():
            if np.any(high<np.minimum(c-r,at-HEIGHT)) or np.any(low>np.maximum(c+r,at+HEIGHT)):
                continue
            if own is not row and triangles(t-c,r).any():
                raise ValueError(('neighbour',site,row))
            if triangles((t-at)@frame(own[4]),person).any():
                raise ValueError(('attendant',site,row))
    return dict(checked=checked,lowestCloth=float(cover[:,:,2].min()),stations={
        k:dict(roofCentre=c.tolist(),roofRadii=r.tolist(),attendant=at.tolist())
        for k,(_,c,r,at) in stations.items()})


if __name__=='__main__':
    folder=Path('atlas')
    print(json.dumps(dict(index=digest(folder/'city.json'),script=digest(Path(__file__)),
        height=HEIGHT,radius=RADIUS,cuts=[spacing(folder,i) for i in (0,1)]),indent=1))

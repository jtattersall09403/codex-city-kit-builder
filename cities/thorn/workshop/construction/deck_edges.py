"""Grain bridge coping profiles including both literal edges, end seats and mortar lines."""
from pathlib import Path
import argparse
import json

import numpy as np
from deck_contact import cast,region,stats,digest


def scan(atlas):
    model=json.loads((atlas/'city.json').read_bytes())
    hulls=model['pieces']['Causeway']['hulls']
    assert len(hulls)==3
    assert sorted(row[1] for row in model['layout'] if row[0]=='Causeway')==list(range(-6,40,4))
    offsets=np.arange(2795,3186)
    y=np.r_[-offsets[::-1],offsets]
    # Integer units of 0.1 mm until casting, so all nominal seam lines are included.
    ends=np.arange(-80000,400001,40000)
    stones=np.arange(-80000,400001,8000)
    def patches(mid):
        return (mid[:,None]+np.arange(-60,61)).ravel()
    x=np.unique(np.r_[np.arange(-80000,400001,50),patches(stones),patches(ends-210)])
    x=x[(x>=ends[0])&(x<=ends[-1])]
    regions={'sections':np.isin(x,patches(ends[1:-1])),
             'mortar':np.isin(x,patches(np.setdiff1d(stones,ends))),
             'backing':np.isin(x,patches(ends[1:]-210)),
             'west':x<=ends[0]+60,'east':x>=ends[-1]-60}
    regions['between']=~np.logical_or.reduce(list(regions.values()))
    regions['all']=np.ones(len(x),dtype=bool)
    widths={'inner2':abs(y)<=2797,'outer2':abs(y)>=3183,
            'shoulders':(abs(y)>2797)&(abs(y)<2815)|(abs(y)<3183)&(abs(y)>3165),
            'body':(abs(y)>=2815)&(abs(y)<=3165)}
    results=dict(script=digest(Path(__file__)),atlas=[digest(atlas/k) for k in ('city.json','city0.bin','city1.bin')],
        hulls=hulls,grid=dict(along=len(x),across=len(y),samples=int(len(x)*len(y))),
        streams={})
    samples={mode:cast(region(atlas,model,mode),x/10000,y/1000) for mode in ('collision','render','far')}
    for mode,z in samples.items():
        data=results['streams'][mode]={}
        # Check the same full run 0.1 mm inside both edges, including
        # a probe immediately inside each end instead of on its boundary.
        if mode=='collision':
            tri=region(atlas,model,'collision')
            along=np.r_[x[1:-1],x[0]+1,x[-1]-1]/10000.
            across=np.array([-3.1849,-2.7951,2.7951,3.1849])
            level=cast(tri,along,across)
            results['collisionInset']=dict(offsets=across.tolist(),level=stats(level),
                edgeFailures={str(k):int((~np.isfinite(z[:,y==k])).sum())
                              for k in (-3185,-2795,2795,3185)},
                endLineMM=np.round(z[[-1],y==2990]*1000,2).tolist())
        for label,along in regions.items():
            fields=data[label]={}
            for name,across in widths.items():
                mask=np.ix_(along,across)
                v=z[mask]
                low=~np.isfinite(v)|(v<-.25)
                err=v-samples['collision'][mask]
                a,b=np.where(low)
                fields[name]=dict(samples=v.size,missing=int((~np.isfinite(v)).sum()),
                     lowOrMissing=int(low.sum()),northLow=int(low[:,v.shape[1]//2:].sum()),
                     minMM=round(float(np.nanmin(v))*1000,3),
                     below100=int((v<.100).sum()),versusCollision=stats(err),
                     examples=[[float(x[along][i]/10000),float(y[across][j]/1000)] for i,j in zip(a[:2],b[:2])])
        print(mode,'missing',int((~np.isfinite(z)).sum()),'low',int((z<-.25).sum()),flush=True)
    return results


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('atlas',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    args.out.write_text(json.dumps(scan(args.atlas),indent=1,allow_nan=False)+'\n')

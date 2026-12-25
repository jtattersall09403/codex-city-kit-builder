"""Independent near and mid material and profile probes for both door sizes."""
import json
from pathlib import Path
import numpy as np
from test_factor_landing import downcast


def depth(mesh,points):
    # Change local negative Y into upward Z then cast from the street.
    xyz=np.array([[x,z,1.] for x,z in points])
    return downcast(mesh[:,:,[0,2,1]]*[1.,1.,-1.],xyz)


def check(meshes,width,height):
    full=np.concatenate(list(meshes.values()))
    horizon=height-.97
    probes={}
    for side in (-1,1):
        samples=[(side*x,z) for x in np.linspace(.836,.985,17) for z in np.linspace(.12,1.88,19)]
        visible=depth(full,samples)
        tile=depth(meshes['glaze'],samples)
        assert np.isfinite(tile).all() and np.allclose(visible,tile,atol=.00001)
        steps=depth(full,[(side*1.215,z) for z in (.09,.28,.43,.67,1.42)])
        assert np.all(np.diff(steps)<-.025),steps
        # Point a quarter of the rise up each of the three concentric shoulders.
        z=1.98+.25*(horizon-1.98)
        q=[]
        for r in (1.15,1.282,1.42):
            t=(z-1.98)/(horizon-1.98+1.2*(r-.8))
            q.append((side*r*(1-t*t*(1.55-.55*t)),z))
        carved=depth(full,q)
        assert np.isfinite(carved).all() and min(carved[0],carved[2])-carved[1]>.018
        probes[str(side)]={'glazedRays':len(tile),'stepsM':steps.tolist(),'incisionM':carved.tolist()}
    return probes


if __name__=='__main__':
    result={}
    for width,height in [(4.,4.),(3.4,3.8)]:
        for lod in [0,1]:
            a=np.load(f'raw-{width}-{lod}.npz')
            result[f'{width}-{lod}']=check({m:t[:,:3].reshape(-1,3,3) for m,t in a.items() if m!='hulls'},width,height)
    print(json.dumps(result,indent=1))

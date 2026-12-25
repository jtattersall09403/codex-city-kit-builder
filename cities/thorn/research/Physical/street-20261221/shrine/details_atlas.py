"""Test both portal instances in the same streams used by Line and Back."""
from pathlib import Path
import json,sys,numpy as np
from detail import check,depth
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh


def band(data):
    # Center-facing rays from outside the pool cope, across the lower bed.
    # Avoid both arc ends and the foot at the start.
    a,z=np.meshgrid(np.linspace(.28,1.555,401),np.arange(.112,.1701,.001))
    angles=a.ravel()
    directions=np.column_stack([np.cos(angles),np.sin(angles),np.zeros(a.size)]).astype('f')
    origins=np.column_stack([np.full(a.size,2.65),np.full(a.size,-.46),z.ravel()])-1.7*directions
    scene=EmbreeScene()
    handle=TriangleMesh(scene,np.ascontiguousarray(np.concatenate([data[k] for k in ('patina','glaze')]),dtype='f'))
    out=scene.run(np.ascontiguousarray(origins,dtype='f'),directions,output=1)
    radii=1.70-out['tfar']
    missed=(out['geomID']<0)|(radii<1.32)
    return dict(rays=int(len(missed)),missed=int(missed.sum()),radii=[float(radii.min()),float(radii.max())])


def arch(data):
    # Sample the entire masonry over the left slope including the recessed
    # fillets. The material ray must hit a projected course ahead of Y zero.
    r,t=np.meshgrid(np.linspace(.832,1.426,221),np.linspace(.08,.993,281))
    x=-r*(1-t*t*(1.55-.55*t))
    z=1.98+(1.05+1.20*(r-.8))*t
    d=depth(np.concatenate(list(data.values())),np.column_stack([x.ravel(),z.ravel()]))
    return dict(rays=len(d),missed=int((~np.isfinite(d)).sum()),bareWall=int((d<.04).sum()),
                shallowestM=float(d.min()))

def audit(root):
    result={}
    for variant,key,w in [('Standard','PortalStandard',4.),('Narrow34','PortalNarrow',3.4)]:
        atlas=root/variant/'atlas'
        entry=json.loads((atlas/'city.json').read_bytes())['pieces'][key]
        for lod in [0,1]:
            raw=np.memmap(atlas/f'city{lod}.bin',mode='r',dtype='<f4').reshape(-1,8)
            parts={m:raw[i//32:i//32+n,:3].reshape(-1,3,3) for m,i,n in entry[str(lod)]}
            result[key+str(lod)]=dict(profile=check(parts,w,4.),arc=band(parts),upperLeft=arch(parts))
    return result

if __name__=='__main__': print(json.dumps(audit(Path(sys.argv[1])),indent=1))

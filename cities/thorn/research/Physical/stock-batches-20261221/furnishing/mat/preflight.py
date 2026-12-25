"""Test a candidate with the same key and local transform as the actual room."""
from pathlib import Path
import json
import os
import sys
import numpy as np
from collections import Counter
from fabric import Fabric
from reverse import rear_seam
import third,pivot,pinned

KEY='HomeThorn_Canal25'
def stock(module,profile,lod):
    f=Fabric(KEY,lod,profile=profile)
    with f.at(a=np.pi/2), f.at(-1.6,-4.8), f.at(0,.1665,1.49):
        module.tally(f)
    f.faces['smoked'].extend(f.faces.pop('umber'))
    return f.pack(json.loads(Path('kits/materials/scales.json').read_bytes()),seal=True)


def audit(parts):
    tags=[(m,q.reshape(-1,3,8)) for m,q in parts.items()]
    p=np.concatenate(list(parts.values())).reshape(-1,3,8)
    xyz=p[:,:,:3].astype(float)
    d=xyz[:,1:]-xyz[:,:1]
    n=np.cross(d[:,0],d[:,1])
    sizes=np.linalg.norm(n,axis=1)
    normal_dot=(n*p[:,:,3:6].mean(axis=1)).sum(1)/sizes
    edges=Counter((tuple(a),tuple(b)) for a,b in zip(xyz.reshape(-1,3),np.roll(xyz,-1,axis=1).reshape(-1,3)))
    unmatched=sum(max(0,c-edges[b,a]) for (a,b),c in edges.items())
    return dict(triangles=len(xyz),minAreaMM2=float(sizes.min()*5e5),
                flipped=int((normal_dot<=0).sum()),unmatched=unmatched,
                seams=[rear_seam(tags,y) for y in (-2.05,-1.15)])


if __name__=='__main__':
    os.environ['KEEP_BURIED']='1'
    rows={}
    for profile in ('game','source'):
        for lod in (0,1):
            for version in (third,pivot,pinned):
                row=audit(stock(version,profile,lod))
                label=f'{profile}-{lod}-{version.__name__}'
                rows[label]=row
                print(label,row['unmatched'],row['flipped'],[round(max(c['maxRearOverhangMM'],c['maxSideOverhangMM']),4) for c in row['seams']],flush=True)
    Path(sys.argv[1]).write_text(json.dumps(rows,indent=1)+'\n')

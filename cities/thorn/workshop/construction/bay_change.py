"""Audit two packed atlases and two actual export trees for the window revision."""
from collections import Counter
from pathlib import Path
import argparse
import json

import numpy as np

import clearance
from finish_fit import pack,batch
from thorn_lens import digest


def bed(old,new,wall):
    # Index by ordered coordinates and UVs. Vertex normals are tested separately
    # because at cut ends they may no longer average both spans of the cord.
    def faces(data):
        return Counter(t.tobytes() for t in data[:,:,[0,1,2,6,7]])
    lost=faces(old)-faces(new)
    if faces(new)-faces(old) or not lost:
        raise ValueError('Unexpected cord change')
    cut=np.stack([np.frombuffer(row,'<f4').reshape(3,5)[:,:3] for row in lost.elements()])
    wall=wall[:,:,:3].astype(float)
    records=[]
    for side in (-1,1):
        centre=np.array([side*1.47,.1025,2.905])
        # Allow 3 mm lateral drift after shaping, before the SAT margin.
        radii=np.array([.123,.0675,.105])
        group=cut[side*cut[:,0,0]>0]
        if not len(group) or np.any(abs(group-centre)>=radii):
            raise ValueError('Cut outside the post bed')
        t=wall-centre
        if clearance.triangles(t,radii+.003).any():
            raise ValueError('Panel intrudes on allowance')
        # Generalised winding distinguishes the solid from clear air. The
        # packed plank joints are imperfect, so allow 1% at the box centre.
        a,b,c=(t/np.linalg.norm(t,axis=2,keepdims=True)).transpose(1,0,2)
        winding=np.arctan2((a*np.cross(b,c)).sum(1),
                            1+(a*b+b*c+c*a).sum(1)).sum()/(2*np.pi)
        if abs(abs(winding)-1)>.01:
            raise ValueError('No surrounding wall')
        records.append(dict(centre=centre.tolist(),halfSize=radii.tolist(),
                            triangles=len(group),winding=float(winding)))
    complete=Counter(t.tobytes() for t in new)-Counter(t.tobytes() for t in old)
    return dict(removed=records,normalChangeFaces=sum(complete.values()))


def compare(old,new):
    a,x=pack(old)
    b,y=pack(new)
    if any(a[k]!=b[k] for k in ('layout','surfaces')) or a['pieces'].keys()!=b['pieces'].keys():
        raise ValueError('Layout, finish library or stock changed')
    allowed={('TmReedLight',0):{'cord'},('TmImperialLight',0):{'iron','bronze'},
             ('TmImperialLight',1):{'oak','freestone','endgrain'},
             ('TmDresLight',0):{'iron','bronze'}}
    counts=Counter(row[0] for row in a['layout'])
    result=dict(keys=len(a['pieces']),placements=len(a['layout']),pieces={},
                streams=[[digest(f/f'city{i}.bin') for i in range(2)] for f in (old,new)])
    for k,p in a['pieces'].items():
        other=b['pieces'][k]
        if any(p[f]!=other[f] for f in ('hulls','sockets')):
            raise ValueError(('attachment',k))
        for cut in (0,1):
            u,v=batch(p,cut,x),batch(other,cut,y)
            changed={m for m in u.keys()|v.keys() if not np.array_equal(u.get(m),v.get(m))}
            if changed!=allowed.get((k,cut),set()):
                raise ValueError((k,cut,changed))
            if (k,0) in allowed or k.startswith(('TmSheaf','ReedBank')):
                row=result['pieces'].setdefault(k,dict(count=counts[k]))
                row[str(cut)]=[{m:len(t) for m,t in z.items()} for z in (u,v)]
            if 'cord' in changed:
                result['bed']=bed(u['cord'],v['cord'],v['wicker'])
    return result


def exports(roots):
    def index(root):
        return {str(p.relative_to(root)):digest(p) for p in root.rglob('*.nif')}
    a,b=map(index,roots)
    if not a or a.keys()!=b.keys():
        raise ValueError('Export inventory')
    return dict(files=len(a),changed={k:[a[k],b[k]] for k in sorted(a) if a[k]!=b[k]})


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('atlas',nargs=2,type=Path)
    cmd.add_argument('export',nargs=2,type=Path)
    cmd.add_argument('out',type=Path)
    args=cmd.parse_args()
    report=compare(*args.atlas)
    report['exports']=exports(args.export)
    report['script']=digest(Path(__file__))
    args.out.write_text(json.dumps(report,sort_keys=True,allow_nan=False)+'\n')

"""Compare the complete packed stock and measure installed grain axes."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

from thorn_lens import digest


def pack(root):
    model=json.loads((root/'city.json').read_bytes())
    streams=[np.memmap(root/f'city{i}.bin','<f4','r').reshape(-1,8) for i in range(2)]
    return model,streams


def batch(p,level,streams):
    return {m:streams[level][o//32:o//32+n].reshape(-1,3,8) for m,o,n in p[str(level)]}


def delta(old,new):
    a,x=pack(old)
    b,y=pack(new)
    for k in ('layout','surfaces'):
        if a[k]!=b[k]:
            raise ValueError(k)
    if a['pieces'].keys()!=b['pieces'].keys():
        raise ValueError('keys')
    result={}
    for k,p in a['pieces'].items():
        other=b['pieces'][k]
        if any(p[f]!=other[f] for f in ('hulls','sockets')):
            raise ValueError(('attachment',k))
        for cut in (0,1):
            u=batch(p,cut,x)
            v=batch(other,cut,y)
            for m in u.keys()|v.keys():
                q=u.get(m,np.empty((0,3,8)))
                r=v.get(m,np.empty((0,3,8)))
                if np.array_equal(q,r):
                    continue
                if k!='GrainSale' and not (k.startswith('TmSheaf') and not cut and m=='rush'):
                    raise ValueError(('scope',k,m))
                key=f'{k}/{cut}/{m}'
                result[key]=dict(before=len(q),after=len(r))
                if k.startswith('TmSheaf'):
                    # Keep cyclic equivalents but distinguish winding. Measure
                    # the normal changes separately since shared tips re-smooth.
                    def signatures(data,normals=False):
                        vertices=data if normals else data[:,:,[0,1,2,6,7]]
                        result=Counter()
                        for face in vertices:
                            v=list(map(bytes,face))
                            result[min(tuple(v[i:]+v[:i]) for i in range(3))]+=1
                        return result
                    prior=signatures(q)
                    current=signatures(r)
                    if prior-current or current-prior-signatures(q[:,::-1]):
                        raise ValueError(('unpaired change',key))
                    result[key]['changedNormals']=sum((signatures(q,True)-signatures(r,True)).values())
                    normal=np.cross(r[:,1,:3]-r[:,0,:3],r[:,2,:3]-r[:,0,:3])
                    dot=np.sum(normal[:,None]*r[:,:,3:6],axis=2)
                    result[key]['opposedCorners']=int((dot<=0).sum())
    return dict(before=digest(old/'city.json'),after=digest(new/'city.json'),changes=result,
                keys=len(a['pieces']),placements=len(a['layout']))


def axis(tris,points,ray,grain,repeat):
    """Test the developed V tangent against a surveyed timber centreline."""
    scene=EmbreeScene()
    keep=TriangleMesh(scene,np.ascontiguousarray(tris[:,:,:3],'f'))
    hits=scene.run(np.ascontiguousarray(points,'f'),np.tile(np.array(ray,'f'),(len(points),1)),output=1)
    if (hits['geomID']<0).any():
        raise ValueError('uncovered sample')
    q=tris[hits['primID']].astype(float)
    d=q[:,1:]-q[:,:1]
    uv=d[:,:,6:]*repeat
    tangent=np.linalg.solve(uv,d[:,:,:3])[:,1,:]
    scale=np.linalg.norm(tangent,axis=1)
    err=np.degrees(np.arccos(np.clip(abs(tangent@grain)/scale,0,1)))
    return dict(probes=len(q),maxAngle=float(err.max()),p95Angle=float(np.percentile(err,95)),
                lengthRatio=np.percentile(scale,[5,50,95]).tolist())


def measure(root):
    model,streams=pack(root)
    cases={}
    def probe(k,m,coords,ray,grain):
        for level in (0,1):
            faces=batch(model['pieces'][k],level,streams)[m]
            cases[k+'/'+m+'/'+str(level)]=axis(faces,coords,ray,grain,model['surfaces'][m][0])
    probe('TmDrying','cedar',[(x,-.124-.172*j,1.) for j in range(11)
                               for x in np.linspace(-1.9,1.9,101)],[0,0,-1],[1,0,0])
    probe('TmWalk','oak',[(x,-2,2.475) for x in np.linspace(-1.,1.,101)],[0,1,0],[1,0,0])
    for k in ('TmMothArmsJamb','TmMothBondJamb'):
        probe(k,'oak',[(x,-.6,z) for x in (1.11,1.36)
                       for z in np.linspace(1.26,2.04,81)],[0,1,0],[0,0,1])
    probe('GrainSale','oak',[(x,-1.05,2.367) for x in np.linspace(-1.1,1.1,101)],[0,1,0],[1,0,0])
    return cases


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('baseline',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    report=dict(script=digest(Path(__file__)),comparison=delta(args.baseline,Path('atlas')),
                grain=measure(Path('atlas')))
    args.out.write_text(json.dumps(report,sort_keys=True,indent=1)+'\n')

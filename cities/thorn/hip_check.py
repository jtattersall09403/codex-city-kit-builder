"""Measure opaque hip first hits with and without back-face culling, in piece space."""
import argparse
from collections import Counter
import json
from pathlib import Path

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np

from finish_fit import pack,batch
from thorn_lens import camera,digest


def views(w,d):
    x,y,h = w*1.6+.63,d*1.6+.63,1.174*d+.412
    yield 'starter',[.47,-y-1.98,-.76],[0,-y,.05],42
    yield 'end',[x+1.95,.24,-.43],[x,0,.12],32
    yield 'courses',[-.6,-y-2,h+.65],[0,-y*.56,h*.47],30
    yield 'crest',[.95,y+1,h+1.16],[0,0,h],53
    for a in (-1,1):
        for b in (-1,1):
            yield f'corner{a:+}{b:+}',[a*(x+1.8),b*(y+1.31),-.53],[a*x,b*y,.08],33


def trace(part,eye,rays):
    eye=np.asarray(eye,'f')
    mesh=np.ascontiguousarray(np.concatenate([m[:,:,:3] for m in part.values()]),'f')
    labels=np.repeat(list(part),[len(m) for m in part.values()])
    a,b,c=mesh.transpose(1,0,2).astype(float)
    visible=np.sum(np.cross(b-a,c-a)*(eye-a),axis=1)>0
    def cast(tris):
        if not len(tris):
            return np.full(len(rays),-1),np.full(len(rays),np.inf)
        scene=EmbreeScene()
        obj=TriangleMesh(scene,tris)
        hit=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
        ids=np.where(hit['geomID']<0,-1,hit['primID'])
        return ids,np.where(ids<0,np.inf,hit['tfar'])
    ids,both=cast(mesh)
    _,front=cast(mesh[visible])
    seen=ids>=0
    back=seen&~visible[ids]
    lost=seen & ~np.isfinite(front)
    deeper=seen & np.isfinite(front) & (front>both+.001)
    errors=lost|deeper
    samples=[]
    for mask in (lost,deeper):
        if mask.any():
            j=int(np.flatnonzero(mask)[0] if mask is lost else
                  np.argmax(np.where(mask,front,0)-np.where(mask,both,0)))
            samples.append(dict(index=j,triangle=int(ids[j]),material=str(labels[ids[j]]),
                                point=(eye+both[j]*rays[j]).tolist(),
                                extraMM=None if lost[j] else float((front[j]-both[j])*1000)))
    return dict(rays=len(rays),hits=int(seen.sum()),reverse=int(back.sum()),
                lost=int(lost.sum()),deeper1mm=int(deeper.sum()),samples=samples,
                affected=Counter(labels[ids[errors]].tolist()))


def run(src,width=384):
    model,streams=pack(src)
    height=width*3//4
    result=dict(script=digest(Path(__file__)),size=[width,height],
                atlas=[digest(src/p) for p in ('city.json','city0.bin','city1.bin')],cases={})
    for w,d in ((3,2),(5,3)):
        key=f'TmHip{w}{d}'
        for i in (0,1):
            part=batch(model['pieces'][key],i,streams)
            for title,eye,aim,lens in views(w,d):
                rays=camera(eye,aim,lens,width,height)
                row=trace(part,eye,rays)
                name=f'{key}/{i}/{title}'
                if not row['hits']:raise ValueError(name)
                result['cases'][name]=dict(row,pose=[eye,aim,lens])
                if row['lost'] or row['deeper1mm']:
                    print(name,row['lost'],row['deeper1mm'],row['affected'],row['samples'][:1],flush=True)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('src',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    args.out.write_text(json.dumps(run(args.src),allow_nan=False,indent=1)+'\n')

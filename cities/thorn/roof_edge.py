"""Trace the actual front-facing material behind the Two Lanterns reed mask misses."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import json

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

from roof_street import cameras,neighbours
from thorn_lens import camera,digest,scene_at


def check(src,width=320):
    model=json.loads((src/'city.json').read_bytes())
    title,site,pose=next(row for row in cameras() if row[0]=='Weir survey')
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)
        view,rows=neighbours(src,folder,model,site,pose)
        eye,target,focal=view
        eye=np.array(eye,'f')
        scene,objects,tags,_=scene_at(folder,0,eye,np.asarray(target,'f'),focal,8.)
        rays=camera(eye,target,focal,width,width*3//4)
        origin=np.tile(eye,(len(rays),1))
        full=scene.run(origin,rays,output=1)
        reed,roof=EmbreeScene(),EmbreeScene()
        keep=[]
        batches=[]
        for key,x,y,z,*_ in rows:
            for mat,_,n in model['pieces'][key]['0']:
                if not n:
                    continue
                m,v,_,transform=tags[len(batches)]
                if mat!=m or len(v)*3!=n:
                    raise ValueError('Unexpected ordering')
                batches.append((key,mat))
                xyz=v[:,:,:3]@transform.T+np.array([x,y,z],'f')
                q=xyz.astype(float)
                norm=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
                front=np.sum(norm*(eye-q[:,0]),axis=1)>0
                cut=np.ascontiguousarray(xyz[front])
                if not len(cut):
                    raise ValueError('Missing exposed face')
                keep.append(TriangleMesh(roof,cut))
                if mat in ('rush','straw'):
                    keep.append(TriangleMesh(reed,cut))
        fibres=np.isin(full['geomID'],[i for i,(_,m) in enumerate(batches) if m in ('rush','straw')])
        test=reed.run(origin,rays,output=1)
        missing=fibres&((test['geomID']<0)|(test['tfar']>full['tfar']+.001))
        next_surface=roof.run(origin,rays,output=1)
        hits=[]
        for i in np.flatnonzero(missing):
            def sample(h):
                if h['geomID'][i]<0:
                    return None
                distance=float(h['tfar'][i])
                return dict(distance=distance,extraMM=1000*(distance-float(full['tfar'][i])))
            closest=next_surface['geomID'][i]
            hits.append(dict(pixel=[int(i%width),int(i//width)],piece=batches[full['geomID'][i]],
                             triangle=int(full['primID'][i]),point=(eye+rays[i]*full['tfar'][i]).tolist(),
                             frontReed=sample(test),frontRoof=sample(next_surface),
                             firstFront=batches[closest] if closest>=0 else None))
    return dict(model=digest(src/'city.json'),pose=pose,width=width,reedPixels=int(fibres.sum()),hits=hits)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('control',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    result=dict(script=digest(Path(__file__)),control=check(args.control),current=check(Path('atlas')))
    args.out.write_text(json.dumps(result,allow_nan=False,indent=1)+'\n')

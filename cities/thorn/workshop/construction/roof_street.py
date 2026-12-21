"""Matched installed eave views in the Thorn workshop. Run from the prepared root."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image,ImageDraw

from bay_master import samples
from fabric import frame
from mark_trial import subset,compare
from thorn_lens import digest,render,camera,scene_at

SUN=(.36,-.81,.51)


def cameras():
    # All points are world metres. Two existing surveys stay at their original eyes.
    weir=json.loads(Path('survey/views.json').read_bytes())['Weir']
    return [
        ('Forge street','WestForge',([-97.89,-85.85,1.61],[-99.68,-80.80,2.72],30)),
        ('Forge underside','WestForge',([-98.9,-83.1,1.62],[-100.11,-81.56,3.47],46)),
        ('Forge crown','WestForge',([-91.8,-84.1,11.55],[-95.8,-77.65,4.91],29)),
        ('Weir survey','TwoLanterns',weir),
        ('Weir underside','TwoLanterns',([-82.11,-114.92,1.55],[-83.48,-113.96,3.46],43)),
        ('Weir verge','TwoLanterns',([-91.7,-117.2,8.3],[-86.43,-112.02,4.24],34))]


def neighbours(src,path,model,site,pose):
    rows=[r for r in model['layout'] if r[5]==site and r[0].startswith('TmSheaf')]
    if len(rows)!=3:
        raise ValueError('Expected two stops and one run')
    layout=rows+[r for r in model['layout'] if r not in rows]
    key,x,y,z,a,*_=rows[0]
    eye,aim,focal=pose
    offset,target=[frame(a).T@(np.asarray(p)-[x,y,z]) for p in (eye,aim)]
    # subset uses an 8 m cap on the aim point. Shorten only the helper
    # vector. Rendering and measurement both use the original survey pose.
    vec=target-offset
    subset(src,path,dict(model,layout=layout),key,offset,offset+vec*(6/np.linalg.norm(vec)),focal)
    local=json.loads((path/'city.json').read_bytes())
    if local['layout'][:3]!=rows:
        raise ValueError('Incomplete roof')
    return pose,rows


def trace(path,pose,rows,level,width):
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    eye,aim,focal=pose
    eye=np.asarray(eye,'f')
    scene,objects,tags,_=scene_at(path,level,eye,np.asarray(aim,'f'),focal,8.)
    rays=camera(eye,aim,focal,width,width*3//4)
    hits=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    model=json.loads((path/'city.json').read_bytes())
    ids=hits['geomID']
    front=EmbreeScene()
    keep=[]
    reeds=[]
    i=0
    for key,x,y,z,*_ in rows:
        for material,_,n in model['pieces'][key][str(level)]:
            if not n:
                continue
            m,data,_,transform=tags[i]
            if m!=material or n!=len(data)*3:
                raise ValueError('Roof batch order changed')
            if m in ('rush','straw'):
                reeds.append(i)
                xyz=data[:,:,:3]@transform.T+np.array([x,y,z],'f')
                q=xyz.astype(float)
                normal=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
                facing=np.sum(normal*(eye-q[:,0]),axis=1)>0
                if facing.any():
                    keep.append(TriangleMesh(front,np.ascontiguousarray(xyz[facing])))
            i+=1
    roof=(ids>=0)&(ids<i)
    fibres=np.isin(ids,reeds)
    if not fibres.any() or not keep:
        raise ValueError('Hidden sheaves')
    culled=front.run(np.tile(eye,(int(fibres.sum()),1)),rays[fibres],output=1)
    missing=(culled['geomID']<0)|(culled['tfar']>hits['tfar'][fibres]+.001)
    counts=dict(roofPixels=int(roof.sum()),reedPixels=int(fibres.sum()),
                reedFaces=len(set(zip(ids[fibres],hits['primID'][fibres]))),
                missingFrontWithinMM=int(missing.sum()))
    return np.where(roof,hits['tfar'],np.inf),fibres,counts


def capture(src,out,width=320):
    out.mkdir(parents=True,exist_ok=True)
    model=json.loads((src/'city.json').read_bytes())
    index=dict(model=digest(src/'city.json'),script=digest(Path(__file__)),views={})
    for title,site,pose in cameras():
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            view,rows=neighbours(src,path,model,site,pose)
            record=index['views'][title]=dict(site=site,placements=rows,frames=[])
            for level in (0,1):
                depth,mask,counts=trace(path,view,rows,level,width)
                image,info=render(path,view,width,level,False,Path('materials'),4,8.,sun_direction=SUN)
                if info['missing']:
                    raise ValueError(info['missing'])
                dest=out/(title+str(level)+'.npz')
                np.savez(dest,rgb=np.asarray(image),depth=depth,mask=mask)
                record['frames'].append(dict(**counts,**info))
                print(title,level,counts,flush=True)
    (out/'index.json').write_text(json.dumps(index,allow_nan=False))

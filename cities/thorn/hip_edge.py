"""Repeat installed visibility at double width and resolve the Vicecanons edge ray."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import hip_scene
from fan_trial import precision
from hip_scene import VIEWS,bounds,neighbourhood,trace
from master_trial import difference
from thorn_lens import digest,camera,scene_at


def detail(path,pose):
    # Pixel at the right arris of a projecting cover. The ordinary trace
    # and a strict double precision test use the same transformed vertices.
    eye,aim,lens=pose
    eye=np.array(eye,'f')
    scene,keep,tags,_=scene_at(path,1,eye,np.array(aim,'f'),lens,8.)
    rays=camera(eye,aim,lens,640,480)
    ray=rays[395*640+322]
    row=json.loads((path/'city.json').read_bytes())['layout'][0]
    data=next(t for t in tags if t[0]=='fired')
    points=data[1][:,:,:3]@data[3].T+np.array(row[1:4],'f')
    hit=scene.run(eye[None,:],ray[None,:],output=1)
    return dict(pixel=[322,395],ray=ray.tolist(),first=int(hit['primID'][0]),
                metres=float(hit['tfar'][0]),strict=precision(points,eye,ray))


def measure(src):
    model=json.loads((src/'city.json').read_bytes())
    sizes=bounds(src,model)
    report=dict(index=digest(src/'city.json'),module=digest(Path(hip_scene.__file__)),
                script=digest(Path(__file__)),size=[640,480],views={})
    for title,site,pose in VIEWS:
        layout=neighbourhood(model,sizes,site,pose[0])
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/'city.json').write_text(json.dumps(dict(model,layout=layout)))
            for k in (0,1):
                (p/f'city{k}.bin').symlink_to((src/f'city{k}.bin').resolve())
            a,b=[trace(p,pose,k,640) for k in (0,1)]
            report['views'][title]=dict(site=site,pose=pose,difference=difference(a[0],b[0]),
                                        near=a[1],far=b[1])
            if title=='Vicecanons crown':
                report['edge']=detail(p,pose)
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('atlas',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    args.out.write_text(json.dumps(measure(args.atlas),sort_keys=True,indent=1,allow_nan=False)+'\n')

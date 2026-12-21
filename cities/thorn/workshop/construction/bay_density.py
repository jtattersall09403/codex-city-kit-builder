"""Area-weighted UV sampling over the entire altered material in each stock cut."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from finish import substrate
from finish_fit import pack,batch
from thorn_lens import digest
from uvpack import area2


def measure(t,size):
    v=t[:,:,:3].astype(float)
    area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
    texels=abs(area2(t[:,:,6:]))*np.prod(size)
    if np.any(area<=0) or np.any(texels<=0):
        raise ValueError('Collapsed chart')
    ratio=np.sqrt(texels/area)
    order=np.argsort(ratio)
    weights=np.cumsum(area[order])
    index=np.searchsorted(weights,weights[-1]*np.array([.05,.5,.95]))
    return dict(triangles=len(t),area=float(weights[-1]/2),
                texelsPerMetre=ratio[order[index]].tolist())


def compare(old,new,materials):
    a,x=pack(old)
    b,y=pack(new)
    rows={}
    for name in ('TmReedLight','TmImperialLight','TmDresLight'):
        for level in (0,1):
            u=batch(a['pieces'][name],level,x)
            v=batch(b['pieces'][name],level,y)
            for m in sorted(u):
                if np.array_equal(u[m],v[m]):
                    continue
                path=materials/(substrate(m)+'.png')
                with Image.open(path) as image:
                    size=image.size
                rows[f'{name}/{level}/{m}']=dict(sheet=digest(path),size=size,
                    old=measure(u[m],size),new=measure(v[m],size))
    return dict(script=digest(Path(__file__)),rows=rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('old','new','materials','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    result=compare(args.old,args.new,args.materials)
    args.out.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')

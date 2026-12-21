"""Measure turned metal seats and practice target tenon before hidden faces are removed."""
import argparse
import json
import os
from pathlib import Path
from unittest.mock import patch

import numpy as np

from fabric import Fabric
from finish_fit import pack,batch
from master_trial import recipes,verify
from pell_check import CENTRES,cast,mm
from solids import exterior
from thorn_lens import digest


def depths(fore,x,z):
    # Local +Y points into the fitting. Reverse the front part to hit its rear.
    rear=fore[:,:,:3].copy()
    rear[:,:,1]*=-1
    y=-cast(rear,x.ravel(),z.ravel())[0]
    front=cast(fore,x.ravel(),z.ravel())[0]
    return front,y


def insertion(fore,back,x,z):
    a,b=depths(fore,x,z)
    c,d=depths(back,x,z)
    return ((np.minimum(b,d)-np.maximum(a,c))*1000).reshape(x.shape)


def seat(fore,back,x,z,radius,*,rearOnly=False):
    # A positive maximum per spoke means at least one shared depth interval.
    a=np.deg2rad(np.arange(.25,360,.5))[:,None]
    d=np.arange(.25,radius,.5)/1000
    u,v=x+np.cos(a)*d,z+np.sin(a)*d
    if rearOnly:
        # Reproduce the earlier one-sided probe on a mesh stripped of internal faces.
        y=((depths(fore,u,v)[1]-depths(back,u,v)[0])*1000).reshape(u.shape)
    else:
        y=insertion(fore,back,u,v)
    deepest=y.max(axis=1)
    return dict(spokes=len(a),positive=int((deepest>0).sum()),
                overlapMM=mm(deepest[np.isfinite(deepest)]))


def tenon(parts):
    # Split the tenon (including its end grain) from the much broader disc.
    oak=np.concatenate([parts[m] for m in ('oak','endgrain')])
    use=(abs(oak[:,:,:3]-[.372,-.153,1.382])<[.068,.121,.064]).all(axis=(1,2))
    pin=oak[use]
    if not len(pin):raise ValueError('Missing tenon')
    u,v=np.meshgrid(np.arange(-45,46),np.arange(-28,29))
    x,z=.372+u/1000,1.382+v/1000
    result=dict(triangles=len(pin),samples=x.size)
    for label,a,b in [('disc',oak[~use],pin),('crossbar',pin,parts['drift'])]:
        overlap=insertion(a,b,x,z)
        result[label]=dict(positive=int((overlap>0).sum()),overlapMM=mm(overlap[np.isfinite(overlap)]))
    return result


def run(src,materials):
    model,streams=pack(src)
    meta=json.loads(materials.read_bytes())
    out=dict(script=digest(Path(__file__)),atlas=[digest(src/p) for p in
             ('city.json','city0.bin','city1.bin')],materials=digest(materials),pieces={})
    for key,(x,z,_,r,b) in CENTRES.items():
        practice=key=='MothPell'
        piece=model['pieces'][key]
        rows=out['pieces'][key]={}
        for level,name in enumerate(('near','far')):
            f=Fabric(key,level,profile='game')
            recipes()[key](f)
            with patch.dict(os.environ,KEEP_BURIED='1'):
                full=f.pack(meta,detail='site')
            reduced=exterior(full) if not level else full
            installed=batch(piece,level,streams)
            verify(f,reduced,piece,installed)
            parts={m:t.reshape(-1,3,8) for m,t in full.items()}
            row=rows[name]=dict(removed={m:(len(t)-len(reduced[m]))//3 for m,t in full.items()})
            row['boss']=seat(parts['bronze'],parts['oak' if practice else 'iron'],x,z,b)
            row['shield']=seat(parts['iron'],parts['oak'],x,z,r if practice else 200)
            if practice:
                row['tenon']=tenon(parts)
            else:
                # Repeat on the delivered surface to expose missing internal faces.
                row['postCullRearOnly']=seat(installed['iron'],installed['oak'],x,z,200,rearOnly=True)
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('atlas',type=Path)
    parser.add_argument('materials',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    args.out.write_text(json.dumps(run(args.atlas,args.materials),indent=1,allow_nan=False)+'\n')

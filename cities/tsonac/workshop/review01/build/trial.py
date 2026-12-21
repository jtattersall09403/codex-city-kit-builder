"""Bake and inspect one Arnesian lintel. Run from the repository root."""
import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/p) for p in ('kits/core','kits/materials','kits/blackwood',
             'kits/thornmarsh','kits/arnesian','review','targets/skyrim-se',
             'targets/skyrim-argonia','tools','viewer')]

import stone
import roomkit
import thorn_lens
from fabric import Fabric
from clearance import triangles
from roomcheck import geometry

KEY='ArnesianFront'
VIEWS={'main':([-1.63,-5.35,1.60],[0,0,1.68],41.),
       'detail':([.85,-2.65,2.28],[.1,-.39,2.76],48.),
       'top':([2.8,-3.3,4.72],[0,0,2.7],31.)}


def fixture(f):
    for sign in (-1,1):
        with f.at(sign*1.38,0,0):
            stone.pier(f,seed=11+sign)
    with f.at(0,0,2.418):
        stone.cornice(f)


def check(folder, mats, dest):
    os.environ['KIT_PROFILE']='game'
    meta=roomkit.read(mats/'index.json')
    city,counts=roomkit.bake(folder,{KEY:fixture},[[KEY,0,0,0,0,'Stock',1,1,1]],meta,interior=False)
    atlas=folder/'atlas'
    info=city['pieces'][KEY]
    report=dict(profile='game',triangles=counts,collisionBoxes=len(info['hulls']),
                sockets=info['sockets'],cuts={},renders={})
    for name,level in [('near',0),('mid',1),('collision',None)]:
        if level is None:
            mesh=geometry(atlas,city,'collision')
        else:
            mesh=np.fromfile(atlas/f'city{level}.bin','<f4').reshape(-1,3,8)[:,:,:3]
        extent=np.array([1.8,1.6,2.33])
        centre=[0,0,1.166]
        contacts=[int(triangles(mesh-np.add(centre,d),extent/2).sum())
                  for d in ((0,0,0),(.38,0,0),(0,0,.25))]
        if contacts[0] or not all(contacts[1:]):
            raise ValueError((name,contacts))
        costs={} if level is None else {m:n//3 for m,_,n in info[str(level)]}
        report['cuts'][name]=dict(triangles=len(mesh),perMaterial=costs,
                                  clearanceAndControls=contacts,
                                  bounds=np.round([mesh.min((0,1)),mesh.max((0,1))],5).astype(float).tolist())
    for name,key,level,grey in [('near','main',0,False),('grey','main',0,True),
                                ('mid','main',1,False),('detail','detail',0,False),
                                ('detail-grey','detail',0,True),('top','top',0,False)]:
        out=dest/(name+'.jpg')
        pic,log=thorn_lens.render(atlas,VIEWS[key],880,level,grey,mats,6,10,
                                  sun_direction=(.65,-.89,.52))
        if log['missing'] or log['reverse']>.01*log['covered']:
            raise ValueError(log)
        pic.save(out,quality=92,optimize=True,subsampling=0)
        report['renders'][name]=dict(log,image=thorn_lens.digest(out))
        print(name,counts,log['reverse'],flush=True)
    (dest/'report.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('--out',type=Path,default=HERE)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        check(Path(tmp),args.materials,args.out)

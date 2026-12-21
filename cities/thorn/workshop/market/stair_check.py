"""PYTHONPATH=kits/thornmarsh:work/Thorn/src:cities/thorn python cities/thorn/workshop/market/stair_check.py"""
import hashlib
import json
import os
from pathlib import Path
import tempfile

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import civic_stair
from headroom import test
from roomcheck import geometry
from roomkit import bake, read
from terrain.revision.relief import solve, stairs, FLIGHTS


def check():
    os.environ['KIT_PROFILE']='game'
    library={'CivicFlight':civic_stair.flight,'CivicLanding':civic_stair.landing}
    terrain=solve()
    rows=[]
    ys=[]
    paths=[]
    for i,y in enumerate(FLIGHTS):
        start=y+98.5
        rows.append(['CivicFlight',0,start,i*4.2,0,'Palace stair',1,1,1])
        ys.extend(start+.325*np.arange(24)+.1625)
        paths.append(([start,4.2*i],[start+7.8,4.2*(i+1)]))
        if i<3:
            rows.append(['CivicLanding',0,start+7.8,4.2*(i+1),0,'Palace stair',1,1,1])
            ys.extend(start+7.8+.4*np.arange(4)+.2)
            paths.append(([start+7.8,4.2*(i+1)],[start+9.4,4.2*(i+1)]))
    x,y=np.meshgrid(np.linspace(-3.94,3.94,29),ys)
    x,y=x.ravel(),y.ravel()
    design=stairs(y-98.5)-2.4
    land=terrain(x-61,y-98.5)-2.4
    xyz=np.column_stack([x,y,design+.5]).astype('f')
    down=np.tile(np.float32([0,0,-1]),(len(x),1))
    report=dict(origin=[-61,-98.5,2.4],run=36,climb=16.8,risers=96,
                landingCount=3,source=terrain.info['sha256'],pinned=terrain.info['pinned'],
                treadAndLandingRays=len(x),lanes=[-3.45,0,3.45],streams={})
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        city,counts=bake(folder,library,rows,read('work/Thorn/materials/index.json'),interior=False)
        report['trianglesNearFar']=counts
        report['hashes']=[hashlib.sha256((folder/'atlas'/f'city{i}.bin').read_bytes()).hexdigest() for i in (0,1)]
        for mode in ('render','collision'):
            t=geometry(folder/'atlas',city,mode)
            scene=EmbreeScene()
            mesh=TriangleMesh(scene,np.ascontiguousarray(t,dtype='f'))
            hits=scene.run(xyz,down,output=1)
            if (hits['geomID']<0).any():
                raise AssertionError('open tread')
            top=xyz[:,2]-hits['tfar']
            error=float(np.abs(top-design).max())
            gap=top-land
            if error>.014 or gap.min()<-.001 or gap.max()>1.5:
                raise AssertionError((mode,error,gap.min(),gap.max()))
            attempts=0
            for lane in report['lanes']:
                for p,q in paths:
                    hit=test(t,np.array([lane,*p]),np.array([lane,*q]))
                    if hit:
                        raise AssertionError((mode,p,q,hit))
                    attempts+=1
            report['streams'][mode]=dict(triangles=len(t),sweeps=attempts,
                maxErrorMm=round(1000*error,3),landDepthSampleMetres=np.round([gap.min(),gap.max()],4).tolist())
    return report


if __name__=='__main__':
    out=Path(__file__).resolve().parents[2]/'research/Physical/restart/stair.json'
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(check(),indent=2)+'\n')
    print(out.read_text())

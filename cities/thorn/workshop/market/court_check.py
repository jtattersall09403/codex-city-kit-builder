"""Measure the packed forecourt and the actual collision stream. JSON to stdout."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import sys
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

ROOT=Path(__file__).resolve().parents[4]
STAGE=ROOT/'work/Thorn'
sys.path[:0]=[str(ROOT/'kits/thornmarsh'),str(STAGE/'src'),str(ROOT/'tools')]
import roomkit
import roomcheck
from cistern_court import court, Run


def cast(mesh,xy):
    scene=EmbreeScene()
    handle=TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    starts=np.column_stack((xy,np.ones(len(xy)))).astype('f')
    rays=np.tile(np.array([0,0,-1],'f'),(len(xy),1))
    hits=scene.run(starts,rays,output=1)
    assert min(hits['geomID'])>=0, xy[hits['geomID']<0][:10]
    return 1.-hits['tfar'].astype(float)


def inspect(folder):
    os.environ['KIT_PROFILE']='game'
    materials=roomkit.read(STAGE/'materials/index.json')
    layout=[['CisternCourt',0,0,0,0,'Street surfaces',1,1,1]]
    model,costs=roomkit.bake(folder,{'CisternCourt':court},layout,materials,interior=False)
    atlas=folder/'atlas'
    run=Run()
    s=np.linspace(.003,run.length-.003,1601)
    channel=np.column_stack(run.xy(s,0))
    # Cast across both shoulders and through the deepest point on each section.
    u=np.linspace(-.42,.42,85)
    section=np.stack(run.xy(s[:,None],u[None,:]),axis=2).reshape(-1,2)
    whole=np.mgrid[-23.975:24:.05,-19.975:0:.05].reshape(2,-1).T
    xy=np.vstack((whole,section,channel))
    level=np.hypot(whole[:,0]-8.5,whole[:,1]+10)<=5
    hull=roomcheck.geometry(atlas,model,'collision')
    support=cast(hull,xy)
    assert np.max(abs(support))<.00001
    result=dict(trianglesNearFar=costs,collisionTriangles=len(hull),
                sockets=model['pieces']['CisternCourt']['sockets'],
                totalPerStream=len(xy),floorGridMM=50,acrossRillMM=10,
                channelLengthM=round(run.length,4),byLOD=[])
    for lod in (0,1):
        data=np.fromfile(atlas/f'city{lod}.bin',dtype='<f4').reshape(-1,8)
        assert np.isfinite(data).all()
        height=cast(data[:,:3].reshape(-1,3,3),xy)
        trough=height[-len(s):]
        across=height[len(whole):-len(s)].reshape(len(s),len(u))
        fall=trough[0]-trough[-1]
        step=np.ptp(across,axis=1).max()
        flat=np.abs(height[:len(whole)][level]).max()
        error=abs(height-support).max()
        assert (np.diff(trough)<0).all() and abs(fall-.034)<.0001
        assert error<.08 and step<.08 and flat<.0001,(error,step,flat)
        result['byLOD'].append(dict(lod=lod,fallMM=round(fall*1000,3),
            maxSectionMM=round(step*1000,3),maxSupportDeltaMM=round(error*1000,3),
            levelRadiusM=5,levelProbes=int(level.sum()),maxLevelErrorMM=round(flat*1000,3)))
    return result


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        print(json.dumps(inspect(Path(tmp)),indent=2))

"""Measure before culling. Keep hidden faces to recover the two bearing surfaces."""
from pathlib import Path
import json,os,hashlib
import numpy as np
from fabric import Fabric
from reed_eave import build

def sample(tris,x,y):
    p=tris[:,0]
    a=tris[:,1]-p;b=tris[:,2]-p
    d=a[:,0]*b[:,1]-a[:,1]*b[:,0]
    m=np.abs(d)>1e-10
    d=d[m];P=p[m];A=a[m];B=b[m]
    u=((x-P[:,0])*B[:,1]-(y-P[:,1])*B[:,0])/d
    v=((y-P[:,1])*A[:,0]-(x-P[:,0])*A[:,1])/d
    sel=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)
    z=P[:,2]+u*A[:,2]+v*B[:,2]
    return sorted(zip(z[sel],np.sign(d[sel])))

def read(key,w,level,meta):
    f=Fabric(key,level,profile='game')
    build(f,w)
    mesh=f.pack(meta)
    roof=mesh['rush'][:,:3].astype(float).reshape(-1,3,3)
    tests=[]
    for x in np.linspace(-w/2+.022,w/2-.019,61):
        for y in (-.476,-.301,-.079,.113,.364,.518):
            s=sample(roof,x,y)
            if len(s)!=4:raise ValueError((x,y,s))
            assert [n for _,n in s]==[-1,-1,1,1],(x,y,s)
            tests.append([x,y,s[2][0]-s[1][0]])
    d=np.array(tests)[:,2]
    assert min(d)>0
    wood=mesh['drift'].astype(float).reshape(-1,3,8)
    face=wood[(np.ptp(wood[:,:,0],axis=1)>w-.01)&(abs(wood[:,:,1]).max(axis=1)<.012)]
    assert len(face)==2
    plane=np.stack([face[:,:,0],face[:,:,2],np.ones_like(face[:,:,0])],-1)
    linear=np.linalg.solve(plane,face[:,:,6:8])[:,:2]
    angle=np.degrees(np.arctan2(abs(linear[:,1,1]),abs(linear[:,0,1])))
    assert max(angle)<.1
    return dict(key=key,width=w,level=level,rawTriangles=sum(len(t)//3 for t in mesh.values()),
                profileProbes=len(tests),layerOverlapMm=[min(d)*1000,max(d)*1000],
                lintelGrainDegFromHorizontal=angle.tolist())

if __name__=='__main__':
    os.environ['KEEP_BURIED']='1'
    path=Path(os.environ.get('THORN_MATERIALS','materials/index.json'))
    meta=json.loads(path.read_bytes())
    report=[read(key,w,l,meta) for key,w in [('ReedStandard',4.),('ReedNarrow',3.2)] for l in (0,1)]
    print(json.dumps(dict(meta=hashlib.sha256(path.read_bytes()).hexdigest(),profiles=report),indent=2))

"""Measured isolated planted market focal stock, no actual site changes."""
import argparse,json,hashlib
from pathlib import Path
from math import cos,sin,pi
from tempfile import TemporaryDirectory
import numpy as np
import roomkit,roomcheck,thorn_lens,clearance
from fabric import frame
from market_stele import stele,RESERVE,CURB,SOIL,HEIGHT
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from headroom import test as sweep
MATS=Path('work/Thorn/materials').resolve()
VIEWS={
    'eye':[[4.85,-6.8,1.65],[0,0,1.79],29.],
    'upper':[[3.8,-5.3,3.25],[0,0,2.81],23.],
    'bed':[[3.15,-4.65,2.12],[.04,-.23,.51],24.],
    'rear':[[-4.8,5.7,1.65],[0,0,1.71],29.],
    'far':[[4.,-17.1,1.65],[0,0,1.79],30.]}
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def floor(f):f.box('flags',0,0,-.15,10,10,.30,.008,True)
def build(root):
    return roomkit.bake(root,{'MarketStele':stele,'Paving':floor},
      [['MarketStele',0,0,0,0,'Market',1.,1.,1.],['Paving',0,0,0,0,'Market',1.,1.,1.]],roomkit.read(MATS/'index.json'),interior=False)
def mid(atlas,city):
    v=np.memmap(atlas/'city1.bin',mode='r',dtype='<f4').reshape(-1,8)
    out=[]
    for k,x,y,z,a,g,*scale in city['layout']:
        T=(np.diag(scale)@frame(a).T).astype('f');p=np.array([x,y,z],'f')
        for m,i,n in city['pieces'][k]['1']:out.append((v[i//32:i//32+n,:3]@T+p).reshape(-1,3,3))
    return np.concatenate(out)
def cast(tri,p,d):
    scene=EmbreeScene();handle=TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
    p=np.ascontiguousarray(p,'f');dirs=np.broadcast_to(d,p.shape).copy().astype('f')
    hit=scene.run(p,dirs,output=1)
    return np.where(hit['geomID']>=0,hit['tfar'],np.inf)
def check(root,city):
    atlas=root/'atlas';info=city['pieces']['MarketStele']
    result={'sockets':info['sockets'],'hulls':info['hulls'],'streams':{}}
    for label in ('render','mid','collision'):
        tri=mid(atlas,city) if label=='mid' else roomcheck.geometry(atlas,city,label)
        v=tri.reshape(-1,3)
        # Paths just outside 2.65 radius plus half body width, y-axis or zenith.
        a=np.arange(32)*2*pi/32
        route=np.column_stack((3.25*np.cos(a),3.25*np.sin(a),np.zeros(len(a))))
        checks=[sweep(tri,p,q) for p,q in zip(route,np.roll(route,-1,axis=0))]
        users={}
        for role,x,y,z,yaw in info['sockets']:
            if role.startswith('gardener'):
                h=np.array([x,y,z+.946])
                users[role]=bool(clearance.triangles((tri-h)@frame(yaw),np.array([.467,.467,.918])).any())
        outside=np.column_stack((3.05*np.cos(a),3.05*np.sin(a),np.ones(len(a))))
        floor_error=abs(1.-cast(tri,outside,[0,0,-1])).max()
        # At pavement near outer side, horizontal rays encounter real wall
        # before touching underlying stele; collision remains inside radius.
        origins=np.column_stack((3*np.cos(a),3*np.sin(a),np.ones(len(a))*.15))
        dist=[]
        for angle,p in zip(a,origins):
            d=cast(tri,[p],[-cos(angle),-sin(angle),0])[0]
            dist.append(float(3-d))
        result['streams'][label]=dict(triangles=len(tri),routeBlocked=sum(bool(q) for q in checks),userBoxHits=users,
                    floorError_mm=float(floor_error*1e3),bodyBearingRadii=dist)
        assert not any(checks),label
        assert not any(users.values()),(label,users)
        assert floor_error<.011,label
        assert min(dist)>2.18 and max(dist)<2.51,(label,dist)
    return result
def main(out,root):
    out.mkdir(parents=True,exist_ok=True)
    city,counts=build(root);atlas=root/'atlas';d=dict(counts=counts,source=digest(Path(__import__('market_stele').__file__)),
                atlas={k:digest(atlas/k) for k in ('city.json','city0.bin','city1.bin')},checks=check(root,city),views={})
    for k,v in VIEWS.items():
        for lev,grey in [(0,False),(0,True),(1,False),(1,True)]:
            if k=='far' and grey:continue
            n=k+('-mid' if lev else '')+('-grey' if grey else '')+'.jpg'
            p,m=thorn_lens.render(atlas,v,1120,lev,grey,MATS,6,26.,soiled=True,sun_direction=(.39,-.74,.88))
            p.save(out/n,quality=90,optimize=True);d['views'][n]=dict(m,image=digest(out/n))
            print(n,m['covered'],m['reverse'],m['missing'],flush=True)
    (out/'receipt.json').write_text(json.dumps(d,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--root',type=Path,required=True)
    a=p.parse_args();a.root.mkdir(exist_ok=False);main(a.out,a.root)

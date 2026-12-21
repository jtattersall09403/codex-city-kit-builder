"""Measure the actual dry cistern fixture, bore, water landing and seat reserves."""
import argparse, json, hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import roomkit,roomcheck,clearance
from fabric import frame
import market_cistern as mc
from thorn_lens import render
import headroom

MATS=Path('work/Thorn/materials')

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def floor(f):f.box('flags',0,0,-.12,11,10,.24,hit=True)
def triangles(atlas,city,level):
    if level==0:return roomcheck.geometry(atlas,city,'render')
    verts=np.memmap(atlas/'city1.bin',dtype='<f4',mode='r').reshape(-1,8)
    out=[]
    for k,x,y,z,a,g,u,v,w in city['layout']:
        M=np.diag([u,v,w])@frame(a).T
        for _,i,n in city['pieces'][k]['1']:
            out.append((verts[i//32:i//32+n,:3]@M+[x,y,z]).reshape(-1,3,3))
    return np.concatenate(out).astype('f')
def scene(tri):
    s=EmbreeScene();m=TriangleMesh(s,np.ascontiguousarray(tri,'f'));return s,m

def hits(s,org,dirs):
    org,dirs=np.broadcast_arrays(org,dirs)
    return s.run(np.ascontiguousarray(org,'f'),np.ascontiguousarray(dirs,'f'),output=1)['tfar']

def probe(tri,sockets):
    s,m=scene(tri)
    level=next(x[3] for x in sockets if x[0]=='water-level')
    reports=[]
    for role,x,y,z,a in sockets:
        if role!='water-out':continue
        P=np.array([x,y,z]);ex,ey=frame(a)[:,:2].T;forward=-ey
        # The existing handoff is at the outside of the lip. Inspect a
        # 40x20mm internal rectangle, plus visible surround farther out.
        offsets=np.array([ex*u+[0,0,v] for u in [-.04,0,.04] for v in [-.02,0,.02]])
        bore=hits(s,P+forward*.03+offsets,-forward)
        rim=hits(s,P+forward*.06+np.array([s*ex*.115+[0,0,.015] for s in [-1,1]]),-forward)
        t=np.linspace(0,1,61)
        # Inspect a plausible trajectory; the runtime emitter is unbound.
        path=P+t[:,None]*forward*.30+np.c_[np.zeros(len(t)),np.zeros(len(t)),-(z-level)*t*t]
        steps=np.diff(path,axis=0);length=np.linalg.norm(steps,axis=1)
        hit=hits(s,path[:-1],steps/length[:,None]);blocks=np.flatnonzero(hit<length-1e-4)
        depth=hits(s,path[-1:],np.array([0,0,-1]))[0]
        reports.append(dict(socket=[x,y,z,a],boreDepth_mm=(np.minimum(bore,1)*1e3).round(2).tolist(),rimDepth_mm=(np.minimum(rim,1)*1e3).round(2).tolist(),candidateLanding=path[-1].round(5).tolist(),blockedSegments=blocks.tolist(),waterDepth_m=round(float(depth),4)))
    return reports

def run(root,out,style,images):
    factory=mc.cistern if style=='original' else mc.cistern_carved
    lib={'TsonacCistern':factory,'TsonacSeat':mc.seat,'TrialFloor':floor}
    layout=[['TsonacCistern',0,0,0,0],['TrialFloor',0,0,0,0],['TsonacSeat',-3.98,-1.7,0,1.97],['TsonacSeat',2.04,-3.63,0,-2.63]]
    rows=[q+['Tsonac market',1,1,1] for q in layout]
    city,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False);atlas=root/'atlas'
    sockets=[]
    for name,x,y,z,a in layout:
        for role,u,v,w,b in city['pieces'][name]['sockets']:
            sockets.append([role,*(frame(a)@[u,v,w]+[x,y,z]),a+b])
    # Seat approach checks on both real triangle streams, without user box intersecting the floor.
    stream={}
    for label,tri in [('near',triangles(atlas,city,0)),('mid',triangles(atlas,city,1)),('collision',roomcheck.geometry(atlas,city,'collision'))]:
        checks={}
        for role,x,y,z,a in sockets:
            if role=='seat-access':checks[f'{x:.3f},{y:.3f}']=int(clearance.triangles((tri-[x,y,.946])@frame(a),np.array([.467,.467,.918])).sum())
        stream[label]=dict(seats=checks,outlets=probe(tri,sockets) if label!='collision' else [],tris=len(tri),sha=hashlib.sha256(np.ascontiguousarray(tri).tobytes()).hexdigest())
    result=dict(style=style,source=digest(Path(mc.__file__)),atlas={k:digest(atlas/k) for k in ['city.json','city0.bin','city1.bin']},sockets=sockets,trianglesNearFar=counts,streams=stream)
    if images:
        views={'overall':[[.55,-10.3,3.01],[0,-.43,.96],33], 'mouth':[[.39,-3.4,1.58],[0,-1.1,1.09],28], 'return':[[3.8,-3.69,2.3],[0,0,.84],34]}
        result['views']={}
        for k,v in views.items():
            for level,grey in [(0,False),(0,True),(1,False)]:
                name=f'{style}-{k}'+('-mid' if level else '-grey' if grey else '')+'.jpg'
                img,meta=render(atlas,v,1120,level,grey,MATS,5,10,soiled=True)
                img.save(out/name,quality=90,optimize=True);result['views'][name]=dict(meta,image=digest(out/name))
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--style',choices=['original','carved'],default='original');p.add_argument('--images',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as root:r=run(Path(root),a.out,a.style,a.images)
    (a.out/(a.style+'.json')).write_text(json.dumps(r,indent=1,allow_nan=False)+'\n');print(json.dumps(r['streams'],indent=1))

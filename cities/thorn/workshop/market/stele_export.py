"""Independent Skyrim SE readback of the planted stele. No game installation."""
import argparse,json,hashlib,struct
from contextlib import chdir
from pathlib import Path
from math import pi,cos,sin
import numpy as np
import export,packcheck,finish,roomkit,objectlod
from tools.navmesh.nif import Nif
from uvpack import area2
from stele_review import digest,cast
from market_stele import RADIUS,HEIGHT
from headroom import test as sweep

def shader(path):
    raw=path.read_bytes();n=Nif(raw);out=[]
    for i,t in enumerate(n.types):
        if t!='BSTriShape':continue
        o=n.offsets[i];label=n.strings[n.i32(o)];m=label.rstrip('0123456789');sp=n.offsets[n.i32(o+92)]
        gloss,*spec,strength=struct.unpack_from('<5f',raw,sp+72)
        assert np.allclose([gloss,strength],finish.game(m),atol=1e-6),(m,gloss,strength)
        tex=n.offsets[n.i32(sp+40)]+4;names=[]
        for _ in range(2):
            L=n.u32(tex);tex+=4;names.append(raw[tex:tex+L].decode());tex+=L
        out.append(dict(material=m,flags=list(struct.unpack_from('<II',raw,sp+16)),gloss=gloss,specularColor=spec,specularStrength=strength,textures=names))
    return out
def proof(tri):
    verts=tri.reshape(-1,3)
    rad=float(np.linalg.norm(verts[:,:2],axis=1).max())
    assert rad<RADIUS+.009 and HEIGHT-.011<float(verts[:,2].max())<HEIGHT+.011
    angles=np.arange(64)*2*pi/64
    dist=[3-float(cast(tri,[[3*cos(a),3*sin(a),.16]],[-cos(a),-sin(a),0])[0]) for a in angles]
    assert min(dist)>2.18 and max(dist)<2.52
    plane=np.array([[[-5,-5,0],[5,-5,0],[5,5,0]],[[-5,-5,0],[5,5,0],[-5,5,0]]])
    tri=np.concatenate([tri,plane])
    ring=np.column_stack((3.25*np.cos(angles[::2]),3.25*np.sin(angles[::2]),np.zeros(32)))
    blocked=sum(bool(sweep(tri,p,q)) for p,q in zip(ring,np.roll(ring,-1,axis=0)));assert not blocked
    return dict(radialHitRange=[min(dist),max(dist)],sweeps=len(ring),blocked=blocked,radius=rad,zMax=float(verts[:,2].max()))
def run(root,out,writer):
    root=root.resolve();out=out.resolve();writer=writer.resolve()
    out.mkdir(parents=True,exist_ok=True)
    a=root/'atlas';model=roomkit.read(a/'city.json');info=model['pieces']['MarketStele'];geo=[np.memmap(a/f'city{l}.bin','<f4','r').reshape(-1,8) for l in (0,1)]
    meshes=out/'meshes';meshes.mkdir()
    report=dict(scope='Isolated physical stock; no live game references or runtime activation claims.',writerSHA256=digest(writer),atlas={p.name:digest(p) for p in a.iterdir()},keys={})
    with chdir(root):
        export.out=meshes;export.writer=writer
        for lod in (0,1):
            r=export.bake('MarketStele',np.ones(3),lod,'street')
            path=meshes/(r[0]+'.nif')
            parts,coll,layers=packcheck.decode(path);errP=errN=errUV=errRGB=0.
            for m,i,n in info[str(lod)]:
                q=geo[lod][i//32:i//32+n];v=parts[m]
                assert len(q)==len(v),(m,len(q),len(v))
                u=q[:,6:].copy();u[:,1]=1-u[:,1];dUV=u-v['uv'].astype('f')
                assert (area2(u.reshape(-1,3,2))*area2(v['uv'].astype('f').reshape(-1,3,2))>0).all()
                ep=float(abs(q[:,:3]*70-v['xyz']).max())
                en=float(abs(q[:,3:6]/np.linalg.norm(q[:,3:6],axis=1,keepdims=True)-(v['normal']/127.5-1)).max())
                eu=float(abs(dUV-np.rint(dUV)).max())
                rgb=export.vertex_rgb('MarketStele',m,q,'street')
                er=int(abs(rgb.astype(int)-v['rgba'][:,:3].astype(int)).max())
                assert ep<.002 and en<.009 and eu<.005 and er<=1,(m,lod,ep,en,eu,er)
                errP=max(errP,ep);errN=max(errN,en);errUV=max(errUV,eu);errRGB=max(errRGB,er)
            assert len(coll)==(0 if lod else 12*len(info['hulls']))
            data=dict(render=proof(np.concatenate([v['xyz'].reshape(-1,3,3)/70 for v in parts.values()])))
            if len(coll):data['collision']=proof(coll/70)
            report['keys'][str(lod)]=dict(file=path.name,sha256=digest(path),shapes=r[1],vertices=r[2],renderTriangles=r[3],collisionTriangles=r[4],collisionLayers=sorted(set(map(int,layers))),bytes=r[6],minHalfUVArea2=r[5],cornerErrorGameUnits=errP,normalComponentError=errN,uvRepeatError=errUV,vertexRGBError=errRGB,shader=shader(path),physical=data)
    report['sockets']=info['sockets']
    # Candidate distant world massings, measured and independently decoded.
    stock=objectlod.Stock(model,geo);pol=objectlod.DEFAULT
    report['worldLOD']=[]
    for l,opts in zip(pol['levels'],pol['massing']):
        option=opts[0];geom=stock.mass('MarketStele',(1.,1.,1.),option)
        path=out/f'world-lod{l}.nif';objectlod.write(path,geom,writer);data=objectlod.read(path)
        assert data['triangles']==objectlod.count(geom) and data['uv'][0]>=-.001 and data['uv'][1]<=1.001
        report['worldLOD'].append(dict(level=l,option=option,sha256=digest(path),bytes=path.stat().st_size,**data))
    (out/'readback.json').write_text(json.dumps(report,indent=1)+'\n')
    print([(l,v['renderTriangles'],v['collisionTriangles'],v['shapes']) for l,v in report['keys'].items()],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);a=p.parse_args();run(a.root,a.out,a.writer)

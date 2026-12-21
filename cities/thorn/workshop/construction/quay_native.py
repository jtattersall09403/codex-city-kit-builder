"""Export actual weathered raised dry-bank quay and door pieces; read native NIFs.
No runtime/deployment. Node names/bounds from detached physical coupon.
"""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from math import cos,sin
import argparse,json,os
import numpy as np
from quay_review import *
from test_reed_stilt import CUBE
import export,packcheck
from uvpack import area2
from scipy.spatial import cKDTree

def proof(out,writer):
    out.mkdir(parents=True,exist_ok=True)
    lib,rows,s,domains=fixture()
    keys=[k for k in lib if k.startswith(('QuayDeck','Canal28Deck','HideStoreDeck')) or k in ('Canal28East1','HideStoreEnd01','Canal28Roof0','PartyValley0','YardEast','YardWest')]
    native_rows=[r for r in rows if r[0] in keys]
    proof={};native_by_level=[[],[]];hull_world=[];bykey={r[0]:r for r in native_rows}
    with TemporaryDirectory() as temp:
        d=Path(temp)
        roomkit.bake(d,{k:lib[k] for k in keys},native_rows,META,interior=False)
        model=roomkit.read(d/'atlas/city.json')
        buffers=[np.memmap(d/'atlas'/f'city{lev}.bin','<f4','r').reshape(-1,8) for lev in (0,1)]
        old=Path.cwd();export.out=out.resolve();export.writer=writer.resolve();out=export.out
        os.chdir(d);export.model_data.cache_clear();export.source.cache_clear();export.local_bounds.cache_clear()
        for k in keys:
            proof[k]={}
            r=bykey[k];M=np.diag(r[6:9])@frame(r[4]).T;p=np.asarray(r[1:4])
            for lev in (0,1):
                rec=export.bake(k,np.ones(3),lev,'port')
                path=out/(rec[0]+'.nif')
                parts,hulls,ids=packcheck.decode(path)
                maxpos=maxnorm=maxuv=maxrgb=0.
                for mat,off,n in model['pieces'][k][str(lev)]:
                    q=buffers[lev][off//32:off//32+n];v=parts[mat]
                    assert len(v)==len(q)
                    err=float(abs(q[:,:3]*70-v['xyz']).max())
                    maxpos=max(maxpos,err);assert err<.003
                    a=q[:,6:].copy();a[:,1]=1-a[:,1];b=v['uv'].astype('f')
                    # Near solids may include nearly zero UVs for low edge
                    # triangles; use product of nondegenerate source areas.
                    aa=area2(a.reshape(-1,3,2));bb=area2(b.reshape(-1,3,2))
                    mask=abs(aa)>1e-7
                    assert (aa[mask]*bb[mask]>=0).all()
                    delta=a-b;maxuv=max(maxuv,float(abs(delta-np.rint(delta)).max()))
                    normal=q[:,3:6].copy();normal/=np.linalg.norm(normal,axis=1,keepdims=True)
                    err=float(abs(normal-(v['normal']/127.5-1)).max());maxnorm=max(maxnorm,err);assert err<.009
                    want=export.vertex_rgb(k,mat,q,'port').astype('i')
                    maxrgb=max(maxrgb,float(abs(want-v['rgba'][:,:3].astype('i')).max()))
                    native_by_level[lev].append((v['xyz']/70@M+p).reshape(-1,3,3))
                expected=model['pieces'][k]['hulls'] if not lev else []
                assert len(hulls)==12*len(expected)
                maxhull=0.
                if expected:
                    ex=np.concatenate([(CUBE*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3]) for h in expected])*70
                    hv=np.asarray(hulls).reshape(-1,3)
                    maxhull=max(cKDTree(ex).query(hv)[0].max(),cKDTree(hv).query(ex)[0].max());assert maxhull<.006
                    hull_world.append(np.asarray(hulls)/70@M+p)
                proof[k][str(lev)]={'file':path.name,'sha256':sha256(path.read_bytes()).hexdigest(),'renderTriangles':rec[3],
                    'shapes':rec[1],'verts':rec[2],'collisionTriangles':rec[4],'bytes':path.stat().st_size,
                    'positionErrorGameUnits':maxpos,'normalError':maxnorm,'UVRepeatError':maxuv,
                    'collisionVertexErrorGameUnits':float(maxhull),'collisionLayers':sorted(set(map(int,ids))),
                    'rgbError':maxrgb}
        os.chdir(old)
    # The actual assembled exported platform streams preserve grade and
    # native seam continuity. Add no source geometry, rely on decoded NIFs.
    seams={}
    for n,m in zip(('near','mid','collision'),[np.concatenate(native_by_level[0]),np.concatenate(native_by_level[1]),np.concatenate(hull_world)]):
        pts=np.array([(x,y+d,.32) for y in (6.1,)
                       for x in np.linspace(.74,2.68,81) for d in np.linspace(-.014,.014,57)]+
                     [(d,4.575+y,.32) for d in np.linspace(-.014,.014,57) for y in np.linspace(-.58,.58,81)])
        z=cast(m,pts,[0,0,-1]);ok=np.isfinite(z)
        print(n,'missing',int((~ok).sum()),'minfinite',float(z[ok].min()),'maxfinite',float(z[ok].max()),flush=True)
        assert ok.all() and z.min()>=-.04 and z.max()<=.06
        h=z
        seams[n]={'actualReadbackRays':len(h),'bounds_m':[float(h.min()),float(h.max())]}
        for xy in ((1.15,.48,0,1.15,11.72,0),(2.20,.48,0,2.20,11.72,0),
                   (2.20,4.575,.016,-1.25,4.575,.016),(-12.2,-.78,.016,-12.2,1.08,.016)):
            a=np.array(xy[:3]);b=np.array(xy[3:])
            assert headroom.test(m,a,b,bottom=.065,top=headroom.HEIGHT+.2) is None,(n,xy)
    return {'pieces':proof,'nativeSeams':seams,'midCollisionPolicy':'native lod object contains none; source mid hull checked separately'}
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True);parser.add_argument('--writer',type=Path,required=True)
    a=parser.parse_args();proof=proof(a.out/'native',a.writer)
    (a.out/'native.json').write_text(json.dumps(proof,indent=1)+'\n')

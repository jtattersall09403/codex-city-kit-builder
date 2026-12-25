"""Export actual weathered bridge and joined platform pieces; read native NIFs.
No runtime/deployment. Node names/bounds from detached physical coupon.
"""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from math import cos,sin
import argparse,json,os
import numpy as np
from stilt_join_review import *
import export,packcheck
from uvpack import area2
from scipy.spatial import cKDTree

def proof(out,writer):
    out.mkdir(parents=True,exist_ok=True)
    lib,rows,s=fixture()
    keys=[k for k in lib if k.startswith(('ReedStilt','ReedShore'))]
    native_rows=[r for r in rows if r[0] in keys]
    proof={};native_by_level=[[],[]];hull_world=[];bykey={r[0]:r for r in native_rows}
    with TemporaryDirectory() as temp:
        d=Path(temp)
        roomkit.bake(d,lib,native_rows,META,interior=False)
        model=roomkit.read(d/'atlas/city.json')
        buffers=[np.memmap(d/'atlas'/f'city{lev}.bin','<f4','r').reshape(-1,8) for lev in (0,1)]
        old=Path.cwd();export.out=out.resolve();export.writer=writer.resolve();out=export.out
        os.chdir(d);export.model_data.cache_clear();export.source.cache_clear();export.local_bounds.cache_clear()
        for k in keys:
            proof[k]={}
            r=bykey[k];M=np.diag(r[6:9])@frame(r[4]).T;p=np.asarray(r[1:4])
            for lev in (0,1):
                rec=export.bake(k,np.ones(3),lev,'reed')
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
                    want=export.vertex_rgb(k,mat,q,'reed').astype('i')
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
        pts=np.array([(x,y+d,.32) for y in (0,.8,7.3,13.8,20.3,26.8)
                       for x in np.linspace(.93,1.98,51) for d in np.linspace(-.012,.012,25)]+
                     [(edge+x,-3.62+y,.32) for edge in (-6.,0.) for x in np.linspace(-.012,.012,25) for y in np.linspace(-.48,.48,31)])
        h=cast(m,pts,[0,0,-1]);print(n,'missing',int((~np.isfinite(h)).sum()),'minfinite',float(h[np.isfinite(h)].min()),'maxfinite',float(h[np.isfinite(h)].max()),'bad points',pts[(~np.isfinite(h)) | (h<-.030)][:20],flush=True);assert np.isfinite(h).all();assert h.min()>=-.030 and h.max()<=.05
        seams[n]={'actualReadbackRays':len(h),'bounds_m':[float(h.min()),float(h.max())]}
    return {'pieces':proof,'nativeSeams':seams,'midCollisionPolicy':'native lod object contains none; source mid hull checked separately'}
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True);parser.add_argument('--writer',type=Path,required=True)
    a=parser.parse_args();proof=proof(a.out/'native',a.writer)
    (a.out/'native.json').write_text(json.dumps(proof,indent=1)+'\n')

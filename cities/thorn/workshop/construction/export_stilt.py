"""Native SSE export/readback of two fitted detached waterfront variants."""
import sys
from pathlib import Path
from functools import partial
from tempfile import TemporaryDirectory
from hashlib import sha256
import json,argparse,os
import numpy as np
from reed_stilt_review import CASES,fixture,REPO,META
import roomkit,export,packcheck,finish
from uvpack import area2
from test_reed_stilt import FACES,CUBE

def proof(out,writer):
    out.mkdir(parents=True,exist_ok=True)
    names=['StiltA','StiltB']
    lib={k:fixture(v)[0]['ReedStilt'] for k,v in zip(names,CASES.values())}
    result={}
    with TemporaryDirectory() as temp:
        d=Path(temp)
        roomkit.bake(d,lib,[[k,0,0,0,0,'Waterfront',1,1,1] for k in lib],META,interior=False)
        model=roomkit.read(d/'atlas/city.json')
        buffers=[np.memmap(d/'atlas'/f'city{i}.bin','<f4','r').reshape(-1,8) for i in (0,1)]
        # Weathered export uses native site-style bounds and recipe;
        # detached bundle deliberately supports clean stock only.
        old=Path.cwd();export.out=out.resolve();export.writer=writer.resolve()
        os.chdir(d);export.model_data.cache_clear();export.source.cache_clear();export.local_bounds.cache_clear()
        out=export.out
        for k in lib:
            result[k]={}
            for lev in (0,1):
                rec=export.bake(k,np.ones(3),lev,'reed')
                path=out/(rec[0]+'.nif')
                parts,hulls,ids=packcheck.decode(path)
                maxpos=maxnormal=maxuv=0.;colour_error=0.;stain={}
                for m,off,n in model['pieces'][k][str(lev)]:
                    q=buffers[lev][off//32:off//32+n];v=parts[m];assert len(v)==len(q)
                    delta=np.linalg.norm(q[:,:3]*70-v['xyz'],axis=1)
                    maxpos=max(maxpos,float(delta.max()));assert delta.max()<.003
                    a=q[:,6:].copy();a[:,1]=1-a[:,1];b=v['uv'].astype('f')
                    assert (area2(a.reshape(-1,3,2))*area2(b.reshape(-1,3,2))>0).all()
                    d0=a-b;maxuv=max(maxuv,float(abs(d0-np.rint(d0)).max()))
                    want=export.vertex_rgb(k,m,q,'reed').astype('i')
                    colour_error=max(colour_error,float(abs(want-v['rgba'][:,:3].astype('i')).max()))
                    if m=='drift':
                        stain={'belowWaterRGBMean':v['rgba'][q[:,2]<-2.45,:3].mean(0).tolist(),
                               'atDeckRGBMean':v['rgba'][q[:,2]>-.2,:3].mean(0).tolist()}
                    normal=q[:,3:6];normal=normal/np.linalg.norm(normal,axis=1,keepdims=True)
                    err=abs(normal-(v['normal']/127.5-1)).max();maxnormal=max(maxnormal,float(err))
                    assert err<.009
                expected=model['pieces'][k]['hulls'] if not lev else []
                assert len(hulls)==12*len(expected)
                # Compare exported collision positions independently of triangle
                # order, unit and rotation convention at NIF readback.
                maxhull=0.
                if expected:
                    expected_points=np.concatenate([(CUBE*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3]) for h in expected])*70
                    actual=np.asarray(hulls).reshape(-1,3)
                    from scipy.spatial import cKDTree
                    maxhull=max(cKDTree(expected_points).query(actual)[0].max(),
                                cKDTree(actual).query(expected_points)[0].max())
                    assert maxhull<.006,maxhull
                result[k][str(lev)]={'file':path.name,'sha256':sha256(path.read_bytes()).hexdigest(),
                    'renderTris':rec[3],'shapes':rec[1],'verts':rec[2],'collisionTris':rec[4],
                    'bytes':path.stat().st_size,'positionErrorGameUnits':maxpos,'normalError':maxnormal,
                    'uvRepeatError':maxuv,'collisionVertexErrorGameUnits':float(maxhull),
                    'layers':sorted(set(map(int,ids))),'stain':stain,'colourError':colour_error}
        os.chdir(old)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);a=p.parse_args()
    r=proof(a.out/'native',a.writer);(a.out/'native.json').write_text(json.dumps(r,indent=1)+'\n')
    print(r)

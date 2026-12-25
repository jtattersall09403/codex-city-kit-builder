"""Independent offline SSE check, adapted from workshop read_furniture.py."""
from contextlib import chdir
from pathlib import Path
from hashlib import sha256
from itertools import product
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
from uvpack import area2
import export,packcheck
def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def span(a):
    a=np.asarray(a)
    a=a[np.isfinite(a)]
    return [float(a.min()),float(a.max())] if len(a) else None


def bounds(t):
    p=np.concatenate(t) if isinstance(t,list) else t
    return [p.min((0,1)).tolist(),p.max((0,1)).tolist()]


def cast(t,xy,h):
    """All vertical triangle intersections above and below h in float64."""
    lo,hi=xy.min(0),xy.max(0)
    use=((t[:,:,:2].max(1)>=lo)&(t[:,:,:2].min(1)<=hi)).all(1)
    a,b,c=t[use].transpose(1,0,2)
    e,f=b-a,c-a
    det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
    valid=abs(det)>1.e-14
    a,e,f,det=(x[valid] for x in (a,e,f,det))
    below=np.full(len(xy),-np.inf)
    above=np.full(len(xy),np.inf)
    for i in range(0,len(xy),64):
        select=slice(i,i+64)
        x=xy[select,0,None]-a[:,0]
        y=xy[select,1,None]-a[:,1]
        u=(x*f[:,1]-y*f[:,0])/det
        v=(y*e[:,0]-x*e[:,1])/det
        z=a[:,2]+u*e[:,2]+v*f[:,2]
        ok=(u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1.00000001)
        below[select]=np.max(z,axis=1,where=ok&(z<=h),initial=-np.inf)
        above[select]=np.min(z,axis=1,where=ok&(z>h),initial=np.inf)
    return below,above


def hull_distance(info,collision):
    assert len(collision)==12*len(info['hulls'])
    if not len(collision):return None
    signs=np.array(list(product((-.5,.5),repeat=3)))
    controls=np.concatenate([np.array(h[:3])+(signs*h[3:6])@np.reshape(h[6:],(3,3)).T for h in info['hulls']])
    actual=collision.reshape(-1,3)
    a=cKDTree(actual).query(controls)[0].max()
    b=cKDTree(controls).query(actual)[0].max()
    return float(max(a,b)*1000)


def read_cut(key,lod,info,raw,meshes,preset):
    result=export.bake(key,np.ones(3),lod,preset)
    path=meshes/(result[0]+'.nif')
    contents,c,layers=packcheck.decode(path)
    assert set(contents)=={m for m,_,_ in info[str(lod)]}
    rows={}
    for m,i,n in info[str(lod)]:
        source=raw[i//32:i//32+n]
        native=contents[m]
        assert n==len(native)
        uv=source[:,6:].copy()
        uv[:,1]=1-uv[:,1]
        delta=uv-native['uv'].astype(float)
        xyz=abs(70*source[:,:3]-native['xyz']).max()
        normals=source[:,3:6]/np.linalg.norm(source[:,3:6],axis=1,keepdims=True)
        err=abs(normals-(native['normal']/127.5-1)).max()
        uv_error=abs(delta-np.rint(delta)).max()
        turns=area2(uv.reshape(-1,3,2))*area2(native['uv'].astype(float).reshape(-1,3,2))
        assert xyz<.002 and err<.009 and uv_error<.008 and np.all(turns>0),(key,lod,m,xyz,err,uv_error,(turns<=0).sum())
        colour=export.vertex_rgb(key,m,source,preset)
        assert np.array_equal(native['rgba'][:,:3],colour)
        rows[m]=dict(triangles=n//3,cornerErrorUnits=float(xyz),normalError=float(err),
                     uvRepeatError=float(uv_error),coloursEqual=True)
    t={m:v['xyz'].reshape(-1,3,3).astype(float)/70 for m,v in contents.items()}
    collision=c.astype(float)/70
    if lod:
        assert not len(collision)
        error=None
    else:
        error=hull_distance(info,collision)
        assert error is None or error<.01,(key,error)
    angles=sorted(set(map(int,layers)))
    assert all(layer==1 for layer in angles),(key,angles)
    record=dict(mesh=path.name,sha256=digest(path),bytes=path.stat().st_size,shapes=result[1],
                vertices=result[2],triangles=result[3],materials=rows,
                collisionTriangles=len(collision),layers=angles,hullCornerMaxErrorMM=error)
    return record,t,collision



def audit(atlas,dest):
    dest.mkdir(parents=True,exist_ok=True)
    export.out=dest
    for function in [export.source,export.local_bounds,export.model_data]:
        function.cache_clear()
    model=json.loads((atlas/'city.json').read_bytes())
    data=dict(inputs={k:digest(atlas/k) for k in ['city.json','city0.bin','city1.bin']},pieces={})
    with chdir(atlas.parent):
        raw=[np.memmap(atlas/f'city{i}.bin',mode='r',dtype='<f4').reshape(-1,8) for i in (0,1)]
        for key,info in model['pieces'].items():
            if key.startswith(('Dres','Platform','Stand')):continue
            preset=next((name for prefix,name in [('Blade','dres'),('Reed','reed'),('Portal','street')] if key.startswith(prefix)), 'interior')
            r=data['pieces'][key]=dict(preset=preset,hulls=len(info['hulls']),sockets=info['sockets'],native={})
            for level in [0,1]:
                rec,mats,col=read_cut(key,level,info,raw[level],dest,preset)
                r['native'][str(level)]=rec
                triangles=np.concatenate(list(mats.values()))
                rec['boundsM']=bounds(triangles)
                assert rec['triangles']==len(triangles)
                print(key,level,rec['shapes'],rec['triangles'],len(col),flush=True)
    return data

if __name__=='__main__':
    assert __debug__ and len(sys.argv)==5
    dest=Path(sys.argv[-1]).resolve()
    receipt=dict(script=digest(__file__),writer=digest(export.writer),soil=digest(os.environ['SOIL_PLAN']),modules={m.__name__:digest(m.__file__) for m in [export,packcheck]},rigs={})
    for path in map(Path,sys.argv[1:4]):
        name=path.parent.name
        receipt['rigs'][name]=audit(path.resolve(),dest/name)
        (dest/'readback.json').write_text(json.dumps(receipt,allow_nan=False,indent=1)+'\n')

"""Trace pixels in a district render back to actual packed triangles in the complete city."""
import argparse,json,math
from pathlib import Path
import numpy as np
from fabric import frame

def rays(pose,xy,size):
    width,height=size
    p,t,l=pose
    def unit(d):
        length=np.linalg.norm(d,axis=-1,keepdims=True)
        if np.any(length<=1.e-12):raise ValueError('Degenerate direction')
        return d/length
    if not width>=height>0 or not l:raise ValueError('Supply the original landscape render size and lens')
    xy=np.asarray(xy,dtype=float).reshape(-1,2)
    if not len(xy) or not np.isfinite(xy).all() or (xy<0).any() or (xy>=size).any():raise ValueError('Invalid image coordinate')
    forward=unit(np.subtract(t,p))
    right=unit(np.cross(forward,[0,0,1])) if np.linalg.norm(forward[:2])>1e-8 else np.array([1.,0.,0.])
    up=unit(np.cross(right,forward))
    shift=((xy+.5-np.array(size)*.5)*[1.,-1.])@np.stack([right,up])/width
    if l<0:return p-shift*l,np.broadcast_to(forward,shift.shape)
    return np.broadcast_to(p,shift.shape),unit(forward+shift*36./l)

def first(tri,origin,direction,near=.035):
    e=tri[:,1]-tri[:,0]
    v=tri[:,2]-tri[:,0]
    n=np.cross(direction,v)
    det=np.einsum('ij,ij->i',e,n)
    ok=abs(det)>1.e-11
    inv=np.divide(1.,det,where=ok,out=np.zeros_like(det))
    a=origin-tri[:,0]
    b=np.cross(a,e)
    x=inv*np.einsum('ij,ij->i',a,n)
    y=inv*(b@direction)
    d=inv*np.einsum('ij,ij->i',b,v)
    ok&=(x>=-1e-8)&(y>=-1e-8)&(x+y<=1.00000001)&(d>=near)
    if not ok.any():return None
    j=int(np.argmin(np.where(ok,d,np.inf)))
    return float(d[j]),j,bool(det[j]<0)

def trace(atlas,pose,xy,size,level=0,skip=()):
    city=json.loads((atlas/'city.json').read_bytes())
    buf=np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    p,d=rays(pose,xy,size)
    hit=[None]*len(p)
    best=np.full(len(p),4300.)
    boxes={}
    for i,(k,x,y,z,a,host,*scale) in enumerate(city['layout']):
        if i in skip:continue
        rot=frame(a)
        # Move rays into local metres. Do not normalise the transformed
        # direction, so length stays comparable under nonuniform scaling.
        u=((p-[x,y,z])@rot)/scale
        v=(d@rot)/scale
        for mat,offset,n in city['pieces'][k][str(level)]:
            if not n:continue
            data=buf[offset//32:offset//32+n,:3]
            if offset not in boxes:boxes[offset]=np.stack([data.min(0),data.max(0)])
            box=boxes[offset]
            t=(box[:,None]-u)/np.where(abs(v)<1e-13,1e-13,v)
            lo=np.maximum(t.min(0).max(1),.035)
            hi=np.minimum(t.max(0).min(1),best)
            for j in np.flatnonzero(lo<=hi+1e-6):
                info=first(data.reshape(-1,3,3).astype(float),u[j],v[j])
                if info is None or info[0]>=best[j]:continue
                best[j],tri,back=info
                hit[j]=dict(ordinal=i,piece=k,host=host,material=mat,groupOffset=offset,
                            triangle=tri,backface=back,distance=best[j],xyz=(p[j]+d[j]*best[j]).tolist())
    return [dict(pixel=list(sample),hit=result) for sample,result in zip(xy,hit)]

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('view')
    cli.add_argument('--poses',type=Path,default=Path('survey/views.json'))
    cli.add_argument('--atlas',type=Path,default=Path('atlas'))
    cli.add_argument('--size',nargs=2,type=int,required=True)
    cli.add_argument('--pixel',nargs=2,type=int,action='append',required=True)
    cli.add_argument('--skip',type=int,action='append',default=[])
    cli.add_argument('--level',type=int,choices=[0,1],default=0)
    args=cli.parse_args()
    view=json.loads(args.poses.read_bytes())[args.view]
    print(json.dumps(trace(args.atlas,view,args.pixel,args.size,args.level,args.skip),indent=2))

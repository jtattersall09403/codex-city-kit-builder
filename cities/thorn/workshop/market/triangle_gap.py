"""Exact closest-feature distance for pairs within a bounded AABB search."""
import numpy as np
def point_seg(p,a,b):
    v=b-a
    t=np.divide(((p-a)*v).sum(-1),(v*v).sum(-1),out=np.zeros(len(p)),where=(v*v).sum(-1)>1e-20)
    return np.linalg.norm(p-(a+np.clip(t,0,1)[:,None]*v),axis=-1)
def point_tri(p,t):
    a,b,c=t.transpose(1,0,2)
    u=b-a;v=c-a;n=np.cross(u,v)
    den=(n*n).sum(-1)
    d=np.divide(((p-a)*n).sum(-1),den,out=np.zeros(len(p)),where=den>1e-20)
    proj=p-d[:,None]*n
    ba=proj-a;cb=proj-b;ac=proj-c
    inside=((np.cross(u,ba)*n).sum(-1)>=-1e-10)&((np.cross(c-b,cb)*n).sum(-1)>=-1e-10)&((np.cross(a-c,ac)*n).sum(-1)>=-1e-10)&(den>1e-20)
    return np.where(inside,abs(d)*np.sqrt(den),np.minimum.reduce([point_seg(p,a,b),point_seg(p,b,c),point_seg(p,c,a)]))
def seg_seg(a,b,c,d):
    m=b-a;n=d-c;w=a-c
    mm=(m*m).sum(-1);nn=(n*n).sum(-1);mn=(m*n).sum(-1);mw=(m*w).sum(-1);nw=(n*w).sum(-1)
    den=mm*nn-mn*mn
    safe=den>1e-19
    t=np.divide(mn*nw-nn*mw,den,out=np.zeros(len(a)),where=safe)
    s=np.divide(mm*nw-mn*mw,den,out=np.zeros(len(a)),where=safe)
    inside=safe&(t>=0)&(t<=1)&(s>=0)&(s<=1)
    interior=np.linalg.norm(w+t[:,None]*m-s[:,None]*n,axis=1)
    return np.where(inside,interior,np.minimum.reduce([point_seg(a,c,d),point_seg(b,c,d),point_seg(c,a,b),point_seg(d,a,b)]))
def closest(a,b,limit=.2):
    a=np.asarray(a,float);b=np.asarray(b,float)
    if not len(a) or not len(b):return dict(atLeast_m=limit,min_m=None,pairs=0)
    blo,bhi=b.min(1),b.max(1);minimum=limit;count=0
    for i in range(0,len(a),128):
        t=a[i:i+128];lo,hi=t.min(1),t.max(1)
        gap=np.maximum(lo[:,None]-bhi[None,:],0)+np.maximum(blo[None,:]-hi[:,None],0)
        j,k=np.where((gap**2).sum(2)<=minimum**2)
        if not len(j):continue
        x=t[j];y=b[k]
        # A nonintersecting pair's nearest point lies at a vertex/face or two edges.
        # Caller must independently test actual triangle interception first.
        dists=[point_tri(x[:,s],y) for s in range(3)]+[point_tri(y[:,s],x) for s in range(3)]
        dists.extend(seg_seg(x[:,s],x[:,(s+1)%3],y[:,u],y[:,(u+1)%3]) for s in range(3) for u in range(3))
        minimum=float(min(minimum,np.min(dists)));count+=len(j)
    return dict(min_m=round(minimum,6) if minimum<limit else None,atLeast_m=None if minimum<limit else limit,pairs=count)
if __name__=='__main__':
    t=np.array([[[0,0,0],[1,0,0],[0,1,0]]])
    assert closest(t,t+[0,0,.07])['min_m']==.07
    assert closest(t,t+[1.05,0,0])['min_m']==.05

"""Cut long edges consistently before forming the material. Preserve UV seams at a common cut."""
import numpy as np
def split(v,limit):
 # Split the longest edge first. Neighbours converge to identical dyadic samples on shared spans.
 if not len(v):return v
 q=v.reshape(-1,3,8)
 out=[]
 for _ in range(40):
  d=q[:,:,:3]-np.roll(q[:,:,:3],-1,axis=1)
  lengths=np.einsum('ijk,ijk->ij',d,d)
  mask=lengths.max(1)>limit*limit
  out.append(q[~mask])
  if not mask.any():break
  t=q[mask];i=lengths[mask].argmax(1);j=np.arange(len(t))
  a=t[j,i];b=t[j,(i+1)%3];c=t[j,(i+2)%3]
  m=(a+b)*.5
  q=np.stack([a,m,c,m,b,c],1).reshape(-1,3,8)
  if len(q)>2000000:raise ValueError('excessive surface sampling')
 else:raise ValueError('edge subdivision stalled')
 return np.concatenate(out).reshape(-1,8)

def finish(v,angle=49):
 # Evaluate the same corner-angle-weighted normal on both sides of a continuous turn.
 # Keep hard shoulders and separations over the cutoff distinct.
 if not len(v):return
 V=v[:,:3].reshape(-1,3,3).astype('d')
 a=np.roll(V,1,axis=1)-V;b=np.roll(V,2,axis=1)-V
 weights=np.arctan2(np.linalg.norm(np.cross(a,b),axis=2),(a*b).sum(2)).ravel()
 p=v[:,:3].copy();p[p==0]=0
 ids=np.unique(p.view('V12'),return_inverse=True)[1].ravel()
 order=np.argsort(ids);counts=np.bincount(ids);starts=np.cumsum(counts)-counts
 normals=v[:,3:6].astype('d')
 cutoff=np.cos(np.deg2rad(angle))
 for n in np.unique(counts):
  if n<=1:continue
  ix=order[starts[counts==n,None]+np.arange(n)]
  N=normals[ix];W=weights[ix]
  r=((N@N.swapaxes(1,2))>cutoff)*W[:,None,:]
  avg=r@N;avg/=np.maximum(1e-12,np.linalg.norm(avg,axis=2,keepdims=True))
  keep=(avg*N).sum(2)>.67
  v[ix[keep],3:6]=avg[keep]

def lattice(v,limit):
 """A shared chain of points along every edge, with interior stations only where the face can carry them."""
 from scipy.spatial import Delaunay
 q=v.reshape(-1,3,8)
 edges=np.roll(q[:,:,:3].astype(float),-1,axis=1)-q[:,:,:3]
 lengths=np.linalg.norm(edges,axis=2)
 n=np.ceil(lengths/limit).astype(int)
 out=[q[(n<=1).all(axis=1)]]
 for i in np.flatnonzero((n>1).any(axis=1)):
  a,b,c=q[i].astype('d')
  u=b[:3]-a[:3];w=c[:3]-a[:3]
  L=lengths[i,0];x=u@w/L;y=np.linalg.norm(np.cross(u,w))/L
  h=np.array([[0,0],[L,0],[x,y]])
  s=np.roll(h,-1,axis=0)-h
  pts=[h[j]+s[j]*np.arange(n[i,j])[:,None]/n[i,j] for j in range(3)]
  j=lengths[i].argmax();r=lengths[i,j];left=h[j];right=h[(j+1)%3];tip=h[(j+2)%3]
  altitude=L*y/r
  rows=int(altitude/(limit*.86))
  for row in range(1,rows+1):
   t=row/(rows+1)
   start=left+(tip-left)*t;end=right+(tip-right)*t
   count=int(r*(1-t)/limit)
   if count>0:pts.append(start+(end-start)*((np.arange(count)+.5)/count)[:,None])
  pts=np.concatenate(pts)
  t2=pts[:,1]/y;t1=(pts[:,0]-x*t2)/L
  values=a+(b-a)*t1[:,None]+(c-a)*t2[:,None]
  tri=Delaunay(pts).simplices
  S=pts[tri];tri=tri[np.linalg.det(S[:,1:]-S[:,:1])>1.e-11]
  out.append(values[tri])
 return np.concatenate(out).reshape(-1,8).astype('f')

from functools import lru_cache
@lru_cache(None)
def sampler():
 import ctypes,hashlib,tempfile,subprocess,os
 from pathlib import Path
 src=Path(__file__).with_name('sampling.cpp')
 # Compile from local source into a private, process-owned temporary directory.
 with tempfile.TemporaryDirectory() as td:
  lib=Path(td)/'refine.so'
  subprocess.run(['g++','-shared','-fPIC','-std=c++17','-O3',str(src),'-o',str(lib)],check=True)
  fn=ctypes.CDLL(str(lib)).sample_edges
  fn.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_double,ctypes.c_double,ctypes.c_void_p,ctypes.c_longlong]
  fn.restype=ctypes.c_longlong
  return fn
def courses(v,pitch,face):
 if not len(v):return v
 assert 0<pitch<=face
 v=np.ascontiguousarray(v,dtype=np.float32)
 fn=sampler()
 args=(v.ctypes.data,len(v)//3,pitch,face)
 size=fn(*args,None,0)
 if size>12000000:raise ValueError(('split assembly into modules',len(v),size))
 out=np.empty((size,8),dtype=np.float32)
 assert fn(*args,out.ctypes.data,size)==size
 return out

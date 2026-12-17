"""Profiles formed in local stock space. Scale contact wear separately from shape.
The long axis of timber always points along grain (V), including swept stock.
"""
import math
import numpy as np
def timber(f,m,x,y,z,w,d,h,b,shift):
 # Four station extrusion. Eased arrises on sawn stock, shallow bow to the grain,
 # stronger loss on the sunward shoulder. End sections preserve the bearing planes.
 dim=[w,d,h];longest=int(np.argmax(dim));perm=[(longest+1)%3,(longest+2)%3,longest]
 W,D,L=[dim[i] for i in perm]
 r=min(.22*min(D,W),max(.0027,min(b,.009 if m=='oak' else .006)))
 n=min(7,max(2,math.ceil(L/.58)))
 phase=shift[0]*math.tau
 bow=min(.0056,L*.0033)
 wear=min(.0018,r*.32)
 rings=[]
 for j in range(n+1):
  t=j/n
  a=.5*W;b=.5*D
  crown=bow*4*t*(1-t)
  y0=crown*(math.sin(phase+1.27*t)*.48-.27)
  x0=crown*math.cos(phase+t*1.76)*.41
  ring=[]
  for q,(i,k) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
   cut=r*(1+.33*math.cos(phase+q+7.3*t))
   u=x0+i*a-i*wear*(.51+.48*math.sin(phase+2.7*q+t*9.31))
   v=y0+k*b-k*wear*(.49+.48*math.cos(phase+1.7*q+t*10.2))
   side=[(u,v-k*cut),(u-i*cut,v)]
   if i*k<0:side.reverse()
   for m1,m2 in side:
    pos=[x,y,z]
    for ax,val in zip(perm,(m1,m2,L*(t-.5))):pos[ax]+=val
    ring.append(pos)
  rings.append(ring)
 offset=0
 for i in range(8):
  width=math.dist(rings[0][i-1],rings[0][i])
  for j in range(n):
   left,right=rings[j:j+2]
   f.face(m,[left[i-1],left[i],right[i],right[i-1]],shift,[(u,v*L/n) for u,v in [(offset,j),(offset+width,j),(offset+width,j+1),(offset,j+1)]])
  offset+=width
 for a in [rings[0][::-1],rings[-1]]:
  uv=[(p[perm[0]]-[x,y,z][perm[0]],p[perm[1]]-[x,y,z][perm[1]]) for p in a]
  f.face('endgrain' if max(D,W)<.36 else m,a,(.5,.5),uv)
def curve_normals(v,angle=32):
 # Weld only normal directions across coincident edges of a continuous profile.
 # Use corner-angle weighting independent of triangle diagonals.
 ids=np.unique(v[:,:3],axis=0,return_inverse=True)[1].reshape(-1)
 pos=v[:,:3].reshape(-1,3,3).astype(float)
 u=np.roll(pos,1,axis=1)-pos;w=np.roll(pos,2,axis=1)-pos
 size=np.arctan2(np.linalg.norm(np.cross(u,w),axis=2),(u*w).sum(2)).reshape(-1)
 raw=v[:,3:6].astype(float)
 k=np.argsort(ids);out=raw.copy()
 for group in np.split(k,np.flatnonzero(np.diff(ids[k]))+1):
  if len(group)<2:continue
  n=raw[group]
  s=((n@n.T)>math.cos(math.radians(angle)))*size[group][None,:]
  avg=s@n
  out[group]=avg/np.maximum(1e-8,np.linalg.norm(avg,axis=1,keepdims=True))
 assert np.isfinite(out).all() and (np.sum(raw*out,axis=1)>.77).all()
 v[:,3:6]=out


def loft_grain(f,m,rings,shift,cap):
 # Develop a continuous UV strip on the curved board or spar. Grain follows the
 # sweep, including inclined and hull cuts. Select actual end grain for stock.
 p=np.asarray(rings,dtype=float)
 if len(p)<2 or p.shape[1]<3:return False
 axis=p.mean(1)
 section=np.linalg.norm(np.ptp(p,axis=1),axis=1).mean()
 along=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(axis,axis=0),axis=1))]
 if along[-1]<.87*section or along[-1]<.085:return False
 ends='endgrain' if section<.39 else m
 if cap:
  f.face(ends,p[0,::-1],shift)
  f.face(ends,p[-1],shift)
 arc=np.mean(np.linalg.norm(np.roll(p,1,axis=1)-p,axis=2),axis=0)
 edges=np.r_[0.,np.cumsum(arc)]
 for j,(a,b) in enumerate(zip(p,p[1:])):
  for i in range(len(a)):
   u,v=edges[i:i+2]
   lo,hi=along[j:j+2]
   poly=[a[i-1],a[i],b[i],b[i-1]]
   if min(v-u,hi-lo)<1e-6:f.face(m,poly,shift)
   else:f.face(m,poly,shift,[(u,lo),(v,lo),(v,hi),(u,hi)])
 return True

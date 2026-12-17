"""Seat cross-cuts on displaced stock before same-piece burial.

Separate endgrain shares metric stations with its stock. UVs and collision
are fixed. The game and explicitly fitted streams preserve side geometry.
Only an unfitted source cut can ease both sides at an unsafe weld.
"""
import numpy as np

def capture(unique,ids,rows):
 # All corners at a given side weld already share one output position.
 once=np.empty(len(unique),np.int32)
 once[ids.ravel()]=np.arange(len(rows),dtype=np.int32)
 return unique.astype(np.float32),rows[once,:3]

def reseat(mesh,source,*,support=None):
 from tooling import identify,smooth
 if 'endgrain' not in source or len(source)==1:return
 cap=mesh['endgrain']
 before=source['endgrain']
 sides=[v for m,v in source.items() if m!='endgrain']
 xyz,idx=identify(np.concatenate([before]+[p for p,q in sides]))
 n=len(cap);ni=idx[:n];nj=idx[n:]
 displaced=np.concatenate([q for p,q in sides])
 proposed=np.full((len(xyz),3),np.nan,'f')
 proposed[nj]=displaced
 # A seam shared by two different cuts may have no unique target.
 conflict=(proposed[nj]!=displaced).any(1)
 proposed[nj[conflict]]=np.nan
 where=np.isfinite(proposed[ni,0])
 q=cap[:,:3].copy();q[where]=proposed[ni[where]]
 def norm(v):
  t=v.astype(float).reshape(-1,3,3)
  n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
  return n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-16)
 old=norm(before)
 # Refuse a fold at all three welds of a conflicting triangle. An unresolved
 # seam cannot promote an open component to a closed burial occluder.
 for j in range(7):
  N=norm(q)
  dots=(N*old).sum(1)
  invalid=dots<.74
  if not invalid.any():break
  if support and not j and not conflict.any():
   # Both cuts met exactly before relief. A refusal on a thin cheek
   # must ease back at the same vertex on both cuts. Apply the normal
   # limit to the joint once, preserving triangles, UVs and stock order.
   from tooling import displace
   names=['endgrain',*support]
   prior=np.concatenate([before]+[source[m][0][support[m]] for m in support])
   joint=np.concatenate([mesh[m] for m in names])
   joint[:n,:3]=q
   delta=joint[:,:3].astype(float)-prior
   joint[:,:3]=prior
   displace(joint,delta,identify(prior)[1])
   pos=0
   for m in names:
    v=mesh[m]
    rows=joint[pos:pos+len(v)]
    pos+=len(v)
    if np.array_equal(v[:,:3],rows[:,:3]):continue
    v[:,:6]=rows[:,:6]
    smooth(v,52)
   achieved=(norm(cap[:,:3])*old).sum(1)
   return int(where.sum()),float(achieved.min())
  blocked=np.zeros(len(xyz),bool)
  blocked[ni.reshape(-1,3)[invalid]]=True
  q[blocked[ni]]=cap[blocked[ni],:3]
 else:return
 cap[:,:3]=q;cap[:,3:6]=N.repeat(3,axis=0)
 smooth(cap,52)
 return int((where&(q==proposed[ni]).all(1)).sum()),float(dots.min())

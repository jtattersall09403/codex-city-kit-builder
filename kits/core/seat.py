"""Seat cross-cuts on displaced stock before same-piece burial.

Only for static interior operators with separate endgrain and matching side
pitch. Positions are exact before relief. UVs, side geometry, split normals
on the stock and factory collision never depend on the new cap positions.
"""
import numpy as np

def capture(unique,ids,rows):
 # All corners at a given side weld already share one output position.
 once=np.empty(len(unique),np.int32)
 once[ids.ravel()]=np.arange(len(rows),dtype=np.int32)
 return unique.astype(np.float32),rows[once,:3]

def reseat(mesh,source):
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
  blocked=np.zeros(len(xyz),bool)
  blocked[ni.reshape(-1,3)[invalid]]=True
  q[blocked[ni]]=cap[blocked[ni],:3]
 else:return
 cap[:,:3]=q;cap[:,3:6]=N.repeat(3,axis=0)
 smooth(cap,52)
 return int((where&(q==proposed[ni]).all(1)).sum()),float(dots.min())

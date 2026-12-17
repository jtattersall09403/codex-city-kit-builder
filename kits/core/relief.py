"""Continuous local displacement before shading and LOD. One vector field for each
fabrication family so adjoining cuts sample the same movement at a shared point.
"""
import math,hashlib
import numpy as np
from collections import defaultdict
families={
 'wood':('oak','cedar','drift','endgrain'),
 'stone':('patina','freestone','splash','basalt','ivory','oldstone','flags','damp','ashlar','brick'),
 'hearth':('clay','umber','ochre','plaster'),
 'forged':('bronze','iron'),
 'fibre':('rush','leaf','moss','straw','madder','brocade','cord','lozenge')}
lookup={m:k for k,items in families.items() for m in items}
# Nominal deflections, mm, at successive scales. Not independent offsets at vertices.
params={'wood':(1.32,.81,.44,.14),'stone':(1.79,.96,.53,.23),'hearth':(1.53,1.11,.41,.19),'forged':(.46,.212,.127,.069),'fibre':(1.86,1.04,.48,.22)}
def warp(points,seed,kind):
 # Filtered nonperiodic tool runs. Compound direction and advance vary with the slower cut.
 rng=np.random.default_rng(seed)
 out=np.zeros_like(points,dtype=float)
 v=points.astype(float)
 for length,mm in zip((.69,.221,.082,.031),params[kind]):
  basis=rng.standard_normal((3,6))
  basis/=np.linalg.norm(basis,axis=0)
  basis*=rng.uniform(.743,1.32,6)*math.tau/length
  phase=rng.uniform(0,math.tau,6)
  a=(v+out*2.8)@basis+phase
  out+=.001*mm*(np.sin(a[:,:3])*.668+np.sin(a[:,3:]+np.cos(a[:,:3])*.57)*.424)
 return out
def form(key,level,mesh):
 if level or key.startswith(('Lane','Yard')) or key in ('Land','Water','Datum'):return
 for mat,v in mesh.items():
  kind=lookup.get(mat)
  if not kind or not len(v):continue
  seed=int.from_bytes(hashlib.sha256((key+'/'+kind).encode()).digest()[:4],'little')
  pos=v[:,:3].reshape(-1,3,3)
  before=pos.astype(float)
  d=warp(before.reshape(-1,3),seed,kind).reshape(pos.shape)
  # Preserve the seat at the local datum and all designated load / latch faces.
  d[:,:,2]*=np.minimum(1,abs(pos[:,:,2])/.027)
  if key in ('Leaf','Casement','Strongbox','Hatch'):d*=.53
  if key in ('GalleryBay','Knee'):d*=1.29
  pos[:]=before+d
  D=pos[:,1:].astype(float)-pos[:,:1]
  n=np.cross(D[:,0],D[:,1]);n/=np.maximum(1.e-14,np.linalg.norm(n,axis=1,keepdims=True))
  normals=v[:,3:6].reshape(-1,3,3)
  dot=(normals[:,0]*n).sum(-1)
  if np.any(dot<.65):
   # Keep two-sided sheets and thin facets aligned by reducing the entire material field.
   for strength in (.5,.25,.125,.0625):
    pos[:]=before+d*strength
    D=pos[:,1:].astype(float)-pos[:,:1]
    n=np.cross(D[:,0],D[:,1]);n/=np.maximum(1.e-14,np.linalg.norm(n,axis=1,keepdims=True))
    if np.min((normals[:,0]*n).sum(-1))>.65:break
   else:raise ValueError(('folded surface',key,mat))
  normals[:]=n[:,None,:]

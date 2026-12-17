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
lookup.update(wicker='fibre',earth='stone',wash='stone',setts='stone',quarry='forged',shadow='wood',glaze='forged',amber='forged')
# Physical surface defaults apply to raw triangular skins, lofts, poles, slabs and stock alike.
# Max chord and sampling are metres. The intact working master is regenerated per assembly.
# Paired materials sharing a cut (e.g. end and long wood) share these intervals.
lookup.update(silt='stone',glaze='glass',quarry='glass',amber='glass',moss='fibre')
params['glass']=(.32,.14,.063,.032)
params['wood']=(2.47,1.34,.69,.294)
params['stone']=(2.31,1.31,.74,.314)
params['hearth']=(2.18,1.27,.58,.266)
params['fibre']=(2.06,1.267,.64,.237)
params['forged']=(.63,.342,.166,.085)
# Crease method works in selected asset space. The master is priced and audited separately.
def density(key,kind,detail):
 import os
 target=os.getenv('MASTER','').split(',')
 if key in target or '*' in target or detail=='master' or key.startswith(('Mark','ReedSign','GuildBoard','Medallion','WallLamp')):
  return .0325,.0345
 if detail=='reach':return (.036,.059)
 if detail!='site':raise ValueError(detail)
 return dict(wood=(.123,.205),stone=(.239,.415),hearth=(.244,.388),
             fibre=(.141,.23),forged=(.081,.125),glass=(.157,.21))[kind]
def form(key,level,mesh,detail='site'):
 if key in ('Land','Water','Datum'):return
 from tooling import courses,finish
 import os
 close=key.startswith(('Mark','ReedSign','GuildBoard','Medallion','WallLamp'))
 for mat,v in mesh.items():
  if not len(v):continue
  kind=lookup[mat]
  if not level:
   pitch,span=density(key,kind,detail)
   # Use a common interval on every side of every mesh weld. Restrict the
   # dense lattice to a working master, small fittings and hand-distance tests.
   if pitch>.06:
    pitch*=2.38
    span*=2.67
    if key.startswith(('Yard','Lane')):pitch,span=.89,1.25
   v=mesh[mat]=courses(v,pitch,span)
  seed=int.from_bytes(hashlib.sha256((key+'/'+kind).encode()).digest()[:4],'little')
  pos=v[:,:3].reshape(-1,3,3)
  before=pos.astype(float)
  # Repeated positions must share displacement, even across UV seams.
  unique,ids=np.unique(before.reshape(-1,3),axis=0,return_inverse=True)
  d=warp(unique,seed,kind)[ids.ravel()].reshape(pos.shape)
  if key.startswith(('Yard','Lane')):
   d*=.73
   d[np.any(np.isclose(np.abs(before[:,:,:2]),9.5 if key.startswith('Yard') else 12),axis=2)]=0
  d[:,:,2]*=np.minimum(1,abs(pos[:,:,2])/.027)
  if key in ('Leaf','Casement','Strongbox','Hatch'):d*=.53
  if key in ('GalleryBay','Knee'):d*=1.29
  if close and kind=='forged':d*=2.18
  normals=v[:,3:6].reshape(-1,3,3)
  # Lock only problematic vertices of slivers, never suppress an entire material.
  base=np.cross(before[:,1]-before[:,0],before[:,2]-before[:,0])
  base/=np.maximum(1e-15,np.linalg.norm(base,axis=1,keepdims=True))
  ids=ids.reshape(-1,3)
  for attempt in range(13):
   pos[:]=before+d
   D=pos[:,1:].astype(float)-pos[:,:1]
   n=np.cross(D[:,0],D[:,1]);n/=np.maximum(1e-15,np.linalg.norm(n,axis=1,keepdims=True))
   wrong=(base*n).sum(1)<.74
   if not wrong.any():break
   mask=np.zeros(len(unique),bool);mask[ids[wrong]]=True
   d[mask[ids]]*=.5 if attempt<8 else 0
  else:raise ValueError(('folded surface',key,mat,wrong.sum()))
  normals[:]=n[:,None,:]
  finish(v,52 if kind in ('wood','forged') else 44)

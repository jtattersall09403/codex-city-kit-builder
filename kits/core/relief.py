"""Continuous local displacement before shading and LOD. One vector field for each
fabrication family so adjoining cuts sample the same movement at a shared point.
"""
import math,hashlib,os
import numpy as np
# Core-only tests can also run from the split kit tree.
try:
 from finish import STAINS, substrate
except ModuleNotFoundError as error:
 if error.name!='finish':raise
 import sys
 from pathlib import Path
 sys.path.append(str(Path(__file__).resolve().parents[1]/'materials'))
 from finish import STAINS, substrate
_TIMBER=('oak','cedar','drift')
WOOD=(*_TIMBER,*(m for m in STAINS if substrate(m) in _TIMBER))
from collections import defaultdict
# Displacement amplitudes in millimetres. A material without a family fails at source.
families={
 'wood':(*WOOD,'endgrain','shadow','signpaint','greyoak','greycross'),
 'stone':(*(m for m in STAINS if substrate(m)=='freestone'),'patina','freestone','splash','basalt','ivory','oldstone','flags','damp','ashlar','brick','worn','wet','earth','wash','setts','silt','courtstone'),
 'hearth':('clay','umber','ochre','plaster','dresochre','dreslime','fired','smoked','rooftile'),
 'forged':('bronze','iron','gilt'),
 'glass':('glaze','quarry','amber'),
 'fibre':('rush','thatch','leaf','moss','straw','madder','brocade','cord','lozenge','wicker')}
lookup={m:k for k,items in families.items() for m in items}
params={}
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
 if detail=='site':
  detail=os.getenv('SURFACE_DETAIL','assembly')
 if detail=='assembly':
  # Lower sampling for the full site trial. No automatic artistic acceptance.
  # Keep the authored silhouette, true curves and edge treatment in both streams.
  return dict(wood=(.243,.43),stone=(.441,.79),hearth=(.432,.74),
              fibre=(.237,.423),forged=(.141,.23),glass=(.283,.387))[kind]
 if detail!='edge':raise ValueError(detail)
 # Creases are sampled independently from the broad field. Use a dedicated
 # authoring master for a full hand-distance trial at uniform sampling.
 return .034,dict(wood=.144,stone=.209,hearth=.177,forged=.096,
                  fibre=.142,glass=.175)[kind]
def form(key,level,mesh,detail='site',*,origin=None,meta=None,seal=False,profile='source',guides=(),bed_ends=()):
 if key in ('Land','Water','Datum'):return
 from tooling import profiles,identify,smooth,displace
 import os
 close=key.startswith(('Mark','ReedSign','GuildBoard','Medallion','WallLamp'))
 # Cap and flank meet at their pre-displacement metric stations.
 # The game profile already shares the same cuts without resampling.
 stock=set(mesh).intersection(WOOD)
 fitted=seal
 seal=not level and 'endgrain' in mesh and bool(stock)
 # Drift deck stock uses a coarser edge pitch than the oak and cedar
 # rails. Assign cross-cut fans by exact vertices before resampling.
 drift_cut=None
 if seal and profile!='game' and len(stock)>1 and 'drift' in stock and density(key,'wood',detail)[0]>.036:
  caps=mesh['endgrain']
  unique,idx=identify(np.concatenate([caps[:,:3],mesh['drift'][:,:3]]))
  mask=np.zeros(len(unique),bool)
  mask[idx[len(caps):]]=True
  drift_cut=mask[idx[:len(caps)]].reshape(-1,3).sum(axis=1)>=2
 source={}
 # Retain weld keys only where a source cut may have to back off
 # together with its adjacent flank to avoid a fold.
 support={} if seal and profile!='game' and not fitted else None
 for mat,v in mesh.items():
  if not len(v):continue
  if mat in ('leafcards','ricecards'):continue  # bow and crease are built along the stem, never detach the root
  kind=lookup[mat]
  if not level and profile!='game':
   pitch,span=density(key,kind,detail)
   # On turned timber a shallow change in facet normal is a continuous
   # face, not another arris. Price smooth and hard rails independently.
   angle=2.56
   if (mat in WOOD or (seal and mat=='endgrain')) and pitch>.036:
    pitch,span=(.107,.43) if mat=='drift' or mat=='endgrain' and stock=={'drift'} else (.052,.171)
    if mat=='endgrain' and not fitted:span=.43
    angle=28.
   if mat=='endgrain' and drift_cut is not None and drift_cut.any():
    deck=np.repeat(drift_cut,3)
    v=mesh[mat]=np.concatenate([profiles(v[~deck],pitch,span,angle=angle),
                               profiles(v[deck],.107,.43,angle=angle)])
   else:v=mesh[mat]=profiles(v,pitch,span,angle=angle,ribbons=pitch<=.036)
  seed=int.from_bytes(hashlib.sha256((key+'/'+kind).encode()).digest()[:4],'little')
  pos=v[:,:3].reshape(-1,3,3)
  before=pos.astype(float)
  # Repeated positions must share displacement, even across UV seams.
  unique,ids=identify(before.reshape(-1,3))
  if seal and mat=='endgrain':source[mat]=v[:,:3].copy()
  offset=warp(unique,seed,kind)
  if not level and mat in WOOD:
   from worked import plane_strokes
   repeat=meta[substrate(mat)][0] if meta else (1.93 if mat=='drift' else .91)
   offset+=plane_strokes(v,ids.ravel(),repeat,substrate(mat))
  d=offset[ids.ravel()].reshape(pos.shape)
  if key.startswith(('Yard','Lane')):
   d*=.73
   d[np.any(np.isclose(np.abs(before[:,:,:2]),9.5 if key.startswith('Yard') else 12),axis=2)]=0
  if origin is not None and (key.startswith('Yard') or mat in ('wash','setts','basalt')):
   # Terrain chunks share one world-space field. Motion across a seam is vertical
   # only, including at the nominal 0 m grade. Keep the exact plan coordinates.
   field=warp(unique+origin,316279,kind)
   d[:,:,:2]=0
   d[:,:,2]=field[:,2][ids.ravel()].reshape(pos.shape[:2])*.791
  elif mat in WOOD or mat=='endgrain':
   # Zero height is often a floorboard face. Flattening it destroys its
   # dressing. Keep the walkable datum by limiting relief around that plane.
   mask=abs(before[:,:,2])<.006
   d[:,:,2][mask]=.0021*np.tanh(d[:,:,2][mask]/.0021)
  else:d[:,:,2]*=np.minimum(1,abs(pos[:,:,2])/.027)
  if key in ('Leaf','Casement','Strongbox','Hatch'):d*=.53
  if key in ('GalleryBay','Knee'):d*=1.29
  if close and kind=='forged':d*=2.18
  # Retain relief across the thickness while seating the entire recessed
  # end edge on the adjacent course, including any new source samples.
  for material,end,axes,half in bed_ends:
   if material!=mat:continue
   local=(before-end)@axes
   on_edge=(abs(local[:,:,0])<=half+1e-5)&(abs(local[:,:,1])<1e-5)&(abs(local[:,:,2])<1e-5)
   up=axes[:,2]
   d[on_edge]-=(d[on_edge]@up)[:,None]*up
  displace(v,d,ids)
  smooth(v,52 if kind in ('wood','forged') else 44,ids)
  for guide in guides:guide(mat,before,v)
  if seal and mat in WOOD:
   from seat import capture
   source[mat]=capture(unique,ids,v)
   if support is not None:support[mat]=ids
 if seal:
  from seat import reseat
  reseat(mesh,source,support=support)

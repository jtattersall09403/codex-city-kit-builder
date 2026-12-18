"""Identify the exposed paving in each named zone from the near render stream."""
from collections import defaultdict
from pathlib import Path
import numpy as np
import shapely as sh
from scipy.spatial import cKDTree
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

PITCH=.25
EYE=1.4
DROP=1.35

def samples(zone,pitch):
 poly=sh.geometry.shape(zone['geometry'])
 sh.prepare(poly)
 x,y,z=zone['centre']
 arrival=sh.Point(x,y)
 if not poly.covers(arrival) and (not zone.get('arrivalOnStreet') or poly.distance(arrival)>.436):
  raise ValueError(('unexpected off-zone arrival',zone['name']))
 lo,bt,hi,top=poly.bounds
 xs,ys=np.meshgrid(np.arange(lo+pitch*.5,hi,pitch),np.arange(bt+pitch*.5,top,pitch))
 inside=sh.contains_xy(poly,xs,ys)
 # The adjacent street approach is explicit. Do not inflate the polygon
 # or borrow a neighbour's exposed face for an occluded courtyard.
 xy=np.column_stack((np.r_[x,xs[inside]],np.r_[y,ys[inside]]))
 return np.column_stack((xy,np.full(len(xy),z)))

def positions(src,part):
 # Stream one local piece, even when the assembly instances it hundreds of times.
 count=sum(n for _,_,n in part['0'])
 xyz=np.empty((count,3),dtype='f')
 i=0
 for _,offset,n in part['0']:
  src.seek(offset)
  xyz[i:i+n]=np.fromfile(src,dtype='<f4',count=n*8).reshape(-1,8)[:,:3]
  i+=n
 return xyz.reshape(-1,3,3)

def trace(scene,path,points):
 bykey=defaultdict(list)
 for i,row in enumerate(scene['layout']):bykey[row[0]].append(i)
 spatial=cKDTree(points[:,:2])
 # A streaming build can supply exact local triangles per key.
 from contextlib import nullcontext
 with (nullcontext(path) if callable(path) else Path(path).open('rb')) as src:
  for key,ids in bykey.items():
   tri=src(key) if callable(src) else positions(src,scene['pieces'][key])
   if not len(tri):continue
   lo=tri.reshape(-1,3).min(0);hi=tri.reshape(-1,3).max(0)
   mid=(lo+hi)*.5
   rtc=mesh=None
   for placement in ids:
    _,x,y,z,a,_,sx,sy,sz=scene['layout'][placement]
    c,s=np.cos(a),np.sin(a)
    center=[x+mid[0]*sx*c-mid[1]*sy*s,y+mid[0]*sx*s+mid[1]*sy*c]
    radius=np.linalg.norm((hi[:2]-lo[:2])*[sx,sy])*.5+.0001
    indices=np.asarray(spatial.query_ball_point(center,radius),dtype=int)
    if not len(indices):continue
    v=points[indices]-[x,y,z]
    # Transform the down ray into mesh coordinates. Account for scaling
    # both in ray length and in the normal used to reject vertical faces.
    origins=np.column_stack(((c*v[:,0]+s*v[:,1])/sx,(c*v[:,1]-s*v[:,0])/sy,(v[:,2]+EYE)/sz))
    ok=((origins>=lo-.0001)&(origins<=hi+[.0001,.0001,(EYE+DROP)/sz])).all(1)
    if not ok.any():continue
    if rtc is None:
     rtc=EmbreeScene();mesh=TriangleMesh(rtc,tri)
    rays=np.zeros((ok.sum(),3),dtype='f');rays[:,2]=-1
    h=rtc.run(origins[ok].astype('f'),rays,output=1)
    take=(h['geomID']>=0)&(h['tfar']*sz<=EYE+DROP)
    if not take.any():continue
    normals=h['Ng'][take]/[sx,sy,sz]
    slope=normals[:,2]/np.maximum(1.e-15,np.linalg.norm(normals,axis=1))
    hit=indices[ok][take]
    yield placement,hit,points[hit,2]+EYE-h['tfar'][take].astype(float)*sz,slope

def gather(scene,path,zones,pitch=PITCH):
 blocks=[samples(z,pitch) for z in zones]
 points=np.vstack(blocks)
 accum=list(trace(scene,path,points))
 top=np.full(len(points),-np.inf)
 ids=np.full(len(points),-1,dtype=int)
 slopes=np.zeros(len(points))
 for placement,hit,z,slope in accum:
  higher=(z>top[hit])|((z==top[hit])&(placement<ids[hit]))
  k=hit[higher]
  top[k]=z[higher]
  slopes[k]=slope[higher]
  ids[k]=placement
 return blocks,points,accum,top,ids,slopes

# These are actual walking and edging assemblies. A fixture, column or
# wall can hide a pavement, but its upward facing trim cannot claim a yard.
SUPPORT={'Apron','Compass','Border','Petal','Plinth','Pronaos','RimWalk',
         'RimLanding','WatchFoot','Terrace','Stair','Grate','Tread','Bank'}
STEP=32/70  # The exterior route probe's climb allowance in metres.
SLOPE=2**-.5

def owner(key,zone):
 if zone['kind']=='arena':return key=='Arena'
 return key in zone['keys'] or key in SUPPORT or key.startswith(('Yard','Lane','DoorFlags','RimLink','Stoop'))

def layer(layout,placement,points,indices,z,origin):
 key,_,_,base,*_=layout[placement]
 xy=points[indices,:2]
 d=np.linalg.norm(xy-origin[:2],axis=1)
 i=d.argmin()
 return dict(placement=placement,key=key,baseZ=base,hits=len(indices),
             low=float(z.min()),high=float(z.max()),nearest=[*xy[i].tolist(),float(z[i])],
             distance=float(d[i]))

def survey(scene,zones,revision,path='atlas/city0.bin',pitch=PITCH):
 """Sample exposed surfaces, retaining the displaced layers separately.

 Each placement may be exposed on one part of the polygon and buried on
 another. Counts are probes, not estimates of exact square metres.
 """
 if not 0<pitch:raise ValueError('invalid sample pitch')
 if not zones:return dict(revision=revision,pitch=pitch,zones=[])
 layout=scene['layout']
 blocks,points,hits,top,ids,slopes=gather(scene,path,zones,pitch)
 ends=np.cumsum([len(b) for b in blocks])
 below=[[] for _ in zones]
 for placement,hit,z,slope in hits:
  # The nearest face in each other potential supporting placement. These
  # are diagnostics and may never make a blocked subject pass inspection.
  mask=(ids[hit]!=placement)&(slope>=SLOPE)
  if not mask.any():continue
  zone_ids=np.searchsorted(ends,hit,side='right')
  for j in np.unique(zone_ids[mask]):
   spec=zones[j]
   key=layout[placement][0]
   if key not in spec['keys'] and not owner(key,spec) and key!='Land':continue
   keep=mask&(zone_ids==j)
   below[j].append(layer(layout,placement,points,hit[keep],z[keep],spec['centre']))
 reports=[]
 for j,(end,block,zone) in enumerate(zip(ends,blocks,zones)):
  start=end-len(block)
  # Never tunnel through foreground geometry. First establish the nearest
  # hit across all pieces. Only then test normal, intended level and role.
  indices=np.arange(start,end)
  valid=(slopes[indices]>=SLOPE)&(np.abs(top[indices]-block[:,2])<=STEP)
  rows=[]
  for placement in np.unique(ids[indices[valid]]).tolist():
   if placement<0 or not owner(layout[placement][0],zone):continue
   idx=indices[valid&(ids[indices]==placement)]
   rows.append(layer(layout,placement,points,idx,top[idx],zone['centre']))
  if not rows:
   raise ValueError(('no exposed pavement at intended grade',zone['name'],zone['centre']))
  nearest=min(rows,key=lambda r:(r['distance'],r['placement']))
  arrival=nearest['nearest']
  offset=nearest['distance']
  if offset>.436:
   raise ValueError(('no exposed pavement at this arrival',zone['name'],offset))
  reports.append(dict(name=zone['name'],centre=zone['centre'],
      arrival=arrival,arrivalPlacement=nearest['placement'],
      arrivalOnStreet=bool(offset==0 and zone.get('arrivalOnStreet')),
      probes=len(indices),exposed=sum(row['hits'] for row in rows),
      owners=[r['placement'] for r in rows],
      low=min(r['low'] for r in rows),high=max(r['high'] for r in rows),
      top=rows,foundations=sorted(below[j],key=lambda r:r['placement'])))
 return dict(revision=revision,pitch=pitch,originAbove=EYE,levelTolerance=STEP,
             minimumNormalZ=SLOPE,maxDepthBelow=DROP,zones=reports)

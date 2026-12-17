"""Plan inspection stations with ray tests on actual assembled triangles. No evaluation of visual quality."""
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import numpy as np, json, math, hashlib
from pathlib import Path
from fabric import frame
def field(nx):
 yy,xx=np.indices((nx*3//4,nx))
 return np.stack([((xx+.5)/nx-.5)*36,(.5-(yy+.5)/(nx*3//4))*27],-1).reshape(-1,2)
def unit(v):
 return v/np.maximum(.000001,np.linalg.norm(v,axis=-1,keepdims=True))
class District:
 def __init__(self):
  scene=json.loads(Path('atlas/city.json').read_text())
  buf=np.memmap('atlas/city0.bin','<f4','r').reshape(-1,8)
  self.scene=scene;self.buf=buf
  lib={k:np.concatenate([buf[j//32:j//32+n,:3] for m,j,n in d['0']]).reshape(-1,3,3) for k,d in scene['pieces'].items() if d['0']}
  self.rtc=EmbreeScene();self.names=[];self.bounds=[];self.data=[]
  for i,(k,x,y,z,a,g,u,v,w) in enumerate(scene['layout']):
   b=(lib[k]*[u,v,w])@frame(a).T+[x,y,z]
   self.bounds.append([b.min((0,1)),b.max((0,1))])
   self.data.append(TriangleMesh(self.rtc,np.ascontiguousarray(b,dtype='f')))
   self.names.append((k,g))
  self.bounds=np.array(self.bounds)
 def test(self,poses,ids,grid):
  p,t,l=[np.array(x,dtype=float) for x in zip(*poses)]
  fwd=unit(t-p);right=unit(np.cross(fwd,[0,0,1]))
  right[np.abs(fwd[:,2])>.999999]=[1,0,0]
  up=unit(np.cross(right,fwd));offset=np.einsum('ij,bjk->bik',grid,np.stack([right,up],axis=1))
  d=unit(fwd[:,None]+offset/np.maximum(1,l[:,None,None]))
  ortho=l<0;d[ortho]=fwd[ortho,None]
  a=np.broadcast_to(p[:,None],d.shape).copy()
  a[ortho]+=offset[ortho]*(-l[ortho,None,None]/36)
  r=self.rtc.run(a.reshape(-1,3).astype('f'),d.reshape(-1,3).astype('f'),output=1)
  far=r['tfar'].reshape(len(p),-1);g=r['geomID'].reshape(len(p),-1)
  bad=((r['Ng']*d.reshape(-1,3)).sum(-1)>0).reshape(len(p),-1)
  hits=np.isin(g,ids) if len(ids) else (g>=0)
  near=np.mean(far<.40,axis=1)
  back=np.mean(bad,axis=1)
  pct=np.mean(hits,axis=1)
  centre=np.mean(hits[:,np.linalg.norm(grid,axis=1)<5],axis=1)
  q=pct+.24*centre-1.65*near-.5*back
  return q,np.stack([pct,centre,near,back],axis=1)
def candidates(pose,box,role,kind):
 p,t,f=pose;p=np.array(p);t=np.array(t);yield pose
 # Keep each role on its own side and vary distance. Include a grazing inspection of edges.
 if role not in ['Edge','Front','Return','Block']:return
 b0,b1=box;centre=(b0+b1)*.5
 if kind in ['building','vessel','assembly','open space']:centre=t
 t=centre.copy()
 if role=='Edge':t[2]=np.clip(p[2]-.24,b0[2]+.04,b1[2]-.04)
 if role=='Front':t[2]=np.clip(t[2],p[2]-.5,p[2]+4)
 if role=='Return':t[2]=np.clip(t[2],b0[2]+.16,b1[2]-.09)
 if kind in ['Ropewalk','Walk','Turn','Landing','Bank','Tread','Viaduct','Causeway','StairSeat','Grate']:t[2]=b1[2]-.1
 axis=unit((p-np.array(pose[1]))[:2])
 for a in (0,-.53,.53,-1.02,1.02):
  for scale in (1,.63,1.43):
   d={'Edge':2,'Front':8,'Return':7,'Block':30}[role]*scale
   eye=t.copy();eye[:2]+=(frame(a)[:2,:2]@axis)*d
   eye[2]=p[2] if role!='Block' else t[2]+.42*d
   yield [eye.tolist(),t.tolist(),f]
def concern(m,ids):
 pct,c,near,back=map(float,m)
 tol=[]
 if near>.14:tol.append('near occlusion')
 if back>.28:tol.append('reverse faces')
 if ids and (pct==0 or c==0 and pct<.015):tol.append('little visible subject')
 if not ids and pct<.15:tol.append('little geometry')
 return tol
def retry(D,pose,ids,role,lg,kind):
 # Collisions with adjacent houses require a closer eye. An inaccessible rear wall
 # is shown at a grazing angle, including the seam with its backing.
 eye,t,f=pose
 if kind=='open space':return None
 if not ids or role not in ['Edge','Front','Return','Block']:
  choices=[[np.add(t,np.subtract(eye,t)*s).tolist(),t,max(f*s,16)] for s in [.92,.84,.74,.61,.54,.43]]
 else:
  box=D.bounds[ids[0]]
  target=box.mean(0)
  if kind in ['assembly','vessel']:target[2]=box[1,2]-.21
  if kind in ['Grate','Hatch','Petal']:target[2]=box[1,2]
  if kind=='Terrace':target[2]=box[1,2]-1.51
  # Fit a telephoto only to the detail. Preserve the distance of the corresponding context test.
  choices=[]
  ref=unit(np.subtract(eye,t)[:2])
  for a in [0,.43,-.43,1.08,-1.08,1.53,-1.53,2.23,-2.23,2.83,-2.83,math.pi]:
   for h in [.15,.51,-.23]:
    vec=frame(a)[:2,:2]@ref
    for d in {'Edge':[2,1.42],'Front':[8,5.66],'Block':[30,21.5],'Return':[4,2.63]}[role]:
     focal=min(165,max(f,round(36*d/max(np.linalg.norm(box[1]-box[0])*1.78,d*.29))))
     choices.append([(target+np.array([*vec,h])*d).tolist(),target.tolist(),focal])
 score,_=D.test(choices,ids,field(16))
 for i in np.argsort(-score)[:7]:
  ch=choices[i];_,q=D.test([ch],ids,lg)
  if not concern(q[0],ids):return ch,q[0]
 return None

def surfaces(D,ids,target):
 # Sample packed triangle interiors, including broad faces and fine trim.
 # Read only these placements from the existing memory map.
 points=[]
 def gap(i):
  lo,hi=D.bounds[i]
  return np.linalg.norm(np.maximum(0,np.maximum(lo-target,target-hi)))
 for i in sorted(ids,key=gap)[:6]:
  key,x,y,z,a,_,u,v,w=D.scene['layout'][i]
  for _,offset,n in D.scene['pieces'][key]['0']:
   triangles=D.buf[offset//32:offset//32+n].reshape(-1,3,8)[:,:,:3]
   if not len(triangles):continue
   sample=triangles[np.linspace(0,len(triangles)-1,min(1800,len(triangles)),dtype=int)]
   area=np.linalg.norm(np.cross(sample[:,1]-sample[:,0],sample[:,2]-sample[:,0]),axis=1)
   total=area.cumsum(dtype=float)
   if total[-1]<=0:continue
   picks=np.searchsorted(total,(np.arange(36)+.5)*total[-1]/36)
   pts=sample[np.unique(picks)].mean(1)*[u,v,w]@frame(a).T+[x,y,z]
   points.extend(pts)
 return points

def paving(D,ids,point,zone,surface):
 # Paving pieces span many courts. A valid probe must land in the intended
 # polygon and on a real visible yard face at the local street level.
 if not zone or not zone.get('geometry'):return []
 from shapely import contains_xy
 from shapely.geometry import shape
 poly=shape(zone['geometry'])
 i=np.arange(1200);a=i*2.39996323;r=np.sqrt(i/len(i))*min(10,max(3,np.sqrt(poly.area)*.91))
 x=point[0]+np.cos(a)*r;y=point[1]+np.sin(a)*r
 mask=contains_xy(poly,x,y)
 probes=np.column_stack((x[mask],y[mask]))
 # A declared arrival on its street may lie just outside the clipped yard.
 # Only the measured point itself is eligible, never a widened polygon.
 if surface.get('arrival') is not None:probes=np.vstack((surface['arrival'][:2],probes))
 if not len(probes):return []
 origin=np.column_stack((probes,np.full(len(probes),point[2]+1.4)))
 rays=np.tile([0.,0.,-1.],(len(origin),1))
 h=D.rtc.run(origin.astype('f'),rays.astype('f'),output=1)
 good=np.isin(h['geomID'],ids)&(h['Ng'][:,2]>0)&(np.abs(h['tfar']-1.4)<1.35)
 if 'low' in surface and 'high' in surface:
  z=origin[:,2]-h['tfar']
  good&=(z>=surface['low']-.002)&(z<=surface['high']+.002)
 return origin[good]+rays[good]*h['tfar'][good,None]

def fallback(D,pose,ids,role,item,lg,zones):
 # No changes to threshold cameras or unrelated named scenes.
 if role.startswith('Threshold'):return None
 eye,aim,f=pose
 eye=np.asarray(eye,float);aim=np.asarray(aim,float)
 kind=item['kind'];ground=kind=='open space'
 axis=unit((eye-aim)[:2])
 if not ids:
  if kind!='route' and not role.startswith(('StreetTenement','Reverse')):return None
  # Same authored destination and return direction. Shift within the lane
  # rather than tilting the station through a wall or below the paving.
  side=np.array([-axis[1],axis[0]])
  choices=[]
  for d in [1,.86,.66,.47,.33,.24]:
   for w in [0,.41,-.41,.83,-.83,1.24,-1.24]:
    xy=aim[:2]+d*(eye-aim)[:2]+w*side
    choices.append([xy.tolist()+[float(eye[2])],aim.tolist(),f])
  # Named cameras have no placement mask in the register. Verify the
  # central ray against the authored host or sign before ranking the view.
  origins=np.asarray([ch[0] for ch in choices])
  h=D.rtc.run(origins.astype('f'),unit(aim-origins).astype('f'),output=1)
  scores,m=D.test(choices,[],lg)
  for j in np.argsort(-scores,kind='stable'):
   if concern(m[j],[]):continue
   idx=int(h['geomID'][j])
   if idx<0 or idx>=len(D.names):continue
   piece,host=D.names[idx]
   if kind=='route':
    if h['tfar'][j]<np.linalg.norm(aim-origins[j])-.15:continue
   elif role.startswith('StreetTenement'):
    if 'Street'+host.replace(' ','')!=role:continue
   elif piece!='Mark'+role.removeprefix('Reverse'):continue
   return choices[j],m[j]
  return None
 if ground:
  zone=zones.get(item['label'].removeprefix('Ground '))
  points=paving(D,ids,np.asarray(item['point']),zone,item.get('surface',{}))
 else:points=surfaces(D,ids,aim)
 if not len(points):return None
 points=np.asarray(points,float)
 distance=np.linalg.norm(points-aim,axis=1)
 # Preserve local context even for subjects consisting of dispersed placements.
 keep=np.argsort(distance,kind='stable')
 keep=keep[distance[keep]<=distance[keep[0]]+(6 if ground else 9)]
 if len(keep)>96:keep=keep[np.linspace(0,len(keep)-1,96,dtype=int)]
 points=points[keep]
 if role=='Plan':
  if f>=0:return None
  offsets=np.array([eye-aim])
 elif role in ('Edge','Front','Return','Cross','Foot','Block'):
  degrees=[0,12,-12,26,-26,44,-44,64,-64,85,-85,106,-106,128,-128,149,-149,170,-170,180]
  horizontal=np.array([frame(math.radians(a))[:2,:2]@axis for a in degrees])
  if role=='Block':
   # Long context views retain distance. A raised eye can see small parts
   # in narrow alleys while a shallow angle reaches underneath the eaves.
   offsets=np.vstack([np.column_stack((horizontal*math.cos(a),np.full(len(horizontal),math.sin(a))))*d
                      for d in [30,21.5] for a in [.36,.68,.98,1.27,.16,.025]])
  else:
   radii={'Foot':[1.35,1,.76],'Edge':[2,1.56,2.52],'Cross':[3.4,2.53],
          'Front':[8,5.66],'Return':[5.2,3.7,2.65]}[role]
   offsets=np.vstack([np.column_stack((horizontal*d,np.zeros(len(horizontal)))) for d in radii])
 elif kind=='building':
  # Named inspection attached to an actual host. Keep the original side.
  offsets=np.array([frame(a)@(eye-aim) for a in [0,.13,-.13,.32,-.32,.54,-.54]])
 else:return None
 targets=np.repeat(points,len(offsets),axis=0)
 eyes=targets+np.tile(offsets,(len(points),1))
 if role!='Block':eyes[:,2]=eye[2]
 delta=targets-eyes;rays=unit(delta);length=np.linalg.norm(delta,axis=1)
 hit=D.rtc.run(eyes.astype('f'),rays.astype('f'),output=1)
 facing=-np.sum(unit(hit['Ng'])*rays,axis=1)
 # A foreground face from a different member of a dispersed set cannot
 # stand in for the selected target. Require the aimed surface itself.
 ok=np.isin(hit['geomID'],ids)&(abs(hit['tfar']-length)<.045)&(facing>.13)
 candidates=np.flatnonzero(ok)
 if (not len(candidates) and role=='Edge' and
     all(D.names[i][0]=='Abutment' for i in ids)):
  # A roadway can cover all inspection faces of its abutment from above.
  # Use a boat-side eye only over the actual open water, never inside the deck.
  down=np.tile([0.,0.,-1.],(len(eyes),1))
  floor=D.rtc.run(eyes.astype('f'),down.astype('f'),output=1)
  water=[i for i,(name,_) in enumerate(D.names) if name=='Water']
  at=np.flatnonzero(np.isin(floor['geomID'],water)&(floor['tfar']<10)&(floor['Ng'][:,2]>0))
  if not len(at):return None
  eyes=eyes[at];targets=targets[at]
  eyes[:,2]+=1.654-floor['tfar'][at]
  rays=unit(targets-eyes)
  hit=D.rtc.run(eyes.astype('f'),rays.astype('f'),output=1)
  facing=-np.sum(unit(hit['Ng'])*rays,axis=1)
  length=hit['tfar']
  candidates=np.flatnonzero(np.isin(hit['geomID'],ids)&(length>1.25)&(length<4.5)&(facing>.13))
  targets[candidates]=eyes[candidates]+rays[candidates]*length[candidates,None]
 if not len(candidates):return None
 # Check a representative spread of verified sightlines. The nearest
 # glass or fine trim can otherwise monopolise all the highest scores.
 aimcost=np.linalg.norm(targets-aim,axis=1)
 preference=.24*facing+.31*(unit((eyes-targets)[:,:2])@axis)-.055*aimcost
 priority=candidates[np.argsort(-preference[candidates],kind='stable')]
 samples=np.unique(np.r_[priority[:48],candidates[np.linspace(0,len(candidates)-1,min(128,len(candidates)),dtype=int)]])
 # Test local clearance on all sides so a buried eye cannot pass by
 # looking out through the reverse face of a solid behind it.
 origins=np.repeat(eyes[samples],6,axis=0)
 probes=np.tile(np.vstack([np.eye(3),-np.eye(3)]),(len(samples),1))
 check=D.rtc.run(origins.astype('f'),probes.astype('f'),output=1)
 clear=(check['tfar'].reshape(-1,6)>.2).all(1)
 samples=samples[clear]
 if not len(samples):return None
 span=np.linalg.norm(D.bounds[ids[0],1]-D.bounds[ids[0],0])
 choices=[]
 for i in samples:
  lens=f
  if role in ('Block','Front','Return','Edge') and len(ids)==1 and not ground:
   lens=max(f,min(165,round(36*length[i]/max(span*1.55,.5))))
  choices.append([eyes[i].tolist(),targets[i].tolist(),lens])
 score,_=D.test(choices,ids,field(20))
 rank=np.argsort(-(score+.18*preference[samples]),kind='stable')
 good=[choices[i] for i in rank[:40]]
 score,m=D.test(good,ids,lg)
 for i in np.argsort(-(score+.18*preference[samples[rank[:40]]]),kind='stable'):
  if concern(m[i],ids) or not m[i,1]:continue
  _,dense=D.test([good[i]],ids,field(80))
  if not concern(dense[0],ids) and dense[0,1]>0:return good[i],m[i]
 return None

def run():
 D=District()
 reg=json.loads(Path('Review/register.json').read_text());views=json.loads(Path('survey/checks.json').read_text())
 sm=field(16);lg=field(40)
 zones={z['name']:z for z in json.loads(Path('survey/spaces.json').read_text())['zones']}
 log={};counts=[0,0,0]
 for key,item in reg.items():
  ids=item['placements']
  for name in item['views']:
   if name in log:continue
   pose=views[name];role=name.rsplit('-',1)[-1]
   if ids and name.startswith(key+'-') and role in ('Edge','Front','Block','Return'):
    b=D.bounds[ids]
    choices=list(candidates(pose,[b[:,0].min(0),b[:,1].max(0)],role,item['kind']))
    scores,ms=D.test(choices,ids,sm)
    # Reject a wholesale angle change if it adds little.
    best=int(np.argmax(scores))
    if scores[best]-scores[0]>.05 or ms[0,2]>.15 or ms[0,0]==0:
     views[name]=choices[best]
   _,m=D.test([views[name]],ids,lg)
   reasons=concern(m[0],ids)
   if role in ('Edge','Front','Block','Return') and reasons and (ids or item['kind']=='route' or name.startswith(('StreetTenement','GalleryTenement'))):
    fix=retry(D,pose,ids,role,lg,item['kind'])
    if fix:
     views[name],m[0]=fix
     reasons=concern(m[0],ids)
   if reasons:
    fix=fallback(D,pose,ids,role,item,lg,zones)
    if fix:
     views[name],m[0]=fix
     reasons=concern(m[0],ids)
   pct,c,near,back=map(float,m[0])
   counts[0]+=pose!=views[name];counts[1]+=bool(reasons);counts[2]+=1
   log[name]=dict(subject=key,firstHit=round(pct,4),central=round(c,4),near=round(near,4),back=round(back,4),concerns=reasons,placementMask=bool(ids),initial=pose if pose!=views[name] else None)
 print('Sightlines changed, flagged, total',counts)
 Path('Review/sight.json').write_text(json.dumps(log,indent=1))
 Path('survey/checks.json').write_text(json.dumps(views))
 import dependencies,scrutiny
 dependencies.sample(D,views,scrutiny.build_hash())
if __name__=='__main__':run()

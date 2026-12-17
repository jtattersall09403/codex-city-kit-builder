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
  scene=json.load(open('atlas/city.json'))
  buf=np.memmap('atlas/city0.bin','<f4','r').reshape(-1,8)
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

def run():
 D=District()
 reg=json.load(open('Review/register.json'));views=json.load(open('survey/checks.json'))
 sm=field(16);lg=field(40)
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
     views[name]=choices[best];counts[0]+=1
   _,m=D.test([views[name]],ids,lg)
   reasons=concern(m[0],ids)
   if role in ('Edge','Front','Block','Return') and reasons and (ids or item['kind']=='route' or name.startswith(('StreetTenement','GalleryTenement'))):
    fix=retry(D,pose,ids,role,lg,item['kind'])
    if fix:
     views[name],m[0]=fix
     reasons=concern(m[0],ids)
   pct,c,near,back=map(float,m[0])
   counts[1]+=bool(reasons);counts[2]+=1
   log[name]=dict(subject=key,firstHit=round(pct,4),central=round(c,4),near=round(near,4),back=round(back,4),concerns=reasons,placementMask=bool(ids),initial=pose if pose!=views[name] else None)
 print('Sightlines changed, flagged, total',counts)
 Path('Review/sight.json').write_text(json.dumps(log,indent=1))
 Path('survey/checks.json').write_text(json.dumps(views))
 import dependencies,scrutiny
 dependencies.sample(D,views,scrutiny.build_hash())
if __name__=='__main__':run()

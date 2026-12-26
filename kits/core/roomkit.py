"""Portable room and atlas construction. Placements and surveys are provided by callers."""
import math, os, re, json
from pathlib import Path
import numpy as np
from fabric import Fabric, frame
from streets import leaf
from joinery import casement

def read(path):return json.loads(Path(path).read_text())
def write(path,obj):path.write_text(json.dumps(obj,indent=1,allow_nan=False)+'\n')
def check(value,*why):
 if not value:raise ValueError(why)
def valid(name):
 check(re.fullmatch('[A-Za-z0-9_-]+',name),name,'expected a safe identifier')
 return name

def lights(op,city):
 lights=[]
 def lamp(position,color,watts,size,**kwargs):
  lights.append(dict(position=position,color=color,watts=watts,size=size,**kwargs))
 for k,x,y,z,a,g,*_ in city['layout']:
  for role,u,v,w,b in city['pieces'][k]['sockets']:
   if role not in ('light','daylight','well'):continue
   X,Y,Z=frame(a)@[u,v,w]+[x,y,z]
   if op in ('shopfloor','homestead') and role=='daylight':
    lamp([X,Y,Z],[.98,.885,.734] if Y<0 else [.79,.872,1],110 if Y<0 else 62,
         1.11,sizeY=1.386,direction=[-math.sin(a+b),math.cos(a+b),-.35])
   elif op=='gaol' and role=='well':lamp([X,Y,Z],[.465,.718,1],75,.4)
   elif op=='gaol':continue
   elif op=='hold':
    daylight=role=='daylight'
    lamp([X,Y,Z-.171],[.75,.85,1] if daylight else [1,.53,.252],7 if daylight else 56,.26)
   elif role=='daylight':lamp([X,Y,Z],[.53,.72,1],170,.4)
   else:lamp([X,Y,Z-.328],[1,.52,.225],825 if op=='undercroft' and math.hypot(X,Y)<.01 else 125,.36)
 if op=='hold':
  cabin=city['layout'][0][0].endswith('Cabin')
  lamp([0,1.27 if cabin else 0,1.525],[.77,.86,1],54,.735)
 return lights

DOORS=('Leaf','Hatch','Casement')          # taken in as they are: a door leaf, a hatch and a window that is its own piece are never cut lean
# The pieces of the two rooms that would still be over Skyrim's figure, each measured to stay within 2 cm (docs/cost.md).
LEAN=('Custody','CouncilSoffit','CouncilBowl','CouncilWallW','CouncilWallS','CouncilStone','CouncilFlue','CouncilSpan')
def light_cut(lean=LEAN):
 """Build rooms as the game gets them: in the game profile (docs/cost.md, "A room's shell").

 The heavy master is for editing only. Fabric falls back to it when no profile is named, so whoever builds rooms calls this first.
 A room is seen and furnished from a step away, so its faces stay within half a centimetre of the master's. The lean cut lets them move
 up to two: it is for the pieces named in `lean`, never a door.
 KIT_PROFILE=source, said out loud, keeps the master; export.py then refuses it."""
 if os.environ.setdefault('KIT_PROFILE','game')=='source':return False
 Fabric.LEAN=staticmethod(lambda key:key in lean and key not in DOORS);return True

def fired(f):
 """Interior clay cuts are individual solids, never a corrugated roof field."""
 for old,new in (('clay','fired'),('umber','smoked')):
  if old in f.faces:f.faces[new].extend(f.faces.pop(old))

def block(rows,lib):
 """One piece made of many, each built and packed as itself and set where it stood: the same faces, solids and sockets in a draw a material."""
 def make(f):
  made={}
  for key in dict.fromkeys(r[0] for r in rows):
   g=Fabric(key,f.lod,profile=f.profile);lib[key](g);fired(g);made[key]=g,{}
  for key,x,y,z,a in rows:
   g,_=made[key];Q=frame(a);o=np.array([x,y,z],float)
   for c0,c1,c2,w,d,h,*R in g.hulls:f.hulls.append([*(Q@[c0,c1,c2]+o),w,d,h,*(Q@np.reshape(R,(3,3))).flatten()])
   for tag,u,v,t,b in g.sockets:f.sockets.append([tag,*(Q@[u,v,t]+o),b+a])
  def pack(meta,**how):
   out={}
   for key,x,y,z,a in rows:
    g,packed=made[key]
    if not packed:packed.update(g.pack(meta,**how))
    Q=frame(a).T
    for m,v in packed.items():
     v=np.asarray(v,'<f4').reshape(-1,8).copy();v[:,:3]=v[:,:3]@Q+(x,y,z);v[:,3:6]=v[:,3:6]@Q;out.setdefault(m,[]).append(v)
   f.reduction={};return {m:np.concatenate(v).astype('<f4') for m,v in out.items()}
  f.pack=pack
 return make

def joined(name,parts,storey,bay=6.4,keep=DOORS):
 """A room of many small pieces, as fewer: (its new parts, {block: the rows in it}). Pieces join with those of their own bay and storey, so
 a block stays small enough to be left out of view and reached by few lamps. Doors, hatches and windows stay their own."""
 own=[p for p in parts if p[0] in keep];cells={}
 for p in parts:
  if p[0] not in keep:cells.setdefault((int(p[3]>=storey-.01),round(p[1]/bay),round(p[2]/bay)),[]).append(p)
 blocks={f'{name}Block{i+1:02}':cells[c] for i,c in enumerate(sorted(cells))}
 return [*own,*([k,0,0,0,0] for k in blocks)],blocks

def bake(directory,lib,layout,meta,*,interior=True):
 import leaf_transfer
 with leaf_transfer.construction(meta) as materials:
  return _bake(directory,lib,layout,materials,interior=interior)
def _bake(directory,lib,layout,meta,*,interior=True):
 atlas=directory/'atlas';atlas.mkdir(parents=True)
 pieces={};used=set();counts=[];reduction={}
 for level in (0,1):
  with (atlas/f'city{level}.bin').open('wb') as out:
   for key in dict.fromkeys(r[0] for r in layout):
    f=Fabric(key,level);lib[key](f)
    if interior:
     if {'clay','umber'}&set(f.faces) and not {'fired','smoked'}<=set(meta):raise ValueError('Run src/kiln.py before rooms')
     fired(f)
    info=pieces.setdefault(key,dict(hulls=f.hulls,sockets=f.sockets))
    parts=info[str(level)]=[]
    for m,v in f.pack(meta,seal=interior and key.startswith("Home")).items():
     check(v.shape[1]==8 and len(v)%3==0 and np.isfinite(v).all(),key,m,'invalid triangle data')
     parts.append([m,out.tell(),len(v)]);used.add(m)
     out.write(v.astype('<f4',copy=False).tobytes())
    if f.reduction:reduction[key]=f.reduction
    if not (level and key in ('Ivy','Creeper')):check(parts,key,'missing geometry at level',level)
  counts.append(sum(n//3 for k,*_ in layout for m,i,n in pieces[k][str(level)]))
 import finish
 model=dict(profile=os.getenv('KIT_PROFILE','source'),pieces=pieces,layout=layout,surfaces=finish.surfaces(meta,sorted(used)))
 write(directory/'burial.json',reduction)
 write(atlas/'city.json',model)
 return model,counts

def seat(directory,city,record):
 # Apply the same bounded floor and support test for all room sources.
 import bearing
 record['bearing']=bearing.fit(directory/'atlas',city,record)
 if record['bearing']['adjusted']:write(directory/'atlas/city.json',city)

def exterior(source,room):
 kind=room['door'];host=room['exterior']
 role={'Leaf':'entry','Hatch':'trap'}[kind]
 matches=[(i,r) for i,r in enumerate(source['layout']) if r[0]==kind and r[5]==host]
 slot=room.get('slot',f'{host}/{role}.1')
 if 'slot' not in room:check(len(matches)==1,host,kind,'one exterior entrance required')
 links={f'{host}/{role}.{n}':p for n,p in enumerate(matches,1)}
 check(slot in links,'unknown exterior slot',slot)
 i,r=links[slot]
 galleries=[]
 hosts=room.get('galleryHosts',[host])
 check(len(hosts)==len(set(hosts)),host,'duplicate gallery host')
 available=[]
 for owner in hosts:
  group=[(j,p) for j,p in enumerate(source['layout']) if p[0]=='Casement' and p[5]==owner]
  if 'galleryHosts' in room:check(group,owner,'unknown gallery host')
  available.extend((j,p,f'{owner}/gallery.{number}') for number,(j,p) in enumerate(group,1))
 for n,(key,*pose) in enumerate(room.get('parts',[]),2):
  if key!='Casement':continue
  check(len(galleries)<len(available),host,'missing exterior gallery')
  j,p,link=available[len(galleries)]
  galleries.append(dict(slot=link,ordinal=n,transform=pose,exteriorOrdinal=j,exteriorPose=p[1:5]))
  if room.get('matchExteriorScale'):galleries[-1]['scale']=p[6:9]
 check(len(galleries)==len(available),host,'unpaired gallery')
 result=dict(slot=slot,exteriorOrdinal=i,exteriorPose=r[1:5],galleries=galleries)
 if room.get('matchExteriorScale'):result['doorScale']=r[6:9]
 return result

def enclosure(directory,record,city):
 # Dense directional samples from every inspection eye and the arrival.
 # This is a leak diagnostic. Topology and navigation require separate review.
 from embreex.rtcore_scene import EmbreeScene
 from embreex.mesh_construction import TriangleMesh
 src=np.memmap(directory/'atlas/city0.bin',mode='r',dtype='<f4').reshape(-1,8)
 scene=EmbreeScene();keep=[]
 for k,x,y,z,a,g,*scale in city['layout']:
  # Transparent foliage must never seal an otherwise open room.
  groups=[g for g in city['pieces'][k]['0'] if g[0] not in ('leafcards','ricecards')]
  if not groups:continue
  v=np.concatenate([src[i//32:i//32+n,:3] for m,i,n in groups])@(np.diag(scale)@frame(a).T)+[x,y,z]
  keep.append(TriangleMesh(scene,np.ascontiguousarray(v.reshape(-1,3,3),dtype='f')))
 n=16384;i=np.arange(n);z=1-(i+.5)*2/n
 r=np.sqrt(1-z*z);theta=i*np.pi*(3-np.sqrt(5))
 directions=np.column_stack([r*np.cos(theta),r*np.sin(theta),z]).astype('f')
 eyes={'@arrival':np.add(record['arrival'][:3],[0,0,1.5]),**{k:v[0] for k,v in record['views'].items()}}
 result={}
 for key,eye in eyes.items():
  hit=scene.run(np.tile(eye,(n,1)).astype('f'),directions,output=1)
  missed=directions[hit['geomID']<0]
  check(not len(missed),record['shell'],key,'open rays',len(missed),missed[:3].tolist())
  nearest=float(np.min(hit['tfar']))
  check(nearest>.025,record['shell'],key,'eye intersects surface',nearest)
  result[key]=round(nearest,5)
 return dict(raysPerEye=n,escaped=0,nearestMetres=result)


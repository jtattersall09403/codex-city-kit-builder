"""Build separate local cells for the enclosed room operators. Run from Gideon.

python src/roomset.py atlas/rooms --export RoomDraft
blender -b -t 2 --python-exit-code 1 -P src/roomview.py -- atlas/rooms --pass Check01

Each output must be new. Build the exterior atlas and run interiors.py after
changing placements. Install embreex for the enclosure probes. For --export
compile the matching writer (bash src/compile.sh) and use absolute Python
import paths so the project tools resolve from the separate game directory.
The shell, entrance and additional fixed parts are separate placements. Each
game folder contains local refs and NIFs using the exterior texture paths.
Refresh viewer_manifest.py after adding atlas/rooms to the web viewer.
"""
from pathlib import Path
import argparse, hashlib, importlib, json, math, os, re, subprocess, sys
import numpy as np
from fabric import Fabric, frame
from streets import leaf
from boats import hatch
from joinery import casement

ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads(Path(path).read_text())
def write(path,obj):path.write_text(json.dumps(obj,indent=1,allow_nan=False)+'\n')
def check(value,*why):
 if not value:raise ValueError(why)
def valid(name):
 check(re.fullmatch('[A-Za-z0-9_-]+',name),name,'expected a safe identifier')
 return name

VIEWS={
 'Shopfloor':{
  'Sales':[[.381,-2.534,1.617],[-1.161,.833,1.397],17],
  'Merchant':[[-.2,-2.567,1.53],[-1.694,1.2,1.397],18],
  'Hearth':[[-.34,-2.17,1.64],[-2.65,.494,1.56],23],
  'Stair':[[-1.57,-1.779,1.58],[1.609,.159,1.986],21],
  'Loft':[[2.742,-2.137,5.02],[-1.044,.4,4.71],23],
  'Return':[[1.969,2.137,1.61],[-.59,-2.883,1.71],22]},
 'RiverCabin':{'Trader':[[-.39,.276,1.47],[.235,2.81,1.51],18],'TraderDoor':[[.26,3.18,1.438],[0,.27,1.53],18]},
 'PlaitCabin':{'Visitor':[[-.39,.276,1.47],[.235,2.81,1.62],18],'VisitorDoor':[[.26,3.18,1.438],[0,.27,1.53],18]},
 'CoastHold':{'Coast':[[3.68,.42,1.41],[-1.8,-.28,1.18],21],'Trap':[[-.725,.34,1.22],[1.79,-.71,1.41],18]},
 'SaltHold':{'Lighter':[[-3.1,-.34,1.34],[1.77,.26,1.19],19],'SaltTrap':[[0,-.32,1.32],[2.12,.51,1.256],20]},
}

def views(module,room):
 custom=room.get('views') or getattr(module,'PLAN',{}).get('views') or VIEWS.get(room['shell'])
 if not custom:
  x,y,z,a=room['arrival']
  custom={'Entry':[[x,y,z+1.57],[x-2*math.sin(a),y+2*math.cos(a),z+1.48],20]}
 for name,(eye,aim,lens) in custom.items():
  valid(name);check(len(eye)==len(aim)==3 and math.dist(eye,aim)>.01 and lens>0,name,'bad camera')
 return custom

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
    # Interior clay cuts are individual solids, never a corrugated roof field.
    for old,new in (('clay','fired'),('umber','smoked')) if interior else ():
     if old in f.faces:
      if new not in meta:raise ValueError('Run src/kiln.py before rooms')
      f.faces[new].extend(f.faces.pop(old))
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
 model=dict(pieces=pieces,layout=layout,surfaces=finish.surfaces(meta,sorted(used)))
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

def export(directory,out,record):
 # The SSE writer emits local references in survey/placements.json. Keep all
 # game-side data and inspection files outside the served atlas.
 out.mkdir(parents=True);(out/'survey').mkdir();(out/'Review').mkdir()
 (out/'atlas').symlink_to((directory/'atlas').resolve(),target_is_directory=True)
 try:
  env={**os.environ,'MESH_OUT':'Data/meshes/Argonia/Gideon'}
  env["PYTHONPATH"]=os.pathsep.join([str(ROOT.parent/"project"),*[str(Path(p).resolve()) for p in env.get("PYTHONPATH","").split(os.pathsep) if p]])
  subprocess.run([sys.executable,str(ROOT/'src/export.py')],cwd=out,env=env,check=True)
 finally:(out/'atlas').unlink()
 refs=read(out/'survey/placements.json')
 check([i for i,p in enumerate(refs) if p['type']=='DOOR']==[1,*[g['ordinal'] for g in record['galleries']]],record['shell'],'missing separate entrance')
 write(out/'room.json',record)

def enclosure(directory,record,city):
 # Dense directional samples from every inspection eye and the arrival.
 # This is a leak diagnostic. Topology and navigation require separate review.
 from embreex.rtcore_scene import EmbreeScene
 from embreex.mesh_construction import TriangleMesh
 src=np.memmap(directory/'atlas/city0.bin',mode='r',dtype='<f4').reshape(-1,8)
 scene=EmbreeScene();keep=[]
 for k,x,y,z,a,g,*scale in city['layout']:
  # Transparent foliage must never seal an otherwise open room.
  groups=[g for g in city['pieces'][k]['0'] if g[0]!='leafcards']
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

def register(lib):
 """Collect stock constructors without opening an installed site or matching doors."""
 lib.update(Leaf=leaf,Hatch=hatch,Casement=casement)
 operators=['shopfloor','hold','undercroft']
 folder=ROOT/'src' if (ROOT/'src').is_dir() else ROOT.parent/'kits/blackwood'
 for op in ('gaol','tribunal','reedrooms','homestead','baths','smithy','residence','sanctuary','workshops','jail','southcellar'):
  if (folder/f'{op}.py').is_file():operators.append(op)
 bindings=[]
 for op in operators:
  mod=importlib.import_module(op)
  registry={}
  mod.register(registry)
  conflicts=set(registry)&set(lib)
  check(all(registry[k] is lib[k] for k in conflicts),op,'duplicate mesh keys',sorted(conflicts))
  lib.update(registry)
  bindings.append((op,mod,registry))
 return bindings

def rooms(source=None,lib=None,only=None):
 """Resolve the active room operators against the exterior, without baking."""
 if source is None:source=read('atlas/city.json')
 if lib is None:lib={}
 jobs={}
 for op,mod,registry in register(lib):
  for name,room in mod.rooms().items():
   key=valid(room['shell'])
   if only and key not in only:continue
   check(name not in jobs and key in registry and key not in [r['shell'] for r in jobs.values()],key,'invalid shell')
   check(room['door'] in ('Leaf','Hatch') and all(len(room[k])==4 for k in ('arrival','transform')),key,'invalid door')
   entry=exterior(source,room);slot=entry['slot']
   check(slot not in [r['slot'] for r in jobs.values()],key,'duplicate destination',slot)
   job={**room,**entry,'name':name,'operator':op,'views':views(mod,room)}
   if op=='undercroft' and hasattr(mod,'paths'):job['routes']=dict(mod.paths())
   jobs[name]=job
 check(jobs and (not only or set(only)=={j['shell'] for j in jobs.values()}),'unknown shell',only)
 return jobs

def run(output,game=None,only=None):
 output=output.resolve()
 if game:
  game=game.resolve()
  check(not game.is_relative_to(Path('atlas').resolve()) and not game.is_relative_to(output) and not output.is_relative_to(game),'use separate web and game folders')
  check(not game.exists(),'use a fresh SSE output',game)
 check(not output.exists(),'use a fresh room output',output)
 source=read('atlas/city.json');meta=read('materials/index.json')
 import leaf_transfer
 if leaf_transfer.requested() and not leaf_transfer.enabled(source):
  raise ValueError('Build the exterior with KIT_PROFILE=game KIT_LEAFCARDS=1 before opting rooms into the shared sheet')
 schedule=Path('survey/interiors.json')
 slots={slot:name for name,slot in read(schedule)['loadDestinations'].items()} if schedule.is_file() else {}
 lib={}
 jobs=rooms(source,lib,only)
 for name,record in jobs.items():
  shell=record['shell'];directory=output/shell
  check(not slots or record['slot'] in slots,shell,'not an enclosed destination',record['slot'])
  record['brief']=slots.get(record['slot'])
  rows=[[shell,0,0,0,0],[record['door'],*record['transform']],*record.get('parts',[])]
  layout=[[valid(k),x,y,z,a,name,1,1,1] for k,x,y,z,a in rows]
  if record.get('matchExteriorScale'):
   layout[1][6:]=record['doorScale']
   for gallery in record['galleries']:layout[gallery['ordinal']][6:]=gallery['scale']
  city,counts=bake(directory,lib,layout,meta)
  seat(directory,city,record)
  sockets=city['pieces'][shell]['sockets']
  for role,pose in [(('exit','trap') if record['door']=='Hatch' else ('entry','load'), 'transform'),
                    (('arrival','station-landing'),'arrival')]:
   candidates=[v for tag,*v in sockets if tag in role]
   if candidates:
    check(any(np.allclose(v,record[pose],rtol=0,atol=.0001) for v in candidates),shell,pose,'socket mismatch',candidates)
  record['enclosure']=enclosure(directory,record,city)
  op=record['operator']
  if 'lights' not in record:record['lights']=lights(op,city)
  record.setdefault('exposure',{'hold':1.32,'shopfloor':1.22,'homestead':1.22}.get(op,1.13))
  check(record['lights'],shell,'no room lighting')
  for lamp in record['lights']:
   check(len(lamp['position'])==len(lamp['color'])==3 and lamp['watts']>0 and lamp['size']>0,shell,'invalid lamp')
   if 'direction' in lamp:check(len(lamp['direction'])==3 and np.linalg.norm(lamp['direction'])>0 and lamp['sizeY']>0,shell,'invalid window light')
  record.update(triangles=counts,boxes=sum(len(city['pieces'][row[0]]['hulls']) for row in layout))
  digest=hashlib.sha256()
  for filename in ('city.json','city0.bin','city1.bin'):
   with (directory/'atlas'/filename).open('rb') as stream:
    for chunk in iter(lambda:stream.read(1<<20),b''):digest.update(chunk)
  record['revision']=digest.hexdigest()
  write(directory/'room.json',record)
  write(directory/'atlas/views.json',record['views'])
  if game:export(directory,game/shell,record)
  print(name,record['slot'],counts,record['boxes'],'boxes',len(record['lights']),'lights',flush=True)
 write(output/'index.json',jobs)
 if game:write(game/'index.json',jobs)

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('output',type=Path)
 cli.add_argument('--export',type=Path,help='new game output outside the served atlas')
 cli.add_argument('--only',nargs='+',help='shell IDs to build')
 args=cli.parse_args()
 run(args.output,args.export,args.only)

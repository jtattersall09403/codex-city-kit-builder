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
from roomkit import read, write, check, valid, lights, bake, _bake, seat, exterior, enclosure, light_cut

ROOM=read(next(p for p in (ROOT/'src/lite/limits.json',ROOT.parent/'kits/core/lite/limits.json') if p.is_file()))['room']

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

def register(lib):
 """Collect stock constructors without opening an installed site or matching doors."""
 lib.update(Leaf=leaf,Hatch=hatch,Casement=casement)
 operators=['shopfloor','hold','undercroft']
 folder=ROOT/'src' if (ROOT/'src').is_dir() else ROOT.parent/'kits/blackwood'
 for op in ('gaol','tribunal','reedrooms','homestead','baths','smithy','residence','sanctuary','workshops','jail','southcellar','curtain_rooms'):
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
 light=light_cut();check(light or not game,'a game export is never cut from the master: unset KIT_PROFILE=source')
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
  if game:
   # Skyrim's rooms: 177,000 at the middle with their furniture, a palace 200,000 to 500,000 (docs/cost.md).
   check(counts[0]<=ROOM['hall'],shell,'draws more than a palace of Skyrim does',counts[0])
   if counts[0]>ROOM['triangles']:print(shell,'draws',counts[0],'triangles, more than the middle room of Skyrim: right for a hall or a temple only',flush=True)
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

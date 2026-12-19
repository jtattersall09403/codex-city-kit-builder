"""Map survey-space exports into per-cell draft records without claiming project IDs."""
import json,math,hashlib,sys,os,re
from functools import lru_cache
import numpy as np
from pathlib import Path
project=Path(os.environ.get('ARGONIA','../project'))
db=project/'newworld/story/data/db'
def rows(name):return [json.loads(line) for line in (db/(name+'.jsonl')).read_text().splitlines() if line]
@lru_cache(maxsize=1)
def site_data():
 # register.offset imports anchor during the build. Reading project data,
 # survey/plan.json and atlas files must never be a side effect of import.
 return {p['id']:p for p in rows('place')}, rows('terrain_build')[-1]['water_level_units']

def anchor(k):
 sites,water=site_data()
 return np.array([sites[k]['world_x'],sites[k]['world_y'],water])

def logical_mesh(ref,clean):
 # Reconstruct the clean slug from the building recipe. A source key can
 # itself contain "_soil_" and the previous scale suffix must survive.
 base=clean['mesh']
 for field in ('type','slot','position','yaw','scale','section'):
  if ref.get(field)!=clean.get(field):
   raise ValueError('Placement differs from the current atlas at '+field+' for '+base)
 mesh=ref['mesh']
 if mesh!=base and not re.fullmatch(re.escape(base)+r'_soil_[A-Za-z0-9_-]+',mesh):
  raise ValueError('Mesh does not match the current atlas for '+base)
 return base

def draft(city,refs,clean,section_origin,cell_units,read_bounds,*,namespace='gideon'):
 import reservations
 interactive=[];slots={}
 bases={};records={};seen=set()
 from consolidate import require_local_frame
 hung=reservations.swings(city);roles=reservations.door_roles(city)
 rows=((r,hung.get(i)) for i,r in enumerate(city['layout']) if r[0] not in reservations.NO_MESH)
 for ref,legacy,(source,rule) in zip(refs,clean,rows,strict=True):
  identity_mesh=logical_mesh(ref,legacy)
  role=roles.get(source[0])
  if ref.get('slot')!=role or ref['type']!=('DOOR' if role else 'STAT') or ref['section']!=source[5]:
   raise ValueError('Gameplay role differs from source placement '+source[0])
  if identity_mesh!=ref['mesh']:
   require_local_frame(source[0],city['pieces'][source[0]])
  key=ref['mesh'];model='Argonia\\'+namespace.capitalize()+'\\'+key+'.nif'
  if reservations.excluded(key) or ref['type'] not in ('STAT','DOOR'):
   raise ValueError('Unallocated interactive object in physical export '+key)
  if key not in bases:
   b=read_bounds(key)
   bases[key]=dict(edid=key,sig=ref['type'],model=model,obnd=[*map(math.floor,b['lo']),*map(math.ceil,b['hi'])])
  place=ref['section']
  p=(section_origin(place)+ref['position']).round(4).tolist()
  cell=[math.floor(x/cell_units) for x in p[:2]];a=ref['yaw'];rot=[0,0,a]
  # Use canonical serialisation even when another writer expanded 1 to 1.0.
  payload=[identity_mesh,p,legacy['yaw'],legacy['scale']]
  identity=reservations.identity(json.dumps(payload),namespace)
  if ref.get('slot'):
   if ref['type']!='DOOR':raise ValueError('Unexpected slot on '+key)
   stub=ref['section']+'/'+ref['slot']
   slots[stub]=slots.get(stub,0)+1
   slot=stub+'.'+str(slots[stub])
   identity=reservations.identity(slot,namespace)
   # A leaf hung on a frame's swing socket carries its hinge, hand, arc and open default for the downstream door record.
   extra=reservations.swing(rule,p,a) if rule else {}
   interactive.append(dict(slot=slot,id=identity,sig=ref['type'],base=key,pos=p,cell=cell,project_ref_id=None,space_id=None,role=role,**extra))
  if identity in seen:raise ValueError('duplicate '+str(ref))
  seen.add(identity)
  row=dict(id=identity,base='ArgoniaOwn.esp:'+key,model=model,cell=cell,x=p[0],y=p[1],z=p[2],pos=p,rx=0,ry=0,rz=a,rot=rot,scale=ref['scale'],section=place)
  records.setdefault(cell[1],[]).append(row)
 return bases,records,interactive

def make(directory,namespace=None):
 """Draft records for the site namespace: SITE_NAMESPACE, set by transfer.sh from tools/city.py --site, else gideon."""
 namespace=namespace or os.getenv('SITE_NAMESPACE','gideon')
 title=namespace.capitalize()
 import reservations
 from scipy.ndimage import map_coordinates
 from tools.newworld.world import units as U
 from tools.navmesh.nif_bounds import bounds
 if namespace=='gideon':from land import plan,loc,x0,y1
 _,water=site_data()
 directory.mkdir(parents=True,exist_ok=False)
 root=directory/'refs';root.mkdir()
 pos=anchor(namespace)
 offsets={};ledger={}
 if namespace=='gideon':
  places=[('Gideon','gideon',(0,0)),('Giovesse','giovesse',(104,34)),('SouthWatch','imperial-ruin-m25-m85',(139.21875,-171.5647))]
 else:
  # Another city is one place at its own project anchor, built about its own origin.
  plan={'pins':{title:None}};loc=lambda pin:None
  places=[(title,namespace,(0,0))]
 for name,site,point in places:
  if site=='Giovesse':
   import register
   point=register.place(*point,'Giovesse')
  target=anchor(site)
  delta=(target-pos)/U.UNITS_PER_METRE-np.array([*point,0])
  ledger[name]=dict(pin=loc(plan['pins'][name]),built=point,project=target.tolist(),correction_m=delta.tolist(),id=site)
  # Preserve the authored approach and its relationship to the city in both builds.
  offsets[name]=np.zeros(3) if name=='Giovesse' else delta
  ledger[name]['applied_m']=offsets[name].tolist()
  ledger[name]['built_world']=(pos+U.UNITS_PER_METRE*(np.array([*point,0])+offsets[name])).tolist()
 (directory/'registration.json').write_text(json.dumps(ledger,indent=2))
 def section_origin(place):
  site='Giovesse' if place.startswith('Giovesse') else 'SouthWatch' if place.startswith('Watch') else 'Gideon'
  if os.getenv("PROJECT_SITE") or namespace!='gideon':site=title
  return pos+offsets[site]*U.UNITS_PER_METRE
 pending=json.loads(Path('survey/reservations.json').read_text())
 city=json.loads(Path('atlas/city.json').read_bytes())
 if pending!=reservations.generate(city,namespace=namespace):
  raise ValueError('Re-export reservations against the current city before staging')
 planned=[reservations.world(row,section_origin(row['section']),U.UNITS_PER_METRE,U.CELL_UNITS) for row in pending]
 (directory/'reservations.json').write_text(json.dumps(planned,indent=1,allow_nan=False))
 from export import plan as plan_meshes
 refs=json.loads(Path('survey/placements.json').read_bytes())
 _,clean=plan_meshes(False,model=city)
 def read_bounds(key):
  path=Path('Data/meshes/Argonia',title)/(key+'.nif')
  return bounds(path.read_bytes())
 bases,records,interactive=draft(city,refs,clean,section_origin,U.CELL_UNITS,read_bounds,namespace=namespace)
 for cy,items in records.items():
  (root/f'cy{cy:+04d}.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in sorted(items,key=lambda q:(q['cell'],q['id']))))
 (directory/'interactions.json').write_text(json.dumps(interactive,indent=1))
 (directory/'bases.json').write_text(json.dumps(bases,indent=1))
 if os.getenv('PROJECT_SITE'):
  from paint_ground import intent
  from land import x0,y1
  intent(directory,pos)
  # project sample spacing, shared cell edges, row 0 north, 8 unit VHGT steps
  start=np.floor((pos[:2]+[70*x0,70*(y1-600)])/4096).astype(int)
  end=np.ceil((pos[:2]+[70*(x0+600),70*y1])/4096).astype(int)
  xx=np.arange(start[0]*4096,end[0]*4096+1,128);yy=np.arange(end[1]*4096,start[1]*4096-1,-128)
  x,y=np.meshgrid((xx-pos[0])/70,(yy-pos[1])/70)
  height=map_coordinates(np.load('survey/height.npy'),[(y1-y)*2,(x-x0)*2],order=1,mode='nearest')
  h=np.round((height*70+water)/8)*8
  weight=np.clip(np.minimum.reduce([x-x0,x0+600-x,y1-y,y-y1+600])/26,0,1)
  assert max(abs(np.diff(h,axis=ax)).max() for ax in [0,1])<=127*8
  np.savez_compressed(directory/'LAND.npz',z=h.astype('f'),weight=weight.astype('f'),x=xx,y=yy)
 (directory/'integration.json').write_text(json.dumps(dict(status='Draft records. Allocate project FormIDs before ingestion. Blend optional LAND into project terrain. Revalidate surface support in the resulting world.',references=len(refs),reservations=len(planned),bases=len(bases),units=U.UNITS_PER_METRE,water=water,grid=U.CELL_UNITS),indent=1))
 print(len(refs),'draft references',len(bases),'bases',len(records),'cell rows')
if __name__=='__main__':make(Path(sys.argv[1]))

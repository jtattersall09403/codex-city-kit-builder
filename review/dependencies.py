"""View-local validity. Generate during sight checks and retain the revision archive.
Visible surface and receiver, shadow and vicinity samples are evidence, never aesthetic approval.
"""
import json,hashlib,os,re
from pathlib import Path
from functools import lru_cache
root=Path(__file__).resolve().parents[1]
def render_bytes(path):
 # Receipt instrumentation has no effect on the rendered image. Preserve
 # earlier exact renderer digests while still tracking every shading edit.
 lines=path.read_bytes().splitlines(keepends=True)
 result=[];metadata=False
 for line in lines:
  if line.strip()==b'# BEGIN RECEIPT':metadata=True
  elif line.strip()==b'# END RECEIPT':metadata=False
  elif not metadata:result.append(line)
 if metadata:raise ValueError('Unclosed receipt block')
 return b''.join(result)

def hashit(b):return hashlib.sha256(b).hexdigest()
def key(x):return hashit(json.dumps(x,separators=(',',':'),sort_keys=True).encode())
def archive(current):return root/'Review'/'dependencies'/(current+'.json')
@lru_cache(maxsize=12)
def records(current):
 p=archive(current)
 return json.loads(p.read_text()) if p.is_file() else {}
# Bump when changing the meaning of receiver sampling. Earlier archives then
# remain readable without treating a change of algorithm as a visual defect.
METHOD='receivers-v2'

def lamps(city):
 """Actual world-space point emitters used by both rendering and review."""
 import math
 for k,x,y,z,a,_,sx,sy,sz in city['layout']:
  if not (k.startswith(('Saddle','LeanTo','WallLoft')) or k in ('WallLamp','RimArch','ProcessionLamp')):continue
  for role,u,v,w,_ in city['pieces'][k]['sockets']:
   if role!='light':continue
   c,s=math.cos(a),math.sin(a)
   if k=='ProcessionLamp':
    # The socket records the oil cup. Emit beyond the approach pane so
    # the opaque amber stock cannot swallow the point light.
    v-=.264
    yield (x+sx*u*c-sy*v*s,y+sx*u*s+sy*v*c,z+w*sz-.074,26)
    continue
   yield (x+sx*u*c-sy*v*s,y+sx*u*s+sy*v*c,z+w*sz-.291,42 if k=='WallLamp' else 52)

def soil_strength(settings):
 soil=settings.get('soil')
 if soil is not None and not isinstance(soil,dict):raise ValueError('Invalid soil settings')
 value=(soil or {}).get('strength',1.)
 if type(value) not in (int,float) or not 0<=value<=2:raise ValueError('Invalid soil strength')
 return float(value)

def local_key(db,pose,settings):
 try:amount=soil_strength(settings)
 except ValueError:return None
 if not amount:
  settings={**settings,'soil':{'force':'clean'}}
 value=_key_for_recipe(db,pose,settings)
 if (value and amount not in (0.,1.) and not settings.get('grey') and not settings.get('clay')
     and (settings.get('soil') or {}).get('force')!='clean'):
  return key([value,'soil-strength',amount])
 return value

def _key_for_recipe(db,pose,settings):
 if settings.get('lod',0):return None
 clay=settings.get('clay') or settings.get('grey')
 plain=bool(clay or settings.get('neutral'))
 token=key(pose)
 force='clean' if clay else (settings.get('soil') or {}).get('force')
 if force and 'soil' in db:
  survey=db['soil']
  if token not in survey['views']:return None
  lit,unlit,groups=survey['views'][token]
  base=unlit if plain else lit
  if force=='clean':return base
  if force not in survey['profiles']:return None
  return key([base,groups,survey['profiles'][force]]) if groups else base
 if force and not clay:return None
 return db.get('unlit' if plain else 'cameras',{}).get(token)

def for_capture(revision,pose,settings):
 if not revision or revision.startswith('external-'):return None
 return local_key(records(revision),pose,settings)

class Catalog:
 def __init__(self,current=None):
  self.current=current;self.db=records(current) if current else {}
  self.archives=list(archive(current).parent.glob('*.json')) if current else []
 def classify(self,cap,pose):
  """Return capture state plus a reason. Review decisions are evaluated separately."""
  from scrutiny import fingerprint
  if not cap:return 'unseen','No capture recorded'
  path=root/cap['path']
  if not path.is_file():return 'unverified','Capture file unavailable'
  if hashit(path.read_bytes())!=cap.get('image'):return 'stale','Capture file changed'
  if cap.get('camera') is not None and key(cap['camera'])!=key(pose):return 'stale','Camera pose changed'
  try:amount=soil_strength(cap.get('settings',{}))
  except (AttributeError,ValueError):return 'unverified','Invalid soil strength'
  if cap.get('revision')==fingerprint(self.current,pose):
   if amount!=1:
    current=local_key(self.db,pose,cap.get('settings',{}))
    if not current or current!=cap.get('localKey'):return 'unverified','Nondefault soil receipt unavailable or changed'
   return 'captured','Build and camera match'
  if cap.get('camera') is None or not cap.get('revision'):return 'unverified','Missing original build or pose'
  settings=cap.get('settings',{})
  if settings.get('lod',0):return 'unverified','No dependency survey for this detail level'
  now=local_key(self.db,pose,settings)
  if not now:return 'unverified','No current dependency survey for this pose'
  old=cap.get('localKey')
  if not old or cap.get('method')!=METHOD:
   # Bind historic captures only by the exact archived build and camera.
   source=next((records(p.stem) for p in self.archives if fingerprint(p.stem,pose)==cap['revision']),{})
   if not source or source.get('method')!=self.db.get('method'):
    return 'unverified','Comparable original dependency survey unavailable'
   old=local_key(source,pose,settings)
  if not old:return 'unverified','No original survey for this pose'
  if old!=now:return 'stale','Geometry, materials or lighting changed'
  return 'retained','Sampled dependencies match'
 def matches(self,view,cap,pose):
  return self.classify(cap,pose)[0] in ('captured','retained')

def contributing_lamps(D,pts,lights):
 """Test lines from a subset of visible receivers to every emitter.
 Keep nearby emitters too, including indirect light just behind a corner.
 """
 import numpy as np
 if not len(pts) or not len(lights):return []
 receivers=pts[::max(1,len(pts)//48)][:49]
 delta=lights[None,:,:3]-receivers[:,None,:]
 distance=np.linalg.norm(delta,axis=2)
 direction=delta/np.maximum(distance[:,:,None],1e-7)
 start=receivers[:,None,:]+direction*.012
 hit=D.rtc.run(start.reshape(-1,3).astype('f'),direction.reshape(-1,3).astype('f'),output=1)
 clear=(hit['geomID'].reshape(distance.shape)<0)|(hit['tfar'].reshape(distance.shape)>=distance-.012)
 return np.flatnonzero((clear|(distance<4)).any(axis=0)).tolist()

def render_statements(tree):
 # Ignore authoring and export helpers only when unreachable from the
 # imported module. Decorators, annotations and defaults can run on import.
 import ast
 body=[s for s in tree.body if not(isinstance(s,ast.If) and not s.orelse
       and ast.unparse(s.test)=="__name__ == '__main__'")]
 unused={'bake','roughness','refreshed_fields','check_roughness','game','game_mask','main','publish','response','optional_profiles'}
 while True:
  referenced={n.id for stmt in body for n in ast.walk(stmt) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
  filtered=[s for s in body if not (isinstance(s,ast.FunctionDef) and s.name in unused-referenced
     and not s.decorator_list and not s.returns and not s.args.defaults and not s.args.kw_defaults
     and not any(a.annotation for a in ast.walk(s.args) if isinstance(a,ast.arg)))]
  if len(filtered)==len(body):return body
  body=filtered

def room_profiles(body,profiles):
 # Drop game-only response settings solely for the direct Finish fields
 # used by Blender's material constructor. A different schema, indirect
 # lookup or escaped profile value falls back to all settings.
 import ast
 constructors=[s for s in body if isinstance(s,ast.ClassDef) and s.name=='Finish']
 if len(constructors)!=1:return profiles
 fields=[n.target.id for n in constructors[0].body if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name)]
 if fields!='rough smooth normal specular gloss strength dark bright metal'.split():return profiles
 material=[s for s in body if isinstance(s,ast.FunctionDef) and s.name=='material']
 if len(material)!=1:return profiles
 # If a later shader adds an indirect consumer, hash complete profiles.
 for statement in body:
  if statement is material[0]:continue
  if isinstance(statement,ast.FunctionDef) and statement.name=='assign':
   if len(statement.body)!=1 or not isinstance(statement.body[0],ast.For):return profiles
   loop=statement.body[0]
   if len(loop.body)!=1 or ast.unparse(loop.body[0])!='profiles[key] = Finish(*settings)':return profiles
   continue
  if any(isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load) and n.id=='profiles'
         for n in ast.walk(statement)):return profiles
 parents={n:p for p in ast.walk(material[0]) for n in ast.iter_child_nodes(p)}
 direct=set()
 for node,parent in parents.items():
  if not isinstance(node,ast.Name) or not isinstance(node.ctx,ast.Load):continue
  if node.id=='profiles' and ast.unparse(parents.get(parent,parent)) not in (
      'p = profiles[m]',"p = profiles['leaf' if m == 'leafcards' else m]",
      "p = profiles['leaf' if m in ('leafcards', 'ricecards') else m]"):return profiles
  if node.id=='p':
   if not isinstance(parent,ast.Attribute) or parent.attr not in fields:return profiles
   direct.add(parent.attr)
 if not {'normal','rough','smooth','metal','specular'}<=direct:return profiles
 return {name:[v for f,v in zip(fields,values) if f in direct] if len(values) in (8,9) else values
         for name,values in profiles.items()}

def finish_inputs(path,stable=False,assignment='assign',*,room=False):
 # Literal profile assignments affect only pieces using those materials.
 # Every other edit to the common shading implementation affects every view.
 import ast
 if not path.exists():return None,{}
 source=path.read_text()
 tree=ast.parse(source)
 # Treat cutout-only code as a dependency of its material. Conditional
 # statements with an else, dynamic tests or references are kept intact.
 cutout=[]
 if assignment=='assign':
  lines=source.splitlines(keepends=True)
  referenced={n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
  for fn in tree.body:
   if not isinstance(fn,ast.FunctionDef):continue
   if fn.name=='material':
    for node in fn.body:
     if isinstance(node,ast.If) and not node.orelse and ast.unparse(node.test) in ("m == 'leafcards'","m in ('leafcards', 'ricecards')"):
      cutout.append(ast.get_source_segment(source,node))
      lines[node.lineno-1:node.end_lineno]=['']*(node.end_lineno-node.lineno+1)
   if fn.name=='optional_profiles' and fn.name not in referenced and not fn.decorator_list and not fn.returns and not fn.args.defaults and not fn.args.kw_defaults and not fn.args.args:
    cutout.append(ast.get_source_segment(source,fn))
    lines[fn.lineno-1:fn.end_lineno]=['']*(fn.end_lineno-fn.lineno+1)
  if cutout:
   source=''.join(lines)
   tree=ast.parse(source)
 profiles={};common=[];stains={}
 body=render_statements(tree) if room else tree.body
 for statement in body:
  if (assignment=='assign' and isinstance(statement,ast.Assign) and len(statement.targets)==1
      and isinstance(statement.targets[0],ast.Name) and statement.targets[0].id=='STAINS'):
   stains=ast.literal_eval(statement.value)
   continue
  call=statement.value if isinstance(statement,ast.Expr) else None
  if isinstance(call,ast.Call) and isinstance(call.func,ast.Name) and call.func.id==assignment and not call.keywords:
   try:
    names,*values=[ast.literal_eval(arg) for arg in call.args]
    for name in names.split():profiles[name]=values
    continue
   except (TypeError,ValueError,AttributeError):
    pass
  # Blender and system Python can omit different empty fields in ast.dump.
  common.append(ast.get_source_segment(source,statement) if stable else ast.dump(statement))
 if room and assignment=='assign':profiles=room_profiles(body,profiles)
 if cutout:
  for card in ('leafcards','ricecards'):profiles[card]=[profiles.get('leaf'),key(cutout)]
 for name,stain in stains.items():
  profiles[name]={**stain,'base':profiles[stain['substrate']]}
 return key(common),profiles

def source_name(name,profiles):
 row=profiles.get(name)
 return row['substrate'] if isinstance(row,dict) and 'substrate' in row else name

def soil_paths(source):
 """Same active recipe as the renderer, including its adjacent contact file."""
 source=Path(source)
 split=source.name=='review' and (source.parent/'viewer'/'roomview.py').is_file()
 shaders=source.parent/'kits/materials' if split else source
 viewer=source.parent/'viewer' if split else source
 plan=source.parent/('cities/gideon/soil.json' if split else 'plans/soil.json')
 plan=Path(os.environ.get('SOIL_PLAN',plan))
 return shaders/'soiling.py',viewer/'soil_render.py',shaders/'soil_beds.py',plan,plan.with_name('soil-beds.json'),plan.with_name('soil-fields.json'),shaders/'soil_sources.py',plan.with_name('soil-sources.json')

class Soil:
 """Recipe projected onto a placement. No imports of Blender or build code.

 Retain only the first matching rules and the responses of contributing
 materials. A view-independent settings.soil.sha256 is provenance, never
 proof that a particular camera changed.
 """
 def __init__(self,source,*,room=False):
  shader,render,beds,plan,contacts,fields,local,emissions=soil_paths(source)
  self.doc=json.loads(plan.read_bytes()) if plan.is_file() else {'default':'clean'}
  self.profiles={name:key(values) for name,values in self.doc.get('profiles',{}).items() if name!='clean'}
  self.skip=set(self.doc.get('skip',()))
  common,self.materials=finish_inputs(shader,stable=True,assignment='register',room=room)
  self.materials.update(self.doc.get('materials',{}))
  if 'leaf' in self.materials:
   for card in ('leafcards','ricecards'):self.materials[card]=self.materials['leaf']
  self.program=key([common,*[hashit(p.read_bytes()) if p.is_file() else None for p in (render,beds)]])
  # The strength option preserves the authored calculation at 1x. Only
  # these two exact, tested programme pairs can reuse the prior receipts.
  # All new control values are also bound in the selected camera key.
  previous={
   'c84ce0e8688248300244d27b58822921f70ff26b954876e4c1bfab5d73f817c3':'ea8d60791d92708ed7fbea9e4d612ba0a4fdaa2064c33e31d1c23dd1752f5d6c',
   '0667587f1e9ea580273b2b70e4996010448be6ac006327f8105530299124d223':'32859c0cb9bd97450458f64b09eebc2264085b2f4cb94b5a28e46173b84e4aad',
  }
  self.program=previous.get(self.program,self.program)
  contact=json.loads(contacts.read_bytes()) if contacts.is_file() else {}
  self.beds=[(re.compile(pattern),float(z)) for pattern,z in contact.get('rules',[])]
  self.sources=json.loads(emissions.read_bytes())['sources'] if emissions.is_file() else {}
  self.source_version=hashit(local.read_bytes()) if local.is_file() else None
  self.marks=json.loads(fields.read_bytes())['marks'] if fields.is_file() else []
  self.grids=[(re.compile(pattern),float(pitch)) for pattern,pitch in contact.get('grids',[])]
  self.cache={}

 def preset(self,mesh,section,room=None,force=None):
  if mesh in self.skip:return 'clean'
  if force:return force
  for pattern,name in self.doc.get('roomRules' if room else 'rules',()):
   if re.search(pattern,room or section or '',re.I):return name
  return self.doc.get('default','clean')

 def response(self,mesh,materials,minimum=None):
  # minimum is needed when an invisible range of an otherwise selected
  # mesh sets the foot height. For entire meshes it is already in the bytes.
  tag=(mesh,tuple(sorted(set(materials))),minimum)
  if tag not in self.cache:
   bed=next((z for pattern,z in self.beds if pattern.fullmatch(mesh)),minimum)
   origin=(0.,0.)
   for pattern,pitch in self.grids:
    match=pattern.fullmatch(mesh)
    if match:
     ew,i,ns,j=match.groups()
     origin=(((1 if ew=='E' else -1)*int(i)+.5)*pitch,
             ((1 if ns=='N' else -1)*int(j)+.5)*pitch)
     break
   seam=self.doc.get('seams',{}).get(mesh,0)
   inputs=[self.program,mesh,bed,origin,seam,[(m,self.materials[m]) for m in tag[1]]]
   if mesh in self.sources:inputs.append([self.source_version,self.sources[mesh]])
   if any(origin) and self.marks:
    # One additional metre conservatively includes the outer stone border.
    near=[[x,y,inner,r,label,self.profiles.get(label)] for x,y,inner,r,label in self.marks
          if abs(x-origin[0])<r+pitch/2+1 and abs(y-origin[1])<r+pitch/2+1]
    if near:inputs.append(near)
   self.cache[tag]=key(inputs)
  return self.cache[tag]

 def placement(self,row,piece,room=None,force=None):
  mesh,section=row[0],row[5]
  if mesh in self.skip or not self.profiles or not piece['0']:return None,None
  group=key([row,self.response(mesh,(m for m,_,_ in piece['0']))])
  name=self.preset(mesh,section,room,force)
  return (key([group,self.profiles[name]]) if name!='clean' else None),group

def soil_keys(lit,unlit,groups):
 """Default lit/unlit, plus a compact replay key for any forced preset."""
 active=sorted(a for a,_ in groups if a)
 possible=sorted(b for _,b in groups if b)
 replay=[lit,unlit,key(possible) if possible else None]
 if not active:return lit,unlit,replay
 return key([lit,active]),key([unlit,active]),replay

def surface_input(name,settings,profiles,directory):
 files=[directory/(source_name(name,profiles)+suffix+'.png') for suffix in ('','_n','_s','_r')]
 if name in ('leafcards','ricecards'):files.append(directory/(name+'_a.png'))
 return key([settings,profiles.get(name),[(p.name,hashit(p.read_bytes())) for p in files if p.is_file()]])

def details(city,profiles):
 import numpy as np
 geo=np.memmap('atlas/city0.bin','<f4','r').reshape(-1,8)
 surfaces={}
 for m,v in city['surfaces'].items():
  surfaces[m]=surface_input(m,v,profiles,Path('materials'))
 pieces={}
 for k,row in city['pieces'].items():
  pieces[k]=key([row['hulls'],row['sockets'],[(m,surfaces[m],hashit(geo[i//32:i//32+n].tobytes())) for m,i,n in row['0']]])
 return pieces
def sample(D,views,current):
 import numpy as np
 from PIL import Image
 from sight import field,unit
 from scrutiny import build_hash
 finish,profiles=finish_inputs(Path('src/finish.py'))
 city=json.load(open('atlas/city.json'));parts=details(city,profiles)
 lookup=[key([r,parts[r[0]]]) for r in city['layout']]
 recipe=Soil(root/'src')
 coatings=[recipe.placement(r,city['pieces'][r[0]]) for r in city['layout']]
 lighting=key([finish]+[hashit(render_bytes(Path(f)) if f=='src/render.py' else Path(f).read_bytes()) for f in ['src/render.py','src/light.py','src/film.py','src/filter.py',*(['materials/sky.hdr'] if Path('materials/sky.hdr').exists() else [])]])
 ground=np.array(Image.open('materials/silt.png'))
 soil_finish=key([profiles.get('silt'),*[hashit(p.read_bytes()) for name in ('silt_n','silt_r','earth') if (p:=Path('materials')/(name+'.png')).is_file()]])
 land=D.names.index(('Land','Landscape'));xmin=-663*600/1280;ymax=542*600/1259
 lights=np.asarray(sorted(lamps(city)),dtype=float)
 cache={};unlit={};emitters={};replay={}
 def local(eye,aim,lens):
  eye=np.asarray(eye,dtype=float);aim=np.asarray(aim,dtype=float);fwd=unit(aim-eye)
  right=unit(np.cross(fwd,[0,0,1])) if abs(fwd[2])<.999999 else np.array([1.,0.,0.])
  up=unit(np.cross(right,fwd));g=field(64)
  delta=g[:,0:1]*right+g[:,1:]*up
  d=unit(fwd+delta/max(1,lens));o=np.broadcast_to(eye,d.shape).copy()
  if lens<0:d[:]=fwd;o+=delta*(-lens/36)
  def hit(o,d):
   r=D.rtc.run(o.astype('f'),d.astype('f'),output=1)
   ids=r['geomID'].astype('i');depth=r['tfar'];sel=(ids>=0)&(ids<len(lookup))&(depth<4300)
   pts=o[sel]+depth[sel,None]*d[sel]
   ids=ids[sel];selected=set(ids.tolist());soil=[]
   if land in selected:
    selected.remove(land)
    pos=pts[ids==land]
    xy=np.column_stack([pos[:,0]-xmin,ymax-pos[:,1]])/600
    iy,ix=np.minimum(np.maximum((xy[:,::-1]*ground.shape[:2]).astype(int),0),np.array(ground.shape[:2])-1).T
    soil=[soil_finish,hashit(np.round(pos,3).tobytes()),hashit(ground[iy,ix].tobytes())]
   return pts,selected,soil
  pts,ids,soil=hit(o,d)
  if len(pts):
   sun=unit(np.array([-.58,-.76,1.12]))
   cast=pts[::5]+sun*.018
   _,shadow,earth=hit(cast,np.broadcast_to(sun,cast.shape))
   ids.update(shadow);soil+=earth
  # Include even occluded contact/support objects and very near lamps.
  distance=np.linalg.norm(np.maximum(0,np.maximum(aim-D.bounds[:,1],D.bounds[:,0]-aim)),axis=1)
  ids.update(np.flatnonzero(distance<=3.8).tolist());ids.discard(land)
  base=key([lighting,sorted(lookup[i] for i in ids),soil])
  active=contributing_lamps(D,pts,lights)
  if soil:ids.add(land)
  lit,plain,saved=soil_keys(key([base,lights[active].tolist()]),base,[coatings[i] for i in ids])
  return lit,plain,active,saved
 for name,pose in views.items():
  token=key(pose)
  if token not in cache:cache[token],unlit[token],emitters[token],replay[token]=local(*pose)
 if build_hash()!=current:raise RuntimeError('build changed during dependency survey')
 path=archive(current);path.parent.mkdir(exist_ok=True)
 data=dict(build=current,method=METHOD,lamps=lights.tolist(),emitters=emitters,unlit=unlit,parts=parts,lighting=lighting,cameras=cache,views={k:key(p) for k,p in views.items()})
 data['soil']=dict(profiles=recipe.profiles,views=replay)
 previous=path.parent/'latest'
 if previous.exists():
  old=records(previous.read_text().strip());former=old.get('cameras',{})
  same=[name for name,t in data['views'].items() if former.get(t)==cache[t]]
  unchanged=[k for k,h in parts.items() if old.get('parts',{}).get(k)==h]
  comparable=old.get('method')==METHOD
  unknown=set(views) if not comparable else {name for name,t in data['views'].items() if t not in former}
  change=dict(unverifiedViews=sorted(unknown),previous=old.get('build'),build=current,unchangedParts=unchanged,reusedViews=same,changedViews=sorted(set(views)-set(same)-unknown))
  (root/'Review'/'dependencies-diff.json').write_text(json.dumps(change,indent=1))
  print('Retained',len(unchanged),'part signatures and',len(same),'camera signatures')
 path.with_suffix('.tmp').write_text(json.dumps(data,separators=(',',':')));path.with_suffix('.tmp').replace(path)
 previous.write_text(current)
 records.cache_clear()
 print('Archived geometry and lighting dependencies',len(parts),len(cache),flush=True)
if __name__=='__main__':
 from sight import District
 from scrutiny import build_hash
 sample(District(),json.load(open('survey/checks.json')),build_hash())

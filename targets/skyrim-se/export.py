"""Build portable SSE meshes into a fresh output folder.

Clean, bare stock uses protocol v1. Stained parts use v3 for the whole file.
SOILING=1 writes only requested placement variants. Use --estimate first
for a metadata-only forecast or --estimate-indexed to measure vertex sharing.
Neither estimate writes meshes. Set SOIL_PLAN to select a recipe.
SOIL_STRENGTH is optional for SOILING=1, from 0 (clean) through 2.
The 1x names and readback schema remain the same when unset or one.
"""
import csv,io,json,math,hashlib,struct,subprocess,sys,os,re
from collections import Counter
from functools import lru_cache
from pathlib import Path
import numpy as np
import reservations,finish
from uvpack import pack_uv,area2
out=Path(os.environ.get("MESH_OUT","Data/meshes/Argonia/Gideon"))
writer=Path(os.environ.get('NIF_WRITER',Path(__file__).resolve().parents[2]/'scratch/nifwrite'))
@lru_cache(maxsize=1)
def model_data():
 city=json.loads(Path('atlas/city.json').read_bytes())
 # The master carries ten times the triangles of the game cut and looks no better. It went into the game once because nothing said so.
 if city.get('profile')=='source' and os.environ.get('EXPORT_MASTER')!='1':
  raise ValueError('This was built from the heavy master. Build again with KIT_PROFILE=game (docs/cost.md), or set EXPORT_MASTER=1 for a copy to edit')
 return city
@lru_cache(maxsize=2)
def source(level):
 return np.memmap(f'atlas/city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)

@lru_cache(None)
def local_bounds(key):
 # One local base plane per static, shared by scales, materials and both LODs.
 info=model_data()['pieces'][key]
 level=0 if info['0'] else 1
 xyz=[source(level)[i//32:i//32+n,:3] for _,i,n in info[str(level)] if n]
 return np.min([v.min(0) for v in xyz],0),np.max([v.max(0) for v in xyz],0)

@lru_cache(maxsize=1)
def soil_recipe():
 import soiling
 if not os.environ.get('SOIL_PLAN') and not Path('plans/soil.json').exists():
  fallback=Path(__file__).resolve().parents[1]/'plans/soil.json'
  if fallback.exists():os.environ['SOIL_PLAN']=str(fallback)
 if not Path(os.environ.get('SOIL_PLAN','plans/soil.json')).is_file():
  raise FileNotFoundError('Set SOIL_PLAN to an existing soil recipe')
 return soiling

def soil_strength():
 if 'SOIL_STRENGTH' not in os.environ:return 1.
 import soiling
 return soiling.strength()

def vertex_rgb(key,material,rows,preset):
 if preset=='clean':
  if material not in finish.STAINS:return np.full((len(rows),3),255,'u1')
  return np.rint(finish.pigment(material,rows[:,6:8])*255.).astype('u1')
 soiling=soil_recipe()
 rgb=soiling.rgb(material,rows[:,:3],rows[:,3:6],local_bounds(key),preset,soil_strength(),key=key)
 if material in finish.STAINS:rgb=rgb*finish.pigment(material,rows[:,6:8])
 if (rgb.shape!=(len(rows),3) or not np.isfinite(rgb).all()
     or np.any(rgb<0) or np.any(rgb>1)):
  raise ValueError(('Invalid linear vertex colour',key,material,preset))
 return np.rint(rgb*255.).astype('u1')

def surface_header(stream,key):
 # Companion protocol in writer.cpp. Values travel with the mesh even in isolated exports.
 label=key.encode('ascii')
 stream.write(struct.pack('<I',len(label)))
 stream.write(label)
 stream.write(struct.pack('<ff',*finish.game(key)))
def wedge_key(rows):
 # A vertex on a folded chart can have equal position, normal and UV on
 # both sides, but a single NIF vertex can carry just one tangent frame.
 # pack_uv already guarantees the same winding after half quantisation.
 flip=area2(rows[:,6:8].reshape(-1,3,2))<0
 if flip.all() or not flip.any():return rows
 return np.column_stack((rows,np.repeat(flip,3)))
def weld_key(rows,member=None):
 # A merged mesh welds only within each member, as the member's own mesh does.
 keyed=wedge_key(rows)
 return keyed if member is None else np.column_stack((keyed,member.astype(keyed.dtype)))
def bake(key,scale,distant,preset="clean",*,bundle=None):
 # An isolated clean export can provide (model, read_level, folder, executable).
 # Soil variants use the prepared site and its shared local-bounds cache.
 if bundle is None:model,read,folder,executable=model_data(),source,out,writer
 else:
  if preset!='clean':raise ValueError('Detached transfer requires clean stock')
  model,read,folder,executable=bundle
 if preset!='clean' and soil_strength()==0:preset='clean'
 info=model['pieces'][key];groups=info[str(distant)]
 if preset!='clean':
  from consolidate import require_local_frame
  require_local_frame(key,info)
 if not groups:return
 from tools.navmesh.nif import Nif,collision
 from tools.navmesh.nif_bounds import bounds
 boxes=[]
 if not distant:
  for h in info['hulls']:
   r=np.array(h[6:]).reshape(3,3)
   ext=np.array(h[3:6])*np.linalg.norm(np.diag(scale)@r,axis=0)
   boxes.append([*(scale*h[:3]*70/69.99125),*(ext*70/69.99125),*h[6:]])
 parts=[];points=[];minuv=1e9
 for m,i,n in groups:
  original=read(distant)[i//32:i//32+n]
  v=original.copy()
  v[:,:3]*=70*scale
  v[:,3:6]/=scale
  v[:,3:6]/=np.linalg.norm(v[:,3:6],axis=1,keepdims=True)
  v[:,7]=1-v[:,7]
  assert np.isfinite(v).all(),key
  seams=info.get('seams',{}).get(str(distant),{}).get(m)
  member=np.repeat(np.arange(len(seams)),seams) if seams else None
  from consolidate import chunks
  for start,stop in chunks(len(v),seams,info.get('cut',False)):
   piece=v[start:stop]
   # Per-triangle integer UV shift preserves texel phase while bounding half-float coordinates.
   uv=piece[:,6:].reshape(-1,3,2)
   minuv=min(minuv,pack_uv(uv,key,atlas=m in finish.CUTOUTS))
   color=None
   keyed=weld_key(piece,None if member is None else member[start:stop])
   if preset=='clean' and m not in finish.STAINS:
    verts,index=np.unique(keyed,axis=0,return_inverse=True)
   else:
    # Sample in unscaled local metres, preserving the v1 index order.
    verts,first,index=np.unique(keyed,axis=0,return_index=True,return_inverse=True)
    color=vertex_rgb(key,m,original[start+first],preset)
   verts=verts[:,:8]
   index=index.astype('<u2').ravel()
   parts.append((m,verts,index,color))
   points.append(verts[:,:3])
 if not parts:return
 data=io.BytesIO()
 def num(v):data.write(struct.pack('<I',v))
 mixed=any(m in finish.STAINS for m,_,_,_ in parts)
 num(len(parts))
 for m,v,t,color in parts:
  surface_header(data,m)
  if mixed:
   tex=finish.substrate(m).encode('ascii')
   num(len(tex));data.write(tex);num(int(color is not None))
  num(len(v));num(len(t)//3)
  for a in [v[:,:3],v[:,6:],v[:,3:6]]:data.write(a.tobytes())
  if color is not None:data.write(color.tobytes())
  data.write(t.tobytes())
 num(len(boxes));data.write(np.asarray(boxes,'<f4').tobytes())
 target=slug(key,scale,preset)+('_lod_0' if distant else '')
 folder.mkdir(parents=True,exist_ok=True)
 path=folder/(target+'.nif')
 subprocess.run([str(executable),str(path),"--finish-v3" if mixed else "--finish-v1" if preset=="clean" else "--finish-v2"],check=True,input=data.getvalue())
 raw=path.read_bytes();n=Nif(raw);c=collision(raw);b=bounds(raw)
 assert n.bsver==100 and n.types[0]=='BSFadeNode' and n.types.count('BSTriShape')==len(parts)
 assert len(c.tris)==12*len(boxes),(key,len(c.tris),len(boxes),c.skipped)
 for mat,_,_,_ in parts:
  for ext in ['.dds','_n.dds']:
   assert ('textures\\Argonia\\Gideon\\'+finish.substrate(mat)+ext).encode() in raw
 pts=np.concatenate(points)
 assert np.allclose(b['lo'],pts.min(0),atol=.075) and np.allclose(b['hi'],pts.max(0),atol=.075)
 return [target,len(parts),sum(len(v) for _,v,_,_ in parts),sum(len(t)//3 for _,_,t,_ in parts),len(c.tris),minuv,len(raw)]
def slug(k,s,preset='clean'):
 if not re.fullmatch('[A-Za-z0-9_-]+',preset):raise ValueError(('Invalid preset',preset))
 if preset!='clean':
  # Reserve the final token to avoid an authored preset aliasing a strength.
  if re.search(r'__g[0-9a-f]{16}$',preset,re.I):raise ValueError('Reserved soil preset suffix')
  strength=soil_strength()
  if strength==0:preset='clean'
  elif strength!=1:preset+='__g'+struct.pack('>d',strength).hex()
 return 'ARGGid'+k+('' if np.all(s==1) else '_'+hashlib.sha1(np.asarray(s,'<f8').tobytes()).hexdigest()[:9])+('' if preset=='clean' else '_soil_'+preset)
def plan(soiled=False,*,model=None,precise_growth=False):
 if model is None:model=model_data()
 # roomset symlinks the prepared room atlas into a separate export folder.
 room=None
 painted=soiled and soil_strength()>0
 if painted:
  from consolidate import require_local_frame
  for key,*_ in model['layout']:
   if key not in reservations.NO_MESH:require_local_frame(key,model['pieces'][key])
  soiling=soil_recipe()
  folder=Path('atlas').resolve().parent
  if (folder/'room.json').is_file():room=json.loads((folder/'room.json').read_bytes())['shell']
 variants={};refs=[];names={}
 doors=reservations.door_roles(model)  # leaves hung on a frame's swing socket included
 def add(key,scale,preset):
  name=slug(key,scale,preset)
  identity=(key,tuple(scale),preset)
  for suffix in ('','_lod_0'):
   if names.setdefault((name+suffix).casefold(),identity)!=identity:
    raise ValueError(('Conflicting NIF variant name',name))
  variants[name]=(key,scale,preset)
  return name
 for key,x,y,z,a,section,sx,sy,sz in model['layout']:
  if key in reservations.NO_MESH:continue
  # Uniform scaling can be represented in a Skyrim REFR
  s=np.round([sx,sy,sz],5)
  factor=1.
  if sx==sy==sz:factor=sx;s=np.ones(3)
  elif key in ['Creeper','Ivy'] and sx==sy:
   # Historical city atlases bucket growth scales by hundredths.
   # Detached sites require the authored vertical scale. Preserve an
   # existing stem whenever that bucket passes the placement check.
   factor=sx
   stretch=round(sz/sx,2)
   if precise_growth and abs(factor*stretch-sz)>1e-5:stretch=sz/sx
   s=np.array([1,1,stretch])
  preset=soiling.resolve(section,key,room) if painted else 'clean'
  name=add(key,s,preset)
  refs.append(dict(mesh=name,type='DOOR' if key in doors else 'STAT',slot=doors.get(key),position=[x*70,y*70,z*70],yaw=-a,scale=factor,section=section))
 if not soiled:
  for key in model['pieces']:
   if key not in reservations.NO_MESH:add(key,np.ones(3),'clean')
 return variants,refs

def estimate(variants,indexed=False):
 # Vertex sharing observed on Gideon exteriors was 1.20 / 2.30 vertices
 # per near / far triangle. The optional indexed scan measures sharing on
 # this atlas once per key, before scale transforms. NIF framing remains
 # an estimate based on the existing clean export, including shape names.
 @lru_cache(None)
 def geometry(key):
  info=model_data()['pieces'][key];total=vertices=stained=0
  for level,ratio in enumerate((1.20,2.30)):
   parts=info[str(level)]
   if not parts:continue
   total+=258
   if not level and info['hulls']:total+=452+136*len(info['hulls'])
   for m,offset,n in parts:
    previous=vertices
    total+=362*((n+59999)//60000)+2*n
    if not indexed:
     vertices+=n*ratio/3
     if m in finish.STAINS:stained+=vertices-previous
     continue
    rows=source(level)[offset//32:offset//32+n]
    for first in range(0,n,60000):
     g=rows[first:first+60000].copy()
     g[:,7]=1-g[:,7]
     pack_uv(g[:,6:].reshape(-1,3,2),key,atlas=m in finish.CUTOUTS)
     g[g==0]=0
     keyed=wedge_key(g)
     vertices+=len(np.unique(keyed.view('V'+str(keyed.shape[1]*keyed.itemsize))))
    if m in finish.STAINS:stained+=vertices-previous
  return total,vertices,stained
 def size(key,painted):
  fixed,vertices,stained=geometry(key)
  return fixed+vertices*28+4*(vertices if painted else stained)
 unique={slug(k,s):k for k,s,p in variants.values()}
 clean=sum(size(k,False) for k in unique.values())
 total=sum(size(k,p!='clean') for k,s,p in variants.values())
 return dict(method='indexed' if indexed else 'metadata',geometryScalePairs=len(unique),variants=len(variants),
             presets=dict(Counter(p for k,s,p in variants.values())),
             estimatedCleanBytes=round(clean),estimatedBytes=round(total),
             estimatedOverheadPercent=round((total/clean-1)*100,2) if clean else 0.)

def walk():
 """No city leaves with ground a person falls through or a bank where a stair or a wall belongs."""
 if not Path('survey/district.json').is_file():return
 from lite import walked
 faults=walked.check(walked.city('atlas'),walked.doors(json.loads(Path('survey/district.json').read_text())))
 if faults:raise SystemExit('\n'.join(['Not exported: people walk here',*faults]))
def run(*,estimate_only=False,indexed=False,namespace='gideon'):
 import leaf_transfer
 with leaf_transfer.bindings(leaf_transfer.active(model_data())):
  return _run(estimate_only=estimate_only,indexed=indexed,namespace=namespace)
def _run(*,estimate_only=False,indexed=False,namespace='gideon'):
 reservations.identity('',namespace)
 soiled=os.environ.get('SOILING','0')=='1'
 variants,refs=plan(soiled)
 if estimate_only or indexed or soiled:print(json.dumps(estimate(variants,indexed)),flush=True)
 if estimate_only or indexed:return
 walk()
 reservations.write(model_data(),namespace=namespace)
 with open('Review/readback.csv','w') as stream:
  strength=soil_strength() if soiled else 1.
  report=strength!=1
  cards=set(finish.CUTOUTS)&model_data()['surfaces'].keys()
  if cards:
   from packcheck import decode
   decode.cache_clear()
  w=csv.writer(stream);w.writerow(['mesh','shapes','vertices','tris','collisionTris','minHalfUVArea2','bytes']+(['soilStrength'] if report else [])+(['cutoutTris'] if cards else []))
  for k,s,preset in variants.values():
   for l in [0,1]:
    r=bake(k,s,l,preset)
    if not r:continue
    by_card=Counter()
    for m,i,v in model_data()['pieces'][k][str(l)]:
     if m in cards:by_card[m]+=v//3
    n=sum(by_card.values())
    if n:
     parts=decode(out/(r[0]+'.nif'))[0]
     if {m:len(parts[m])//3 for m in cards if m in parts}!=dict(by_card):
      raise ValueError((k,l,'mask count or material changed'))
    w.writerow(r+([0. if preset=='clean' else strength] if report else [])+([n] if cards else []))
   stream.flush()
 Path('survey/placements.json').write_text(json.dumps(refs,separators=(',',':')))
 print(len(refs),'refs',len(variants),'statics before LOD')
if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser(description=__doc__)
 mode=parser.add_mutually_exclusive_group()
 mode.add_argument('--estimate',action='store_true')
 mode.add_argument('--estimate-indexed',action='store_true')
 parser.add_argument('--namespace',default='gideon',help='Reservation site ID. Pass the same value to stage.draft. Does not change model or texture paths.')
 options=parser.parse_args()
 run(estimate_only=options.estimate,indexed=options.estimate_indexed,namespace=options.namespace)

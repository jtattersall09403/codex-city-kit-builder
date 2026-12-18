import bpy as b,numpy as np,mathutils as mu,os,json,math
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('SPP','4'));s.cycles.use_denoising=False;s.cycles.max_bounces=3
s.render.resolution_percentage=100
# TEXTURE_LIMIT=1024 caps maps for a working look on a small host. Approvals need native maps.
cap=os.getenv('TEXTURE_LIMIT')
if cap:s.render.use_simplify=True;s.cycles.texture_limit_render=cap
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.1
s.world=b.data.worlds.new('Marsh');s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.54,.68,.89,1);bg.inputs[1].default_value=.68
def obj(key,data):
 o=b.data.objects.new(key,data);s.collection.objects.link(o);return o
sun=b.data.lights.new('Afternoon','SUN');sun.energy=3.9;sun.angle=.092;sun.color=(1,.832,.638)
o=obj('West',sun);o.rotation_euler=mu.Vector((.58,.76,-1.12)).to_track_quat('-Z','Y').to_euler()
atlas=Path(os.getenv('ASSEMBLY','atlas'))
data=json.load(open(atlas/'city.json'))
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent))
import finish,soil_render
coats=soil_render.Coats(data,clay=bool(os.getenv('CLAY')))
mats={m:finish.material(b,m) for m in data['surfaces']}
L=int(os.getenv('LEVEL','0'));streams={l:np.memmap(atlas/f'city{l}.bin',dtype='f',mode='r').reshape(-1,8) for l in {L,1}}
# NEAR=metres keeps the master cut around the requested lenses and the far cut
# beyond. The whole district at the near level needs over 16 GB with textures.
near=float(os.getenv('NEAR','0'));local=None
if near and not L:
 poses={}
 for file in (atlas.parent/'survey/views.json',os.getenv('CAMERAS')):
  if file and Path(file).exists():poses.update(json.load(open(file)))
 eyes=np.array([poses[k][j][:2] for k in os.getenv('VIEWS','').split(',') for j in (0,1)])
 local=set();boxes={}
 for k,x,y,z,a,g,sx,sy,sz in data['layout']:
  if k in local:continue
  far=data['pieces'][k]['1']
  if not far:local.add(k);continue
  if k not in boxes:
   q=np.concatenate([streams[1][i//32:i//32+n,:2] for m,i,n in far]);boxes[k]=q.min(0),q.max(0)
  # Distance from each lens and target to the placed footprint of the far cut.
  c,t=math.cos(a),math.sin(a);d=eyes-(x,y);q=np.stack([d[:,0]*c+d[:,1]*t,d[:,1]*c-d[:,0]*t],1)
  lo,hi=np.sort(np.array(boxes[k])*(sx,sy),0)
  if np.linalg.norm(q-q.clip(lo,hi),axis=1).min()<near:local.add(k)
meshes={}
for k,info in data['pieces'].items():
 stream=streams[L if local is None or k in local else 1]
 groups=info[str(L if local is None or k in local else 1)]
 if not groups:continue
 v=np.concatenate([stream[i//32:i//32+n] for m,i,n in groups]);p=np.arange(len(v),dtype='i')
 mesh=meshes[k]=b.data.meshes.new(k)
 # Index identical corners. Attribute seams stay split and face order is
 # unchanged. Duplicating 3 vertices per triangle exhausts the city budget.
 raw=np.ascontiguousarray(v).view('V32').ravel()
 _,first_index,vertex_index=np.unique(raw,return_index=True,return_inverse=True)
 positions=v[first_index,:3].copy()
 mesh.vertices.add(len(positions));mesh.vertices.foreach_set('co',positions.ravel())
 mesh.loops.add(len(p));mesh.loops.foreach_set('vertex_index',vertex_index.astype('i').ravel())
 del raw,positions,first_index,vertex_index
 mesh.polygons.add(len(p)//3);mesh.polygons.foreach_set('loop_start',p[::3].copy())
 mesh.uv_layers.new().data.foreach_set('uv',v[:,6:].copy().ravel())
 for m,i,n in groups:mesh.materials.append(mats[m])
 mesh.polygons.foreach_set('material_index',np.repeat(np.arange(len(groups),dtype='i'),[g[2]//3 for g in groups]))
 mesh.update()
 if k not in ('Land','Water'):
  mesh.polygons.foreach_set('use_smooth',np.ones(len(p)//3,dtype=bool))
  mesh.normals_split_custom_set(v[:,3:6].copy())
 coats.attach(k,mesh,v,groups,lambda m:finish.material(b,m,soiled=True))
soil_settings=coats.settings()
for k,x,y,z,a,g,sx,sy,sz in data['layout']:
 if k not in meshes:continue
 o=obj(k,coats.mesh(k,g));o.location=(x,y,z);o.rotation_euler.z=a;o.scale=(sx,sy,sz)
import sys;sys.path.insert(0,os.path.abspath("src"))
import light;light.apply(s,sun,mats)
if not os.getenv('CLAY') and not os.getenv('NEUTRAL'):
 from dependencies import lamps
 for x,y,z,energy in lamps(data):
  lamp=b.data.lights.new('Oil','POINT');lamp.color=(1,.475,.189);lamp.energy=energy;lamp.shadow_soft_size=.259
  obj('Lamplight',lamp).location=(x,y,z)
if os.getenv('CLAY'):
 grey=b.data.materials.new('Grey');grey.use_nodes=True
 surface=grey.node_tree.nodes['Principled BSDF']
 surface.inputs['Base Color'].default_value=(.31,.294,.274,1);surface.inputs['Roughness'].default_value=.62
 for mesh in meshes.values():
  for j in range(len(mesh.materials)):mesh.materials[j]=grey
 sun.energy=2.84;sun.angle=.119
 sun_obj=b.data.objects['West']
 sun_obj.rotation_euler=mu.Vector((-.81,.26,-.658)).to_track_quat('-Z','Y').to_euler()
cam=s.camera=obj('Lens',b.data.cameras.new('Camera'));cam.data.clip_end=4300;cam.data.clip_start=.035
views={'Approach':((10,-33,4.7),(0,0,6.2),35),'Spandrel':((-4.47,-5.67,1.68),(-1.82,0,3.84),39),'Soffit':((.6,-3.52,1.7),(1.95,.18,4.17),24)}
viewfile=atlas.parent/'survey/views.json'
if viewfile.exists():views.update(json.load(open(viewfile)))
s.render.use_persistent_data=True
first=True
# BEGIN RECEIPT
if atlas!=Path('atlas'):
 import scene_dependencies as provenance
 inputs=provenance.Inputs(Path(__file__).resolve().parent,Path('materials'))
 source_scene=provenance.Scene(atlas,inputs,city=data)
# END RECEIPT
import scrutiny
revision=scrutiny.build_hash() if atlas==Path('atlas') else 'external-'+scrutiny.sha(atlas/'city.json')
if os.getenv('CAMERAS'):views.update(json.load(open(os.getenv('CAMERAS'))))
folder=atlas.parent/'Review'/os.getenv('PASS','01');folder.mkdir(parents=True,exist_ok=True)
for k in os.getenv('VIEWS','Approach,Spandrel,Soffit').split(','):
 pos,aim,focal=views[k];cam.location=pos;cam.rotation_euler=(mu.Vector(aim)-mu.Vector(pos)).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO' if focal<0 else 'PERSP'
 if focal<0:cam.data.ortho_scale=-focal
 else:cam.data.lens=focal
 s.render.resolution_x=int(os.getenv('RES','900'));s.render.resolution_y=int(s.render.resolution_x*.75)
 s.render.filepath=str((folder/(k+'.png')).absolute())
 # BEGIN RECEIPT
 if atlas!=Path('atlas'):
  settings=dict(level=L,grey=bool(os.getenv('CLAY')),neutral=bool(os.getenv('NEUTRAL')),raw=bool(os.getenv('RAW')),
                aspect=s.render.resolution_x/s.render.resolution_y,**soil_settings)
  receipt=source_scene.receipt(views[k],settings)
 # END RECEIPT
 if first:
  if os.getenv('SAVE'):
   b.ops.file.make_paths_relative()
   b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Gideon.blend'),relative_remap=True,compress=True)
  if not os.getenv('RAW'):
   import film;film.setup(s)
  first=False
 if os.getenv('RAW'):b.ops.render.render(write_still=True)
 else:film.render(s)
 if atlas!=Path('atlas'):
  p=Path(s.render.filepath)
  p.with_suffix('.json').write_text(json.dumps(dict(view=k,pose=views[k],revision=revision,image=scrutiny.sha(p),level=L,samples=s.cycles.samples,grey=bool(os.getenv('CLAY'))),indent=1))
  # BEGIN RECEIPT
  note=p.with_suffix('.json')
  details=json.loads(note.read_text())
  details['dependencies']=receipt
  note.write_text(json.dumps(details,indent=1))
  # END RECEIPT
 else:
  scrutiny.captured(k,s.render.filepath,views[k],revision,clay=bool(os.getenv("CLAY")),spp=s.cycles.samples,resolution=s.render.resolution_x,neutral=bool(os.getenv('NEUTRAL')),lod=L,raw=bool(os.getenv('RAW')),**({'near':near} if local is not None else {}),**({'textureLimit':int(cap)} if cap else {}),**soil_settings)

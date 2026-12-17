import bpy as b,numpy as np,mathutils as mu,os,json,math
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('SPP','4'));s.cycles.use_denoising=False;s.cycles.max_bounces=3
s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.1
s.world=b.data.worlds.new('Marsh');s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.54,.68,.89,1);bg.inputs[1].default_value=.68
def obj(key,data):
 o=b.data.objects.new(key,data);s.collection.objects.link(o);return o
sun=b.data.lights.new('Afternoon','SUN');sun.energy=3.9;sun.angle=.092;sun.color=(1,.832,.638)
o=obj('West',sun);o.rotation_euler=mu.Vector((.58,.76,-1.12)).to_track_quat('-Z','Y').to_euler()
atlas=Path(os.getenv('ASSEMBLY','atlas'))
data=json.load(open(atlas/'city.json'))
mats={}
for m,(period,spec,rh) in data['surfaces'].items():
 mat=mats[m]=b.data.materials.new(m);mat.use_nodes=True
 nt=mat.node_tree;n=nt.nodes;bs=n['Principled BSDF'];bs.inputs['Roughness'].default_value=.83-spec*.0027
 if m in ['bronze','iron']:bs.inputs['Metallic'].default_value=.62
 for ext in ['','_n']:
  tex=n.new('ShaderNodeTexImage');tex.image=b.data.images.load(os.path.abspath('materials/'+m+ext+'.png'))
  if ext:
   tex.image.colorspace_settings.name='Non-Color'
   norm=n.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.72
   nt.links.new(tex.outputs[0],norm.inputs['Color']);nt.links.new(norm.outputs[0],bs.inputs['Normal'])
  else:nt.links.new(tex.outputs[0],bs.inputs['Base Color'])
 if m in ('wash','setts','cedar','oak'):
  tex=n.new('ShaderNodeTexImage');tex.image=b.data.images.load(os.path.abspath('materials/'+m+'_s.png'))
  tex.image.colorspace_settings.name='Non-Color'
  wet=n.new('ShaderNodeMapRange');wet.inputs[1].default_value=.16;wet.inputs[2].default_value=.821
  wet.inputs[3].default_value=.72;wet.inputs[4].default_value=.169
  nt.links.new(tex.outputs[0],wet.inputs[0]);nt.links.new(wet.outputs[0],bs.inputs['Roughness'])
  norm.inputs['Strength'].default_value=1.06
  if m in ('cedar','oak'):
   wet.inputs[1].default_value=.042;wet.inputs[2].default_value=.742
   wet.inputs[3].default_value=.61;wet.inputs[4].default_value=.214
   norm.inputs['Strength'].default_value=.91
 if m=='silt':
  uv=n.new('ShaderNodeTexCoord');mul=n.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.inputs[3].default_value=245
  nt.links.new(uv.outputs['UV'],mul.inputs[0]);nt.links.new(mul.outputs[0],tex.inputs[0])
  earth=n.new('ShaderNodeTexImage');earth.image=b.data.images.load(os.path.abspath('materials/earth.png'));nt.links.new(mul.outputs[0],earth.inputs[0])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.67
  nt.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[1]);nt.links.new(earth.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],bs.inputs[0])
 if m=='amber':
  bs.inputs['Emission Color'].default_value=(1,.39,.08,1);bs.inputs['Emission Strength'].default_value=.85
L=int(os.getenv('LEVEL','0'));stream=np.memmap(atlas/f'city{L}.bin',dtype='f',mode='r').reshape(-1,8)
meshes={}
for k,info in data['pieces'].items():
 groups=info[str(L)]
 if not groups:continue
 v=np.concatenate([stream[i//32:i//32+n] for m,i,n in groups]);p=np.arange(len(v),dtype='i')
 mesh=meshes[k]=b.data.meshes.new(k)
 mesh.vertices.add(len(v));mesh.vertices.foreach_set('co',v[:,:3].copy().ravel())
 mesh.loops.add(len(p));mesh.loops.foreach_set('vertex_index',p)
 mesh.polygons.add(len(p)//3);mesh.polygons.foreach_set('loop_start',p[::3].copy())
 mesh.uv_layers.new().data.foreach_set('uv',v[:,6:].copy().ravel())
 for m,i,n in groups:mesh.materials.append(mats[m])
 mesh.polygons.foreach_set('material_index',np.repeat(np.arange(len(groups),dtype='i'),[g[2]//3 for g in groups]))
 mesh.update()
 if k in ('GalleryBay','Knee','WallFont','Order','Colonnade','CloisterArc','Lily','StoneSeat','RingBitt','Capstan','Davit','ReedSign','WallLamp'):
  mesh.polygons.foreach_set('use_smooth',np.ones(len(p)//3,dtype=bool))
  mesh.normals_split_custom_set(v[:,3:6].copy())
for k,x,y,z,a,g,sx,sy,sz in data['layout']:
 if k not in meshes:continue
 o=obj(k,meshes[k]);o.location=(x,y,z);o.rotation_euler.z=a;o.scale=(sx,sy,sz)
import sys;sys.path.insert(0,os.path.abspath("src"))
import light;light.apply(s,sun,mats)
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
if Path('survey/views.json').exists():views.update(json.load(open('survey/views.json')))
s.render.use_persistent_data=True
first=True
import scrutiny
revision=scrutiny.build_hash() if atlas==Path('atlas') else 'external-'+scrutiny.sha(atlas/'city.json')
if os.getenv('CAMERAS'):views.update(json.load(open(os.getenv('CAMERAS'))))
folder=Path('Review')/os.getenv('PASS','01');folder.mkdir(parents=True,exist_ok=True)
for k in os.getenv('VIEWS','Approach,Spandrel,Soffit').split(','):
 pos,aim,focal=views[k];cam.location=pos;cam.rotation_euler=(mu.Vector(aim)-mu.Vector(pos)).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO' if focal<0 else 'PERSP'
 if focal<0:cam.data.ortho_scale=-focal
 else:cam.data.lens=focal
 s.render.resolution_x=int(os.getenv('RES','900'));s.render.resolution_y=int(s.render.resolution_x*.75)
 s.render.filepath=str((folder/(k+'.png')).absolute())
 if first:
  if os.getenv('SAVE'):
   b.ops.file.make_paths_relative()
   b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Gideon.blend'),relative_remap=True,compress=True)
  if not os.getenv('RAW'):
   import film;film.setup(s)
  first=False
 if os.getenv('RAW'):b.ops.render.render(write_still=True)
 else:film.render(s)
 scrutiny.captured(k,s.render.filepath,views[k],revision,clay=bool(os.getenv("CLAY")),spp=s.cycles.samples,resolution=s.render.resolution_x,neutral=bool(os.getenv('NEUTRAL')),lod=L,raw=bool(os.getenv('RAW')))

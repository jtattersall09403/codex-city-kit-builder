"""Render interiors in Blender from a roomset index. Run from Gideon.

blender -b -t 2 --python-exit-code 1 -P src/roomview.py -- atlas/rooms --pass Light01 --raw
Add --only Shopfloor --views Sales Loft to select cameras. Add --first for
one view per room. Omit --raw for the project's optional OIDN pass.
"""
from pathlib import Path
import argparse, json, re, sys
import bpy as b
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))

def obj(scene,key,data):
 o=b.data.objects.new(key,data)
 scene.collection.objects.link(o)
 return o

def material(key,store):
 import finish
 mat=finish.material(b,key)
 nt=mat.node_tree
 if key=='quarry' and store:
  bs=nt.nodes['Principled BSDF']
  diffuse=bs.inputs['Base Color'].links[0].from_socket
  nt.links.new(diffuse,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=5
 return mat

def scene_for(directory,room,args):
 b.ops.wm.read_factory_settings(use_empty=True)
 scene=b.context.scene
 scene.render.engine='CYCLES';scene.cycles.samples=args.spp;scene.cycles.seed=14
 scene.cycles.use_denoising=False;scene.cycles.max_bounces=4
 if args.maps:
  scene.render.use_simplify=True;scene.cycles.texture_limit_render=str(args.maps)
 scene.render.resolution_x=args.res;scene.render.resolution_y=args.res*3//4
 scene.render.resolution_percentage=100;scene.render.use_persistent_data=True
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
 scene.view_settings.exposure=room['exposure']
 scene.world=b.data.worlds.new('Interior');scene.world.color=(.002,.002,.003)
 atlas=directory/'atlas';city=json.loads((atlas/'city.json').read_text())
 mats={m:material(m,room['operator']=='shopfloor') for m in city['surfaces']}
 src=np.memmap(atlas/'city0.bin',mode='r',dtype='<f4').reshape(-1,8)
 meshes={}
 for k,info in city['pieces'].items():
  groups=info['0'];v=np.concatenate([src[i//32:i//32+n] for _,i,n in groups])
  ids=np.arange(len(v),dtype='i')
  mesh=meshes[k]=b.data.meshes.new(k)
  mesh.vertices.add(len(v));mesh.vertices.foreach_set('co',v[:,:3].copy().ravel())
  mesh.loops.add(len(v));mesh.loops.foreach_set('vertex_index',ids)
  mesh.polygons.add(len(v)//3);mesh.polygons.foreach_set('loop_start',ids[::3].copy())
  mesh.uv_layers.new().data.foreach_set('uv',v[:,6:].copy().ravel())
  for m,_,_ in groups:mesh.materials.append(mats[m])
  mesh.polygons.foreach_set('material_index',np.repeat(np.arange(len(groups),dtype='i'),[n//3 for _,_,n in groups]))
  mesh.update();mesh.polygons.foreach_set('use_smooth',np.ones(len(v)//3,dtype=bool))
  mesh.normals_split_custom_set(v[:,3:6].copy())
 for k,x,y,z,a,g,u,v,w in city['layout']:
  o=obj(scene,k,meshes[k]);o.location=(x,y,z);o.rotation_euler.z=a;o.scale=(u,v,w)
 for light in room['lights']:
  area='direction' in light
  lamp=b.data.lights.new('Window' if area else 'Lamp','AREA' if area else 'POINT')
  lamp.color=light['color'];lamp.energy=light['watts']
  o=obj(scene,lamp.name,lamp);o.location=light['position']
  if area:
   lamp.shape='RECTANGLE';lamp.size=light['size'];lamp.size_y=light['sizeY']
   o.rotation_euler=Vector(light['direction']).to_track_quat('-Z','Y').to_euler()
  else:lamp.shadow_soft_size=light['size']
 cam=scene.camera=obj(scene,'Lens',b.data.cameras.new('Lens'))
 cam.data.clip_start=.025;cam.data.clip_end=300
 if not args.raw:
  import film
  film.setup(scene)
 return scene

def run(args):
 index=json.loads((args.root/'index.json').read_text())
 jobs=[];names=set();shells=set()
 for room in index.values():
  shell=room['shell']
  if args.only and shell not in args.only:continue
  directory=args.root/shell;folder=directory/'Review'/args.label
  cameras=[k for k in room['views'] if not args.views or k in args.views]
  if args.first:cameras=cameras[:1]
  if not cameras:continue
  if folder.exists():raise FileExistsError(f'Use a fresh pass label for {folder}')
  jobs.append((room,directory,folder,cameras));names.update(cameras);shells.add(shell)
 if not jobs or set(args.views or [])-names or set(args.only or [])-shells:raise ValueError('unknown room or view')
 for room,directory,folder,cameras in jobs:
  scene=scene_for(directory,room,args);cam=scene.camera
  folder.mkdir(parents=True)
  for k in cameras:
   eye,aim,lens=room['views'][k]
   cam.location=eye;cam.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
   cam.data.lens=lens;scene.render.filepath=str((folder/(k+'.png')).resolve())
   if args.raw:b.ops.render.render(write_still=True)
   else:
    import film
    film.render(scene)
  log=dict(room=room['name'],revision=room['revision'],views=cameras,blender=b.app.version_string,
           spp=args.spp,width=args.res,raw=args.raw,textureLimit=args.maps,exposure=room['exposure'])
  (folder/'pass.json').write_text(json.dumps(log,indent=1))
  print(log,flush=True)

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('root',type=Path);cli.add_argument('--pass',dest='label',required=True)
 cli.add_argument('--res',type=int,default=960);cli.add_argument('--spp',type=int,default=16)
 cli.add_argument('--maps',type=int,default=0,choices=(0,128,256,512,1024,2048,4096,8192),help='optional texture limit for fast previews')
 cli.add_argument('--raw',action='store_true',help='skip external denoising')
 group=cli.add_mutually_exclusive_group()
 group.add_argument('--first',action='store_true');group.add_argument('--views',nargs='+')
 cli.add_argument('--only',nargs='+')
 args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
 if not re.fullmatch('[A-Za-z0-9_-]+',args.label) or args.res<64 or args.spp<1 or args.maps<0:cli.error('invalid pass or render settings')
 run(args)

"""Render interiors in Blender from a roomset index. Run from Gideon.

blender -b -t 2 --python-exit-code 1 -P src/roomview.py -- atlas/rooms --pass Light01 --raw
Add --only Shopfloor --views Sales Loft to select cameras. Add --first for
one view per room. Use --clay or CLAY=1 for geometry without texture detail.
Add --graze left or --graze right to direct a close, low-angle light across
the visible surface at the image centre. Omit --raw for the project's optional OIDN pass.
"""
from pathlib import Path
import argparse, hashlib, json, os, re, sys
import bpy as b
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import soil_render

def obj(scene,key,data):
 o=b.data.objects.new(key,data)
 scene.collection.objects.link(o)
 return o

def material(key,store,*,soiled=False):
 import finish
 mat=finish.material(b,key,soiled=soiled)
 nt=mat.node_tree
 if key=='quarry' and store:
  bs=nt.nodes['Principled BSDF']
  diffuse=bs.inputs['Base Color'].links[0].from_socket
  # The window carries a separate light source. Soil affects diffuse only.
  if soiled:diffuse=nt.nodes['Soil absorption'].inputs[1].links[0].from_socket
  nt.links.new(diffuse,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=5
 return mat

def scene_for(directory,room,args,*,settings=None):
 b.ops.wm.read_factory_settings(use_empty=True)
 scene=b.context.scene
 scene.render.engine='CYCLES';scene.cycles.samples=args.spp;scene.cycles.seed=14
 scene.cycles.use_denoising=False;scene.cycles.max_bounces=4
 scene.render.use_simplify=False
 scene.render.resolution_x=args.res;scene.render.resolution_y=args.res*3//4
 scene.render.resolution_percentage=100;scene.render.use_persistent_data=True
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
 scene.view_settings.exposure=room['exposure']
 scene.world=b.data.worlds.new('Interior');scene.world.color=(.002,.002,.003)
 atlas=directory/'atlas';city=json.loads((atlas/'city.json').read_text())
 coats=soil_render.Coats(city,room=room['shell'],clay=args.clay)
 if settings is not None:settings.update(coats.settings())
 store=room['operator'] in ('shopfloor','homestead','smithy','gaol')
 if args.clay:
  clay=b.data.materials.new('Untextured clay');clay.use_nodes=True
  shader=clay.node_tree.nodes['Principled BSDF']
  shader.inputs['Base Color'].default_value=(.47,.47,.47,1)
  shader.inputs['Roughness'].default_value=.76
  mats=dict.fromkeys(city['surfaces'],clay)
 else:mats={m:material(m,store) for m in city['surfaces']}
 src=np.memmap(atlas/'city0.bin',mode='r',dtype='<f4').reshape(-1,8)
 for k,info in city['pieces'].items():
  groups=info['0'];v=np.concatenate([src[i//32:i//32+n] for _,i,n in groups])
  ids=np.arange(len(v),dtype='i')
  mesh=b.data.meshes.new(k)
  mesh.vertices.add(len(v));mesh.vertices.foreach_set('co',v[:,:3].copy().ravel())
  mesh.loops.add(len(v));mesh.loops.foreach_set('vertex_index',ids)
  mesh.polygons.add(len(v)//3);mesh.polygons.foreach_set('loop_start',ids[::3].copy())
  mesh.uv_layers.new().data.foreach_set('uv',v[:,6:].copy().ravel())
  for m,_,_ in groups:mesh.materials.append(mats[m])
  mesh.polygons.foreach_set('material_index',np.repeat(np.arange(len(groups),dtype='i'),[n//3 for _,_,n in groups]))
  mesh.update();mesh.polygons.foreach_set('use_smooth',np.ones(len(v)//3,dtype=bool))
  mesh.normals_split_custom_set(v[:,3:6].copy())
  coats.attach(k,mesh,v,groups,lambda m:material(m,store,soiled=True))
 for k,x,y,z,a,g,u,v,w in city['layout']:
  o=obj(scene,k,coats.mesh(k,g));o.location=(x,y,z);o.rotation_euler.z=a;o.scale=(u,v,w)
 for light in room['lights']:
  area='direction' in light
  lamp=b.data.lights.new('Window' if area else 'Lamp','AREA' if area else 'POINT')
  lamp.color=(1,1,1) if args.clay else light['color'];lamp.energy=light['watts']*(.18 if args.graze else 1.)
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

def graze(scene,side,eye,aim,fixed=None):
 if fixed is not None:
  if fixed['side']!=side or fixed['watts']<=0 or fixed['radius']<=0:
   raise ValueError('Invalid grazing light reference')
  lamp=b.data.objects.get('Inspection')
  if not lamp:lamp=obj(scene,'Inspection',b.data.lights.new('Inspection','POINT'))
  lamp.location=fixed['source']
  lamp.data.energy=fixed['watts']
  lamp.data.shadow_soft_size=fixed['radius']
  return fixed
 # Orient the inspection key relative to the camera and the actual hit plane.
 graph=b.context.evaluated_depsgraph_get()
 ray=(Vector(aim)-Vector(eye)).normalized()
 hit,p,n,*_=scene.ray_cast(graph,Vector(eye),ray)
 if not hit:raise ValueError('No centre surface for inspection')
 if ray.dot(n)>0:n=-n
 right=ray.to_track_quat('-Z','Y')@Vector((1,0,0))
 tangent=right-right.dot(n)*n
 if tangent.length<.05:tangent=ray.cross(n)
 tangent.normalize()
 if side=='left':tangent.negate()
 direction=(tangent+.24*n).normalized()
 occluded,contact,*_=scene.ray_cast(graph,p+.004*n,direction,distance=1.45)
 distance=min(1.25,(contact-p).length*.8) if occluded else 1.25
 lamp=b.data.objects.get('Inspection')
 if not lamp:lamp=obj(scene,'Inspection',b.data.lights.new('Inspection','POINT'))
 lamp.location=p+.004*n+direction*distance
 lamp.data.shadow_soft_size=.04*distance
 lamp.data.energy=255*distance**2/(2**scene.view_settings.exposure)
 return dict(side=side,point=list(p),normal=list(n),source=list(lamp.location),watts=lamp.data.energy,radius=lamp.data.shadow_soft_size)

from room_review import revision, look

def run(args):
 # BEGIN RECEIPT
 import scene_dependencies as provenance
 inputs=provenance.Inputs(Path(__file__).resolve().parent,Path('materials'))
 # END RECEIPT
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
  if revision(directory)!=room['revision']:raise ValueError('stale geometry for '+room['shell'])
  # BEGIN RECEIPT
  local=provenance.Scene(directory/'atlas',inputs,room)
  # END RECEIPT
  signature=look(directory,room,args.clay,args.raw)
  soil_settings={}
  scene=scene_for(directory,room,args,settings=soil_settings);cam=scene.camera
  inspection={};captures={}
  folder.mkdir(parents=True)
  for k in cameras:
   eye,aim,lens=room['views'][k]
   cam.location=eye;cam.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
   cam.data.lens=lens;scene.render.filepath=str((folder/(k+'.png')).resolve())
   if args.graze:
    frozen=None
    if args.match_light:
     anchor=json.loads(args.match_light.read_text())
     if (anchor['room']!=room['name'] or anchor['captures'][k]['pose']!=room['views'][k]
         or abs(anchor['exposure']-room['exposure'])>1e-5 or anchor['lights']!=room['lights']):
      raise ValueError('Grazing comparisons require the same room, pose, lights and exposure')
     frozen=anchor['graze'][k]
    inspection[k]=graze(scene,args.graze,eye,aim,frozen)
   # BEGIN RECEIPT
   settings=dict(level=0,grey=args.clay,raw=args.raw,graze=args.graze,aspect=args.res/(args.res*3//4),**soil_settings)
   if args.graze:settings['inspection']=inspection[k]
   receipt=local.receipt(room['views'][k],settings)
   # END RECEIPT
   if args.raw:b.ops.render.render(write_still=True)
   else:
    import film
    film.render(scene)
   captures[k]=dict(pose=room['views'][k],sha256=hashlib.sha256(Path(scene.render.filepath).read_bytes()).hexdigest())
   # BEGIN RECEIPT
   captures[k]['dependencies']=receipt
   # END RECEIPT
  log=dict(room=room['name'],revision=room['revision'],views=cameras,blender=b.app.version_string,
           spp=args.spp,width=args.res,raw=args.raw,textureLimit=args.maps,exposure=room['exposure'],
           clay=args.clay,look=signature,graze=inspection,captures=captures,lights=room['lights'],**soil_settings)
  (folder/'pass.json').write_text(json.dumps(log,indent=1))
  print(room['shell'],cameras,'->',folder,flush=True)

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('root',type=Path);cli.add_argument('--pass',dest='label',required=True)
 cli.add_argument('--res',type=int,default=960);cli.add_argument('--spp',type=int,default=16)
 cli.add_argument('--maps',type=int,default=0,choices=(0,128,256,512,1024,2048,4096,8192),help='legacy flag, ignored to preserve native resolution')
 cli.add_argument('--clay',action='store_true',default=os.getenv('CLAY')=='1')
 cli.add_argument('--graze',choices=('left','right'),default=os.getenv('GRAZE'))
 cli.add_argument('--match-light',type=Path,help='Lock grazing source, power and radius to a previous pass.json')
 cli.add_argument('--raw',action='store_true',help='skip external denoising')
 group=cli.add_mutually_exclusive_group()
 group.add_argument('--first',action='store_true');group.add_argument('--views',nargs='+')
 cli.add_argument('--only',nargs='+')
 args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
 if not re.fullmatch('[A-Za-z0-9_-]+',args.label) or args.res<64 or args.spp<1 or args.maps<0:cli.error('invalid pass or render settings')
 if args.match_light and not args.graze:cli.error("--match-light requires --graze")
 if args.maps:print('Requested texture limit ignored. Native material resolution is required.');args.maps=0
 run(args)

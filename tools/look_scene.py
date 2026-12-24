"""Inside Blender: draws the views tools/look.py staged, with the kit's own materials. The sun is high, as at noon in the marsh."""
import json,math,sys,time
from pathlib import Path
import bpy as b,numpy as np
from mathutils import Vector
stage,built,out,spp,width,grey=sys.argv[sys.argv.index('--')+1:];stage,built,out=map(Path,(stage,built,out));sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'kits/materials'),str(built/'src')]
import finish
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=int(spp);c.use_denoising=True;c.max_bounces=4;c.use_adaptive_sampling=True;c.adaptive_threshold=.03
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.35;s.render.use_simplify=True;c.texture_limit_render='2048';s.render.use_persistent_data=True
w=s.world=b.data.worlds.new('w');w.use_nodes=True;g=w.node_tree.nodes['Background'];g.inputs[0].default_value=(.56,.68,.84,1);g.inputs[1].default_value=.95
L=b.data.lights.new('sun','SUN');L.energy=3.9;L.angle=.03;L.color=(1,.87,.7);o=b.data.objects.new('sun',L);o.rotation_euler=Vector((.45,.6,-1.15)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
city=json.loads((stage/'atlas/city.json').read_text());raw=np.memmap(stage/'atlas/city0.bin',mode='r',dtype='<f4').reshape(-1,8);mats={m:finish.material(b,m,built/'materials') for m in city['surfaces']}
if int(grey):
 q=b.data.materials.new('grey');q.use_nodes=True;q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.4,.39,.37,1);mats={m:q for m in mats}
D={}
for k,v in city['pieces'].items():
 if not v['0']:continue
 P=np.concatenate([raw[i//32:i//32+n] for _,i,n in v['0']]);n=len(P);me=D[k]=b.data.meshes.new(k);me.vertices.add(n);me.vertices.foreach_set('co',P[:,:3].ravel());me.loops.add(n);me.loops.foreach_set('vertex_index',np.arange(n,dtype='i4'));me.polygons.add(n//3);me.polygons.foreach_set('loop_start',np.arange(0,n,3,dtype='i4'))
 me.uv_layers.new().data.foreach_set('uv',P[:,6:].ravel());me.polygons.foreach_set('material_index',np.repeat(np.arange(len(v['0']),dtype='i4'),[x[2]//3 for x in v['0']]))
 for m,i,q in v['0']:
  me.materials.append(mats[m])
 if any(m in finish.STAINS for m,_,_ in v['0']):
  C=np.ones((n,4),'f4');a=0
  for m,_,q in v['0']:
   if m in finish.STAINS:C[a:a+q,:3]=finish.pigment(m,P[a:a+q,6:])
   a+=q
  me.color_attributes.new('Pigment','FLOAT_COLOR','CORNER').data.foreach_set('color',C.ravel())
 me.update();me.polygons.foreach_set('use_smooth',np.ones(n//3,bool));me.normals_split_custom_set(P[:,3:6].copy())
for k,x,y,z,a,_,u,v,h in city['layout']:
 if k in D:o=b.data.objects.new(k,D[k]);o.location=(x,y,z);o.rotation_euler.z=a;o.scale=(u,v,h);s.collection.objects.link(o)
cam=b.data.cameras.new('c');cam.clip_start=.04;cam.clip_end=3000;o=s.camera=b.data.objects.new('c',cam);s.collection.objects.link(o);r=s.render;r.resolution_x=int(width);r.resolution_y=round(int(width)*.62);r.image_settings.file_format='JPEG';r.image_settings.quality=88
for k,(eye,aim,lens) in json.loads((stage/'views.json').read_text()).items():
 cam.lens=lens;o.location=eye;o.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler();r.filepath=str(out/(k+'.jpg'));t=time.time();b.ops.render.render(write_still=True);print('shot',k,round(time.time()-t,1),flush=True)

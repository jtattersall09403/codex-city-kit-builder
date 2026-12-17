"""Cycles linear HDR denoising for Debian Blender builds without WITH_OPENIMAGEDENOISE."""
from pathlib import Path
import sys,os,ctypes as c,numpy as np,tempfile,bpy
import subprocess,shutil
temp=tempfile.TemporaryDirectory()
def setup(s):
 s.use_nodes=True
 nt=s.node_tree
 layer=s.view_layers[0]
 layer.cycles.denoising_store_passes=True
 layer.update_render_passes()
 rl=next(n for n in nt.nodes if n.type=='R_LAYERS')
 image=next(n for n in nt.nodes if n.type=='COMPOSITE').inputs[0].links[0].from_socket
 node=nt.nodes.new('CompositorNodeOutputFile');node.base_path=temp.name
 node.format.file_format='OPEN_EXR';node.format.color_depth='32';node.format.color_mode='RGB'
 node.file_slots.clear()
 for k,socket in [('color',image),('albedo',rl.outputs['Denoising Albedo']),('normal',rl.outputs['Denoising Normal'])]:
  node.file_slots.new(k)
  nt.links.new(socket,node.inputs[-1])
def render(s):
 bpy.ops.render.render(write_still=False)
 w,h=s.render.resolution_x,s.render.resolution_y
 buf={};v=np.empty((h,w,4),'f')
 for k in ['color','albedo','normal','output']:
  if k!='output':
   img=bpy.data.images.load(temp.name+'/'+k+'0001.exr')
   img.pixels.foreach_get(v.ravel())
   bpy.data.images.remove(img)
  buf[k]=v[:,:,:3].copy()
 np.save(temp.name+'/data.npy',np.array(list(buf.values())))
 subprocess.run([shutil.which("python"),"src/filter.py",temp.name],env={**os.environ,'PYTHONPATH':str(Path('../scratch/pkgs').resolve())},check=True)
 buf['output']=np.load(temp.name+'/out.npy')
 img=bpy.data.images.new('Denoised',w,h,alpha=True,float_buffer=True)
 v[:,:,:3]=buf['output'];v[:,:,3]=1
 img.pixels.foreach_set(v.ravel());img.save_render(s.render.filepath,scene=s)
 bpy.data.images.remove(img)
 print('Denoised',s.render.filepath,flush=True)

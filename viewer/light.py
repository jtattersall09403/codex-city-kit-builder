"""Cloud-softened skylight, a soft key and aerial perspective. Neutral mode keeps the calibration lighting."""
import bpy as b,os,mathutils as mu
def apply(s,sun,mats):
 if os.getenv('NEUTRAL'):return
 s.view_settings.exposure=.78
 sun.energy=.75;sun.angle=.278;sun.color=(1,.876,.731)
 world=s.world.node_tree;bg=world.nodes['Background']
 tex=world.nodes.new('ShaderNodeTexEnvironment')
 tex.image=b.data.images.load(os.path.abspath('materials/sky.hdr'))
 world.links.new(tex.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.54
 add=world.nodes.new('ShaderNodeMixRGB');add.blend_type='ADD';add.inputs[0].default_value=1;add.inputs[2].default_value=(.724,.768,.804,1)
 world.links.new(tex.outputs[0],add.inputs[1]);world.links.new(add.outputs[0],bg.inputs[0])
 # landscape has independent volume and water materials
 if 'glaze' in mats:
  mat=mats['glaze'].copy();mat.name='Tidal water'
  for obj in s.objects:
   if obj.name.startswith(('Water','Approach')):obj.data.materials[0]=mat
  nt=mat.node_tree;n=nt.nodes;bs=n['Principled BSDF']
  for k in ('Base Color','Normal'):
   for link in list(bs.inputs[k].links):nt.links.remove(link)
  bs.inputs['Base Color'].default_value=(.012,.026,.021,1);bs.inputs['Roughness'].default_value=.124
  bs.inputs['IOR'].default_value=1.333
  coord=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.44
  noise.inputs['Detail'].default_value=4;noise.inputs['Roughness'].default_value=.49
  mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(.58,1.22,1)
  nt.links.new(coord.outputs['Object'],mapping.inputs[0]);nt.links.new(mapping.outputs[0],noise.inputs['Vector'])
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.67;bump.inputs['Distance'].default_value=.116
  nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
 # linear aerial perspective based on optical depth past near focus
 s.use_nodes=True;nt=s.node_tree;nt.nodes.clear()
 n=nt.nodes;rl=n.new('CompositorNodeRLayers');out=n.new('CompositorNodeComposite')
 s.view_layers[0].use_pass_z=True
 factor=n.new('CompositorNodeMapRange');factor.use_clamp=True
 factor.inputs[1].default_value=36;factor.inputs[2].default_value=690
 factor.inputs[3].default_value=.0;factor.inputs[4].default_value=.163
 mix=n.new('CompositorNodeMixRGB');mix.inputs[2].default_value=(.272,.353,.441,1)
 bank=n.new('CompositorNodeMapRange');bank.use_clamp=True
 bank.inputs[1].default_value=370;bank.inputs[2].default_value=613;bank.inputs[4].default_value=.837
 combined=n.new('CompositorNodeMath');combined.operation='ADD'
 nt.links.new(rl.outputs['Depth'],bank.inputs[0]);nt.links.new(bank.outputs[0],combined.inputs[1]);nt.links.new(factor.outputs[0],combined.inputs[0])
 nt.links.new(rl.outputs['Depth'],factor.inputs[0]);nt.links.new(combined.outputs[0],mix.inputs[0]);nt.links.new(rl.outputs[0],mix.inputs[1]);nt.links.new(mix.outputs[0],out.inputs[0])

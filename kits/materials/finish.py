"""Metre-scale surface response. Run after all colour, source height and polish bakes.
Colour is sRGB. Tangent normals, roughness and the game's normal alpha are linear.
GGX roughness and Skyrim gloss/intensity are independent artist targets, not a unit conversion.
"""
from pathlib import Path
from typing import NamedTuple
import json
class Finish(NamedTuple):
 rough:float           # open grain, joint or unburnished region
 smooth:float          # polished high point, puddle or worn edge
 normal:float          # slope scale
 specular:float        # Principled IOR level
 gloss:float           # SSE gloss exponent
 strength:float        # SSE highlight scale
 dark:int              # specular mask (normal alpha)
 bright:int
 metal:float=0

CUTOUTS=('leafcards','ricecards')

profiles={}
def assign(keys,*settings):
 for key in keys.split():profiles[key]=Finish(*settings)
# Saw-cut ends absorb oil. Hardwood shoulders are rubbed, weathered boards lose softer springwood.
assign('oak signpaint greyoak',.91,.61,1.17,.29,8,.32,14,74)
assign('cedar',.88,.58,1.13,.31,10,.36,18,79)
assign('drift',.96,.67,1.21,.26,6,.29,9,65)
assign('endgrain greycross',.97,.73,1.11,.22,5,.24,8,52)
assign('iron',.72,.32,.84,.44,31,.73,53,182,.75)
assign('bronze',.62,.24,.73,.51,52,.9,79,215,.84)
assign('gilt',.65,.24,.60,.51,52,.9,70,220,.86)
assign('freestone ivory',.89,.63,1.07,.37,10,.35,14,66)
assign('ashlar oldstone',.94,.67,1.04,.32,8,.33,12,65)
assign('basalt',.82,.49,1.14,.38,15,.46,21,96)
assign('brick',.95,.74,1.09,.28,6,.26,9,53)
assign('ochre plaster dresochre dreslime',.93,.69,.95,.32,7,.31,11,61)
assign('patina flags courtstone',.86,.54,1.09,.39,12,.43,17,104)
assign('splash damp',.81,.39,1.03,.41,21,.55,29,153)
assign('setts',.79,.083,1.09,.48,46,.81,33,225)
assign('wash',.79,.160,1.09,.48,34,.72,33,214)
assign('fired smoked rooftile',.923,.635,1.14,.3,11,.291,12,83)
assign('wet',.45,.12,.981,.48,44,.81,68,225)
assign('worn',.818,.454,1.139,.37,18,.484,22,129)
assign('clay umber',.85,.51,.99,.39,12,.44,18,104)
assign('moss earth silt',.985,.81,1.04,.22,5,.22,5,38)
assign('leaf',.81,.45,.83,.42,17,.52,16,121)
assign('madder brocade',.91,.67,1.04,.30,7,.29,9,66)
assign('wicker lozenge',.91,.63,1.13,.33,8,.32,9,79)
assign('rush straw cord thatch',.96,.72,1.12,.28,6,.29,7,59)
assign('glaze quarry',.46,.18,.54,.51,66,.81,77,211)
assign('amber',.53,.29,.57,.45,40,.72,42,179)
# A door's woods and metals on one sheet (doorsheet.py): its mask already is each material's own.
assign('doorsheet',1.,0.,1.05,.35,24,.8,0,255)
assign('shadow',.99,.89,.86,.12,4,.13,4,26)

# Logical finishes borrow texture storage. A linear vertex multiplier
# carries colour through the game and both previews. The carrier keeps
# its own name in the stock ledger and inherits the substrate response.
STAINS={'redcedar':{'substrate':'cedar','deep':[162,28,35],'worn':[224,78,68]},
        'ironred':{'substrate':'freestone','deep':[122,30,16],'worn':[227,123,74]},
        'malachite':{'substrate':'freestone','deep':[17,54,47],'worn':[83,124,92]}}
def substrate(m):
 return STAINS[m]['substrate'] if m in STAINS else m

def surfaces(meta,names):
 return {m:list(meta[substrate(m)])+[STAINS[m]] if m in STAINS else meta[m]
         for m in names}

def pigment(m,uv):
 import numpy as np
 spec=STAINS[m]
 # Scrub across springwood. Slow variation through the cut, sharper
 # reinforcement along a grain line. Integer UV repeats preserve colour.
 u,v=np.asarray(uv,float).T*(2*np.pi)
 if spec['substrate']=='freestone':
  # Broken mineral wash with worn patches along the chisel runs.
  wear=np.clip(.39+.10*np.sin(3*u+4*v)+.23*np.sin(19*u-9*v)+.19*np.cos(25*v+11*u),0,1)**1.5
 else:
  wear=(.5-.41*np.cos(u)-.09*np.cos(3*u+v))**2
 rgb=np.asarray(spec['deep'])+(np.subtract(spec['worn'],spec['deep']))*wear[:,None]
 return np.rint(rgb).astype('f')/255.

def material(b,m,root='materials',*,soiled=False):
 """Create the same measured material in room, district or asset lighting."""
 root=Path(root).resolve()
 name=m
 m=substrate(m)
 p=profiles['leaf' if m in ('leafcards','ricecards') else m]
 mat=b.data.materials.new(name);mat.use_nodes=True
 nt=mat.node_tree;n=nt.nodes;bs=n['Principled BSDF']
 bs.inputs['Roughness'].default_value=.5*(p.rough+p.smooth)
 bs.inputs['Metallic'].default_value=p.metal
 bs.inputs['Specular IOR Level'].default_value=p.specular
 def image(name,linear):
  tex=n.new('ShaderNodeTexImage')
  tex.image=b.data.images.load(str(root/(name+'.png')),check_existing=True)
  if linear:tex.image.colorspace_settings.name='Non-Color'
  return tex
 diffuse=image(m,False);normal=image(m+'_n',True)
 if m in ('leafcards','ricecards'):
  coverage=image(m+'_a',True)
  test=n.new('ShaderNodeMath');test.operation='GREATER_THAN'
  test.inputs[1].default_value=.5
  nt.links.new(coverage.outputs[0],test.inputs[0]);nt.links.new(test.outputs[0],bs.inputs['Alpha'])
 norm=n.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=p.normal
 nt.links.new(normal.outputs[0],norm.inputs['Color']);nt.links.new(norm.outputs[0],bs.inputs['Normal'])
 if (root/(m+'_r.png')).is_file():
  rough=image(m+'_r',True)
  nt.links.new(rough.outputs[0],bs.inputs['Roughness'])
 else:rough=None
 result=diffuse.outputs[0]
 if name in STAINS:
  attr=n.new('ShaderNodeVertexColor');attr.layer_name='Pigment'
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
  nt.links.new(result,mix.inputs[1]);nt.links.new(attr.outputs['Color'],mix.inputs[2])
  result=mix.outputs[0]
 if m=='silt':
  uv=n.new('ShaderNodeTexCoord');mul=n.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.inputs[3].default_value=245
  nt.links.new(uv.outputs['UV'],mul.inputs[0])
  earth=image('earth',False)
  for tex in [earth,normal,rough]:
   if tex:nt.links.new(mul.outputs[0],tex.inputs[0])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.67
  nt.links.new(result,mix.inputs[1]);nt.links.new(earth.outputs[0],mix.inputs[2]);result=mix.outputs[0]
 if m=='amber':
  bs.inputs['Emission Color'].default_value=(1,.39,.08,1)
  bs.inputs['Emission Strength'].default_value=.85
 if soiled:
  # Per-corner linear absorption multiplies the diffuse map after any
  # terrain mixing. Keep the independent bump and finish maps untouched.
  attr=n.new('ShaderNodeVertexColor');attr.layer_name='Soil'
  mix=n.new('ShaderNodeMixRGB');mix.name='Soil absorption'
  mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
  nt.links.new(result,mix.inputs[1]);nt.links.new(attr.outputs['Color'],mix.inputs[2])
  result=mix.outputs[0]
 nt.links.new(result,bs.inputs['Base Color'])
 if m!='leafcards':
  # The game draws a face from its front alone. So does the picture: a face turned about shows as the hole it will be.
  out=n['Material Output'].inputs[0];side=n.new('ShaderNodeMixShader')
  nt.links.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'],side.inputs[0]);nt.links.new(bs.outputs[0],side.inputs[1])
  nt.links.new(n.new('ShaderNodeBsdfTransparent').outputs[0],side.inputs[2]);nt.links.new(side.outputs[0],out)
 return mat

def game(key):
 p=profiles[substrate(key)]
 return (p.gloss,p.strength)

def refreshed_fields():
 # These public recipes derive wear from the current colour and relief.
 # Other stocks can supply authored masks, including masked leaf sheets.
 return ('freestone','ivory','basalt','leaf','amber','glaze','madder','shadow','moss','ashlar','flags')

def check_roughness(key):
 # Optional recipes are outside base_fields.generate.
 # Validate their cached finish too without changing stock_refresh's base set.
 if key not in refreshed_fields() and key not in ('gilt','dreslime','dresochre'):return
 from PIL import Image
 path=Path('materials')/(key+'_r.png')
 expected,_=roughness(key)
 with Image.open(path) as actual:
  if actual.mode!='L' or actual.size!=expected.size or actual.tobytes()!=expected.tobytes():
   raise ValueError(f'{key} stale roughness. Restore matching colour, normal and roughness together, or run finish.bake({key!r}) on the current native channels.')

def game_mask(key):
 from PIL import Image
 p=profiles[key]
 path=Path('materials')/(key+'_r.png')
 if not path.exists():raise FileNotFoundError(f'Run src/finish.py to build {path}')
 check_roughness(key)
 # SSE uses specular amplitude in tangent normal alpha. Do not pack roughness there.
 lut=[round(p.dark+(p.bright-p.dark)*min(1,max(0,(p.rough-i/255)/(p.rough-p.smooth)))) for i in range(256)]
 return Image.open(path).convert('L').point(lut)

def roughness(key):
 import numpy as np
 from PIL import Image
 p=profiles[key]
 def plane(name,channel=None):
  with Image.open('materials/'+name+'.png') as im:
   gray=im.getchannel(channel) if channel else im.convert('L')
   if gray.width!=gray.height or gray.width not in (2048,4096):
    raise ValueError((name,gray.size,'native source must be 2K or 4K'))
   return np.asarray(gray,dtype='f')/255
 # Steep incisions and unworked faces remain rough. Separate cut from pigment
 # with local contrast at two physical scales, respecting the wrapped texture seam.
 z=plane(key+'_n','B')
 # Terrain tint is a site macro map. Roughness repeats with the earth normal.
 value=plane('earth' if key=='silt' else key)
 if z.shape!=value.shape:raise ValueError((key,z.shape,value.shape))
 stride=z.shape[0]//1024
 def mean(v,k):
  return (np.roll(v,k,0)+np.roll(v,-k,0)+np.roll(v,k,1)+np.roll(v,-k,1))*.25
 slope=np.sqrt(np.clip(4*z*(1-z),0,1))
 ridge=value-.54*mean(value,3*stride)-.46*mean(value,13*stride)
 ridge=np.clip(ridge/max(.006,float(ridge.std())), -2,2)
 slope=np.clip((slope-slope.mean())/max(.055,float(slope.std())),-2,2)
 wear=.445+.143*ridge-.091*slope
 if Path('materials/'+key+'_s.png').exists():
  mask=plane(key+'_s')
  if key in ('setts','wash'):
   wear=.12*wear+.88*(mask-.109)/.76
  else:wear=.38*wear+.62*(mask-.06)/.774
 if key in ('iron','bronze'):
  from forgeskin import wear as forged_wear
  wear=forged_wear(key,value,wear)
 wear=np.clip(.81*wear+.19*mean(wear,1),0,1)
 r=p.rough-(p.rough-p.smooth)*wear
 im=Image.fromarray(np.rint(r*255).astype('uint8'))
 return im,r

def bake(key):
 import numpy as np
 im,r=roughness(key)
 im.save('materials/'+key+'_r.png',compress_level=2)
 im.save('atlas/'+key+'_r.webp',lossless=True,method=1)
 print(key,'roughness',np.round(np.percentile(r,[5,50,95]),3),flush=True)

def response(key):
 # Use each channel's own packed width. Silt mixes 4K tint with 2K relief.
 from PIL import Image
 widths={}
 for suffix in ('','_n','_r'):
  file=key+suffix+'.webp'
  with Image.open(Path('atlas')/file) as texture:
   widths[file]=texture.width
 return {**profiles[key]._asdict(),'mapSizes':widths}

def main():
 keys=json.loads(Path('materials/index.json').read_text())
 for k in keys:bake(k)
 Path('atlas/response.json').write_text(json.dumps({k:response(k) for k in keys},indent=1))
if __name__=='__main__':main()

def optional_profiles():
 """Sheet responses are activated only when the corresponding bake is requested."""
 return {**{k:profiles['leaf'] for k in CUTOUTS},'steptile':Finish(.94,.45,1,.37,13,.43,12,124)}

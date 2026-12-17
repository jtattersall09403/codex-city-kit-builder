"""Timber in metres, height in millimetres. V follows the stock, the cut end
is centred at (.5,.5). Optional material names always use the same seeds.

    python src/heartwood.py
    python src/heartwood.py oak cedar

Generate roughness afterwards with finish.py as for the other materials.
"""
from pathlib import Path
import argparse,json,os
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image
F=np.float32
TAU=F(2*np.pi)
SPEC={
 'oak':      (.91,41,732011,(96,68,46)),
 'cedar':    (.91,45,492805,(127,92,63)),
 'drift':    (1.93,32,389821,(89,70,55)),
 'endgrain': (.368,27,456208,(100,67,43)),
}
def sat(v):return np.clip(v,0.,1.)
def fract(v):return v-np.floor(v)
def ink(tone,c):return tone[:,:,None]*np.asarray(c,F)
def soft(t):
 t=sat(t)
 return t*t*(3-2*t)

class Field:
 def __init__(self,key,n):
  self.key=key;self.n=n
  self.scale,self.spec,seed,self.base=SPEC[key]
  self.rng=np.random.default_rng(seed)
  self.u=(np.arange(n,dtype=F)[None,:]+.5)/n
  self.v=(np.arange(n,dtype=F)[:,None]+.5)/n
 def noise(self,w,h=None,x=None,y=None):
  # Wrapped source lattice, including its interpolation support.
  h=h or w
  a=self.rng.standard_normal((h,w),dtype=F)
  if x is not None:
   if y is None:y=np.broadcast_to(self.v,x.shape)
   return map_coordinates(a,(y*h,x*w),order=1,mode='grid-wrap')
  tile=Image.fromarray(np.pad(a,2,'wrap'))
  return np.asarray(tile.resize((self.n,self.n),Image.Resampling.BICUBIC,box=(2,2,w+2,h+2)))

def side(f):
 name=f.key;u,v=f.u,f.v;noise=f.noise
 cedar=name=='cedar';drift=name=='drift'
 # Broad sawn growth arcs and taper. Fold the fibres round embedded branches.
 x=u+.0041*noise(6,3)+.0019*noise(14,3)+.00039*noise(39,6)
 knot=np.zeros_like(x);eye=np.zeros_like(x);core=np.zeros_like(x)
 bark=.088*noise(27,23)+.032*noise(72,42)+.008*noise(217,154)
 pith=.22*noise(47,38)+.083*noise(192,118)
 for cx,cy,r in ((.17,.58,.025),(.54,.81,.012),(.712,.212,.016),(.893,.722,.011),(.326,.154,.014)):
  cx+=f.rng.uniform(-.066,.066);cy+=f.rng.uniform(-.091,.091)
  r*=.71 if drift else 1.14 if cedar else 1.
  dx=fract(u-cx+.5)-.5;dy=fract(v-cy+.5)-.5
  rad=np.hypot(dx+.19*dy,dy*.691)/r
  x-=(dx+.19*dy)*1.21*np.exp(-.465*rad**2)
  rad=rad*(1+bark)+.028*pith
  inside=soft((1.06-rad)*7.7)
  knot+=inside
  phase=rad*(r*355)+.231*np.sin(9.2*rad)+pith
  t=fract(phase)
  eye+=(soft((t-.34)*2.21)*soft((1-t)*6.9)-.28)*inside
  core+=soft((.39-rad)*3.4)+soft((rad-.84)*8)*inside
 # The narrow latewood edge, open spring vessels and broken checks occupy
 # one coordinate system. Finer grain turns with each course.
 cycles=154 if cedar else 187 if drift else 125
 broad=noise(11,3)
 gx=x+.00031*noise(165,24)+.000098*noise(499,87)
 ring=gx*cycles+.098*noise(45,7)+.119*noise(67,6,x)+.123*broad
 ring+=1.76*np.sin(TAU*4*x+.51*noise(9,3))
 width=fract(ring)
 band=soft((width-.49)*2.86)*soft((1-width)*13.3)
 edge=soft((width-.81)*11)*soft((1-width)*18)
 # Split bundle widths vary with the damp and dry bands. Fine lines stop
 # and restart over centimetres, avoiding all-over isotropic grit.
 long=noise(488,22,gx)*.82+noise(218,8,gx)*.58
 fibres=noise(1429,87,gx)
 splinters=noise(1739,231,gx)
 dust=noise(1307,948)
 fissure=noise(873,18,gx)+.41*long+.17*splinters
 opening=soft((-fissure-1.14)*2.41)*soft((noise(76,7,gx)+.27)*1.44)
 mouth=soft((-fissure-.61)*1.68)*soft((noise(292,19,gx)+.48)*1.12)
 pores=soft((.91*fibres+.62*splinters+.24*dust-.83)*2.03)*(.39+.61*soft((.56-width)*6))
 rays=0.
 if not cedar:
  slope=v+.0036*noise(8,6)+.00021*noise(204,139)
  rays=soft((noise(87,384,u+.001*long,slope)-1.08)*2.38)*soft((noise(49,24)+.12)*3)
 broad=.68*broad+.51*noise(41,5,x)+.48*noise(83,5,x)
 grain=.55*long+.73*fibres+.48*splinters
 early=band-.25
 pits=pores*(.53 if cedar else 1.)
 scars=opening*(1.34 if drift else .84 if cedar else 1.)
 # Pigment follows growth and exposed fibres. Patches of old wash cling
 # to the ridges, weathered boards carry salt and mud in the open pores.
 wear=soft((.43*noise(25,7)+.39*long+.26*width+.26*fibres+.24*noise(133,23)-.56)*2.1)
 sun=soft((noise(16,5)*.68+.27*long-.13)*1.1)
 tone=1.013+.168*broad+.198*grain+.048*dust-(.38 if cedar else .284)*early
 tone-=.095*edge+.38*scars+.176*mouth+.324*pits
 tone=tone*(1-knot)+knot*(.851+.08*broad+.103*splinters+.072*dust)-.263*eye-.372*core
 tone+=.136*rays
 tint=ink(tone,f.base)
 tint+=ink(broad,(6,-1,-4) if cedar else (4,0,-2))
 tint+=ink(sun,(4,9,12) if drift else (2,4,6))
 tint+=ink(wear,(28,29,29) if drift else (15,14,11))
 # Thin flecks of old mineral wash cling to raised bundles, breaking at
 # checks. Chips stay discontinuous even across a broad stain.
 paint=soft((.61*noise(53,21)+.39*noise(217,104)+.16*dust+.32*grain-.86)*4.31)*wear*(1-opening)
 tint+=ink(paint,(47,44,37) if drift else (35,29,21))
 # Raised latewood, radial fleck and torn vessels appear in both tangent
 # slope and finish. Grooves are rough, polished ridges smoother.
 h=.34*broad+.221*long+.108*fibres+.067*splinters+.037*dust+.141*band+.064*rays+.118*paint
 h+=.069*wear-.89*scars-.148*pits-.187*mouth
 h=(h*(1-knot)+knot*(.197*broad+.046*splinters+.028*dust)-.11*eye-.352*core)
 if drift:h=h*1.97+.188*noise(83,11)
 mask=97+42*band-28*paint+18*long+16*fibres+21*wear-81*scars-49*mouth-58*pits-32*core
 return tint,h,mask

def cross(f):
 # The ring centre stays fixed when the stock rotates. Reflect only the very
 # edge of the tile, where an oversized end can reach its next UV repeat.
 u,v=f.u,f.v;noise=f.noise
 def edge(a):
  d=a-.5
  return d-np.sign(d)*np.maximum(abs(d)-.48,0.)**2*25.
 x,y=edge(u),edge(v)
 coarse=noise(9);mid=noise(77);fine=noise(588);dust=noise(1703)
 guard=soft((.499-np.maximum(abs(u-.5),abs(v-.5)))*17)
 rad=np.hypot(x+(.0045*coarse+.00052*mid)*guard,y+(.0037*noise(7)+.00072*noise(53))*guard)
 repeat=rad*137+.67*noise(7)+.128*noise(21)+.094*mid+.027*fine
 repeat+=1.237*np.sin(52*rad+.416*coarse)
 t=fract(repeat)
 band=soft((t-.49)*2.94)*soft((1-t)*14)
 vessels=soft((.68*fine+.64*dust-.536)*2.1)*(.23+.77*soft((.45-t)*7))
 cracks=np.zeros_like(rad);rays=np.zeros_like(rad)
 # Variable-width checks weaken and fork rather than crossing the whole end.
 jostle=.002*mid+.00073*fine+.00027*dust
 for angle,r0,r1 in [(-2.02,.077,.381),(1.28,.024,.245),(-.51,.062,.291),(.743,.091,.416),(-1.63,.044,.152)]:
  a,b=F(np.cos(angle)),F(np.sin(angle))
  w=x*a+y*b
  d=y*a-x*b+jostle+.016*w*coarse
  fork=soft((.0017-abs(d-.132*(w-r0-.078)))*699)*soft((w-r0-.075)*65)*soft((r0+.119-w)*78)
  cracks+=soft((.0032+.001*mid-abs(d))*377)*soft((w-r0)*28)*soft((r1-w)*19)+.68*fork
 theta=np.arctan2(y,x)
 rays=soft((np.cos(theta*113+np.sin(theta*17)*4.3+.55*mid)-.63)*2.9)*soft((noise(32)+.42)*1.32)*soft((rad-.04)*19)*soft((.473-rad)*21)
 saw=noise(24,1075)*.74+noise(74,431)*.43
 stain=soft((noise(23)*.58+.34*mid+.17*fine-.43)*2.14)
 tone=.996+.102*coarse+.057*mid+.081*saw+.093*fine+.061*dust-.319*(band-.25)
 tone+=.166*rays-.411*vessels-.62*cracks
 tint=ink(tone,f.base)+ink(stain,(19,15,11))
 h=.154*coarse+.072*mid+.032*saw+.059*fine+.028*dust+.091*band-.123*vessels-1.172*cracks+.026*rays+.048*stain
 return tint,h,98+42*band+24*rays+12*saw-63*vessels-129*cracks+17*stain

def bake(key,n):
 f=Field(key,n)
 a,h,mask=cross(f) if key=='endgrain' else side(f)
 return encode(key,f,a,h,mask)

def encode(key,f,a,h,mask):
 """Write native timber maps from a side or cross cut, in millimetres."""
 n=f.n
 a=np.rint(a.clip(1,252)).astype('uint8')
 h=gaussian_filter(h.astype('f'),.43*n/2048,mode='wrap')
 dx,dy=[(np.roll(h,1,axis=i)-np.roll(h,-1,axis=i))*n/(2000*f.scale) for i in (1,0)]
 normal=np.stack([dx,-dy,np.ones_like(dx)],2)
 normal/=np.linalg.norm(normal,axis=2,keepdims=True)
 b=np.rint(127.5+127.49*normal).astype('uint8')
 for tag,arr in (('',a),('_n',b),('_s',np.rint(mask.clip(11,206)).astype('uint8'))):
  im=Image.fromarray(arr)
  im.save('materials/'+key+tag+'.png',compress_level=2)
  if tag!='_s':im.save('atlas/'+key+tag+'.webp',**(dict(lossless=True,method=1) if tag else dict(quality=97,method=2)))
 return [f.scale,f.spec,round(float(h.std()),3)]

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('materials',nargs='*')
 a=parser.parse_args();keys=a.materials or list(SPEC)
 if set(keys)-SPEC.keys():parser.error('Unknown timber')
 n=int(os.environ.get('SIZE',2048))
 if n not in (2048,4096):raise ValueError('Native texture size must be 2048 or 4096')
 file=Path('materials/index.json')
 meta=json.loads(file.read_text())
 for key in keys:
  meta[key]=bake(key,n)
  print(key,meta[key],flush=True)
 file.write_text(json.dumps(meta,indent=1))

"""World-space soil tint from exposure, profile, traffic and moisture. Disposable preview only."""
import numpy as np, json
from scipy.ndimage import gaussian_filter,zoom,distance_transform_edt
from PIL import Image, ImageDraw
from pathlib import Path
def surface(z,city,md,x0,y1):
 n=len(z);r=np.random.default_rng(507)
 def f(k):
  return gaussian_filter(r.standard_normal((n,n),dtype='f'),k)*k*3.46
 def sat(x):return np.clip(x,0,1)
 def expand(a):return zoom(a.astype('f'),3072/n,order=1)
 a=f(12)*.48+f(3)*.36+f(1.5)*.26
 b=f(3)*.29+f(31)*.53
 t=f(.74)*.42+f(3)*.37
 rock=np.hypot(*np.gradient(z))/.5
 base=expand(sat((city+13)/12)+sat((6-md)*.171)*.46)
 damp=expand(sat(1.2-z*.67+.29*a))
 worn=expand(sat((3.21-md+.84*a)*.32))
 incline=expand(sat(rock*2-.49+.17*t))
 dry=expand(sat((z-2)*.114))
 shade=expand(sat((1.24-md*.223)+a*.18))
 raw=expand(a*.092+b*.058+t*.093)
 grain=r.normal(0,.058,raw.shape).astype('f')
 def noise(k):
  return gaussian_filter(r.standard_normal(raw.shape,dtype='f'),k)*k*3.46
 fine=noise(.85);ground=noise(2.17);mid=noise(6.8)
 value=raw+.09*ground+.079*fine+.065*mid+grain
 red=sat(base*.61+worn*.46+dry*.274+value*.92)
 moss=sat(expand(b*.52+a*.42)+ground*.21+mid*.18+.24+.22*incline)
 arr=[]
 for i in range(3):
  tint=np.full(raw.shape,[64,68,43][i],dtype='f')
  for factor,rgb in [(red,[110,68,44]),(incline,[84,69,55]),(moss,[58,68,37]),(worn,[129,95,68]),(damp,[49,48,38])]:
   tint+=(rgb[i]-tint)*factor
  arr.append(np.uint8(np.clip(tint*(1+value),1,240)))
 img=Image.fromarray(np.stack(arr,2));img.save('materials/silt.png',compress_level=1)
 img.save('atlas/silt.webp',quality=93)
 Image.open('materials/earth_n.png').save('materials/silt_n.png')
 Image.open('materials/earth_n.png').resize((1024,1024)).save('atlas/silt_n.webp',quality=88)
 p=Path('materials/index.json');d=json.loads(p.read_text());d['silt']=[600,41,1.146];p.write_text(json.dumps(d,indent=1))

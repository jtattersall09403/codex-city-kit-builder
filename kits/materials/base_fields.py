"""Shared native substrate sources. Invoke once in a fresh process."""
from surface_core import *

def generate(selected=None,emit=out):
 # Always advance all masonry draws even on a selective bake.
 def write(k,*args):
  if selected is None or k in selected:emit(k,*args)
 from mossbed import recipe as cushion
 from material_cuts import recipe as cut, SEEDS
 def worked_map(k,rgb,scale,spec):
  h,value,cast=cut(k,N)
  write(k,rgb,h,value,scale,spec,cast)
 for k,rgb in dict(freestone=(160,147,128),ivory=(207,201,176),basalt=(87,83,79),ochre=(181,126,92),plaster=(198,175,145),moss=(79,96,39),earth=(105,97,72),leaf=(62,87,33)).items():
  if k in SEEDS:worked_map(k,rgb,2,24)
  elif k=='moss':write(*cushion(N))
  else:write(k,rgb,rock*(.45 if k=='plaster' else 1),t,2,24,lichen)
 for key,rgb,rows,cols,depth in [('ashlar',(130,126,120),6,3,9),('brick',(153,94,71),15,6,6),('flags',(139,131,116),7,5,11)]:
  X=u*cols+mid*.005+fine*.002
  Y=v*rows+mid*.01+fine*.002
  j=np.floor(Y).astype(int)%rows
  X+=j%2*.5
  X+=rng.uniform(-.12,.12,rows).astype('f')[j]
  ix=np.floor(X+.5).astype(int)%cols
  rand=rng.normal(0,.04,(rows,cols)).astype('f')
  X+=rand[j,ix]
  d=np.minimum((.5-abs(fract(X)-.5))/cols,(.5-abs(fract(Y)-.5))/rows)*2000
  d-=chip*9+sat(-coarse-mid-1)*4
  a=sat((d-2)/8)
  h=rock*.87+depth*np.sqrt(a)+rand[j,np.floor(X).astype(int)%cols]*32
  write(key,rgb,h,t*(.60+.40*a+rand[j,np.floor(X).astype(int)%cols]*2.25),2,27,lichen)
 for k,rgb in dict(madder=(104,34,26),shadow=(28,24,24),glaze=(70,92,91),amber=(225,151,75)).items():
  worked_map(k,rgb,1,123 if k=='glaze' else 21)

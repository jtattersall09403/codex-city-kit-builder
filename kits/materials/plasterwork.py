"""Gideon's two plasters, painted by the shared recipe (kits/core/sheets/plaster.py) in the city's own colours.

    cd work/Gideon && python src/plasterwork.py [plaster] [ochre]

The kit lays these sheets anyhow, at any height and turned with each wall, so rain from the eaves and damp at the foot are left out:
a sheet with either has a top and a bottom.
Fine rain streaks that repeat stand in for them. The repeat stays 3.6 m, so no model changes. Run after native_large.py."""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent))
from sheets.field import ease,noise
from sheets.plaster import Plaster,plaster
BRICK=dict(beneath='brick',beneathcolour=(142,83,59),joint=(98,90,72))
# The float leaves long low sweeps: above a trowel of about .4 its ridges light up as creases, and a lit room reads as crumpled paper.
COATS={
 # Limewash the colour of river sand, brushed on; the ochre it was painted before shows at the edges of each loss.
 'plaster':Plaster(base=(218,190,144),under=(164,126,88),washes=(((182,132,88),.5),),brush=1.1,trowel=.28,drift=.13,flaked=.04,fallen=.005,mends=.02,cracks=.35,depth=1.3,grain='white_plaster_rough_01',seed=31,**BRICK),
 # Red ochre in lime, floated on and older: more of it is gone, down to the brick here and there.
 'ochre':Plaster(base=(180,122,86),under=(136,94,66),washes=(((150,92,62),.5),),brush=.15,trowel=.03,drift=.12,flaked=.022,fallen=.003,mends=.02,cracks=.4,depth=1.3,grain='grey_plaster_03',seed=47,**BRICK)}
SCALE=3.6
def srgb(a):return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
def lay(key,meta,root=Path('.')):
 """Colour, normal and browser copies of one coat; its roughness follows in finish.py from these two."""
 c,h,_,metres=plaster(COATS[key]);h=h*1000*SCALE/metres;n=len(h);g=n/(2000*SCALE)
 wet=ease(noise(COATS[key].seed+900,5,260,.8,stretch=22.,shape=(n,n))+.7*noise(COATS[key].seed+901,3,40,1.2,stretch=5.,shape=(n,n)),.1,2.6)
 c=c*(1-wet[...,None]*np.array([.20,.19,.17],'f4'))
 dx=(np.roll(h,1,1)-np.roll(h,-1,1))*g;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*g;k=127.49/np.sqrt(1+dx*dx+dy*dy)
 for suffix,a in (('',srgb(c.clip(0,1))*255),('_n',np.stack([127.5+k*dx,127.5+k*dy,127.5+k],-1))):
  im=Image.fromarray(a.clip(0,255).astype('u1'));im.save(root/f'materials/{key}{suffix}.png',compress_level=2)
  im.save(root/f'atlas/{key}{suffix}.webp',**(dict(lossless=True,method=1) if suffix else dict(quality=97,method=2)))
 meta[key]=[SCALE,meta[key][1],round(float(h.std()),3)]
 lum=srgb(c)@np.array([.299,.587,.114]);print(key,'contrast',round(float(lum.std()/lum.mean()),3),'middle',round(float(np.median(lum)*255)),'height mm',meta[key][2],flush=True)
if __name__=='__main__':
 index=Path('materials/index.json');meta=json.loads(index.read_text())
 for key in sys.argv[1:] or COATS:lay(key,meta)
 index.write_text(json.dumps(meta,indent=1))

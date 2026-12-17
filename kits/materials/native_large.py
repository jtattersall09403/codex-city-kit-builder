"""Bake the wide repeats at 4096², including native browser maps and optional DDS.
Run after the small repeats: python src/native_large.py --game
Optional material names select a subset without changing the field or seed.
The paired heights are millimetres. Compute 256 lines at a time for the colour
and relief, then differentiate and filter the entire wrapped height field.
"""
from pathlib import Path
import argparse,json,resource,time
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import finish
N=4096
KEYS=('oldstone','splash','damp','brick','ochre','plaster','clay','umber','setts','wash')
BASE=dict(oldstone=(145,137,125),splash=(81,81,67),damp=(93,90,80),brick=(142,83,59),
 ochre=(177,127,96),plaster=(203,183,151),clay=(149,82,54),umber=(109,69,49),
 setts=(105,96,86),wash=(123,112,97))
F=np.float32
def sat(a):return a.clip(0,1)
def fract(a):return a-np.floor(a)
def rgb(a):return np.asarray(a,dtype=F)
def ink(a,c):return a[:,:,None]*rgb(c)
def noise(seed,x,y=None):
 # Bicubic filtering gets two periodic samples of support beyond every edge.
 r=np.random.default_rng(seed)
 a=r.standard_normal((y or x,x),dtype=F)
 im=Image.fromarray(np.pad(a,2,'wrap'))
 return np.asarray(im.resize((N,N),Image.Resampling.BICUBIC,box=(2,2,x+2,(y or x)+2)))
def fields():
 # The small relief is tied to coarse grain, not a sharpening filter on the colour.
 coarse=.6*noise(1,4)+.48*noise(2,9)+.35*noise(3,21)
 mid=.8*noise(4,37)+.54*noise(5,81)+.39*noise(6,157)
 fine=.7*noise(7,286)+.5*noise(8,580)+.31*noise(9,1139)
 grain=noise(10,1747)*.74+noise(11,2861)*.42
 return coarse,mid,fine,grain
def extras(key):
 if key in ('oldstone','splash','damp'):
  return noise(14,41,4)*.67+noise(15,85,3)*.41+noise(16,179,11)*.26,noise(17,9),noise(18,31)
 if key in ('brick','plaster','ochre'):
  k=KEYS.index(key)*100
  return noise(k,56,4)*.71+noise(k+1,124,9)*.32,noise(k+2,5)*.63+noise(k+3,13)*.32+noise(k+4,24)*.27
 if key in ('clay','umber'):return (noise(24,7),)
 return (noise(25,18),)
def course(key,scale,u,v,coarse,mid,fine,grain,*aux):
 k=KEYS.index(key)
 stone=k<3
 rng=np.random.default_rng(453 if stone else 137+k)
 def rough(shape):return rng.standard_normal(shape,dtype=F)
 colour=BASE[key]
 pits=sat(-fine-.65*mid-1.1)
 chip=sat(-mid*.6-fine*.43-.25*coarse-.48)
 rock=coarse*1.3+mid*.55+fine*.156-pits*.72-chip*.42
 moss=ink(sat(mid*.7+coarse*.65+.55*fine-1.02),(-14,-2,-27))
 grit=sat(-grain-1.233+.53*fine+.32*mid)
 # Cohesive grains, granular losses and pinholes. Distinct amplitude on fired clay,
 # dressed bedding, plaster and wetted paving.
 grains=.074*grain-.271*grit
 if stone:
  x=u*7+mid*.003+fine*.0015+coarse*.004
  y=v*12+(mid*.003+fine*.0015+coarse*.004)*1.7
  j=np.floor(y).astype('i')%12
  x+=rng.random(12,dtype=F)[j]
  x+=rng.uniform(-.125,.125,(12,7)).astype('f')[j,np.floor(x+.14).astype('i')%7]
  i=np.floor(x).astype('i')%7
  d=np.minimum((.5-abs(fract(x)-.5))/7,(.5-abs(fract(y)-.5))/12)*4000
  erosion=sat(.39*coarse-.54*mid+.31*fine-.14)
  d-=2+9*erosion+11*chip
  a=sat(d/9)
  drip,bleed,vugs=aux
  stains=sat(drip*.7+coarse*.5+bleed*.38+mid*.23-.28)
  lime=sat(.5*bleed+.27*fine+.33*mid-.31)
  chips=sat(vugs*.75+fine*.6+mid*.6-.92)
  h=rock*1.94+10.5*np.sqrt(a)+rough((12,7))[j,i]*1.67-2*chips
  # A single stone batch. Keep small value differences in the cut faces,
  # with the mineral colour carried across joints by the weathering field.
  face=.048*np.tanh(rough((12,7))*.93)[j,i]
  tint=1+coarse*.052+mid*.068+fine*.071+face*a-.32*(1-a)-.09*chips-.26*stains+.18*lime
  if key=='splash':tint-=drip*.112+.21*stains
  # Cool lime bloom and a muted deposit where water collects in worn stone.
  deposit=sat(.62*stains+.45*erosion+.27*drip+.12*fine-.39)
  color=ink(tint,colour)+ink(stains,(-9,-7,-7))+ink(lime,(-3,-1,2))+ink(deposit,(-12,-9,-15))
  # Open aggregate at joints, less pronounced on the wet face.
  grains*=1.42-.59*a
 elif k<=5:
  x=u*10+.007*mid+.005*fine;y=v*26+.014*mid+.007*fine
  j=np.floor(y).astype('i')%26
  x+=(j%2).astype(F)*.5+rng.uniform(-.113,.113,26).astype(F)[j]
  i=np.floor(x).astype('i')%10;dev=rough((26,10))[j,i]
  d=np.minimum(.1*(.5-abs(fract(x)-.5)),(.5-abs(fract(y)-.5))/26)*scale*1000
  d-=chip*11+sat(-mid-fine-1)*6
  runs,loss=aux
  if key=='brick':
   joint=sat((d-4)/8)**.53
   raw=.927+.083*coarse+.094*mid+.072*fine-.119*chip-.102*pits-.052*runs
   rem=sat((loss+.071*fine-.964+.107*mid)*13)
   color=ink(raw*(1+.113*dev)*joint,colour)+ink(raw*(1-joint),(127,109,90))
   color=color*(1-rem[:,:,None])+ink(rem*raw,(185,153,119))+moss
   h=(rock*1.15+joint*(10.1+dev*2.034)-chip*3)*(1-rem)+rem*(15.5+.68*rock)
   grains*=1.28-.54*joint
  else:
   joint=sat((d-1.8)*.106)**.58
   bloom=sat(.55*mid+.48*coarse+.31*fine-.766)
   failure=loss+.162*runs-.244*mid+.136*fine+chip*.35-(.92 if key=='ochre' else 1.093)
   exposed=sat(failure*14);repair=sat((failure+.119)*9)-exposed
   tone=.942+.062*mid+.059*fine+.074*coarse-.127*pits-.148*chip+.083*bloom-.066*runs
   back=ink(.937+.14*dev+.121*mid+.081*fine+.103*coarse-.163*runs,(145,83,59))
   back=back*joint[:,:,None]+ink(tone*(1-joint),(98,90,72))
   color=(1-exposed[:,:,None])*(ink(tone,colour)+moss)+exposed[:,:,None]*back+ink(repair,(17,23,18))
   h=rock*1.46+.33*mid-1.12*chip-exposed*(19.5-9*joint+dev*1.06)-3.83*repair
   grains*=.53+.49*repair+.33*exposed
 elif k<8:
  x=u*11+mid*.012;y=v*8+mid*.009+.014*coarse
  row=np.floor(y).astype('i')%8;col=np.floor(x).astype('i')%11
  diff=rough((8,11))[row,col]
  pan=np.cos(x*np.pi*2);lip=sat(fract(y)*19)*sat((1-fract(y))*33)
  soil=sat(aux[0]*.46+mid*.347+fine*.14+.173*pan-.267)
  tint=.836+.123*diff+.144*pan+.16*lip+.114*mid+.062*fine+.084*coarse-.17*soil
  color=ink(tint,colour)+moss+ink(soil,(-26,1,-6))
  h=14*pan+17.1*fract(y)+lip*6+rock*.927+2.1*diff
  grains*=.48+.64*soil
 else:
  n,m=(14,11) if key=='setts' else (7,5)
  x=u+.0048*coarse+.0027*mid+.0017*fine
  y=v+.003*coarse+.0019*mid+.0011*fine
  y+=.027*np.sin(y*np.pi*4)
  j=np.floor(y*n).astype('i')%n
  x=x*m+2*rng.random(n,dtype=F)[j]
  x+=rng.uniform(-.293,.293,(n,m)).astype(F)[j,np.floor(x+.5).astype('i')%m]
  i=np.floor(x).astype('i')%m
  rx=abs(fract(x)-.5)*2;ry=abs(fract(y*n)-.5)*2
  d=(1-(rx**6+ry**6)**(1/6))*(500*scale/n)-5-11*chip
  crown=sat(d/24)**.45
  wet=sat(.69-.29*coarse+.127*mid-.68*chip)
  seams=sat(1-d/9)
  h=13*crown+(1-.66*wet)*(mid*.79+fine*.327-2*pits+rock)+1.8*rough((n,m))[j,i]*crown
  growth=sat(.52*aux[0]+.39*fine+.68*mid+.89*seams-.73)
  tint=.825+.129*mid+.116*coarse+.118*fine-.134*pits-.266*chip-.22*growth+.12*crown-.23*seams-.145*wet+.062*rough((n,m))[j,i]
  color=ink(tint,colour)+ink(rough((n,m))[j,i],(4,1,-1))+ink(growth,(-11,7,-18))+ink(seams,(11,1,-8))
  grains*=1.27-.71*wet
  mask=58+wet*115+24*crown-43*seams+6*grain-16*grit
  # A thin film on worn crowns survives where the exposed shoulder drains.
  # Keep joint roughness, aggregate and chips. Only remap local wetness.
  mask=mask.clip(5,229).astype('uint8')
  if key=='setts':
   mask=np.interp(mask,[5,16,78,110,141,166,189,207,229],[5,16,74,132,185,212,226,229,229])
  else:
   mask=np.interp(mask,[5,16,78,110,141,166,187,202,229],[5,16,65,96,133,163,194,222,229])
 return h+grains,color+ink(grain*.033-grit*.086,colour),mask if k>=8 else None
def field_maps(key,meta,common):
 scale=meta[key][0];aux=extras(key)
 rgbmap=np.empty((N,N,3),dtype='uint8')
 height=np.empty((N,N),dtype=F)
 mask=np.empty((N,N),dtype='uint8') if key in ('setts','wash') else None
 axis=np.arange(N,dtype=F)/N
 for y in range(0,N,256):
  sl=slice(y,y+256)
  h,c,p=course(key,scale,axis[None,:],axis[sl,None],*[f[sl] for f in (*common,*aux)])
  height[sl]=h;rgbmap[sl]=c.clip(1,252)
  if mask is not None:mask[sl]=p.clip(5,229)
 del aux
 if mask is not None:Image.fromarray(mask).save('materials/'+key+'_s.png',compress_level=2)
 image=Image.fromarray(rgbmap)
 image.save('materials/'+key+'.png',compress_level=2)
 image.save('atlas/'+key+'.webp',quality=97,method=2)
 del image,rgbmap,mask
 gaussian_filter(height,.8,mode='wrap',output=height)
 meta[key][2]=round(float(height.std()),3)
 # Finite differences keep a +V upward normal. dds.py converts once at export.
 dx=(np.roll(height,1,1)-np.roll(height,-1,1))*(N/(2000*scale))
 dy=(np.roll(height,-1,0)-np.roll(height,1,0))*(N/(2000*scale))
 norm=127.49/np.sqrt(1+dx*dx+dy*dy)
 normal=np.stack([127.5+norm*dx,127.5+norm*dy,127.5+norm],axis=-1).astype('uint8')
 image=Image.fromarray(normal)
 image.save('materials/'+key+'_n.png',compress_level=2)
 image.save('atlas/'+key+'_n.webp',lossless=True,method=1)
 print(key,'height std mm',meta[key][2],'density',round(N/scale,1),flush=True)

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('keys',nargs='*',help='Default: all wide repeats')
 parser.add_argument('--game',action='store_true')
 args=parser.parse_args()
 selected=args.keys or KEYS
 if set(selected)-set(KEYS):parser.error('Choose from '+', '.join(KEYS))
 index=Path('materials/index.json')
 meta=json.loads(index.read_text())
 common=fields()
 for name in selected:
  start=time.time()
  field_maps(name,meta,common)
  finish.bake(name)
  if args.game:
   from dds import emit
   emit(name,False);emit(name,True)
  for suffix in ('','_n','_r'):
   paths=[Path('materials')/(name+suffix+'.png'),Path('atlas')/(name+suffix+'.webp')]
   if args.game and suffix!='_r':paths.append(Path('Data/textures/Argonia/Gideon')/(name+suffix+'.dds'))
   for path in paths:
    with Image.open(path) as im:assert im.size==(N,N),path
  print(name,'seconds',round(time.time()-start,1),'peak KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
 index.write_text(json.dumps(meta,indent=1))
if __name__=='__main__':main()

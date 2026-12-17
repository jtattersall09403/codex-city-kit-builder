"""Analytic, tileable, metre-calibrated surface library. Heights are millimetres."""
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
import json,os
from pathlib import Path
N=int(os.environ.get('SIZE',2048))
if N not in (2048,4096):raise ValueError("Native texture size must be 2048 or 4096")
rng=np.random.default_rng(73082)
v,u=np.indices((N,N),dtype='f')/N
def noise(f,g=None):
 g=g or f
 return map_coordinates(rng.standard_normal((g,f),dtype='f'),[v*g,u*f],order=3,mode='grid-wrap')
def sat(a):return np.clip(a,0,1)
def fract(x):return x-np.floor(x)
def out(k,rgb,h,tint,scale=2,spec=34,color=None):
 a=np.clip(np.array(rgb,dtype='f')*tint[:,:,None]+(color if color is not None else 0),1,252).astype('uint8')
 h=gaussian_filter(h.astype('f'),.8,mode='wrap')
 dx,dy=[(np.roll(h,1,axis=i)-np.roll(h,-1,axis=i))*N/(2000*scale) for i in (1,0)]
 n=np.stack([dx,-dy,np.ones_like(dx)],2)
 n/=np.linalg.norm(n,axis=2,keepdims=True)
 b=(127.5+127.49*n).astype('uint8')
 Image.fromarray(a).save('materials/'+k+'.png',compress_level=2)
 Image.fromarray(b).save('materials/'+k+'_n.png',compress_level=2)
 Image.fromarray(a).save('atlas/'+k+'.webp',quality=97,method=2)
 Image.fromarray(b).save('atlas/'+k+'_n.webp',lossless=True,method=1)
 meta[k]=[scale,spec,round(float(h.std()),3)]
 print(k,meta[k],flush=True)
meta={}
coarse=noise(4)*.6+noise(9)*.48+noise(21)*.35
mid=noise(37)*.8+noise(81)*.54+noise(157)*.39
fine=noise(286)*.7+noise(580)*.5+rng.standard_normal(u.shape,dtype='f')*.42
pits=sat(-fine-.65*mid-1.1)
chip=sat(-mid*.6-fine*.43-.25*coarse-.48)
rock=coarse*1.3+mid*.55+fine*.156-pits*.72-chip*.42
t=1+.065*coarse+.049*mid+.046*fine-.095*pits-.043*chip
lichen=sat(mid*.7+coarse*.65+.55*fine-1.02)[:,:,None]*np.array([-14,-2,-27],dtype='f')

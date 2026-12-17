"""Tileable woven cane, wet planking, twisted cord, braided border and leaf thatch."""
from pathlib import Path
from math import tau
import numpy as np,json
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
# Import only generator definitions without repeating all earlier exports
from surface_core import *
meta.update(json.load(open('materials/index.json')))
def material():
 x=u*32+.061*noise(9,5)+.033*mid
 y=v*48+.069*noise(5,7)+.035*mid
 xi=np.floor(x).astype(int)%32;yi=np.floor(y).astype(int)%48
 a=(xi+yi)%2
 dx=np.sin(np.pi*fract(x));dy=np.sin(np.pi*fract(y))
 fi=np.where(a,dx,dy);lo=np.where(a,dy,dx)
 texture=np.where(a,noise(305,6),noise(7,356))
 bent=sat(fi*4.1)*sat(lo*2.4)
 h=1.9*lo+2.1*fi+texture*.59+bent*3.05+fine*.223
 shade=.49+.22*bent+.17*fi+.097*lo+.16*a+.051*texture+.091*coarse+.12*fine+np.where(a,rng.normal(0,.097,32)[xi],rng.normal(0,.088,48)[yi])
 out('wicker',(146,112,76),h,shade,1.48,32,lichen)
 # Continuous stepped lozenge woven across the weft. Two interlaced outlines.
 ax=np.floor(u*96);ay=np.floor(v*96)
 p=abs((ax+ay)%24-12);q=abs((ax-ay)%24-12)
 d=np.minimum(p,q)
 color=np.array([[37,69,65],[193,127,53],[55,45,32],[138,84,37],[132,159,138]],'f')
 idx=np.select([d<3,d<4,d<6,d<7,d==10],[0,2,1,2,4],0)
 out('lozenge',(1,1,1),h*.53+d*.067,np.zeros_like(u),1.54,43,color[idx]*shade[:,:,None]*1.28)
 g=noise(131,4)*.83+noise(321,9)*.46+noise(746,13)*.26
 split=sat(-g*1.1-.65)*sat(noise(57,5)+.22)
 ripple=np.sin((u*42+noise(8,3)*.88+.188*g)*tau)
 n=noise(7,11)+.31*mid
 moss=sat(.66*n+.3*fine+.4*mid-.57)
 tint=.97+.17*g+.112*coarse+.091*ripple+.071*fine-.43*split-.14*moss
 age=sat(n*.39+.22)*.75
 out('drift',(93,73,60),g*.734+.33*ripple+fine*.146-2.76*split+rock*.28,tint,1.93,69,age[:,:,None]*[9,14,18]+moss[:,:,None]*[-12,4,-15])
 # roof fibres and cord are aligned to local V
 end=noise(162,2);thread=np.sin((u*127+.08*g+.096*noise(8,4))*tau)
 out('rush',(126,101,66),.57*thread+g*1.46+end*1.37+fine*.22-.9*split,1+.185*end+.137*thread+.17*g+.086*coarse-.31*split,1.39,30,lichen)
 fibre=np.sin((u*7+v*15+.027*mid)*tau)
 out('cord',(148,121,82),3.06*fibre+.33*g+.19*fine,.91+.17*fibre+.081*mid+.099*g+.07*fine,.471,32)
material()
Path('materials/index.json').write_text(json.dumps(meta,indent=1))

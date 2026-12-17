"""Porphyry paving, variable running bond, washed seams, rounded edges and flecked wet grit."""
from surface_core import *
meta.update(json.load(open('materials/index.json')))
def blocks(k,n,m,scale,base,spec):
 # Wrapped jittered courses with independently chipped edges. Units of relief are mm.
 x=u+.0048*coarse+.0027*mid+.0017*fine
 y=v+.003*coarse+.0019*mid+.0011*fine
 y+=.027*np.sin(y*np.pi*4)
 j=np.floor(y*n).astype(int)%n
 o=rng.random(n).astype('f')[j]
 x=x*m+o*2
 x+=rng.uniform(-.293,.293,(n,m)).astype('f')[j,np.floor(x+.5).astype(int)%m]
 i=np.floor(x).astype(int)%m
 rx=abs(fract(x)-.5)*2;ry=abs(fract(y*n)-.5)*2
 d=(1-(rx**6+ry**6)**(1/6))*(500*scale/n)-5-11*chip
 crown=sat(d/24)**.45
 wet=sat(.69-.29*coarse+.127*mid-.68*chip)
 micro=mid*.79+fine*.327-2*pits
 seams=sat(1-d/9)
 h=13*crown+(1-.66*wet)*(micro+rock)+rng.normal(0,1.8,(n,m)).astype('f')[j,i]*crown
 moss=sat(.52*noise(18)+.39*fine+.68*mid+.89*seams-.73)
 tint=(.825+.129*mid+.116*coarse+.118*fine-.134*pits-.266*chip-.22*moss+.12*crown-.23*seams-.145*wet+rng.normal(0,.062,(n,m)).astype('f')[j,i])
 colour=(rng.standard_normal((n,m,1),dtype='f')[j,i]*[4,1,-1]+moss[:,:,None]*[-11,7,-18]+seams[:,:,None]*[11,1,-8])
 out(k,base,h,tint,scale,spec,colour)
 Image.fromarray((58+wet*115+24*crown-43*seams).clip(5,229).astype('uint8')).save('materials/'+k+'_s.png')
blocks('setts',14,11,3.12,(105,96,86),161)
blocks('wash',7,5,3.2,(123,112,97),174)
Path('materials/index.json').write_text(json.dumps(meta,indent=1))

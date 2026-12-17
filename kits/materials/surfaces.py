from surface_core import *
for k,rgb in dict(freestone=(160,147,128),ivory=(207,201,176),basalt=(87,83,79),ochre=(181,126,92),plaster=(198,175,145),moss=(79,96,39),earth=(105,97,72),leaf=(62,87,33)).items():
 out(k,rgb,rock*(.45 if k=='plaster' else 1),t if k!='moss' else t+mid*.19,2,24,lichen)
for key,rgb,rows,cols,depth in [('ashlar',(130,126,120),6,3,9),('brick',(153,94,71),15,6,6),('flags',(139,131,116),7,5,11)]:
 X=u*cols+mid*.005+fine*.002
 Y=v*rows+mid*.01+fine*.002
 j=np.floor(Y).astype(int)%rows
 X+=j%2*.5
 X+=rng.uniform(-.12,.12,rows).astype('f')[j]
 ix=np.floor(X+.055).astype(int)%cols
 rand=rng.normal(0,.04,(rows,cols)).astype('f')
 X+=rand[j,ix]
 d=np.minimum((.5-abs(fract(X)-.5))/cols,(.5-abs(fract(Y)-.5))/rows)*2000
 d-=chip*9+sat(-coarse-mid-1)*4
 a=sat((d-2)/8)
 h=rock*.87+depth*np.sqrt(a)+rand[j,np.floor(X).astype(int)%cols]*32
 out(key,rgb,h,t*(.60+.40*a+rand[j,np.floor(X).astype(int)%cols]*2.25),2,27,lichen)
x=u*10+mid*.009
y=v*7+mid*.008
pan=np.cos(x*6.28318)
a=fract(y)
lip=sat(a*12)*sat((1-a)*40)
out('clay',(139,80,55),9*pan+13*a+lip*4+rock*.5,t*(.75+.18*lip+.07*pan+.09*noise(10,7)),2,41,lichen)
# longitudinal fibres, heartwood growth, local checks
grain=noise(168,5)*.64+noise(421,12)*.51+noise(752,39)*.31
r=np.cos((u*86+noise(9,3)*2+noise(48,7)*.21+grain*.12)*6.28318)
groove=sat(-grain*1.1-1)*sat(noise(30,4)+.26)
wood=grain*.52+fine*.16+r*.26-groove*2.3
for k,c in dict(oak=(96,65,45),cedar=(143,105,69),straw=(175,142,88)).items():
 out(k,c,wood*(2 if k=='straw' else 1),1+.13*coarse+.16*grain+.065*r+.086*fine-.41*groove,2,35)
from forgeskin import recipe as metal
for k in ('iron','bronze'):
 out(*metal(k,N))
for k,rgb in dict(madder=(104,34,26),shadow=(28,24,24),glaze=(70,92,91),amber=(225,151,75)).items():
 out(k,rgb,rock*.23,t,1,123 if k=='glaze' else 21)
Path('materials/index.json').write_text(json.dumps(meta,indent=1))

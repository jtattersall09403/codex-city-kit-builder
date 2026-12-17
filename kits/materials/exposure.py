"""Rain-cut render and repair tones. Mortar is recessed under two thicknesses of lime."""
from surface_core import *
meta.update(json.load(open('materials/index.json')))
def render(k,rgb,wear):
 x=u*10+.007*mid+.005*fine;y=v*26+.014*mid+.007*fine
 j=np.floor(y).astype(int)%26
 x+=j%2*.5+rng.uniform(-.113,.113,26).astype('f')[j]
 i=np.floor(x).astype(int)%10
 dev=rng.standard_normal((26,10),dtype='f')[j,i]
 d=np.minimum(.1*(.5-abs(fract(x)-.5)),(.5-abs(fract(y)-.5))/26)*3600
 d-=chip*11+sat(-mid-fine-1)*6
 joint=sat((d-1.8)*.106)**.58
 runs=noise(56,4)*.71+noise(124,9)*.32
 bloom=sat(.55*mid+.48*coarse+.31*fine-.766)
 failure=noise(5)*.63+noise(13)*.32+noise(24)*.27+.162*runs-.244*mid+.136*fine+chip*.35-wear
 exposed=sat(failure*14);repair=sat((failure+.119)*9)-exposed
 tone=.942+.062*mid+.059*fine+.074*coarse-.127*pits-.148*chip+.083*bloom-.066*runs
 plaster=tone[:,:,None]*np.asarray(rgb,'f')+lichen
 brick=(.937+.14*dev+.121*mid+.081*fine+.103*coarse-.163*runs)[:,:,None]*np.array([145,83,59],'f')
 brick=brick*joint[:,:,None]+(1-joint[:,:,None])*tone[:,:,None]*np.array([98,90,72],'f')
 color=(1-exposed[:,:,None])*plaster+exposed[:,:,None]*brick+repair[:,:,None]*[17,23,18]
 h=rock*1.46+.33*mid-1.12*chip-exposed*(19.5-9*joint+dev*1.06)-3.83*repair
 out(k,(1,1,1),h,np.zeros_like(u),3.6,38,color)
render('ochre',(177,127,96),.92)
render('plaster',(203,183,151),1.093)
# Glazed kiln variation and rain-darkened tiles
for k,rgb in [('clay',(149,82,54)),('umber',(109,69,49))]:
 x=u*11+mid*.012;y=v*8+mid*.009+.014*coarse
 row=np.floor(y).astype(int)%8;col=np.floor(x).astype(int)%11
 diff=rng.standard_normal((8,11),dtype='f')[row,col]
 pan=np.cos(x*np.pi*2);lip=sat(fract(y)*19)*sat((1-fract(y))*33)
 soil=sat(noise(7)*.46+mid*.347+fine*.14+.173*pan-.267)
 tint=.836+.123*diff+.144*pan+.16*lip+.114*mid+.062*fine+.084*coarse-.17*soil
 out(k,rgb,14*pan+17.1*fract(y)+lip*6+rock*.927+2.1*diff,tint,2.32,59,lichen+soil[:,:,None]*[-26,1,-6])
Path('materials/index.json').write_text(json.dumps(meta,indent=1))

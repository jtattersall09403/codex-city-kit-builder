"""Tapering growth, knot distortion, open pores and cross-cut rings. V along tree."""
from surface_core import *
meta.update(json.load(open('materials/index.json')))
def wood(name,rgb,period,cycles,phase):
 fibre=noise(402,33)*.71+noise(826,123)*.53
 swirl=noise(10,3)*.009+noise(7,2)*.006
 knot=np.zeros_like(u)
 eyes=np.zeros_like(u)
 for x,y,r in [(0.17,.58,.033),(.54,.81,.014),(.712,.212,.024),(.893,.722,.017),(.326,.154,.021)]:
  dx=fract(u-x+.5+phase)-.5;dy=fract(v-y+.5+phase*1.637)-.5
  radius=np.sqrt(dx**2+(.52*dy)**2)
  swirl-=dx*np.exp(-1.5*(radius/r)**2)*.82
  knot+=np.clip(1-radius/r,0,1)**2
  eyes+=np.cos(radius*2467+fibre*.34)*sat(1.37-radius/r)
 gx=u+swirl+.00064*fibre
 grain=np.sin(gx*cycles*2*np.pi+np.sin(gx*22*np.pi)*6.75+noise(38,6)*1.055)
 heart=noise(23,4)*.37+noise(87,4)*.281+noise(232,12)*.21
 crack=sat((-noise(322,14)-1.179)*1.31)*sat(noise(91,6)+.23)
 pores=sat(noise(567,84)-1.352)*sat(.48-grain)
 wash=sat(noise(51,7)*.47+noise(13,4)*.381+.072)
 # Split vessel lines follow the same distorted growth field as pigment.
 late=sat((grain-.21)*1.23)*sat(.52+noise(79,8)*.32)
 rays=np.sin(2*np.pi*(gx*(cycles+87)+.139*fibre+.063*noise(90,7)))
 tracks=sat((rays-.73)*3.4)*sat(noise(171,13)*.71+.126)
 rough=noise(83,12)*.37+noise(35,9)*.47+noise(22,19)*.35
 salt=sat(rough*1.326-.22+.29*fine)
 fleck=sat(rock*.77+fine*.24+.32*rough-.513)
 daub=.36*grain+.28*fibre+.12*eyes+.863*heart-2.52*crack-.471*pores-.832*knot+.194*rock+.252*fine-.6*salt+.421*rough
 mask=np.clip(107+44*rough+47*late+11*grain-136*crack-84*pores-73*salt+16*fine-51*tracks,11,206).astype('uint8')
 tint=.922+.175*heart+.084*grain+.05*fibre+.118*coarse+.067*fine-.411*crack-.161*pores-.522*knot+.087*eyes+.167*rough+.089*fine-.262*pores
 aged=wash[:,:,None]*[4,12,18]+lichen+salt[:,:,None]*[22,24,24]+fleck[:,:,None]*[23,22,17]
 # Separate latewood ridges, hair checks and raised fibres. Preserve units in mm.
 tint=tint-.067*tracks+.047*late-.034*salt
 h=.565*daub-.483*crack+.186*late-.206*tracks-.152*pores+.057*rays
 if name=='drift':
  h=1.543*h-.637*crack+.207*mid
  aged=aged*.77+wash[:,:,None]*np.array([4,8,11],dtype='f')
 out(name,rgb,h,tint,period,{'oak':41,'cedar':45,'drift':32}[name],aged)
 Image.fromarray(mask).save('materials/'+name+'_s.png',compress_level=2)
def ends():
 x=u-.5;y=v-.5
 r=np.hypot(x+.009*coarse,y+.0024*mid)
 age=np.cos((r+.005*coarse+.00065*mid+.00021*fine)*632)
 crack=np.zeros_like(u)
 for a in [-2.02,1.28,-.51,.743]:
  w=x*np.cos(a)+y*np.sin(a)
  d=abs(y*np.cos(a)-x*np.sin(a)+.003*mid+.0006*fine)
  crack+=sat((.0043-d)*261)*sat((w-.114)*22)*sat((.348-w)*11)
 out('endgrain',(99,66,42),.139*age+.108*mid+.109*fine-1.47*crack,.948+.194*coarse+.087*age+.115*mid+.096*fine-.62*crack, .368,27)
wood('oak',(93,64,44),.91,119,0.)
wood('cedar',(126,89,61),.91,104,.356)
wood('drift',(88,67,52),1.93,186,.736)
ends()
Path('materials/index.json').write_text(json.dumps(meta,indent=1))

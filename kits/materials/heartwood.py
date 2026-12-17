"""Tapering growth, knot distortion, open pores and cross-cut rings. V along tree."""
from surface_core import *
meta.update(json.load(open('materials/index.json')))
def wood():
 fibre=noise(402,33)*.71+noise(826,123)*.53
 swirl=noise(10,3)*.009+noise(7,2)*.006
 knot=np.zeros_like(u)
 eyes=np.zeros_like(u)
 for x,y,r in [(0.17,.58,.033),(.54,.81,.014),(.712,.212,.024),(.893,.722,.017),(.326,.154,.021)]:
  dx=fract(u-x+.5)-.5;dy=fract(v-y+.5)-.5
  radius=np.sqrt(dx**2+(.52*dy)**2)
  swirl-=dx*np.exp(-1.5*(radius/r)**2)*.82
  knot+=np.clip(1-radius/r,0,1)**2
  eyes+=np.cos(radius*2467+fibre*.34)*sat(1.37-radius/r)
 gx=u+swirl+.00064*fibre
 grain=np.sin(gx*119*2*np.pi+np.sin(gx*22*np.pi)*6.75+noise(38,6)*1.055)
 heart=noise(23,4)*.37+noise(87,4)*.281+noise(232,12)*.21
 crack=sat((-noise(322,14)-1.179)*1.31)*sat(noise(91,6)+.23)
 pores=sat(noise(567,84)-1.352)*sat(.48-grain)
 wash=sat(noise(51,7)*.47+noise(13,4)*.381+.072)
 rough=noise(83,12)*.37+noise(35,9)*.47+noise(22,19)*.35
 salt=sat(rough*1.326-.22+.29*fine)
 fleck=sat(rock*.77+fine*.24+.32*rough-.513)
 daub=.36*grain+.28*fibre+.12*eyes+.863*heart-2.52*crack-.471*pores-.832*knot+.194*rock+.252*fine-.6*salt+.421*rough
 mask=np.clip(128+49*rough+34*grain-128*crack-76*pores-87*salt+33*fine,16,197).astype('uint8')
 tint=.922+.175*heart+.084*grain+.05*fibre+.118*coarse+.067*fine-.411*crack-.161*pores-.522*knot+.087*eyes+.167*rough+.089*fine-.262*pores
 aged=wash[:,:,None]*[4,12,18]+lichen+salt[:,:,None]*[22,24,24]+fleck[:,:,None]*[23,22,17]
 for name,rgb in [('oak',(93,64,44)),('cedar',(127,91,64))]:
  out(name,rgb,.504*daub-.41*crack,tint,.91,103,aged)
  Image.fromarray(mask).save('materials/'+name+'_s.png')
def ends():
 x=u-.5;y=v-.5
 r=np.hypot(x+.009*coarse,y+.0024*mid)
 age=np.cos((r+.005*coarse+.00065*mid+.00021*fine)*632)
 crack=np.zeros_like(u)
 for a in [-2.02,1.28,-.51,.743]:
  w=x*np.cos(a)+y*np.sin(a)
  d=abs(y*np.cos(a)-x*np.sin(a)+.003*mid+.0006*fine)
  crack+=sat((.0043-d)*261)*sat((w-.114)*22)*sat((.348-w)*11)
 out('endgrain',(99,66,42),.139*age+.108*mid+.109*fine-1.47*crack,.948+.194*coarse+.087*age+.115*mid+.096*fine-.62*crack, .368,76)
wood();ends()
Path('materials/index.json').write_text(json.dumps(meta,indent=1))

"""Weathering recipes. Material masks model mortar loss and water wicking."""
from math import tau
from surfaces import *
def distressed():
 rr=rng.standard_normal
 # cut joints belong to runs of masonry rather than projecting trim
 dx=mid*.003+fine*.0015+coarse*.004
 x=u*7+dx;y=v*12+dx*1.7
 j=np.floor(y).astype(int)%12
 x+=rng.random(12).astype('f')[j]
 s=(np.floor(x+.14).astype(int)%7)
 x+=rng.uniform(-.125,.125,(12,7)).astype('f')[j,s]
 i=np.floor(x).astype(int)%7
 d=np.minimum((.5-abs(fract(x)-.5))/7,(.5-abs(fract(y)-.5))/12)*4096
 erosion=sat(.39*coarse-.54*mid+.31*fine-.14)
 d-=2+9*erosion+11*chip
 a=sat(d/9)
 drip=noise(41,4)*.67+noise(85,3)*.41+noise(179,11)*.26
 stains=sat(drip*.7+coarse*.5+noise(9)*.38+mid*.23-.28)
 lime=sat(.5*noise(12)+.27*fine+.33*mid-.31)
 chips=sat(noise(31)*.75+fine*.6+mid*.6-.92)
 h=rock*1.94+10.5*np.sqrt(a)+rng.standard_normal((12,7),dtype='f')[j,i]*1.67-2*chips
 tint=1+coarse*.052+mid*.068+fine*.071+rng.normal(0,.095,(12,7)).astype('f')[j,i]-.32*(1-a)-.09*chips-.26*stains+.18*lime
 color=stains[:,:,None]*np.array([-11,-6,-13],dtype='f')+lichen+rr((12,7,1),dtype='f')[j,i]*np.array([6,1,-6],dtype='f')
 out('oldstone',(145,137,125),h,tint,4,37,color)
 out('splash',(81,81,67),h,tint-drip*.159-.21*stains,4,63,color)
 out('patina',(133,122,104),rock*1.28-1.49*erosion,1+.12*coarse+.065*mid+.082*fine+.12*lime-.24*stains-.18*chips,2,43,lichen)
 out('damp',(93,90,80),h,tint,3,114,color)
distressed()
# Gold thread on split madder and ochre damask. The cloth geometry provides folds.
from PIL import ImageDraw
pattern=Image.new('L',(N,N));draw=ImageDraw.Draw(pattern)
def path(ps,width):
 draw.line([(round(N*x),round(N*y)) for x,y in ps],255,width=max(1,round(N*width)),joint='curve')
def line(x,y,X,Y,w):path([(x,y),(X,Y)],w)
def curve(p,q,r,w):
 path([(a+(b-a)*t*2+(c-2*b+a)*t*t,d+(e-d)*t*2+(f-2*e+d)*t*t) for a,b,c,d,e,f in [(*p[:1],*q[:1],*r[:1],p[1],q[1],r[1])] for t in np.linspace(0,1,61)],w)
for x in [.036,.08,.92,.964]:line(x,0,x,1,.009)
for x in [.058,.942]:
 for i in range(59):
  y=i/59;path([(x,y),(x+.025,y+.008),(x,y+.016),(x-.025,y+.008),(x,y)],.004)
for direction in [-1,1]:
 for i in range(3):
  s=direction
  curve((.5,.216+i*.046),(.5+s*.12,.072+i*.053),(.5+s*.413,.067+i*.039),.018)
  curve((.5,.226+i*.046),(.5+s*.162,.103+i*.053),(.5+s*.413,.067+i*.039),.006)
  for j in range(6):
   x=.5+s*(.118+j*.05)
   y=.077+i*.043+(.42-abs(x-.5))**2*.79
   path([(x,y),(x+s*.02,y-.01),(x+s*.037,y),(x+s*.02,y+.007),(x,y)],.005)
 for i in range(5):
  y=.432+.042*i
  curve((.5,y),(.5+direction*.08,y-.074),(.5+direction*(.16+.028*i),y-.067),.019)
  curve((.5,y),(.5+direction*.14,y-.041),(.5+direction*(.16+.028*i),y-.067),.007)
line(.5,.135,.5,.739,.017)
for j in [0,.03,.32,.65]:line(0,j,1,j,.006)
for y in [.041,.127,.32,.649,.753]:
 for radius in [.039,.07]:
  path([(.5-radius,y),(.5,y-radius*.43),(.5+radius,y),(.5,y+radius*.43),(.5-radius,y)],.008)
thread=np.asarray(pattern).astype('f')/255
thread*=sat(1.18+fine*.3+coarse*.29+mid*.31)
cloth=np.where(u[:,:,None]<.5,np.array([98,37,38],dtype='f'),np.array([164,115,60],dtype='f'))
weave=.072*np.cos(u*tau*350)+.065*np.sin(v*tau*796)
rgb=cloth*(1+.13*coarse+.07*mid+weave+.09*fine-v*.27)[:,:,None]
rgb+=thread[:,:,None]*np.array([89,72,41],dtype='f')
out('brocade',(1,1,1),thread*.92+weave+fine*.15,np.zeros_like(t),1,43,rgb)
Path('materials/index.json').write_text(json.dumps(meta,indent=1))

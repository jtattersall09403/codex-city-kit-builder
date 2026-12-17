"""Socketed Saxhleel reed, wicker and pile construction. Datum is the walking surface."""
from fabric import *
def binding(f,x,y,z,r,n=3):
 if f.lod:return
 for i in range(n):
  v=z+.043*i
  f.turn('cord',x,y,[(v,r),(v+.012,r+.011),(v+.035,r+.009),(v+.046,r)],9)
def plank(f,y,width,depth,z,m='drift'):
 # riven edges, longitudinal grain, slight rotation, crowned surface
 a=f.r.uniform(-.0022,.0022)
 with f.at(f.r.uniform(-.014,.014),y,z,pi/2+a):
  half=width*.5
  d=depth*.5-.005
  p=[(-d,-half+f.r.uniform(-.019,.019)),(d,-half+f.r.uniform(-.019,.019)),(d,half+f.r.uniform(-.019,.019)),(-d,half+f.r.uniform(-.019,.019))]
  shift=(f.r.random(),f.r.random())
  f.loft(m,[[(x,y,-.119) for x,y in p],[(x,y,-.009) for x,y in p],[(x*.933,y*.991,0) for x,y in p]],shift)
def pier(f,rails=True):
 f.hit(0,0,-.101,3.2,4,.202)
 if f.lod:f.box('drift',0,0,-.062,3.18,4,.123)
 else:
  joints=np.linspace(-2,2,17)
  for i in range(1,16):joints[i]+=f.r.uniform(-.039,.039)
  for i,(y,v) in enumerate(zip(joints,joints[1:])):
   z=f.r.uniform(-.009,.006)
   plank(f,(y+v)/2,f.r.uniform(3.114,3.236),v-y,z,'oak' if i==3 else 'drift')
   for x in (-1.222,1.222):
    f.turn('iron',x,(y+v)/2,[(z-.014,.019),(z+.007,.016)],5)
 for s in (-1,1):
  x=s*1.465
  f.box('drift',s*1.226,0,-.238,.247,4,.294,.011)
  f.beam('drift',(x,0,-1.49),(s*1.226,1.86,-.347),.176)
  f.beam('drift',(x,0,-1.46),(s*1.226,-1.86,-.347),.164)
  h=.989+s*.033 if rails else .413+s*.028
  f.turn('drift',x,0,[(-8,.212),(-.43,.168),(h-.065,.148),(h,.139)],9)
  if rails:f.hit(x,0,.467,.276,.276,.934)
  binding(f,x,0,h-.262,.168,4)
  if not f.lod:
   f.turn('moss',x,0,[(-2.46,.214),(-1.81,.199),(-1.66,.176)],8)
   for j in range(4):
    with f.at(x,0,h,j*.92+.71):f.box('shadow',0,.084,.0004,.009,.111,.002)
 f.box('drift',0,0,-.412,3.131,.258,.187,.009)
def landingpad(f):
 f.hit(0,0,-.119,3.32,3.32,.238)
 if f.lod:f.box('drift',0,0,-.066,3.32,3.32,.132)
 else:
  for j in range(13):plank(f,(j-6)*.256,3.31,.256,f.r.uniform(-.008,.004))
 for s in (-1,1):
  f.box('drift',s*.923,0,-.225,.247,3.31,.294,.011)
  for d in (-1,1):f.turn('drift',s*.924,d*1.2,[(-8,.208),(-.115,.167)],9)
def base(f):
 f.hit(0,0,-.115,7.398,7.986,.23)
 if f.lod:f.box('drift',0,0,-.059,7.4,8,.118)
 else:
  for j in range(32):plank(f,(j-15.5)*.25,7.414,.25,f.r.uniform(-.006,.005))
 for x in [-3.421,0,3.421]:
  f.box('drift',x,0,-.216,.291,8,.296,.013)
  for y in [-3.693,0,3.693]:
   h=-.137 if not x or not y else .67
   f.turn('drift',x,y,[(-8,.248),(-.32,.201),(h,.183)],10)
   if h>0:binding(f,x,y,.367,.195,5)
   if y:f.beam('drift',(x,y,-1.73),(x,y*.61,-.23),.211)
 for y in (-3.693,0,3.693):f.box('drift',0,y,-.414,7.442,.27,.219,.006)
def collar(f,r,z,m='cord',w=.067):
 n=32 if not f.lod else 16
 for j in range(n):
  with f.at(a=tau*j/n):f.box(m,0,-r,z,2*r*math.tan(pi/n)+.017,w,w)
def roof(f,home=True):
 n=36 if not f.lod else 18
 # scallop individual bundles while keeping a sealed breathing layer underneath
 profile=[(4.747,3.231),(4.79,3.362),(3.43,4.435),(2.298,5.224),(1.002,6.083),(.389,6.97),(.276,7.17)]
 f.turn('rush',0,0,[(z,r) for r,z in profile],36)
 if not f.lod:
  for i,((r,z),(R,Z)) in enumerate(zip(profile[1:],profile[2:])):
   count=round(r*22)
   for j in range(count):
    with f.at(a=tau*(j+.25*i)/count):
     q=pi*r/count*1.21
     reach=f.r.uniform(.087,.296)
     t=f.r.uniform(.034,.122)
     # trapezoidal tails with undercuts and bevel visible at eaves
     p=[(-q,-r-reach,z-reach*.86),(q,-r-reach,z-reach*.86+.014),(q*R/r,-R-.035,Z+.034),(-q*R/r,-R-.035,Z+.034)]
     f.loft('rush',[[(x,y,h-.092) for x,y,h in p],[(x,y-t,h+.026) for x,y,h in p]],(f.r.random(),f.r.random()))
     if not i:
      for u in (-.74,-.21,.236,.616):
       e=f.r.uniform(.047,.206)
       x=q*u
       ps=[(x-.024,-r-reach-t+.011,z-reach*.86+.017),(x,-r-reach-t-e,z-reach*.86-e*1.22),(x+.031,-r-reach-t+.017,z-reach*.86+.004)]
       f.face('rush',ps);f.face('rush',ps[::-1])
  for r,z in [(4.214,3.951),(1.276,6.073),(.893,6.372)]:collar(f,r,z)
  for j in range(21):
   with f.at(a=tau*j/21):
    f.beam('rush',(0,-.213,6.959),(.027,-f.r.uniform(.256,.492),f.r.uniform(7.325,7.684)),.093,rounds=5)
  binding(f,0,0,6.948,.373,5)
  for i in range(60):
   with f.at(a=f.r.uniform(0,tau)):
    x=f.r.uniform(-.22,.22);y=f.r.uniform(-4.91,-4.71)
    a=(x,y,3.31)
    for j in range(f.r.randint(2,9)):
     b=(a[0]+f.r.uniform(-.064,.042),a[1]-.026,a[2]-.094)
     p=[(a[0]-.021,*a[1:]),(b[0]-.008,*b[1:]),(b[0]+.012,b[1]-.018,b[2]-.041),(a[0]+.025,*a[1:])]
     f.face('moss',p);f.face('moss',p[::-1]);a=b
 for i in range(12):
  with f.at(a=i*pi/6):
   f.beam('drift',(0,-.18,6.616),(0,-4.82,3.017),.229,rounds=8)
   if not home or i:
    f.beam('drift',(0,-3.411,.002),(0,-3.411,3.84),.283,rounds=9)
    f.hit(0,-3.411,1.85,.273,.281,3.7)
    f.beam('drift',(0,-3.41,2.084),(0,-4.527,3.313),.152,rounds=7)
    binding(f,0,-3.411,2.091,.162,4)
def lodge(f):
 roof(f)
 for i in range(1,12):
  with f.at(a=i*pi/6):
   f.box('wicker',0,-3.209,1.729,1.772,.174,3.458,hit=True)
   f.box('lozenge',0,-3.312,1.812,1.808,.041,.513)
   for z in [.108,1.518,2.102,2.714,3.166]:f.box('drift',0,-3.304,z,1.809,.101,.092)
   f.beam('drift',(.849,-3.384,.131),(-.858,-3.384,1.477),.138)
   with f.at(a=pi/12):
    f.turn('drift',0,-3.381,[(-.096,.158),(3.982,.164)],9)
    binding(f,0,-3.381,.267,.181,3)
   if i in (2,4,7,10):
    f.box('shadow',0,-3.358,2.432,.932,.102,.553)
    for j in range(5):f.box('drift',-.392+j*.196,-3.431,2.431,.053,.081,.625)
 f.socket('load',0,-3.204,0)
 f.box('drift',0,-3.196,2.973,1.936,.338,1.386)
 for s in [-1,1]:
  f.box('drift',s*.866,-3.323,1.209,.249,.372,2.418,.014,True)
  f.box('drift',s*.942,-3.376,2.537,1.024,.339,.517,.015)
  if not f.lod:
   for z in [.287,.978,1.669]:
    pts=[(.813,z-.22),(.813,z-.031),(.939,z-.031),(.939,z+.176),(.815,z+.176),(.815,z+.095)]
    for p,q in zip(pts,pts[1:]):f.beam('bronze',(s*p[0],-3.526,p[1]),(s*q[0],-3.526,q[1]),.049)
    f.box('lozenge',s*.887,-3.521,z+.332,.124,.046,.204)
 f.box('drift',0,-3.416,2.547,2.019,.342,.515,.018)
 for j in range(-3,4):
  h=.496-.091*abs(j)
  f.box('drift',j*.291,-3.533,2.374+h/2,.294,.188,h,.007)
  f.box('lozenge',j*.291,-3.636,2.359+h/2,.294,.035,h-.079)
  f.box('bronze',j*.291,-3.66,2.326+h,.291,.043,.039)
  if j:f.box('bronze',j*.291-math.copysign(.139,j),-3.661,2.367+h,.037,.047,.121)

def rope(f):
 for s in [-1,1]:
  def t(k):
   u=k/12
   return (1.465*s+s*.026*sin(2*pi*u),4*u-2,.781-1.033*u*(1-u))
  count=4 if f.lod else 12
  for i in range(count):
   f.beam('cord',t(i*12/count),t((i+1)*12/count),.062,rounds=6)
  f.hit(s*1.465,0,.357,.088,4,.714)
def terminal(f):
 for s in [-1,1]:
  f.turn('drift',s*1.465,0,[(-.526,.174),(.908,.144),(.956,.124)],9)
  binding(f,s*1.465,0,.689,.161,4)
  f.hit(s*1.465,0,.457,.268,.268,.914)

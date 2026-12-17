"""Public galleries along a solid palace or cloister wall. -Y faces the road."""
from fabric import *

def pipe(f):
 # Socketed barrel, heads, crooked shoe and service collars in copper.
 from fittings import bend,plume
 B=f.box
 with f.at(y=-.272):
  bend(f,'bronze',[(0,-.324,.105),(0,0,.189),(0,0,.455)],.15,8)
  bend(f,'bronze',[(0,0,8.533),(0,0,8.841),(0,-.257,9.014)],.15,8)
  for i in range(6):
   z=.43+1.362*i
   f.turn('bronze',0,0,[(z,.077),(z+1.276,.08),(z+1.302,.092),(z+1.347,.093),(z+1.363,.085)])
   if f.lod:continue
   f.turn('iron',0,0,[(z+.115,.089),(z+.153,.102),(z+.193,.092)])
   B('iron',0,.148,z+.154,.043,.241,.044,.005)
   B('iron',0,.23,z+.154,.197,.081,.177,.016)
   plume(f,0,-.097,z+.137,.112,.084)
  f.turn('bronze',0,-.257,[(8.939,.082),(9.057,.092),(9.186,.227),(9.237,.243),(9.274,.212)])
  f.socket('shoe',0,-.324,.105)
  f.socket('hopper',0,-.257,9.265)

def walk(f,star=False):
 # An inlaid strip, 3.2 m along the route, on top of an existing stone road.
 # Set two wheel borders around the through path. The pattern is inlaid flush.
 B=f.box
 B('basalt',0,0,-.043,3.201,3.471,.104,.009)
 if f.lod:return
 for side in (-1,1):
  for i in range(4):
   x=(i-1.5)*.8
   B('patina',x,side*1.475,.001,.793,.176,.034,.006)
   B('worn',x,side*1.649,0,.792,.159,.041,.005)
  for i in range(16):
   x=(i-7.5)*.2
   pts=[(x+t,1.268+v,.021) for t,v in [(-.095,0),(0,-.093),(.095,0),(0,.093)]]
   f.face('ivory' if i%2 else 'smoked',[(p[0],p[1]*side,p[2]) for p in pts][::side])
  for y in [1.141,1.382]:B('umber',0,y*side,-.006,3.2,.037,.051,.003)
 from footway import flag
 for j in range(4):
  for i in range(6):
   if star and j in (1,2) and i in (2,3):continue
   travel=.94 if j in (0,3) else .52
   with f.at((i-2.5)*.533,(j-1.5)*.553,.021+f.r.uniform(-.0014,.0014)):
    flag(f,'worn' if f.r.random()<travel else 'patina',.528,.548,track=travel)
 if star:
  B('basalt',0,0,-.01,1.059,1.091,.046,.004)
  # A star within a ring of tapered tesserae. Reserve a separate colour
  # on the trailing half of each ray so its direction survives distance.
  def v(r,t):return (r*cos(t),r*sin(t),.021)
  for j in range(32):
   a=j*tau/32
   f.face('ivory' if j%2 else 'fired',[v(.411,a),v(.49,a),v(.49,a+.18),v(.411,a+.18)])
   b=a+tau/32
   r=.395 if j%4==0 else .212
   R=.395 if (j+1)%4==0 else .212
   f.face('ochre' if j%4<2 else 'patina',[(0,0,.021),v(r,a),v(R,b)])

def register(lib):
 lib.update(FontRoof=shelter,ShutterFold=shutter,RainRail=rainrail,PorticoFoot=footing,MarchStone=walk,MarchRose=lambda f:walk(f,True),RainHead=pipe)

def pavement(A,length,roses=(),*,start=0.):
 # Each axis is authored independently of the wall for skewed roads.
 if length<=0:raise ValueError('A road strip must have positive length')
 n=max(1,round(length/3.2))
 for j in range(n):
  A('MarchRose' if j in roses else 'MarchStone',start+(j+.5)*length/n,0,0,0,length/(3.2*n))

def gallery(A,bays=6,*,start=1,count=3,font=4,seats=(1,3),drops=(0,5),hang=(2,)):
 """Centre of solid facade at promenade height. No doors in these bays."""
 if not 0<=start<start+count<=bays or count<2:raise ValueError('arcade span')
 if font is not None and (font in seats or font in range(start,start+count)):raise ValueError('fountain requires a clear bay')
 if any(not 0<=i<bays for i in (*seats,*drops,*hang,*(() if font is None else (font,)))):raise ValueError('wall bay outside run')
 def pos(i):return 3.2*(i-.5*bays+.5)
 for i in range(bays):
  x=pos(i)
  if start<=i<start+count:
   A('PorticoFoot',x-1.6,-2.374,.107)
   A('Colonnade',x,-2.374,.107)
   A('Pent',x,-2.374,.107)
   if (i-start)%2==0:A('WallLamp',x-.808,-.149,3.063)
   if i%2:A('Ivy',x+1.262,-2.836,3.581,0,.633,.633,.866)
  elif i==font:
   A('WallFont',x,-.105,.105)
   A('FontRoof',x,-.105,.105)
   A('Grate',x,-1.767,.106,pi/2)
  A('RainRail',x,-.581,9.326)
  if i not in hang and i not in drops:A('ShutterFold',x,-.061,5.16,0,1,1,1.2)
  if i in seats:A('StoneSeat',x,-.113,.109)
  if i in drops:
   side=-1 if i<bays/2 else 1
   A('RainHead',x+side*1.431,-.08,.117)
   A('Grate',x+side*1.274,-.845,.112,pi/2,.749,.61,1)
  if i in hang:A('Standard',x,-.45,9.014,0,.736,.795,.584)
  if i in (0,bays-1):A('Ivy',x+.746,-.337,8.87,0,.784,.784,2.141)
  if i==font or i in drops:
   A('Ivy',x-.894,-.383,9.173,0,.69,.69,1.5)
 A('PorticoFoot',pos(start+count)-1.6,-2.374,.107)
 A('Order',pos(start+count)-1.6,-2.374,.107,0,1,1,2.214/3.4)
 for i in (start,start+count):
  A('PentEnd',pos(i)-1.6,-1.184,.107,pi/2)

def west(at):
 # This part of the road turns slightly. Its masonry follows the tangent.
 gallery(at(-24.6,13.2,-pi/2,'West promenade',11.3),hang=(3,))
 run(at(0,0,0,'West promenade',11.3),[(-28.4,-14.7),(-29.6,5),(-27.9,26.5)])

def footing(f):
 # The lower course bears below the channel invert and into a stepped chase.
 f.box('basalt',0,0,-.131,.791,.792,.292,.014,True)
 f.box('patina',0,0,-.037,.864,.853,.078,.018)
 f.box('freestone',0,0,.018,.769,.761,.043,.013)

def knuckle(f,angle):
 c,s=cos(angle/2),sin(angle/2)
 def p(x,y,z):
  return [x*(.21*c-y*s),.21*s+y*c,z]
 def block(x,y,X,Y,z,m):
  ring=[(x,y),(X,y),(X,Y),(x,Y)]
  f.loft(m,[[p(a,b,h) for a,b in ring] for h in (-.115,z)])
 block(-1.013,-1.734,1.013,1.734,.008,'basalt')
 if f.lod:return
 for j in range(6):
  y=-1.121+2.242*j/6
  block(-.982,y,.982,y+.367,.019,'patina' if j in [1,4] else 'worn')
 for sign in [-1,1]:
  for a,b,m in [(1.125,1.159,'umber'),(1.364,1.399,'umber'),(1.41,1.557,'patina'),(1.56,1.724,'worn')]:
   block(-.986,a if sign==1 else -b,.986,b if sign==1 else -a,.020,m)
  for i in (-.5,.5):
   f.face('ivory' if i*sign>0 else 'fired',[p(i+.436*cos(a),sign*1.264+.086*sin(a),.019) for a in (0,pi/2,pi,3*pi/2)])

def fitting(key):
 value=int(key.removeprefix('MarchJoint'))
 if abs(value)>17500:raise ValueError('use a landing at a sharp return')
 return lambda f:knuckle(f,value*.00001)

def run(A,points):
 """On level ground, consume tangent length and join both cross-sections."""
 if len(points)<2:raise ValueError('missing direction')
 tangents=[];lengths=[]
 for p,q in zip(points,points[1:]):
  a=atan2(q[1]-p[1],q[0]-p[0])
  d=math.dist(p,q)
  if d<2.52:raise ValueError('short run needs a dedicated slab')
  tangents.append(a);lengths.append(d)
 for j,(p,a,d) in enumerate(zip(points,tangents,lengths)):
  def emit(key,x=0,y=0,z=0,yaw=0,*scales):
   u,v=around(x,y,a)
   A(key,p[0]+u,p[1]+v,z,a+yaw,*scales)
  pavement(emit,d-.42,range(1,ceil(d/3.2),3),start=.21)
  if j:
   turn=math.remainder(a-tangents[j-1],tau)
   k='MarchJoint'+str(round(turn*1.e5))
   fitting(k)
   A(k,p[0],p[1],0,a-.5*turn)

def rainrail(f):
 # Developed section of open half-round, rolled over at its weather edge.
 radius=.129
 arcs=[(r*cos(t),r*sin(t)) for r,angles in ((radius,np.linspace(pi,2*pi,13)),(radius-.012,np.linspace(2*pi,pi,13))) for t in angles]
 for s in (-1,1):
  f.beam('bronze',(-1.604,s*.126,.002),(1.604,s*.126,.002),.033,rounds=7)
 f.loft('bronze',[[(u,a,b) for a,b in arcs] for u in (-1.604,1.604)],cap=False)
 if f.lod:return
 for x in [-1.474,-.573,.353,1.333]:
  f.box('iron',x,.172,-.101,.057,.539,.069,.005)
  f.box('iron',x,-.124,-.082,.061,.047,.168,.007)
  f.beam('bronze',(x,-.129,-.041),(x,-.161,-.041),.029,rounds=6)

def shelter(f):
 import roofing
 from fittings import lantern
 size=1.312;rise=.589;slant=hypot(size,rise)
 with f.at(0,-1.194,3.262,axes=np.array([[1,0,0],[0,size/slant,-rise/slant],[0,rise/slant,size/slant]])):
  roofing.sheet(f,2.831,slant,thickness=.107)
 for s in (-1,1):
  x=1.047*s
  f.beam('cedar',(x,-1.248,3.154),(x,.042,3.689),.159,.156,.009)
  f.box('patina',x,-.276,2.516,.338,.588,.86,.017)
  f.box('patina',x,-.486,2.934,.459,1.149,.226,.021)
  f.box('freestone',x,-.484,3.053,.513,1.273,.109,.014)
  with f.at(x,-.311,2.952,pi/2):
   pts=[(-.717,0)]+[(-.717+.53*sin(t),-.56+.495*cos(t)) for t in np.linspace(0,pi/2,15)]+[(.221,-.62),(.221,0)]
   for a,b in zip(pts[1:-2],pts[2:-1]):
    f.slab('patina',[a,b,(b[0],0),(a[0],0)],0,.362)
  if not f.lod:
   for t in (-1,1):
    f.beam('freestone',(x+t*.165,-.795,2.835),(x+t*.218,-.795,2.835),.212,rounds=12)
    f.beam('bronze',(x+t*.199,-.795,2.835),(x+t*.229,-.795,2.835),.064,rounds=8)
 f.box('oak',0,-1.06,3.085,2.716,.21,.171,.012)
 with f.at(0,-1.028,2.73,axes=np.diag([.66,.66,.66])):
  lantern(f)
 f.socket('drip',0,-1.039,1.564)
 f.socket('pool',0,-1.039,.532)

def shutter(f):
 # A concertina shutter folded back within the pier width.
 for s in (-1,1):
  with f.at(s*1.321,-.165,.635,.155*s):
   for u in (-1,1):
    f.box('drift',u*.105,0,1.173,.205,.069,2.347,.009)
    f.box('oak',u*.105,-.073,1.173,.207,.056,2.331,.006)
   for u in (-1,1):f.box('cedar',u*.198,-.101,1.174,.052,.024,2.334,.004)
   for h in (.113,.424,1.93,2.246):
    f.box('iron',0,-.123,h,.462,.023,.062,.007)
    f.box('iron',s*.228,-.059,h,.031,.135,.058,.006)
    if not f.lod:
     f.turn('bronze',s*.221,-.121,[(h-.079,.021),(h+.067,.023),(h+.083,.016)],8)
     for x in (-.158,.159):f.beam('bronze',(x,-.105,h),(x,-.151,h),.031,rounds=7)

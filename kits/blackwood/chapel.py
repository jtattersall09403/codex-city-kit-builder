"""Two open walks, occupied side ranges, a shared threshold. Origin at existing door. -Y outward."""
from fabric import *
from fittings import plume
from civic import civilarch
def lily(f,x,y,z,w,h,m):
 def P(r,i):
  t=r/10
  return (x+w*(i*.44*sin(t*pi*.63)+.192*sin(t*pi)*cos(t*pi*.87)*i),y-.026*sin(pi*t),z+h*(t*(1-.31*abs(i))))
 for i in (-1,0,1):
  def point(j,s):
   u,v,b=P(j,i)
   return u+s*w*(.006+.114*sin(pi*j*.1)),v,b
  for j in range(10):
   p=[point(j,-1),point(j,1),point(j+1,1),point(j+1,-1)]
   f.face(m,p)
   if not f.lod:f.beam(m,P(j,i),P(j+1,i),.019)
 f.beam(m,(x-w*.176,y-.016,z+.079*h),(x+w*.176,y-.016,z+.079*h),.027)
def pennon(f):
 B=f.box
 f.beam('bronze',(0,.116,0),(0,-.331,0),.058,rounds=8)
 f.beam('bronze',(-.308,-.293,0),(.308,-.293,0),.041,rounds=7)
 for s in [-1,1]:f.beam('bronze',(s*.272,-.293,0),(s*.34,-.293,0),.083,rounds=8)
 f.slab('madder',[(-.239,0),(-.239,-1.47),(0,-1.756),(.239,-1.47),(.239,0)],-.294,.023)
 if not f.lod:
  lily(f,0,-.316,-1.286,.362,.911,'bronze')
  for s in [-1,1]:
   f.beam('bronze',(s*.225,-.31,-.023),(s*.225,-.31,-1.467),.019)
   f.beam('bronze',(s*.225,-.31,-1.467),(0,-.31,-1.734),.027)
   B('madder',s*.165,-.291,-.041,.063,.081,.146)
def rose(f):
 f.turn('basalt',0,0,[(-.053,1.664),(.001,1.664)],48)
 n=48
 for j in range(n):
  a=tau*j/n;b=tau*(j+.978)/n
  for i,(r,R,m) in enumerate([(.12,1.149,'ochre'),(1.171,1.229,'ivory'),(1.247,1.405,'patina' if j%2 else 'brick'),(1.429,1.547,'basalt'),(1.566,1.64,'ivory')]):
   f.face(m,[(q*cos(t),q*sin(t),.006) for t,q in [(a,r),(a,R),(b,R),(b,r)]])
 for j in range(8):
  with f.at(a=j*pi/4):
   def p(t,s):return (.204*s*sin(pi*t),.054+t*1.062,.013)
   for a,b in zip(range(8),range(1,9)):
    f.face('ivory',[p(a/8,-1),p(a/8,1),p(b/8,1),p(b/8,-1)])
 f.turn('bronze',0,0,[(.011,.144),(.018,.141)],12)
def arc(f):
 civilarch(f)
 if not f.lod:
  for j in range(8):
   with f.at(-1.6,0,0,j*pi/4):plume(f,0,-.255,1.796,.172,.231,'ivory')
  lily(f,0,-.458,2.943,.18,.306,'ivory')
def roof(f):
 # sector running +X above each arcade. Outer gallery supports its own sloped cover.
 W=2.934;h=1.128;L=hypot(W,h)
 with f.at(0,-.399,3.518,axes=np.array([[1,0,0],[0,W/L,-h/L],[0,h/L,W/L]])):
  f.box('umber',0,L/2,-.039,3.2,L,.144,.01)
  if not f.lod:
   from joinery import eaves
   eaves(f,3.2,L)
 for j in range(5):
  u=(j-2)*.64
  f.beam('oak',(u,-.446,3.358),(u,2.516,4.459),.131,.151,.011)
 f.beam('oak',(-1.601,-.331,3.401),(1.601,-.331,3.401),.156,.16,.008)
 f.box('ochre',0,2.371,3.872,3.2,.33,1.138)
 for x in (-1.581,1.581):f.slab('patina',[(x-.015,3.24),(x+.014,3.24),(x,3.517)],.003,.5)
def stop(f):
 f.slab('ochre',[(-1.221,3.367),(1.221,3.367),(1.221,4.563)],0,.222)
 f.beam('oak',(-1.444,-.091,3.387),(1.274,-.091,4.429),.131,.134,.012)
def register(lib):
 lib.update(Lily=pennon,Petal=rose,CloisterArc=arc,Pent=roof,PentEnd=stop)
def assemble(A,count=2,side=1,fountain=False):
 if side not in [-1,1] or type(count)!=int or count<2:raise ValueError('a cloister needs two or more arcade bays and a side')
 s=side;L=count*3.2
 for i in range(count):
  y=-(i+.5)*3.2
  for x in [3.2,6.4]:A('Plinth',s*x,y,.067)
  a=-s*pi/2
  A('CloisterArc',2.4*s,y,.064,a)
  A('Pent',2.4*s,y,.064,a)
  A('ochreentry' if i==0 else 'Grille',s*4.8,y,.064,a)
  A('ochrelight' if i%2==0 else 'ochresolid',s*8,y,.064,-a)
  if not i:A('Leaf',s*4.903,y,.064,a)
  elif i==count-1:A('StoneSeat',s*4.46,y,.069,a)
  if i%2==0:A('WallLamp',s*4.647,y-.997,.064+2.961,a)
  if i%2==1:A('Ivy',s*2.101,y-.86,3.651,a,.58,.58,.82)
 A('Order',s*2.4,-L if s==1 else 0,.064,0,1,1,2.214/3.4)
 A('ochresolid',s*6.4,-L,.064)
 A('Lily',s*2.418,-L-.29,3.362)
 A('PentEnd',s*3.6,-L,.064,0 if s==1 else pi)
 A('Hip1x'+str(count),6.4*s,-L/2,3.464)
 if fountain:
  A('WallFont',s*6.37,-L-.211,.064)
  A('Grate',s*6.37,-L-1.977,.083,pi/2)
  A('Ivy',s*7.15,-L-.439,3.427,0,.82,.82,1.14)
 else:
  A('Repair',s*5.142,-L-.028,.46)
  A('WallLamp',s*5.317,-L-.186,2.977)
  A('StoneSeat',s*6.4,-L-.237)
def court(A,count=2):
 for i in range(count):A('Plinth',0,-(i+.5)*3.2,.035)
 for s in [-1,1]:
  A('Lily',s*1.273,-.129,3.144)
  A('Ivy',s*1.419,-.288,6.682,0,.782,.782,1.39)
 A('Petal',0,-count*1.6,.063)

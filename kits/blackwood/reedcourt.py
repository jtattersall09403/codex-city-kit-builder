"""A pitched Saxhleel outshut. Back plate is the pivot, +Y into stone.
All dimensional decisions in metres, including the three independent treads.
"""
from fabric import *
from estuary import binding
import hashlib
variants={}
def timber(f,a,b,r,kind='drift',bend=.034):
 # Tapered pole with a dressed landing at each end and an eccentric natural crook.
 a,b=map(np.asarray,(a,b));n=unit(b-a);l=unit(np.cross([0,1,0] if abs(n[1])<.967 else [0,0,1],n));m=np.cross(n,l)
 phase=f.r.random()*tau;count=6 if f.lod else 11
 def ring(t,k):
  p=(1-t)*a+t*b+bend*sin(pi*t)*(l*(.69+.37*cos(phase+t*5))+m*sin(phase+3*t))
  return [p+r*k*(1+.049*sin(3*u+phase)+.021*cos(5*u-t*1.62))*(l*cos(u)+m*sin(u)) for u in np.arange(count)*tau/count]
 stations=[(0,.97),(.5,1),(1,.89)] if f.lod else [(0,.89),(.022,1.014),(.133,1.04),(.47,.957),(.73,.996),(.974,.932),(1,.847)]
 f.loft(kind,[ring(t,k) for t,k in stations])
def thatch(f,W,D,H,slope):
 left=-W/2-.127;right=-left;front=-D-1.018
 def lift(x,y):return H+(y)*slope+.028*sin(2.02*x+.74*y)+.017*sin(x*5.17-y*.312)
 def pt(x,y,z=0):return (x,y,lift(x,y)+z)
 # Reed underlay is carried by round poles. The rear has a turned up weather stop.
 f.slab('rush',[(left,lift(left,front)),(right,lift(right,front)),(right,lift(right,front)+.242),(left,lift(left,front)+.242)],front,.09)
 n=ceil(W/.581)
 for i in range(n+1):
  x=left+.082+(right-left-.164)*i/n
  timber(f,pt(x,front-.064,-.11),pt(x,.236,-.087),.109 if i in [0,n] else .079)
  if not f.lod:
   for y in [front+.22,-D+.12]:
    timber(f,pt(x,y,-.106),pt(x,y+.109,-.106),.119 if i in [0,n] else .097,'cord',.002)
 for j in range(5):
  y=front+.147+(-front-.14)*j/4
  timber(f,pt(left,y,-.013),pt(right,y,-.013),.073)
 for x in [left+.106,right-.106]:
  timber(f,pt(x,front-.077,.186),pt(x,.29,.162),.123)
  for b in range(3):
   y=front+.223+b*(-front-.496)/2
   for i in range(3 if not f.lod else 1):
    t=y+.036*i
    f.beam('cord',pt(x,t,.161),pt(x,t+.035,.161+slope*.035),.279,rounds=10)
 rows=1 if f.lod else round(abs(front)/.763);cols=1 if f.lod else round(W/.235)
 for j in range(rows):
  for i in range(cols):
   w=(right-left)/cols
   l=left+w*i;r=l+w+.027
   a=front+j*(.226-front)/rows+f.r.uniform(-.12,.014)
   b=front+(j+1)*(.226-front)/rows+.071
   top=f.r.uniform(.196,.296)
   def q(x,y,dz=0):
    return pt(x,y,top+(.124 if y==a else -.038)+dz)
   points=[q(l,a),q(r,a),q(r,b),q(l,b)]
   f.loft('rush',[[(x,y,z-.253) for x,y,z in points],points],(f.r.random(),f.r.random()))
   if f.lod:continue
   for u in (.08,.23,.31,.47,.535,.69,.83,.958):
    x=l+u*w;v=f.r.uniform(.074,.215);t=f.r.uniform(.011,.044)
    p=[q(x-.031,a,t-.03),pt(x+f.r.uniform(-.033,.03),a-v,top+f.r.uniform(-.012,.055)),q(x+.029,a,t-.018)]
    f.face('straw' if f.r.random()<.176 else 'rush',p)
    f.face('rush',p[::-1])
 for y,h,m,r in [(.114,.308,'drift',.147),(.218,.434,'rush',.138),(.344,.537,'drift',.114)]:
  timber(f,pt(left,y,h),pt(right,y,h),r,m,.012)
def lintel(f,w,side):
 B=f.box
 for j in range(3):
  x=.851+(w-.871)*(j+.5)/3
  B('wicker',x*side,0,1.756,(w-.846)/3+.009,.173,2.619,0,True)
 for z in [.576,1.372,2.394,2.894]:
  timber(f,(side*.835,-.09,z),(side*w,-.09,z+.028),.064)
 if f.lod:return
 for i in range(9):
  x=side*(.923+(w-.976)*i/8)
  f.beam('drift',(x,-.095,.584),(x+.027*side,-.091,2.894),.043,rounds=5)
 for row,z in enumerate([1.38,2.416]):
  for i in range(5):
   x=.874+i*(w-.864)/5;b=x+(w-.864)/5
   f.slab('madder',[(x*side,z),((x+b)/2*side,z+.299),(b*side,z)][::-side],-.12,.013)
def counter(f,x,y,s):
 for u in [-.724,.724]:
  timber(f,(x+u,y,.086),(x+u,y,1.231),.093)
  binding(f,x+u,y,1.048,.098,2)
  timber(f,(x+u,y+.037,.57),(x+u,y-.293,1.139),.068)
 for j in range(4):
  f.box('drift',x,y-.181+.163*j,1.236+f.r.uniform(-.01,.009),1.716,.163,.109,.013)
 f.box('wicker',x,y+.072,.614,1.455,.142,1.087,.011,True)
 if not f.lod:
  for j in range(8):
   f.beam('drift',(x-.687+j*.191,y-.007,.177),(x-.669+j*.191,y-.008,1.107),.057,rounds=5)
def build(f,W,D,rise,bench,cheek):
 w=W/2;H=3.392+rise;slope=rise/D
 B=f.box
 thatch(f,W,D,H,slope)
 for z in [.183,.431]:
  B('drift',0,-D*.5,z,W+.026,D,.207,.032)
 f.hit(0,-D*.5,.224,W,D,.621)
 for s in [-1,1]:
  if not f.lod:
   # Tie horizontal woven runs to the door stiles below the weather rail.
   for j in range(20):
    z=.622+j*.12
    timber(f,(s*.876,-D-.103,z),(s*(w-.13),-D-.106,z+.026),.018,'cord',.012)
  with f.at(0,-D):lintel(f,w,s)
  for x,y,h in [(s*.876,-D-.146,3.261),(s*(w-.21),-D-.538,3.263-.538*slope),(s*(w-.193),-.196,H-.093)]:
   f.turn('patina',x,y,[(-.258,.227),(.323,.245),(.469,.218)],9)
   timber(f,(x,y,.313),(x-.056*s,y+.06,h),.139,bend=.159 if abs(x)>.98 else .03)
   for z in [.623,h-.427]:binding(f,x,y,z,.16,3)
   f.hit(x,y,h/2,.284,.267,h)
  x=s*(w-.21)
  timber(f,(x,-D-.528,2.115),(x-.57*s,-D-.51,3.029-.505*slope),.083)
  timber(f,(x,-D-.518,2.45),(x,-D+.37,3.38),.098)
  with f.at(s*w,0,0,s*pi/2):
   p=[(-D,.38),(0,.38),(0,H-.053),(-D,3.33)]
   if s==-1:p=[(-x,z) for x,z in p][::-1]
   f.slab('wicker',p,0,.186)
   f.hit(-s*D/2,0,1.82,D,.166,3.35)
   for z in [.65,1.389,2.434]:
    timber(f,(-D*s,-.121,z),(0,-.12,z),.076)
   timber(f,(-D*s,-.124,3.139),(.06*s,-.125,H-.162),.108)
   timber(f,(-D*.877*s,-.121,.642),(-.184*D*s,-.136,2.434),.088)
   if not f.lod:
    for j in range(1,round(D/.5)):
     y=-s*D*j/round(D/.5)
     timber(f,(y,-.087,.522),(y,-.104,H-abs(y)*slope-.233),.046)
 # Back plate anchored to its own posts. The roof lap enters the masonry chase.
 B('wicker',0,-.148,H/2,W,.13,H-.175,0,True)
 for z in [.619,H-.32]:timber(f,(-w,-.212,z),(w,-.212,z),.123)
 if cheek:
  # Independent stepped rubble crosswall returning against the stair cheek.
  for j in range(4):
   x=(j-1.5)*W/4;h=H+.66+.154*cos(1.81*j)
   B('oldstone',x,.129,h/2-.096,W/4+.014,.398,h,.02,True)
   B('patina',x,.125,h-.078,W/4+.038,.53,.228,.033)
  B('splash',0,.107,.49,W,.465,1.274,.026,True)
 with f.at(0,-D):
  B('wicker',0,.031,3.021,W,.174,.602)
  timber(f,(-w,-.23,3.084),(w,-.219,3.084),.157)
  timber(f,(-w,-.27,2.896),(w,-.27,2.896),.089)
  for i in range(3):
   z=.18*(i+1);y=-1.144+.404*i
   for j in range(2):
    B('drift',0,y+.193*j,z-.079,2.331-i*.129,.202,.163,.023,True)
   timber(f,(-1.097,y-.079,z-.102),(1.122,y-.079,z-.109),.065,bend=.019)
  for s in [-1,1]:
   timber(f,(s*.868,-1.142,-.119),(s*.873,-.158,.366),.094)
  if bench and w>2.398:counter(f,bench*(w/2+.515),-.372,bench)
  f.socket('load',0,-.081,.54)
 f.socket('bearing',0,.321,H+.271)
def house(A,width=5.52,depth=4.35,rise=1.94,bench=1,cheek=False,registry=None):
 if not (4.36<=width<=8.2 and 3.28<=depth<=7.2 and 1.13<=rise<=.61*depth and bench in (-1,0,1)):raise ValueError('invalid lean-to dimensions')
 args=(float(width),float(depth),float(rise),int(bench),bool(cheek))
 name='LeanReed'+hashlib.sha256(repr(args).encode()).hexdigest()[:10]
 (variants if registry is None else registry)[name]=lambda f:build(f,*args)
 A(name);A('Leaf',0,-depth-.081,.54)
 return name
def runoff(f):
 # A split hollow log braced by iron straps, with pegged cross-ties.
 n=6 if f.lod else 14
 for side in [-1,1]:
  for j in range(n//2):
   def p(i,x,d):
    a=(i/(n/2))*1.43
    return (x,side*d*sin(a),.148-d*cos(a)-.004*x)
   pg=[p(j,0,.143),p(j+1,0,.143),p(j+1,0,.102),p(j,0,.102)]
   if side<0:pg.reverse()
   f.loft('drift',[pg,[(5.216,y,z-.021) for x,y,z in pg]])
 if f.lod:return
 for x in [.153,1.561,3.283,5.019]:
  for j in range(12):
   a=pi*j/12
   def q(t):return (x,.15*cos(t),.154-.149*sin(t)-.004*x)
   f.beam('iron',q(a),q(a+pi/12),.034,rounds=6)
  for s in [-1,1]:f.box('iron',x,s*.159,.101,.057,.022,.18,.005)
  timber(f,(x,-.183,.128),(x,.188,.124),.03,bend=.005)
def court(f):
 # Reclaimed broken flag paving over red gravel, edge setts laid to drain.
 W=13.97;D=10.52
 f.box('earth',0,0,-.119,W,D,.267,.015,True)
 if f.lod:return
 for row in range(29):
  a=-D*.5+row*D/29;b=a+D/29
  n=f.r.choice((31,32,33))
  cuts=[-W*.5]+[-W*.5+W*j/n+f.r.uniform(-.091,.091) for j in range(1,n)]+[W*.5]
  for i,(l,r) in enumerate(zip(cuts,cuts[1:])):
   z=f.r.uniform(.014,.052);ch=f.r.uniform(.034,.121)
   ch=min(ch,(r-l)*.322)
   pg=[(l+.016,a+ch),(l+ch,a+.017),(r-ch,a+.022),(r-.018,a+ch),(r-.023,b-ch),(r-ch,b-.031),(l+ch,b-.018),(l+.019,b-ch)]
   mid=np.mean(pg,axis=0)
   v=f.r.random()
   m='splash' if v<.68 else 'patina' if v<.76 else 'damp'
   f.loft(m,[[(x,y,-.035) for x,y in pg],[(x,y,z-.024) for x,y in pg],[(*((np.array([x,y])-mid)*.822+mid),z+f.r.uniform(-.009,.009)) for x,y in pg]])
def register_parts(lib):
 lib['ReedCourt']=court
 lib['Runoff']=runoff
def place(lib,at,reserve,homes,rect):
 register_parts(lib)
 import register
 cx,cy=register.place(104,34,'Giovesse')
 x,y=cx-10.91,cy-18.73
 C=at(cx,cy,0,'Giovesse common',13.2)
 C('ReedCourt',-10.91,-18.73)
 # Collect rainwater below the projecting western tower.
 C('CisternCut',-17.117,-13.504,.034)
 C('Ivy',-17.863,-13.668,3.045,0,.79,1,1.14)
 C('Creeper',-15.877,-13.672,5.982,0,.492,1,1.1)
 C('Ivy',-10.557,-11.056,7.005,0,.955,1,1.151)
 C('Ivy',-5.818,-11.046,7.367,0,.838,1,1.169)
 C('Runoff',-16.518,-16.712,.026)
 C('Runoff',-11.302,-16.712,.026,0,.677)
 C('Creeper',-3.62,-20.737,4.694,0,.748,1,.914)
 reserve(rect(x,y,14.17,10.67,0),13.2)
 # Two along the battered curtain and one returning along the stair cheek.
 for j,(u,v,a,w,d,r,s) in enumerate([(-13.067,-10.848,0,5.084,4.138,1.93,1),(-8.015,-10.797,0,5.020,3.372,1.613,0),(-3.067,-18.072,-pi/2,4.948,3.288,1.578,-1)]):
  name='Giovesse hut '+str(j+1);x,y=cx+u,cy+v
  A=at(x,y,a,name,13.2);key=house(A,w,d,r,s,j==2,lib)
  for sign in [-1,1]:
   if sign==1 and j==1:continue
   A('Ivy',sign*(w*.5-.277),.036,3.747+r,0,.498,1,.911)
  c=[x+sin(a)*d/2,y-cos(a)*d/2,13.2]
  reserve(rect(*c[:2],w,d,a),13.2)
  homes.append(dict(name=name,centre=c,yaw=a,bays=[w/3.2,d/3.2],levels=1,doors=[[x+sin(a)*(d+.081),y-cos(a)*(d+.081),13.74,a]],**(dict(party=dict(run="Giovesse scarp",slot=j)) if j<2 else {}),style=['reed-lean-to'],bearing=[x,y,13.2],kit=key))

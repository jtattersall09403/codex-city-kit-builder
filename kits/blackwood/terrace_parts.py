"""Arcaded retaining wall, grade-fitted ceremonial flights, vented two-pitch roofs."""
from fabric import *
from functools import partial
import backing
BAYS=('Terrace','TerraceB','TerraceC','TerraceD')
def bay(i,j=0):
 """The bay that stands i-th on the j-th run: no two neighbours alike, and no short round of them."""
 return BAYS[(0,2,1,3,0,3,1,2,3,1,0,2,1)[(i+5*j)%13]]
def retain(f,kind=0):
 """One bay. The four kinds differ only in how wet they are and where the water comes from.

 0 runs from the ledge; 1 the same stone with other stains; 2 dry for four courses under the ledge; 3 a weep hole
 low in the arch, wet from there down. A course is a third of a metre, so stains move and joints do not."""
 B=f.box
 along,up,dry=((0,0,0),(.43,5,0),(.18,9,4),(.67,2,2))[kind];h=dry/3
 B('splash',0,0,-6.303-h/2,3.2,1.099,6.258-h,.021,True)
 if dry:B('oldstone',0,0,-3.174-h/2,3.2,1.097,h,.021,True)
 B('oldstone',0,.167,-1.809,3.2,.871,3.56,.011,True)
 # Another part of the same painted wall, moved by whole courses of its twelve.
 for m in ('splash','oldstone'):f.faces[m]=[(p,q,(s[0]+along,s[1]+up/12)) for p,q,s in f.faces[m]]
 if kind==3:
  x=-.31;z=-3.174-h
  B('shadow',x,-.545,z+.02,.19,.03,.17)
  for s in (-1,1):B('patina',x+s*.15,-.56,z+.02,.11,.11,.24,.012)
  B('patina',x,-.56,z+.17,.44,.13,.1,.012);B('patina',x,-.6,z-.12,.36,.22,.09,.014)
 for s in [-1,1]:
  B('patina',1.411*s,-.344,-1.551,.386,.723,3.201,.018)
  B('oldstone',1.411*s,-.369,-4.524,.372,.781,3.017)
  # The pier goes on down to the wall's own foot, a little wider under its last course.
  B('oldstone',1.411*s,-.369,-6.79,.372,.781,2.52);B('splash',1.411*s,-.385,-8.741,.4,.829,1.382,.021)
  for z in [-.304,-1.872,-2.027,-3.415,-5.442]:B('patina',1.393*s,-.428,z,.414,.766,.18,.014)
 # Where the run turns, two bays' piers part by a finger's breadth: a course set just behind their faces closes it.
 B('oldstone',1.6,-.32,-4.83,.16,.74,9.2)
 B('basalt',0,-.354,-.274,3.2,.626,.397,.013)
 B('patina',0,-.119,-.063,3.2,1.344,.234,.013)
 f.arch('patina',0,-.438,-1.942,1.024,.247,.368,13,1.217)
 for s in [-1,1]:
  B('patina',1.125*s,-.433,-2.934,.197,.349,2.057,.011)
  if not f.lod:B('patina',1.377*s,-.70,-.741,.205,.12,.235,.03)
 f.socket('left',-1.6,0,0);f.socket('right',1.6,0,0)
def guard(f):
 for z,w,h in [(.147,.807,.311),(.276,.711,.184),(.714,.573,.928),(1.205,.712,.208),(1.363,.803,.141)]:
  f.box('patina',0,0,z,w,w,h,.021)
 f.turn('freestone',0,0,[(1.413,.177),(1.611,.182),(1.723,.257),(1.914,.191),(2.049,.06)],9)
 f.hit(0,0,.755,.708,.708,1.69)
# Plain courses of one retaining bay without its arcade: material, outward
# and inward face from the rail line, low and high Z below the walk.
plain=(('splash',.5495,.5495,-9.432,-3.174),('oldstone',.2685,.6025,-3.589,-.029),
       ('basalt',.667,-.041,-.4725,-.0755),('patina',.791,.553,-.18,.054))
def blind(f):
 # The same wall where a building already stands against the hill.
 for m,front,back,low,high in plain:f.box(m,0,(back-front)/2,(low+high)/2,3.2,front+back,high-low,.012,m=='splash')
 f.socket('left',-1.6,0,0);f.socket('right',1.6,0,0)
def walk(f):
 # Flagged wall walk where the platform pavement stops short of the parapet.
 # It lies 15 mm under the pavement so an overlap stays hidden.
 f.box('oldstone',0,1.3,-.14,3.2,1.6,.25);f.box('flags',0,1.3,.035,3.2,1.6,.1,.012)
 f.hit(0,1.3,-.09,3.2,1.6,.35)
def balustrade(f,n):
 # The street rail at its own 399 mm baluster pitch for a short or odd run.
 L=n*.4
 f.box('freestone',0,0,.094,L,.41,.188,.015)
 f.box('ivory',0,0,.966,L+.003,.382,.162,.016)
 for i in range(n):
  f.turn('freestone',(i-(n-1)/2)*.399,0,[(.181,.113),(.28,.106),(.487,.068),(.715,.121),(.815,.095),(.892,.105)],8)
 f.hit(0,0,.51,L,.34,1.02)
def walked(walk,s):
 """Whether a bay centred s metres along its run lies in a flagged stretch: walk is True or [(from, to), ...]."""
 return walk is True or bool(walk) and any(a<=s<=b for a,b in walk)
def parapet(A,points,gaps=(),ivy=True,trace=None,cap=False,solid=False,lib=None,walk=()):
 """walk lays the flagged wall walk behind the rail where the pavement stops short: True for the
 whole run or (from, to) stretches in metres along it from its first point. A bay is flagged
 when its centre lies in a stretch, so the flag follows the plan, not the order of the trace."""
 run=0.
 for j,(p,q) in enumerate(zip(points,points[1:])):
  start=run;run+=hypot(*np.subtract(q,p)[:2])
  if j in gaps:continue
  x,y,z=p;v=np.subtract(q,p);d=hypot(*v[:2]);a=atan2(v[1],v[0]);n=max(1,round(d/3.2))
  if solid:
   # One blind bay and a rail cut to whole balusters. No arcade is squeezed to fit.
   count=max(2,round(d/.4));key=f'Balustrade{count}'
   lib[key]=lambda f,count=count:balustrade(f,count)
   if trace is not None:trace.append((x+.5*v[0],y+.5*v[1],z,a,d))
   A('TerraceBlind',x+.5*v[0],y+.5*v[1],z,a,d/3.2)
   if walked(walk,start+.5*d):A('TerraceWalk',x+.5*v[0],y+.5*v[1],z,a,d/3.2)
   A(key,x+.5*v[0],y+.5*v[1],z,a,d/(count*.4))
   A('UrnPier',x,y,z,a)
   continue
  if abs(v[2])>.05:raise ValueError('step the retaining run before repeating')
  for i in range(n):
   u=(i+.5)/n
   if trace is not None:trace.append((x+u*v[0],y+u*v[1],z,a,d/n))
   for k in (bay(i,j),'Rail')+('TerraceWalk',)*walked(walk,start+u*d):A(k,x+u*v[0],y+u*v[1],z,a,d/n/3.2)
   if ivy and (i+2*j)%4!=2 and not (trace is not None and backing.occupied(len(trace)-1)):
    t=x+(u-.061)*v[0];s=y+(u-.061)*v[1]
    A('Ivy',t+.85*sin(a),s-.85*cos(a),z+.294,a,.964,1,1.617+.574*cos(i*2.79+j))
   if i%3==0:A('UrnPier',x+i/n*v[0],y+i/n*v[1],z,a)
 # A run that stops at a stair or gate closes on its own pier.
 if cap:A('UrnPier',*points[-1],a)
def fan(chords,joints,step=.14,tol=.05):
 """Narrow cuts round each named convex joint of a retaining trace.
 A chord strip leaves the bank standing outside a convex turn. Each cut is a zero-length chord
 on the joint, turned in steps of at most step radians from the first chord's bearing toward the next.
 Chords are (x, y, z, bearing, length); a joint is an (x, y) where one chord ends and the next starts."""
 cuts=[]
 for x,y,z,a,d in chords:
  q=np.array([x,y])+[cos(a)*d/2,sin(a)*d/2]
  for u,v,w,b,e in chords:
   turn=atan2(sin(b-a),cos(b-a))
   if hypot(*(q-[u-cos(b)*e/2,v-sin(b)*e/2]))<tol and turn>tol and min(hypot(*(q-j)) for j in joints)<tol:
    n=int(np.ceil(turn/step))
    cuts.extend((*q,z,a+turn*k/n,0.) for k in range(1,n))
 return cuts
def tread(f):
 B=f.box
 # Continuous bed below the longitudinal lime joint. The opposing
 # slab edges can otherwise expose a 5 mm opening between risers.
 B('oldstone',0,0,-.6825,4.859,.568,1.297)
 f.hit(0,0,-.416,4.85,.56,.827)
 for i in range(6):
  x=(i-2.5)*.81
  B('patina',x,0,-.077,.806,.562,.154,.011)
  if not f.lod:B('freestone',x,-.267,-.042,.803,.086,.078,.009)
def flight(A,start,end,lo=2.5,hi=2.5):
 # Start and end are the two finished levels. lo/hi reserve horizontal
 # landing lengths, not sections of an unbuilt slope.
 if not np.isfinite([*start,*end,lo,hi]).all() or min(lo,hi)<0:raise ValueError('stair levels')
 if end[2]<start[2]:start,end,lo,hi=end,start,hi,lo
 v=np.subtract(end,start);L=hypot(*v[:2]);a=atan2(v[1],v[0])-pi/2
 if L<=lo+hi or v[2]<=0:raise ValueError('stair rise or run')
 n=ceil(v[2]/.181);d=(L-lo-hi)/n;h=v[2]/n
 if d<.303:raise ValueError('stair rise or run')
 for station,sign,z,length in [(lo,-1,start[2],lo),(L-hi,1,end[2],hi)]:
  # Retain the standard 1.154 m socket extension on zero-inset stairs.
  # Extend 580 mm beyond the approach to support the full actor.
  # Butt seat ends and lap 28 mm under the first step only.
  length=max(1.154,length+.58)
  count=ceil(length/1.4);pitch=length/count
  for j in range(count):
   lap=.028 if j==0 else 0.
   along=station+sign*((j+.5)*pitch-lap*.5)
   x,y=start[:2]+v[:2]*(along/L)
   A('StairSeat',x,y,z+.012,a,1,(pitch+lap)/1.182)
 for i in range(n):
  t=(lo+(i+.5)*d)/L
  x,y=start[:2]+v[:2]*t
  z=start[2]+(i+1)*h+.032
  A('Tread',x,y,z,a,1,d/.56,1)
  for s in [-1,1]:
   dx,dy=around(2.244*s,0,a)
   A('Cheek',x+dx,y+dy,z,a,1,d/.56,1)
   if i in [0,n-1]:A('UrnPier',x+dx,y+dy,z,a)
def cheek(f):
 f.box('oldstone',0,0,-1.909,.477,.562,5.096,.014,True)
 f.box('patina',0,0,.644,.534,.583,.164,.012)
def pitched(f,n=2,d=2):
 B=f.box
 L=n*3.2+.988;W=d*1.6+.574;H=1.23*d+.62
 for side in [-1,1]:
  with f.at(a=0 if side==1 else pi):
   slope=hypot(H,W)
   with f.at(0,-W,0,axes=np.array([[1,0,0],[0,W/slope,-H/slope],[0,H/slope,W/slope]])):
    import roofing
    roofing.sheet(f,L,slope,bed=.0315,thickness=.157,m='umber');roofing.bearing(f,L,slope,bed=.0315)
   f.beam('oak',(-L*.5,-W+.063,-.146),(L*.5,-W+.063,-.146),.222,.268,.015)
   for x in np.arange(-L*.5+.321,L*.5,.614):f.beam('drift',(x,-W,-.211),(x,-W+.794,-.064),.151,.121,.008)
   with f.at(L*.5-.559,0,0,pi/2):
    f.slab('plaster',[(-W+.39,-.064),(W-.39,-.064),(0,H-.189)],0,.221)
    B('oak',0,-.155,.018,2*W-.361,.233,.19,.016)
    B('oak',0,-.149,H*.46,.173,.191,H*.95,.018)
    for s in (-1,1):
     f.beam('oak',(0,-.37,H-.046),(s*W,-.37,-.112),.196,.223,.015)
     f.beam('cedar',(s*1.739,-.144,.048),(0,-.144,H*.614),.164,.141,.011)
     for j in [1,2,3]:
      h=H*(1-j*.748/(W-.347))
      if h>.24:B('oak',s*j*.748,-.166,h/2,.113,.161,h,.009)
 roofing.ridge(f,L+.32,H)
def register(lib):
 lib['StairSeat']=lambda f:f.box('wash',0,0,-.317,4.947,1.182,.634,.009,True)
 lib.update({k:partial(retain,kind=n) for n,k in enumerate(BAYS)});lib.update(TerraceBlind=blind,TerraceWalk=walk,UrnPier=guard,Tread=tread,Cheek=cheek)
 for n,d in [(2,2),(3,2),(4,2),(3,1),(2,1),(4,3)]:
  lib[f'Pitch{n}x{d}']=lambda f,n=n,d=d:pitched(f,n,d)

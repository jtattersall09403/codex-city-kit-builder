"""Fit tiled wings to actual surveyed rear wall faces. Sector boundaries belong to the streets."""
from fabric import *
import rings,shapely as sh
from hashlib import sha256
def endwall(f,p,q,h,g):
 # Splayed cut at the end of a lean-to with a raking bargeboard and a lead cap.
 L=math.dist(p,q)
 with f.at(*p,a=atan2(*(q-p)[::-1])):
  f.slab('ochre',[(0,-.07),(L,-.07),(L,g-.09),(0,h-.09)],.082,.236)
  f.box('splash',L*.5,.099,.125,L,.322,.958,.015)
  f.hit(L*.5,.076,1.512,L,.281,3.71)
  f.beam('oak',(0,0,h-.151),(L,0,g-.151),.183,.233,.013)
  f.beam('patina',(0,0,h+.064),(L,0,g+.064),.124,.341,.011)
  n=max(2,round(L/1.35))
  for j in range(n+1):
   x=.186+(L-.372)*j/n;top=h+(g-h)*x/L
   f.box('oak',x,-.046,(top+.487)/2,.161,.156,top-.497,.009)
   f.box('patina',x,.024,.558,.319,.276,.214,.017)
   if j:f.beam('oak',(x,-.04,top-.121),(x-(L-.178)/n*.648,-.04,top-1.137),.112,.13,.012)
  for z in (.699,2.476):f.box('oak',L*.5,-.037,z,L,.147,.137,.012)
def joint_spline(f,ridge,eave):
 # Loose tongue inside the 141 mm deck. A single owner at the right
 # edge closes hairline gaps from independent weathering at a butt joint.
 p,q=np.array(ridge,float),np.array(eave,float)
 v=q-p
 n=unit(np.array([-v[1],v[0],0.]))*.028
 # Ends sit under the two lead aprons. Leave both exposed pans alone.
 f.loft('oak',[[t+s*n+[0,0,z] for s,z in ((-1,-.159),(1,-.159),(1,-.094),(-1,-.094))]
               for t in (p+.006*unit(v),q-.006*unit(v))])

def wedge(f,xy,l,r):
 p,q,a,b=xy
 # p,q = arena chord. a,b = rear bearing at the house. High apron against arena.
 h=5.136;g=3.159
 rings.tiles(f,np.c_[np.array([p,q,a,b]),[h,h,g,g]])
 for x,y,name in [(p,q,'drum'),(a,b,'bearing')]:
  z=h if name=='drum' else g
  f.socket(name,*((x+y)*.5),z,atan2(*(y-x)[::-1]))
  f.beam('patina',(*x,z+.097),(*y,z+.097),.218,.25,.013)
 if l:endwall(f,p,a,h,g)
 if r:endwall(f,b,q,g,h)
 if not r:joint_spline(f,(*q,h),(*b,g))
def link(A,start,count,rear,registry=None,y=None):
 """Fit a roof run from the specified sectors to two successive points on a party face."""
 y=y or rings.YARD;n=y['n'];r=13.31+y['d']
 if registry is None:
  from returns import variants as registry
 pts=np.array(rear,float)
 if pts.shape!=(2,2) or not np.isfinite(pts).all() or not (type(start)==type(count)==int and 1<=count<=8 and 0<=start<n):
  raise ValueError('two rear anchors and one to eight sectors required')
 if not 1.56<=math.dist(*pts)/count<=4.5:raise ValueError('check width at the rear wall')
 pieces=[]
 for i in range(count):
  j=(start+i)%n
  if j in y['gates']:raise ValueError('leave the arena gates clear')
  p,q=[np.array(around(s*r*y['K'],-r,j*pi/(n/2))) for s in (-1,1)]
  a,b=[pts[0]+(pts[1]-pts[0])*t/count for t in (i,i+1)]
  P=sh.Polygon([p,a,b,q])
  if not (P.is_valid and P.exterior.is_ccw and P.equals(P.convex_hull)) or not all(1.6<=math.dist(*v)<=8.55 for v in [(p,a),(q,b)]):
   raise ValueError(('check rear cut',j))
  R=np.array([p,q,a,b])-p
  key='RimLink'+sha256(R.round(6).tobytes()+bytes([i==0,i==count-1])).hexdigest()[:10]
  registry[key]=lambda f,R=R,l=i==0,r=i==count-1:wedge(f,R,l,r)
  A(key,*p)
  pieces.append((j,key,P))
 return pieces
def court(A,runs=None,links=(),y=None):
 """Full circuit including its paired gate routes and any fitted rear returns.

 `y` is the yard ring of rings.yard(plan), Gideon's by default. With no runs each gate gets its own bay."""
 if runs is None:
  runs=[dict(start=g,uses=['gate']) for g in y['gates']] if y else [dict(start=9,uses=['gate']),dict(start=24,uses=['shop','bench','forge','gate','draper','trough'])]
 n=(y or rings.YARD)['n']
 runs=list(rings.scheduled(runs,n))
 used=set()
 A('Arena')
 for run in runs:
  rings.stalls(A,**run,y=y)
  for i in range(len(run['uses'])):
   j=(run['start']+i)%n
   used.add(j)
 if not used.issuperset((y or rings.YARD)['gates']):raise ValueError('provide both gate bays')
 for fit in links:
  for j,key,pg in link(A,**fit,y=y):
   if j in used:raise ValueError('overlapping abutment')
   used.add(j)
 finish(A,runs,used,y=y)
def finish(A,runs,used,supplied=(),y=None):
 if y is None:
  seat=rings.seating();y=dict(rings.YARD,gates=seat['gates'],stairs=seat['stairs'])
 n,gates,d=y['n'],y['gates'],y['d'];open_rail=rings.railless(n,gates,y['stairs'])
 for j in range(n):
  t=j*pi/(n/2)
  if j in gates or j in supplied:continue
  if not any((j-v['start'])%n<len(v['uses']) for v in runs):A('RimBack',0,0,0,t)
  if j not in used:
   A('RimBase',0,0,0,t)
   if j%3==0:A('RimGrill',0,0,0,t)
   if j%5==2:A('Ivy',*around(.837,-13.616-d,t),6.11,t,.618,1,1.327)
  # No rail crosses the aisle flanks or the spectator stair beside each gate.
  if j not in open_rail:A('RimRail',0,0,0,t)
  # Inward pennons hang from the drum's inner face, turned about the ring centre.
  if j%3==0:A('RimBanner',*around(0,-26.585-2*d,t),-.039,t+pi)
  if j%3==1:A('RimBanner',0,0,0,t)

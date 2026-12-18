"""Fit tiled wings to actual surveyed rear wall faces. Sector boundaries belong to the streets."""
from fabric import *
import rings,shapely as sh
from hashlib import sha256
@lru_cache(None)
def settlement_plan():return site_plan('arena.json')
def party(name,side,i,lvl):
 if side!=2 or lvl:return False
 for fit in settlement_plan()['abutments']:
  if name in fit['rear']:
   # Rear bays are generated from local right to left.
   return i==0 or fit['cut'][0]<0
 return False
def bearing(h,u):
 return np.array(h['centre'][:2])+around(u,h['bays'][1]*1.6,h['yaw'])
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
def fill(lib,at,homes,reserve,roads,width):
 x,y,z=settlement_plan()['centre']
 plots={h['name']:h for h in homes}
 origins=np.array([x,y])
 closed=[];joins=[];used=set();occupied=[]
 parcels=[]
 for h in homes:
  if 'bays' not in h:continue
  w,d=np.array(h['bays'])*1.6
  parcels.append(sh.Polygon([np.array(h['centre'][:2])+around(u,v,h['yaw']) for u,v in [(-w,-d),(w,-d),(w,d),(-w,d)]]))
 streets=sh.union_all([sh.LineString(np.array(line)[:,:2]).buffer(width(k)*.5) for k,line in roads.items()])
 def record(j,P):
  if j%36 in used:raise ValueError(('occupied sector',j))
  used.add(j%36)
  if not P.is_valid or not P.equals(P.convex_hull) or P.intersection(streets).area>.001:raise ValueError(('bad sector',j))
  if any(P.intersection(Q).area>.0001 for Q in parcels+occupied):raise ValueError(('arena encroachment',j))
  occupied.append(P)
  reserve(P,z)
  if j not in (9,27):closed.append(P)
 for run in settlement_plan()['runs']:
  name=run['name'];S=run['start'];jobs=run['uses']
  A=at(x,y,0,name,z)
  rings.stalls(A,S,jobs,run.get('flues',()),run.get('ivy',()),run.get('shared',()))
  for i,job in enumerate(jobs):
   j=S+i
   record(j,sh.Polygon([origins+around(s*r*rings.K,-r,j*pi/18) for r,s in [(13.28,-1),(16.4,-1),(16.4,1),(13.28,1)]]))
 for fit in settlement_plan()['abutments']:
  hosts=[plots[n] for n in fit['rear']]
  left,right=fit['cut'];seq=fit['sectors'];n=len(seq)
  start=bearing(hosts[0],left);end=bearing(hosts[-1],right)
  line=sh.LineString([start,end])
  chain=[start]
  for h in hosts:
   w=h['bays'][0]*1.6
   lo=left if h is hosts[0] else -w
   hi=right if h is hosts[-1] else w
   if not -w<=lo<hi<=w or math.dist(chain[-1],bearing(h,lo))>.0001:raise ValueError(('disconnected rear bearing',h['name']))
   chain.append(bearing(h,hi))
  if abs(line.length-sh.LineString(chain).length)>.0001:raise ValueError(('bent house face',fit['name']))
  if not n or not set(seq).isdisjoint({9,27}) or any(b-a!=1 for a,b in zip(seq,seq[1:])):raise ValueError('fit consecutive sectors outside both gates')
  fitted=link(at(x,y,0,fit['name'],z),seq[0],n,np.array([start,end])-origins,lib)
  for j,key,P in fitted:
   P=sh.transform(P,lambda xy:xy+origins);record(j,P)
   joins.append(dict(sector=j,key=key,hosts=fit['rear'],footprint=list(P.exterior.coords)[:-1],bearing=line.length/n,roadGap=P.distance(streets)))
 # The rear wall and coping continue across tight lanes where a full bay would block traffic.
 A=at(x,y,0,'Arena',z)
 finish(A,settlement_plan()['runs'],used)
 Path('survey/arena.json').write_text(json.dumps(dict(walks=settlement_plan()["walks"],joins=joins,occupied=sorted(used)),indent=1))
 return closed

def link(A,start,count,rear,registry=None):
 """Fit a roof run from the specified sectors to two successive points on a party face."""
 if registry is None:
  from returns import variants as registry
 pts=np.array(rear,float)
 if pts.shape!=(2,2) or not np.isfinite(pts).all() or not (type(start)==type(count)==int and 1<=count<=8 and 0<=start<36):
  raise ValueError('two rear anchors and one to eight sectors required')
 if not 1.56<=math.dist(*pts)/count<=4.5:raise ValueError('check width at the rear wall')
 pieces=[]
 for i in range(count):
  j=(start+i)%36
  if j in (9,27):raise ValueError('leave the arena gates clear')
  p,q=[np.array(around(s*13.31*rings.K,-13.31,j*pi/18)) for s in (-1,1)]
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
def court(A,runs=None,links=()):
 """Full circuit including its paired gate routes and any fitted rear returns."""
 if runs is None:runs=[dict(start=9,uses=['gate']),dict(start=24,uses=['shop','bench','forge','gate','draper','trough'])]
 used=set()
 A('Arena')
 for run in runs:
  rings.stalls(A,**run)
  for i in range(len(run['uses'])):
   j=(run['start']+i)%36
   if j in used:raise ValueError('overlapping stall runs')
   used.add(j)
 if not used.issuperset({9,27}):raise ValueError('provide both gate bays')
 for fit in links:
  for j,key,pg in link(A,**fit):
   if j in used:raise ValueError('overlapping abutment')
   used.add(j)
 finish(A,runs,used)
def finish(A,runs,used):
 for j in range(36):
  if j in (9,27):continue
  if not any((j-v['start'])%36<len(v['uses']) for v in runs):A('RimBack',0,0,0,j*pi/18)
  if j not in used:
   A('RimBase',0,0,0,j*pi/18)
   if j%3==0:A('RimGrill',0,0,0,j*pi/18)
   if j%5==2:A('Ivy',*around(.837,-13.616,j*pi/18),6.11,j*pi/18,.618,1,1.327)
  if j not in (8,10,26,28):A('RimRail',0,0,0,j*pi/18)
  if j%3==0:A('RimBanner',*around(0,-26.585,j*pi/18),-.039,j*pi/18+pi)
  if j%3==1:A('RimBanner',0,0,0,j*pi/18)

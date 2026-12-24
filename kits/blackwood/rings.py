"""Arena service fronts. Positive local Y goes into the shop. One chord spans ten degrees."""
from fabric import *
from fittings import lantern,hoop
from footway import stone
from roofing import cover_between
K=math.tan(pi/36)
def _departure(points):
 # Vertical discrepancy at the unused corner of each facet on the splay.
 # A rectangular or planar seat needs no extra stations.
 a,b,c,d=np.asarray(points,float)
 out=0.
 for start,u,v,test in ((a,b,d,c),(b,c,a,d),(c,d,b,a),(d,a,c,b)):
  n=np.cross(u-start,v-start)
  if abs(n[2])<1e-8:raise ValueError('Degenerate tile seat')
  out=max(out,abs((test-start)@n/n[2]))
 return out

def _pitch(f,P,material,stations,low,high,lip=0):
 # One continuous thickness section. Advancing along the fall keeps the
 # same top diagonal as the clay courses. No internal end faces.
 f.loft(material,[[P(s,t,z+lip*t) for s,z in ((0,low),(1,low),(1,high),(0,high))]
                  for t in np.linspace(0.,1.,stations+1)])

def _course(f,P,t,u,strips):
 # The pan follows the chord at its head and mouth. Interpolate down
 # each rafter at intermediate stations to avoid bridged corners.
 f.loft('fired',[[P(s,r,z+(.038 if r==u else 0))
                  for r,z in ((t,-.106),(u,-.106),(u,0.),(t,0.))]
                 for s in np.linspace(1.,0.,strips+1)])

def tiles(f,corners):
 # Carry each cap from the hanging lip to the masonry seat along a diverging rafter.
 p,q,a,b=corners
 def P(s,t,h=0):return (p*(1-s)+q*s)*(1-t)+(a*(1-s)+b*s)*t+[0,0,h]
 v=[a,b,q,p]
 departure=_departure(v)
 dressed=departure>.004
 n=1 if f.lod else max(4,round((math.dist(p,a)+math.dist(q,b))/.779))
 if dressed:
  # The backing must follow the same bilinear seat as the cap rolls.
  stations=min(12 if f.lod else 48,max(3,math.ceil(departure/(.25 if f.lod else .085))))
  _pitch(f,P,'oak',stations,-.197,-.056)
  if f.lod:
   _pitch(f,P,'clay',stations,-.106,0.,.038)
   n=0
 else:
  f.loft('oak',[(np.array(v)-[0,0,d]).tolist() for d in [.197,.056]])
 for j in range(n):
  t=j/n;u=1. if j==n-1 else (j+1.074)/n
  if dressed:
   strips=min(11,max(1,math.ceil(departure*(u-t)/.056)))
   _course(f,P,t,u,strips)
  else:
   f.loft('clay' if f.lod else 'fired',[[P(s,r,z+(.038 if r==u else 0)) for s,r in [(0,u),(1,u),(1,t),(0,t)]] for z in [-.089,.0]])
  if f.lod:continue
  for k in range(11):
   s=(k+.5)/11;w=f.r.uniform(.058,.078)
   # Broken rhythm of overlapping clay barrels, open mouths at the eaves.
   m='smoked' if f.r.random()<.34 else 'fired'
   first=j==n-1
   lip=P(s,u+(f.r.uniform(.001,.012) if first else 0),.031)
   head=P(s,t-.003,.009)
   cover_between(f,lip,head,w,m,starter=first,run=(n-1-j)*.395)
 for s in np.linspace(.036,.964,6 if not f.lod else 2):
  f.beam('oak',P(s,0,-.237),P(s,1.024,-.248),.127,.169,.011)
  if not f.lod:f.beam('bronze',P(s,1.021,-.248),P(s,1.037,-.248),.041,rounds=6)
 for t in (.08,.967):f.beam('oak',P(0,t,-.192),P(1,t,-.192),.182,.223,.012)
def canopy(f,peak=4.94,eave=3.51,K=K,d=0.):
 # K is the half chord per metre of radius and d the drum's radial shift from Gideon's ring.
 line=lambda r,h,s:np.array([s*K*r,-r,h])
 p,q,a,b=[line(r,h,s) for r,h in [(13.324+d,peak),(17.03+d,eave)] for s in (-1,1)]
 tiles(f,[p,q,a,b])
 f.beam('patina',p+[0,0,.075],q+[0,0,.075],.17,.283,.016)
 f.beam('clay' if f.lod else 'fired',p+[0,0,.083],a+[0,0,.095],.18,rounds=9)
 f.socket('back',0,p[1],peak)
 f.socket('front',0,a[1],eave)
def stall(f,throat=False,work=None,e=0.):
 # e moves both posts and everything bearing on them out by the ring's extra half chord
 # (spread(y,16.424)); spans grow by 2e. The work reserve and the counter stay centred.
 for s in (-1,1):
  x=(1.342+e)*s
  f.box('oldstone',x,.0,.427,.369,.418,1.171,.026,True)
  f.box('patina',x,-.011,1.008,.398,.461,.187,.019)
  f.box('oak',x,0,2.139,.285,.291,2.212,.011,True)
  for z in (1.151,2.151,2.938):
   f.box('iron',x,-.013,z,.313,.305,.095,.006)
   f.beam('bronze',(x,-.15,z),(x,-.183,z),.053,rounds=6)
  f.beam('oak',(x,-.022,2.197),((.697+e)*s,-.022,3.088),.156,.189,.013)
  f.beam('oak',(x,.055,2.417),(x,-.585,3.154),.134,.149,.008)
  f.box('oak',x,0,3.064,.387,.493,.156,.007)
 f.box('oak',0,0,3.221,2.977+2*e,.347,.266,.016)
 if work:
  # Blank work bay. A single external station may occupy this rectangle. Keep the
  # front clear for its animation and approach. These are reference sockets only.
  f.socket('object-'+work,0,1.76,.0)
  f.socket('actor-'+work,0,.313,.036,pi)
  for x,y,name in [(-.971,.924,'object-min'),(.971,2.596,'object-max'),(-1.021,-.824,'actor-min'),(1.021,.897,'actor-max')]:
   f.socket(name,x,y,2.99 if name=='object-max' else 2.121 if name=='actor-max' else 0)
  return
 if throat:
  f.arch('oak',0,-.032,2.144,1.188+e,.159,.237,13,.873)
  with f.at(0,1.061,2.806):lantern(f)
  f.beam('oak',(-1.318-e,1.061,4.028),(1.318+e,1.061,4.028),.168,.191,.009)
  f.beam('iron',(0,1.061,3.217),(0,1.061,4.094),.044)
 else:
  f.box('oldstone',0,.216,.343,2.419+2*e,.564,.836,.018,True)
  for j in range(9):
   f.box('cedar',.258*(j-4),-.07,.438,.256,.114,.745,.014)
  for y in (-.138,.165,.468):
   f.box('oak',0,y,.882,2.578+2*e,.304,.154,.018)
  for x in (-.869,.869):f.beam('oak',(x,.011,.441),(x,-.299,.803),.102,.092,.01)
  for s in [-1,1]:
   f.box('iron',s*.906,-.146,.482,.065,.053,.787,.006)
   for z in [.163,.752]:f.beam('bronze',(s*.906,-.164,z),(s*.906,-.19,z),.046,rounds=6)
 if throat:
  f.box('oak',0,.08,3.493,2.848+2*e,.169,.328,.009)
  for x in [-.95,0,.95]:f.box('oak',x,0,3.475,.225,.293,.53,.013)
  f.box('oak',0,0,3.736,2.917+2*e,.358,.212,.008)
  for x in np.linspace(-1.21-e,1.21+e,9):
   f.beam('iron',(x,-.068,3.465),(x,-.18,3.465),.089,rounds=8)
   f.beam('bronze',(x,-.181,3.465),(x,-.22,3.465),.046,rounds=7)
  # Tie the two terminating buttresses over the high throat.
  f.box('brick',0,3.162,5.294,2.415+2*e,.434,1.492,.014)
  f.box('patina',0,3.115,6.064,2.49+2*e,.696,.196,.021)
  f.box('oak',0,3.169,4.533,2.526+2*e,.519,.307,.015)
  f.hit(0,3.145,5.202,2.39+2*e,.453,1.626)
  f.socket('passage',0,0,0)
 else:f.socket('counter',0,-.27,.969)
def drum(f,u=1.,d=0.):
 # u scales the chord dressing and d moves it out with the drum wall.
 f.box('ochre',0,-13.294-d,4.431,2.34*u,.464,3.356,.01,True)
 f.box('brick',-1.147*u,-13.347-d,4.304,.396,.695,3.912,.014)
 for z in [3.24,5.35,6.146]:
  f.box('patina',-1.151*u,-13.347-d,z,.484,.748,.136,.016)
 f.box('patina',-1.151*u,-13.347-d,6.273,.524,.792,.188,.023)
 for i in range(3):
  with f.at((i-1)*.792*u,-13.28-d,6.157+f.r.uniform(0,.017)):stone(f,'patina',.788*u,.661,.187,back=True)
 f.socket('banner',0,-13.624-d,6.005)
def base(f,u=1.,d=0.):
 f.box('splash',0,-13.493-d,.282,2.374*u,.345,1.124,.016,True)
 f.box('patina',0,-13.531-d,.843,2.398*u,.329,.167,.009)
 f.box('brick',-1.167*u,-13.466-d,1.676,.361,.471,2.585,.016)
 f.box('patina',-1.168*u,-13.469-d,.233,.47,.542,.847,.015)
 f.arch('patina',0,-13.521-d,1.618,.864,.157,.216,13,.733)
 # Each upright stands under the end of the arch it carries, the same width and in the same plane.
 for s in (-1,1):f.box('patina',s*.9425,-13.521-d,1.23,.157,.216,.784,.012)
def outward(build,d):
 # The same piece moved out with the drum wall; Gideon's ring takes it unmoved.
 if not d:return build
 def moved(f):
  with f.at(0,-d,0):build(f)
 return moved
def pennon(f):
 f.beam('bronze',(-.53,-13.624,6.005),(.53,-13.624,6.005),.051,rounds=8)
 for s in (-1,1):
  x=s*.422;f.beam('bronze',(x,-13.624,6.01),(x,-13.477,6.01),.082,rounds=8)
 from fibre_stock import woven_drop,bind_selvage
 def P(u,t):
  fold=.052*sin(u*6+t*.7)+.006*sin(u*12.27-t*1.04+.23)
  return (.427*u,-13.643-fold*t,6.005-(.862-.27*abs(u))*t-.056*(1-u*u))
 bind_selvage(f,'bronze','madder')
 woven_drop(f,P,8,6.005,bands=[(0.,'madder'),(.86,'bronze'),(.921,'madder')],
            steps=(.32,) if f.lod else (.19,.417,.69))
def partition(f,gate=False,high=False):
 h=3.33+.436*gate;H=4.842+.506*(gate or high)
 with f.at(a=pi/2):
  f.slab('brick',[(-.127,-.313),(3.202,-.313),(3.202,H),(-.127,h)],0,.246)
  f.hit(1.49,0,h*.5,3.212,.246,h)
  f.box('splash',1.476,0,.189,3.19,.295,1.052,.013)
  f.beam('oak',(-.183,0,h-.127),(3.16,0,H-.15),.172,.289,.012)
 f.box('patina',0,-.073,.369,.353,.364,1.131,.018)
 f.box('ochre',0,-.077,(h+.935)/2,.295,.245,h-.935,.009)
 f.box('patina',0,-.079,.928,.392,.378,.15,.018)
def footway(f,cellar=False,K=K,dr=0.):
 f.socket('edge',0,-19.281-dr,.062)
 for r,R,z,m in [(13.44+dr,16.31+dr,.021,'flags'),(16.29+dr,19.221+dr,.053,'wash')]:
  if cellar and r<16+dr:r=16.135+dr
  f.loft(m,[[(s*K*t,-t,h) for s,t in [(-1,R),(1,R),(1,r),(-1,r)]] for h in [-.391,z]])
  f.hit(0,-(r+R)/2,z-.143,2*K*(r+.51),R-r,.286)
 for j in range(5):
  x=(j-2)*.672
  with f.at(x,-19.158-dr,.077+f.r.uniform(-.008,.011)):
   stone(f,'patina',.667,.287,.374)
 # Barred drain mouth under the curb, dished basalt runoff below the worn lip.
 f.box('iron',0,-19.303-dr,-.054,.31,.047,.194,.012)
 for i in range(4):f.box('patina',(i-1.5)*.071,-19.339-dr,-.068,.022,.054,.17,.006)
 for a,b in zip([(.0,-.074),(.05,-.082),(.201,-.094)],[(.05,-.082),(.201,-.094),(.319,-.065)]):
  f.face('basalt',[(s*K*(19.28+dr+d),-(19.28+dr)-d,z) for s,(d,z) in [(-1,b),(1,b),(1,a),(-1,a)]])
def rails(f):
 f.box('oak',0,2.444,1.89,2.257,.15,.185,.009)
 for x in (-.812,.812):
  f.box('oak',x,2.557,1.433,.125,.373,2.275,.008)
  for z in [1.361,2.328]:
   f.beam('oak',(x,2.447,z-.381),(x,2.012,z),.099,.123,.006)
   f.box('cedar',0,2.175,z,2.236,.657,.103,.009)
 for j in range(7):
  x=(j-3)*.28;f.beam('iron',(x,2.46,1.92),(x,2.232,1.954),.039,rounds=6)
  hoop(f,x,2.245,1.878,.078,.019,'iron',pi/2)
def guard(f,r=8.36,n=36):
 # A spectator rail on the podium edge of the walk. One length spans the sector chord.
 u=r/8.957*(math.tan(pi/n)/math.tan(pi/36))
 for x in (-.71*u,.71*u):f.box('oak',x,-r,.966,.106,.137,1.167,.007)
 for x in (-.71*u,.71*u):f.box('iron',x,-r,1.435,.169,.161,.101,.008)
 f.box('oak',0,-r,1.529,1.598*u,.177,.153,.012)
 f.box('oak',0,-r,.862,1.584*u,.105,.129,.009)
 for s in [-1,1]:
  f.beam('oak',(s*.65*u,-r-.005,.872),(0,-r-.005,1.502),.091,.083,.006)
 f.hit(0,-r,1.03,1.559*u,.161,1.113)
def vent(f):
 f.slab('shadow',[(.529*cos(a),1.613+.421*sin(a)) for a in np.linspace(0,pi,11)]+[(-.529,1.169),(.529,1.169)],-13.568,.053)
 f.arch('patina',0,-13.568,1.602,.547,.119,.131,9,.426)
 for j in range(5):
  x=(j-2)*.196
  f.beam('iron',(x,-13.6,1.117),(x,-13.6,1.63+.426*sqrt(1-(x/.547)**2)),.052,.05,.003)
 f.box('patina',0,-13.62,1.149,1.452,.317,.162,.013)
 f.box('iron',0,-13.666,1.657,1.215,.061,.067,.007)
SERVICE=((9.795,10.566,.359),(10.566,11.337,.827),(11.337,12.108,1.288),(12.108,12.879,1.747))
SEATING=dict(sectors=36,rows=5,gates=(9,27),stairs=None,hand=1,stairWidth=1.4,service=24,serviceSteps=SERVICE,
             inner=8.25,outer=12.88,tread=None,rise=.37,first=.4775,aisle=2.21,wall=13.28)
def seating(plan=None):
 """Seating terms of a ring from its site plan, with the kit defaults (the Gideon ring) for the rest.

 `sectors` divide the ring. `rows` share the bank between the podium radius `inner` and
 `outer`; give `tread` instead of `outer` to set the row depth. `rise` is the step between
 rows and `first` the height of the walk behind the rail. `gates` are the open sectors.
 `stairs` are the spectator stair sectors, by default the sector two beyond each gate on
 the `hand` side (+1 or -1). `stairWidth` is the least clear width a stair sector must give
 and `aisle` the clear width kept at each gate flank. `service` is the sector whose yard
 stair runs under the outer rows, or null, with its flights in `serviceSteps`. `wall` is
 the radius of the drum wall behind the top row.
 """
 if plan is None:plan=site_plan('arena.json')
 given=plan.get('seating',{})
 seat={**SEATING,**given}
 if set(seat)-set(SEATING):raise ValueError('unknown seating term')
 if 'outer' in given and given.get('tread') is not None:raise ValueError('give outer or tread, not both')
 n=seat['sectors'];rows=seat['rows'];inner=seat['inner']
 outer=inner+rows*seat['tread'] if seat['tread'] is not None else seat['outer']
 gates=tuple(seat['gates'])
 if seat['hand'] not in (-1,1) or not n>len(gates)>0 or any(not 0<=g<n for g in gates):raise ValueError('gates and hand')
 if not inner<outer<seat['wall']:raise ValueError('the bank lies between the podium and the drum wall')
 stairs=tuple(seat['stairs']) if seat['stairs'] is not None else tuple((g+2*seat['hand'])%n for g in gates)
 service=(seat['service'],tuple(map(tuple,seat['serviceSteps']))) if seat['service'] is not None else None
 return dict(n=n,rows=rows,inner=inner,outer=outer,rise=seat['rise'],first=seat['first'],gates=gates,stairs=stairs,
             width=seat['stairWidth'],aisle=seat['aisle'],service=service,wall=seat['wall'])
def yard(plan=None):
 """The yard ring of an arena from its seating terms: sector count, gates, spectator stairs, podium,
 the half chord K per metre of radius and the drum's radial shift d from Gideon's 13.28 m wall."""
 s=plan if plan is not None and 'n' in plan else seating(plan)
 return dict(n=s['n'],gates=tuple(s['gates']),stairs=tuple(s['stairs']),inner=s['inner'],K=math.tan(pi/s['n']),d=s['wall']-13.28)
YARD=dict(n=36,gates=(9,27),stairs=(11,29),inner=8.25,K=K,d=0.)
def spread(y,r):
 """How much wider the yard ring's half chord is than Gideon's at Gideon radius r (0 on Gideon's ring)."""
 return (r+y['d'])*y['K']-r*K
# Least spread a fixed front takes at its radius. Stall posts (1.342 m out, 0.369 m square) keep
# their inner faces clear of the 1.021 m half width of a work bay's actor reserve. Cellar piers
# (outer edge 1.4425 m) stay inside the outer face of the 0.246 m party wall.
STALL_FIT=(16.424,1.021-(1.342-.1845))
CELLAR_FIT=(16.4,1.097+.3455-.123-16.4*K)
def fit(y,job):
 """Lateral fit e of a yard front on ring y: spread at the front's radius. A sector too narrow for it
 raises an error naming the smallest ring that takes it."""
 r,least=CELLAR_FIT if job=='cellar' else STALL_FIT
 e=spread(y,r)
 if e<least-1e-9:
  need=r*K+least;n=y['n'];wall=13.28+y['d']
  raise ValueError(f'a yard {job} front needs a half chord of {need:.3f} m at {r+y["d"]:.3f} m from the ring centre and this ring gives {(r+y["d"])*y["K"]:.3f} m: '
                   f'with {n} sectors the drum wall must stand at least {13.28+need/y["K"]-r:.2f} m out, or a wall at {wall:.2f} m takes at most {math.floor(pi/math.atan(need/(r+y["d"])))} sectors')
 return e
def chord(y,r):
 """Chord of the yard ring at Gideon radius r, as a fraction of Gideon's."""
 return ((r+y['d'])*y['K'])/(r*K)
def railless(n,gates,stairs):
 """Sectors with no podium rail: each gate, both its flanks and every spectator stair."""
 return {(g+d)%n for g in gates for d in (-1,0,1)}|{s%n for s in stairs}
def terrace(f,i,*,n=36,rows=5,inner=8.25,outer=12.88,rise=.37,first=.4775,gates=(9,27),stairs=None,width=1.4,aisle=2.21,service=(24,SERVICE)):
 """Seating rows of one ring sector, in the sector frame.

 Row zero is the standing walk behind the podium rail. Each row is deep enough for
 a walking body. The sector beside each gate flank is a stair of half steps, with
 two steps down to the sand across it and the flank. Rows over the service stair
 keep its soffit.
 """
 k=2*math.tan(pi/n);depth=(outer-inner)/rows
 if depth<.9 or not .3<=rise<=.4 or rows<2:raise ValueError('rows need 0.9 m depth and a rise a walker can take')
 side=1 if any((i-g)%n==1 for g in gates) else -1 if any((g-i)%n==1 for g in gates) else 0
 if stairs is None:stairs=[(g+2)%n for g in gates]
 stair=i%n in stairs
 if stair and (side or i%n in gates or inner*k*1.0114<width):raise ValueError('a spectator stair needs a whole free sector of the asked width')
 under=service and abs(i-service[0])<=1;sign=i-service[0] if under else 0
 def span(r):
  cut=max(0,aisle/2-r*k*.4858) if side else 0
  return side*cut/2,r*k*1.0114-cut,cut
 bottom=-.1555
 if under and sign:
  for m,(a,b,low) in enumerate(service[1]):
   r=(a+b)/2;inset=1.09-m*.064
   f.box('oldstone',sign*inset*.5,-r,low*.5-.04,r*k*1.0114-inset,.79,low+.11,.012,True)
 for j in range(rows):
  a=inner+j*depth;r=a+depth/2;top=first+j*rise
  x,w,cut=span(r)
  cuts=[a,*[q for q,_,_ in service[1] if a<q<a+depth],a+depth] if under else [a,a+depth]
  for u,v in zip(cuts,cuts[1:]):
   low=max([l for q,e,l in service[1] if q<(u+v)/2<=e],default=bottom) if under else bottom
   if top-low<.2:raise ValueError('row too thin over the service stair')
   f.box('oldstone',x,-(u+v)/2,(top+low)*.5,w,v-u+.01,top-low,.012,True)
  if j and not stair:f.box('cedar',x,-(a+depth-.27),top+.0255,r*k*1.0058-cut,.46,.075,.009)
  if side:f.box('patina',x-side*(r*k*.5029-.093-cut*.5),-r,top+.0045,.194,depth+.015,.164,.014)
  if stair and j<rows-1:f.box('oldstone',0,-(a+depth*.75),top+rise/4,w,depth/2+.01,rise/2,.012,True)
 if stair or side and any((i+side)%n==q for q in stairs):
  # Two steps rise from the sand to the walk across the flank and the stair sector.
  for step,h in ((0,first*2/3),(1,first/3)):
   r=inner-.16-.32*step;x,w,cut=span(r)
   f.box('oldstone',x,-r,(h+bottom)*.5,w,.33,h-bottom,.012,True)
# Open wicket: 1.7 m clear between the jambs so a 0.914 m body keeps a connected
# strip on the 0.229 m walking grid, springing at 1.95 m above the 1.83 m body.
WICKET=dict(clear=1.7,spring=1.95,hinge=.245)

def wicket(L,side=-1):
 """Screen-local hinge (u, v), open yaw and hand of each leaf. The leaves stand open at a
 right angle on the given face (-1 or +1), away from the narrow side of the screen."""
 g=WICKET['clear'];c=L/2;v=side*WICKET['hinge']
 turn=0. if side<0 else pi
 # The leaf's local -Y points away from the face; its local +X is +u when turn is 0.
 return [('L' if side<0 else 'R',c-g/2,v,turn,g/2),('R' if side<0 else 'L',c+g/2,v,turn,g/2)]

def leaf(f,w,spring):
 # One iron half leaf of a double wicket gate, modelled standing open: the origin is on
 # the hinge line at the sill and the leaf runs along local -Y. It closes by a quarter turn
 # about the hinge, anticlockwise for the left hand and clockwise for the right.
 # Collision belongs to the leaf, so it travels with the leaf when it swings.
 top=spring-.04
 f.beam('iron',(0,-.02,.04),(0,-.02,top),.05,.05,.004)
 for k in range(1,5):
  y=-(.02+k*(w-.05)/4);f.beam('iron',(0,y,.06),(0,y,top),.03,.03,.003)
 for h in (.3,top-.16):f.box('iron',0,-w/2,h,.045,w,.06,.006)
 for h in (.45,top-.35):f.box('iron',0,0,h,.06,.09,.05,.006)
 f.hit(0,-w/2,top/2+.02,.06,w,top)

def screen(f,reach,open=False,side=-1,u=1.,d=0.):
 # A barred wicket closes a slot too tight to walk. An open wicket is the same
 # round-headed brick screen with a body-sized opening. Its two iron leaves are
 # separate swinging doors (screens() places them); the screen only carries their
 # hinge sockets, labelled 'swing', at the open pose.
 L=reach+.25-(13.6+d);H=2.86
 g,z=(WICKET['clear'],WICKET['spring']) if open else (.92,1.66)
 r=g/2;c=L/2;ring=.06 if open else .15
 if not 1.9<=L<=4.4:raise ValueError('screen reach')
 if open and c-r<.5:raise ValueError('screen too short for an open wicket')
 arc=[(c+r*cos(t),z+r*sin(t)) for t in np.linspace(pi,0,9)]
 with f.at(-1.147*u,-13.6-d,0,-pi/2):
  for a,b in ((0,c-r),(c+r,L)):
   f.slab('brick',[(a,-.3),(b,-.3),(b,H),(a,H)],0,.34)
   f.box('splash',(a+b)/2,0,.19,b-a,.42,1.02,.013)
   f.box('patina',(a+b)/2,0,.745,b-a,.44,.11,.012)
  f.slab('brick',[(c-r,H),*arc[:5],(c,H)],0,.34)
  f.slab('brick',[(c+r,H),(c,H),*arc[4:]],0,.34)
  f.arch('patina',c,0,z,r,ring,.4,11)
  for s in (-1,1):f.box('patina',c+s*(r+.075),0,z/2-.1,.15,.4,z+.2,.012)
  f.box('patina',L/2,0,H+.07,L,.47,.15,.02)
  if not open:
   f.hit(L/2,0,1.3,L,.34,3.2)
   for j in range(5):
    x=(j-2)*g/5.4;f.beam('iron',(c+x,0,-.08),(c+x,0,z+sqrt(r*r-x*x)-.02),.03,.03,.003)
   for h in (.3,z-.08):f.box('iron',c,0,h,g,.045,.06,.006)
   f.box('iron',c+g/5.4/2,-.03,1.02,.17,.05,.24,.008)
   return
  # Two piers and the head above the opening; the way through stays clear.
  for a,b in ((0,c-r),(c+r,L)):f.hit((a+b)/2,0,1.3,b-a,.34,3.2)
  f.hit(c,0,(z+r+2.9)/2,g,.34,2.9-z-r)
  # Pintles on the face of each jamb, and a socket at each leaf's open pose.
  for hand,u,v,turn,w in wicket(L,side):
   for h in (.45,z-.39):f.box('iron',u,v-side*.06,h,.05,.12,.05,.005)
   f.socket('swing',u,v,0,turn)

def screens(A,lib,rows,used=(),y=None):
 # Each row is the sector whose left pilaster carries the screen, the radius of the facing wall
 # and optionally 'open' (leaves on the -v face) or 'open+' (on the +v face) for a wicket kept
 # open on a public way. An open wicket adds its two leaves as independent placements at the
 # open pose, hinged on the screen's swing sockets.
 y=y or YARD;n=y['n'];d=y['d'];u=chord(y,13.28)
 for j,reach,*state in rows:
  if {j%n,(j-1)%n}&(set(y['gates'])|set(used)):raise ValueError('screen needs open drum wall clear of both gates')
  if state not in ([],['open'],['open+']):raise ValueError(('screen state',state))
  open=bool(state);side=1 if state==['open+'] else -1
  key=f'RimScreen{round(reach*1000)}'+('' if not open else 'Open' if side<0 else 'OpenP')
  lib[key]=lambda f,reach=reach,open=open,side=side:screen(f,reach,open,side,u,d)
  t=j*pi/(n/2)
  A(key,0,0,0,t)
  if not open:continue
  L=reach+.25-(13.6+d)
  for hand,s,v,turn,w in wicket(L,side):
   name='WicketLeaf'+hand
   lib[name]=lambda f,w=w:leaf(f,w,WICKET['spring'])
   px,py=-1.147*u+v,-13.6-d-s
   A(name,px*cos(t)-py*sin(t),px*sin(t)+py*cos(t),0,t-pi/2+turn)
def cellar(f,e=0.):
 # Under the canopy a narrow unmarked stair door retains the full Leaf aperture.
 # A wider sector (e=spread(y,16.4)>0) moves the side piers out with the party walls. The piers
 # already frame the aperture, so a narrower one (down to CELLAR_FIT) sinks them into the walls.
 e=max(e,0.)
 f.socket('load',0,.103,0)
 for s in (-1,1):
  f.box('ochre',(1.097+e)*s,.191,1.681,.691,.384,3.502,.011,True)
  f.box('splash',(1.094+e)*s,.104,.194,.684,.563,.633,.013)
  for j in range(5):
   f.box('patina',s*(.882+e),.113,.228+j*.452,.269,.58,.448,.012)
  f.box('oak',s*(1.32+e),-.023,1.962,.133,.19,2.96,.012)
  f.box('patina',s*(.896+e),.094,2.241,.382,.627,.145,.016)
 f.box('ochre',0,.182,2.871,1.531+2*e,.364,1.159,.011,True)
 f.box('oak',0,-.053,2.36,1.711,.192,.141,.011)
 f.box('oak',0,-.053,3.265,2.863,.241,.209,.011)
 f.arch('patina',0,-.043,2.346,.76,.219,.327,13,.515)
 f.slab('shadow',[(.738*cos(a),2.383+.49*sin(a)) for a in np.linspace(0,pi,13)],-.036,.064)
 for i in range(-3,4):
  x=i*.187
  f.box('iron',x,-.094,2.396+.207*sqrt(1-(x/.794)**2),.041,.063,.472*sqrt(1-(x/.794)**2),.004)
 with f.at(0,-.09,.057):stone(f,'patina',1.81,.54,.168,True)
 f.hit(0,-.09,-.04,1.81,.54,.194)
def valance(f):
 # The projecting roof already shelters the stall. Hang alternating dyed
 # swatches on a rail below the front beam, inside the two rafter knees.
 f.beam('oak',(-.951,-.279,3.012),(.951,-.279,3.012),.046,rounds=8)
 for x in (-.86,.86):
  f.beam('iron',(x,-.117,3.205),(x,-.29,3.205),.031,rounds=7)
  f.beam('iron',(x,-.277,3.2),(x,-.277,2.978),.035,rounds=7)
  f.beam('bronze',(x,-.24,3.015),(x,-.321,3.015),.05,rounds=7)
 n=3 if f.lod else 9
 for j in range(7):
  def point(u,v):
   l=.454+.051*cos(1.96*j)+.093*sin(pi*u)
   x=(j-3)*.232+(u-.5)*.23+.009*v*sin(1.731*j+v)
   y=-.282-.042*v-.026*sin(2*tau*u+.61*j+.75*v)*v
   return x,y,3.015-l*v
  for i in range(n):
   a=i/n;b=(i+1)/n
   steps=[0,.55,1] if f.lod else [0,.18,.47,.69,.857,.91,1]
   for c,d in zip(steps,steps[1:]):
    q=[point(a,c),point(a,d),point(b,d),point(b,c)]
    mat='straw' if (c==.857 or j%2) else 'madder'
    f.sheet(mat,q,uv=[(u*.23,v*.548)for u,v in [(a,c),(a,d),(b,d),(b,c)]])

def register(lib,y=None):
 """Yard ring stock. Gideon's ring by default; yard(plan) fits the chord and drum pieces to another arena."""
 if y is not None:
  register(lib)
  K_,d,n=y['K'],y['d'],y['n'];u=chord(y,13.28)
  # Stall and cellar fronts fit the sector when baked, or name the smallest ring that takes them.
  lib.update(RimSmithBay=lambda f:stall(f,work='smith',e=fit(y,'forge')),RimClothBay=lambda f:stall(f,work='cloth',e=fit(y,'draper')),
             RimArch=lambda f:stall(f,True,e=fit(y,'gate')),RimStall=lambda f:stall(f,e=fit(y,'bench')),RimCellar=lambda f:cellar(f,fit(y,'cellar')))
  lib.update(RimRail=lambda f:guard(f,y['inner']+.11,n),RimGrill=outward(vent,d),RimBanner=outward(pennon,d),
             RimRoof=lambda f:canopy(f,K=K_,d=d),RimGateRoof=lambda f:canopy(f,5.387,3.936,K_,d),RimHighRoof=lambda f:canopy(f,5.397,K=K_,d=d),
             RimBack=lambda f:drum(f,u,d),RimBase=lambda f:base(f,u,d),RimWalk=lambda f:footway(f,False,K_,d),RimLanding=lambda f:footway(f,True,K_,d))
  return
 lib['RimValance']=valance
 lib['RimCellar']=cellar
 lib.update(RimRail=guard,RimGrill=vent,RimSmithBay=lambda f:stall(f,work='smith'),RimClothBay=lambda f:stall(f,work='cloth'),RimHighParty=lambda f:partition(f,high=True))
 lib.update(RimRoof=canopy,RimGateRoof=lambda f:canopy(f,5.387,3.936),RimHighRoof=lambda f:canopy(f,5.397),RimArch=lambda f:stall(f,True),RimStall=stall,RimBack=drum,RimParty=partition,RimGateParty=lambda f:partition(f,True),RimBase=base,RimBanner=pennon,RimWalk=footway,RimLanding=lambda f:footway(f,True),RimRack=rails)
def scheduled(runs,n=36):
 """Assign a radial partition once, including joins across sector zero.

 The sector on the advancing side owns its left edge, as in an unbroken
 run. A shared end waives that claim. If both ends waive, the builder
 supplies the intervening wall. Both uses determine its height.
 """
 ends={}
 runs=list(runs)
 for run in runs:
  for i,job in enumerate(run['uses']):
   j=(run['start']+i)%n
   if j in ends:raise ValueError('overlapping stall runs')
   ends[j]=job,run.get('shared',())
 for run in runs:
  m=len(run['uses'])
  if not m or m==n:
   yield run
   continue
  left=ends.get((run['start']-1)%n,(None,()))
  right=ends.get((run['start']+m)%n,(None,()))
  shared=set(run.get('shared',()))
  if right[0] and -1 not in right[1]:shared.add(1)
  yield dict(run,shared=sorted(shared),flanks=(left[0],right[0]))

def stalls(A,start=24,uses=('shop','bench','forge','gate','draper','trough'),flues=(),ivy=(),shared=(),*,flanks=(None,None),y=None):
 from heraldry import signboard
 y=y or YARD;n=y['n'];K=y['K'];d=y['d']
 if len(uses)>n:raise ValueError('one circuit at most')
 for i,job in enumerate(uses):
  j=(start+i)%n;a=tau*j/n
  if job not in ('gate','shop','bench','blind','forge','draper','trough','cellar') or ((j in y['gates'])!=(job=='gate')):raise ValueError('preserve both arena gates')
  if job in ('gate','bench','forge','draper','cellar'):fit(y,job)
  A('RimGateRoof' if job=='gate' else 'RimHighRoof' if job in ('shop','trough','cellar') else 'RimRoof',0,0,0,a)
  A('RimLanding' if job=='cellar' else 'RimWalk',0,0,0,a)
  if job!='gate':A('RimBack',0,0,0,a)
  def radial(k,u,r,h,yaw=0,scale=1):
   A(k,*around(u,-(r+d),a),h,a+yaw,scale)
  if job in ('gate','bench','forge','draper'):
   radial({'gate':'RimArch','bench':'RimStall','forge':'RimSmithBay','draper':'RimClothBay'}[job],0,16.424,.024)
   if job=='bench':radial('RimRack',0,16.424,.024)
   if job=='draper':radial('RimValance',0,16.424,.024)
   if job in ('forge','draper','bench'):
    s=1 if job=='draper' else -1
    r=15.417 if job=='bench' else 16.051
    radial('WallLamp',s*(1.274+spread(y,r)),r,2.623,-s*pi/2)
   if job in ('forge','draper'):
    x,v=around(-1.110 if job=='forge' else 1.110,-17.030-d,a)
    signboard(A,'forge' if job=='forge' else 'clothier',x,v,3.384,a)
  elif job=='cellar':
   radial('RimCellar',0,16.4,.016)
   radial('Leaf',0,16.297,.016)
  else:
   radial('ochrelight' if job=='shop' else 'bricksolid',0,16.4,.016,0,2*(16.4+d)*K/3.2)
   if job=='trough':radial('WallFont',0,16.482,.06)
  for s in ([-1,1] if i==len(uses)-1 and len(uses)<n else [-1]):
   if s in shared and ((s<0 and not i) or (s>0 and i==len(uses)-1)):continue
   pair={job,uses[(i+s)%len(uses)] if 0<=i+s<len(uses) or len(uses)==n else flanks[int(s>0)]}
   radial('RimGateParty' if 'gate' in pair else 'RimHighParty' if pair&{'shop','trough','cellar'} else 'RimParty',s*(16.4+d)*K,16.4,.011,s*pi/n)
  if i in flues and job not in ('gate','forge'):radial('Chimney',.537,14.868,3.939)
  if i in ivy and job!='gate':A('Ivy',*around(.95,-16.64-d,a),3.124,a,.54,1,.842)

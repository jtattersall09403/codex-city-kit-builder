"""The Ruction Ring. Twelve radial bays around a sunk fighting floor. One separate load leaf."""
from fabric import *
from footway import stone
from fittings import lantern
import pitworks
PLAN=site_plan('undercroft.json')
K=math.tan(pi/12)
def rooms(plan=PLAN):
 room=dict(plan['room'])
 uses=plan.get('allowances')
 if not uses:return {plan['name']:room}
 targets=plan['targets'];b=plan['bearing'];z=b['sand'];checks={};reserves=[]
 def actor(role,x,y,h,yaw=0,public=True):
  # Old station targets and the two separate circulation networks remain
  # intact. Pit actors use the challenge and retreat routes in paths().
  if public:checks[role]=[x,y,h]
  reserves.append(dict(role=role+' marker',position=[x,y,h,yaw],extent=[.916,.916,1.84]))
 for side,name in [(-1,'challenger'),(1,'novice')]:
  yaw=side*pi/2
  # Stage fighters against the bench, beyond the two customer paths.
  x=side*(b['wall']-uses['benchOffset'])
  actor(name+' queue',x,1.158,.03,yaw)
  actor(name+' second',x,-1.158,.03,yaw)
  actor(name+' duel start',side*uses['duelRadius'],0,z+.039,yaw,False)
  radius=b['gallery']+1.554
  actor(name+' spectator',side*radius*sin(pi/3),-radius*.5,.03,side*pi/3)
 actor('yield',*targets['yield'][:2],z+.039,-pi/2,False)
 actor('Drusus Faleria',*targets['Drusus'][:2],.032,pi)
 actor('customer',*targets['buyer'][:2],.032)
 reserves.append(dict(role='private vendor inventory',position=uses['inventory'],extent=uses['inventoryExtent']))
 room.update(checks=checks,reserves=reserves,services=[dict(record=['gideon',15],service='fence',
             reserves=['Drusus Faleria marker','customer marker','private vendor inventory'])])
 return {plan['name']:room}
def register(lib):lib[PLAN['room']['shell']]=hall
def voussoirs(f,y,width,base,spring,crown,depth=.41):
 # Keystone and intrados on both faces of an open arch.
 half=width*.5;r=half-.31;rise=crown-spring-.268
 f.arch('patina',0,y,spring,r,.224,depth,13,rise)
 for sign in (-1,1):
  x=sign*(half-.164)
  for z,w,h,m in [(base+.174,.377,.522,'splash'),(base+.469,.406,.133,'patina'),((base+.432+spring)*.5,.308,spring-base-.432,'oldstone'),(spring-.12,.433,.123,'patina'),(spring+.013,.496,.148,'patina')]:
   f.box(m,x,y,z,w,depth+.36*(w-.303),h,.014)
  f.hit(x,y,(base+spring)*.5,.334,depth,spring-base)
 # Sweep the arch backing as one cut. Consecutive trapezoids share
 # their internal section and have no concealed cross walls.
 d=(depth-.145)/2
 def section(x):
  h=spring+(rise+.115)*sqrt(max(0,1-(x/(r+.112))**2))
  return [(x,y-d,h),(x,y+d,h),(x,y+d,crown),(x,y-d,crown)]
 f.loft('brick',[section(x) for x in np.linspace(-half,half,13)])
 f.box('patina',0,y,crown,width,depth,.144,.011)
 f.hit(0,y,crown-.106,width,.298,.319)
def flight(f,w,n,rise,run):
 # +Y descends from the first nosing. Each tread has a separate collision top.
 for i in range(n):
  z=-(i+1)*rise;y=(i+.5)*run
  deep=(n-1-i)*rise+.347
  f.box('splash',0,y,z-.105-deep/2,w,run+.004,deep)
  with f.at(0,y,z,pi):stone(f,'patina',w,run+.029,.188)
  f.hit(0,y,z-.166,w,run+.011,.322)
def entry(f,plan):
 # A straight stair runs under three bays of the public seating. Cast the roof on
 # the descending stair pitch. No implicit depth is assigned to the paired doors.
 size=plan['bearing'];wall=size['wall'];n=size['stairs'];run=size['run'];rise=size['rise']
 _,door,H,_=plan['room']['transform']
 start=door+1.082;end=start+n*run
 B=f.box
 assert abs(n*rise-H)<1e-5 and abs(H+size['galleryDatum']-size['streetSill'])<1e-5
 def clear(y):return H+2.546-rise/run*max(0,y-start)
 B('flags',0,(door+start-.126)*.5,H-.204,2.675,start-door+.158,.409,.009,True)
 with f.at(0,start,H):flight(f,2.554,n,rise,run)
 for sign in (-1,1):
  x=sign*1.32
  # Solid vault cheeks bonded to the transverse arch. No openings under the landing.
  with f.at(x,0,0,pi/2):
   f.slab('brick',[(door-.187,-.499),(-wall+.041,-.499),(-wall+.041,clear(-wall)+.17),(start,clear(start)+.17),(door-.187,clear(start)+.17)],0,.262)
   f.hit((door-wall)*.5,0,H*.56,-door-wall+.17,.262,H*1.27)
   f.slab('splash',[(-wall-.224,-.19),(end,-.19),(end,.83),(-wall-.224,.83+(end+wall+.224)*rise/run)],0,.244)
  B('patina',x,end,.391,.286,.296,1.081,.017,True)
  f.beam('oak',(x*.851,start,H+.808),(x*.851,end,.808),.123,.112,.012)
  B('oak',x*.851,(door+start)/2,H+.808,.116,start-door+.057,.134,.009)
  for i in range(0,n+1,3):
   y=start+i*run;h=H-i*rise
   B('iron',x*.937,y,h+.431,.081,.054,.812,.006)
   B('iron',x*.926,y,h+.805,.247,.077,.073,.009)
   if y>-wall:B('splash',x,y-run*1.43,.193,.241,run*3,.722,.011,True)
  B('oldstone',sign*1.028,door-.147,H+1.179,.57,.351,2.748,.013,True)
  for i in range(5):B('patina',sign*.849,door-.014,H+.231+i*.461,.221,.364,.459,.013)
 B('brick',0,door-.146,H+2.539,2.711,.339,.492,.01,True)
 B('oak',0,door+.062,H+2.389,1.956,.221,.214,.011)
 for y,u in [(door-.22,start+.01),(start,-wall+.118)]:
  f.loft('oldstone',[[(-1.427,y,clear(y)+z),(1.427,y,clear(y)+z),(1.427,u,clear(u)+z),(-1.427,u,clear(u)+z)] for z in [0,.216]])
  ang=atan2(clear(u)-clear(y),u-y);L=hypot(u-y,clear(u)-clear(y))
  with f.at(0,(u+y)/2,(clear(y)+clear(u))/2,axes=np.array([[1,0,0],[0,cos(ang),-sin(ang)],[0,sin(ang),cos(ang)]])):
   f.hit(0,0,.11,2.827,L,.213)
 for y in np.linspace(start-.176,-wall-.435,5):
  B('oak',0,y,clear(y)-.041,2.586,.126,.122,.012)
  for s in (-1,1):
   f.beam('oak',(s*1.227,y,clear(y)-.42),(s*.918,y,clear(y)-.046),.089,.12,.008)
   f.box('patina',s*1.195,y,clear(y)-.479,.152,.282,.161,.012)
 # Crosswall at the junction. Its head meets both roof soffits.
 for s in (-1,1):
  B('brick',s*2.161,-wall,2.011,1.809,.491,4.499,.009,True)
 B('brick',0,-wall,4.128,2.648,.496,.517,.011,True)
 for y in [start-.133,start+3.414]:
  for s in [-1,1]:
   f.box('iron',s*1.169,y,clear(y)-.367,.079,.244,.466,.014)
   f.box('amber',s*1.139,y,clear(y)-.369,.062,.188,.31,.008)
  f.socket('light',0,y,clear(y)-.375)
def annulus(f,m,base,height,inner=True,outer=True):
 # A single bay of the twelve-sided ring. Only the two free circumferences
 # can carry a fascia. Adjacent bays always share the radial cut.
 top=np.asarray(base)+[0,0,height]
 f.face(m,base[::-1])
 f.face(m,top)
 for i,closed in ((1,outer),(3,inner)):
  if closed:f.face(m,[base[i],base[(i+1)%4],top[(i+1)%4],top[i]])

def vault(f,j,r,w):
 # Cut twelve facets between concentric stone ribs. The low outer vault opens to a stair.
 off=w
 def point(t,s,h):return np.array([s*K*t,-t,h])
 def patch(m,a,b,h,g):
  p=[point(t,s,z) for t,z,s in [(a,h,-1),(b,g,-1),(b,g,1),(a,h,1)]]
  annulus(f,m,p,.232,inner=a==.831,outer=b==off+.168)
 top=[(.831,4.577),(2.231,4.534),(3.91,4.371),(5.541,4.111),(r,3.812)]
 for (a,h),(b,g) in zip(top,top[1:]):
  patch('brick',a,b,h,g)
  f.beam('oldstone',point(a,-1,h),point(b,-1,g),.263,.221,.015)
 for a,h in top[1::2]:
  f.beam('patina',point(a,-1,h-.053),point(a,1,h-.053),.173,.161,.011)
 outer=[(r,3.812),(r+.921,4.158),((r+off)*.5,4.416),(off-.861,4.293),(off+.168,4.049)]
 for (a,h),(b,g) in zip(outer,outer[1:]):
  patch('brick',a,b,h,g)
  f.beam('oak',point(a,-1,h-.033),point(b,-1,g-.033),.274,.232,.011)
def arcade(f,r,w,role,z):
 # Structural bearing points at each side of the stage. The guard opens only for the two bouts.
 width=2*r*K
 fight=role in ['novice','challenger']
 voussoirs(f,-r,width,z,2.439,3.838,.607)
 if not fight:
  # Stone kerb with an iron intake at the low point of each bay.
  for x in (-1.01,1.01):f.box('oldstone',x,-r+.402,z+.008,.978,.447,.059,.009)
  f.box('shadow',0,-r+.397,z+.001,1.087,.414,.048)
  for y in (.237,.561):f.box('iron',0,-r+y,z+.029,1.148,.051,.051,.006)
  for k in range(-6,7):f.box('iron',k*.087,-r+.391,z+.029,.033,.308,.046,.004)
  f.box('splash',0,-r,z*.5+.021,width,.424,-z+.108,.014,True)
  for h,d,m in [(.152,.218,'oak'),(.96,.175,'oak'),(.354,.076,'iron')]:
   f.box(m,0,-r,h,width-.432,.179,d,.011)
  for i in range(-3,4):
   x=i*.352
   f.box('oak' if abs(i)==3 else 'iron',x,-r,.538,.112 if abs(i)==3 else .059,.102,.913,.007)
   if not f.lod:
    for s in [-1,1]:
     f.beam('iron',(x,-r,.373),(x+.171*s,-r,.653),.031,.038)
     f.beam('iron',(x+.171*s,-r,.653),(x,-r,.895),.031,.038)
  f.hit(0,-r,.527,width,.27,1.045)
 else:
  with f.at(0,-r+.041):flight(f,2.495,4,-z/4,.313)
  for sign in (-1,1):
   x=sign*1.342
   f.beam('patina',(x,-r-.018,.142),(x,-r+1.288,z+.143),.181,.252,.018)
   f.box('patina',x,-r+1.267,z+.052,.257,.243,.259,.016)
   with f.at(x,-r,0,pi/2):f.slab('splash',[(-.054,z-.164),(1.292,z-.164),(1.292,z+.079),(-.054,.087)],0,.242)
 # Floor under the circular gallery.
 annulus(f,'damp',[(s*K*t,-t,-.336) for t,s in [(r-.07,-1),(w+.129,-1),(w+.129,1),(r-.07,1)]],.336)
 for i in range(4):
  t=r+(w-r)*(i+.5)*.25
  f.hit(0,-t,-.161,(t+.662)*2*K,(w-r)*.25+.163,.322)
 # Dished drain, fitted iron mouths along the inner kerb.
 for side in (-1,1):
  f.box('ivory',side*(width/2-.146),-r,2.251,.443,.806,.059,.009)
 if role in ('staff','buyers','crowd'):
  x=width/2-.146
  f.beam('iron',(x,-r+.245,2.437),(x,-r+.593,2.437),.062,.059,.008)
  with f.at(x,-r+.594,1.932):lantern(f)
 f.box('basalt',0,-r-.517,.004,width+.243,.211,.044,.012)
 for i in range(-4,5):f.box('iron',i*.074,-r-.517,.031,.034,.191,.024,.004)
def corner(f,w,gap=0):
 with f.at(0,-w):
  L=2*K*w
  f.box('brick',0,-.173,2.026,L+.123,.429,4.748,.01,True)
  for z,h,d,m in [(.31,.857,.362,'splash'),(.759,.13,.383,'patina'),(3.142,.174,.402,'patina'),(4.098,.221,.444,'oldstone')]:
   f.box(m,0,-.052,z,L,d,h,.012)
  x=w*K-.074
  f.box('oldstone',x,-.037,1.936,.537,.677,4.466,.019,True)
  for z in [.329,.833,3.139,3.891]:f.box('patina',x,.019,z,.617,.672,.173,.022)
  if gap:
   f.box('shadow',0,.081,2.334,1.803,.122,1.232,.012)
   f.box('quarry',0,.157,2.33,1.537,.058,1.106,.013)
   for x in np.arange(-.708,.73,.233):f.box('iron',x,.212,2.353,.052,.061,1.201,.006)
   for z in [1.749,2.92]:f.box('patina',0,.168,z,1.948,.321,.133,.016)
   f.socket('daylight',0,.396,2.391)
def partition(f,r,w):
 # Open cross passages in the prep and service quadrants keep both circulation loops.
 L=(w-r)/cos(pi/12)
 with f.at(0,-(r+w)*.5/cos(pi/12),0,pi/2):
  span=3.182
  voussoirs(f,0,span,0,2.184,3.466)
  for s in [-1,1]:
   x=s*(L+span)/4
   f.box('ochre',x,0,1.963,(L-span)*.5+.102,.318,4.297,.013,True)
   for z,h,d in [(.251,.743,.412),(3.395,.198,.421)]:
    f.box('splash' if z<1 else 'patina',x,0,z,(L-span)*.5+.118,d,h,.013)
  f.box('oak',0,0,3.704,L,.264,.257,.011)
  for x in [-1.34,1.34]:
   f.beam('oak',(x,0,3.721),(x*.634,0,4.184),.151,.157,.012)
def counter(f):
 # Sightline to the sand, controlled access from one side of the screen.
 f.socket('fixer',0,10.251,.021)
 f.socket('buyer',0,8.297,.022,pi)
 B=f.box
 B('splash',0,9.213,.314,3.263,.51,1.062,.019,True)
 for i in range(-6,7):B('cedar',i*.242,8.963,.424,.233,.089,.777,.006)
 for y in [8.963,9.163,9.363]:B('oak',0,y,.902,3.463,.215,.183,.011)
 for z in [.157,.766,2.311,3.172]:
  B('oak',0,8.951,z,3.634,.131,.141,.008)
 for s in (-1,1):
  x=1.612*s
  B('oak',x,9.031,2.064,.203,.257,4.461,.013,True)
  B('patina',x,9.026,.121,.29,.316,.387,.011)
  f.beam('oak',(x,9.033,2.201),(s*.586,9.033,3.151),.106,.12,.008)
  for z in [.71,1.023,2.428,3.148]:
   B('iron',x,9.033,z,.232,.299,.078,.007)
   f.beam('bronze',(x,8.889,z),(x,8.846,z),.054,rounds=7)
  for j in range(6):
   t=1.019+.351*j
   for u in (1,-1):f.beam('iron',(s*.708,9.021,t),(s*1.344,9.021,t+.381*u),.034,.036)
  for k in range(4):
   X=s*(.678+k*.196)
   f.beam('iron',(X,9.037,.941),(X,9.037,3.196),.044,.04,.004)
  B('iron',s*1.091,9.012,1.695,.954,.065,.062,.006)
  B('oak',s*.497,11.078,1.654,.153,.293,2.938,.008)
 for z in [.801,1.622,2.241,2.858]:
  B('oak',0,11.067,z,2.906,.281,.123,.011)
 for k in range(-4,5):
  f.beam('iron',(k*.155,9.037,2.296),(k*.155,9.037,3.176),.037)
def bench(f,w,fighter):
 with f.at(0,-w):
  for x in [-1.416,1.416]:
   f.box('patina',x,.412,.171,.313,.582,.533,.02)
  for i in range(3):f.box('oak',0,.244+i*.193,.486,3.462,.201,.125,.015)
  f.hit(0,.412,.23,3.41,.576,.558)
  if fighter:
   for x in (-1.236,1.236):
    f.box('oak',x,.225,1.59,.141,.28,2.213,.018)
    for z in [.84,2.291]:
     f.box('iron',x,.317,z,.201,.161,.117,.006)
   for z in [1.197,2.296]:f.box('oak',0,.341,z,2.884,.192,.146,.01)
   for i in range(-4,5):
    x=i*.27
    f.beam('iron',(x,.369,2.275),(x,.62,2.355),.044,rounds=6)
    f.beam('bronze',(x,.604,2.353),(x,.675,2.379),.08,rounds=8)
    f.box('iron',x,.456,1.184,.088,.062,.109,.011)
def wheel(f):
 f.turn('oldstone',0,0,[(4.441,.485),(4.541,.973),(4.861,.998)],16)
 f.turn('bronze',0,0,[(4.251,.092),(4.372,.198),(4.486,.254)],10)
 for j in range(12):
  with f.at(a=j*pi/6):
   for z,w in [(3.299,.109),(3.458,.058)]:f.box('iron',0,-1.272,z,.708,.079,w,.005)
   if j%3==0:f.beam('iron',(0,-1.27,3.353),(0,-.061,4.373),.048,rounds=6)
   f.box('bronze',.329,-1.261,3.392,.079,.109,.257,.01)
   f.turn('iron',0,-1.277,[(3.375,.071),(3.493,.128),(3.549,.131)],8)
   if j%2==0:
    f.beam('iron',(0,-1.27,3.358),(0,-.028,3.358),.039)
    with f.at(0,-1.272,3.221):lantern(f)
   else:f.turn('amber',0,-1.277,[(3.522,.091),(3.604,.072),(3.707,.023)],7)
 f.socket('light',0,0,2.933)
def paths(plan=PLAN):
 """Entry and buyer paths are independent of the pit crossing."""
 b=plan['bearing'];t=b['stairs']
 r=b['gallery'];z=b['sand']
 _,y,h,_=plan['room']['transform'];start=y+1.082
 yield 'entry',[[0,y+.754,h],[0,start,h],[0,start+t*b['run'],0],[0,-7.91,0]]
 yield 'challenge',[[-9,0,0],[-r,0,0],[-r+1.33,0,z],[r-1.33,0,z],[r,0,0],[9,0,0]]
 for s,name in [(-1,'west'),(1,'east')]:
  yield name,[[s*d*sin(j*pi/12),-d*cos(j*pi/12),0] for j,d in enumerate(plan['buyerRadii'])]
 if 'allowances' in plan:
  # Fighters may yield or circle past the opponent. Keep the public
  # approaches independent, without requiring sand targets on that graph.
  R=plan['allowances']['duelRadius']
  for side,name in [(-1,'challenger'),(1,'novice')]:
   x=side*(b['wall']-plan['allowances']['benchOffset'])
   yield name+' to pit',[[x,1.158,0],plan['targets'][name],[side*r,0,0],[side*(r-1.33),0,z],[side*R,0,z]]
   yield name+' retreat',[[side*R,0,z],[side*3.44,0,z],[side*(r-1.33),0,z],[side*r,0,0],[side*9,0,0]]
   yield name+' flank',[[side*R,0,z],[side*2.55,side*2.341,z],[0,side*3.028,z],[-side*2.55,side*2.341,z],[-side*R,0,z]]

def hall(f,plan=PLAN):
 size=plan['bearing'];r=size['gallery'];w=size['wall'];z=size['sand']
 if not (6<=r<=6.79 and 4.41<w-r<5.39 and -.72<=z<=-.58):raise ValueError('check pit, arcade and step limits')
 if len(plan['roles'])!=12:raise ValueError('twelve roles')
 # Inner edge overlaps the bedding of the flight. Ground collision stays independent of the treads.
 f.loft('earth',[[(*around(-K*(r+.073),-r-.073,j*pi/6),h) for j in range(12)] for h in (z-.386,z)])
 if not f.lod:
  # Short dished tracks in loose sand. Edges bury into the existing bed.
  for i in range(731):
   a=f.r.uniform(0,tau);rad=5.71*sqrt(f.r.random())
   with f.at(rad*cos(a),rad*sin(a),z,f.r.uniform(0,tau)):
    u=f.r.uniform(.06,.295);v=f.r.uniform(.023,.117);h=f.r.uniform(.006,.032)
    f.loft('earth',[[(x*u*s,y*v*s,t) for x,y in [(-1,0),(-.4,-1),(.84,-.71),(.97,.4),(.039,.95)]] for t,s in [(-.013,1),(.005,.845),(h,.343)]])
 for j in range(6):
  with f.at(a=j*pi/6):f.hit(0,0,z-.16,2*r*K+.186,2*r+.101,.32)
 for j,role in enumerate(plan['roles']):
  with f.at(a=j*pi/6):
   vault(f,j,r,w)
   arcade(f,r,w,role,z)
   if j:
    corner(f,w,j in (1,4,7,10))
    if role in ['challenger','novice']:bench(f,w,True)
    # The plan says which bays have a stand in place of the bench, and which a step at the rail: the others are kept for tables.
    if j in plan.get('stands',()):
     with f.at(0,-w,0):pitworks.stand(f)
    elif role in ['rail','crowd']:bench(f,w,False)
    if j in plan.get('steps',()):
     with f.at(0,-r-.53,0):pitworks.standing_step(f,2*r*K-.86)
   if role=='challenger':
    with f.at(-r*K+.164,-r+.36,1.95):pitworks.bell(f)
   if j in (2,3,4,7,8,9):
    with f.at(a=pi/12):partition(f,r,w)
   if j in (1,3,6,9,11):
    t=8.5 if j!=6 else 8.068
    with f.at(0,-t,2.973):lantern(f)
    f.beam('iron',(0,-t,3.391),(0,-t,4.404),.042)
   if j in (2,4,5,7,8,10):
    from rings import pennon
    with f.at(0,-r-12.94,-2.169,pi):pennon(f)
 entry(f,plan)
 # The lower hall is below tide. Flat hydraulic masonry and a sealed perimeter
 # channel isolate it from the marsh. No opening through the tank to exterior water.
 for h,R in [(-1.161,w+.301),(-1.397,w+.288)]:
  f.loft('splash',[[(*around(-R*K,-R,j*pi/6),height) for j in range(12)] for height in [h-.249,h]])
 f.socket('sump',0,6.989,-.583)
 counter(f)
 wheel(f)
 for name,p in plan['targets'].items():f.socket('station-'+name,*p)

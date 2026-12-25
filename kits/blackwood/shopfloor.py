"""Two-storey Inner Quay trader. Local origin matches the surveyed building
centre, at the top of the lower floor. Front is -Y. Keep the leaf separate.
"""
from polish import stud
from metalstock import square
from fabric import *
from functools import partial

def bay(f,kind,material,*,board=False):
 # `board`: a fitted desk runs under this window. The stone sill then rests on it, .92 m up, stops at the wall's face,
 # and has no brackets: the board carries it, and nothing of the stone comes through the wood.
 # A wall in the same datum as streets.bay. The finish and joinery
 # project inwards (+Y), into the room.
 B=f.box
 def wall(x,z,w,h):B(material,x,.19,z,w,.38,h,hit=True)
 if kind=='S':wall(0,1.7,3.2,3.4)
 else:
  door=kind=='D'
  w,b,h=(1.5,0.,2.29) if door else (1.16,1.01,1.44)
  top=b+h
  for s in (-1,1):wall(s*(3.2+w)/4,1.7,(3.2-w)/2,3.4)
  wall(0,(3.4+top)*.5,w,3.4-top)
  if b:wall(0,b*.5,w,b)
  f.bedding(material,.174,w,top,b)
  for s in (-1,1):
   x=s*(w*.5+.043)
   B('oak',x,.366,b+h*.5,.139,.176,h,.011)
   B('cedar',x+s*.028,.454,b+h*.5,.047,.043,h,.005)
   if not f.lod:
    for z in (b+.123,top-.121):f.beam('oak',(x,.443,z),(x,.475,z),.029,rounds=7)
  B('oak',0,.346,top+.083,w+.47,.227,.174,.012)
  B('cedar',0,.382,top+.173,w+.554,.242,.051,.006)
  if door:
   f.socket('load',0,.103,0,pi)
   B('patina',0,.31,.007,1.814,.392,.052,.008)
   for s in (-1,1):B('freestone',s*.877,.387,.152,.225,.29,.304,.019)
  else:
   f.socket('daylight',0,.494,b+h*.5)
   B('quarry',0,.183,b+h/2,w,.045,h,hit=True)
   for i in (-1,0,1):B('oak',i*.29,.24,b+h*.5,.041,.075,h,.004)
   for j in (1,2):B('oak',0,.26,b+j*h/3,w,.072,.048,.005)
   if board:B('patina',0,.27,.9705,w+.358,.262,.099,.012)
   else:B('patina',0,.349,b-.045,w+.358,.418,.106,.012)
   for s in (-1,1):
    if not board:B('freestone',s*.495,.401,b-.171,.134,.227,.177,.013)
    B('oak',s*.553,.256,b+h*.5,.065,.131,h,.006)
   if not f.lod:
    for j in (0,1,2):
     for i in (-1.5,-.5,.5,1.5):
      for k in (-1,1):
       square(f,'iron',(i*.29-.141,.214,b+(j+.5)*.48-k*.233),
             (i*.29+.141,.214,b+(j+.5)*.48+k*.233),.01)
 # Horizontal binding course. Leave a break at the entrance.
 for s in (-1,1):
  l=.92 if kind=='D' else .002
  B('oak',s*(1.6+l)/2,.394,.112,1.6-l,.091,.224,.009)
  B('cedar',s*(1.6+l)/2,.415,.238,1.6-l,.092,.051,.005)
  B('oak',s*1.52,.403,1.632,.147,.173,3.26,.009)
 B('oak',0,.415,3.173,3.2,.214,.22,.012)

def rail(f,x0,z0,x1,z1,y,start=True,end=True,*,open_guard=False):
 from worked import newel,spindle,handrail
 # The lower shoulder clears the raked handrail and newels are shared
 # where the top flight meets a horizontal guard.
 for x,z,other in ([(x0,z0,z1)] if start else [])+([(x1,z1,z0)] if end else []):
  shoulder=z+1.002+.09*max(0.,other-z)/abs(x1-x0)
  newel(f,'oak',x,y,z-.179,shoulder,.115,bands=(z+.215,z+.721))
  if open_guard:
   f.hit(x,y,(z-.179+shoulder)/2,.115,.115,shoulder-z+.179)
   f.hit(x,y,shoulder+.062,.139,.139,.124)
 f.beam('oak',(x0,y,z0+.089),(x1,y,z1+.089),.065,.099,.007)
 handrail(f,x0,z0,x1,z1,y)
 count=ceil(abs(x1-x0)/.183)
 for t in np.arange(1,count)/count:
  x=x0+t*(x1-x0);z=z0+t*(z1-z0)
  spindle(f,'oak',x,y,z+.089,z+.901,.047)
  if open_guard:
   f.hit(x,y,z+.495,.044,.044,.812)
   # Two turned beads, centred 120 mm from the ends.
   for h in (.209,.781):f.hit(x,y,z+h,.075,.075,.087)
 if open_guard:
  # The lower rail is sawn square to its rake. The handrail is swept
  # plumb, so its 121 mm vertical section projects onto the beam normal.
  cosine=abs(x1-x0)/hypot(x1-x0,z1-z0)
  f.hit_beam((x0,y,z0+.089),(x1,y,z1+.089),.065,.099)
  f.hit_beam((x0,y,z0+.9145),(x1,y,z1+.9145),.121*cosine,.094)
  return
 # Rotate a guard collision slab to follow the rake.
 v=unit(np.array([x1-x0,0,z1-z0]));left=np.array([0,np.sign(v[0]),0])
 with f.at((x0+x1)/2,y,(z0+z1)/2+.477,axes=np.stack([v,left,np.cross(v,left)],1)):
  f.hit(0,0,0,hypot(x1-x0,z1-z0)+.047,.103,.784)

def stair(f):
 # Clear stairwell occupies [0,4.119] by [-2,2] in this frame.
 # Two flights each have nine goings and ten risers.
 B=f.box;d=0.25;run=9*d;end=4.119
 B('oak',(run+end)/2,0,1.556,end-run,4.0,.174,.009)
 for j in range(14):B('cedar',(run+end)/2,(j-6.5)*.286,1.671,end-run,.284,.058,.005)
 f.hit((run+end)/2,0,1.579,end-run,3.998,.238)
 for s in (-1,1):
  for x in (run+.094,end-.108):B('oak',x,s*1.82,.776,.191,.191,1.568,.012,True)
  # Lower and upper treads meet the landing from opposite directions.
  for i in range(9):
   x=(i+.5)*d
   z=(i+1)*.17 if s<0 else 3.4-(i+1)*.17
   B('oak',x,s*1.006,z-.032,d+.026,1.993,.064,.008)
   B('cedar',x+s*0.108,s*1.006,z-.11,.047,1.928,0.151,.006)
   f.hit(x,s*1.006,z-.116,d+.005,1.972,.226)
   if not f.lod:
    for t in (-1,1):f.turn('iron',x,s*1.006+t*.872,[(z-.012,.012),(z+.003,.009)],7)
  z0,z1=(.17,1.7) if s<0 else (3.4,1.8699999999999999)
  B('cedar',run-.024 if s<0 else .024,s*1.006,(1.615 if s<0 else 3.315),.052,1.981,.18,.004)
  for y in (0,s*2.006):
   f.beam('oak',(-.026,y,z0-.129),(run+.027,y,z1-.129),.236,.097,.009)
  rail(f,0,z0,run,z1,s*2.006)
 # A single continuous framed divider separates opposing flights.
 B('oak',run/2,0,1.682,run+.04,.117,3.365,.008,True)
 for i in range(13):
  B('cedar',(i+.5)*run/13,0,1.694,run/13-.004,.14,3.377,.005)
 for x in (0,run*.5,run):B('oak',x,0,1.7,.126,.194,3.4,.009)
 # A pegged panel and lower newel are housed into the central divider.
 for z in (.169,1.192,2.856):
  B('cedar',0,0,z,.199,.236,.084,.008)
  B('iron',0,0,z-.067,.163,.213,.038,.004)
  for y in (-.063,.063):f.beam('bronze',(-.067,y,z-.067),(-.103,y,z-.067),.026,rounds=6)
 for s in (-1,1):
  f.beam('cedar',(0,s*.092,2.931),(run,s*.092,1.501),.116,.082,.007)
 B('oak',run*.5,0,3.391,run+.156,.221,.114,.009)
 # The guard encloses every side of the first-floor opening except
 # the upper flight exit. Bearing front and rear under the side rails.
 for s in (-1,1):
  rail(f,0,3.4,end-.149,3.4,2.006 if s>0 else -2.066,start=s<0)
  B('oak',end*.5,s*2.061,3.208,end+.046,.177,.294,.012)
  B('oak',end-.138,s*2.071,1.537,.189,.18,3.079,.009,True)
 with f.at(0,-2.066,0,pi/2):rail(f,0,3.4,2.038,3.4,0,start=False)
 f.socket('foot',-.646,-1.006,0,pi/2)
 f.socket('landing',3.301,0,1.7)
 f.socket('loft',-.646,1.006,3.4,-pi/2)

def deck(f,x0,x1,y0,y1,z,*,ceiling=False):
 B=f.box
 L=x1-x0;D=y1-y0;x=(x0+x1)/2;y=(y0+y1)/2
 B('oak',x,y,z-.09,L,D,.079)
 f.hit(x,y,z-.07,L,D,.139)
 n=ceil(D/.231)
 for j in range(n):
  v=y0+(j+.5)*D/n
  if f.lod:edges=[x0,x1]
  elif L>4:edges=[x0,x0+L*(.374 if j%2 else .593),x1]
  else:edges=[x0,x1]
  for a,b in zip(edges,edges[1:]):
   if ceiling and not f.lod:
    # No upper walk surface above the final sealed ceiling. The full
    # backing, joists and collision remain. Preserve later finish choices.
    f.r.random();f.r.random();continue
   B('cedar',(a+b)/2,v,z-.031,b-a-.004,D/n-.004,.062,.005)
 n=ceil(L/.62)
 for i in range(n):B('oak',x0+(i+.5)*L/n,y,z-.198,.13,D+.021,.19,.01)

def hearth(f):
 # Firebox, continuous flue chase and a converging hood.
 B=f.box
 B('brick',.421,.098,4.636,.708,.596,4.346,.01,True)
 B('basalt',0,-.33,.064,1.899,1.471,.126,.014,True)
 B('shadow',0,-.253,.554,1.24,.104,.877)
 B('brick',0,.051,.648,1.626,.64,1.248,.008)
 for s in (-1,1):
  for i in range(4):B('patina',s*.73,-.47,.236+i*.24,.268,.61,.235,.011)
  B('basalt',s*.722,-.463,1.055,.339,.677,.123,.009)
  f.hit(s*.726,-.47,.598,.283,.61,1.048)
 f.arch('freestone',0,-.486,1.096,.599,.214,.613,13,.379)
 B('patina',0,-.289,1.673,1.863,1.162,.172,.015,True)
 f.loft('plaster',[[(x*w+max(0,(z-1.882))*.51,y*.528-.228+max(0,z-1.882)*.326,z) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                   for w,z in [(.82,1.743),(.787,1.882),(.506,2.566),(.47,2.687)]])
 for z in (1.79,2.674,3.57,6.372):
  B('freestone',0 if z<2 else .421,-.222 if z<2 else .093,z,1.735 if z<2 else 1.024 if z<3 else .797,1.118 if z<3 else .658,.083,.012)
 for k in range(7):bloom(f,(k-3)*.246,-.869,1.609,.229,.132,'freestone')
 for s in (-1,1):
  B('freestone',s*.73,-.461,.221,.338,.704,.205,.015)
  bloom(f,s*.73,-.799,.991,.248,.095)
 for j in range(3):
  z=.355+.379*j
  B('oldstone',0,-.314,z,1.207,.041,.366,.008)
 f.socket('flue',.421,0,6.8)

def partition(f,d):
 # Non-loadbearing stud screen in the private loft.
 for s in (-1,1):
  B=f.box
  B('plaster',0,s*(d+1.426)/2,1.552,.155,d-1.426,3.104,hit=True)
  for y in (1.478,2.099,2.715):B('oak',0,s*y,1.557,.217,.148,3.132,.009)
  for z in (.112,.939,2.384):B('oak',0,s*(d+1.429)*.5,z,.219,d-1.429,.133,.009)
  for y in (1.499,2.109):
   f.beam('oak',(0,s*y,1.026),(0,s*(y+.551),2.333),.128,.19,.006)
 B('oak',0,0,2.384,.222,2.989,.179,.009,True)
 B('plaster',0,0,2.779,.155,2.892,.642,hit=True)

def arrival(bays):
 # Align directly to the foot-side of the trimmer while retaining the sill.
 return [(1.6 if bays==4 else 0)-(.125 if bays<5 else 0),-1.97,.04,0.]

def private(W):
 # The former approach crossed the reserved bed. Stay on its access side.
 return [-W+1.37,-.881,3.4]

def framing(f,bays,W,merchant,screen):
 # Additional bay lines support the wider upper deck. Tie each back to
 # the wall posts, bracing below the ceiling rather than in the passage.
 for j in range(1,bays-1):
  if j==1 and merchant:continue
  x=-W+3.2*j
  corbel(f,x,-1.593)
  f.box('oak',x,0,3.003,.22,5.728,.222,.012)
 if bays==3:return
 for j in range(1,bays):
  x=-W+3.2*j
  if screen and bays==4 and j==2:continue
  f.box('oak',x,0,6.424,.207,5.742,.237,.012)
  for s in (-1,1):
   f.box('oak',x,s*2.677,4.865,.193,.235,2.931,.011,True)
   f.box('cedar',x,s*2.665,6.218,.242,.316,.213,.011)
   f.beam('oak',(x,s*2.665,5.609),(x,s*1.426,6.367),.132,.151,.009)

def room(f,bays,ground,upper,rear,flue,screen=True,merchant=True):
 if type(bays) is not int or bays not in (3,4,5) or len(rear)!=2 or any(len(s)!=bays or set(s)-set('WS') for s in rear):
  raise ValueError('expected 3–5 bays, two storeys and rear window masks')
 W=bays*1.6;X=W-.16-4.119
 # This west pier keeps the 1.899 m firebox apron clear of the side
 # bindings. The opposite shoulder enters the screen rebate. The collar
 # stays between the chest and berth approaches in the room above.
 if len(flue)!=2 or not 1.592<=flue[0]+W<=1.724 or not .364<=flue[1]<=.639:
  raise ValueError('west hearth conflicts with the counter or berth clearance')
 if merchant and rear[0][0]!='S':raise ValueError('blank rear bay required at trading counter')
 B=f.box
 for j,m in enumerate((ground,upper)):
  z=j*3.4
  for i in range(bays):
   x=(i-(bays-1)*.5)*3.2
   with f.at(x,-3.2,z):bay(f,'D' if not j and i==bays//2 else 'W',m)
   with f.at(x,3.2,z,pi):bay(f,rear[j][i],m)
  for s in (-1,1):
   B('plaster' if j else 'oldstone',s*W,0,z+1.7,.317,5.683,3.4,hit=True)
   for y in (-2.69,-1.443,1.443,2.69):
    B('oak',s*(W-.184),y,z+1.599,.166,.169,3.198,.009)
   for h in (.121,3.176):B('oak',s*(W-.182),0,z+h,.173,5.71,.216,.012)
 B('flags',0,0,-.117,W*2,5.718,.234,hit=True)
 # The floorboards meet a trimmer on each side of the open well.
 deck(f,-W+.133,X,-2.858,2.858,3.4)
 for s in (-1,1):
  lo,hi=sorted([s*1.992+.465,s*2.858])
  deck(f,X,W-.136,lo,hi,3.4)
 B('oak',X-.079,0,3.198,.195,5.716,.265,.012)
 for y in (-1.59,2.527):
  B('oak',(X-W)/2,y,3.012,X+W,.213,.222,.013)
  B('oak',X-.054,y,1.474,.19,.228,2.947,.011,True)
  f.beam('oak',(X-.054,y,2.191),(X-.844,y,2.968),.134,.159,.009)
  B('cedar',X-.054,y,2.887,.329,.296,.171,.016)
 deck(f,-W+.129,W-.129,-2.85,2.85,6.8)
 for y in (-1.416,1.416):B('oak',0,y,6.43,W*2,.19,.252,.011)
 with f.at(X,.465,0):stair(f)
 with f.at(flue[0]-.421,flue[1],0):hearth(f)
 if screen:
  with f.at(-1.206 if bays%2 else 0,0,3.4):partition(f,2.847)
 if merchant:
  # The space behind the desk is accessible from its free end.
  sales(f,-W+3.144)
  brickbond(f,W)
  x=-W+3.144
  corbel(f,x,-1.593)
  B('oak',x,0,3.003,.22,5.728,.222,.012)

  # Lime skim and a hand-painted border over the lower party wall,
  # terminating on the arris of the two cross posts.
  B('plaster',-W+.171,0,2.054,.047,5.61,2.337,.008)
  B('clay',-W+.182,0,.812,.068,5.631,.164,.007)
  B('oak',-W+.199,0,.902,.087,5.642,.045,.006)
  with f.at(-W+.214,0,.746,pi/2):
   for j in range(24):bloom(f,(j-11.5)*.23,0,0,.211,.134)
  for slot in reserves(W):f.socket(slot['role'],*slot['position'])
  B('oak',x-.491,.377,3.002,1.387,.193,.219,.011)
 framing(f,bays,W,merchant,screen)
 f.socket('arrival',*arrival(bays))
 if merchant:f.socket('trade',-W+3.636,-.49,.037)
 else:
  for slot in reserves(W)[1:]:f.socket(slot['role'],*slot['position'])
 f.socket('private',*private(W))

def register(lib):
 for h in site_plan('shopfloor.json').values():
  lib[h['shell']]=partial(room,**{k:v for k,v in h.items() if k!='shell'})

def reserves(W):
 # Empty upright envelopes. The centre of the base and yaw are the
 # reference for later game placement. No game objects are baked here.
 return [dict(role=role,position=[x,y,z,yaw],extent=[w,d,h]) for role,x,y,z,yaw,w,d,h in [
    ('till',-W+3.291,.358,1.061,pi,.517,.362,.499),
    ('bed',-W+1.614,-1.963,3.413,0,2.089,1.061,1.172),
    ('chest',-W+2.079,2.315,3.413,0,1.248,.541,1.025),
    ('bedAccess',-W+1.614,-.881,3.413,pi,.932,.932,1.9),
    ('chestAccess',-W+2.579,1.549,3.413,0,.932,.932,1.9)]]

def record(name,h):
 n=h['bays'];W=1.6*n;X=W-.16-4.119;x=1.6 if n%2==0 else 0
 merchant=h.get('merchant',True)
 places=reserves(W)[0 if merchant else 1:]
 foot=[X-.646,-.541,0.]
 landing=[X+3.301,.465,1.7]
 loft=[X-.646,1.471,3.4]
 checks=dict(foot=foot,landing=landing,loft=loft,private=private(W))
 if merchant:
  checks.update(trade=[-W+3.636,-.49,.037],keeper=[-W+3.472,1.475,.034])
 for q in places:
  if q['role'].endswith('Access'):checks[q['role']]=q['position'][:3]
 path=[foot,[X,foot[1],.085],[X+2.25,foot[1],1.615],
       [landing[0],foot[1],1.7],landing,[landing[0],loft[1],1.7],
       [X+2.25,loft[1],1.785],[X,loft[1],3.315],loft]
 return dict(exposure=.704,exterior=name,shell=h['shell'],door='Leaf',
      transform=[x,-3.097,0,pi],arrival=arrival(n),reserves=places,checks=checks,
      routes={'stair':path})

def rooms():
 return {name:record(name,h) for name,h in site_plan('shopfloor.json').items()}

def bloom(f,x,y,z,w,h,m='freestone'):
 # Lobed palmette cut with two bevels along each leaf.
 if f.lod:return
 for i in range(-2,3):
  def tip(t,side):
   return (x+w*(.201*i*t**1.52+.063*side*sin(t*pi)),y-.019*(1-abs(side)),z+t*h*(1-.149*abs(i)))
  for a,b in zip((.005,.28,.52,.82),(.28,.52,.82,.987)):
   for k in (-1,0):f.face(m,[tip(a,k),tip(a,k+1),tip(b,k+1),tip(b,k)])

def corbel(f,x,y):
 # Curved knees with through-bolts. Ends let into the girders.
 B=f.box
 for z,w,h,m in [(.122,.414,.246,'patina'),(.283,.335,.121,'freestone'),
                  (1.483,.234,2.393,'oak'),(2.217,.273,.06,'cedar'),
                  (2.564,.278,.065,'cedar'),(2.663,.346,.128,'oak'),
                  (2.759,.427,.094,'cedar'),(2.845,.521,.11,'oak')]:
  B(m,x,y,z,w,w,h,.012)
 f.hit(x,y,1.452,.287,.287,2.901)
 for k in range(4):
  with f.at(x,y,0,k*pi/2):
   bloom(f,0,-.123,2.252,.225,.278,'patina')
   # Dressed shoulders keep the through-bolts clear of the mortises.
   for z in (.459,1.988):
    B('iron',0,-.12,z,.067,.023,.068,.006)
    f.beam('bronze',(0,-.122,z),(0,-.149,z),.034,rounds=5)
   if not f.lod:
    for s in (-1,1):
     for j in range(3):
      leafx=s*(.039+.02*j)
      f.beam('cedar',(leafx*.312,-.126,2.268),(leafx,-.13,2.482-.041*j),.016,.014,.003)
   if k>1:continue
   for s in (-1,1):
    rings=[]
    for a in np.linspace(.04,pi/2,7 if f.lod else 14):
     rings.append([(s*(.834-(.727+j)*cos(a)),v,2.195+(.727+j)*sin(a))
                   for j,v in [(-.079,-.084),(-.079,.084),(.079,.084),(.079,-.084)][::s]])
    f.loft('oak',rings)
    for u,z in ((.182,2.472),(.534,2.854)):
     f.beam('bronze',(s*u,-.079,z),(s*u,-.102,z),.044,rounds=8)

def sales(f,x):
 B=f.box
 # Rear blank masonry bay, a fitted panel between jambs and the flue.
 # The merchant enters on the right under the cross-girder.
 with f.at(x,0,0):
  B('ochre',0,2.735,1.332,1.944,.225,2.646,.018,True)
  B('ochre',0,2.637,1.473,1.743,.126,1.621,.008)
  B('oak',0,2.519,.767,1.948,.393,.102,.011)
  for i in range(6):B('clay',(i-2.5)*.352,2.472,1.46,.043,.286,1.355,.006)
  for j in range(5):B('patina',0,2.464,.813+.334*j,1.82,.292,.048,.006)
  for i in range(5):
   X=(i-2)*.352
   # Each niche has its own shallow, voussoir-lined head. The outer
   # verticals die into the facing. No movable storage fits this opening.
   for j in range(4):
    h=1.023+.334*j
    f.arch('clay',X,2.435,h,.147,.03,.248,11,.085,False)
    for side in (-1,1):
     B('clay',X+side*.158,2.325,h-.114,.026,.036,.234,.004)
   bloom(f,X,2.322,2.236,.311,.177)
  B('clay',0,2.452,2.299,1.884,.232,.237,.009)
  B('oak',0,2.482,2.456,2.016,.366,.105,.011)
  for s in (-1,1):B('oak',s*.947,2.484,1.612,.117,.27,1.761,.009)
  with f.at(-.347,-.657):
   B('plaster',0,1.023,.462,1.463,.335,.924,.021,True)
   B('patina',0,1.018,.104,1.545,.389,.203,.011)
   B('clay',0,1.006,.785,1.493,.358,.181,.009)
   for i in range(5):
    u=(i-2)*.267
    bloom(f,u,.825,.705,.275,.155,'patina')
    if not f.lod:
     for side in (-1,1):
      p=lambda a:(u+side*(.135-.106*cos(a)),.814,.705+.087*sin(a))
      for j in range(4):f.beam('freestone',p(pi*j/8),p(pi*(j+1)/8),.011,.009,.002)
   for h in (.687,.882):B('cedar',0,.827,h,1.431,.036,.034,.005)
   B('oak',0,1.012,.953,1.625,.524,.116,.011,True)
   for i in range(3):B('cedar',0,.82+.191*i,1.031,1.65,.188,.049,.007)
   for s in (-1,1):
    B('oak',s*.693,.86,.494,.099,.126,.831,.009)
    for z in (.325,.811):
     stud(f,'bronze',(s*.693,.81,z),(s*.693,.779,z),.038,rounds=7)
   # Impost on shop end carries a half-width security grille.
   for i in range(5):
    u=-.638+.132*i
    B('iron',u,1.034,1.998,.027,.027,1.916,.004)
    if not f.lod:
     for z in (1.153,2.394,2.881):f.turn('bronze',u,1.034,[(z-.043,.023),(z-.012,.034),(z+.013,.034),(z+.043,.023)],7)
   for z in (1.153,2.394,2.881):B('iron',-.375,1.034,z,.625,.043,.035,.005)
   for u in (-.707,-.042):B('iron',u,1.034,1.989,.032,.057,1.883,.004)
   for i in range(4):
    u=-.638+.132*i
    for side in (-1,1):
     def rib(t):
      return (u+.066+side*.066*cos(pi*t*.5),1.03,2.422+.241*sin(pi*t*.5))
     for j in range(4):f.beam('iron',rib(j/4),rib((j+1)/4),.017,.022,.003)
    f.beam('iron',(u+.066,1.03,2.653),(u+.066,1.03,2.887),.024,.028,.004)
   for i in range(5):
    u=-.638+.132*i
    B('iron',u,1.035,1.067,.084,.119,.044,.006)
    for z in (1.153,2.394):stud(f,'bronze',(u,1.031,z),(u,.987,z),.027,rounds=6)
   f.hit(-.374,1.034,1.996,.756,.097,1.914)
   f.socket('counter',.318,.937,1.056)


  f.socket('keeper',.328,1.475,.034)

def brickbond(f,W):
 # Set the shop's fired pavers in opposing pairs. The perimeter fillets
 # absorb cuts at the jambs and leave no open seams through the slab.
 if f.lod:return
 p=.166;n=int((W-.325)/p);h=16
 for i in range(-n-1,n):
  for j in range(-h-1,h):
   q=(i+j)%4
   if q not in (0,2):continue
   a,b=max(i,-n),min(n,i+(2 if q==0 else 1))
   c,d=max(j,-h),min(h,j+(1 if q==0 else 2))
   if b<=a or d<=c:continue
   z=f.r.uniform(.008,.017)
   # A few replaced bricks and darker kiln runs near the hearth.
   shade=f.r.random()
   m='patina' if shade<.018 else 'umber' if shade<.184 else 'clay'
   f.box(m,(a+b)*.5*p,(c+d)*.5*p,z-.019,(b-a)*p-.006,(d-c)*p-.006,.038,.004)

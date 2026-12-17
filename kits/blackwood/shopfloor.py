"""Two-storey Inner Quay trader. Local origin matches the surveyed building
centre, at the top of the lower floor. Front is -Y. Keep the leaf separate.
"""
from fabric import *
from functools import partial

spec=site_plan('shopfloor.json')

def bay(f,kind,material):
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
   B('patina',0,.349,b-.045,w+.358,.418,.106,.012)
   for s in (-1,1):
    B('freestone',s*.495,.401,b-.171,.134,.227,.177,.013)
    B('oak',s*.553,.256,b+h*.5,.065,.131,h,.006)
   if not f.lod:
    for j in (0,1,2):
     for i in (-1.5,-.5,.5,1.5):
      for k in (-1,1):
       f.beam('iron',(i*.29-.141,.214,b+(j+.5)*.48-k*.233),
             (i*.29+.141,.214,b+(j+.5)*.48+k*.233),.01)
 # Horizontal binding course. Leave a break at the entrance.
 for s in (-1,1):
  l=.92 if kind=='D' else .002
  B('oak',s*(1.6+l)/2,.394,.112,1.6-l,.091,.224,.009)
  B('cedar',s*(1.6+l)/2,.415,.238,1.6-l,.092,.051,.005)
  B('oak',s*1.52,.403,1.632,.147,.173,3.26,.009)
 B('oak',0,.415,3.173,3.2,.214,.22,.012)

def rail(f,x0,z0,x1,z1,y):
 # Cropped stiles in a raked shoe and cap. End posts seat into the
 # stringer or the landing trimmer, never into thin tread overhangs.
 for x,z in ((x0,z0),(x1,z1)):
  f.box('oak',x,y,z+.405,.115,.115,1.169,.009)
  f.turn('cedar',x,y,[(z+.931,.085),(z+.998,.085),(z+1.042,.058),(z+1.081,.027)],8,pi/8)
  if not f.lod:
   for h in (.087,.812):f.box('iron',x,y,z+h,.127,.127,.043,.004)
 for h,w,m in ((.089,.065,'oak'),(.902,.091,'oak'),(.952,.045,'cedar')):
  f.beam(m,(x0,y,z0+h),(x1,y,z1+h),w,.099,.007)
 count=ceil(abs(x1-x0)/.183)
 for t in np.arange(1,count)/count:
  x=x0+t*(x1-x0);z=z0+t*(z1-z0)
  f.box('cedar',x,y,z+.496,.047,.047,.794,.006)
  if not f.lod:
   for h in (.23,.734):f.turn('oak',x,y,[(z+h-.064,.032),(z+h-.032,.05),(z+h,.05),(z+h+.06,.031)],6)
 # Rotate a guard collision slab to follow the rake.
 v=unit(np.array([x1-x0,0,z1-z0]));left=np.array([0,np.sign(v[0]),0])
 with f.at((x0+x1)/2,y,(z0+z1)/2+.477,axes=np.stack([v,left,np.cross(v,left)],1)):
  f.hit(0,0,0,hypot(x1-x0,z1-z0)+.047,.103,.784)

def stair(f):
 # Clear stairwell occupies [0,3.91] by [-1.36,1.36] in this frame.
 # Two flights each have nine goings and ten risers.
 B=f.box;d=.284;run=9*d;end=3.94
 B('oak',(run+end)/2,0,1.556,end-run,2.726,.174,.009)
 for j in range(10):B('cedar',(run+end)/2,(j-4.5)*.272,1.671,end-run,.27,.058,.005)
 f.hit((run+end)/2,0,1.579,end-run,2.72,.238)
 for s in (-1,1):
  for x in (run+.094,end-.108):B('oak',x,s*1.197,.776,.191,.191,1.568,.012,True)
  # Lower and upper treads meet the landing from opposite directions.
  for i in range(9):
   x=(i+.5)*d
   z=(i+1)*.17 if s<0 else 3.4-(i+1)*.17
   B('oak',x,s*.683,z-.032,d+.026,1.331,.064,.008)
   B('cedar',x+s*.119,s*.683,z-.107,.047,1.267,.151,.006)
   f.hit(x,s*.683,z-.116,d+.005,1.309,.22)
   if not f.lod:
    for t in (-1,1):f.turn('iron',x,s*.683+t*.554,[(z-.012,.012),(z+.003,.009)],7)
  z0,z1=(.17,1.7) if s<0 else (3.4,1.87)
  B('cedar',run-.024 if s<0 else .024,s*.683,(1.615 if s<0 else 3.315),.052,1.308,.18,.004)
  for y in (0,s*1.31):
   f.beam('oak',(-.026,y,z0-.129),(run+.027,y,z1-.129),.236,.097,.009)
  rail(f,0,z0,run,z1,s*1.31)
 # A single continuous framed divider separates opposing flights.
 B('oak',run/2,0,1.682,run+.04,.117,3.365,.008,True)
 for i in range(13):
  B('cedar',(i+.5)*run/13,0,1.694,run/13-.004,.14,3.377,.005)
 for x in (0,run*.5,run):B('oak',x,0,1.7,.126,.194,3.4,.009)
 B('oak',run*.5,0,3.391,run+.156,.221,.114,.009)
 # The guard encloses every side of the first-floor opening except
 # the upper flight exit. Bearing front and rear under the side rails.
 for s in (-1,1):
  rail(f,0,3.4,end-.149,3.4,s*1.382)
  B('oak',end*.5,s*1.416,3.208,end+.046,.177,.294,.012)
  B('oak',end-.138,s*1.42,1.537,.189,.18,3.079,.009,True)
 with f.at(0,-1.268,0,pi/2):rail(f,0,3.4,1.238,3.4,0)
 f.socket('foot',-.646,-.683,0,pi/2)
 f.socket('landing',3.193,0,1.7)
 f.socket('loft',-.646,.683,3.4,-pi/2)

def deck(f,x0,x1,y0,y1,z):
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
  for a,b in zip(edges,edges[1:]):B('cedar',(a+b)/2,v,z-.031,b-a-.004,D/n-.004,.062,.005)
 n=ceil(L/.62)
 for i in range(n):B('oak',x0+(i+.5)*L/n,y,z-.198,.13,D+.021,.19,.01)

def hearth(f):
 # Firebox, continuous flue chase and a converging hood.
 B=f.box
 B('brick',0,.098,3.396,.841,.684,6.826,.01,True)
 B('basalt',0,-.33,.064,1.899,1.471,.126,.014,True)
 B('shadow',0,-.253,.554,1.24,.104,.877)
 B('brick',0,.051,.648,1.626,.64,1.248,.008)
 for s in (-1,1):
  for i in range(4):B('patina',s*.73,-.47,.236+i*.24,.268,.61,.235,.011)
  B('basalt',s*.722,-.463,1.055,.339,.677,.123,.009)
  f.hit(s*.726,-.47,.598,.283,.61,1.048)
 f.arch('freestone',0,-.486,1.096,.599,.214,.613,13,.379)
 B('patina',0,-.289,1.673,1.863,1.162,.172,.015,True)
 f.loft('plaster',[[(x*w,y*.528-.228,z) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                   for w,z in [(.82,1.743),(.787,1.882),(.49,2.566),(.457,2.687)]])
 for z in (1.79,2.674,3.57,6.372):
  B('freestone',0,-.222 if z<3 else .093,z,1.735 if z<2 else 1.024,1.118 if z<3 else .824,.083,.012)
 for k in range(7):bloom(f,(k-3)*.246,-.869,1.609,.229,.132,'freestone')
 for s in (-1,1):
  B('freestone',s*.73,-.461,.221,.338,.704,.205,.015)
  bloom(f,s*.73,-.799,.991,.248,.095)
 for j in range(3):
  z=.355+.379*j
  B('oldstone',0,-.314,z,1.207,.041,.366,.008)
 f.socket('flue',0,0,6.8)

def partition(f,d):
 # Non-loadbearing stud screen in the private loft.
 for s in (-1,1):
  B=f.box
  B('plaster',0,s*(d+.734)/2,1.552,.155,d-.734,3.104,hit=True)
  for y in (.786,1.733,2.715):B('oak',0,s*y,1.557,.217,.148,3.132,.009)
  for z in (.112,.939,2.384):B('oak',0,s*(d+.746)*.5,z,.219,d-.746,.133,.009)
  for y in (.85,1.8):
   f.beam('oak',(0,s*y,1.026),(0,s*(y+.86),2.333),.128,.19,.006)
 B('oak',0,0,2.384,.222,1.64,.179,.009,True)
 B('plaster',0,0,2.779,.155,1.565,.642,hit=True)

def room(f,bays,ground,upper,rear,flue,screen=True,merchant=True):
 if bays not in (3,4,5) or len(rear)!=2 or any(len(s)!=bays or set(s)-set('WS') for s in rear):
  raise ValueError('expected 3–5 bays, two storeys and rear window masks')
 W=bays*1.6;X=W-.16-3.94
 if not -W+1.05<flue[0]<-2.51 or not -1.5<flue[1]<1.67:raise ValueError('flue requires a west hearth bay')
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
  lo,hi=sorted([s*1.351,s*2.858])
  deck(f,X,W-.136,lo,hi,3.4)
 B('oak',X-.079,0,3.198,.195,5.716,.265,.012)
 for y in (-1.419,1.419):
  B('oak',(X-W)/2,y,3.012,X+W,.213,.222,.013)
  B('oak',X-.054,y,1.474,.19,.228,2.947,.011,True)
  f.beam('oak',(X-.054,y,2.191),(X-.844,y,2.968),.134,.159,.009)
  B('cedar',X-.054,y,2.887,.329,.296,.171,.016)
 deck(f,-W+.129,W-.129,-2.85,2.85,6.8)
 for y in (-1.416,1.416):B('oak',0,y,6.43,W*2,.19,.252,.011)
 with f.at(X,0,0):stair(f)
 with f.at(*flue):hearth(f)
 if screen:
  with f.at(-1.61 if bays%2 else 0,0,3.4):partition(f,2.847)
 if merchant:
  if rear[0][0]!='S':raise ValueError('blank rear bay required at trading counter')
  # The space behind the desk is accessible from its free end.
  sales(f,-W+3.144)
  brickbond(f,W)
  x=-W+3.144
  corbel(f,x,-.575)
  B('oak',x,0,3.003,.22,5.728,.222,.012)
  B('oak',(X-W)/2,-.575,3.006,X+W,.209,.228,.012)
  # Lime skim and a hand-painted border over the lower party wall,
  # terminating on the arris of the two cross posts.
  B('plaster',-W+.171,0,2.054,.047,5.61,2.337,.008)
  B('clay',-W+.182,0,.812,.068,5.631,.164,.007)
  B('oak',-W+.199,0,.902,.087,5.642,.045,.006)
  with f.at(-W+.214,0,.746,pi/2):
   for j in range(24):bloom(f,(j-11.5)*.23,0,0,.211,.134)
  for slot in reserves(W):f.socket(slot['role'],*slot['position'])
  B('oak',x-.323,1.034,3.002,.923,.193,.219,.011)
 f.socket('arrival',1.6 if bays%2==0 else 0,-1.97,.04)
 f.socket('trade',-W+3.636,.057,.037)
 f.socket('private',-W+1.37,-1.47,3.4)

def register(lib):
 for h in spec.values():
  lib[h['shell']]=partial(room,**{k:v for k,v in h.items() if k!='shell'})

def reserves(W):
 # Empty upright envelopes. The centre of the base and yaw are the
 # reference for later game placement. No game objects are baked here.
 return [dict(role=role,position=[x,y,z,yaw],extent=[w,d,h]) for role,x,y,z,yaw,w,d,h in [
    ('till',-W+3.533,1.015,1.061,pi,.517,.362,.499),
    ('bed',-W+1.614,-1.963,3.413,0,2.089,1.061,1.172),
    ('chest',-W+1.692,2.315,3.413,0,1.248,.541,1.025),
    ('bedAccess',-W+1.614,-.881,3.413,pi,.932,.932,1.9),
    ('chestAccess',-W+2.218,1.549,3.413,0,.932,.932,1.9)]]

def rooms():
 result={}
 for name,h in spec.items():
  x=1.6 if h['bays']%2==0 else 0
  result[name]=dict(exterior=name,shell=h['shell'],door='Leaf',transform=[x,-3.097,0,pi],arrival=[x,-1.97,.04,0],reserves=reserves(1.6*h['bays']) if h.get('merchant',True) else [])
 return result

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
   bloom(f,0,-.118,2.259,.222,.256,'cedar')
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
  B('plaster',0,2.637,1.473,1.743,.126,1.621,.008)
  B('oak',0,2.519,.767,1.948,.393,.102,.011)
  for i in range(6):B('patina',(i-2.5)*.352,2.472,1.46,.043,.286,1.355,.006)
  for j in range(5):B('patina',0,2.464,.813+.334*j,1.82,.292,.048,.006)
  for i in range(5):
   X=(i-2)*.352
   f.arch('freestone',X,2.482,2.037,.151,.024,.267,7,.075,False)
   bloom(f,X,2.322,2.236,.311,.177)
  B('clay',0,2.452,2.299,1.884,.232,.237,.009)
  B('oak',0,2.482,2.456,2.016,.366,.105,.011)
  for s in (-1,1):B('oak',s*.947,2.484,1.612,.117,.27,1.761,.009)
  B('plaster',0,1.023,.462,1.951,.335,.924,.021,True)
  B('patina',0,1.018,.104,2.033,.389,.203,.011)
  B('clay',0,1.006,.785,1.981,.358,.181,.009)
  for i in range(8):bloom(f,(i-3.5)*.23,.829,.713,.205,.142)
  for h in (.687,.882):B('cedar',0,.827,h,1.919,.036,.034,.005)
  B('oak',0,1.012,.953,2.113,.524,.116,.011,True)
  for i in range(3):B('cedar',0,.82+.191*i,1.031,2.138,.188,.049,.007)
  for s in (-1,1):
   B('oak',s*.937,.86,.494,.099,.126,.831,.009)
   for z in (.325,.811):
    f.beam('bronze',(s*.937,.81,z),(s*.937,.779,z),.038,rounds=7)
  # Impost on shop end carries a half-width security grille.
  for i in range(5):
   u=-.882+.132*i
   B('iron',u,1.034,1.998,.027,.027,1.916,.004)
   if not f.lod:
    for z in (1.22,1.65,2.08,2.51,2.885):f.turn('bronze',u,1.034,[(z-.043,.025),(z-.012,.047),(z+.013,.047),(z+.043,.025)],7)
  for z in (1.22,1.65,2.08,2.51,2.885):B('iron',-.619,1.034,z,.625,.043,.035,.005)
  for u in (-.951,-.286):B('oak',u,1.034,1.993,.092,.127,1.919,.011)
  f.hit(-.618,1.034,1.996,.756,.097,1.914)
  f.socket('counter',.318,.937,1.056)
  f.socket('keeper',.398,1.794,.034)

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
   z=f.r.uniform(.009,.014)
   m='umber' if f.r.random()<.16 else 'clay'
   f.box(m,(a+b)*.5*p,(c+d)*.5*p,z-.019,(b-a)*p-.006,(d-c)*p-.006,.038,.004)

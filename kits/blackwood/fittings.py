"""Local wall and pavement sockets. All lengths in metres. -Y faces the public approach."""
from metalstock import cast, pin, strap
from polish import stud
from fabric import *
from estuary import binding
def bend(f,m,pts,d=.025,n=0):
 if not f.lod:
  from polish import scroll
  return scroll(f,m,pts,d,n)
 for a,b in zip(pts,pts[1:]):f.beam(m,a,b,d,rounds=n)
def hoop(f,x,y,z,r,d=.022,m='iron',yaw=0):
 n=8 if f.lod else 15
 with f.at(x,y,z,yaw):
  if not f.lod:
   from polish import loop
   return loop(f,m,0,0,0,r,d/2,phase=.83*x+1.61*z)
  bend(f,m,[(r*cos(a),0,r*sin(a)) for a in np.linspace(0,tau,n+1)],d,5)
def mount(f):
 if getattr(f,'profile','source')=='game':
  from game_light import mount as cut
  return cut(f)
 f.socket('wall',0,0,0)
 B=f.box
 B('iron',0,-.049,-.175,.132,.178,.781,.012)
 f.beam('iron',(0,.033,0),(0,-1.116,0),.068,.075,.005)
 f.beam('iron',(0,-.115,-.471),(0,-.67,-.017),.045,.043)
 f.beam('bronze',(0,-1.081,0),(0,-1.185,0),.111,rounds=8)
 if f.lod:return
 for z in [.102,-.208,-.474]:
  stud(f,'bronze',(0,-.13,z),(0,-.164,z),.062,rounds=7)
 for y,z,r in [(-.317,-.161,.166),(-.668,-.137,.124)]:
  bend(f,'iron',[(0,y+(r-.012*t)*sin(t),z+(r-.012*t)*cos(t)) for t in np.linspace(0,2.49*pi,17)],.024)
def lamp(f):
 mount(f)
 with f.at(0,-.964,-.46):
  lantern(f,True,eye=.495)
from light_stock import lantern
def plume(f,x,y,z,w,h,m='bronze'):
 # embossed reed fan
 for j in [-2,-1,0,1,2]:
  def pt(t,i):
   return (x+w*(j*.199*t**1.54+i*.058*sin(pi*t)),y-.029*(1-abs(i)),z+h*(1-.139*abs(j))*t)
  for a,b in zip([.015,.33,.66],[.33,.66,.986]):
   for i in [-1,0]:f.face(m,[pt(a,i),pt(a,i+1),pt(b,i+1),pt(b,i)])
def links(f,x,material='iron'):
 """Captive ring links two eyes perpendicular to the blade. z in board space."""
 # Lower loop is tenoned through the metal binding at z = .375.
 # Upper loop is under a wrapped collar, clear of the tapered shaft.
 low,high=.403,.536
 # 31 mm eye radius, 10 mm wire radius. The connecting hoop has 11 mm wire.
 # The inner seat on each eye lies 21 mm from its centre.
 r=(high-low)/2+.031-.010-.011
 if f.lod:
  # A shared sweep has no doubled end caps at segment joins.
  with f.at(x,0,.4695):
   # The ring advances in XZ. Its section winds towards +Y to face outward.
   band=[]
   for t in np.arange(13)*tau/12:
    band.append([((.113+.013*cos(a))*cos(t),.013*sin(a),(.113+.013*cos(a))*sin(t)) for a in np.arange(4)*tau/4])
   f.loft(material,band,cap=False)
  return
 hoop(f,x,0,(low+high)*.5,r,.022,material)
 for z in [low,high]:
  hoop(f,x,0,z,.031,.020,material,pi/2)
 if not f.lod:
  f.box(material,x,0,.369,.046,.074,.038,.004)
  f.box('iron',x,0,.577,.042,.056,.025,.004)
  with f.at(x,0,.604,axes=np.array([[0,0,1],[1,0,0],[0,1,0]])):
   cast(f,'iron',0,0,[(-.024,.042),(-.020,.047),(-.013,.046),(.017,.046),(.023,.042)],10)

def swaged_bar(f):
 """Taper a forged square bar with unequal arrises, rolled at the socket."""
 rings=[]
 for z in ([.016,.105,.755,1.128] if f.lod else np.linspace(.016,1.128,40)):
  w=.0355-.0094*z+.009*math.exp(-z*22)
  a=w*.71
  profile=[(-a,-w),(a,-w),(w,-a),(w,a),(a,w),(-a,w),(-w,a),(-w,-a)]
  rings.append([(x+.00128*sin(z*63+i*1.52)+.00071*cos(z*24-i),y+.00112*sin(z*85-i*2)+.00113*cos(z*15+i*.8),z)for i,(x,y)in enumerate(profile)])
 f.loft('iron',rings)

def blade_arm(f):
 """Short, through-bolted socket for a projecting board. Wall face is Y=0.
 Keep all four bolts on one structural band, with the root keyed into it.
 """
 f.socket('wall',0,0,0)
 # Taper each wing of the plate between the central forged socket and
 # the peened heads. The rolled lip follows the shoulders of the forging.
 def boundary(k):
  t=k*tau/(18 if f.lod else 56)
  a,b=cos(t),sin(t)
  x=.151*math.copysign(abs(a)**.59,a)
  z=.054*math.copysign(abs(b)**.65,b)*(.84+.16*cos(3*pi*x/.151)**2)
  return x,z
 rim=[boundary(k) for k in range(18 if f.lod else 56)]
 layers=[[(x*k,y,z*k) for x,z in rim] for k,y in [(1,.008),(1,-.014),(.962,-.021),(.922,-.023)]]
 f.loft('iron',layers,cap=False)
 for ring in (layers[0][::-1],layers[-1]):
  for a,b in zip(ring,ring[1:]+ring[:1]):f.face('iron',[(0,a[1],0),a,b])
 for s in [-1,1]:
  for z in [-.021,.021]:
   x=s*(.099+.004*s*z/.021)
   f.socket('through-bolt',x,0,z)
   if not f.lod:
    pin(f,'iron',(x,-.021,z),(x,-.029,z),.041,rounds=9)
    stud(f,'bronze',(x,-.027,z),(x,-.039,z),.027,rounds=7)
 # One tapered forged cantilever with collars at the wall and the tip.
 # Hold the board rings at their original stations.
 axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])
 with f.at(axes=axes):
  swaged_bar(f)
  cast(f,'bronze',0,0,[(1.074,.029),(1.079,.046),(1.09,.048),(1.102,.044),(1.137,.044),(1.146,.05),(1.157,.047),(1.166,.031),(1.182,.012)],12)
  if not f.lod:
   cast(f,'bronze',0,0,[(.063,.051),(.067,.055),(.084,.054),(.091,.05)],12)
 if f.lod:return
 # A returned iron scroll is welded into the underside. Keep curls clear
 # of the first ring and the head of the blade.
 for y,r in [(.139,.054),(.692,.058)]:
  bend(f,'iron',[(0,-y-(r*(1-.076*t))*sin(t),-r-.022+r*(1-.076*t)*cos(t)) for t in np.linspace(0,2.42*pi,22)],.019)
def sign(f):
 blade_arm(f)
 with f.at(0,-.692,-.604,pi/2):
  for x in (-.258,.258):links(f,x)
  shape=[(-.397,-.167),(0,-.498),(.397,-.167),(.397,.242),(.248,.388),(-.248,.388),(-.397,.242)]
  from heraldry import panel
  panel(f,shape,'redcedar','bronze')
def hood(f):
 f.socket('wall',0,0,0)
 for s in [-1,1]:
  x=s*1.203
  # Recess the head plate behind the selvage. The shank extends
  # back to dressed walls whose faces sit beyond the socket plane.
  f.box('iron',x,.002,0,.127,.112,.193,.014)
  f.box('iron',x,-.034,-.47,.127,.18,.193,.014)
  bend(f,'iron',[(x,0,-1.121),(x,-.091,-.97),(x,-.246,-.742),(x,-.516,-.655),(x,-1.162,-.656)],.061,6)
  f.box('iron',x,-.035,-1.035,.107,.187,.262,.007)
 # Hold the spar under the liner. The hand-turned and coarse cores
 # meet the same cloth at different depths after dressing.
 if f.lod:
  roller=(-1.168,-.648)
  anchor=(-.0313,-.0351)
 elif getattr(f,'profile','source')=='game':
  roller=(-1.164,-.652)
  anchor=(-.062,.0047)
 else:
  roller=(-1.1625,-.6535)
  anchor=(-.0597,.0034)
 f.beam('oak',(-1.336,*roller),(1.336,*roller),.089,rounds=9)
 f.beam('cedar',(-1.283,*anchor),(1.283,*anchor),.096,rounds=7)
 if not f.lod:
  from fibre_stock import striped
  return striped(f,11,.218,(-.085,.061),(-1.17,-.600))
 from fibre_stock import faced_cloth,bind_selvage,AWNING_STRIPES,AWNING_RUN
 patches=[]
 for j in range(11):
  def pt(u,v):
   return ((j+u-5.5)*.218,-.07-v*1.14,-.583*v-.149*sin(pi*v)+.015*cos(u*tau))
  m=AWNING_STRIPES[j%2]
  for i in range(4):
   a=i/4;b=a+.25
   for h in range(5):
    c=h*.2;d=c+.2
    pts=[pt(a,c),pt(a,d),pt(b,d),pt(b,c)]
    # Carry the near cloth's woven chart down its length over each
    # bend. Projecting independently from 3D rotates the stripe grain.
    uv=[(q[0],AWNING_RUN*t) for q,t in zip(pts,(c,d,d,c))]
    patches.append((m,pts,uv))
   pts=[pt(a,1),pt(b,1)];pts+=[(x,y-.012,z-.136-.05*sin(pi*(u%1))) for (x,y,z),u in zip(pts[::-1],[b,a])]
   pts=[pts[t] for t in (0,3,2,1)]
   uv=[(x,AWNING_RUN+top[2]-z) for (x,y,z),top in zip(pts,(pts[0],pts[0],pts[3],pts[3]))]
   patches.append((m,pts,uv))
 for mat,p,q in faced_cloth(f,patches):f.face(mat,p,uv=q)
 bind_selvage(f,*AWNING_STRIPES)
def chute(f):
 f.socket('base',0,0,0);f.socket('top',0,0,3.4)
 from fired_stock import stack
 stack(f,0,-.195,0)
 for i in range(5):
  z=.68*i
  if i in (0,2,4):
   f.box('iron',0,-.05,z+.132,.284,.116,.093,.011)
   if f.lean:f.loft('iron',[[(r*cos(a),-.195+r*sin(a),h) for a in np.arange(8)*tau/8] for h,r in ((z+.086,.1),(z+.086,.123),(z+.171,.123),(z+.171,.1))],cap=False,wrap=False);continue
   cast(f,'iron',0,-.195,[(z+.086,.123),(z+.171,.123)],10,wall=.032)
def grate(f):
 B=f.box
 B('patina',0,0,-.045,.491,1.586,.147,.015,True)
 B('shadow',0,0,.028,.339,1.44,.017)
 for s in (-1,1):B('iron',s*.152,0,.05,.046,1.482,.033,.003)
 for j in range(17):B('iron',0,(j-8)*.086,.049,.29,.034,.036,.003)
def bitt(f):
 f.turn('patina',0,0,[(-.264,.364),(.084,.387),(.137,.324),(.202,.299),(.215,.257),(.686,.255),(.724,.287),(.752,.317),(.874,.31),(.92,.248)],12)
 f.hit(0,0,.402,.543,.543,.961)
 f.beam('iron',(0,-.169,.549),(0,-.381,.549),.093,rounds=9)
 hoop(f,0,-.364,.411,.154,.042,'iron',pi*.5)
 for j in range(6):
  with f.at(a=tau*(j+.5)/6):
   if not f.lod:plume(f,0,-.256,.226,.246,.41,'freestone')
def windlass(f):
 f.turn('patina',0,0,[(-.161,.654),(.166,.665),(.219,.592)],12)
 f.turn('oak',0,0,[(.187,.461),(.281,.461),(.392,.353),(.951,.29),(1.115,.363),(1.201,.344)],10)
 for z,r in [(.274,.47),(.913,.357),(1.132,.39)]:
  f.turn('iron',0,0,[(z,r),(z+.071,r)],10)
  if f.lod:continue
  for j in range(10):
   with f.at(a=tau*(j+.5)/10):stud(f,'bronze',(0,r*.86,z+.035),(0,r+.013,z+.035),.043,rounds=5)
 binding(f,0,0,.451,.356,6)
 for j in range(2):
  with f.at(a=j*pi/2):f.beam('oak',(-.848,0,1.031-j*.117),(.848,0,1.031-j*.117),.103,rounds=8)
 f.hit(0,0,.615,.86,.86,1.23)
 for a in (0,pi/2):
  with f.at(a=a):f.hit(0,0,.974,1.713,.128,.197)
def fender(f):
 f.socket('face',0,0,0)
 for x in [-.123,.123]:
  f.box('drift',x,-.076,-1.631,.235,.227,3.564,.022)
  for z in [-.055,-1.461,-2.284]:
   f.box('iron',x,-.199,z,.256,.079,.144,.011)
   stud(f,'bronze',(x,-.229,z),(x,-.271,z),.063,rounds=6)
 binding(f,0,-.105,-.816,.288,4)
def gauge(f):
 f.box('oak',0,-.037,-.696,.232,.244,4.421,.016)
 for j in range(21):
  z=1.426-j*.208
  f.box('fired' if j%2 else 'ivory',0,-.169,z,.212,.036,.203)
  f.box('iron',-.052,-.196,z,.104,.026,.018)
 for z in (.969,.037,-1.97):f.box('iron',0,-.095,z,.312,.268,.083,.009)
def safe(f):
 B=f.box
 f.socket('activate',0,-.259,.363)
 f.socket('approach',0,-1.242,-.534)
 B('iron',0,0,.336,.848,.463,.679,.021,True)
 for s in (-1,1):
  B('bronze',s*.394,-.242,.329,.053,.037,.647,.007)
  B('bronze',0,-.242,.339+s*.304,.809,.04,.054,.006)
  for z in (.14,.52):B('iron',s*.344,-.277,z,.125,.058,.082,.008)
 for j in range(6):
  for s in [-1,1]:
   x=(j-2.5)*.143;z=.339+s*.304
   stud(f,'iron',(x,-.246,z),(x,-.283,z),.031,rounds=6)
 B('cedar',0,-.249,.34,.701,.045,.534,.01)
 B('bronze',0,-.292,.338,.145,.061,.222,.009)
 B('shadow',0,-.329,.329,.03,.022,.091)
 f.beam('shadow',(0,-.313,.376),(0,-.348,.376),.063,rounds=8)
 hoop(f,-.226,-.313,.297,.078,.017,'bronze')
 B('iron',-.226,-.292,.381,.046,.103,.051)
def counter(f):
 f.box('patina',0,0,.186,1.212,.745,.596,.019,True)
 f.box('freestone',0,0,.476,1.311,.83,.123,.017,True)
 f.socket('storage',0,0,.534)
def fit(lib):
 from heraldry import register
 register(lib)
 lib.update(WallFont=wallfont,GalleryBay=balcony,StoneSeat=stonebench,WallLamp=lamp,ReedSign=sign,Shade=hood,SpoutRun=chute,Grate=grate,RingBitt=bitt,Capstan=windlass,Fender=fender,TideStaff=gauge,Strongbox=safe,Dado=counter)
from cranelift import hoist
def frontage(A,bays,depth,levels,service='home',side=-1,shade=False,lit=False,waste=True,raised=False,board='shield',*,roof_type='hip',timber_face=False,marks=None):
 # A local façade composes by sockets. Empty slots explicitly preserve a passage.
 y=-1.6*depth
 door=1.6 if bays%2==0 else 0
 side=-1 if bays==2 else side
 if lit:A('WallLamp',door+side*1.19,y-.044,3.172)
 from heraldry import signboard
 # Seat against the storey band or the exposed eaves fascia.
 seats={'hip':(.612,3.254),'pitch':(.645,3.254),'pan':(.4505,3.297)}
 projection,level=seats[roof_type] if levels==1 else (.2115,3.327)
 # The face of a worked oak band recedes from the nominal section.
 # Bed the plate 2.5 mm into timber, keeping one datum for both cuts.
 # Both hands measure -1.61 to +6.54 mm before bedding across detail levels.
 if timber_face and levels>1:
  projection-=.0025
  station=.951
 else:station=1.187
 signboard(A,service,door-side*station,y-projection,level,board=board,marks=marks)
 if shade:A('Shade',door+3.2*side,y-.041,3.274)
 if waste:
  x=side*(1.6*bays-.274)
  for j in range(levels):A('SpoutRun',x,y-.044,j*3.4)
  if raised:A('RainShoe',x,y-.044,0)
  A('Grate',x,y-1.094,-.277 if raised else -.029)
def dockbay(A,job='clear',drain=True,fender=True):
 if job=='stairs':return
 if job=='warp':A('Capstan',0,-2.206)
 if job=='bitt':A('RingBitt',.155,-2.915)
 if job=='gauge':A('TideStaff',-1.936,-3.756)
 if job=='hoist':A('Davit',0,-2.117)
 if fender:A('Fender',1.932,-3.743)
 if drain:A('Grate',-.634,1.466,0,-pi/2)
def customs(A):
 A('Dado')
 A('Strongbox',0,0,.534)
def balcony(f):
 from carpenter import gallery
 gallery(f)
def wallfont(f):
 B=f.box
 f.socket('wall',0,0,0)
 B('splash',0,-.121,1.097,2.328,.449,2.383,.018,True)
 B('patina',0,-.347,1.283,1.994,.183,2.341,.011)
 f.arch('patina',0,-.194,2.215,.91,.313,.679,13,.659)
 f.arch('ivory',0,-.523,2.21,.897,.119,.157,17,.601)
 f.slab('patina',[(.917*cos(t),2.16+.69*sin(t)) for t in np.linspace(0,pi,17)],-.227,.413)
 for s in [-1,1]:
  x=s*1.012
  B('patina',x,-.387,1.118,.353,.338,2.217,.019)
  for z in [.216,.473,1.961,2.145]:
   B('freestone',x,-.408,z,.407,.402,.123,.019)
  if not f.lod:
   for i in range(4):plume(f,x,-.572,.523+.327*i,.269,.323,'ivory')
 for a in np.linspace(-1.348,1.348,15):
  f.beam('freestone',(0,-.481,1.913),(.667*sin(a),-.511,1.956+.652*cos(a)),.127,rounds=6)
 f.beam('bronze',(0,-.423,1.646),(0,-.656,1.646),.393,rounds=12)
 f.beam('bronze',(0,-.653,1.646),(0,-.976,1.646),.124,rounds=9)
 f.beam('bronze',(0,-.976,1.683),(0,-1.046,1.572),.146,rounds=9)
 f.beam('shadow',(0,-1.038,1.607),(0,-1.066,1.556),.105,rounds=9)
 for j in range(11):
  with f.at(0,-.396,0,(j-5)*pi/11):
   B('patina',0,-.981,.296,.301,.224,.902,.017)
   B('freestone',0,-.981,.682,.329,.294,.153,.023)
   B('splash',0,-.975,.085,.343,.356,.173,.014)
 f.hit(0,-.871,.342,1.974,1.142,.773)
 for i in range(20):
  a=i*pi/20;b=(i+1)*pi/20
  f.face('glaze',[(0,-.426,.529),(-.907*cos(a),-.426-.903*sin(a),.529),(-.907*cos(b),-.426-.903*sin(b),.529)])
def stonebench(f):
 f.box('patina',0,-.362,.478,2.173,.762,.186,.025,True)
 for x in [-.812,.812]:
  f.box('oldstone',x,-.356,.135,.369,.511,.553,.023,True)
  f.box('freestone',x,-.366,.341,.501,.64,.099,.014)
  plume(f,x,-.626,.045,.324,.261,'ivory')

def wicket(f,*,half,top,bottom,opening,left=0.,right=0.,pitch=.164):
 """Flank a clear exchange slot. Plane Y=0. Return the exact clear limits.
 Raise each side independently for the actual box, hopper or writing space.
 """
 if not (.54<=opening<2*half-.32 and pitch>.07 and top-bottom-max(left,right)>.39 and min(left,right)>=0):
  raise ValueError('ill fitting counter grille')
 for s,rise in [(-1,left),(1,right)]:
  a=opening/2+.019;b=half
  x=s*(a+b)/2
  z=bottom+rise
  w=b-a;H=top-z
  N=ceil(w/pitch)
  # Tenoned rail into the two timber posts. At a raised sill a taller side
  # member closes the outer cheek of the opening, leaving the till clear.
  strap(f,'iron',x,0,z+.019,w+.029,.053,.038,.006)
  strap(f,'iron',s*a,0,z+H/2,.038,.042,H,.005)
  if rise<.002:f.box('bronze',s*a,0,z+.06,.063,.07,.103,.005)
  if f.lod:continue
  from polish import band
  for i in range(N):
   X=s*(a+i*w/N)
   if i:strap(f,'iron',X,0,z+H*.5,.021,.025,H,.004)
   for h in (z+.057,top-.047):
    band(f,'bronze',X,0,h,.046,.045,.025,.004)
   # Each bar is paired with its neighbour by a hot-bent split arch.
   X+=s*w/(2*N)
   for side in (-1,1):
    q=side*w/(2*N)
    bend(f,'iron',[(X+q,0,z+.066),(X+q,0,z+.168),(X,0,z+.215),(X,0,z+.268)],.013)
   f.box('bronze',X,0,z+.264,.032,.029,.059,.009)
  strap(f,'iron',x,0,top-.13,w+.027,.03,.027,.004)
  band(f,'bronze',s*a,0,top-.134,.065,.052,.069,.009)
 return (-opening/2,opening/2,bottom,top)

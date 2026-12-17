"""Local wall and pavement sockets. All lengths in metres. -Y faces the public approach."""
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
 f.socket('wall',0,0,0)
 B=f.box
 B('iron',0,-.049,-.175,.132,.178,.781,.012)
 f.beam('iron',(0,.033,0),(0,-1.116,0),.068,.075,.005)
 f.beam('iron',(0,-.115,-.471),(0,-.67,-.017),.045,.043)
 f.beam('bronze',(0,-1.081,0),(0,-1.185,0),.111,rounds=8)
 if f.lod:return
 for z in [.102,-.208,-.474]:
  f.beam('bronze',(0,-.13,z),(0,-.164,z),.062,rounds=7)
 for y,z,r in [(-.317,-.161,.166),(-.668,-.137,.124)]:
  bend(f,'iron',[(0,y+(r-.012*t)*sin(t),z+(r-.012*t)*cos(t)) for t in np.linspace(0,2.49*pi,17)],.024)
def lamp(f):
 mount(f)
 with f.at(0,-.964,-.46):
  lantern(f,True)
def lantern(f,wall=False):
 with f.at():
  if not wall:f.beam('iron',(0,0,.389),(0,0,.604),.038,rounds=6)
  hoop(f,0,0,.395,.078,.023,'iron',pi/2)
  for z,h in [(-.214,.064),(.147,.054)]:
   f.turn('iron',0,0,[(z,.14),(z+.026,.186),(z+h,.184)],6)
  f.turn('amber',0,0,[(-.16,.131),(.167,.156)],6)
  f.turn('iron',0,0,[(.188,.218),(.212,.21),(.302,.061),(.345,.043)],6)
  f.turn('bronze',0,0,[(-.302,.024),(-.251,.066),(-.208,.053)],8)
  for j in range(6):
   with f.at(a=tau*j/6):
    f.beam('iron',(.135,0,-.173),(.16,0,.17),.022)
    if f.lod:continue
    for u in (-1,1):
     f.beam('iron',(.142,0,.02),(.118,.068*u,-.111),.01)
     f.beam('iron',(.142,0,.02),(.127,.074*u,.146),.01)
  f.socket('light',0,0,0)
def plume(f,x,y,z,w,h,m='bronze'):
 # embossed reed fan
 for j in [-2,-1,0,1,2]:
  def pt(t,i):
   return (x+w*(j*.199*t**1.54+i*.058*sin(pi*t)),y-.029*(1-abs(i)),z+h*(1-.139*abs(j))*t)
  for a,b in zip([.015,.33,.66],[.33,.66,.986]):
   for i in [-1,0]:f.face(m,[pt(a,i),pt(a,i+1),pt(b,i+1),pt(b,i)])
def sign(f):
 mount(f)
 with f.at(0,-.692,-.604,pi/2):
  for x in (-.258,.258):hoop(f,x,0,.494,.111,.024)
  shape=[(-.397,-.167),(0,-.498),(.397,-.167),(.397,.242),(.248,.388),(-.248,.388),(-.397,.242)]
  from heraldry import panel
  panel(f,shape,'madder','bronze')
def hood(f):
 f.socket('wall',0,0,0)
 for s in [-1,1]:
  x=s*1.203
  for z in [0,-.47]:f.box('iron',x,-.046,z,.127,.156,.193,.014)
  bend(f,'iron',[(x,0,-1.121),(x,-.091,-.97),(x,-.246,-.742),(x,-.516,-.655),(x,-1.21,-.656)],.061,6)
  f.box('iron',x,-.047,-1.035,.107,.163,.262,.007)
 f.beam('oak',(-1.336,-1.17,-.646),(1.336,-1.17,-.646),.089,rounds=9)
 f.beam('cedar',(-1.283,-.085,.013),(1.283,-.085,.013),.096,rounds=7)
 for j in range(11):
  def pt(u,v):
   return ((j+u-5.5)*.218,-.07-v*1.14,-.583*v-.149*sin(pi*v)+.015*cos(u*tau))
  m='madder' if j%2==0 else 'ivory'
  for i in range(4):
   a=i/4;b=a+.25
   for h in range(5):
    c=h*.2;d=c+.2
    pts=[pt(a,c),pt(a,d),pt(b,d),pt(b,c)]
    for s in [1,-1]:f.face(m,pts[::s])
   pts=[pt(a,1),pt(b,1)];pts+=[(x,y-.012,z-.136-.05*sin(pi*u)) for (x,y,z),u in zip(pts[::-1],[b,a])]
   for s in [1,-1]:f.face(m,pts[::s])
def chute(f):
 f.socket('base',0,0,0);f.socket('top',0,0,3.4)
 for i in range(5):
  z=.68*i
  f.turn('clay',0,-.195,[(z,.094),(z+.55,.117),(z+.572,.133),(z+.622,.133),(z+.633,.118),(z+.68,.118)],10)
  if i in (0,2,4):
   f.box('iron',0,-.079,z+.132,.284,.174,.093,.011)
   f.turn('iron',0,-.195,[(z+.086,.123),(z+.171,.123)],10)
   if not f.lod:plume(f,0,-.308,z+.231,.173,.231,'patina')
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
   with f.at(a=tau*(j+.5)/10):f.beam('bronze',(0,r*.86,z+.035),(0,r+.013,z+.035),.043,rounds=5)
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
   f.beam('bronze',(x,-.229,z),(x,-.271,z),.063,rounds=6)
 binding(f,0,-.105,-.816,.288,4)
def gauge(f):
 f.box('oak',0,-.037,-.696,.232,.244,4.421,.016)
 for j in range(21):
  z=1.426-j*.208
  f.box('madder' if j%2 else 'ivory',0,-.169,z,.212,.036,.203)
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
   f.beam('iron',(x,-.246,z),(x,-.283,z),.031,rounds=6)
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
def hoist(f):
 # Working end of sheave and the heel windlass
 B=f.box
 for s in [-1,1]:
  x=.246*s
  B('iron',x,-3.404,3.651,.064,.323,.471,.024)
  f.beam('bronze',(x,-3.404,3.671),(x+s*.072,-3.404,3.671),.091,rounds=8)
  B('oak',s*.58,-.029,1.091,.16,.67,.993,.027,True)
  B('iron',s*.59,-.029,1.412,.188,.693,.148,.019)
  f.beam('oak',(s*.58,.245,1.15),(s*.58,.879,.631),.138,.134,.017)
  f.beam('iron',(s*.58,-.044,1.313),(s*.839,-.044,1.313),.127,rounds=9)
  for j in range(10):
   a=j*tau/10
   def pt(q,r):return (.729*s,-.044+r*sin(q),1.313+r*cos(q))
   f.beam('iron',pt(a,.514),pt(a+tau/10,.514),.073,.102,.006)
   f.beam('iron',pt(a,.048),pt(a,.532),.043)
  for z in (4.08,4.55,5.38):f.beam('bronze',(s*.22,.023,z),(s*.26,.023,z),.068,rounds=6)
 for j in range(4):
  with f.at(a=j*pi/2):
   for x in [-.37,.37]:
    f.arch('patina',x,-.826,.27,.21,.067,.099,9,.171)
    for u in [-.21,.21]:B('patina',x+u,-.831,.124,.079,.101,.31,.007)
   for x in [-.683,.683]:
    B('iron',x,-.726,.663,.219,.268,.071,.012)
    f.turn('bronze',x,-.726,[(.686,.053),(.752,.046)],6)
 B('patina',0,0,.245,1.566,1.672,.581,.029,True)
 B('freestone',0,0,.553,1.619,1.699,.139,.026)
 f.beam('iron',(-.241,-3.404,3.651),(.241,-3.404,3.651),.369,rounds=12)
 for s in [-1,1]:f.beam('iron',(s*.241,-3.404,3.541),(0,-3.404,3.212),.063)
 bend(f,'iron',[(0,-3.404,3.262),(0,-3.404,3.064),(-.165,-3.404,2.934),(-.176,-3.404,2.822),(0,-3.404,2.749),(.138,-3.404,2.812),(.162,-3.404,2.953)],.066,7)
 f.beam('oak',(-.562,-.044,1.313),(.562,-.044,1.313),.572,rounds=12)
 for j in range(16):
  x=-.46+.058*j
  f.beam('cord',(x,-.044,1.313),(x+.056,-.044,1.313),.636,rounds=12)
 for s in [-1,1]:f.beam('cord',(s*.296,.202,1.43),(s*.244,.093,5.538),.051,rounds=6)
def frontage(A,bays,depth,levels,service='home',side=-1,shade=False,lit=False,waste=True,raised=False,board='shield'):
 # A local façade composes by sockets. Empty slots explicitly preserve a passage.
 y=-1.6*depth
 door=1.6 if bays%2==0 else 0
 side=-1 if bays==2 else side
 if lit:A('WallLamp',door+side*1.19,y-.044,3.172)
 from heraldry import signboard
 signboard(A,service,door-side*1.187,y-.04,3.327,board=board)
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
  f.box('iron',x,0,z+.019,w+.029,.053,.038,.006)
  f.box('iron',s*a,0,z+H/2,.038,.042,H,.005)
  if rise<.002:f.box('bronze',s*a,0,z+.06,.063,.07,.103,.005)
  if f.lod:continue
  for i in range(N):
   X=s*(a+i*w/N)
   if i:f.box('iron',X,0,z+H*.5,.021,.025,H,.004)
   for h in (z+.057,top-.047):
    f.box('bronze',X,0,h,.046,.045,.025,.004)
   # Each bar is paired with its neighbour by a hot-bent split arch.
   X+=s*w/(2*N)
   for side in (-1,1):
    q=side*w/(2*N)
    bend(f,'iron',[(X+q,0,z+.066),(X+q,0,z+.168),(X,0,z+.215),(X,0,z+.268)],.013)
   f.box('bronze',X,0,z+.264,.032,.029,.059,.009)
  f.box('iron',x,0,top-.13,w+.027,.03,.027,.004)
  f.box('bronze',s*a,0,top-.134,.065,.052,.069,.009)
 return (-opening/2,opening/2,bottom,top)

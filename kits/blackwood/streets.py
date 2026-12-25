from functools import partial
from polish import stud
from polish import archline, loop
from kit import *
import joinery
from quoin import stone as upright
SPAN=3.2
RISE=3.4
def leaf(f,*,detailed=False):
 B=f.box
 B('oak',0,.045,1.14,1.48,.084,2.28,0,True)
 if f.lod and not (detailed and f.profile=='game'):
  if f.profile=='game':
   # Keep the dark iron silhouette attached to the slab beyond the plank switch.
   for side in (-1,1):
    for z in (.32,1.81):
     B('iron',side*.415,-.031,z,.613,.082,.083)
    B('iron',side*.141,-.0285,1.075,.127,.077,.259)
  return
 for i in range(10):
  B('oak',(i-4.5)*.146,-.006,1.15,.142,.052,2.24,.005)
 for s in [-1,1]:
  for z in [.32,1.81]:
   B('iron',s*.415,-.051,z,.613,.042,.083,.007)
   for j in range(4):stud(f,'bronze',(s*(.20+.147*j),-.07,z),(s*(.20+.147*j),-.088,z),.031,rounds=14 if f.lod else 6)
  # Embed the back of the escutcheon in both boards and seat the pivot in its face.
  B('iron',s*.141,-.047,1.075,.127,.040,.259,.009)
  f.beam('bronze',(s*.141,-.062,1.114),(s*.141,-.152,1.114),.043,rounds=7)
  loop(f,'bronze',s*.141,-.143,1.053,.061,.0083,s*1.782,distant=detailed)
def sash(f,m,x,y,z,w,d,h,_=0):
 """A glazing bar: its front and the two sides that turn to the glass. Its ends are in the frame."""
 a,b,p,q,l,t=x-w/2,x+w/2,y-d/2,y+d/2,z-h/2,z+h/2;s=(f.r.random(),f.r.random())
 f.face(m,[(a,p,l),(b,p,l),(b,p,t),(a,p,t)],s)
 for r in ([(a,q,l),(a,p,l),(a,p,t),(a,q,t)],[(b,p,l),(b,q,l),(b,q,t),(b,p,t)]) if h>w else ([(a,q,l),(b,q,l),(b,p,l),(a,p,l)],[(a,p,t),(b,p,t),(b,q,t),(a,q,t)]):f.face(m,r,s)
def bay(f,m,kind='light',bars=False,*,glass_shift=(0.,0.),compact=False,fanlight=False):
 B=f.box
 timber=m=='plaster';wood='oak' if timber else 'freestone'
 door=kind=='entry'
 w,h,b=(1.5,2.29,0) if door else (1.16,1.44,1.01)
 if kind=='solid':B(m,0,.19,1.7,3.2,.38,3.4,hit=True,exposed=m=='ashlar')
 else:
  if door and f.around:f.lean=True
  for s in [-1,1]:B(m,s*(3.2+w)/4,.19,1.7,(3.2-w)/2,.38,3.4,hit=True,exposed=m=='ashlar')
  if b:B(m,0,.19,b/2,w,.38,b,hit=True,exposed=m=='ashlar')
  top=b+h
  if door and f.around:f.lean=True
  B(m,0,.19,(3.4+top)/2,w,.38,3.4-top,hit=True,exposed=m=='ashlar')
  f.bedding(m,.174,w,top,b,flush_ends=timber)
  if door:
   if f.around:f.lean=False          # the door's own frame, as designed
   f.socket('load',0,.103,0)
   B('freestone',0,-.036,.002,1.86,.72,.07,.013)
   f.arch(wood,0,-.064,top,w/2,.176,.22,11,.486)
   joinery.capital(f,wood,fanlight=fanlight)
   f.slab('quarry',archline(0,top,w/2,.48,'quarry') if not f.lod else [(w/2*cos(t*pi/12),top+.48*sin(t*pi/12)) for t in range(13)],-.022,.076)
   if f.around:f.lean=True
  else:
   f.socket('light',0,0,b)
   joinery.casing(f,w,b,h,timber,m=='brick',compact=compact)
   from quarries import pane
   pane(f,0,.183,b+h/2,w,.045,h,shift=glass_shift,bed=.029)
   for i in range(1,4 if not bars else 7):
    (partial(sash,f) if f.lean and not bars else B)('iron' if bars else 'oak',w*(i/(7 if bars else 4)-.5),.089,b+h/2,.036,.062,h,.005)
   for i in (1,2):(partial(sash,f) if f.lean else B)('oak',0,.056,b+i*h/3,w,.086,.058,.006)
   if not f.lod:
    for s in [-1,1]:
     B('freestone',s*.486,-.128,b-.184,.142,.244,.26,.019)
     if timber:
      x=s*.964
      for j in (-1,0,1):B('cedar',x+j*.142,-.103,b+h/2,.14,.089,h,.009)
      for z in (b+.22,b+h-.22):B('oak',x,-.168,z,.46,.065,.105,.009)
      f.beam('oak',(x-.145*s,-.169,b+.26),(x+.145*s,-.169,b+h-.26),.078,.054,.007)
   B(wood,0,-.059,b-.079,w+.58,.504,.16,.012)
  for s in [-1,1]:
   count=1 if timber or f.lod else (5 if door else 3)
   for j in range(count):
    upright(f,wood,s*(w/2+.093),.009,b+h*(j+.5)/count,.193,.335,h/count-.006,.011)
  B(wood,0,-.053,top+.078,w+.51,.338,.159,.017,exposed=not timber)
  if not door and not timber:
   B('ivory',0,-.057,top+.196,w+.62,.40,.082,.009,drip=True,exposed=True)
   f.arch('freestone',0,-.039,top+.238,w*.57,.147,.143,9,.29)
   f.slab('ochre',archline(0,top+.238,w*.573,.29,'ochre',lean=f.lean) if not f.lod else [(w*.573*cos(t*pi/12),top+.238+.29*sin(t*pi/12)) for t in range(13)],-.01,.054)
 if timber:
  for x in (-1.476,1.476):
   B('oak',x,.008,1.65,.19,.248,3.26,.012)
   f.beam('oak',(x,-.026,2.48),(x*.503,-.026,3.222),.127,.14,.011)
  for z in ((3.18,) if door else (.121,3.18)):f.beam('oak',(-1.60,-.01,z),(1.60,-.01,z),.211,.248,.012)
  if not f.lod:
   for x in (-1.246,-.632,0,.632,1.246):B('oak',x,-.141,3.24,.132,.456,.205,.014)
 else:
  # It stands on the plinth's string course: carried down behind the plinth, its end shares the plinth's end plane and shows through at a house corner.
  foot=.42 if f.lean else .0175
  for x in (-1.49,1.49):upright(f,'freestone',x,.064,(foot+3.3025)/2,.218,.263,3.3025-foot,.009,exposed=True)
  joinery.course(f,m,cut=door)
 B(wood,0,-.021,3.328,3.2,.381,.144,.016,exposed=not timber)
 f.socket('left',-1.6,0,0);f.socket('right',1.6,0,0)
 if f.around:f.lean=False
def order(f,h=3.4,m='ivory',drums=0):
 B=f.box
 B('freestone',0,0,.132,.74,.74,.264,.018,True)
 z=h-.42
 f.turn(m,0,0,[(.228,.341),(.298,.34),(.321,.294),(.363,.282),(.392,.317),(.46,.313),(.513,.257),(.59,.25),(h*.48,.24),(z-.139,.202),(z-.109,.24),(z-.069,.24),(z-.048,.21),(z,.21),(z+.166,.32),(z+.21,.32)],16)
 B(m,0,0,h-.109,.719,.719,.218,.018)
 f.hit(0,0,h/2,.53,.53,h)
 if not f.lod:
  # With drums, the reeds stop either side of each bed joint and a dark line of mortar shows between.
  cut=np.linspace(.57,z-.148,(drums or 1)+1);wide=lambda q:-.245+.049*(q-.57)/(z-.718)
  for lo,hi in zip(cut,cut[1:]):
   lo+=.007*(lo>.58);hi-=.007*(hi<z-.15)
   for i in range(12):
    with f.at(a=i*tau/12):f.beam(m,(0,wide(lo),lo),(0,wide(hi),hi),.032,rounds=5)
  for q in cut[1:-1]:
   r=-wide(q)+.004;f.loft('shadow',[[(r*cos(t),r*sin(t),q+e) for t in np.arange(16)*tau/16] for e in(-.004,.004)])
def fluted_order(f,h,m='ivory',flutes=12):
 """Carve the channels into a shaft with solid bearing ends and a shallow entasis."""
 if not 2.18<h<9 or not 8<=flutes<=18:raise ValueError('Adjust shaft section')
 if f.lod:return order(f,h,m)
 z=h-.42
 f.box('freestone',0,0,.132,.74,.74,.264,.018,True)
 f.box(m,0,0,h-.109,.719,.719,.218,.014)
 f.hit(0,0,h/2,.53,.53,h)
 # Turned foot and neck remain uncut. The flute fades to a scallop
 # above the bottom collar and below the annulet. No buried rods.
 f.turn(m,0,0,[(.228,.341),(.298,.34),(.321,.294),(.363,.282),(.392,.317),(.46,.313),(.513,.258)],32)
 f.turn(m,0,0,[(z-.139,.202),(z-.109,.24),(z-.069,.24),(z-.048,.21),(z,.21),(z+.166,.32),(z+.21,.32)],32)
 start,end=.508,z-.133
 length=end-start
 levels=[(0,0),(.045,0),(.061,.52),(.096,1)]
 levels+=[(.096+(length-.192)*t,1) for t in np.linspace(0,1,ceil((length-.192)/.308)+1)[1:-1]]
 levels+=[(length-.096,1),(length-.061,.55),(length-.045,0),(length,0)]
 prev=None
 profile=[(0,0),(.109,.015),(.205,.47),(.35,.86),(.503,1),(.677,.823),(.79,.461),(.89,.007)]
 if f.profile=='game':
  # The channel is 16 mm deep: its two arrises and its bed catch the light, the curve between is the normal map's.
  profile=[(0,0),(.27,.68),(.62,.95)]
  levels=[(0,0),(.045,0),(.096,1),(length*.5,1),(length-.096,1),(length-.045,0),(length,0)]
 for d,weight in levels:
  t=d/length
  r=.256-.055*t+.0093*sin(t*pi)
  ring=[]
  for j in range(flutes):
   for u,groove in profile:
    a=tau*(j+u)/flutes
    recess=.0158*weight*groove*(1+.058*sin(11*j+3*d)+.027*cos(31*d+a))
    R=r-recess+.00083*cos(3*a+2*t)+.00054*sin(7*a+5*t)
    ring.append((R*cos(a),R*sin(a),start+d))
  if prev:
   for i in range(len(ring)):
    s=(i-1)*tau*.226/len(ring)
    u=i*tau*.226/len(ring)
    f.face(m,[prev[i-1],prev[i],ring[i],ring[i-1]],uv=[(s,prev[0][2]),(u,prev[0][2]),(u,start+d),(s,start+d)])
  prev=ring

def gallery_order(f):
 # The handrail returns against the dado, below the torus of the shaft.
 # A deep weathered foot takes the start of every sweep.
 B=f.box
 B('patina',0,0,.114,.74,.74,.228,.021,True)
 B('freestone',0,0,.558,.609,.609,.687,.018,True)
 B('patina',0,0,.886,.647,.647,.087,.011)
 B('freestone',0,0,.982,.719,.719,.142,.017,True)
 f.turn('freestone',0,0,[(1.026,.307),(1.082,.304),(1.103,.261),(1.119,.28),(1.157,.279),(1.183,.241),
      (1.315,.237),(1.928,.203),(1.94,.224),(1.975,.235),(1.994,.209),(2.044,.212),
      (2.146,.235),(2.278,.291),(2.335,.307),(2.376,.311)],16)
 f.hit(0,0,1.72,.487,.487,1.421)
 B('ivory',0,0,2.376,.653,.653,.096,.013)
 B('patina',0,0,2.445,.743,.743,.094,.016)
 if f.lod:return
 # Alternate long and short marsh-leaf tongues. The ribs open into the
 # necking below the abacus, turning out over the hollow of the bell.
 for j in range(12):
  with f.at(a=j*tau/12):
   short=(j%3)==1
   levels=[(2.002,.199,.022,.023),(2.085,.214,.042,.032),(2.158,.237,.053,.045),
           (2.233,.265,.063,.049),(2.284,.28,.042,.074),(2.254,.315,.006,.052)]
   strips=[]
   for z,r,w,h in levels:
    if short:z=2+(z-2)*.782;r=.2+(r-.2)*.75
    strips.append([(a*w,-r-h*b,z) for a,b in [(-1,0),(-.74,.65),(-.34,.34),(0,1),(.34,.34),(.74,.65),(1,0)]])
   for lo,hi in zip(strips,strips[1:]):
    for i in range(len(lo)-1):f.face('freestone',[lo[i],lo[i+1],hi[i+1],hi[i]])
   f.face('freestone',strips[-1][::-1])
 # Closed volute eyes on the four projecting shoulders.
 for j in range(4):
  with f.at(a=(j+.5)*pi/2):
   f.beam('patina',(0,-.253,2.19),(0,-.364,2.344),.126,.141,.012)
   with f.at(0,-.358,2.281,axes=np.array([[0,0,1],[1,0,0],[0,1,0]])):
    f.turn('freestone',0,0,[(-.089,.04),(-.072,.077),(.072,.077),(.089,.04)] if f.lean else [(-.091,.035),(-.081,.043),(-.076,.069),(-.059,.078),(.059,.078),(.076,.069),(.081,.043),(.091,.035)],10)

def loggia(f):
 # Self-supporting exposed ring. Bond the brick spandrel to a recessed
 # continuous mortar bed so no daylight escapes between the voussoirs.
 from shopfloor import bloom
 gallery_order(f)
 z=2.48;rise=.549;r=1.333;t=.256
 for side in [-1,1]:
  for i in range(12):
   def pt(j):
    a=pi*j/24
    return 1.6+side*(r+t-.014)*cos(a),z+(rise+t-.018)*sin(a)
   x,u=pt(i);y,v=pt(i+1)
   if not i:x=1.6+side*1.6
   f.slab('brick',[(x,u),(x,3.437),(y,3.437),(y,v)][::side],0,.399)
  if not f.lod and not f.lean:          # behind the arch's own ring
   for j in range(12):
    def cut(i,w):return 1.6+side*(r+w)*cos(i*pi/24),z+(rise+w)*sin(i*pi/24)
    f.slab('patina',[cut(j,.007),cut(j,.242),cut(j+1,.242),cut(j+1,.007)][::side],0,.414)
 f.arch('freestone',1.6,0,z,r,t,.523,15,rise)
 f.box('brick',1.6,0,3.469,3.2,.414,.139,.009)
 # Project the key beyond the arch face. Raised palms are visible on both
 # sides, including the walker's side in the shade of the gallery.
 f.slab('patina',[(1.48,3.002),(1.72,3.002),(1.795,3.364),(1.405,3.364)],0,.622)
 for j in (0,pi):
  with f.at(1.6,0,0,j):bloom(f,0,-.307,3.04,.285,.279,'freestone')
 # Dressed beds for wall lamp backplates, centred on the supporting shafts.
 for side in [-1,1]:
  f.box('brick',0,side*.226,2.938,.284,.124,.943,.01)
  f.box('patina',0,side*.246,2.566,.38,.132,.165,.017)

def rail(f):
 B=f.box
 B('freestone',0,0,.094,3.2,.41,.188,.015)
 # Keep the coping weather joint closed across local end wear.
 B('ivory',0,0,.966,3.203,.382,.162,.016)
 for i in range(8):
  if f.lean:post(f,'freestone',(i-3.5)*.399,0,[(.181,.117),(.487,.068),(.715,.121),(.892,.098)],6);continue
  f.turn('freestone',(i-3.5)*.399,0, [(.181,.113),(.28,.106),(.487,.068),(.715,.121),(.815,.095),(.892,.105)],8)
 f.hit(0,0,.51,3.2,.34,1.02)
def flue(f):
 for z,h,w,m in [(1.56,3.12,.737,'brick'),(2.815,.116,.877,'freestone'),(3.06,.18,.974,'freestone'),(3.206,.127,.73,'basalt')]:
  f.box(m,0,0,z,w,w*.8,h,.012)
 from fired_stock import flue as pot
 for x in [-.177,.177]:pot(f,x,0,3.22)

def library(lib):
 for style in ['brick','plaster','ashlar','ochre']:
  for opening in ('light','entry','solid'):
   lib[style+opening]=lambda f,m=style,k=opening:bay(f,m,k)
 for m in ['plaster','ochre','brick']:
  lib[m+'lightB']=lambda f,m=m:joinery.alternate(f,m)
 lib.update(Casement=joinery.casement,Grille=lambda f:bay(f,'ashlar','light',True),Leaf=leaf,Loggia=loggia,Order=partial(order,m='freestone',drums=4),Rail=rail,Chimney=flue)
 for w,d in [(3,1),(2,1),(2,2),(3,2),(3,3),(4,2),(4,3),(5,3),(7,3),(8,3),(11,3),(2,3),(2,4)]:
  def roof(f,w=w,d=d):
   with f.at(a=pi/2 if w<d else 0):hip(f,max(w,d)*3.2+1.04,min(w,d)*3.2+1.04,0,1.46*min(w,d),max(.17,3.2*abs(w-d)+1.22))
  lib[f'Hip{w}x{d}']=roof

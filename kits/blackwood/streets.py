from polish import archline, loop
from kit import *
import joinery
SPAN=3.2
RISE=3.4
def leaf(f):
 B=f.box
 B('oak',0,.045,1.14,1.48,.084,2.28,0,True)
 if f.lod:return
 for i in range(10):
  B('oak',(i-4.5)*.146,-.006,1.15,.142,.052,2.24,.005)
 for s in [-1,1]:
  for z in [.32,1.81]:
   B('iron',s*.415,-.051,z,.613,.042,.083,.007)
   for j in range(4):f.beam('bronze',(s*(.20+.147*j),-.07,z),(s*(.20+.147*j),-.088,z),.031,rounds=6)
  B('iron',s*.141,-.052,1.075,.127,.03,.259,.009)
  f.beam('bronze',(s*.141,-.072,1.114),(s*.141,-.152,1.114),.043,rounds=7)
  loop(f,'bronze',s*.141,-.143,1.053,.061,.0083,s*1.782)
def bay(f,m,kind='light',bars=False):
 B=f.box
 timber=m=='plaster';wood='oak' if timber else 'freestone'
 door=kind=='entry'
 w,h,b=(1.5,2.29,0) if door else (1.16,1.44,1.01)
 if kind=='solid':B(m,0,.19,1.7,3.2,.38,3.4,hit=True)
 else:
  for s in [-1,1]:B(m,s*(3.2+w)/4,.19,1.7,(3.2-w)/2,.38,3.4,hit=True)
  if b:B(m,0,.19,b/2,w,.38,b,hit=True)
  top=b+h
  B(m,0,.19,(3.4+top)/2,w,.38,3.4-top,hit=True)
  f.bedding(m,.174,w,top,b)
  if door:
   f.socket('load',0,.103,0)
   B('freestone',0,-.036,.002,1.86,.72,.07,.013)
   f.arch(wood,0,-.064,top,w/2,.176,.22,11,.486)
   joinery.capital(f,wood)
   f.slab('quarry',archline(0,top,w/2,.48,'quarry') if not f.lod else [(w/2*cos(t*pi/12),top+.48*sin(t*pi/12)) for t in range(13)],-.022,.076)

  else:
   f.socket('light',0,0,b)
   joinery.casing(f,w,b,h,timber,m=='brick')
   B('quarry',0,.183,b+h/2,w,.045,h)
   for i in range(1,4 if not bars else 7):
    B('iron' if bars else 'oak',w*(i/(7 if bars else 4)-.5),.089,b+h/2,.036,.062,h,.005)
   for i in (1,2):B('oak',0,.056,b+i*h/3,w,.086,.058,.006)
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
    B(wood,s*(w/2+.093),.009,b+h*(j+.5)/count,.193,.335,h/count-.006,.011)
  B(wood,0,-.053,top+.078,w+.51,.338,.159,.017)
  if not door and not timber:
   B('ivory',0,-.057,top+.196,w+.62,.40,.082,.009)
   f.arch('freestone',0,-.039,top+.238,w*.57,.147,.143,9,.29)
   f.slab('ochre',archline(0,top+.238,w*.573,.29,'ochre') if not f.lod else [(w*.573*cos(t*pi/12),top+.238+.29*sin(t*pi/12)) for t in range(13)],-.01,.054)
 if timber:
  for x in (-1.476,1.476):
   B('oak',x,.008,1.65,.19,.248,3.26,.012)
   f.beam('oak',(x,-.026,2.48),(x*.503,-.026,3.222),.127,.14,.011)
  for z in ((3.18,) if door else (.121,3.18)):f.beam('oak',(-1.60,-.01,z),(1.60,-.01,z),.211,.248,.012)
  if not f.lod:
   for x in (-1.246,-.632,0,.632,1.246):B('oak',x,-.141,3.24,.132,.456,.205,.014)
 else:
  for x in (-1.49,1.49):B('freestone',x,.064,1.66,.218,.263,3.285,.009)
  joinery.course(f,m,cut=door)
 B(wood,0,-.021,3.328,3.2,.381,.144,.016)
 f.socket('left',-1.6,0,0);f.socket('right',1.6,0,0)
def order(f,h=3.4,m='ivory'):
 B=f.box
 B('freestone',0,0,.132,.74,.74,.264,.018,True)
 z=h-.42
 f.turn(m,0,0,[(.228,.341),(.298,.34),(.321,.294),(.363,.282),(.392,.317),(.46,.313),(.513,.257),(.59,.25),(h*.48,.24),(z-.139,.202),(z-.109,.24),(z-.069,.24),(z-.048,.21),(z,.21),(z+.166,.32),(z+.21,.32)],16)
 B(m,0,0,h-.109,.719,.719,.218,.018)
 f.hit(0,0,h/2,.53,.53,h)
 if not f.lod:
  for i in range(12):
   with f.at(a=i*tau/12):f.beam(m,(0,-.245,.57),(0,-.196,z-.148),.032,rounds=5)
def loggia(f):
 # Bed the arch on the abacus. Recess the spandrels behind its outer ring.
 order(f,2.687)
 for s in (-1,1):
  for i in range(6):
   def pt(v):
    a=v*pi/12
    return 1.6+s*1.60*cos(a),2.676+.774*sin(a)
   x,z=pt(i);u,v=pt(i+1)
   if z>=3.339:break
   if v>3.339:u=x+(u-x)*(3.339-z)/(v-z);v=3.339
   f.slab('ivory',[(x,z),(x,3.354),(u,3.354),(u,v)][::s],0,.348)
 f.arch('freestone',1.6,0,2.676,1.333,.258,.486,15,.532)
 f.box('ivory',1.6,0,3.418,3.2,.615,.211,.014)
def rail(f):
 B=f.box
 B('freestone',0,0,.094,3.2,.41,.188,.015)
 B('ivory',0,0,.966,3.2,.382,.162,.016)
 for i in range(8):
  f.turn('freestone',(i-3.5)*.399,0,[(.181,.113),(.28,.106),(.487,.068),(.715,.121),(.815,.095),(.892,.105)],8)
 f.hit(0,0,.51,3.2,.34,1.02)
def flue(f):
 for z,h,w,m in [(1.56,3.12,.737,'brick'),(2.815,.116,.877,'freestone'),(3.06,.18,.974,'freestone'),(3.206,.127,.73,'basalt')]:
  f.box(m,0,0,z,w,w*.8,h,.012)
 for x in [-.177,.177]:f.turn('clay',x,0,[(3.22,.145),(3.69,.116),(3.71,.15),(3.79,.149)],9)

def library(lib):
 for style in ['brick','plaster','ashlar','ochre']:
  for opening in ('light','entry','solid'):
   lib[style+opening]=lambda f,m=style,k=opening:bay(f,m,k)
 for m in ['plaster','ochre','brick']:
  lib[m+'lightB']=lambda f,m=m:joinery.alternate(f,m)
 lib.update(Casement=joinery.casement,Grille=lambda f:bay(f,'ashlar','light',True),Leaf=leaf,Loggia=loggia,Order=order,Rail=rail,Chimney=flue)
 for w,d in [(3,1),(2,1),(2,2),(3,2),(3,3),(4,2),(4,3),(5,3),(7,3),(8,3),(11,3),(2,3),(2,4)]:
  def roof(f,w=w,d=d):
   with f.at(a=pi/2 if w<d else 0):hip(f,max(w,d)*3.2+1.04,min(w,d)*3.2+1.04,0,1.46*min(w,d),max(.17,3.2*abs(w-d)+1.22))
  lib[f'Hip{w}x{d}']=roof

"""Gable houses at the foot of the Imperial ruin. Pitch, plinth and frontage are independent."""
from estuary import *
import register
def fork(f):
 for s in [-1,1]:
  f.beam('drift',(-s*3.49,.122*s,1.629),(s*.631,.122*s,5.951),.294,rounds=9)
  f.beam('drift',(s*.531,.122*s,5.852),(s*.879,.122*s,6.341),.237,rounds=8)
  f.beam('drift',(s*.879,.122*s,6.341),(s*.974,.122*s,6.602),.159,rounds=7)
  if not f.lod:
   for i in range(3):
    f.beam('cord',(s*.284-.05*i,-.289,5.479),(s*-.287-.05*i,-.284,5.12),.041,rounds=5)
    f.beam('cord',(s*.274-.05*i,-.289,5.479),(s*.274-.05*i,.238,5.472),.041,rounds=5)
def porch(f):
 B=f.box
 for i in range(3):
  z=.18*(i+1)
  B('drift',0,-.991+.343*i,z-.088,2.34-i*.089,.357,.176,.021,True)
  f.beam('drift',(-1.119+i*.043,-1.134+i*.343,z-.072),(1.119-i*.043,-1.134+i*.343,z-.072),.141,rounds=10)
 for s in (-1,1):
  f.beam('drift',(s*.817,-1.126,-.066),(s*.817,-.132,.348),.176,.211,.014)
  f.beam('drift',(s*2.061,0,.005),(s*1.537,0,3.636),.334,rounds=10)
  f.hit(s*1.82,0,1.82,.451,.31,3.642)
  for h in (1.927,2.144,3.33):binding(f,s*(2.064-.144*h),0,h,.186,2)
  f.beam('drift',(s*1.682,.067,2.351),(s*1.019,.067,3.347),.177,.192,.014)
  for i in range(2):f.beam('drift',(s*(.85+i*.741),-.193,3.366),(s*(.85+i*.741),1.424,3.366),.195,.199,.012)
  for i in range(5):
   x=s*(.22+i*.334)
   f.beam('oak',(x,.025,3.439),(x,-.196,3.439),.049,rounds=6)
 B('drift',0,0,3.44,3.774,.263,.231,.012)
 f.slab('wicker',[(-1.86,3.35),(1.86,3.35),(0,5.448)],.184,.126)
 f.slab('lozenge',[(-1.56,3.496),(1.56,3.496),(1.002,4.051),(-1.002,4.051)],-.016,.11)
 f.slab('drift',[(0,4.031),(.443,4.438),(0,4.921),(-.443,4.438)],.039,.144)
 f.slab('lozenge',[(0,4.118),(.358,4.437),(0,4.814),(-.358,4.437)],-.061,.082)
 B('drift',0,-.032,4.077,2.679,.132,.092,.007)
 f.socket('tread',0,-1.141,0)
# Each bay runs 2.4 m along +Y. Width changes leave all entrance dimensions untouched.
def footing(f,L=2.4):
 B=f.box
 for s in (-1,1):
  B('drift',s*2.729,0,.32,.274,L,.269,.018)
  B('drift',s*1.292,0,.31,.195,L,.292,.011)
  if f.lod:B('patina',s*2.827,0,-.47,.44,L,1.45)
  else:
   for i in range(5):
    y=(i-2)*L/5
    f.turn('patina',s*2.816,y,[(-1.46,.393),(-.114,.326),(.137,.299),(.272,.237)],7,f.r.random())
    f.turn('patina',s*2.936,y+.166,[(-.143,.211),(.023,.235),(.173,.109)],6)
 B('drift',0,0,.396,5.912,L,.126)
 f.hit(0,0,.319,5.912,L,.442)
 if f.lod:B('drift',0,0,.484,5.888,L,.111)
 else:
  n=round(L/.24)
  for j in range(n):plank(f,(j+.5-n/2)*L/n,5.919,L/n,.54+f.r.uniform(-.005,.004))
def side(f,vent):
 B=f.box
 B('wicker',0,0,1.403,2.4,.174,1.892,hit=True)
 for z in [.596,1.413,2.173]:B('drift',0,-.083,z,2.397,.143,.127,.01)
 f.turn('drift',-1.102,-.058,[(.274,.14),(2.475,.122)],9)
 binding(f,-1.102,-.058,1.347,.157,3)
 if vent:
  B('shadow',0,-.131,1.754,1.024,.118,.617)
  for j in range(5):B('drift',.203*(j-2),-.201,1.733,.073,.087,.687,.009)
  B('drift',0,-.167,2.07,1.234,.224,.082,.012)
 else:
  f.beam('drift',(-1.11,-.136,.649),(1.079,-.136,2.193),.115,.13,.008)
def end(f,door=False):
 B=f.box
 for s in (-1,1):
  B('wicker',s*1.898,0,1.439,1.923,.19,1.903,hit=True)
  f.slab('wicker',[(0,2.228),(2.674*s,2.228),(0,5.277)][::s],0,.19)
  f.turn('drift',s*2.769,-.067,[(.24,.132),(2.212,.13)],8)
  B('drift',s*1.9,-.076,1.439,1.96,.139,.13,.013)
  B('drift',s*1.846,-.09,.625,2.082,.158,.156,.016)
  B('drift',s*.855,-.082,1.76,.209,.321,2.514,.012,True)
  binding(f,s*2.769,-.067,.803,.163)
  f.beam('drift',(s*.879,-.08,2.764),(s*1.41,-.08,3.27),.136,.139,.011)
  B('drift',s*1.738,-.139,2.283,2.006,.149,.146,.012)
 B('drift',0,-.135,2.919,2.134,.186,.171,.012)
 B('wicker',0,0,3.216,1.711,.191,.758,hit=True)
 if door:f.socket('load',0,-.081,.54)
 else:
  B('wicker',0,0,1.694,1.612,.186,2.313,hit=True)
  B('lozenge',0,-.133,2.261,1.518,.099,.458)
  for j in [-1,1]:f.beam('drift',(.801*j,-.179,.513),(-.801*j,-.179,2.908),.118)
 for i in range(11):
  x=(i-5)*.522
  f.turn('patina',x,0,[(-1.111,.351),(.095,.335),(.337,.238)],7,f.r.random())
 B('drift',0,0,.323,5.841,.264,.26,.015)
def cover(f):
 for s in (-1,1):
  for y in [-1.057,.18]:
   f.beam('drift',(0,y,5.383),(s*3.572,y,1.614),.247,rounds=9)
  for t in [.023,.267,.521,.817,.974]:
   x,z=3.576*t,5.512-3.737*t
   f.beam('drift',(s*x,-1.2,z),(s*x,1.2,z),.168,rounds=7)
  f.slab('rush',[(0,5.572),(3.742*s,1.649),(3.742*s,1.925),(0,5.925)][::s],0,2.4)
  if f.lod:continue
  for j in range(4):
   for i in range(13):
    y=-1.108+i*.184+f.r.uniform(-.02,.02)
    a=.918*j-.04;b=a+f.r.uniform(1.037,1.196);q=f.r.uniform(.111,.141)
    top=6.039-.048*j+f.r.uniform(-.048,.073)
    def xyz(t,u,w):return s*t,y+q*u,top-1.046*t+w
    p=[xyz(a,-.817,.01),xyz(b,-1,.158),xyz(b,1,.161),xyz(a,.912,.01)][::s]
    f.loft('rush',[[(x,u,z-.156) for x,u,z in p],p],(f.r.random(),f.r.random()))
    for u in [-.88,-.54,-.21,.12,.39,.72]:
     t=f.r.uniform(.051,.244)
     tri=[xyz(b-.096,u-.12,.175),xyz(b+t,u,.106),xyz(b-.056,u+.206,.174)]
     f.face('rush',tri);f.face('rush',tri[::-1])
 f.beam('drift',(0,-1.2,5.931),(0,1.2,5.931),.338,rounds=11)
 if not f.lod:
  for y in np.arange(-1.1,1.19,.599):f.beam('cord',(0,y,5.931),(0,y+.089,5.931),.386,rounds=10)
def wing(f):
 # no side wall in a porch bay
 footing(f,1.44)
 f.box('drift',0,-.651,.318,6.109,.268,.256,.011)
 for i in range(11):
  x=(i-5)*.533
  f.turn('patina',x,-.654,[(-.838,.333),(.083,.316),(.271,.217)],8,f.r.random())
def gable_infill(f):
 f.slab('wicker',[(-2.84,2.176),(2.84,2.176),(0,5.566)],.117,.151)
def scarf(f):
 # Timber back frame on its own posts, no load through the crumbling battlement.
 for s in (-1,1):
  f.turn('drift',s*2.64,.159,[(.13,.148),(2.796,.132)],9)
  f.beam('drift',(0,.137,5.478),(s*3.677,.137,1.726),.242,rounds=7)
  for y,t,m in [(.104,.233,'rush'),(.241,.162,'drift'),(.309,.116,'patina')]:
   f.beam(m,(0,y,5.893),(s*3.748,y,1.98),t,rounds=7)
  for t in (.19,.48,.76,.94):
   f.beam('cord',(s*t*3.75,-.084,5.96-t*3.929),(s*t*3.75,.338,5.916-t*3.92),.062,rounds=6)
def register_parts(lib):
 lib['HutStep']=lambda f:[f.box('drift',0,-.991+.343*i,.18*(i+1)-.088,2.34-i*.089,.357,.176,.021,True) for i in range(3)]
 lib['ReedAbutment']=scarf
 lib.update(ReedInfill=gable_infill,ReedFloor=footing,ReedSide=lambda f:side(f,False),ReedVent=lambda f:side(f,True),ReedFront=lambda f:end(f,True),ReedEnd=end,HutPorch=porch,PorchFloor=wing,ReedGable=cover,RidgeFork=fork)
def assemble(A,count=2,width=5.68,porched=True,vent=2,height=1.,abutting=False):
 assert count>=1 and 5.68<=width<=8.7 and .95<=height<=1.24
 w=width/5.68;front=-1.2*count;rear=-front
 for j in range(count):
  y=front+1.2+2.4*j
  A('ReedFloor',0,y,0,0,w)
  for s in [-1,1]:
   A('ReedVent' if vent and (j+(s==1))%vent==0 else 'ReedSide',s*width/2,y,0,s*pi/2,1,1,height)
 for y,b,k in [(front,0,'ReedFront'),(rear,pi,'ReedEnd')]:
  # Variable-width ends keep metric door frames via supplemental side stiles
  A(k,0,y)
  A('ReedInfill',0,y,0,b,w,1,height)
  if abs(width-5.68)>.001:
   for s in [-1,1]:A('ReedSide',s*(width+5.68)*.25,y,0,b,abs(width-5.68)/4.8,1,height)
 A('Leaf',0,front-.081,.54)
 length=2.4*count+(1.44 if porched else 0)
 start=front-(1.44 if porched else 0)
 if porched:
  A('PorchFloor',0,front-.72,0,0,w)
  A('HutPorch',0,start)
 else:A('HutStep',0,start)
 for j in range(count):A('ReedGable',0,front+1.2+2.4*j,0,0,w,1,height)
 A('ReedGable',0,(start+front-.72)/2,0,0,w,(front-start+.72)/2.4,height)
 if not abutting:
  A('ReedGable',0,rear+.36,0,0,w,.3,height)
  A('RidgeFork',0,rear+.72,5.697*height-5.328,pi)
 else:A('ReedAbutment',0,rear,0,0,w,1,height)
 A('RidgeFork',0,start-.72,5.697*height-5.328)
 return start,front,rear
def hamlet(lib,put,at,reserve,homes,rect):
 register_parts(lib)
 import reedcourt
 reedcourt.place(lib,at,reserve,homes,rect)

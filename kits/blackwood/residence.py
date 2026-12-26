"""Governor's Mansion. Metres from the centre of the long block, +Y inland.
The two north-facing passages in each wing are actual cuts through the
shared wall. All four working exterior leaves remain separate references.

Use register(lib, plan) and rooms(plan) with the same plan. The bay rows
start along the south elevation and turn through east, north and west.
W = rectangular, S = solid, P = paired arches, D = separate load door.
The two buried party elevations cede their bays to the wing through walls.
Reversing hand exchanges the staff roles, keeping the street layout fixed.
The upper councillor check denotes a seated marker. Test withdrawal to
y=1.51 ahead of all five dry envelopes when substituting Skyrim chairs.
"""
from fabric import *
from functools import partial
from copy import deepcopy
from tribunal import guard
import roomkit

PLAN=site_plan('residence.json')
P=3.2
Z=4.08
N=21
T=.277
A=T*(N-1)/2
F=9.622
H=2.4

def lattice(f,x,y,z,w,h,n):
 # Narrow bronze fretwork. Cut the runs back at their neighbouring stiles.
 for side in [-1,1]:
  for j in range(-n,n+1):
   m=w*j/n;u=max(-1,-1-2*m/w);v=min(1,1-2*m/w)
   if v>u:f.beam('bronze',(x+m+u*w*.5,y,z+side*u*h*.5),(x+m+v*w*.5,y,z+side*v*h*.5),.014)

def dado(f,w=3.18):
 # Local face towards -Y. Low wall grille and cusped oak panels.
 B=f.box
 for z,d,h in [(.104,.125,.208),(.242,.09,.079),(.853,.091,.068),(.934,.124,.115)]:
  B('oak',0,-.034,z,w,d,h,.008)
 B('oak',0,-.009,.54,w,.061,.779)
 if f.lod:return
 n=max(1,round(w/.625))
 for i in range(n):
  x=w*((i+.5)/n-.5);l=w/n
  B('cedar',x-l/2+.021,-.054,.542,.053,.066,.592)
  if n>3 and i==n//2:
   B('iron',x,-.068,.487,l-.146,.03,.323,.005)
   for k in (-1,1):B('bronze',x,-.088,.487+k*.171,l-.133,.039,.021)
   lattice(f,x,-.089,.487,l-.164,.306,5)
  else:
   for s in [-1,1]:
    pts=[(x+s*t*l,-.066,z) for t,z in [(.351,.26),(.351,.549),(.265,.69),(0,.823)]]
    for a,b in zip(pts,pts[1:]):f.beam('oak',a,b,.038,.043)
 B('cedar',w/2-.022,-.054,.543,.049,.066,.592)

def casement(f,mode):
 B=f.box
 def core(x,z,w,h):B('ochre',x,.194,z,w+.013,.368,h+.022,hit=True)
 door=mode=='D'
 paired=mode=='P'
 if mode=='S':core(0,Z/2,P,Z)
 else:
  r,b,t=(.704,0,2.688) if door else (1.075,.605,3.308) if paired else (.572,1.209,2.934)
  for s in [-1,1]:
   core(s*(1.6+r)/2,Z/2,1.6-r,Z)
   if not paired:
    B('freestone',s*(r+.091),.385,(b+t)/2,.183,.212,t-b+.08,.013)
    B('oak',s*(r-.017),.252,(b+t)/2,.084,.31,t-b+.043,.008)
    B('patina',s*(r+.101),.419,t-.081,.247,.235,.161,.011)
  core(0,(Z+t)/2,r*2,Z-t)
  if door:
   f.socket('load',0,.103,0,pi)
   B('patina',0,.205,.008,1.82,.542,.05,.006)
  else:
   core(0,b/2,r*2,b)
   f.socket('daylight',0,.619,(t+b)/2)
   B('quarry',0,.134,(t+b)/2,2*r+.069,.061,t-b+.049,hit=True)
   B('patina',0,.313,max(1.004,b)-.064,2*r+.515,.484,.131,.013)
   for u in ([-.55,.55] if paired else [0]):
    if paired:
     f.arch('patina',u,.336,2.606,.455,.134,.288,11,.644)
     for j in range(10):
      q,t1=pi*(j+1)/10,pi*j/10
      p=[(u+.548*cos(a),2.606+.733*sin(a)) for a in [q,t1]]
      f.slab('ochre',p+[(p[1][0],3.436),(p[0][0],3.436)],.251,.245)
    if not f.lod:
     for i in range(3):
      for j in range(4):
       x=u+(i-1)*.297
       for s in [-1,1]:f.beam('iron',(x-.149,.183,1.426+.423*j-.21*s),(x+.149,.183,1.426+.423*j+.21*s),.015,.018)
    B('iron',u,.211,(t+b)/2,.041,.084,t-b,.005)
    for z in (1.453,2.156,2.679):B('iron',u,.208,z,1.043,.067,.04)
   if paired:
    for i in (-1,0,1):B('patina',i*1.094,.317,1.794,.189,.292,1.68,.016)
  if not paired:
   B('patina',0,.409,t+.072,2*r+.544,.261,.169,.014)
   B('ivory',0,.452,t+.167,2*r+.641,.258,.054,.006)
 if door:
  for s in [-1,1]:
   with f.at(s*1.244,.402,0,pi):dado(f,.705)
 else:
  with f.at(0,.404,0,pi):dado(f)
 B('oak',0,.398,3.646,P,.232,.203,.012)
 B('cedar',0,.397,3.521,P,.278,.059,.008)

def drum(f):
 f.turn('patina',0,0,[(-.032,.302),(.095,.307),(.211,.273),(.267,.272),(.284,.236),(.314,.254),(.354,.247),(.382,.21)],12)
 for z in (.415,2.351):
  f.turn('bronze',0,0,[(z-.028,.214),(z-.015,.238),(z+.017,.238),(z+.032,.219)],12)
 f.turn('basalt',0,0,[(.339,.222),(.39,.228),(2.331,.208),(2.42,.221)],14)
 f.turn('freestone',0,0,[(2.394,.232),(2.435,.25),(2.473,.242),(2.511,.226),(2.602,.283),(2.627,.317),(2.678,.314),(2.697,.269),(2.731,.323),(2.811,.336)],12)
 f.box('patina',0,0,2.835,.551,.548,.085,.011)
 f.hit(0,0,1.482,.501,.501,3)

def span(f):
 for m,r,t,d in [('patina',1.384,.21,.407),('freestone',1.363,.051,.461)]:
  f.arch(m,0,0,2.785,r,t,d,15,.707)
 for j in range(12):
  p=[(1.603*cos(i*pi/12),2.792+.871*sin(i*pi/12)) for i in [j+1,j]]
  f.slab('freestone',p+[(p[1][0],3.782),(p[0][0],3.782)],0,.326)
 f.hit(0,0,3.374,P,.38,.821)
 if f.lod:return
 for s in [-1,1]:
  for i in [1,2,3]:
   f.beam('patina',(s*1.574,-.216,2.879),(s*(1.574-.166*i),-.231,3.672),.075,.071)

def screen(f,w=3.2,op=True,column=None):
 # Load-bearing oak screen with paired opposing aprons and a true cut arch.
 # Each apron ends against the jamb and the end post. None is laid on the side (-1, 1) where a round column stands in the wall.
 B=f.box
 r=1.103 if op else 0
 h=2.304
 for s in (-1,1):
  x=s*(w/2+r)/2
  B('oak',x,0,1.966,w/2-r,.244,3.964,hit=True)
  B('cedar',s*(w/2-.093),0,1.921,.178,.362,3.851,.017)
  for side in (-1,1):
   u,v=r+.172 if op else 0,w/2-.18
   if s!=column:
    with f.at(s*(u+v)/2,side*.129,0,pi if side>0 else 0):dado(f,v-u)
 if op:
  f.arch('patina',0,0,h,r,.179,.371,15,.716)
  for s in (-1,1):
   B('patina',s*(r+.081),0,h/2,.179,.364,h,.016)
   for z in (.162,2.29):B('freestone',s*(r+.081),0,z,.275,.437,.137,.012)
  for j in range(14):
   p=[(1.158*cos(pi*i/14),h+.787*sin(pi*i/14)) for i in [j+1,j]]
   f.slab('oak',p+[(p[1][0],3.957),(p[0][0],3.957)],0,.251)
  f.hit(0,0,3.337,2*r,.285,.931)
 for z in (3.113,3.667):B('cedar',0,0,z,w,.366,.125,.011)
 for side in (-1,1):
  for i in range(5):
   x=(i-2)*w/5;y=side*.152
   B('iron',x,side*.141,3.387,w/5-.084,.052,.445)
   for s in (-1,1):
    u=x+.247*s
    B('oak',u,y,3.316,.046,.058,.304)
    f.beam('oak',(u,y,3.44),(x,y,3.61),.052,.063)

def soffit(f):
 # Repeat the cornice module at 1.6 m centres and break at each stair void.
 B=f.box
 B('freestone',0,0,-.263,3.202,3.202,.128)
 for q in (-1.526,.073):
  B('oak',q,0,-.385,.151,P,.196,.011)
  B('oak',0,q,-.376,P,.146,.166,.008)
  if f.lod:continue
  for r in (-1.526,.073):
   f.turn('iron',q,r,[(-.511,.138),(-.459,.18)],10)
   f.turn('bronze',q,r,[(-.566,.026),(-.534,.078),(-.47,.121)],8)
   for i in range(8):
    with f.at(q,r,0,i*pi/4):
     f.face('bronze',[(0,0,-.527),(-.047,.13,-.537),(0,.215,-.495),(.047,.13,-.537)])

def bowl(f):
 f.turn('amber',0,0,[(-.372,.102),(-.31,.203),(-.144,.33),(-.086,.337)],14)
 f.turn('bronze',0,0,[(-.471,.017),(-.403,.063),(-.378,.052),(-.332,.193),(-.288,.238)],12)
 f.turn('bronze',0,0,[(-.105,.37),(-.079,.396),(-.03,.389),(-.012,.352)],14)
 f.turn('bronze',0,0,[(.337,.071),(.419,.163),(.488,.124),(.655,.056)],9)
 for j in range(12):
  with f.at(a=j*pi/6):
   if j%4==0:f.beam('bronze',(.349,0,-.05),(0,0,.399),.026,rounds=6)
   f.beam('bronze',(.209,0,-.303),(.307,0,-.211),.033)
   for s in [-1,1]:f.beam('bronze',(.307,0,-.223),(.352,s*.096,-.066),.03)
   if not f.lod:
    for s in [-1,1]:
     f.beam('bronze',(.264,0,-.294),(.354,s*.088,-.174),.025)
     f.beam('bronze',(.354,s*.088,-.174),(.378,0,-.054),.023)
 f.turn('iron',0,0,[(-.442,.041),(-.335,.197),(-.304,.231)],10)
 f.turn('bronze',0,0,[(-.517,.031),(-.472,.069),(-.439,.053),(-.41,.099)],9)
 f.socket('light',0,0,-.476)

def relief(f):
 # A rising heron, a wing of overlapping lost-wax feathers and a folded bill.
 B=f.box
 B('patina',0,0,1.786,1.742,.124,1.479,.024)
 f.slab('patina',[(.866*cos(j*pi/18),2.51+.711*sin(j*pi/18)) for j in range(19)],0,.119)
 f.arch('freestone',0,0,2.51,.811,.104,.181,15,.631)
 for s in [-1,1]:
  B('freestone',s*.863,-.047,1.872,.108,.128,1.439,.012)
  f.beam('bronze',(s*1.218-.297,-.074,3.182),(s*1.218+.297,-.074,3.182),.045,rounds=6)
  # Patinated linen laid over a projecting timber batten.
  x=s*1.218
  for j in range(8):
   p=[]
   for k in (j,j+1):
    u=(k-4)*.053;p.append((x+u,-.086+.014*sin(k*2.56),1.347-.831*abs(u)))
   top=[(u,v-.019,3.185) for u,v,w in p]
   q=p+top[::-1]
   f.sheet('glaze',q)
  for j in range(-2,3):
   f.beam('bronze',(x,-.124,1.577),(x+j*.079,-.126,2.576-.154*abs(j)),.019)
 B('freestone',0,-.041,1.108,1.954,.19,.165,.013)
 heron(f)

def limb(f,m,path,sides=12,flat=1.):
 """A rounded form along a line in the plaque: path is (x, y, z, half width, half depth), y falling toward the viewer."""
 from scipy.interpolate import CubicSpline
 p=np.asarray(path,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,[0,2]],axis=0).T))]
 n=max(3,round(t[-1]/(.09 if f.lod else .032)));c=CubicSpline(t,p) if len(p)>2 else (lambda s,d=0:np.outer(1-s/t[-1],p[0])+np.outer(s/t[-1],p[1]) if not d else np.tile((p[1]-p[0])/t[-1],(len(s),1)))
 s=np.linspace(0,t[-1],n+1);q=c(s);d=c(s,1);sides=6 if f.lod else sides;rings=[]
 for (x,y,z,w,h),(u,_,v,*_) in zip(q,d):
  k=hypot(u,v) or 1.;w,h=max(w,.002),max(h,.002)
  rings.append([(x-v/k*w*cos(a),y-h*sin(a),z+u/k*w*cos(a)) for a in (tau*(i+.5)/sides for i in range(sides))])
 f.loft(m,rings)
def feather(f,x,y,z,length,width,turn,m='bronze'):
 """One lost-wax feather: a flat blade with a raised quill, pointed at its tip."""
 c,s=cos(turn),sin(turn);at=lambda t:(x+c*length*t,y,z+s*length*t)
 limb(f,m,[(*at(0),width*.45,.012),(*at(.35),width*.55,.015),(*at(.8),width*.45,.013),(*at(1),width*.06,.006)],8)
 if not f.lod:limb(f,'bronze',[(*np.add(at(.04),(0,-.012,0)),.004,.006),(*np.add(at(.94),(0,-.01,0)),.002,.004)],6)
def heron(f):
 """A heron standing in reeds, in half relief: the first thing a visitor to the hall sees. Local x across, z up, front at -y."""
 Y=-.062
 # Water it stands in, and the bed it stands on.
 for z,w in ((1.215,.74),(1.262,.6),(1.306,.66)):
  limb(f,'patina',[(-w+.06*i*w*2.2,Y-.004,z+.009*sin(i*1.9+z*40),.007,.014) for i in range(16)],6)
 # Legs come out of the thigh, bend back at the joint and end in spread toes.
 for hip,knee,foot,y in (((-.03,1.80),(-.085,1.52),(-.035,1.235),Y-.035),((.085,1.82),(.10,1.53),(.155,1.235),Y-.06)):
  limb(f,'bronze',[(hip[0]-.012,y-.012,hip[1]+.12,.075,.05),(hip[0],y,hip[1],.042,.036),(hip[0]*.6+knee[0]*.4,y,hip[1]*.6+knee[1]*.4,.017,.018),(knee[0],y,knee[1],.014,.016)])
  limb(f,'bronze',[(knee[0],y,knee[1]+.02,.014,.017),(knee[0],y,knee[1],.021,.022),(knee[0]*.5+foot[0]*.5,y,knee[1]*.5+foot[1]*.5,.0115,.015),(foot[0],y,foot[1]+.01,.014,.017)],10)
  for dx,dz in ((.135,-.022),(.10,.018),(-.085,-.008)):limb(f,'bronze',[(foot[0],y,foot[1]+.012,.012,.014),(foot[0]+dx*.6,y,foot[1]+dz*.4+.008,.009,.011),(foot[0]+dx,y,foot[1]+dz,.003,.006)],8)
 # One body from the tail to the breast, running up into the neck without a seam.
 limb(f,'bronze',[(-.47,Y-.012,1.78,.03,.022),(-.33,Y-.03,1.86,.105,.06),(-.12,Y-.045,1.955,.175,.105),(.08,Y-.05,2.05,.172,.112),(.205,Y-.05,2.15,.118,.09),
                  (.255,Y-.05,2.255,.071,.066),(.232,Y-.052,2.36,.051,.052),(.176,Y-.054,2.455,.043,.046),(.172,Y-.056,2.555,.039,.043),(.232,Y-.058,2.63,.041,.045),(.30,Y-.06,2.648,.052,.05),(.365,Y-.06,2.632,.035,.036)],18)
 # Bill: two blades meeting on one line, and the eye with its lid.
 limb(f,'freestone',[(.345,Y-.062,2.641,.026,.028),(.5,Y-.062,2.612,.014,.017),(.665,Y-.062,2.577,.003,.006)],8)
 limb(f,'freestone',[(.345,Y-.056,2.616,.019,.024),(.49,Y-.056,2.592,.009,.014),(.64,Y-.058,2.57,.003,.005)],8)
 f.beam('iron',(.312,Y-.095,2.66),(.312,Y-.116,2.66),.021,rounds=8)
 limb(f,'bronze',[(.27,Y-.098,2.673,.004,.01),(.318,Y-.11,2.68,.007,.011),(.362,Y-.09,2.664,.003,.007)],6)
 # Crest plumes behind the head, breast plumes hanging from the bend of the neck.
 for dx,dz,l in ((-.02,.0,.30),(-.005,-.018,.24)):limb(f,'bronze',[(.285+dx,Y-.055,2.688+dz,.012,.014),(.17+dx,Y-.05,2.698+dz,.009,.012),(.285+dx-l,Y-.04,2.63+dz,.002,.005)],6)
 for i in range(5):limb(f,'bronze',[(.262-.018*i,Y-.115+.004*i,2.19-.012*i,.011,.012),(.283-.021*i,Y-.115+.004*i,2.09-.01*i,.009,.012),(.262-.02*i,Y-.085,1.985-.004*i,.002,.005)],6)
 # The folded wing in its three rows, lowest first: long quills past the tail, then the seconds, then the scaled shoulder.
 for i in range(7):feather(f,-.05-.018*i,Y-.105-.004*i,1.862+.026*i,.50-.034*abs(i-2),.062,pi+.42-.052*i)
 for i in range(8):feather(f,.055-.022*i,Y-.135-.003*i,1.90+.028*i,.31,.066,pi+.52-.05*i)
 for row in range(4):
  for i in range(7-row):feather(f,.135-.052*row-.012*i,Y-.152-.004*row,1.945+.034*i+.012*row,.125,.05,pi+.58-.04*i)
 limb(f,'bronze',[(.02,Y-.13,2.19,.02,.02),(.12,Y-.145,2.155,.031,.03),(.175,Y-.14,2.06,.028,.028),(.14,Y-.125,1.95,.012,.014)],10)
 # Reeds and a bulrush either side, bent the way the wind goes.
 for x,h,lean,head in ((-.70,.98,.05,1),(-.61,.72,.09,0),(-.54,.86,.02,0),(-.77,.55,-.02,0),(.49,.62,.07,0),(.58,.93,.05,1),(.67,.74,.10,0),(.75,.5,.03,0)):
  limb(f,'bronze',[(x,Y-.008,1.2,.012,.014),(x+lean*.3,Y-.012,1.2+h*.5,.0095,.013),(x+lean,Y-.01,1.2+h,.004,.007)],6)
  if head:limb(f,'iron',[(x+lean*.72,Y-.012,1.2+h*.78,.008,.01),(x+lean*.78,Y-.016,1.2+h*.82,.023,.024),(x+lean*.93,Y-.016,1.2+h*.93,.022,.023),(x+lean*.98,Y-.012,1.2+h*.965,.006,.008)],8)
  else:limb(f,'bronze',[(x+lean*.2,Y-.012,1.2+h*.35,.006,.008),(x+lean*.2+.07,Y-.014,1.2+h*.62,.014,.009),(x+lean*.2+.17,Y-.008,1.2+h*.66,.002,.004)],6)

def rose(f):
 # Radial stonework slightly proud of the tile bed. Alternating halves
 # of each point follow the grain of the cut metal.
 for i in range(64):
  a,b=tau*i/64,tau*(i+1)/64
  for u,v,m in [(0,1.481,'freestone'),(1.483,1.562,'basalt'),(1.565,1.742,'ivory')]:
   f.face(m,[(r*cos(t),r*sin(t),.019) for r,t in [(u,a),(v,a),(v,b),(u,b)]])
  f.face('freestone',[(1.742*cos(t),1.742*sin(t),z) for t,z in [(a,.004),(b,.004),(b,.019),(a,.019)]])
 for j in range(8):
  with f.at(a=j*pi/4):
   for k in [-1,1]:
    f.face('bronze' if k<0 else 'smoked',[(0,0,.026),(1.528,0,.026),(.463,k*.192,.026)][::k])
 f.turn('bronze',0,0,[(.019,.203),(.03,.173)],16)

def chase(f):
 B=f.box
 B('brick',0,0,2.038,.816,.879,4.111,hit=True)
 for a in [0,pi/2,pi,-pi/2]:
  with f.at(a=a):
   B('patina',0,-.398,.541,.918,.168,1.09,.014)
   B('iron',0,-.497,.491,.595,.069,.563,.011)
   if not f.lod:lattice(f,0,-.541,.491,.526,.504,6)
   B('oak',0,-.44,1.13,1.031,.232,.139,.014)
   B('patina',0,-.412,3.445,.996,.184,.217,.018)

def stair(f):
 # Full treads overlap the landing and nosings. The balustrade on the
 # upper floor closes the far end independently of the raking handrails.
 B=f.box
 for j in range(N-1):
  y=-A+T*(j+.5);z=(j+1)*Z/N
  B('ashlar',0,y,z/2-.04,H+.015,T+.006,z-.071)
  B('patina',0,y,z-.049,H+.025,T+.034,.105,.008)
  B('ivory',0,y-T*.51,z-.041,H+.025,.042,.054,.006)
  f.hit(0,y,z/2-.009,H,T+.031,z+.018)
  for s in (-1,1):
   if j%2==1:B('oak',s*1.146,y,z+.426,.121,.132,.947,.01)
 for s in [-1,1]:
  x=s*1.156
  for v,m,w in [(.036,'patina',.14),(.891,'oak',.132)]:
   f.beam(m,(x,-A+.384,v+.366),(x,A,v+Z-.087),w,w,.011)
  with f.at(s*1.228,.385,Z,pi/2):guard(f,2*A-.712)
  f.hit(s*1.167,.185,2.052,.135,2*A-.37,4.174)
 with f.at(0,-A+.763,Z):guard(f,2.511)

def stone(f):
 # Four slates to a bay, varying the honed field under the cream crossing.
 for i in range(4):
  for j in range(4):
   f.box('basalt',(i-1.5)*.8,(j-1.5)*.8,-.05,.79,.79,.11,.012)

def framework(f,p):
 B=f.box
 def lid(x,y,w,l,z):
  B('flags',x,y,z-.109,w+.015,l+.013,.219,hit=True,exposed=z<2*Z)
 def patch(x1,x2,y1,y2,z):lid((x1+x2)/2,(y1+y2)/2,x2-x1,y2-y1,z)
 for z in [0,Z,2*Z]:
  lid(0,0,35.182,9.584,z)
  for s in (-1,1):
   if z!=Z:lid(12.8*s,-9.6,9.581,9.597,z)
   else:
    for l,r in [(8,F-H/2),(F+H/2,17.6)]:
     lid((l+r)/2*s,-9.6,r-l,9.598,z)
    a,b=sorted((s*(F-H/2),s*(F+H/2)))
    patch(a,b,-14.386,-9.397-A+.765,z)
    patch(a,b,-9.397+A,-4.8,z)
    B('patina',s*F,-9.397+A+.118,z-.064,H+.071,.267,.126,.01)
 if p['hand'] not in (-1,1):raise ValueError('invalid desk hand')
 f.socket('arrival',0,-3.555,.04,0)
 for name,pt in p['checks'].items():f.socket('station-'+name,*pt)
 for name,(x,y,z,w,l,h) in p['objects'].items():
  f.socket('object-'+name,x,y,z)
  for k,j in [('min',-1),('max',1)]:f.socket(name+'-'+k,x+j*w/2,y+j*l/2,z+(j+1)*h/2)
 # Insert floor marquetry between courses instead of a loose carpet.
 for z in [0,Z]:
  for x in (0,-7.111,7.111):
   B('freestone',x,0,z-.011,.442 if not x else .286,8.615,.049,.005)
  for s in [-1,1]:
   for y in (0,-3.26,3.26):
    B('freestone',s*3.663,y,z-.012,6.914,.418 if not y else .25,.051,.005)

def layout(p):
 lamps=[]
 parts=[['Casement',x,y+.103,Z,pi] for x,y in [(0,-4.8),(-12.8,-14.4),(12.8,-14.4)]]
 def put(k,x,y,z,a=0):parts.append(['Council'+k,x,y,z,a])
 def glow(x,y,z,w,size=.34):
  lamps.append(dict(position=[x,y,z],color=[1,.665,.39],watts=w,size=size))
 def bowl(x,y,z,power):
  put('Bowl',x,y,z+3.146)
  glow(x,y,z+2.594,power)
 # Row order follows district.house, clockwise from south looking in.
 for level in range(2):
  z=level*Z
  for s in [0,-1,1]:
   walls=p['wing' if s else 'mansion'][level]
   cx,cy=12.8*s,-9.6 if s else 0
   n=3 if s else 11
   if [len(v) for v in walls]!=[n,3,n,3]:raise ValueError('wall schedule does not match the mansion')
   for side,run in enumerate(walls):
    a=side*pi/2
    for j,mode in enumerate(run):
     if s and side==2 or not s and side==0 and abs(j-5)>2:continue
     u,v=around(P*(j-(len(run)-1)/2),-4.8 if side%2==0 else -n*1.6,a)
     x,y=cx+u,cy+v
     put('Wall'+mode,x,y,z,a)
     if mode in 'WP':
      pair=mode=='P'
      for d,e,direction in [(.301,29,-1),(.572,(145 if side==0 else 49)*(1.91 if pair else 1),1)]:
       lamps.append(dict(position=[x-d*sin(a),y+d*cos(a),z+2.083],
        color=[.847,.949,1] if side!=0 else [1,.945,.796],watts=e,size=1.516 if pair else 1.003,
        sizeY=1.52,direction=[-direction*sin(a),direction*cos(a),-.576 if direction==1 else 0]))
   for i in range(n):
    for j in range(-1,2):
     x,y=cx+(i-(n-1)/2)*P,cy+P*j
     if not (level==0 and s and abs(abs(x)-9.6)<.02):put('Soffit',x,y,z+Z)
     if not s and abs(x)<7:put('Stone',x,y,z)
  put('Rose',0,0,z)
  if level==0:put('Heron',0,4.371,z)
  else:put('Heron',-6.4,4.371,z)
  for x in (-4.8,0,4.8):bowl(x,.083,z,91)
  for s in (-1,1):
   # Small lateral aisles behind the orders. The wing joint is internal.
   for x in (-8,-4.8,-1.6,1.6,4.8,8):put('Drum',x,3.839*s,z)
   for i in range(-2,3):put('Span',i*P,3.839*s,z,pi if s<0 else 0)
   for j in (-1,1):put('Double',8*s,j*2.224,z,j*pi/2)      # its +x end is the one the last column stands in
   for x in (9.6,12.8,16):put('Through' if x!=12.8 else 'Blind',s*x,-4.8,z)
   put('Flue',s*9.74,-.02,z)
   put('Flue',s*13.124,-7.124,z)
   # Clerks and delegates pass a central screen around their warming chase.
   for x in [12.8,16]:put('Through',s*x,.218,z)
   for x,y,q in [(13.42,2.21,83),(13.42,-2.18,73),(14.33,-9.61,125),(12.8,-12.8,61)]:bowl(s*x,y,z,q)
   if level==0:
    put('Stair',s*F,-9.397,0)
    glow(F*s,-8.48,5.912,59)
 return parts,lamps

def routes():
 lines={'petition':[[0,-3.555,0],[0,2.64,0]],
        'merchant':[[0,-2.18,0],[-4.305,-2.18,0],[-4.305,0,0]],
        'council':[[0,-3.555,Z],[0,.824,Z]],
        'minute':[[-14.65,-2.247,Z],[-15.94,-2.247,Z],[-15.94,2.32,Z],[-14.66,2.32,Z]]}
 for s,name in [(-1,'west'),(1,'east')]:
  def run(k,z,pts):lines[name+k]=[[x*s,y,z] for x,y in pts]
  run('Dispatch',0,[(0,-2.224),(16,-2.224),(16,-6.421),(14.891,-6.421),(14.891,-12.85),(F,-12.85)])
  lines[name+'Stair']=[[s*F,y,z] for y,z in [(-12.85,0),(-9.397-A-.847*T,0),(-9.397+A+.153*T,Z),(-5.977,Z)]]
  run('Council',Z,[(F,-5.977),(F,-2.224),(0,-2.224)])
  run('Wing',Z,[(F,-5.977),(F,-2.224),(16,-2.224),(16,-6.421),(14.891,-6.421),(14.891,-12.85),(12.8,-12.85)])
  run('Return',Z,[(12.8,-12.85),(14.891,-12.85),(14.891,-6.421),(16,-6.421),(16,-2.224),(F,-2.224)])
 return lines

def register(lib,plan=PLAN):
 fixed=dict(Soffit=soffit,Drum=drum,Span=span,Bowl=bowl,Double=partial(screen,w=4.448,column=1),
  Through=screen,Blind=partial(screen,op=False),Stair=stair,Stone=stone,Heron=relief,Rose=rose,Flue=chase)
 for k,v in fixed.items():lib['Council'+k]=v
 for c in 'WPSD':lib['CouncilWall'+c]=partial(casement,mode=c)
 lib['CouncilSeat']=partial(framework,p=allocate(plan))
 for k,rows in blocks(plan)[1].items():lib[k]=roomkit.block(rows,lib)

def allocate(plan):
 p=deepcopy(plan)
 if p['hand']==-1:
  keep={'gallery2','gallery3','eastFoot','westFoot','eastHead','westHead'}
  for key,pt in [*p['checks'].items(),*p['objects'].items()]:
   if key not in keep:pt[0]*=-1
 return p

def blocks(plan=PLAN):
 """The mansion's three hundred pieces, joined by bay and storey: drawn one by one they cost more than Skyrim's palaces."""
 return roomkit.joined('Council',layout(allocate(plan))[0],Z)

def rooms(plan=PLAN):
 p=allocate(plan);_,lamps=layout(p);parts=blocks(plan)[0];lines=routes()
 if p['hand']==-1:
  for k in ['merchant','minute']:
   for pt in lines[k]:pt[0]*=-1
 return {'Governor':dict(shell='CouncilSeat',exterior='Governor',door='Leaf',transform=[0,-4.697,0,pi],arrival=[0,-3.555,.04,0],
   galleryHosts=['Governor','Governor wing -1','Governor wing 1'],matchExteriorScale=True,
   parts=parts,lights=lamps,exposure=-.163,views=p['views'],routes=lines,checks=p['checks'],objects=p['objects'],
   surveyCentre=p['centre'],surveyYaw=p['yaw'])}

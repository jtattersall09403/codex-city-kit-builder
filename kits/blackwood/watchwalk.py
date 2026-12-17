"""Arcaded quay walk, stair stack and raised harbour watch. Metres."""
from fabric import *
from streets import order,hip
from functools import partial

def framed_hip(f,count):
 # A transverse tie bears on each pair of heads, with struts to the hip deck.
 w=count*3.2+1.16
 ridge=w-4.637
 hip(f,w,4.637,.192,1.679,ridge)
 # Equal-pitch hips. The metal saddle covers all three roll terminations.
 for end in (-1,1):
  e=end*w/2;r=end*ridge/2;post=e-.58*end
  for side in (-1,1):
   f.beam('oak',(e,side*2.318,.021),(r,0,1.677),.158,.203,.014)
   f.beam('oak',(post,side*1.024,.212),(r,0,1.608),.117,.147,.012)
   f.box('freestone',post+end*.123,side*1.212,-.332,.257,.464,.731,.014)
   f.box('ivory',post+end*.143,side*1.212,.036,.29,.615,.211,.014)
   if not f.lod:
    f.box('iron',e-end*.048,side*2.271,.016,.224,.273,.161,.009)
    f.beam('bronze',(e,side*2.382,.018),(e,side*2.436,.018),.074,rounds=10)
  f.beam('oak',(e,0,.015),(r,0,1.674),.166,.187,.014)
  f.turn('bronze',r,0,[(1.772,.165),(1.83,.285),(1.896,.28),(2.036,.208),(2.107,.111)],14)
  f.turn('smoked',r,0,[(2.069,.119),(2.143,.158),(2.215,.14),(2.318,.074),(2.387,.027)],13)
  f.turn('bronze',r,0,[(2.137,.16),(2.168,.161)],14)
 for i in range(count+1):
  x=(i-count/2)*3.2
  f.box('oak',x,0,.191,.231,4.034,.201,.017)
  for s in (-1,1):
   with f.at(x,0,0):
    f.box('cedar',0,s*1.212,.097,.385,.497,.169,.013)
    if not f.lod:f.box('iron',0,s*1.212,.203,.089,.29,.205,.005)
    f.beam('drift',(0,s*1.186,.176),(0,s*2.108,.064),.163,.177,.009)
    if 0<i<count:
     f.beam('oak',(0,s*2.287,.084),(0,0,1.731),.184,.186,.014)
     f.beam('cedar',(0,s*.85,.251),(0,s*.221,1.535),.115,.143,.009)
  if i in (0,count):
   f.box('oak',x,0,.374,.193,.205,.408,.016)
  else:f.box('oak',x,0,.941,.214,.214,1.417,.013)
 f.box('oak',0,0,1.631,ridge-.126,.211,.215,.015)

def watchguard(f):
 # Set the sill clear of the plinths and tenon the handrail into both shafts.
 f.box('freestone',0,0,.094,2.474,.41,.188,.015)
 f.box('ivory',0,0,.966,2.766,.382,.162,.016)
 for i in range(6):
  f.turn('freestone',(i-2.5)*.405,0,[(.181,.113),(.28,.106),(.487,.068),(.715,.121),(.815,.095),(.892,.105)],8)
 f.hit(0,0,.51,2.736,.34,1.02)

def watchseat(f):
 # The curtain's raised merlons are buried in the levelling courses.
 b=f.box
 b('oldstone',0,0,-2.782,3.2,2.66,5.538,.019,True)
 for z,h,d in [(-4.76,.23,2.84),(-1.478,.19,2.867),(-.601,.184,3.146),(-.371,.264,3.338)]:
  b('patina',0,0,z,3.2,d,h,.018)
 for s in (-1,1):
  b('freestone',0,s*1.343,-2.997,.54,.351,4.128,.016)
  b('patina',0,s*1.354,-4.938,.736,.394,.216,.017)
  b('freestone',0,s*1.36,-5.109,.426,.32,.154,.014)
  b('patina',0,s*1.358,-1.426,.683,.422,.242,.019)
  for i in (-1,0,1):
   x=i*1.088
   b('freestone',x,s*1.448,-.897,.375,.477,.536,.024)
   b('patina',x,s*1.491,-1.189,.254,.382,.23,.022)
 b('freestone',0,0,-.125,3.2,3.486,.25,.013,True)

def guard(f,a,b,z,h=1.03):
 x,y=a;u,v=b;L=hypot(u-x,v-y)
 with f.at(x,y,z,atan2(v-y,u-x)):
  for t in np.linspace(.05,L-.05,max(2,ceil(L/.56)+1)):
   f.box('oak',t,0,h*.46,.106,.106,h*1.117,.009)
  f.box('cedar',L/2,0,h*.445,L,.084,.097,.007)
  f.box('oak',L/2,0,h,L+.036,.144,.126,.013)
  f.hit(L/2,0,h/2,L,.121,h)

def descent(f):
 # Datum at tower level. Leave the existing merlons intact beneath the crossing.
 f.box('freestone',0,.686,1.197,2.449,1.393,.207,.014,True)
 f.box('oldstone',0,1.661,.535,2.365,.827,1.092,.018)
 for j in range(7):
  z=1.3*(1-j/7)
  f.box('patina',0,1.383+.34*(j+.5),z*.5,2.348,.345,z,.013,True)
 for s in (-1,1):
  x=s*1.119
  guard(f,(x,0),(x,1.483),1.3)
  for j in (0,2,4,6):
   y=1.54+j*.34;z=1.3*(1-j/7)
   f.box('oak',x,y,z+.448,.131,.141,1.136,.009)
  f.beam('oak',(x,1.45,2.34),(x,3.81,1.051),.12,.135,.01)
  f.beam('cedar',(x,1.45,1.826),(x,3.73,.581),.085,.102,.006)
  for j in range(7):f.hit(x,1.56+j*.34,1.3*(1-j/7)+.48,.129,.34,.96)
  # Fall protection along the exposed faces of the castle deck.
  f.hit(2.40*s,3.23,.499,.69,5.502,.998)
 f.hit(0,5.63,.499,4.98,.69,.998)

def flight(f,first=False,last=False):
 # 10 rises. +Y up, right flight toward north, return reversed in plan.
 # Centre plane through the paired lanes. Stack in alternating half-turns.
 b=f.box
 if first:
  b('patina',0,-1.08,-.244,4.398,2.163,.488,.014,True)
  b('freestone',1.10,-2.421,-.24,2.206,.527,.21,.019,True)
 for i in range(10):
  z=.1875*(i+1);v=.34*(i+.5)
  b('freestone',1.1,v,z-.139,2.204,.344,.278,.012,True)
 # The spine carries the inner stringers. Outer posts run through each turn.
 b('oldstone',0,1.7,.689 if first else .9375,.207,3.4,2.372 if first else 1.875,.014,True)
 for t in [0,2.095]:
  f.beam('oak',(t,-.05,-.195),(t,3.5,1.718),.204,.292,.012)
  f.beam('oak',(t,.076,1.123),(t,3.323,2.91),.142,.144,.013)
  for i in range(10):
   z=.1875*(i+1);v=.34*(i+.5)
   b('cedar',t,v,z+.451,.116,.119,1.178,.009)
   f.hit(t,v,z+.468,.151,.343,.938)
  for v in (.037,3.357):
   for x in ([0] if t==0 else [-t,t]):
    lo=-.497 if first else 0.
    hi=1.064 if last and v<1 and x<0 else 1.875
    b('oak',x,v,(lo+hi)/2,.246,.265,hi-lo,.012,True)
    b('iron',x,v,hi-.236,.26,.279,.097,.006)
    if last:b('bronze',x,v,hi,.264,.282,.061,.009)
 # Broad landings have a complete internal return, posts and diagonal braces.
 b('patina',0,4.48,1.747,4.398,2.164,.256,.015,True)
 for y in (3.555,4.481,5.387):
  b('oak',0,y,1.527,4.313,.154,.224,.013)
 for s in [-1,1]:
  x=s*2.084
  b('iron',x,5.441,1.274,.275,.289,.157,.011)
  f.beam('oak',(x,5.441,.661),(s*1.189,5.441,1.513),.162,.166,.011)
  b('oak',x,5.441,.61 if first else 0,.246,.245,2.537 if first else 3.75,.012,True)
  b('drift',x,4.416,1.532,.231,2.31,.22,.015)
  f.beam('drift',(x,3.45,.594),(x,5.058,1.527),.157,.198,.012)
  if not (last and s==1):guard(f,(x,3.491),(x,5.341),1.875)
 guard(f,(-2.04,5.444),(2.04,5.444),1.875)
 if last:guard(f,(-2.049,3.485),(-.079,3.485),1.875)
 if first:
  for s in (-1,1):b('oldstone',2.083*s,5.441,-.309,.48,.537,.516,.016)

def lower_stair(f):
 # A half-bay landing returns the balcony floor over the stair foot.
 b=f.box;h=3.69
 for j in range(20):
  z=h*(j+1)/20
  b('patina',0,.16+j*.32,z-.12,1.727,.324,.24,.011,True)
 for s in [-1,1]:
  x=s*.769
  f.beam('oak',(x,-.087,-.194),(x,6.506,h-.156),.163,.268,.016)
  for j in [4,9,14,19]:
   t=.16+j*.32;z=h*(j+1)/20
   b('oak',x,t,z*.5-.21,.149,.159,z-.012,.013,True)
   b('basalt',x,t,.076,.253,.279,.191,.016)
  f.beam('cedar',(x,.018,1.112),(x,6.455,h+1.052),.128,.108,.009)
  for j in range(20):
   y=.16+j*.32;z=h*(j+1)/20
   b('oak',x,y,z+.433,.084,.082,1.137,.008)
   f.hit(x,y,z+.475,.098,.322,.951)
 b('damp',0,7.2,h-.088,1.743,1.608,.176,.014,True)
 b('oak',0,6.4,h-.286,1.793,.178,.231,.013)
 # Close the elevated outer lip at the southern terminal.
 b('freestone',-1.188,-1.572,h-.591,.623,.318,.845,.016)
 b('freestone',-1.188,-1.572,h-.224,.711,.513,.188,.018)
 b('ivory',-1.188,-1.572,h+.493,.318,.305,1.128,.016)

def register(lib):
 lib.update(QuayRespond=lambda f:order(f,2.687),WatchGuard=watchguard,WatchWalk=watchseat,WatchRoof=partial(framed_hip,count=5),
            TowerStep=descent,WatchFlight=flight,WatchFoot=partial(flight,first=True),WatchTurn=partial(flight,last=True),
            QuayFlight=lower_stair,QuayLip=lambda f:f.box('damp',0,0,-.089,3.2,.646,.178,.012,True),
            QuayReturn=lambda f:guard(f,(0,0),(2.526,0),0))

def canopy(count):
 """A dimensioned key can be replayed without the originating site plan."""
 if type(count)!=int or not 2<=count<=12:
  raise ValueError('covered arcades need 2 to 12 bays')
 return {5:'WatchRoof',7:'QuayCanopy'}.get(count,f'ArcadeRoof{count}')

def fitted(key):
 for n in range(2,13):
  if key==canopy(n):return partial(framed_hip,count=n)
 raise ValueError('invalid arcade roof '+key)

def article(A,count=5,stair=None,lower=True,roof=True,defences=True,ivy=True,standards=True):
 """Ground midpoint at the curtain, X along the arcade, +Y inland.

 The stair returns toward -X for two bays. Set stair to a zero-based bay.
 With defences=False, supply the curtain core and two bastions at local
 X=±(1.6*count+3.23), deck +13.70. Keep the quay approach on the -Y side.
 """
 if type(count)!=int or not 3<=count<=12:raise ValueError('watchwalk needs 3 to 12 bays')
 if stair is None:stair=max(2,count//2)
 if type(stair)!=int or not 2<=stair<count:raise ValueError('reserve two bays before the stair')
 if any(type(v)!=bool for v in (lower,roof,defences,ivy,standards)):raise ValueError('expected boolean switches')
 half=1.6*count
 if defences:
  for side in [-1,1]:A('Bastion',side*(half+3.23))
  span=2*half+2.13
  n=round(span/6.4)
  for j in range(n):A('Curtain',span*((j+.5)/n-.5),0,0,0,span/(6.4*n))
 for i in range(count):
  x=3.2*i-half
  if lower:
   A('Loggia',x,-3.455,.01)
   A('Rail',x+1.6,-3.455,3.70)
   if i<count-3:A('Apron',x+1.6,-2.174,3.70)
   else:A('QuayLip',x+1.6,-3.455,3.70)
   if ivy:A('Ivy',x+.633,-3.678,4.127,0,.682,1,1.303 if i%3==0 else .759)
  if standards and i in (0,count-1):A('Standard',x+1.597,-1.587,13.323,0,.61,.61,.69)
  A('WatchWalk',x+1.6,0,15.)
  for side in [-1,1]:
   A('Loggia',x,side*1.212,15.)
   if side<0 or i!=stair:A('WatchGuard',x+1.6,side*1.212,15.)
 if lower:
  A('QuayFlight',half-1.6,-2.267,.01,pi/2)
  A('QuayReturn',-half+.033,-3.455,3.70,pi/2)
  A('QuayRespond',half,-3.455,.01)
 for side in [-1,1]:A('QuayRespond',half,side*1.212,15.)
 if roof:A(canopy(count),0,0,18.38)
 A('TowerStep',-half,0,13.70,pi/2)
 A('TowerStep',half,0,13.70,3*pi/2)
 centre=3.2*stair-half+1.6
 for j in range(8):
  key='WatchFoot' if j==0 else 'WatchTurn' if j==7 else 'WatchFlight'
  A(key,centre-1.08-3.4*(j%2),3.94,1.875*j,pi/2+pi*(j%2))

def install(put):
 # The two existing gate bastions and three curtain bays are already in place.
 # Rotate the article toward the water, retaining the same 62 reservation slots.
 def place(k,u=0,v=0,h=0,a=0,*scale):
  # Evaluate the pier grid from its first column, then add each inset.
  # This preserves the survey's original double-precision placement hashes.
  bay=math.floor((u+8+1e-8)/3.2)
  y=-.5-3.2*bay-round(u+8-3.2*bay,9)
  yaw=a-pi/2
  if k in ('WatchFoot','WatchFlight','WatchTurn'):y=round(-8.5-u,9)
  elif not yaw:yaw=0
  put(k,round(-80+v,9),y,round(2.6+h,9),yaw,'Port',*scale)
 article(place,defences=False)


def routes():
 # Single-file paths. The ordinary quay still has its three-lane sweep.
 low=[[-85,-15.529,2.61],[-82.267,-15.529,2.61],[-82.267,-14.9,2.659],[-82.267,-8.55,6.30],[-82.267,-1.36,6.30]]
 high=[[-74.96,-10.7,2.42],[-74.96,-8.5,2.6]]
 for j in range(8):
  x=-74.96 if j%2==0 else -77.16
  y=-7.42+3.4*(j%2);s=1-2*(j%2);z=2.60+j*1.875
  high.extend([[x,y,z+.072],[x,y+s*3.336,z+1.875],[x,y+s*4.48,z+1.875]])
  if j<7:high.append([x-2.2*s,y+s*4.48,z+1.875])
 high+=[[-80,-8.5,17.6]]
 seq={'Quay terrace':low,'Harbour stair':high}
 for sign in [-1,1]:
  seq['Quay watch' if sign<0 else 'Water watch']=[[-80,-8.5+t*sign,z] for t,z in [(0,17.6),(9.65,17.6),(11.81,16.30),(12.35,16.30)]]
 return seq

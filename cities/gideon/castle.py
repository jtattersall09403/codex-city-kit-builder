"""A raised bailey on an older battered podium. Independent fabric at the reed eaves."""
from fabric import *
def base(f):
 for z,h,w,d,m in [(-4.797,1.988,6.396,1.149,'splash'),(-2.226,3.197,6.391,.875,'oldstone'),(-.376,.758,6.4,1.048,'patina')]:
  f.box(m,0,0,z,w,d,h,.021,True)
 for x in (-2.664,2.664):
  f.box('oldstone',x,-.393,-2.497,.871,.739,5.033,.024,True)
  for h in [-4.372,-3.996,-1.63,-.346]:f.box('patina',x,-.473,h,.983,.888,.214,.023)
 f.arch('patina',0,-.475,-2.861,1.839,.284,.29,17,1.838)
 for s in [-1,1]:f.box('patina',s*1.978,-.491,-4.07,.288,.283,2.456,.014)
def register_parts(lib):
 import breach
 breach.register_parts(lib)
 lib['Scarp']=base
 lib.update(StairWing=wing_wall,StairWingLeft=lambda f:wing_wall(f,-1))
def build(A,lib):
 register_parts(lib)
 # South-west, south-east, north-west and north-east lost different
 # stretches of the parapet. Anchor each vine at a surviving string course.
 for s in (-1,1):
  names=('RuinScarp','RuinLoophole','RuinTooth') if s<0 else ('RuinRake','RuinFall','RuinLoophole')
  for i,k in enumerate(names):
   y=3.2+(i-1)*6.4
   A(k,s*19.2,y,0,s*pi/2)
   A('Scarp',s*19.2,y,0,s*pi/2)
  for y in (-10,16.4):
   x=s*19.2
   for a in (0,pi/2,pi,3*pi/2):
    A('Scarp',x+2.964*sin(a),y-2.964*cos(a),0,a)
   kind,bed,top={
    (-1,-10):('KeepRiven',4.24,7.6),
    (1,-10):('KeepStub',2.72,3.17),
    (-1,16.4):('KeepWard',10.24,15.36),
    (1,16.4):('KeepBeacon',5.64,9.73),
   }[s,y]
   A(kind,x,y)
   A('RuinHaunch',x,y+(3.51 if y<0 else -3.51),0,0 if y<0 else pi)
   A('Creeper',x,y-3.401,bed,0,1.23,1,2.73)
   A('Ivy',x+s*3.494,y+(-2.898 if y<0 else 2.898),top if y>0 and s<0 else bed,s*pi/2,1.04,1,2.14)
  names=('RuinGate','RuinLoophole') if s<0 else ('RuinTooth','RuinFall')
  for i,k in enumerate(names):
   x=s*6.4*(i+1)
   A(k,x,-10)
   A('Scarp',x,-10)
   if k!='RuinFall':
    A('Ivy',x-.967,-10.775,5.047,0,1.236,1,2.251)
   else:
    A('Creeper',x-2.237,-10.806,4.961,0,.787,1,1.93)
  A('Twyllbek',s*4.6,3.47,0,pi/2)
 A('Twyllbek',0,-10,0,0,1.42,1.52,1.43)
 for i,k in enumerate(('RuinGate','RuinRake','RuinLoophole','RuinFall','RuinScarp')):
  A(k,(i-2)*6.4,16.4,0,pi)
  A('Scarp',(i-2)*6.4,16.4,0,pi)
 for s in (-1,1):
  A('RuinScarp' if s<0 else 'RuinBreach',s*9.6,10.04,0,s*pi/2)
  A('KeepOratory' if s<0 else 'KeepStub',s*5.44,12.98,0,0 if s<0 else pi)
  A('Creeper',s*5.44,9.58,4.971 if s<0 else 2.711,0,.87,1,1.99)
 A('Stele',0,4.8)
def wing_wall(f,side=1):
 # Outside face of one 2.4 m length of batter. Tops rise 1 in 2.
 for j in range(4):
  x=-.9+.6*j
  top=x*.5
  f.slab('oldstone',[(x-.305,-1.9),(x+.305,-1.9),(x+.305,top+.15),(x-.305,top-.15)],0,.408)
  f.slab('patina',[(x-.294,top-.258),(x+.294,top+.036),(x+.294,top+.233),(x-.294,top-.061)],-.017*side,.527)
  if j%2==0:
   f.box('freestone',x,-.209*side,top-.678,.448,.26,.77,.021)
   f.box('basalt',x,-.253*side,top-.344,.552,.316,.139,.019)
 f.box('splash',0,.029*side,-3.031,2.404,.455,2.29,.013)
 f.socket('low',-1.2,0,-.6);f.socket('high',1.2,0,.6)
def flanks(A):
 for i in range(4):
  for s in [-1,1]:
   A('StairWing' if s==1 else 'StairWingLeft',2.541*s,1.2+2.4*i,.759+1.2*i,pi/2)

def gate(A,left=1,right=2,standing=-1,buttresses=True,debris=True):
 """Freestanding ruined gate on grade, centred on the road facing -Y.

 Count 6.4 m curtain bays on either side of the opening, excluding the
 terminal towers. Put the surviving belfry on the left (-1) or right (+1).
 The buttresses key into the outer faces, leaving the jambs unobstructed.
 """
 if any(type(n)!=int or n<1 for n in (left,right)):
  raise ValueError('a gate needs at least one whole bay on each side')
 if type(standing)!=int or standing not in (-1,1):
  raise ValueError('standing side must be -1 or +1')
 if type(buttresses)!=bool or type(debris)!=bool:
  raise ValueError('buttresses and debris are switches')
 A('Twyllbek',0,0,0,0,1.42,1.42,1.42)
 for s,n in ((-1,left),(1,right)):
  trace=('RuinLoophole','RuinScarp','RuinTooth') if s==standing else ('RuinFall','RuinBreach','RuinRake')
  for i in range(1,n+1):
   x=s*6.4*i
   key='RuinGate' if i==1 else trace[(i-2)%len(trace)]
   # Orient the higher end of the gate panel toward the arch.
   A(key,x,0,0,pi if s>0 else 0)
   if buttresses and i==1:
    for offset in (-1.777,1.777):
     A('RuinHaunch',x+offset,-.857)
  if debris:
   A('RuinScree',s*6.4*(1 if s==standing else n),-1.258,0,pi+s*.061)
  A('KeepBelfry' if s==standing else 'KeepStub',s*6.4*(n+1),0)

"""A raised bailey on an older battered podium. Independent fabric at the reed eaves."""
from fabric import *
from keep_parts import base, hacked_arms, portal, register_parts, wing_wall, flanks as wings, forework, gate, spoiled_base, stripped, ruined_dais
def flanks(A):
 # The gate stair climbs in a cleft of the podium. Both flank walls are first
 # work at podium height, with stepped broken tops and tall pier stumps at
 # the stair foot. The later lean-to backs onto the west flank. The east
 # parapet went down the mound.
 forework(A,9.6,4.8,('RuinScarp','RuinBreach'),('RuinRake','RuinFall'))
 A('RuinScree',4.62,2.31,-.099,-pi/2)
def build(A,lib):
 register_parts(lib,alternate=False)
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
  A('DucalReturn',s*4.6,3.47,0,pi/2)
 A('DucalGate',0,-10)
 for i,k in enumerate(('RuinGate','RuinRake','RuinLoophole','RuinFall','RuinScarp')):
  A(k,(i-2)*6.4,16.4,0,pi)
  A('Scarp',(i-2)*6.4,16.4,0,pi)
 for s in (-1,1):
  A('RuinScarp' if s<0 else 'RuinBreach',s*9.6,10.04,0,s*pi/2)
  A('KeepOratory' if s<0 else 'KeepStub',s*5.44,12.98,0,0 if s<0 else pi)
  A('Creeper',s*5.44,9.58,4.971 if s<0 else 2.711,0,.87,1,1.99)
 A('DucalSteps',0,4.8)
 A('DucalBase',0,4.8,.416)

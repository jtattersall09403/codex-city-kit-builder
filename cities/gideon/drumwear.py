"""What two centuries put on the arena's outer wall, so that no long run of it shows one bay over and over. Metres.

Each piece stands on the drum wall's own face, about the ring's centre, and is placed on bays that carry no roof or screen.
Companions: the wall itself (RimBack, RimBase) keeps its pieces and its ids.
"""
from math import cos,pi,radians,sin
FACE=-13.526
BAYS=dict(RimBlind=(0,130,160,300,340),RimSpout=(30,140,180,350),RimTie=(10,110,120,150,170,310,330))
def blind(f):
 """A window walled up in brick, its stone dressings left."""
 z0=3.62;z1=4.62;w=.36
 f.box('brick',0,FACE-.012,(z0+z1)/2+.1,2*w,.06,z1-z0+.5,.004)
 for s in (-1,1):
  for i in range(4):
   h=(z1-z0)/4;f.box('patina',s*(w+.07+(.035 if i%2 else 0)),FACE-.035,z0+h*(i+.5),.15+(.07 if i%2 else 0),.13,h-.008,.012)
 f.arch('patina',0,FACE-.035,z1,w+.07,.14,.13,7,.3)
 f.box('patina',0,FACE-.07,z0-.075,1.12,.24,.14,.018)
 for s in (-1,1):f.box('patina',s*.34,FACE-.05,z0-.2,.13,.16,.12,.014)
def spout(f):
 """A stone trough that throws the walk's rain clear of the wall."""
 z=5.72
 f.box('patina',0,FACE-.03,z-.02,.46,.12,.44,.016)
 for s in (-1,1):f.box('patina',s*.105,FACE-.29,z+.03,.06,.5,.17,.012)
 f.box('patina',0,FACE-.29,z-.065,.27,.5,.07,.012);f.box('splash',0,FACE-.27,z-.027,.15,.5,.012,0)
 f.beam('patina',(0,FACE-.04,z-.34),(0,FACE-.33,z-.12),.13,.13,.014)
def tie(f):
 """The end irons of the beams behind: an upright bar and its boss, no two quite plumb."""
 for x in (-.5,.52):
  z=4.55+f.r.uniform(-.04,.04);a=pi/2+f.r.uniform(-.09,.09);L=.27
  f.beam('iron',(x-L*cos(a),FACE-.013,z-L*sin(a)),(x+L*cos(a),FACE-.013,z+L*sin(a)),.07,.032,.006)
  for s in (-1,1):f.beam('iron',(x+s*L*cos(a)-.07,FACE-.013,z+s*L*sin(a)),(x+s*L*cos(a)+.07,FACE-.013,z+s*L*sin(a)),.045,.032,.006)
  f.beam('iron',(x,FACE-.013,z),(x,FACE-.075,z),.085,rounds=8)
def install(lib,put,centre=(-43,-40,2.6)):
 lib.update(RimBlind=blind,RimSpout=spout,RimTie=tie)
 for key,bays in BAYS.items():
  for b in bays:put(key,*centre,radians(b),'Arena')

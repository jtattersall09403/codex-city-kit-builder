from streets import *

def fronton(f,*,rear=2.353,rise=1.396):
 # Imperial court, south pronaos
 if not .3<=rear<=3 or not 1.25<=rise<=1.46:raise ValueError('Check the return depth and stair pitch')
 # Full-depth bed behind the columns and solid, overlapping risers.
 # Preserve the landing height and footprint at both levels of detail.
 for i in range(8):
  z=rise*(i+1)/8
  y=-3.185+.35*i
  w=10.8-.11*i
  f.hit(0,y,(z-.04)/2,w,.376,z+.04)
  if f.lod:f.box('freestone',0,y,(z-.04)/2,w,.376,z+.04)
  else:
   cuts=[-w/2]+[w*((j+.38*(i%2)+f.r.uniform(-.097,.097))/8-.5) for j in range(1,8)]+[w/2]
   for a,b in zip(cuts,cuts[1:]):
    f.box('freestone',(a+b)/2,y,(z-.04)/2,b-a-.003,.376,z+.04,.0075)
   # Back the open vertical joints with a continuous, recessed stair core.
   # Share the landing stone and keep the original nosing and collision.
   f.loft('flags',[[((w/2-.024)*a,y+.171*b,t) for a,b in
                    ((-1,-1),(1,-1),(1,1),(-1,1))] for t in (-.023,z-.02)])
 landing=rear+.575
 f.box('flags',0,rear-landing/2,(rise-.04)/2,9.99,landing,rise+.04,.008,True)
 for i in range(6):
  with f.at([-4.595,-2.917,-1.239,1.239,2.917,4.595][i],0,rise-.004):fluted_order(f,7.220-rise)
 for z,w,h,m in [(7.34,10,.366,'freestone'),(7.565,10.2,.12,'patina'),(7.764,10.16,.309,'ivory'),(8.013,10.51,.213,'freestone')]:
  f.box(m,0,(rear-.56)/2,z,w,rear+.56,h,.014)
 f.slab('patina',[(-5.24,8.09),(5.24,8.09),(0,10.882)],(rear-.539)/2,rear+.539)
 for side in (-1,1):
  f.beam('ivory',(0,-.036,10.91),(side*5.52,-.036,8.03),.268,1.43,.019)
  f.beam('freestone',(0,-.596,10.51),(side*4.34,-.596,8.282),.116,.167,.01)
  for i in range(12):
   f.box('ivory',side*(.23+.411*i),-.592,7.858,.185,.265,.18,.009)
   f.box('patina',side*(.28+.406*i),-.578,10.562-.211*i,.18,.277,.171,.012)
 # Carved dais wheel. The same radial order recurs in the pavement of
 # the hearing hall. The projecting boss secures the central stone.
 with f.at(0,-.531,9.162,axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])):
  f.turn('ivory',0,0,[(-.034,.769),(.032,.763),(.051,.747),(.052,.695),(.034,.684)],32)
  f.turn('bronze',0,0,[(.023,.204),(.061,.21),(.087,.18),(.086,.15),(.102,.14),(.129,.089),(.133,.025)],20)
  if not f.lod:
   for j in range(16):
    a=tau*j/16
    # Two sloping chisel cuts bed into the disk either side of the vein.
    rows=[]
    for i in range(14):
     u=i/13
     r=.16+.531*u
     w=.17*(.02+sin(u*pi)**.87)
     rows.append([(r*cos(a+w*d),r*sin(a+w*d),.024+v*.074*sin(pi*u)**.65) for d,v in [(-1,0),(-.3,.87),(0,.72),(.31,1),(1,0)]])
    for l,h in zip(rows,rows[1:]):
     for k in range(4):f.face('ivory',[l[k],h[k],h[k+1],l[k+1]])

def arena(f,seat=None):
 """The seating ring and drum wall of an arena, from rings.seating() terms (the site's arena.json by default).

 Radial dressing is offset from the Gideon ring (podium 8.25 m, drum 13.28 m) and chord
 dressing scaled to the sector, so the Gideon terms reproduce it exactly.
 """
 import rings
 if seat is None:seat=rings.seating()
 n=seat['n'];wall=seat['wall'];gates=seat['gates']
 terms={k:v for k,v in seat.items() if k!='wall'}
 well=seat['service'][0] if seat['service'] else None
 u=(wall*math.tan(pi/n))/(13.28*math.tan(pi/36))
 di=seat['inner']-8.25;dw=wall-13.28
 for i in range(n):
  a=tau*i/n
  with f.at(a=a):
   if i not in gates:
    # The service stair passes under the outer rows. Carry its width
    # across adjoining radial chords. Preserve the remaining flank bearings.
    under=well is not None and abs(i-well)<=1
    sign=i-well if under else 0
    if under:
     f.box('brick',0,-wall,2.368,2.36*u,.54,.664,hit=True)
     if sign:f.box('brick',sign*.148*u,-wall,1.021,2.064*u,.54,2.05,hit=True)
    else:f.box('brick',0,-wall,1.35,2.36*u,.54,2.7,hit=True)
    rings.terrace(f,i,**terms)
    f.box('patina',0,-wall,2.79,2.41*u,.652,.185,.018)
   base=2.037 if well is not None and i in (well,well+1) else 0
   f.box('oak',-1.169*u,-wall,2.55+base*.5,.196,.201,5.1-base)
   f.box('bronze',-1.169*u,-wall,4.988,.228,.25,.143)
   f.beam('oak',(-1.172*u,-13.279-dw,4.92),(1.172*u,-13.279-dw,4.92),.117)
 f.turn('earth',0,0,[(-.141,8.567+di),(.02,8.567+di)],48)
 f.hit(0,0,-.17,17.5+2*di,17.5+2*di,.382)
 # The sand runs out through each gate between the podium and the drum.
 r=11.075+(di+dw)/2;depth=5.86+dw-di
 for g in reversed(gates):
  if 4*g%n:
   with f.at(a=tau*g/n):f.hit(0,-r,-.17,2.398,depth,.382)
   continue
  # A gate on an axis keeps a world-aligned box.
  s,c=((0,1),(1,0),(0,-1),(-1,0))[4*g//n%4]
  f.hit(r*s if s else 0,-r*c if c else 0,-.17,*((depth,2.398) if s else (2.398,depth)),.382)

def arena_piece(plan):
 """An Arena builder for another site's arena.json (its 'seating' block)."""
 import rings
 seat=rings.seating(plan)
 return lambda f:arena(f,seat)

def lancet(f,broken=False):
 # Twin centres form the ogive. Each wedge follows a radius from the opposite jamb.
 for s in (-1,1):
  f.box('patina',s*1.97,0,-.273,1.359,1.329,.639,.032,True)
  for z,h,w in [(.264,.528,1.21),(.657,.279,1.073),(2.064,2.608,.826),(3.4,.119,1.087),(3.528,.173,.958)]:
   f.box('ivory',s*1.97,0,z,w,w,h,.028,True)
  for j in range(3):
   x=s*(1.652+j*.186)
   f.turn('freestone',x,-.47,[(.677,.143),(.958,.137),(1,.086),(3.19,.085),(3.32,.119)],9)
  count=(4 if s==1 else 8) if broken else 12
  for i in range(count):
   a=i*pi/36;b=a+pi/36-.002
   if broken and i and i<count-1:
    # Recessed mortar behind open radial joints. Keep the rubble core
    # inside both curved arrises and leave a shadow along the seam.
    pts=[(s*(-1.55+r*cos(q)),3.58+r*sin(q)) for q,r in [(a-.012,3.123),
            (a-.012,3.619),(a+.011,3.619),(a+.011,3.123)]]
    f.slab('patina',pts[::s],0,.643)
   for radius,thick,y,d,m in [(3.1,.54,0,.687,'ivory'),(3.108,.094,-.404,.175,'freestone'),(3.492,.083,-.388,.152,'patina')]:
    if broken and i==count-1:
     # Bed the cracked block on the preceding radial joint. Rotate the
     # stock so local +Z follows thrust, maintaining right-handed axes.
     from fracture import terminal
     terminal(f,m,m,-s*radius/2,y,3.58,radius,thick,d,a-.004,
              a+(b-a)*(.78 if y else 1.),side=s,phase=s*1.416+radius)
     continue
    if broken and not f.lod:
     from fracture import archivolt
     left,right=(a,b) if s>0 else (pi-b,pi-a)
     archivolt(f,m,-s*radius/2,y,3.58,radius,thick,d,left,right,trim=bool(y))
     continue
    pts=[(s*(-radius/2+(radius+t)*cos(q)),3.58+(radius+t)*sin(q)) for q,t in [(a,0),(a,thick),(b,thick),(b,0)]]
    f.slab(m,pts[::s],y,d)
  if count<=4:
   # A complete pinnacle here would emerge through the cut face.
   continue
  f.turn('ivory',s*1.97,0,[(3.592,.363),(4.02,.264),(4.91,.076),(5.098,.012)],8)
 if not broken:
  f.slab('ivory',[(0,5.98),(.265,6.498),(0,7.31),(-.265,6.498)],0,.821)
  f.slab('bronze',[(0,6.147),(.14,6.493),(0,6.941),(-.14,6.493)],-.42,.062)

def brokenwall(f):
 B=f.box
 B('oldstone',0,0,1.622,6.4,1.36,6.48,hit=True)
 for j in range(8):
  x=.798*(j-3.5)
  h=f.r.randint(1,6)
  for i in range(h):
   B('patina' if i+2>=h else 'freestone',x,0,5.053+i*.41,.79,1.377+f.r.uniform(-.04,.084),.404,.026)
  for i in range(f.r.randint(3,7)):
   with f.at(x+f.r.uniform(-.41,.41),-f.r.uniform(.88,1.854),.027,f.r.uniform(0,pi)):
    B('patina',0,0,0,f.r.uniform(.14,.675),f.r.uniform(.14,.536),f.r.uniform(.13,.513),.026)
 for s in (-1,1):
  B('patina',s*2.78,0,2.6,.872,2.05,5.24,.018,True)
  B('splash',s*2.78,0,.575,1.024,2.552,1.16,.028)
  B('freestone',s*2.78,0,5.256,.97,2.31,.252,.012)
def keep(f):
 for j in range(4):
  with f.at(0,0,0,j*pi/2):
   f.box('oldstone',0,-2.91,2.1,6.4,.847,6.321,.026,True)
   f.box('patina',0,-2.95,5.218,6.562,1.01,.294,.018)
   for s in [-1,1]:
    f.box('oldstone',s*2.301,-2.91,7.322,1.819,.848,4.13,.011,True)
    f.box('freestone',s*2.883,-2.99,5.612,.741,1.351,12.56,.027)
    f.box('patina',s*2.883,-2.99,11.822,.962,1.552,.449,.019)
   f.arch('patina',0,-2.91,8,1.42,.394,.956,11,1.596)
   for k in range(8):
    x=(k-3.5)*.791
    for row in range(f.r.randint(0,4)):
     f.box('freestone',x,-2.94,9.686+row*.426,.785,1.003,.419,.024)

from estuary import lodge as roundhome,roof,pier
def canopy(f):roof(f,False)
def wharf(f):pier(f,False)
def shrine(f,*,broken=False):
 # Ayleid petal collar. Retain the bearing drum even where the crown is lost.
 turn=f.turn
 if broken:
  from functools import partial
  from fracture import battered
  turn=partial(battered,f,grade=-.035)
 turn('patina',0,0,[(-.41,.641),(.24,.661),(.31,.653),(.362,.553),(.402,.53)],14)
 turn('ivory',0,0,[(.387,.54),(.495,.54),(.544,.501),(.562,.511),(.622,.403),(.717,.406)],16)
 f.hit(0,0,.076,1.084,1.084,1.265)
 if broken:
  from fracture import drum
  drum(f,'ivory','ivory',.698,.41,1.364,.365,repeat=2.)
  f.hit(0,0,1.018,.704,.704,.694)
  return
 f.turn('ivory',0,0,[(.697,.41),(.826,.388),(2.731,.3),(2.808,.321),(2.972,.495),(3.026,.491),(3.119,.445),(3.222,.617),(3.26,.592)],16)
 for i,h in enumerate([.851,.73,.466,.832]):
  with f.at(a=i*pi/2):
   rings=[]
   for t in np.linspace(0,1,7 if f.lod else 24):
    r=.165*(1-t**1.45)+.008
    y=-.384+.09*sin(2.61*t)
    if i==2:r+=.048*t
    rings.append([(u*r,y+v*r*.71,3.186+t*h+.021*sin(6*u+5*t+i)*t) for u,v in [(-1,0),(-.61,-.62),(0,-1.14),(.62,-.59),(1,0),(.47,.76),(0,.93),(-.53,.72)]])
   f.loft('ivory',rings)
 f.hit(0,0,1.947,.702,.702,2.525)
 f.hit(0,0,3.394,.848,.848,1.036)

def install(lib):
 import rings
 rings.register(lib)
 lib.update(Arena=arena,Pronaos=fronton,Twyllbek=lancet,Shard=lambda f:lancet(f,True),Ruin=brokenwall,Keep=keep,Saxhleel=roundhome,Thatch=canopy,Walk=wharf,Stele=shrine,SteleFoot=lambda f:shrine(f,broken=True))

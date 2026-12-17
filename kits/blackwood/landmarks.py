from streets import *

def fronton(f):
 # Imperial court, south pronaos
 for i in range(8):
  f.box('freestone',0,-3.185+.35*i,.09+.178*i,10.8-.11*i,.376,.178,.013,True)
 f.box('flags',0,-.154,.687,9.99,.949,1.399,.018,True)
 for i in range(6):
  with f.at([-4.272,-2.716,-1.206,1.206,2.716,4.272][i],0,1.396):order(f,5.82)
 for z,w,h,m in [(7.34,10,.366,'freestone'),(7.565,10.2,.12,'patina'),(7.764,10.16,.309,'ivory'),(8.013,10.51,.213,'freestone')]:
  f.box(m,0,0,z,w,1.12,h,.014)
 f.slab('patina',[(-5.24,8.09),(5.24,8.09),(0,10.882)],0,1.077)
 for side in (-1,1):
  f.beam('ivory',(0,-.036,10.91),(side*5.52,-.036,8.03),.268,1.43,.019)
  f.beam('freestone',(0,-.596,10.51),(side*4.34,-.596,8.282),.116,.167,.01)
  for i in range(12):
   f.box('ivory',side*(.23+.411*i),-.592,7.858,.185,.265,.18,.009)
   f.box('patina',side*(.28+.406*i),-.578,10.562-.211*i,.18,.277,.171,.012)
 for i in range(16):
  a=i*tau/16
  f.beam('ivory',(.21*cos(a),-.62,9.162+.21*sin(a)),(.737*cos(a),-.62,9.162+.737*sin(a)),.134,.125,.034)
 f.beam('bronze',(0,-.56,9.162),(0,-.764,9.162),.467,rounds=16)

def arena(f):
 n=36
 for i in range(n):
  a=tau*i/n
  with f.at(a=a):
   if i not in (9,27):
    # The west service stair passes under the outer four rows. Carry its width
    # across adjoining radial chords. Preserve the remaining flank bearings.
    under=i in (23,24,25)
    sign=i-24
    if under:
     f.box('brick',0,-13.28,2.368,2.36,.54,.664,hit=True)
     if sign:f.box('brick',sign*.148,-13.28,1.021,2.064,.54,2.05,hit=True)
    else:f.box('brick',0,-13.28,1.35,2.36,.54,2.7,hit=True)
    for j in range(6):
     r=8.64+j*.771
     # The aisle has a constant clear width even where the bleachers converge.
     side=1 if i in (10,28) else -1 if i in (8,26) else 0
     cut=max(0,1.105-r*.085) if side else 0
     x=side*cut/2
     top=.4775+j*.37;bottom=-.1555
     if under and j>=2:
      bottom=(.359,.827,1.288,1.747)[j-2]
      if sign:
       inset=1.09-(j-2)*.064
       f.box('oldstone',sign*inset*.5,-r,bottom*.5-.04,r*.177-inset,.79,bottom+.11,.012,True)
     f.box('oldstone',x,-r,(top+bottom)*.5,r*.177-cut,.781,top-bottom,.012,True)
     f.box('cedar',x,-r,.503+j*.37,r*.176-cut,.717,.075,.009)
     if side:
      v=x-side*(r*.088-.093-cut*.5)
      f.box('patina',v,-r,.482+j*.37,.194,.796,.164,.014)
    f.box('patina',0,-13.28,2.79,2.41,.652,.185,.018)
   base=2.037 if i in (24,25) else 0
   f.box('oak',-1.169,-13.28,2.55+base*.5,.196,.201,5.1-base)
   f.box('bronze',-1.169,-13.28,4.988,.228,.25,.143)
   f.beam('oak',(-1.172,-13.279,4.92),(1.172,-13.279,4.92),.117)
 f.turn('earth',0,0,[(-.141,8.567),(.02,8.567)],48)
 f.hit(0,0,-.17,17.5,17.5,.382)
 for s in (-1,1):f.hit(11.075*s,0,-.17,5.86,2.398,.382)

def lancet(f,broken=False):
 # Twin centres form the ogive. Each wedge follows a radius from the opposite jamb.
 for s in (-1,1):
  f.box('patina',s*1.97,0,-.273,1.359,1.329,.639,.032,True)
  for z,h,w in [(.264,.528,1.21),(.657,.279,1.073),(2.064,2.608,.826),(3.4,.119,1.087),(3.528,.173,.958)]:
   f.box('ivory',s*1.97,0,z,w,w,h,.028,True)
  for j in range(3):
   x=s*(1.652+j*.186)
   f.turn('freestone',x,-.47,[(.677,.143),(.958,.137),(1,.086),(3.19,.085),(3.32,.119)],9)
  for i in range((4 if s==1 else 8) if broken else 12):
   a=i*pi/36;b=a+pi/36-.002
   for radius,thick,y,d,m in [(3.1,.54,0,.687,'ivory'),(3.108,.094,-.404,.175,'freestone'),(3.492,.083,-.388,.152,'patina')]:
    pts=[(s*(-radius/2+(radius+t)*cos(q)),3.58+(radius+t)*sin(q)) for q,t in [(a,0),(a,thick),(b,thick),(b,0)]]
    f.slab(m,pts[::s],y,d)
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
def shrine(f):
 f.turn('ivory',0,0,[(-.41,.662),(.32,.662),(.36,.548),(.525,.543),(.616,.412),(2.825,.293),(2.991,.477),(3.119,.445),(3.222,.618)],8)
 for i in range(4):
  with f.at(a=i*pi/2):
   f.slab('ivory',[(-.169,3.181),(.169,3.181),(.086,3.61),(0,4.132),(-.084,3.61)],-.381,.265)
 f.hit(0,0,1.581,.71,.71,3.16)

def install(lib):
 import rings
 rings.register(lib)
 lib.update(Arena=arena,Pronaos=fronton,Twyllbek=lancet,Shard=lambda f:lancet(f,True),Ruin=brokenwall,Keep=keep,Saxhleel=roundhome,Thatch=canopy,Walk=wharf,Stele=shrine)

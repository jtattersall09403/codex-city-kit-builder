from streets import *
def bank(f):
 B=f.box
 B('splash',0,0,-2.86,4.8,6.8,5.371,hit=True)
 B('wash',0,0,-.084,4.8,6.8,.168)
 for i in range(7):
  x=(i-3)*4.8/7
  B('patina',x,-3.191,-.091,4.8/7-.009,.418,.261,.016)
  B('basalt',x,1.862,-.081,4.8/7-.007,.204,.226,.013)
  B('basalt',x,2.856,-.081,4.8/7-.007,1.085,.221,.019)
 f.hit(0,0,-.09,4.801,6.8,.18)
 for x in (-1.933,1.933):
  B('splash',x,-3.435,-2.075,.748,.573,3.854,.023)
  B('patina',x,-3.45,-.196,.801,.66,.322,.016)
 f.arch('patina',0,-3.49,-1.45,1.28,.255,.345,15,.866)
 for x in (-1.397,1.397):B('splash',x,-3.453,-2.773,.311,.414,2.674)
def davit(f):
 from fittings import hoist
 hoist(f)
 from quaywork import sheave
 sheave(f)
 B=f.box
 f.turn('patina',0,0,[(0,.571),(.515,.571),(.622,.397)],10)
 B('oak',0,0,2.85,.412,.438,5.621,.014,True)
 f.beam('oak',(0,1.19,3.91),(0,-3.59,5.87),.265,.321,.012)
 f.beam('cedar',(0,.041,1.65),(0,-2.86,5.49),.266,.322,.012)
 for z in [1.18,1.45,4.08,4.55,5.38]:B('iron',0,0,z,.46,.48,.137,.012)
 for z in np.arange(1.81,2.39,.056):f.turn('straw',0,0,[(z,.319),(z+.053,.32)],11)
 for s in [-1,1]:
  f.beam('straw',(s*.246,.094,5.527),(s*.148,-3.379,5.822),.046,rounds=6)
  f.beam('straw',(s*.148,-3.379,5.822),(0,-3.4,3.68),.044,rounds=6)
 f.beam('iron',(-.285,-3.397,5.8),(.285,-3.397,5.8),.323,rounds=12)
def landing(f):
 from quaywork import stair_frame
 stair_frame(f)
 for i in range(10):f.box('patina',0,(i-4.5)*.368,.081+.16*i,2.97,.372,.163,.012,True)
 for s in (-1,1):
  f.beam('splash',(1.49*s,-1.8,-.133),(1.49*s,1.8,1.42),.284,.772,.017)
  for i in range(3):f.box('oak',1.376*s,(i-1)*1.691,.592+.736*i,.135,.135,1.121,.012)
  f.beam('cedar',(1.376*s,-1.817,1.088),(1.376*s,1.817,2.676),.122,.15,.012)
def register_parts(lib):
 from estuary import base,landingpad,pier,rope,terminal
 # Absorb NIF scale rounding at the deck seams, leaving post and rail positions intact.
 def deck_bed(f,rails):
  start=len(f.hulls)
  pier(f,rails)
  assert f.hulls[start][3:6]==[3.2,4,.202]
  f.hulls[start][3]+=.001
  f.hulls[start][4]+=.001
 lib.update(Walk=lambda f:deck_bed(f,False),RailCord=rope,EndTie=terminal,Ropewalk=lambda f:deck_bed(f,True),Trestle=base,Turn=landingpad,Bank=bank,Davit=davit,Landing=landing)
 lib['ArcadeSeat']=lambda f:(f.box('oldstone',0,0,-1.056,3.2,3.24,2.079,hit=True),f.box('freestone',0,0,-.104,3.2,3.486,.208,.012))
 lib['QuayCanopy']=lambda f:hip(f,23.56,4.637,.192,1.679,20.1)
def harbour(lib,put,repeat,at,homes):
 register_parts(lib)
 a=-pi/2
 from quaywork import sea_wall
 stairs=sea_wall(at)
 # raised loggia over the western curtain and its lower colonnade
 for j in range(10):
  y=5.9-j*3.2
  if j in (1,2,4,7,9):put('Ivy',-82.996,y-.621,6.417,a,'Port',.757,1,1.283 if j in (1,7) else .82)
  if j in (2,6):put('Standard',-83.018,y-1.156,12.652,a,'Port',.61,.61,.69)
  put('Loggia',-82.717,y,2.603,a,'Port')
  put('Apron',-81.432,y-1.6,6.03,a,'Port')
  put('Rail',-82.635,y-1.6,6.035,a,'Port')
  if 1<=j<=7:
   put('ArcadeSeat',-80.04,y-1.6,14.037,a,'Port')
   put('Loggia',-81.267,y,14.037,a,'Port')
   put('Loggia',-78.843,y,14.037,a,'Port')
 for x in [-81.267,-78.843]:put('Order',x,-19.7,14.037,a,'Port')
 put('Order',-82.717,-26.1,2.603,a,'Port')
 put('QuayCanopy',-80.04,-8.49,17.42,a,'Port')
 for y in [-27,10]:put('Apron',-81.18,y,2.60,0,'Port',1.2,1.267)
 for idx,(y,L,head) in enumerate(stairs):
  put('Landing',-90.147,y,1.01,a,'Port')
  repeat('Walk',(-91.987,y),(-91.987-L,y),1.02,4,'Port',-pi/2,1.042)
  if head:
   # Butt both arms against the uninterrupted spine instead of layering boards.
   for sign in (-1,1):
    put('Walk',-91.987-L+1.21,y+sign*3.282,1.02,0,'Port',.94,.809,1)
 # Branch to the northwestern mud bars. Keep the central channel west of the pier heads open.
 route=[(-86,22),(-89,30),(-101,35),(-115,32),(-130,39),(-139,54),(-151,60),(-162,51),(-156,33),(-140,25),(-130,39)]
 lines=[route,[(-140,25),(-134,11),(-137,0)],[(-156,33),(-162,15),(-156,4),(-137,0)]]
 pads=set();paths={}
 def deck(p,q,z,lodge=False):
  d=math.dist(p,q);n=max(1,round(d/4))
  a=atan2(q[1]-p[1],q[0]-p[0])-pi/2
  def post(k,t,sy=1):
   x,y=np.array(p)*(1-t)+np.array(q)*t
   put(k,x,y,z,a,'Saxhleel',1,sy,1)
  for j in range(n):
   post('Ropewalk',(j+.5)/n,d/(4*n))
   if j:post('RailCord',j/n,d/(4*n))
  if lodge:
   post('EndTie',-.14/d)
   post('RailCord',(.25/n-.07/d),(.14+.5*d/n)/4)
 for j,ln in enumerate(lines):
  paths['Backwater '+str(j+1)]=[[*p,2.59] for p in ln]
  for p,q in zip(ln,ln[1:]):
   unit=(np.array(q)-p)/math.dist(p,q)
   deck(p+unit*1.26,q-unit*1.26,2.59)
   for knot in [p,q]:
    if knot not in pads:put('Turn',*knot,2.622,atan2(unit[1],unit[0]),'Saxhleel')
    pads.add(knot)
 for j,(x,y,u,v) in enumerate([(-125,49,-130,39),(-143,66,-151,60),(-165,63,-162,51),(-172,43,-162,51),(-146,43,-156,33),(-171,19,-162,15),(-160,-6,-156,4),(-145,13,-134,11),(-126,2,-137,0)]):
  a=atan2(u-x,y-v);A=at(x,y,a,'Saxhleel');A('Saxhleel');A('Leaf',0,-3.204)
  A('Trestle')
  paths['Lodge '+str(j+1)]=[[u,v,2.622],[x+3.83*sin(a),y-3.83*cos(a),2.6]]
  deck((x+3.95*sin(a),y-3.95*cos(a)),(u-1.285*sin(a),v+1.285*cos(a)),2.594,True)
  homes.append(dict(name='Reed lodge '+str(j+1),centre=[x,y,2.6],yaw=a,doors=[[x+3.204*sin(a),y-3.204*cos(a),2.6,a]],levels=1,style=['reed']))

 Path('survey/walks.json').write_text(json.dumps(paths,indent=1))

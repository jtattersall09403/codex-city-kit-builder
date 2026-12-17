from streets import *
from tidal import bank,landing,walk
from cranelift import davit
def register_parts(lib):
 from estuary import base,landingpad,pier,rope,terminal
 # Absorb NIF scale rounding at the deck seams, leaving post and rail positions intact.
 def rope_bed(f):
  start=len(f.hulls)
  pier(f,True)
  assert f.hulls[start][3:6]==[3.2,4,.202]
  f.hulls[start][3]+=.001
  f.hulls[start][4]+=.001
 lib.update(Walk=walk,RailCord=rope,EndTie=terminal,Ropewalk=rope_bed,Trestle=base,Turn=landingpad,Bank=bank,Davit=davit,Landing=landing)
 lib['ArcadeSeat']=lambda f:(f.box('oldstone',0,0,-1.056,3.2,3.24,2.079,hit=True),f.box('freestone',0,0,-.104,3.2,3.486,.208,.012))
 import watchwalk
 watchwalk.register(lib)
 lib['QuayCanopy']=lambda f:watchwalk.framed_hip(f,7)
def harbour(lib,put,repeat,at,homes):
 register_parts(lib)
 a=-pi/2
 from quaywork import sea_wall
 stairs=sea_wall(at)
 import watchwalk
 watchwalk.install(put)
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

"""Working moorings. All site coordinates live in plans/moorings.json.
The berth frame has +Y seaward and its origin at the edge of the high walk.
The rig frame starts at the existing mast socket on the deck.
"""
from fabric import *
from estuary import binding,plank
from functools import partial

def cord(f,start,end,d=.054,sag=.08,n=5,mat='cord'):
 # A single continuous lead, with the eye of each end at its specified point.
 p,q=map(np.asarray,(start,end));w=unit(q-p)
 x=unit(np.cross(w,[0,1,0] if abs(w[1])<.93 else [1,0,0]))
 y=np.cross(w,x)
 from polish import circle
 count=5 if f.lod or f.lean and d<.05 else 6 if f.lean else circle(.5*d,12,mat)
 section=[(x*cos(a)+y*sin(a))*d*.5 for a in np.arange(count)*tau/count]
 rows=[]
 for t in np.linspace(0,1,(2 if f.lod and n>1 else n)+1):
  c=p+t*(q-p)-[0,0,4*t*(1-t)*sag]
  rows.append([tuple(c+off) for off in section])
 from worked import _perimeter,_band
 edge=_perimeter(rows[0]);dist=0.
 for l,r in zip(rows,rows[1:]):
  h=dist+math.dist(l[0],r[0])
  _band(f,mat,l,r,edge,dist,h,(0.,0.));dist=h
 for c,row,side in ((p,rows[0],-1),(q,rows[-1],1)):
  for j,v in enumerate(row):f.face(mat,(c,row[j-1],v)[::side])

def yard(f,z,half,bays,depth):
 # The yard is lashed forward of the mast. One continuous scalloped bundle
 # with a crease over the yard and seizings around both spar and canvas.
 x=-.283
 f.beam('drift',(x,-half,z),(x,half,z),depth*.316,rounds=12)
 span=half-.265
 for s in [-1,1]:
  cord(f,(0,0,z+depth*2.382),(x,s*(half-.104),z),.072,.117)
  f.beam('bronze',(x,s*(half-.213),z),(x,s*(half-.134),z),depth*.354,rounds=10)
 n=4 if f.lod else 10
 m=8 if f.lod else 20
 rings=[]
 def profile(t,a):
  u=math.sin(pi*t)**2
  v=.5+.5*math.cos(3*a+1.767*t)
  d=depth*(.207+.158*u*(1+.21*sin(2.378*t)))
  r=depth*(.171+.117*u+.022*cos(t*1.22))*(.93+.07*v+.071*sin(a*6+t*2.1))
  return (x+r*cos(a)-depth*.058*u,-span+2*span*t/bays,z-.095-d+sin(a)*(-d-.071))
 for j in range(n*bays+1):rings.append([profile(j/n,a) for a in np.arange(m)*tau/m])
 f.loft('plaster',rings,(.375,.612))
 for j in range(bays+1):
  y=-span+2*span*j/bays
  f.beam('cord',(x,y-.046,z-.162*depth),(x,y+.046,z-.162*depth),.716*depth,rounds=12)
  if not f.lod:
   f.beam('cord',(x,y+.056,z-.162*depth),(x,y+.094,z-.162*depth),.69*depth,rounds=12)
 # The yard rests in a cross-drilled saddle even above the masthead taper.
 f.box('drift',-.15,0,z,.337,.391,.236,.024)
 f.beam('iron',(-.143,-.228,z),(-.143,.228,z),.103,rounds=8)
 with f.at(-.124,0,z-.147,axes=np.diag([1.,.683,1.])):binding(f,0,0,0,.288,5)

def rig(f):
 # Two partners hold the standing mast. A strip of clearance remains between
 # the chainplates and the boarding break. Every ratline ends on its shroud.
 f.socket('mast',0,0,0)
 f.turn('drift',0,0,[(-.034,.225),(.594,.209),(7.92,.174),(10.247,.153),(12.094,.125),(12.311,.088)],14)
 f.hit(0,0,6,.356,.356,12)
 for z,r in [(.217,.264),(.441,.245),(1.45,.228),(8.713,.201),(9.404,.193),(11.618,.169),(12.061,.185)]:
  f.turn('bronze',0,0,[(z,r-.016),(z+.031,r),(z+.129,r),(z+.152,r-.021)],12)
 f.turn('oak',0,0,[(11.765,.168),(11.878,.238),(11.954,.233),(12.031,.158)],9)
 yard(f,9.11,5.683,9,1.069)
 for s in [-1,1]:
  # Forestays lead into their own deck sockets forward of the hatch.
  f.turn('drift',-5.134,.891*s,[(-.021,.091),(.56,.109),(.641,.141)],9)
  binding(f,-5.134,.891*s,.31,.119,3)
  cord(f,(0,0,11.89),(-5.134,.891*s,.398),.074,.089,6)
  # Stern stay terminates forward of the cabin return on the deck edge.
  f.turn('drift',5.581,2.212*s,[(-.011,.094),(.56,.099),(.621,.125)],9)
  binding(f,5.581,2.212*s,.322,.108,3)
  cord(f,(0,0,11.729),(5.581,2.212*s,.39),.067,.063,6)
  # Double chainplate with deadeyes bolted through its cheeks.
  f.box('drift',-.416,s*2.085,.342,1.536,.172,.193,.014)
  def stay(t,u):
   return (u*(1-.923*t),s*(2.086-2.027*t),.743+(9.655-.743)*t)
  for u in [-1.018,-.621,-.224,.173]:
   f.box('iron',u,2.089*s,.295,.088,.193,.594,.008)
   f.beam('drift',(u,s*1.974,.667),(u,s*2.203,.667),.319,rounds=10)
   f.beam('bronze',(u,s*1.949,.667),(u,s*2.227,.667),.094,rounds=9)
   cord(f,stay(0,u),stay(1,u),.066,0,1)
  if not f.lod:
   for t in np.arange(.041,.769,.036):
    cord(f,stay(t,-1.018),stay(t,.173),.039,.034,2)
  cord(f,(-.28,s*5.524,9.11),(-1.04,s*2.119,.667),.066,.244,6)
 # Bowsed halyards and sheave below the cap.
 for x in (-.229,.229):
  f.beam('oak',(x,-.137,10.16),(x,.137,10.16),.368,rounds=10)
  f.beam('bronze',(x,-.165,10.16),(x,.165,10.16),.093,rounds=9)
  cord(f,(x,.037,10.29),(x,.108,.312),.057,0,1)
 f.box('drift',0,.15,.303,.691,.174,.127,.014)

def topyard(f):
 # Additional short head spar on the tall coast trader only.
 f.turn('drift',0,0,[(11.747,.132),(12.316,.111),(15.117,.085)],10)
 yard(f,13.196,3.527,6,.692)
 f.turn('bronze',0,0,[(14.822,.101),(14.91,.173),(15.032,.172),(15.253,.04)],10)
 for s in [-1,1]:
  cord(f,(-.283,s*3.415,13.196),(-.283,s*5.471,9.11),.052,.077)

def register_parts(lib):
 import boarding
 boarding.register(lib)
 lib.update(Rig=rig,HeadSpar=topyard,PileLight=lightpile,LowStage=ledge,Wherry=partial(ferry,hood=False),Ferry=partial(ferry,hood=True))

def belay(craft,side):
 if craft=='TailRaft':return (side*1.265,1.965,1.041)
 if craft=='Ferry':return (side*1.248,1.816,1.041)
 return (side*1.263,1.84,1.041)

def ledge(f):
 # Three 184 mm drops, including a broad landing between two water piles.
 for y,z,d in ((.191,-.184,.405),(.586,-.368,.406),(1.476,-.552,1.386)):
  if f.lod:f.box('drift',0,y,z-.073,2.652,d,.146)
  else:
   n=6 if d>1 else 2
   for j in range(n):plank(f,y+d*((j+.5)/n-.5),2.652,d/n,z,lap=j<n-1)
  f.hit(0,y,z-.071,2.648,d,.142)
 for s in [-1,1]:
  x=1.202*s
  f.turn('drift',x,1.903,[(-8,.176),(-.68,.134),(.267,.128),(.308,.113)],9)
  f.hit(x,1.903,-.374,.221,.221,1.318)
  # Bear the two short upper treads on the sloping cheek.
  f.beam('oak',(x,-.397,-.126),(x,.997,-.791),.203,.236,.012)
  f.beam('drift',(x,.572,-.739),(x,2.203,-.739),.174,.179,.008)
  f.beam('drift',(x,.278,-.542),(x,1.907,-1.722),.162,.174,.009)
  binding(f,x,1.903,-.043,.133,4)
  for craft in CRAFT:
   u,v,w=belay(craft,s)
   f.socket('bitt'+craft,u,v,w-1.02)
  for z in (-.357,.208):f.turn('iron',x,1.903,[(z,.144),(z+.067,.141)],10)
 f.box('drift',0,-.098,-.289,2.735,.18,.185,.006)
 f.box('oak',0,1.901,-.91,2.726,.199,.209,.011)
 f.socket('berth',0,1.476,-.552)

def ferry(f,hood):
 _ferry(f,hood)
 # The sole and the thwarts carry whoever steps aboard; the hood does not.
 from lite.collide import carry
 carry(f,below=.7,skin=.05,pitch=.125,least=.4)
def _ferry(f,hood):
 # A broader dugout with end frames, thwart knees and a projecting steering
 # yoke. The covered run has a lashed reed half-hoop over the aft well.
 from marshboats import dugout
 L,W=(8.067,2.087) if hood else (7.144,1.84)
 dugout(f,L,W)
 for s in (-1,1):
  x=s*.309*L;w=W*.368
  f.beam('oak',(x,-w,.32),(x,w,.32),.104,.117,.012)
  for t in (-1,1):
   f.beam('cedar',(x,t*w,.358),(x-.451*s,t*(w+.105),.202),.097,.086,.009)
   f.turn('drift',x,t*w,[(.132,.061),(.528,.059),(.568,.084)],8)
  f.box('drift',x,0,.366,.36,W*.702,.093,.008)
 x=.318*L
 f.beam('drift',(x,.118,.49),(x,W*.641,.49),.096,rounds=8)
 if not hood:
  # Foremast stepped in the keelson. Empty lugsail yard secured alongside.
  u=-.309*L
  f.turn('drift',u,0,[(-.192,.081),(.37,.094),(4.59,.061),(4.744,.034)],8)
  f.beam('oak',(u-.314,-.098,1.103),(u+.31,-.089,3.73),.104,rounds=8)
  binding(f,u,0,.462,.093,3)
  binding(f,u,-.061,2.348,.122,4)
  # Lead above the boarding headspace at x=-.342 m, forward of centre.
  # Opposite leads leave separate sides of the masthead whipping.
  binding(f,u,0,4.381,.069,3,seat=.046)
  for s in (-1,1):
   cord(f,(u,s*.024,4.51),(.309*L,s*W*.368,.493),.038,.088)
  return
 def bow(x,t):
  a=pi*t
  return (x,.887*cos(a),1.272+.582*sin(a))
 for u in [.364,1.348,2.344]:
  for s in [-1,1]:
   f.beam('oak',(u,.87*s,.218),(u,.887*s,1.284),.094,.082,.006)
   binding(f,u,.887*s,1.079,.062,3)
  if not f.lod:
   for j in range(10):f.beam('oak',bow(u,j/10),bow(u,(j+1)/10),.053,.062,.006)
 for s in (-1,1):f.beam('drift',(.334,s*.882,1.229),(2.407,s*.882,1.229),.117,rounds=8)
 if not f.lod:
  from fibre_stock import bent_mat
  return bent_mat(f,.287,2.472,1.272,.582,.887,(.364,2.344))
 for k in range(10):
  a=k/10;b=(k+1)/10
  pts=(bow(.287,a),bow(.287,b),bow(2.472,b),bow(2.472,a))
  for order in (1,-1):f.face('rush',pts[::order])

def lightpile(f):
 # Cribbed dolphins mark the channel in front of the landing, including
 # an inboard cheek mortised onto the edge stringer.
 from fittings import lantern
 f.turn('drift',0,0,[(-7.3,.218),(.585,.176),(1.442,.165),(3.186,.139),(3.427,.122)],12)
 f.hit(0,0,.166,.269,.269,6.439)
 for s in (-1,1):
  f.beam('drift',(s*.632,-.28,-6),(s*.179,-.039,1.887),.278,rounds=9)
  f.beam('oak',(s*.68,-.049,.779),(0,-.096,1.634),.119,.149,.011)
  f.beam('oak',(0,0,2.894),(0,s*.538,3.184),.104,.085,.011)
 f.box('drift',0,-.053,.733,1.555,.156,.164,.009)
 f.box('oak',0,0,3.226,.176,1.464,.157,.018)
 binding(f,0,0,.28,.181,3)
 # Lashing bears against the tapered pin between the crossbeam and end grain.
 with f.at(0,0,3.306,axes=np.diag([1.,1.,.811])):binding(f,0,0,0,.127,3)
 for z in (1.363,1.74):
  with f.at(0,-.028,z,axes=np.diag([1.,.498,1.])):binding(f,0,0,0,.344,3)
 with f.at(0,.557,2.68):lantern(f)

# Draft includes the binding tails below the raft logs.
CRAFT={'Canoe':(6.32,1.31,.337),'TailRaft':(4.,1.52,.14),'Wherry':(7.144,1.84,.337),'Ferry':(8.067,2.087,.337)}

def landing(A,craft='Wherry',light=False,*,shoe=True,host=False,legacy=False):
 """Moored craft with fitted low step, origin on the outer pier edge.
 +Y points into the river, deck at 1.02m, water at 0.
 Centre on a Walk joint so the pile clears the step. host adds the
 measured pair here. Omit shoe on a shore-only service landing.
 """
 from waterside import line
 if craft not in CRAFT:raise ValueError('invalid low landing vessel')
 L,B,draft=CRAFT[craft];reach=2.31+B*.5
 A(craft,0,reach);A('LowStage',0,0,1.02)
 import boarding
 if shoe:boarding.fit(A,craft,2.169,.468)
 if host:
  for x in (-2,2):A('Walk',x,-1.6,1.02,pi/2)
 for s in (-1,1):
  if legacy:
   tie=(s*1.407,reach-.77,.211) if craft=='TailRaft' else (s*.496*L,reach,.502)
   line(A,(s*1.202,1.903,1.041),tie,legacy=True)
  else:
   # The line rises to the projecting stem above the top strake.
   # Lead off the outboard quadrant of the belaying pile so it cannot
   # saw into the corner of the stage or the hood's last hoop.
   if craft=='TailRaft':
    tie=(s*1.407,reach-.716,.201)
   else:
    from marshboats import stem_tie
    u,v,w=stem_tie(L)
    tie=(s*(.496*L+u),reach+v,w)
   line(A,belay(craft,s),tie,diameter=.044)
 if light:A('PileLight',-1.884,.038)
 return L,B,draft,reach

def install(lib,put,scene):
 # The fleet record and the new landing routes use the same support datums.
 # Slot order of previously reserved doors, furniture and buildings stays fixed.
 from waterside import line
 record=Path('survey/fleet.json');track=Path('survey/walks.json')
 fleet=json.loads(record.read_text());walks=json.loads(track.read_text())
 plan=site_plan('moorings.json')
 old={n for n,*_ in plan['faces']}
 fleet=[b for b in fleet if b['name'] not in old]
 for k,x,y,z,a,name,*_ in tuple(scene):
  if k=='Rig' and name=='Soulrest coaster':put('HeadSpar',x,y,z,a,name)
 for x,y,b in plan['lights']:put('PileLight',x,y,0,math.radians(b),'Port')
 for name,key,x,y,angle in plan['faces']:
  a=math.radians(angle)
  def point(u,v,w):
   X,Y=around(u,v,a);return [x+X,y+Y,w]
  def A(k,u=0,v=0,w=0,b=0,sx=1,sy=1,sz=1):put(k,*point(u,v,w),a+b,name,sx,sy,sz)
  L,B,draft,reach=landing(A,key)
  route=[point(0,t,z) for t,z in ((-1.35,1.02),(-.026,1.02),(.832,.468),(1.48,.468))]
  walks[name+' stage']=route
  fleet.append(dict(name=name,type=key,centre=point(0,reach,0),yaw=a,length=L,beam=B,draft=draft,stage=route[-1]))
 record.write_text(json.dumps(fleet,indent=1));track.write_text(json.dumps(walks,indent=1))
 from waterside import fitted
 lib.update({k:fitted(k) for k,*_ in scene if k.startswith('Painter_')})

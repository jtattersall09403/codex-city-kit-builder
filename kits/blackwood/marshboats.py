"""Shallow work craft and visiting twin-hull houseboat. All mooring coordinates in metres."""
from estuary import *
# Whole-cell water penetrates any open well below datum. A raised sole
# follows the sheer over sealed bilges. Keep the original outside section.
SOLE=.124
def _boards(f,a,c,count):
 # A continuous dark bed already closes the well. Separate bevelled board
 # edges seat on it, narrowing toward the stems without a slit to the water.
 def arris(section,j):
  x,w,z=section[5]
  high=2*w*(.5-j/count)
  low=2*w*(.5-(j+1)/count)
  return [(x,high-.001,z),(x,high-.004,z+.014),
          (x,low+.004,z+.014),(x,low+.001,z)]
 # Unroll the 14 mm rise and 3 mm run across each cut edge.
 cut=hypot(.014,.003)-.003
 shift=(cut,0,0,-cut)
 for j in range(count):
  p,q=arris(a,j),arris(c,j)
  for k in range(3):
   face=[p[k],p[k+1],q[k+1],q[k]]
   uv=[(point[1]+shift[h],point[0]) for point,h in zip(face,(k,k+1,k+1,k))]
   f.face('drift',face,(.143*j,.317*j),uv=uv)

def stem_tie(l):
 # The hooded ferry's last hoop requires an outward lead. The line
 # seats on the forward quadrant of the slanted stem binding.
 return (.156,-.042,.85) if l==8.067 else (.072,0.,.694)

def dugout(f,l=6.32,b=1.31):
 n=18 if not f.lod else 10
 def station(t):
  w=b*.5*(1-.864*abs(t)**2.6);z=.361+.268*abs(t)**3
  # shell and hollow interior. Transverse section winds outwards.
  h=-.337+.184*abs(t)**4
  floor=SOLE+.060*abs(t)**4-(0 if f.lod else .014)
  return [(t*l*.5,w*u,v) for u,v in [(-.622,h),(.622,h),(.928,z*.32),(1,z),(.77,z),(.747,floor),(-.747,floor),(-.77,z),(-1,z),(-.928,z*.32)]]
 sections=[station(t) for t in np.linspace(-1,1,n+1)]
 for a,c in zip(sections,sections[1:]):
  for j in range(10):
   k=(j+1)%10
   pts=[a[j],a[k],c[k],c[j]]
   f.face('drift' if j in (0,1,2,8,9) else 'oak',pts,uv=[(p[2] if abs(a[j][2]-a[k][2])>.01 else p[1],p[0]) for p in pts])
  for j in [3,8]:f.beam('cedar',a[j],c[j],.068,rounds=6)
 # The curved sides narrow to cut end grain on either side of the
 # projecting stem post. Close the concave end with five convex faces.
 for s,p in [(-1,sections[0]),(1,sections[-1])]:
  for row in [(0,1,5,6),(1,2,5),(2,3,4,5),(9,0,6),(9,6,7,8)]:
   f.face('drift',[p[j] for j in row[::s]])
  with f.at(l*.496*s,0,.069):
   f.box('drift',0,0,.189,.093,.184,.776,.019)
   f.beam('drift',(0,0,.491),(.217*s,0,.894),.132,rounds=7)
   f.beam('lozenge',(.205*s,0,.842),(.096*s,0,1.067),.128,rounds=6)
   binding(f,0,0,.363,.117)
   if l<10:
    u,v,w=stem_tie(l)
    f.socket('bitt',s*u,v,w-.069)
    if not f.lod:
     p,h,R=f._beam_frame((0,0,.491),(.217*s,0,.894))
     with f.at(*p,axes=R):
      binding(f,0,0,h*(w-.56)/.403-.044,.071,2,seat=.056)
 for t in [-.727,-.332,0,.332,.727]:
  p=station(t)
  f.beam('drift',p[5],p[6],.024 if f.lod else .052,.078)
  for j,k in [(5,4),(6,7)]:f.beam('drift',p[j],p[k],.074,.043)
  if abs(t)>.7:f.box('drift',t*l*.5,0,.293,.172,b*.685,.092,.014)
 f.hit(0,0,-.238,.87*l,b*.688,.161)
 for s in [-1,1]:f.hit(0,s*b*.407,.064,l*.716,.108,.642)
 # Inboard collision is independent of the existing keel and outer rails.
 # Its ends follow the hull taper without projecting past the side boxes.
 top=SOLE+.006
 for x,span,width in [(0,.45,.688),(-.291,.132,.514),(.291,.132,.514)]:
  f.hit(l*x,0,top-.032,l*span,b*width,.064)
 if not f.lod:
  count=2*round(b*.747/.37)+1
  for a,c in zip(sections,sections[1:]):_boards(f,a,c,count)
def _raft_mat(f,count=10,pitch=.274,width=1.46,top=.161):
 # A bound base weave laps every gap between replaceable cross strips.
 # Its underside beds in the log crowns. Keep the outer logs exposed.
 if count<2 or pitch<=.024 or width<=.08:raise ValueError('invalid raft mat')
 f.box('wicker',0,0,top-.043,count*pitch+.004,width+.014,.028,.004)
 for j in range(count):
  f.box('wicker',pitch*(j-(count-1)/2),0,top-.023,pitch-.005,width,.046,.006)
def raft(f):
 for j in range(8):
  y=(j-3.5)*.189
  f.beam('drift',(-1.825+f.r.uniform(-.12,.091),y,.022),(1.99+f.r.uniform(-.124,.079),y,.022),.208,rounds=9)
  for s in (-1,1):
   for k in [-1,0,1]:f.beam('cord',(s*1.407+k*.052,y-.093,.243),(s*1.407+k*.052,y+.093,-.121),.049,rounds=6)
 for x in [-1.407,1.407]:f.beam('oak',(x,-.792,.144),(x,.792,.144),.143,rounds=7)
 for s in (-1,1):
  for t in (-1,1):
   f.socket('bitt',s*1.407,t*.716,.201)
   if not f.lod:
    with f.at(s*1.407,t*.736,.144,axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])):
     binding(f,0,0,-.044,.076,2,seat=.06)
 _raft_mat(f)
 f.hit(.033,0,.013,3.75,1.45,.284)
def deck(f):
 for x in [-3.68,-2.29,-.93,.933,2.29,3.68]:
  f.beam('drift',(x,-2.32,.593),(x,2.32,.593),.23,rounds=8)
  for y in [-1.58,1.58]:
   # Bed the cross-tree on the rising gunwales of the paired dugouts.
   t=abs(x)/5.125
   seat=.361+.268*t**3
   width=1.637*(1-.864*t**2.6)
   f.box('oak',x,y,(seat+.492)/2,.22,width+.066,.520-seat,.008)
   for j in [-1,0,1]:
    f.beam('cord',(x+j*.053,y-.248,.383),(x+j*.053,y+.166,.712),.041,rounds=5)
 for y in [-2.121,-.73,.73,2.121]:f.box('drift',0,y,.741,8.264,.137,.178,.013)
 for j in range(34):
  with f.at(a=pi/2):plank(f,(j-16.5)*.242,4.524,.242,.914,lap=j<33)
 f.hit(0,0,.719,8.21,4.532,.399)
 for y in [-2.198,2.198]:
  for x in [-3.68,-2.89,-.815,1.93,3.68]:
   f.turn('drift',x,y,[(.64,.087),(1.302,.078)],8)
   binding(f,x,y,.99,.091,3)
   if abs(x)==3.68 and y>0:f.socket('bitt',x,y,1.104)
  for x,u in [(-3.68,-2.89),(-2.89,-.815),(-.815,1.93),(1.93,3.68)]:
   if y>0 and u==-.815:continue
   f.beam('drift',(x,y,1.052),(u,y,1.052),.102,rounds=7)
 for x in [-3.688,3.688]:
  for y in [-1.58,1.58]:
   for j in [-1,0,1]:f.beam('cord',(x+.176,y+j*.056,.47),(x-.15,y+j*.056,.47),.052,rounds=6)
def reedcabin(f):
 from reed_stock import sheaf, splint
 B=f.box
 for s in (-1,1):
  B('wicker',s*1.133,0,1.264,.754,.162,2.527,hit=True)
  B('wicker',s*1.441,1.836,1.244,.137,3.672,2.49,hit=True)
  B('drift',s*.845,-.147,1.183,.196,.227,2.366,.011)
  for y in [0,1.814,3.597]:
   f.turn('drift',1.484*s,y,[(0,.126),(2.615,.119)],10)
   binding(f,1.484*s,y,1.734,.151,seat=.11)
  # The same two light screens as the cabin cell. Keep the dyed belt
  # below their sill, and the centre post in the mullion gap.
  B('lozenge',1.514*s,1.838,.799,.067,3.664,.389)
  for mid in [.887,2.662]:
   with f.at(s*1.526,mid,1.329,s*pi/2):
    B('quarry',0,0,0,1.514,.047,.546)
    f.socket('screen',0,0,0)
    for sign in (-1,1):
     B('drift',0,-.026,sign*.306,1.641,.091,.081,.009)
     B('drift',sign*.79,-.034,0,.077,.068,.565,.008)
    if not f.lod:
     for i in range(5):
      x=(i-2)*.297
      for sign in (-1,1):
       f.beam('cord',(x-.149,-.052,-sign*.273),(x+.149,-.052,sign*.273),.023,rounds=5)
 B('wicker',0,3.614,1.255,2.962,.156,2.505,hit=True)
 B('lozenge',0,-.109,2.395,2.986,.171,.223)
 B('drift',0,-.061,2.612,3.224,.213,.234,.013)
 for j in range(2):
  a=j*.739
  def corners(z,w,d):return [(w*x,1.804+d*y,z) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  f.loft('rush',[corners(2.26+a,2.066-j*.532,2.553-j*.611),corners(3.142+a,1.395-j*.512,1.917-j*.541)])
  if not f.lod:
   for s in [-1,1]:
    for i in range(33-8*j):
     x=(i-16+j*4)*.129
     sheaf(f,(x,1.803+s*(2.59-j*.611),2.29+a-f.r.uniform(.023,.218)+(.056 if s<0 and not j else 0)),(x*.688,1.803+s*(1.937-j*.531),3.14+a),.134)
 B('drift',0,1.804,3.916,1.948,2.948,.147,.018)
 for x in [-.879,.879]:
  for y in [.42,3.193]:B('drift',x,y,4.357,.092,.092,.864)
  if x>0:B('drift',x,1.807,4.64,.084,2.819,.089)
  else:
   for y in [.865,2.701]:
    B('drift',x,y,4.64,.084,.92,.089)
    B('drift',x,2*y-(.42 if y<1 else 3.193),4.35,.09,.09,.82)
 for y in [.42,3.193]:B('drift',0,y,4.64,1.848,.095,.089)
 # Hip skirts on both cheeks. Shed split and curled ends past the underlying mat.
 if not f.lod:
  for s in [-1,1]:
   for i in range(47):
    y=1.804+(i-23)*.109
    sheaf(f,(s*2.062,y,2.258-f.r.uniform(.028,.18)),(s*1.331,1.804+(y-1.804)*.74,3.122),f.r.uniform(.114,.149))
   for i in range(80):
    v=f.r.uniform(-1,1)
    for x,y in [(s*2.09,v*2.54),(v*2.04,s*2.62)]:
     # Clip the front tails above the return to the companionway, retaining loose tips.
     hem=2.228 if y< -2.53 and abs(x)<1.98 else 2.099
     splint(f,'straw' if i%5==0 else 'rush',(x,1.804+y,hem+f.r.uniform(-.142,.14)),(x*.91,1.804+y*.92,2.59),.029)
 for s in [-1,1]:
  for x in [.91,1.49]:
   for z in [.116,1.822,2.013]:binding(f,x*s,-.133,z,.151,3,seat=.085)
  B('lozenge',1.209*s,-.105,1.49,.596,.093,.514)
  f.beam('drift',(s*.892,-.167,1.87),(s*1.313,-.163,2.371),.133,rounds=7)
  for y in [0,1.814,3.597]:
   f.beam('drift',(s*1.502,y,1.821),(s*1.896,y,2.391),.104,rounds=7)
   binding(f,1.484*s,y,.156,.145,seat=.11)
  B('drift',1.513*s,1.831,.103,.193,3.746,.171,.013)
 # outside of sheltered port cheek. Ladder climbs to the edge of the upper rack.
 for y in [1.397,2.148]:
  f.beam('drift',(-2.142,y,.006),(-2.156,y,2.384),.113,rounds=8)
  f.beam('drift',(-2.156,y,2.384),(-.923,y,4.169),.116,rounds=8)
  f.beam('drift',(-2.14,y,1.823),(-1.474,y,1.823),.092)
  for z in [.14,1.868,2.313]:binding(f,-2.148,y,z,.066,2,seat=.044)
 for i in range(14):
  z=.24+.277*i;x=-2.204+.7*max(z-2.41,0)
  f.beam('oak',(x,1.291,z),(x,2.254,z),.105,rounds=7)
 for x in [-.879,.879]:
  for y in [.42,3.193]:
   binding(f,x,y,4.513,.077,3,seat=.04)
   binding(f,x,y,4.03,.075,2,seat=.04)
 for i in range(13):B('oak',0,.48+i*.219,4.003,1.984,.208,.044,.005)
 f.socket('load',0,-.099,0)
def cleat(f):
 f.socket('bitt',0,0,.349)
 f.turn('drift',0,0,[(-6.4,.169),(.52,.118),(.61,.106)],9)
 binding(f,0,0,.258,.135,4)
def register_parts(lib):
 lib.update(Slip=slip,Canoe=dugout,Float=lambda f:dugout(f,10.25,1.637),TailRaft=raft,ReedCabin=reedcabin,TwinDeck=deck,Stake=cleat)
def install(lib,put,at,boats,ties):
 from portcraft import CRAFT
 register_parts(lib)
 name='Tide-Born visitor'
 x,y=-99.41,11.59
 A=at(x,y,0,name,0)
 for s in [-1,1]:A('Float',0,s*1.58)
 A('TwinDeck');A('ReedCabin',-.314,0,.913,-pi/2);A('Leaf',-.413,0,.913,-pi/2)
 A('BoardStrip',-1.92,2.057,.936,0,1,.532)
 ties(name,[((x-3.68,y+2.198,1.104),(-102.612,14.473,1.265)),((x+3.68,y+2.198,1.104),(-94.112,14.473,1.265))])
 boats.append(dict(name=name,type='visiting twin canoe',centre=[x,y,0],length=10.25,beam=4.782,draft=.337,door=[x-.413,y,.913,-pi/2],boarding=[x-1.92,y+1.87,.918]))
 for j,(kx,ky,t,k) in enumerate([(-101,35,1.178,'Canoe'),(-115,32,4.909,'TailRaft'),(-139,54,.589,'TailRaft'),(-134,11,.393,'Canoe'),(-89,30,.393,'Canoe')]):
  a=t+pi/2
  reach=7.236 if k=='Canoe' else 7.342
  x,y=kx+reach*cos(t),ky+reach*sin(t)
  name='Reed mooring '+str(j+1)
  put('Slip',kx,ky,2.622,t-pi/2,name)
  A=at(x,y,a,name,0);A(k)
  canoe=k=='Canoe'
  # Same shoe, stakes and stem leads as the tested waterside.reedberth.
  import boarding
  boarding.fit(A,k,reach-6.483,.462,pi)
  offset,_,height=stem_tie(6.32)
  anchors=[]
  for s in [-1,1]:
   u=s*(.496*6.32+offset if canoe else 1.407)
   v=1.154
   A('Stake',u,v)
   U,V=around(u,0 if canoe else .716,a);X,Y=around(u,v,a)
   anchors.append(((x+U,y+V,height if canoe else .201),(x+X,y+Y,.349)))
  ties(name,anchors,.044)
  boats.append(dict(name=name,type=k,landing=[kx+5.78*cos(t),ky+5.78*sin(t),.462],centre=[x,y,0],yaw=a,length=CRAFT[k][0],beam=CRAFT[k][1],draft=CRAFT[k][2]))
def slip(f):
 # from a 2.622 m boardwalk. Upper end overlaps the knot, lower end seats just above the water.
 for j in range(12):
  y=1.57+j*.304
  z=-(j+1)*.18
  f.box('drift',0,y,z-.079,2.313,.314,.158,.012,True)
  f.box('oak',0,y+.132,z-.037,2.318,.042,.084,.007)
 for s in [-1,1]:
  x=s*1.151
  f.beam('drift',(x,1.32,-.157),(x,5.228,-2.46),.201,.264,.009)
  # The collision core has no exposed iron. Stop the two rails inside
  # the post heads and keep the binding below the inclined shoulder.
  a=(x,1.568,.693);b=(x,5.218,-1.471)
  f.hit_beam(a,b,.088)
  for y,z in [(a[1],-.12),(3.396,-1.161),(b[1],-2.211),(6.235,-2.211)]:
   f.turn('drift',x,y,[(-8.15,.14),(z+.933,.112)],8)
   binding(f,x,y,z+.485,.113,3,seat=.104)
  f.beam('drift',a,b,.119,.128,.009)
  f.beam('drift',(x,b[1],-1.461),(x,6.24,-1.461),.118,.125,.01)
  f.beam('drift',(x,5.016,-2.327),(x,6.456,-2.327),.154,.154,.008)
 for i in range(6):plank(f,5.169+i*.239,2.388,.239,-2.16,lap=i<5)
 f.hit(0,5.762,-2.241,2.388,1.488,.162)

"""Inner faces of the Saxhleel trestle houses and Giovesse court lean-tos.
The front points down -Y. Datum is the top of the surveyed walking floor.
All stock is cut in metres. No usable Skyrim object is part of this mesh.
"""
from functools import partial
from math import pi,tau,sin,cos,tan,hypot,radians,ceil
import numpy as np
from fabric import site_plan
from estuary import plank
from reedcourt import timber

def _site_rooms():
 # Generic panels, roundhouses and hearths work before a site survey exists.
 return site_plan('reedrooms.json')['rooms']
APOTHEM=3.209
VENTS=(2,4,7,10)
PITCH=pi/6

def stick(f,a,b,d,mat='drift',*,caps=True):
 if mat=='cord' and d<.039:
  # A single triangle closes each cut. Only a weft with known
  # bearings in the end posts may omit both returns.
  ax=np.array(b)-a;ax=ax/hypot(*ax)
  u=np.cross(ax,[0,0,1] if abs(ax[2])<.95 else [0,1,0]);u=u/np.linalg.norm(u)
  v=np.cross(ax,u)
  ring=[d*.577*(u*cos(t)+v*sin(t)) for t in (0,tau/3,2*tau/3)]
  f.loft('cord',[[q+pt for q in ring] for pt in (a,b)],cap=caps)
 else:f.beam(mat,a,b,d,rounds=5 if f.lod or d<.05 else 9)
def lash(f,x,y,z,r,turns=3,axis=2):
 # Alternately opposed crossed turns cinch the twin horizontal wraps.
 if f.lod:return
 from fibre_stock import strand
 d=min(.031,r*.31)
 # Close each binding as a single compressed bundle. The shared
 # valleys replace hidden sidewalls between adjacent turns. The
 # continuous inner return covers the gaps left by a bent stem.
 sides=9 if f.profile!='game' or r>.14 else (8 if r>.1 else 6)
 with f.at(x,y,z,axes=np.roll(np.eye(3),axis-2,axis=0)):
  phase=[f.r.random()*tau for _ in range(turns)]
  angles=np.arange(sides)*tau/sides
  def ring(t,R,a):
   return [(R*cos(u),R*sin(u),d*(t+.64*cos(u-phase[0])+.144*cos(u-a))) for u in angles]
  level=-(turns-1)*.46
  rows=[ring(level-.53,r-d*.365,phase[0])]
  for k,a in enumerate(phase):
   rows.append(ring(level+.028,r+d*.512,a))
   rows.append(ring(level+.48,r+d*(.032 if k+1<turns else -.365),a))
   level+=.92
  f.loft('cord',rows+rows[:1],cap=False)
  if r>.068:
   for sign in (-1,1):
    # One continuous strand for each diagonal. Feed both ends back
    # into the nearest turns rather than leaving mitres open.
    def edge(t):
     a=r+d*(.598-.91*(t/.936)**4)
     return (a*sin(t),a*cos(t),sign*d*t*1.21)
    strand(f,[edge(k*.468) for k in range(-2,3)],d*.542,sides=3)
# The relief moves a big face and the small ones sewn on it up to 4 mm apart, so whatever is laid on cloth stands this far off it.
PROUD=.006
def rings(x,z,w,h,ink,fill):
 """A woven diamond as (cloth, outline in x and z): two rings of thread and their ground, side by side.
 Laid over each other a millimetre apart, the ground came through the thread."""
 ring=lambda pct:[(x-w*pct/2,z),(x,z+h*pct/2),(x+w*pct/2,z),(x,z-h*pct/2)]
 for out,into,mat in ((1,.861,ink),(.861,.473,fill),(.473,.322,ink)):
  a,b=ring(out),ring(into)
  for i in range(4):j=(i+1)%4;yield mat,[a[i],a[j],b[j],b[i]]
 yield fill,ring(.322)
def rhomb(f,x,y,z,w,h,ink='straw',fill='madder',*,layer=.004):
 # One plane over the weave. Positive Y faces the room.
 if f.lod:return
 for mat,piece in rings(x,z,w,h,ink,fill):f.face(mat,[(X,y+max(PROUD,layer),Z) for X,Z in piece])
def sewn(f,x,z,w,h,folds,cloth,ink='straw',fill='madder',*,layer=.0025,creases=()):
 """rhomb() on a folded cloth: `folds` are where it bends, from side to side, and `cloth(x,z)` is how far out it hangs there.
 A piece laid across a crease would sink into the cloth, so it is cut on every line of `creases`, each ((x,z),(x,z))."""
 if f.lod:return
 def parted(ring):
  got=[ring]
  for (x0,z0),(x1,z1) in (*creases,*(((k,z+h),(k,z-h)) for k in folds)):
   if max(x0,x1)<=min(q[0] for q in ring)+1.e-6 or min(x0,x1)>=max(q[0] for q in ring)-1.e-6:continue
   side=lambda q:(x1-x0)*(q[1]-z0)-(z1-z0)*(q[0]-x0)
   out=[]
   for part in got:
    for way in (1,-1):
     keep=[]
     for a,b in zip(part,part[1:]+part[:1]):
      u,v=way*side(a),way*side(b)
      if u>=-1.e-9:keep.append(a)
      if u*v<-1.e-15:t=u/(u-v);keep.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
     if len(keep)>2 and abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(keep,keep[1:]+keep[:1])))>1.e-8:out.append(keep)
   got=out
  return got
 # The same two rings and ground as rhomb(), in one skin over the cloth, each piece cut where the cloth folds.
 for mat,piece in rings(x,z,w,h,ink,fill):
  for part in parted(piece):f.face(mat,[(X,cloth(X,Z)+max(PROUD,layer),Z) for X,Z in part])
def _selvedge(f,L):
 # The weft is nipped in a continuous bound reed at each free side.
 # Oval rather than round, to gather both the inset and raised courses.
 # Set the ends into the low and high rails and alternate the lash bevels.
 n=8 if f.profile=='game' else 14
 for side in (-1,1):
  x=side*(L*.5-.014)
  def section(z,relief=0,slope=0,phase=0):
   return [(x+(.029+relief)*cos(t),.040+(.053+relief)*sin(t),
            z+side*slope*cos(t+phase)) for t in np.arange(n)*tau/n]
  f.loft('cord',[section(.108),section(1.172,.002),section(2.046)])
  # A diagonal cinch at the rails and a cross-lashing in the hand zone.
  for at,fall,phase,mat,lift in ((.791,.014,.27,'madder',.006),
                                 (1.439,-.030,1.14,'cord',.006),
                                 (1.442,.032,1.14,'madder',.010),
                                 (1.949,.018,.47,'madder',.006)):
   f.loft(mat,[section(at+offset,lift,fall,phase) for offset in (-.009,.009)])

def border(f,L,z,h,trim,*,free_ends=False,mounted=False):
 f.box('madder' if trim!='straw' else 'umber',0,.021,z,L,.022,h)
 for s in (-1,1):
  if mounted:f.box('drift',s*L*.5,.033,z,.069,.126,h+.143,.006)
  v=z+s*h*.5
  stick(f,(-L/2,.051,v),(L/2,.051,v),.074)
  if not f.lod:
   reach=L*.5-.014 if free_ends else L*.5
   stick(f,(-reach,.063,v+.044*s),(reach,.063,v+.044*s),.032,'cord',caps=free_ends)
 if f.lod:return
 n=max(2,round(L/.522))
 for i in range(n):
  rhomb(f,(i+.5-n/2)*L/n,.033 if mounted else .043,z,L/n*.944,h*.932,
        'cord','madder' if trim!='straw' else 'umber',layer=.001 if mounted else .004)
def banner(f,x,y,top,w,h,trim):
 # Pinned to the beam, warped at the lower points with individual plied tassels.
 stick(f,(x-w*.63,y,top),(x+w*.63,y,top),.057)
 for s in (-1,1):lash(f,x+s*w*.44,y,top,.033,2,0)
 n=2 if f.lod else 8
 for j in range(n):
  p=[]
  for i in (j,j+1):
   u=i/n-.5;X=x+w*u
   p.append([(X,y,top),(X,y+.057+.017*cos(u*9),top-h+.738*w*abs(u))])
  a,b=p
  q=[a[0],b[0],b[1],a[1]]
  # A separate backing follows the same panel diagonal. Close the hem
  # and edges instead of crossing two reverse-wound nonplanar quads.
  f.face('madder' if trim!='straw' else 'lozenge',q)
  back=[(X,Y-.007,Z) for X,Y,Z in q]
  f.face('straw',[back[0],back[3],back[2],back[1]])
  for i in (0,1,2,3):
   if (i==1 and j<n-1) or (i==3 and j):continue
   k=(i+1)%4
   f.face('straw',[q[k],q[i],back[i],back[k]])
  if f.lod:continue
  X,Y,Z=a[1]
  length=f.r.uniform(.086,.234)
  stick(f,(X,Y,Z+.033),(X,Y,Z-length),.014,'cord')
  if j%2==0:
   f.turn('straw',X,Y,[(Z-length-.101,.036),(Z-length,.015),(Z-length+.028,.022)],6)
 # The worked lozenges are sewn to the cloth: they follow its lean and its folds from column to column, and never stand off it.
 folds=[x+w*(j/n-.5) for j in range(n+1)]
 def cloth(X,Z):
  j=min(n-1,max(0,int((X-folds[0])*n/w+1.e-9)));l,r=(folds[k]-x for k in (j,j+1));s=(X-x-l)/(r-l)
  (yl,zl),(yr,zr)=((.057+.017*cos(q*9/w),h-.738*abs(q)) for q in (l,r))
  # Its two triangles share the line from the left of the rail to the right of the hem.
  d=top-Z;return y+(d*yr/zr if d<=zr*s else yl*(d-zr*s)/zl+yr*s)
 creases=[((folds[j],top),(folds[j+1],top-h+.738*w*abs((j+1)/n-.5))) for j in range(n)]
 for i in range(2):sewn(f,x,top-h*(.241+.383*i),w*.892,h*.356,folds,cloth,'cord','madder',creases=creases)
def panel(f,L,H,trim,vent=False,rise=0,stone=False,*,free_ends=False,mitred=False):
 # Woven panel normal points into +Y. The inner skin sits at Y=0.
 half=L*.5+.027
 f.slab('wicker',[(-half,-.12),(half,-.12),(half,H+rise),(-half,H)],-.073,.146)
 f.hit(0,-.034,min(H,H+rise)*.5,L,.232,min(H,H+rise))
 # A raised rail can show its ends past an angled corner post even
 # when the recessed weft behind it remains captive.
 border(f,L,.493,.532,trim,free_ends=free_ends or mitred)
 for z in (.115,2.047):
  stick(f,(-half,.041,z),(half,.044,z+.009),.107)
 n=max(3,round(L/.322))
 def height(x):return H+rise*(x/L+.5)
 if stone:
  # Captive band of exposed remnant scarp behind the independent plate.
  for j in range(2):
   nblocks=6+j
   for k in range(nblocks):
    f.box('oldstone',(k+.5-nblocks/2)*L/nblocks,.028,H-.217-.342*j,L/nblocks-.008,.119,.332,.022)
 for i in range(1,n):
  x=L*(i/n-.5);end=height(x)-.033
  if vent and abs(x)<.54:end=2.081
  if stone:end-=.712
  if f.lod:continue
  stick(f,(x,.014,.758),(x+f.r.uniform(-.019,.019),.029,end),.048)
  for z in (.827,2.018):
   if i%2:lash(f,x,.019,z,.034,2)
 if not f.lod:
  if free_ends:_selvedge(f,L)
  reach=L*.5-.014 if free_ends else half
  for j in range(19):
   z=.869+j*.061
   stick(f,(-reach,.017,z),(reach,.021,z+f.r.uniform(-.022,.022)),f.r.uniform(.022,.037),'cord',caps=free_ends)
  for i in range(1,n):
   x=L*(i/n-.5)
   for j in (0,1):
    z=.934+((i*3)%7)*.068+j*.622
    # The crossing sinks into the outer reed and the adjacent weft.
    stick(f,(x-.031,.039,z-.083),(x+.032,.038,z+.063),.017,'cord')
    stick(f,(x-.029,.042,z+.085),(x+.031,.041,z-.057),.015,'cord')
 if vent:
  f.box('shadow',0,.046,2.432,1.074,.109,.686)
  f.box('quarry',0,.111,2.432,.954,.042,.574)
  for j in range(7):stick(f,((j-3)*.149,.163,2.111),((j-3)*.148,.161,2.753),.064)
  for s in (-1,1):
   stick(f,(s*.51,.126,2.058),(s*.51,.126,2.829),.098)
   stick(f,(-.614,.132,2.432+s*.318),(.614,.132,2.432+s*.318),.114)
   lash(f,s*.514,.134,2.758,.068)
  f.socket('daylight',0,.247,2.432)
def entry(f,h,offset):
 # Leaf position is independent of wall thickness. Rebate and head overlap
 # the back of the separate 1.48 by 2.28 m load leaf on all four sides.
 f.box('shadow',0,offset-.163,1.147,1.824,.078,2.542)
 f.box('drift',0,-.161,(h+2.249)*.5,1.922,.421,h-2.249,hit=True)
 for s in (-1,1):
  f.box('drift',s*.834,-.127,1.198,.242,.521,2.464,.027,True)
  stick(f,(s*.757,.113,.037),(s*.757,.113,2.338),.079)
  for z in (.19,1.038,2.056):lash(f,s*.836,-.033,z,.181)
 stick(f,(-1.138,.053,2.364),(1.138,.053,2.364),.221)
 f.box('drift',0,-.018,-.048,1.824,.793,.167,.017)
 # Seat the woven band on the room side of the header, ahead of
 # the transverse pole. The end blocks receive both parallel cords.
 L=1.637;z=2.493
 f.box('drift',0,.108,z,L,.182,.23,.008)
 with f.at(y=.184):
  border(f,L,z,.202,'madder',mounted=True)
def floorboards(f,w,d,lodge):
 # A continuous dark substrate receives the riven boards and seals plank gaps.
 f.box('drift',0,0,-.181,w,d,.165)
 f.hit(0,0,-.134,w,d,.268)
 if f.lod:
  f.box('drift',0,0,-.059,w,d,.118)
  return
 with f.at(a=0 if lodge else pi/2):
  if not lodge:w,d=d,w
  n=round(d/.25)
  for i in range(n):
   y=(i+.5-n/2)*d/n
   plank(f,y,w,d/n,f.r.uniform(-.005,.002),'drift' if lodge or i%5 else 'oak')
   for j in (-1,0,1):
    x=j*(w*.5-.59)+f.r.uniform(-.055,.055)
    f.turn('iron',x,y, [(-.018,.018),(.006,.013)],5)
def outshut(f,h):
 w,d,r=h['span'];half=w*.5;end=d*.5
 front=3.392-.54;rear=front+r;trim=h['trim']
 floorboards(f,w,d,False)
 with f.at(0,-end+.087):entry(f,front+.065,-.168)
 with f.at(0,end-.213,0,pi):
  panel(f,w,rear,trim,stone=True)
  for x in (-half+.23,half-.23,0):
   timber(f,(x,.161,.001),(x,.154,rear-.104),.119,bend=.04)
   for z in (.158,.799,rear-.737,rear-.293):lash(f,x,.159,z,.132)
  for z in (rear-.725,rear-.246):
   timber(f,(-half,.14,z),(half,.14,z),.104)
  for x in (-1.415,-.318):
   banner(f,x,.317,rear-.722,.497,1.416,trim)
  timber(f,(-half+.309,.173,rear-.769),(-.009,.162,.071),.083)
 for s in (-1,1):
  with f.at(s*(half-.092),0,0,s*pi/2):
   panel(f,d,(front if s==1 else rear)+.045,trim,rise=s*r,free_ends=True)
   for j in (0,1):
    x=s*(.5-j)*(d-.568)
    H=front+r*(.5+s*x/d)
    timber(f,(x,.076,0),(x,.126,H-.117),.108)
    lash(f,x,.102,H-.361,.125)
   # under-eave light screens above the siding, between tied poles
   for i in range(4):
    x=(i-1.5)*.223
    f.box('quarry',x,.084,front+r*(.5+s*x/d)-.601,.173,.042,.333)
    stick(f,(x-.104,.112,front+r*(.5+s*x/d)-.769),(x-.104,.112,front+r*(.5+s*x/d)-.419),.036)
   stick(f,(-.496,.112,front+r*(.5-s*.496/d)-.768),(.496,.112,front+r*(.5+s*.496/d)-.768),.056)
   timber(f,(-end,.126,front+r*(.5-.5*s)-.366),(end,.126,front+r*(.5+.5*s)-.366),.089)
  with f.at(s*(half+.892)/2,-end+.087):panel(f,half-.866,front+.056,trim)
 # Continuous sloping lining. The outward roof surface starts .26 m above this.
 slope=r/d
 def z(y):return front+(y+end)*slope

 with f.at(a=pi/2):
  f.slab('rush',[(-end-.075,z(-end-.075)-.081),(end+.075,z(end+.075)-.081),(end+.075,z(end+.075)+.107),(-end-.075,z(-end-.075)+.107)],0,w+.14)
 for y in (-end+.11,end-.373):
  timber(f,(-half,y,z(y)-.342),(half,y,z(y)-.342),.135,bend=.027)
 n=ceil(w/.581)
 for i in range(n+1):
  x=(i/n-.5)*(w-.31)
  timber(f,(x,-end,z(-end)-.195),(x,end-.15,z(end-.15)-.195),.096)
  for y in (-end+.226,end-.471,.013):lash(f,x,y,z(y)-.194,.112,4,1)
 if not f.lod:
  for j in range(13):
   y=d*(j/13-.5)
   stick(f,(-half,y,z(y)-.093),(half,y,z(y)-.093),.066)
def mat(f,r,trim):
 # Fixed rush work inset with an unbroken braided margin.
 n=24 if f.lod else 48
 f.turn('madder' if trim!='straw' else 'wicker',0,0,[(.002,r+.067),(.018,r+.051)],n)
 if f.lod:return
 def p(t,d,z):return (d*cos(t),d*sin(t),z)
 # Share the triangular section at each mitre. The rim stays closed
 # without adding two end triangles to every short length of cord.
 for radius in (r+.036,r-.128,.898*r,.39*r,.282*r):
  rows=[[p(i*tau/n,radius+.01327*cos(t),.021-.01327*sin(t))
         for t in (0,tau/3,2*tau/3)] for i in range(n)]
  f.loft('cord',rows+rows[:1],cap=False)
 for i in range(n):
  a=tau*i/n;b=a+tau/n
  stick(f,p(a,r,.021),p(b,r,.021),.023,'straw')
  stick(f,p(a,.665*r,.021),p(b,.665*r,.021),.023,'straw')
  if i%2==0:
   f.face('straw',[p(a,r-.067,.027),p(b,r-.013,.027),p(b+tau/n,r-.067,.027),p(b,r-.117,.027)])
def lodge(f,h):
 R=APOTHEM-.087;span=2*R*tan(pi/12);trim=h['trim']
 floorboards(f,6.707,6.707,True)
 # Reverse the faces of the inner liner so the nave sees the reed surface.
 def ring(z,r,n=36):
  return [(r*cos(a),r*sin(a),z) for a in np.arange(n)*tau/n]
 f.loft('rush',[ring(z,r) for z,r in ((6.148,.457),(5.881,.976),(4.902,2.296),(3.718,3.595))],cap=False)
 f.turn('quarry',0,0,[(6.157,.584),(6.268,.577)],24)
 for i in range(12):
  with f.at(0,0,0,i*PITCH):
   with f.at(0,-R):
    if i:panel(f,span,3.992,trim,vent=i in VENTS,mitred=True)
    else:entry(f,4.062,-.082)
    stick(f,(-span*.52,.043,3.575),(span*.52,.049,3.598),.086)
    # Each post meets a principal rafter and carries two bracing knees.
    x=span/2;y=.065
    timber(f,(x,y,0),(x-.018,y,3.774),.113,bend=.027)
    for z in (.165,.758,2.214,2.461,3.052,3.593):lash(f,x,y,z,.126)
    for s in (-1,1):
     timber(f,(s*x,.09,2.424),(s*.296,.151,3.107),.066,bend=.021)
    timber(f,(-x-.038,.116,3.112),(x+.04,.116,3.112),.142)
    for t in (-.637,.018,.639):lash(f,t,.114,3.111,.157,4,0)
    if i in h.get('banners',(5,8)):banner(f,0,.278,3.072,.554,1.141,trim)
   with f.at(a=pi/12):
    timber(f,(0,-3.246,3.387),(0,-.427,5.957),.112)
    timber(f,(.015,-3.19,3.207),(.019,-2.458,4.095),.082)
    for t in (.29,.53,.773,.931):
     y=-3.246+2.819*t;z=3.387+2.57*t
     lash(f,0,y,z,.125,3,1)
   for j in range(1 if f.lod else 11):
    t=(j+1)/12
    r=3.236-2.79*t;z=3.653+2.383*t
    stick(f,(-r*tan(pi/12),-r,z),(r*tan(pi/12),-r,z),.062)
   stick(f,(0,-.391,5.831),(0,-.39,6.208),.051)
 for z,r in ((5.894,.479),(6.073,.412)):
  for i in range(18):
   a=tau*i/18;b=a+tau/18
   stick(f,(r*cos(a),r*sin(a),z),(r*cos(b),r*sin(b),z),.092)
 if not f.lod:
  for i in range(24):
   with f.at(a=i*pi/12):stick(f,(0,-.934,5.712),(0,-.252,6.144),.035)
 mat(f,h.get('mat',1.538),trim)
def hearth(f,kind,w,d,z,h):
 # Firebrick hearth and a vented, lined collector. The baffle caps the
 # interior cell, leaving an annular passage below the exterior weather cap.
 wall=kind=='fireback';r=min(w,d)*.497
 for s in (-1,1):
  f.box('oak',s*w*.245,0,-.096,.175,d+.181,.214,.021)
 f.turn('patina',0,0,[(0,r+.041),(.099,r+.024),(.167,r-.012)],16)
 f.turn('basalt',0,0,[(.139,r),(.206,r-.03),(z,r-.066)],18)
 if z>.32:
  for j in range(16):
   with f.at(a=(j+.5)*tau/16):f.box('oldstone',0,-r+.093,z/2+.041,.364*r,.156,z-.151,.019)
 f.hit(0,0,z*.5,w-.02,d,z)
 n=16
 for j in range(n):
  with f.at(a=j*tau/n):
   f.box('oldstone',0,-r+.036,z+.025,.393*(r-.042),.118,.147,.018)
 if wall:
  for j in range(7):
   for i in range(4+j%2):
    q=w/(4+j%2)
    f.box('basalt',q*(i+.5-(4+j%2)/2),d*.424,.121+j*.231,q-.004,.189,.231,.019)
  f.hit(0,d*.421,.817,w,.21,1.634)
  for s in (-1,1):
   x=s*(w/2-.119)
   timber(f,(x,-.283,.015),(x,-.28,1.724),.092)
   f.hit(x,-.282,.808,.19,.196,1.616)
   for b in (.185,1.491):lash(f,x,-.28,b,.109,4)
 else:
  for j in range(4):
   with f.at(a=j*pi/2):
    stick(f,(0,-.77,2.158),(0,-2.386,4.271),.038,'iron')
 base=1.668 if wall else 2.169
 top=base+1.071;high=(2.852+h['span'][2]-.13-(h['span'][1]*.5-1.127)*h['span'][2]/h['span'][1]) if wall else 5.945
 high=h.get('flueZ',high)
 n=12 if not f.lod else 8
 def ring(z,r):
  return [(r*cos(a),.132*wall+.863*r*sin(a),z) for a in np.arange(n)*tau/n]
 # Inner hood and flue stay hollow. Open area at the narrowest course ~.095 m².
 size=w*.553
 f.loft('umber',[ring(base,size),ring(base+.212,size-.043),ring(top,.284),ring(high,.265),ring(high,.194),ring(top,.194),ring(base+.144,size-.126),ring(base,size-.093),ring(base,size)],cap=False)
 for b,R in ((base,size),(top,.273),(high-.32,.259)):
  for j,(a,v) in enumerate(zip(ring(b,R),np.roll(ring(b,R),1,axis=0))):stick(f,a,v,.073,'umber')
 # Follow the real trapezoidal faces of the flared hood. A radial
 # frame would lift each diamond away from the elliptical return.
 if not f.lod:
  lo=np.array(ring(base,size))
  hi=np.array(ring(base+.212,size-.043))
  for j in range(n):
   e=lo[j-1]-lo[j];width=np.linalg.norm(e)
   u=e/width
   bot=(lo[j-1]+lo[j])*.5;toprow=(hi[j-1]+hi[j])*.5
   slope=toprow-bot
   out=np.cross(slope,u);out/=np.linalg.norm(out)
   with f.at(*(bot+slope*(.135/.212)),axes=np.column_stack((u,out,np.cross(u,out)))):
    rhomb(f,0,.001,0,min(.269,width*.85),.119,'straw','madder',layer=.001)
 f.socket('fire',0,0,z+.163)
 f.socket('flue',0,.132*wall,high)
def mount(f,kind,w,d,z,h):
 if kind in ('fireback','tray'):return hearth(f,kind,w,d,z,h)
 B=f.box
 if kind=='sling':
  for s in (-1,1):
   X=s*(w/2-.264)
   for t in (-1,1):
    stick(f,(X,t*.229,z),(X,t*.2,4.684),.047,'cord')
   stick(f,(X,-.24,z),(X,.24,z),.099)
  for t in (-1,1):stick(f,(-w/2,t*.137,z+.037),(w/2,t*.137,z+.037),.097)
  return
 if kind=='screen':
  for s in (-1,1):
   timber(f,(s*(w/2-.036),0,0),(s*(w/2-.036),0,z+.106),.081)
  for q in (.188,z):stick(f,(-w/2,0,q),(w/2,0,q),.121)
  B('wicker',0,0,z*.5,w-.128,.078,z-.263)
  with f.at(0,-.024,0,pi):border(f,w-.16,.553,.364,h['trim'],mounted=True)
  f.hit(0,0,z*.5,w,d,z)
  return
 # Through-pegged work surface, supported by short cross bearers and a tension rail.
 f.hit(0,0,z*.5,w,d,z)
 for x in (-w/2+.136,w/2-.136):
  for t in (-1,1):
   y=t*(d/2-.079)
   timber(f,(x,y,0),(x,y,z-.052),.067,bend=.011)
   lash(f,x,y,z-.169,.078)
  stick(f,(x,-d/2,z-.128),(x,d/2,z-.128),.119)
  if z>.716:
   for t in (-1,1):stick(f,(x,-t*(d/2-.066),.203),(x,t*(d/2-.07),z-.177),.079)
 stick(f,(-w/2,0,z*.341),(w/2,0,z*.341),.117)
 n=max(2,round(d/.207))
 for i in range(n):
  B('oak' if kind in ('keys','ledger','chart') else 'drift',0,d*((i+.5)/n-.5),z-.047,w+f.r.uniform(-.021,.022),d/n-.005,.095,.011)
  for s in (-1,1):
   f.turn('iron',s*(w/2-.139),d*((i+.5)/n-.5),[(z-.019,.014),(z+.004,.011)],5)
 # Tall drying and storage frames carry only immovable fabric, rails and
 # sockets. Ingredient baskets, gear, goods and usable tools are separate.
 if kind in ('dry','cloth','cord','reeds','keys','yam','tools','blade','lookout','signal','stitch'):
  screened=kind in ('dry','cloth','stitch')
  upper=z+(.94 if kind in ('lookout','signal') else 1.655 if screened else 1.386)
  lower=upper-(.681 if screened else .458)
  depth=d*.436
  if kind=='signal':upper=1.988;lower=1.812
  for s in (-1,1):
   x=s*(w/2-.083)
   timber(f,(x,depth,z-.11),(x,depth,upper+.124),.064,bend=.013)
   for b in (z+.128,lower,upper):lash(f,x,depth,b,.072)
   stick(f,(x,-d*.37,z-.059),(x,depth,z+.489),.066)
   f.hit(x,depth,(z+upper)/2,.126,.128,upper-z)
  for t in (upper,lower):stick(f,(-w/2-.061,depth,t),(w/2+.061,depth,t),.083)
  if lower<1.872:f.hit(0,depth,(upper+lower)/2,w,.095,upper-lower+.061)
  if screened:
   n=round(w/.572)
   bottom=depth-(.274 if kind=='dry' else .104)
   if kind=='dry':
    # Sloped sieve pivots on a secondary rail and two retained wedges.
    stick(f,(-w/2,bottom,lower),(w/2,bottom,lower),.086)
    for s in (-1,1):
     stick(f,(s*(w/2-.083),depth,lower-.34),(s*(w/2-.083),bottom,lower),.057)
   for j in range(n):
    a=w*(j/n-.5)+.094;b=w*((j+1)/n-.5)-.084
    Z=lower+.073
    corners=[(a,bottom,Z),(b,bottom,Z+.034),(b+.011,depth,upper-.087),(a-.007,depth,upper-.063)]
    from fibre_stock import bound_panel
    for face,skin in enumerate(bound_panel(corners)):
     f.face('straw' if face==0 and j%2 else 'wicker',skin)
    for x in (a,b):stick(f,(x,bottom,Z),(x,depth,upper-.069),.032,'cord')
    if not f.lod:
      for u in np.linspace(0,1,6):
       x=a+(b-a)*u
       stick(f,(x-.015,bottom,lower-.037),(x+.01,bottom-.009,Z+.044),.014,'cord')
       stick(f,(x-.015,depth,upper+.033),(x+.008,depth-.008,upper-.111),.014,'cord')
  elif kind in ('yam','keys','signal','cord'):
   B('drift',0,depth*.478,lower-.051,w,.314,.091,.012)
   B('wicker',0,depth,(lower+upper)/2,w-.147,.077,upper-lower-.032)
   if kind=='keys':
    for j in range(8):
     x=w*(j-3.5)/9
     stick(f,(x,depth-.029,lower+.239),(x,depth-.157,lower+.269),.028,'bronze')
     stick(f,(x,depth-.157,lower+.269),(x,depth-.162,lower+.321),.021,'bronze')
   else:
    for j in range(5):stick(f,(w*(j-2)/5,depth-.064,lower),(w*(j-2)/5,depth-.064,upper),.039)
  elif kind in ('reeds','blade','tools'):
   for j in range(7):
    x=w*(j-3)/8
    stick(f,(x,depth,lower),(x,depth-.237,lower+.108),.042)
    if kind=='reeds':
     stick(f,(x,depth,upper),(x,depth-.24,upper+.13),.043)
   if kind=='tools':B('patina',0,-.027,z+.026,w-.176,d-.111,.073,.015)
 if kind in ('chart','ledger','weigh'):
  # Raised chart rim or level board on shouldered joists.
  B('drift',0,d/2-.036,z+.063,w,.081,.128,.013)
  for s in (-1,1):B('drift',s*(w/2-.061),0,z+.019,.071,d,.049,.008)
  if kind=='chart':
   B('wicker',0,0,z+.014,w-.242,d-.161,.023)
   for s in (-1,1):stick(f,(-.4,s*.223,z+.034),(.376,s*.223,z+.034),.018,'bronze')
 if kind=='horse':
  # Stationary jaws only. Stool and shaving animation are supplied in game.
  for s in (-1,1):
   stick(f,(.278,s*.157,z-.349),(.672,s*.157,z+.377),.097)
  B('drift',.651,0,z+.36,.145,d+.128,.144,.016)
  f.hit(.564,0,z+.178,.364,d,.381)
 if kind=='scrape':
  for s in (-1,1):
   stick(f,(s*(w/2-.228),d/2-.085,.088),(s*(w/2-.596),-.096,z-.075),.096)
  stick(f,(-w/2,d*.44,z+.051),(w/2,d*.44,z+.037),.088)
 if kind=='block':
  f.turn('drift',0,0,[(z,.307),(z+.142,.298),(z+.159,.267)],10)
  f.hit(0,0,z+.078,.605,.605,.155)
def positions(h):
 lodge='span' not in h
 y=-3.204 if lodge else -h['span'][1]*.5-.081
 return [0,y,0,pi],[0,y+1.097,.028,0]
def schedule(h):
 slots=[];checks=dict(h.get('checks',{}))
 for role,x,y,z,yaw,w,d,height,u,v,qz in h['slots']:
  slots.append(dict(role=role,position=[x,y,z,radians(yaw)],extent=[w,d,height]))
  slots.append(dict(role=role+'Access',position=[u,v,qz,radians(yaw)],extent=[.923,.923,1.868]))
  checks[role]=[u,v,qz]
 return slots,checks
def build(f,h):
 if 'span' in h:outshut(f,h)
 else:lodge(f,h)
 for kind,x,y,yaw,w,d,z in h['work']:
  with f.at(x,y,0,radians(yaw)):mount(f,kind,w,d,z,h)
 door,arrival=positions(h)
 f.socket('load',*door);f.socket('arrival',*arrival)
 for slot in schedule(h)[0]:f.socket(slot['role'],*slot['position'])
def lights(h):
 lights=[]
 def add(p,c,w,s,d=None):
  lights.append(dict(position=p,color=c,watts=w,size=s,**(dict(sizeY=.56,direction=d) if d else {})))
 if 'span' in h:
  w,d,r=h['span']
  for s in (-1,1):
   add([s*(w/2-.304),-.093,2.852+r/2-.634],[.987,.826,.592],54,.916,[-s,.13,-.59])
  add([-.137,-d/2+.49,2.064],[1,.793,.592],52,1.24,[0,1,-.37])
  add([.06,.285,2.498],[1,.644,.32],49,.537)
 else:
  for i in VENTS:
   a=i*PITCH
   add([2.846*sin(a),-2.846*cos(a),2.431],[.894,.928,1] if i in (2,4) else [1,.727,.483],86,.998,[-sin(a),cos(a),-.45])
  add([0,0,5.621],[.712,.821,1],147,.677,[0,0,-1])
  add([.413,-.68,2.693],[1,.639,.317],78,.511)
 for kind,x,y,*_ in h['work']:
  if kind in ('fireback','tray'):add([x,y,.435 if kind=='fireback' else .749],[1,.263,.051],32,.175)
 return lights
def rooms():
 data={}
 for name,h in _site_rooms().items():
  door,arrival=positions(h);slots,checks=schedule(h)
  lodge='span' not in h
  host='Saxhleel' if lodge else name
  slot=host+'/entry.'+(name.split()[-1] if lodge else '1')
  eye=[.081,door[1]+.566,1.583] if lodge else [.429,door[1]+.437,1.577]
  views={'Interior':[eye,[0 if lodge else -.386,.947,1.929 if lodge else 1.936],16.5 if lodge else 14.37],
         'Work':[[-.524,door[1]+.728,1.588],h['focus'],20],
         'Return':[[.277,2.44 if lodge else h['span'][1]/2-.684,1.653],[0,door[1],1.354],18],
         'Crown':[[.325,door[1]+.744,1.639],[-.13,.109,4.56 if lodge else 3.585],17]}
  if h['shell'] in ('Lodge2','Lodge6','Lodge7','Lodge8'):
   views['Return'][0]=[-1.095,1.462,1.594]
  if h['shell']=='Outshut2':views['Return'][0]=[-1.133,.575,1.647]
  if h['shell']=='Outshut3':views['Return'][0]=[-.877,.792,1.634]
  data[name]=dict(shell=h['shell'],exterior=host,slot=slot,door='Leaf',transform=door,arrival=arrival,reserves=slots,checks=checks,lights=lights(h),exposure=.356 if lodge else .238,views=views)
 return data
def register(lib):
 for h in _site_rooms().values():lib[h['shell']]=partial(build,h=h)

def audit():
 """Run from the assembled workspace. No writes. Also run roomcheck.py against
 the baked geometry for 3D body, floor, overhead and route evidence.

 The 2D check expands every fixed station and future solid by the body
 radius simultaneously. Markers do not create physical obstacles. Stacked
 reservations must clear their supports vertically. This tests nominal
 furniture bounds only, before real record selection and animation checks.
 """
 import json
 from pathlib import Path
 from shapely import Point,Polygon,box,union_all
 from shapely.affinity import rotate
 from roomset import exterior
 def read(name):return json.loads(Path(name).read_text())
 def obb(x,y,a,w,d):
  return rotate(box(x-w/2,y-d/2,x+w/2,y+d/2),a,origin=(x,y))
 PLAN=_site_rooms()
 homes={p['name']:p for p in read('survey/district.json')['homes']}
 city=read('atlas/city.json');doors=read('survey/interiors.json')['loadDestinations']
 result={}
 for name,room in rooms().items():
  h=PLAN[name];home=homes[name];actual=exterior(city,room)
  def require(ok,*why):
   if not ok:raise ValueError(name,*why)
  if 'span' in h:
   w,d,r=h['span'];dz=.54
   require(np.allclose([w,d],np.multiply(home['bays'],3.2)),'survey bounds changed')
   require(1.13<=r<=.61*d,'outside tested roof pitch')
   floor=box(-w/2+.203,-d/2+.203,w/2-.203,d/2-.345)
  else:
   dz=0
   R=(APOTHEM-.226)/cos(pi/12)
   floor=Polygon([(R*cos((i+.5)*PITCH),R*sin((i+.5)*PITCH)) for i in range(12)])
  x,y,z=home['centre'];a=home['yaw'];v=room['transform'][1]
  door=[x-v*sin(a),y+v*cos(a),z+dz,a]
  require(actual['slot']==doors[name] and np.allclose(door,actual['exteriorPose'],rtol=0,atol=.001),'wrong exterior leaf')
  def solids():
   for k,x,y,a,w,d,z in h['work']:
    if k!='sling':yield k,obb(x,y,a,w,d),0,z
   for k,x,y,z,a,w,d,height,u,v,qz in h['slots']:
    if not k.endswith(('Idle','Marker','Work')):yield k,obb(x,y,a,w,d),z,z+height
  obstacles=[]
  for k,p,lo,hi in solids():
   require(floor.covers(p),'outside wall',k)
   for j,q,b,t in obstacles:
    require(lo>=t or b>=hi or not p.intersection(q).area>1e-6,'overlap',k,j)
   obstacles.append((k,p,lo,hi))
  open_floor=floor.difference(union_all([p for k,p,lo,hi in obstacles]))
  safe=open_floor.buffer(-32/70,quad_segs=24)
  regions=safe.geoms if hasattr(safe,'geoms') else [safe]
  start=Point(*room['arrival'][:2])
  origin=next((p for p in regions if p.contains(start)),None)
  require(origin is not None,'blocked arrival')
  clearance={}
  for role,pos in {**room['checks'],'arrival':room['arrival']}.items():
   pos=Point(*pos[:2])
   require(origin.contains(pos),'disconnected after placing all solid allowances',role)
   clearance[role]=round(pos.distance(open_floor.boundary),4)
  result[name]=dict(slot=actual['slot'],clearRadiusMetres=clearance)
 return result

if __name__=='__main__':
 import json
 print(json.dumps(audit(),indent=1))

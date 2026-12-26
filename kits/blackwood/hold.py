"""Independent boat cells, in metres. +Y into cabins. -X forward in holds.
References: docs/research/new-art/interiors-by-kind.md §3 and Review/Studies/{Twin,Coaster}.
Structural and service sockets only. Door and hatch models remain distinct references.
"""
from fabric import *
from functools import partial
from fittings import lantern,hoop
from estuary import binding
from boats import skin

def rooms():
 return site_plan('holds.json')

def pin(f,x,y,z,r=.021,m='bronze'):
 if not f.lod:f.turn(m,x,y,[(z-.019,r*.72),(z,r),(z+.009,r*.87),(z+.013,r*.51)],7)
def lamp(f,x,y,z):
 # A fixed lantern sits in an iron foot, the wall arm holds the top loop.
 B=f.box
 B('oak',x,y+.286,z+.038,.332,.111,.877,.018)
 B('iron',x,y+.224,z+.19,.156,.064,.614,.012)
 B('iron',x,y+.138,z-.286,.149,.338,.048,.008)
 f.turn('bronze',x,y,[(z-.313,.059),(z-.295,.085),(z-.259,.079)],10)
 f.beam('iron',(x,y+.27,z+.417),(x,y-.069,z+.417),.047,rounds=7)
 f.beam('bronze',(x,y-.046,z+.417),(x,y-.085,z+.417),.077,rounds=8)
 for sign in (-1,1):
  X=x+sign*.096
  f.beam('iron',(X,y+.221,z+.132),(X,y+.061,z+.396),.034,rounds=6)
  f.beam('iron',(X,y+.035,z+.406),(x,y+.035,z+.416),.049,rounds=7)
  for h in (-.311,.409):
   f.beam('bronze',(X,y+.24,z+h),(X,y+.173,z+h),.045,rounds=7)
 with f.at(x,y,z):lantern(f,True)

def portlight(f,w,y):
 # Local wall at y=0 viewed from -Y. Six glazed ports align to the exterior.
 B=f.box
 B('glaze',0,.027,1.397,.827,.064,1.05)
 f.slab('glaze',[(.382*cos(a),1.872+.215*sin(a)) for a in np.linspace(0,pi,15)],.019,.051)
 f.arch('cedar',0,-.026,1.876,.389,.092,.132,13,.213)
 for z in (.836,1.879):B('oak',0,-.061,z,.998,.147,.098,.008)
 for s in (-1,1):
  B('cedar',s*.428,-.044,1.364,.085,.128,1.09,.006)
  B('bronze',s*.43,-.106,1.366,.019,.022,.997,.004)
  for h in (.936,1.768):
   f.beam('bronze',(s*.431,-.084,h),(s*.431,-.136,h),.045,rounds=7)
 for i in (-1,0,1):
  f.beam('bronze',(i*.194,-.018,.86),(i*.194,-.018,1.899),.022,rounds=7)
 for z in (1.211,1.561):B('bronze',0,-.014,z,.819,.038,.031)
 if not f.lod:
  for j in range(1,6):
   a=pi*j/6
   f.beam('bronze',(0,-.013,1.867),(.378*cos(a),-.013,1.878+.232*sin(a)),.024,rounds=6)

def barrel(f,w,L,rows):
 from shopfloor import bloom
 B=f.box
 def roof(a):return (w*cos(a),2.327+.646*sin(a))
 for i in range(18):
  p,q=roof(i*pi/18),roof((i+1)*pi/18)
  f.slab('cedar' if i%5 else 'oak',[p,(p[0],p[1]+.083),(q[0],q[1]+.083),q],L/2,L+.129)
 for i,y in enumerate(rows):
  f.arch('drift',0,y,2.311,w-.108,.136,.15,15,.541)
  if not f.lod:
   # Red lacquer beds follow each rib, with two riveted bronze straps.
   f.arch('redcedar',0,y,2.309,w-.123,.041,.103,15,.522,False)
   for t in [pi*.183,pi*.5,pi*.817]:
    X=(w-.089)*cos(t);Z=2.307+.552*sin(t)
    with f.at(X,y,Z,axes=np.array([[sin(t),0,cos(t)],[0,1,0],[-cos(t),0,sin(t)]])):
     B('bronze',0,0,0,.164,.182,.164,.008)
     for u in [-.043,.043]:f.turn('bronze',u,0,[(-.092,.016),(-.071,.019)],8)
  if not f.lod:f.arch('bronze',0,y-.071,2.31,w-.105,.017,.026,17,.554,False)
  for s in (-1,1):
   x=s*(w-.053)
   f.box('oak',x,y,1.171,.119,.163,2.342,.013)
   f.box('redcedar',x-s*.058,y,1.182,.032,.112,1.781,.006)
   for z in (.265,.443,1.971,2.173):
    f.box('bronze',x-s*.024,y,z,.129,.177,.044,.006)
   f.beam('oak',(x,y,1.935),(s*(w-.374),y,2.663),.117,.135,.012)
 for s in (-1,1):
  for z in (.127,.65,2.238):B('oak',s*(w-.053),L/2,z,.131,L+.025,.127,.009)
  for z in (.234,.593,2.175):B('bronze',s*(w-.079),L/2,z,.046,L,.028,.003)
  for i,(a,b) in enumerate(zip(rows,rows[1:])):
   y=(a+b)/2
   with f.at(s*w,y,0,-s*pi/2):
    # Plank the wall around the light. The glazing has a full return at both edges.
    for v in (-1,1):B('drift',v*((b-a)+.754)/4,.044,1.168,((b-a)-.754)/2+.021,.109,2.336,.008)
    B('drift',0,.05,.395,.777,.119,.847,.009)
    B('drift',0,.085,2.112,.787,.082,.51,.008)
    portlight(f,w,y)
    if not f.lod:
     for u in (-1,1):
      for t in [0,1]:
       z=.892+t*.468
       f.beam('bronze',(u*.189,-.058,z),(0,-.058,z+.239),.019)
       f.beam('bronze',(0,-.058,z+.239),(u*.189,-.058,z+.47),.019)
      for z in (.895,1.767):B('bronze',u*.426,-.097,z,.111,.067,.109,.009)
     bloom(f,0,-.075,.273,.549,.416,'bronze')
    for j in range(4):B('redcedar',(j-1.5)*.213,-.009,.399,.207,.048,.317,.007)
    f.socket('daylight',0,-.245,1.47)
 for y in (0,L):
  f.slab('redcedar',[roof(a) for a in np.linspace(0,pi,19)],y,.15)
  B('oak',0,y,2.315,w*2+.111,.216,.104,.011)
  for x in (-.53,0,.53):
   f.beam('bronze',(x,y-.083,2.384),(x,y+.083,2.384),.048,rounds=7)
 with f.at(0,L,0):
  for i in range(16):
   a=tau*i/16
   f.beam('bronze',(.093*cos(a),-.099,2.553+.093*sin(a)),(.242*cos(a),-.099,2.553+.225*sin(a)),.038)
  f.beam('bronze',(0,-.084,2.553),(0,-.141,2.553),.147,rounds=10)

def woven(f,w,L,rows):
 B=f.box
 # Four faces of the hipped liner rise to the rack beams.
 def ring(d,h):
  return [(s*(w-d),L*.5+t*(L*.5-d),h) for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 rings=[ring(0,2.317),ring(.381,3.074),ring(.756,3.714)]
 for a,b in zip(rings,rings[1:]):
  for j in range(4):
   f.face('wicker',[a[j],b[j],b[j-1],a[j-1]][::-1])
   f.beam('drift',a[j],b[j],.121,rounds=7)
   f.beam('drift',a[j],a[j-1],.118,rounds=7)
 B('drift',0,L*.5,3.717,2*(w-.707),L-1.42,.142,.008)
 for i,y in enumerate(rows):
  for s in (-1,1):
   x=s*(w-.083)
   f.turn('drift',x,y,[(-.036,.113),(2.358,.102)],10)
   for h in (.099,.982,1.722,2.129):binding(f,x,y,h,.116)
   f.beam('drift',(x,y,1.763),(s*(w-.534),y,2.261),.109,rounds=7)
  f.beam('drift',(-w,y,2.279),(w,y,2.279),.141,rounds=8)
 for s in (-1,1):
  B('wicker',s*(w+.027),L/2,1.186,.106,L+.072,2.394)
  for z in [.093,.972,1.671,2.221]:
   B('drift',s*(w-.036),L/2,z,.098,L,.082,.006)
  B('lozenge',s*(w-.017),L/2,1.347,.051,L,.607)
  for i in range(1,14):
   y=i*L/14
   for z in (0,1.703):f.beam('cord',(s*(w-.038),y,z+.12),(s*(w-.038),y+.026,z+.889 if z==0 else 2.235),.033,rounds=6)
  for j in (1,2,3):
   y=.1+j*(L-.2)/4
   f.beam('drift',(s*w,y,2.256),(s*(w-.735),y+.308*(L/2-y),3.692),.099,rounds=7)
 for z in (.152,.996,1.676,2.165):B('drift',0,L-.061,z,w*2,.091,.091,.008)
 B('lozenge',0,L-.027,1.347,w*2,.057,.62)
 # Laced net of split cane and a hand-woven jamb border.
 B('drift',0,L-.099,1.178,.136,.124,2.358,.011)
 for s in (-1,1):
  B('lozenge',s*.817,.186,1.157,.129,.029,2.195,.005)
  for i in range(4):
   B('drift',s*w*.5,L-.086,.181+i*.214,w-.081,.066,.21,.008)
  for i in range(3):
   for j in range(2):
    x=s*(.253+i*.392);z=1.032+j*.316
    for t in [-1,1]:
     f.beam('cord',(x-.194,L-.083,z+.158-t*.156),(x+.194,L-.083,z+.158+t*.156),.025,rounds=5)
  for i in range(2):
   u=(i+.5)*L*.5
   B('glaze',s*(w-.058),u,1.329,.033,L*.5-.178,.555)
   f.socket('daylight',s*(w-.289),u,1.329)
   for j in range(5):
    y=u+(j-2)*(L*.5-.178)/5
    for t in [-1,1]:f.beam('cord',(s*(w-.089),y-.139,1.329-t*.274),(s*(w-.089),y+.139,1.329+t*.274),.023,rounds=5)
 for s in (-1,1):
  f.beam('drift',(s*(w-.132),L-.086,.103),(s*.47,L-.096,.965),.105,rounds=7)

def cabin(f,spec):
 w=spec['width']/2;L=spec['length'];n=spec['bays'];reed=spec['kind']=='woven'
 assert 1.196<w<2.6 and L>2.5 and n>=2 and (reed or (L-.16)/n>1.06)
 B=f.box
 f.socket('entry',*spec['transform'])
 f.socket('arrival',*spec['arrival'])
 f.hit(0,L/2,-.087,2*w+.28,L+.294,.174)
 B('oak',0,-.066,.007,1.719,.297,.043,.008)
 B('drift',0,L/2,-.135,2*w+.28,L+.294,.122)
 count=round(2*w/.195)
 for i in range(count):
  x=(i+.5-count/2)*2*w/count
  B('oak' if (i+1)%5 else 'drift',x,L/2,-.043,2*w/count-.004,L+.294,.088,.007)
  if not f.lod:
   for y in (.192,L/2,L-.23):pin(f,x,y,.001,.014,'iron')
 material='wicker' if reed else 'oak'
 B(material,0,L+.022,1.172,w*2+.104,.138,2.383,hit=True)
 B(material,0,-.026,2.318,w*2+.102,.148,.094,hit=True)
 for s in (-1,1):
  B(material,s*(w+.75)/2,-.027,1.129,w-.743,.164,2.342,hit=True)
  B('drift',s*.817,.066,1.157,.156,.212,2.347,.009)
  B('oak',s*.759,spec['transform'][1]-.086,1.127,.097,.103,2.277,.009)
  for h in (.318,1.81):
   B('iron',s*.764,.059,h,.142,.135,.121,.009)
   f.turn('bronze',s*.717,.091,[(h-.086,.024),(h-.067,.035),(h+.061,.034),(h+.084,.021)],9)
  B('bronze' if not reed else 'cord',s*.817,.178,1.147,.094,.028,2.229,.004)
  f.hit(s*(w-.065),L/2,1.12,.196,L,2.29)
  f.socket('berth',s*(w-.562),L*.572,0)
 (woven if reed else barrel)(f,w,L,np.linspace(.087,L-.074,n+1))
 lamp(f,0,L-.294,1.549)
 f.hit(0,L/2,3.779 if reed else 3.05,2*w,L,.132)
 if not reed:
  for i in range(13):
   x=(i-6)*w*2/13
   B('oak',x,L-.061,1.157,w*2/13-.006,.047,2.343,.007)
   if i and not f.lod:B('shadow',x-w/13,L-.073,1.157,.014,.012,2.306)
  for z in (.147,.706,2.169):
   B('drift',0,L-.105,z,w*2,.076,.098,.008)
   B('bronze',0,L-.146,z,w*2,.019,.019)
  for s in (-1,1):
   for x in (.32,1.017):


    X=x*s*w/1.337
    B('cedar',X,L-.095,1.423,.071,.068,1.5,.008)
   for z in (.819,2.05):
    B('redcedar',s*.667*w/1.337,L-.089,z,.627*w/1.337,.038,.122,.002)
    for x in [.428,.663,.908]:
     f.beam('bronze',(s*x*w/1.337,L-.099,z),(s*x*w/1.337,L-.121,z),.051,rounds=8)
   f.beam('oak',(s*w*.91,L-.119,.117),(s*w*.52,L-.119,.704),.081,.079,.006)
   if not f.lod:
    from shopfloor import bloom
    x=s*w*.494
    B('redcedar',x,L-.108,1.417,.232,.064,1.128,.007)
    for t in (-1,1):B('bronze',x+t*.106,L-.144,1.418,.014,.019,1.139,.002)
    for j in range(3):bloom(f,x,L-.147,.918+j*.351,.186,.304,'bronze')
    for z in (.147,.706,2.169):
     for j in range(6):
      u=s*w*(.056+j*.164)
      f.beam('bronze',(u,L-.147,z),(u,L-.176,z),.028,rounds=7)

def loft_x(f,m,a,b,profile):
 # Sections in the YZ plane wind around +X. Keep the fibre direction down the strake.
 f.loft(m,[[(x,y,z) for y,z in profile(x)] for x in (a,b)],(f.r.random(),f.r.random()))

def ladder(f,x,y,h,side,*,open_rungs=False):
 # A load hatch has a separate return marker. In these holds the ladder
 # blocks actors at its rails but a shot can pass between individual treads.
 B=f.box
 top=y+side*.791
 foot=side*(.79 if y else .252)
 def at(z):return foot+(top-foot)*z/h
 for s in (-1,1):
  u=x+s*.344
  f.beam('cedar',(u,foot,-.024),(u,top,h),.112,.143,.011,hit=True)
  for z in (.108,h-.189):
   B('iron',u,at(z),z,.148,.181,.109,.007,hit=open_rungs)
   f.beam('bronze',(u,at(z),z),(u,at(z)-.125*side,z),.062,rounds=8)
  if open_rungs or not f.lod:
   a=(u,at(h-.733),h-.733)
   b=(u,at(h-.291)-.165*side,h-.291)
   for p,q in zip([a,(u,at(h-.644)-.165*side,h-.644),b],[(u,at(h-.644)-.165*side,h-.644),b,(u,at(h-.231),h-.231)]):
    if not f.lod:f.beam('bronze',p,q,.038,rounds=7)
    if open_rungs:f.hit_beam(p,q,.038)
 for j in range(7):
  z=.221+j*(h-.501)/6
  B('oak',x,at(z),z,.813,.131,.093,.013,hit=open_rungs)
  for s in (-1,1):
   pin(f,x+s*.264,at(z),z+.046,.017)
 B('drift',x,foot,.045,.919,.241,.104,.012,True)
 f.socket('ladder',x,foot,0)
 if open_rungs:return
 # The original inclined companion remains available to existing rooms.
 q=atan2(foot-top,h)
 with f.at(x,(top+foot)/2,h/2,axes=np.array([[1,0,0],[0,cos(q),-sin(q)],[0,sin(q),cos(q)]])):
  f.hit(0,0,0,.782,.132,hypot(h,top-foot))

def caulk(f,p,q,seam):
 # Packed pitch in a narrow rebate between worn lands. Follow each plank's
 # taper, carrying the stop 6 mm into the next frame so butt cuts overlap.
 # Use the timber displacement family, with no new collision or random wear.
 if f.lod:return
 rings=[]
 for x,lap in ((p,-.006),(q,.006)):
  y,z=seam(x)
  rings.append([(x+lap,y+dy,z+dz) for dy,dz in
                ((-.011,-.011),(.011,-.011),(.011,.011),(-.011,.011))])
 f.loft('shadow',rings)

def _side_hit(f,width,p,q,z,u,s):
 # Fit the local tangent in both directions. Keep the vertical edges at
 # constant station so the turned bilge cannot open a slot between boxes.
 a,b,c,d=(width(x,h) for x,h in ((p,z),(q,z),(p,u),(q,u)))
 dx=s*((b-a)+(d-c))/(2*(q-p))
 dz=s*((c-a)+(d-b))/(2*(u-z))
 y=unit(np.array([-dx,1.,-dz]))
 up=unit(np.array([0.,dz,1.]))
 axes=np.stack((np.cross(y,up),y,up),axis=1)
 centre=np.array([.5*(p+q),s*(a+b+c+d)/4,.5*(z+u)])
 corners=np.array([(p,s*a,z),(q,s*b,z),(p,s*c,u),(q,s*d,u)])
 half=np.max(np.abs((corners-centre)@axes),axis=0)
 with f.at(*centre,axes=axes):
  # Carry collision through the outer plank. The spread along the normal
  # includes twist from the change of rake between frames.
  f.hit(0,s*.035,0,2*half[0]+.026,2*half[1]+.086,2*half[2]+.036)

def stall(f,width,H,x0,x1,y):
 """A stowage stall against the ship's side, to the north, or to the south where y is less than nothing: grooved posts from floor to beam, with pound boards dropped in between them.

 The ends run out to the ship's side, cut to its slope. The front boards stop low, so a sack is lifted over and not up."""
 if y<0:
  with f.at(a=pi):stall(f,lambda x,z:width(-x,z),H,-x1,-x0,-y)
  return
 B=f.box;t=.042
 for x in (x0,x1):
  s=1 if x==x0 else -1
  B('oak',x,y,H/2-.055,.105,.11,H-.11,.012,True)
  B('iron',x,y,.11,.121,.126,.05,.004);B('iron',x,y,H-.21,.121,.126,.05,.004)
  # Two battens make the groove the front boards slide in, and two more hold the end boards.
  for d in (-.036,.036):B('cedar',x+s*.068,y+d,.33,.034,.022,.62,.005)
  for d in (-.036,.036):B('cedar',x+d,y+.072,.42,.022,.036,.80,.005)
  for k in range(4):
   z=.012+.196*k;out=min(width(x+d,q) for d in (-.03,.03) for q in (z,z+.19))+.012
   f.loft('drift' if k%2 else 'oak',[[(x-t/2,y+.05,z+a),(x+t/2,y+.05,z+a),(x+t/2,out,z+a),(x-t/2,out,z+a)] for a in (0,.188+f.r.uniform(-.006,0))],(f.r.random(),f.r.random()))
  a,b=y+.05,width(x,.4);f.hit(x,(a+b)/2,.40,t+.02,b-a,.80)
 for k in range(3):
  z=.012+.196*k;q=f.r.uniform(-.008,.004)
  B('oak' if k%2 else 'drift',(x0+x1)/2,y+q*.5,z+.094,x1-x0-.12,t,.186,.007)
  if k==2:
   # A hand hole at each end of the top board, to lift it out by.
   for u in (x0+.34,x1-.34):
    for v in (-1,1):B('shadow',u,y+q*.5+v*(t/2+.0008),z+.10,.12,.002,.036)
 f.hit((x0+x1)/2,y,.30,x1-x0,.06,.60)


def rack(f,H,xs,y0,y1):
 """A rack slung under the beams for what is too long to stow: hangers at each beam, slats, and two spare poles lashed down."""
 B=f.box;z=H-.30;a,b=xs[0],xs[-1]
 for x in xs:
  for y in (y0,y1):
   B('oak',x,y,(z+H-.10)/2+.0,.062,.05,H-.10-z+.06,.007)
   for u in (z+.01,H-.14):f.beam('iron',(x-.036,y,u),(x+.036,y,u),.02,rounds=6)
  B('oak',x,(y0+y1)/2,z,.07,y1-y0+.12,.055,.007)
 n=3
 for i in range(n):
  y=y0+.075+(y1-y0-.15)*i/(n-1);B('drift',(a+b)/2,y,z+.04,b-a+.22,.075,.024,.005)
 for y,r,e in ((y0+.12,.036,.10),(y1-.13,.031,-.06)):
  f.beam('oak',(a-.14+e,y,z+.055+r),(b+.12+e,y+.03,z+.055+r),2*r,rounds=8)
  for x in (a+.13,b-.17):
   for d in (0,.03,.06):f.beam('cord',(x+d,y-r-.03,z+.03),(x+d,y,z+.063+2*r),.017,rounds=5);f.beam('cord',(x+d,y,z+.063+2*r),(x+d,y+r+.045,z+.03),.017,rounds=5)
 f.hit((a+b)/2,(y0+y1)/2,z+.05,b-a+.22,y1-y0+.1,.14)


def knee(f,x,s,face,top,arm,leg):
 """A grown knee: one arm bolted up under the beam, one leg down the frame, thick in the bend. It fills the corner and ends on wood at both ends.

 face(z) is how far out the frame's inner side stands; top is the beam's underside."""
 def at(d,z):return s*(face(z)-d),z
 rows=[((arm,top+.02),(arm,top-.055)),((arm*.55,top+.02),(arm*.58,top-.105)),((-.03,top+.02),(arm*.33+.02,top-.19)),
       ((-.03,top-leg*.55),(.075,top-leg*.60)),((-.03,top-leg),(.040,top-leg))]
 rings=[]
 for out,inn in rows:
  (y,z),(v,u)=at(*out),at(*inn);rings.append([(x-.062,y,z),(x+.062,y,z),(x+.062,v,u),(x-.062,v,u)][::s])
 f.loft('drift',rings,(f.r.random(),f.r.random()))
 if f.lod:return
 for d,z in ((arm*.82,top-.055),(arm*.62,top-.09)):
  y,_=at(d,z);f.beam('iron',(x,y,z-.012),(x,y,z+.03),.034,rounds=6)
 y,z=at(.05,top-leg*.86);f.beam('iron',(x,y+s*.02,z),(x,y-s*.016,z),.034,rounds=6)


def cargo(f,spec):
 fitted=spec.get('fittedSides',False)
 open_rungs=spec.get('openRungs',False)
 xh,yh,h,a=spec['transform']
 B=f.box;L=spec['length']/2;W=spec['beam']/2
 deck=spec['freeboard'];draft=spec['draft'];mast=spec['mast'];pitch=spec['pitch']
 H=h-.08;salt=spec['kind']=='salt'
 start,end=-.578*L,.686*L
 left,right=xh-1.051,xh+1.051
 assert start+.72<mast<left-.5 and right<end-.43 and deck+draft-h>.198 and 2.089<=h<3.6
 # Inner face of the ceiling planks. The 63 mm plank stands 61 mm inside the flat
 # strakes of the built hull, 31 mm in the narrow lighter, never on the smooth section.
 built=skin(2*L,2*W,draft,deck)
 def width(x,z):return built(x,z-h+deck)-(.094 if salt else .124)
 assert width(xh,H)>abs(yh)+.908
 f.socket('exit',xh,yh,h,a)
 f.socket('arrival',*spec['arrival'])
 # Frame pitch resets at both coamings, avoid a frame through the hatch.
 xs=[]
 for p,q in ((start,left),(left,right),(right,end)):
  n=max(1,round((q-p)/pitch)) if p!=left else 1
  xs.extend(np.linspace(p,q,n+1)[:-1])
 xs.append(end)
 heights=[0,.086,.256,.477,.714,1.018,1.331,1.591,1.831,H+.035]
 # The built section turns in at the course line nearest the waterline. Put a seam there so no plank or frame bridges the turn.
 turn=min(np.linspace(-draft,deck,11),key=abs)+h-deck
 k=min(range(2,9),key=lambda i:abs(heights[i]-turn));heights[k]=turn
 for k,(p,q) in enumerate(zip(xs,xs[1:])):
  aperture=p==left
  for s in (-1,1):
   for i,(z,v) in enumerate(zip(heights,heights[1:])):
    def section(x):
     low=width(x,z);high=width(x,v)
     profile=[(s*low,z),(s*(low+.063),z),(s*(high+.063),v),(s*high,v),(s*(high-.012),v-.023)]
     return profile[::s]
    loft_x(f,'drift' if i%4 else 'oak',p,q,section)
    if i:caulk(f,p,q,lambda x:(s*(width(x,z)+.027),z))
    # Match collision to the sloping bilge, never the top breadth of the ship.
    lo=min(width(p,z),width(q,z));hi=min(width(p,v),width(q,v))
    if i in (0,2,4,6,8):
     U=heights[min(i+2,len(heights)-1)]
     if fitted:
      _side_hit(f,width,p,q,z,U,s)
      continue
     hi=min(width(p,U),width(q,U))
     r=-s*atan2(hi-lo,U-z)
     with f.at((p+q)/2,s*((lo+hi)*.5+.036),(z+U)/2,axes=np.array([[1,0,0],[0,cos(r),-sin(r)],[0,sin(r),cos(r)]])):
      f.hit(0,0,0,q-p+.008,.127,hypot(U-z,hi-lo)+.023)
   # Rub rails keep lashings off softer strakes.
   for z in (.326 if salt else .514,1.442):
    f.beam('oak',(p,s*(width(p,z)-.048),z),(q,s*(width(q,z)-.048),z),.101,.132,.009,hit=fitted)
  # Ceiling and floor planks follow the bow taper, leaving a genuine opening.
  for z,hole in [(H,aperture),(0,False)]:
   count=round(W*(7 if z else 4.4))
   for i in range(count):
    def bed(x):
     half=width(x,z)+.033
     if hole:
      if i<count//2:a,b,n,u=-half,yh-.824,count//2,i
      else:a,b,n,u=yh+.824,half,count-count//2,i-count//2
     else:a,b,n,u=-half,half,count,i
     low=a+(b-a)*u/n;high=a+(b-a)*(u+1)/n
     top=z+.056 if z else .001
     bottom=z if z else -.082
     # The underside narrows with the turn of the bilge below the walking face.
     under=width(x,bottom)+.033
     return [(max(-under,min(under,y)) if v<top-.02 else y,v) for y,v in
             [(low,bottom+.006),(low+.006,bottom),(high-.005,bottom),(high,bottom+.005),(high,top-.009),(high-.007,top),(low+.004,top),(low,top-.006)]]
    loft_x(f,'oak' if (i+k)%4 else 'drift',p,q,bed)
    # Leave the inboard and outboard hatch edges free of seam stock.
    if i and not (hole and i==count//2):
     caulk(f,p,q,lambda x:(bed(x)[0][0],z+.022 if z else -.022))
   m=(p+q)/2;w=min(width(p,z),width(q,z))
   if fitted and not z:
    # Close the tapered margin between the rectangular sole and bilge.
    # Each edge strip follows the actual floor plank and avoids projecting
    # the wider end under the full bay.
    spread=abs(width(q,z)-width(p,z))
    for side in (-1,1):
     a,b=[side*(width(x,z)-spread/2) for x in (p,q)]
     with f.at(m,(a+b)/2,-.049,atan2(b-a,q-p)):
      f.hit(0,0,0,hypot(q-p,b-a)+.016,spread+.056,.097)
   if not hole:f.hit(m,0,z+(.029 if z else -.049),q-p+.003,w*2,.094 if z else .097)
   else:
    for t in [-1,1]:
     y=yh+t*.824
     f.hit(m,(y+t*w)/2,H+.03,q-p,abs(t*w-y),.069)
  if salt and not aperture:
   # Raised dunnage battens on the dry-cargo ship stand off the bilge.
   for s in (-1,1):
    y=s*.677
    if min(width(p,.05),width(q,.05))<.81:continue
    B('cedar',(p+q)/2,y,.022,q-p-.012,.124,.048,.011,True)
    for x in (p+.095,q-.095):
     pin(f,x,y,.047,.021)
     B('iron',x,y,.024,.059,.133,.054,.007)
    f.socket('dunnage',(p+q)/2,y,.048)
  for x in (p+.134,q-.134):
   for y in [-.416,-.235,.235,.416]:pin(f,x,y,0,.015,'iron')
  if aperture:continue
  # Fixed eyes at tie-down points, clear of the central bilge covers.
  for s in (-1,1):
   # The lighter's eyes sit close on the ceiling. Both walks beside its mast stay 0.98 m clear.
   y=s*(width(p,.347 if salt else .526)-(.081 if salt else .142))
   B('iron',p,y,.355 if salt else .54,.102,.122,.127,.009)
   hoop(f,p,y-.053*s,.256 if salt else .441,.083,.022)
   f.socket('tie',p,y,.291 if salt else .468)
  if k%2==0:
   x=(p+q)/2
   B('shadow',x,0,.005,.573,.309,.017)
   for i in range(7):B('iron',x+.079*(i-3),0,.018,.045,.334,.026,.004)
   for s in [-1,1]:B('oak',x,s*.154,.021,.634,.039,.027,.004)
   if not f.lod:
    for j in [-1,0,1]:B('bronze',x,j*.078,.02,.544,.019,.019,.003)
    for t in [-1,1]:
     B('bronze',x+t*.278,0,.023,.038,.327,.023,.004)
     for s in [-1,1]:pin(f,x+t*.278,s*.139,.039,.015,'iron')
 # Frames, knees and timber ceiling beams all land on the same transverse stations.
 for x in xs:
  w=width(x,H)
  B('oak',x,0,H-.053,.135,2*w+.029,.127,.012,True)
  # The frame is sided 129 mm. Toward the ends the hull narrows across it, so fit its narrower face.
  def fw(t):return min(width(x+d,t) for d in (-.0645,0,.0645))
  for s in (-1,1):
   for j,(z,v) in enumerate(zip(heights,heights[1:])):
    def p(t):return x,s*(fw(t)-.007),t
    if fitted:f.hit_beam(p(z),p(v),.129,.144)
    if j>1:f.beam('oak',p(z),p(v),.129,.144,.01)
    elif not j:
     # The foot is cut level on the floor. A square end would dip through the turn of the bilge.
     f.loft('oak',[[(x+a*.0645,s*(fw(t)-.007+b*.072),t) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))][::s] for t in (0,*heights[1:3])],(f.r.random(),f.r.random()))
    if j in (2,4,6):
     y=p(z)[1]
     f.beam('iron',(x,y,z),(x,y-s*.144,z),.057,rounds=7)
   # The lighter has grown knees. The coaster's brace is a longer one, sawn, and its load is stowed against it.
   if salt:knee(f,x,s,lambda t:fw(t)-.079,H-.112,.30,.42)
   else:f.beam('drift',(x,s*(w-.071),H-.513),(x,s*(w-.502),H-.053),.147,.125,.011,hit=fitted)
   if salt:
    # The post hangs plumb from the knee, so its foot sets how far out it may stand.
    B('cedar',x,s*(min(w-.142,width(x,1.284)-.058)),(1.284+H-.25)/2,.101,.115,H-.25-1.284,.009)
 for x,t in [(start,-1),(end,1)]:
  f.hit(x,0,H/2,.149,2*width(x,H),H)
  for z,v in zip(heights,heights[1:]):
   # The hull narrows across the plank. Cut both edges to the narrower face.
   w,u=[min(width(x+d,q) for d in (-.048,.048))+.038 for q in (z,v)]
   # Sweep along the breadth of the cross-planks. The end cuts follow the flared hull.
   rings=[[(x-.048,s*w,z),(x-.048,s*u,v),(x+.048,s*u,v),(x+.048,s*w,z)] for s in (-1,1)]
   f.loft('cedar' if salt else 'drift',rings,(f.r.random(),f.r.random()))
   B('shadow',x-.049*t,0,z,.022,2*w-.058,.012)
  for s in (-1,1):
   B('oak',x-.068*t,s*.362,H/2,.101,.124,H,.012)
   f.beam('oak',(x-.061*t,s*.379,.083),(x-.061*t,s*(width(x,H)-.126),H-.09),.124,.108,.009)
  with f.at(x-.355*t,0,0,-t*pi/2):lamp(f,0,0,1.429)
 # Split mast partners take the mast through the overhead planking into the step.
 r=.151 if salt else .203
 f.turn('oak',mast,0,[(-.031,r+.012),(H+.027,r)],12)
 f.hit(mast,0,H/2,2*r,2*r,H)
 for z in (.241,H-.217):
  f.turn('iron',mast,0,[(z-.034,r-.004),(z+.006,r+.040),(z+.024,r+.046),(z+.121,r+.043),(z+.150,r-.004)],14)          # shrunk on: both edges run out into the mast
  if not f.lod:
   for j in range(10):
    with f.at(mast,0,z+.064,j*tau/10):
     f.beam('iron',(r+.032,0,0),(r+.057,0,0),.036,rounds=8)
   for v in (.016,.108):
    f.turn('bronze',mast,0,[(z+v,r+.043),(z+v+.008,r+.047)],14)
 for z in (.082,H-.083):
  B('drift',mast,0,z,.502,.344 if salt else .49,.168,.019)
  for x in (-.21,.21):
   for y in (-.119,.119):pin(f,mast+x,y,z+.085,.026)
 if not f.lod:
  for s in (-1,1):
   with f.at(mast,0,0,0 if s>0 else pi):
    for t in (-1,1):
     f.slab('oak',[(.09,.067),(.303,.067),(.303,.181),(.184,.301),(.09,.301)],t*.087,.074)
     B('iron',.261,t*.087,.141,.094,.088,.031,.003)
 # Backplate on the aft face of the mast, held by two shrunk hoops.
 with f.at(mast+r+.277,0,0,pi/2):lamp(f,0,0,1.318)
 for z in (.987,1.673):
  f.turn('iron',mast,0,[(z,r-.012),(z+.001,r+.024),(z+.061,r+.023),(z+.062,r-.012)],13)
 for s in (-1,1):
  B('cedar',xh,yh+s*.824,H-.021,2.176,.131,.156,.011,hit=open_rungs)
  B('iron',xh,yh+s*.774,H-.05,2.19,.049,.088,.007)
  for i in range(9):
   f.beam('bronze',(xh-.98+.245*i,yh+s*.794,H-.067),(xh-.98+.245*i,yh+s*.728,H-.067),.039,rounds=6)
 ladder(f,xh,yh,h,1 if salt else -1,open_rungs=open_rungs)
 built_in=spec.get('stowage',{})
 if 'stall' in built_in:stall(f,width,H,*built_in['stall'])
 if 'rack' in built_in:rack(f,H,[x for x in xs if built_in['rack'][0]<x<built_in['rack'][1]],*built_in['rack'][2:])

def register(lib,plans=None):
 for spec in (plans or rooms()).values():
  key=spec['shell']
  if key in lib:raise ValueError('duplicate room '+key)
  lib[key]=partial(cabin if spec['kind'] in ('barrel','woven') else cargo,spec=spec)

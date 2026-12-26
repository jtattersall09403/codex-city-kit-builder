"""Bay-driven forge hall. X spans the front, Y runs from street to party wall.
Use the exterior side masks in front-to-back order. All game stations are empty.
"""
from fabric import *
from polish import stud
from metalstock import square,strap,pin
from shopfloor import bay,corbel,bloom
from fittings import lantern,bend,hoop
from functools import partial
plan=site_plan('smithy.json')

def dimensions(h):
 n,d=h['widthBays'],h['depthBays']
 if n<3 or d<2 or n>6 or d>4:raise ValueError('forge requires three to six by two to four bays')
 for side,num in [('front',n),('back',n),('left',d),('right',d)]:
  mask=h[side]
  if len(mask)!=num or set(mask)-set('SW'+('D' if side=='front' else '')):raise ValueError(side)
 if h['front'].count('D')!=1 or h['front'].index('D')!=h['doorBay'] or h['doorBay'] in (0,n-1):raise ValueError('central entry required')
 W=1.6*n;D=1.6*d;door=1.6-W+3.2*h['doorBay']
 if not (h['left'][0]==h['right'][0]=='S' and all(m=='S' for m in h['back'])):raise ValueError('need two solid cheeks and a fire wall')
 if not 1.15<h['share']<1.58 or h['niches']<2 or 1.338*h['niches']>2*W-4:raise ValueError('pier or aisle fit')
 x,y=h['flue']
 if not 1.09<x+W<2.04 or not 2.05<y+D<4.07:raise ValueError('flue too far from hood')
 return W,D,door

def floor(f,W,D,x,r):
 B=f.box
 B('basalt',0,0,-.152,2*W,2*D,.282,hit=True)
 if f.lod:return
 from pavers import paver
 # Recessed quarry tiles with a soldier edge and basalt pads beyond.
 for s in (-1,1):
  a=x+s*(r+.089);span=W-s*x-r-.178
  for j in range(round(2*D/.273)):
   d=2*D/round(2*D/.273)
   paver(f,'smoked',a,-D+d*(j+.5),-.029,.172,d-.006,.075,.007)
  n=ceil(span/.59)
  rows=ceil(2*D/.582)
  for j in range(rows):
   d=2*D/ceil(2*D/.582)
   # Throw alternate joints by half a tile with cut closures at both ends.
   edges=[0]+[(k+.5*(j%2))*span/n for k in range(1-j%2,n)]+[span]
   for k,(u,v) in enumerate(zip(edges,edges[1:])):
    paver(f,'smoked' if (7*j*j+3*k+2*s+j*k)%11>1 else 'fired',a+s*(.089+(u+v)/2),-D+(j+.5)*d,-.031,v-u-.008,d-.008,.077,.008)
 for j in range(round(2*D/.463)):
  d=2*D/round(2*D/.463);n=round(2*r/.678)
  edges=[-r]+[-r+(i+.5*(j%2))*2*r/n for i in range(1-j%2,n)]+[r]
  for a,b in zip(edges,edges[1:]):
   paver(f,'worn' if f.r.random()>.18 else 'basalt',x+(a+b)/2,-D+(j+.5)*d,f.r.uniform(-.029,-.024),b-a-.005,d-.005,.064,.006)

def drain(f,x,y,z):
 B=f.box;B('shadow',x,y,z,.531,.257,.016,.003)
 for s in (-1,1):strap(f,'iron',x,y+s*.128,z+.005,.549,.024,.029,.004,face=3)
 for j in range(-6,7):strap(f,'iron',x+j*.043,y,z+.011,.022,.257,.026,.004,face=3)

def hood(f,fx,fy):
 # Local +Y enters the fireback. The centre frame is beneath the hood.
 B=f.box
 B('basalt',0,-.303,.052,2.664,1.932,.105,.014,True)
 for j in range(4):
  for k in range(3):B('basalt',.658*(j-1.5),-.28+.623*(k-1),.105,.649,.617,.044,.008)
 drain(f,.846,-1.084,.133)
 B('brick',0,.599,1.174,2.59,.246,2.35,.012,True)
 B('smoked',0,.445,1.124,2.087,.092,1.998,.008)
 if not f.lod:
  for j in range(10):
   cuts=[-1.037]+[(i+.5*(j%2))*.414 for i in range(-2,3) if abs((i+.5*(j%2))*.414)<1.03]+[1.037]
   for a,b in zip(cuts,cuts[1:]):
    B('smoked' if f.r.random()<.64 else 'fired',(a+b)*.5,.393,.237+j*.195,b-a-.007,.049,.188,.006)
 for s in (-1,1):
  for i in range(7):
   B('splash' if not i else 'oldstone',s*1.144,.196,.193+i*.286,.28,.685,.28,.012)
  f.hit(s*1.144,.196,1.031,.28,.683,2.037)
  for z in (.252,1.697,1.946):
   B('iron' if z>1 else 'patina',s*1.144,.171,z,.323,.781,.113,.01)
  B('basalt',s*1.144,-.047,2.05,.376,1.202,.129,.017)
  f.beam('iron',(s*1.147,-.168,1.76),(s*1.147,-.967,2.103),.083,.079,.006)
 canopy(f,fx,fy)
 for x in (-1.015,-.87,-.725):hoop(f,x,-1.127,2.116,.054,.013)
 f.socket('flue',fx,fy,3.78)
RINGS=((0,1.331,.84,2.109),(0,1.304,.821,2.293),(.84,.53,.429,3.192),(1,.399,.361,3.426))
def canopy(f,fx,fy):
 """The hood over the forge: laid brick on a stone kerb, hollow and black within, from the piers to the flue.

 The kerb has a real thickness, so from the anvil the smith looks up past its edge into the throat. The courses lie
 to the slope and are black over the fire; two iron straps with bronze heads hold them, and a collar takes the flue.
 """
 table=np.array(RINGS)
 def ring(z,inset=0.):
  t,w,d=(float(np.interp(z,table[:,3],table[:,i])) for i in range(3));w-=inset;d-=inset
  return [(u*w+t*fx,v*d-.263+t*(fy+.263),z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
 if f.lod:return f.loft('brick',[ring(z) for z in table[:,3]])
 r=random.Random(f.key+' canopy')
 wide=lambda k,z:math.dist(ring(z)[k-1],ring(z)[k])
 BRICK=.026;BED=BRICK+.011;PITCH=.104;JOINT=.01;FOOT=2.235;TOP=3.166;N=int((TOP-FOOT)/PITCH);PITCH=(TOP-FOOT)/N
 # The kerb the courses stand on: moulded outside, and thick enough to be seen from below.
 f.loft('basalt',[ring(z,i) for z,i in ((2.097,.185),(2.097,.012),(2.112,-.014),(2.171,-.03),(2.199,-.026),(2.222,.004),(2.238,BED))],cap=False,wrap=False)
 # The throat: one black skin, seen from within.
 f.loft('smoked',[ring(z,i)[::-1] for z,i in ((2.096,.185),(2.3,.165),(3.12,.09))],cap=False,wrap=False);f.face('shadow',ring(3.12,.09)[::-1])
 f.loft('patina',[ring(z,BED) for z in (FOOT-.01,2.293,TOP+.03)],cap=False,wrap=False)          # the mortar
 for k in range(N):
  z=FOOT+k*PITCH;top=z+PITCH-JOINT
  for side in (0,1,2):          # left, front and right of one who stands before it; the back leans away from the wall, where nobody comes
   L=wide((side)%4,z+PITCH/2);n=max(2,round(L/.27));cut=[0,*[(i+.5*(k%2))/n+r.uniform(-.006,.006) for i in range(1-k%2,n)],1]
   for a,b in zip(cut,cut[1:]):
    e=JOINT/2/L;a+=e*(a>0);b-=e*(b<1);proud=r.uniform(0,.006)*(a>0)*(b<1);shift=(r.random(),r.random())
    def at(q,h,i):R=ring(h,i);p,s=np.array(R[side-1]),np.array(R[side]);return p+(s-p)*q
    A,B,C,D=at(a,z,BRICK-proud),at(b,z,BRICK-proud),at(b,top,BRICK-proud),at(a,top,BRICK-proud);i,j,m,l=at(a,z,BED+.004),at(b,z,BED+.004),at(b,top,BED+.004),at(a,top,BED+.004)
    stock='smoked' if k<2 or k<4 and r.random()<.55-.2*(k-2) else 'fired'
    for q in ((A,B,C,D),(i,A,D,l),(B,j,m,C),(i,j,B,A),(D,C,m,l)):f.face(stock,q,shift)
 # Two straps lie on the courses, and a stone collar takes the flue.
 for z,h in ((2.41,.074),(3.05,.066)):
  f.loft('iron',[ring(z,.02),ring(z,.008),ring(z+h,.008),ring(z+h,.02)],cap=False,wrap=False)
  w=float(np.interp(z,table[:,3],table[:,1]));c=np.array(ring(z+h/2,.008))
  for x in np.linspace(.09,.91,max(3,round(w*5))):
   p=c[0]+(c[1]-c[0])*x;stud(f,'bronze',(p[0],p[1]+.015,p[2]),(p[0],p[1]-.019,p[2]),.036,rounds=8,compact=True)
 f.loft('basalt',[ring(z,i) for z,i in ((TOP-.012,BED),(TOP-.012,-.012),(TOP+.02,-.03),(TOP+.062,-.03),(TOP+.086,.0))],cap=False,wrap=False)
 f.loft('brick',[ring(TOP+.06,.012),ring(3.426,0)],cap=False,wrap=False)
 for z,o,h in ((3.36,.03,.05),(3.42,.05,.06)):B=f.box;B('basalt',fx,fy,z,.8+o,.724+o,h,.01)
def hook_rail(f,x0,x1,y,z=1.72):
 # Fixed oak rail with wrought hooks at reach height, under a bracketed shelf.
 # Hung tools and stock stay separate objects.
 B=f.box;n=max(2,int((x1-x0-.2)/.21))
 B('oak',(x0+x1)/2,y-.02,z,x1-x0,.04,.11,.008)
 for j in range(n+1):
  x=x0+.1+j*(x1-x0-.2)/n
  B('iron',x,y-.065,z-.012,.018,.05,.018,.003);B('iron',x,y-.094,z+.016,.018,.018,.074,.003)
 B('oak',(x0+x1)/2,y-.115,z+.33,x1-x0,.23,.042,.008)
 for x in (x0+.16,x1-.16):
  B('iron',x,y-.015,z+.2,.03,.03,.24,.004);f.beam('iron',(x,y-.03,z+.09),(x,y-.2,z+.3),.028,.028,.004)
POCKET=1.166
def firewall(f,W,D,n):
 # A 150 mm fire skin with a thicker inner leaf. Each barred store is a real
 # pocket through that leaf. Its stepped head stays inside the arch ring.
 # Brick strings and pilaster strips panel the leaf above the arcade.
 B=f.box;top=2.21;y=D-.275;t=.25;face=D-.4
 B('plaster',0,D-.075,1.7,2*W,.15,3.4,hit=True)
 for z,h in [(.2725,.545),((3.4+top)/2,3.4-top)]:B('plaster',0,y,z,2*W,t,h,hit=True)
 edges=[-W]+[1.338*(i-.5*n)+.669+s*POCKET/2 for i in range(n) for s in (-1,1)]+[W]
 for a,b in zip(edges[::2],edges[1::2]):
  B('plaster',(a+b)/2,y,(.545+top)/2,b-a,t,top-.545,hit=True)
 for z,h,d in [(2.56,.09,.05),(3.2,.2,.08)]:B('brick',0,face-d/2,z,2*W-.02,d,h,.008)
 for i in range(n+1):B('brick',1.338*(i-.5*n),face-.03,2.855,.21,.06,.5,.008)
 for i in range(n):
  x=1.338*(i-.5*n)+.669
  for s in (-1,1):
   for u,v,head in [(.27,.45,2.15),(.45,POCKET/2,2.04)]:B('plaster',x+s*(u+v)/2,y,(head+top)/2,v-u,t,top-head)
  B('smoked',x,D-.162,(.545+top)/2,POCKET,.024,top-.545,.004)
  B('shadow',x,y,.553,POCKET,t,.016,.003)
def wall_niches(f,n):
 B=f.box
 B('splash',0,.099,.259,1.338*n+.334,.535,.525,.015,True)
 for i in range(n+1):
  x=1.338*(i-.5*n)
  for j in range(4):B('patina',x,.136,.684+.337*j,.21,.472,.331,.012)
  B('freestone',x,.084,1.824,.308,.615,.12,.012)
  f.hit(x,.138,1.151,.214,.491,1.391)
  if i==n:break
  a=x+.669
  B('patina',a,.043,.504,1.333,.754,.112,.01)
  f.arch('smoked',a,.113,1.853,.543,.129,.519,13,.317)
  B('patina',a,-.179,2.227,.159,.135,.247,.022)
  if not f.lod:
   for j in range(7):
    u=(j-3)*.158;top=1.85+.31*sqrt(1-(u/.54)**2)
    strap(f,'iron',a+u,.155,(top+.56)/2,.031,.058,top-.56,.004)
   for j in range(6):
    strap(f,'iron',a,.134,.649+.224*j,1.139,.037,.028,.004)
    if j in (1,4):
     for u in (-.408,.408):strap(f,'bronze',a+u,.111,.649+.224*j,.066,.039,.069,.011,collar=True)
   strap(f,'iron',a,.137,.832,1.137,.051,.049,.003)
def rosette(f,x,y,z,r):
 if f.lod:return
 for i in range(8):
  a=tau*i/8+.062
  def leaf(t,side):
   m=r*t;b=.159*r*side*sin(t*pi)
   return (x+m*cos(a)-b*sin(a),y-.021*(1-abs(side))*sin(t*pi),z+m*sin(a)+b*cos(a))
  for a0,a1 in zip([.085,.431,.748],[.431,.748,.996]):
   for j in (-1,0):
    # One sheet across a chased leaf, including its raised midrib.
    p=[leaf(a0,j),leaf(a1,j),leaf(a1,j+1),leaf(a0,j+1)]
    f.face('bronze',p,uv=[(u,v) for u,depth,v in p])
 stud(f,'bronze',(x,y+.009,z),(x,y-.032,z),r*.33,rounds=9)
TOP=.692
def shop(f):
 # Local -Y faces customer. Positive X points to the entrance.
 B=f.box
 for z,d,h,m in [(.109,.517,.217,'splash'),(.552,.46,.702,'oak'),(.897,.552,.091,'cedar'),(.992,TOP,.123,'oak')]:
  B(m,0,0,z,2.796,d,h,.013)
 f.hit(0,0,.523,2.808,.62,1.052)
 for x in [-1.365,1.365]:
  B('patina',x,0,.537,.174,.614,.89,.014)
  for z in (.137,.854):B('freestone',x,0,z,.196,.65,.113,.012)
 for i in range(-2,3):
  x=i*.512
  B('cedar',x,-.231,.536,.485,.062,.568,.013)
  for s in (-1,1):B('oak',x+s*.227,-.263,.528,.041,.041,.582,.005)
  f.arch('oak',x,-.272,.693,.204,.033,.041,11,.103,False)
  rosette(f,x,-.265,.536,.149)
  B('oak',x,-.274,.314,.453,.043,.037,.004)
  for side in (-1,1):
   B('oak',x+side*.184,-.273,.502,.041,.042,.372,.005)
   B('bronze',x+side*.184,-.282,.677,.061,.052,.046,.006)
 for z in (.26,.844,.944):
  strap(f,'bronze',0,-.298,z,2.57,.038,.027,.004)
  if not f.lod:
   for x in np.arange(-1.238,1.26,.214):stud(f,'bronze',(x,-.301,z),(x,-.33,z),.019,rounds=8,compact=True)
 # Cut-back wall cupboard against the solid cheek. Its east end clears glazing.
 x=.579;y=1.624
 B('oak',x,y,.516,1.682,.467,.998,.014,True)
 B('oak',x,y+.187,1.675,1.653,.08,1.667,.012)
 for j in range(5):B('oak',x+(j-2)*.4,y,1.693,.056,.461,1.494,.007)
 for j in range(5):
  z=.968+j*.35
  B('cedar',x,y,z,1.72,.479,.054,.006)
  B('oak',x,y-.23,z-.014,1.733,.066,.071,.007)
 B('cedar',x,y,2.419,1.829,.559,.095,.011)
 # Window-height screen with a hammered scroll on every arch.
 for s in (-1,1):
  B('oak',s*1.34,.047,1.981,.112,.154,1.962,.009)
  for z in (1.142,2.142,2.836):B('bronze',s*1.34,.047,z,.124,.159,.063,.005)
 for z in (2.174,2.863):
  B('oak',0,0,z,2.85,.158,.099,.009)
  strap(f,'bronze',0,-.082,z-.019,2.851,.024,.022,.003)
 from fittings import wicket
 wicket(f,half=1.319,top=2.137,bottom=1.055,opening=1.071,right=.375)
 for j in range(-3,4):
  x=j*.37
  strap(f,'iron',x-.181,0,2.51,.024,.036,.622,.003)
  f.arch('iron',x,0,2.484,.166,.021,.033,9,.19,False)
  if not f.lod:
   hoop(f,x,-.004,2.74,.066,.014,'bronze')
   for s in (-1,1):
    points=[]
    for t in np.linspace(0,2.62*pi,19):
     r=.118-.0123*t
     points.append((x+s*(.081+r*.731*cos(t)),-.006,2.42+r*sin(t)))
    bend(f,'iron',points,.015)
    square(f,'iron',(x+s*.159,0,2.226),points[0],.017)
def structure(f,W,D,flue):
 from truss import suspended
 suspended(f,W,D,flue=flue)
 for side in (-1,1):
  # The narrow dado keeps plaster clear of the wet apron below.
  with f.at(0,side*(D-.361),0,0 if side==1 else pi):
   if side==1:
    for x in (-1,1):
     f.box('splash',x*(W+2)*.5,-.036,.345,W-2,.128,.667,.014)
     f.box('patina',x*(W+2)*.5,-.048,.698,W-2,.163,.087,.011)

def sales_line(D):
 # Reserve a full turn from the public aisle to the merchant. Take the
 # actual bench edge, the end cap of the grille and an unobstructed
 # 1.246 m aisle. Deeper halls can keep the original sales line.
 return min(2.7-D,D-.961-.777/2-1.463-1.246)

def places(h):
 W,D,x=dimensions(h);y=2.7-D
 # Select the innermost actual niche, allowing an even number of openings.
 fuel=.669 if h['niches']%2==0 else 0
 # The cash box sits on the fixed sales counter. The merchant stands in
 # the gap between the cupboard and the counter, facing the customer.
 seller=W-1.462
 return {
 'Forge':([-W+1.441,y,.139,-pi/2],[1.807,1.24,1.595],[-W+2.991,y,.017]),
 'Wheel':([-W+1.55,D-1.1,.017,pi],[1.229,.86,1.57],[-W+2.719,D-1.562,.016]),
 'Armour':([W-1.682,D-.961,.014,pi],[1.73,.777,1.461],[W-1.331,D-1.971,.011]),
 'Fuel':([fuel,D-.792,.568,pi],[.754,.351,.905],[fuel,D-1.674,.016]),
 'Sales':([W-2.321,sales_line(D)-.748,1.061,-pi/2],[.657,.404,.327],[seller,sales_line(D)-.561,.015])}
def reserves(h):
 return [dict(role=k,position=p,extent=e,access=a,fit='provisional clearance pending game bounds') for k,(p,e,a) in places(h).items()]
def windows(h):
 W,D,x=dimensions(h)
 for i,m in enumerate(h['front']):
  yield 1.6-W+3.2*i,-D,0,m
  yield 1.6-W+3.2*i,D,pi,h['back'][i]
 for i,m in enumerate(h['left']):
  yield -W,1.6-D+3.2*i,-pi/2,m
  yield W,1.6-D+3.2*i,pi/2,h['right'][i]
def build(f,h):
 W,D,x=dimensions(h);y=2.7-D;B=f.box
 floor(f,W,D,x,h['share'])
 for a,b,t,m in windows(h):
  if t==pi:continue
  with f.at(a,b,0,t):bay(f,m,'plaster')
 firewall(f,W,D,h['niches'])
 for s in (-1,1):
  a,b=sorted((s*(h['niches']*.669+.85),s*(W-.55)))
  if b-a>.9:hook_rail(f,a,b,D-.4)
 # Continuous weather stop behind the separate 1.48 m door in a 1.50 m opening.
 with f.at(x,-D,0):
  for s in (-1,1):B('oak',s*.742,.204,1.138,.075,.094,2.33,.006)
  B('oak',0,.204,2.274,1.584,.092,.102,.008)
  B('basalt',0,.143,.005,1.679,.27,.067,.007)
 structure(f,W,D,h["flue"])
 with f.at(0,D-.656):wall_niches(f,h['niches'])
 with f.at(-W+1.148,y,0,pi/2):hood(f,h['flue'][1]-y,-h['flue'][0]-W+1.148)
 rail=sales_line(D)
 with f.at(W-2.321,rail,0,-pi/2):shop(f)
 for s in (-1,1):
  with f.at(s*(h['niches']*.669+.458),D-.498,2.238):
   B('iron',0,-.166,.439,.048,.49,.068,.008)
   B('iron',0,.049,.322,.094,.093,.373,.008)
   with f.at(0,-.348):lantern(f,True)
 drain(f,-W+2.558,D-.911,.009)
 for i in (-1,1):
  with f.at(i*(W-2.24),-D+.978,2.401):
   pin(f,'iron',(0,0,.522),(0,0,.967),.033,rounds=7)
   lantern(f)
 for k,(p,e,a) in places(h).items():
  f.socket('station-'+k,*a);f.socket('reserve-'+k,*p)
 f.socket('station-Customer',W-3.379,rail,.016)
 # Stand a full body clear of the oversailing counter top, not its narrower hull.
 f.socket('station-Wicket',W-2.321+TOP/2+.467,rail+.069,.016)

def lights(h):
 W,D,x=dimensions(h)
 a=[dict(position=[s*(h['niches']*.669+.458),D-1.108,2.102],color=[1,.487,.197],watts=32,size=.257) for s in (-1,1)]
 a.append(dict(position=[0,-1.24,3.58],color=[1,.807,.632],watts=124,size=1.324))
 for u,v,t,m in windows(h):
  if m!='W':continue
  dx,dy=-sin(t),cos(t)
  a.append(dict(position=[u+dx*.58,v+dy*.58,1.737],color=[.88,.904,1],watts=64 if t==0 else 93,size=.98,sizeY=1.303,direction=[dx,dy,-.37]))
 for i in (-1,1):
  a.append(dict(position=[i*(W-2.24),-D+1.029,2.09],color=[1,.514,.234],watts=37,size=.23))
 return a
def register(lib,spec=plan):
 for h in spec.values():
  dimensions(h)
  lib[h['shell']]=partial(build,h=h)
def rooms(spec=plan):
 result={}
 for name,h in spec.items():
  W,D,x=dimensions(h)
  result[name]=dict(exterior=name,shell=h['shell'],door='Leaf',transform=[x,-D+.103,0,pi],arrival=[x,-D+1.233,.038,0],
   routes=dict(aisle=[[x,-D+1.233,.038],[x,0,.016],[x,D-1.672,.016]]),reserves=reserves(h),views=h.get('views'),exposure=.34,lights=lights(h))
 return result

"""A ruined sanctuary. Geometry is local in metres with a dry path around an empty planting bed."""
from fabric import *
from functools import partial

def course(f,m,x,y,z,w,d,h,b=.013):
 f.box(m,x,y,z+h*.5,w,d,h,b)

def shaft(f,m,x,y,profile,n=8):
 f.loft(m,[[(x+r*cos((i+.5)*tau/n),y+r*sin((i+.5)*tau/n),z) for i in range(n)] for z,r in profile])

def crownstone(f,x,y,z,w,d,h,rng):
 if min(w,d)>.18:
  from fracture import head
  # Keep the same RNG advancement as the small fragment stock below.
  phase=rng.random()*tau
  for _ in range(23):rng.random()
  with f.at(x,y,z):head(f,'ivory','ivory',w,d,h,phase=phase)
  return
 # Riven cap. Cut a broken section all the way through the uppermost course.
 base=[(-.45,-.5),(.23,-.5),(.5,-.39),(.5,.285),(.43,.5),(-.32,.5),(-.5,.35),(-.5,-.33)]
 heights=[z+h*rng.uniform(.28,1.08) for p in base]
 a=[(x+u*w,y+v*d,z) for u,v in base]
 b=[(x+u*w*rng.uniform(.77,1),y+v*d*rng.uniform(.8,1),t) for (u,v),t in zip(base,heights)]
 f.loft('ivory',[a,b],cap=False);f.face('ivory',a[::-1]);peak=(x+.108*w,y-.114*d,z+.967*h)
 for j in range(len(b)):f.face('patina',[peak,b[j-1],b[j]])

def tendril(f,pts,thick,mat='moss',taper=.78):
 # Keep every petiole station. Slender shoots use four sides in game.
 plant=mat in ('moss','worn') and getattr(f,'profile','source')=='game'
 n=3 if f.lean and plant else 4 if f.lod or plant else 6;rows=[];last=None
 if f.lean and len(pts)>4:pts=[*pts[:1],*pts[1:-1:2],pts[-1]]
 for i,c in enumerate(pts):
  dz=unit(np.subtract(pts[min(i+1,len(pts)-1)],pts[max(i-1,0)]))
  dx=unit(np.cross(dz,[0,1,0] if abs(dz[1])<.93 else [1,0,0])) if last is None else unit(last-dz*np.dot(dz,last))
  last=dx;dy=np.cross(dz,dx);r=thick*(1-taper*i/(len(pts)-1))
  rows.append([c+r*(cos(a*tau/n)*dx+sin(a*tau/n)*dy) for a in range(n)])
 f.loft(mat,rows)

def folded_leaf(f,material,outline,centre,depth):
 # Two distinct hubs meet a shared perimeter. Face each fan away from
 # the other, even on a mirrored shoot. Avoid coplanar reversed cards.
 p=np.asarray(outline,float)
 mid=p.mean(axis=0)
 normal=unit(np.cross(p-mid,np.roll(p,-1,axis=0)-mid).sum(axis=0))
 shift=normal*(depth*.5)
 if f.lean:
  # A leaf folded on its midrib: two halves, each with a front and a back.
  k=len(p)//2;q=[p[0],p[max(1,k-1)],p[k],p[-2]]
  for a in ((q[0],q[1],q[2]),(q[0],q[2],q[3])):f.sheet(material,list(a))
  return
 for i in range(len(p)):
  f.face(material,[centre+shift,p[i-1],p[i]])
  f.face(material,[centre-shift,p[i],p[i-1]])

def foliage(f,x,y,z,fall,w,seed):
 # The woody leader begins inside a bedding joint. Side shoots curl back
 # towards the stone, taper, and carry leaves folded on a shared midrib.
 rng=random.Random(seed)
 for i in range(7):
  start=x+rng.uniform(-w*.52,w*.52);phase=rng.random()*tau
  span=fall*rng.uniform(.47,1.03);steps=max(4,round(span/.134));pts=[(start,y+.19,z-.092)]
  for j in range(steps+1):
   t=j/steps
   pts.append((start+.17*sin(phase+t*4)+.055*sin(phase*2+t*13),y-.04-.081*(1+sin(phase*.5+t*7)),z+.053-t*span))
  if f.lod:
   if i%2:continue
   tendril(f,[pts[0],*pts[1::3]],.07)
   continue
  tendril(f,pts,.025 if i%3 else .038,'moss' if i%3 else 'worn')
  for j,P in enumerate(pts[1:]):
   for sign in (-1,1):
    if rng.random()<.21:continue
    q=rng.uniform(.103,.192)*(1-.34*j/steps);a=rng.uniform(-.78,.79)
    m=rng.choice(['leaf','moss','leaf','leaf','moss'])
    with f.at(*P,a):
     k=np.array([sign*q,-q*.53,-q*rng.uniform(.58,1.66)])
     mid=k*.53+[0,-.035,.031]
     chain=[(0,0,0),(.14*sign*q,-.34*q,.31*q),(.68*sign*q,-.32*q,.18*q),
            (.89*sign*q,-.31*q,-.27*q),k,(-.086*sign*q,-.62*q,-.87*q),(-.21*sign*q,-.58*q,-.36*q)]
     if getattr(f,'profile','source')=='game':del chain[1]
     folded_leaf(f,m,chain,mid,.083*q)

def pier(f,x,y,h,seed,rich=False):
 rng=random.Random(seed);B=f.box
 B('splash',x,y,-.205,1.318,1.318,.641,.037)
 B('patina',x,y,.235,1.293,1.293,.274,.024)
 B('ivory',x,y,.466,1.184,1.184,.224,.023)
 shaft(f,'ivory',x,y,[(.54,.61),(.64,.607),(.71,.527),(.754,.518),(h-.12,.49),(h,.514)])
 f.hit(x,y,h*.5,1.06,1.06,h)
 if not f.lod and h>1.3:
  for a in [0,pi/2,pi,3*pi/2]:
   with f.at(x,y,0,a):
    course(f,'patina',0,-.474,.718,.143,.054,h-.789,.013)
    for t in (-1,1):course(f,'ivory',t*.118,-.468,.718,.061,.097,h-.769,.01)
 if rich:
  if not f.lod:
   for dz in (-.163,-.097):course(f,'bronze',x,y,h+dz,1.039,1.039,.035,.005)
   seam(f,x+.108,y-.536,h+.316,.631,.109,rng)
  for z,w,t,m in [(h-.08,1.14,.167,'patina'),(h+.087,1.27,.228,'ivory'),(h+.315,1.013,.087,'freestone')]:course(f,m,x,y,z,w,w,t)
  shaft(f,'ivory',x,y,[(h+.37,.462),(h+.59,.415),(h+.649,.343),(h+.954,.166),(h+1.229,.031)])
 else:crownstone(f,x,y,h,.954,.954,rng.uniform(.129,.514),rng)

def wall(f,L,grade):
 rng=random.Random(f.key)
 core=.276*(grade+1)
 course(f,'splash',0,0,-.902,L,.84,1.014,.017)
 course(f,'patina',0,0,.077,L,.936,.188)
 # Broken ranging courses reuse the same butt joint at both ends.
 tops=[]
 for i in range(grade+1):
  n=round(L/.94)+i%2;pitch=L/n
  for j in range(n):
   x=(j+.5)*pitch-L/2;z=.261+.283*i
   if i==grade and j<2 and grade>1:continue
   d=rng.uniform(.652,.746)
   course(f,rng.choice(['freestone','ivory','ivory','ivory','patina']),x,0,z,pitch-.011,d,.28,.018)
   if i==grade or (i==grade-1 and grade>1 and j<2):tops.append((x,z+.28,pitch))
 # Solid as high as the stones stand in each place: the broken end is a step lower than the capped one.
 runs=[]
 for x,z,w in sorted(tops):
  h=z+(.21 if grade<=1 or x>.48 else .2 if x<-.08 else 0.)
  if runs and abs(runs[-1][2]-h)<.05:runs[-1][1]=x+w/2
  else:runs.append([x-w/2,x+w/2,h])
 for u,v in zip(runs,runs[1:]):u[1]=v[0]                               # two courses' joints do not meet: the step stands at the upper one
 for a,b,h in runs:f.hit((a+b)/2,0,(h-.333)/2,b-a,.811,h+.333)
 for x,z,w in tops:
  if grade<=1 or x>.48:
   course(f,'patina',x,0,z,w-.008,.811,.088,.011)
   course(f,'ivory',x,0,z+.084,w-.009,.916,.162,.018)
  elif x<-.08:crownstone(f,x,0,z,w-.032,.69,rng.uniform(.13,.3),rng)
 if grade>1:
  x,z,w=tops[-2]
  with f.at(x,0,0,pi if grade%2 else 0):foliage(f,0,-.446,z+.201,min(1.379,z),.646,109+grade)

def brace(f,d,w,H):
 # The arch springs from a stepped shoulder, propped against the outward thrust.
 B=f.box
 for row in range(4):
  z=.34+row*(H-.34)/4
  h=(H-.34)*.25
  length=1.25-.211*row
  B('patina' if row==0 else 'freestone',length*.5,0,z+h*.5,length,d*.69,h-.006,.026,True)
  B('ivory',length*.5,0,z+h-.063,length+.141,d*.78,.135,.016)
 B('splash',.626,0,.11,1.499,d*.86,.598,.031,True)
 B('patina',.703,0,.37,1.399,d*.94,.151,.017)
 # Cant a pair of figured cheeks into the return.
 if f.lod:return
 for sign in (-1,1):
  for u,v,h in [(.241,.691,.179),(.373,.676,.101)]:
   f.beam('ivory',(1.29-u,sign*d*.367,.443),(.715-u,sign*d*.371,H-.06),h,.116,.012)
  with f.at(.66,sign*d*.442,0,pi if sign==1 else 0):
   f.slab('basalt',[(0,.684),(.181,.91),(0,1.139),(-.181,.91)],0,.084)
   f.slab('bronze',[(0,.758),(.092,.91),(0,1.071),(-.092,.91)],-.039,.028)

def seam(f,x,y,z,along,spread,rng,*,seat=0):
 # Rooted islands, not a flat strip. Each tuft has a buried edge, frayed
 # shoulders and an uneven ridge over a real mortar joint.
 if f.lod:return
 n=max(3,round(along/(.095 if f.lean else .048)))
 prev=None
 for i in range(n+1):
  q=i/n
  r=max(.08,sin(pi*q)**.51)*rng.uniform(.37,1.14)*spread
  u=x+(q-.5)*along;v=y+rng.uniform(-.012,.012)
  h=rng.uniform(.004,.017)
  # Bury both terminal roots in the flag shoulders, beneath the open joint.
  heel=max(r,seat) if i in (0,n) else r
  line=[(u,v-heel,-.034+z),(u,v-r*.61,z+.002),(u,v,z+h),(u,v+r*.48,z+.004),(u,v+heel*.897,z-.034)]
  if f.lean:line=line[1:4]
  if prev:
   for k in range(len(line)-1):f.face('moss' if k==1 and i%3 else 'leaf',[prev[k],line[k],line[k+1],prev[k+1]])
  if i in (0,n):
   # Fan the narrow ends from a shoulder so the root edge stays unbroken.
   cap=line[1:]+line[:1]
   f.face('leaf',cap if i==0 else [cap[0],*cap[:0:-1]])
  prev=line

def lancet(f,x,y,z,w,h,thick,mat):
 # The same two-centred profile works for a chased fillet or a cast bar.
 for s in (-1,1):
  run=[(x+s*w*.5*(1-t*t),y,z+h*(1.26*t-.26*t*t)) for t in np.linspace(0,1,8)]
  tendril(f,run,thick,mat,0)

def screen(f):
 def head(x):return 2.986+1.277*sqrt(max(0.,1-(x/1.121)**2))
 for i in range(-3,4):
  x=.313*i;top=head(x)
  course(f,'iron',x,-.412,1.214,.048,.064,top-1.174,.007)
  if f.lod:continue
  course(f,'bronze',x,-.445,1.29,.021,.016,top-1.29,.004)
  for z in (1.762,2.412,2.936):
   shaft(f,'bronze',x,-.411,[(z-.067,.026),(z-.036,.056),(z+.025,.056),(z+.067,.026)])
  if i>=3:continue
  for z,rise in [(1.761,.361),(2.411,.376),(2.935,head(x+.1565)-3.051)]:
   lancet(f,x+.1565,-.418,z,.313,rise,.025,'iron')
   lancet(f,x+.1565,-.441,z,.313,rise,.012,'bronze')
   if z<2.8:
    course(f,'bronze',x+.1565,-.413,z+rise-.032,.026,.041,.647-rise+.052,.005)
  if -3<i<2:lancet(f,x+.1565,-.385,2.791,.939,head(x+.1565)-2.739,.019,'bronze')
 if not f.lod:
  for r in (1.246,1.433):
   tendril(f,[(r*cos(q),-.738,2.986+(r+.156)*sin(q)) for q in np.linspace(0,pi,29)],.026,'bronze',0)

def blind(f):
 # A later blind wall and forged grille bar the sunken sanctuary. The sill,
 # blocking stones and rail seats remain fixed and there is no door marker.
 B=f.box
 rng=random.Random(55)
 B('splash',0,.18,.121,5.278,1.601,.841,.033)
 B('patina',0,.181,.528,5.412,1.794,.219,.029)
 B('oldstone',0,.516,2.076,4.284,1.293,3.412,.023)
 B('patina',0,-.2,.963,3.149,1.23,.753,.018)
 B('shadow',0,-.211,2.651,2.361,.126,2.951,.012)
 f.hit(0,.176,1.937,5.157,1.746,4.491)
 screen(f)
 for side in (-1,1):
  with f.at(side*1.24,-.659,.636):
   seam(f,0,0,0,.534,.096,rng)
   underleaf(f,0,0,-.021,.496,.442,rng)
 for j in range(5):
  count=3+j%2
  for i in range(count):
   if i==0 and j>=3:continue
   x=2.52*((i+.5)/count-.5)
   course(f,rng.choice(['oldstone','splash','patina','basalt']),x,-.519,1.257+j*.213,2.51/count-.008,.326,.201,.013)
 for side in (-1,1):
  with f.at(side*1.367,-.271,0):
   course(f,'ivory',0,0,.693,.452,1.034,2.234,.022)
   shaft(f,'freestone',0,-.526,[(.688,.149),(.84,.201),(1.013,.134),(2.683,.131),(2.914,.192)])
   course(f,'patina',0,0,2.785,.701,1.284,.249)
  with f.at(side*2.293,0,0):
   pier(f,0,0,4.626 if side<0 else 3.954,side+4,side<0)
   foliage(f,0,-.554,3.854 if side>0 else 4.883,2.914,.971,'return'+str(side))
  for j in range(5):
   course(f,'freestone',side*1.71,.226,3.569+j*.379,.717,1.057,.373,.022)
 course(f,'splash',0,.264,3.321,4.371,.997,1.526,.021)
 f.arch('ivory',0,-.218,2.986,1.121,.397,.981,13,rise=1.277)
 f.arch('patina',0,-.672,2.986,1.483,.139,.207,15,rise=1.639)
 f.arch('freestone',0,-.702,2.986,1.121,.092,.144,15,rise=1.277)
 for j in range(4):
  for i in range(7):
   if i+j>6 or (i==1 and j==3):continue
   course(f,'freestone' if i%3 else 'ivory',(i-3)*.606,.227,4.795+j*.338,.599,.991,.328,.018)
 for j in range(6):
  u=(j-3)*.606
  crownstone(f,u,.221,4.742+.338*(3 if j==1 else min(4,7-j)),.572,.929,.451,rng)
 f.slab('ivory',[(0,4.122),(.287,4.573),(0,5.095),(-.287,4.573)],-.551,.603)
 f.slab('bronze',[(0,4.217),(.185,4.573),(0,4.972),(-.185,4.573)],-.866,.059)
 foliage(f,.911,-.314,5.813,2.293,.931,'shutter')
 foliage(f,-.837,-.306,6.147,1.744,.828,'collapse')

def sill(f,u,v):
 # Return block above a dark foundation running into the tidal bank.
 f.box('splash',0,0,-.949,u,v,2.077,.034,True)
 count=max(2,round(u/.981))
 for i in range(count):
  x=(i-(count-1)*.5)*u/count
  f.box('patina',x,0,.097,u/count-.014,v+.094,.264,.019)
  f.box('oldstone',x,-v*.546,-.184,u/count-.018,.149,.318,.013)

def remnant(f,length,angle):
 # Half-buried fallen archivolt anchored into the old wall line.
 from polish import voussoir
 rng=random.Random(f.key)
 with f.at(a=angle):
  for j in range(length):
   a=j*.169+.001;b=(j+1)*.169-.001
   x=3.21*sin(a+.083);y=3.21*(1-cos(a+.083))
   with f.at(x,y,0,a+.083):
    f.hit(0,0,.029,.521,.817,.312)
   if f.lod:
    with f.at(0,3.21,0,-pi/2):wedge(f,'patina',a,b,2.831,.759,.228,.418)
    continue
   with f.at(0,3.21,0,axes=np.array([[1.,0,0],[0,0,1.],[0,-1.,0]])):
    depth=.533+rng.uniform(-.077,.041)
    if j in (0,length-1):
     from fracture import archivolt
     for mat,y,r,w,d in (('freestone',0.,2.821,.823,depth),
                         ('ivory',-.277,2.921,.174,.167),('patina',-.265,3.386,.18,.191)):
      archivolt(f,mat,0,y,0,r,w,d,a-pi/2,b-pi/2,free=1 if j else -1,trim=bool(y))
     continue
    voussoir(f,'freestone',0,0,0,2.821,.823,depth,a-pi/2,b-pi/2,2.821)
    voussoir(f,'ivory',0,-.277,0,2.921,.174,.167,a-pi/2,b-pi/2,2.921)
    voussoir(f,'patina',0,-.265,0,3.386,.18,.191,a-pi/2,b-pi/2,3.386)

def ogive(f,kind):
 from polish import voussoir
 # Opposite centres and two archivolts around a recessed broad face band.
 major=kind=='Crown'
 rise,r,d,w,left,right={'Crown':(5.194,4.65,1.24,.91,11,8),'Half':(3.28,3.057,.88,.65,7,4),
  'Wound':(3.885,3.057,.967,.72,3,9),'Scar':(3.521,3.157,.89,.64,9,1)}[kind]
 rng=random.Random(kind)
 for side,n in [(-1,left),(1,right)]:
  D=r/2+w*.656
  H=rise-.534;X=D*side
  f.hit(X,0,rise*.5,w+.527,d+.385,rise)
  if major or kind=='Scar':
   with f.at(X+side*(w/2+.102),0,0,0 if side>0 else pi):brace(f,d,w,H*.83)
  if not f.lod:
   for k in (-1,1):
    with f.at(X+k*(w+.317)/2,0,0,k*pi/2):
     course(f,'patina',0,-.011,.771,d*.678,.083,H-.771,.018)
     for sidepiece in (-1,1):
      course(f,'ivory',sidepiece*d*.306,-.027,.765,.097,.129,H-.762,.012)
      for z0 in np.linspace(1.041,H-.223,4):
       f.slab('ivory',[(0,z0-.143),(.173,z0),(0,z0+.143),(-.173,z0)],-.052,.097)

  for z,a,b,t,m in [(-.567,.71,.59,.671,'splash'),(.079,.72,.53,.372,'patina'),(.44,.618,.461,.186,'ivory'),
                    (.618,.37,.293,.183,'freestone'),(.792,.317,.227,H-.781,'ivory'),(H,.607,.41,.196,'patina'),
                    (H+.19,.79,.61,.262,'ivory'),(H+.443,.627,.437,.12,'freestone')]:
   course(f,m,X,0,z,w+a,d+b,t,.023)
  for turn in (0,pi):
   with f.at(X,0,0,turn):
    for k in (-1,1):
     t=k*(w*.5-.073)
     shaft(f,'ivory',t,-d/2-.126,[(.72,.167),(.974,.163),(1.124,.113),(H-.155,.107),(H,.181)])
    course(f,'patina',0,-d/2-.122,.868,.388,.057,H-.923)
    if not f.lod:
     for sideband in (-1,1):
      course(f,'bronze',sideband*.179,-d/2-.156,.858,.026,.029,H-.857,.005)
     for dz in (.047,.135):
      course(f,'bronze',0,-d/2-.212,H+dz,w+.58,.031,.031,.004)
    if not f.lod:
     for z in np.linspace(1.19,H-.24,4 if major else 3):
      f.slab('ivory',[(0,z-.226),(.155,z),(0,z+.226),(-.155,z)],-d/2-.163,.057)
      f.slab('bronze',[(0,z-.122),(.051,z),(0,z+.122),(-.051,z)],-d/2-.194,.018)
  tip=rise+(2.286 if major and side<0 else 1.314 if n>3 else .64)
  shaft(f,'ivory',X+side*.284,0,[(rise,.417),(rise+.269,.47),(tip-.142,.088),(tip,.016)])
  for j in range(n):
   a=j*pi/36+.00091;b=(j+1)*pi/36-.00093
   if side<0:a,b=pi-b,pi-a
   centre=-side*r*.5
   if f.lod:
    f.slab('ivory',[(centre+(r+h)*cos(q),rise+(r+h)*sin(q)) for q,h in [(a,0),(a,w),(b,w),(b,0)]],0,d)
    continue
   voussoir(f,'ivory' if j%5!=2 else 'freestone',centre,0,rise,r,w,d+rng.uniform(-.014,.017),a,b,r)
   for sign in (1,-1):
    for part,t,y,dep,mat in [(.035,.136,.027,.144,'ivory'),(.347,.08,.008,.074,'patina'),(.763,.142,.041,.139,'ivory')]:
     radius=r+w*part
     voussoir(f,mat,centre,sign*(d/2+y),rise,radius,t,dep,a,b,radius)
   # Gilt follows a continuous groove, interrupted at the individual cuts.
   for sign in (-1,1):
    radius=r+w*.272
    tendril(f,[(centre+radius*cos(t),sign*(d/2+.009),rise+radius*sin(t)) for t in (a,(a+b)/2,b)],.019,'bronze',0)
   if j in (0,1,3,6,7) and j<n-1:
    radius=r+w-.073
    voussoir(f,'freestone',centre,0,rise,radius,.149+.128*(j%3),d-.123,a,b,radius)
   if j%3==2:
    for sign in (1,-1):
     angle=(a+b)/2
     with f.at(centre+(r+w*.58)*cos(angle),sign*(d/2+.011),rise+(r+w*.58)*sin(angle),
       axes=np.array([[cos(angle),0,-sin(angle)],[0,1,0],[sin(angle),0,cos(angle)]])):
      f.slab('freestone',[(0,-.142),(.125,0),(0,.142),(-.125,0)],0,.105)
  # Fracture through the last full voussoir. Its mating section is normal
  # to the same arc as the ring, with the break on the unsupported end.
  end=n*pi/36 if side>0 else pi-n*pi/36
  basis=np.array([[side*cos(end),0,-side*sin(end)],[0,1.,0],[side*sin(end),0,side*cos(end)]])
  with f.at(centre+(r+.5*w)*cos(end),0,rise+(r+.5*w)*sin(end),axes=basis):
   crownstone(f,0,0,-.049,w*.973,d*.937,.208+w*.137,random.Random(kind+str(side)))
  for k in (0,1):
   with f.at(X,0,0,k*pi):
    if (side>0)==bool(k) or major:
     foliage(f,0,-d/2-.309,rise-.15,rise*(.42 if side<0 else .79),w+.29,kind+str(k)+str(side))
  if n>6:
   q=(n-.632)*pi/36
   x=side*((r+w)*cos(q)-r*.5);z=rise+(r+w)*sin(q)
   foliage(f,x,-d/2-.102,z,1.927 if major else 1.274,.636,kind+str(side))

def wedge(f,mat,start,stop,r,t,z,th,n=3,bevel=.012):
 # Independent radial joints. Revolve the bedding edge and cheek returns.
 b=min(bevel,th*.33,t*.19)
 profile=[(r,z-th),(r+t,z-th),(r+t,z-b),(r+t-b,z),(r+b,z),(r,z-b)]
 if f.lod:profile=[(r,z-th),(r+t,z-th),(r+t,z),(r,z)]
 rows=[]
 for a in np.linspace(start,stop,n+1):
  rows.append([(R*cos(a),R*sin(a),Z) for R,Z in profile])
 f.face(mat,rows[0]);f.face(mat,rows[-1][::-1])
 for A,B in zip(rows,rows[1:]):
  for j in range(len(A)):f.face(mat,[A[j-1],B[j-1],B[j],A[j]])

def wreath(f,r,w,count):
 weather=random.Random(591)
 a=tau/count
 for j in range(count):
  k=j*a
  # Standing curb with a projecting coping and a gilt drip below its lip.
  cap=.263+.006*sin(j*2.611)
  wedge(f,'patina',k+.0016,k+a-.0016,r,.315,cap-.062,.353)
  wedge(f,'ivory' if j%3 else 'freestone',k+.0017,k+a-.0017,r,.347,cap,.073)
  if not f.lod:
   wedge(f,'bronze',k+.0017,k+a-.0017,r+.308,.027,cap-.069,.027,bevel=.003)
   if j%3:
    with f.at(a=k+a*.747):
     with f.at(r+.385,0,0,pi/2):seam(f,0,0,.085,.383,.081,weather)
  wedge(f,'patina',k+.001,k+a-.001,r+.313,.4,.085,.216)
  for i in (0,1):
   wedge(f,'worn' if j%5 else 'patina',k+a*i*.5+.001,k+a*(i+1)*.5-.001,r+.71,w-r-1.042,.068,.195)
  wedge(f,'freestone' if j%3 else 'ivory',k+.001,k+a-.001,w-.33,.33,.071,.176)
  for R,ext,h in [(r,.327,cap-.006),(r+.319,.378,.085),(r+.68,w-r-.68,.064)]:
   with f.at(a=k+a*.5):f.hit(R+ext*.5,0,h*.5-.08,ext,2*(R+ext)*math.tan(a/2)+.008,h+.16)
  if j%5==2 and not f.lod:
   with f.at(a=k+a*.5):
    for s in (1,-1):
     outline=[(r+.782,0,.072),(r+1.416,s*.28,.072),(w-.537,0,.072),(r+1.434,s*.115,.072)]
     if s==1:outline.reverse()
     f.loft('basalt',[[(u,v,.045) for u,v,z in outline],[(u,v,.084) for u,v,z in outline]])
    f.box('bronze',r+1.501,0,.081,1.089,.053,.024,.005)
 # Deliberately empty. Keep the bed independent from the paving and all paths.
 shaft(f,'earth',0,0,[(-.24,r+.012),(.019,r+.012)],count*2)
 if not f.lod:f.hit(0,0,-.09,1.9*r,1.9*r,.2)
 if not f.lod:
  for i in range(count):
   if i%4==2:continue
   with f.at(a=(i+weather.random())*a):
    with f.at(r-.026,0,0,pi/2):seam(f,0,0,.017,weather.uniform(.204,.626),weather.uniform(.05,.112),weather)
 f.socket('planting',0,0,.019)
 if not f.lod:
  for i in range(count):
   a=tau/count
   start=(i+.026)*a
   for t,span,mat in [(.018,.49,'basalt'),(.513,.414,'patina')]:
    wedge(f,mat,start+a*t,start+a*(t+span),w-.731,.316,.088,.084,2)
   for radius in (w-.427,w-.798):
    wedge(f,'ivory',a*i+.001,a*(i+1)-.001,radius,.068,.093,.069)


def flag_shell(f,material,part,top,base=-.127,*,hit=True):
 """One closed stone per clipped outline, with no walls on cap diagonals."""
 import shapely as sh
 oriented=sh.orient_polygons(part)
 loops=[list(r.coords)[:-1] for r in (oriented.exterior,*oriented.interiors)]
 for triangle in sh.get_parts(sh.constrained_delaunay_triangles(part)):
  pts=list(sh.orient_polygons(triangle).exterior.coords)[:-1]
  f.face(material,[(u,v,base) for u,v in reversed(pts)])
  f.face(material,[(u,v,top) for u,v in pts])
  # A standalone clipped flag still carries its own bearings.
  if hit:
   a,b,c,d=triangle.bounds
   f.hit((a+c)/2,(b+d)/2,top-.095,c-a,d-b,.19)
 for loop in loops:
  for i,(x,y) in enumerate(loop):
   u,v=loop[i-1]
   f.face(material,[(u,v,base),(x,y,base),(x,y,top),(u,v,top)])

def path_bearings(f,run,paths,x,y,r):
 """Continuous walk bed. Fit the clipped junctions independently from the flag joints."""
 import shapely as sh
 # The first 0.65 m inside the walk belongs to the higher ring paving.
 # Remain outside its inner curb for the shallowest permitted annulus.
 allowed=run.buffer(.064) | (sh.Point(x,y).buffer(r+.008)-sh.Point(x,y).buffer(r-.65))
 sh.prepare(allowed)
 parts=[]
 def lay(p):
  if p.area<1e-7:return
  box=p.minimum_rotated_rectangle
  (x0,y0),(x1,y1),(x2,y2),*_ = box.exterior.coords
  a,b=math.dist((x0,y0),(x1,y1)),math.dist((x1,y1),(x2,y2))
  angle=atan2(y1-y0,x1-x0)
  if not allowed.covers(box):
   if a<b:angle+=pi/2
   u,v=cos(angle),sin(angle)
   cx,cy=box.centroid.coords[0]
   span=a+b
   cutter=sh.Polygon([(cx+span*(i*u-j*v),cy+span*(i*v+j*u)) for i,j in [(0,1),(1,1),(1,-1),(0,-1)]])
   for portion in [p&cutter,p-cutter]:
    for q in sh.get_parts(portion):lay(q)
   return
  parts.append(box)
  with f.at((x0+x2)*.5,(y0+y2)*.5,0,angle):
   f.hit(0,0,-.064,max(.046,a+.002),max(.046,b+.002),.192)
 for w,pts in paths:
  for a,b in zip(pts,pts[1:]):
   span=sh.LineString([a,b]).buffer(w*.5,cap_style='flat')
   for q in sh.get_parts(span&run):lay(q)
 # Bevels at outside turns fall beyond both segment ends.
 for q in sh.get_parts(run-sh.union_all(parts)):lay(q)

def flagging(f,paths,x,y,r,steps):
 import shapely as sh
 from footway import flag
 rng=random.Random(397);weather=random.Random(3007)
 run=sh.union_all([sh.LineString(pts).buffer(w*.5,cap_style='flat',join_style='bevel') for w,pts in paths])
 run=run-sh.Point(x,y).buffer(r-.014,quad_segs=15)
 sx,sy,ht,length,width=steps
 run=run-sh.box(sx-1,sy-width*.5-.03,sx+length,sy+width*.5+.03)
 # Keep one course grid across disconnected runs. A residual sliver
 # behind a stair cannot support collision if all its flags are culled.
 if run.is_empty:raise ValueError('Empty walk after ring and stair cuts')
 x1,y1,x2,y2=run.bounds
 def stations(shape):
  a,b,c,d=shape.bounds
  for j,v in enumerate(np.arange(y1,y2,.744)):
   if v>b-.736 and v<d:
    for u in np.arange(x1-1.088*(j%2)*.5,x2,1.088):
     if u>a-1.079 and u<c:yield u,v
 def usable(shape):
  for u,v in stations(shape):
   unit=sh.box(u,v,u+1.079,v+.736)
   if any(p.area>=.01 for p in sh.get_parts(unit&shape)):return True
  return False
 islands=list(sh.get_parts(run))
 kept=[q for q in islands if usable(q)]
 if not kept:raise ValueError('Empty walk after ring and stair cuts')
 if len(kept)!=len(islands):run=sh.union_all(kept)
 path_bearings(f,run,paths,x,y,r)
 border=sh.orient_polygons(run,exterior_cw=True)
 for shape in sh.get_parts(border):
  margin(f,list(shape.exterior.coords))
 for u,v in stations(run):
  unit=sh.box(u,v,u+1.079,v+.736)
  if not run.intersects(unit):continue
  hi=rng.uniform(.016,.049)
  material=rng.choice(['patina','freestone','patina','worn','patina','worn'])
  full=run.covers(unit)
  if full:
   with f.at(u+.54,v+.368,hi):
    flag(f,material,1.078,.736,track=weather.uniform(.39,.99),depth=.167,field=True)
    if weather.random()<.58:
     # Keep both tips on this stone, inside the chipped corner allowance.
     offset,run_length=weather.uniform(-.26,.26),weather.uniform(.27,.64)
     limit=1.078/2-.026-run_length/2
     seam(f,max(-limit,min(limit,offset)),-.366,-.003,run_length,weather.uniform(.043,.102),weather,seat=.034)
    if weather.random()<.42:
     offset,run_length=weather.uniform(-.13,.13),weather.uniform(.25,.448)
     limit=.736/2-.026-run_length/2
     with f.at(.537,max(-limit,min(limit,offset)),-.005,pi/2):
      seam(f,0,0,0,run_length,weather.uniform(.038,.091),weather,seat=.034)
   continue
  for part in sh.get_parts(unit&run):
   if part.area<.01:continue
   if not part.equals(part.convex_hull):
    flag_shell(f,material,part,hi,hit=False)
    continue
   pts=list(sh.orient_polygons(part).exterior.coords)[:-1]
   f.loft(material,[[(u,v,z) for u,v in pts] for z in (-.127,hi)])
 from lite.collide import carry
 carry(f)

def approach(f,h,length,w,seat=None):
 # Extend an offset heel under the blind corner of an earlier road.
 if seat:
  projection,offset,width,drop=seat
  if not .15<projection<length or abs(offset)+width*.5>w*.5 or not .01<drop<.21 or width<=.2:
   raise ValueError('seat must fit the top landing')
  top=h-drop
  course(f,'splash',-projection*.5,offset,-.287,projection+.013,width,top+.141,.012)
  for j in range(2):
   course(f,'patina',-projection*.5,offset+(j-.5)*width*.5,top-.149,projection,width*.5-.01,.149)
  f.hit(-projection*.5,offset,top*.5-.14,projection+.013,width,top+.28)
 # Each bottom nosing seats onto the following tread. Retain two margins.
 count=max(3,round(h/.18));rise=h/count;pitch=.386
 if length<count*pitch+.78:raise ValueError('insufficient landing')
 landing=length-count*pitch
 for i in range(count+1):
  p=0 if i==0 else landing+(i-1)*pitch
  run=landing if i==0 else pitch;z=.034+h-i*rise
  f.box('splash',p+run*.5,0,z*.5-.182,run+.012,w-.024,z+.264,.008)
  f.hit(p+run*.5,0,z*.5-.157,run+.001,w,z+.31)
  for j in range(5):
   y=(j-2)*w/5
   course(f,'patina' if (j+i)%4 else 'freestone',p+run*.5,y,-.514,run+.006,w/5-.007,z+.487,.014)
   course(f,'ivory' if j in (0,4) else 'patina',p+run*.5+.011,y,z-.032,run+.024,w/5-.008,.067,.012)
  for s in (-1,1):
   count=max(1,round(run/.704))
   for j in range(count):
    u=p+(j+.5)*run/count;v=s*(w*.5+.208);d=run/count
    course(f,'splash',u,v,-.743,d,.462,z+.892,.018)
    course(f,'patina',u,v,z+.136,d-.008,.436,.351,.018)
    course(f,'ivory',u,v,z+.481,d-.008,.52,.122,.017)
    f.hit(u,v,(z+.391)*.5,d,.465,z+.793)
    if f.lod:continue
    course(f,'bronze',u,v-s*.221,z+.421,d-.008,.034,.029,.005)
    if (i+j+s)%3:
     seam(f,u,v-s*.247,z+.032,d*.87,.082,random.Random(211+i*17+j*3+s))

def cairn(f):
 # Settled fragment against a buried footing. Detached clutter belongs in game.
 rng=random.Random(f.key)
 for i in range(6):
  x=(i-3)*.52;y=rng.uniform(-.29,.29)
  with f.at(x,y,-.109,rng.uniform(-.26,.53)):
   w=rng.uniform(.442,.892);d=rng.uniform(.594,.884);z=rng.uniform(.19,.471)
   crownstone(f,0,0,0,w,d,z,rng)
   if z>.31:f.hit(0,0,.128,w*.81,d*.81,z*.85)
  if not f.lod:
   for n in range(4):
    x0=x+rng.uniform(-.52,.52);y0=y+rng.uniform(-.51,.51)
    with f.at(x0,y0,-.078,rng.random()*tau):
     f.loft('moss',[[(a*.226,b*.195,-.12) for a,b in ((1,0),(.51,.86),(-.95,.41),(-1,-.415),(.51,-.841))],[(a*.13,b*.11,.054) for a,b in ((1,0),(.51,.86),(-.95,.41),(-1,-.415),(.51,-.841))]])
 if '1' in f.key:
  with f.at(.64,.04,.073,.08):
   shaft(f,'ivory',0,0,[(-.28,.436),(.146,.434),(.298,.322),(.467,.32)])
   crownstone(f,0,0,.411,.471,.528,.269,rng)

def underleaf(f,x,y,z,height,radius,rng):
 # Low plants rise from mortar beds with a folded rib and pointed blades.
 # Split each blade along the rib, bending increasingly towards its tip.
 from leafcards import selected,lance
 cards=selected(f)
 for i in range(5 if f.lod else 11):
  a=i*2.39996+rng.uniform(-.375,.375);H=height*rng.uniform(.31,1.139);R=radius*rng.uniform(.463,1.18)
  b=rng.uniform(.073,.186);tw=rng.uniform(-.16,.16);curl=rng.uniform(.077,.626)
  mat='moss' if i%5==0 else 'leaf'
  with f.at(x,y,z,a):
   if cards:
    lance(f,H,R,b,tw,curl,weathered=i%4==2)
    continue
   # Keep the arch and crisp midrib, then close the underside
   # across both outer margins. Fold to points at ground and tip.
   rows=[]
   for t in ([.5] if f.lod else [.246,.45,.702,.875]):
    h=H*(1.42*t-(.42+curl)*t**2)
    k=R*(.42*t+.58*t**2)
    d=b*sin(pi*t)**.82
    rows.append([(k,tw*t*t+side*d,h-d*.344*abs(side)) for side in (1,0,-1)])
   f.loft(mat,rows,cap=False)
   for j in range(3):
    f.face(mat,[(.009,0,0),rows[0][j],rows[0][j-1]])
    f.face(mat,[(R,tw,H*(1-curl)),rows[-1][j-1],rows[-1][j]])

def thicket(f,variant):
 rng=random.Random(649+variant)
 for j in range(3):
  x=(j-1)*.65;y=rng.uniform(-.164,.214)
  underleaf(f,x,y,-.043,.33+.153*variant,.562+rng.random()*.212,rng)
  if j==1:continue
  for s in (-1,1):
   u=x+.153*s;v=y+.378*s
   underleaf(f,u,v,-.064,.319,.314,rng)
   if not f.lod:
    for i in range(rng.randint(5,9)):
     a=rng.random()*tau
     crownstone(f,u+.29*cos(a),v+.29*sin(a),-.107,.071,.064,rng.uniform(.038,.149),rng)

def brake(f,x,y,z,seed):
 # Pinnate ferns. Pin each folded leaflet to the rachis between two bends.
 if f.lod:return
 from leafcards import frond,selected
 cards=selected(f)
 rng=random.Random(seed)
 for i in range(6):
  R=rng.uniform(.429,.867);H=rng.uniform(.506,.881)
  with f.at(x,y,z,i*2.4+rng.uniform(-.389,.612)):
   axis=[(R*(.31*t+.69*t*t),.044*sin(t*5),H*t*(1.69-1.09*t)) for t in np.linspace(0,1,12)]
   tendril(f,axis[:3] if cards else axis,.011,'moss')
   if cards:frond(f,axis,.26,roll=.24*sin(4.12*i+R))
   for j,P in enumerate(axis[2:]):
    for side in (-1,1):
     r=(1-j*.084)*rng.uniform(.134,.205);u=.039+.073*(j/10)
     m='moss' if (i+j)%5==2 else 'leaf'
     if cards:continue
     with f.at(*P):
      tip=(u,side*r,.063-r*.51)
      fold=(u*.43,side*r*.55,.026)
      edge=[(0,0,0),(u*.41-r*.21,side*r*.589,.008),tip,(u*.46+r*.24,side*r*.488,.009)]
      # Draw the hub towards the centroid as the last pinnules narrow.
      # Keep the far fold within the projected margins on mirrored tips.
      centre=np.mean(edge,axis=0)*.75+np.array(fold)*.25
      folded_leaf(f,m,edge,centre,.003+.025*r)

def soil(f,w,d,crack):
 rng=random.Random(f.key)
 # A stone-edged bed. At gaps the last course has slipped into the planting.
 cap=.211;N=32
 section=[(w+.084,d+.084,-.328),(w,d,cap-.109),(w-.174,d-.174,cap-.061)]
 from bedcap import fill
 fill(f,'moss',[[(u*cos(i*tau/N),v*sin(i*tau/N),z+rng.uniform(-.023,.035)) for i in range(N)] for u,v,z in section],period=2.)
 count=round(pi*(w+d)/.544)
 for i in range(count):
  a=i*tau/count;b=(i+1)*tau/count
  p=np.array([w*cos(a),d*sin(a)]);q=np.array([w*cos(b),d*sin(b)])
  length=math.dist(p,q)
  top=cap+rng.uniform(-.027,.052)
  with f.at(*((p+q)*.5),0,atan2(*(q-p)[::-1])):
   if (i-crack)%count<3:
    crownstone(f,0,.101,-.164,length,.285,.287,rng)
   else:
    course(f,'worn',0,0,-.242,length,.239,top+.223,.014)
    course(f,'ivory' if i%4 else 'patina',0,0,top-.084,length-.006,.272,.115,.011)
 for i in range(round(w*d*2.39)):
  a=i*2.39996;t=.81*sqrt(rng.random())
  x=w*t*cos(a);y=d*t*sin(a)
  with f.at(x,y,.114,rng.random()*tau):
   underleaf(f,0,0,0,rng.uniform(.396,.936),rng.uniform(.454,.89),rng)
 for i in (-1,1):brake(f,i*w*.55,-d*.584,.111,i+crack)
 # Three boxes inside the oval: one with square corners would stand out past the kerb.
 for u,v in ((1.96,.74),(1.6,1.28),(.9,1.86)):f.hit(0,0,.016,w*u,d*v,.327)

def margin(f,path):
 # Narrow gutter and individual copings cut to the actual street edge.
 import shapely as sh
 rng=random.Random(811)
 for p,q in zip(path,path[1:]):
  l=math.dist(p,q)
  if l<.69:continue
  n=max(1,round(l/.737));w=l/n
  with f.at(*p,0,atan2(q[1]-p[1],q[0]-p[0])):
   course(f,'basalt',l*.5,.059,-.179,l+.028,.142,.176,.008)
   for i in range(n):
    if rng.random()<.137:continue
    h=rng.uniform(.056,.122)
    x=(i+.5)*w
    course(f,rng.choice(['ivory','freestone','patina','patina']),x,.178,-.218,w-.012,.177,h+.218,.014)
    if not f.lod and rng.random()<.254:
     for k in range(rng.randint(1,4)):
      u=x+rng.uniform(-.33,.33)*w
      crownstone(f,u,.288,-.084,.111,.159,.139,rng)

def bower(f,chord,sag,n):
 # A shallow concave return fitted between two piers. Cut the field stone
 # back inside the lip and turn each of the two reveals onto its spring.
 half=chord/2
 radius=(half*half+sag*sag)/(2*sag)
 angle=math.asin(half/radius)
 arc=2*angle/n
 w=2*radius*sin(arc*.5)
 weather=random.Random(301)
 def point(a):return radius*sin(a),radius*cos(a)-(radius-sag)
 for i in range(n):
  a=(i+.5)*arc-angle
  with f.at(*point(a),0,-a):
   f.hit(0,0,1.134,w+.065,.667,2.75)
   course(f,'splash',0,0,-.553,w+.103,.792,.868,.018)
   course(f,'patina',0,0,.284,w+.102,.737,.184)
   course(f,'ivory',0,.106,.431,w+.101,.431,1.851,.018)
   course(f,'patina',0,0,2.254,w+.111,.736,.147,.017)
   course(f,'ivory',0,0,2.398,w+.128,.812,.197,.024)
   for side in (-1,1):
    course(f,'freestone',side*w*.347,-.144,.463,w*.258,.285,1.815,.016)
   if f.lod:continue
   # Above the spring the spandrel narrows to follow the head.
   for side in (-1,1):
    for j in range(6):
     t=j/6;t2=(j+1)/6
     def inner(t):return w*.189*(1-t*t),1.662+.589*(1.26*t-.26*t*t)
     x,z=inner(t);x2,z2=inner(t2)
     shape=[(x,z),(.234*w,z),(.234*w,z2),(x2,z2)]
     f.slab('ivory',[(side*u,v) for u,v in shape[::side]],-.188,.187)
    for d,y,mat in [(.079,-.263,'ivory'),(.028,-.307,'bronze')]:
     course(f,mat,side*w*.189,y,.45,d,d,1.234,.009)
   lancet(f,0,-.263,1.662,w*.378,.589,.044,'ivory')
   lancet(f,0,-.307,1.662,w*.378,.589,.016,'bronze')
   course(f,'bronze',0,-.37,2.311,w-.052,.039,.039,.005)
   seam(f,-w*.22,-.327,.463,.436,.088,weather)
   if i==n-1 or i==0:
    brake(f,0,-.32,.377,119+i)
    for j in range(2 if i==0 else 3):
     side=-1 if i==0 else 1
     course(f,'freestone',side*w*(.124+.059*j),0,2.594+.268*j,w*(.76-.142*j),.602,.264)
    foliage(f,side*w*.255,-.382,2.57+.268*(2 if i==0 else 3),1.668,.538,i+29)

def compile_plan(lib,A,spec):
 x,y,r,outer,n=spec['well'];sx,sy,h,length,width=spec['stoop']
 if r<1.23 or outer-r<2.8 or n<12:raise ValueError('reserve a complete circular ambulatory')
 # The three fitted cuts share a name only on identical plans.
 if h<=0 or width<2.31 or length<.386*max(3,round(h/.18))+.78:
  raise ValueError('insufficient stair landing or tread width')
 if any(len(pts)<2 or d<1.34 for d,pts in spec['paths']):
  raise ValueError('provide a continuous walk')
 def fitted(key,operation):
  import hashlib
  token=json.dumps(operation.keywords,sort_keys=True)
  operation.pattern=token
  # A fitted walk is never a universal catalogue item, even in a one-site run.
  key+=hashlib.sha256(token.encode()).hexdigest()[:12]
  lib[key]=operation
  return key
 A(fitted('PavementBed',partial(wreath,r=r,w=outer,count=n)),x,y)
 A(fitted('PavementWalk',partial(flagging,paths=spec['paths'],x=x,y=y,r=outer,steps=spec['stoop'])))
 A(fitted('PavementStair',partial(approach,h=h,length=length,w=width,seat=spec.get('seat'))),sx,sy)
 for x1,y1,x2,y2,sag,bays in spec.get('returns',[]):
  chord=hypot(x2-x1,y2-y1)-.942
  if not isinstance(bays,int) or bays<2 or not .91<chord/bays<1.56 or not .01<sag<chord*.18:
   raise ValueError('check curved wall bays and sagitta')
  key=fitted('Lunette',partial(bower,chord=chord,sag=sag,n=bays))
  A(key,(x1+x2)*.5,(y1+y2)*.5,0,atan2(y2-y1,x2-x1))
 for name,u,v,a in spec['arches']:
  key='Ogive'+name;lib[key]=partial(ogive,kind=name);A(key,u,v,0,a)
 for j,(u,v,a) in enumerate(spec.get('bedmarks',[])):
  key='Fulcrum'+str(j%3);lib[key]=cairn;A(key,u,v,0,a)
 for x1,y1,a in spec.get('shutters',[]):
  lib['BarredArch']=blind;A('BarredArch',x1,y1,0,a)
 for u,v,a,count in spec.get('springers',[]):
  key='OldArc'+str(count);lib[key]=partial(remnant,length=count,angle=0);A(key,u,v,0,a)
 for u,v,a,l,b in spec.get('banks',[]):
  key='TideSeat'+str(round(l*1000))+'D'+str(round(b*1000))
  lib[key]=partial(sill,u=l,v=b);A(key,u,v,0,a)
 for name,u,v,a in spec.get('beds',[]):
  key='IvyPlot'+name
  lib[key]=partial(soil,w=2.034 if name=='Wet' else 1.586,d=1.081 if name=='Wet' else .696,crack=3 if name=='Wet' else 7)
  A(key,u,v,0,a)
 for j,(u,v,a) in enumerate(spec.get('thickets',[])):
  key='IvyMat'+str(j%4)
  lib[key]=partial(thicket,variant=j%4);A(key,u,v,0,a)
 corners=set()
 for row,(p,q,grades) in enumerate(spec['walls']):
  if not grades or not all(isinstance(k,int) and 1<=k<=6 for k in grades):raise ValueError('wall height needs one to six courses per bay')
  dx,dy=np.subtract(q,p);count=len(grades);L=hypot(dx,dy)/count;a=atan2(dy,dx)
  if not 3.46<L<5.84:raise ValueError('check wall pier pitch')
  for i in range(count+1):
   x=p[0]+dx*i/count;y=p[1]+dy*i/count
   if (round(x,4),round(y,4)) not in corners:
    corners.add((round(x,4),round(y,4)))
    k=(2*row+3*i)%7
    key='Pinnacle'+str(k)
    lib[key]=partial(pier,x=0,y=0,h=[1.78,2.283,1.428,3.838,2.706,2.053,3.258][k],seed=k,rich=k in (1,4))
    A(key,x,y,0,a)
   if i<count:
    key='Precinct'+str(round(L*1e5))+'G'+str(grades[i])
    lib[key]=partial(wall,L=L-.939,grade=grades[i])
    A(key,x+dx/count*.5,y+dy/count*.5,0,a)

def install(lib,at,spec=None):
 spec=spec if spec is not None else site_plan('twyllbek.json')
 x,y,z,a=spec['pose'];compile_plan(lib,at(x,y,a,spec['name'],z),spec)


# A custom blueprint is the source of truth. Recompiling restores fitted
# operators even if the last process held an entirely different garden.
variants={}
def precinct(A, **parameters):
 if 'pose' in parameters or 'name' in parameters:raise ValueError('use parent group pose and id')
 compile_plan(variants,A,parameters)

def plaza_ruins(homes):
 """A three-bay line and the return at the west end, facing the houses.
 Keep the occupied rear elevations and the roof overhangs clear.
 """
 import shapely as sh
 from shapely.affinity import rotate
 def rect(x,y,w,d,a):
  return rotate(sh.box(x-w/2,y-d/2,x+w/2,y+d/2),a,origin=(x,y),use_radians=True)
 rows=[('Shard',12.21,-50.075,2.59,pi/2)]
 rows.extend(('Twyllbek' if i!=1 else 'Shard',14.63+5.84*i,-55,2.59,0) for i in range(3))
 rows.extend(('Stele' if i==j else 'SteleFoot',x,y,2.6,(i+2*j)*pi/2) for i,x in enumerate((15.16,26.78)) for j,y in enumerate((-48.0,-51.54)))
 walls=[(h['name'],rect(*h['centre'][:2],*[3.2*u for u in h['bays']],h['yaw'])) for h in homes if 'bays' in h]
 used=[]
 for k,x,y,z,a in rows:
  footprint=rect(x,y,1.34 if k.startswith('Stele') else 5.32,1.34,a)
  for name,wall in walls:
   if footprint.distance(wall)<1.075:raise ValueError(('ruin by occupied rear',name,k,x,y))
  if any(footprint.intersects(q) for q in used):raise ValueError(('ruin crosses another bay',k,x,y))
  used.append(footprint)
 return rows

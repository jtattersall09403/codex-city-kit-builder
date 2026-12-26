from fabric import *

def curtain(f,gate=False,trim=0):
 # wall centre line Y=0, foot -4 m, full arch clearance. trim=-1 or 1 cuts the inner (+Y)
 # pilaster base at that end back to the pier face with a stepped return, where a public
 # way squeezes past the joint; the outer face and every other course stay as built.
 w=6.4;r=2.19 if gate else 2.34;spring=3.72 if gate else 3.26;deck=7.35
 B=f.box
 if not gate:
  from curtain_panel import infill
  infill(f,w,1.74,-4.,7.32,.18,r,spring,lift=2.18)
 for s in (-1,1):
  B('oldstone',s*(w/2+r)/2,0,1.655,(w/2-r),2.22,11.31,hit=gate)
  for z,h,depth,width in [(-1.84,4.32,2.60,.98),(.46,.18,2.53,.92),(.63,.16,2.38,.88),(spring-.05,.21,2.46,.94),(spring+.106,.10,2.36,.88)]:
   m='splash' if z<0 else 'freestone';x=s*(3.2-width/2)
   if s==trim and z+h/2<1.:
    # Flush with the pier (1.11) to within 6 cm of the course top, then set back to the collision face.
    face=1.11;B(m,x,(face-depth/2)/2,z-.03,width-.012,face+depth/2,h-.06,.026)
    B(m,x,(face-.06-depth/2)/2,z+h/2-.03,width-.012,face-.06+depth/2,.06,.012)
   else:B(m,x,0,z,width-.012,depth,h,.026)
  for j in range(6 if gate else 5):
   h=(spring-.83)/(6 if gate else 5)
   B('freestone',s*(r+.209),-1.115,.71+h*(j+.5),.415,.24+f.r.random()*.06,h-.008,.014)
 if not gate:
  B('splash',0,-.901,-1.88,r*2,.49,4.23,.02)
  B('freestone',0,-.897,.279,r*2,.52,.113,.012,True)
 cuts=11 if f.lean else 19
 for i in range(cuts):
  a=i*pi/cuts;b=(i+1)*pi/cuts
  x,z=r*cos(a),spring+r*sin(a);X,Z=r*cos(b),spring+r*sin(b)
  f.slab('oldstone',[(x,z),(x,deck),(X,deck),(X,Z)],0,2.218)
 if gate:f.hit(0,0,6.69,4.4,2.22,1.31)
 for sign in ([-1,1] if gate else [-1]):
  f.arch('freestone',0,sign*1.124,spring,r,.383,.287,19)
  f.arch('ivory',0,sign*1.14,spring,r+.40,.066,.17,19,key=False)
  f.arch('splash',0,sign*1.053,spring,r-.055,.082,.19,19,key=False)
  B('freestone',0,sign*1.08,spring+r+.34,.28,.45,.58,.046)
  B('ivory',0,sign*1.24,spring+r+.33,.18,.192,.28,.026)
  if not f.lod and not gate:
   for j in range(10):
    x=-2.88+.64*j
    B('freestone',x,sign*1.118,6.87,.31,.43,.42,.043)
    B('freestone',x,sign*1.197,7.06,.42,.48,.15,.018)
 for z,h,d in ([] if gate else [(6.57,.125,2.32),(7.21,.22,2.79),(7.363,.105,2.86)]):
  B('freestone',0,0,z,w,d,h,.02)
 # The walk is solid as far as it is drawn, out to the edge of its cornice.
 if not gate:f.hit(0,0,7.3155,w,2.86,.2)
 if not gate:B('oldstone',0,-1.061,7.697,w,.58,.61,hit=True)
 if not gate:B('freestone',0,-1.061,8.03,w,.69,.12,.021)
 if gate:
  for side in [-1,1]:
   x=side*3.578
   B('oldstone',x,0,2.484,.797,2.207,12.965,.008,True)
   B('patina',x,-.09,9.13,.855,2.936,.264,.018)
   B('oldstone',x,-1.333,9.689,.814,.639,1.018,.018)
   B('freestone',x,-1.389,10.262,.83,.768,.151,.014)
   B('oldstone',x,-1.408,10.71,.746,.606,.79,.015)
   B('patina',x,-1.406,11.087,.811,.711,.142,.011)
  gallery(f)
 for j in range(0 if gate else 4):
  x=-2.4+j*1.6
  B('oldstone',x,-1.061,8.45,.91,.63,.742,.027,True)
  B('freestone',x,-1.061,8.847,1.007,.71,.152,.026)
  if not f.lod:
   B('freestone',x,-1.061,8.963,.89,.595,.083,.018)
 if gate:
  relief(f,spring)
  for x in [-1.88,-1.4,-.94,-.47,0,.47,.94,1.4,1.88]:
   f.beam('iron',(x,-.52,4.15),(x,-.52,6.04),.067)
   f.turn('bronze',x,-.52,[(3.99,.008),(4.19,.077)],6)
  for z in (4.37,4.94,5.51):B('iron',0,-.52,z,4.43,.106,.08,.012)
  f.socket('through',0,0,0)
 for s in [-1,1]:f.socket('join',s*3.2,0,0,s*pi/2)

def garland(f,width=2.6,height=2):
 from fibre_stock import vine,blade
 from leafcards import hanging,selected
 cards=selected(f)
 if f.lod and not cards:return
 for i in range(10):
  x=f.r.uniform(-width/2,width/2)
  L=height*f.r.uniform(.13,1.03)
  a=f.r.uniform(0,tau);count=ceil(L/.115)
  p=x,-.04,0
  path=[p]
  for j in range(count):
   q=x+.082*sin(j*.61+a)+.091*sin(j*.31+a),-.065-.03*sin(j*.5+a),-L*(j+1)/count
   path.append(q)
   # Preserve deterministic branching from the original box UV phases.
   phase=f.r.random()+tau*f.r.random()
   for sign in (1,-1):
    u=f.r.uniform(.033,.083);m=f.r.choice(['moss','leaf','leaf'])
    with f.at(*q,a=f.r.uniform(-.65,.65)):
     if not cards:blade(f,m,sign,u,phase,broad=False)
  if cards:hanging(f,path,0.014,i,broad=False)
  else:vine(f,path,0.014)

from functools import partial
from carving import banner as flag,relief,spout,repairs,tablet
def bracket(f,m,x,y,z,w,d,h):
 """A corbel high on a wall, seen from below: its face, its two cheeks and its bed."""
 a,b=x-w/2,x+w/2;p,q=y-d/2,y+d/2;l,t=z-h/2,z+h/2;s=(f.r.random(),f.r.random())
 for r in ([(a,p,l),(b,p,l),(b,p,t),(a,p,t)],[(a,q,l),(a,p,l),(a,p,t),(a,q,t)],[(b,p,l),(b,q,l),(b,q,t),(b,p,t)],[(a,q,l),(b,q,l),(b,p,l),(a,p,l)]):f.face(m,r,s)
def post(f,m,x,y,profile,n):
 """A turned post between two blocks: its sides only, the ends are inside the stone."""
 from polish import rolled_normals
 rings=[[(x+r*cos((i+.5)*tau/n),y+r*sin((i+.5)*tau/n),z) for i in range(n)] for z,r in profile]
 rolled_normals(f,m,rings);f.loft(m,rings,(f.r.random(),f.r.random()),cap=False)
def overhead(f,x,y,z,r,t,d,n,rise,back=False):
 """An arch ten metres up, seen from below: its face and the underside of its ring, and its back where the sky shows through."""
 a=[pi*j/n for j in range(n+1)];row=lambda r,h,y:[(x-r*cos(q),y,z+h*sin(q)) for q in a];i,o=row(r,rise,0),row(r+t,rise+t,0);p,q=y-d/2,y+d/2;s=(f.r.random(),f.r.random())
 on=lambda v,k:(v[0],k,v[2]);tau_=[pi*(r+t/2)*k/n for k in range(n+1)]
 for j in range(n):
  k=j+1;f.face('patina',[on(i[j],p),on(i[k],p),on(o[k],p),on(o[j],p)],s,[(t,tau_[j]),(t,tau_[k]),(0,tau_[k]),(0,tau_[j])])
  f.face('patina',[on(i[j],q),on(i[k],q),on(i[k],p),on(i[j],p)],s)
  if back:f.face('patina',[on(o[j],q),on(o[k],q),on(i[k],q),on(i[j],q)],s)
def tower(f,roof=True,*,design=None,walk=None):
 # Nobody stands within 10 m of the shaft's courses and corbels above the door: a 2 cm edge there is under a pixel or two.
 B=f.box;f.plain_above=4.2
 rows=[(-1.55,5.2,5.64,'splash'),(1.12,.24,5.63,'freestone'),(1.36,.25,5.44,'freestone'),(5.97,9.04,5.03,'oldstone'),(8.96,.15,5.25,'freestone'),(10.18,.37,5.69,'freestone'),(10.46,.21,5.94,'ivory'),(10.92,.75,5.64,'oldstone'),(11.37,.16,5.81,'freestone')]
 # A far tower is the solid one: its doors are a pixel wide there.
 if f.lod:walk=None
 if walk:walk.shell(f,rows)
 else:
  for z,h,w,m in rows:B(m,0,0,z,w,w,h,.025,h>.7)
 for j in range(4):
  with f.at(a=j*pi/2):
   if not f.lod:
    if j%2==0:tablet(f,design)
    if j==0:repairs(f)
    if not (walk and walk.room and j in walk.dry):
     with f.at(-1.83,-2.64,8.86):spout(f)
    if f.lean:
     # Four courses, each to its own depth: their fronts and the ledges between, the ends are inside the corner stones.
     outs=[2.53+.05+.023*f.r.random() for _ in range(4)];s=(f.r.random(),f.r.random());cut=[]
     for row,o in enumerate(outs):cut+=[(o,1.4775+.381*row),(o,1.8585+.381*row)]
     for (o,l),(p,t) in zip([(2.5,cut[0][1])]+cut,cut+[(2.5,cut[-1][1])]):f.face('patina',[(-2.36,-o,l),(2.36,-o,l),(2.36,-p,t),(-2.36,-p,t)],s)
    for row in range(4):
     if f.lean:
      # One course, and on it each stone's own face.
      out=outs[row]-2.53;z=1.665+.381*row
      for idx in range(5):
       a=(idx-2)*.944;y=-2.53-out-.002;f.face('patina',[(a-.468,y,z-.186),(a+.468,y,z-.186),(a+.468,y,z+.186),(a-.468,y,z+.186)],(f.r.random(),f.r.random()))
      continue
     for idx in range(5):
      B('patina',(idx-2)*.944,-2.53,1.665+.381*row,.938,.132+f.r.uniform(.0,.052),.375,.013)
   for k in range(7):
    x=(k-3)*.75
    cut=partial(bracket,f) if f.lean else B
    cut('freestone',x,-2.57,9.73,.39,.47,.69,**({} if f.lean else dict(b=.022)))
    cut('freestone',x,-2.65,9.921,.505,.52,.252,**({} if f.lean else dict(b=.02)))
    if k<6:overhead(f,x+.375,-2.651,9.787,.229,.124,.475,3,.21) if f.lean else f.arch('patina',x+.375,-2.651,9.787,.229,.124,.475,7,.21,False)
   for k in range(12):
    if f.lean and k%2==0:
     # The narrow stones: four sides, the bed and the top are covered by the wide ones.
     a,b,p,q,l,t=1.964,2.584,-2.606,-1.996,1.525+k*.63,2.155+k*.63;s=(f.r.random(),f.r.random());ring=[(a,p),(b,p),(b,q),(a,q)]
     for (x,y),(u,v) in zip(ring,ring[1:]+ring[:1]):f.face('freestone',[(x,y,l),(u,v,l),(u,v,t),(x,y,t)],s)
     continue
    B('freestone',2.274,-2.301,1.84+k*.63,.62+.16*(k%2),.61,.619,.024)
   for x in ((-1.2,1.2) if j%2==0 else ()):
    for z in ((4.44,) if walk and walk.room else (4.44,7.28)):
     if f.lean:f.face('shadow',[(x-.092,-2.545,z-.61),(x+.092,-2.545,z-.61),(x+.092,-2.545,z+.61),(x-.092,-2.545,z+.61)])
     else:B('shadow',x,-2.523,z,.184,.044,1.22)
     for s in (1,-1):
      if f.lean:
       # A jamb: its front and its two sides.
       a,b=x+s*.16-.0715,x+s*.16+.0715;u=(f.r.random(),f.r.random());run=[(a,-2.5),(a,-2.628),(b,-2.628),(b,-2.5)]
       for (p,q),(c,d) in zip(run,run[1:]):f.face('freestone',[(p,q,z-.625),(c,d,z-.625),(c,d,z+.625),(p,q,z+.625)],u)
      else:B('freestone',x+s*.16,-2.538,z,.143,.18,1.25,.009)
     B('freestone',x,-2.55,z+.68,.54,.19,.16,.017)
     B('freestone',x,-2.55,z-.67,.59,.26,.14,.017)
   if roof:
    wide=bool(walk and j in walk.open)                                     # two bays thrown into one, toward the arch of a gate
    if wide:walk.sill(f,j)
    for x in (-2.46,-1.23,0,1.23):
     if wide and x==0:continue
     if x==-2.46:B('oldstone',x,-2.46,12.54,.493,.493,2.274,.014)
     else:
      if f.lean:post(f,'patina',x,-2.46,[(11.45,.24),(11.74,.142),(13.17,.134),(13.46,.234)],5)
      else:f.turn('patina',x,-2.46, [(11.41,.242),(11.59,.242),(11.62,.192),(11.71,.202),(11.74,.142),(13.146,.132),(13.18,.169),(13.25,.15),(13.46,.234)],12)
      B('freestone',x,-2.46,13.476,.505,.532,.177,.014)
     if wide and x==-1.23:
      if f.lean:overhead(f,0,-2.46,13.558,1.025,.18,.427,9,.464,back=True)
      else:f.arch('patina',0,-2.46,13.558,1.025,.18,.427,13,rise=.464)
      continue
     if f.lean:overhead(f,x+.615,-2.46,13.558,.41,.18,.427,5,.464,back=True)
     else:f.arch('patina',x+.615,-2.46,13.558,.41,.18,.427,9,rise=.464)
     if not f.lod and not f.lean:f.arch('freestone',x+.615,-2.61,13.558,.417,.066,.214,9,rise=.464)
    B('oldstone',0,-2.46,14.154,5.417,.44,.323,.012)
    B('patina',0,-2.53,14.358,5.696,.548,.159,0 if f.lean else .012)
    B('oak',0,-2.53,14.52,5.77,.523,.184,.014)
   else:
    if walk and j in walk.open:walk.sill(f,j)
    for x in (-2.4,-1.2,0,1.2):
     if walk and j in walk.open and x==0:continue
     B('oldstone',x,-2.4,11.94,.76,.74,1.1,.018)
     B('freestone',x,-2.4,12.52,.87,.89,.143,.021)
 if not roof:
  # The fighting floor, and the parapet round it.
  if not (walk and walk.room):f.hit(0,0,11.35,5.6,5.6,.2)
  for a in range(4):
   with f.at(a=a*pi/2):
    if walk and a in walk.open:
     for e in (-1,1):f.hit(e*1.81,-2.4,11.99,1.98,.74,1.15)
    else:f.hit(0,-2.4,11.99,5.6,.74,1.15)
 if roof:
  hip(f,6.30,6.30,14.69,2.46,.13,'umber',lined=True)
  # Weather the termination over all four half-round caps. A seated
  # copper cover carries a pinned clay bud, with a drip lip over the seam.
  from crown_stock import finial
  with f.at(z=17.15):finial(f)

from roofing import hip
def gallery(f):
 B=f.box
 B('oldstone',0,.021,8.334,6.424,2.3,2.028,.017,True)
 # closed merlon foot, dropped arches share a load path through the corbel brackets
 B('oldstone',0,-.192,9.667,6.413,2.983,1.415,.014,True)
 B('patina',0,-.197,9.274,6.401,3.2,.188,.018)
 B('freestone',0,-1.737,9.433,6.472,.357,.13,.013)
 B('patina',0,-1.498,10.28,6.418,.725,.135,.013)
 for x in np.linspace(-2.975,2.975,8):
  B('patina',x,-1.312,8.47,.264,.531,1.007,.019)
  B('freestone',x,-1.422,8.624,.32,.571,.339,.014)
  B('patina',x,-1.487,8.773,.411,.663,.132,.014)
  B('patina',x,-1.268,7.995,.184,.399,.317,.012)
  if x<2.95:
   f.arch('patina',x+.425,-1.453,8.823,.276,.145,.686,9,rise=.249,key=False)
   B('oldstone',x+.425,-1.425,9.13,.848,.619,.102,.005)
 for i in range(4):
  x=-2.4+i*1.6
  B('oldstone',x,-1.442,10.68,1.018,.67,.782,.024)
  B('freestone',x,-1.442,11.071,1.089,.75,.154,.025)
  B('shadow',x,-1.785,10.451,.056,.016,.391)
def footing(f):
 # battered splash course. Crown disappears into course below lower string.
 for i in range(5):
  h=.328
  for j in range(6):
   w=6.4/6;x=(j-2.5)*w
   if i%2:x+=(.16 if j%2 else -.16)*.01
   f.box('splash' if i<=1 else 'freestone',x,-1.093,.504+h*(i+.5),w-.006,.225+f.r.uniform(.0,.06),h-.009,.019)

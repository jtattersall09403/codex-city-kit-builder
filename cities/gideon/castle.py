"""A raised bailey on an older battered podium. Independent fabric at the reed eaves."""
from fabric import *
def base(f):
 for z,h,w,d,m in [(-4.797,1.988,6.396,1.149,'splash'),(-2.226,3.197,6.391,.875,'oldstone'),(-.376,.758,6.4,1.048,'patina')]:
  f.box(m,0,0,z,w,d,h,.021,True)
 for x in (-2.664,2.664):
  f.box('oldstone',x,-.393,-2.497,.871,.739,5.033,.024,True)
  for h in [-4.372,-3.996,-1.63,-.346]:f.box('patina',x,-.473,h,.983,.888,.214,.023)
 f.arch('patina',0,-.475,-2.861,1.839,.284,.29,17,1.838)
 for s in [-1,1]:f.box('patina',s*1.978,-.491,-4.07,.288,.283,2.456,.014)

def hacked_arms(f):
 """Vanin's gate survives as a scar. See story/data/db/place.jsonl, Castle
 Giovesse, vibe_approach. The source gives no surviving charge or tincture.
 The shield outline is an interpretation. Its centre is physically cut away.
 """
 z0=8.545
 rng=random.Random('Giovesse/defacement')
 outline=[(0,-.848),(.248,-.689),(.453,-.492),(.585,-.254),(.652,.061),
          (.682,.653),(.566,.761),(-.566,.761),(-.682,.653),(-.652,.061),
          (-.585,-.254),(-.453,-.492),(-.248,-.689)]
 # Subdivide the longer edges before removing portions of the raised rim.
 points=[]
 for i,b in enumerate(outline):
  a=outline[i-1]
  n=ceil(math.dist(a,b)/.132)
  points.extend((np.array(a)+(np.subtract(b,a)*j/n)) for j in range(n))
 def course(k,y):
  return [(x*k,y,z0+z*k) for x,z in points]
 # Dovetailed into the head bond, flush with the recessed field.
 f.loft('wet',[course(.985,-.374),course(1,-.784),course(.946,-.823)],cap=False)
 f.face('wet',course(.985,-.374)[::-1])
 rim=[]
 for x,z in points:
  # Gaps in the roll over the left shoulder and the struck lower edge.
  loss=(-.684<x<-.469 and -.237<z<.449 or .236<x<.579 and z<-.382
        or -.17<x<.329 and z>.699)
  h=rng.uniform(.006,.028) if loss else rng.uniform(.114,.163)
  rim.append([(x*k,-.823-h*p,z0+z*k) for k,p in
              ((.946,0),(.914,.86),(.868,1),(.796,.869),(.748,.254),(.733,.04))])
 for j in range(len(points)):
  for i in range(len(rim[j])-1):
   f.face('patina' if i in (1,2) else 'worn',
          [rim[j-1][i],rim[j][i],rim[j][i+1],rim[j-1][i+1]])
 # Triangulate the struck bed to its actual shared edge. Each oblique
 # channel starts and stops separately, leaving ragged ridges between blows.
 edge=[line[-1] for line in rim]
 if f.lod:
  f.face('worn',edge)
 else:
  from scipy.spatial import Delaunay
  import shapely as sh
  field=sh.Polygon([(x,z) for x,y,z in edge]).buffer(-.018)
  quarry=list(edge)
  for i in range(-13,14):
   rake=rng.uniform(.25,.33)
   for j in range(-5,6):
    u=j*.103+rng.uniform(-.021,.021)
    cut=rng.uniform(.008,.046)
    for v,t in ((-.023,.79),(-.008,.06),(.008,-.15)):
     z=z0+i*.059+v+rake*u+rng.uniform(-.006,.006)
     if field.contains(sh.Point(u,z)):
      quarry.append((u,-.809+cut*t+rng.uniform(-.005,.007),z))
  pts=np.array(quarry)
  from relief_chart import relief_chart
  faces=Delaunay(pts[:,[0,2]]).simplices
  flat=pts[:,[0,2]][faces]
  faces=faces[abs(np.linalg.det(flat[:,1:]-flat[:,:1]))>1e-9]
  uv=relief_chart(pts,faces)
  for tri in faces:
   f.face('worn',pts[tri],uv=uv[tri])
 f.socket('hacked-arms',0,-.823,z0)


def portal(f,ducal=False):
 """Imperial ashlar gate and paired unmarked court returns. At the old
 bearings, in metres. Scale the profile dimensions, never an instance.
 """
 from breach import stone,rosette,seep
 rng=random.Random('Giovesse/gate' if ducal else 'Giovesse/return')
 w,d,h=(1.42,1.52,1.43) if ducal else (1.,1.,1.)
 spring=3.58*h
 r=1.557*w
 outer=2.127*w
 crown=spring+outer
 # Reuse the old six collision steps per jamb exactly. The carved
 # impost and courses sit inside their clear side and sill envelope.
 for s in (-1,1):
  x=s*1.97*w
  for z,H,W,D in [(-.273,.639,1.359,1.329),(.264,.528,1.21,1.21),
                  (.657,.279,1.073,1.073),(2.064,2.608,.826,.826),
                  (3.4,.119,1.087,1.087),(3.528,.173,.958,.958)]:
   f.hit(x,0,z*h,W*w,D*d,H*h)
  for z,H,W,D,m in [(-.273,.626,1.348,1.311,'wet'),(.264,.538,1.19,1.204,'wet'),
                     (.634,.242,1.064,1.063,'worn'),(.754,.106,.965,.965,'patina'),
                     (3.342,.134,.945,.974,'worn'),(3.435,.134,1.084,1.142,'patina'),
                     (3.531,.139,1.018,1.046,'wet')]:
   f.box(m,x,0,z*h,W*w,D*d,H*h,.024)
  n=8 if ducal else 6
  H=2.54*h/n
  for i in range(n):
   z=.784*h+H*(i+.5)
   depth=.826*d+rng.uniform(-.019,.054)
   f.box('wet' if i<2 else 'worn',x+rng.uniform(-.011,.011),0,z,
         .826*w,depth,H+.008,.023)
   if not f.lod:
    # A returned fillet survives selectively on the outer cheek.
    if (s,i) not in [(-1,2),(-1,3),(1,6)]:
     f.box('worn',x-s*.263*w,-.413*d,z,.186*w,.187*d,H+.012,.019)
    if i in ((1,5) if s<0 else (0,4)):
     stone(f,rng,x+s*.222*w,-.367*d,z-H*.529,.363,.312,H,'wet',.137)
  if not f.lod:
   rosette(f,rng,x+s*.196*w,-.475*d,.464*h,.192)
   if s<0:
    seep(f,rng,x+.104,-.534*d,3.476*h,.824,-1)
 # Broad round intrados, independent outer hood, damaged voussoirs.
 count=19 if ducal else 15
 for i in range(count):
  a=i*pi/count;b=(i+1)*pi/count
  lost=i in (1,3,4,count-3)
  def block(m,inner,edge,y,D,gap):
   arc=[(rr*cos(t),spring+rr*sin(t)) for t,rr in
        ((a+gap,inner),(a+gap,edge),(b-gap,edge),(b-gap,inner))]
   f.slab(m,arc,y,D)
  depth=d*(.872+rng.uniform(-.036,.033))
  # The recessed mortar joint closes both the soffit and the exposed
  # crown. Narrow open face seams never cut through to daylight.
  block('worn',r,outer,0,depth,.001)
  if i:
   strip=[(rr*cos(t),spring+rr*sin(t)) for t,rr in
          ((a-.011,r+.011),(a-.011,outer-.011),
           (a+.011,outer-.011),(a+.011,r+.011))]
   f.slab('wet',strip,0,.684*d)
  if not lost:
   block('patina',r+.029,r+.152*w,-.447*d,.138*d,.003)
   if not f.lod:
    block('worn',outer-.116*w,outer+.062*w,-.443*d,.153*d,.002)
  if ducal:
   # Recessed spandrels behind the outer hood, stopping under the bed.
   x0,x1=(outer-.038)*cos(a),(outer-.038)*cos(b)
   f.slab('worn',[(x1,spring+(outer-.038)*sin(b)),
                   (x0,spring+(outer-.038)*sin(a)),(x0,crown+.04),(x1,crown+.04)],
          .048,1.19)
 if ducal:
  for s in (-1,1):
   f.box('worn',s*3.175,0,spring+outer/2,.373,1.283,outer+.025,.024)
  f.hit(0,0,crown+.499,6.482,1.165,2.194)
  for i in range(9):
   x=(i-4)*.754
   f.box('wet',x,0,crown+.153,.766,1.411,.341,.023)
   top=crown+.296
   n=(1,2,2,3,3,3,2,1,0)[i]
   for j in range(n):
    f.box('worn',x,0,top+.199+j*.391,.763,1.164+rng.uniform(-.086,.062),.394,.019)
   z=top+n*.391
   stone(f,rng,x,.068,z,.776,1.201,rng.uniform(.26,.446),'worn',.146)
   if not f.lod and i in (1,2,6,8):
    stone(f,rng,x-.076,-.421,z+.078,.535,.481,.354,'wet',.236)
    rosette(f,rng,x+.034,-.442,z+.309,.224)
    seep(f,rng,x-.24,-.611,z+.203,rng.uniform(.72,1.56),-1)
  hacked_arms(f)
 f.socket('passage',0,0,0)


def register_parts(lib):
 import breach
 breach.register_parts(lib)
 lib['Scarp']=base
 lib.update(DucalSteps=ruined_dais,DucalBase=spoiled_base,DucalGate=lambda f:portal(f,True),DucalReturn=portal)
 lib.update(StairWing=wing_wall,StairWingLeft=lambda f:wing_wall(f,-1))
def build(A,lib):
 register_parts(lib)
 # South-west, south-east, north-west and north-east lost different
 # stretches of the parapet. Anchor each vine at a surviving string course.
 for s in (-1,1):
  names=('RuinScarp','RuinLoophole','RuinTooth') if s<0 else ('RuinRake','RuinFall','RuinLoophole')
  for i,k in enumerate(names):
   y=3.2+(i-1)*6.4
   A(k,s*19.2,y,0,s*pi/2)
   A('Scarp',s*19.2,y,0,s*pi/2)
  for y in (-10,16.4):
   x=s*19.2
   for a in (0,pi/2,pi,3*pi/2):
    A('Scarp',x+2.964*sin(a),y-2.964*cos(a),0,a)
   kind,bed,top={
    (-1,-10):('KeepRiven',4.24,7.6),
    (1,-10):('KeepStub',2.72,3.17),
    (-1,16.4):('KeepWard',10.24,15.36),
    (1,16.4):('KeepBeacon',5.64,9.73),
   }[s,y]
   A(kind,x,y)
   A('RuinHaunch',x,y+(3.51 if y<0 else -3.51),0,0 if y<0 else pi)
   A('Creeper',x,y-3.401,bed,0,1.23,1,2.73)
   A('Ivy',x+s*3.494,y+(-2.898 if y<0 else 2.898),top if y>0 and s<0 else bed,s*pi/2,1.04,1,2.14)
  names=('RuinGate','RuinLoophole') if s<0 else ('RuinTooth','RuinFall')
  for i,k in enumerate(names):
   x=s*6.4*(i+1)
   A(k,x,-10)
   A('Scarp',x,-10)
   if k!='RuinFall':
    A('Ivy',x-.967,-10.775,5.047,0,1.236,1,2.251)
   else:
    A('Creeper',x-2.237,-10.806,4.961,0,.787,1,1.93)
  A('DucalReturn',s*4.6,3.47,0,pi/2)
 A('DucalGate',0,-10)
 for i,k in enumerate(('RuinGate','RuinRake','RuinLoophole','RuinFall','RuinScarp')):
  A(k,(i-2)*6.4,16.4,0,pi)
  A('Scarp',(i-2)*6.4,16.4,0,pi)
 for s in (-1,1):
  A('RuinScarp' if s<0 else 'RuinBreach',s*9.6,10.04,0,s*pi/2)
  A('KeepOratory' if s<0 else 'KeepStub',s*5.44,12.98,0,0 if s<0 else pi)
  A('Creeper',s*5.44,9.58,4.971 if s<0 else 2.711,0,.87,1,1.99)
 A('DucalSteps',0,4.8)
 A('DucalBase',0,4.8,.416)
def wing_wall(f,side=1):
 # Outside face of one 2.4 m length of batter. Tops rise 1 in 2.
 for j in range(4):
  x=-.9+.6*j
  top=x*.5
  f.slab('oldstone',[(x-.305,-1.9),(x+.305,-1.9),(x+.305,top+.15),(x-.305,top-.15)],0,.408)
  f.slab('patina',[(x-.294,top-.258),(x+.294,top+.036),(x+.294,top+.233),(x-.294,top-.061)],-.017*side,.527)
  if j%2==0:
   f.box('freestone',x,-.209*side,top-.678,.448,.26,.77,.021)
   f.box('basalt',x,-.253*side,top-.344,.552,.316,.139,.019)
 f.box('splash',0,.029*side,-3.031,2.404,.455,2.29,.013)
 f.socket('low',-1.2,0,-.6);f.socket('high',1.2,0,.6)
def flanks(A):
 for i in range(4):
  for s in [-1,1]:
   A('StairWing' if s==1 else 'StairWingLeft',2.541*s,1.2+2.4*i,.759+1.2*i,pi/2)

def gate(A,left=1,right=2,standing=-1,buttresses=True,debris=True,armorial=None):
 """Freestanding ruined gate on grade, centred on the road facing -Y.

 Set armorial to "defaced" for a hacked stone escutcheon at the crown.
 Count 6.4 m curtain bays on either side of the opening, excluding the
 terminal towers. Put the surviving belfry on the left (-1) or right (+1).
 The buttresses key into the outer faces, leaving the jambs unobstructed.
 """
 if any(type(n)!=int or n<1 for n in (left,right)):
  raise ValueError('a gate needs at least one whole bay on each side')
 if type(standing)!=int or standing not in (-1,1):
  raise ValueError('standing side must be -1 or +1')
 if type(buttresses)!=bool or type(debris)!=bool:
  raise ValueError('buttresses and debris are switches')
 if armorial=='defaced':A('DucalGate')
 elif armorial=='plain':A('DucalReturn')
 elif armorial is None:A('Twyllbek',0,0,0,0,1.42,1.42,1.42)
 else:raise ValueError('omit armorial or use plain or defaced')
 for s,n in ((-1,left),(1,right)):
  trace=('RuinLoophole','RuinScarp','RuinTooth') if s==standing else ('RuinFall','RuinBreach','RuinRake')
  for i in range(1,n+1):
   x=s*6.4*i
   key='RuinGate' if i==1 else trace[(i-2)%len(trace)]
   # Orient the higher end of the gate panel toward the arch.
   A(key,x,0,0,pi if s>0 else 0)
   if buttresses and i==1:
    for offset in (-1.777,1.777):
     A('RuinHaunch',x+offset,-.857)
  if debris:
   A('RuinScree',s*6.4*(1 if s==standing else n),-1.258,0,pi+s*.061)
  A('KeepBelfry' if s==standing else 'KeepStub',s*6.4*(n+1),0)

def spoiled_base(f):
 """Unlettered ducal mounting block, stripped to two square lead pockets."""
 from weathering import block
 # Turn the joints through 90 degrees above the deep, splayed foot.
 for z,w,h,m,n in [(-.264,1.31,.457,'splash',1),(.19,1.23,.127,'patina',1),(.315,1.032,.331,'basalt',2),(.644,.976,.289,'patina',2),(.931,1.074,.123,'basalt',1)]:
  with f.at(a=pi/2 if z==.644 else 0):
   for j in range(n):
    l=w/n
    block(f,m,l*(j-(n-1)/2),0,z+h/2,l-.005,w,h,.016,((-1)**j,-1),pitch=.056,batter=(.041,0.) if z==.315 else (0.,0.))
   f.hit(0,0,z+h*.5,w,w,h)
 # Triangulate the stone cap around the empty sockets. A nick crosses
 # the front corner. A broken dog is still embedded in the western hole.
 import shapely as sh
 outline=[(-.506,-.572),(.246,-.577),(.301,-.531),(.421,-.549),(.567,-.443),(.574,.518),(.491,.579),(-.533,.572),(-.578,.526),(-.574,-.493)]
 holes=[]
 for s in [-1,1]:
  x=.267*s;y=.021*s
  holes.append([(x+u,y+v) for u,v in [(-.076,-.049),(-.062,.071),(.049,.073),(.071,.045),(.064,-.063),(-.033,-.079)]])
 def ring(line,z,k=1):
  a,b=np.mean(line,0)
  return [(a+(x-a)*k,b+(y-b)*k,z) for x,y in line]
 for tri in sh.constrained_delaunay_triangles(sh.Polygon(outline,holes)).geoms:
  q=ring(list(sh.orient_polygons(tri).exterior.coords)[:-1],1.218)
  f.face('patina',q)
 f.loft('patina',[ring(outline,1.04,.975),ring(outline,1.075,1.012),ring(outline,1.193,1.015),ring(outline,1.218)],cap=False)
 f.face('patina',ring(outline,1.04,.975)[::-1])
 for hole in holes:
  # A descending loft needs a counterclockwise rim to face into the
  # recess. Use the same winding for its upward-facing floor.
  hole=list(sh.orient_polygons(sh.Polygon(hole)).exterior.coords)[:-1]
  f.loft('basalt',[ring(hole,1.218),ring(hole,1.197,.818),ring(hole,1.089,.69)],cap=False)
  f.face('basalt',ring(hole,1.089,.69))
 f.beam('iron',(-.266,-.026,1.074),(-.249,-.032,1.187),.051,.043,.005)
 f.hit(0,0,1.13,1.146,1.149,.177)
 f.socket('stripped',0,0,1.218)

def stripped(A,steps=True):
 if steps:A('DucalSteps')
 A('DucalBase',0,0,.416 if steps else 0)

def ruined_dais(f):
 """Three bedded stone courses around a lost monument. No free stair behind it."""
 import weathering
 for i,(width,depth,top) in enumerate([(4.132,3.972,.071),(3.508,3.307,.245),(2.837,2.617,.419)]):
  bed=-.263 if not i else top-.18
  f.hit(0,0,(top+bed)/2,width,depth,top-bed)
  if f.lod:
   f.box('patina',0,0,(top+bed)/2,width,depth,top-bed)
   continue
  # Unequal joints turn through the two courses below the empty base.
  n=(4,3,3)[i]
  for j in range(n):
   lo=-depth/2+j*depth/n;hi=lo+depth/n
   cuts=[-width/2]+[width*((b+.30*(j%2)+f.r.uniform(-.06,.06))/n-.5) for b in range(1,n)]+[width/2]
   for a,b in zip(cuts,cuts[1:]):
    excess=f.r.uniform(-.0022,.0022)
    x=(a+b)*.5;y=(lo+hi)*.5
    if i<2 and 0<j<n-1 and abs(x)<width*.28:continue
    material='basalt' if i==0 else 'patina'
    weathering.block(f,material,x,y,(bed+top+excess)*.5,b-a-.004,hi-lo-.005,top-bed+excess,.014,
                     (1 if x>=0 else -1,1 if y>=0 else -1),pitch=.081)

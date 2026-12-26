"""Street-level fittings. All origins are either the wall sill or the
pavement directly below it. Public approach is -Y. Metres.
"""
from fabric import *
from functools import partial

# Top width, lower width, stone, depth to nose, spring of rounded corners.
steps={'Bow':(2.06,2.43,'patina',.994,.17),
       'Set':(1.96,2.27,'freestone',.929,.048),
       'Split':(1.91,2.38,'basalt',.928,.02),
       'Narrow':(1.81,2.04,'patina',.829,.082)}

def tread(f,m,x0,x1,back,front,z,radius,ends=(1,1)):
 # A shallow dish worn along the door line. Cut the nosing back at both
 # returns, leaving square meeting ends at the mortar beds.
 d=x1-x0
 if f.lod:
  f.box(m,(x0+x1)/2,(back+front)/2,(z-.407)/2,d,back-front,z+.407)
  return
 shift=(f.r.random(),f.r.random());seed=f.r.uniform(0,tau)
 sections=[]
 cuts=np.linspace(x0,x1,ceil(d/.031)+1)
 if f.lean:cuts=sorted({x0,x1,*(x0+radius*t for t in (.1,.45,1) if ends[0]),*(x1-radius*t for t in (.1,.45,1) if ends[1]),*np.linspace(x0+radius,x1-radius,3)})
 for x in cuts:
  t=max(0,(radius+x0-x)*ends[0],(radius+x-x1)*ends[1])/radius
  abrasion=math.exp(-((x-.047)/.419)**2)
  lip=.018+.012*abrasion+.005*sin(18*x+seed)+.0021*cos(71*x)
  loss=.013*abrasion+.004*t+.002*cos(8*x+seed)+.0014*sin(41*x-seed)
  y=front+radius*(1-sqrt(max(0,1-t*t)))+.003*sin(33*x+seed)
  # Sample the step across the face as well as along its edge.
  crown=[(x,y+lip+(back-y-lip)*t,z-loss*(1-t)+.002*t) for t in np.linspace(0,1,2 if f.lean else 10)]
  sections.append([(x,y,-.407),(x,y,z-loss-1.43*lip),
      (x,y+.27*lip,z-loss-.48*lip),*crown,(x,back,-.407)])
 for a,b in zip(sections,sections[1:]):
  for i in range(1,len(a)):f.face(m,[a[i-1],b[i-1],b[i],a[i]],shift)
 f.face(m,sections[0],shift);f.face(m,sections[-1][::-1],shift)

def threshold(f,style):
 w,d,m,nose,r=steps[style]
 f.socket('sill',0,0,0)
 if style=='Split':
  for i,(l,h) in enumerate([(-d/2,-.61),(-.605,.512),(.517,d/2)]):
   tread(f,m if i!=1 else 'patina',l,h,-.435,-nose,-.126,r,(i==0,i==2))
  f.box('oldstone',0,-.657,-.29,d-.12,.452,.281)
 else:tread(f,m,-d/2,d/2,-.435,-nose,-.126,r)
 tread(f,'patina' if style=='Set' else m,-w/2,w/2,.042,-.458,.003,r*.53)
 f.hit(0,-.208,-.209,w,.5,.405)
 f.hit(0,-(.434+nose)/2,-.271,d-.8*r,nose-.434,.271)
 for s in (-1,1):f.socket('scraper',s*.814,-.641,-.126)

def flags(f,fan):
 # Edge setts stay within the width of the door apron. Fan voussoirs
 # share radial bedding joints and have a darker band at the leading edge.
 def sett(a,b,c,d,top,m):
  outline=np.array([a,b,c,d])
  centre=outline.mean(0)
  profile=[(-.146,0), (top-.012,0),(top,.013)] if not f.lod else [(-.146,0),(top,0)]
  rings=[]
  for z,inset in profile:
   rings.append([(*p,z) for p in outline+(centre-outline)*((inset+.003)/np.abs(centre-outline).max(0))])
  f.loft(m,rings,(f.r.random(),f.r.random()))
 if fan:
  for j in range(11):
   def p(i,r):
    a=(i-5.5)*.143
    return (sin(a)*r,-cos(a)*r)
   for a,b,m in [(1.004,1.452,'patina'),(1.452,1.622,'basalt')]:
    # Inside corners meet the lower tread instead of running beneath it.
    def corner(i):return (math.tan((i-5.5)*.143)*1.004,-1.004)
    sett(p(j,b),p(j+1,b),p(j+1,a) if a>1.1 else corner(j+1),p(j,a) if a>1.1 else corner(j),f.r.uniform(.015,.019),m)
 else:
  for y,Y,n,m in [(-1.371,-1.001,4,'patina'),(-1.619,-1.371,5,'freestone')]:
   edges=np.linspace(-1.145,1.145,n+1)
   for a,b in zip(edges,edges[1:]):sett((a,y),(b,y),(b,Y),(a,Y),f.r.uniform(.015,.021),m)
 f.hit(0,-1.311,-.058,2.04,.621,.131)

def scraper(f,curl):
 # Blade scarfed into the stanchions, with a worn crown and upset ends.
 f.socket('bed',0,0,0)
 for s in (-1,1):
  x=s*.124
  f.turn('iron',x,0,[(-.06,.021),(-.011,.024),(.004,.027),(.012,.022),(.04,.015),(.142,.015),(.151,.021),(.168,.021),(.182,.014)],9)
  f.turn('bronze',x,0,[(-.016,.043),(.005,.043),(.011,.034),(.014,.029)],10)
  if f.lod:continue
  f.turn('bronze',x,0,[(.128,.017),(.133,.02),(.143,.02),(.145,.017)],10)
  if curl:
   # A single forged scroll wound around its own changing centre.
   rings=[]
   for i,a in enumerate(np.linspace(0,tau*1.09,29)):
    r=.042-a*.0042
    rings.append([(s*(.166-(r+j*.007)*cos(a)),k*.008,.176+(r+j*.007)*sin(a))
                  for j,k in [(1,1),(-1,1),(-1,-1),(1,-1)][::-s]])
   f.loft('iron',rings)
  else:f.turn('bronze',x,0,[(.171,.016),(.192,.024),(.212,.005)],7)
  f.beam('bronze',(x,-.013,.106),(x,-.022,.106),.019,rounds=7)
 sections=[]
 for x in np.linspace(-.13,.13,16):
  z=.123+.009*(x/.13)**2+.0011*sin(x*77)
  sections.append([(x,y,h) for y,h in [(-.009,.084),(.009,.084),(.009,z-.005),(.003,z),(-.004,z),(-.009,z-.006)]])
 f.loft('iron',sections)
 f.hit(0,0,.078,.277,.041,.166)

def shoe(f):
 # Downward spigot to nearly horizontal outlet. Ring order follows the
 # direction of flow, reversing through the lip to form a real bore.
 def hoop(t,r):
  return [(r*cos(a),-.195-.108*(1-cos(t))-r*sin(a)*cos(t),-.108*sin(t)+r*sin(a)*sin(t))
          for a in np.linspace(0,tau,9 if f.lod else 21)[:-1]]
 outer=[hoop(t,r) for t,r in [(0,.095),(.12,.097),(.39,.092),(.72,.088),(.98,.084),(1.14,.088),(1.21,.094),(1.4,.092),(1.43,.066)]]
 f.loft('clay',outer,cap=False)
 bore=[outer[-1],hoop(1.29,.062),hoop(1,.057),hoop(.73,.056)]
 f.loft('shadow',bore,cap=False);f.face('shadow',bore[-1])
 f.socket('pipe',0,-.195,0)

def grille(f,length,pattern):
 # Shadow lining above the surveyed paving masks the continuous pavement
 # below. Channel walls bed into the verge. Flanged rails trap the bars.
 n=round((length-.138)/(.073 if pattern else .091))
 f.socket('inlet',0,-.161,0)
 f.box('basalt',0,-length/2,-.061,.431,length,.139,.009)
 f.box('shadow',0,-length/2,.008,.32,length-.087,.01)
 for s in (-1,1):
  f.box('iron',s*.156,-length/2,.016,.032,length-.076,.024,.004)
  f.box('iron',0,-length/2+s*(length/2-.052),.016,.29,.028,.023,.003)
  if f.lod:continue
  for y in (-.079,-length+.079,-length*.5):
   f.turn('bronze',s*.156,y,[(.022,.01),(.029,.011),(.033,.007)],7)
 if f.lod:return
 for i in range(n):
  y=-.069-(length-.138)*(i+.5)/n
  # Cold chisel and upsetting at the two captured ends of each bar.
  phase=f.r.uniform(0,tau)
  def bar(x):
   q=y+.0016*cos(13*x+phase)
   rise=.026-.0014*cos(19*x+phase)
   w=.011+.003*(x/.147)**6
   return [(x,q-w,.006),(x,q+w,.006),(x,q+w,rise-.003),(x,q+w-.003,rise),
          (x,q-w+.003,rise),(x,q-w,rise-.003)]
  f.loft('iron',[bar(x) for x in np.linspace(-.147,.147,2 if f.lean else 9)],cap=not f.lean)
 if pattern:f.box('iron',0,-length/2,.017,.022,length-.123,.015,.003)
 f.hit(0,-length/2,-.034,.409,length,.112)

def waterwork(f,oval):
 # Origin is the facade plane at pavement level. Deep plinth and low
 # tie course extend into the wall. The two radii are independent so
 # the back can be dressed flat against the masonry.
 f.socket('wall',0,0,0)
 D=.362;W=.734;ctr=-.507
 base='patina' if oval else 'basalt'
 n=16 if f.lod else 18 if f.lean else 64
 def ring(z,inset,wear=0):
  def sp(v):return math.copysign(abs(v)**(.64 if oval else .32),v)
  def p(t):
   cut=wear*(.003*sin(9*t)+.002*cos(13*t)+.0011*sin(33*t))
   return ((W-inset)*sp(cos(t)),ctr+(D-inset)*sp(sin(t)),z+cut)
  return [p(t) for t in np.arange(n)*tau/n]
 def course(m,profile,lid=False):
  if f.lean:
   from fabric import lean_profile
   keep=lean_profile([(v[0],v[1]) for v in profile],.012);profile=[v for v in profile if (v[0],v[1]) in keep]
  rings=[ring(*v) for v in profile]
  f.loft(m,rings,cap=False)
  if lid:f.face(m,rings[-1])
 course('splash',[(-.173,.015),(.034,.015),(.061,.032),(.092,.079),(.104,.079)])
 course(base,[(.104,.079),(.129,.068),(.144,.052),(.207,.052),(.391,.014),(.423,.014),(.453,.024)])
 course('freestone' if oval else 'patina',[(.453,.024),(.472,.002),(.488,-.013),(.542,-.013,1),
     (.563,.006,1),(.569,.038,1),(.558,.092,1),(.536,.104),(.489,.105)])
 course('splash',[(.489,.105),(.418,.114),(.212,.153),(.19,.171),(.18,.218)],True)
 # Overflow ferrule set through the outer shell over its own short grate.
 def pipe(m,x,z,segments):
  circles=[[(x+r*cos(a),y,z+r*sin(a)) for a in np.arange(8 if f.lod or f.lean else 18)*tau/(8 if f.lod or f.lean else 18)] for y,r in segments]
  if segments[-1][0]>segments[0][0]:circles=[r[::-1] for r in circles]
  f.loft(m,circles,cap=False);f.face('shadow',circles[-1])
 pipe('bronze',0,.344,[(-.777,.058),(-.863,.066),(-.874,.062),(-.88,.038),(-.927,.038),(-.932,.046),(-.96,.046),(-.966,.031)])
 with f.at(0,-.834,0):grille(f,.523,False)
 f.socket('spill',0,-.966,.344)
 # Matching screened inlet at the water line inside the shell.
 pipe('bronze',0,.344,[(-.772,.062),(-.709,.059),(-.701,.039)])
 if not f.lod:
  for i in (-1,0,1):f.box('iron',i*.022,-.698,.344,.007,.009,.073,.002)
 f.hit(0,-.504,.253,1.395,.673,.596)
 # Feed pipe seated in a eight-petal bronze backplate. A cast river-fish head
 # retains the spout. The rosette tops out below the window's drip.
 f.box(base,0,-.161,.451,.346,.102,.633,.021)
 # Eyes, stepped gill covers and a turned lip with a recessed bore.
 # The throat turns down with its final pair of mouldings.
 def cast(y,z,w,h,pitch=0,x=0):
  return [(x+w*cos(a),y-h*sin(a)*sin(pitch),z+h*sin(a)*cos(pitch))
          for a in np.arange(8 if f.lean else 10 if f.lod else 20)*tau/(8 if f.lean else 10 if f.lod else 20)]
 shape=[(-.185,.748,.103,.103),(-.227,.748,.096,.096),(-.24,.748,.078,.078),
        (-.269,.748,.071,.067),(-.282,.749,.084,.083),(-.308,.754,.099,.088),
        (-.321,.754,.097,.086),(-.325,.755,.088,.078),(-.357,.752,.086,.078),
        (-.376,.748,.082,.074,.19),(-.402,.741,.076,.065,.34),
        (-.417,.732,.06,.048,.38),(-.429,.727,.07,.055,.45),(-.452,.711,.068,.054,.56),
        (-.462,.705,.046,.034,.56),(-.451,.713,.042,.03,.54)]
 rings=[cast(*row) for row in shape]
 f.loft('bronze',rings,cap=False)
 f.loft('shadow',[rings[-1],cast(-.401,.733,.033,.023,.4)],cap=False)
 f.face('shadow',cast(-.401,.733,.033,.023,.4))
 if f.lod:return
 for s in (-1,1):
  # Wrought-on eye surrounds and darker plugs.
  eye=cast(-.362,.785,.029,.028,x=s*.061)
  disk=cast(-.382,.785,.018,.018,x=s*.061)
  f.loft('bronze',[cast(-.336,.785,.023,.023,x=s*.061),eye,disk],cap=False)
  f.loft('iron',[disk,cast(-.388,.785,.012,.012,x=s*.061)])
  f.beam('iron',(s*.128,-.198,.614),(s*.128,-.232,.614),.035,rounds=7)
 for i in range(8):
  t=i*pi/4
  def petal(r,d,y):return (r*cos(t)-d*sin(t),y,.748+r*sin(t)+d*cos(t))
  rings=[[petal(r,w*cos(a),-.222-w*sin(a)) for a in np.arange(7)*tau/7] for r,w in [(.052,.013),(.096,.026),(.133,.018),(.149,.004)]]
  if f.lean:rings=[r[::2] for r in rings[1:]]
  f.loft('bronze',rings)
 # Low relief ribs carved from the block. Return both ends into its
 # face before the bead and plinth. Stop either side of the overflow.
 for t in np.linspace(pi+.21,tau-.21,15):
  if abs(cos(t))<.13:continue
  i=int(round(t*n/tau))%n
  def loc(z,d):return ring(z,d)[i]
  a,b,c=loc(.186,.062),loc(.28,.03),loc(.421,.021)
  k=4 if f.lean else 8
  f.beam('patina',a,b,.039,rounds=k)
  f.beam('patina',b,c,.039,rounds=k)

def register(lib):
 for style in steps:lib['Stoop'+style]=partial(threshold,style=style)
 for name,n,pattern in [('Short',.537,False),('Fine',.896,True),('Long',1.275,False)]:
  lib['Catch'+name]=partial(grille,length=n,pattern=pattern)
 lib.update(DoorFlagsFan=partial(flags,fan=True),DoorFlagsSet=partial(flags,fan=False),
            CisternCut=partial(waterwork,oval=False),CisternOval=partial(waterwork,oval=True),
            BootScroll=partial(scraper,curl=True),BootPin=partial(scraper,curl=False),
            Scupper=shoe)

def doorway(A,step='Set',boot=0,walk=None,font=None,pipe=None,pavement=-.25):
 # A site-independent entrance. Add at an unraised house's door centre.
 # The sill is z=0. Use measured pavement and check kerb and sill
 # clearance in the assembled lane before installing.
 if step not in steps or boot not in (-1,0,1) or walk not in (None,'Set','Fan'):
  raise ValueError('unknown threshold, scraper side or apron')
 if not -.29<=pavement<=-.24:raise ValueError('pavement outside two-step rise')
 if font:
  u,kind=font
  if not math.isfinite(u) or abs(u)<steps[step][1]/2+.82 or kind not in ('Cut','Oval'):
   raise ValueError('cistern type or setback')
 if pipe:
  x,tail,count=pipe
  if not math.isfinite(x) or abs(x)<steps[step][1]/2+.29 or (font and abs(x-u)<1.05):
   raise ValueError('insufficient room for drain')
  if tail not in ('Long','Fine','Short') or type(count)!=int or count<1:raise ValueError('drain length or storeys')
 A('Stoop'+step)
 if boot:A('BootScroll' if boot==1 else 'BootPin',boot*.814,-.641,-.126)
 if walk:A('DoorFlags'+walk,0,0,pavement)
 if font:A('Cistern'+kind,u,0,pavement)
 if pipe:
  for j in range(count):A('SpoutRun',x,-.044,j*3.4)
  A('Scupper',x,-.044)
  A('Catch'+tail,x,-.234,pavement)

def install(lib,put):
 register(lib)
 sites=json.loads((Path(__file__).parents[1]/'plans/fixtures.json').read_text())
 def place(k,x,y,z=0,a=0,section='North',sx=1,sy=1,sz=1):
  config=sites.get(section)
  if config and k in ('Stoop','Grate','RainShoe'):
   def local(key,u=0,v=0,h=0):
    p,q=around(u,v,a)
    put(key,x+p,y+q,z+h,a,section)
   if k=='Stoop':
    # Cistern grids and aprons sit at different surveyed levels.
    if 'font' in config:
     u,kind=config['font']
     local('Cistern'+kind,u,0,-.244)
    return doorway(local,config['step'],config.get('boot',0),config.get('walk'))
   elif k=='RainShoe':k='Scupper'
   elif 'rain' in config:
    # The legacy grate origin is 1.094 m from the wall at sill - .277.
    # Seat each frame 0.234 m out. Avoid the kerb even on narrow runs.
    return local('Catch'+config['rain'],0,.86,.038 if config['rain']!='Short' else .029)
  return put(k,x,y,z,a,section,sx,sy,sz)
 return place

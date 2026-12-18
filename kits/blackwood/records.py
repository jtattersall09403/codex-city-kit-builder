"""Removable objects for a provincial records office. All attachment points face -Y."""
from metalstock import cast, pin
from fabric import *
from landmarks import fronton

def register(lib):
 lib.update(WritFrame=lambda f:writs(f,seal=council),SessionBell=bell)

def install(lib,put):
 lib['Pronaos']=fronton
 put('Pronaos',21,-7.12,11.3,0,'Courthouse')
 register(lib)
 put('WritFrame',17.395,-4.8,12.696,0,'Courthouse')
 put('SessionBell',19.105,-4.8,12.696,0,'Courthouse')

def rivet(f,x,y,z,r=.011,m='iron'):
 # A peened diamond stud, with its base sunk behind the upper face.
 with f.at(x,y,z,axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])):
  from polish import diamond
  diamond(f,m,0,0,0,[(r,-max(.004,min(.009,.4*r))),(r,.002),(r*.55,.006),(r*.19,.007)])

def leaf(f,x,y,z,dx,dz,width,m):
 # Opposed leaves, indented midrib and curling ends. The back enters its bed.
 n=math.hypot(dx,dz)
 rows=[]
 for i in range(10):
  t=i/9
  row=[]
  for a,v in [(-1,-.002),(-.57,.005),(-.19,.008),(0,.004),(.22,.007),(.61,.005),(1,-.002)]:
   r=width*(a*(sin(pi*t)**.93+.04)+.26*sin(2*pi*t)+.021*sin(26*t+a))
   row.append([x+dx*t-r*dz/n,y+.001-v*sin(pi*t)**.42,z+dz*t+r*dx/n])
  rows.append(row)
 for l,h in zip(rows,rows[1:]):
  for i in range(6):f.face(m,[l[i],h[i],h[i+1],l[i+1]])

def council(f):
 # A fired, colour-washed roundel in its own turned seat.
 with f.at(0,-.086,2.287,axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])):
  f.turn('oak',0,0,[(-.062,.166),(.006,.168),(.018,.156),(.016,.135)],32)
  f.turn('fired',0,0,[(.008,.14),(.021,.14),(.027,.137),(.028,.128),(.022,.124),(.023,.115)],36)
 if f.lod:return
 rivet(f,0,-.109,2.192,.013,'bronze')
 f.beam('bronze',(0,-.112,2.19),(.002,-.112,2.357),.007,rounds=6)
 leaf(f,0,-.109,2.337,.002,.063,.011,'bronze')
 for s in [-1,1]:
  for z,h in [(2.24,.025),(2.289,.043)]:
   leaf(f,0,-.109,z,.055*s,h,.012,'bronze')
  rivet(f,s*.088,-.111,2.28,.018,'bronze')
  leaf(f,s*.142,-.055,2.204,s*.108,.048,.018,'cedar')
  leaf(f,s*.153,-.055,2.211,s*.055,.092,.014,'cedar')

def writs(f,*,seal=None,boards=8,pitch=.136):
 if type(boards)!=int or not 6<=boards<=14 or not .119<=pitch<=.17:raise ValueError('Check backboard widths')
 w=boards*pitch;u=w/2+.039
 B=f.box
 # Positions are centres of vacant spans, facing readers. Separate REFRs
 # can carry localised notices, scripts, quest states and activation.
 for row in range(2):
  for i in range(3):f.socket('notice%d'%(3*row+i+1),(i-1)*w*.312,-.088,1.238+.422*row)
 if f.lod:
  B('oak',0,-.046,1.46,w+.155,.112,1.184)
 else:
  for j in range(boards):
   x=(j-(boards-1)/2)*pitch
   B('oak' if j%3 else 'cedar',x,-.045,1.456,pitch-.002,.055,1.044,.003)
  for s in (-1,1):
   x=s*u
   B('oak',x,-.053,1.459,.092,.119,1.269,.006)
   B('iron',x,-.061,.953,.099,.119,.131,.005)
   B('cedar',x,-.086,.826,.079,.08,.074,.013)
   B('cedar',x,-.102,1.928,.102,.127,.168,.006)
   f.beam('oak',(x,-.096,1.887),(x,-.257,2.005),.081,.067,.006)
   for z in (.949,1.549,1.866):rivet(f,x,-.121 if z<1 else -.112,z,.016)
   for z in (1.133,1.612):
    for j in (-1,1):leaf(f,x,-.113,z,j*.028,.103+.021*j,.009,'cedar')
  for z in (.937,1.978):
   B('oak',0,-.063,z,w+.232,.095,.092,.007)
   for j in range(5):rivet(f,(j-2)*w*.203,-.111,z,.015)
  # Broken clinches at the edges. Keep the centres available for writs.
  # Only old pinched corners remain when a writ is stripped off.
  for x,z,k in [(-.397,1.913,1.),(.107,1.911,.76),(.394,1.463,1.),(-.268,1.463,.62),(.312,1.035,.92)]:
   x*=w
   ring=[]
   for i in range(19):
    a=tau*i/19
    l=k*f.r.uniform(.016,.038)*(.49 if i in (11,16) else 1.)
    ring.append((x+l*cos(a),-.077-.004*sin(3*a)-l*.15,z+min(.012,l*sin(a))))
   for i in range(19):
    tri=[(x,-.077,z),ring[i-1],ring[i]]
    for side in [-1,1]:f.face('ochre' if x<0 else 'plaster',tri[::side])
   rivet(f,x,-.079,z,.009)
  for j in range(18):
   x=f.r.uniform(-.46,.46)*w
   z=f.r.choice((1.027,1.45,1.909))+f.r.uniform(-.018,.018)
   rivet(f,x,-.073,z,f.r.uniform(.003,.008))
 # Weather hood, folded and pinned over a sloped oak backing.
 with f.at(0,-.134,2.077,axes=np.array([[1,0,0],[0,.885,-.4656],[0,.4656,.885]])):
  B('oak',0,0,0,w+.266,.32,.044,.005)
  count=1 if f.lod else max(3,round(w/.294))
  span=(w+.292)/count
  for i in range(count):
   x=(i-(count-1)/2)*span
   B('iron',x,0,.024,span-.001,.328,.012,.002)
   B('iron',x,-.16,.004,span-.001,.012,.048,.002)
   if not f.lod:
    B('iron',x+span*.5,0,.031,.008,.326,.012,.002)
    for s in (-1,1):rivet(f,x+s*(span*.5-.023),-.168,.006,.008,'bronze')
 if seal:
  for s in (-1,1):
   # Jointed shoulders swept out from the turned seat, tracing a reverse curve.
   from scipy.interpolate import PchipInterpolator
   c=PchipInterpolator([0,.104,.191,.256,.331,.423,.459],[2.42,2.394,2.313,2.259,2.242,2.23,2.172])
   edge=np.linspace(0,.459,8 if f.lod else 29)
   points=[(s*x,float(c(x))+.0012*sin(x*155+s)) for x in edge]
   rings=[[(x,.004,2.124),(x,-.056,2.124),(x,-.056,z-.013),(x,-.05,z-.004),(x,-.042,z),(x,.004,z)]for x,z in points]
   f.loft('oak',rings[::-s])
   if not f.lod:
    leaf(f,s*.24,-.056,2.176,s*.12,.039,.012,'cedar')
    rivet(f,s*.387,-.057,2.181,.011,'bronze')
  seal(f)

def bell(f):
 # Independent assembly so that a later working bell can replace the static.
 B=f.box
 f.socket('sound',0,-.282,1.83)
 f.socket('pull',0,-.282,1.381)
 B('oak',0,-.041,2.013,.163,.095,.457,.011)
 B('oak',0,-.184,2.158,.122,.339,.115,.008)
 f.beam('cedar',(0,-.071,1.919),(0,-.224,2.136),.09,.076,.006)
 pin(f,'iron',(0,-.282,2.126),(0,-.282,2.007),.026,rounds=10)
 if f.lod:
  f.turn('bronze',0,-.282,[(1.787,.13),(1.84,.095),(1.984,.072),(2.033,.023)],18)
  return
 for s in (-1,1):
  for z in [1.832,2.206]:rivet(f,.059*s,-.091,z)
 B('iron',0,-.284,2.16,.135,.051,.125,.003)
 rivet(f,0,-.357,2.158,.023,'bronze')
 # The bronze inside is open all the way to the shoulder.
 profile=[(2.009,.015),(1.978,.055),(1.929,.066),(1.851,.082),(1.806,.117),(1.787,.121),(1.782,.128),(1.789,.137),(1.797,.136),(1.816,.116),(1.827,.113),(1.836,.107),(1.841,.101),(1.875,.091),(1.968,.079),(1.979,.084),(1.989,.081),(1.991,.073),(2.011,.065),(2.023,.045),(2.028,.028),(2.046,.026)]
 cast(f,'bronze',0,-.282,profile,35,lands=(10,16))
 cast(f,'iron',0,-.282,[(1.826,.112),(1.829,.115),(1.836,.111),(1.842,.101)],28,wall=.0062)
 cast(f,'iron',0,-.282,[(1.729,.013),(1.755,.029),(1.785,.032),(1.806,.012),(2.021,.009)],14)
 f.turn('cord',0,-.282,[(1.337,.019),(1.364,.012),(1.371,.026),(1.392,.03),(1.414,.012),(1.705,.01),(1.724,.016),(1.733,.014)],12)

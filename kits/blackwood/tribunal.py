"""Civic interiors. Local +Y enters the room. The hearing hall uses the short
side of the surveyed row, so its room axis differs from the long frontage.
"""
import settled_flags
from fabric import *
from functools import partial
from fittings import lantern,plume
from civic import medallion

PLAN=site_plan('tribunal.json')
P=3.2
D=1.979
Z=3.4
N=18
T=.258
L=T*(N-1)/2

def bay(f,kind):
 # Keep one unbroken masonry skin behind the lining. The opening overlap
 # allows the load leaf to remain a separate, replaceable reference.
 B=f.box
 def core(x,z,w,h):B('oldstone',x,.195,z,w+.019,.374,h+.022,hit=True)
 if kind=='S':core(0,1.7,P,Z)
 else:
  door=kind=='D'
  b,t,r=(0,2.26,.714) if door else (1.01,2.45,.58)
  for s in (-1,1):core(s*(1.6+r)/2,1.7,1.6-r,Z)
  core(0,(Z+t)/2,r*2,Z-t)
  if door:
   f.socket('load',0,.103,0,pi)
   B('patina',0,.28,.009,1.725,.532,.055,.011)
  else:
   core(0,b/2,r*2,b)
   f.socket('daylight',0,.562,1.73)
   B('quarry',0,.153,1.73,1.226,.049,1.518,hit=True)
   B('patina',0,.314,.952,1.599,.438,.146,.015)
   if not f.lod:
    for i in range(4):
     x=(i-1.5)*.29
     for j in range(3):
      z=1.25+j*.48
      for side in [-1,1]:f.beam('iron',(x+.146,.193,z+.247*side),(x-.146,.193,z-.247*side),.013,.011)
   for i in [-1,0,1]:B('oak',.29*i,.211,1.73,.059 if i else .083,.097,1.49,.006)
   for z in (1.481,1.974):B('oak',0,.227,z,1.244,.072,.055,.005)
  for side in [-1,1]:
   x=side*(r+.084)
   B('patina',x,.38,(t+b)/2,.168,.18,t-b+.023,.009)
   B('oak',x-side*.066,.248,(t+b)/2,.102,.279,t-b+.033,.008)
   B('ivory',x+.058*side,.46,(t+b)/2,.044,.049,t-b,.006)
   B('patina',x,.434,t-.068,.239,.221,.127,.011)
  B('patina',0,.399,t+.079,2*r+.57,.249,.179,.012)
  B('ivory',0,.426,t+.196,2*r+.677,.282,.083,.008)
  B('patina',0,.506,t+.019,.231,.138,.281,.015)
  if not f.lod:
   with f.at(0,.575,t+.022,pi):plume(f,0,0,-.106,.17,.193)
 for s in (-1,1):
  d=.781 if kind=='D' else 0.
  B('damp',s*(1.6+d)/2,.398,.396,1.6-d,.089,.812)
  B('patina',s*(1.6+d)/2,.443,.086,1.6-d,.164,.185,.013)
  B('ivory',s*(1.6+d)/2,.427,.837,1.6-d,.119,.079,.009)
 B('patina',0,.404,3.139,3.2,.232,.227,.008)
 B('ivory',0,.429,2.999,3.2,.193,.067,.009)

def arcade(f):
 # Elliptical arches spring from turned drums. Fill the spandrel above
 # the cut soffit so the gallery floor bears on a continuous wall.
 B=f.box
 spring=2.17
 f.arch('patina',0,0,spring,1.361,.207,.412,15,.713)
 f.arch('ivory',0,0,spring,1.327,.049,.451,15,.684,False)
 for i in range(16):
  x,y=[1.562*cos(pi*j/16) for j in [i+1,i]]
  def cut(d):return spring+.887*sqrt(max(0,1-(d/1.562)**2))
  f.slab('ashlar',[(x,cut(x)),(y,cut(y)),(y,3.159),(x,3.159)],0,.29)
 B('ivory',0,0,3.111,P,.488,.102,.013)
 f.hit(0,0,2.929,P,.377,.536)

def pier(f):
 B=f.box
 for z,w,h,m in [(.152,.527,.318,'splash'),(.342,.559,.093,'ivory'),(2.063,.509,.161,'patina'),(2.171,.58,.104,'ivory')]:
  B(m,0,0,z,w,w,h,.014)
 f.turn('patina',0,0,[(.339,.243),(.421,.244),(.461,.204),(.517,.21),(.548,.186),(1.853,.161),(1.894,.196),(1.944,.19),(1.993,.245),(2.061,.238)],12)
 B('ashlar',0,0,2.683,.134,.308,.913)
 f.hit(0,0,1.501,.474,.474,3.079)

def guard(f,width=P):
 B=f.box
 for s in (-1,1):
  x=s*(width/2-.086)
  B('oak',x,0,.563,.172,.172,1.126,.012)
  B('bronze',x,0,1.016,.197,.197,.065,.008)
  f.turn('oak',x,0,[(1.112,.12),(1.177,.092),(1.238,.031)],8)
 for z,d,h,m in [(.109,.139,.163,'oak'),(.202,.162,.043,'cedar'),(.924,.128,.114,'oak'),(1.016,.177,.079,'cedar')]:
  B(m,0,0,z,width-.219,d,h,.01)
 if width==P:
  for j in range(-2,3):
   x=j*.575
   B('oak',x,0,.531,.491,.122,.741,.008)
   for side in (-1,1):
    with f.at(x,0,0,0 if side==1 else pi):
     for d in [-1,1]:B('cedar',d*.206,-.065,.537,.042,.035,.634,.005)
     if not f.lod:plume(f,0,-.063,.277,.393,.497)
  f.hit(0,0,.532,width,.162,1.062)
  return
 n=max(3,round((width-.28)/.245))
 for x in np.linspace(-.5,.5,n+2)[1:-1]*(width-.28):
  f.turn('oak',x,0,[(.182,.065),(.268,.063),(.314,.044),(.424,.081),(.507,.079),(.594,.044),(.811,.043),(.876,.072)],7)
 f.hit(0,0,.532,width,.162,1.062)

def pendant(f):
 # The outside ring is rolled in bands. Three tie rods run to one boss.
 for i in range(3):
  with f.at(a=tau*i/3):
   f.beam('bronze',(0,0,1.536),(.65,0,.108),.039,rounds=6)
   f.beam('bronze',(.49,0,.109),(.847,0,.109),.053,rounds=6)
   with f.at(.802,0,-.422):lantern(f)
 f.turn('bronze',0,0,[(1.371,.037),(1.428,.102),(1.582,.076),(1.634,.047),(2.202,.039)],9)
 for i in range(15):
  pts=[(.637*cos(j*tau/15),.637*sin(j*tau/15),.107) for j in [i,i+1]]
  f.beam('iron',*pts,.091,.137,.007)

def seal(f):
 # Short hanging cloth in front of the judge's chambers, with a rippled
 # selvedge and a separate bronze rod seated back into the masonry.
 f.beam('bronze',(-.593,0,.071),(.593,0,.071),.061,rounds=7)
 for s in [-1,1]:f.beam('iron',(.44*s,0,.071),(.44*s,.274,.071),.054)
 nx,ny=(16,9) if not f.lod else (7,4)
 def pt(i,j):
  u=i/nx;v=j/ny
  return ((u-.5)*.959,-.045+.047*cos(29*u+v)+.018*sin(66*u)+.061*v,.097-2.79*v+.808*abs(u-.5)*v**5),(u,1-v)
 for i in range(nx):
  for j in range(ny):
   p,q=zip(*(pt(k,l) for k,l in [(i,j+1),(i+1,j+1),(i+1,j),(i,j)]))
   for s in (-1,1):f.face('brocade',p[::s],uv=q[::s])

def rosette(f):
 f.turn('basalt',0,0,[(-.027,1.44),(.009,1.44)],48)
 for i in range(32):
  a=tau*i/32
  for r,R,m in [(.037,.286,'ochre'),(.301,.356,'ivory'),(.369,1.214,'damp' if f.lod else settled_flags.single('damp',worn=True)),(1.221,1.322,'basalt' if i%2 else 'ochre'),(1.33,1.405,'ivory')]:
   f.face(m,[(d*cos(t),d*sin(t),.016) for d,t in [(r,a+.003),(R,a+.003),(R,a+tau/32-.003),(r,a+tau/32-.003)]])
  if i%2:continue
  for s in (-1,1):
   f.face('basalt' if s>0 else 'bronze',[(d*cos(t),d*sin(t),.024) for d,t in [(.364,a),(.607,a+s*.164),(1.184,a)]][::-s])

def ceiling(f):
 # Each bay occupies one pitch in both directions. Trim the recesses
 # instead of floating a decorative sheet below the tie beams.
 B=f.box
 for i in range(4):
  x=(i-1.5)*.8
  B('oak',x,-1.521,-.133,.799,.182,.267,.012)
  B('cedar',x,-1.516,-.271,.799,.217,.056,.008)
 for x in (-1.532,0,1.532):
  B('oak',x,0,-.113,.146,3.177,.207,.007)
  B('cedar',x,0,-.212,.171,3.19,.055,.007)
 for y in [-.762,.762]:
  for x in [-.762,.762]:
   B('ochre',x,y,-.046,1.402,1.475,.088)
   for s in (-1,1):
    B('oak',x+s*.652,y,-.111,.083,1.409,.121,.006)
    B('oak',x,y+s*.653,-.113,1.284,.081,.126,.006)
   if not f.lod:
    for j in range(8):
     with f.at(x,y,0,j*pi/4):
      f.face('bronze',[(0,.081,-.103),(-.084,.286,-.107),(0,.431,-.105),(.084,.286,-.107)])
   f.turn('bronze',x,y,[(-.207,.043),(-.148,.136),(-.103,.136),(-.081,.079)],8)
 B('oak',0,0,-.097,3.16,.133,.178,.007)

def counter(f,w):
 B=f.box
 B('oak',0,0,.512,w,.373,1.036,.018,True)
 for z,t,m in [(.106,.184,'oak'),(.223,.056,'cedar'),(.9,.08,'cedar'),(1.018,.163,'oak'),(1.109,.049,'cedar')]:
  B(m,0,0,z,w+.06,.534 if z>.94 else .452,t,.012)
 n=max(2,round(w/.84))
 for i in range(n+1):
  x=(i/n-.5)*(w-.12)
  if i==0 or i==n:
   B('oak',x,0,.609,.143,.534,1.213,.011)
   f.turn('bronze',x,0,[(1.162,.1),(1.253,.124),(1.292,.075),(1.357,.04)],8)
  B('cedar',x,0,.539,.102,.447,.814,.009)
  if i<n:
   x+=(w-.12)/n/2
   B('oak',x,-.19,.563,(w-.12)/n-.184,.066,.503,.009)
   if not f.lod:plume(f,x,-.219,.294,(w-.12)/n-.19,.489)

def deck(f,a,b,c,d):
 f.box('oak',(a+b)/2,(c+d)/2,Z-.14,b-a,d-c,.277,hit=True)
 f.box('cedar',(a+b)/2,(c+d)/2,Z-.024,b-a+.006,d-c+.008,.057)
 for x in np.linspace(a+.066,b-.066,ceil((b-a)/.728)+1):
  f.box('oak',x,(c+d)/2,Z-.342,.12,d-c,.155,.008)

def hearing(f,hand):
 B=f.box
 # Gallery U with a wide landing on each side of the rear stair.
 for sign in [-1,1]:
  deck(f,*sorted([sign*1.914,sign*4.606]),-9.6,6.4)
  deck(f,*sorted([sign*L,sign*4.606]),9.751,12.547)
 deck(f,-4.606,4.606,-12.523,-9.587)
 deck(f,-4.606,4.606,6.398,9.751)
 for y in [-9.6]:
  B('oak',0,y,3.169,4.27,.294,.463,.013)
 with f.at(0,-9.562,Z):guard(f,4.096)
 # Cased wall screens the south face of the chambers, no dummy doors.
 B('ashlar',0,7.312,3.396,4.16,.419,6.804,hit=True,exposed="both")
 B('oldstone',0,6.997,3.183,4.185,.326,.329,.015)
 for s in [-1,1]:
  B('patina',s*1.915,7.046,3.219,.306,.422,6.431,.013)
  B('ivory',s*1.914,6.906,6.315,.464,.524,.281,.012)
  with f.at(s*1.389,6.72,6.124):seal(f)
  B('ashlar',s*D,6.637,1.62,.391,.714,3.26,.014,True)
  if s*hand<0:B('plaster',s*1.964,8.469,5.017,.19,2.371,3.378,hit=True)
  else:B('plaster',s*1.964,8.469,6.326,.19,2.371,.92,hit=True)
  B('oak',s*1.973,9.622,4.997,.244,.221,3.333,.016,True)
 with f.at(0,6.988,4.739):
  medallion(f,.897)
  for j in range(12):
   a=(j+.5)*pi/6
   f.slab('bronze',[(d*cos(a+t),d*sin(a+t)) for d,t in [(.146,0),(.383,-.115),(.614,0),(.394,.115)]],-.239,.065)
   f.beam('ivory',(.702*cos(a),-.139,.702*sin(a)),(.702*cos(a),-.182,.702*sin(a)),.07,rounds=7)
 # The rear gallery shelters the active cases. Keep the side approach open.
 B('oak',0,9.75,4.271,4.31,.169,1.742,.014,True,lining="screen")
 for i in range(15):B('oak',(i-7)*.283,9.75,5.786,.089,.114,1.591,.009)
 B('cedar',0,9.75,5.167,4.321,.203,.097,.007)
 B('oak',0,9.75,1.554,4.392,.139,3.133,.009,True,lining="screen")
 # Solid bearing to every stair. Recessed opening beneath the lower end is closed.
 for i in range(N-1):
  x=hand*(-L+(i+.5)*T);z=(i+1)*Z/N
  B('patina',x,11.046,z-.043,T+.031,2.465,.09,.007)
  B('ashlar',x,11.046,(z-.071)/2,T+.003,2.431,z-.071)
  f.hit(x,11.046,z/2,T+.002,2.428,z)
 for y in (9.837,12.222):
  f.beam('oak',(-hand*L,y,1.019),(hand*L,y,Z+.821),.122,.092,.009)
  for i in range(0,N,3):
   z=(i+1)*Z/N
   B('oak',hand*(-L+(i+.5)*T),y,z+.38,.079,.098,.93,.007)
 # A three-rise platform, served from each side behind the fixed bar.
 B('ashlar',0,5.621,.239,3.771,3.157,.477,hit=True)
 B('flags',0,5.621,.489,3.779,3.169,.104,.011,True)
 for j in [0,1]:
  h=.18*(j+1)
  B('patina',0,3.504+j*.36,h/2,3.723,.379,h,.011,True)
  for s in (-1,1):
   B('patina',s*(2.414-.35*j),5.55,h/2,.357,1.41,h,.008,True)
 with f.at(0,4.378,.54):counter(f,3.338)
 with f.at(0,1.66):rosette(f)
 for s in [-1,1]:
  B('basalt',s*1.547,-2.966,.002,.084,13.237,.023)
 for i in [-1,1]:B('ochre',0,1.66+i*1.521,.008,3.07,.063,.023)

def grille(f,w):
 B=f.box
 B('shadow',0,0,0,w,.065,.344,.009)
 for s in (-1,1):
  B('bronze',0,-.036,s*.173,w+.042,.067,.043,.005)
  B('bronze',s*w/2,-.036,0,.038,.067,.347,.004)
 n=round(w/.161)
 for i in range(n):
  x=(i+.5-n/2)*w/n
  for s in (-1,1):
   for z in (-.152,.005):f.beam('bronze',(x+s*w/n/2,-.039,z),(x,-.039,z+.149),.021,.034)

def bronze_bowl(f):
 for j in range(3):
  with f.at(a=j*tau/3):
   f.beam('bronze',(0,0,.561),(.377,0,.017),.023,rounds=6)
 f.turn('bronze',0,0,[(.511,.031),(.578,.087),(.731,.111)],12)
 f.turn('amber',0,0,[(-.273,.067),(-.187,.255),(-.112,.348),(.025,.393)],18)
 f.turn('bronze',0,0,[(-.164,.345),(-.115,.378),(-.108,.414),(.018,.442),(.047,.451),(.081,.438)],18)
 f.turn('bronze',0,0,[(-.363,.021),(-.296,.076),(-.256,.073)],9)
 for j in range(18):
  with f.at(a=j*tau/18):
   f.beam('bronze',(0,-.078,-.279),(0,-.35,-.151),.019)
 f.socket('light',0,0,-.182)

def rack(f,w):
 # A raised stone breather and fixed open pigeonholes. No stock or loose containers.
 B=f.box
 B('ashlar',0,0,.302,w,.494,.612,.018)
 B('patina',0,0,.624,w+.043,.557,.081,.009)
 n=round(w/.48)
 B('oak',0,.209,1.697,w,.108,2.171)
 for x in np.linspace(-(w-.093)/2,(w-.093)/2,n+1):
  B('oak',x,-.01,1.637,.069,.509,2.036,.006)
 for z in np.linspace(.691,2.626,7):
  B('cedar',0,-.012,z,w,.543,.044,.005)
 for side in [-1,1]:
  x=side*(w/2-.047)
  B('oak',x,-.239,1.659,.101,.147,2.121,.009)
  for z in (.782,2.544):B('bronze',x,-.238,z,.131,.167,.066,.005)
  with f.at(side*w*.248,-.24,.336):grille(f,w*.37)
 B('cedar',0,0,2.792,w+.108,.641,.053,.006)
 B('oak',0,0,2.711,w+.091,.573,.103,.007)
 f.hit(0,0,1.373,w,.555,2.741)

def archive(f):
 B=f.box
 # Clear both south light bays. Shelves return along the blind side walls.
 B('patina',-3.189,-.095,.972,1.191,.377,.117,.013)
 with f.at(-3.186,-.049,.563):grille(f,.731)
 for side in [-1,1]:
  for i in [0,1]:B('basalt',side*(.661+.087*i),-.171,.009,.041,4.628,.021)
  B('oak',-1.842+side*.664,-.003,.096,.224,.391,.196,.015)
  for x in (-2.38,-1.32):
   B('cedar',x,-.014,1.679,.063,.064,1.178,.007)
   f.arch('oak',x,-.011,1.814,.151,.039,.078,7,.193)
   B('oak',x+side*.164,-.006,1.471,.037,.063,.704,.006)
   B('oak',x+side*.158,.008,2.609,.059,.073,.751,.005)
 f.arch('oak',-1.839,-.026,2.511,.267,.051,.069,9,.323)
 B('cedar',-1.839,.007,2.498,1.451,.093,.081,.01)
 with f.at(-3.26,2.405):rack(f,1.69)
 for s in [-1,1]:
  with f.at(s*4.011,-1.322,0,-s*pi/2):rack(f,2.187)
 # Solid heat riser aligned to the existing roof stack, flanked by intake hatch.
 B('ochre',-3.187,.511,1.375,1.021,1.136,2.759,.016,True)
 f.loft('ochre',[[(x-3.187,y+.511,z) for x,y in [(-w,-w),(w,-w),(w,w),(-w,w)]] for w,z in [(.625,2.417),(.372,3.29)]])
 for z in [.219,2.479]:B('patina',-3.187,.511,z,1.252,1.256,.135,.012)
 with f.at(-1.847,.028):counter(f,1.519)
 for x in [-2.564,-1.128]:
  B('oak',x,.021,1.619,.147,.174,3.24,.011,True)
 for z in [2.217,2.992]:B('oak',-1.846,.021,z,1.462,.161,.143,.012)

def dimensions(r):
 n=len(r['walls'][0][1]);h=len(r['walls'])
 if n!=(8 if h==2 else 2) or h not in (1,2):raise ValueError('Invalid nave or archive depth')
 for i,(a,b,c,d) in enumerate(r['walls']):
  if len(a)!=3 or len(c)!=3 or len(b)!=n or len(d)!=n or set(a+b+c+d)-set('SWD'):raise ValueError('Incomplete bay schedule')
  if (a+b+c+d).count('D')!=int(i==0) or i==0 and a[1]!='D':raise ValueError('Entry must face the middle of the short wall')
 if r['side'] not in (-1,1):raise ValueError('Invalid hearing orientation')
 return P*n/2,h

def floor(f,r):
 d,h=dimensions(r);B=f.box
 # Crown is at +3.5 mm. Preserve the bearing below the inlaid strips.
 B('flags',0,0,-.121,9.393,2*d-.187,.249,hit=True,exposed=True,max_recess=.003)
 B('ashlar',0,0,h*Z+.08,9.376,2*d-.277,.273,hit=True)
 f.socket('arrival',0,-d+1.224,.04,0)
 for name,p in r['checks'].items():f.socket('station-'+name,*p)
 for name,(x,y,z,w,l,t) in r['objects'].items():
  f.socket('object-'+name,x,y,z)
  for k,j in [('min',-1),('max',1)]:f.socket(name+'-'+k,x+j*w/2,y+j*l/2,z+(j+1)*t/2)
 if h==2:hearing(f,r['side'])
 else:archive(f)

def layout(r):
 d,h=dimensions(r);parts=[];lights=[]
 for i,level in enumerate(r['walls']):
  for j,run in enumerate(level):
   a=j*pi/2
   for k,mode in enumerate(run):
    x,y=around(P*(k-(len(run)-1)/2),-4.8 if j%2 else -d,a)
    parts.append(['Tribunal'+mode,x,y,Z*i,a])
    if mode=='W':
     # Internal glow in the sealed rebate. No exterior scene in the room cell.
     lights.append(dict(position=[x-.331*sin(a),y+.331*cos(a),1.75+Z*i],color=[.642,.81,1],watts=11,size=.922,sizeY=1.237,direction=[sin(a),-cos(a),0]))
     lights.append(dict(position=[x-.613*sin(a),y+.613*cos(a),1.74+Z*i],color=[.82,.906,1],watts=(77 if i else 32) if h==2 else (81 if j==0 else 27),size=1.04,sizeY=1.316,direction=[-sin(a),cos(a),-.29]))
 for x in [-P,0,P]:
  for y in np.arange(-d+P/2,d,P):parts.append(['TribunalRoof',x,y,h*Z,0])
 if h==2:
  for sign in (-1,1):
   for j in range(-3,2):parts.append(['TribunalPier',sign*D,P*j,0,0])
   for j in range(-3,3):parts.append(['TribunalPier',sign*D,P*j,Z,0])
   for j in range(-3,2):
    y=(j+.5)*P
    parts.extend([['TribunalArc',sign*D,y,0,pi/2],['TribunalRail',sign*D,y,Z,pi/2],['TribunalArc',sign*D,y,Z,pi/2]])
  for i in [-2,.625]:
   y=P*i
   parts.append(['TribunalPendant',0,y,4.594,0])
   lights.append(dict(position=[0,y,3.697],color=[1,.557,.252],watts=197,size=.621))
 else:
  parts.append(['TribunalLamp',0,0,2.631,0])
  lights.append(dict(position=[0,0,2.22],color=[1,.639,.331],watts=66,size=.278))
 return parts,lights

def routes(name):
 if name=='Courthouse':
  return {'escort':[[0,-10.97,0],[-3.24,-10.97,0],[-3.24,1.59,0]],
   'public':[[0,-11.576,0],[0,1.67,0]],
   'files':[[0,-10.97,0],[3.25,-10.97,0],[3.25,7.68,0]],
   'judgement':[[3.25,5.235,0],[2.589,5.235,0],[1.867,5.235,.54],[0,5.235,.54],[0,6.19,.54]],
   'stair':[[-3.25,10.97,0],[-L-T*.61,10.97,0],[L+T*.39,10.97,Z],[3.25,10.97,Z]],
   'clerks':[[3.25,10.97,Z],[3.25,-10.91,Z],[-3.25,-10.91,Z],[-3.25,1.6,Z]],
   'judges':[[3.25,8.26,Z],[0,8.26,Z]]}
 return {'carrier':[[0,-1.976,0],[0,1.48,0],[-1.754,1.48,0]],'copy':[[0,-1.45,0],[3.12,-1.45,0]],'stacks':[[0,1.44,0],[3.14,1.44,0]]}

def views(r):
 return r['views']

def hand_plan(r):
 # A left or right rising rear stair moves the chamber entrance and staff
 # route with it. The exterior wall schedule retains its surveyed orientation.
 if r['side']==1:return r
 from copy import deepcopy
 v=deepcopy(r)
 if len(v['walls'])!=2:raise ValueError('the archive has no chamber stair')
 for p in [*v['checks'].values(),*v['objects'].values()]:p[0]*=-1
 for eye,aim,lens in v['views'].values():eye[0]*=-1;aim[0]*=-1
 return v
def entries(plan):
 for k,v in plan.items():
  if isinstance(v,dict) and 'shell' in v:yield k,hand_plan(v)

def register(lib,spec=PLAN):
 lib.update(TribunalArc=arcade,TribunalPier=pier,TribunalRoof=ceiling,TribunalRail=guard,TribunalPendant=pendant,TribunalLamp=bronze_bowl)
 for m in 'SDW':lib['Tribunal'+m]=partial(bay,kind=m)
 for k,r in entries(spec):lib[r['shell']]=partial(floor,r=r)

def rooms(spec=PLAN):
 result={}
 for name,r in entries(spec):
  d,h=dimensions(r);parts,lights=layout(r)
  line=routes(name)
  if r['side']==-1:
   for stations in line.values():
    for p in stations:p[0]*=-1
  result[name]=dict(exterior=name,shell=r['shell'],door='Leaf',transform=[0,-d+.103,0,pi],arrival=[0,-d+1.224,.04,0],views=views(r),parts=parts,checks=r['checks'],lights=lights,exposure=-.147,objects=r['objects'],routes=line,surveyCentre=r['centre'],surveyYaw=r['yaw'])
 return result

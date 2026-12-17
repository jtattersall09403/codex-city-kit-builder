"""Moored, static rivercraft. Local -X is the stem. Datum is regional water level."""
from estuary import binding,plank
from fabric import *
def line(f,p,q,d=.047,drop=.16,n=8,m='cord'):
 p=np.asarray(p);q=np.asarray(q);n=2 if f.lod else n
 def pt(t):return p+(q-p)*t-[0,0,drop*4*t*(1-t)]
 for i in range(n):f.beam(m,pt(i/n),pt((i+1)/n),d,rounds=5)
def rake(t):return .27*abs(t)**4+.91*max(-t,0)**12+.14*max(t,0)**4
def breadth(t):return (1-.949*abs(t)**2.75 if t<0 else 1-.449*t**3)
LIGHTER_DRAFT=1.53
def rise_fraction(z,draft,deck):
 # A full, shallow turn below the cargo floor leaves both sides of
 # the mast walkable. Retain the original waterline and dry sheer.
 if z<0:
  t=max(0.,1+z/draft)
  if draft==LIGHTER_DRAFT:
   full=.635/(deck+.635)
   if t<.70:return full*t**.059
   if t<.95:return full*(.70**.059+(.95**.232-.70**.059)*(t-.70)/.25)
   return full*t**.232
  if draft==.95:
   if t<.45:return draft/(deck+draft)*.642*(t/.45)**.54
   if t<.72:return draft/(deck+draft)*(.642+.078*(t-.45)/.27)
 if draft==LIGHTER_DRAFT:return (z+.635)/(deck+.635)
 return (z+draft)/(deck+draft)
def hull(f,L=17.6,B=4.8,draft=.95,deck=1.39):
 # Each station meets all plank courses, raised wale, deck and bulwark.
 n=12 if f.lod else 24;steps=np.linspace(-1,1,n+1)
 def pt(t,s,z,delta=0):
  u=rise_fraction(z,draft,deck)
  if draft==LIGHTER_DRAFT and z<0 and abs(t)>.78:
   # Fade back to the raised bow and stern beyond the end of the hold.
   original=.635/(deck+.635)*max(0.,1+z/draft)**.232
   u+=(original-u)*min(1.,(abs(t)-.78)/.13)
  width=(.28+.72*max(0,sin(min(1,u*1.23)*pi/2))**.72)*breadth(t)
  return [t*L*.5*(.861+.139*min(1,u)),s*(B*.5*width+delta),z+rake(t)*max(0,u)**1.43]
 for s in [-1,1]:
  # wet garboard strokes up through pitch-dark topsides
  for a,b in zip(steps,steps[1:]):
   low=-draft
   for j,z in enumerate(np.linspace(-draft,deck,5 if f.lod else 11)[1:]):
    p,q,r,t=pt(a,s,low),pt(a,s,z,.028),pt(b,s,z,.028),pt(b,s,low)
    uv=[(v[2]/1.93,(v[0]+abs(v[1])*.166)/1.93) for v in [p,q,r,t][::s]]
    f.face('drift' if j%4 else 'oak',[p,q,r,t][::s],uv=uv)
    if not f.lod and j>3:
     pos=np.array(q)*.82+np.array(r)*.18
     f.beam('iron',pos,pos+[0,.037*s,0],.032,rounds=5)
    f.face('oak',[q,pt(a,s,z),pt(b,s,z),r][::s])
    low=z
   for z,w,m in [(deck-.344,.097,'oak')]+([] if (s==1 and a>=-.17 and b<=.17) else [(deck+.103,.121,'cedar')]):
    f.beam(m,pt(a,s,z,.04),pt(b,s,z,.04),w,w,.007)
   if not (s==1 and a>=-.17 and b<=.17):
    for z,y,m in [(deck-.29,deck+.059,'madder'),(deck+.07,deck+.267,'drift')]:
     f.face(m,[pt(a,s,z,.048),pt(a,s,y,.048),pt(b,s,y,.048),pt(b,s,z,.048)][::s])
     f.face(m,[pt(a,s,z,-.036),pt(a,s,y,-.036),pt(b,s,y,-.036),pt(b,s,z,-.036)][::-s])
    f.beam('cedar',pt(a,s,deck+.275),pt(b,s,deck+.275),.117,.124,.008)
   if f.lod:continue
   if int(round((a+1)*12))%3==0:
    f.beam('bronze',pt(a,s,deck-.508,.073),pt(a,s,deck+.093,.079),.073,.055,.006)
   if not(s==1 and a>=-.17 and b<=.17):
    for j in range(9):
     def scroll(h):return pt(a+(b-a)*h/9,s,deck-.128+.092*sin(h*tau/9),.068)
     f.beam('bronze',scroll(j),scroll(j+1),.029)
  for t in [-.766,-.623,-.487,.36,.55,.757]:
   p=pt(t,s,deck,-.199)
   f.turn('drift',p[0],p[1],[(p[2]-.047,.106),(p[2]+.488,.099),(p[2]+.514,.134)],8)
   binding(f,*p[:2],p[2]+.221,.114)
 for a,b in zip(steps,steps[1:]):
  f.face('oak',[pt(a,-1,-draft),pt(a,1,-draft),pt(b,1,-draft),pt(b,-1,-draft)])
  y=min(breadth(a),breadth(b))*B
  x=(a+b)*L/4
  f.hit(x,0,(deck-draft)*.5+rake((a+b)/2),L/n+.006,y,deck+draft-.024)
  # longitudinal deck planks and pegged edges
  count=4 if f.lod else 18
  def deckp(t,j,k):
   q=pt(t,1,deck)
   return (q[0],q[1]*(2*j/count-1)+k,q[2])
  for j in range(count):
   f.face('drift',[deckp(a,j,.002),deckp(b,j,.002),deckp(b,j+1,-.002),deckp(a,j+1,-.002)],(0,j*.271))
  f.face('oak',[(p[0],p[1],p[2]-.028) for p in [pt(a,-1,deck),pt(b,-1,deck),pt(b,1,deck),pt(a,1,deck)]])
 for t in [-1,1]:
  for z,w in zip(np.linspace(-draft,deck,11),np.linspace(-draft,deck,11)[1:]):
   f.face('drift',[pt(t,-1,z),pt(t,1,z),pt(t,1,w),pt(t,-1,w)][::t])
  for z in [deck-.33,deck+.074]:f.beam('cedar',pt(t,-1,z),pt(t,1,z),.119)
 f.beam('oak',(-L*.454,0,-draft*.88),(-L*.514,0,deck+1.966),.274,.326,.018)
 # scrolled stem, rubbed gilt backing and strakes
 for s in [-1,1]:
  f.slab('madder',[(-L*.504,deck+1.964),(-L*.463,deck+.456),(-L*.416,deck+.224)],s*.103,.131)
  for i in range(20):
   def spiral(i):
    a=i*.456
    return (-L*.515+.32*cos(a)*(1-.94*i/20),s*.185,deck+1.909+.32*sin(a)*(1-.94*i/20))
   f.beam('bronze',spiral(i),spiral(i+1),.079,.076)
 f.beam('drift',(-L*.514,-.159,deck+1.911),(-L*.514,.159,deck+1.911),.599,rounds=16)
 f.slab('drift',[(L*.472,-.87),(L*.524,-.941),(L*.513,deck+.399),(L*.484,deck+.414)],0,.175)
 f.socket('mast',-1.527,0,deck)
 f.socket('cabin',3.671,0,deck)
 f.socket('boarding',0,B/2,deck)
def deckhouse(f):
 # front at y=0, facing -Y. 1.5 × 2.29 m.
 B=f.box
 for s in (-1,1):
  B('drift',s*1.146,0,1.108,.787,.178,2.381,.014,True)
  B('oak',s*.841,-.101,1.163,.188,.213,2.335,.012)
  B('madder',s*1.212,-.119,1.181,.469,.077,1.889,.017)
  for h in [.479,1.553]:
   f.slab('bronze',[(s*1.213+.137*cos(a),h+.297*sin(a)) for a in np.linspace(0,tau,13)[:-1]],-.176,.052)
   f.slab('madder',[(s*1.213+.109*cos(a),h+.239*sin(a)) for a in np.linspace(0,tau,13)[:-1]],-.208,.016)
   B('bronze',1.213*s,-.212,h,.037,.022,.255,.004)
  for j in range(3):
   y=.64+j*1.19
   B('drift',s*1.437,y,1.066,.199,1.191,2.536,.013,True)
   B('glaze',s*1.552,y,1.383,.054,.774,1.024)
   with f.at(1.57*s,y,0,s*pi/2):
    B('cedar',0,-.015,.801,1.05,.171,.123,.014)
    for x in [-.428,.428]:B('cedar',x,0,1.35,.103,.148,1.113,.009)
    for i in range(5):B('bronze',(i-2)*.154,-.039,1.361,.022,.044,1.025)
    f.arch('cedar',0,0,1.876,.389,.101,.189,9,.231)
   for z in [.396,2.251]:B('bronze',s*1.557,y,z,.092,1.192,.067,.008)
   B('oak',s*1.524,y-.555,1.152,.143,.134,2.578,.011)
 B('drift',0,3.567,1.073,3.06,.168,2.565,.01,True)
 B('cedar',0,0,2.368,3.107,.247,.156,.009,True)
 for y in [-.021,3.569]:
  f.slab('madder',[(1.563*cos(a),2.381+.715*sin(a)) for a in np.linspace(0,pi,15)],y,.196)
  f.arch('cedar',0,y,2.351,1.53,.135,.368,21,.725)
 for i in range(18):
  a,b=i*pi/18,(i+1)*pi/18
  p,q=[(1.64*cos(t),2.36+.827*sin(t)) for t in (a,b)]
  f.slab('drift',[p,q,(q[0],q[1]-.107),(p[0],p[1]-.107)],1.743,4.052)
  for y in [-.207,.76,1.765,2.77,3.702]:
   f.beam('bronze',(p[0],y,p[1]+.014),(q[0],y,q[1]+.014),.047,.049)
 for i in range(12):
  a=i*pi/6;f.beam('bronze',(.091*cos(a),-.16,2.736+.091*sin(a)),(.251*cos(a),-.16,2.736+.251*sin(a)),.048)
 f.socket('load',0,-.036,0)
def sail(f):
 f.turn('oak',0,0,[(0,.204),(.54,.198),(6.67,.142),(8.41,.115),(8.562,.05)],14)
 f.hit(0,0,4,.356,.356,8)
 for z,r in [(.318,.226),(1.824,.211),(5.697,.177),(7.687,.151),(8.386,.162)]:f.turn('bronze',0,0,[(z,r),(z+.139,r)],12)
 f.beam('drift',(-.135,-4.532,6.684),(-.135,4.532,6.684),.206,rounds=10)
 for i in range(11):
  y=(i-5.5)*.766
  rings=[]
  for j in range(7):
   u=j/6;r=.136+.064*sin(pi*u);z=6.585-.186*sin(pi*u)**.74
   rings.append([(-.147+r*cos(a),y+.766*u,z-r*sin(a)) for a in np.arange(8)*tau/8])
  f.loft('plaster',rings,(0,i*.14))
  f.beam('cord',(-.147,y,6.603),(-.147,y+.048,6.603),.421,rounds=10)
 for s in [-1,1]:
  line(f,(0,0,8.216),(-.14,4.441*s,6.691),.047,.122)
  line(f,(0,0,7.914),(-5.66,1.041*s,.43),.038,.131)
  line(f,(0,0,7.943),(5.409,1.626*s,2.349),.039,.082)
  for k in range(4):
   x=.256*k-.614
   line(f,(.16*x,0,7.086),(x,s*2.128,.033),.043,.038)
   f.beam('cedar',(x,s*1.902,.7),(x,s*2.02,.7),.224,rounds=9)
   f.beam('bronze',(x,s*1.887,.7),(x,s*2.052,.7),.071,rounds=7)
  for z in np.arange(1.046,6.48,.304):
   t=(7.086-z)/7.06
   f.beam('cord',(-.642*(.148+.852*t),2.131*s*t,z),(.184*(.148+.852*t),2.131*s*t,z),.031)
  for j in range(5):f.turn('oak',-1.27+j*.17,s*2.094,[(.121,.044),(.582,.044),(.62,.062)],7)
  f.box('drift',-.929,s*2.087,.314,1.048,.114,.126,.014)
def hatch(f):
 f.box('drift',0,0,.039,2.326,1.949,.166,.016,True)
 for i in range(12):f.box('oak' if i==8 else 'drift',(i-5.5)*.191,0,.142,.187,1.924,.091,.009)
 for s in [-1,1]:
  f.box('iron',0,s*.648,.193,2.284,.092,.047,.006)
  for j in range(8):f.turn('bronze',(j-3.5)*.294,s*.648,[(.206,.022),(.231,.019)],6)
  f.box('iron',s*1.143,0,.145,.082,1.982,.101,.007)
 from fittings import hoop
 for s in [-1,1]:
  f.beam('iron',(1.138,.648*s-.23,.21),(1.138,.648*s+.23,.21),.114,rounds=8)
  f.box('bronze',1.19,.648*s,.137,.169,.266,.075,.008)
 f.box('iron',-.869,0,.219,.208,.286,.053,.009)
 for s in [-1,1]:f.turn('bronze',-.869,.1*s,[(.228,.024),(.26,.027)],6)
 with f.at(-.86,0,.272,axes=np.array([[1,0,0],[0,0,-1],[0,1,0]])):hoop(f,-.086,0,0,.115,.033)
 f.socket('trap',0,0,.222)
def gang(f):
 for i in range(14):
  z=.379*(13-i)/13
  plank(f,(i+.5)*.197,1.532,.197,z)
  f.hit(0,(i+.5)*.197,z-.056,1.532,.198,.112)
 for s in [-1,1]:
  f.beam('oak',(s*.566,0,.216),(s*.566,2.765,-.161),.154,.181,.011)
  for y,z in [(.104,.368),(2.614,.019)]:f.box('drift',s*.724,y,z+.32,.117,.127,1.115,.007)
  line(f,(s*.724,.104,1.164),(s*.724,2.614,.818),.056,.118)
def painter(f):
 line(f,(0,0,0),(4,0,-.713),.067,.396,18)

def register_parts(lib):
 lib.update(Lighter=lambda f:hull(f,12.89,3.66,LIGHTER_DRAFT,.917),BoardStrip=boardstrip,Coaster=hull,Cabin=deckhouse,Rig=sail,Hatch=hatch,Gangway=gang,Painter=painter)
def launch(lib,put,at):
 register_parts(lib)
 # aft and forward bollards connect to actual outer pier piles
 moored=[]
 def ties(name,pts):
  for p,q in pts:
   if p[2]<q[2]:p,q=q,p
   x,y,z=p;a=atan2(q[1]-y,q[0]-x);length=math.dist(q[:2],p[:2])
   put('Painter',x,y,z,a,name,length/4,1,(z-q[2])/.713)
 def trader(x,y,name):
  A=at(x,y,0,name,0)
  A('Coaster');A('Cabin',3.671,0,1.39,-pi/2);A('Leaf',3.635,0,1.39,-pi/2);A('Rig',-1.527,0,1.39);A('Hatch',1.417,-.964,1.397)
  A('Gangway',0,2.213,1.02,0,1,.815)
  moored.append(dict(name=name,type='coaster',centre=[x,y,0],length=17.6,beam=4.8,draft=.95,door=[x+3.635,y,1.39,-pi/2],boarding=[x,y+2.1,1.39]))
  ties(name,[((x+8.8*t,y+(2.4*breadth(t)-.199),1.39+rake(t)+.245),(X,-2.039,1.234)) for t,X in [(-.766,-108.487),(.55,-93.82)]])
 trader(-99.32,-6.512,'Soulrest coaster')
 x,y=-100.653,-20.943
 name='Salt lighter'
 A=at(x,y,0,name,0);A('Lighter');A('Rig',-1.506,0,.917,0,.74,.74,.74);A('Hatch',1.93,0,.923);A('BoardStrip',0,1.625,.935,0,1,.511)
 ties(name,[((x+6.445*t,y+(1.83*breadth(t)-.199),.917+rake(t)+.338),(X,-18.532,1.175)) for t,X in [(-.623,-102.822),(.757,-94.154)]])
 moored.append(dict(name=name,type='lighter',centre=[x,y,0],length=12.89,beam=3.66,draft=LIGHTER_DRAFT,boarding=[x,y+1.487,.917]))
 from marshboats import install
 install(lib,put,at,moored,ties)
 Path('survey/fleet.json').write_text(json.dumps(moored,indent=1))
def boardstrip(f):
 for i in range(8):
  z=.109*i/7
  plank(f,(i+.5)*.195,1.546,.195,z)
  f.hit(0,(i+.5)*.195,z-.059,1.54,.197,.119)
 for s in (-1,1):f.beam('oak',(s*.582,0,-.153),(s*.582,1.58,-.044),.127,.131,.009)

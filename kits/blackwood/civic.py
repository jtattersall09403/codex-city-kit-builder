from streets import *
def medallion(f,r=.61):
 for y,rad,m in [(0,r,'freestone'),(-.071,r*.893,'patina'),(-.135,r*.731,'basalt')]:
  f.beam(m,(0,y+.07,0),(0,y-.08,0),2*rad,rounds=20)
 for i in range(12):
  a=tau*i/12
  f.beam('ivory',(.102*cos(a),-.226,.102*sin(a)),(.65*r*cos(a),-.228,.65*r*sin(a)),.079,.067,.011)
 f.beam('bronze',(0,-.209,0),(0,-.3,0),.262,rounds=10)
def bifora(f):
 B=f.box
 B('ochre',0,.19,1.7,3.2,.38,3.4,hit=True)
 for x in (-.567,.567):
  f.slab('glaze',[(x-.467,.52),(x+.467,.52)]+[(x+.467*cos(t*pi/10),2.19+.556*sin(t*pi/10)) for t in range(11)],-.012,.063)
  f.arch('patina',x,-.114,2.19,.478,.142,.218,11,.566)
  f.arch('freestone',x,-.13,2.19,.619,.069,.202,11,.717)
  for j in [-1,0,1]:
   B('iron',x+j*.232,-.079,1.528,.026,.048,1.97)
  for j in range(4):B('iron',x,-.082,.875+.422*j,.902,.036,.026)
 for i in [-1,0,1]:
  x=i*1.12
  f.turn('freestone',x,-.126,[(.47,.154),(.625,.147),(.672,.094),(1.97,.079),(2.01,.115),(2.06,.1),(2.156,.142)],9)
  B('ivory',x,-.131,2.178,.302,.312,.089,.009)
 for z,w,d,h in [(.224,3.199,.277,.427),(.482,2.859,.413,.141),(3.25,3.199,.406,.178),(3.37,3.2,.461,.06)]:B('patina',0,-.063,z,w,d,h,.017)
def civilarch(f):
 with f.at(-1.6,0,0):order(f,2.214,'freestone')
 for r,t,y,d,m in [(1.29,.244,0,.635,'patina'),(1.294,.061,-.293,.161,'ivory'),(1.508,.066,-.326,.154,'freestone')]:
  f.arch(m,0,y,2.121,r,t,d,15,rise=r*.674)
 # spandrel
 for i in range(15):
  p,q=pi*i/15,pi*(i+1)/15
  f.slab('ochre',[(1.42*cos(p),2.151+.94*sin(p)),(1.42*cos(p),3.322),(1.42*cos(q),3.322),(1.42*cos(q),2.151+.94*sin(q))],0,.512)
 for s in (-1,1):
  f.box('ochre',1.503*s,0,2.711,.196,.511,1.21)
  f.beam('patina',(1.16*s,-.238,2.951),(1.16*s,-.319,2.951),.36,rounds=12)
  f.beam('freestone',(1.16*s,-.318,2.951),(1.16*s,-.331,2.951),.265,rounds=12)
 f.box('patina',0,0,3.308,3.2,.766,.184,.013)
 f.box('ivory',0,-.308,3.089,.194,.288,.362,.016)
def pediment(f):
 B=f.box
 f.slab('brick',[(-4.8,0),(4.8,0),(0,3.293)],.088,.46)
 with f.at(0,-.23,1.172):medallion(f,.812)
 for s in [-1,1]:
  for z,m,w,d in [(.035,'patina',.297,.612),(.24,'freestone',.125,.743),(.406,'clay',.232,.818)]:
   f.beam(m,(s*5.19,-.164,z-.32),(0,-.164,z+3.244),w,d,.023)
  for i in range(17):
   f.box('patina',s*(.18+i*.276),-.253,2.939-i*.19,.166,.276,.213,.009)
 B('freestone',0,-.095,.023,9.778,.605,.174,.014)
def gable(f):
 for sign in [-1,1]:
  with f.at(a=sign*pi/2):
   length=hypot(5.226,3.592);v=5.226/length;u=3.592/length
   with f.at(0,-5.226,-.211,axes=np.array([[1,0,0],[0,v,-u],[0,u,v]])):
    f.box('clay',0,length/2,0,10.579,length,.211)
    if not f.lod:
     for j in range(44):
      x=(j-21.5)*.239
      f.beam('clay',(x,0,.115),(x,length,.115),.103,rounds=6)
     for j in range(20):f.box('clay',0,j*.316,.121,10.477,.031,.039)
 f.beam('clay',(0,-5.31,3.37),(0,5.262,3.37),.39,rounds=10)
 for s in [-1,1]:
  with f.at(0,s*4.8,0,0 if s<0 else pi):pediment(f)
def dormer(f):
 f.box('plaster',0,.793,.717,1.362,1.672,1.512,.014)
 f.box('quarry',0,-.072,.822,.837,.112,1.036)
 for x in (-.473,0,.473):f.box('cedar',x,-.134,.808,.084,.138,1.08,.006)
 for z in [.293,.811,1.32]:f.box('oak',0,-.144,z,1.141,.197,.093,.009)
 f.slab('patina',[(-.669,1.45),(.669,1.45),(0,2.039)],.778,1.721)
 for s in [-1,1]:
  f.beam('clay',(s*.84,.908,1.402),(0,.908,2.097),.164,2.503,.011)
  f.beam('oak',(s*.84,-.364,1.371),(0,-.364,2.073),.123,.153,.011)
def cornice(f):
 for i in range(9):f.box('freestone',(i-4)*.353,-.284,-.151,.168,.367,.295,.016)
 f.box('patina',0,-.141,.017,3.2,.765,.203,.014)
 f.box('ivory',0,-.136,.177,3.2,.827,.129,.012)
def stair(f):
 for j in range(6):
  f.box('freestone',0,(j-2.5)*.36,.09+j*.18,3.2,.362,.181,.016,True)
  f.box('patina',0,(j-2.5)*.36-.168,.131+j*.18,3.2,.083,.072,.009)
def compass(f):
 # inset tessellated sun. Radial bands have small gaps exposing the substrate.
 f.turn('basalt',0,0,[(-.044,4.762),(.006,4.762)],64)
 def tile(a,b,r,R,m,z):
  f.face(m,[(rad*cos(t),rad*sin(t),z) for rad,t in [(r,a),(R,a),(R,b),(r,b)]])
 for r,R,count,m in [(.026,.55,16,'ochre'),(.56,.702,32,'ivory'),(.711,3.57,96,'patina'),(3.58,3.69,96,'ivory'),(3.713,3.806,96,'basalt'),(3.82,4.41,112,'patina'),(4.43,4.534,112,'ochre'),(4.546,4.746,128,'ivory')]:
  for i in range(count):tile(i*tau/count+.0006,(i+1)*tau/count-.0006,r,R,('basalt' if i%2 and R==4.41 else m),.009)
 for j in range(16):
  a=j*tau/16
  for s in [-1,1]:
   f.face('basalt' if s>0 else 'ochre',[(r*cos(t),r*sin(t),.012) for r,t in [(.713,a),(1.426,a+s*.181),(3.547,a)]][::-s])
def knee(f):
 f.box('patina',0,-.921,-.14,.387,1.966,.294,.019)
 f.box('freestone',0,-.094,-.962,.362,.553,1.44,.024)
 q=[(0,0),(-1.86,0)]+[(-1.857+1.691*sin(t),-1.693+1.456*cos(t)) for t in np.linspace(0,pi/2,14)]+[(0,-1.706)]
 with f.at(a=pi/2):
  for i in range(2,len(q)-1):
   a,b=q[i],q[i+1];f.slab('patina',[a,(a[0],0),(b[0],0),b][::-1],0,.297)
  for a,b in zip(q[2:-2],q[3:-1]):f.beam('freestone',(a[0],0,a[1]),(b[0],0,b[1]),.109,.344,.01)
def register_parts(lib):
 lib['Knee']=knee
 lib.update(Frieze=frieze,Border=border,Repair=repair,Ivy=planted,Paired=bifora,Colonnade=civilarch,Gable=gable,Dormer=dormer,Cornice=cornice,Stair=stair,Compass=compass)
def palace(lib,put,at,house,reserve,box):
 register_parts(lib)
 A=at(-7,0,0,'Governor',11.3)
 house('Governor',-7,18,0,11,3,2,'ochre','ochre',12.38,True,False)
 for s in [-1,1]:
  x=12.8*s
  house('Governor wing '+str(s),-7+x,8.4,0,3,3,2,'ochre','ochre',12.38,False,False)
  for j in [-1,1]:
   A('Standard',x+3*j,3.059,8.685,0,.794,1,.885)
   if j==-1:A('Paired',x,3.583,1.08,0,1,1,1.2)
   A('Order',x+4.32*j,3.436,1.082,0,1.051,1,2.4)
   A('Creeper',x+3.56*j,3.048,9.278,0,.932,1,.957)
  A('Apron',x,2.63,5.16,0,1,.682,1.77)
  A('Rail',x,1.642,5.19)
  for offset in (-1.19,1.19):
   A('Knee',x+offset,3.558,4.892)
  for i in [-1,1]:A('Rail',x+1.54*i,2.621,5.18,pi/2,.615,1,1)
  A('Chimney',s*9.74,17.98,12.11,0,1.41,1.41,1.24)
  A('Chimney',s*13.124,10.876,11.57,0,1.19,1.19,1.33)
  A('Repair',x-3.881,3.569,1.445)
  A('Ivy',x+2.711,3.11,9.21,0,.721,1,.795)
  for y in (6.02,9.51):A('Creeper',s*7.856,y,9.22,pi/2*s,.73,1,.84)
 for j in range(5):
  x=(j-2)*3.2
  for level in range(2):
   A('Colonnade',x,10,1.08+level*4.08,0,1,1,1.2)
   A('Apron',x,11.6,1.08+(level+1)*4.08,0,1,1,1.57)
  A('Rail',x,10.029,5.149);A('Cornice',x,10,9.194)
  A('Plinth',x,11.6,1.08)
  if j in [0,2,4]:A('Dormer',x*.84,12.917,9.39)
  if j in [0,1,3,4]:A('Rail',x,10.024,1.08)
  A('Ivy',x+1.58,9.609,9.248,0,1.077,.92,1.076 if j%2 else .653)
  if j%2:A('Ivy',x-1.58,9.662,5.163,0,1.18,1,.857)
 for z in [1.08,5.16]:A('Order',8,10,z,0,1,1,.774)
 A('Stair',0,8.916,0,0,1.28,1,1)
 A('Compass',0,1.27,.033,0,1.319,1.319,1)
 for j in range(11):
  for k in range(7):A('Border' if j in (0,1,9,10) or k==6 else 'Apron',(j-5)*3.2,8.4-3.2*k,0)
  if j not in (5,9):
   A('Rail',(j-5)*3.2,-10.887,.124)
   A('Frieze',(j-5)*3.2,-10.887,.005)
   if j%3!=0:A('Ivy',(j-5)*3.2-.89,-11.401,1.163,0,.796,1,1.433)
  if j%3==1:A('Creeper',(j-5)*3.2,-11.186,1.022,0,.938,1,.607)
 reserve(box(-25,-12,11,10),11.3)

def frieze(f):
 B=f.box
 B('oldstone',0,0,-.613,3.2,.69,1.226,.009,True)
 B('patina',0,0,.076,3.2,.821,.167,.019)
 for i in range(2):
  x=(i-.5)*1.566
  B('patina',x,-.093,-.254,1.541,.654,.333,.018)
  if i==0:continue
 for z,h,w in [(.126,.275,.614),(.589,.78,.443),(1.038,.136,.572),(1.157,.148,.662),(1.261,.082,.521)]:
  B('patina',-1.547,0,z,w,w,h,.013)
def border(f):
 f.box('patina',0,0,-.13,3.2,3.2,.251,.012,True)
 for y in [-1.54,1.54]:
  f.box('basalt',0,y,-.017,3.199,.115,.061,.008)
 for x in [-1.541,1.541]:
  f.box('basalt',x,0,-.017,.114,2.965,.061,.008)
 for i in range(16):
  for s in [-1,1]:
   f.box('ochre',s*1.433,(i-7.5)*.176,.001,.083,.17,.022)
   f.box('ochre',(i-7.5)*.176,s*1.433,.001,.17,.083,.022)
def repair(f):
 for i in range(11):
  for j in range(max(0,8-round(i*.63)+f.r.randint(-1,1))):
   x=.13+(.16 if i%2 else 0)+j*.269;z=.096+i*.139
   f.box('brick',x,-.006,z,.262,.084,.133,.009)
def planted(f):
 # larger dark ivy canopy and pendant leaves at the wet edge of stone
 if f.lod:return
 for i in range(18):
  x=f.r.uniform(-1.37,1.37);p=x,.181,0
  length=round(12*abs(cos(x*1.69)))+f.r.randint(3,8)
  for j in range(length):
   q=x+.148*sin(j*.42+i),-.067-f.r.uniform(.001,.117),-.076*j
   f.beam('moss',p,q,.016,rounds=0)
   with f.at(*q,a=f.r.uniform(-.81,.81)):
    s=f.r.choice([-1,1]);r=f.r.uniform(.059,.143)
    outline=[(0,0,0),(.78,-.58,.23),(1.326,-.626,-.452),(1.073,-.644,-.51),(1.356,-.515,-1.475),(.346,-.626,-1.047),(-.071,-.641,-1.114),(-.217,-.437,-.471)]
    m=f.r.choice(['leaf','moss','moss'])
    for k in range(1,7):
     tri=[(s*u*r,v*r,w*r) for u,v,w in [outline[0],outline[k],outline[k+1]]]
     f.face(m,tri);f.face(m,tri[::-1])
   p=q

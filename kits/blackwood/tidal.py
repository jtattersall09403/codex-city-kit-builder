"""Imperial harbour joinery. Local metres, deck datum zero, wet face towards -Y."""
from fabric import *
from footway import flag


def _riser_stations(run):
 # Retain both end returns, drawing the entire wear field before thinning.
 # Each candidate chord must stay within 1.6 mm at all five rings,
 # including the lip, the shoulder of the spall and the buried bed.
 def close(i,j):
  for k in range(i+1,j):
   t=(k-i)/(j-i)
   for p,v,q in zip(run[i],run[k],run[j]):
    if math.dist(v,tuple(a+(b-a)*t for a,b in zip(p,q)))>.0016:return False
  return True
 yield run[0]
 i=1
 while i<len(run):
  yield run[i]
  j=min(i+4,len(run)-1)
  while j>i+1 and not close(i,j):j-=1
  i=max(j,i+1)


def riser(f,m,x,y,z,w,d,h,rng,*,field=False):
 # Carry a snapped arris across both cheeks and the wearing face. The same
 # loss appears in the side profile and nosing, leaving the bed intact.
 if f.lod:
  f.box(m,x,y,z-h*.5,w,d,h)
  return
 a=w*.5;b=d*.5
 ends=[(-a,-b),(a,-b),(a,b),(-a,b)]
 edge=[];phase=rng.random()*tau;shift=(rng.random(),rng.random())
 for j,(p,q) in enumerate(zip(ends,ends[1:]+ends[:1])):
  l=math.dist(p,q);n=ceil(l/(.33 if f.lean else .038))
  cut=l*rng.uniform(.13,.88)
  size=rng.uniform(.023,.056) if j==0 or rng.random()<.27 else .009
  run=[]
  for i in range(n):
   s=l*i/n;u=p[0]+(q[0]-p[0])*i/n;v=p[1]+(q[1]-p[1])*i/n
   loss=max(0.,size-abs(s-cut)*.68)+.026*(max(0,1-min(s,l-s)/.073))**2
   loss*=rng.uniform(.73,1.14)
   tip=.003*sin(phase+13*u+6*v)+rng.uniform(-.001,.001)
   def pt(trim,drop):
    return (x+u*(1-trim/a),y+v*(1-trim/b),z-drop+tip)
   run.append([pt(.004,h),pt(.001,.051+.87*loss),pt(.004+.24*loss,.017+.57*loss),
                pt(.012+.71*loss,.005+.213*loss),pt(.023+loss,.001)])
  if f.lean:run=[[p[0],p[1],p[4]] for p in run]
  edge.extend(_riser_stations(run) if field and f.profile=='game' else run)
 for i,line in enumerate(edge):
  prev=edge[i-1]
  for j in range(len(line)-1):f.face(m,[prev[j],line[j],line[j+1],prev[j+1]],shift)
  tri=[prev[-1],line[-1],(x,y,z-.005)]
  f.face(m,tri,shift,uv=[v[:2] for v in tri])
  if not f.lean:f.face(m,[line[0],prev[0],(x,y,z-h)],shift)


def colony(f,x,y,z,size,r):
 # A group of sessile shells. Bed the foot just inside the surface and
 # leave a dark opening inside each broken crown.
 for i in range(r.randint(3,7)):
  t=size*r.uniform(.44,1.083)
  u=x+r.uniform(-size*1.7,size*1.7);v=z+r.uniform(-size,size)
  phase=r.random()*tau
  rim=[(cos(k*tau/5+phase),sin(k*tau/5+phase)) for k in range(5)]
  rings=[[(u+a*t*scale,y-d,v+b*t*scale) for a,b in rim] for d,scale in [(-.015,.84),(.321*t,1.),(.91*t,.59)]]
  m=r.choice(['worn','patina','basalt','patina'])
  if f.lean:
   if i<3:f.loft(m,[rings[0],rings[2]],cap=False,wrap=False);f.face('basalt',rings[2])
   continue
  f.loft(m,rings,cap=False)
  f.face('basalt',rings[-1])


def tide(f,x,y,level,width,rng,height=.58):
 # Salt-grown stone around the water plane. Stain to the spring tide
 # with dark, wet aggregate. Shells collect in small overlapping groups.
 if f.lod:return
 phase=rng.uniform(0,tau);n=ceil(width/(.13 if f.lean else .022))
 last=None
 for i in range(n+1):
  t=i/n;u=x+width*(t-.5)
  a=height*(.419+.066*sin(phase+8*t)+.024*cos(19*t+phase)+.042*rng.random())
  z=level+a
  retreat=max(0,1-min(t,1-t)*width/.05)*.039
  y0=y+retreat
  lean=rng.uniform(.012,.019)
  line=[(u,y0+.021,level-.327),(u,y0-.015,level-.051),(u,y0-lean,z-.087),(u,y0-.008,z-.037),(u,y0+.011,z)]
  if f.lean:line=[line[0],line[2],line[4]]
  if last:
   for j in range(len(line)-1):
    # Use continuous frontage coordinates through the irregular arris.
    facet=[last[j],line[j],line[j+1],last[j+1]]
    f.face('wet',facet,uv=[(u,v) for u,_,v in facet])
  if .09<t<.91 and rng.random()<.174:
   colony(f,u,y0-.013,rng.uniform(level-.019,z-.042),rng.uniform(.009,.029),rng)
  last=line


def plate(f,x,y,z,w,d,sides):
 # Hot-bent iron around the exposed face. Return the rivets into the stone.
 if f.lod:return
 f.box('iron',x,y+d*.5,z,w,d,.026,.006)
 f.box('iron',x,y,z-.114,w,.035,.251,.006)
 for s in sides:
  for v in (.055,d-.046):
   f.turn('iron',x+s*w*.253,y+v,[(z+.007,.021),(z+.025,.018)],6)
  f.beam('bronze',(x+s*w*.253,y-.012,z-.157),(x+s*w*.253,y-.042,z-.157),.044,rounds=7)


def bank(f,freeboard=2.61):
 # All legacy bearing and fitting positions stay fixed, including the
 # complete 4.8 m bearing in the bays immediately above the stairs.
 B=f.box;r=random.Random('wet apron/'+f.key)
 B('splash',0,0,-2.86,4.8,6.8,5.371,hit=True)
 B('shadow' if f.lean else 'basalt',0,0,-.118,4.8,6.8,.181)
 f.hit(0,0,-.09,4.801,6.8,.18)
 # A slight depression under cart wheels, then a fall to the drain.
 cuts=[-2.981,-2.497,-1.913,-1.391,-.852,-.281,.266,.768,1.223]
 for j,(v,b) in enumerate(zip(cuts,cuts[1:])):
  n=[7,8,6,8,7,6,8,7][j]
  split=[-2.4]+[-2.4+4.8*i/n+r.uniform(-.094,.094) for i in range(1,n)]+[2.4]
  for i,(l,u) in enumerate(zip(split,split[1:])):
   y=(b+v)*.5
   track=.86 if -.99<y<.63 else .44
   top=r.uniform(-.001,.008)-.005*max(0,y)
   with f.at((u+l)*.5,y,top):
    m='wet' if j<3 or r.random()<.66 else r.choice(['worn','patina','worn'])
    flag(f,m,u-l-.006,b-v-.007,track=track,depth=.063,field=True)
 for i in range(7):
  x=(i-3)*4.8/7
  riser(f,'wet' if i%3 else 'worn',x,-3.191,.039+r.uniform(-.003,.003),4.8/7-.005,.417,.26,r,field=True)
  # Drain and shoulder at the arcade. The grate is an independent fitting.
  B('basalt',x,1.467,-.064,4.8/7-.004,.49,.104,.011)
  if not f.lod:
   B('wet',x,1.284,-.031,4.8/7-.005,.122,.067,.012)
   B('wet',x,1.675,-.032,4.8/7-.007,.084,.071,.009)
  riser(f,'worn' if i%3==2 else 'wet',x,1.822,.051,4.8/7-.007,.214,.186,r,field=True)
  B('basalt',x,2.665,-.063,4.8/7-.007,1.471,.158,.015)
 for side in (-1,1):
  x=side*1.933
  # Pier and head run out to the end of the bay: two lengths of quay close on each other.
  B('splash',side*1.9795,-3.435,-2.075,.841,.573,3.854,.023 if not f.lean else 0)
  riser(f,'worn',side*1.968,-3.45,-.035,.866,.66,.322,r,field=True)
  # Keep the face clear for the warp eye, tide staff and fender shoe.
  for u in (-1,1):
   plate(f,x+.297*u,-3.776,-.026,.113,.347,(0,))
  if not f.lod:
   B('wet',x,-3.669,-1.973,.768,.149,1.606,.033)
   tide(f,x,-3.743,-freeboard,.709,r,.939)
   # Hairline deposits follow the sheltered lower bed of the eye.
   for j in range(4):
    colony(f,x+r.uniform(-.312,.302),-3.721,-1.142+r.uniform(-.016,.071),r.uniform(.008,.021),r)
  x=side*1.397
  B('splash',x,-3.453,-2.773,.311,.414,2.674)
  B('worn',x,-3.462,-1.511,.369,.449,.15,.018)
  tide(f,x,-3.661,-freeboard,.314,r)
 f.arch('patina',0,-3.49,-1.45,1.28,.255,.345,15,.866)
 if not f.lod:
  for i in range(6):
   x=(i-2.5)*.406
   tide(f,x,-3.403,-freeboard,.411,r,r.uniform(.323,.747))
  for x in (-.684,.686):plate(f,x,-3.404,.048,.155,.281,(-1,1))


def sleeve(f,x,y,level,radius,rng):
 if f.lod:return
 # Uneven high-water mark around each pile. Each edge dies into timber.
 n=13 if f.lean else 41;phase=rng.uniform(0,tau);rows=[[],[],[],[]]
 for i in range(n):
  a=tau*i/n;top=level+.174+.036*cos(a*3+phase)+rng.uniform(-.041,.049)
  for line,r,z in zip(rows,[radius-.017,radius+.008,radius+rng.uniform(-.002,.013),radius-.019],
                      [level-.337,level-.064,top-.082,top]):
   line.append((x+r*cos(a),y+r*sin(a),z))
 for j,(lo,hi) in enumerate(zip(rows,rows[1:])):
  for i in range(n):
   span=tau*radius/n
   facet=[lo[i-1],lo[i],hi[i],hi[i-1]]
   f.face('wet',facet,uv=[(j*span,p[2]) for j,p in zip((i-1,i,i,i-1),facet)])
 for j in range(7 if f.lean else 17):
  with f.at(x,y,level,rng.random()*tau):
   colony(f,0,-radius-.003,rng.uniform(-.053,.145),rng.uniform(.008,.022),rng)


def landing(f,freeboard=1.01):
 from quaywork import stair_frame
 stair_frame(f)
 r=random.Random('salt stairs/'+f.key)
 for i in range(10):
  # Offset two joints from one step to the next. Leave the rail posts
  # centred in uninterrupted outer blocks, and retain the full tread box.
  y=(i-4.5)*.368;z=.1625+.16*i
  f.hit(0,y,z-.0815,2.97,.372,.163)
  # The three stones bear on a continuous, recessed mortar bed.
  f.box("basalt",0,y,z-.146,2.928,.372,.188,.007)
  cuts=[-1.485,r.uniform(-.861,-.367),r.uniform(.248,.738),1.485]
  for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
   riser(f,'wet' if i<6 or j!=1 else 'worn',(a+b)/2,y,z+r.uniform(-.002,.002),b-a-.007,.367,.196,r)
 for s in (-1,1):
  x=1.376*s
  f.beam('splash',(1.49*s,-1.8,-.133),(1.49*s,1.8,1.42),.284,.772,.017)
  f.beam('worn',(1.552*s,-1.83,.064),(1.552*s,1.83,1.65),.157,.209,.017,True)
  for i in range(3):
   z=.592+.736*i;v=(i-1)*1.691
   f.box('oak',x,v,z,.135,.135,1.121,.012)
   if not f.lod:
    f.box('iron',x,v,z+.451,.162,.163,.087,.006)
    f.beam('bronze',(x-.092,v,z+.451),(x+.092,v,z+.451),.042,rounds=7)
  f.beam('cedar',(x,-1.817,1.088),(x,1.817,2.676),.122,.15,.012)
  sleeve(f,1.381*s,-1.65,-freeboard,.193,r)


def walk(f,freeboard=1.02):
 from estuary import binding
 # Leave both deck ends at the pitch of the original 4 m walk. The two
 # long bearers take the spikes and the short transverse bearer takes the knees.
 f.hit(0,0,-.101,3.201,4.001,.202)
 r=random.Random('barge walk/'+f.key)
 if f.lod:f.box('drift',0,0,-.062,3.18,4,.123)
 else:
  joints=[-2]+[i*.25+r.uniform(-.044,.044) for i in range(-7,8)]+[2]
  for j,(a,b) in enumerate(zip(joints,joints[1:])):
   x=r.uniform(-.029,.029);v=(a+b)*.5;z=r.uniform(-.013,.007)
   w=r.uniform(3.114,3.251)
   with f.at(x,v,z,r.uniform(-.002,.002)):
    f.box('oak' if j in (3,11) else 'drift',0,0,-.059,w,b-a-.012,.118,.009)
   # Each lower rebate passes under the next board by 25 mm. A dark
   # shoulder remains visible through the open upper seam.
   f.box('oak',x,b-.002 if j!=15 else b-.019,z-.084,w-.057,.061 if j!=15 else .039,.049,.003)
   if j==0:f.box('oak',x,a+.018,z-.084,w-.061,.039,.049,.003)
   for s in (-1,1):
    u=s*1.222+r.uniform(-.026,.024)
    for d in (-1,1):
     t=v+d*(b-a)*.223
     f.turn('iron',u,t,[(z-.004,.018),(z+.009,.012)],4) if f.lean else f.turn('iron',u,t,[(z-.016,.016),(z+.005,.017),(z+.01,.012)],6)
    if j%5==1:
     # End checks taper to zero before reaching the bearing spike.
     u=x+s*(w*.5-.017)
     f.face('shadow',[(u,v-.008,z+.002),(u,v+.009,z+.002),(u-.193*s,v-.011,z+.004)][::s])
 for s in (-1,1):
  x=s*1.465
  f.box('drift',s*1.226,0,-.238,.247,4,.294,.011)
  for side in (-1,1):
   f.beam('drift',(x,0,-1.49),(s*1.226,side*1.86,-.347),.176 if side>0 else .164)
  # A broad cap intrudes on the turn onto the pier head. Cut the free
  # pile low. The vessel side keeps a narrow belaying neck above the
  # shoulder to receive the existing ties between 155 and 284 mm.
  if s>0:
   f.turn('drift',x,0,[(-8,.212),(-.43,.168),(.142,.148),(.192,.139)],9)
   binding(f,x,0,.029,.161,3)
  else:
   f.turn('drift',x,0,[(-8,.212),(-.43,.168),(.149,.148),(.175,.141),(.213,.073),
                     (.315,.066),(.321,.082),(.349,.081),(.364,.067)],9)
   binding(f,x,0,.216,.076,2)
   f.socket('bitt',x,0,.245)
  sleeve(f,x,0,-freeboard,.177,r)
  if not f.lod:
   f.box('iron',x+s*.155,0,-.394,.034,.213,.338,.006)
   for z in (-.481,-.307):
    f.beam('iron',(x+s*.192,0,z),(s*1.058,0,z),.052,rounds=8)
    f.beam('iron',(x+s*.17,0,z),(x+s*.184,0,z),.109,rounds=8)
    f.beam('iron',(x+s*.183,0,z),(x+s*.207,0,z),.077,rounds=6)
 f.box('drift',0,0,-.412,3.131,.258,.187,.009)

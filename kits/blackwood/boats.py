"""Moored, static rivercraft. Local -X is the stem. Datum is regional water level."""
from estuary import binding,plank
from fabric import *
def line(f,p,q,d=.047,drop=.16,n=8,m='cord'):
 p=np.asarray(p);q=np.asarray(q);n=2 if f.lod else n
 def pt(t):return p+(q-p)*t-[0,0,drop*4*t*(1-t)]
 for i in range(n):f.beam(m,pt(i/n),pt((i+1)/n),d,rounds=5)
from functools import lru_cache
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
def station(L,B,draft,deck,t,s,z,delta=0):
 u=rise_fraction(z,draft,deck)
 if draft==LIGHTER_DRAFT and z<0 and abs(t)>.78:
  # Fade back to the raised bow and stern beyond the end of the hold.
  original=.635/(deck+.635)*max(0.,1+z/draft)**.232
  u+=(original-u)*min(1.,(abs(t)-.78)/.13)
 width=(.28+.72*max(0,sin(min(1,u*1.23)*pi/2))**.72)*breadth(t)
 return [t*L*.5*(.861+.139*min(1,u)),s*(B*.5*width+delta),z+rake(t)*max(0,u)**1.43]
@lru_cache(None)
def skin(L=17.6,B=4.8,draft=.95,deck=1.39):
 """Half breadth of the built near hull at hull-local x and z.

 The planking is flat between 25 stations and 11 course lines, so the bilge
 lies inside the smooth section. Fit linings to this surface. Zero outside it.
 """
 g=np.array([[station(L,B,draft,deck,t,1,z) for z in np.linspace(-draft,deck,11)] for t in np.linspace(-1,1,25)])
 # A strake quad is not flat. Take the inner of its two diagonal splits.
 q=np.stack([g[:-1,:-1],g[:-1,1:],g[1:,1:],g[1:,:-1]],2).reshape(-1,4,3)
 tri=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]],q[:,[0,1,3]],q[:,[1,2,3]]])
 a=tri[:,0,[0,2]];m=np.stack([tri[:,1,[0,2]]-a,tri[:,2,[0,2]]-a],2);inv=np.linalg.inv(m)
 def at(x,z):
  w=np.einsum('nij,nj->ni',inv,np.array([x,z])-a);hit=(w.min(1)>=-1e-9)&(w.sum(1)<=1+1e-9)
  if not hit.any():return 0.
  y=tri[hit,0,1]+((tri[hit,1:,1]-tri[hit,:1,1])*w[hit]).sum(1)
  return float(y.min())
 return at
def _panel(points,side,u,v):
 # Follow the exact two triangles of a plank after its flare and rake.
 # Reversing the loop on the port side also changes its diagonal.
 a,b,c,d=np.asarray(points)
 if side==1:
  if u<v:p,q,r,w,t=a,b,c,v-u,u
  else:p,q,r,w,t=a,c,d,v,u-v
 elif u+v>1:p,q,r,w,t=d,c,b,u+v-1,1-u
 else:p,q,r,w,t=d,b,a,v,1-u-v
 return (1-w-t)*p+w*q+t*r,unit(np.cross(q-p,r-p))

def _wave(f,points,side,*,start=True,stop=True):
 # One rolled bar with a continuous outer crown. The inner web bites
 # the skin along the entire wave. Return both ends into their stops.
 rings=[]
 for j in range(13):
  t=j/12
  p,_=_panel(points,side,t,(.162+.092*sin(t*tau))/.349)
  section=((-12,-14.5),(15,-14.5),(19,-10.5),(19,10.5),(15,14.5),(-12,14.5))
  if f.lean:
   # A flat bar: every other station still turns the wave without a corner.
   if j%2:continue
   section=((-12,-14.5),(17,-13.5),(17,13.5),(-12,14.5))
  rings.append([(p[0],p[1]+side*w*.001,p[2]+h*.001) for w,h in section[::side]])
 # Consecutive bays use the same end ring. Cap only the exposed
 # ends by the stem posts and the edges of the boarding break.
 if start:f.face('bronze',rings[0][::-1])
 if stop:f.face('bronze',rings[-1])
 f.loft('bronze',rings,cap=False)

def deck_planks(f,rail,count=18):
 """Fore-and-aft boards clipped at the sheer. Set the staggered butts
 over beams. Return both bevels into the same caulking seam, including
 the mitres at butt ends. The oak lining underneath stays continuous."""
 X,Y,Z=np.asarray(rail).T
 if (count<4 or count%2 or np.min(np.diff(X))<=.03 or min(Y)<=0):raise ValueError('bad deck sections')
 advance=np.r_[0.,np.cumsum(np.hypot(np.diff(X),np.diff(Z)))]
 if f.lod:
  for i in range(4):
   for k,(a,b) in enumerate(zip(X,X[1:])):
    p=[(X[t],Y[t]*(j/2-1),Z[t]) for t,j in ((k,i),(k+1,i),(k+1,i+1),(k,i+1))]
    f.face('drift',p,(.193*i,.271*i),[(-y,np.interp(x,X,advance)) for x,y,h in p])
  return
 # Register the sheer and grain together. Sideways planing can invert thin
 # bevels at seam intersections. Keep vertical relief within the plank.
 origin,axes=f.org,f.R
 def dress(m,before,rows):
  if m!='drift':return
  local=(before-origin)@axes
  x,y,z=local.transpose(2,0,1)
  top=(x>=X[0]-.0001)&(x<=X[-1]+.0001)&(abs(y)<=np.interp(x,X,Y)+.0001)
  top&=abs(z-np.interp(x,X,Z))<.013
  # Only the laid planks follow U across -Y over the entire triangle.
  # The cabin furniture and fore and aft timbers have independent axes.
  uv=rows.reshape(-1,3,8)[:,:,6]
  du=np.diff(uv,axis=1);dy=np.diff(y,axis=1)
  same=(du*dy).sum(axis=1)<0
  same&=abs(du[:,0]*dy[:,1]-du[:,1]*dy[:,0])<.000001
  use=top.all(axis=1)&same
  if not use.any():return
  mesh=rows.reshape(-1,3,8)
  pieces=mesh[use]
  up=axes[:,2]
  shift=(pieces[:,:,:3]-before[use])@up
  pieces[:,:,:3]=before[use]+up*(.002*np.tanh(shift/.002))[:,:,None]
  pieces[:,:,:3]+=axes[:,1]*sprung(x[use],y[use])[:,:,None]
  a,b,c=pieces[:,:,:3].transpose(1,0,2)
  N=np.cross(b-a,c-a)
  pieces[:,:,3:6]=(N/np.linalg.norm(N,axis=1)[:,None])[:,None,:]
  from tooling import smooth
  smooth(pieces.reshape(-1,8),34)
  # Ease the weathered shoulder towards the laid plane. Keep the
  # caulking groove sharp. Follow the same cut on both welded cheeks.
  normal=pieces[:,:,3:6]
  side=np.clip((abs(normal@axes[:,1])-.5)/.25,0,1)
  high=np.clip(1+(z[use]-np.interp(x[use],X,Z))/.006,0,1)
  roll=side*high*(.29+.18*np.tanh(shift/.001))
  eased=normal+roll[:,:,None]*up
  normal[:]=eased/np.linalg.norm(eased,axis=2,keepdims=True)
  mesh[use]=pieces
 vars(f).setdefault('normal_guides',[]).append(dress)
 # Keep all stations at the outermost planks. Allow longer inner spans
 # only where the straight line misses the laid sheer by under 4 mm.
 stops=[0]
 n=len(X)-1
 while stops[-1]<n:
  i=stops[-1]
  j=i+1
  while j<n:
   u=np.arange(i+1,j+1)
   if max(abs(Z[u]-np.interp(X[u],X[[i,j+1]],Z[[i,j+1]])))>.004:break
   j+=1
  stops.append(j)
 w=2*max(Y)/count
 # Both edges of a seam spring together on the existing beam stations.
 # Taper before the nearest sheer cut on either side of each station.
 knots=X[stops]
 clear=np.zeros(len(knots))
 for j in range(1,len(knots)-1):
  clear[j]=min(Y[stops[j-1]:stops[j+1]+1])
 def sprung(x,y):
  j=np.clip(np.searchsorted(knots,x),1,len(knots)-1)
  k=y/w
  def bend(h):
   taper=np.clip((clear[h]-abs(y))/w,0,1)
   return taper*(.55*np.sin(2.17*k+1.208*h)+.45*np.sin(4.41*k-.74*h))
  u=(x-knots[j-1])/(knots[j]-knots[j-1])
  inside=(x>X[0]+.0001)&(x<X[-1]-.0001)
  return inside*min(.010,.042*w)*((1-u)*bend(j-1)+u*bend(j))
 for i in range(count):
  lo=(i-count*.5)*w
  hi=(i+1-count*.5)*w
  bevel=.0036+.00042*sin(7.13*i)
  # Preserve the submitted outer boundary at every hull station.
  edge=max(abs(lo),abs(hi))
  ids=sorted(set(stops+[k for k in range(1,n) if min(Y[k-1:k+2])<edge]))
  board=0
  def butt(k):return k in stops and stops.index(k)%5==(i*3)%5 and 2<=k<=n-2
  for a,b in zip(ids,ids[1:]):
   if max(Y[a],Y[b])<=min(abs(lo),abs(hi)):continue
   shift=((.147*i+.309*board)%1,(.304*i+.226*board)%1)
   height=.00083*sin(4.167*i+1.88*board)
   def clip(loop):
    for sign in (-1,1):
     new=[]
     def remaining(p):return Y[a]+(p[0]-X[a])*(Y[b]-Y[a])/(X[b]-X[a])-sign*p[1]
     for k,p in enumerate(loop):
      q=loop[k-1];A=remaining(q);B=remaining(p)
      if A*B<0:new.append(tuple(u+(v-u)*(A/(A-B)) for u,v in zip(q,p)))
      if B>=0:new.append(p)
     loop=new
    return loop
   def station(k,s):
    x=X[k];z=Z[k]
    t=.005*s if butt(k) else 0
    return (x,lo,z-.007),(x+t,lo+bevel,z+height),(x+t,hi-bevel,z+height),(x,hi,z-.007)
   A=station(a,1);B=station(b,-1)
   # The outer board follows the full waterline pattern. Split the
   # adjoining inner seam at those same points, without subdividing
   # the face of the inner plank.
   def extra(y):
    return [(X[k],y,Z[k]-.007) for k in range(a+1,b) if min(Y[k-1:k+2])<abs(y)+w]
   faces=[[A[1],A[0],*extra(lo),B[0],B[1]],
          [A[1],B[1],B[2],A[2]],
          [A[2],B[2],B[3],*extra(hi)[::-1],A[3]]]
   if butt(a):faces.append(A)
   if butt(b):faces.append(B[::-1]);board+=1
   for face in faces:
    loop=clip(face)
    if len(loop)>2:f.face('drift',loop,shift,[(-y,np.interp(x,X,advance)) for x,y,z in loop])


def hull(f,L=17.6,B=4.8,draft=.95,deck=1.39):
 # Register the lip and the skin after independent planing passes.
 if getattr(f,'profile','source')=='game':
  from fibre_stock import bind_selvage
  bind_selvage(f,'oak','drift',seam_angle=52)
 # Each station meets all plank courses, raised wale, deck and bulwark.
 from polish import stud
 from worked import mooring_post
 n=12 if f.lod else 24;steps=np.linspace(-1,1,n+1)
 courses=np.linspace(-draft,deck,5 if f.lod else 11)
 lap=.028
 def pt(t,s,z,delta=0):return station(L,B,draft,deck,t,s,z,delta)
 # Register each wale along its developed length. Across-grain distance
 # follows the upper edge of this board through the fore and aft rake.
 line_z=(deck-.29,deck+.059)
 axis=np.array([pt(t,1,sum(line_z)/2) for t in steps])
 advance=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(axis,axis=0),axis=1))]
 lengths=dict(zip(steps,advance))
 for s in [-1,1]:
  # wet garboard strokes up through pitch-dark topsides
  for a,b in zip(steps,steps[1:]):
   opening=s==1 and a>=-.17 and b<=.17
   backing=[pt(j,s,h,.048) for j,h in ((a,deck-.29),(a,deck+.059),(b,deck+.059),(b,deck-.29))]
   low=-draft
   for j,z in enumerate(courses[1:]):
    p,q,r,t=pt(a,s,low),pt(a,s,z,lap),pt(b,s,z,lap),pt(b,s,low)
    uv=[(v[2]/1.93,(v[0]+abs(v[1])*.166)/1.93) for v in [p,q,r,t][::s]]
    f.face('drift' if j%4 else 'oak',[p,q,r,t][::s],uv=uv)
    if not f.lod and j>(7 if f.lean else 3):         # at game cost only the two rows in the bulwark stand up; the rest lie under the turn of the hull
     # Two upper rows through the bulwark, the rest through the flat
     # of their own strake. Avoid the open lip between courses.
     if j>=8 and not opening:
      pos,normal=_panel(backing,s,.18,.854 if j==9 else .125)
     else:pos,normal=_panel((p,q,r,t),s,.18,.19 if j==8 else .67)
     stud(f,'iron',pos-.017*normal,pos+.012*normal,.032,rounds=10,compact=True)
    f.face('oak',[q,pt(a,s,z),pt(b,s,z),r][::s])
    low=z
   for z,w,m in [(deck-.344,.097,'oak')]+([] if opening else [(deck+.103,.121,'cedar')]):
    f.beam(m,pt(a,s,z,.04),pt(b,s,z,.04),w,w,.007)
   if not opening:
    for z,y,m in [(deck-.29,deck+.059,'redcedar'),(deck+.07,deck+.267,'drift')]:
     for offset,sign in ((.048,s),(-.036,-s)):
      stations=[(a,z),(a,y),(b,y),(b,z)][::sign]
      vertices=[pt(j,s,h,offset) for j,h in stations]
      uv=[(math.dist(pt(j,s,z,offset),p),lengths[j]+s*.173+offset) for (j,h),p in zip(stations,vertices)]
      f.face(m,vertices,uv=uv)
    f.beam('cedar',pt(a,s,deck+.275),pt(b,s,deck+.275),.117,.124,.008)
    # Close the cut faces at both stems and both sides of the boarding
    # break. Keep the post on its own plank, clear of the passage.
    for j,into in ((a,1),(b,-1)):
     if abs(j)==1 or s==1 and abs(j-into/6)<1.e-6:
      delta=into*.012
      def post(z):
       x,y,h=pt(j,s,z,.006)
       return (x+delta,y,h)
      f.beam('drift',post(deck-.310),post(deck+.251),.071,.108,.006,exposed='crosscut')
   if f.lod:continue
   if int(round((a+1)*12))%3==0:
    f.beam('bronze',pt(a,s,deck-.508,.065),pt(a,s,deck+.093,.065),.073,.055,.006)
   if not opening:
    _wave(f,backing,s,start=a==-1 or (s==1 and abs(a-1/6)<1.e-6),
          stop=b==1 or (s==1 and abs(b+1/6)<1.e-6))
  for t in [-.766,-.623,-.487,.36,.55,.757]:
   p=pt(t,s,deck,-.199)
   # Raise the two working necks above the high covering board.
   working=s==1 and t in ((-.623,.757) if draft==LIGHTER_DRAFT else (-.766,.55))
   mooring_post(f,'drift',*p,height=.682 if working else .514)
   binding(f,*p[:2],p[2]+(.438 if working else .221),.114,seat=.088)
   if working:f.socket('bitt',*p[:2],p[2]+.538)
 for a,b in zip(steps,steps[1:]):
  f.face('oak',[pt(a,-1,-draft),pt(a,1,-draft),pt(b,1,-draft),pt(b,-1,-draft)])
  y=min(breadth(a),breadth(b))*B
  x=(a+b)*L/4
  f.hit(x,0,(deck-draft)*.5+rake((a+b)/2),L/n+.006,y,deck+draft-.024)
  f.sheet('oak',[(p[0],p[1],p[2]-.028) for p in [pt(a,-1,deck),pt(b,-1,deck),pt(b,1,deck),pt(a,1,deck)]])
 deck_planks(f,[pt(t,1,deck) for t in steps])
 for t in [-1,1]:
  # The projecting edge of each clinker strake has its own end cut.
  # Share both course heights and all three arrises with the side.
  for z,w in zip(courses,courses[1:]):
   f.face('drift',[pt(t,-1,z),pt(t,1,z),pt(t,1,w),pt(t,-1,w)][::t])
   for side in (-1,1):
    f.face('drift',[pt(t,side,z),pt(t,side,w,lap),pt(t,side,w)][::t*side])
  for z in [deck-.33,deck+.074]:f.beam('cedar',pt(t,-1,z),pt(t,1,z),.119)
 f.beam('oak',(-L*.454,0,-draft*.88),(-L*.514,0,deck+1.966),.274,.326,.018)
 # The deck bellies out past the straight boxes of the hold.
 from lite.collide import carry
 carry(f,above=deck-.1,below=deck+.9,skin=.05)
 # scrolled stem, rubbed gilt backing and strakes
 for s in [-1,1]:
  f.slab('redcedar',[(-L*.504,deck+1.964),(-L*.463,deck+.456),(-L*.416,deck+.224)],s*.103,.131)
  for i in range(20):
   def spiral(i):
    a=i*.456
    return (-L*.515+.32*cos(a)*(1-.94*i/20),s*.185,deck+1.909+.32*sin(a)*(1-.94*i/20))
   f.beam('bronze',spiral(i),spiral(i+1),.079,.076)
 f.beam('drift',(-L*.514,-.159,deck+1.911),(-L*.514,.159,deck+1.911),.599,rounds=16)
 f.slab('drift',[(L*.472,-.87),(L*.524,-.941),(L*.513,deck+.399),(L*.484,deck+.414)],0,.175)
 f.socket('mast',-1.506 if draft==LIGHTER_DRAFT else -1.527,0,deck)
 if draft!=LIGHTER_DRAFT:f.socket('cabin',3.671,0,deck,-pi/2)
 f.socket('boarding',0,B/2,deck)
 # The deck frame is at the sill. The leaf's own trap marks its raised handle.
 if draft==LIGHTER_DRAFT:f.socket('trap',1.93,0,deck+.006)
 else:f.socket('trap',1.417,-.964,deck+.007)
def deckhouse(f):
 # front at y=0, facing -Y. 1.5 × 2.29 m.
 B=f.box
 for s in (-1,1):
  B('drift',s*1.146,0,1.108,.787,.178,2.381,.014,True)
  B('oak',s*.841,-.101,1.163,.188,.213,2.335,.012)
  B('redcedar',s*1.212,-.119,1.181,.469,.077,1.889,.017)
  for h in [.479,1.553]:
   f.slab('bronze',[(s*1.213+.137*cos(a),h+.297*sin(a)) for a in np.linspace(0,tau,13)[:-1]],-.176,.052)
   f.slab('redcedar',[(s*1.213+.109*cos(a),h+.239*sin(a)) for a in np.linspace(0,tau,13)[:-1]],-.208,.016)
   B('bronze',1.213*s,-.212,h,.037,.022,.255,.004)
  for j in range(3):
   y=.64+j*1.19
   B('drift',s*1.437,y,1.066,.199,1.191,2.536,.013,True)
   B('quarry',s*1.552,y,1.383,.054,.774,1.024)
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
  f.slab('redcedar',[(1.563*cos(a),2.381+.715*sin(a)) for a in np.linspace(0,pi,15)],y,.196)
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
from portcraft import rig as sail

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
  plank(f,(i+.5)*.197,1.532,.197,z,lap=i<13)
  f.hit(0,(i+.5)*.197,z-.056,1.532,.198,.112)
 for s in [-1,1]:
  f.beam('oak',(s*.566,0,.216),(s*.566,2.765,-.161),.154,.181,.011)
  for y,z in [(.104,.368),(2.614,.019)]:f.box('drift',s*.724,y,z+.32,.117,.127,1.115,.007)
  line(f,(s*.724,.104,1.164),(s*.724,2.614,.818),.056,.118)
def painter(f):
 line(f,(0,0,0),(4,0,-.713),.067,.396,18)

def register_parts(lib):
 lib.update(Lighter=lambda f:hull(f,12.89,3.66,LIGHTER_DRAFT,.917),BoardStrip=boardstrip,Coaster=hull,Cabin=deckhouse,Hatch=hatch,Gangway=gang,Painter=painter)
 from portcraft import register_parts as wharf_parts
 wharf_parts(lib)
def launch(lib,put,at):
 register_parts(lib)
 # aft and forward bollards connect to actual outer pier piles
 moored=[]
 def ties(name,pts,diameter=.05):
  # Round fitted leads between the catalogue bitt sockets at both ends.
  from waterside import line
  for p,q in pts:line(lambda k,*pose:put(k,*pose,name),p,q,diameter=diameter)
 def trader(x,y,name):
  A=at(x,y,0,name,0)
  A('Coaster');A('Cabin',3.671,0,1.39,-pi/2);A('Leaf',3.635,0,1.39,-pi/2);A('Rig',-1.527,0,1.39);A('Hatch',1.417,-.964,1.397)
  A('Gangway',0,2.213,1.02,0,1,.815)
  moored.append(dict(name=name,type='coaster',centre=[x,y,0],length=17.6,beam=4.8,draft=.95,door=[x+3.635,y,1.39,-pi/2],boarding=[x,y+2.1,1.39]))
  (Y,Z),piles=berths[name]['pier'],berths[name]['piles']
  ties(name,[((x+8.8*t,y+(2.4*breadth(t)-.199),1.39+rake(t)+.538),(X,Y,Z)) for t,X in zip((-.766,.55),piles)])
 # Berth centres, the pier line and the two pile stations of each large hull are site data.
 berths=site_plan('moorings.json')['hulls']
 trader(*berths['Soulrest coaster']['centre'],'Soulrest coaster')
 name='Salt lighter'
 x,y=berths[name]['centre'];(Y,Z),piles=berths[name]['pier'],berths[name]['piles']
 A=at(x,y,0,name,0);A('Lighter');A('Rig',-1.506,0,.917,0,.74,.74,.74);A('Hatch',1.93,0,.923);A('BoardStrip',0,1.625,.935,0,1,.511)
 ties(name,[((x+6.445*t,y+(1.83*breadth(t)-.199),.917+rake(t)+.538),(X,Y,Z)) for t,X in zip((-.623,.757),piles)])
 moored.append(dict(name=name,type='lighter',centre=[x,y,0],length=12.89,beam=3.66,draft=LIGHTER_DRAFT,boarding=[x,y+1.487,.917]))
 from marshboats import install
 install(lib,put,at,moored,ties)
 Path('survey/fleet.json').write_text(json.dumps(moored,indent=1))
def boardstrip(f):
 for i in range(8):
  z=.109*i/7
  plank(f,(i+.5)*.195,1.546,.195,z,lap=i<7)
  f.hit(0,(i+.5)*.195,z-.059,1.54,.197,.119)
 for s in (-1,1):f.beam('oak',(s*.582,0,-.153),(s*.582,1.58,-.044),.127,.131,.009)

"""Timber craft. Axes and grain follow the stock. Measurements in metres."""
from fabric import *
def square(z,d,c):
 c=min(c,d*.8)
 return [(x,y,z) for x,y in [(-d+c,-d),(d-c,-d),(d,-d+c),(d,d-c),(d-c,d),(-d+c,d),(-d,d-c),(-d,-d+c)]]
def zipstrip(f,m,a,b,phase,uv):
 i=j=0
 while i<len(a)-1 or j<len(b)-1:
  w=(i+1)*(len(b)-1)-(j+1)*(len(a)-1)
  pts=[a[i]]
  if w>=0:
   pts.append(b[j]);j+=1
  if w<=0:i+=1
  pts.append(b[j])
  if w<=0:pts.append(a[i])
  f.face(m,pts[::-1],phase,[uv(p) for p in pts[::-1]])
def sample(p,q,n):
 return [tuple(x+(y-x)*j/n for x,y in zip(p,q)) for j in range(n+1)]
def shaft(f,rows,m='oak',shift=None):
 shift=shift or (f.r.random(),f.r.random())
 # Cut the crown out of the upright, keeping the grain vertical. The lip has
 # exposed corners with more loss than the protected return of the cove.
 phase=f.r.uniform(0,tau)
 def tool(p):
  x,y,z=p
  if z<1.11 or f.lod:return p
  w=max(abs(x),abs(y))
  u=min(1,max(0,(z-1.24)/.067))
  a=atan2(y,x)
  lip=math.exp(-((z-1.146)/.026)**2)
  run=x*.77+y*.59
  swell=.00147*sin(45*run+phase+18*z)+.00069*cos(95*x-27*y+56*z-phase)
  facet=.00064*sin(139*run+77*z+phase)+.00034*sin(202*y-113*x+12*z)
  taper=(1-u)*min(1,w/.05)
  r=1+(swell+facet+lip*.00084*cos(7*a+phase))*taper/max(.011,w)
  sag=-.0031*lip*(min(abs(x),abs(y))/.14)**3
  wear=.00139*sin(41*y-57*x+phase)+.00064*cos(126*run+phase)+sag
  return x*r+u*.0043*cos(phase),y*r+u*.0035*sin(phase),z+wear
 lean=getattr(f,'profile','source')=='game' and not f.lod
 if lean:
  # Preserve the end seats. A vertical interpolation may omit a shoulder
  # only while the face and bevel stay within the error allowance.
  def reduce(rows):
   if len(rows)<=2:return rows
   a,b=rows[0],rows[-1]
   errors=[]
   for z,d,c in rows[1:-1]:
    t=(z-a[0])/(b[0]-a[0])
    errors.append(max(abs(d-a[1]-t*(b[1]-a[1])),abs(c-a[2]-t*(b[2]-a[2]))))
   if max(errors)<(.012 if f.lean else .0015 if a[0]>=1.11 else .006):return [a,b]
   i=1+errors.index(max(errors))
   return reduce(rows[:i+1])[:-1]+reduce(rows[i:])
  rows=reduce(rows)
 rings=[square(*row) for row in rows]
 def split(r,i):
  a,b=r[i-1],r[i]
  tol=.028 if r[0][2]>=1.239 or r[0][2] in (1.136,1.155,1.161) else .049 if r[0][2]>1.13 else .068
  if lean:
   # Carry the weathered lip along the long faces of the crown.
   tol=.051 if r[0][2]>=1.239 or r[0][2] in (1.136,1.155,1.161) else .184 if r[0][2]>1.13 else .27
  n=1 if f.lod or f.lean else max(1,ceil(math.dist(a,b)/tol))
  return [tool(p) for p in sample(a,b,n)]
 for a,b in zip(rings,rings[1:]):
  for i in range(8):
   x,y,z=np.subtract(a[i],a[i-1]);d=hypot(x,y)
   if a[0][2]>=1.245 or a[0][2]==1.161:
    zipstrip(f,'endgrain',split(a,i),split(b,i),(.47,.54),lambda p:p[:2])
   else:zipstrip(f,m,split(a,i),split(b,i),shift,lambda p:((p[0]*x+p[1]*y)/d,p[2]))
 for r,side in [(rings[0],-1),(rings[-1],1)]:
  for i in range(8):
   q=split(r,i)
   for p,t in zip(q,q[1:]):f.face('endgrain',[tool((0,0,r[0][2])),p,t][::side],(.47,.54))
def newel(f,x,y,crown=True):
 with f.at(x,y):
  f.socket('post',0,0,1.11)
  if f.lod:
   f.box('oak',0,0,.593,.201,.201,1.107)
   if crown:shaft(f,[(1.123,.139,.012),(1.165,.139,.012),(1.31,.027,.004)])
   return
  shaft(f,[(.04,.091,.005),(.073,.106,.007),(.122,.106,.007),(.134,.103,.009),(.155,.102,.022),(.194,.102,.027),(.219,.102,.022),(.26,.102,.021),(.948,.102,.021),(.976,.102,.029),(.997,.102,.019),(1.013,.102,.013),(1.047,.102,.008),(1.125,.102,.007)])
  if crown:
   shaft(f,[(1.11,.104,.009),(1.12,.122,.009),(1.126,.124,.009),(1.132,.121,.009),(1.136,.14,.009),(1.155,.141,.009),(1.161,.137,.008),(1.166,.096,.007)],'cedar')
   shaft(f,[(1.165,.105,.005),(1.176,.105,.005),(1.181,.095,.007),(1.189,.086,.008),(1.196,.082,.009),(1.207,.081,.01),(1.218,.085,.009),(1.226,.093,.008),(1.232,.101,.007),(1.24,.101,.006),(1.245,.098,.008),(1.256,.084,.008),(1.272,.061,.006),(1.288,.039,.006),(1.304,.013,.004),(1.307,.007,.002)])
  for j in range(4):
   if j in [0,2] and not crown or f.lean:continue
   with f.at(a=j*pi/2):
    for z in [.376,.852]:
     if getattr(f,'profile','source')=='game':
      # Drive one peg through the cheek. Give the protruding shoulder
      # its own cut instead of overlaying an entire second boxed slab.
      shift=(f.r.random(),f.r.random())
      prior=None
      for d,w,h in ((.0915,.0155,.0165),(.1165,.0155,.0165),(.118,.0135,.0145)):
       ring=[(.029+i*w,-d,z+j*h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
       if prior is not None:
        for i,p in enumerate(ring):
         q=[prior[i-1],prior[i],p,ring[i-1]]
         f.face('oak',q,shift,[(a if i%2 else c,-b)for a,b,c in q])
       if d!=.1165:
        face=ring if prior is not None else ring[::-1]
        f.face('endgrain',face,(.5,.5),[(a-.029,c-z)for a,b,c in face])
       prior=ring
      continue
     f.box('oak',.029,-.104,z,.031,.025,.033)
     f.box('endgrain',.029,-.117,z,.027,.002,.029)
def stock(f,m,L,section):
 # The section is counterclockwise in YZ. Long grain passes continuously over each bead.
 def path(t):
  f1=4*t*(1-t)
  return [((t-.5)*L,y+.0018*f1*cos(5.1*t+z),z-.0047*f1-.0019*f1*sin(9*t+3*y)) for y,z in section]
 u=f.r.random();v=f.r.random()
 def trace(i):
  y,z=section[i]
  step=.038 if z>1.072 else .122 if z>1.052 or z>.99 and abs(y)>.079 or z==.308 else .38
  nx=1 if f.lean else 2 if getattr(f,"profile","source")=="game" else max(3,math.ceil(L/step))
  return [path(j/nx)[i] for j in range(nx+1)]
 # Develop the moulding by distance around its section. Every long
 # edge shares one grain coordinate except the return below the rail.
 run=0.
 for i in range(len(section)):
  width=math.dist(section[i-1],section[i])
  a,b=trace(i),trace(i-1)
  chart={p:(run+width,p[0]) for p in a}
  chart.update((p,(run,p[0])) for p in b)
  zipstrip(f,m,a,b,(u,v),chart.__getitem__)
  run+=width
 # The two ends are embedded in the posts.
def rail(f,w):
 L=w-.182
 if f.lod:
  f.box('oak',0,0,.627,L,.076,.821)
  f.box('oak',0,0,1.034,L,.154,.109)
  return
 section=[(.055,.956),(.065,.963),(.067,.972),(.062,.98),(.052,.984),(.052,.995),(.066,.999),(.076,1.009),(.081,1.022),(.081,1.036),(.077,1.049),(.068,1.06),(.052,1.068),(.029,1.073)]
 if getattr(f,'profile','source')=='game':section=[section[i] for i in ((0,2,4,9,13) if f.lean else (0,2,5,7,9,12,13))]
 stock(f,'oak',L,section+[(-y,z) for y,z in section[::-1]])
 if f.lean:f.box('oak',0,0,.249,L,.128,.118)
 else:stock(f,'oak',L,[(-.05,.189),(.05,.189),(.064,.201),(.064,.289),(.056,.303),(.043,.308),(-.043,.308),(-.056,.303),(-.064,.289),(-.064,.201)])
 for y in [-.042,.042]:
  f.beam('cedar',(-L*.5,y,.32),(L*.5,y,.32),.034,rounds=6)
  f.beam('oak',(-L*.5,y,.946),(L*.5,y,.946),.03,rounds=6)
 n=2 if w<1.5 else 3
 for j in range(n):
  with f.at((j-(n-1)*.5)*L/n,0,.625):tracery(f,L/n)
def tracery(f,w):
 # Pierced web between the two rails. Three semicircular lobes with a splayed cut on both faces.
 h=.33
 count=9 if f.lean else 15 if getattr(f,'profile','source')=='game' else 24
 angles=sorted(set(round(a%tau,6) for a in [*(pi/2+np.arange(count)*tau/count),*[atan2(y*h,x*w*.5) for x in (-1,1) for y in (-1,1)]]))
 def pt(a,b):
  c,s=cos(a),sin(a)
  if b is None:
   r=min((w*.5+.00015)/max(abs(c),1e-8),h/max(abs(s),1e-8))
   return c*r,s*r
  delta=((a-pi/2+pi/3)%(tau/3))-pi/3
  r=.072*cos(delta)+sqrt(max(.0001,.078**2-(.072*sin(delta))**2))
  return c*(r*1.43+b),s*(r*1.81+b)
 outlines=[[(x,y,z) for x,z in [pt(a,b) for a in angles]] for b,y in ([(None,-.038),(0,-.038),(0,.038),(None,.038)] if f.lean else [(None,-.038),(.01,-.038),(0,-.028),(0,.028),(.01,.038),(None,.038)])]
 shift=(f.r.random(),f.r.random())
 for j,(r,t) in enumerate(zip(outlines,outlines[1:])):
  for i in range(len(r)):
   pts=[r[i-1],r[i],t[i],t[i-1]]
   if j in ((0,2) if f.lean else (0,4)):f.face('oak',pts,shift,[(x,z) for x,y,z in pts])
   else:f.face('cedar' if j in (1,3) and not f.lean else 'oak',pts,shift)
def knee(f,x):
 # Seat the plank under the front joist and let the deep heel into the
 # upright. One ring at each station, no inner end faces at the bends.
 game=getattr(f,'profile','source')=='game'
 n=6 if f.lod or f.lean else 12 if game else 19
 # Use the same two draws as the old distant diagonal stock.
 phase=(f.r.random(),f.r.random()) if f.lod else (.374,.067)
 top=-.179
 rows=[];ribs={-1:[],1:[]}
 for j in range(n+1):
  t=pi*.5*j/n
  y=-1.815+1.659*sin(t);z=-.999+.755*cos(t)
  rows.append([(x-.082,y,z),(x-.082,y,top),(x+.082,y,top),(x+.082,y,z)])
  if f.lod:continue
  # Carry the projecting bead on a normal to the tangent. A row of
  # independently capped cylinders leaves bright notches at every joint.
  dy=1.659*cos(t);dz=-.755*sin(t);length=hypot(dy,dz)
  for side in (-1,1):
   segments=4 if f.lean else 5 if game else 9
   ring=[]
   for k in range(segments):
    u=tau*k/segments
    r=.0165*sin(u)/length
    ring.append((x+side*.082+.0165*cos(u),y+dz*r,z+.035-dy*r))
   ribs[side].append(ring)
 for j,row in enumerate(rows):
  if j in (0,n):
   cap=row[::-1] if j==0 else row
   f.face('oak',cap,phase,[(a-x,c)for a,b,c in cap])
  if not j:continue
  a=rows[j-1]
  for i in range(4):
   poly=[a[i-1],a[i],row[i],row[i-1]]
   # Saw the two cheeks from the same plank. Develop the soffit in
   # arc metres, independently of the planar top seat.
   if i in (1,3):uv=[(z,y) for u,y,z in poly]
   elif i==2:uv=[(u-x,y) for u,y,z in poly]
   else:
    length=math.dist(a[0],row[0])
    v=0 if j==1 else arc
    arc=v+length
    uv=[(p[0]-x,v if k<2 else arc)for k,p in enumerate(poly)]
   f.face('oak',poly,phase,uv)
 if not f.lod:
  for rib in ribs.values():f.loft('cedar',rib)
  for y,z in [(-1.491,-.214),(-.269,-.621)]:
   f.beam('oak',(x-.091,y,z),(x+.091,y,z),.052,rounds=8)

def gallery(f):
 f.socket('wall',0,0,0)
 for x in [-1.293,1.293]:
  f.beam('oak',(x,0,-.122),(x,-2.034,-.122),.173,.228,.012)
  knee(f,x)
  f.box('oak',x,-.089,-.485,.227,.259,1.047,.019)
  for z in [-.936,-.396]:f.beam('bronze',(x,-.211,z),(x,-.264,z),.062,rounds=6)
 for x in [-.518,.518]:f.beam('oak',(x,0,-.121),(x,-1.992,-.121),.128,.196,.014)
 for d in [-1.811,-.18]:f.beam('oak',(-1.441,d,-.244),(1.441,d,-.244),.172,.179,.012)
 for j in range(11):
  y=-.087-j*.17
  f.beam('drift',(-1.462,y,.001),(1.462,y,.001),.138,.168,.006)
  if not f.lod and not f.lean:
   for x in [-.518,.518]:f.turn('iron',x,y,[(.069,.01),(.073,.009)],6)
 for x in [-1.354,0,1.354]:newel(f,x,-1.831)
 for x in [-.677,.677]:
  with f.at(x,-1.831):rail(f,1.354)
 for s in [-1,1]:
  newel(f,s*1.354,-.055,False)
  with f.at(s*1.354,-.943,0,pi/2):rail(f,1.776)
  f.hit(s*1.354,-.914,.521,.176,1.828,1.123)
 f.hit(0,-.916,-.024,2.91,1.948,.175)
 f.hit(0,-1.831,.521,2.902,.176,1.123)

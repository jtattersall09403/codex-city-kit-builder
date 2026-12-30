"""Quayside lifting frame. Metres, -Y over water, X through all wheel axles.
Coordinates of the plinth and heel do not depend on the jib's reach.
"""
from fabric import *
from polish import circle
from worked import _band,_perimeter,ferrule

def compact(f):
 return not f.lod and getattr(f,'profile','source')=='game'

def axle(f,m,y,z,profile):
 with f.at(0,y,z,axes=np.array([[0.,0,1],[1.,0,0],[0.,1,0]])):
  if getattr(f,'lean',False):
   # A pin the size of a thumb is a hexagon, a wheel's boss ten or twelve sides.
   from polish import rolled_normals
   r=max(r for _,r in profile);n=6 if r<.04 else 8 if r<.09 else 10 if r<.2 else 12
   rings=[[(q*cos(i*tau/n),q*sin(i*tau/n),z_) for i in range(n)] for z_,q in profile];rolled_normals(f,m,rings);f.loft(m,rings,cap=False)
   # A head's inner end is in the plate it holds.
   lo,hi=profile[0][0],profile[-1][0]
   if lo<0 or m!='bronze':f.face(m,rings[0][::-1])
   if hi>0 or m!='bronze':f.face(m,rings[-1])
   return
  f.turn(m,0,0,profile,16,game_error=.0024 if m in ('iron','bronze') else None)

def shaft(f,m,x,u,y,z,r):
 axle(f,m,y,z,[(min(x,u),r),(max(x,u),r)])

def wheel_band(f,x,y,z,inset,r,d):
 n=12 if f.lod else 16 if getattr(f,'lean',False) else 32 if compact(f) else circle(r,24,'iron')
 e=min(.006,(r-inset)*.15)
 rows=[]
 for b,h in [(-d,r),(d,r),(d,inset),(-d,inset),(-d,r)] if getattr(f,'lean',False) else [(-d,r-e),(-d+e,r),(d-e,r),(d,r-e),(d,inset),(-d,inset),(-d,r-e)]:
  rows.append([(x+b,y+h*cos(t),z+h*sin(t)) for t in np.arange(n)*tau/n])
 f.loft('iron',rows,cap=False)

def lead(f,path,diameter,material='cord',caps=False,*,running=False,closed=False,phase=0.):
 if running:
  from fibre_stock import running_line
  n=8;caps=not closed
  return running_line(f,path,.5*diameter,closed=closed,phase=phase)
 # Continuous section along the rope, including both sheave arcs.
 n=6 if f.lod else circle(.5*diameter,10,material)
 if compact(f) and material=='iron':n=10
 angles=np.arange(n)*tau/n
 rings=[];path=np.asarray(path)
 ref=[0,0,1] if np.ptp(path[:,2])<1e-6 else [1,0,0]
 for i,p in enumerate(path):
  t=unit(path[min(i+1,len(path)-1)]-path[max(i-1,0)])
  u=unit(np.cross(ref,t));v=np.cross(t,u)
  rings.append([p+.5*diameter*(cos(a)*u+sin(a)*v) for a in angles])
 if compact(f) and material=='iron':
  from polish import rolled_normals
  rolled_normals(f,material,rings)
 edge=_perimeter(rings[0]);lo=0.
 for a,b in zip(rings,rings[1:]):
  hi=lo+math.dist(a[0],b[0])
  _band(f,material,a,b,edge,lo,hi,(.27,.464));lo=hi
 if caps:
  for c,row,sign in ((path[0],rings[0],-1),(path[-1],rings[-1],1)):
   for j in range(n):f.face(material,[c,row[j-1],row[j]][::sign])

def tuft(f,m,p,y,d):
 # A stain or a tuft a few millimetres proud of the stone is its face alone.
 if getattr(f,'lean',False):f.face(m,[(x,y-d/2,z) for x,z in p],(f.r.random(),f.r.random()))
 else:f.slab(m,p,y,d)

def inward(f,m,first,hidden):
 # A rope wound round timber shows its outer half.
 keep=f.faces[m][:first]+[r for r in f.faces[m][first:] if not hidden((r[0]-f.org)@f.R)]
 f.faces[m][:]=keep

def plinth(f):
 # Two recessed arched panels on each cheek between chiselled pilasters.
 b=f.box
 for m,z,h,w in [('splash',.043,.194,1.842),('patina',.161,.079,1.774),('oldstone',.439,.563,1.534),('freestone',.74,.083,1.794),('patina',.836,.118,1.857)]:
  b(m,0,0,z,w,w,h,.017)
 f.hit(0,0,.42,1.844,1.844,.938)
 b('iron',0,0,.933,1.642,1.633,.112,.013)
 if f.lod:return
 for j in range(4):
  with f.at(a=j*pi/2):
   for x in (-.716,0,.716):
    b('freestone',x,-.768,.451,.196,.157,.545,.012)
    b('patina',x,-.768,.224,.219,.216,.085,.009)
    b('patina',x,-.768,.481,.215,.178,.042,.006)
   for x in (-.361,.361):
    f.arch('freestone',x,-.767,.473,.256,.091,.169,11,.162)
    b('iron',x,-.816,.963,.126,.082,.153,.008)
    f.beam('bronze',(x,-.836,.96),(x,-.875,.96),.067,rounds=8)
   # Salt-darkened toe. Crust follows each ledge, nowhere crossing a joint.
   r=f.r
   for z,y,h in ((.007,-.921,.077),(.136,-.887,.034),(.217,-.877,.014)):
    for k in range(6):
     x=-.702+k*.28+r.uniform(-.044,.044)
     w=r.uniform(.042,.134) if z<.2 else .067
     if z>.2 and k not in (0,2,5):continue
     points=[]
     for i in range(16):
      t=i/15
      a=x+w*(2*t-1)
      lip=h*(sin(pi*t)**.52)*r.uniform(.46,1.19)
      points.append([(a,y+.011,z-.008),(a,y-.004,z-.003),
                     (a,y-.006,z+.005+lip*.62),(a,y+.006,z+.011+lip)])
     if compact(f):points=[points[i] for i in ((0,8,15) if getattr(f,'lean',False) else (0,3,8,12,15))]
     if getattr(f,'lean',False):
      # The front and the lip of the crust: its back is on the stone, its two ends run out.
      for p,q in zip(points,points[1:]):
       for i in (1,2):f.face('splash',[p[i],q[i],q[i+1],p[i+1]])
     else:f.loft('splash',[p[::-1] for p in points])
     if z<.12:
      for q in range(8):
       a=x+r.uniform(-w,w)*.74
       v=r.uniform(.012,.036)
       width=r.uniform(.006,.026);height=r.uniform(.009,.031)
       if compact(f):
        # Preserve the two material-offset draws of each source tuft.
        r.random();r.random()
        if q%(7 if getattr(f,'lean',False) else 3):continue
        tuft(f,'moss',[(a-width*.5,v-height*.5),(a+width*.5,v-height*.3),
                      (a+width*.26,v+height*.5),(a-width*.34,v+height*.23)],y-.005,.009)
       else:b('moss',a,y-.005,v,width,.009,height,.003)
   for x in (-.366,.359):
    b('iron',x,-.78,.923,.127,.224,.078,.012)
    f.turn('bronze',x,-.781,[(.973,.045),(1.01,.039)],8,game_error=.0019)
    for z,d,y in ((.704,.067,-.897),(.78,.11,-.928)):
     for offset in (-.019,.021):
      thin=r.uniform(.003,.009);u=x+offset
      tuft(f,'smoked',[(u-thin,z+.027),(u+thin,z+.015),(u+.013,z+d),(u-.016,z+d)],y,.008)

def hoist(f,*,joined=False):
 plinth(f);y=.341;z=1.597
 shaft(f,'oak',-.516,.516,y,z,.264)
 shaft(f,'iron',-.888,.953,y,z,.071)
 if f.lod:
  shaft(f,'cord',-.394,.394,y,z,.322)
 elif not joined:
  # Twelve full wraps. The active end comes off the upper inboard tangent.
  count=12*circle(.312,24,'cord')
  lead(f,[(-.372+.744*t,y+.294*cos(12*tau*t),z+.294*sin(12*tau*t)) for t in np.arange(count+1)/count],.062)
 for s in (-1,1):
  x=s*.459
  f.box('oak',s*.607,y,1.265,.158,.236,.632,.015,True)
  f.box('iron',s*.607,y,1.581,.178,.292,.225,.012)
  f.beam('drift',(s*.607,-.307,1.039),(s*.607,y,1.563),.161,.142,.014)
  f.box('iron',s*.607,-.297,1.021,.226,.317,.096,.009)
  f.box('iron',s*.607,y,1.047,.214,.323,.153,.009)
  if not f.lod:
   f.box('drift',s*.607,0,1.003,.219,1.464,.094,.011)
   for v in (-.626,.617):
    f.box('iron',s*.607,v,1.041,.254,.163,.088,.008)
    f.turn('bronze',s*.607,v,[(1.063,.046),(1.111,.039)],8,game_error=.0019)
  shaft(f,'iron',x-s*.082,x+s*.091,y,z,.135)
  shaft(f,'bronze',s*.684,s*.727,y,z,.117)
  shaft(f,'iron',s*.756,s*.816,y,z,.09)
  f.hit(x,y,z,.142,1.,.951)
  wheel_band(f,x,y,z,.405,.474,.049)
  wheel_band(f,x,y,z,.456,.484,.024)
  for i in range(8):
   a=i*tau/8
   f.beam('iron',(x,y+.105*cos(a),z+.105*sin(a)),(x,y+.433*cos(a),z+.433*sin(a)),.057,.059,.005)
   if not f.lod:shaft(f,'bronze',x,x+s*.058,y+.435*cos(a),z+.435*sin(a),.026)
  if not f.lod:
   # Wooden hand crank at one end, pawl on the opposite heel.
   for i in range(30):
    a=i*tau/30;c,t=cos(a),sin(a)
    with f.at(x,y+.491*c,z+.491*t,axes=np.array([[1.,0,0],[0,c,-t],[0,t,c]])):
     if getattr(f,'lean',False):
      a,b,d=.0395,.028,.0235;p=[(-a,-b),(-a,b),(a,b),(a,-b)]
      for (u,v),(U,V) in zip(p,p[1:]):f.face('iron',[(u,v,-d),(u,v,d),(U,V,d),(U,V,-d)])
      for s_ in (-1,1):f.face('iron',[(u,v,s_*d) for u,v in p][::-s_])
     else:f.box('iron',0,0,0,.079,.056,.047,.005)
 if not f.lod:
  f.beam('iron',(-.548,y+.13,1.049),(-.489,y+.316,1.224),.062,.07,.004)
  shaft(f,'bronze',-.733,-.49,y+.129,1.054,.042)
 f.box('iron',.861,y,1.787,.076,.114,.519,.009)
 axle(f,'oak',y,2.003,[(.83,.046),(.95,.061),(1.103,.051),(1.18,.074),(1.2,.064)])
 shaft(f,'bronze',1.191,1.221,y,2.003,.036)

def pin(f,y,z,r,span,*,cheek=None):
 # The 31 mm bronze retainer overlaps the through shaft by 13 mm.
 # Seat its back 5 mm into the actual outer plate, never leave an
 # exposed stretch of plain shank between retainer and shoulder.
 if compact(f) and cheek is not None:span=cheek+.008
 shaft(f,'iron',-span,span,y,z,r)
 if not f.lod:
  for s in (-1,1):shaft(f,'bronze',s*(span-.013),s*(span+.018),y,z,r*.832)

def block(f,y,z,drop=False):
 # Flanges leave 72 mm for the running line, each cheek takes the axle.
 shaft(f,'iron',-.061,.061,y,z,.196)
 for s in [-1,1]:
  shaft(f,'iron',s*.036,s*.068,y,z,.245)
  x=s*(.128 if drop else .213)
  if drop:
   # Shaped cheek, narrower at the neck and forged across the lower axle.
   outline=[(-.096,-.384),(.096,-.384),(.241,-.047),(.218,.163),(.124,.266),(-.124,.266),(-.218,.163),(-.241,-.047)]
   with f.at(x,y,z,pi/2):f.slab('drift',outline,0,.117)
   f.beam('iron',(s*.187,y,z-.326),(s*.187,y,z+.194),.055,.112,.006)
  else:
   f.box('iron',x,y,z,.083,.476,.445,.021)
  shaft(f,'bronze',x,x+s*(.071 if drop else .056),y,z,.145)
  shaft(f,'iron',s*.075,x,y,z,.096)
 pin(f,y,z,.104,.239 if drop else .301,cheek=.2145 if drop else .269)
 if drop:pin(f,y,z-.314,.069,.232,cheek=.2145)
 else:
  for j in (-1,1):
   for s in (-1,1):
    for t in (-1,1):
     shaft(f,'bronze',s*.231,s*.276,y+.161*j,z+.145*t,.031)

def sheave(f,reach=4.65,drop=4.27,*,joined=False):
 # One continuous line from the drum, around two fixed sheaves and the
 # travelling block, returning to its dead end under the outboard arm.
 if not 4.25<=reach<=5.35 or not 3.21<=drop<=5.11:raise ValueError('outside the lifting frame')
 heel=.412;h=4.98;slope=.36;u=atan2(slope,1);H=h+slope*(reach+heel)
 for Y,Z in ((heel,h),(-reach,H)):block(f,Y,Z)
 block(f,-reach,drop,True)
 def arc(y,z,a,b):
  for t in np.linspace(a,b,7 if f.lod else ceil((b-a)/.2)+1 if joined else 25):
   yield (0,y+.223*cos(t),z+.223*sin(t))
 path=[(.372,.635,1.597),*arc(heel,h,0,pi/2-u),*arc(-reach,H,pi/2-u,pi),*arc(-reach,drop,pi,2*pi),(0,-reach+.223,H-.702)]
 if joined:
  # Twelve full turns, continuous and uncapped where the rope departs.
  # Reuse the final tangent as the first station of the loaded run.
  count=12*22
  drum=[(-.372+.744*t,.341+.294*cos(12*tau*t),1.597+.294*sin(12*tau*t)) for t in np.arange(count)/count]
  # The buried tail emerges tangentially from the barrel. Fair the
  # fleet angle into the 72 mm throat of the heel sheave.
  tail=[(-.374,.541,1.521),(-.373,.587,1.538),(-.372,.619,1.562)]
  path[1:1]=[(.025,.635,h-.376),(.004,.635,h-.16)]
  first=len(f.faces['cord']);lead(f,tail+drum+path,.062,running=True)
  if getattr(f,'lean',False):inward(f,'cord',first,lambda p:np.ptp(p[:,0])<.2 and np.hypot(p[:,1]-.341,p[:,2]-1.597).mean()<.292 and abs(p[:,0]).max()<.42)
 else:lead(f,path,.062)
 for s in [-1,1]:
  # Strap from each side across the heel and outboard end of the timber.
  for y,z,dy in [(heel,h,-.581),(-reach,H,.678)]:
   f.beam('iron',(s*.208,y,z),(s*.208,y+dy,z-.435-dy*slope),.084,.248,.009)
   if s<0:pin(f,y+dy,z-.435-dy*slope,.069,.264,cheek=.25)
  f.beam('iron',(s*.084,-reach+.223,H-.711),(s*.084,-reach+.531,H-.548),.045,.073,.004)
 pin(f,-reach+.223,H-.702,.049,.129,cheek=.1065)
 if not f.lod:
  for v in (0,.052,.104):f.turn('cord',0,-reach+.223,[(H-.905+v,.047),(H-.857+v,.046)],7)
 # Swivel shank and return curl in the side view. A bronze keeper on the pin.
 f.turn('iron',0,-reach,[(drop-.568,.071),(drop-.545,.097),(drop-.482,.099),(drop-.441,.053),(drop-.308,.052)],10,game_error=.002)
 f.turn('bronze',0,-reach,[(drop-.461,.071),(drop-.428,.074)],8,game_error=.002)
 pts=[(0,-reach,drop-.508)]
 for a in np.linspace(.16,1.666*pi,19 if f.lod else 25 if compact(f) else 52):
  pts.append((0,-reach-.178*sin(a),drop-.697+.176*cos(a)))
 lead(f,pts,.082,'iron',True)

def davit(f,reach=4.65,drop=4.27):
 joined=compact(f)
 hoist(f,joined=joined)
 sheave(f,reach,drop,joined=joined)
 beam=f.beam
 # The drum sits clear of the post. Two cheek braces and through bolts
 # carry its opposite load back down to the plinth.
 f.box('drift',0,-.423,3.005,.436,.436,4.091,.023,True)
 for s in (-1,1):
  beam('oak',(s*.61,-.307,1.061),(s*.194,-.421,2.273),.192,.196,.016)
  f.box('iron',.197*s,-.423,2.235,.098,.301,.284,.013)
 def arm(y):return 4.545+.36*(.412-y)
 end=-reach+.398
 beam('drift',(0,.401,arm(.401)),(0,end,arm(end)),.35,.424,.027,exposed='crosscut')
 v=-reach+1.061
 beam('drift',(0,-.462,1.81),(0,v,arm(v)-.076),.311,.357,.023)
 for z in [1.136,1.892,2.249,4.729,4.966]:
  ferrule(f,0,-.423,z,.436,.153,game_error=.0024)
  pin(f,-.423,z,.056,.264,cheek=.218+.158*.153)
 for y in (v,-reach+.615,-1.092,.126):
  q=atan2(-.36,1);c,t=cos(q),sin(q)
  # The wrap is turned about the length of the arm, not around vertical.
  with f.at(0,y,arm(y),axes=np.array([[1.,0,0],[0,t,c],[0,-c,t]])):
   f.box('iron',0,0,0,.392,.466,.184,.009)
  pin(f,y,arm(y),.049,.246,cheek=.196)
 # Close, square seizings around the upright foot of the diagonal.
 if not f.lod:
  for k in range(6):
   pts=[];z=2.402+k*.049
   for j in range(4):
    a=j*pi/2
    for t in np.linspace(a,a+pi/2,(3 if getattr(f,'lean',False) else 4) if joined else 6):
     pts.append((.17*cos(a)-.17*sin(a)+.065*cos(t),-.423+.17*sin(a)+.17*cos(a)+.065*sin(t),z))
   first=len(f.faces['cord'])
   if joined:lead(f,[*pts,pts[0]],.049,running=True,closed=True,phase=.049*k)
   else:lead(f,[pts[-1],*pts,pts[0]],.049)
   if joined and getattr(f,'lean',False):inward(f,'cord',first,lambda p:max(abs(p[:,0].mean()),abs(p[:,1].mean()+.423))<.232)
 f.socket('hook',0,-reach,drop-.855)
 f.socket('crank',1.162,.341,2.003)

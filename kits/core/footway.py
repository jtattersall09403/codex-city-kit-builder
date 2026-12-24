"""Worn public edges, rainwater and door transitions. Measured at the finished road datum."""
from fabric import *
RISE=.359
def stone(f,m,w,d,h,traffic=False,back=False):
 # `back` closes the side a wall usually hides: for a coping that is seen from both sides.
 # Spall and scoop the tread where feet turn, protect the back that beds into the wall.
 if f.lod:
  f.box(m,0,0,-h/2,w,d,h)
  return
 a=w/2;b=d/2
 r=f.r;phase=r.uniform(0,tau)
 lip=r.uniform(.017,.029);shift=(r.random(),r.random())
 n=math.ceil(w/(.034 if traffic else .082))
 def profile(x):
  wear=math.exp(-((x-.061)/.384)**2) if traffic else .32
  fiss=.0023*sin(28*x+phase)+.0015*sin(51*x-phase)+.0011*cos(137*x+phase)
  fall=.0027*cos(11*x+phase)+.0012*sin(43*x)+.00079*sin(119*x-phase)
  loss=.013*wear
  l=lip+.72*fiss+.65*loss
  j=max(0,(abs(x)-a+.061)/.061)**2
  B=b-.023*j
  return [(x,B,-h),(x,-B+fiss,-h),(x,-B+fiss,-l*1.58+fall-loss),(x,-B+.31*l+fiss,-.55*l+fall-loss),
          (x,-B+1.11*l+fiss,fall-loss-.005*j),(x,.023,fall*.71-loss*.62+.002*cos(15*x+phase)),
          (x,B-l,.003+fall*.62-.003*j),(x,B,fall-.026)]
 t=[-a]+list(np.linspace(-a+.033,a-.033,n))+[a]
 profiles=[profile(x) for x in t]
 for u,v in zip(profiles,profiles[1:]):
  for i in range(0 if back else 1,len(u)):
   # local axis X. Lower bedding is concealed.
   f.face(m,[u[i-1],v[i-1],v[i],u[i]],shift)
 for e,p in [(-1,profiles[0]),(1,profiles[-1])]:
  c=(p[0][0],0,-h*.57)
  for i in range(len(p)):f.face(m,[c,p[i],p[i-1]][::e],shift)
def stoop(f):
 f.socket('sill',0,0,0)
 for w,d,y,z in [(2.21,.49,-.691,-.134),(1.989,.541,-.195,.004)]:
  with f.at(0,y,z):
   thickness=.397+z
   stone(f,'patina',w,d,thickness,True)
   f.hit(0,0,-thickness*.5-.007,w-.012,d,thickness)
def shoe(f):
 # A fired shoe with flared lip and a hollow mouth.
 def band(a,r):
  return [(r*cos(i*tau/12),-.195-.172*(1-cos(a))+r*sin(i*tau/12)*cos(a),-.172*sin(a)-r*sin(i*tau/12)*sin(a)) for i in range(12)]
 rings=[band(a,r) for a,r in [(0,.112),(.23,.119),(.46,.114),(.81,.11),(1.19,.109),(1.35,.126),(1.51,.127),(1.53,.091),(1.31,.085),(1.06,.082)]]
 f.loft('clay',rings[:-1],cap=False)
 f.loft('shadow',rings[-2:],cap=False)
 f.face('shadow',rings[-1])
def register(lib):
 lib['Stoop']=stoop
 lib['RainShoe']=shoe

def flag(f,m,w,d,*,track=0.,depth=.058,field=False):
 """A single foot or wheel-worn flag. Local zero is the unworn surface.
 Use metre dimensions net of mortar. Track is traffic at this particular stone.
 """
 if m not in ('patina','worn','wet','basalt','freestone','ivory'):
  raise ValueError('Use single-stone grain on a cut flag, never a bonded masonry pattern')
 if min(w,d)<.138 or depth<.032 or not 0<=track<=1:raise ValueError('invalid flag')
 if f.lod:
  f.box(m,0,0,-depth*.5,w,d,depth)
  return
 r=f.r;shift=(r.random(),r.random())
 a,b=w*.5,d*.5
 if f.lean:
  # A flat stone with its own colour and tilt. The joint is the gap to the next, over the bed.
  t=r.uniform(-.0025,.0025);g=.010;uv=[(-a+g,-b+g),(a-g,-b+g),(a-g,b-g),(-a+g,b-g)];return f.face(m,[(x,y,t*x/a) for x,y in uv],shift,uv=uv)
 # The same worn arris is shared by the lip and the falling bevel.
 corners=[(-a,-b),(a,-b),(a,b),(-a,b)]
 edge=[]
 for start,end in zip(corners,corners[1:]+corners[:1]):
  length=math.dist(start,end);n=ceil(length/.031)
  chip=r.uniform(.12,.88)
  for k in range(n):
   t=(k+r.uniform(-.069,.069))/n if k else 0.
   x,y=np.add(start,np.subtract(end,start)*t)
   corner=max(0.,1-min(t,1-t)*length/.052)**2
   loss=.013*math.exp(-((t-chip)*length/.039)**2) if chip<.59 else 0.
   edge.append((x,y,corner,loss))
 tangent=r.uniform(-.0025,.0025);angle=r.uniform(0,tau)
 def point(x,y,z):
  return (x,y,z+tangent*x/a+.00073*cos(19*x+23*y+angle)+.00042*sin(57*x-34*y-angle))
 courses=[]
 for x,y,c,chip in edge:
  n=r.uniform(-.001,.001)
  def cut(inset,z):return point(x*(1-inset/a),y*(1-inset/b),z)
  loss=chip+.011*c
  courses.append([cut(.002+n,-depth),cut(.002+n+.33*loss,-.013-.4*loss),
                  cut(.005+n+loss,-.0028-.22*loss),
                  cut(.011+.81*loss+1.4*n,-.0005-.12*loss)])
 # Carry one UV projection through the dish. Avoid a visible radial grain fan.
 lip=[p[-1] for p in courses]
 inner=[point(.54*x,.54*y,-.003*track+r.uniform(-.00075,.00075)) for x,y,z in lip]
 if f.profile=='game':
  # The wear of a lip is millimetres and the normal map's. The outline keeps its corners and its one lost chip.
  first=[i for i,(_,_,corner,_) in enumerate(edge) if corner>=1];most=max(range(len(edge)),key=lambda i:edge[i][3])
  keep=sorted({*first,*[(i+1)%len(edge) for i in first],*[(i-1)%len(edge) for i in first],*([most] if edge[most][3]>.004 else [])})
  rim=[courses[i] for i in keep]
  for j,p in enumerate(rim):f.face(m,[rim[j-1][0],p[0],p[3],rim[j-1][3]],shift)
  top=[p[3] for p in rim];f.face(m,top,shift,uv=[v[:2] for v in top])
  return
 if field and f.profile=='game':
  # Preserve the corners and spalls at the source stations. Sample longer
  # runs at a coarser pitch. All rings share the same selection, made only
  # after the wear field consumes its seed so the next stone cannot move.
  keep=[i for i,(_,_,corner,chip) in enumerate(edge)
        if i%5==0 or corner or chip>.001]
  courses=[courses[i] for i in keep]
  lip=[lip[i] for i in keep]
  inner=[inner[i] for i in keep]
 for j,p in enumerate(courses):
  q=courses[j-1]
  for h in range(3):f.face(m,[q[h],p[h],p[h+1],q[h+1]],shift)
 center=point(.027,-.016,-.0052*track)
 for j,p in enumerate(lip):
  for tri in ([lip[j-1],p,inner[j]],[lip[j-1],inner[j],inner[j-1]],[inner[j-1],inner[j],center]):
   f.face(m,tri,shift,uv=[v[:2] for v in tri])

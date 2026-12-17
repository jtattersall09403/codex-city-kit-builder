"""Worn public edges, rainwater and door transitions. Measured at the finished road datum."""
from fabric import *
RISE=.359
def stone(f,m,w,d,h,traffic=False):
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
  for i in range(1,len(u)):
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

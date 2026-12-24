"""What the people of Castle Giovesse and the South Watch have built in their yards: a mat shelter, a sledge and a stack of
dug-out stone, and a cargo hidden under mats. Each stands on its own zero and is used from its -y side.
outdoors.py measures them for the furnish check and says where each one stands."""
from fabric import *
from fibre_stock import skin,strand

def _mat(f,P,nu,nv,edge=.018,seed=1.):
 """One woven mat over P(u, v), u and v from 0 to 1, about 14 mm thick, its long edges uneven where the weave has let go."""
 g=[[np.array(P(i/nu,j/nv),float) for j in range(nv+1)] for i in range(nu+1)];run=lambda q:np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 along=run([r[nv//2] for r in g]);rows=[]
 for i in range(nu+1):
  across=run(g[i]);row=[]
  for j in range(nv+1):
   a=g[min(i+1,nu)][j]-g[max(i-1,0)][j];b=g[i][min(j+1,nv)]-g[i][max(j-1,0)];n=np.cross(a,b);n=n/(np.linalg.norm(n)+1e-9);p=g[i][j].copy()
   if i in(0,nu):p+=unit(a)*edge*sin(7.3*j+seed*5+i)
   if j in(0,nv):p+=unit(b)*edge*sin(5.9*i+seed*3+j)
   row.append((p+n*.007,p-n*.007,(across[j],along[i])))
  rows.append(row)
 skin(f,rows,lambda i,j:'rush')

def _pole(f,a,b,d,mat='drift'):
 """A barked pole: two lengths that do not quite line up, thinner at the top."""
 a,b=map(np.array,(a,b));L=np.linalg.norm(b-a);o=unit(np.cross(b-a,[.3,.5,.2]))*(.012*L)
 m=(a+b)/2+o
 f.loft(mat,[[(q+r*(cos(t)*u+sin(t)*v)) for t in np.arange(6)*tau/6] for q,r,u,v in ((p,r,*_ring(b-a)) for p,r in ((a,d*.54),(m,d*.49),(b,d*.42)))])
def _ring(v):
 v=unit(v);u=unit(np.cross(v,[0,0,1] if abs(v[2])<.9 else [0,1,0]));return u,np.cross(v,u)

def _lash(f,x,y,z,r,turns=3,axis=2):
 """Turns of cord round a joint: one ridged sleeve, the lay of the cord in its texture."""
 if f.lod:return
 h=.017*turns;M=np.roll(np.eye(3),axis+1,axis=1) if axis!=2 else np.eye(3)
 with f.at(x,y,z,axes=M):_round(f,'cord',0,0,[(-h,r-.012),*[(-h+2*h*(k+.5)/(2*turns),r+(.007 if k%2==0 else -.003)) for k in range(2*turns)],(h,r-.012)],7)

def _round(f,mat,x,y,rows,n):
 """A small turned thing in as few faces as its outline needs. f.turn carries its own fine rounding."""
 f.loft(mat,[[(x+r*cos(t),y+r*sin(t),z) for t in np.arange(n)*tau/n] for z,r in rows])

def _cord(f,path,r=.011,step=.15):
 """A cord through these points, bent and not kinked."""
 if f.lod:return
 p=np.array(path,float)
 if len(p)>2:
  q=np.vstack((2*p[0]-p[1],p,2*p[-1]-p[-2]));out=[]
  for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
   for t in np.linspace(0,1,max(1,ceil(np.linalg.norm(c-b)/step)),endpoint=False):out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
  p=np.array(out+[p[-1]])
 strand(f,p,r,sides=4)

def _block(f,x,y,z,w,d,h,a=0,mat=None,hit=False):
 """A dressed stone out of a wall: arrises knocked, old mortar on its bed. A corner is lost here and there."""
 q=f.r;c=min(.022,h*.12);mat=mat or ('freestone' if q.random()<.65 else 'patina')
 with f.at(x,y,z,a):
  k=[(q.uniform(.4,1.9)*c,q.uniform(.4,1.9)*c) for _ in range(4)];n=q.randrange(4);k[n]=(c*3.2,c*2.4)
  def ring(s,z):
   out=[]
   for (sx,sy),(p,r) in zip(((-1,-1),(1,-1),(1,1),(-1,1)),k):
    X,Y=sx*(w/2-s),sy*(d/2-s);A,B=(X-sx*p,Y),(X,Y-sy*r);out+=([B,A] if sx*sy>0 else [A,B])
   return [(X,Y,z) for X,Y in out]
  R=ring(0,0);f.loft(mat,[ring(c*.8,0),ring(0,c*.8),ring(0,h-c),ring(c,h)],(q.random(),q.random()),wrap=False)
  if q.random()<.6:f.box('plaster',q.uniform(-.1,.1)*w,q.uniform(-.1,.1)*d,h+.003,w*.62,d*.55,.012,0)
  if hit:f.hit(0,0,h/2,w,d,h)

def shelter(f):
 """Forked drift poles, six rafters, three sagging rush mats lapped down the slope, one rolled and tied up over the way in."""
 W,F,B,H,L=1.62,-1.12,1.12,2.56,2.0;slope=lambda y:H+(L-H)*(y-F)/(B-F)
 for s in(-1,1):
  _pole(f,(s*W+s*.05,F-.03,-.12),(s*W,F,H-.05),.125);f.hit(s*W,F,H/2,.14,.14,H)
  for t in(-1,1):_pole(f,(s*W,F,H-.2),(s*W+t*.13,F+t*.03,H+.2),.075)
  _pole(f,(s*W+s*.04,B+.02,-.1),(s*W,B,L+.1),.105);f.hit(s*W,B,L/2,.13,.13,L)
  _pole(f,(s*W+s*.02,F+.72,.02),(s*W,F+.05,1.36),.075);_pole(f,(s*(W-.02),F-.02,1.5),(s*(W-.62),F,H-.02),.07)
  _pole(f,(s*(W+.09),F-.1,H-.42),(s*(W+.09),B+.1,L-.3),.07)
  _lash(f,s*W,F,H-.09,.092);_lash(f,s*W,F+.05,1.36,.082);_lash(f,s*(W-.62),F,H,.062,axis=0);_lash(f,s*(W-.02),F,1.52,.08);_lash(f,s*W,B,L-.04,.076);_lash(f,s*(W+.03),F,H-.42,.083);_lash(f,s*(W+.03),B,L-.3,.078)
 _pole(f,(-W-.3,F,H+.02),(W+.26,F+.02,H-.01),.1);_pole(f,(-W-.24,B,L+.02),(W+.3,B-.01,L),.09)
 xs=[-1.5,-.94,-.33,.3,.9,1.49]
 for i,x in enumerate(xs):
  dx=.05*sin(i*2.7);_pole(f,(x,F-.3,slope(F-.3)+.11),(x+dx,B+.24,slope(B+.24)+.09),.062)
  for y in(F,B):_lash(f,x+dx*(y>0),y,slope(y)+.055,.066,turns=2,axis=0)
 for y in(-.42,.36):_pole(f,(-W+.02,y,slope(y)+.05),(W-.04,y+.03,slope(y)+.05),.045)
 sag=lambda x:min(abs(x-a) for a in xs)
 def lap(y0,y1,lift,x0,x1,s):
  def P(u,v):
   x=x0+(x1-x0)*u;y=y0+(y1-y0)*v;z=slope(y)+.155+lift-.17*sag(x)-.018*sin(pi*v)*(1+sin(4*x+s))
   if y<F-.24:z-=(F-.24-y)*.9
   return x,y,z
  _mat(f,P,13,5,seed=s)
 lap(.28,1.42,0,-1.7,1.66,1);lap(-.52,.46,.02,-1.66,1.71,2.3);lap(-1.5,-.34,.04,-1.72,.84,3.1)
 # The last mat, over the seat side of the way in, is rolled up and tied.
 f.loft('rush',[[(x,F-.13+.105*k*cos(t),H+.0+.1*k*sin(t)) for t in np.arange(9)*tau/9] for x,k in((.82,.9),(.86,1),(1.25,1.06),(1.7,1),(1.74,.9))])
 for x in(.98,1.55):
  c=[(x+.012*sin(t*3),F-.13+.121*cos(t),H+.121*sin(t)) for t in np.linspace(-pi/2,3*pi/2,9)];_cord(f,c);_cord(f,[(x,F-.13,H-.12),(x+.03,F-.15,H-.24),(x+.01,F-.16,H-.37)],.008)
 # The back is closed by a hanging mat that stones hold down. Its foot is left out for the wind.
 def back(u,v):
  x=-1.56+3.1*u;return x,B+.1+.05*sin(5*x)*v+.12*v*v,L-.02-(L-.05)*v
 _mat(f,back,11,4,seed=4.);f.hit(0,B+.13,L/2,3.1,.1,L)
 for x in(-1.42,-.8,-.1,.55,1.3):_cord(f,[(x,B+.105,L-.07),(x,B-.02,L+.07),(x+.02,B-.075,L-.02),(x,B+.0,L-.09)],.008)
 for i,x in enumerate((-1.3,-.74,-.3,.42,.86,1.36)):_block(f,x,B+.31+.03*sin(i*3),-.03,.24+.05*sin(i*5),.2,.15+.03*cos(i*4),i*1.3,'oldstone')
 for u,v in((-.9,.1),(.35,.5),(1.2,-.1)):
  y=v;_cord(f,[(u,y-.16,slope(y-.16)+.18),(u+.01,y,slope(y)+.185),(u,y+.16,slope(y+.16)+.18)],.009)

def sledge(f):
 """A stone sledge: two adzed runners turned up in front, pegged planks, a hauling cord, and the best stones of the fall."""
 top=.3
 for s in(-1,1):
  x=s*.43;p=[(-1.16,.33,.15),(-1.05,.2,.2),(-.88,.09,.235),(-.62,.02,.255),(0,0,.262),(.7,0,.262),(1.12,.01,.25)]
  f.loft('greyoak',[[(x-.085,y,z+.02),(x-.065,y,z),(x+.065,y,z),(x+.085,y,z+.02),(x+.08,y,z+h-.025),(x+.055,y,z+h),(x-.055,y,z+h),(x-.08,y,z+h-.025)][::-1] for y,z,h in p]);f.hit(x,.05,.15,.17,2.2,.3)
  f.beam('iron',(x-.1,-1.0,.33),(x+.1,-1.0,.33),.026,rounds=3)
 for i,y in enumerate((-.66,-.4,-.13,.14,.42,.69,.94)):
  w=.2+.03*sin(i*2.1);f.box('drift',.02*sin(i*4),y,top-.0,1.18+.05*cos(i*3),w,.055,.008)
  for s in(-1,1):_round(f,'oak',s*.43+.03*sin(i*5+s),y,[(top+.0,.018),(top+.052,.017)],5)
 f.hit(0,.14,top,1.18,1.8,.06)
 z=top+.03
 for x,y,w,d,h,a in((-.33,-.42,.42,.46,.27,.05),(.15,-.46,.46,.4,.29,-.06),(-.3,.12,.5,.5,.28,.02),(.27,.06,.42,.52,.27,.05),(-.22,.66,.52,.42,.29,-.04),(.32,.62,.4,.42,.27,.1)):_block(f,x,y,z,w,d,h,a)
 f.hit(-.02,.11,z+.14,1.08,1.52,.29)
 for x,y in((-.1,-.44),(.0,.1),(.06,.62)):f.box('oak',x,y,z+.305,.6,.05,.03,.005)
 z+=.32
 for x,y,w,d,h,a in((-.12,-.28,.62,.42,.25,.07),(-.2,.3,.44,.46,.27,-.09),(.27,.32,.38,.4,.24,.13)):_block(f,x,y,z,w,d,h,a)
 _block(f,-.14,-.22,z+.26,.38,.3,.21,.4)
 f.hit(-.02,.05,z+.13,.86,1.06,.27);f.hit(-.14,-.22,z+.36,.4,.36,.21)
 for x,y,a in((.27,.24,.4),(.22,.36,-.2)):
  with f.at(x,y,z+.262,a):
   f.beam('iron',(-.13,0,0),(.13,0,0),.02);[f.beam('iron',(s*.13,0,.004),(s*.13,.06,.004),.02) for s in(-1,1)]
 for s in(-1,1):
  _cord(f,[(s*.35,-1.0,.33),(s*.31,-1.07,.24),(s*.24,-1.17,.1),(s*.15,-1.3,.022),(s*.03,-1.44,.017)],.015);_cord(f,[(s*.43+.105*cos(t),-1.0+.03*sin(t*2),.33+.055*sin(t)) for t in np.linspace(0,tau,9)],.013)
 _cord(f,[(.0,-1.43,.02),(-.06,-1.6,.017),(.12,-1.72,.017),(.34,-1.66,.017),(.38,-1.48,.02),(.2,-1.42,.032),(.05,-1.5,.03)],.016)

def stack(f):
 """Squared stones sorted by height and laid two courses high on bearers, one short of a third."""
 for x in(-.42,.44):f.box('greyoak',x,.02,.06,.15,1.08,.13,.016)
 z=.125
 for x,y,w,d,h,a in((-.44,-.24,.5,.44,.26,.02),(.07,-.25,.46,.42,.26,-.03),(.52,-.22,.4,.46,.26,.04),(-.46,.24,.46,.44,.26,-.03),(.03,.25,.48,.46,.26,.02),(.52,.27,.42,.42,.26,-.05)):_block(f,x,y,z,w,d,h,a)
 f.hit(0,0,z+.13,1.42,.98,.27);z+=.275
 for x,y,w,d,h,a in((-.4,-.2,.52,.42,.25,-.05),(.14,-.22,.48,.44,.25,.03),(-.36,.26,.6,.42,.25,.06),(.3,.24,.52,.4,.25,-.02)):_block(f,x,y,z,w,d,h,a)
 f.hit(-.04,.02,z+.12,1.28,.92,.25);_block(f,-.3,-.1,z+.262,.44,.36,.24,.5);f.hit(-.3,-.1,z+.38,.46,.4,.24)
 _block(f,.83,-.42,-.03,.36,.3,.24,.7);f.hit(.83,-.42,.1,.4,.34,.24)

def cargo(f):
 """Two crates and a cask lying between them on bearers, under rush mats roped down to pegs."""
 for x in(-.72,.74):
  f.box('drift',x,.0,.07,.17,1.5,.15,.014)
  for s in(-1,1):_round(f,'oak',x+.02*s,s*.67,[(.1,.024),(.34,.021),(.365,.026),(.38,.018)],8)
 lo=.145;stuff=[(-1.1,-.3,.47,.74),(.5,1.08,.4,.46)]
 for x0,x1,w,h in stuff:
  m=(x0+x1)/2;f.box('shadow',m,0,lo+h/2-.02,x1-x0-.05,2*w-.05,h-.06)
  for s in(-1,1):
   for k in range(3):f.box('drift',m,s*(w-.012),lo+h*(k+.5)/4,x1-x0,.026,h/4-.008,0)
   for x in(x0+.05,x1-.05):f.box('oak',x,s*(w+.012),lo+h*.42,.075,.022,h*.84,0)
  for s,x in((-1,x0),(1,x1)):
   for k in range(3):f.box('drift',x-s*.012,0,lo+h*(k+.5)/4,.026,2*w-.05,h/4-.008,0)
 r=.27
 with f.at(.1,0,lo+r,axes=np.array([[1.,0,0],[0,0,1],[0,-1,0]])):
  _round(f,'oak',0,0,[(-.46,.205),(-.3,.245),(0,r),(.3,.245),(.46,.205)],14)
  for z,q in((-.41,.222),(-.24,.259),(.24,.259),(.41,.222)):_round(f,'iron',0,0,[(z-.02,q),(z+.02,q)],14)
 X=1.12
 K=[(-1.14,.755),(-.31,.76),(-.25,.68),(-.12,.545),(.1,.575),(.3,.52),(.44,.485),(.52,.49),(1.14,.475)];WY=[(-1.14,.5),(-.3,.5),(-.1,.47),(.3,.46),(.5,.43),(1.14,.43)]
 high=lambda x:lo+.02+float(np.interp(x,*zip(*K)));wide=lambda x:float(np.interp(x,*zip(*WY)))
 def cloth(u,v,o=0.):
  """The mat's point u along and v across, laid over the pile: flat on the tops, bent at an edge, hanging past it in folds."""
  x=float(np.clip(u,-X,X));Y=wide(x);y=float(np.clip(v,-Y,Y));a,b=max(abs(u)-X,0),max(abs(v)-Y,0);drop=hypot(a,b)
  k=min(1,drop/.34);fold=.5+.5*(sin(8.3*u+1.7*sin(2.6*u)) if b>=a else sin(9*v+1.3))
  hollow=.045*max(0,sin(pi*(y/Y+1)/2))*max(0,sin(pi*(x+.3)/.8)) if -.3<x<.5 else .012*(1+sin(7*u))*sin(pi*(y/Y+1)/2)
  z=max(high(x)-hollow-drop*.97+.05*k*fold*(b>=a),.17+.05*fold)
  n=np.array([np.sign(u)*a,np.sign(v)*b,0.])/(drop+1e-9);out=.02+k*(.015+.105*fold)
  return np.array([x,y,z])+n*(out+o if drop else 0)+np.array([0,0,o if drop<.05 else o*.3])
 _mat(f,lambda u,v:cloth(-1.55+1.83*u,-1.06+2.02*v),17,12,.03,1.);_mat(f,lambda u,v:cloth(.0+1.5*u,-.88+1.86*v,.016),15,13,.03,2.2)
 def tie(a,b,n=16):
  a,b=map(np.array,(a,b));return [cloth(*(a+(b-a)*t),.03) for t in np.linspace(0,1,n)]
 for x,u in((-.72,-.66),(-.72,-.3),(.74,.72),(.74,.3)):
  c=tie((u,-.74),(u+.05,.74),11);_cord(f,[(x-.02,-.67,.3),*c,(x+.02,.67,.3)],.012)
 _cord(f,tie((-1.4,.06),(1.35,-.05),16),.012)
 for x in(-.72,.74):
  for s in(-1,1):
   _lash(f,x+.02*s,s*.67,.29,.034)
 _cord(f,[(.76,-.69,.27),(.8,-.75,.1),(.86,-.84,.014),(1.02,-.93,.012),(1.2,-.86,.012),(1.22,-.7,.012),(1.08,-.62,.013),(.98,-.72,.03),(1.1,-.83,.03),(1.3,-.8,.013),(1.42,-.66,.012)],.012)
 f.hit(-.68,0,.46,.96,1.08,.9);f.hit(.45,0,.35,1.3,1.0,.68)

PIECES={'mat shelter':('YardMatShelter',shelter,'over'),'stone sledge':('YardStoneSledge',sledge,'store'),'stone stack':('YardStoneStack',stack,'store'),'covered cargo':('YardCoveredCargo',cargo,'store')}
def register(lib):lib.update({k:b for k,b,_ in PIECES.values()})

"""What the people of Castle Giovesse and the South Watch have built in their yards: a mat shelter, a sledge and a stack of
dug-out stone, and a cargo hidden under mats. Each stands on its own zero and is used from its -y side.
outdoors.py measures them for the furnish check and says where each one stands."""
from fabric import *
from fibre_stock import skin,strand

def _mat(f,P,nu,nv,edge=.018,seed=1.,mat='wicker',bind=True):
 """One woven mat over P(u, v), u and v from 0 to 1, about 14 mm thick, its long edges uneven where the weave has let go."""
 g=[[np.array(P(i/nu,j/nv),float) for j in range(nv+1)] for i in range(nu+1)];run=lambda q:np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 along=run([r[nv//2] for r in g]);rows=[]
 for i in range(nu+1):
  across=run(g[i]);row=[]
  for j in range(nv+1):
   a=g[min(i+1,nu)][j]-g[max(i-1,0)][j];b=g[i][min(j+1,nv)]-g[i][max(j-1,0)];n=np.cross(a,b);n=n/(np.linalg.norm(n)+1e-9);p=g[i][j].copy()
   if i in(0,nu):p+=unit(a)*edge*sin(7.3*j+seed*5+i)
   if j in(0,nv):p+=unit(b)*edge*sin(5.9*i+seed*3+j)
   row.append((p-n*.007,p+n*.007,(across[j],along[i])))
  rows.append(row)
 skin(f,rows,lambda i,j:mat)
 if bind and not f.lod:
  # The rim is turned over a cane and whipped with cord: it gives the mat its thickness from the side.
  G=[[(np.array(a)+b)/2 for a,b,_ in w] for w in rows]
  for rim in ([w[0] for w in G],[w[-1] for w in G],G[0],G[-1]):strand(f,np.array(rim),.017,sides=5)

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
 strand(f,p,r,sides=6 if r>=.014 else 4)

def _block(f,x,y,z,w,d,h,a=0,mat=None,hit=False):
 """A stone out of a fallen wall: one face still true, the others split. No two edges are parallel, and one corner is gone."""
 q=f.r;mat=mat or q.choice(('freestone','patina','patina','worn'));lost=q.randrange(4);skew=lambda s:q.uniform(-s,s)
 with f.at(x,y,z,a+skew(.05)):
  base=[]
  for k,(sx,sy) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
   X,Y=sx*w/2+skew(.03*w),sy*d/2+skew(.03*d);c=.3*min(w,d) if k==lost else .035+q.random()*.03
   A,B=(X-sx*c,Y),(X,Y-sy*c*q.uniform(.6,1.2));base+=[B,A] if sx*sy>0 else [A,B]
   m=(X+(-sx)*w*.5,Y) if k%2==0 else (X,Y-sy*d*.5)   # the middle of the next side stands proud or is split back
   base.append((m[0]*(1+(skew(.05) if k%2 else 0)),m[1]*(1+(skew(.05) if k%2==0 else 0))))
  n=len(base);tilt=(skew(.05),skew(.05));top=lambda X,Y:h+tilt[0]*X+tilt[1]*Y
  jag=[skew(.012) for _ in base];mid=[1+skew(.025) for _ in base];e=.012
  rings=[[(X*.975,Y*.975,0) for X,Y in base],[(X*m,Y*m,h*.45+3*g) for (X,Y),m,g in zip(base,mid,jag)],[(X,Y,top(X,Y)-e-abs(g)) for (X,Y),g in zip(base,jag)],[(X*.955,Y*.955,top(X,Y)+g*.25) for (X,Y),g in zip(base,jag)]]
  u=(q.random(),q.random());f.loft(mat,rings,u,cap=False,wrap=False);f.face(mat,rings[0][::-1],u)
  c=(skew(.1)*w,skew(.1)*d);c=(*c,top(*c)-.006)
  for k in range(n):f.face(mat,[rings[3][k-1],rings[3][k],c],u)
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
  _mat(f,P,13,5,seed=s,mat='rush',bind=False)
 lap(.28,1.42,0,-1.7,1.66,1);lap(-.52,.46,.02,-1.66,1.71,2.3);lap(-1.5,-.34,.04,-1.72,.84,3.1)
 # The last mat, over the seat side of the way in, is rolled up and tied.
 f.loft('rush',[[(x,F-.13+.105*k*cos(t),H+.0+.1*k*sin(t)) for t in np.arange(9)*tau/9] for x,k in((.82,.9),(.86,1),(1.25,1.06),(1.7,1),(1.74,.9))])
 for x in(.98,1.55):
  c=[(x+.012*sin(t*3),F-.13+.121*cos(t),H+.121*sin(t)) for t in np.linspace(-pi/2,3*pi/2,9)];_cord(f,c);_cord(f,[(x,F-.13,H-.12),(x+.03,F-.15,H-.24),(x+.01,F-.16,H-.37)],.008)
 # The back is closed by a hanging mat that stones hold down. Its foot is left out for the wind.
 def back(u,v):
  # It falls to the ground and turns in along it, and the stones stand on the turned part.
  x=-1.56+3.1*u;t=v*(L+.3);b=B+.1+.035*sin(5*x)*min(1,v*1.3)
  return (x,b,L-.02-t) if t<L-.08 else (x,b-(t-L+.08)*.95,.06-.04*min(1,(t-L+.08)/.12))
 _mat(f,back,11,9,seed=4.);f.hit(0,B+.13,L/2,3.1,.1,L)
 for x in(-1.42,-.8,-.1,.55,1.3):_cord(f,[(x,B+.105,L-.07),(x,B-.02,L+.07),(x+.02,B-.075,L-.02),(x,B+.0,L-.09)],.008)
 for i,x in enumerate((-1.3,-.74,-.3,.42,.86,1.36)):_block(f,x,B-.09+.03*sin(i*3),.02,.27+.05*sin(i*5),.21,.15+.03*cos(i*4),i*1.3)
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
 # Two ropes over the load, each from runner to runner, hauled tight round the arrises of the upper stones.
 for y in(-.3,.36):
  _cord(f,[(-.54,y,.2),(-.575,y,.36),(-.55,y+.01,.6),(-.47,y+.02,.76),(-.43,y+.02,.89),(-.2,y+.02,.93),(.2,y+.02,.92),(.44,y+.01,.87),(.49,y,.74),(.52,y,.6),(.56,y,.36),(.54,y,.2)],.017)
  for t in(-1,1):_lash(f,t*.43,y,.17,.115,turns=2,axis=1)
 for s in(-1,1):
  _cord(f,[(s*.35,-1.0,.33),(s*.31,-1.07,.24),(s*.24,-1.17,.1),(s*.15,-1.3,.022),(s*.03,-1.44,.02)],.019);_cord(f,[(s*.43+.105*cos(t),-1.0+.03*sin(t*2),.33+.055*sin(t)) for t in np.linspace(0,tau,9)],.013)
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
 """Two crates and a cask lying between them on bearers, under woven mats roped down to pegs."""
 for x in(-.86,-.52,.78):
  f.box('drift',x,.0,.07,.17,1.5,.15,.014)
  for s in(-1,1):_round(f,'oak',x+.02*s,s*.67,[(.1,.024),(.34,.021),(.365,.026),(.38,.018)],8)
 lo=.145;stuff=[(-1.1,-.3,.47,.74),(.5,1.08,.4,.46)]
 for x0,x1,w,h in stuff:
  m=(x0+x1)/2;f.box('shadow',m,0,lo+h/2-.02,x1-x0-.05,2*w-.05,h-.06);f.box('drift',m,0,lo+h-.02,x1-x0-.01,2*w-.01,.024,0)
  for s in(-1,1):
   for k in range(4):f.box('drift',m,s*(w-.012),lo+h*(k+.5)/4,x1-x0,.026,h/4-.008,0)
   for x in(x0+.05,x1-.05):f.box('oak',x,s*(w+.012),lo+h*.49,.075,.022,h*.96,0)
  for s,x in((-1,x0),(1,x1)):
   for k in range(4):f.box('drift',x-s*.012,0,lo+h*(k+.5)/4,.026,2*w-.05,h/4-.008,0)
 r=.27
 with f.at(.1,0,lo+r,axes=np.array([[1.,0,0],[0,0,1],[0,-1,0]])):
  _round(f,'oak',0,0,[(-.46,.205),(-.3,.245),(0,r),(.3,.245),(.46,.205)],14)
  for z,q in((-.41,.222),(-.24,.259),(.24,.259),(.41,.222)):_round(f,'iron',0,0,[(z-.02,q),(z+.02,q)],14)
 # A mat is stiff: it lies flat on a crate, bends over the two long edges and stands out a little at its foot.
 def over(x0,x1,w,top,hang,seed,skew=0.):
  half=w+hang
  def P(u,v):
   x=x0+(x1-x0)*u;t=(2*v-1)*half+skew*(u-.5);a=abs(t);s=1 if t>0 else -1;bow=.012*sin(3.1*x+seed)
   if a<w-.05:return x,t,top+.018+bow*(1-(t/w)**2)
   k=min(1,(a-w+.05)/.12);e=max(0,a-w-.07)      # round the edge, then down
   y=w-.05+.085*sin(k*pi/2);z=top+.018-.085*(1-cos(k*pi/2))
   return x,s*(y+e*.13+.02*sin(7*x+seed)*e/max(hang,.1)),z-e*.985
  return P
 tall=over(-1.21,-.22,.47,lo+.74,.36,1.,.1);low=over(.44,1.17,.4,lo+.46,.2,2.4,-.08)
 _mat(f,tall,6,18,.02,1.);_mat(f,low,5,16,.02,2.2)
 def girth(x,w,top):
  o=w+.045;return [(x-.02,-.67,.3),(x-.01,-o-.05,top*.55),(x,-o,top-.05),(x,-o+.06,top+.04),(x+.01,0,top+.05),(x+.02,o-.06,top+.04),(x+.02,o,top-.05),(x+.02,o+.05,top*.55),(x+.02,.67,.3)]
 _cord(f,girth(-.86,.47,lo+.74),.016);_cord(f,girth(-.52,.47,lo+.74),.016);_cord(f,girth(.78,.4,lo+.46),.016)
 _cord(f,[(-1.27,.02,lo+.5),(-1.24,.02,lo+.77),(-1.1,.02,lo+.8),(-.7,.0,lo+.805),(-.3,.02,lo+.8),(-.19,.03,lo+.74),(-.05,.03,lo+.58),(.14,.02,lo+.56),(.36,.02,lo+.55),(.5,.02,lo+.53),(1.1,.0,lo+.52),(1.22,.0,lo+.48),(1.2,.0,lo+.2)],.014)
 for x in(-.86,-.52,.78):
  for s in(-1,1):_lash(f,x+.02*s,s*.67,.29,.036)
 _cord(f,[(.8,-.69,.27),(.84,-.75,.1),(.9,-.84,.02),(1.06,-.93,.018),(1.24,-.86,.018),(1.26,-.7,.018),(1.12,-.62,.02),(1.02,-.72,.045),(1.14,-.83,.045),(1.34,-.8,.02),(1.46,-.66,.018)],.016)
 f.hit(-.68,0,.46,.96,1.08,.9);f.hit(.45,0,.35,1.3,1.0,.68)

def herbstall(f):
 """The Spice market's herb stall: the arcade's own sale counter and striped cloth on four posts of its own, two shelves behind the seller."""
 import fittings,market_walk
 with f.at(0,-.36,0):market_walk.stall(f)
 for s in(-1,1):
  f.box('patina',s*1.2,.78,.05,.3,.3,.14,.012)
  f.box('oak',s*1.2,.78,1.38,.115,.115,2.56,.008);f.hit(s*1.2,.78,1.3,.14,.14,2.6)
  f.beam('oak',(s*1.2,.72,1.62),(s*1.2,.1,2.06),.07,.085,.005)
 f.box('oak',0,.79,2.64,2.72,.13,.13,.009)
 with f.at(0,.72,2.70):fittings.hood(f)
 for z,d in((.98,.34),(1.46,.27)):
  f.box('cedar',0,.80,z,2.3,d,.042,.004);f.hit(0,.80,z,2.3,d,.05)
  for s in(-1,1):f.beam('oak',(s*1.2,.75,z-.2),(s*.98,.75,z-.02),.05,.05,.003)
 f.box('drift',0,.82,.5,2.28,.035,.82,.004)
 # Pegs along the rail, for bunches hung up to dry.
 if not f.lod:
  for i in range(7):f.beam('cedar',((i-3)*.31,.73,2.33),((i-3)*.31,.6,2.36),.026,rounds=5)
 f.box('oak',0,.79,2.33,2.3,.05,.1,.004)
 f.socket('counter',0,-.36,.892);f.socket('shelf',0,.78,1.0);f.socket('seller',0,.3,0)

def potstall(f):
 """The Spice market's pottery stall: reed mats on barked poles over a stepped bench where pots stand in three rows."""
 W,F,B,H,L=1.34,-.86,.72,2.42,2.06;slope=lambda y:H+(L-H)*(y-F)/(B-F)
 for s in(-1,1):
  _pole(f,(s*W+s*.03,F-.02,-.1),(s*W,F,H+.02),.105);f.hit(s*W,F,H/2,.12,.12,H)
  _pole(f,(s*W+s*.02,B+.02,-.1),(s*W,B,L+.04),.1);f.hit(s*W,B,L/2,.12,.12,L)
  _pole(f,(s*W,F+.55,.05),(s*W,F+.04,1.2),.065);_lash(f,s*W,F,H-.06,.078);_lash(f,s*W,B,L-.05,.075);_lash(f,s*W,F+.05,1.17,.07)
 _pole(f,(-W-.22,F,H+.03),(W+.2,F+.02,H+.01),.085);_pole(f,(-W-.2,B,L+.03),(W+.24,B,L+.02),.085)
 xs=(-1.2,-.41,.38,1.18)
 for i,x in enumerate(xs):_pole(f,(x,F-.28,slope(F-.28)+.1),(x+.03*sin(i*2.7),B+.2,slope(B+.2)+.09),.055)
 def lap(y0,y1,lift,x0,x1,s):
  def P(u,v):
   x=x0+(x1-x0)*u;y=y0+(y1-y0)*v;z=slope(y)+.14+lift-.12*min(abs(x-a) for a in xs)-.015*sin(pi*v)*(1+sin(4*x+s))
   return x,y,z-(max(0,F-.2-y)*.8)
  _mat(f,P,9,4,seed=s,mat='rush',bind=False)
 lap(-.12,.98,0,-1.52,1.49,1);lap(-1.22,.04,.025,-1.49,1.53,2.6)
 # Three steps of boards on stone, the lowest to the street. Large jars stand on the ground beside it.
 for y,z,d in((-.62,.36,.36),(-.27,.62,.36),(.08,.88,.36)):
  for i in(-1,1):f.box('drift' if i<0 else 'oak',.01*i,y+i*.088,z-.024,2.3+.03*i,.172,.048,.005)
  f.hit(0,y,z/2,2.3,d,z)
  f.box('drift',0,y-.145,z-.15,2.2,.03,.2,.003)
  for s in(-1,0,1):_block(f,s*1.0,y+.02,-.03,.24,.27,z-.02,s*.2)
 _mat(f,lambda u,v:(-1.2+2.4*u,B-.06+.02*sin(9*u),.12+(L-.2)*v),8,5,seed=4.)
 f.hit(0,B-.04,1.05,2.4,.06,1.9)
 f.socket('counter',0,.08,.88);f.socket('counter',0,-.27,.62);f.socket('counter',0,-.62,.36);f.socket('seller',1.75,0,0)

PIECES={'mat shelter':('YardMatShelter',shelter,'over'),'stone sledge':('YardStoneSledge',sledge,'store'),'stone stack':('YardStoneStack',stack,'store'),'covered cargo':('YardCoveredCargo',cargo,'store')}
def register(lib):lib.update({k:b for k,b,_ in PIECES.values()});lib.update(SpiceHerbStall=herbstall,SpicePotStall=potstall)

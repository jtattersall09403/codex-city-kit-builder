"""What the people of the reed lodges leave on their decks: eel traps, cut reed for the roof, mooring rope. Metres.

The deck of every lodge is clear at its four corners, 3.3 m out and 2.7 m along, measured on the built city. The way from
the trestle to the door is never used. Each thing is used from its -y side and stands on its own zero.
"""
import random
from math import cos,pi,sin,tau
import numpy as np
from fibre_stock import skin,strand
from yardwares import _cord,_lash
def _trap(f,x,y,z,a,L=.92,r=.17,tilt=0.):
 """A woven eel trap: a long basket, a mouth turned inward and a hoop at each third."""
 n=7 if f.lod else 12;c,s=cos(a),sin(a);ct,st=cos(tilt),sin(tilt);q=f.r.random()*tau
 P=lambda t,u,R:(x+c*t*ct-c*st*R*sin(u)-s*R*cos(u),y+s*t*ct-s*st*R*sin(u)+c*R*cos(u),z+t*st+ct*R*sin(u))
 rows=[(0,r*.55),(.05,r*.93),(.3,r),(.62,r*.88),(.86,r*.5),(1.,r*.3)]
 g=[[P(t*L,q+j*tau/n,R*(1+.02*sin(3*j+9*t))) for j in range(n+1)] for t,R in rows]
 at=lambda k,j:(j/n*tau*r*1.5,rows[k][0]*L*1.5)
 for k in range(len(rows)-1):
  for j in range(n):
   i=j+1;f.face('wicker',[g[k][j],g[k][i],g[k+1][i],g[k+1][j]][::-1],uv=[at(k,j),at(k,i),at(k+1,i),at(k+1,j)][::-1])
 inner=[P(.24*L,q+j*tau/n,r*.2) for j in range(n+1)]
 for j in range(n):f.face('wicker',[g[0][j],g[0][j+1],inner[j+1],inner[j]],uv=[at(0,j),at(0,j+1),at(2,j+1),at(2,j)])
 f.face('shadow',inner[:-1]);f.face('wicker',g[-1][:-1][::-1])
 if f.lod:return
 for t,R in ((.05,r*.95),(.36,r*1.0),(.68,r*.84),(.97,r*.34)):strand(f,np.array([P(t*L,k*tau/14,R+.006) for k in range(15)]),.011,sides=4)
def _coil(f,x,y,r=.2,turns=3,cord=.019):
 """Rope laid down in rising turns, its end left loose."""
 p=[]
 for k in range(turns*11+1):
  t=k/11;q=r-.028*(int(t)%2)+f.r.uniform(-.006,.006);p.append((x+q*cos(t*tau),y+q*sin(t*tau),cord+.03*t))
 p+=[(x+r*1.35,y+r*.5,cord+.02),(x+r*1.7,y+r*.9,cord)]
 strand(f,np.array(p),cord,sides=4 if f.lod else 6)
def traps(f):
 """Two traps out of the water and a third on top of them."""
 _trap(f,-.42,-.12,.17,.06);_trap(f,.4,.23,.165,pi+.13,.86,.165);_trap(f,-.33,.06,.455,-.12,.8,.15,.03);f.hit(0,.05,.29,.94,.66,.58)
def reed(f):
 """Three bundles of cut reed, tied twice each, waiting for the thatcher."""
 for y,z,a in ((-.17,.125,.05),(.12,.12,-.07),(-.03,.33,.1)):
  c,s=cos(a),sin(a);n=6 if f.lod else 9;R=[.13,.118,.108,.125];X=[-.56,-.24,.22,.6];e=f.r.random()*tau
  g=[[(x*c-r*cos(e+j*tau/n)*s,y+x*s+r*cos(e+j*tau/n)*c,z+r*.92*sin(e+j*tau/n)) for j in range(n+1)] for x,r in zip(X,R)]
  for k in range(3):
   for j in range(n):f.face('rush',[g[k][j],g[k][j+1],g[k+1][j+1],g[k+1][j]][::-1],uv=[(j*.09,X[k]),(j*.09+.09,X[k]),(j*.09+.09,X[k+1]),(j*.09,X[k+1])][::-1])
  for w in (g[0][:-1],g[-1][:-1][::-1]):f.face('rush',w)
  if f.lod:continue
  for k in range(9):
   t=f.r.random()*tau;q=.1*f.r.random();x=.58;b=(x*c-q*cos(t)*s,y+x*s+q*cos(t)*c,z+q*sin(t));l=f.r.uniform(.05,.16);f.beam('straw',b,(b[0]+l*c,b[1]+l*s+f.r.uniform(-.02,.02),b[2]+f.r.uniform(-.02,.02)),.011,rounds=4)
  for x,r in ((-.3,.123),(.26,.113)):strand(f,np.array([(x*c-r*cos(t)*s,y+x*s+r*cos(t)*c,z+r*.94*sin(t)) for t in np.arange(12)*tau/11]),.012,sides=4)
 f.hit(0,-.02,.23,1.14,.55,.46)
def rope(f):
 """A coil of mooring rope with a trap set down beside it."""
 _coil(f,-.22,-.03);_trap(f,.12,.27,.15,-.35,.7,.15)
 with f.at(.43,.16,0,-.35):f.hit(0,0,.15,.72,.3,.3)
STOCK=dict(LodgeTraps=traps,LodgeReed=reed,LodgeRope=rope)
CORNERS=((-3.3,-2.62,.95),(3.3,-2.62,-.95),(-3.25,2.75,2.3),(3.25,2.75,-2.3))
def install(lib,put,homes):
 """homes: [x, y, z, yaw] of each lodge. Two corners each, never the same pair of things at two neighbours."""
 lib.update(STOCK);keys=list(STOCK)
 for n,(x,y,z,a) in enumerate(homes):
  q=random.Random(f'lodge {n}');c,s=cos(a),sin(a)
  for m,k in enumerate(((n%2),2+(n//2)%2)):
   u,v,t=CORNERS[k];put(keys[(n+m*(1+n//3%2))%3],round(x+u*c-v*s,3),round(y+u*s+v*c,3),z,round(a+t+q.uniform(-.12,.12),3),'Saxhleel')

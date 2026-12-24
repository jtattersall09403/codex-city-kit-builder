"""Pots, tubs and stone troughs with bare earth in them, by the doors and blank walls of Gideon. The plants are the game's own: draft/plants.json.

Where each stands is street-pots.json, found once from the built city by the free wall beside each door and under windowless bays: [key, x, y, z, turn].
"""
import json
from math import cos,pi,sin,tau
from pathlib import Path

SOIL=dict(StreetPotRound=.40,StreetPotTall=.55,StreetTub=.34,StreetTrough=.37)      # height of the earth over the foot
def _soil(f,r,z,n=10):
 q=f.r;ring=[(r*cos(i*tau/n),r*sin(i*tau/n),z-.012+q.uniform(-.006,.006)) for i in range(n)];top=(q.uniform(-.03,.03),q.uniform(-.03,.03),z+.022)
 for i in range(n):f.face('earth',[ring[i],ring[(i+1)%n],top])
def _thrown(f,m,rows,wall,down,n=16):
 """A thrown pot: the outside, a rounded lip and the inside as far as the earth. A thumb's unevenness, never a second one alike."""
 q=f.r;n=9 if f.lod else n;p=q.random()*tau;w=lambda t,z:1+.007*cos(2*t+p+3*z)
 ring=lambda z,r:[(r*w(t,z)*cos(t),r*w(t,z)*sin(t),z) for t in (i*tau/n for i in range(n))]
 z,r=rows[-1];f.loft(m,[ring(*v) for v in rows]+[ring(z+.006,r-wall*.45),ring(z-.004,r-wall),ring(down,r-wall-.008)],(q.random(),q.random()),cap=False)
def pot(f):
 _thrown(f,'fired',[(0,.17),(.03,.178),(.2,.236),(.36,.262),(.385,.27),(.4,.296),(.455,.3),(.47,.288)],.03,.37);_soil(f,.262,SOIL['StreetPotRound']);f.hit(0,0,.235,.54,.54,.47)
def jar(f):
 _thrown(f,'smoked',[(0,.15),(.03,.16),(.22,.232),(.4,.25),(.5,.226),(.555,.2),(.575,.222),(.61,.226),(.625,.218)],.026,.52);_soil(f,.196,SOIL['StreetPotTall']);f.hit(0,0,.31,.46,.46,.62)
def tub(f):
 n=14;rows=[(0,.262),(.2,.3),(.4,.318)]
 f.loft('greyoak',[[(r*cos(i*tau/n),r*sin(i*tau/n),z) for i in range(n)] for z,r in rows],cap=False)
 f.loft('greyoak',[[(r*cos(i*tau/n),r*sin(i*tau/n),z) for i in range(n)][::-1] for z,r in ((.3,.28),(.4,.286))],cap=False)
 for i in range(n):
  a,b=i*tau/n,(i+1)*tau/n;f.face('endgrain',[(.318*cos(a),.318*sin(a),.4),(.318*cos(b),.318*sin(b),.4),(.286*cos(b),.286*sin(b),.4),(.286*cos(a),.286*sin(a),.4)])
 for z,r in ((.075,.283),(.31,.316)):f.loft('iron',[[(q*cos(i*tau/n),q*sin(i*tau/n),h) for i in range(n)] for h,q in ((z-.02,r-.004),(z-.018,r+.006),(z+.018,r+.009),(z+.02,r-.002))],cap=False)
 _soil(f,.292,SOIL['StreetTub'],n);f.hit(0,0,.2,.6,.6,.4)
def trough(f):
 """A mason's trough, 1.3 m long, its back to a wall: cut from one block, a sunk panel in front, a corner knocked off."""
 q=f.r;L,W=.65,.225
 def ring(z,l,w,c):return [(-l+c,-w,z),(l-c,-w,z),(l,-w+c,z),(l,w,z),(-l,w,z),(-l,-w+c,z)]
 for s in (-1,1):f.box('patina',s*.43,.0,.045,.2,.38,.09,.008)
 f.loft('freestone',[ring(.085,L-.03,W-.02,.02),ring(.1,L-.012,W-.008,.024),ring(.4,L,W,.026),ring(.432,L-.004,W-.004,.03),ring(.44,L-.014,W-.014,.03)],cap=False)
 f.face('freestone',ring(.085,L-.03,W-.02,.02)[::-1])
 # The rim is flat and as thick as a hand; the inside goes down to the earth.
 a,b=ring(.44,L-.014,W-.014,.03),ring(.436,L-.085,W-.075,.02);d=ring(SOIL['StreetTrough']-.03,L-.095,W-.085,.02)
 for i in range(6):j=(i+1)%6;f.face('freestone',[a[i],a[j],b[j],b[i]]);f.face('freestone',[b[i],b[j],d[j],d[i]])
 if not f.lod:
  # Raised fillets make the panel.
  for z in (.165,.345):f.box('freestone',0,-W-.001,z,1.04,.03,.026,.006)
  for x in (-.507,.507):f.box('freestone',x,-W-.001,.255,.026,.03,.154,.006)
 z=SOIL['StreetTrough'];m=[(-.558,-.144),(-.2,-.146),(.2,-.146),(.558,-.144),(.558,.144),(.2,.146),(-.2,.146),(-.558,.144)];top=(q.uniform(-.1,.1),0,z+.02);g=[(x,y,z-.014+q.uniform(-.006,.006)) for x,y in m]
 for i in range(8):f.face('earth',[g[i],g[(i+1)%8],top])
 f.hit(0,0,.22,1.3,.45,.44)
STOCK=dict(StreetTrough=trough,StreetPotRound=pot,StreetPotTall=jar,StreetTub=tub)
def install(lib,put,path='plans/street-pots.json'):
 lib.update(STOCK);rows=json.loads(Path(path).read_text())
 for k,x,y,z,a in rows:put(k,x,y,z,a,'Street pots')
 return rows

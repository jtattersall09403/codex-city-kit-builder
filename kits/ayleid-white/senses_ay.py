"""The Orma's standing stones, worn at hand or heel, and one later iron chest.

Origin under the middle of a piece, +Y facing a user. A few centimetres of
bearing are reserved around all overhanging lips. Measurements in metres.
"""
import math
import numpy as np

from lite import craft
from lite.mesh import Mesh
from stock import ORT, WORN, SILVER, slab


def bench(width=2.35, depth=.91, high=.70):
    """The seat bends round a ring, its outer edge rising into a low back."""
    m = Mesh()
    X = np.linspace(-1.,1.,21)
    curve = .28*depth*X*X
    rows = ((.21,0),(.23,.35),(.25,.52),(.214,.61),(.14,.64),(-.07,.62),
            (-.22,.64),(-.27,.73),(-.30,.91),(-.34,.99),(-.40,1.),(-.46,.91),(-.46,0))
    G = np.array([np.stack([X*width/2,curve+y*depth,high*z*(1-.12*X**8)],1) for y,z in rows])
    for a,b,mat in ((0,3,ORT),(3,10,WORN),(10,12,ORT)):
        P = G[a:b+1]
        m.grid(mat,P,np.stack([P[...,0],P[...,2]-P[...,1]],-1)/3.2,1.,True,back=True)
    for i in (0,-1):
        P = G[:,i]
        m.poly(ORT,P if i==-1 else P[::-1])
    for x in (-.38,0.,.38):
        m.solid((x*width,depth*((x*2)**2*.28-.09),high*.32),(width*.31,depth*.63,high*.64))
    return m


def bars(n=7, width=1.94, high=2.12):
    """A graded comb of resonating stone bars resting in cut sockets."""
    m = Mesh()
    slab(m,ORT,-width/2,-.34,width/2,.34,0,.36,.067)
    m.solid((0,0,.18),(width,.68,.36))
    for i,x in enumerate(np.linspace(-width*.41,width*.41,n)):
        top = high-(high-.84)*.69*i/(n-1)
        r = min(.089,.35*width/n)
        m.lathe(WORN,(x,0,0),[(r*1.3,.34),(r*1.26,.40),(r,.45),
                              (r*.82,top-.15),(r*1.2,top-.024),(r*1.16,top),
                              (r*.84,top),(r*.53,top-.09),(.001,top-.17)],
                12,[.58,.9,.75,.84,.97,1.15,.84,.29,.06])
        # A blind hand can count the pitch at the foot of each bar.
        for j in range(1+i%3):
            z = .48+.068*j
            m.lathe(ORT,(x,0,0),[(r*.94,z),(r*1.23,z+.021),(r*.95,z+.049)],10,.67)
        slab(m,ORT,x-.048,.087,x+.048,.266,.348,.388,.009,.63)
        m.solid((x,0,(top+.36)/2),(2*r,2*r,top-.36))
    return m


def low_table(width=1.64, depth=.95, high=.58):
    """Low common stone. A square bearing on a slightly bulging foot."""
    m = Mesh()
    m.lathe(ORT,(0,0,0),[(width*.33,0),(width*.35,.10),(width*.27,.19),(width*.32,high-.14)],18,1.,.68)
    slab(m,WORN,-width/2,-depth/2,width/2,depth/2,high-.16,high,.071,under=True)
    m.solid((0,0,(high-.14)/2),(.58*width,.42,high-.14))
    m.solid((0,0,high-.075),(width,depth,.15))
    return m


def niche(width=1.18, depth=.60, high=.88):
    """The projecting sill of a hand hollow, with room for two soft shoes."""
    m = Mesh()
    slab(m,ORT,-width*.4,-depth*.42,width*.4,depth*.42,0,high-.11,.058)
    slab(m,WORN,-width/2,-depth/2,width/2,depth/2,high-.15,high,.043,under=True)
    m.solid((0,0,high/2),(.84*width,.87*depth,high))
    return m


def bed(width=2.06, depth=.89, high=.32):
    """A shallow oval rest hollowed at the shoulder."""
    m = Mesh()
    m.lathe(ORT,(0,0,0),[(width*.42,0),(width*.5,high*.44),(width*.48,high*.84),
                          (width*.43,high),(width*.38,high*.95),(.02,high*.78)],24,.9,depth/width)
    m.solid((0,0,high*.43),(.86*width,.78*depth,high*.86))
    return m


def feel(high=.78):
    """A narrow neck into which a finger fits to change the hum."""
    m = Mesh()
    m.lathe(WORN,(0,0,0),[(r,z*high) for r,z in ((.18,0),(.20,.08),(.288,.37),(.265,.56),(.08,.86),(.085,.97),
                          (.065,1.),(.042,.97),(.046,.84),(.174,.5),(.01,.16))],15,.86,.9)
    m.solid((0,0,high*.37),(.44,.4,high*.74))
    return m


def chest(width=1.3, depth=.81, high=.82):
    """The Conclave's later iron strongbox with waterproof folded edges."""
    m = Mesh()
    a,b = width*.46,depth*.45
    for h,z in ((high*.72,high*.36),(.18*high,high*.84)):
        craft.member(m,(-a,0,z),(a,0,z),b*2,h,SILVER,"plate",end="plate",arris=.024,col=.30)
    for x in (-a,-a*.54,a*.54,a):
        craft.bent(m,[(x,-b-.017,.018),(x,-b-.017,high*.91),(x,-b+.04,high*.96),
                      (x,b-.04,high*.96),(x,b+.017,high*.91),(x,b+.017,.018)],
                   .074,.038,SILVER,"strap",up=(1,0,0),arris=.005,col=.59)
    for z in (high*.095,high*.68,high*.82):
        for sign in (-1,1):
            craft.member(m,(-a-.03,sign*b,z),(a+.03,sign*b,z),.046,.055,SILVER,"bar",arris=.004,col=.52)
    craft.member(m,(0,b+.027,high*.49),(0,b+.027,high*.93),.16,.04,SILVER,"worn",up=(0,1,0),col=.65)
    # Hinge knuckles straddle the lid joint. The hasp folds over an
    # iron staple with a loose drop ring on the visitor's side.
    for q in (-1,1):
        x = q*.54*a
        for i in (-1,0,1):
            craft.turned(m,(x+i*.073,-b-.03,.735*high),(1,0,0),
                         [(-.035,.033),(.035,.033)],SILVER,"bar",8,.8)
        for t in (1.,1/.54):
            for z in (.18,.54,.85):
                craft.pin(m,(x*t,-b-.034,z*high),(x*t,b+.034,z*high),
                          .018,SILVER,"worn")
        craft.member(m,(q*a,-b+.02,.735*high),(q*a,b-.02,.735*high),
                     .032,.036,SILVER,"bar",col=.76)
    craft.turned(m,(0,b+.015,.62*high),(0,1,0),[(0,.06),(.10,.057)],SILVER,"bar")
    angles = np.linspace(0,math.tau,20)
    craft.bent(m,[(.085*math.sin(t),b+.092,.62*high-.095+.086*math.cos(t))
                  for t in angles],.03,.033,SILVER,"worn",up=(0,1,0),arris=.005)
    craft.pin(m,(0,b,.62*high),(0,b+.115,.62*high),.032,SILVER,"worn")
    m.solid((0,0,.47*high),(width,depth,.94*high))
    return m

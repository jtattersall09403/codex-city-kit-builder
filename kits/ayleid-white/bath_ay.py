"""The high-water mark on bath columns, a scale coping and a hood for a descent.

Metres. Sit columns on the flooded floor with waterline measured up from
that floor. Set the rim at its footing, the porch at its dry threshold.
"""
import math

import numpy as np

import bays
import works_ay as W
from halls import Place
from lite import cliff
from lite.mesh import Mesh
from stock import TRIM, WHITE, slab, unit


def _weed(m, p, d, width, drop, g):
    """Crests of torn weed folded over stone, damp ends below."""
    t = np.array([-d[1], d[0], 0.])
    a = np.array(p)+.045*d
    cover = bays.m_cover(m)
    for _ in range(5):
        centre = a+t*g.uniform(-.52, .52)*width
        side = width*g.uniform(.19, .43)*t
        cliff.card(cover, centre-side, centre+side, d*.073-(0.,0.,g.uniform(.48,1.)*drop),
                   "moss", bow=.03, N=unit(d+(0.,0.,.73)))
        cliff.card(cover, centre-side, centre+side, -.46*width*d, "moss", N=(0.,0.,1.))


def coping(r=12., wide=1.5, seed=0, weed=False):
    """One fifteen-degree sector. Two offset courses of scales under the lip."""
    m = W.rim(r, wide)
    g = bays.rng(f"rim-weed{seed}")
    R = r+wide
    for row in range(2):
        for i in range(6):
            a = math.pi/12*((i+.25+.5*row)/6-.5)
            d = np.array([math.cos(a), math.sin(a), 0.])
            t = np.array([-d[1], d[0], 0.])
            levels = []
            for z, w, nose in ((0.,.0,.158), (.115,.231,.179), (.275,.304,.138), (.40,.31,.0)):
                side = np.array([-w,0.,w])
                out = np.array([.0,nose,.0]) if w else np.full(3,nose)
                levels.append((R+out[:,None])*d+side[:,None]*t+(0.,0.,.225+row*.237+z))
            p = np.array(levels)
            uv = np.stack([p @ t/4+i*.16,.007+(p[...,2]-.225)*.175],-1)
            tone = np.array([[.49]*3,[.56,1.12,.64],[.59,1.,.63],[.37,.53,.37]])
            for half in (slice(0,2),slice(1,3)):
                m.grid(TRIM,p[:,half],uv[:,half],tone[:,half])
    # A forked leaf cut shallow into each walking slab.
    for sign in (-1,1):
        for offset in (0.,.63):
            path = [(R-.08-offset,.0,1.), (R-.35-offset,.078*sign,1.),
                    (R-.56-offset,.265*sign,1.),(R-.67-offset,.48*sign,1.)]
            W._rib(m,path,(0.,0.,1.),.083,.012,stone=True)
    # Seal the undercut between the moulding and the face on both sides.
    for radius, step, z in ((r,-.07,.88), (R+.02,.07,.86)):
        W.ringband(m, TRIM, radius, z, radius+step, z, -math.pi/24, math.pi/24, 3,
                   (.08,.10),.59)
        p,u,c,n = m.parts[TRIM].pop()
        m._put(TRIM,p[:,::-1],u[:,::-1],c[:,::-1],-n[:,::-1])
    if weed:
        for x, sign in ((R+.065,1.),(r-.07,-1.)):
            _weed(m, (x,g.uniform(-1.,1.),1.022), np.array((sign,0.,0.)), 1.15,
                  g.uniform(.51,1.2), g)
    return m


def lily(height=7.4, r=.40, broken=0., lean=1., waterline=3., seed=0):
    """A leaning shaft and wet knee. The open bud has a taller inner whorl."""
    m = W.column(height,r,broken,seed)
    g = bays.rng(f"lily{seed}")
    if not broken:
        for i in range(12):
            a = math.tau*i/12
            d = np.array([math.cos(a),math.sin(a),0.])
            side = np.array([-d[1],d[0],0.])
            reach = g.uniform(.38,.63) if i%2 else g.uniform(.69,.93)
            layers = []
            for z, y, w, depth in ((-.53,1.32,.21,.18),(-.12,2.04,.54,.32),
                                   (reach*.28,2.09,.44,.24),(reach*.73,2.05,.23,.17),(reach,2.23,0.,0.)):
                if z > 0:
                    y += (.39 if i%2 else -.90)*z/reach
                p = np.array([-w,0.,w])[:,None]*side
                p += np.array([y,y+depth,y])[:,None]*d
                layers.append((0.,0.,height+z)+p*r)
            p = np.array(layers)
            uv = np.stack([p @ side/4+i*.13,.009+(p[...,2]-height+.54)*.075],-1)
            m.grid(TRIM,p,uv,np.broadcast_to([.61,1.,.72],(5,3)))
            m.grid(TRIM,p,uv,.71,back=True)
    for rows in m.parts.values():
        for p,_,c,_ in rows:
            h = p[...,2]-waterline
            stains = .04*np.sin(17*p[...,0]+seed)+.16*np.cos(8*p[...,1])
            c *= np.interp(h-stains,[-.6,.12,.56,1.25],[.41,.57,.81,1.])[...,None]
    for i in range(7):
        a = math.tau*(i+g.uniform(0.,.64))/7
        d = np.array([math.cos(a),math.sin(a),0.])
        h = min(broken-.28 if broken else height,waterline+g.uniform(.02,.64))
        _weed(m, d*r+(0.,0.,h), d, .35, .73, g)
    # Tilt the carving, weed and collision in one shear.
    for rows in m.parts.values():
        for p,_,_,n in rows:
            p[...,0] += lean*p[...,2]/height
            n[...,2] -= lean*n[...,0]/height
            n[:] = unit(n)
    m.boxes.clear()
    top = broken or height
    m.hull(np.array([(z*lean/height+x*r,y*r,z) for z in (0.,top)
                     for x,y in ((1,1),(1,-1),(-1,-1),(-1,1))]))
    return m


def porch(P, x, y, z, turn, key="AyLeaf"):
    """Square stair house, vault carried forward to cover the landing on +Y."""
    Q = Place("porch")
    s = bays.B/2+.5
    Q.put("AyWallDoor", lambda: bays.wall("door"), 0, s, 0)
    for t, a, b in ((math.pi/2,-s,0),(-math.pi/2,s,0),(math.pi,0,-s)):
        Q.put("AyWallArch0", lambda: bays.wall("arch"), a,b,0,t)
    for a,b,t in ((1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,-math.pi/2)):
        Q.put("AyPierOut", lambda: bays.pier("out"), a*(s-.25), b*(s-.25), 0,t)
    Q.put("AyPorchRoof", porch_roof, 0,0,bays.H)
    Q.put("AyPorchFoot", porch_foot,0,0)
    Q.put(key, W.leaf, 0,s-.3,.02)
    P.add(Q,(x,y,z),turn)


def porch_foot():
    """Foundation, landing and fluted supports at the forward corners."""
    m = Mesh()
    slab(m,TRIM,-2.15,-2.15,2.15,3.32,-1.48,0.,.025,row=bays.band("plain"))
    m.solid((0.,.585,-.74),(4.3,5.47,1.48))
    for s in (-1,1):
        m.add(W.column(4.35,.224), (s*1.61,2.96,0.))
    return m


def porch_roof(span=4.7, length=5.9, rise=1.23):
    """A pointed, folded shell with a heavy rim, mirroring the leaves on the bath."""
    m = Mesh()
    slab(m,TRIM,-span/2,-2.27,span/2,length-2.27,-.17,.08,.04,
         row=bays.band("wells"),under=True)
    m.solid((0,length/2-2.27,-.045),(span,length,.25))
    for sign in (-1,1):
        for j in range(6):
            a = length*j/6-2.27
            rows = []
            for u in (0.,.24,.5,.76,1.):
                z = .05+rise*(1-(1-u)**2)
                x = sign*span*.5*math.sin(u*math.pi/2)
                rows.append([(x,a+v*length/6,z+.126*math.sin(v*math.pi)*(1.-u)) for v in (0.,.5,1.)])
            p = np.array(rows)
            uv = np.stack([p[...,1]/4,p[...,0]/4],-1)
            m.grid(WHITE,p,uv,np.broadcast_to([.78,1.,.78],(5,3)),back=sign>0)
            for j2,y in ((0,-1),(2,1)):
                if (j==0 and y<0) or (j==5 and y>0):
                    edge = p[:,j2]
                    polygon = [*edge,(0.,edge[0,1],.05)]
                    m.poly(WHITE,polygon if sign*y>0 else polygon[::-1],col=.81)
                    W._rib(m,edge+(0.,.035*y,-.04),(0.,y,0.),.19,.16,stone=True)
    return m


def drowned_arch(seed=0, sink=2.05):
    """An earthed arch with its foot below the flooded roadbed.

    Seat at +.35 above water, 6.3 metres on centre. The stems splay into
    the spandrel. Their wet sides wear a darker stain under the flood line.
    """
    m = W.causeway(seed=seed)
    for sign in (-1.,1.):
        x = sign*3.15
        xa,xb = sorted((x,x-sign*.74))
        slab(m,TRIM,xa,-2.23,xb,2.23,-sink,-.66,.054,.52,row=bays.band("mould"))
        m.solid(((xa+xb)/2,0.,-(sink+.66)/2),(.74,4.46,sink-.66))
        for out in (-1.,1.):
            d = np.array((0.,out,0.))
            for i in range(3):
                # A fork of stone divides above the joint between two bays.
                w = (.19,.72,1.38)[i]
                path = [(x-sign*u,2.028*out,z) for u,z in
                        ((.14,-.84),(.11,.45),(.126,2.7),(.16,3.51),
                         (.19+.25*w,4.22),(w,5.19))]
                W._rib(m,path,d,.184,.185,stone=True)
    m.shade(lambda p,n: np.interp(p[:,2],[-1.2,-.21,.14,.96],[.45,.61,.74,1.])[:,None])
    return m


def tangle(seed=0):
    """A reach of root descending from the earthen crown towards the marsh."""
    from lite import climber
    from lite.mesh import Face
    from stock import FOLIAGE, LEAF, leaf
    m = W.drape(4,seed+3,(1.3,5.7),2.83)
    look = climber.Look(cells=leaf.cells(FOLIAGE),leaf=LEAF,stem=TRIM,
                        full=.67,flower=.11,size=1.45)
    face = Face((-3.15,0,-5.8),(3.15,0,-5.8),(-3.15,0,0),(3.15,0,0))
    start = (.14,2.3,1.05)[seed%3]
    climber.spill(m,face,start,start+3.68,look,drop=3.9,over=.24,seed=10+seed)
    return m


def flight(w=3., rise=1.):
    """A stair with shallow arches on the cheeks, founded to the first riser."""
    m = W.steps(w,rise)
    length = round(rise/.166)*.32
    for sign in (-1.,1.):
        # Rake the stems of the inner cheeks towards each tread.
        for z, offset in ((.33,.0), (rise+.03,length*.5)):
            for k in range(2):
                a = np.linspace(-math.pi/2,math.pi/2,7)
                along = -length+offset+(k+.5)*length/4+.228*np.sin(a)
                height = z-.31+.31*np.cos(a)
                path = np.column_stack((sign*(w/2+.335)+0*a,along,height))
                W._rib(m,path,(sign,0.,0.),.078,.046,stone=True)
        _weed(m, (sign*(w/2+.34),-.36,rise+.135), np.array((sign,0.,0.)), .73,.89,
              bays.rng(f"cheek{sign}"))
    return m

def threshold(width=3.75):
    """Staggered flags set into the soil below the lowest step."""
    m = Mesh()
    for i in range(3):
        y = -.91*(i+1)
        for j in range(3):
            x = width*(j/3-.5)
            slab(m,WHITE,x,y,x+width/3,y+.91,-.28,.09-.025*i,.017,.82)
        m.solid((0.,y+.455,-.095-.0125*i),(width,.91,.37-.025*i))
    return m

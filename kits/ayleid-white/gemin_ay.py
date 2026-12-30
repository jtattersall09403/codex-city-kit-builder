"""Gemin's flooded sill. All bearings are from the cleft, +Y downstream."""
import math

import numpy as np

import bays
from lite import cliff
from lite.mesh import Mesh
from stock import ORT, WORN, sweep, slab as ledge


def dark():
    """An unlit passage, recessed into a taller pocket of black rock."""
    m = Mesh()
    m.box(ORT,(0,-.09,-.08),(1.80,.18,3.38),col=.003)
    m.solid((0,-.09,1.61),(1.80,.18,3.38))
    return m


def _outline(n, power):
    a = np.arange(n)*math.tau/n
    x, y = np.cos(a), np.sin(a)
    r = (abs(x)**power+abs(y)**power)**(-1/power)
    return x*r, y*r


def _skin(m, points, tone, upright=False):
    """Wrap the wet beds around the edge, joining the first and last normals."""
    p = np.concatenate((points,points[:,:1]),axis=1)
    u = np.cumsum(np.linalg.norm(np.diff(p,axis=1),axis=2).mean(axis=0))
    U, V = np.broadcast_arrays(np.r_[0,u],p[:,:,2])
    uv = np.stack((V,U) if upright else (U,V),axis=2)/3.2
    m.grid(ORT, p, uv, np.concatenate((tone,tone[:,:1]),axis=1))
    m.poly(ORT,points[0,::-1],col=.42)
    m.poly(ORT,points[-1],col=tone[-1])


def _veil(m, p, g, number, drop):
    """Let the weep grow over the lip and out beyond the ledge below."""
    if not len(p):
        return
    c = bays.m_cover(m)
    for i in range(number):
        a = p[i % len(p)]
        w = g.uniform(.15,.52)
        L = drop*g.uniform(.32,1.24)
        e = np.array([w,0,0.])
        d = a+[0,.095,.1]
        cliff.card(c,d-e,d+e,(g.uniform(-.1,.1),.11,-L),
                   "beard" if i%3 else "moss", bow=.055,N=(0,.87,.49))
        cliff.card(c,d-e,d+e,(0,-.46,-.22),"moss",N=(0,.4,.92))
        if i%2:
            cliff.card(c,a+e,a-e,(.08,.41,.72*w),"fern2",N=(0,.63,.78))


def slab(sign=1, high=9.4):
    """A single bed tipped on end. Its innermost edge leans over the path."""
    m, g = Mesh(), bays.rng(f"lean {sign}")
    n = 52
    x,y = _outline(n,5)
    cut = g.uniform(-.22,.12,n)
    cut[[5,8,12,15,19]] -= .27
    rings, tones = [], []
    for i,h in enumerate(np.linspace(-.78,high,41)):
        f = i/40.
        r = 1.+g.uniform(-.044,.044,n)+.032*np.sin(i*.9+7*x)
        a = (1.22-.167*h)+1.72*(1-.45*f**3)*(1+sign*x*r)
        b = 1.88+(2.68-.9*f**2)*y*r+cut-.21*h/high
        z = h+.13*x+g.uniform(-.058,.058,n)-f**5*(.53*y+.46*sign*x)
        rings.append(np.stack((sign*a,b,z),axis=1))
        shadow = np.clip((a-.7)*.23+(b-2.6)*.49,.085,1.)
        tones.append(shadow*np.clip(.88+cut+g.uniform(-.15,.25,n),.28,1.14))
    p = np.array(rings)
    _skin(m,p,np.array(tones),True)
    m.hull(p[::10,::5].reshape(-1,3))
    for i,j in [(38,12),(33,7),(23,16),(19,11),(12,5),(8,21)]:
        _veil(m,p[i,j:j+3][abs(p[i,j:j+3,0])>1.58],g,5,g.uniform(.6,2.25))
    return m


def strata(seed=0, wide=3., deep=2., high=1.3, tilt=.12):
    """Weathered beds run out into little shelves undercut by the rain."""
    m, g = Mesh(), bays.rng(f"seams {seed}")
    n = 36
    x,y = _outline(n,3.5)
    profile = ((-.94,.76),(-.68,.95),(-.51,.98),(-.33,.94),(-.21,.82),
               (-.16,.94),(.01,1.),(.16,.97),(.24,.88),(.4,.87),(.45,1.),
               (.59,1.02),(.81,.94),(.92,.92),(1.,.72),(1.07,.56))
    rings, tones = [], []
    groove = g.uniform(-.085,.044,n)
    for h,r in profile:
        t = r+groove+g.uniform(-.052,.052,n)
        a,b = wide*x*t,deep*y*t
        z = high*(h+.066*np.sin(a*2.4+seed)+g.uniform(-.038,.038,n))+a*tilt
        rings.append(np.stack((a,b,z),axis=1))
        tones.append((r-.74)*1.96+g.uniform(.25,.6,n) if h<.94 else g.uniform(.78,1.12,n))
    p = np.array(rings)
    _skin(m,p,np.array(tones))
    m.hull(p[[0,2,11,14],::3].reshape(-1,3))
    if high>1.1:
        for j in range(6,14):
            # Each vine begins inside its own ledge and hooks over the lip.
            k = p[11,j]
            s = g.uniform(0,6.)
            t = np.linspace(.01,1,12)
            stem = k+np.stack((.083*np.sin(7*t+s),.18+.096*np.cos(7*t+s),
                               -t*high*g.uniform(.62,2.19)),axis=1)
            bays.root(m,np.vstack((k-(0,.33,.05),k+(0,.04,.09),stem)),g.uniform(.021,.056))
    for i in (11,6):
        j = g.integers(4,11)
        _veil(m,p[i,j:j+5],g,11,g.uniform(.65,1.36)*min(high,1.4))
    return m


def roundstone(seed=1, width=.88, depth=.79, height=.14, seat=False):
    """A rounded limestone tread with a shallow crown, or a dry bank seat."""
    m, g = Mesh(), bays.rng(f"tread {seed}")
    n = 22
    x,y = _outline(n,3.8 if seat else 2.12)
    rings, tones = [], []
    cut = g.uniform(-.055,.043,n)
    for z,r in ((-.55,.81),(-.11,1.02),(.0,1.),(height*.57,.96),(height*.88,.845),(height,.73)):
        t = r+cut+g.uniform(-.02,.02,n)
        q = z+g.uniform(-.013,.013,n) if z<height else z+0*x
        rings.append(np.stack((width*x*t,depth*y*t,q),axis=1))
        tones.append(g.uniform(.78,1.12,n)*(.61 if z<=0 else 1.))
    p = np.array(rings)
    _skin(m,p,np.array(tones))
    m.hull(p[[0,2,4,5],::2].reshape(-1,3))
    return m


def ribs(sign, start, end):
    """The three guides alongside the walk dive beneath the inner treads."""
    m = Mesh()
    y = np.linspace(start,end,24)
    a = np.arange(8)*math.pi/4
    ring = np.column_stack((.068*np.cos(a),.094*np.sin(a)))
    for i in range(3):
        x = (1.134+.194*i+.10*np.sin(.94*y+.3)+.11*np.cos(.62*y))*np.clip((y-1.)/4.,.33,1.)
        z = .008+.016*np.sin(2*y+.33*i)-.076*np.clip(4.-y,0,1)
        sweep(m,ORT,np.column_stack((sign*x,y,z)),ring,smooth=True,
              caps=(True,True),col=.91+.09*np.cos(.67*y))
        # Raised transverse sockets, grouped at a foot's interval.
        # Each group marks the next stepping stone by touch.
        for k in range(4+i,22,5):
            if y[k]<5.:
                continue
            cx = sign*x[k]
            ledge(m,ORT,cx-.093,y[k]-.14,cx+.093,y[k]+.14,-.38,.052,.016,.65)
            for dy in (-.075,.075):
                ledge(m,WORN,cx-.087,y[k]+dy-.022,cx+.087,y[k]+dy+.022,.025,.126,.012)
    return m


def recess():
    """Rock at the end of the cleft absorbs the last of the sky."""
    m = Mesh()
    m.box(ORT,(0,-.51,-.6),(3.8,.5,6.91),col=.008)
    m.solid((0,-.51,2.855),(3.8,.5,6.91))
    return m


def shingle(soil, sign, centre=10., seed=9):
    """A scatter of water-smoothed limestone under the first creek bend."""
    m, g = Mesh(), bays.rng(f"shingle {sign} {seed}")
    x, y = _outline(8,2.3)
    for _ in range(64):
        a = g.uniform(1.68,3.25)*sign
        b = centre+g.uniform(-2.65,2.65)
        r = g.uniform(.06,.24)
        h = max(-.12,soil(a,b))
        rings = []
        for z,s in [(-1.86,.77),(.23,1.),(.54,.61)]:
            q = r*s*g.uniform(.77,1.14,8)
            rings.append(np.stack((a+x*q,b+.87*y*q,h+r*z+0*x),axis=1))
        _skin(m,np.array(rings),g.uniform(.58,1.22,(3,8)))
    return m


def waterside(P,soil):
    """A crown of trees beyond the marsh, low foliage by the clearings."""
    from lite.plants import KINDS
    g = bays.rng("Gemin marsh")
    for i in range(887):
        if i<415:
            x,y = g.uniform(-32.,34.),g.uniform(-25.,33.)
            if abs(x)<11 and -8<y<20 or 9<x<16 and 5<y<16:
                continue
            kind = ("slim","tree","banana","tree","shrub","tallpalm","leafy")[i%7]
            if 4.<x<21. and -9.<y<12. and i%5:
                kind = "fern"
        elif i>=825:
            x,y = (-1 if i%2 else 1)*g.uniform(2.32,3.54),g.uniform(4.5,14.)
            if x>0 and 9.5<y<11.6:
                continue
            kind = "fern"
        else:
            x,y = g.uniform(-16.,17.),g.uniform(-6.,19.)
            if abs(x)<2.35 or 3.2<x<10.5 and 6.25<y<12.9:
                continue
            kind = ("fern","leafy","fern","shrub","fern")[i%5]
        z = soil(x,y)
        if z < .012:
            continue
        limits = KINDS[kind]
        h = round(g.uniform(limits['least'],limits['most'])*(.69 if i>=415 else 1.),2)
        h = max(h,limits['least'])
        P.plants.append(dict(id=f"bank-{i}",kind=kind,at=[x,y,z],tall=h,
                             wide=round(h*limits["spread"],2)))

def apron(width=6.2,depth=6.):
    """The exposed top bed under the warden's rest. Datum is the dry top."""
    m, g = Mesh(), bays.rng("ring bank")
    x,y = _outline(48,9.)
    rings, tones = [], []
    for z,r in ((-.55,1.),(-.19,1.05),(-.036,1.),(0.,.97)):
        t = r+g.uniform(-.013,.016,48)
        rings.append(np.stack((width*x*t/2,depth*y*t/2,z+0*x),axis=1))
        tones.append(g.uniform(.76,1.08,48))
    p = np.array(rings)
    _skin(m,p,np.array(tones))
    m.hull(p[[0,3],::2].reshape(-1,3))
    return m

def cap():
    """The inner seam of an overhanging bed at the apex of the cleft."""
    m = strata(21,1.65,1.6,1.47,.04)
    m.shade(lambda p,n: np.clip(.006+.32*(p[:,2]-.49),.006,.55))
    return m

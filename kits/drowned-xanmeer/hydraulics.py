"""Dry architecture for changeable water. The actual water is a level in the cell."""
import math
import random

import numpy as np
from lite import craft
from lite.mesh import Mesh
import engines
import pictures
import xanlook as look
from fittings import _band
from stones import block, rot, SLAB, weather


def sluice(w=3.1,h=3.35,d=.36):
    """A single sliding plate. Its sill is the origin."""
    m = Mesh()
    for j in range(4):
        z = h*j/4
        block(m,(0,0,z),(w,d,h/4),ch=.026,tone=np.array([.35,.62,.57]))
        block(m,(0,0,z+.045),(w+.02,d+.042,.072),mat='XanMetal',ch=.012)
    for s in (-1,0,1):
        x = s*w*.405
        block(m,(x,-d/2-.038,0),(.114,.101,h),mat='XanMetal',ch=.018)
        for j in range(4):
            engines.axle(m,np.array((x,-d/2-.095,j*h/4+.08)),.032,.051)
    m.solid((0,0,h/2),(w,d,h))
    return m


def trough(L=2.3,d=.76,h=.58):
    """Trunnions on x. Rotate forward to tip the contents over the low lip."""
    m = Mesh()
    block(m,(0,0,-h/2),(L,d,.105),mat='XanMetal')
    m.solid((0,0,-h/2+.05),(L,d,.1))
    for s in (-1,1):
        H = h if s==1 else .72*h
        y = s*(d-.08)/2
        block(m,(0,y,-h/2),(L,.08,H),ch=.016,mat='XanMetal')
        block(m,(s*(L-.1)/2,0,-h/2),(.1,d-.16,h),ch=.018)
        m.solid((0,y,(H-h)/2),(L,.08,H))
        m.solid((s*(L-.1)/2,0,0),(.1,d-.16,h))
        engines.spindle(m,(s*.48*L,0,0),(s*(L/2+.27),0,0),.071,look.BRONZE,'bar')
    _band(m,'wave',-.44*L,.44*L,-.19,.185,-d/2-.003)
    return m


def gutter(r=.28,L=2.4,braced=False):
    """An open downpipe. At the top rim, running down."""
    m = Mesh()
    profile = [(r,-L),(r,-.16),(r+.044,-.14),(r+.044,-.02),
               (r,0),(r-.058,0),(r-.058,-L),(r,-L)]
    m.lathe('XanMetal',(0,0,0),profile,40,.85)
    if braced:
        for z in np.arange(-.54,-L,-1.52):
            for dz in (-.095,.095):
                engines.ring(m,(0,0,z+dz),r+.01,.026,24,plane='xy')
            m.lathe('XanMetal',(0,0,z),[(r,-.082),(r+.023,-.075),
                    (r+.023,.075),(r,.082)],32,(.25,.65,.62))
            for j in range(8):
                a = math.tau*j/8
                block(m,((r+.017)*math.cos(a),(r+.017)*math.sin(a),z-.032),
                      (.053,.063,.064),rot(a),.014,mat='XanMetal')
    m.solid((0,0,-L/2),(1.8*r,1.8*r,L))
    return m


def collector(r=2.24,h=.91,throat=.3):
    """Bowl on a ring foot, open at the outlet."""
    m = Mesh()
    assert 0 < throat < .49*r
    profile = [(throat,0),(.49*r,0),(.49*r,.11*h),(.43*r,.21*h),
               (.57*r,.24*h),(.83*r,.57*h),(.94*r,.85*h),(r,.88*h),
               (r,.97*h),(.98*r,h),(.91*r,h),(.86*r,.81*h),(.65*r,.52*h),
               (throat,.28*h),(throat,0)]
    m.lathe(SLAB,(0,0,0),profile,48,.87,smooth=False)
    for z,R in ((.15,.45),(.88,.975)):
        engines.ring(m,(0,0,z*h),r*R,.036,48,plane='xy')
    for i in range(16):
        a = math.tau*i/16
        m.hull([rot(a)@(x,y,z) for z,rr in ((.02,.45*r),(.27*h,.52*r),(h,.98*r))
                for x in (rr-.13,rr) for y in (-.197*rr,.197*rr)])
    return weather(m)


def cistern(r=7.8,h=4.,n=24,i=0,gap=0.,seed=1):
    """One radial stretch. Rotate copies by tau/n. A raised sill leaves a drain below."""
    m = Mesh()
    rng = random.Random(seed+i)
    width = math.tan(math.pi/n)
    assert 0<=gap<h
    for j in range(5):
        H = (h-gap)/5
        z = gap+j*H
        b = r-(.14 if j==4 else 0)
        # Continuous radial backing across the mitres and under the trim.
        # A rectangular stone the width of the inner chord opens at the back.
        block(m,(0,b+.37,z-.008),(2*width*(b+.65)+.04,.6,H+.016),
              ch=.006,tone=.37)
        count = 2+(i+j)%2
        size = 2*width*b/count
        for k in range(count):
            x = (k+.5-count/2)*size
            block(m,(x,b+.31+rng.uniform(-.026,.026),z),(size-.006,.64,H-.004),
                  ch=.04,rough=.061,R=rng,tone=.72+.031*j+rng.uniform(-.07,.09))
        m.solid((0,b+.31,z+H/2),(2*width*b,.63,H))
    _band(m,'wave',-width*b+.04,width*b-.04,h-.65*H,H*.44,b-.02)
    if not gap and h>3.5:
        for j,c in enumerate(((.26,.65,.61),(.88,.32,.14))):
            block(m,(0,r,.55+j*.14),(2*width*r,.127,.14),ch=.017,tone=c)
        for z in (1.11,2.84):
            block(m,(0,r,z),(width*2*r,.22,.15),ch=.018,tone=.72)
    return weather(m,damp=.55,green=.32)


def guide(h=4.1):
    """Fixed channels on either jamb of a lifting screen."""
    m = Mesh()
    for y in (-.089,.089):
        block(m,(0,y,0),(.163,.055,h),mat='XanMetal',ch=.012)
    for z in (.08,h*.5,h-.18):
        block(m,(0,.13,z),(.22,.061,.103),mat='XanMetal',ch=.017)
    return m


def grille(w=1.36,h=1.35,n=7):
    """Drain screen or shortcut gate, lifted about its bottom centre."""
    m = Mesh()
    for z in (0,h-.133):
        block(m,(0,0,z),(w,.14,.133),mat='XanMetal',ch=.021)
    for x in np.linspace(.09-w/2,w/2-.09,n):
        engines.spindle(m,(x,0,.08),(x,0,h-.08),.041,look.BRONZE,'bar',sides=8)
        for z in (.061,h-.068):
            block(m,(x,.067,z-.053),(.119,.076,.121),mat='XanMetal',ch=.019)
    m.solid((0,0,h/2),(w,.12,h))
    return m


def ridge(L=4.4,w=1.56,rise=.62,seed=2):
    """A continuous walk along y at z=0 with raised scutes on both edges."""
    m = Mesh()
    rng = random.Random(seed)
    for j in range(5):
        y = (j+.5)*L/5
        block(m,(0,y,-.54),(w,L/5,.54),ch=.057,R=rng,tone=.68)
        for s in (-1,1):
            h = rise*(.38+.62*math.sin(math.pi*y/L))
            block(m,(s*(w/2-.07),y,-.31),(.28,L/5-.01,h+.31),
                  ch=.061,taper=.32,R=rng,rough=.11)
            m.solid((s*(w/2-.07),y,h/2),(.21,L/5,h))
        _band(m,'glyph',-.29,.29,-.38,.21,y-L/10-.002)
    m.solid((0,L/2,-.26),(w,L,.52))
    return weather(m,damp=.6,green=.35)


def print_mark(w=.19,L=.36,wet=True):
    m = Mesh()
    die = Mesh()
    pictures.cut(die,'foot',w,L,0,wet,depth=.005)
    A = rot(roll=-math.pi/2)
    for k,rows in die.parts.items():
        for p,u,c,n in rows: m.tris(k,p@A.T,u,c,n@A.T)
    return m


def vessel(r=.125):
    m = Mesh()
    m.lathe(SLAB,(0,0,0),[(0,0),(.6*r,0),(r,.9*r),(.78*r,1.65*r),
            (.38*r,2*r),(.32*r,2.45*r),(.46*r,2.55*r),(.45*r,2.7*r),(0,2.7*r)],
            20,(.96,.55,.17))
    m.lathe('XanMetal',(0,0,2.64*r),[(.33*r,0),(.4*r,.4*r),(0,.4*r)],12)
    engines.ring(m,(0,0,2.82*r),r*.41,.009,plane='xy')
    return m


def collar(r=.24):
    m = Mesh()
    for k in (1.,.76):
        engines.ring(m,(0,0,.025),r*k,.021,24,plane='xy')
    for a in np.linspace(0,math.tau,16,endpoint=False):
        block(m,(r*math.cos(a),r*math.sin(a),0),(.14,.055,.034),rot(a),.008,
              tone=np.array([.15,.79,.63]) if int(round(a*8/math.pi))%2 else .88)
    return m


def nest(r=.24,seed=1):
    m = Mesh()
    g = np.random.default_rng(seed)
    for j in range(11):
        angles = np.linspace(j,j+5.7,13)
        R = r*(.53+j*.046)+g.uniform(-.012,.012,len(angles))
        path = np.stack((R*np.cos(angles),R*np.sin(angles),j*.012+g.uniform(-.012,.012,len(angles))),1)
        craft.rope(m,path,.015,look.REED,tail=False,sides=4,col=.67)
    return m

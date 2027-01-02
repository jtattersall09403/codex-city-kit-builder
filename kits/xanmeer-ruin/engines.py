"""Bronze gear and stone leaves. Moving models are in rest pose at their pivots."""
import math
import random

import numpy as np
import pictures
import xanlook as look
from fittings import _band
from lite import craft
from lite.mesh import Mesh
from stones import SLAB, block, rot, weather

B = look.BRONZE
METAL = 'XanMetal'


def ring(m, at, r, bar, sides=32, col=1., plane='xz'):
    pts = []
    for a in np.linspace(0,math.tau,sides+1):
        q = np.zeros(3)
        q['xyz'.index(plane[0])] = r*math.cos(a)
        q['xyz'.index(plane[1])] = r*math.sin(a)
        pts.append(q+at)
    craft.rope(m,pts,bar,B,'bar',sides=8,col=col,tail=False)


def spindle(m,a,b,r,stock,row,sides=10,col=1.):
    # craft.pin supplies only the upset ends of a hidden nail.
    craft.rope(m,[a,b],r,stock,row,sides=sides,col=col,tail=False)
    craft.pin(m,a,b,r,stock,row,sides=sides,col=col)


def axle(m, at, r, depth, col=1., sides=12):
    a = np.array([0.,depth/2,0.])
    spindle(m,at-a,at+a,r,B,'bar',sides=sides,col=col)


def wheel(r=1.32, spokes=8, handles=True):
    """Turns about y. Hub at the origin. The spindle belongs to the bearing."""
    m = Mesh()
    for y,k,q in ((0,.071,1.),(-.046,.023,1.04),(.046,.024,.95)):
        ring(m,(0,y*r,0),r,q*.9*k*r,sides=44,col=q)
    for j in range(spokes):
        a = j*math.tau/spokes
        u = np.array((math.sin(a),0.,math.cos(a)))
        block(m,u*r*.1,(r*.097,r*.094,r*.89),rot(pitch=-a),.016,'du',METAL,.94,taper=.18)
        if handles:
            for at in (.29,.84):
                block(m,u*r*at,(r*.138,r*.123,r*.055),rot(pitch=-a),.012,mat=METAL)
                axle(m,u*r*(at+.027),.016*r,.148*r,sides=6)
        axle(m,u*r*.91,.031*r,.102*r,sides=8)
        if handles and not j%2: axle(m,u*r+(0,-.104*r,0),.032*r,.25*r)
    axle(m,np.zeros(3),r*.14,r*.24)
    ring(m,(0,-.061*r,0),r*.21,.022*r)
    axle(m,np.array((0,-.17*r,0)),r*.071,r*.12)
    # A wheel's rim blocks the body, but leaves gaps for missiles.
    for j in range(8):
        a = j*math.pi/4
        m.hull([rot(pitch=a) @ (x,y,z) for x in (-.42*r,.42*r)
                for y in (-.08*r,.08*r) for z in (.85*r,1.04*r)])
    return m


def bearing(reach=.68):
    m = Mesh()
    block(m,(0,reach,-.39),(.72,.24,.78),ch=.054,rough=.08)
    axle(m,np.array((0,reach*.5,0)),.105,reach+.18,.82)
    for s in (-1,1):
        for t in (-1,1): axle(m,np.array((s*.26,reach-.12,t*.26)),.037,.12)
    return m


def pulley(r=.33):
    """One grooved sheave at the axle centre. Pair with bearing."""
    m = wheel(r,6,False)
    # Raised flanges straddle the chain. Keep the burnished lips
    # distinct from the dark groove and the boss at the centre.
    for s in (-1,1):
        ring(m,(0,s*.092,0),r+.046,.036,24,col=1.13 if s<0 else .62)
        ring(m,(0,s*.102,0),r-.007,.018,24,col=.44)
    ring(m,(0,-.105,0),r*.45,.031,18,col=.72)
    axle(m,np.array([0,-.116,0]),.087,.164,1.06)
    for j in range(6):
        a = j*math.pi/3
        axle(m,np.array([r*.77*math.sin(a),-.059,r*.77*math.cos(a)]),.023,.123,sides=6)
    return m


def chain_run(length=2.5, link=.155, bar=.02):
    """A length hung straight down, with the upper pin at zero."""
    m = Mesh()
    craft.chain(m,[(0,0,0),(0,0,-length)],B,'bar',link=link,bar=bar,col=.85)
    return m


def tackle(r=.33, length=2.5):
    """Fixed loop over the sheave. Use one per pose when the load rises."""
    m = Mesh()
    pts = [(x,0,-length) for x in (-r,r)]
    path = [(r*math.cos(a),0,r*math.sin(a)) for a in np.linspace(math.pi,0,15)]
    craft.chain(m,[pts[0],*path,pts[1]],B,'bar',link=.16,bar=.024,col=.82)
    return m


def load(w=1.04, d=.86, h=1.32, seed=4, paired=True):
    """Foot centred. A double lifting eye, or four eyes on a larger ram."""
    m = Mesh()
    rng = random.Random(seed)
    block(m,(0,0,0),(w,d,h),ch=.082,R=rng,rough=.025)
    for i in range(4):
        a,b = (w,d) if i%2==0 else (d,w)
        _band(m,'wave',-.43*a,.43*a,h*.59,h*.2,-b/2-.006,A=rot(i*math.pi/2))
    for z in (.08*h,.82*h):
        block(m,(0,0,z),(w+.024,d+.024,.045*h),ch=.014,mat=METAL,tone=.82)
    for x in (-1,1):
        for y in ((0,) if paired else (-1,1)):
            c = (x*(.32*w if paired else w*.41),y*d*.41,h)
            ring(m,c,.115,.034,sides=14)
            block(m,np.array(c)-(0,0,.04),(.34,.22,.08),ch=.02,mat=METAL)
    m.solid((0,0,h/2),(w,d,h))
    return weather(m,damp=.32)


def gauge(h=4., marks=8, seed=0):
    """Dark chisel cuts and alternating shell signs on a graduated stone."""
    m = Mesh()
    block(m,(0,.1,0),(.62,.24,h),ch=.036,tone=.82)
    for i in range(marks):
        z = h*(i+.5)/marks
        block(m,(-.06 if i%2 else 0,-.024,z),(.27 if i%2 else .42,.036,.047),ch=.007,tone=.21)
        if not i%2:
            die = Mesh()
            pictures.cut(die,pictures.SUBJECTS[(seed+i//2)%6],.21,.2,-.023,depth=.019)
            m.add(die,(0,0,z+.04))
    m.solid((0,.1,h/2),(.62,.24,h))
    return m


def lever(length=.76):
    m = Mesh()
    spindle(m,(-.22,0,0),(.22,0,0),.09,B,'bar',sides=12)
    spindle(m,(0,0,0),(0,0,length),.038,B,'bar',sides=10)
    spindle(m,(-.17,0,length),(.17,0,length),.05,B,'bar',sides=9)
    for s in (-1,1):
        craft.bind(m,(s*.1,0,length),(1,0,0),.049,5,look.REED,.009)
    m.solid((0,0,length/2),(.11,.11,length))
    return m


def socket():
    m = Mesh()
    block(m,(0,0,-.68),(.76,.69,.53),ch=.055,taper=.14)
    for s in (-1,1):
        block(m,(s*.2,0,-.16),(.127,.5,.31),ch=.042)
    _band(m,'glyph',-.27,.27,-.57,.23,-.352)
    m.solid((0,0,-.35),(.7,.67,.65))
    return m


def marker(signs=('fish','bird','hand','foot'),w=.73,h=1.09):
    if len(signs)!=4: raise ValueError('one sign per side')
    m = Mesh()
    block(m,(0,0,0),(w,w,h),ch=.058)
    for i,name in enumerate(signs):
        face = Mesh()
        pictures.cut(face,name,w*.8,h*.68,-w/2,depth=.025)
        m.add(face,(0,0,.16*h),i*math.pi/2)
    for z in (0,h-.105): block(m,(0,0,z),(w+.06,w+.06,.105),ch=.032,mat=METAL)
    m.solid((0,0,h/2),(w,w,h))
    return m


def gate_leaf(w=1.55,h=3.25,d=.27,subject='serpent',right=False,wet=True,ports=False):
    """Hinge at zero, looking towards -y. Right leaf runs towards -x."""
    m = Mesh()
    s = -1 if right else 1
    plate = pictures.tablet(subject,w,h,d,wet,mirror=right)
    m.add(plate,(s*w/2,-d/2,0))
    for z in (.07,h-.17):
        block(m,(s*w/2,0,z),(w,.05+d,.10),ch=.013,mat=METAL)
    for z in (.25,h-.25):
        spindle(m,(0,0,z-.21),(0,0,z+.21),d*.56,B,'bar',sides=12)
    x = s*w*.79
    axle(m,np.array((x,-d/2-.06,1.28)),.066,.22)
    ring(m,(x,-d/2-.18,1.13),.17,.024,18)
    if ports:
        for u in (.27,.73):
            for z in (.9,1.73): m.add(port(),(s*u*w,-d/2-.076,z))
    return m


def port(r=.074):
    m = Mesh()
    ring(m,(0,0,0),r,.019,16)
    axle(m,np.zeros(3),r*.67,.022,.095)
    return m


def plate(w=1.45,d=1.4,h=.2,subject='foot',wet=True):
    """A tilting tread. The long edge at y=0 is its hinge, top z=0."""
    m = Mesh()
    block(m,(0,d/2,-h),(w,d,h),ch=.021,rough=.02)
    if subject:
        q = Mesh()
        pictures.cut(q,subject,.78*w,.78*d,0,wet,depth=.009)
        A = rot(roll=-math.pi/2)
        for k,rows in q.parts.items():
            for p,u,c,n in rows: m.tris(k,p@A.T+(0,d*.11,0),u,c,n@A.T)
    m.solid((0,d/2,-h/2),(w,d,h))
    return m


def spikes(w=1.55,n=5,length=.82):
    m = Mesh()
    block(m,(0,0,-.1),(w,.22,.2),mat=METAL)
    for x in np.linspace(-w*.42,w*.42,n):
        m.lathe(METAL,(x,0,0),[(.077,0),(.06,.12),(.045,length*.7),(.0,length)],9,.9)
    m.solid((0,0,0),(w,.2,.2))
    return m


def leaf_bossed():
    """The ordinary plank door with the furniture pinned into the leaf."""
    import outside
    m = outside.leaf()
    w,h,t = outside.LEAF
    for s in (-1,1):
        for z in (.485,1.265,2.015):
            for x in (.09,.28,w-.28,w-.09):
                axle(m,np.array((x,s*t*.71,z)),.038,.055)
            block(m,(.14,s*t*.75,z-.094),(.22,.042,.188),ch=.019,mat=METAL)
        x = w-.24
        block(m,(x,s*t*.76,.78),(.24,.05,.45),ch=.031,mat=METAL)
        axle(m,np.array((x,s*.128,1.09)),.071,.17)
        ring(m,(x,s*.184,.954),.143,.023,24)
        for z in (.83,1.17):
            for a in (-.08,.08): axle(m,np.array((x+a,s*.099,z)),.024,.03)
    return m

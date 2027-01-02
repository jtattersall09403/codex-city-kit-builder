"""Deep stone relief. The field is in a unit square, the cutter works in metres."""
import math
import random

import numpy as np
from stones import SLAB, block, noise
from lite.mesh import Mesh


def grove(x,z,seed,sprays=None):
    """Round gouges on a hundred-square grid. Branches share wood at a fork."""
    rng = random.Random(seed)
    X,Z = x*100,z*100
    level = np.zeros_like(X)
    inlay = np.zeros_like(X)

    def bough(points,r,t,height):
        for i,((a,b),(c,d)) in enumerate(zip(points,points[1:])):
            u,v = c-a,d-b
            f = np.clip(((X-a)*u+(Z-b)*v)/(u*u+v*v),0,1)
            along = (i+f)/(len(points)-1)
            R = r+(t-r)*along
            p = np.hypot(X-a-u*f,Z-b-v*f)/R
            flute = .84+.16*np.cos(8*p+along*5)
            h = height*np.clip(1-p*p,0,1)**.42*flute*(1-.32*along)
            # Fine incised veins follow the bend rather than crossing a fork.
            dist = p*R
            line = np.exp(-((dist-.33*R)/.29)**2)
            np.maximum(inlay,line*(h>=level)*.79,out=inlay)
            np.maximum(level,h,out=level)

    def leaf(a,b,angle,length):
        if sprays is not None:
            sprays.append((a,b,angle,length))
            return
        c,s = math.cos(angle),math.sin(angle)
        u = ((X-a)*c+(Z-b)*s)/length
        v = ((Z-b)*c-(X-a)*s)/length
        leaf = np.maximum(0,np.sin(np.clip(u,0,1)*math.pi)-7*v*v)
        cut = .36*np.exp(-220*v*v)+.11*np.cos((u-abs(v)*.74)*22)
        midrib = np.exp(-410*v*v)
        veins = np.exp(-180*np.sin((u-abs(v)*.87)*12)**2)
        np.maximum(inlay,np.maximum(midrib,veins*.8)*(leaf>.09),out=inlay)
        np.maximum(level,.071*leaf**.52*(1-cut),out=level)

    bough([(50,16),(49,22),(51,29),(49,38),(51,48),(50,61),(49,75),(52,91)],6,1.4,.21)
    for s in (-1,1):
        def p(x,y):
            return 50+s*x,y
        for j in range(5):
            a = 4+j*8.7
            y = 10+j*1.85+rng.uniform(-1,1)
            bough([p(0,22+j*1.42),p(a*.39,y+5),p(a-1,y),p(a,y-4),
                   p(a+3,y-5),p(a+4,rng.uniform(2.,5.))],2.86,1.03,.167)
            bough([p(a-1,y),p(a-3,y-3),p(a-3,y-6),p(a-1,3.)],1.12,.73,.092)
            if j>1:
                bough([p(a*.62,y+3),p(a-4,y+5),p(a+3,y+4),p(a+7,y+1)],1.38,.82,.114)
        for j,(y,w) in enumerate(((29,42),(49,41),(67,39),(80,28))):
            y += rng.uniform(-1.6,1.6)
            z1 = y+rng.uniform(6,9)
            bough([p(0,y),p(6,y+4),p(14,z1),p(w*.65,z1+1),
                   p(w-4,z1),p(w,z1+4)],3.36,1.14,.17)
            for i in range(3):
                a = 12+i*(w-14)*.5
                for direction in (1,-1):
                    if j==3 and direction<0: continue
                    z2 = z1+direction*rng.uniform(3.,6.)
                    x2 = a+rng.uniform(-4.,3.)
                    # Start in the wood even where the limb turns sharply up.
                    start = z1+1 if i==1 else z1
                    bough([p(a,start),p((a+x2)/2,start+direction*1.3),
                           p(x2,z2),p(x2+2,z2+direction)],1.73,.93,.148)
                    for sign in (-1,1):
                        angle = direction*math.pi/2+sign*rng.uniform(.44,1.16)
                        leaf(*p(x2,z2),angle,rng.uniform(4.8,7.82))
        leaf(50,89,math.pi/2+s*.55,9.)
    return level,inlay


def panel(row=0,column=0,rows=8,columns=4,w=6.7,h=6.83,seed=4,field=grove):
    """Tile the face of an upright backing stone. The seam is cut only between rows."""
    m = Mesh()
    X,Z = np.meshgrid(np.linspace(column,column+1,54)/columns,
                      np.linspace(row,row+1,53)/rows)
    value = field(X,Z,seed)
    D,lines = value if isinstance(value,tuple) else (value,np.zeros_like(X))
    x,z = (X-.5)*w,Z*h
    edge = np.minimum(np.minimum(X,1-X)*w,np.minimum(Z-(row//2*2)/rows,(row//2*2+2)/rows-Z)*h)
    P = np.stack((x,0*x,z),-1)
    n = noise(P.reshape(-1,3),2.35,seed).reshape(X.shape)
    k = noise(P.reshape(-1,3),.43,seed+2).reshape(X.shape)
    # Leave verdigris in the low field and burnish the raised work.
    # Use the height before weathering so stains never break a thin twig.
    leaf = np.clip((D-.013)*19.,0,1)[...,None]
    light = (.91+.14*n+.05*k)[...,None]*np.array([1.05,.86,.55])
    dark = (.94+.17*n+.14*k)[...,None]*np.array([.115,.265,.205])
    finish = dark+(light-dark)*leaf
    finish *= (1-.8*lines)[...,None]
    D = np.maximum(0,D*1.24-.027*lines)
    D += .009*n+.004*k
    D *= np.clip((edge-.011)/.039,0,1)
    D += .012*np.clip(1-abs(edge-.039)/.019,0,1)
    D += .047*np.clip(edge/.045,0,1)
    P[...,1] = .009-D
    finish[edge<.041] = (.86,.41,.21)
    finish[edge<.021] = (.28,.16,.09)
    m.grid(SLAB,P,P[...,[0,2]]/2.,finish)
    return m


def backing(w=6.7,h=1.7075,t=.19):
    m = Mesh()
    block(m,(0,t/2,0),(w,t,h-.008),ch=.021,tone=.34)
    m.solid((0,t/2,h/2),(w,t,h))
    return m


def foliage(group=0,groups=8,w=6.7,h=6.83,seed=4):
    '''Leaves are separate knife cuts. A sunken midrib and veins divide each blade.'''
    m = Mesh()
    leaves = []
    grove(np.zeros(1),np.zeros(1),seed,leaves)
    for i,(a,b,angle,length) in enumerate(leaves):
        if i%groups!=group: continue
        c,s = math.cos(angle),math.sin(angle)
        deep = .187+.011*(i%4)
        def point(u,v,d):
            return ((a+length*(u*c-v*s)-50)*w/100,-d,(b+length*(v*c+u*s))*h/100)
        # The two halves descend into the same tapered stalk, which
        # runs back to the fork and penetrates the supporting relief.
        block(m,point(.04,0,.114),(.127,.169,.092),ch=.026,tone=(.87,.71,.42))
        for side in (-1,1):
            prev = None
            for t in (0,.16,.32,.34,.36,.51,.53,.55,.69,.71,.73,.88,1.):
                width = (.18+.015*(i%7))*math.sin(math.pi*(t*.94+.03))**.78
                cut = .036 if t in (.34,.53,.71) else 0.
                path = [(0.,.155),(.13,deep+.026),(.76,deep-.007),(1.,deep-.048),(1.,.042)]
                edge = [point(t+f*width*.49,f*width*side,d-cut) for f,d in path]
                if prev:
                    for j,tone in enumerate(((.47,.29,.14),(1.,.85,.55),(.78,.62,.38),(.32,.255,.16))):
                        face = (prev[j],edge[j],edge[j+1],prev[j+1])
                        m.quad(SLAB,*(face if side>0 else face[::-1]),None,np.array(tone)*(.68 if cut else 1.))
                prev = edge
    return m

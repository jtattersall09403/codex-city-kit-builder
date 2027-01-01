"""Hanging figs and epiphytes on exposed masonry or the drip edge of a roof.

A colony is a list of (offset along lip, fall, lateral drift) in metres.
Origin at the front top edge, -Y outward. Use eave=True at the datum of
the roof skirt instead. Give a separate key to each new colony.
"""
import math

import numpy as np

import bays
import roots_ay as roots
from lite.mesh import Mesh


def _hook(x, eave):
    # Turn over the projecting cornice, or come up through the joint
    # behind the first course of pans and curl around their broken feet.
    if eave:
        return [(x,.17,.117),(x,.14,.267),(x,.049,.209),
                (x,-.109,.085),(x,-.172,-.022),(x,-.178,-.136)]
    return [(x,.115,-.084),(x,-.039,-.062),(x,-.124,-.086),
            (x,-.157,-.196)]


def _plume(c,g,p,size):
    # Forking wisps of grey moss drape beneath a fern, never above it.
    for hand in (-1,1):
        span = size*np.array([g.uniform(.13,.23),hand*.081,.014])
        fall = size*np.array([hand*g.uniform(.08,.34),-.21,-g.uniform(.82,1.78)])
        roots.lock(c,p-span,p+span,fall,'beard',bow=.06*size,
                   N=(0.,-.96,.28),col=g.uniform(.99,1.4))


def _rope(m,g,c,x,fall,lean,eave):
    hook = _hook(x,eave)
    phase = g.uniform(0,math.tau)
    n = int(np.clip(round(fall*6),7,26))
    t = np.linspace(0,1,n+1)
    # Smaller turns ride on the slow sweep of the old stem. Take a
    # longer first swing toward the projecting capital on long falls.
    wave = np.sin(phase+fall*t*3.65)-math.sin(phase)
    dx = lean*t + (.021+.044*min(fall,1))*wave + .021*np.sin(n*t*1.72)
    dy = .051*np.sin(t*fall*3.3) - .089*np.sin(math.pi*t)**2
    path = hook[-1]+np.column_stack((dx,dy,-fall*t))
    stem = np.vstack((hook[:-1],path))
    r = min(.066,.026+fall*.009)
    bays.root(m,stem,r,g.uniform(.92,1.16),6)
    roots._canopy(c,g,path[0],g.uniform(.35,.63),droop=.28)
    _plume(c,g,path[0],g.uniform(.37,.79))
    # Alternate clumps and long stretches of bare bark. A branch
    # always leaves an actual ring of the parent, likewise its hairs.
    for i,k in enumerate((1,n//3,round(n*.62))):
        hand = (1 if i%2 else -1)*np.sign(lean or 1)
        p = path[k]
        scale = g.uniform(.75,1.23)*min(1.,fall*.77)
        drop = scale*g.uniform(.44,1.19)
        u = np.linspace(0.,1.,8)
        dx = hand*scale*(g.uniform(.19,.61)*(2*u-u*u)+.037*np.sin(8*u))
        fork = p+np.column_stack((dx,-.116*np.sin(3.8*u),-drop*u**1.4))
        bays.root(m,fork,r*(.54-.1*i),1.,4)
        a = np.linspace(0.,1.,6)
        hair = fork[3]+np.column_stack((-.16*hand*a,-.065*np.sin(5*a),-.73*drop*a))
        bays.root(m,hair,.009,.85,3)
        if i!=2 or g.random()<.57:
            _plume(c,g,fork[2],scale*.54)
        for j in (1,4):
            span = g.uniform(.24,.45)*(.95-.13*i)
            normal = roots.direction(-math.pi/2+g.uniform(-.87,.87))
            roots._ivy(m,g,fork[j],normal,span,span*g.uniform(1.42,2.83))
        if i==0:
            roots._canopy(c,g,fork[3],scale*.39,droop=.57)
    for j in range(0,n-1,2):
        if j>n*.63 and g.random()<.56:
            continue
        w = g.uniform(.22,.49)*(1.-.59*t[j])
        normal = roots.direction(-math.pi/2+g.uniform(-1.,1.))
        roots._ivy(m,g,path[j],normal,w,w*g.uniform(1.75,3.12))


def colonies(groups, seed, *, eave=False):
    """Split at planted gaps while keeping one continuous variation sequence."""
    g=bays.rng(f'lip fig {seed}')
    for shoots in groups:
        m=Mesh()
        cover=bays.m_cover(m)
        for x,fall,lean in shoots:
            _rope(m,g,cover,x,fall,lean,eave)
        yield m


def colony(shoots, seed, *, eave=False):
    return next(colonies([shoots],seed,eave=eave))


# Stagger the heaviest falls toward the water. Keep the kitchen
# casements and the loft's open shutters free.
STONE = (
    (-14., ((-1.48,3.51,.29),(-1.08,1.42,-.16),(-.69,2.07,.48),(.72,1.11,-.35),(1.04,2.41,.48))),
    (-10., ((-1.59,2.16,-.22),(-1.32,3.86,.71),(-.65,2.96,.41),(.12,4.89,-.13),(.54,1.41,.56),(.94,.81,.37))),
    (-8., ((-1.24,4.2,.46),(-.84,2.72,.64),(-.49,1.92,-.35),(.22,.88,.39),(1.12,.67,-.55),(1.91,1.22,-.64))),
    (-3.15, ((-1.34,.89,.39),(-.56,2.21,-.52),(-.27,3.01,-.26),(.29,1.48,-.33),(.61,1.12,.38))),
    (3.15, ((-1.42,.81,.34),(-.32,1.53,.36),(.23,2.24,.18),(.83,1.04,.31),(1.72,.72,-.41),(3.64,1.31,.29),(4.17,1.64,-.18))),
    (0., ((-8.91,2.79,.4),(-8.47,1.74,-.26),(-7.56,1.18,-.32),(-4.31,1.63,.31),(-3.94,1.61,.43),(-3.34,2.38,.07))),
)
TILE = (
    ((-9.52,1.14,.38),(-9.15,1.78,-.25),(-8.74,.73,.26),(-5.7,.76,-.38),(-4.95,.58,.19),(-2.81,.71,.12)),
    ((2.38,.92,-.13),(2.65,.61,.29),(5.6,1.27,-.12),(5.25,.82,.25),(8.71,.65,-.45),(8.95,1.36,.04)),
)


def fit(P,base,*,seed=112,prefix="AyLipFig"):
    import arches_ay as A
    over,rise = bays.CORNICE[-1]
    for i,(x,shoots) in enumerate(STONE):
        back = i==len(STONE)-1
        y = (2.8+over)*(1 if back else -1)
        P.put(f'{prefix}S{i}',lambda s=shoots,k=i: colony(s,seed+k),
              x,y,base+5.55-.42+rise,math.pi if back else 0.)
    for i,shoots in enumerate(TILE):
        # Long foliage-only spans have no structural skin for the far
        # mesh. Stop at the bare stretch between clumps on each slope.
        cut=3 if i==0 else 2
        groups=(shoots[:cut],shoots[cut:])
        for j,part in enumerate(colonies(groups,seed+100+i,eave=True)):
            P.put(f'{prefix}T{i}_{j}',lambda part=part:part,
                  0.,-A.LY-.55,base+5.55+A.LH)

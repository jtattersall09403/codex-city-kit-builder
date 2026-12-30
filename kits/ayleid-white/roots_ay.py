"""Roots stranded in radially stepped stone. +X climbs, the first riser starts at r0.

Use patina on the seats before caching the wedge. The broken crowns and
their hanging roots can be placed separately at a cut end or a lost stair.
"""
import math

import numpy as np

import bays
from stock import WHITE, PAVE, TRIM, unit
from lite import cliff
from lite.mesh import Mesh


def direction(a):
    return np.array([math.cos(a), math.sin(a), 0.])


def _rosette(cover, g, at, scale):
    """A spray from a joint. Bend the outer fronds down past the lip."""
    for i in range(6):
        a = i*2.4 + g.uniform(-.31, .31)
        spread = scale*g.uniform(.7, 1.12)
        d = direction(a)
        half = direction(a + math.pi/2)*spread*.38
        growth = spread*(d*(.16+.115*i) + (0., 0., .89-.106*i))
        tip = at + growth
        cliff.card(cover, tip-half, tip+half, -growth, ('fern', 'fern2')[i % 2],
                   col=g.uniform(.82, 1.21), bow=spread*.18, N=unit(d*.51+(0, 0, 1.)))


def _wash(cover, g, foot, side, d, length, height):
    """One side of a weeping joint. Split the edge into unequal tongues."""
    from sheets.cliff import CELL, ROWS
    t = np.array([0., .19,.42,.64,.82,1.])
    p,q = ROWS["cells"]
    k = CELL.index("moss")
    edge = np.array([.015,.41,.68,1.,.46,.018])*g.uniform(.61,1.14,6)*height
    lip = foot+side*(t[:,None]-.5)*length
    top = lip+(0.,0.,1.)*edge[:,None]-d*edge[:,None]*.18
    v = np.stack(np.meshgrid((k+.09+t*.79)/8,1-np.array([p+.01,q-.01])),axis=2)
    cover.grid('cover',np.stack((top,lip)),v,np.array([.85,.45])[:,None]*np.ones((2,6)),True,back=True)
    reach = edge*g.uniform(.22,.81,6)
    toe = lip-d*reach[:,None]+(0.,0.,.009)
    cover.grid('cover',np.stack((lip,toe)),v,np.array([.59,.87])[:,None]*np.ones((2,6)),True)


def patina(m, seed=0, rows=10, r0=7.5, deep=.8, rise=.42, span=math.pi/12):
    """Grow from each separate joint. Omit the lost blocks and their missing treads."""
    g = bays.rng(f"tide-{seed}")
    present = [[] for _ in range(rows)]
    for p, *_ in m.parts.get(TRIM, ()):
        low, high = p[..., 2].min(), p[..., 2].max()
        if abs(high-low-rise*.78) < .001:
            angles = np.arctan2(p[..., 1], p[..., 0])
            present[round(low/rise)].append((angles.min(), angles.max()))
    cover = bays.m_cover(m)
    for i in range(rows):
        r, z = r0+i*deep, i*rise
        for lo, hi in present[i]:
            for a in [lo, g.uniform(lo,hi)]:
                if g.random()<.31:
                    continue
                d, side = direction(a), direction(a+math.pi/2)
                foot = d*(r+.024)+(0.,0.,z-.016 if i else .024)
                _wash(cover,g,foot,side,d,g.uniform(.13,.62),g.uniform(.09,.39))
            if g.random()<.22:
                _rosette(cover, g, direction(lo)*(r-.071)+(0.,0.,z-.048), g.uniform(.22,.58))
        # Copper-coloured shed leaves collect in back eddies, well below foot height.
        sector = g.uniform(-.36, .36)*span
        for _ in range(int(g.integers(4, 15))):
            a = sector+g.uniform(-.031,.031)
            if not any(lo<a<hi for lo, hi in present[i]):
                continue
            at = direction(a)*(r+deep*g.uniform(.32,.95))
            at[2] = z+rise+g.uniform(-.013, -.002)
            turn = g.uniform(0., 2*math.pi)
            half = direction(turn)*g.uniform(.023, .095)
            across = direction(turn+math.pi/2)*np.linalg.norm(half)*.42
            colour = np.array([.31,.135,.052])*g.uniform(.4,1.4)
            m.quad(PAVE, at-half, at-across, at+half+(0,0,.014), at+across, col=colour)
    return m


def crown(seed=0, radius=.69, height=2.47):
    """A storm-torn buttress. Origin at the root collar. Tooth-like torn fibres at the crown."""
    g = bays.rng(f"break-{seed}")
    m = Mesh()
    cover = bays.m_cover(m)
    tilt = direction(g.uniform(-2., 2.))
    for i in range(10):
        t = np.linspace(0., 1., 12)
        a = i*math.pi/5
        d = direction(a)
        ax = direction(a+math.pi/2)
        h = height*g.uniform(.47, 1.12)
        path = (d*radius*(.62 + .92*(1-t[:, None])**5)
                + tilt*(t[:, None]**2*.43) + ax*.105*np.sin(a+t[:, None]*4)
                + (0.,0.,1.)*np.array(h*t-.44)[:, None])
        path[-1] += d*g.uniform(.02, .34)
        rr = radius*np.interp(t, [0., .42, .77, .95, 1.], [.64,.39,.33,.14,.018])
        cliff.tube(cover, path, rr, 7, g.uniform(.56, .9), slide=i*.38, cap=True)
        if i % 2:
            p = path[5]+d*rr[5]
            cliff.card(cover, p-ax*.18, p+ax*.18, d*.32+(0.,0.,-.87),
                       'beard', bow=.105, N=unit(d+(0,0,.5)))
    m.solid((0., 0., height*.22), (radius*1.7, radius*1.7, height*.66))
    return m


def runners(seed=0, deep=.8, rise=.42, rows=8, width=1.4, thickness=.28):
    """An interwoven fan over the cheek. Anchor a half tread behind the top lip."""
    g = bays.rng(f"fall-{seed}")
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(8):
        bias = width*(2*i/7-1)
        t = np.linspace(0, 1, rows*2+1)
        x = -t*rows*deep + .11*np.sin(11*t+i)
        y = bias*(.34+.65*t) + .24*np.sin(8*t+i) + .07*np.sin(24*t+i*2)
        z = -t*rows*rise+.25+.81*(1-t)**7 + .18*np.sin(i+9*t)
        z[1::2] += .14
        z[-1] -= .46
        path = np.stack([x,y,z], axis=1)
        r = thickness*g.uniform(.77,1.48)*(1-.95*t)**1.22
        cliff.tube(cover, path, r, 6, g.uniform(.59,.91), slide=i*.53)
        # Tie several thinner feelers into the adjoining seat beds.
        for j in (3, 9):
            if j+6 >= len(t):
                continue
            arm = path[j:j+7].copy()
            arm[:,1] += np.sin(np.linspace(0,2,7))*g.uniform(-.84,.84)
            arm[:,2] -= np.linspace(.0,.55,7)
            cliff.tube(cover, arm, r[j]*np.linspace(.55,.06,7), 4, .72)
        for j in range(2, len(t)-2, 4):
            p = path[j]+(0,0,r[j]*.93)
            cliff.card(cover, p-(.26,0,0), p+(.26,0,0), (0,.26,-.11),
                       'moss', N=(0,0,1))
    return m


def fringe(seed=0, deep=.8, rise=.42, rows=8, width=1.48):
    """Ferns spill out of the wet joints and the cracks between the roots."""
    g = bays.rng(f"fringe-{seed}")
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(rows):
        for j in range(5):
            p = np.array([-i*deep+g.uniform(-.25,.31), width*(1-i*.057)*(j/2-1)+g.uniform(-.25,.25),
                          -i*rise-.034])
            _rosette(cover, g, p, g.uniform(.39,.69 if i in (0,rows-1) else 1.31))
    return m


def dress(P, Z):
    for i, a in enumerate((.166, math.pi-.173)):
        x, y, _ = direction(a)*13.51
        P.put(f"AyStormCrown{i}", lambda: crown(i, height=(3.26,1.86)[i]), x,y,Z+3.36,a)
        P.put(f"AyRootFan{i}", lambda: runners(i), x,y,Z+3.36,a)
        P.put(f"AyRootFerns{i}", lambda: fringe(i), x,y,Z+3.36,a)

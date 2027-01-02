"""What the water did: any piece after it rose (`drown`), silt in the corners, and the hatchery's tiers of egg niches.

Every other piece of a flooded place is the ruin kit's, given the height of the water.
"""
import math
import random

import numpy as np

import xanlook as look
from lite.mesh import Face, Mesh
from inside import soot
from stones import SLAB, block, cuts, noise, weather                                     # noqa: F401


def drown(m, z, tide=.35):
    """The same piece after the water rose to z: black and furred below, a pale line where it stops, slime between."""
    for k, rows in m.parts.items():
        if k in ('XanGlow',): continue
        for i, (P, UV, C, N) in enumerate(rows):
            p = P.reshape(-1, 3); h = p[:, 2]-z+.10*noise(p, 1.7, 1.); c = np.interp(h, [-4, -1.2, -.25, .03, tide, tide+.9], [.46, .52, .60, .58, .82, 1.]); line = np.exp(-((h-tide)/.07)**2)*.30; g = np.clip(1.05-abs(h+.1)*.9, 0, 1)*(.7+.4*noise(p, 1.3, 4.))
            rows[i] = (P, UV, np.clip(C*(np.stack([c*(1-.32*g), c*(1-.04*g), c*(1-.46*g)], 1)*(1+line)[:, None]).reshape(P.shape), 0, 1), N)
    return m


def silt(w=3., d=2., h=.6, corner=False, seed=1):
    """A drift of silt with what it has caught. It leans on a wall at y 0 and runs out to -y; corner: a second wall at its left end holds it too."""
    m = Mesh(); n, k = 9, 6; g = np.random.default_rng(seed); X, Y = np.meshgrid(np.linspace(-w/2, w/2, n), np.linspace(0, -d, k)); u, v = (X/w+.5), -Y/d; side = (1-u)**.8 if corner else np.sin(math.pi*np.clip(u, 0, 1))**.7; Z = h*side*(1-v)**1.4+.05*g.uniform(-1, 1, X.shape)*(v < .98)*(v > .02); Z[-1] = -.04
    P = np.stack([X*(1-.12*v), Y+.03, Z], -1); m.grid('XanRock', P[::-1], P[::-1, :, :2]/3, (.62+.16*noise(P, 1.9, seed).reshape(X.shape)[::-1])[..., None]*np.array([.80, .84, .66])); R = random.Random(seed)
    for _ in range(4): x = R.uniform(-.35, .35)*w; y = -R.uniform(.25, .7)*d; s = R.uniform(.25, .5); block(m, (x, y, h*.35*(1+y/d)-.1), (s*1.4, s, s*.7), None, .04, 'd', R=R, rough=.25, tone=.7)
    from stones import hull
    hull(m, [(x, y, z) for x in (-w/2, w/2) for y, z in ((0, 0), (0, h*.6), (-d*.7, .05))]); return m


def egg_tier(L=3.66, h=1.8, rows=3, kind='old', seed=1):
    """A wall of small niches for eggs, `rows` high, one every 0.6 m: the tiers of a hatchery. It looks towards -y; some niches hold a broken shell of stone-dry clay."""
    from inside import wall
    n = max(1, round(L/.61)); q = h/(rows+.35); return wall(L=L, h=h, kind=kind, band=None, plinth=False, seed=seed, niches=tuple((round((i+.5)*L/n, 3), round(.10+q*r, 3), .34, round(q*.60, 3), .26) for r in range(rows) for i in range(n)))


PIECES = {f.__name__: f for f in (silt, egg_tier)}

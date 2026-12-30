"""What has grown over the Kothringi's stone since they died: creepers up a round wall, green that falls over its head, and tree roots that grip a wall or
come through a roof. The leaves are lite/climber.py's, shaped to the wall as it stands; what grows from earth is a row of plants.json and never made here."""
import math

import numpy as np

from ko_base import LEAF, WOOD, wave
from ko_paint import GREEN
from lite import climber
from lite.mesh import Face
from sheets import leaf

D = math.pi/180
LOOK = climber.Look(cells=leaf.cells(GREEN), leaf=LEAF, stem=WOOD, stem_col=(.62, .54, .42), flower=.04, size=1.05, full=.85, deep=.75)


class Round(Face):
    """A round wall's outer face as a climber reads it: metres along from the angle a0 (degrees), up, and out. inner: the face that looks to the middle."""
    def __init__(self, r, h, a0, wide, z=0., batter=.03, inner=False, c=(0., 0.)):
        self.r, self.H, self.a0, self.L, self.z, self.batter, self.k, self.c = r, h, a0*D, wide, z, batter, -1 if inner else 1, np.asarray(c, float)
        a = self.a0+self.k*wide/2/r
        self.out = np.array([math.cos(a), math.sin(a), 0.])*self.k

    def at(self, s, h, d=0.):
        s, h, d = np.broadcast_arrays(np.asarray(s, float), np.asarray(h, float), np.asarray(d, float))
        a, q = self.a0+self.k*s/self.r, self.r+self.k*(d+self.batter*(self.H-h))
        return np.stack([self.c[0]+q*np.cos(a), self.c[1]+q*np.sin(a), self.z+h], -1)


def climb(m, r, h, a, high=2.4, wide=2.2, seed=1, holes=(), **k):
    """A creeper up a round wall of outer radius r, rooted at `a` degrees. holes: boxes (degrees from, height, degrees to, height) it keeps off."""
    f = Round(r, h, a-math.degrees((wide/2+.4)/r), wide+.8, **k)
    q = [((b0*D-f.a0+math.pi) % math.tau-math.pi, h0, (b1*D-f.a0+math.pi) % math.tau-math.pi, h1) for b0, h0, b1, h1 in holes]
    climber.climb(m, f, wide/2+.4, LOOK, high=high, wide=wide, seed=seed, holes=[(p*r, h0, o*r, h1) for p, h0, o, h1 in q])


def spill(m, r, h, a, wide=2., drop=1.2, seed=1, back=.3, **k):
    """Green over the head of a round wall, `wide` metres of it about `a` degrees."""
    climber.spill(m, Round(r, h, a-math.degrees((wide/2+.1)/r), wide+.2, **k), .1, wide+.1, LOOK, drop=drop, back=back, seed=seed)


def flat(m, a, b, z, h, root=None, high=2.4, wide=2.2, drop=0., seed=1, holes=()):
    """The same on a straight wall from a to b (x, y), which looks to the right of the way from a to b: a climber at `root` metres, or a spill along it all."""
    f = Face((*a, z), (*b, z), (*a, z+h), (*b, z+h))
    if root is not None:
        climber.climb(m, f, root, LOOK, high=high, wide=wide, seed=seed, holes=holes)
    if drop:
        climber.spill(m, f, .1, f.L-.1, LOOK, drop=drop, seed=seed+1)


def limb(m, P, r0, r1=.012, seed=0, sides=6, col=(.92, .82, .66)):
    """One root or bough through points, thinning, knotted, its bark along it."""
    P = np.asarray(P, float)
    t = np.linspace(0, 1, max(4, 2*len(P)-1))
    k = np.linspace(0, 1, len(P))
    P = np.stack([np.interp(t, k, P[:, i]) for i in range(3)], 1)
    P[1:-1] = (P[:-2]+2*P[1:-1]+P[2:])/4
    T = np.gradient(P, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    e = np.eye(3)[int(np.argmin(np.abs(T).mean(0)))]
    X = np.cross(T, e)
    X /= np.linalg.norm(X, axis=1)[:, None]
    Y = np.cross(T, X)
    A = np.linspace(0, math.tau, sides+1)
    R = (r0+(r1-r0)*t**.8)*(1+.16*np.sin(t*23+seed)+.10*np.sin(t*41+seed*2))
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    Q = P[:, None]+R[:, None, None]*(np.cos(A)[None, :, None]*X[:, None]+np.sin(A)[None, :, None]*Y[:, None])*(1+.10*np.cos(A*3+seed))[None, :, None]
    C = np.clip(.78+.22*wave(Q, .35, seed)[..., None]*np.ones(3), .4, 1)*np.asarray(col)
    m.grid(WOOD, Q, np.stack(np.broadcast_arrays(run[:, None]/2, np.linspace(0, .12, sides+1)[None]), -1), C)


def over(m, face, s, drop=2., r=.10, seed=0, back=.8, fork=3):
    """Roots that come over the head of a wall and down its face, forking as they go. face: Round or lite's Face; s: metres along it."""
    g = np.random.default_rng(seed)
    H = face.H
    top = [face.at(s+g.uniform(-.2, .2), H+.10, -back), face.at(s, H+.17, -.25), face.at(s+g.uniform(-.1, .1), H+.05, .10)]
    for i in range(fork):
        L, x, P = drop*g.uniform(.55, 1.), s, list(top)
        w = g.uniform(-.5, .5)+(i-(fork-1)/2)*.55
        n = max(3, round(L/.45))
        for j in range(1, n+1):
            t = j/n
            x = s+w*t*.7*min(1., L/1.5)+.10*math.sin(j*2.1+seed+i)
            P.append(face.at(x, H-L*t, .035*(1-.5*t)+.015*math.sin(j*1.7+i)))
        limb(m, P, r*g.uniform(.6, 1.), .014, seed+i)


def hanging(m, points, long=(.6, 1.8), r=.03, seed=0, each=3):
    """Roots that have come through a roof and hang: a few from each point, each with its own fork."""
    g = np.random.default_rng(seed)
    for p in np.asarray(points, float).reshape(-1, 3):
        for _ in range(each):
            L = g.uniform(*long)
            a, k = g.uniform(0, 6.3), g.uniform(.05, .28)
            P = [p+[k*t*math.cos(a)+.06*math.sin(t*9+a), k*t*math.sin(a)+.06*math.cos(t*7+a), .12-L*t] for t in np.linspace(0, 1, 6)]
            limb(m, P, r*g.uniform(.6, 1.2), .005, int(g.integers(99)), 4, (.86, .74, .56))
            q = P[3]
            limb(m, [q, q+[.10*math.cos(a+1.4), .10*math.sin(a+1.4), -L*.16], q+[.14*math.cos(a+1.4), .14*math.sin(a+1.4), -L*.38]], r*.5, .004, int(g.integers(99)), 3, (.86, .74, .56))

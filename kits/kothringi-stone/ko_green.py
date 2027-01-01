"""What has grown over the Kothringi's stone since they died: creepers up a round wall, green that falls over its head, and tree roots that grip a wall or
come through a roof. The leaves are lite/climber.py's, shaped to the wall as it stands; what grows from earth is a row of plants.json and never made here."""
import math

import numpy as np

from ko_base import LEAF, ROOTS, WOOD
from ko_paint import GREEN
from lite import climber, cover, grown
from lite.mesh import Face
from sheets import leaf

D = math.pi/180
LOOK = climber.Look(cells=leaf.cells(GREEN), leaf=LEAF, stem=WOOD, stem_col=(.62, .54, .42), flower=0., size=.78, full=1., deep=.75, shade=.90)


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


def limb(m, P, r0, r1=.012, seed=0, sides=None, col=(1., .95, .88), out=None):
    """One root or bough through points: lite/grown.py's, lobed and furrowed."""
    from lite.hand import smooth
    grown.root(m, smooth(np.asarray(P, float), 2), r0, r1, ROOTS, out=out, col=col, seed=seed, sides=sides)


def over(m, face, s, drop=2., r=.10, seed=0, back=.8, fork=3, moss=.35, bounds=None):
    """Roots that come over the head of a wall and grip it, forking as they go. face: Round or lite's Face; s: metres along it."""
    H = face.H
    def F(q, h):
        p = np.asarray(face.at(q, h)).reshape(3)
        n = np.asarray(face.at(q, h, .1)).reshape(3)-p
        return p, n/np.linalg.norm(n)
    g = np.random.default_rng(seed)
    for i in range(max(1, fork//2)):
        grown.grip(m, F, (s+(i-.5)*.5*(fork > 2)+g.uniform(-.15, .15), H+.02), ROOTS, r*g.uniform(.75, 1.15), drop*g.uniform(.9, 1.25), seed=seed*7+i, forks=3, depth=2, moss=moss, head=min(back, .6), bounds=bounds or (s-2.5, s+2.5, 0., H+.1))


def hanging(m, points, long=(.6, 1.8), r=.03, seed=0, each=3):
    """Roots that have come through a roof and hang: a few thick ones from each point and a beard of root hair about them."""
    g = np.random.default_rng(seed)
    P = np.asarray(points, float).reshape(-1, 3)
    for p in P:
        for _ in range(max(1, each//2)):
            L, a = g.uniform(*long), g.uniform(0, 6.3)
            k = g.uniform(.05, .22)
            limb(m, [p+[k*t*math.cos(a)+.07*math.sin(t*9+a), k*t*math.sin(a)+.07*math.cos(t*7+a), .15-L*t] for t in np.linspace(0, 1, 6)], r*g.uniform(.6, 1.2), .004, int(g.integers(9999)), None, (.90, .80, .66))
    grown.hang(m, P, ROOTS, long[1]*.75, max(.005, r*.22), seed, col=(.92, .80, .64), each=each+2, sway=.14)
    grown.hang(m, P+g.normal(0, .05, P.shape)*[1, 1, 0], ROOTS, long[1]*.5, max(.004, r*.12), seed+1, col=(.40, .50, .26), each=each+4, sway=.10)          # moss on them, in threads


def mass(m, face, s, drop, seed=0, r=.035):
    """A root that has found a joint in a wall and come through it: it grips the stone under it, forks, and carries a beard of hair and moss. face: Round or Face, its head at the joint."""
    over(m, face, s, drop, r, seed, back=.1, fork=1, moss=.75, bounds=(s-1.2, s+1.2, face.H-drop*1.3, face.H+.1))
    p = np.asarray(face.at(s, face.H-.02, .07)).reshape(3)
    g = np.random.default_rng(seed+9)
    Q = np.array([np.asarray(face.at(s+x, face.H-.02-abs(x)*.3, .05)).reshape(3) for x in g.normal(0, .16, 5)])
    grown.hang(m, Q, ROOTS, drop*.7, .007, seed, col=(.92, .80, .64), each=5, sway=.12, out=p-np.asarray(face.at(s, face.H-.02, 0.)).reshape(3))
    grown.hang(m, Q+np.array([0, 0, .02]), ROOTS, drop*.55, .005, seed+3, col=(.34, .44, .20), each=8, sway=.10, out=p-np.asarray(face.at(s, face.H-.02, 0.)).reshape(3))          # water weed among them, in threads

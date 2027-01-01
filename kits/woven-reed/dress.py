"""What stands and hangs about a house of reed and is too heavy or too fast to take: each a small model of its own, seen close, set as often as a place wants it.

    from dress import DRESS
    m = DRESS["Crate"](P)                      # its back to +y on y = 0, its middle on x = 0, its foot (or, hung, its peg) on z = 0
    things.hang(m, "DressCrate", at, yaw)      # leaves a hook; the show sets the model there when the scene is whole

A room's shell has a limit of its own, so what fills its corners is never cast into it. Things that a hand would take are goods, never here.
"""
import math

import numpy as np

from lite import cover, craft, wares, works, basketry, drape
from lite.mesh import Mesh
from fittings import _pole

unit, TAU = craft.unit, math.tau
Z = np.array([0, 0, 1.])


def V(*q): return np.array(q, float)


def spin(a): return V(math.cos(a), math.sin(a), 0)


def _cord(m, P, q, r=.008, col=.8): craft.rope(m, q, r, P.fibre, sides=4, col=col, tail=False)


def _knot(m, P, p, r=.020):
    for a in (0, 1.6):
        craft.bind(m, p, spin(a), r*.6, 2, P.fibre, r*.42, sides=5)


def _harness(m, P, prof, at, h, n=6, rings=(.34, .66), r=.009, seed=0):
    """Rope drawn round a jar: cords from foot to neck, slung in turn to either side, and rings that hold them. prof(z): its radius at a height, in shares of h."""
    g = np.random.default_rng(seed)
    for z in rings:
        _cord(m, P, [at+spin(a)*(prof(z)+r)+Z*(z*h+.008*math.sin(3*a+seed)) for a in np.linspace(0, TAU, 15)], r)
    for i in range(n):
        a = i*TAU/n+g.uniform(-.08, .08)
        _cord(m, P, [at+spin(a+.26*math.sin(math.pi*2*z)*(-1)**i)*(prof(z)+r)+Z*z*h for z in (.03, .18, rings[0], .5, rings[1], .80, .90)], r)
        _knot(m, P, at+spin(a+.26*math.sin(math.pi*2*rings[0])*(-1)**i)*(prof(rings[0])+r*1.6)+Z*rings[0]*h)


def jars(P):
    """Three store jars, two in rope to be carried on a pole, one with a cloth tied over its mouth."""
    m = Mesh()
    for i, (x, y, h, r, ware) in enumerate(((-.27, -.30, .74, .25, 0), (.30, -.27, .60, .22, 1), (.02, -.68, .44, .19, 0))):
        at = V(x, y, 0)
        m.add(wares.jar(P.goods, f"ware{ware}", h, r, handles=False, lid=P.wood if i == 0 else None, seed=i+3), at, i*1.3, tint=(.80, .72, .88)[i])
        prof = lambda z, r=r: float(np.interp(z, [0, .04, .26, .40, .55, .65, .77, .90, .94, 1], [.54*r, .56*r, .86*r, .97*r, r, .95*r, .80*r, .50*r, .47*r, .6*r]))
        if i < 2:
            _harness(m, P, prof, at, h, 6-i, seed=i)
        else:                                               # a cloth over it, drawn down and tied
            A, R = np.linspace(0, TAU, 15), ((0, h+.030), (r*.46, h+.026), (r*.64, h), (r*.56, h*.93), (r*.74, h*.84))
            G = np.array([[at+spin(a)*(q*(1+(.10*math.sin(a*6)+.05*math.sin(a*11)) *(k > 2)))+Z*(z-.012*math.sin(a*5)*(k > 3)) for a in A] for k, (q, z) in enumerate(R)])
            m.grid(P.fibre.mat, G, np.array([[(.2+a*.05, P.fibre.v("mat", .1+.16*k)) for a in A] for k in range(5)]), np.array([.8, .85, .8, .5, .8])[:, None, None]*np.ones((5, 15, 1))*V(.95, .85, .70), True, flip=True)
            craft.bind(m, at+Z*h*.925, Z, r*.545, 3, P.fibre, .009, sides=14)
            _cord(m, P, [at+V(0, -r*.6, h*.92), at+V(.03, -r*.86, h*.80), at+V(.01, -r*1.02, h*.62)], .006)
    return m


def crate(P):
    """A crate of old planks with a net hauled down over it and made fast."""
    m, g = Mesh(), np.random.default_rng(4)
    w, d, h = .82, .56, .50
    c = V(0, -d/2-.05, 0)
    for s in (-1, 1):
        for k in range(4):
            z = .03+k*(h-.05)/4+.055
            craft.member(m, c+V(-w/2, s*d/2, z), c+V(w/2+g.uniform(-.02, .02), s*d/2+g.uniform(-.006, .006), z+g.uniform(-.008, .008)), .024, .106, P.wood, f"board{k}", arris=.004, seed=k+s, col=g.uniform(.55, .85))
            craft.member(m, c+V(s*w/2, -d/2, z), c+V(s*w/2, d/2, z), .024, .106, P.wood, f"board{(k+2) % 4}", arris=.004, seed=k+9+s, col=g.uniform(.5, .8))
        for q in (-1, 1):
            craft.member(m, c+V(s*(w/2-.03), q*(d/2+.018), .0), c+V(s*(w/2-.03), q*(d/2+.018), h+.01), .06, .022, P.wood, "beam1", arris=.004, seed=5, col=.6)
    for k in range(5):
        y = -d/2+.06+k*(d-.12)/4
        craft.member(m, c+V(-w/2-.02, y, h), c+V(w/2+.02+g.uniform(-.03, .02), y, h+g.uniform(-.004, .006)), .104, .022, P.wood, f"board{k % 4}", arris=.004, seed=k+20, col=g.uniform(.6, .9))
    def on(u, v):                                           # over the front, the top and down the back
        z, y = (v*h, -d/2-.036) if v < 1 else (h+.022, -d/2+(v-1)*d)
        return c+V(u*(w/2+.02), y, z+.010*math.sin(u*9+v*7)*(v > 1))
    n = 9
    for s in (-1, 1):
        for i in range(-n, n+1):
            q = [on(u, v) for v in np.linspace(.12, 1.95, 9) for u in [(i/n*2+s*(v-1)*1.0)] if abs(u) <= 1.02]
            if len(q) > 1:
                _cord(m, P, q, .0065, .75)
    for v in (.12, 1.95):
        _cord(m, P, [on(u, v+.02*math.sin(u*8)) for u in np.linspace(-1.05, 1.05, 11)], .011)
    for i in range(6):
        u = -.9+.36*i
        p = on(u, .12)
        _knot(m, P, p)
        if i % 2:
            _cord(m, P, [p, p+V(.02, -.03, -.05), p+V(.05, -.05, -.056)], .008)
    return m


def baskets(P):
    """Four baskets a family has had for years: a creel with its lid on, a wide one of reed cut for mending, one of roots, and one on its side."""
    from woven import tilt
    m, g, F = Mesh(), np.random.default_rng(8), P.fibre
    basketry.basket(m, V(-.28, -.33, 0), F, r=.28, h=.62, form="creel", lid=True, col=P.age(.45), band=[(.30, .40, V(.42, .12, .07)), (.70, .76, V(.10, .17, .18))], seed=1, yaw=.5, rows=14, stakes=9)
    b = V(.28, -.30, 0)
    top = basketry.basket(m, b, F, r=.29, h=.34, form="pannier", col=P.age(.30), seed=2, worn=.3, rows=8, stakes=9)
    for i in range(15):                                     # reed cut for mending
        o = spin(g.uniform(0, TAU))*g.uniform(.02, .19)
        cover.bundle(m, [b+o*.6+Z*.10, b+o*1.05+Z*(.36+g.uniform(0, .12)), b+o*1.6+Z*(.50+g.uniform(0, .24))], [.020, .018, .010], F, tie=9, sides=5, rope=0, col=P.age(g.uniform(0, .5)), pinch=1., brush=(False, i % 2 == 0), seed=i)
    c = V(.24, -.68, 0)
    top = basketry.basket(m, c, F, r=.17, h=.20, form="bowl", col=P.age(.55), seed=3, hoop=True)
    m.add(wares.heap(P.goods, "roots", .145, .07, seed=3), c+Z*(top-.05))
    q = Mesh()
    basketry.basket(q, (0, 0, 0), F, r=.17, h=.26, form="tub", col=P.age(.6), seed=4, worn=.4, rows=7)
    tilt(m, q, V(-.14, -.72, .165), V(1, .25, 0), V(0, 0, 1))
    return m


def coils(P):
    """Four coils of rope and a heaving line on a plank with pegs."""
    m, g = Mesh(), np.random.default_rng(5)
    craft.member(m, V(-.62, -.035, 0), V(.62, -.035, .01), .045, .12, P.wood, "board1", arris=.008, seed=3, col=.62)
    for i, x in enumerate((-.48, -.16, .17, .48)):
        _pole(m, P, (x, -.02, .0), (x, -.17, .035), .016, i)
        r, n = (.16, .13, .18, .12)[i], (7, 5, 8, 6)[i]
        for k in range(n):
            q, d = r*g.uniform(.88, 1.10), g.uniform(-.018, .018)
            craft.rope(m, [V(x+q*math.sin(a)*.62+d, -.075-.013*k+.012*math.sin(2*a+k), .02-q*1.5+q*1.5*math.cos(a)) for a in np.linspace(0, TAU, 17)], (.014, .010, .012, .017)[i], P.fibre, sides=5, col=g.uniform(.62, 1.)*(.8 if i % 2 else 1), tail=False)
        craft.bind(m, V(x, -.11, .02-r*1.1), V(1, .05, .1), .050, 4, P.fibre, .012, sides=8)
        craft.rope(m, [V(x+.03, -.14, .02-r*1.5), V(x+.05, -.15, -r*2.6), V(x+.02, -.13, -r*3.3)], .010, P.fibre, sides=4)
    return m


def mats(P):
    """A pole on two pegs with a mat rolled up under it and a fish trap's sleeve of cane beside: what comes down at night and goes up by day. The pole is z = 0."""
    m = Mesh()
    for s in (-1, 1):
        craft.bent(m, [V(s*.58, .06, -.03), V(s*.58, -.13, -.03), V(s*.58, -.18, .035)], .034, .034, P.wood, "beam1", up=(1, 0, 0), arris=.006)
    works.pole(m, V(-.78, -.12, .012), V(.80, -.12, .020), .026, P.wood, seed=3, sides=8, col=.75)
    c = lambda x: V(x, -.13, -.20)
    cover.bundle(m, [c(-.46), c(-.1), c(.44)], .100, P.fibre, tie=.42, sides=16, row="mat", col=P.age(.15)*.95, rope=0, pinch=.94, seed=3)
    for s, x in ((-1, -.46), (1, .44)):
        craft.rope(m, [V(x+s*.034, -.13+.094*t/(3.5*TAU)*math.cos(t), -.20+.094*t/(3.5*TAU)*math.sin(t)) for t in np.linspace(.6, 3.5*TAU, 40)], .0068, P.fibre, "bark", sides=4, col=.6, tail=False)
    for x in (-.28, .26):
        craft.bind(m, c(x), V(1, 0, 0), .096, 3, P.fibre, .010, sides=16)
        for y in (-.045, .045):
            _cord(m, P, [c(x)+V(0, y*2.0, .03), V(x, -.12+y*.7, .02)], .008)
    g = np.random.default_rng(3)
    for i in range(5):                                      # the mat's last edge, let go
        a = V(-.40+.17*i, -.232, -.215)
        cover.fringe(m, a, a+V(.17, 0, 0), V(g.uniform(-.1, .1), -.05, -1), .13, V(0, -1, .1), P.fibre, P.age(.2)*g.uniform(.7, 1.), g)
    return m


def rugs(P):
    """Two mats one over the other, worn through where people sit, their ends loose. They lie from y = -.65 to .65, a hand's width off no wall."""
    m, g = Mesh(), np.random.default_rng(9)
    for i, (w, d, a, z, k) in enumerate(((1.75, 1.10, .0, .022, .50), (1.15, .78, .34, .050, .86))):
        x, y = spin(a), spin(a+TAU/4)
        o = V(-.05+.12*i, .04-.10*i, z)
        n, r = 9, 7
        lip = lambda t, s: 1-.04*abs(math.sin(t*7+s))-.10*max(0, abs(2*t-1)-.78)
        Q = np.array([[o+x*w*(u-.5)*lip(t, i)+y*d*(t-.5)*lip(u, i+2)+Z*(.012*max(0, math.sin(u*7+3*i)*math.sin(t*5+i))**2+(.035 if (u > .95 and t > .9 and i) else 0)) for u in np.linspace(0, 1, n+1)] for t in np.linspace(1, 0, r+1)])
        cover.mat_over(m, Q, P.fibre, fringe=.15, thick=.020, col=P.age(.25+.2*i)*k, out=(0, 0, 1), seed=i+4)
        for e, s in ((Q[0], 1), (Q[-1], -1)):
            for p, q in zip(e, e[1:]):
                cover.fringe(m, p+Z*.006, q+Z*.006, y*s+x*g.uniform(-.25, .25), g.uniform(.16, .30), Z, P.fibre, P.age(.4)*g.uniform(.55, .95), g)
    return m


def sacks(P):
    """Three sacks tied at the neck, slumped against one another, and a fourth that lies before them."""
    m = Mesh()
    for i, (x, y, h, r, lean) in enumerate(((-.24, -.26, .64, .225, (.05, .10)), (.23, -.27, .56, .215, (-.10, .08)), (.02, -.62, .40, .19, (.04, .22)))):
        drape.sack(m, (x, y, 0), P.weave, h=h, r=r, col=((.86, .78, .64), (.72, .66, .56), (.92, .80, .62))[i], tie=P.fibre, slump=(.25, .4, .6)[i], full=(.95, .85, .7)[i], lean=lean, yaw=i*1.3, seed=i+6)
    return m


def netting(P):
    """A net hung in a bunch from two pegs with its floats and a gourd in it. The pegs are z = 0."""
    import lived as L
    m, g = Mesh(), np.random.default_rng(12)
    for s in (-1, 1):
        _pole(m, P, (s*.42, .03, 0), (s*.42, -.14, .03), .017, s+4)
    n, k = 13, 11
    X = np.array([[V((u-.5)*.86*(1-.25*math.sin(math.pi*t)), -.07-.10*math.sin(math.pi*u)*math.sin(math.pi*min(1, t*1.1))-.03*math.sin(u*19)*t, .02-.16*math.sin(math.pi*u)*(1-t)-t*(.62+.42*math.sin(math.pi*u))) for u in np.linspace(0, 1, n)] for t in np.linspace(0, 1, k)])
    for j in range(k-1):                                    # its meshes
        for i in range(n-1):
            a, b = (X[j, i], X[j+1, i+1]) if (i+j) % 2 else (X[j, i+1], X[j+1, i])
            _cord(m, P, [a, (a+b)/2-V(0, .006, .012), b], .0055, .62+.2*(j % 2))
    for e, r in ((X[0], .013), (X[-1], .012)):
        _cord(m, P, list(e), r)
    for i in range(1, n, 2):                                # floats of bark along its head, stones at its foot
        cover.bundle(m, [X[0, i]-V(.045, .02, 0), X[0, i]+V(.045, -.02, 0)], .026, P.wood if False else P.fibre, tie=9, sides=8, row="bark", rope=0, col=P.age(.2)*.9, pinch=1.)
        p = X[-1, i]-Z*.03
        m.lathe(P.earth, p-Z*.025, [(.004, 0), (.026, .012), (.030, .028), (.018, .046), (.004, .050)], n=7, col=(.42, .42, .40))
    return m


def shells(P):
    """A heap of opened shell against a wall, as a pearl cutter throws it: whole valves one on another, most of them belly down."""
    from things import valve
    m, g = Mesh(), np.random.default_rng(31)
    for i in range(74):
        t = i/74
        r, a = .60*math.sqrt(1-t)*g.uniform(.6, 1.05), g.uniform(math.pi, TAU)
        p = V(r*math.cos(a), r*math.sin(a)*.95-.06, .02+.30*t+.05*g.random())
        o = unit(V(math.cos(a)*.6, math.sin(a)*.6, 0)+Z*g.uniform(.3, 1.2)+g.normal(0, .25, 3))
        valve(m, P, p, o if g.random() < .7 else -o, spin(g.uniform(0, TAU)), g.uniform(.050, .092), i, V(.95, .88, .80)*g.uniform(.55, 1.05)*((1, 1, 1), (.80, .92, .95), (1, .86, .82))[i % 3])
    return m


def clams(P):
    import lived
    return lived.clams(P, 1.0, 2, 3)


def wet_shell(P):
    import lived
    return lived.filled(P, "shell", .24, .24, 1, "tub")


DRESS = dict(Clams=clams, WetShell=wet_shell, Shells=shells, Jars=jars, Crate=crate, Baskets=baskets, Coils=coils, Mats=mats, Rugs=rugs, Sacks=sacks, Netting=netting)
FLOOR = dict(Jars=(1.05, .95, .74), Crate=(.90, .66, .54), Baskets=(1.15, .85, .72), Sacks=(.95, .85, .64))          # how much floor each takes: wide, deep, high

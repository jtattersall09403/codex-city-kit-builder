"""Houses of bent poles under a skin: long ones carried along a path, round ones turned about a post. Outside, inside, doors, windows, roofs' ends.

    import woven as W
    m = W.run(P, [(0, 0), (0, 12)], 5.2, 3.6, skin='thatch', ends=('door', 'wall'))      # a hall: a path on the ground, a width and a height (or one a point)
    r = W.run_inside(P, ...the same...)                                                    # the room under it
    m = W.round_(P, 3.1, 4.2, 'dome', skin='thatch', doors=(0.,))                          # a house: foot radius, height, profile; a door at each angle
    r = W.round_inside(P, ...the same...)
    leaf = W.leaf(P)                                                                       # the door itself, a model of its own

SNAP. A long house comes in bays of 2.4 m; its widths are 2.4, 3.6, 4.8, 6.0 and its heights 2.6, 3.6, 4.8. A round house has foot radii 1.6, 2.2, 3.0,
4.2. Door heads are 2.12 over the floor and 1.16 wide, so any leaf fits any house, any raft and any bank. Everything stands on z = 0, its floor.
`age` runs from 0 (this year's) to 1 (rotten): tone, and past .7 also slumped and torn. Angles are the way a door looks, radians, 0 along +x.

Outside a closed house has no hole: the door's hood stands out from the skin and the leaf closes it. A run with ends=('open', ...) is walked through.
"""
import math

import numpy as np

import woven_skins as K
from lite import beasts, cover, craft, reed, works
from lite.mesh import Mesh

unit, TAU = craft.unit, math.tau
DOOR_W, DOOR_H, BAY = 1.16, 2.12, 2.4
Z = np.array([0, 0, 1.])


def V(*q): return np.array(q, float)


def spin(a): return V(math.cos(a), math.sin(a), 0)


# ------------------------------------------------------------------------------------------------ shapes
def section(kind, s):
    """The bent pole's line for s from 0 (left foot) over the top (.5) to 1: across in half widths, up in heights."""
    a = math.pi*(1-s)
    if kind == "round":
        return math.copysign(abs(math.cos(a))**.80, math.cos(a)), abs(math.sin(a))**.80
    if kind == "loaf":                                      # upright at the foot, then flat over
        return math.copysign(abs(math.cos(a))**.55, math.cos(a)), abs(math.sin(a))**.62
    if kind == "ogive":                                     # drawn up to a soft point
        x = abs(math.cos(a))**.95
        return math.copysign(x, math.cos(a)), (1-x**1.75)**.86
    if kind == "slope":                                     # one side only: a bank, a lean-to, a roof that runs into water
        return -1+2*s, math.sin(math.pi/2*min(1, s*1.08))**.9
    raise ValueError(kind)


def profile(kind, t):
    """A round house's outline for t from 0 (foot) to 1 (top): radius in foot radii, up in heights."""
    if kind == "dome":
        a = t*math.pi/2
        return math.cos(a)**.88*(1-.10*t), math.sin(a)**.92*(1-.14*t)+.14*t**2.2
    if kind == "cone":                                      # a little hollow under the tip, a little full at the foot
        return (1-t)**1.02*(1+.12*math.sin(math.pi*t)), t
    if kind == "basket":                                    # an upturned creel: out to the shoulder, then drawn in
        x = 1-.05*math.sin(min(1, t/.18)*math.pi)*(t < .18)+.21*math.sin(max(0., min(1, (t-.10)/.46))*math.pi)
        return x*(1-max(0, (t-.40)/.60)**2.2)**.62, t
    if kind == "quill":                                     # slender, drawn in above the foot, flared at the lip
        lip = .84                                           # past the lip a low roof closes it
        q = min(t, lip)
        x = 1-.34*math.sin(math.pi*min(1, q*1.12))**1.3+.30*max(0, q-.58)/.28
        return (x, q) if t <= lip else (x*(1.06-1.06*((t-lip)/(1-lip))**.9), q+(t-lip)*(.95 if t > lip+.004 else 0))
    if kind == "lantern":
        return .90+.10*math.sin(math.pi*t), t
    if kind == "hump":                                      # low and broad
        a = t*math.pi/2
        return math.cos(a)**.6, math.sin(a)
    raise ValueError(kind)


class Path:
    """A line on the ground with a width and a height at every point of it, measured from 0 to 1 by its length."""
    def __init__(self, points, w, h, z=0., bulge=0., bays=None):
        P = np.array([[*p, 0.][:3] for p in points], float)
        if len(P) == 2:
            P = np.linspace(P[0], P[1], 9)
            w, h, z = (np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, np.size(q)), np.ravel(q)) for q in (w, h, z))
        n = len(P)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]
        self.L = float(self.s[-1])
        self.P = P
        self.w, self.h, self.z = (np.interp(self.s/self.L, np.linspace(0, 1, np.size(q)), np.ravel(np.asarray(q, float))) for q in (w, h, z))
        self.bays = bays or max(1, round(self.L/BAY))
        self.bulge = bulge

    def at(self, u):
        s = float(np.clip(u, 0, 1))*self.L
        p = V(np.interp(s, self.s, self.P[:, 0]), np.interp(s, self.s, self.P[:, 1]), np.interp(s, self.s, self.z))
        e = .02*self.L
        q = [V(np.interp(np.clip(s+d, 0, self.L), self.s, self.P[:, 0]), np.interp(np.clip(s+d, 0, self.L), self.s, self.P[:, 1]), 0) for d in (-e, e)]
        f = unit(q[1]-q[0])
        k = 1+self.bulge*abs(math.sin(math.pi*u*self.bays))-self.bulge*.5
        return p, f, V(-f[1], f[0], 0), float(np.interp(s, self.s, self.w))/2*k, float(np.interp(s, self.s, self.h))*k

    def skin(self, kind, off=0., slump=0., seed=0):
        """The roof as S(u, s): u along it, s from the left foot over the top to the right foot; and the way out from it."""
        def S(u, s):
            p, f, l, w, h = self.at(u)
            x, y = section(kind, s)
            if slump:
                q = math.sin(u*9+seed)*math.sin(u*23+2*seed)
                h = h*(1-slump*(.20+.30*max(0, q)))
                x = x*(1+slump*.10*(1-y))
            v = p-l*x*w+Z*y*h
            if off:
                o = out(u, s)
                v = v+o*off
            return v

        def out(u, s):
            p, f, l, w, h = self.at(u)
            x, y = section(kind, s)
            if kind == "slope":
                return unit(-l*-.55+Z*(.35+y)) if s < 1 else Z
            return unit(-l*x*h*.8+Z*(y*w+.02)+Z*.04)
        return S, out


class Turn:
    """A round house's outline: radius r at the foot, h high, leaning by `lean` metres at the top along `way`."""
    def __init__(self, r, h, kind, lean=0., way=0., sag=0.):
        self.r, self.h, self.kind, self.lean, self.way, self.sag = r, h, kind, lean, way, sag

    def mid(self, t): return spin(self.way)*self.lean*t**1.8

    def at(self, a, t, off=0.):
        x, y = profile(self.kind, t)
        q = 1-self.sag*(.12+.10*math.sin(3*a))*y
        v = self.mid(y)+spin(a)*x*self.r+Z*y*self.h*q
        return v+self.out(a, t)*off if off else v

    def out(self, a, t):
        e = 2e-3
        (x0, y0), (x1, y1) = profile(self.kind, max(0, t-e)), profile(self.kind, min(1, t+e))
        dr, dz = (x1-x0)*self.r, (y1-y0)*self.h
        return unit(spin(a)*dz-Z*dr+Z*1e-6)

    def surface(self, a0=0., a1=TAU, t0=0., t1=1., off=0.):
        return (lambda u, t: self.at(a0+(a1-a0)*u, t0+(t1-t0)*t, off)), (lambda u, t: self.out(a0+(a1-a0)*u, t0+(t1-t0)*t))

    def height(self, z):
        """t where the outline is z high."""
        T = np.linspace(0, 1, 200)
        return float(np.interp(z, [profile(self.kind, t)[1]*self.h for t in T], T))

    def radius(self, z): return profile(self.kind, self.height(z))[0]*self.r


# ------------------------------------------------------------------------------------------------ skins
def lay(m, S, out, P, skin, age=.2, seed=0, fine=False, bays=4, under=False, thick=.15, planes=None, near=True):
    """One skin on any surface S(u, t), t up it from a foot."""
    F, tone = P.fibre, P.age(age)
    if skin == "thatch":
        g = np.random.default_rng(seed)
        new, spots = P.age(max(0, age-.35)), g.uniform(-9, 9, (3, 3))

        def tint(p):
            q = math.sin(p[0]*.9+spots[0, 0])*math.sin(p[1]*.8+spots[0, 1])+.6*math.sin(p[2]*1.7+spots[1, 0]+p[0]*.5)
            return tone if q < .55 else new
        reed.coat(m, S, F, course=.52 if near else .60, thick=thick, seed=seed, under=under, out=out, tint=tint, age=.25+.5*age, patch=.12, moss=.25*age, rag=.8+.7*age, fine=near)
    elif skin == "woven":                                   # panels between the ribs, two tones in turn, dark at the foot and under the smoke
        a, b = tone, tone*np.array((.50, .45, .42))
        H = max(float(np.asarray(S(.5, t))[2]) for t in (.5, 1.))
        for i in range(bays):
            for j, (t0, t1) in enumerate(((0., .34), (.34, .68), (.68, 1.))):
                def shade(u, t, i=i, t0=t0, t1=t1):
                    p = S((i+u)/bays, t0+(t1-t0)*t)
                    return (a if (i+j) % 2 else b)*K.wet(p[2], p[0], p[1], .7, .55)*K.smoked(p[2], H, .45)*(.92+.12*math.sin(p[0]*2.1+p[2]*3))
                cover.skin(m, lambda u, t, i=i, t0=t0, t1=t1: S((i+u)/bays, t0+(t1-t0)*t), F, "mat", lambda u, t, i=i, t0=t0, t1=t1: out((i+u)/bays, t0+(t1-t0)*t), wide=.6, col=shade, seed=seed+i*3+j)
    elif skin == "wicker":
        K.wicker(m, S, out, P, age, seed, patches=((.21, .40, 1.3, .9), (.45, .36, 1.4, 1.2), (.62, .55, 1.0, .7), (.84, .42, 1.2, .9)))
    elif skin == "plank":
        K.planks(m, S, out, P, seed)
    elif skin == "painted":
        from paint import planes as painted
        painted(m, S, out, P, seed=seed, bays=bays, pattern=planes, wall=True)
    elif skin == "hide":                                    # drawn in a little between two ribs
        K.pelts(m, S, out, P, seed, age, bays=bays)
        if under:                                           # open at an end, so its inside is seen: the flesh side, dark
            cover.skin(m, S, P.skin, "hide", lambda u, t: -np.asarray(out(u, t), float), wide=.45, high=.55, col=lambda u, t: V(.30, .19, .115)*(.70+.30*math.sin(u*31+t*9)*math.sin(t*17)), seed=seed+5, off=.03)
    elif skin == "shell":
        cover.scales(m, S, P.skin, size=.46, seed=seed, out=out, col=tuple(np.clip(np.array((1., .99, .95))*(1-.35*age), 0, 1)), under=.30)
    elif skin == "turf":
        from fields import turf
        turf(m, S, out, P, seed=seed)
    elif skin == "lit":
        from paint import lit_wall
        lit_wall(m, S, out, P, bays, seed)
    elif skin == "none":
        pass
    elif skin == "reed":                                    # bare reed sewn upright, as a wall is
        K.bundled(m, S, out, P, age, seed)
    else:
        raise ValueError(skin)


def rib(m, P, line, r=.07, kind=None, seed=0, age=.2, feet=.25, dim=1.):
    """What holds a skin up or down, along a line: a bundle of reed, a bent pole, a bone."""
    kind, L = kind or P.rib, np.asarray(line, float)
    if kind == "reed":
        cover.bundle(m, L, r, P.fibre, tie=.62 if r < .14 else .66, sides=6 if r < .14 else 12, seed=seed, col=P.age(age)*.92*dim, rope=.012 if r < .14 else .026, row="reed", pinch=.90 if r < .14 else .985, turns=2 if r < .14 else 4)
    elif kind == "pole" and r >= .07:                       # a post near the eye: a trunk used as it grew, with its rope
        from lite import hand
        hand.log(m, L, r*1.15*np.linspace(1.12, .78, len(L)), P.wood, "beam0", seed, .74*dim, sides=8, knots=2)
    elif kind == "pole":
        craft.bent(m, L, r*1.5, r*1.5, P.wood, "beam0", up=unit(np.cross(L[-1]-L[0], L[len(L)//2]-L[0])+1e-9), arris=r*.4, col=.80*dim, seed=seed)
    elif kind == "bone":
        n = len(L)
        R = r*(1.45-.75*np.abs(np.linspace(-1, 1, n))**1.5)
        g = np.random.default_rng(seed+8)
        R = R*(1+.06*np.sin(np.arange(n)*1.7+seed)+.04*g.normal(size=n).clip(-1, 1))*g.uniform(.92, 1.08)
        beasts.bone(m, L, R*1.1, P.bone, sides=10, flat=.82, seed=seed, col=np.array((.96, .90, .78))*dim*g.uniform(.80, 1.), up=unit(np.cross(L[-1]-L[0], L[len(L)//2]-L[0])+1e-9))
    else:
        raise ValueError(kind)


def hoop(S, u, n=15, s0=0., s1=1.):
    return np.array([S(u, s) for s in np.linspace(s0, s1, n)])


# ------------------------------------------------------------------------------------------------ doors and windows
def arch(w, h, n=11, spring=.62):
    """A door mouth's inner line: upright to the spring, then round. (across, up)"""
    a = np.linspace(math.pi, 0, n-2)
    k = h*spring
    return np.array([(-w/2, 0), *[(w/2*math.cos(q), k+(h-k)*math.sin(q)) for q in a], (w/2, 0)])


def leaf(P, w=DOOR_W, h=DOOR_H, seed=0, kind=None):
    """A door: a frame of poles filled with mat, hide or painted boards. Its foot is on z = 0, its middle on x = 0, and it looks along -y. Two sheets."""
    m, kind = Mesh(), kind or P.door
    L = arch(w-.05, h-.05, 13)
    ring = [V(x, 0, z+.03) for x, z in L]
    for a, b in zip(ring, ring[1:]+ring[:1]):
        works.pole(m, a-unit(b-a)*.02, b+unit(b-a)*.02, .034, P.wood, seed=seed, sides=5, caps=(False, False), col=.8)
    X = lambda u, t: V((u-.5)*np.interp(t*(h-.05), [q[1] for q in L[:7]], [2*abs(q[0]) for q in L[:7]]), 0, .03+t*(h-.09))
    if kind == "boards":                                    # split boards edge to edge under straps of old metal, a ring to pull it by
        n = 6
        for i in range(n):
            x = (i+.5)/n*(w-.09)-(w-.09)/2
            top = min(np.interp(abs(e), [abs(q[0]) for q in L[:7]][::-1], [q[1] for q in L[:7]][::-1]) for e in (x-.05, x+.05))
            craft.member(m, V(x, 0, .035), V(x, 0, max(.5, top-.005)), (w-.09)/n-.007, .046, P.wood, f"board{i % 4}", up=(0, 1, 0), arris=.006, seed=seed+i, col=(.72, .56, .66, .50, .70, .60)[i])
        # A recessed woven lining closes the wedges over the board ends.
        for side in (-1,1):
            cover.skin(m, X, P.fibre, "mat", (0,side,0), wide=.3, high=.13,
                       col=P.age(.45)*.48, seed=seed, off=.009)
        S_ = craft.Stock(P.metal.mat, P.metal.rows, P.metal.metres, "iron", whole=getattr(P.metal, "whole", None))
        row = "strap" if "strap" in P.metal.rows else next(iter(P.metal.rows))
        for z in (.34, 1.44):
            q = np.interp(z, [r[1] for r in L[:7]], [abs(r[0]) for r in L[:7]])
            for y in (-.030, .030):
                craft.member(m, V(-q+.01, y, z), V(q-.16, y, z), .029, .104, S_, row, up=(0, 0, 1), arris=.003, seed=seed, col=.9)
                craft.turned(m,V(-q+.034,y,z-.088),Z,[(0,.034),(.015,.041),(.16,.041),(.176,.034)],S_,row,sides=9)
                for x in np.linspace(-q+.07, q-.24, 5):
                    craft.turned(m, V(x, y*1.2, z), V(0, math.copysign(1, y), 0), [(0, .023), (.018, .019), (.024, .006)], S_, row, sides=6, col=.9)
        for y in (-1, 1):
            craft.rope(m, [V(w/2-.19+.055*math.sin(t), y*.046, 1.02+.055*math.cos(t)) for t in np.linspace(0, TAU, 13)], .008, craft.Stock(P.metal.mat, P.metal.rows, P.metal.metres, "fibre"), row, sides=5, tail=False)
        m.solid((0, 0, h/2), (w-.06, .09, h-.02))
        return m
    if kind == "mat":
        for y in (-1, 1):
            cover.skin(m, X, P.fibre, "mat", (0, y, 0), wide=.3, high=.11, col=P.age(.15)*.9, seed=seed, off=.016)
    else:
        for y in (-1, 1):
            if kind == "painted" and P.paints:
                from paint import sunburst
                sunburst(m, X, (0, y, 0), P, off=.016, seed=seed)
            else:
                K.pelts(m, X, lambda u, t, y=y: V(0, y, 0), P, seed+(y > 0), .3, (.42, .40), stitch=.10, damp=True, cell=.2)
    for z in (.42, 1.02, 1.60):
        q = np.interp(z, [r[1] for r in L[:7]], [abs(r[0]) for r in L[:7]])
        works.pole(m, (-q, -.045, z), (q, -.045, z), .024, P.wood, seed=seed+3, sides=5, caps=(False, False), col=.75)
        for x in (-q, q):
            craft.wrap(m, (x, -.012, z), (0, 0, 1), .085, .12, 3, P.fibre, .010)
    works.pole(m, (w/2-.20, -.085, .92), (w/2-.20, -.085, 1.22), .018, P.wood, sides=5, col=1.)           # the pull
    for z in (.94, 1.20):
        works.pole(m, (w/2-.20, -.085, z), (w/2-.20, -.02, z), .012, P.wood, sides=4, caps=(False, False))
    m.solid((0, 0, h/2), (w-.06, .09, h-.02))
    return m


def mouth(P, deep=1.2, w=DOOR_W, h=DOOR_H, skin="thatch", age=.2, seed=0, hood=True, r=.13):
    """A door's hood: a short tunnel out of a skin that leans away, with a bound arch round its mouth. It looks along -y, its mouth on y = 0, running
    back to y = +deep. The leaf's plane is y = SET."""
    m = Mesh()
    line = arch(w+.10, h+.06, 13)
    if hood:
        W, H = w+.62, h+.36
        path = Path([(0, deep), (0, .06)], W, H)
        S, out = path.skin("loaf")
        for side in (0, 1):
            f = (lambda u, t: S(u, t*.5)) if side == 0 else (lambda u, t: S(1-u, 1-t*.5))
            o = (lambda u, t: out(u, t*.5)) if side == 0 else (lambda u, t: out(1-u, 1-t*.5))
            lay(m, f, o, P, skin if skin in ("thatch", "turf") else "thatch", age, seed+side, bays=1, thick=.12)
        big = [V(section("loaf", s)[0]*W/2, .03, section("loaf", s)[1]*H) for s in np.linspace(0, 1, 15)]
        cover.bundle(m, big, r, P.fibre, tie=.42, sides=7, seed=seed, col=P.age(age))
        face = [(q, 0) for q in big]
        inner = [V(x, 0, z) for x, z in line]
        for i in range(12):                                 # reed between the arch and the opening
            a, b = big[round(i*14/12)], big[round((i+1)*14/12)]
            c, d = inner[i], inner[i+1]
            if np.linalg.norm(np.cross(b-a, d-a)) > 1e-5:
                q = [V(p[0], .05, p[2]) for p in (a, b, d, c)]
                g = .13*i
                va, vb = P.fibre.v("reed", .1), P.fibre.v("reed", .8)
                craft._quad(m, P.fibre.mat, q, [(g, va), (g+.2, va), (g+.2, vb), (g, vb)], P.age(age)*.62, [V(0, -1, 0)]*4)
        del face
    cover.bundle(m, [V(x, .02, z) for x, z in line], .062, P.fibre, tie=.34, sides=6, seed=seed+5, col=P.age(age)*.86, rope=.010)
    R = [V(x, 0, z) for x, z in line]                      # the reveal, back to the leaf and a little past it
    q = np.array([[p+V(0, y, 0) for p in R] for y in (.02, SET+.10)])
    run = np.r_[0, np.cumsum([np.linalg.norm(b-a) for a, b in zip(R, R[1:])])]/2
    va, vb = P.fibre.v("reed", .1), P.fibre.v("reed", .5)
    m.grid(P.fibre.mat, q, np.array([[(s, v) for s in run] for v in (va, vb)]), P.age(age)*.5, True, flip=True)
    W2 = w/2+.10
    for x in (-W2-.13, W2+.13):
        m.solid((x, deep/2, h/2), (.24, deep, h))
    m.solid((0, deep/2, h+.24), (w+.6, deep, .3))
    return m


SET = .30


def window(P, w=.95, h=.80, seed=0, glow=True, reveal=0.):
    """A window of open cane: a bound frame proud of the skin, canes across a warm pane. It looks along -y, its middle on 0. For either side of a wall."""
    m = Mesh()
    a = np.linspace(0, TAU, 17)
    k = lambda q: math.copysign(abs(q)**.62, q)
    ring = [V(k(math.cos(q))*w/2, 0, k(math.sin(q))*h/2) for q in a]
    cover.bundle(m, ring, .055, P.fibre, tie=.36, sides=6, seed=seed, col=P.age(.2), rope=.010)
    if reveal:
        # Woven return from the projecting frame into the curved skin.
        rows = np.array([[point+V(0,y,0) for point in ring] for y in (0.,reveal)])
        uv = np.array([[(q*.21,P.fibre.v("reed",v)) for q in a] for v in (.04,.93)])
        m.grid(P.fibre.mat,rows,uv,P.age(.45)*.64,flip=True)
        m.grid(P.fibre.mat,rows,uv,P.age(.45)*.42,flip=True,back=True)
    if glow:
        m.poly(P.pane, [V(p[0]*.99, .018, p[2]*.99) for p in ring[:-1]], [(.21+p[0]/w*.38, .495+p[2]/h*.022) for p in ring[:-1]], 1.)
    else:
        cover.skin(m, lambda u, t: V((u-.5)*w, .05, (t-.5)*h), P.fibre, "reed", (0, -1, 0), wide=w, col=.10)
    g = np.random.default_rng(seed)
    n = max(3, round(w/.13))
    for i in range(1, n):
        x = -w/2+w*i/n+g.uniform(-.012, .012)
        z = h/2*(1-abs(2*x/w)**3.2)**.31
        works._cane(m, P.fibre, V(x, -.006, -z), V(x+g.uniform(-.02, .02), -.006, z), .014, P.age(.1)*.8, (g.random(), g.uniform(.05, .9)))
    for i in range(1, 4):
        z = -h/2+h*i/4
        x = w/2*(1-abs(2*z/h)**3.2)**.31
        works._cane(m, P.fibre, V(-x, -.026, z), V(x, -.026, z+g.uniform(-.02, .02)), .013, P.age(.1)*.8, (g.random(), g.uniform(.05, .9)))
    return m


def put(m, piece, at, yaw=0.): return m.add(piece, at, yaw)


def facing(a):
    """The turn that makes a piece which looks along -y look along the angle a."""
    return a+math.pi/2


def snap(a, d0, bays):
    """The middle of the bay nearest to an angle, so that no rib crosses a window. Ribs are counted from the first door."""
    return d0+round((a-d0)/(TAU/bays))*TAU/bays


def set_in(m, piece, at, look):
    """A piece that looks along -y, its middle on 0, laid into a wall that leans: it faces along `look`, its upright follows the wall."""
    n = unit(np.asarray(look, float))
    up = unit(Z-n*n[2])
    return tilt(m, piece, at, np.cross(-n, up), -n)


def on_turn(m, T, piece, a, z, off=.17):
    """Something that looks along -y set upright against a round house's skin at angle a and height z."""
    t = T.height(z)
    set_in(m, piece, T.at(a, t, off), T.out(a, t))


# ------------------------------------------------------------------------------------------------ the tops
def tilt(m, piece, at, x, y):
    """A piece set down with its own x and y along the ways given: a raft stood on end, a board laid on a slope."""
    x = unit(np.asarray(x, float))
    z = unit(np.cross(x, np.asarray(y, float)))
    R = np.stack([x, np.cross(z, x), z], 1)
    for mat, rows in piece.parts.items():
        for p, uv, c, n in rows:
            m._put(mat, p @ R.T+np.asarray(at, float), uv, c, n @ R.T)
    return m


def finial(m, P, at, h=1., r=.16, seed=0, kind=None):
    kind, at = kind or P.finial, np.asarray(at, float)
    if kind == "tuft":                                      # the last sheaf, tied twice and let spread
        cover.bundle(m, [at-Z*.35, at+Z*h*.45], r*1.15, P.fibre, tie=.4, sides=7, seed=seed, col=P.age(.05), brush=(False, True), taper=.7)
        g = np.random.default_rng(seed+4)
        for i in range(14):
            a = i*2.4+g.uniform(-.2, .2)
            d = spin(a)*g.uniform(.18, .55)+Z
            cover._spike(m, at+Z*h*.38+spin(a)*r*.4, at+Z*h*.45+d*h*g.uniform(.35, .62), .018, P.fibre, g, P.age(.05)*g.uniform(.8, 1.1))
    elif kind == "quill":
        craft.bent(m, [at-Z*.4, at+Z*h*.6+V(.05, 0, 0), at+Z*h*1.3+V(.22, 0, 0)], .07, .07, P.wood, "beam1", up=(0, 1, 0), taper=.35, col=.9)
        for i, z in enumerate((.35, .62, .88)):
            craft.bind(m, at+Z*h*z+V(.02+.10*max(0, z-.3), 0, 0), Z, .05, 3, P.fibre, .014)
    elif kind == "bone":
        for a in (0, 2.1, 4.2):
            q = spin(a+seed)
            cover.bundle(m, [at-Z*.5+q*.30, at+Z*h*.2+q*.05, at+Z*h*.9-q*.32], [.06, .055, .02], P.skin, tie=.5, sides=6, row="bone", col=(.9, .86, .76), rope=0, pinch=.97)
        craft.bind(m, at+Z*h*.15, Z, .13, 5, P.fibre, .018)
    return m


def vane(P, h=5.2, w=1.25, seed=0, age=.1):
    """A leaf of bound reed on a mast, to steer by: it stands over the middle of a hall and turns its face to the water. Along x, foot at 0."""
    m = Mesh()
    works.pole(m, (0, 0, -.8), (0, 0, h), .075, P.wood, seed=seed)
    t = np.linspace(0, 1, 13)
    z0, z1 = h*.30, h*1.06
    half = lambda q: w*math.sin(math.pi*q**.80)**.85*(1-.12*q)
    for s in (-1, 1):
        cover.bundle(m, [V(s*half(q), 0, z0+(z1-z0)*q) for q in t], .062, P.fibre, tie=.45, sides=6, seed=seed+s, col=P.age(age))
        S = lambda u, q, s=s: V(s*half(q)*u, .02*math.sin(u*3), z0+(z1-z0)*q)
        for y in (-1, 1):
            cover.skin(m, S, P.fibre, "mat", (0, y, 0), wide=.7, col=P.age(age)*(.9 if y < 0 else .7), seed=seed+y, off=.012)
    for i, q in enumerate((.18, .34, .50, .66, .82)):
        b = half(q+.10)
        for s in (-1, 1):
            works.pole(m, (0, -.05, z0+(z1-z0)*q), (s*b*.97, -.05, z0+(z1-z0)*(q+.10)), .022, P.wood, sides=5, caps=(False, False), seed=i)
    for q in (.02, .97):
        craft.bind(m, (0, 0, z0+(z1-z0)*q), Z, .10, 5, P.fibre, .018)
    return m


def token(P, seed=0, r=.62, what="shell"):
    """What a people hangs on a bare end wall: a round of woven reed in a bound hoop, and strings of shell or bone below it. It looks along -y."""
    from fittings import strings
    m = Mesh()
    n = Mesh()
    round_mat(n, P, r, 0., .05, seed)
    for mat, rows in n.parts.items():
        for p, uv, c, nn in rows:
            m._put(mat, np.stack([p[..., 0], -.03-p[..., 2], p[..., 1]], -1), uv, c, np.stack([nn[..., 0], -nn[..., 2], nn[..., 1]], -1))
    cover.bundle(m, [V(r*math.cos(a), -.02, r*math.sin(a)) for a in np.linspace(0, TAU, 19)], .07, P.fibre, tie=.4, sides=6, seed=seed, col=P.age(.1), rope=.012)
    for a in np.arange(5)*TAU/5+TAU/4:                      # five leaves out of its middle, as the five families of the tale
        q = [V(.10*math.cos(a), -.05, .10*math.sin(a)), V(r*.42*math.cos(a+.2), -.075, r*.42*math.sin(a+.2)), V(r*.86*math.cos(a), -.05, r*.86*math.sin(a))]
        cover.bundle(m, q, [.02, .055, .012], P.fibre, tie=1., sides=5, seed=seed, col=P.age(.0), rope=0, pinch=1.)
    m.add(strings(P, 6, 1.0, r*1.5, seed, what), (0, -.06, -r+.02))
    return m


def smoke_cap(P, r=.55, seed=0, age=.4):
    """A smoke hole's cap: a small cone on four sticks over a dark mouth. Foot on 0."""
    m = Mesh()
    T = Turn(r, r*.9, "cone")
    S, o = T.surface()
    lift = V(0, 0, .42)
    cover.thatch(m, lambda u, t: S(u, t*.98)+lift, P.fibre, course=.4, sheaf=.4, thick=.09, out=o, col=1., tint=lambda p: P.age(age), seed=seed)
    for a in np.arange(4)*TAU/4+.4:
        works.pole(m, spin(a)*r*.62-Z*.15, spin(a)*r*.55+Z*.58, .028, P.wood, sides=5, caps=(False, False))
    cover.bundle(m, [spin(a)*r*.66+Z*.03 for a in np.linspace(0, TAU, 13)], .07, P.fibre, tie=.4, sides=6, col=P.age(age))
    m.poly(P.earth, [spin(a)*r*.64+Z*.02 for a in np.linspace(0, TAU, 12, endpoint=False)], None, .05)
    return m


# ------------------------------------------------------------------------------------------------ long houses
def gable(m, P, path, u, kind, look, sec, age=.2, seed=0, door=None, inside=False, r=.17, wall=None, skin="thatch"):
    """The end of a run. look: +1 where it looks along the path, -1 where it looks back. kind: wall, door, or open (only its bound arch)."""
    p, f, l, w, h = path.at(u)
    f = f*look
    x = np.cross(-f, Z)                                     # to the right of somebody who looks at it from outside
    line = np.array([section(sec, s) for s in np.linspace(0, 1, 41)])
    top = lambda q: float(np.interp(q, line[:, 0]*w, line[:, 1]*h))
    at = lambda q, z, d=0.: p+x*q+Z*z+f*d
    arc = [at(a*w, b*h, .03) for a, b in line[::2]]
    arc[0], arc[-1] = arc[0]-Z*.1, arc[-1]-Z*.1
    cover.bundle(m, arc, r, P.fibre, tie=.95 if kind=="open" and path.L>=9 else .5, sides=7, seed=seed, col=P.age(age))
    if kind == "open":
        return
    if kind == "lattice":
        lattice(m, P, lambda q, z, d=0.: at(q, z, -.10+d), [(a*w*.97, b*h*.97) for a, b in line], f, age, seed, dim=True, cane=.024)          # by day its room is dimmer than the sky
        return
    if skin == "hide":
        _hide_end(m, P, at, line, w, h, f, kind, -.08, age, seed)
    dw = DOOR_W/2+.06
    if skin != "hide":                                      # bundles side by side, as the wall inside is, and posts that carry the arch
        for i, (a, b, z0) in enumerate(((-w*.975, -dw, 0.), (-dw, dw, DOOR_H+.02), (dw, w*.975, 0.)) if kind == "door" else ((-w*.975, w*.975, 0.),)):
            S = lambda s, t, a=a, b=b, z0=z0: at(a+(b-a)*s, z0+(max(top(a+(b-a)*s)-.02, z0+.01)-z0)*t, -.10)
            K.bundled(m, S, lambda s, t: f, P, age, seed+i, .15, .045, top=h*1.6, soot=.1)
        for q in (-.52, .52) if w < 2 else (-.78, -.44, .44, .78):
            x_ = q*w if abs(q*w) > dw+.16 else math.copysign(dw+.18, q)
            cover.bundle(m, [at(x_, -.05, .0), at(x_, top(x_)-.02, .0)], .095, P.fibre, tie=.5, sides=7, seed=seed+int(q*50), col=P.age(age+.1)*.86, rope=.013)
        if kind == "door":
            cover.bundle(m, [at(-dw-.42, DOOR_H+.24, .07), at(0, DOOR_H+.28, .08), at(dw+.42, DOOR_H+.24, .07)], .085, P.fibre, tie=.34, sides=7, seed=seed+3, col=P.age(age)*.9, rope=.013, brush=(False, False))
            for q in (-1, 1):                               # two posts bear it
                cover.bundle(m, [at(q*(dw+.30), -.05, .07), at(q*(dw+.30), DOOR_H+.18, .07)], .075, P.fibre, tie=.42, sides=7, seed=seed+5+q, col=P.age(age)*.86, rope=.012, row="reed")
    for t in (.16, .42, .68, .90):                          # withies across it, broken by the door
        z = t*h
        e = next((abs(a) for a, b in line if b*h >= z), 0)*w-.05
        spans = [(-e, e)] if kind != "door" or z > DOOR_H+.1 else [(-e, -dw), (dw, e)]
        for a, b in spans:
            if b-a > .3:
                works.pole(m, at(a, z, -.03), at(b, z, -.03), .032, P.wood, sides=5, caps=(False, False), seed=seed+int(t*9), col=.85)
    if kind == "door":
        for q in (-1, 1):                                   # the reed between the arch of the opening and its square head
            c = [at(q*dw, DOOR_H+.04, -.09), at(0, DOOR_H+.04, -.09), *[at(q*a, b, -.09) for a, b in arch(DOOR_W+.10, DOOR_H+.02, 13)[6:12]], at(q*dw, .5*DOOR_H, -.09)]
            v = c if np.cross(c[1]-c[0], c[2]-c[1]) @ f > 0 else c[::-1]
            m.poly(P.fibre.mat, v, [((r_-p) @ x/2, P.fibre.v("reed", .1+.7*min(1, max(0, (DOOR_H+.04-(r_-p)[2])/1.2)))) for r_ in v], P.age(age)*.7)
        back = [at(a*.5, b*1.0, -.52) for a, b in zip(*np.array(arch(2*(DOOR_W+.24), DOOR_H+.16, 13)).T)]          # the dark behind the leaf, so that no day shows past its edge
        back = back if np.cross(back[1]-back[0], back[6]-back[1]) @ f > 0 else back[::-1]
        m.poly(P.fibre.mat, back, [((r_-p) @ x/2, P.fibre.v("reed", .4)) for r_ in back], .05)
        g = Mesh().add(mouth(P, .34, hood=False, age=age, seed=seed))
        m.add(g, p+f*.06, facing(math.atan2(f[1], f[0])))


def _hide_end(m, P, at, line, w, h, look, kind, d, age, seed):
    """An end wall of sewn hides, cut to the arch and round its door."""
    from shapely import Polygon
    q = Polygon([(a*(w-.03)+w, b*(h-.03)) for a, b in line]).buffer(0)
    if kind == "door":
        q = q-Polygon([(a+w, b) for a, b in arch(DOOR_W+.06, DOOR_H+.03, 13)]).buffer(0)
    K.pelts(m, lambda u, t: at(w*(2*u-1), h*t, d), lambda u, t: look, P, seed, age, (.72, .62), shape=lambda L, H: q)


def lattice(m, P, at, outline, look, age=.2, seed=0, day=(1., .93, .80), cane=.019, dim=False):
    """An end wall that lets the day in: bound columns, rails, and between them canes crossed open, with the light behind. at(across, up, out): a point of the wall.
    The same call makes its two faces, one for the outside and one for the room."""
    from shapely import LineString, Polygon, get_parts
    q = Polygon(outline).buffer(0)
    x0, _, x1, top = q.bounds
    n = max(2, round((x1-x0)/1.05))
    X = np.linspace(x0, x1, n+1)
    e = np.array(outline, float)
    c = [at(a, b, -.05) for a, b in e]
    v = c if np.cross(c[len(c)//2]-c[0], c[-1]-c[0]) @ look > 0 else c[::-1]
    if dim:                                                 # from outside: the dusk of the hall, matting seen far in
        m.poly(P.fibre.mat, v, [((p-at(x0, 0)) @ unit(at(1., 0)-at(0., 0))/2, P.fibre.v("mat", .02+.96*abs((p[2]/P.fibre.tall("mat")+1) % 2-1))) for p in v], (.085, .062, .042))
    else: m.poly(P.pane, v, [(.03+.36*((p-at(x0, 0)) @ unit(at(1., 0)-at(0., 0)))/(x1-x0), .484+.022*p[2]/max(top, 1)) for p in v], day)
    g = np.random.default_rng(seed)
    for s in (-1, 1):                                       # the crossed canes
        for d in np.arange(-top-(x1-x0), (x1-x0)+top, .21):
            a = LineString([(x0+d, 0), (x0+d+s*top, top)])
            for k in get_parts(a & q.buffer(-.04)):
                if k.geom_type == "LineString" and k.length > .25:
                    (a0, b0), (a1, b1) = k.coords[0], k.coords[-1]
                    works._cane(m, P.fibre, at(a0, b0, .012*s if dim else .022+.030*s), at(a1, b1, .012*s if dim else .022+.030*s), cane, P.age(age)*g.uniform(.62, .9), (g.random(), g.uniform(.05, .9)))
    if not dim:                                             # round panes of split cane tied into the crossing, one to a bay and a greater one in the gable
        rings = [((X[i]+X[i+1])/2, .52*top, .27) for i in range(n) if float(np.interp((X[i]+X[i+1])/2, e[:, 0], e[:, 1])) > .52*top+.34]+[((x0+x1)/2, .82*top, .25)]
        for j, (x, z, r_) in enumerate(rings):
            if not q.buffer(-.06).contains(Polygon([(x+r_*math.cos(t), z+r_*math.sin(t)) for t in np.linspace(0, TAU, 9)[:-1]])): continue
            C_ = [at(x+r_*math.cos(t), z+r_*math.sin(t), .035) for t in np.linspace(0, TAU, 17)]
            cover.bundle(m, C_, .036, P.fibre, tie=.4, sides=6, seed=seed+j, col=P.age(age)*.9, rope=.008)
            for t in np.linspace(0, TAU/2, 5)[:-1]+.2*j:    # its spokes, and a hub they are bound to
                works._cane(m, P.fibre, at(x-r_*math.cos(t), z-r_*math.sin(t), .03), at(x+r_*math.cos(t), z+r_*math.sin(t), .03), .010, P.age(age)*.8, (g.random(), g.uniform(.05, .9)))
            craft.rope(m, [at(x+r_*.42*math.cos(t), z+r_*.42*math.sin(t), .042) for t in np.linspace(0, TAU, 13)], .010, P.fibre, sides=4, tail=False)
            for t in (.8, 2.4, 3.9, 5.5): craft.bind(m, at(x+r_*math.cos(t), z+r_*math.sin(t), .035), unit(at(-math.sin(t), math.cos(t), 0)-at(0, 0, 0)), .042, 4, P.fibre, .009)
    for i in range(0, n+1):
        x = min(max(X[i], x0+.12), x1-.12)
        h = float(np.interp(x, e[:, 0], e[:, 1]))
        if h > .5:
            cover.bundle(m, [at(x, 0, .03), at(x, h-.02, .03)], .10, P.fibre, tie=.55, sides=7, seed=seed+i, col=P.age(age)*.92, rope=.012)
    k = .62                                                 # a mat along its foot, where backs lean and rain splashes
    a_, b_ = float(np.interp(k/2, [p[1] for p in outline[:len(outline)//2]], [p[0] for p in outline[:len(outline)//2]])), 0
    cover.skin(m, lambda u, t: at(a_*(1-2*u), .03+k*t, .035), P.fibre, "mat", tuple(look), wide=.6, high=.3, col=lambda u, t: P.age(age+.2)*(.45+.35*t), seed=seed)
    for t in (.04, .36, .68):
        z = t*top
        w = [a for a, b in outline if b >= z]
        cover.bundle(m, [at(min(w), z, .06), at(max(w), z, .06)], .062, P.fibre, tie=.6, sides=6, seed=seed+9, col=P.age(age)*.85, rope=.010)


def run(P, points, w, h, skin="thatch", sec="round", ends=("door", "wall"), age=.2, seed=0, bulge=0., ridge=True, bands=True, windows=(), z=0., bays=None, hole=None, fine=False, ribs=None, eave=0., slope=False):
    """A long house along a path, outside. hole: where along it the smoke goes out (0 to 1). windows: ((along 0 to 1, side -1 or 1), ...).
    ends: 'door', 'wall', 'open' at the start and at the end. eave: how high its skin begins over the floor. slope: one side only."""
    m = Mesh()
    path = Path(points, w, h, z, bulge, bays)
    slump = max(0, age-.7)/.3
    S, out = path.skin(sec, slump=slump, seed=seed)
    under = "open" in ends
    # A long open shelter exposes both sides. Put the lashings on the
    # weather face and use bent timber hoops under the lining.
    shelter = under and path.L >= 9 and skin == "thatch" and not fine
    a0 = next(s for s in np.linspace(0, .5, 200) if section(sec, s)[1]*path.h.mean() >= eave) if eave else 0.
    if slope:
        sides = [((lambda u, t: S(u, t)), (lambda u, t: out(u, t)))]
    else:
        sides = [((lambda u, t: S(u, a0+(.5-a0)*t)), (lambda u, t: out(u, a0+(.5-a0)*t))), ((lambda u, t: S(1-u, 1-a0-(.5-a0)*t)), (lambda u, t: out(1-u, 1-a0-(.5-a0)*t)))]
    for i, (f, o) in enumerate(sides):
        lay(m, f, o, P, skin, age, seed+i*7, fine, path.bays, under, near=path.L < 9)          # a great roof is laid in wider bundles
    lift = dict(thatch=.19, turf=.12).get(skin, .05)
    So, _ = path.skin(sec, lift, slump, seed)
    if ridge and skin in ("thatch",) and not slope:
        q = [So(u, .5)-Z*.05 for u in np.linspace(-.0, 1, 2*path.bays+1)]
        reed.crest(m, [p+Z*.02 for p in q], P.fibre, skirt=.52, r=.15, col=P.age(age), seed=seed, age=.2+.4*age, slope=(.42, .42), rag=.8+.6*age, bundle=.34 if path.L < 9 else .56, every=1.65 if shelter else None if path.L < 9 else 1.1)
    if bands:
        kind = ribs or ("bone" if P.rib == "bone" and skin == "hide" else "reed" if skin in ("thatch", "hide", "woven") else P.rib)
        for i in range(1, path.bays) if skin == "thatch" else range(int(ends[0] in ("door", "wall", "lattice")), path.bays+1-int(ends[1] in ("door", "wall", "lattice"))):          # where an end wall stands its own arch holds the skin
            arc = hoop(So, i/path.bays, 17, a0, 1-a0 if not slope else 1.)
            if shelter and kind == "reed":
                cover.bundle(m, arc, .062, P.fibre, tie=1.65, sides=5, seed=seed+i,
                             col=P.age(age)*.92, rope=.012, row="reed", turns=1)
            else:
                rib(m, P, arc, .062 if skin == "thatch" else .10, kind, seed+i, age)
        if skin == "thatch":                                # and two lines along, each a withy rope that dips between the bands
            for s in ((.17, .33, .67, .83) if not slope else (.35, .7)):
                craft.rope(m, [So(u, s)+Z*(.02 if i % 2 == 0 else -.03) for i, u in enumerate(np.linspace(0, 1, 2*path.bays+1))], .024, P.fibre, "rope", sides=4, col=.8, tail=False)
    if slope and skin == "thatch":
        # The sheltered face bears the rush mat the thatcher worked over.
        cover.skin(m, S, P.fibre, "mat", lambda u,t: -out(u,t), wide=.53, high=.48,
                   col=P.age(age)*.60, off=.04, seed=seed)
    if under and not slope:                                 # open at an end: the frame inside it, and what ties it
        Si, _ = path.skin(sec, -.16 if skin == "thatch" else -.07)
        if skin == "thatch":
            Sl, _ = path.skin(sec, -.11)
            cover.skin(m, Sl, P.fibre, "reed", lambda u, t: -np.asarray(out(u, t), float), wide=.55, high=.45, col=lambda u, t: P.age(min(1, age+.2))*(.40+.16*math.sin(u*19)*math.sin(t*23)), seed=seed+7)
        for i in range(path.bays*2+1):
            if shelter:
                if i % 2 == 0:
                    rib(m,P,hoop(Si,min(max(i/(2*path.bays),.02),.98),13),.065,"pole",seed+60+i,dim=.55)
                continue
            rib(m, P, hoop(Si, min(max(i/(2*path.bays), .02), .98), 13), .070 if i % 2 == 0 else .045, "reed" if i % 2 == 0 else "pole", seed+60+i, min(1, age+.2), dim=.55)
        for s in (.18, .34, .50, .66, .82):
            q = [Si(u, s)+(Si(u, .5)-Si(u, s))*.03 for u in np.linspace(.02, .98, 2*path.bays+1)]
            for a, b in zip(q, q[1:]):
                works.pole(m, a-unit(b-a)*.06, b+unit(b-a)*.06, .030, P.wood, sides=5, caps=(False, False), seed=seed+int(s*40), col=.40)
    for e, (u, look) in enumerate(((0., -1), (1., 1))):
        if ends[e]:
            gable(m, P, path, u, ends[e], look, sec, age, seed+20+e, skin=skin)
    for i, (u, side) in enumerate(windows):
        u = (math.floor(u*path.bays)+.5)/path.bays
        s = _height_s(path, sec, u, 1.55) if side < 0 else 1-_height_s(path, sec, u, 1.55)
        o = out(u, s)
        yaw = facing(math.atan2(o[1], o[0]))
        set_in(m, window(P, seed=seed+i), S(u, s)+o*.20, o)
    if hole is not None:
        m.add(smoke_cap(P, seed=seed), S(hole, .5)+Z*.16)
    if skin == "hide" and not slope:                        # turned under and pegged along its foot
        for s in (0., 1.):
            cover.bundle(m, [So(u, s)+Z*.07 for u in np.linspace(0, 1, 2*path.bays+1)], .11, P.fibre, tie=.7, sides=6, seed=seed, col=P.age(age+.2)*.8, rope=.013)
    walls(m, path, sec, ends, slope=slope)
    return m


def _height_s(path, sec, u, z):
    h = path.at(u)[4]
    return next(s for s in np.linspace(0, .5, 200) if section(sec, s)[1]*h >= z)


def walls(m, path, sec, ends, thick=.35, inside=False, slope=False):
    """What stops somebody: three plates a side to each bay, the ends, and nothing overhead that a head would not meet."""
    n = max(1, path.bays)
    S, _ = path.skin(sec)
    for i in range(n):
        u0, u1 = i/n, (i+1)/n
        for s0, s1 in (((0, .14), (.14, .32), (.32, .5), (.5,.68), (.68,.85), (.85,1.)) if slope else ((0, .10), (.10, .26), (.26, .5), (.5, .74), (.74, .90), (.90, 1.))):
            q = [S(u, s) for u in (u0, u1) for s in (s0, s1)]
            c = np.mean(q, 0)
            o = unit(c-path.at((u0+u1)/2)[0]-Z*.2)
            if slope:
                normal = unit(np.cross(q[2]-q[0],q[1]-q[0]))
                m.hull(np.array([p+normal*k for p in q for k in (-.036,.036)]))
                continue
            m.hull(np.array([*q, *[p+o*thick*(1 if inside else -.0)+(0 if inside else -1)*o*.12 for p in q], *([] if inside else [p+o*.18 for p in q])]))
    for e, (u, look) in enumerate(((0., -1), (1., 1))):
        if ends[e] in ("door", "wall", "lattice"):
            p, f, l, w, h = path.at(u)
            yaw = math.atan2(f[1], f[0])
            if ends[e] in ("wall", "lattice"):
                m.solid(p+Z*h*.45, (.24, 2*w*.94, h*.9), yaw)
            else:
                k = DOOR_W/2+.05
                for s in (-1, 1):
                    m.solid(p+l*s*(w*.94+k)/2+Z*h*.42, (.24, w*.94-k, h*.84), yaw)
                m.solid(p+Z*(DOOR_H+h)/2, (.24, 2*k, max(.1, h-DOOR_H)), yaw)


def run_inside(P, points, w, h, sec="round", skin="thatch", ends=("door", "wall"), age=.2, seed=0, bulge=0., bays=None, windows=(), hole=None, floor="mat", ribs=None, purlins=True, wall=.24, slope=False, wells=()):
    """The room under a run: the reed's own underside, the frame that carries it, the floor. The same arguments as outside. Doors stand in the ends."""
    m = Mesh()
    path = Path(points, np.asarray(w, float)-2*wall, np.asarray(h, float)-wall, 0., bulge, bays)
    S, out = path.skin(sec)
    inn = lambda u, s: -out(u, s)
    soot = lambda u, t: P.age(age)*(1.-.34*math.sin(math.pi*t))*(1-.45*(math.exp(-((u-hole)*path.L/2.2)**2) if hole is not None else 0))
    if skin == "hide":
        lay(m, S, inn, P, "hide", age, seed, bays=path.bays)
    elif skin == "woven":
        lay(m, S, inn, P, "woven", age, seed, bays=path.bays)
    elif skin == "plank":
        K.planks(m, S, inn, P, seed)
    else:
        K.bundled(m, S, inn, P, age, seed, .20, soot=.55, mirror=not slope)
    del soot
    Sf, _ = path.skin(sec, -.09 if np.mean(path.w) > 4.4 else -.06)
    kind = ribs or P.rib
    big = max(.115, .068*float(np.mean(path.w))) if kind == "reed" else .085 if kind == "pole" else .16
    for i in range(path.bays+1):
        u = min(max(i/path.bays, .012), .988)
        rib(m, P, hoop(Sf, u, 19), big, kind, seed+i, age, dim=.72 if kind == "reed" else .50)
    if purlins:
        Sp, _ = path.skin(sec, -.05)
        for s in ((.16, .29, .42, .58, .71, .84) if not slope else (.3, .55, .8)):
            q = [Sp(u, s) for u in np.linspace(.01, .99, path.bays+1)]
            for a, b in zip(q, q[1:]):
                works.pole(m, a-unit(b-a)*.08, b+unit(b-a)*.08, .034, P.wood, sides=5, caps=(False, False), seed=seed+int(s*50), col=.50)
        for i in range(1, path.bays):                       # tied where they cross, at the height of an eye and over it
            for s in (.16, .29, .71, .84):
                if kind != "bone": craft.wrap(m, Sp(i/path.bays, s), path.at(i/path.bays)[1], .17 if kind == "reed" else .16, .15, 3, P.fibre, .013)
    if skin == "hide" and kind == "bone":                   # withies the length of the roof, a span apart, which the hides are sewn to and the herbs hang from; each purlin bound to each rib
        from fittings import _tie
        from things import rod
        g, (Sh, _) = np.random.default_rng(seed+77), path.skin(sec, -.075)
        for s in np.r_[np.linspace(.20, .46, 8), np.linspace(.54, .80, 8)]:
            for i in range(path.bays):
                U_ = np.linspace(i/path.bays-.004, (i+1)/path.bays+.004, 5)
                rod(m, P, [Sh(min(max(u, .004), .996), s+.0016*math.sin(u*40+s*90)) for u in U_], g.uniform(.016, .024), P.age(g.uniform(.2, .6))*g.uniform(.75, 1.15))
        for i in range(1, path.bays):
            f_ = path.at(i/path.bays)[1]
            for s in (.16, .29, .42, .58, .71, .84):
                _tie(m, P, Sp(i/path.bays, s)-out(i/path.bays, s)*.02, f_, .13, .13, 3, .015)
    for i in range(path.bays):                              # a low wall of matting behind the frame, where backs lean
        for s in (0, 1):
            u0, u1 = i/path.bays, (i+1)/path.bays
            tall = .155 if not any(math.floor(q*path.bays) == i and (sd < 0) == (s == 0) for q, sd in windows) else .155*.52          # under a window it stops at the sill
            f = (lambda u, t, u0=u0, u1=u1, s=s, tall=tall: Sf(u0+(u1-u0)*u, abs(s-.001-t*tall))-out(.5, abs(s-.05))*.01)
            cover.skin(m, f, P.fibre, "mat", lambda u, t, s=s: inn((u0+u1)/2, abs(s-.08)), wide=.6, high=.35, col=lambda u, t: P.age(age+.2)*(.36+.30*t+.08*((i+s) % 2)), seed=seed+i+9*s) if skin != "plank" else None
    if kind == "reed" and skin not in ("plank", "hide") and np.mean(path.w) > 4.4:          # a great hall is ceiled with mats, bay by bay, tied up to rods
        for i in range(path.bays):
            u0, u1 = (i+.10)/path.bays, (i+.90)/path.bays
            for j, (s0, s1) in enumerate(((.20, .345), (.355, .50), (.50, .645), (.655, .80))):
                if any(math.floor(q*path.bays) == i and (sd < 0) == (j < 2) for q, sd in windows) and j in (0, 3):
                    continue
                if hole is not None and abs(hole-(i+.5)/path.bays) < .5/path.bays and j in (1, 2):
                    continue
                f = lambda u, t, u0=u0, u1=u1, s0=s0, s1=s1: Sf(u0+(u1-u0)*u, s0+(s1-s0)*t)-out(.5, s0+(s1-s0)*t)*(.012+.022*math.sin(math.pi*u)*math.sin(math.pi*t))
                k_ = np.random.default_rng(seed+i*5+j).uniform(.60, .95)
                cover.skin(m, f, P.fibre, "mat", lambda u, t, s0=s0, s1=s1: inn((u0+u1)/2, s0+(s1-s0)*t), wide=.6, high=.30, col=lambda u, t, k_=k_, i=i, s0=s0: P.age(age+.25)*k_*(.62+.38*math.sin(math.pi*min(1, max(0, u)))**.5)*(1-.30*(s0 > .3 and s0 < .6))*(.92+.10*math.sin(u*7+t*5+i)), seed=seed+i+11*j)
            for s in (.195, .35, .50, .65, .805):
                works.pole(m, Sf(u0-.03/path.bays, s)-out(.5, s)*.045, Sf(u1+.03/path.bays, s)-out(.5, s)*.045, .022, P.wood, seed=seed+int(s*40)+i, sides=6, caps=(False, False), col=.55)
                for u in (u0+.2*(u1-u0), u0+.8*(u1-u0)):
                    craft.bind(m, Sf(u, s)-out(.5, s)*.045, path.at(u)[1], .024, 3, P.fibre, .009)
    ground(m, P, path, floor, seed, age, wells)
    for e, (u, look) in enumerate(((0., 1), (1., -1))):
        if ends[e] in ("door", "wall", "lattice"):
            _end_inside(m, P, path, u, ends[e], look, sec, age, seed+30+e, skin)
    for i, (u, side) in enumerate(windows):
        u = (math.floor(u*path.bays)+.5)/path.bays
        s = _height_s(path, sec, u, 1.55) if side < 0 else 1-_height_s(path, sec, u, 1.55)
        o = out(u, s)
        set_in(m, window(P, seed=seed+i), S(u, s)-o*.09, -o)
    if hole is not None:
        c = S(hole, .5)
        cover.bundle(m, [c+spin(a)*.42-Z*(.05+.05*abs(math.cos(a))) for a in np.linspace(0, TAU, 13)], .07, P.fibre, tie=.4, sides=6, col=P.age(.6))
        m.poly(P.pane, [c+spin(a)*.40-Z*.045 for a in np.linspace(TAU, 0, 12, endpoint=False)], [(.2+.05*math.cos(a), .495+.008*math.sin(a)) for a in np.linspace(TAU, 0, 12, endpoint=False)], (.72, .86, 1.))
    walls(m, path, sec, ends, inside=True, slope=slope)
    return m


def ground(m, P, path, floor, seed=0, age=.2, wells=()):
    """The floor under a run: trodden reed with mats laid down its middle, or earth; and its solid. wells: (x, y) of each round hole through it; such a floor is of cut
    reed, laid as the island's own is, and its mats keep off the hole."""
    n = 2*path.bays
    if wells:
        import afloat
        from shapely import Polygon, union_all
        from shapely.geometry import Point
        E = [path.at(u) for u in np.linspace(0, 1, n+1)]
        ring = [(p-l*w*1.02)[:2] for p, f, l, w, h in E]+[(p+l*w*1.02)[:2] for p, f, l, w, h in E[::-1]]
        holes = union_all([Point(*q).buffer(afloat.WELL+.02, quad_segs=4) for q in wells])
        shape = Polygon(ring).buffer(0)-holes
        afloat.laid(m, P, shape, 0., age, seed, 1.7)
        from lite import collide
        for q in collide.convex_parts(shape, slack=.99999):
            r = np.array(q.exterior.coords)[:-1, :2]
            m.hull(np.array([[*p, z] for p in r for z in (0, -.4)]))
        g = np.random.default_rng(seed)
        if floor == "mat":
            for i in range(path.bays):
                a, b = path.at((i+.06)/path.bays), path.at((i+.94)/path.bays)
                k = g.uniform(.50, .60)
                q = [a[0]-a[2]*a[3]*k, a[0]+a[2]*a[3]*k, b[0]+b[2]*b[3]*k, b[0]-b[2]*b[3]*k]
                if Polygon([v[:2] for v in q]).intersects(holes.buffer(.35)):
                    continue
                cover.skin(m, lambda u, t: q[0]*(1-u)*(1-t)+q[1]*(1-u)*t+q[2]*u*t+q[3]*u*(1-t), P.fibre, "mat", (0, 0, 1), wide=.5, col=P.age(.45)*g.uniform(.50, .72), seed=seed+i, off=.024+.003*(i % 2))
        for q in wells:
            m.add(afloat.well(P, seed=seed, age=age), (*q, 0))
        return
    for i in range(n):
        u0, u1 = i/n, (i+1)/n
        c = [path.at(u) for u in (u0, u1)]
        q = np.array([c[0][0]-c[0][2]*c[0][3]*1.02, c[0][0]+c[0][2]*c[0][3]*1.02, c[1][0]+c[1][2]*c[1][3]*1.02, c[1][0]-c[1][2]*c[1][3]*1.02])
        m.hull(np.array([*q, *(q-Z*.4)]))
    X = lambda u, t: (lambda c: c[0]+c[2]*c[3]*1.02*(2*t-1))(path.at(u))
    if floor == "boards":                                   # laid loose over the bilge: black water in the gaps
        L, g = path.L, np.random.default_rng(seed)
        q = [X(0, 0), X(1, 0), X(1, 1), X(0, 1)]
        m.poly(P.pane, [p-Z*.11 for p in q], [(.02, .02)]*4, (.012, .016, .014))
        k = max(2, round(L/1.9))
        for j in range(k):
            t0 = 0.
            while t0 < .995:
                w = g.uniform(.17, .29)/(2*path.at((j+.5)/k)[3])
                a_, b_, c_ = X((j+.006)/k, min(1, t0+w/2)), X((j+.994)/k, min(1, t0+w/2)), g.uniform(.26, .48)
                wide = 2*path.at((j+.5)/k)[3]*w-g.uniform(.018, .05)
                craft.member(m, a_-Z*(.028+g.uniform(0, .012)), b_-Z*(.028+g.uniform(0, .012)), wide, .055, P.wood, f"board{int(g.integers(4))}", arris=.008, seed=int(g.integers(999)), col=c_*(.72 if abs(t0-.5) > .32 else 1.))
                t0 += w
        return
    if floor == "earth":
        G = np.array([[X(u, t)+Z*.0 for u in np.linspace(0, 1, n+1)] for t in np.linspace(0, 1, 7)])
        m.grid(P.earth, G, G[..., :2]/3., np.array([[.62+.25*math.sin(math.pi*i/6) for _ in range(n+1)] for i in range(7)]), True, flip=True)
        return
    cover.skin(m, X, P.fibre, "thatch" if floor == "reed" else "reed", (0, 0, 1), wide=.7, col=P.age(age+.15)*.62, seed=seed)
    if floor == "mat":
        g = np.random.default_rng(seed)
        for i in range(path.bays):
            u0, u1 = (i+.04)/path.bays, (i+.96)/path.bays
            c = path.at((u0+u1)/2)                           # each bay's own mat, hemmed, its ends let out, laid a little askew over the last
            torn_mat(m, P, (c[0]+c[2]*g.uniform(-.08, .08))[:2], math.atan2(c[1][1], c[1][0])+g.uniform(-.05, .05), path.L/path.bays*g.uniform(1.0, 1.10), 2*c[3]*g.uniform(.50, .60), .012+.006*(i % 2), seed+i, g.uniform(.58, .80))


def _end_inside(m, P, path, u, kind, look, sec, age, seed, skin="thatch"):
    p, f, l, w, h = path.at(u)
    f = f*look
    x = np.cross(-f, Z)
    line = np.array([section(sec, s) for s in np.linspace(0, 1, 41)])
    top = lambda q: float(np.interp(q, line[:, 0]*w, line[:, 1]*h))
    at = lambda q, z, d=0.: p+x*q+Z*z+f*d
    if kind == "lattice":
        lattice(m, P, lambda q, z, d=0.: at(q, z, .06+d), [(a*w, b*h) for a, b in line], f, age, seed)
        return
    dw = DOOR_W/2+.05
    if skin == "hide":
        _hide_end(m, P, at, line, w, h, f, kind, .01, age, seed)
    else:
        for a, b, z0 in ((-w*.985, -dw, 0.), (-dw, dw, DOOR_H), (dw, w*.985, 0.)) if kind == "door" else ((-w*.985, w*.985, 0.),):
            S = lambda s, t, a=a, b=b, z0=z0: at(a+(b-a)*s, z0+(max(top(a+(b-a)*s), z0+.01)-z0)*t)
            (K.planks if skin == "plank" else K.bundled)(m, S, lambda s, t: f, P, **(dict(seed=seed) if skin == "plank" else dict(age=age, seed=seed, top=h)))
    for t in (.24, .52, .78):
        z = t*h
        e = next((abs(a) for a, b in line if b*h >= z), 0)*w
        for a, b in ([(-e, e)] if kind != "door" or z > DOOR_H+.08 else [(-e, -dw-.06), (dw+.06, e)]):
            if b-a > .3:
                works.pole(m, at(a, z, .09), at(b, z, .09), .034, P.wood, sides=5, caps=(False, False), seed=seed, col=.8)
    if kind == "door":
        cover.bundle(m, [at(a, b, .03) for a, b in arch(DOOR_W+.10, DOOR_H+.05, 13)], .07, P.fibre, tie=.34, sides=6, seed=seed, col=P.age(age)*.9, rope=.010)
        for q in (-1, 1):                                   # the spandrels over the arch
            c = [at(q*dw, DOOR_H+.02, .01), at(0, DOOR_H+.02, .01), *[at(q*a, b, .01) for a, b in arch(DOOR_W+.06, DOOR_H+.03, 13)[6:12]]]
            v = c if np.cross(c[1]-c[0], c[2]-c[1]) @ f > 0 else c[::-1]
            m.poly(P.fibre.mat, v, [((r-p) @ x/2, P.fibre.v("reed", .1+.7*min(1, max(0, (DOOR_H+.02-(r-p)[2])/.9)))) for r in v], P.age(age)*.5)


# ------------------------------------------------------------------------------------------------ round houses
def _hood_clearance(skin):
    """Projection of the outer courses beyond the structural wall."""
    return {"thatch": .46, "shell": .22}.get(skin, 0.)


def round_(P, r, h, kind="dome", skin="thatch", doors=(0.,), age=.2, seed=0, lean=0., way=0., top=True, windows=(), bays=None, hoops=2, fine=False, porch=None, cut=1., under=False, planes=None):
    """A round house, outside. doors: the angle each looks along. windows: ((angle, height), ...). cut: how far up the skin goes (1 is closed). porch: how far
    its hood stands out, or as far as the skin leans in. bays: ribs round it. Its foot is z = 0."""
    m = Mesh()
    T = Turn(r, h, kind, lean, way, max(0, age-.7)/.3)
    bays = bays or max(6, round(TAU*r/2.0))
    d0 = doors[0] if len(doors) else 0.
    S, out = T.surface(d0+math.pi/bays, d0+math.pi/bays+TAU, 0, cut)
    lay(m, S, out, P, skin, age, seed, fine, bays, under, thick=.15 if r > 1.7 else .12, planes=planes)
    lift = dict(thatch=.18, turf=.12, shell=.10).get(skin, .045)
    if skin == "thatch":
        for i in range(hoops):                              # withy rings that hold the reed down
            t = T.height(h*(i+1)/(hoops+1)*cut)
            craft.rope(m, [T.at(a, t, lift+.01+.012*math.sin(5*a+i)) for a in np.linspace(0, TAU, 25)], .030, P.fibre, "rope", sides=5, col=.85, tail=False)
    elif skin not in ("shell", "turf"):
        for i in range(bays):
            a = d0+(i+.5)*TAU/bays
            rib(m, P, [T.at(a, t*cut, lift) for t in np.linspace(0, 1, 11)], .062, None, seed+i, age)
    half = (DOOR_W/2+.26)/r                                 # a roll of reed round its foot, and none across a threshold
    cuts = sorted(a % TAU for a in doors) or [0.]
    for i, a in enumerate(cuts):
        a0, a1 = (a+half, (cuts[i+1] if i+1 < len(cuts) else cuts[0]+TAU)-half) if len(doors) else (0, TAU)
        cover.bundle(m, [T.at(q, 0, .10 if skin == "thatch" else .05)+Z*.07 for q in np.linspace(a0, a1, max(8, round((2*bays+1)*(a1-a0)/TAU)))], .12, P.fibre, tie=.7, sides=6, seed=seed+3, col=P.age(age+.15)*.85, rope=.014)
    for i, a in enumerate(doors):
        reach = r-T.radius(min(DOOR_H+.36, h*.94))
        d = porch or max(.62, reach+.42)
        s = spin(a)*(r+(.36 if reach < .5 else .25)+_hood_clearance(skin))
        hood = mouth(P, d+.3+_hood_clearance(skin), skin=skin, age=age, seed=seed+40+i)
        m.add(hood, s, facing(a))
    for i, (a, z) in enumerate(windows):
        on_turn(m, T, window(P, .80 if r < 2 else .95, .72, seed=seed+i, reveal=.40 if skin in ("thatch","shell") else 0.), snap(a, d0, bays), z, .39 if skin == "thatch" else .32 if skin=="shell" else .09)
    if kind == "quill" and cut >= 1:                       # the lip: a rolled hoop the hides are drawn over and tied down to
        # A continuous return of dark hide behind the flare. Faceted sails
        # can otherwise cut inside the circular hoop and show sky below it.
        U = np.linspace(0, TAU, 81)
        lining = np.array([[T.at(a,t)-spin(a)*inset for a in U]
                           for t,inset in ((.77,.08),(.84,.04),(.87,.12),(.92,.12))])
        uv = np.array([[(a*r/2, P.skin.v("hide",v)) for a in U] for v in (.08,.48,.65,.92)])
        m.grid(P.skin.mat, lining, uv, (.26,.16,.10), True)
        cover.bundle(m, [T.at(q, .84, lift+.02) for q in np.linspace(0, TAU, 41)], .15, P.fibre, tie=.34, sides=8, seed=seed+9, col=P.age(age+.1), rope=.014)
    if top and cut >= 1 and T.radius(h) > .7:                       # a tower that opens like a cup: its rim is a rolled bundle that the hides are drawn over and tied to
        cover.bundle(m, [T.at(q, .992, lift+.03) for q in np.linspace(0, TAU, 2*bays+1)], .085, P.fibre, tie=.5, sides=7, seed=seed+9, col=P.age(age+.1), rope=.014)
        c_, k_ = T.mid(1)*V(1, 1, 0)+Z*(T.at(0, .985)[2]), T.radius(h)
        for i in range(2*bays):                               # and closed over: hides drawn up to the finial in gores, over a hoop
            a0, a1 = (i-.02)*TAU/(2*bays), (i+1.02)*TAU/(2*bays)
            f_ = lambda u, t, a0=a0, a1=a1: c_+spin(a0+(a1-a0)*u)*(k_*(1-t)+.12*t)+Z*(.02+k_*(.62*t-.16*math.sin(math.pi*t)))
            col_ = np.asarray(P.paints[(i*2+seed) % len(P.paints)] if P.paints else (.5, .36, .24))*(.62+.2*((i*7) % 3)/2)
            cover.skin(m, f_, P.skin, "hide", lambda u, t, a0=a0, a1=a1: spin((a0+a1)/2)*.6+Z, wide=.5, high=.5, col=lambda u, t, c=col_: c*(.70+.30*math.sin(math.pi*min(1, max(0, u)))**.5), seed=seed+i, along="t")
        for i in range(bays):
            a = i*TAU/bays
            works.pole(m, c_+spin(a)*(k_+.10)+Z*.02, c_+spin(a)*.10+Z*(.62*k_+.08), .030, P.wood, seed=seed+i, sides=5, caps=(False, False), col=.7)
    if top and cut >= 1:
        finial(m, P, T.at(0, .985)*V(0, 0, 1)+T.mid(1), min(1.5, .35*h), .17, seed)
    # Fit the curved shell under its outer bundles, especially over low eaves.
    N = max(16 if skin=="thatch" else 8, bays)
    offsets = (.06,.13) if skin=="thatch" else (-.05,.06)
    for i in range(N):                                      # solid as plates round it, open at each door
        a0, a1 = i*TAU/N, (i+1)*TAU/N
        for z0, z1 in zip((0, .18, .36, .55, .75, .9), (.18, .36, .55, .75, .9, 1.)):
            q = [T.at(a, T.height(z*h*.995), k) for a in (a0, a1) for z in (z0, z1) for k in offsets]
            m.hull(np.array(q))
    return m


def door_at(r, h, kind, a, porch=None, skin="thatch"):
    """Pass the same skin as round_. Where a round house's leaf stands: (x, y, 0), and the way it looks."""
    T = Turn(r, h, kind)
    reach = r-T.radius(min(DOOR_H+.36, h*.94))
    return spin(a)*(r+(.36 if reach < .5 else .25)-SET+_hood_clearance(skin)), a


def round_inside(P, r, h, kind="dome", skin="thatch", doors=(0.,), age=.2, seed=0, windows=(), bays=None, ribs=None, floor="mat", hoops=3, wall=.24, hole=False, cut=1., lean=0., way=0., flood=0.):
    """The room in a round house. Returns the mesh and, for each door, where its leaf stands in the room."""
    m = Mesh()
    T = Turn(r-wall, h-wall, kind, lean, way)
    bays = bays or max(6, round(TAU*r/2.0))
    d0 = doors[0] if len(doors) else 0.
    S, out = T.surface(d0+math.pi/bays, d0+math.pi/bays+TAU, 0, cut)
    inn = lambda u, t: -out(u, t)
    if skin in ("hide", "woven", "wicker", "painted", "lit"):
        if skin == "lit":
            from paint import lit_wall
            lit_wall(m, S, inn, P, bays, seed)
        else:
            lay(m, S, inn, P, "woven" if skin == "wicker" else skin, age, seed, bays=bays)
    elif skin == "shell":
        cover.skin(m, S, P.fibre, "mat", inn, wide=.62, col=lambda u, t: np.array((.90, .88, .82))*(.95-.42*t)*(1-.5*max(0, 1-t/.16)), seed=seed)
    else:
        K.bundled(m, S, inn, P, age, seed, *((.115, .034) if h > 6 else ()), flood=flood, row="reed", ragged=.26 if h > 6 else .12, bare=(9, 9))          # a tower's is its own straw, tied as it came
    kindr = ribs or P.rib
    big = .10 if kindr == "reed" else .075 if kindr == "pole" else .13
    for i in range(bays):
        a = d0+(i+.5)*TAU/bays
        rib(m, P, [T.at(a, t, -.07) for t in np.linspace(0, (.999 if skin == "lit" else .97)*cut, 13)], big, kindr, seed+i, age, dim=.72)
        if kindr == "pole" and h < 7 and skin != "lit":          # an old lashing or two where a split was bound
            for z_ in (.62+.18*(i % 3), 1.62+.16*(i % 2)):
                p_, q_ = T.at(a, T.height(z_), -.07), T.at(a, T.height(z_+.1), -.07)
                craft.bind(m, p_, unit(q_-p_), big*1.28, 5+i % 3, P.fibre, .013, 9)
    for i in range(hoops):
        t = T.height((h-wall)*(i+1)/(hoops+1)*cut)
        A = np.linspace(0, TAU, 2*bays+1)
        ring = [T.at(a, t, -.06) for a in A]
        for p, q in zip(ring, ring[1:]):
            works.pole(m, p-unit(q-p)*.03, q+unit(q-p)*.03, .032, P.wood, sides=5, caps=(False, False), seed=seed+i, col=.50)
        for k in range(bays):
            if i < (3 if bays < 8 else 2):
                a = d0+(k+.5)*TAU/bays
                craft.wrap(m, T.at(a, t, -.07), V(-math.sin(a), math.cos(a), 0), .15, .16, 4, P.fibre, .013)
    R = r-wall
    N = 24
    disc = [spin(a)*(R+.05) for a in np.linspace(0, TAU, N, endpoint=False)]
    if floor == "earth":
        A_, Q_ = np.linspace(0, TAU, 25), np.array([0, .16, .32, .48, .64, .80, 1.])          # trodden: a pale way from the door to the middle, dark and heaped along the wall
        g_ = lambda x, y: .5+.5*math.sin(x*3.1+seed)*math.sin(y*2.7+2*seed)
        E = np.array([[spin(a)*(R+.08)*q+Z*(.035*max(0, q-.72)*(1+math.sin(a*7+seed))-.006*g_(q*math.cos(a)*9, q*math.sin(a)*9)) for a in A_] for q in Q_])
        way_ = lambda p: math.exp(-(((p[0]*math.sin(d0)-p[1]*math.cos(d0))/.45)**2))*(1 if p[0]*math.cos(d0)+p[1]*math.sin(d0) > -.6 else .3)
        C_ = np.array([[V(.50, .44, .38)*(.45+.35*g_(p[0]*2, p[1]*2)+.35*way_(p)-.22*max(0, q-.6)/.4) for p in r_] for q, r_ in zip(Q_, E)])
        if P.mud: m.grid(P.mud, E, E[..., :2]/1.7, np.clip(C_*1.75*V(1., 1.06, 1.14), 0, 1), True, flip=True)          # mud, with the straw and the heels that went into it
        else: m.grid(P.earth, E, E[..., :2]/2.2, C_, True, flip=True)
    elif floor:
        cover.skin(m, lambda u, t: V((2*u-1)*math.sqrt(max(0, (R+.14)**2-((2*t-1)*(R+.14))**2)), (2*t-1)*(R+.14), 0), P.fibre, "reed", (0, 0, 1), wide=1.4, high=.19, col=P.age(age+.15)*.60, seed=seed)
        if floor == "mat":
            Rm = R*.70
            round_mat(m, P, Rm, .014, .1, seed)
    if floor:
        m.hull(np.array([*disc, *[q-Z*.4 for q in disc]]))
    ends = []
    for i, a in enumerate(doors):
        head = T.radius(min(DOOR_H+.16, (h-wall)*.93))
        d = min(R-.10, head-.02)
        ends.append((spin(a)*d, a))
        _porch_inside(m, P, d, R, a, age, seed+i)
    for i, (a, z) in enumerate(windows):
        t = T.height(z)
        a = snap(a, d0, bays)
        set_in(m, window(P, .80 if r < 2 else .95, .72, seed=seed+i), T.at(a, t, -.13), -T.out(a, t))
    if hole:
        c = T.at(0, cut)*V(0, 0, 1)-Z*.10
        cover.bundle(m, [c+spin(a)*.40 for a in np.linspace(0, TAU, 13)], .07, P.fibre, tie=.4, sides=6, col=P.age(.6))
        m.poly(P.pane, [c+spin(a)*.38+Z*.01 for a in np.linspace(TAU, 0, 12, endpoint=False)], [(.2+.05*math.cos(a), .495+.008*math.sin(a)) for a in np.linspace(TAU, 0, 12, endpoint=False)], (.72, .86, 1.))
    N = max(10, bays)
    half, top_ = (DOOR_W/2+.10)/R, min(.9, (DOOR_H+.06)/(h-wall))          # a wall is solid all round and open at its doors: where it leans out as it rises, its foot would bar the way
    mouths = [(a-half, a+half) for a in doors]
    cutsA = sorted({round(v % TAU, 5) for v in [i*TAU/N for i in range(N)]+[v for q in mouths for v in q]})
    for a0, a1 in zip(cutsA, [*cutsA[1:], cutsA[0]+TAU]):
        if a1-a0 < 1e-3: continue
        open_ = any(abs(math.remainder((a0+a1)/2-a, TAU)) < half for a in doors)
        for z0, z1 in ((top_, .98),) if open_ else ((0, .30), (.30, .62), (.62, .98)):
            q = [T.at(a, T.height(z*(h-wall)), k) for a in (a0, a1) for z in (z0, z1) for k in (0, .35)]
            m.hull(np.array(q))
    return m, ends


def mud_foot(m, P, T, high=.85, seed=0, gap=None):
    """The foot of a round wall daubed with mud against the wet, uneven at its lip, cracked and coming away. gap: (from, to) left open for a door. 400 triangles."""
    a0, a1 = (gap[1], gap[0]+TAU) if gap else (0., TAU)
    A = np.linspace(a0, a1, 41)
    top = lambda a: high*(1+.16*math.sin(a*5+seed)+.10*math.sin(a*13+2*seed))
    G = np.array([[T.at(a, T.height(max(.005, top(a)*q)), -(.070+.018*math.sin(a*11+q*5+seed))*(1 if q < 1 else .5)-.03*(1-q)**2) for a in A] for q in (0, .22, .5, .78, 1.)])
    C = np.array([[V(.50, .50, .48)*(w*(.80+.25*math.sin(a*7+w*9+seed)*math.sin(a*3))) for a in A] for w in (.42, .70, .95, 1.05, .70)])
    m.grid(P.earth, G, np.array([[(a*T.r/2.2, q) for a in A] for q in np.array((0, .2, .45, .7, .9))*high/2.2]), C, True, flip=True)


def torn_mat(m, P, at, yaw, w, d, z=.012, seed=0, row_tone=.8):
    """A mat on a floor that feet have been over for years: its corners gone, its ends let out into loose reed, never square to the next. About 90 triangles."""
    g = np.random.default_rng(seed)
    x, y = spin(yaw), spin(yaw+TAU/4)
    fine = 2.3                                                   # a mat for the floor is of thinner reed than one for a wall
    folds = max(2, math.ceil(d/(P.fibre.tall("mat")/fine)))
    n, k = max(5, round(w/.15)), folds*2
    lip = lambda t, s: 1-.045*abs(math.sin(t*9+s))**3-.05*max(0, abs(2*t-1)-.80)
    curl = int(g.integers(4)) if g.random() < .7 else -1          # a corner that a foot has turned up
    up = lambda i, j: .035*max(0, 1-math.hypot((i/n if curl % 2 else 1-i/n)*w/.30, (j/k if curl > 1 else 1-j/k)*d/.30))**1.4 if curl >= 0 else 0.
    G = np.array([[Z*up(i, j)+V(*at, z)+x*w*(i/n-.5)*lip(j/k, seed)+y*d*(j/k-.5)*lip(i/n, seed+2)+Z*(.010*max(0, math.sin(i*2.1+j*1.7+seed))**3) for i in range(n+1)] for j in range(k+1)])
    for L_, a_ in ((G[0], 1), (G[-1], 1), (G[:, 0], 0), (G[:, -1], 0)):          # no edge of it is ruled: worn in, pulled out, a bite gone here and there
        q = np.cumsum(g.normal(0, .007, len(L_))); q = q-np.linspace(q[0], q[-1], len(q))+g.normal(0, .006, len(q))-(g.random(len(q)) < .10)*.035
        L_ += np.outer(q*np.sign(1e-9+np.mean((L_-V(*at, z)) @ (y if a_ else x))), y if a_ else x)
    U_ = V(*at, 0)+(G-V(*at, 0))*[1+.030/w*2, 1+.030/d*2, 0]          # the dirt that has gathered round and under it
    D_ = (np.stack([np.r_[U_[0], U_[1:, -1], U_[-1, -2::-1], U_[-2::-1, 0]], np.r_[G[0], G[1:, -1], G[-1, -2::-1], G[-2::-1, 0]]*[1, 1, 0]+Z*.003])+Z*.0025)
    m.grid(P.fibre.mat, D_, np.zeros((2, 2*(n+k)+1, 2))+[.1, P.fibre.v("reed", .03)], .10, True, flip=bool(np.cross(D_[0, 1]-D_[0, 0], D_[1, 0]-D_[0, 0])[2] < 0))
    st = P.fibre
    high = d/folds
    UV = np.array([[(i/n*w/st.metres*fine+.13*seed, st.v("mat", .03+.94*abs((j/k*d/high) % 2-1))) for i in range(n+1)] for j in range(k+1)])
    C = np.array([[P.age(.45)*row_tone*(.50+.45*math.sin(math.pi*min(1, max(0, i/n)))**.5*math.sin(math.pi*j/k*.9+.15)**.5)*g.uniform(.86, 1.1) for i in range(n+1)] for j in range(k+1)])
    m.grid(st.mat, G, UV, C, True)
    for E, I in ((G[:, 0], G[:, 1]), (G[:, -1], G[:, -2])):          # its two sides turned under and worked flat: a hem two fingers wide that wears through in places
        o = np.array([unit(e-i) for e, i in zip(E, I)])
        H = np.stack([E-o*.030+Z*.0035, E+o*.006+Z*.005, E+o*.013-Z*(z-.002)], 1)
        s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]
        m.grid(st.mat, H, np.array([[(q/st.metres*1.6, st.v("mat", v)) for v in (.06, .115, .13)] for q in s_]), np.array([[P.age(.5)*row_tone*k_*g.uniform(.8, 1.1) for k_ in (.62, .78, .25)] for _ in s_]), True,
               flip=bool(np.cross(H[0, 1]-H[0, 0], H[1, 0]-H[0, 0])[2] < 0))
    for j in (0, k):                                         # its warp let out at both ends
        fringe(m, P, G[j]+Z*.006, lambda p, j=j: y*(1 if j else -1), g.uniform(.05, .08), seed+j, P.age(.3)*row_tone, every=.021)


def battens(m, P, T, z0, z1, n=6, off=.10, seed=0, step=.0, tone=.55):
    """Withies that run round under a round roof, course by course, bound to what holds it up: what its skin is sewn to. T: the Turn; off: how far in from it."""
    g = np.random.default_rng(seed)
    for i, z in enumerate(np.linspace(z0, z1, n)):
        t, A = T.height(z), np.linspace(0, TAU, max(9, round(T.radius(z)*9)))
        L = [T.at(a, t, -off-.012*math.sin(a*3+i)) for a in A]
        cover.bundle(m, L, .020*g.uniform(.85, 1.15), P.fibre, tie=9, sides=4, row="bark", col=P.age(.5)*tone*g.uniform(.8, 1.15), rope=0, seed=seed+i, pinch=1.)
    return m


def rafters(m, P, T, z, top, n=9, seed=0, age=.6):
    """Straight poles from a round wall at height z up to a ring near the crown: what a low roof is seen to rest on."""
    c = V(0, 0, top)
    for i in range(n):
        a = (i+.5)*TAU/n
        p = T.at(a, T.height(z), -.10)
        works.pole(m, p-unit(c-p)*.12, c+spin(a)*.16+Z*.02, .036, P.wood, sides=6, seed=seed+i, col=.42)
        craft.wrap(m, p, unit(c-p), .13, .13, 3, P.fibre, .011)
    cover.bundle(m, [c+spin(a)*.19-Z*.03 for a in np.linspace(0, TAU, 13)], .035, P.fibre, tie=.3, sides=6, col=P.age(age), rope=.010)


def round_mat(m, P, R, z=.014, age=.1, seed=0):
    """A mat woven square and cut round, bound at its edge, its middle on (0, 0)."""
    w = P.fibre.tall("mat")/2.
    n = math.ceil(2*R/w)
    K_ = np.linspace(-1, 1, max(3, round(R/.28)*2+1))
    for i in range(n):
        y0, y1 = -n*w/2+i*w, -n*w/2+(i+1)*w
        Y = np.linspace(y0, y1, 4)
        X = np.sqrt(np.maximum(0, R*R-np.clip(Y, -R, R)**2))
        va, vb = P.fibre.v("mat", .04), P.fibre.v("mat", .96)
        G = np.array([[V(x*k, np.clip(y, -R, R), z) for k in K_] for x, y in zip(X, Y)])
        m.grid(P.fibre.mat, G, np.array([[(.3*i+x*k, va+(vb-va)*(np.clip(y, -R, R)-y0)/w) for k in K_] for x, y in zip(X, Y)]), np.array([[P.age(age+.2)*(.84-.07*(i % 2))*(.86+.17*math.sin(q[0]*2.3+seed)*math.sin(q[1]*1.9+2*seed)-.20*math.exp(-((math.hypot(q[0], q[1])/R-.45)/.22)**2)*(.5+.5*math.sin(math.atan2(q[1], q[0])*2+seed))) for q in r] for r in G]), True)
    cover.bundle(m, [spin(a)*R+Z*(z+.001) for a in np.linspace(0, TAU, 21)], .012, P.fibre, tie=.6, sides=5, seed=seed, col=P.age(age)*.8, rope=0)
    fringe(m, P, [spin(a)*(R+.006)+Z*(z+.010) for a in np.linspace(0, TAU, 120)], lambda p: unit(p*[1, 1, 0]), .065, seed, P.age(age+.1), every=.034)


def fringe(m, P, edge, out, long, seed=0, col=1., every=.026):
    """The warp of a mat let out along an edge, in small ties of three ends, as it was finished off the loom; worn short or gone in places. out(p): away from the mat. 6 triangles a tie."""
    g, E = np.random.default_rng(seed+3), np.asarray(edge, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]
    from things import CANE
    v = float(P.fibre.v("reed", CANE))
    worn = g.uniform(0, 1, max(3, int(s[-1]/.3)+2))
    for k in np.arange(every/2, s[-1], every):
        w_ = np.interp(k/.3, np.arange(len(worn)), worn)
        if g.random() < .05+.5*(w_ > .86):
            continue
        p = np.array([np.interp(k, s, E[:, i]) for i in range(3)])
        o = np.asarray(out(p), float)
        x = np.cross(Z, o)
        for j in (-1, 0, 1):
            d, r = unit(o+x*(j*.16+g.normal(0, .10))), .0046
            l, q = long*(1-.45*w_)*g.uniform(.7, 1.15), p+x*j*.005
            n = np.cross(Z, d)*r
            tri = [q-n, q+n, q+d*l-Z*(q[2]-.006)*.7]
            tri = tri if np.cross(tri[1]-tri[0], tri[2]-tri[0])[2] > 0 else [tri[1], tri[0], tri[2]]
            m.tris(P.fibre.mat, tri, [(0, v), (.02, v), (.05, v+.0006)], np.asarray(col, float)*np.ones(3)*g.uniform(.95, 1.55))


def _porch_inside(m, P, d, R, a, age, seed):
    """The door seen from inside a wall that leans over it: a frame set where a head is clear, and matting from it back to the wall."""
    f, x = -spin(a), np.cross(spin(a), Z)
    at = lambda q, z, e=0.: spin(a)*d+x*q+Z*z+f*e
    W, H = DOOR_W/2+.05, DOOR_H+.02
    cover.bundle(m, [at(q, z, .03) for q, z in arch(DOOR_W+.12, DOOR_H+.06, 13)], .075, P.fibre, tie=.34, sides=6, seed=seed, col=P.age(age), rope=.010)
    for s in (-1, 1):
        c = [at(s*W, H+.03, .0), at(0, H+.03, .0), *[at(s*u, z, .0) for u, z in arch(DOOR_W+.06, DOOR_H+.03, 13)[6:12]]]
        v = c if np.cross(c[1]-c[0], c[2]-c[1]) @ f > 0 else c[::-1]
        m.poly(P.fibre.mat, v, [((r-at(0, 0)) @ x/2, P.fibre.v("reed", .1+.7*min(1, max(0, (H+.03-r[2])/.9)))) for r in v], P.age(age)*.5)
        L = R-d+.3
        cover.skin(m, lambda u, t, s=s: at(s*(W+.02), H*1.02*t, -L*u), P.fibre, "mat", tuple(x*s), wide=1., col=P.age(age)*.7, seed=seed)          # its outer cheek
        works.pole(m, at(s*(W+.05), -.05, .02), at(s*(W+.05), H+.20, .02), .055, P.wood, sides=6, seed=seed)
        m.solid(at(s*(W+.08), H/2, -L/2), (L, .14, H), a)
    works.pole(m, at(-W-.22, H+.10, .02), at(W+.22, H+.10, .02), .050, P.wood, sides=6, seed=seed+2)
    L = R-d+.3
    cover.skin(m, lambda u, t: at((2*u-1)*(W+.05), H+.10, -L*t), P.fibre, "reed", (0, 0, 1), wide=1.4, col=P.age(age)*.5, seed=seed)
    m.solid(at(0, H+.2, -L/2), (L, 2*W, .2), a)


# ------------------------------------------------------------------------------------------------ what a house stands on
def stakes(P, ring, z0, z1, lean=.18, r=.085, every=1.3, seed=0, tide=None, brace=True):
    """Legs of sharpened stakes round an outline, leaning out as they go down, from z1 under the floor to z0 in the mud."""
    m, g = Mesh(), np.random.default_rng(seed)
    Q = np.array([[*q, 0.][:3] for q in ring], float)
    Q = np.r_[Q, Q[:1]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    c = Q[:-1].mean(0)
    n = max(3, round(s[-1]/every))
    feet = []
    for i in range(n):
        p = V(*[np.interp(s[-1]*i/n, s, Q[:, k]) for k in range(3)])
        o = unit(p-c)
        k = (z1-z0)*lean*g.uniform(.7, 1.3)
        a, b = p+Z*(z1+.22)-o*.05, p+o*k+Z*z0
        works.pole(m, b, a, r*g.uniform(.85, 1.15), P.wood, seed=seed+i, sides=6, caps=(False, True), tide=tide)
        feet.append((a, b))
        m.hull(np.array([v+d*r for v in (a, b) for d in (V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0))]))
    if brace:
        for i in range(n):
            (a, b), (c_, d) = feet[i], feet[(i+1) % n]
            p, q = a+(b-a)*.22, c_+(d-c_)*.34
            if i % 2:
                p, q = a+(b-a)*.34, c_+(d-c_)*.22
            works.pole(m, p, q, r*.55, P.wood, seed=seed+i, sides=5, caps=(False, False), col=.8)
            craft.bind(m, a+(b-a)*(.34 if i % 2 else .22), unit(b-a), r*1.15, 3, P.fibre, .014)
    return m

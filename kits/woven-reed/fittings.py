"""What is built into a woven house or stands before it: hearths, berths, shelves, stairs, ledges, racks, nets, masts, lamps. Each stands on z = 0.

Every place where a thing can lie or a person can sit comes back as a spot: dict(id, role, at, yaw, size, z), which roomkit.reserve turns into a reserve of
the room's record, so goods are laid on the real top. A builder of a room calls these and never models a table.

Held pieces that were tried first (kits/core/furnish/measures.py): the fish rack is 2 m and Nordic; the hammock is 3.84 m long on a frame of its own; the
tables are .8 m high for people on chairs, and these people sit on the floor; the bookcases are straight and boarded, against walls that are round.
"""
import math

import numpy as np

from lite import cover, craft, drape, netting, wares, works
from lite import hearth as fire
from lite.mesh import Mesh

unit, TAU = craft.unit, math.tau
Z = np.array([0, 0, 1.])

from things import hang  # noqa: E402


def V(*q): return np.array(q, float)


def spin(a): return V(math.cos(a), math.sin(a), 0)


def _pole(m, P, a, b, r=.035, seed=0, **k): works.pole(m, a, b, r, P.wood, seed=seed, sides=k.pop("sides", 6), **k)


def _tie(m, P, at, axis, w=.10, h=.10, n=2, r=.015):
    """Rope wound round poles that cross or lie together, turn by turn, each a round of its own, and two that go the other way over them. 64 triangles a turn."""
    at, f = np.asarray(at, float), unit(np.asarray(axis, float))
    x = unit(np.cross(f, Z if abs(f[2]) < .9 else V(1, 0, 0)))
    y, r = np.cross(f, x), min(r, .013)*.85
    if abs(f[2]) < .9: w, h = w, h
    g = np.random.default_rng(int(abs(at @ V(131, 71, 37))*100) % 99991)
    n = max(2, min(n, 3))-1
    for i in range(n+1):
        d, k, q = (i-n/2)*r*2.05, g.uniform(.97, 1.05), g.uniform(-.02, .02)
        craft.rope(m, [at+f*(d+q*math.cos(a))+(x*math.copysign(abs(math.cos(a))**.7, math.cos(a))*(w/2+r*.5)+y*math.copysign(abs(math.sin(a))**.7, math.sin(a))*(h/2+r*.5))*k for a in np.linspace(0, TAU, 8)], r, P.fibre, sides=3, tail=False, col=g.uniform(.72, 1.))


def reed_top(m, P, x0, x1, y0, y1, z, seed=0, r=.030, age=.15, along="x"):
    """A top of canes laid side by side and sewn: a shelf's, a counter's, a bench's. Drawn as one ribbed sheet with real ends."""
    st = P.fibre
    S = (lambda u, t: V(x0+(x1-x0)*u, y0+(y1-y0)*t, z)) if along == "x" else (lambda u, t: V(x1-(x1-x0)*t, y0+(y1-y0)*u, z))
    cover.skin(m, S, st, "reed", (0, 0, 1), wide=2., col=P.age(age)*.95, seed=seed)
    cover.skin(m, lambda u, t: S(u, t)-Z*2*r, st, "reed", (0, 0, -1), wide=2., col=P.age(age)*.4, seed=seed)
    c = [V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z)]
    for i in range(4):
        a, b = c[i], c[(i+1) % 4]
        o = np.cross(unit(b-a), Z)
        va, vb = st.v("reed", .1), st.v("reed", .1+.12)
        craft._quad(m, st.mat, [a-Z*2*r, b-Z*2*r, b, a], [(0, va), (np.linalg.norm(b-a)/2, va), (np.linalg.norm(b-a)/2, vb), (0, vb)], P.age(age)*.7, [o]*4)


def hearth(P, r=.62, seed=0, stones=0, pot=True):
    """A clay bowl of a hearth, ringed and cracked, its bed .20 up; a three-legged crane over it to hang a pot from. The fire is a row: kind cook, width 2*r*.62."""
    m, g = Mesh(), np.random.default_rng(seed)
    n = 28
    prof = [(1.16, 0.), (1.13, .16), (1.02, .25), (.90, .26), (.80, .22), (.70, .13), (.40, .10), (0., .10)]
    G = np.array([[spin(a)*q*r*(1+.03*math.sin(3*a+seed)+.012*g.normal())+Z*z for a in np.linspace(0, TAU, n+1)] for q, z in prof])
    G[:, -1] = G[:, 0]
    col = np.array([.80, .95, 1.05, .82, .48, .20, .12, .10])[:, None]*np.ones(n+1)
    run = np.r_[0, np.cumsum([abs(a[0]-b[0])*r+abs(a[1]-b[1]) for a, b in zip(prof, prof[1:])])]
    m.grid(P.earth, G, np.array([[(j/n*2, s/1.5) for j in range(n+1)] for s in run]), col, True)
    A_ = np.linspace(0, TAU, 17)
    fire.fire(m, (0, 0, .115), r*.58, P.ember, P.wood, logs=5, seed=seed)          # ash, live coals and logs burnt through
    foot = np.array([[spin(a)*r*(q+.09*k*math.sin(5*a+seed)*math.cos(3*a)+.05*k*g.normal())+Z*z for a in A_] for q, z, k in ((1.12, .055, 0), (1.26, .024, .5), (1.46, .004, 1))])          # clay and soot trodden out round its foot
    foot[:, -1] = foot[:, 0]
    m.grid(P.earth, foot, np.array([[(a, q) for a in A_] for q in (0, .1, .25)]), np.array([.16, .22, .20])[:, None]*np.ones(17), True)
    for i in range(stones):                                 # river stones set round it, sooty on the side of the fire
        a, e = (i+g.uniform(-.2, .2))*TAU/stones, r*math.pi*1.24/stones*g.uniform(.82, 1.08)
        before = len(m.parts.get(P.river, []))
        fire.lump(m, spin(a)*r*1.27+Z*e*.42, (e*1.05, e*.85, e*.80), P.river, None, g, V(.86, .82, .76)*g.uniform(.72, 1.1), n=9)
        for k in range(before, len(m.parts[P.river])):
            p, uv, c, n_ = m.parts[P.river][k]
            m.parts[P.river][k] = (p, uv, c*(1-.78*np.clip((r*1.30-np.hypot(p[..., 0], p[..., 1]))/(e*1.1), 0, 1)[..., None]), n_)
    if pot:
        top = Z*1.52
        for a in (.3, .3+TAU/3, .3+2*TAU/3):
            _pole(m, P, spin(a)*(r*1.16+.14), top-spin(a)*.06+Z*.12, .030, int(a*9))
        _tie(m, P, top, Z, .135, .135, 5, .014)
        craft.rope(m, [top-Z*.05, Z*1.02], .011, P.fibre, sides=4)
        craft.bent(m, [Z*1.04, Z*.95+V(.03, 0, 0), Z*.90, Z*.93-V(.04, 0, 0)], .016, .016, P.wood, "beam1", up=(0, 1, 0), arris=.003)
        from things import cauldron
        m.add(cauldron(P, .20, seed), (0, 0, .52), .6)
    m.solid((0, 0, .12), (r*1.9, r*1.9, .24))
    return m


def ladder(P, h, w=.40, lean=.10, past=.45, seed=0):
    """works.ladder with its rungs bound by hand: each pole wound three times over and under the rung."""
    m = works.ladder(h, P.wood, None, w=w, lean=lean, past=past, seed=seed)
    H, n = h+past, max(2, round(h/.30))
    at = lambda x, z: V(x*(1-.10*z/H), -.05-lean*(h-z), z)
    for i in range(1, n+1):
        z = h*i/n-.02
        for s in (-1, 1):
            _tie(m, P, at(s*w/2, z), at(0, h)-at(0, 0), .084, .084, 2, .010)
    return m


def berth(P, l=2.1, w=.95, h=.42, seed=0, net=False):
    """A sleeping bench of canes on a bound frame, its bedding a mat and a rolled end to lay a head on. Lies along x, head at -x, its front to -y. Lie at z = h+.05."""
    m = Mesh()
    for x in np.linspace(-l/2+.08, l/2-.08, 3):
        for y in (-w/2+.07, w/2-.07):
            _pole(m, P, (x, y, 0), (x, y, h-.03), .040, seed+int(x*9+y*5))
    for y in (-w/2+.07, w/2-.07):
        _pole(m, P, (-l/2-.06, y, h-.09), (l/2+.06, y, h-.09), .036, seed+3)
        for x in np.linspace(-l/2+.08, l/2-.08, 3):
            _tie(m, P, V(x, y, h-.09), Z, .13, .12)
    reed_top(m, P, -l/2, l/2, -w/2, w/2, h, seed, along="y")
    X = lambda u, t: V(-l/2+.10+(l-.2)*u, -w/2+.03+(w-.06)*t, h+.035+.012*math.sin(9*u+seed)*math.sin(5*t))
    cover.skin(m, X, P.fibre, "mat", (0, 0, 1), wide=.5, high=.3, col=P.age(.05)*.92, seed=seed)
    cover.skin(m, lambda u, t: V(-l/2+.10+(l-.2)*u, -w/2+.03, h+.035*t), P.fibre, "cane", (0, -1, 0), wide=2., col=P.age(.2)*.6)
    cover.bundle(m, [V(-l/2+.24, -w/2+.14, h+.11), V(-l/2+.24, w/2-.14, h+.11)], .088, P.fibre, tie=.34, sides=12, seed=seed, col=P.age(.1), rope=.010, row="mat", pinch=.93)
    for s in (-1, 1):                                         # its turns, seen at either end
        y = s*(w/2-.14+.034)
        craft.rope(m, [V(-l/2+.24+.084*a/(4*TAU)*math.cos(a), y, h+.11+.084*a/(4*TAU)*math.sin(a)) for a in np.linspace(.5, 4*TAU, 58)], .0075, P.fibre, "bark", sides=3, col=.62, tail=False)
    m.solid((0, 0, h/2+.02), (l, w, h+.04))
    return m, [dict(role="berth", size=[l, w, 1.2], z=h+.05, head="left")]


def bench(P, l=2.0, w=.46, h=.42, seed=0, age=.15, near=True):
    """A seat for a row of people: three bundles of reed bound to a frame, worn hollow. Along x, its front to -y. Sit at z = h."""
    m = Mesh()
    for i, y in enumerate((-w/3, 0, w/3)):
        cover.bundle(m, [V(-l/2, y, h-.10), V(0, y, h-.115), V(l/2, y, h-.10)], .105, P.fibre, tie=.46, sides=10 if near else 7, seed=seed+i, col=P.age(age+.1*(i == 1)), rope=.012, row="reed")
        from afloat import cut_end
        for s in (-1, 1) if near else (): cut_end(m, P, V(s*(l/2+.004), y, h-.10), V(s, 0, 0), .100, seed+i+s)
    for x in np.linspace(-l/2+.22, l/2-.22, max(2, round(l/1.1))):
        for s in (-1, 1):
            _pole(m, P, (x, s*(w/2-.05), 0), (x, s*(w/2-.07), h-.12), .038, seed+int(x*9))
        _pole(m, P, (x, -w/2-.04, h-.215), (x, w/2+.04, h-.215), .034, seed)
    m.solid((0, 0, h/2), (l, w, h))
    return m, [dict(role="seat", size=[l, w, 1.1], z=h)]


def log_seat(P, l=1.9, r=.21, seed=0, age=.1):
    """The seat of a hall: one great bundle of reed, as thick as a thigh is long, bound hand by hand and laid on two chocks. Along x; sit at 2r."""
    m = Mesh()
    cover.bundle(m, [V(-l/2, 0, r+.03), V(0, 0, r+.025), V(l/2, 0, r+.03)], r, P.fibre, tie=.46, sides=14, seed=seed, col=P.age(age), rope=.022, turns=4, pinch=.92, row="reed")
    for s in (-1, 1):                                       # its cut ends: reed wound in on itself
        c_ = V(s*(l/2+.012), 0, r+.03)
        m.poly(P.fibre.mat, [c_+V(0, math.cos(a)*s, math.sin(a))*r*.97 for a in np.linspace(0, TAU, 15)[:-1]], [(.3+.1*math.cos(a), P.fibre.v("cane", .5+.3*math.sin(a))) for a in np.linspace(0, TAU, 15)[:-1]], P.age(.4)*.30)
        craft.rope(m, [c_+V(s*.008, math.cos(a)*s, math.sin(a))*V(1, r*.95*a/(4*TAU), r*.95*a/(4*TAU)) for a in np.linspace(1.2, 4*TAU, 54)], .024, P.fibre, "braid", sides=4, col=P.age(.2)*.9, tail=False)
    g = np.random.default_rng(seed+3)
    for i in range(round(l*9)):                             # stalks that have sprung from it
        a, x = g.uniform(.2, math.pi-.2), g.uniform(-l*.46, l*.46)
        o = V(0, math.cos(a), math.sin(a))
        p, d_, l_ = V(x, 0, r+.03)+o*r*.97, V(1 if i % 2 else -1, 0, 0)+np.cross(o, V(1, 0, 0))*g.normal(0, .16), g.uniform(.14, .34)
        craft.rope(m, [p, p+d_*l_*.5+o*.012, p+d_*l_+o*g.uniform(.01, .06)], g.uniform(.0028, .0042), P.fibre, "reed", sides=3, col=P.age(age+.1)*g.uniform(.7, 1.15), tail=False)
    for x in (-l*.32, l*.32):
        for s in (-1, 1):
            _pole(m, P, (x, s*r*.85, -.02), (x, s*r*.62, .13), .05, seed+int(x*9))
    m.solid((0, 0, r), (l, 2*r, 2*r))
    return m, [dict(role="seat", size=[l, 2*r, 1.1], z=2*r)]


def catch(P, drop=.9, seed=0):
    """A net of shellfish hung from a rib to drip, a small creel tied beside it. Its rope's top at z = 0."""
    from afloat import hung_net
    m = hung_net(P, drop, seed, "shell")
    m.add(creel(P, .42, .13, seed), (.26, .05, -drop-.30))
    craft.rope(m, [V(0, 0, -.05), V(.26, .05, -drop+.13)], .008, P.fibre, sides=3)
    return m


def low_table(P, l=1.5, w=.80, h=.34, seed=0, round=False):
    """A table for people who sit on the floor: canes on two hoops, or a round one on a drum of bound reed."""
    m = Mesh()
    if round:
        cover.bundle(m, [V(0, 0, 0), V(0, 0, h-.04)], w*.30, P.fibre, tie=.22, sides=14, seed=seed, col=P.age(.2), rope=.014)
        ring = [spin(a)*w/2+Z*(h-.035) for a in np.linspace(0, TAU, 25)]
        cover.bundle(m, ring, .040, P.fibre, tie=.34, sides=7, seed=seed, col=P.age(.1), rope=0)
        for a in np.arange(7)*TAU/7+.3:                     # lashed down hand by hand
            craft.bind(m, spin(a)*w/2+Z*(h-.035), spin(a+TAU/4), .043, 4, P.fibre, .0085, 8)
        R_, k_ = w/2-.012, P.fibre.tall("mat")*.40           # its top: fine cane woven in the people's own twill and drawn tight to the rim, sagging a little toward its middle, rubbed dark where bowls stand
        rows = max(2, math.ceil(2*R_/k_))
        for i in range(rows):
            Y = np.linspace(-R_+2*R_*i/rows, -R_+2*R_*(i+1)/rows, 4)
            E = np.sqrt(np.maximum(1e-6, R_*R_-Y*Y))
            G = np.array([[V(x*u, y, h+.004-.012*(1-(x*x*u*u+y*y)/(R_*R_))) for u in np.linspace(-1, 1, 9)] for x, y in zip(E, Y)])
            C = np.array([[P.age(.1)*(1.12-.26*math.exp(-((math.hypot(q[0], q[1])/R_-.5)/.3)**2)*(.6+.4*math.sin(q[0]*9+seed)*math.sin(q[1]*7))-.30*max(0, math.hypot(q[0], q[1])/R_-.90)/.1) for q in r_] for r_ in G])
            m.grid(P.fibre.mat, G, np.array([[((x*u)/P.fibre.metres*2.5+.2*i, P.fibre.v("mat", .03+.94*(j/3))) for u in np.linspace(-1, 1, 9)] for j, x in enumerate(E)]), C, True)
        q = [spin(-a)*w/2*.97+Z*(h-.05) for a in np.linspace(0, TAU, 24, endpoint=False)]
        m.poly(P.fibre.mat, q, [(.4+p[0]/2, P.fibre.v("cane", .5+p[1]/w*.9)) for p in q], P.age(.3)*.4)
        m.solid((0, 0, h/2), (w*.75, w*.75, h))
        return m, [dict(role="top", size=[w*.70, w*.70, .6], z=h)]
    for x in (-l/2+.18, l/2-.18):
        L = [V(x, y*w/2, h-.05-(h-.09)*(abs(y)**5)) for y in np.linspace(-1, 1, 9)]
        craft.bent(m, L, .055, .055, P.wood, "beam0", up=(1, 0, 0), arris=.012, seed=seed)
    for y in (-w*.30, w*.30):
        _pole(m, P, (-l/2+.04, y, h-.075), (l/2-.04, y, h-.075), .024, seed)
    reed_top(m, P, -l/2, l/2, -w/2, w/2, h, seed)
    m.solid((0, 0, h/2), (l, w, h))
    return m, [dict(role="top", size=[l, w, .6], z=h)]


def counter(P, l=2.2, w=.62, h=.92, seed=0, painted=False):
    """A trader's counter: a wall of upright bundles, a top of canes, a shelf behind at knee height. Its buyer stands at -y."""
    m = Mesh()
    n = max(3, round(l/.30))
    for i in range(n):
        x = -l/2+l*(i+.5)/n
        cover.bundle(m, [V(x, -w/2+.12, 0), V(x, -w/2+.12, h-.06)], .145, P.fibre, tie=.40, sides=7, seed=seed+i, col=P.age(.10+.2*(i % 3 == 1)), rope=.012, brush=(False, False))
    for x in (-l/2+.06, l/2-.06):
        _pole(m, P, (x, w/2-.07, 0), (x, w/2-.07, h-.05), .042, seed)
    for y in (-w/2+.10, w/2-.07):
        _pole(m, P, (-l/2-.10, y, h-.085), (l/2+.10, y, h-.085), .036, seed+2)
    reed_top(m, P, -l/2-.06, l/2+.06, -w/2-.05, w/2, h, seed)
    reed_top(m, P, -l/2+.04, l/2-.04, -w/2+.28, w/2-.04, .40, seed+1)
    m.solid((0, -w/2+.12, h/2-.02), (l, .28, h-.05))
    m.solid((0, 0, h-.03), (l+.12, w+.05, .06))
    m.solid((0, .12, .37), (l-.1, w-.34, .06))
    return m, [dict(role="top", size=[l, w-.05, .7], z=h), dict(id="under", role="top", size=[l-.15, w-.36, .42], z=.40, at=[0, .12])]


def hung_shelf(P, l=1.3, w=.34, drop=1.3, tiers=2, gap=.44, seed=0):
    """Shelves of cane hung on four ropes from the frame overhead: its top knots at z = 0, its shelves below. Along x."""
    m, spots = Mesh(), []
    for i in range(tiers):
        z = -drop+gap*i
        reed_top(m, P, -l/2, l/2, -w/2, w/2, z, seed+i, r=.022)
        for x in (-l/2+.10, l/2-.10):
            _pole(m, P, (x, -w/2-.05, z-.065), (x, w/2+.05, z-.065), .020, seed)
        m.solid((0, 0, z-.025), (l, w, .05))
        spots.append(dict(id=f"tier{i}", role="top", size=[l-.08, w-.04, gap-.10 if i < tiers-1 else .5], z=z))
    for x in (-l/2+.10, l/2-.10):
        for y in (-w/2-.02, w/2+.02):
            craft.rope(m, [V(x*.86, y*.25, .03), *[V(x, y, -drop+gap*i-.06) for i in range(tiers)][::-1]], .010, P.fibre, sides=4, tail=True)
            for i in range(tiers):
                craft.bind(m, V(x, y, -drop+gap*i-.03), Z, .012, 2, P.fibre, .009, sides=5)
    _pole(m, P, (-l/2-.45, 0, .03), (l/2+.45, 0, .03), .038, seed+7)          # the pole they hang from, tied up to the roof at both ends
    for x in (-l/2-.32, l/2+.32):
        craft.rope(m, [V(x, 0, .03), V(x*1.03, -.03, .62)], .016, P.fibre, sides=4, tail=False)
        craft.bind(m, V(x, 0, .03), V(1, 0, 0), .040, 3, P.fibre, .012)
        m.__dict__.setdefault("ends", []).append((V(x*1.03, -.03, .62), Z))
    return m, spots


def round_shelf(P, R, a0, a1, zs=(.45, .95, 1.45, 1.95), deep=.30, seed=0, radius=None, ladder=False):
    """Shelves bent to a round wall of radius R from angle a0 to a1: canes on brackets, one board over another. radius(z): the wall's own radius at a height."""
    m, spots = Mesh(), []
    rad = radius or (lambda z: R)
    n = max(3, round((a1-a0)*R/.55))
    A = np.linspace(a0, a1, n+1)
    F = P.fibre
    for k, z in enumerate(zs):
        r1 = rad(z)-.04
        r0 = r1-deep
        for lo, hi, s, c in ((r0, r1, 1, .95), (r0, r1, -1, .4)):
            G = np.array([[spin(a)*r+Z*(z-(0 if s > 0 else .045)) for a in A] for r in (lo, hi)])
            UV = np.array([[((a-a0)*R/2, v) for a in A] for v in (F.v("reed", .08), F.v("reed", .92))])
            m.grid(F.mat, G, UV, P.age(.15)*c, True, flip=s > 0)
        G = np.array([[spin(a)*r0+Z*(z-d) for a in A] for d in (.045, 0)])
        m.grid(F.mat, G, np.array([[((a-a0)*R/2, v) for a in A] for v in (F.v("reed", .1), F.v("reed", .22))]), P.age(.1)*.8, True)
        cover.bundle(m, [spin(a)*(r0+.01)+Z*(z-.03) for a in A], .024, F, tie=.5, sides=5, seed=seed+k, col=P.age(.05), rope=.007)
        for i, (a, b) in enumerate(zip(A, A[1:])):
            c = (a+b)/2
            p = spin(c)*(r0+r1)/2
            m.solid(p+Z*(z-.025), (2*r1*math.sin((b-a)/2)+.02, deep, .05), c+math.pi/2)
            up = (zs[k+1]-z-.08) if k+1 < len(zs) else .42
            spots.append(dict(id=f"{k}-{i}", role="top", at=[float(p[0]), float(p[1])], yaw=c-math.pi/2, size=[round(2*r0*math.sin((b-a)/2)-.02, 3), round(deep-.05, 3), round(up, 3)], z=z))
    for a in A:
        L = [spin(a)*(rad(z)-.04-deep-.015)+Z*z for z in np.linspace(0, zs[-1]+.30, 7)]
        for p, q in zip(L, L[1:]):
            _pole(m, P, p-unit(q-p)*.02, q+unit(q-p)*.02, .026, seed, sides=5, caps=(False, False))
        for z in zs:
            _tie(m, P, spin(a)*(rad(z)-.05-deep)+Z*(z-.03), Z, .09, .09, 2, .009)
    return m, spots


def ring_shelf(P, R, z, wide=.95, a0=0., a1=TAU, seed=0, posts=True, rail=.0, tread=True, bays=None, brace=.85, splints=False):
    """A ledge round the inside of a round wall, at any height: where a family sleeps, or the gallery under a roof. Walked on. z is its top."""
    m = Mesh()
    n = bays or max(5, round((a1-a0)*R/1.5))
    A = np.linspace(a0, a1, 2*n+1)
    F, r1, r0 = P.fibre, R-.03, R-wide
    for s, c in ((1, .86), (-1, .42)):
        G = np.array([[spin(a)*r+Z*(z-(0 if s > 0 else .07)) for a in A] for r in (r0, r1)])
        k = max(1, round(wide/F.tall("reed")))
        G = np.array([[spin(a)*(r0+(r1-r0)*j/k)+Z*(z-(0 if s > 0 else .07)) for a in A] for j in range(k+1)])
        m.grid(F.mat, G, np.array([[((a-a0)*R/2, F.v("reed", .06+.88*abs((j+1) % 2-1 if j % 2 else 1))) for a in A] for j in range(k+1)]) if False else np.array([[((a-a0)*R/2, F.v("reed", .06 if j % 2 else .94)) for a in A] for j in range(k+1)]), P.age(.2)*c, True, flip=s > 0)
    if splints:
        for j,a in enumerate(A[1:-1]):
            # The foot of each mat overlaps the next under a split cane.
            for offset in (-.014,.014):
                start = spin(a)*r0+spin(a+TAU/4)*offset+Z*(z+.009)
                craft.rope(m,[start,start+spin(a)*(r1-r0)],.016,F,sides=5,
                           col=.48 if j%2 else .66,tail=False)
    cover.bundle(m, [spin(a)*r0+Z*(z-.035) for a in A], .075, F, tie=.55, sides=7, seed=seed, col=P.age(.1), rope=.014)
    for i in range(n+1 if a1-a0 < TAU-.01 else n):
        a = a0+(a1-a0)*i/n
        _pole(m, P, spin(a)*(r0-.02)+Z*(z-.13), spin(a)*(r1+.06)+Z*(z-.13), .050, seed+i)
        if posts:
            _pole(m, P, spin(a)*(r0+.05), spin(a)*(r0+.05)+Z*(z-.10), .055, seed+i, sides=7)
            _tie(m, P, spin(a)*(r0+.05)+Z*(z-.13), Z, .15, .17, 4, .013)
            m.solid(spin(a)*(r0+.05)+Z*z/2, (.13, .13, z))
        else:
            _pole(m, P, spin(a)*(r1+.02)+Z*(z-brace), spin(a)*(r0+.18)+Z*(z-.16), .040, seed+i)
        if rail:
            _pole(m, P, spin(a)*(r0+.01)+Z*(z-.05), spin(a)*(r0-.01)+Z*(z+rail+.06), .032, seed+i)
    if rail:
        for h in (rail, rail*.5):
            craft.rope(m, [spin(a)*r0+Z*(z+h-(.03 if i % 2 else 0)) for i, a in enumerate(A)], .016, F, sides=4, tail=False)
    for a, b in zip(A, A[1:]):
        c = (a+b)/2
        m.solid(spin(c)*(r0+r1)/2+Z*(z-.05), (2*r1*math.sin((b-a)/2)+.03, wide, .10), c+math.pi/2)
    return m


def round_stair(P, r0, wide=.95, h=2.8, a0=0., turn=2.0, seed=0, radius=None, rail=True, inside=True, step=.205, reach=.0):
    """A stair that winds round a round wall from the floor to h, from angle a0 through `turn`. radius(z): the wall it hugs. inside: on the wall's inner face, else on
    its outer one. Treads of split trunk on a bent string; a rope to hold."""
    m = Mesh()
    n = max(3, round(h/step))
    A = [a0+turn*(i+.5)/n for i in range(n)]
    hold = []
    rad = radius or (lambda z: r0)
    for i, a in enumerate(A):
        z = h*(i+1)/n
        w = rad(z)
        lo, hi = (w-wide, w+.03) if inside else (w-.05, w+wide)
        d = abs(turn)/n*(lo+hi)/2*1.28
        craft.member(m, spin(a)*lo+Z*(z-.035), spin(a)*hi+Z*(z-.035), max(.26, d), .07, P.wood, f"board{i % 4}", arris=.010, seed=seed+i, col=.84+.1*(i % 3 == 0))
        c = spin(a)*(lo+hi)/2
        m.solid(c+Z*(z-.10), (max(.26, d)+.04, wide, .20), a+math.pi/2)
        e = lo if inside else hi
        q = spin(a)*(e+(.05 if inside else -.05))
        if i % 3 == 1:
            _pole(m, P, q+Z*max(z-.42, 0), q+Z*(z+.95), .036, seed+i)
            hold.append(q+Z*(z+.90))
        if not inside and i % 2 == 0:
            _pole(m, P, spin(a)*(w-.02)+Z*(z-.80), spin(a)*(hi-.12)+Z*(z-.08), .040, seed+i)
    for s in ((.05, -.12), ):
        L = [spin(a)*((rad(h*(i+1)/n)-wide+s[0]) if inside else (rad(h*(i+1)/n)+wide-s[0]))+Z*(h*(i+1)/n+s[1]) for i, a in enumerate(A)]
        craft.bent(m, [L[0]*[1, 1, 0]-(L[1]-L[0])*[.3, .3, 0], *L], .09, .13, P.wood, "beam0", up=(0, 0, 1), arris=.015, seed=seed)
        K = [spin(a)*(rad(h*(i+1)/n)-.10 if inside else rad(h*(i+1)/n)+.10)+Z*(h*(i+1)/n+s[1]) for i, a in enumerate(A)]          # and one along the wall
        craft.bent(m, [K[0]*[1, 1, 0]-(K[1]-K[0])*[.3, .3, 0], *K], .08, .13, P.wood, "beam1", up=(0, 0, 1), arris=.012, seed=seed+1)
    if rail:
        for p, q in zip(hold, hold[1:]):
            craft.rope(m, craft.sag(p, q, .05, 4), .017, P.fibre, sides=5, tail=False)
    return m, A[-1]+turn/n*.5


def ring_ties(m, P, r, z, thick, n, seed=0, rope=.022, turns=4):
    """Lashings round a bundle that runs in a ring of radius r at height z: cover.bundle ties none where its path has more bends than ties."""
    for i in range(n):
        a = (i+.15*math.sin(i*2.3+seed))*TAU/n
        craft.bind(m, spin(a)*r+Z*z, spin(a+TAU/4), thick, turns, P.fibre, rope, 9, col=.9)


def ledge(P, R, r, z=0., seed=0, gap=None, boards=True):
    """The dry floor round open water in a round room: canes on a ring of short piles, a bound lip, its underside dark. R the wall, r the water's edge."""
    m = Mesh()
    n = max(10, round(TAU*R/1.0))
    A = np.linspace(0, TAU, n+1)
    F = P.fibre
    for s, c in ((1, .50), (-1, .28)):
        if s > 0 and boards:                                # split planks laid round the water, each worn, wet and lifted a little of its own
            import woven_skins as K
            K.planks(m, lambda u, t: spin(u*TAU)*(r+.05+(R-.02-r)*t)+Z*(z-.008), lambda u, t: Z, P, seed, .21, .20, 1.15, slime=False, lift=.006)
            continue
        k = max(1, round((R-r)/F.tall("reed")))
        G = np.array([[spin(a)*(r+(R+.05-r)*j/k)+Z*(z-(0 if s > 0 else .10)) for a in A] for j in range(k+1)])
        m.grid(F.mat, G, np.array([[(a*R/2, F.v("reed", .06 if j % 2 else .94)) for a in A] for j in range(k+1)]), P.age(.3)*c, True, flip=s > 0)
    cover.bundle(m, [spin(a)*(r+.02)+Z*(z-.03) for a in A], .12, F, tie=.72, sides=8, seed=seed, col=P.age(.2), rope=0)
    ring_ties(m, P, r+.02, z-.03, .122, max(7, round(TAU*r/.75)), seed)
    for i in range(0, n, 2):
        _pole(m, P, spin(A[i])*(r+.10)+Z*(z-2.6), spin(A[i])*(r+.08)+Z*(z-.10), .075, seed+i, tide=z-.35)
    for a, b in zip(A, A[1:]):
        c = (a+b)/2
        m.solid(spin(c)*(r+R)/2+Z*(z-.10), (2*R*math.sin((b-a)/2)+.03, R-r+.1, .20), c+math.pi/2)
    return m


def hammock(P, l=2.3, drop=.55, w=.80, seed=0, row="cane"):
    """A woven sling between two points l apart along x, its ends at z = 0; nobody's in it. Its lowest is at -drop."""
    m = Mesh()
    X = lambda u, t: V((u-.5)*l*.80, (t-.5)*w*math.sin(math.pi*(.12+.76*u))*(1-.25*math.cos(TAU*u)), -.10-(drop-.10)*math.sin(math.pi*(.06+.88*u))+.30*(2*t-1)**2*math.sin(math.pi*u))
    for s in (1, -1):
        cover.skin(m, lambda u, t: X(u, t)+Z*.008*s, P.fibre, row, (0, 0, s), wide=.22, high=.18, col=P.age(.15)*(.95 if s > 0 else .6), seed=seed)
    for e in (0, 1):
        q = V((e-.5)*l, 0, 0)
        for t in np.linspace(.02, .98, 6):
            craft.rope(m, [q, X(e, t)], .007, P.fibre, sides=3, tail=False)
        craft.bind(m, q, V(1, 0, 0), .026, 3, P.fibre, .012)
    for t in (0., 1.):
        craft.rope(m, [X(u, t) for u in np.linspace(0, 1, 9)], .014, P.fibre, sides=4, tail=False)
    return m


# ------------------------------------------------------------------------------------------------ out of doors
def rack(P, l=2.6, h=2.1, rows=4, kind="reed", seed=0, fish=True, depth=.9, lean=True):
    """A drying rack: two frames that lean together, and rails between them, row over row, with split fish on each. kind 'trunk': whole trunks, twice as tall, for meat.
    What hangs on it is taken where it hangs: small models of their own (things.TAKEN), whose hooks the mesh remembers."""
    m, g = Mesh(), np.random.default_rng(seed)
    r = .085 if kind == "trunk" else .042
    ends = np.linspace(-l/2, l/2, max(2, round(l/2.4)+1))
    for x in ends:
        for s in (-1, 1):
            _pole(m, P, V(x+g.uniform(-.05, .05), s*depth/2, -.35), V(x, -s*.13, h+.28), r*g.uniform(.9, 1.1), seed+int(x*5)+s, sides=7)
        a_, b_ = (V(x, s*depth/2, -.35)-V(x, -s*.13, h+.28) for s in (-1, 1)); c_ = (depth/2)/(depth/2+.13)*(h+.63)-.35          # where the two cross
        for s in (-1, 1): craft.bind(m, V(x, 0, c_)+unit(a_ if s < 0 else b_)*(-.10), unit(a_ if s < 0 else b_), r*1.12, 3, P.fibre, .016)
        craft.bind(m, V(x, 0, c_), V(0, 0, 1), r*1.55, 4, P.fibre, .018, 9)
    y_at = lambda z, s: s*(depth/2-(depth/2+.13)*(z+.35)/(h+.63))
    _pole(m, P, (-l/2-.25, 0, h+.12), (l/2+.25, 0, h+.12), r*.9, seed+4)
    for k in range(rows):
        z = h*(.34+.62*(k+.3)/rows)
        for s in (-1, 1):
            y = y_at(z, s)+s*r*1.3
            _pole(m, P, (-l/2-.18, y, z), (l/2+.18, y, z+g.uniform(-.03, .03)), r*.62, seed+k)
            for x in ends:
                craft.bind(m, V(x, y, z), V(1, 0, 0), r*.66, 3, P.fibre, .011, sides=8)
            if fish:
                x = -l/2+.12
                while x < l/2-.08:
                    if (kind == "trunk" and min(abs(x-ends)) < .32) or math.sin(x*2.3+k*2.1+s+seed) < -.80:         # a length of the rail that is empty yet
                        x += .22
                        continue
                    which, yaw = g.random(), g.uniform(-.25, .25)+(0 if s < 0 else math.pi)
                    p = V(x, y, z-r*.5)
                    if kind == "trunk": hang(m, "HungMeat0" if which < .46 else "HungMeat1" if which < .82 else "HungMeat2", p, yaw)
                    else: hang(m, "HungFish2" if which < .10 else "HungFish1" if which < .18 else "HungMeat2" if which < .34 else "HungFish0" if which < .70 else "HungFish3" if which < .90 else "HungMeat2", p, yaw+g.uniform(-.5, .5))
                    x += g.uniform(.22, .42) if kind != "trunk" else g.uniform(.34, .60)
    for x in ends:
        m.solid((x, 0, h*.35), (.3, depth*.8, h*.7))
    if kind == "trunk":
        for k in range(rows):
            z = h*(.34+.62*(k+.3)/rows)
            for side in (-1,1):
                m.solid((0,y_at(z,side)+side*r*1.3,z),(l,.11,.10))
    else:
        m.solid((0, 0, h*.62), (l, depth*.45, h*.5))
    return m


def strip(m, P, at, l, yaw, g, r=.03):
    """A strip of meat hung over a rail, its two ends uneven and curled. 24 triangles."""
    w, k, col = g.uniform(.05, .11), g.uniform(.55, 1.), V(*((.20, .085, .055), (.24, .13, .08), (.15, .09, .065))[int(g.integers(3))])*g.uniform(.8, 1.3)
    c, s = spin(yaw), spin(yaw+TAU/4)
    prof = [(-r-.02, -l, .5), (-r-.006, -l*.5, 1.1), (-r, 0, .9), (0, r+.008, .9), (r, 0, .9), (r+.006, -l*k*.5, 1.05), (r+.03, -l*k, .6)]
    for d in (1, -1):
        G = np.array([[at+c*(j*w*b+.02*math.sin(z*14))+s*y+(s*(.004*np.sign(y)) if y else Z*.004)*d+Z*z for j in (-.5, .5)] for y, z, b in prof])
        m.grid(P.skin.mat, G, np.array([[(z, P.skin.v("hide", .3+.2*j)) for j in (0, 1)] for _, z, _ in prof]), col*(1. if d > 0 else .6), True, flip=d < 0)


def strings(P, n=7, l=1.4, wide=1.6, seed=0, what="shell", size=1.):
    """Shells, bones or clay bells on cords from a rail along x at z = 0: they knock together in the wind."""
    m, g = Mesh(), np.random.default_rng(seed)
    _pole(m, P, (-wide/2-.1, 0, 0), (wide/2+.1, 0, 0), .026, seed)
    for i in range(n):
        x = -wide/2+wide*i/(max(1, n-1))
        k = l*g.uniform(.45, 1.)
        craft.rope(m, [V(x, 0, -.02), V(x, 0, -k)], .006, P.fibre, sides=3, tail=False)
        z = .22
        while z < k:
            p, a = V(x, 0, -z), g.uniform(0, TAU)
            if what == "bell":
                h = .13*g.uniform(.8, 1.2)
                m.lathe(P.earth, p-Z*h, [(h*.52, 0), (h*.46, h*.22), (h*.36, h*.62), (h*.20, h*.95), (.004, h)], n=8, col=(1., .82, .70))
                m.lathe(P.earth, p-Z*h, [(.004, h*.8), (h*.40, h*.1), (h*.52, 0)], n=8, col=.25)
                z += .30
            elif what == "bone" and (i+round(z*5)) % 3 == 0:      # a tooth, its root bound
                k_ = g.uniform(.06, .11)
                cover.bundle(m, [p, p-Z*k_*.35+spin(a)*.006, p-Z*k_*.75+spin(a)*.018, p-Z*k_*1.1+spin(a)*.036], [.012, .017, .011, .002], P.skin, tie=9, sides=6, row="bone", col=(1., .95, .84), rope=0, pinch=1.)
                craft.bind(m, p-Z*.012, Z, .013, 2, P.fibre, .004)
                z += .15
            elif what == "bone":
                d = spin(a)*.10*g.uniform(.6, 1.2)
                cover.bundle(m, [p-d, p, p+d+Z*.02], .014, P.skin, tie=1, sides=5, row="bone", col=(.95, .9, .8), rope=0, pinch=.9)
                z += .20
            else:
                from things import valve
                valve(m, P, p, spin(a), -Z+spin(a+1.6)*g.uniform(-.25, .25), (r_ := .038*size*g.uniform(.75, 1.25)), (k_ := int(g.integers(999))), (c_ := V(.80, .72, .62)*g.uniform(.6, 1.1)))
                valve(m, P, p, -spin(a), -Z+spin(a+1.6)*.1, r_, k_, c_*.92)          # both halves, shut
                z += .24*max(1, size*.75)
    return m


def mast(P, h=8.5, seed=0, cloth_row="ochre", stay=None):
    """The mark a village is steered by: a tall mast, a yard hung with shell and dyed cloth, a tuft at its head."""
    m = Mesh()
    works.pole(m, (0, 0, -1.6), (0, 0, h), .13, P.wood, seed=seed, sides=8, taper=.6)
    y = h*.80
    _pole(m, P, (-1.5, .12, y-.10), (1.5, .12, y+.16), .055, seed+1)
    craft.lashing(m, V(0, .05, y+.03), Z, .26, .30, 5, .018, P.fibre)
    for i, x in enumerate((-1.35, 1.35)):
        craft.rope(m, craft.sag(V(0, 0, h-.3), V(x, .12, y+.05+.08*np.sign(x)), .1, 5), .014, P.fibre, sides=4)
        m.add(strings(P, 3, 2.1, .60, seed+i, size=2.3), (x*.80, .13, y-.10+.09*np.sign(x)))
    def suspend(x, bottom):
        top = y+.03+.26*x/3
        craft.rope(m, [V(x,.14,bottom-.025),V(x,.12,top+.035)], .018, P.fibre, sides=6, tail=False)
        craft.bind(m,V(x,.12,top),V(1,0,.087),.058,1,P.fibre,.019)
    for x in (-1.35,1.35):
        for dx in (-.25,.25):
            suspend(x*.8+dx,y-.10+.09*np.sign(x))
    import lived as L_
    for i, (x0, x1, dz) in enumerate(((-1.35, -.12, 1.15), (.12, 1.35, .95))):          # old nets in swags, with their floats
        L_.swag(m, P, V(x0, .15, y-.06+.09*np.sign(x0)), V(x1, .15, y-.06+.09*np.sign(x1)), dz, .55, seed+i)
    for i, x in enumerate((-.95, -.45, .5, 1.0)):
        suspend(x,y-.12)
        k = m.add(strings(P, 1, 1.5+.35*(i % 2), .02, seed+11+i), (x, .10, y-.12))
    for i, (x, w, l) in enumerate(((-.30, .34, 1.7), (.34, .30, 1.3))):
        for dx in (-.4*w,.4*w): suspend(x+dx,y-.02)
        q = [V(x-w/2, .16, y-.02), V(x+w/2, .16, y-.02), V(x+w/2+.05, .22, y-l), V(x-w/2+.02, .20, y-l)]
        m.add(wares.cloth([q[3], q[2], q[1], q[0]], P.cloth, cloth_row if i else "red", sag=.05, hem="raw", torn=.3, seed=seed+i))
    cover.bundle(m, [V(0, 0, h-.4), V(0, 0, h+.35)], .16, P.fibre, tie=.4, sides=7, seed=seed, col=P.age(.05), brush=(True, True), rope=.016)
    for i in range(3):
        a = i*TAU/3+.4
        _pole(m, P, spin(a)*.85+Z*-.1, spin(a)*.06+Z*1.5, .06, seed+i)
    craft.bind(m, Z*1.4, Z, .19, 5, P.fibre, .022)
    m.solid((0, 0, h/2), (.3, .3, h))
    return m


def lamp(P, hang="rope", drop=.5, seed=0, s=.8):
    """This people's lamp: a gourd of woven cane round a warm pane. Returns its mesh and its fire rows."""
    m, fires = wares.lantern("gourd", hang, P.metal, P.glass, P.fibre, P.wood, s=s, drop=drop)
    for p, uv, c, n in m.parts.pop(P.glass.mat, []):        # its panes are scraped hide too: the plain panel of the sheet of lit hides
        m._put(P.lit, p, np.stack([2/3+.012+.30*(uv[..., 0] % 1.), .01+.47*(uv[..., 1] % 1.)], -1), c, n)
    return m, fires


def float_lamp(P, seed=0):
    """A lamp on a raft a hand wide, moored low on the water: z = 0 is the water."""
    m = Mesh()
    for r_, z_, t_ in ((.40, .05, .105), (.23, .07, .085)):   # a ring of bound reed, another in it
        cover.bundle(m, [spin(a)*r_+Z*z_ for a in np.linspace(0, TAU, 13)], t_, P.fibre, tie=.35, sides=6, seed=seed, col=P.age(.45)*.72, rope=0)
        ring_ties(m, P, r_, z_, t_*1.03, 7 if r_ > .3 else 3, seed, .012, 2)
    m.poly(P.fibre.mat, [spin(a)*.20+Z*.10 for a in np.linspace(0, TAU, 9)[:-1]], None, P.age(.5)*.3)
    from afloat import tufts
    A_ = np.linspace(0, TAU, 17)                            # its loose ends trail
    tufts(m, P, [spin(a)*.485+Z*.10 for a in A_], [spin(a) for a in A_], .50, (.08, .15), seed, 6, (.86, .70, .44))
    for a in range(4):
        q = spin(a*TAU/4+TAU/8)
        _pole(m, P, q*.21+Z*.06, q*.05+Z*.92, .018, a, sides=5)
    craft.bind(m, Z*.88, Z, .055, 3, P.fibre, .012)
    l, f = lamp(P, "rope", .12, seed, .9)
    m.add(l, (0, 0, .82))
    return m, [dict(q, at=[q["at"][0], q["at"][1], q["at"][2]+.82]) for q in f]


def net(P, w=2.6, h=1.7, seed=0, floats=True, posts=True):
    """A net hung out to dry between two poles, along x: let go and settled (lite/netting.py), a rope drawn from pole to pole along its head, corks on it."""
    m, g = Mesh(), np.random.default_rng(seed)
    if posts:
        for x in (-w/2-.05, w/2+.05):
            _pole(m, P, (x, 0, -.35), (x+g.uniform(-.04, .04), 0, h+.18), .042, seed+int(x*3))
    n = max(2, round(w/.65))
    netting.slung(m, [V((i/n-.5)*w, 0, h+.10-.10*math.sin(math.pi*i/n)) for i in range(n+1)], P.net, h*.86, P.fibre, slack=1.25, seed=seed, corks=P.wood if floats else None, cell=.11, floor=lambda x, y: np.zeros(np.shape(x))+.01)
    return m


def creel(P, h=1.0, r=.32, seed=0, lie=False):
    """An eel trap: a long basket with a throat, of withies that flare at the mouth. Stands on its mouth, or lies along x."""
    m = Mesh()
    prof = [(1.08, 0), (.92, .12), (.80, .35), (.72, .62), (.50, .86), (.26, .97), (.24, 1.05)]
    T = Mesh()
    for k in range(12):
        L = [spin(k*TAU/12+.10*z)*q*r+Z*z*h for q, z in prof]
        craft.rope(T, L, .010, P.fibre, "bark", sides=3, tail=False)
    for q, z in prof[1:6]:
        craft.rope(T, [spin(a)*q*r*1.01+Z*z*h for a in np.linspace(0, TAU, 13)], .013, P.fibre, "bark", sides=4, col=.9, tail=False)
    for z0, z1 in ((.12, .35), (.35, .62), (.62, .86)):
        a, b = (np.interp(z, [p[1] for p in prof], [p[0] for p in prof])*r*.97 for z in (z0, z1))
        for s in (1, -1):
            cover.skin(T, lambda u, t: spin(u*TAU)*(a+(b-a)*t)*(1 if s > 0 else .97)+Z*(z0+(z1-z0)*t)*h, P.fibre, "cane", lambda u, t: spin(u*TAU)*s, wide=.28, col=P.age(.3)*(.8 if s > 0 else .3), seed=seed)
    cover.bundle(T, [spin(a)*1.08*r for a in np.linspace(0, TAU, 13)], .030, P.fibre, tie=.5, sides=5, col=P.age(.2), rope=.008)
    if not lie:
        m.add(T)
        m.solid((0, 0, h/2), (r*1.5, r*1.5, h))
        return m
    R = np.array([[0, 0, 1.], [0, 1, 0], [-1., 0, 0]])
    for mat, rows in T.parts.items():
        for p, uv, c, n in rows:
            m._put(mat, p @ R.T+V(-h/2, 0, r*.86), uv, c, n @ R.T)
    m.solid((0, 0, r*.7), (h, r*1.5, r*1.4))
    return m


def drying_mat(P, l=2.4, w=1.6, what="rice", seed=0):
    """A mat on the ground with something spread to dry on it, raked into ridges, a bare corner where somebody has begun to gather it."""
    m, g = Mesh(), np.random.default_rng(seed)
    from woven import torn_mat
    torn_mat(m, P, (0, 0), 0., l, w, .006, seed, 1.)
    st = P.goods
    n, k = max(6, round(l/.22)), max(5, round(w/.16))
    X = np.linspace(-l/2+.14, l/2-.14, n+1)
    Y = np.linspace(-w/2+.12, w/2-.12, k+1)
    H = np.array([[max(-.02, (.045+.022*math.cos(j*math.pi)+.012*g.normal())*min(1, 6*min((x+l/2-.14)/l, (l/2-.14-x)/l)+.0)*min(1, 5*min(j/k, 1-j/k))*(0 if x > l*.22 and Y[j] > w*.12 else 1)-.004) for x in X] for j in range(k+1)])
    f_ = lambda x, y: np.clip(3.2*(1-math.hypot(x/(l*.46), y/(w*.44))**2+.13*math.sin(x*7+seed)+.11*math.sin(y*9+2*seed)+.06*math.sin(x*17-y*13)), 0, 1)          # it lies as it was poured and raked, thin at its edge
    G = np.array([[V(x, Y[j], .002+(H[j, i]+.020)*f_(x, Y[j])) for i, x in enumerate(X)] for j in range(k+1)])
    q = wares.heap(st, what, .3, .1, n=5, most=1, seed=seed).parts[st.mat][0][1].reshape(-1, 2)          # where its heap is painted
    u0, u1, v0, v1 = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()
    UV = np.array([[(u0+(u1-u0)*(.06+.88*abs((i*.45) % 2-1)), v0+(v1-v0)*(.06+.88*abs((j*.45) % 2-1))) for i in range(n+1)] for j in range(k+1)])
    m.grid(st.mat, G, UV, V(.95, .80, .52) if what == "rice" else V(.86, .76, .62), True)
    return m


def shade(P, l=2.8, w=2.2, h=2.45, seed=0):
    """A mat on four poles, higher at the front (-y): a stall's roof, a place to mend nets."""
    m = Mesh()
    top = {-1: h+.18, 1: h-.16}
    for x in (-l/2, l/2):
        for s in (-1, 1):
            _pole(m, P, (x*1.02, s*w/2, -.3), (x*.98, s*w/2, top[s]+.10), .046, seed+int(x*3)+s, sides=7)
            _tie(m, P, V(x, s*w/2, top[s]-.02), Z, .13, .13, 4, .013)
            m.solid((x, s*w/2, h/2), (.12, .12, h))
        _pole(m, P, (x, -w/2-.25, top[-1]+.02), (x, w/2+.2, top[1]-.02), .034, seed+5)
    for s in (-1, 0, 1):
        z = (top[-1]*(1-s)+top[1]*(1+s))/2+.045
        _pole(m, P, (-l/2-.25, s*w/2, z), (l/2+.25, s*w/2, z), .034, seed+7+s)
    q = [(-l/2-.2, w/2+.25, top[1]+.06), (l/2+.2, w/2+.25, top[1]+.06), (l/2+.2, -w/2-.35, top[-1]+.12), (-l/2-.2, -w/2-.35, top[-1]+.12)]
    q = [V(*p) for p in q]                                  # two mats, one lapped over the other and sewn along the pole between
    mid = [(q[0]+q[1])/2, (q[3]+q[2])/2]
    k_ = V(.10, 0, 0)
    cover.mat_over(m, [q[0], mid[0]+k_, mid[1]+k_, q[3]], P.fibre, sag=.09, fringe=.30, seed=seed, col=P.age(.30))
    cover.mat_over(m, [mid[0]-k_+Z*.03, q[1]+Z*.03, q[2]+Z*.03, mid[1]-k_+Z*.03], P.fibre, sag=.13, fringe=.30, seed=seed+5, col=P.age(.62))
    _pole(m, P, mid[0]-Z*.05-V(0, .1, 0), mid[1]-Z*.05, .034, seed+12)
    for a, b in ((q[0], q[1]), (q[3], q[2])):               # bound along a batten, front and back
        cover.bundle(m, [V(*a)-Z*.02, (V(*a)+V(*b))/2-Z*.05, V(*b)-Z*.02], .042, P.fibre, tie=.34, sides=6, col=P.age(.35), rope=.010, seed=seed)
    return m


def paddles(P, n=3, seed=0):
    """Paddles and a pole that lean on a wall behind y = 0."""
    m = Mesh()
    for i in range(n):
        x = (i-(n-1)/2)*.20
        _pole(m, P, (x, -.34, .42), (x+.05*(i-1), -.04, 1.80), .020, seed+i)
        craft.member(m, V(x, -.34, .46), V(x-.01, -.43, .02), .17, .022, P.wood, f"board{i % 4}", up=(0, -1, 0), col=.9, taper=.8, seed=i)
    return m


def old_books(P, l=.5, h=.27, d=.20, seed=0, lean=True):
    """Old books past reading, corded together by the armful so that they hold each other up: they are fast to their shelf, and what can be read lies loose beside
    them. Along x, spines to -y, their foot at z = 0. 10 triangles a book."""
    m, g = Mesh(), np.random.default_rng(seed)
    x, S = -l/2, P.skin
    tones = [V(.42, .13, .10), V(.16, .24, .26), V(.46, .32, .16), V(.26, .20, .15), V(.22, .28, .15), V(.36, .30, .24), V(.30, .12, .20)]
    while x < l/2-.03:
        w, hh, dd = g.uniform(.028, .062), h*g.uniform(.74, 1.), d*g.uniform(.82, 1.)
        w = min(w, l/2-x)
        t = g.uniform(-.02, .05) if lean and g.random() < .3 else 0.
        c = tones[int(g.integers(len(tones)))]*g.uniform(.75, 1.2)
        f = g.random()
        y0 = -d/2+g.uniform(0, .018)
        A = [V(x, y0+.008, 0), V(x+w*.5, y0, 0), V(x+w, y0+.008, 0), V(x+w, y0+dd, 0), V(x, y0+dd, 0)]
        B = [p+Z*hh+V(t, 0, 0) for p in A]
        for i, j, k in ((0, 1, 1.), (1, 2, .92), (2, 3, .6), (4, 0, .7)):
            n = unit(np.cross(A[j]-A[i], Z))
            va, vb = S.v("hide", .1+.6*f), S.v("hide", .16+.6*f)
            craft._quad(m, S.mat, [A[i], A[j], B[j], B[i]], [(f, va), (f, vb), (f+hh/2, vb), (f+hh/2, va)], [c*k*.72, c*k*.72, c*k, c*k], [n]*4)
        craft._quad(m, S.mat, [B[0]-Z*.006, B[2]-Z*.006, B[3]-Z*.006, B[4]-Z*.006], [(f, S.v("bone", .2)), (f+.03, S.v("bone", .2)), (f+.03, S.v("bone", .7)), (f, S.v("bone", .7))], V(.80, .72, .56), [Z]*4)
        for z in (.18, .80):                                # the raised bands of its spine
            craft._quad(m, S.mat, [A[0]+V(t*z, -.002, hh*z), A[2]+V(t*z, -.002, hh*z), A[2]+V(t*z, -.002, hh*z+.012), A[0]+V(t*z, -.002, hh*z+.012)], [(f, S.v("hide", .3)), (f+.02, S.v("hide", .3)), (f+.02, S.v("hide", .32)), (f, S.v("hide", .32))], c*1.7, [V(0, -1, 0)]*4)
        x += w+.002
    for z in (h*.30, h*.58):
        craft.rope(m, [V(-l/2-.01, d/2-.02, z), V(-l/2-.012, -d/2-.012, z), V(l/2+.012, -d/2-.012, z), V(l/2+.01, d/2-.02, z)], .006, P.fibre, sides=3, tail=False)
    return m


def laid_books(P, l=.5, h=.27, d=.20, seed=0):
    """A shelf that is not in rows: books in two or three flat piles, no two square to each other, papers and a rolled chart on top. Fast to its shelf, as `old_books`."""
    m, g = Mesh(), np.random.default_rng(seed)
    x = -l/2
    while x < l/2-.14:
        w = min(g.uniform(.17, .25), l/2-x)
        z, top = .002, h*g.uniform(.62, .96)
        while z < top:
            t, c = g.uniform(.028, .055), V(*((.42, .13, .10), (.16, .24, .26), (.46, .32, .16), (.26, .20, .15), (.22, .28, .15), (.36, .30, .24))[int(g.integers(6))])*g.uniform(.7, 1.2)
            a, k, e = g.uniform(-.16, .16), w*g.uniform(.80, .98), d*g.uniform(.80, .98)
            o = V(x+w/2, g.uniform(-.012, .012), z+t/2)
            craft.member(m, o-spin(a+TAU/4)*e*.47, o+spin(a+TAU/4)*e*.47, k*.95, t*.80, P.skin, "bone", end="bone", arris=0, col=(.60, .51, .36))
            for q in (-1, 1):
                craft.member(m, o-spin(a+TAU/4)*e*.5+Z*q*t*.45, o+spin(a+TAU/4)*e*.5+Z*q*t*.45, k, .007, P.skin, "hide", end="hide", arris=0, col=tuple(c))
            craft.member(m, o-spin(a+TAU/4)*e*.503-spin(a)*k*.5, o-spin(a+TAU/4)*e*.503+spin(a)*k*.5, .008, t, P.skin, "hide", end="hide", arris=0, col=tuple(c*.8))
            z += t+.003
        if g.random() < .6 and z < h-.05:                   # a chart rolled up on the pile
            a = g.uniform(-.5, .5)
            cover.bundle(m, [V(x+w/2, 0, z+.022)-spin(a)*w*.48, V(x+w/2, 0, z+.022)+spin(a)*w*.48], .021, P.skin, tie=1, sides=7, row="bone", col=(.72, .60, .42), rope=0, pinch=1.)
        x += w+.012
    return m


def round_desk(P, seed=0, l=1.15, w=.55, h=.70, painted=True):
    """A reader's desk: a slope of thin boards on crossed poles, a rail to stop a book, a tray for pens. Its reader sits at -y."""
    m = Mesh()
    for x in (-l/2+.10, l/2-.10):
        _pole(m, P, (x, -w/2+.02, 0), (x, w/2-.04, h-.02), .028, seed)
        _pole(m, P, (x+.05, w/2-.02, 0), (x+.05, -w/2+.06, h-.10), .028, seed+1)
        craft.bind(m, V(x+.025, 0, h*.47), (1, 0, 0), .045, 3, P.fibre, .011)
    _pole(m, P, (-l/2+.05, 0, h*.47), (l/2-.02, 0, h*.47), .022, seed)
    a, b = V(0, -w/2, h-.08), V(0, w/2, h+.04)
    cover.boards(m, (-l/2, -w/2), (1, 0), (0, 1), l, w, h, P.wood, wide=.19, thick=.028, seed=seed, over=.01)
    craft.member(m, V(-l/2, -w/2+.012, h+.018), V(l/2, -w/2+.012, h+.018), .024, .036, P.wood, "beam1")
    m.solid((0, 0, h-.03), (l, w, .06))
    m.solid((0, 0, h*.45), (l*.9, .12, h*.85))
    del a, b
    return m, [dict(role="top", size=[l-.05, w-.07, .7], z=h)]


def curtain(P, w=2.2, h=2.1, seed=0, row=None, open_=.35):
    """A hanging across a long room, drawn part way back: hide, or dyed cloth if row is given. Along x, its rail at z = h."""
    m = Mesh()
    _pole(m, P, (-w/2-.1, 0, h+.04), (w/2+.1, 0, h+.04), .034, seed)
    a, b = V(-w/2, 0, h), V(w/2, 0, h)
    if row:
        from lived import DYES
        drape.curtain(m, a, b, h-.05, P.weave, col=DYES[row][0], folds=2.7, deep=.105, open_=open_, seed=seed, rings=P.fibre, band=DYES[row][1])
    else:
        drape.curtain(m, a, b, h-.05, P.skin, col=(.36, .22, .13), folds=3.4, deep=.085, open_=open_, seed=seed, row="hide", rings=P.fibre, hem=False)
    return m

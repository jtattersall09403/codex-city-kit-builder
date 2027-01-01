"""Metal of the Kothringi: rope of twisted wire, chimes, bells, bead strings, decks that hang, lamps, and doors that sound."""
import math

import numpy as np

from ko_base import BEAD, COPPER, IRON, METAL, NEW, OLD, STONE, TIMBER, Mesh, craft, cuboid, stones, turn  # noqa: F401
from lite import cover

LENGTHS = (.35, .55, .8, 1.15, 1.6, 2.2)            # a chime's six lengths
WIRE = craft.Stock(METAL, {"rope": COPPER.rows["plate"]}, 2.)


def span(a, b, sag=.0, n=10):
    """Points of a rope from a to b, its middle `sag` metres low."""
    a, b, t = np.asarray(a, float), np.asarray(b, float), np.linspace(0, 1, n+1)[:, None]
    return a+(b-a)*t-[0, 0, 1]*(4*sag*t*(1-t))


def wire(m, path, r=.02, col=(.86, .92, .84), sides=5, strands=False):
    """Metal rope along a path: bright-edged, green in its lay. strands: a second one wound round it, for a cable seen close."""
    P = np.asarray(path, float)
    craft.rope(m, P, r, WIRE, sides=sides, col=col, tail=False)
    if strands:
        d = np.gradient(P, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        s = np.arange(0, L[-1], r*5)
        Q = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
        T = np.stack([np.interp(s, L, d[:, i]) for i in range(3)], 1)
        x = np.cross(T, [0, .3, 1.])
        x /= np.linalg.norm(x, axis=1)[:, None]
        y = np.cross(T, x)
        w = s/(r*20)*math.tau
        craft.rope(m, Q+(x*np.cos(w)[:, None]+y*np.sin(w)[:, None])*r*.7, r*.62, WIRE, sides=4, col=(1., .98, .84), tail=False)


def hawser(m, path, r=.02, col=(.96, .88, .72), sides=6):
    """A rope of twisted fibre along a path, its lay to be seen: what carries the streets in the air."""
    craft.rope(m, np.asarray(path, float), r, OLD, sides=sides, col=col, tail=False)


def tie(m, at, axis, r, n=4, rope=.02):
    """Turns of wire round a post or a pillar where a cable is made fast."""
    at, f = np.asarray(at, float), np.asarray(axis, float)/np.linalg.norm(axis)
    x = np.cross(f, (.3, .1, 1.) if abs(f[2]) < .9 else (1., 0, 0))
    x /= np.linalg.norm(x)
    y = np.cross(f, x)
    A = np.linspace(0, n*math.tau, n*12+1)
    wire(m, [at+f*(a/math.tau-n/2)*rope*2.1+(x*math.cos(a)+y*math.sin(a))*(r+rope*.6) for a in A], rope)


def old(P, c=1., seed=0, size=.5):
    """The colour of copper left out for five hundred years: green where the wet lies, brown metal where the wind and hands have kept it, in runs down its length."""
    from ko_base import wave
    k = np.clip(.5+1.1*wave(np.asarray(P)*[1, 1, .55]+[seed*.73, 0, seed*.31], size, 5), 0, 1)[..., None]
    return np.clip((np.array([.58, 1., .88])*(1-k)+np.array([1.1, .90, .78])*k)*c, 0, 1)


def tube(m, at, L, r=.028, seed=0, sides=10, tip=0., chain=True, high=False, new=False):
    """One chime hanging from `at` by three links: a copper tube cut slant at its foot, hollow, drilled through its head; green at both ends, where the wet stands, and worn to brown metal between."""
    from ko_base import wave
    A, at = np.linspace(0, math.tau, sides+1), np.asarray(at, float)
    if high:                                                 # what hangs over five metres up: six sides, its dark mouth and a wire
        sides, A = 6, np.linspace(0, math.tau, 7)
        P = np.array([[(at[0]+r*math.cos(a), at[1]+r*math.sin(a), z) for a in A] for z in (at[2]-.10-L, at[2]-.10-L*.5, at[2]-.10)])
        v = np.linspace(COPPER.v("plate", .05), COPPER.v("plate", .8), 7)
        m.grid(METAL, P, np.stack(np.broadcast_arrays(np.array([0, L/4, L/2])[:, None]+seed*.37, v[None]), -1), np.array([(.50, .98, .84), (1.0, .88, .76), (.50, .98, .84)])[:, None]*np.ones((3, 7, 3)))
        m.poly(METAL, P[0, :-1][::-1], [(.1, v[0])]*6, .08)
        wire(m, [at, at-[0, 0, .10]], .006, sides=3)
        return
    g = np.random.default_rng(int(abs(seed)*131)+7)
    top, bot, turn_ = at-[0, 0, .10], at-[0, 0, .10+L]+[tip*L, 0, 0], g.uniform(0, 6.3)
    slant = np.cos(A-turn_)*r*1.15
    ring = lambda c, q, cut: np.stack([c[0]+q*np.cos(A), c[1]+q*np.sin(A), c[2]+cut], -1)
    T = (0, .10, .24, .42, .60, .78, .93, 1.)
    P = np.stack([ring(bot+(top-bot)*k, r*(1+.04*(k in (0, 1.))-.035*g.random()*(0 < k < 1)), slant*max(0., 1-k*4)) for k in T])
    v0, v1 = COPPER.v("plate", .05), COPPER.v("plate", .95)
    U = np.stack([np.stack([np.full(sides+1, u*L/2+seed*.37), v0+(v1-v0)*((np.arange(sides+1)/sides*.6+seed*.21) % 1)], -1) for u in T])
    t = np.array(T)[:, None]
    k = np.clip(1.2*np.exp(-((t-.52-.10*math.sin(seed))/.36)**2)+.55*wave(P*[1, 1, .6]+[seed*.73, 0, seed*.31], .30, 5), 0, 1)[..., None]
    C = np.clip((np.array([.56, .96, .82])*(1-k)+np.array([1.15, .93, .80])*k)*(.84+.16*((seed*37) % 7)/6), 0, 1)
    if new: C = np.array([1.2, .86, .62])*(.72+.28*k)*np.ones_like(C)          # cast this year: copper still
    m.grid(METAL, P, U, C)
    I = np.stack([ring(bot+[0, 0, .07], r*.80, 0*A), ring(bot, r*.84, slant)])                 # its inside, as far as an eye can look up it, and the cut edge of the metal
    one = np.ones((2, sides+1, 3))
    m.grid(METAL, I, U[:2], one*np.array([.10, .42])[:, None, None]*np.array([1., .95, .85]))
    m.poly(METAL, I[0, :-1][::-1], [(.1, v0)]*sides, .04)
    m.grid(METAL, np.stack([I[1], P[0]]), U[:2], one*np.array([1., .86, .60]))
    m.grid(METAL, np.stack([P[-1], ring(top, r*.78, 0*A)]), U[:2], one*np.array([.95, .9, .7]))
    m.poly(METAL, ring(top, r*.78, 0*A)[:-1]-[0, 0, .004], [(.1, v0)]*sides, .08)
    wire(m, [top+[-r*1.05, 0, -.022], top+[-r*.5, 0, .012], top+[0, 0, .024], top+[r*.5, 0, .012], top+[r*1.05, 0, -.022]], .0055, sides=3)
    if chain:
        craft.chain(m, [at+[0, 0, .004], top+[0, 0, .018]], IRON, "bar", .052, .0062)
    else:
        wire(m, [at, top+[0, 0, .02]], .006, sides=3)


def cluster(n=5, L=1.1, r=.17, seed=0, high=False):
    """A ring of chimes on one hook, with a stone clapper and its wind-tail."""
    m, g = Mesh(), np.random.default_rng(seed)
    v = COPPER.v("strap", .5)
    A = np.linspace(0, math.tau, 11)
    ring = np.array([(r*math.cos(a), r*math.sin(a), -.34) for a in A])
    craft.rope(m, ring, .014, WIRE, sides=4, tail=False)
    for a in (0, math.tau/3, 2*math.tau/3):
        m.beam(METAL, (0, 0, .03), (r*math.cos(a), r*math.sin(a), -.34), .010, .010, .8, (v, v+.01))
    for i in range(n):
        a = i*math.tau/n+.3
        tube(m, (r*math.cos(a), r*math.sin(a), -.34), L*(.62+.38*i/max(n-1, 1))*g.uniform(.94, 1.05), .030+.008*g.random(), seed*5+i, tip=g.uniform(-.02, .02), high=high)
    m.beam(METAL, (0, 0, .03), (0, 0, -.34-L*.55), .008, .008, .7, (v, v+.01))
    stones(m, [cuboid((0, 0, -.40-L*.55), (.09, .09, .10), .4)], STONE, .8, .025, .004)
    return m


def belltree(r=.16, L=.62, n=7, seed=0, new=False):
    """Small bells on knotted cords under a ring of wire, three to a cord and no two cords of one length: what a household hangs under its roof. Hung at the origin."""
    m, g = Mesh(), np.random.default_rng(seed); A = np.linspace(0, math.tau, 13)
    wire(m, [(r*math.cos(a), r*math.sin(a), -.26) for a in A], .010, sides=4)
    for a in (0, 2.09, 4.19): craft.rope(m, [(0, 0, 0), (r*math.cos(a), r*math.sin(a), -.26)], .005, OLD, sides=3, tail=False)
    for i in range(n):
        a, k = i*math.tau/n, L*g.uniform(.55, 1.); x, y = r*math.cos(a), r*math.sin(a)
        craft.rope(m, [(x, y, -.25), (x+.004, y, -.26-k*.5), (x, y, -.26-k)], .0045, OLD, sides=3, tail=False)
        for t in (.42, .72, 1.):
            z = -.26-k*t+g.uniform(-.02, .02); m.add(bell(g.uniform(.030, .046), seed=i, clapper=False, new=new), (x+.022*(-1)**i*(t < 1), y, z))
            craft.rope(m, [(x, y, z+.016), (x, y, z+.030)], .009, OLD, sides=4, tail=False)
    return m


def rail(w, L=(.45, 1.3), n=None, seed=0, wood=True, beads=False, new=False):
    """A row of chimes under a bar, long to short, like the pipes of an organ. The bar is z = 0 and runs along x."""
    m, g = Mesh(), np.random.default_rng(seed)
    n = n or max(4, round(w/.12))
    craft.member(m, (-w/2, 0, .03), (w/2, 0, .03), .09, .10, TIMBER if wood else IRON, "beam0" if wood else "bar", arris=.008)
    for i in range(n):
        x = -w/2+w*(i+.5)/n
        l = L[1]+(L[0]-L[1])*i/max(n-1, 1)
        tube(m, (x, 0, 0), l, .030+.006*min(1, l), seed*7+i, tip=g.uniform(-.012, .012), new=new)
        if beads and i < n-1:                                # a string of stone and glass between each two, knotted, no two of one length
            string(m, (x+w/n/2, 0, -.01), (x+w/n/2+g.uniform(-.01, .01), 0, -.01-l*g.uniform(.55, .95)), 0, .066, seed*5+i, (.012, .022), .003, dull=True)
    return m


def frame(w=1.6, h=2., seed=0, new=False):
    """A standing frame of chimes to be played: two bent posts on stone feet, a carved beam, eleven tubes, a mallet's hook."""
    m = Mesh()
    for s in (-1, 1):
        stones(m, [cuboid((s*w*.5, 0, 0), (.34, .66, .18), 0, top=.9)], STONE, .9, .03, .008)
        P = [np.array([s*(w*.5-.03*math.sin(t*3)), 0, .14+(h-.14)*t]) for t in np.linspace(0, 1, 5)]
        for a, b in zip(P, P[1:]):
            craft.member(m, a, b, .10, .12, TIMBER, "beam0", arris=.012)
    craft.member(m, (-w*.62, 0, h), (w*.62, 0, h), .14, .18, TIMBER, "beam1", arris=.014)
    for s in (-1, 1):
        craft.hoop(m, (s*w*.5, 0, h), (1, 0, 0), .15, .19, .06, COPPER, "strap")
    m.add(rail(w*.86, (.5, h*.68), 11, seed, False, new=new), (0, 0, h-.17))
    m.solid((0, 0, h/2), (w*1.1, .3, h))
    return m


def string(m, a, b, sag=.12, gap=.11, seed=0, r=(.018, .034), wr=.007, dull=False):
    """Glass beads on a wire from a to b."""
    from ko_stone import bead
    g = np.random.default_rng(seed)
    P = span(a, b, sag, 8)
    wire(m, P, wr, sides=3)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.arange(gap/2, L[-1], gap)
    s = s+g.uniform(-.3, .3, len(s))*gap
    Q = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
    if dull:                                                 # of stone and fired clay, with a glass one here and there
        k = g.random(len(s)) < .8
        for q, r_ in zip(Q[k], g.uniform(*r, int(k.sum()))):
            t = g.uniform(.5, 1.)
            m.lathe(STONE, tuple(q-[0, 0, r_]), [(0, 0), (r_*.8, r_*.45), (r_, r_), (r_*.75, r_*1.6), (0, r_*2)], 6, (t*.9, t*.70, t*.52) if g.random() < .6 else (t*.55, t*.72, t*.64))
        Q = Q[~k]
        if not len(Q): return
    bead(m, Q, g.uniform(*r, len(Q)), g.choice(4, len(Q), p=(.34, .28, .24, .14)))


def curtain(w, h, n=None, seed=0, torn=0.):
    """A curtain of bead strings hung from a wire along x, the wire at z = 0. torn: the share of strings that have lost their lower half."""
    m, g = Mesh(), np.random.default_rng(seed)
    n = n or max(3, round(w/.16))
    craft.member(m, (-w/2-.12, 0, .035), (w/2+.12, 0, .035), .05, .05, TIMBER, "beam0", arris=.008)
    wire(m, [(-w/2, 0, .005), (0, 0, -.01), (w/2, 0, .005)], .014)
    for i in range(n):
        x = -w/2+w*(i+.5)/n
        k = h*g.uniform(.86, 1.)*(g.uniform(.25, .6) if g.random() < torn else 1.)
        string(m, (x, 0, -.02), (x+g.uniform(-.03, .03), 0, -k), 0., .060, seed*31+i, (.010, .019), .004, dull=True)
    return m


def deck(L, w, sag=.25, seed=0, rails=True, gone=(), hung=0.):
    """A deck of planks along x hung on two metal ropes, with rope rails and chimes at nothing: the Kothringi's street in the air. gone: planks that are missing. hung: metres the two great cables rise at its ends, which carry it by droppers."""
    m, g = Mesh(), np.random.default_rng(seed)
    z = lambda x: -4*sag*(x/L+.5)*(.5-x/L)
    n = round(L/.27)
    for i in range(n):
        if i in gone:
            continue
        x = -L/2+L*(i+.5)/n
        t = (z(x+.1)-z(x-.1))/.2
        y0, y1 = -w/2-g.uniform(.02, .12), w/2+g.uniform(.02, .12)
        craft.member(m, (x, y0, z(x)-.03), (x, y1, z(x)-.03), L/n-.02, .055, TIMBER, f"board{int(g.integers(4))}", up=(-t, 0, 1), col=g.uniform(.74, 1.), seed=i, arris=.006)
    X = np.linspace(-L/2, L/2, 9)
    for y in (-w/2+.12, w/2-.12):
        hawser(m, [(x, y, z(x)-.09) for x in X], .036)
    if rails:
        for y in (-w/2-.02, w/2+.02):
            hawser(m, [(x, y, z(x)+.95-.10*math.sin((x/L+.5)*math.pi*3)**2) for x in np.linspace(-L/2, L/2, 13)], .022, sides=5)
            hawser(m, [(x, y, z(x)+.50) for x in X], .014, sides=4)
            for x in np.linspace(-L/2, L/2, max(3, round(L/1.5)+1)):
                hawser(m, [(x, y*.97, z(x)-.09), (x, y, z(x)+.95)], .015, sides=4)
    if hung:
        c = lambda x: z(x)+1.05+hung*(2*x/L)**2
        for y in (-w/2-.10, w/2+.10):
            hawser(m, [(x, y, c(x)) for x in np.linspace(-L/2, L/2, 25)], .050, sides=8)
            for x in np.linspace(-L/2, L/2, max(3, round(L/1.1)+1))[1:-1]:
                hawser(m, [(x, y, c(x)), (x, y*.97, z(x)-.10)], .017, sides=4); tie(m, (x, y, c(x)), (1, 0, 0), .052, 3, .011)
    k = max(2, round(L/1.6))
    for a, b in zip(np.linspace(-L/2, L/2, k+1), np.linspace(-L/2, L/2, k+1)[1:]):
        m.hull([(x, y, z(x)+o) for x in (a, b) for y in (-w/2, w/2) for o in (-.12, 0.)])
        if rails:
            for y in (-w/2, w/2):
                m.hull([(x, y+q, z(x)+o) for x in (a, b) for q in (-.02, .02) for o in (.0, .95)])
    return m


def bell(r=.8, h=None, seed=0, clapper=True, new=False):
    """A cast bell, its crown at z = 0: waisted, banded and green. r is its mouth's radius, from a hand to a house."""
    m = Mesh()
    h = h or r*1.75
    prof = [(1., 0), (1.0, .025), (.95, .06), (.86, .12), (.77, .19), (.69, .29), (.64, .42), (.605, .58), (.575, .72), (.53, .84), (.44, .925), (.30, .97), (.15, .992), (.0, 1.)]
    small = r < .2                                           # one for a hand or a shelf: half the sides, one band, one loop
    if small: prof = [prof[i] for i in (0, 1, 3, 5, 7, 9, 10, 11, 13)]
    k_ = 12 if small else 24
    A = np.linspace(0, math.tau, k_+1)
    v0, v1 = COPPER.v("plate", .02), COPPER.v("plate", .98)
    P = np.array([[(q*r*math.cos(a), q*r*math.sin(a), -h+h*z) for a in A] for q, z in prof])
    U = np.array([[(i/k_*math.tau*r/2, v0+(v1-v0)*z) for i in range(k_+1)] for _, z in prof])
    C = old(P, 1., seed+3, .8*r)*.94 if not new else np.array([1.22, .88, .60])*(.66+.34*np.clip(1.2*old(P, 1., seed+3, .8*r)[..., :1]-.2, 0, 1))*np.ones(3)
    m.grid(METAL, P, U, C)
    I = P[:-1]*[.90, .90, 1]+[0, 0, .02]
    m.grid(METAL, I, U[:-1], .30, back=True)
    m.grid(METAL, np.stack([I[0], P[0]]), np.stack([U[0], U[0]+[0, .02]]), .9)
    for z, k in ((.13, .845), (.62, .60), (.70, .585))[:1 if small else 3]:
        craft.rope(m, [(k*r*math.cos(a), k*r*math.sin(a), -h+h*z) for a in A], .024*r, WIRE, sides=3 if small else 4, col=(1., .98, .84), tail=False)
    for i in range(1 if small else 4):                      # the crown's loops
        a = i*math.pi/2+.4
        Q = [np.array([.17*r*math.cos(a)*math.sin(t), .17*r*math.sin(a)*math.sin(t), -.03+.24*r*(1-math.cos(t))/2*1.2]) for t in np.linspace(0.6, math.pi, 5)]
        craft.rope(m, Q, .035*r*(1.5 if small else 1), WIRE, sides=3 if small else 5, tail=False)
    if clapper:
        m.beam(METAL, (0, 0, .02), (0, 0, -.90*h), .03*r, .03*r, .5, (v0, v0+.02))
        m.lathe(STONE, (0, 0, -.99*h), [(0, 0), (.10*r, .03*r), (.13*r, .11*r), (.08*r, .2*r), (0, .24*r)], 8, .7)
    m.hull([p for p in P[::3, ::3].reshape(-1, 3)])
    return m


def wave_(P, r):
    from ko_base import wave
    return wave(P, r)


def lamp(seed=0, drop=.7):
    """A shallow copper bowl on three wires from one ring: the flame's bed is at (0, 0, -drop+.05), .16 wide. Gives (mesh, fire row at the origin)."""
    m = Mesh()
    m.lathe(METAL, (0, 0, -drop), [(.0, 0), (.11, .01), (.19, .06), (.205, .092), (.222, .098), (.222, .108), (.21, .10)], 20, .95)
    m.lathe(METAL, (0, 0, -drop+.012), [(.0, 0), (.10, .01), (.18, .055), (.205, .09)], 20, .45)
    P, U, C, N = m.parts[METAL][-1]
    m.parts[METAL][-1] = (P[:, ::-1], U[:, ::-1], C[:, ::-1], -N[:, ::-1])
    for a in (0, 2.09, 4.19):
        craft.chain(m, [(.205*math.cos(a), .205*math.sin(a), -drop+.095), (.025*math.cos(a), .025*math.sin(a), -.05)], IRON, "bar", .052, .0055)
        stones(m, [cuboid((.205*math.cos(a), .205*math.sin(a), -drop+.075), (.03, .03, .03), a)], IRON.mat, .9, .008, .001)
    wire(m, [(.032*math.cos(a), .032*math.sin(a), -.055) for a in np.linspace(0, math.tau, 9)], .008, sides=4)
    wire(m, [(0, 0, 0), (0, 0, -.055)], .010, sides=4)
    return m, dict(kind="lamp", at=[0, 0, -drop+.05], width=.12)


def targe(m, at, n, r=.42, seed=0):
    """A round bronze shield hung on a wall at `at`, its face toward n: a boss, two raised rings, a rolled rim and rivets between."""
    n = np.asarray(n, float)/np.linalg.norm(n); x = np.cross((0, 0, 1), n); x /= np.linalg.norm(x); y = np.cross(n, x); at = np.asarray(at, float)
    prof = ((1., .0), (1.02, .030), (.985, .052), (.93, .040), (.90, .034), (.72, .062), (.70, .084), (.655, .088), (.63, .070), (.40, .092), (.38, .115), (.335, .118), (.31, .098), (.22, .104), (.19, .150), (.10, .186), (.0, .196))
    A = np.linspace(0, math.tau, 29)
    P = np.array([at+n*h*r/.42+(x*np.cos(A)[:, None]+y*np.sin(A)[:, None])*q*r for q, h in prof])
    v = np.linspace(COPPER.v("plate", .03), COPPER.v("plate", .97), len(prof))
    low = np.array([.45, .8, 1.15, .8, .62, .70, .95, 1.2, .60, .72, .95, 1.2, .58, .62, .95, 1.15, 1.2])[:, None, None]
    m.grid(METAL, P, np.stack(np.broadcast_arrays(A[None]/math.tau*2*r*3, v[:, None]), -1), low*np.array([1.0, .84, .60])*(.82+.18*np.sin(A*3+seed))[None, :, None])
    for q, k, e in ((.815, 20, .017), (.515, 12, .015)):
        for a in np.arange(k)*math.tau/k:
            c = at+n*(.046 if q > .6 else .078)*r/.42+(x*math.cos(a)+y*math.sin(a))*q*r
            m.poly(METAL, [c+n*.006+(x*math.cos(b)+y*math.sin(b))*e for b in np.linspace(0, math.tau, 7)[:-1]], [(.1, v[3])]*6, (1.25, 1.02, .70))


def gate(w=1.7, h=2.5, seed=0, chimes=True):
    """A leaf of wrought copper bars with chimes hung between them: the Kothringi's door of chimes, or the gate of a tomb. Its foot is z = 0, middle x = 0."""
    from ko_base import arch
    m, o = Mesh(), arch(0, 0, w, h, 8)
    pts = np.column_stack((o[:, 0], 0*o[:, 0], o[:, 1]))
    pts = np.concatenate([pts[1:], pts[:2]])
    for a, b in zip(pts, pts[1:]):
        craft.member(m, a, b, .05, .07, COPPER, "bar", up=(0, 1, 0), arris=.008)
    n = 5
    for i in range(1, n+1):
        x = -w/2+w*i/(n+1)
        z = h-w/2+math.sqrt(max(0, (w/2)**2-x*x))
        craft.member(m, (x, 0, 0), (x, 0, z), .035, .035, COPPER, "bar", arris=0)
    for z in (.18, h*.36, h-w/2):
        craft.member(m, (-w/2, 0, z), (w/2, 0, z), .04, .055, COPPER, "bar", arris=.006)
    A = np.linspace(0, math.tau*1.4, 16)           # the sign, wrought in the middle
    for k in range(3):
        q = k*math.tau/3+.5
        c = np.array([.17*math.cos(q), .17*math.sin(q)])
        craft.rope(m, [(c[0]+(.03+.010*a*1.6)*math.cos(a+q), -.03, h*.60+c[1]+(.03+.010*a*1.6)*math.sin(a+q)) for a in A], .013, WIRE, sides=4, tail=False)
    if chimes:
        for i in range(n+1):
            tube(m, (-w/2+w*(i+.5)/(n+1), -.05, h*.36-.02), h*.36*(.45+.35*((i*7) % 5)/4), .022, i)
    m.solid((0, 0, h/2), (w, .10, h))
    return m

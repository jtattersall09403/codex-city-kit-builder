"""What hangs and lies about in the rooms of the Kothringi and the Chime-Keepers and is fixed there: herbs on a bar, coils of wire on pegs, a drawn curtain,
washing on a line, candles run down a ledge, daylight behind a window. What a player takes is held and never made here.

Tried first: the held herb bunches and rails hang from a straight ceiling or a straight wall; a round room under a dome has neither."""
import math

import numpy as np

from ko_base import CLAY, CLOTH, COPPER, DAY, IRON, LAMP, LEAF, NEW, OLD, REED, STONE, TIMBER, Mesh, cord, craft, tone, wave  # noqa: F401
from ko_paint import CLOTH_LOOK, GREEN
import ko_metal as T
from lite import cover, wares
from sheets import leaf

D = math.pi/180
CELL = leaf.cells(GREEN)


def bunch(m, at, L=.45, w=.26, seed=0, dry=.5):
    """A bunch of herbs hung by its stalks from `at`, tied with cord: six leaves of the green sheet about one middle, browner the drier."""
    g, at = np.random.default_rng(seed), np.asarray(at, float)
    u0, v0, u1, v1 = CELL[("fern", "fern", "ivy")[seed % 3]]
    c = np.array([1., 1., 1.])*(1-dry)+np.array([1.15, .82, .50])*dry
    for i in range(4):
        a = i*math.pi/4+g.uniform(-.2, .2)
        d, n = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        k = L*g.uniform(.8, 1.05)
        P = np.array([[at+d*(x*w*(.25+.75*t)*(1-.25*t*t))+n*.05*math.sin(t*3+i)-[0, 0, k*t] for x in (-.5, .5)] for t in (0, .5, 1.)])
        V = np.array([[(u0+(u1-u0)*(x+.5), 1-(v1+(v0-v1)*t)) for x in (-.5, .5)] for t in (0, .5, 1.)])
        m.grid(LEAF, P, V, np.clip(np.stack([c*q for q in (.62, .86, .98)])[:, None].repeat(2, 1)*g.uniform(.8, 1.), 0, 1))
    craft.bind(m, at-[0, 0, .06], (0, 0, 1), .028, 3, OLD, .008)
    craft.rope(m, [at+[0, 0, .07], at-[0, 0, .05]], .006, OLD, sides=3, tail=False)


def herbs(w=1.4, n=5, seed=0, L=.42, up=.35):
    """A bar of bunches: the bar lies along x at z = 0 and hangs by two cords from `up` over it: give the height of the roof there."""
    m, g = Mesh(), np.random.default_rng(seed)
    craft.member(m, (-w/2, 0, 0), (w/2, 0, 0), .035, .035, TIMBER, "beam0", arris=.006)
    for s in (-1, 1):
        craft.rope(m, [(s*w*.42, 0, up), (s*w*.42, 0, -.02)], .008, NEW, sides=4, tail=False)
    for i in range(n):
        bunch(m, (-w/2+w*(i+.5)/n+g.uniform(-.03, .03), 0, -.05), L*g.uniform(.75, 1.1), .24, seed*7+i, g.uniform(.55, 1.))
    return m


def coil(m, at, r=.2, turns=4, wire=True, seed=0, lie=False):
    """A coil of rope or of metal wire, hung on a peg at `at` with its back to y = 0, or lying flat."""
    g, at = np.random.default_rng(seed), np.asarray(at, float)
    P = []
    for i in range(turns*12+1):
        a = i*math.tau/12
        q, o = r*(1+.05*math.sin(i*.7+seed)), .016*(i/12-turns/2)*1.3
        P.append(at+([q*math.cos(a), q*math.sin(a), .02+.5*abs(o)+.012*math.sin(i)] if lie else [q*math.sin(a)*.9, -.05+o, -r*.94+q*math.cos(a)*1.06]))
    if wire:
        T.wire(m, P, .014, sides=4)
    else:
        craft.rope(m, P, .017, NEW if seed % 2 else OLD, sides=5, tail=False)
    for a in (.6, 3.4):
        c = at+([r*math.cos(a), r*math.sin(a), .03] if lie else [r*math.sin(a)*.9, -.05, -r*.94+r*math.cos(a)*1.06])
        cord(m, c, (-math.sin(a), math.cos(a), 0) if lie else (math.cos(a), 0, -math.sin(a)), .05, .05, 3, .008)


def pegs(w=1.5, n=5, seed=0, wire=.6, z=0.):
    """A board of pegs on a wall (y = 0, its middle at z) with coils of rope and wire on it."""
    m, g = Mesh(), np.random.default_rng(seed)
    craft.member(m, (-w/2, -.03, z), (w/2, -.03, z), .05, .13, TIMBER, "beam1", up=(0, 0, 1), arris=.008)
    for i in range(n):
        x = -w/2+w*(i+.5)/n
        craft.member(m, (x, -.05, z), (x, -.17, z+.04), .026, .026, TIMBER, "beam0", arris=.003)
        if g.random() < .9:
            coil(m, (x, -.05, z+.01), g.uniform(.13, .20), int(g.integers(3, 6)), g.random() < wire, seed*3+i)
    return m


def drape(w=1.3, h=1.9, colour="red", seed=0, folds=7, drawn=.72):
    """A curtain drawn along a rail (x, z = 0) to `drawn` of its width: cloth in deep folds, tied back by a cord. Hides a bed in an alcove or a store."""
    m, st = Mesh(), wares.dyes(CLOTH_LOOK, CLOTH)
    craft.member(m, (-w/2-.12, 0, .03), (w/2+.12, 0, .03), .045, .045, TIMBER, "beam0", arris=.008)
    S, Q = np.linspace(0, 1, folds*4+1), np.linspace(0, 1, 7)
    waist = 1-.38*np.exp(-((Q-.62)/.20)**2)
    P = np.array([[(-w/2+w*drawn*(s*k+(1-k)*.15), (.075*math.sin(s*folds*math.tau+seed)*(.55+.45*t)+.02*math.sin(s*9+t*5))*(1-.4*(1-k)), -h*t+.015*math.sin(s*folds*math.tau)) for s in S] for t, k in zip(Q, waist)])
    U = np.stack(np.broadcast_arrays(S*w*1.5/st.metres, np.asarray(st.v(colour, .04+.50*Q))[:, None]), -1)
    C = np.clip((.70+.30*np.cos(S*folds*math.tau+seed-.4))[None]*np.linspace(1., .85, 7)[:, None], 0, 1)[..., None]*np.ones(3)
    m.grid(st.mat, P, U, C)
    for i in range(folds+1):
        x = -w/2+w*drawn*i/folds
        craft.rope(m, [(x, 0, .06), (x, .03, .02), (x, 0, -.03)], .008, COPPER if False else NEW, sides=3, tail=False)
    z = -h*.62
    craft.rope(m, [(-w/2+w*drawn*(q*.62+.05), -.10*math.sin(q*math.pi)-.02, z+.02*math.sin(q*5)) for q in np.linspace(0, 1, 7)], .014, NEW, sides=5, col=(.8, .62, .3), tail=False)
    return m


def cushions(m, line, seed=0, colours=("red", "blue", "yellow")):
    """Cushions laid along points (x, y, z, yaw), each .5 wide, sat flat."""
    st = wares.dyes(CLOTH_LOOK, CLOTH)
    for i, (x, y, z, a) in enumerate(line):
        c, s = math.cos(a), math.sin(a)
        A, B = np.linspace(-1, 1, 7), np.linspace(-1, 1, 5)
        U, V = np.meshgrid(A, B)
        up = .10*(1-np.abs(U)**3)*(1-np.abs(V)**3)
        for k, back in ((1, False), (-.25, True)):
            X, Y = U*.27*(1-.06*V*V), V*.17*(1-.08*U*U)
            P = np.stack([x+c*X-s*Y, y+s*X+c*Y, z+.045+up*k], -1)
            m.grid(st.mat, P, np.stack([(U*.27+i*.37)/st.metres, np.asarray(st.v(colours[(i+seed) % len(colours)], .10+.38*(V+1)/2))], -1), .92-.3*back, back=back)


def washing(a, b, sag=.25, n=5, seed=0, colours=("red", "blue", "yellow", "hide")):
    """Dyed cloths hung to dry over a cord from a to b."""
    m, g, st = Mesh(), np.random.default_rng(seed), wares.dyes(CLOTH_LOOK, CLOTH)
    L = T.span(a, b, sag, 24)
    craft.rope(m, L, .012, NEW, sides=4, tail=False)
    run = np.linspace(0, 1, 25)
    for i in range(n):
        t0 = .06+.88*i/n
        t1 = t0+.88/n*g.uniform(.55, .85)
        S = np.linspace(t0, t1, 8)
        top = np.stack([np.interp(S, run, L[:, k]) for k in range(3)], 1)
        d = top[-1]-top[0]
        o = np.array([-d[1], d[0], 0])/max(np.linalg.norm(d[:2]), 1e-6)
        h = g.uniform(.7, 1.25)
        P = np.array([[top[j]+o*(.05*math.sin(j*1.7+i+q*3)*q)-[0, 0, h*q*(1+.04*math.sin(j*2.1+i))] for j in range(8)] for q in (0, .3, .65, 1)])
        c = colours[int(g.integers(len(colours)))]
        m.grid(st.mat, P, np.stack(np.broadcast_arrays((np.arange(8)*.16+i*.4)[None]/st.metres, np.asarray(st.v(c, .04+.9*np.array([0, .3, .65, 1])))[:, None]), -1), np.clip(.78+.2*np.sin(np.arange(8)*1.7+i), 0, 1)[None, :, None]*np.ones((4, 8, 3)))
    return m


def day(m, f, w, h, s=0., z=0., mat=DAY):
    """What is seen through a window from inside: the light of the trees, on a sheet that gives light. f(s, z) -> points of the opening's far end, looking in."""
    P = [np.asarray(f(np.array(s+u*w/2), np.array(z+v*h)), float).reshape(3) for u, v in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
    uv = [(.1, .1), (.9, .1), (.9, .9), (.1, .9)]
    m.quad(mat, *P, uv, 1.)
    m.quad(mat, *P[::-1], uv[::-1], 1.)


def hung(m, q, at, top, a=0.):
    """q hung at a place by a wire that goes up to `top`, with the turns that hold it to the pole there."""
    m.add(q, at, a)
    T.wire(m, [(at[0], at[1], at[2]), (at[0], at[1], top)], .009, sides=4)
    T.tie(m, (at[0], at[1], top-.02), (1, .3, 0), .05, 2, .010)


def lattice(m, f, w, h, s, z, n=2):
    """Two or three thin bars before a window, let into its stone. f as for `day`, at the plane where they stand."""
    for i in range(n):
        u = (i+1)/(n+1)-.5
        a, b = (np.asarray(f(np.array(s+u*w), np.array(z+v*h)), float).reshape(3) for v in (0, 1.))
        craft.member(m, a, b, .024, .024, IRON, "bar", arris=0)
    a, b = (np.asarray(f(np.array(s+u*w), np.array(z+.52*h)), float).reshape(3) for u in (-.5, .5))
    craft.member(m, a, b, .022, .022, IRON, "bar", arris=0)


def shutter(m, at, yaw, w=.5, h=.7, seed=0):
    """A small plank shutter stood open beside a window: its hinge at `at` (the opening's foot on one side), swung out by `yaw`."""
    c, s = math.cos(yaw), math.sin(yaw)
    for i in range(3):
        a, b = w*i/3+.006, w*(i+1)/3-.006
        x = (a+b)/2
        craft.member(m, (at[0]+c*x, at[1]+s*x, at[2]), (at[0]+c*x, at[1]+s*x, at[2]+h), b-a, .03, TIMBER, f"board{(i+seed) % 4}", up=(-s, c, 0), arris=.004)
    for z in (.18, .78):
        craft.member(m, (at[0]+c*.02-s*.025, at[1]+s*.02+c*.025, at[2]+h*z), (at[0]+c*(w-.02)-s*.025, at[1]+s*(w-.02)+c*.025, at[2]+h*z), .06, .02, TIMBER, "beam1", up=(0, 0, 1), arris=.003)


def basket_house(r=1.5, h=2.1, seed=0):
    """A round house of reed hung like an upturned basket: its top ring at z = 0 on three wires, a lit window, a mat door, a floor of poles. Kothringi wire above, all else the Chime-Keepers'."""
    import ko_stone as K
    from lite import works  # noqa: F401
    m = Mesh()
    k = 9
    q = lambda z: r*(1-.10*((z+h*.45)/(h*.55))**2)
    A = np.linspace(0, math.tau, k+1)
    for i in range(k):
        a, b = A[i], A[i+1]
        p, o = (r*.98*math.cos(a), r*.98*math.sin(a)), (r*.98*math.cos(b), r*.98*math.sin(b))
        if i == 6:                                                # the lit window: a mat half let down over a warm light
            cover.wattle(m, p, o, -h, -h*.58, NEW, TIMBER, gap=.3, seed=i+seed)
            P = [np.array([*p, -h*.58]), np.array([*o, -h*.58]), np.array([*o, -h*.22]), np.array([*p, -h*.22])]
            m.quad(LAMP, *[v*[1.005, 1.005, 1] for v in P], [(.1, .1), (.9, .1), (.9, .9), (.1, .9)], 1.)
            cover.mat_over(m, [P[3]*[1.04, 1.04, 1], P[2]*[1.04, 1.04, 1], P[2]*[1.22, 1.22, 1]-[0, 0, .34], P[3]*[1.22, 1.22, 1]-[0, 0, .34]], NEW, out=(math.cos((a+b)/2), math.sin((a+b)/2), .5), fringe=.08)
        else:
            cover.reed_wall(m, p, o, -h, h, NEW, seed=i+seed)
        craft.member(m, (*p, -h-.12), (*p, .06), .07, .07, TIMBER, "beam0", arris=.012)
    for z, w in ((-h, .10), (-h*.5, .06), (.0, .09)):
        for a, b in zip(A, A[1:]):
            craft.member(m, (r*math.cos(a), r*math.sin(a), z), (r*math.cos(b), r*math.sin(b), z), w, w, TIMBER, "beam1", arris=.012)
    cover.mat_over(m, [(r*.92*math.cos(a), r*.92*math.sin(a), -h+.02) for a in A[:-1]][::-1], NEW, out=(0, 0, -1), fringe=0)
    m.add(K.mend(r+.45, -.06, r*.72, seed))
    for i in range(3):
        a = i*math.tau/3+.5
        T.wire(m, [(r*math.cos(a), r*math.sin(a), .0), (r*.9*math.cos(a), r*.9*math.sin(a), r*.55), (.10*math.cos(a), .10*math.sin(a), r*1.9)], .022)
    T.tie(m, (0, 0, r*1.9-.04), (0, 0, 1), .10, 5, .022)
    T.wire(m, [(0, 0, r*1.9-.1), (0, 0, r*1.9+.45)], .035)
    for i in range(5):
        a = i*math.tau/5+.2
        T.tube(m, (r*.7*math.cos(a), r*.7*math.sin(a), -h-.04), .3+.1*(i % 3), .022, i+seed)
    m.hull([(r*math.cos(a), r*math.sin(a), z) for a in A[:-1] for z in (-h-.1, .1)])
    return m


def wax(m, at, n=5, seed=0, spread=.22):
    """Candle stubs burnt down on a ledge, the wax run together at their feet. Gives where each flame stands; the candles themselves are held things' work only where a player takes them."""
    g, out = np.random.default_rng(seed), []
    for i in range(n):
        x, y = g.normal(0, spread, 2)*[1, .4]
        h, r = g.uniform(.03, .13), g.uniform(.018, .030)
        p = np.asarray(at, float)+[x, y, 0]
        m.lathe(CLAY, p, [(r*2.1, 0), (r*1.3, .012), (r, .02), (r*.95, h), (r*.4, h-.006)], 7, .95)
        out.append(p+[0, 0, h+.004])
    return out

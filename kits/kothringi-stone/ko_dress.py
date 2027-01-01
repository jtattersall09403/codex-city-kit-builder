"""What hangs and lies about in the rooms of the Kothringi and the Chime-Keepers and is fixed there: herbs on a bar, coils of wire on pegs, a drawn curtain,
washing on a line, candles run down a ledge, daylight behind a window. What a player takes is held and never made here.

Tried first: the held herb bunches and rails hang from a straight ceiling or a straight wall; a round room under a dome has neither."""
import math

import numpy as np

from ko_base import CLAY, COPPER, DAY, DYE, HUNG, IRON, LAMP, LEAF, NEW, OLD, REED, STONE, TIMBER, WOOL, Mesh, chips, cord, craft, cuboid, stones, tone, wave  # noqa: F401
from ko_paint import GREEN
import ko_metal as T
from lite import cover
from lite import drape as cloth
from sheets import hung as drying
from sheets import leaf

D = math.pi/180
TIMBER_ = craft.Stock(TIMBER.mat, {"rope": TIMBER.rows["beam1"]}, 2.)
CLAY_ = craft.Stock(CLAY, {"rope": (.1, .3)}, 2.)
CELL = leaf.cells(GREEN)


def bunch(m, at, L=.45, w=.26, seed=0, dry=.5):
    """A bunch of herbs hung head down by its stalks from `at`, tied with cord: leaves, flowers or seed heads of the drying sheet (sheets/hung.py)."""
    at = np.asarray(at, float)
    drying.bunch(m, HUNG, at, L*1.15, seed, which=(0, 1, 3, 2)[seed % 4])
    craft.bind(m, at-[0, 0, .06], (0, 0, 1), .024, 3, OLD, .007)
    craft.rope(m, [at+[0, 0, .07], at-[0, 0, .05]], .006, OLD, sides=3, tail=False)


def herbs(w=1.4, n=5, seed=0, L=.42, up=.35):
    """A bar for bunches of herbs: the bar lies along x at z = 0 and hangs by two cords from `up` over it: give the height of the roof there."""
    m, g = Mesh(), np.random.default_rng(seed)
    craft.member(m, (-w/2, 0, 0), (w/2, 0, 0), .035, .035, TIMBER, "beam0", arris=.006)
    for s in (-1, 1):
        craft.rope(m, [(s*w*.42, 0, up), (s*w*.42, 0, -.02)], .008, NEW, sides=4, tail=False)
    for i in range(n):
        m.hooks = [*getattr(m, "hooks", []), ((-w/2+w*(i+.5)/n+g.uniform(-.03, .03), 0, -.03), float(g.uniform(0, 3)), int(g.integers(3)))]
    return m


def herb(k):
    """One bunch by itself, its hook at the origin: a harvest item (items.json), so it is its own model and hangs where `herbs` says in `hooks`."""
    m = Mesh()
    bunch(m, (0, 0, -.02), (.36, .42, .46)[k], .24, k+3, (.95, .75, .6)[k])
    return m


def hang(m, q, at, a=0.):
    """m.add for a bar of herbs: its hooks go with it. site_.py puts a bunch at each when the piece is placed."""
    m.add(q, at, a)
    c, s = math.cos(a), math.sin(a)
    m.hooks = [*getattr(m, "hooks", []), *(((at[0]+c*x-s*y, at[1]+s*x+c*y, at[2]+z), a+b, k) for (x, y, z), b, k in q.hooks)]


def coil(m, at, r=.2, turns=4, wire=True, seed=0, lie=False):
    """A coil of rope or of metal wire, hung on a peg at `at` with its back to y = 0, or lying flat."""
    g, at = np.random.default_rng(seed), np.asarray(at, float)
    seg = 20 if lie else 16
    sag, wob = g.uniform(1.10, 1.32), g.uniform(-1, 1, (turns+1, 3))
    top, P = r*.94*sag+.01, []
    def turn_(i):                                            # each turn lies its own way; one that hangs is drawn into a drop by its weight
        a, t = i*math.tau/seg, i/seg
        w = [np.interp(t, np.arange(turns+1), wob[:, k]) for k in range(3)]
        q, o = r*(1+.06*w[0]), .016*(t-turns/2)*1.3+.007*w[1]
        if lie:
            k = t % 3
            return at+[(q-.018*k)*math.cos(a)+.012*w[1], (q-.018*k)*math.sin(a)+.012*w[2], .018+.020*int(t/3)+.006*math.sin(i*1.3)]
        return at+[q*math.sin(a)*(.84+.06*w[2])*(1-.14*math.cos(a)), -.05+o, -top+(r+.03*r*w[0])*math.cos(a)*sag]
    P = [turn_(i) for i in range(turns*seg+1)]
    if not lie and not wire:                                 # its end, left hanging
        e = P[-1]
        P += [e+[.03, -.012, -.05], e+[.045, -.01, -.16], e+[.04, .0, -.16-r*g.uniform(.6, 1.6)]]
    if lie:                                                  # the loose end, thrown off it
        e, d = P[-1], np.array([math.cos(seed*1.7), math.sin(seed*1.7), 0])
        P += [e*[1, 1, 0]+[0, 0, at[2]+.016]+d*.5*r, e*[1, 1, 0]+[0, 0, at[2]+.016]+d*1.1*r+[-d[1]*.3*r, d[0]*.3*r, 0], e*[1, 1, 0]+[0, 0, at[2]+.016]+d*1.5*r+[d[1]*.3*r, -d[0]*.3*r, 0]]
    if wire:
        T.wire(m, P, .012, sides=5)
    else:
        craft.rope(m, P, .016, NEW if seed % 2 else OLD, sides=5, tail=True)
    for a in (.6, 3.4) if lie else ((.9, 2.9) if seed % 3 else (2.2,)):
        c = np.mean([turn_(round(a/math.tau*seg)+k*seg) for k in range(turns)], 0)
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


BAND = dict(red="yellow", blue="pale", yellow="red", hide="red", green="pale", pale="blue")      # the second colour a dyer puts beside the first


def drape(w=1.3, h=1.9, colour="red", seed=0, folds=7, drawn=.72):
    """A curtain drawn along a rail (x, z = 0) to `drawn` of its width, tied back by a cord. Hides a bed in an alcove or a store."""
    m = Mesh()
    craft.member(m, (-w/2-.12, 0, .03), (w/2+.12, 0, .03), .045, .045, TIMBER, "beam0", arris=.008)
    cloth.curtain(m, (-w/2, 0, .005), (w/2, 0, .005), h, WOOL, DYE[colour], folds=folds*.52/w, deep=.085, open_=1-drawn, seed=seed, rings=NEW, out=(0, -1, 0), band=DYE[BAND[colour]], gather=.60, per=8)
    x, z = -w/2+.13*w*drawn, -h*.60                         # the cord that ties it back
    for j in range(3): craft.rope(m, [(x+(.14*w*drawn+.035)*math.cos(a), .095*math.sin(a), z+.018*(j-1)+.006*math.sin(a*3+j)) for a in np.linspace(0, math.tau, 13)], .009, NEW, sides=4, tail=False)
    for j in range(2): craft.rope(m, [(x+.05+.03*j, -.10, z), (x+.06+.04*j, -.115, z-.10), (x+.05+.05*j, -.11, z-.22)], .008, NEW, sides=4, tail=False)
    return m


def awning(corners, colour="red", seed=0, sag=.20, valance=.20):
    """A dyed cloth of the Chime-Keepers over four corners (two at the wall, then two at the poles): it bellies between its cords, its seams show as bands of a second colour and its front edge hangs down and frays."""
    m, g = Mesh(), np.random.default_rng(seed+5)
    a, b, c, d = (np.asarray(p, float) for p in corners)
    L = np.linalg.norm(b-a)
    n = max(10, round(L*9))
    U, V = np.linspace(0, 1, n+1), np.r_[0, .10, .103, .28, .5, .72, .86, .863, 1.]
    P = np.array([[(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v-[0, 0, sag*(4*u*(1-u))**.8*(.25+.75*math.sin(math.pi*min(1., v*.86)))+.016*math.sin(u*L*9+v*3+seed)*v] for u in U] for v in V])
    drop = np.array([.35, .7, 1.])[:, None]*valance*(1+.22*np.abs(np.sin(U*L*math.pi/.42)))[None]
    o = np.cross(b-a, [0, 0, 1.])
    o = o/max(np.linalg.norm(o), 1e-9)*(1 if np.cross(b-a, [0, 0, 1.]) @ (d-a) > 0 else -1)
    F = P[-1][None]-drop[..., None]*[0, 0, 1.]+o*(.020*np.sin(U*L*15+seed)[None, :, None]*np.array([.4, .8, 1.])[:, None, None]+.012)
    P = np.concatenate([P, F])
    tint = np.array([DYE[BAND[colour]] if i in (1, 2) or i in (7, 8) else DYE[colour] for i in range(len(P))])[:, None]
    k = P.shape[0]-4
    cloth._paint(m, P[:k+1], WOOL, "wool", tint[:k+1], np.array([0, 0, 1.]), np.ones((k+1, n+1)))
    cloth._paint(m, P[k:], WOOL, "wool", tint[k:], o, np.ones((4, n+1)))
    cloth._fray(m, P[-1], -np.array([0, 0, 1.]), WOOL, np.array(DYE[colour])*.9, g, .06, out=o)
    for p, q in ((a, b), (b, c), (d, a)):
        craft.rope(m, [p, (p+q)/2-[0, 0, .03], q], .011, NEW, sides=4, tail=False)
    for p in (a, b, c, d):
        craft.bind(m, p, (0, 0, 1), .020, 3, NEW, .008)
    return m


def street(L, w, sag=.25, seed=0, n=7, under=None):
    """What a street that hangs carries: cloths thrown over its rails, baskets, gourds and a lantern woven like a ball under its deck. For T.deck of the same measures; under: where things hang, metres from its middle. Gives (mesh, where the lantern burns)."""
    from lite import basketry
    m, g = Mesh(), np.random.default_rng(seed+31)
    z = lambda x: -4*sag*(x/L+.5)*(.5-x/L)
    S = np.linspace(-L*.42, L*.42, n)
    for i, x in enumerate(S):                                # over the rail, toward the water on one side and the other
        y, h = (w/2+.02)*(1 if i % 2 else -1), g.uniform(.55, .85)
        c = ("hide", "red", "pale", "yellow", "blue")[int(g.integers(5))]
        q = g.uniform(.42, .8)
        cloth.over(m, (x-q/2, y, z(x-q/2)+.90), (x+q/2, y, z(x+q/2)+.90), h*.62, WOOL, DYE[c], seed=seed*7+i, r=.022, uneven=.4, folds=4., stripes=[(h*.34, h*.42, DYE[BAND[c]])] if i % 3 else None)
    X_ = np.linspace(-L*.36, L*.36, n)+g.uniform(-.3, .3, n) if under is None else np.asarray(under, float)
    for i, x in enumerate(X_):
        y, l = g.uniform(-.3, .3)*w, g.uniform(.45, 1.1)
        top = np.array([x, y, z(x)-.10])
        if i == len(X_)-2:
            lamp = top-[0, 0, l+.34]
            craft.rope(m, [top, lamp+[0, 0, .34]], .010, NEW, sides=4, tail=False)
            for k in range(9):                               # withies bent into a ball, each on its own way round
                t = np.linspace(0, math.tau, 17)
                u = g.normal(size=3)
                u /= np.linalg.norm(u)
                e = np.cross(u, [.3, 1., .2])
                e /= np.linalg.norm(e)
                f = np.cross(u, e)
                craft.rope(m, [lamp+.33*(e*math.cos(q)+f*math.sin(q)) for q in t], .009, NEW, sides=4, tail=False, col=g.uniform(.7, 1.))
            m.lathe(LAMP, tuple(lamp-[0, 0, .10]), [(.0, 0), (.055, .03), (.060, .11), (.035, .18), (.0, .20)], 8, 1.)
        elif i % 3 == 1:
            craft.rope(m, [top, top-[0, 0, l]], .009, NEW, sides=4, tail=False)
            for k in range(3):                               # gourds on one cord
                p = top-[0, 0, l+.10+.17*k]+[.07*math.cos(k*2.2), .07*math.sin(k*2.2), 0]
                craft.rope(m, [top-[0, 0, l-.02], p+[0, 0, .15]], .006, NEW, sides=3, tail=False)
                m.lathe(CLAY, tuple(p-[0, 0, .10]), [(.0, 0), (.07, .012), (.092, .06), (.074, .115), (.030, .15), (.020, .20), (.026, .24), (.0, .245)], 11, (.74, .52, .32))
        else:
            r = g.uniform(.17, .25)
            b = top-[0, 0, l+r*1.4]
            basketry.basket(m, b, NEW, r, r*1.35, "pannier" if i % 2 else "bowl", col=g.uniform(.8, 1.), ears=False, seed=seed+i)
            for k in range(3):
                t = k*math.tau/3+.4
                craft.rope(m, [b+[r*.96*math.cos(t), r*.96*math.sin(t), r*1.33], top-[0, 0, l*.45]], .006, NEW, sides=3, tail=False)
            craft.rope(m, [top-[0, 0, l*.45], top], .010, NEW, sides=4, tail=False)
    return m, lamp


def washing(a, b, sag=.25, n=5, seed=0, colours=("red", "blue", "yellow", "hide")):
    """Dyed cloths hung to dry over a cord from a to b, each thrown over it with two uneven sides."""
    m, g = Mesh(), np.random.default_rng(seed)
    L = T.span(a, b, sag, 24)
    craft.rope(m, L, .012, NEW, sides=4, tail=False)
    run, a = np.linspace(0, 1, 25), np.asarray(a, float)
    for i in range(n):
        t0 = .06+.88*i/n
        t1 = t0+.88/n*g.uniform(.55, .85)
        p, q = (np.array([np.interp(t, run, L[:, k]) for k in range(3)]) for t in (t0, t1))
        c = colours[int(g.integers(len(colours)))]
        h = g.uniform(.5, .95)
        cloth.over(m, p, q, h, WOOL, DYE[c], seed=seed*9+i, r=.014, uneven=.35, folds=3.5, stripes=[(h*.55, h*.62, DYE[BAND[c]]), (h*.66, h*.69, DYE[BAND[c]])] if g.random() < .6 else None)
    return m


def day(m, f, w, h, s=0., z=0., mat=DAY):
    """What is seen through a window from inside: the light of the trees, on a sheet that gives light. f(s, z) -> points of the opening's far end, looking in."""
    P = [np.asarray(f(np.array(s+u*w/2), np.array(z+v*h)), float).reshape(3) for u, v in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
    uv = [(.1, .1), (.9, .1), (.9, .9), (.1, .9)]
    c = np.array([[.34, .40, .32], [.34, .40, .32], [.62, .70, .66], [.62, .70, .66]])          # dimmer at the foot, where the undergrowth stands: never a white pane
    m.quad(mat, *P, uv, c)
    m.quad(mat, *P[::-1], uv[::-1], c[::-1])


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
        T.tube(m, (r*.99*math.cos(a), r*.99*math.sin(a), -h-.02), .3+.1*(i % 3), .022, i+seed)
    m.hull([(r*math.cos(a), r*math.sin(a), z) for a in A[:-1] for z in (-h-.1, .1)])
    return m


def wax(m, at, n=5, seed=0, spread=.22):
    """Candle stubs burnt down on a ledge, the wax run together at their feet. Gives where each flame stands; the candles themselves are held things' work only where a player takes them."""
    g, out = np.random.default_rng(seed), []
    for i in range(n):
        x, y = g.normal(0, spread, 2)*[1, .4]
        h, r = g.uniform(.05, .17), g.uniform(.019, .028)
        p = np.asarray(at, float)+[x, y, 0]
        n_, A = 11, np.linspace(0, math.tau, 12)
        run = np.r_[g.uniform(0, 1, n_), 0]                   # how far the wax came down on each side
        run[-1] = run[0]
        rows = []
        for z, q in ((0, 2.1), (.05, 1.45), (.14, 1.10), (.55, 1.0), (.90, 1.0), (1., .90), (.93, .62), (.88, .0)):
            k = q*r*(1+(.55*run**2*(1-z)*(z < .9)+.10*np.sin(A*3+i))*(z < .95))
            rows.append(np.stack([p[0]+k*np.cos(A), p[1]+k*np.sin(A), p[2]+h*z-.010*run*(z > .88)*(z < 1.01)], -1))
        P = np.array(rows)
        m.grid(CLAY, P, P[..., :2]/3+P[..., 2:]/3, np.array([.60, .66, .70, .72, .80, .86, .62, .30])[:, None, None]*np.array([1., .88, .64])*(1-.22*run[None, :, None])*np.ones((8, 12, 3)), True)
        for j in range(4):                                    # drips stood off its side, and the wick
            a, q = g.uniform(0, 6.3), g.uniform(.25, .8)
            d = p+[1.02*r*math.cos(a), 1.02*r*math.sin(a), 0]
            craft.rope(m, [d+[0, 0, h*.93], d+[.002, 0, h*(1-q*.5)], d+[0, 0, h*(1-q)]], .0042, CLAY_, sides=4, tail=False, col=(.82, .72, .52))
        craft.rope(m, [p+[0, 0, h*.86], p+[.002, 0, h+.010]], .0022, CLAY_, sides=3, tail=False, col=.06)
        out.append(p+[0, 0, h+.004])
    return out


def hanks(a, b, n=6, seed=0, L=.62):
    """Hanks of cord and of fibre hung to dry over a line from a to b, each bound at its neck."""
    m, g = Mesh(), np.random.default_rng(seed)
    P = T.span(a, b, .10, 20)
    craft.rope(m, P, .012, NEW, sides=4, tail=False)
    d = (P[-1]-P[0])/np.linalg.norm(P[-1]-P[0])
    for i in range(n):
        c, k = P[2+round(16*(i+.5)/n)], L*g.uniform(.7, 1.1)
        for q in range(7):
            u, v = g.uniform(-.045, .045), g.uniform(-.03, .03)
            e = np.array([-d[1], d[0], 0])
            craft.rope(m, [c+d*u*.4+[0, 0, .012], c+d*u*.5+e*v*.6-[0, 0, .16], c+d*u*1.4+e*v*1.4-[0, 0, k*.6], c+d*u*1.1+e*v-[0, 0, k*g.uniform(.9, 1.05)]], .013, OLD if i % 3 == 0 else NEW, sides=4, col=(.92, .82, .62) if i % 2 else .9, tail=False)
        cord(m, c-[0, 0, .15], (0, 0, 1), .085, .07, 4, .008)
    return m


def mossy(m, line, seed=0, n=40, wide=.05, size=.045, col=(.27, .35, .15)):
    """Moss that has grown along a joint, a kerb or a wall's foot: small close tufts, never a strip. line: points [x, y, z]."""
    g, L = np.random.default_rng(seed+5), np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    A = np.linspace(0, math.tau, 7)[:-1]
    for q in np.sort(g.beta(.8, .8, n))*s[-1]:
        p = np.array([np.interp(q, s, L[:, k]) for k in range(3)])+[g.normal(0, wide*.7), g.normal(0, wide*.7), -.002]
        r, t = size*g.uniform(.25, .85), g.uniform(0, 6.3); R_ = r*g.uniform(.7, 1.3, 6)          # a cushion of six sides, no thicker than a finger
        O = np.stack([p[0]+R_*np.cos(A+t), p[1]+R_*np.sin(A+t), np.full(6, p[2])], -1); I = p+(O-p)*.55+[0, 0, r*.42]; c = np.array(col)*g.uniform(.45, 1.1); uv = lambda X: X[..., :2]*2.3+X[..., 2:]
        W = np.stack([np.r_[O, O[:1]], np.r_[I, I[:1]]]); m.grid(STONE, W, uv(W), np.array([.55, .95])[:, None, None]*c*np.ones((2, 7, 3)), True); m.poly(STONE, I, uv(I), c*1.1)



def woodpile(w=1.6, h=.8, seed=0, L=.62):
    """Split billets stacked between two stakes, their cut ends toward -y, with bark and chips fallen before them. 30 triangles a billet."""
    from lite import hearth as fires
    from lite.grown import root
    m, g = Mesh(), np.random.default_rng(seed)
    z, k = .07, 0
    while z < h:
        x = -w/2+.07+(k % 2)*.06
        while x < w/2-.05:
            r = g.uniform(.050, .085)
            y0, y1 = g.normal(0, .03), L+g.normal(0, .03)
            a, b = np.array([x+r, y0, z+g.normal(0, .010)]), np.array([x+r+g.normal(0, .015), y1, z+g.normal(0, .012)])
            root(m, [a, (a+b)/2+[0, 0, g.normal(0, .006)], b], r, r*.96, TIMBER, "beam0", None, np.array([.66, .56, .46])*g.uniform(.75, 1.1), seed=int(g.integers(1 << 30)), sides=6)
            fires._butt(m, a, np.array([0, -1., 0]), r, TIMBER, 1.25*g.uniform(.8, 1.1))
            x += 2*r*.97
        z += .125
        k += 1
    for s in (-1, 1):
        craft.member(m, (s*(w/2+.06), .12, -.2), (s*(w/2+.09), .12, h+.18), .07, .07, TIMBER, "beam1", arris=.012)
    litter(m, (0, -.22, .008), w*1.1, .5, 34, seed)
    m.solid((0, L/2, h/2), (w+.2, L, h))
    return m


def creel(L=.95, r=.17, seed=0):
    """A long fish trap of withies: its mouth at the origin, its tail hanging down."""
    m = Mesh()
    f = lambda t: r*(1.05-.35*t if t < .7 else .805-2.4*(t-.7))
    for i in range(15):
        a = i*math.tau/15
        craft.rope(m, [(f(t)*math.cos(a+.5*t), f(t)*math.sin(a+.5*t), -L*t) for t in (0, .2, .45, .7, .9, 1.)], .008, OLD if i % 3 else NEW, sides=3, tail=False)
    for k, t in enumerate(np.r_[.0, .02, .04, np.arange(.10, .92, .058), .93, .95]):          # withies woven round the stakes, before one and behind the next
        craft.rope(m, [((f(t)+.008*(-1)**(j+k))*math.cos(j*math.tau/30), (f(t)+.008*(-1)**(j+k))*math.sin(j*math.tau/30), -L*t+.004*math.sin(j)) for j in range(31)], .0075, NEW if k % 4 else OLD, sides=3, col=.72+.07*(k*7 % 5), tail=False)
    craft.rope(m, [(r, 0, 0), (0, 0, .26), (-r, 0, 0)], .008, NEW, sides=3, tail=False)
    return m


def sheaf(m, at, n=16, h=1.35, r=.11, seed=0, lean=(0., .16)):
    """Canes or withies stood in a corner, tied twice: what a weaver works from. at: their foot."""
    g, at = np.random.default_rng(seed), np.asarray(at, float)
    for i in range(n):
        a, q, k = g.uniform(0, 6.3), r*math.sqrt(g.random()), h*g.uniform(.78, 1.08); b = np.array([q*math.cos(a), q*math.sin(a), 0])
        craft.rope(m, [at+b*1.1, at+b*.62+np.array([lean[0]*.5, lean[1]*.5, k*.5]), at+b*1.35+np.array([lean[0], lean[1], k])], g.uniform(.006, .011), NEW if i % 3 else TIMBER_, sides=4, col=g.uniform(.65, 1.05), tail=False)
    for t in (.3, .62): cord(m, at+[lean[0]*t, lean[1]*t, h*t], (0, 0, 1), r*.86, r*.86, 4, .009)


def net(w=1.3, h=1.1, seed=0, sag=.16):
    """A net hung on a wall (y = 0) from two pegs at its upper corners, bellied and gathered, with stone sinkers along its foot."""
    m, g = Mesh(), np.random.default_rng(seed)
    P = lambda u, v: np.array([(-w/2+w*u)*(1-.30*v), -.05-.10*v*math.sin(u*math.pi)-.02*math.sin(u*17+v*5), -h*v-sag*math.sin(u*math.pi)*(1-v*.5)])
    n, k = 11, 8
    for i in range(n+1):
        for s_ in (-1, 1):
            craft.rope(m, [P(min(max((i+s_*j*.75)/n, 0), 1), j/k) for j in range(k+1)], .005, OLD, sides=3, tail=False)
    for v in (0, 1):
        craft.rope(m, [P(u, v) for u in np.linspace(0, 1, 13)], .011, NEW, sides=4, tail=False)
    for u in np.linspace(.08, .92, 7):
        stones(m, [cuboid(P(u, 1)-[0, 0, .05], (.05, .05, .07), g.uniform(0, 3))], STONE, .8, .015, .004)
    for s_ in (0, 1):
        craft.member(m, P(s_, 0)*[1, 0, 1]+[0, .03, 0], P(s_, 0)+[0, -.05, .03], .028, .028, TIMBER, "beam0", arris=.003)
    return m


def straw(m, at, w, l, n=70, seed=0, yaw=0.):
    """Loose straw or rushes strewn over a bunk or a floor: w by l metres, thin and crossed."""
    g, c, s_ = np.random.default_rng(seed), math.cos(yaw), math.sin(yaw)
    for i in range(n):
        x, y, a, k = g.uniform(-w/2, w/2), g.uniform(-l/2, l/2), g.uniform(0, math.pi), g.uniform(.05, .13)
        p, d = np.array([at[0]+c*x-s_*y, at[1]+s_*x+c*y, at[2]+g.uniform(.006, .028)]), np.array([math.cos(a)*k, math.sin(a)*k, g.uniform(0, .012)])
        craft.rope(m, [p-d, p+[0, 0, .004], p+d], .0042, NEW, sides=3, col=np.array([1.5, 1.3, .9])*g.uniform(.75, 1.1), tail=False)


def web(m, at, a, b, r=.45, seed=0):
    """An old cobweb in a corner: threads from `at` between the ways a and b, slack rounds from thread to thread, some torn. Under 500 triangles."""
    g, at, a, b = np.random.default_rng([abs(int(seed)), 3]), np.asarray(at, float), np.asarray(a, float), np.asarray(b, float); a, b = a/np.linalg.norm(a), b/np.linalg.norm(b); R = []
    for t in np.linspace(0, 1, 7): d = a*(1-t)+b*t; R.append(d/np.linalg.norm(d)*r*g.uniform(.78, 1.1))
    for q in R: craft.rope(m, [at, at+q], .0013, NEW, sides=3, col=(1.1, 1.12, 1.1), tail=False)
    for k in np.linspace(.22, .96, 7):
        for p, q in zip(R, R[1:]):
            if g.random() < .84: craft.rope(m, [at+p*k, at+(p+q)/2*k*.90, at+q*k], .0011, NEW, sides=3, col=(1.05, 1.08, 1.05), tail=False)


def claylamp(m, at, yaw=0., r=.085):
    """A dish of red clay pinched to a spout, oil in it. Gives where its flame stands."""
    at, d = np.asarray(at, float), np.array([math.cos(yaw), math.sin(yaw), 0])
    A = np.linspace(0, math.tau, 17); pinch = np.exp(-(((A-yaw+math.pi) % math.tau-math.pi)/.42)**2)
    rows = [np.stack([at[0]+q*r*(1+k*pinch)*np.cos(A), at[1]+q*r*(1+k*pinch)*np.sin(A), at[2]+np.full(17, z*r)+k*.18*r*pinch], -1) for q, z, k in ((.0, .0, 0), (.58, .0, 0), (.62, .07, .05), (.96, .42, .45), (1.02, .52, .55), (.95, .54, .52), (.84, .44, .42), (.0, .36, 0))]
    P = np.array(rows); C = np.array([.5, .5, .6, .85, 1., .95, .30, .12])[:, None, None]*np.array([.72, .36, .22])*np.ones((8, 17, 3))
    C[3:6] *= (1-.55*pinch)[None, :, None]; m.grid(CLAY, P, P[..., :2]*2+P[..., 2:]*2, C)
    return at+d*r*1.28+[0, 0, .66*r]


def litter(m, at, w, l, n=80, seed=0):
    """Dead leaves blown in and never swept: w by l metres about `at`, each lying a little curled."""
    g, at = np.random.default_rng(seed), np.asarray(at, float)
    C_ = [CELL["ivy"], CELL["mat"], CELL["broad"]]
    for i in range(n):
        p, a, k = at+[g.normal(0, w/4), g.normal(0, l/4), g.uniform(.004, .012)], g.uniform(0, 6.3), g.uniform(.028, .062)
        if i % 5 == 4:                                       # a twig, or a crumb of stone
            d = np.array([math.cos(a), math.sin(a), 0])*g.uniform(.04, .13)
            if g.random() < .5:
                craft.rope(m, [p-d, p+[0, 0, .006], p+d+[g.normal(0, .02), g.normal(0, .02), 0]], g.uniform(.003, .006), TIMBER_, sides=3, tail=False, col=.5)
            else:
                e = g.uniform(.012, .034)
                stones(m, [cuboid(tuple(p-[0, 0, .012]), (e*1.6, e*1.1, e), a)], STONE, g.uniform(.5, .85), .01, .004, g)
            continue
        d, e = np.array([math.cos(a), math.sin(a), 0])*k*1.25, np.array([-math.sin(a), math.cos(a), 0])*k*g.uniform(.45, .75); up, curl = np.array([0, 0, 1.]), g.uniform(.15, .55)*k          # a dead leaf: pointed, its edges curled up from the rib, brown through and through
        T_ = (-1., -.35, .35, 1.); W_ = (.0, .92, .80, .0); c = np.array(((.42, .22, .11), (.27, .15, .085), (.50, .32, .14), (.33, .16, .09))[int(g.integers(4))])*g.uniform(.7, 1.2)
        rib = [p+d*t+up*curl*.5*t*t for t in T_]; L_, R_ = ([p+d*t+s_*e*w_+up*(curl*(.5*t*t+1.0*w_*g.uniform(.4, 1.2))) for t, w_ in zip(T_, W_)] for s_ in (-1, 1)); P = np.array([L_, rib, R_])
        m.grid(CLAY, P, P[..., :2]*3, np.array([.8, 1.15, .8])[:, None, None]*c*np.ones((3, 4, 3)), True); m.grid(CLAY, P-[0, 0, .001], P[..., :2]*3, c*.7, True, back=True)


def foot(m, line, seed=0, each=1.3, wide=.45, z=None, big=.26):
    """What gathers along the foot of an old outdoor wall: stones out of its head, chips between them, leaves banked in the corner. line: points (x, y) along the foot, the wall on its left. z(x, y): the ground."""
    g, P = np.random.default_rng(seed+71), np.asarray(line, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    z = z or (lambda x, y: 0.)
    C, K = [], []
    for s in np.arange(each*.3, L[-1], each*.24):
        a = np.array([np.interp(s, L, P[:, k]) for k in (0, 1)])
        b = np.array([np.interp(min(s+.05, L[-1]), L, P[:, k]) for k in (0, 1)])-np.array([np.interp(max(s-.05, 0), L, P[:, k]) for k in (0, 1)])
        o = np.array([b[1], -b[0]])/max(np.hypot(*b), 1e-9)
        for _ in range(int(g.integers(1, 4))):
            q = a+o*abs(g.normal(.10, wide*.55))+b/max(np.hypot(*b), 1e-9)*g.normal(0, .15)
            e = big*g.beta(1.1, 3.2)+.035
            C.append(cuboid((*q, z(*q)-e*.28), (e*g.uniform(1., 1.6), e*g.uniform(.8, 1.1), e*g.uniform(.55, .85)), g.uniform(0, 3.1), lean=tuple(g.normal(0, .05*e, 2)), top=g.uniform(.72, .95)))
            t = g.uniform(.45, .9)
            K.append((t*(1-.3*g.random()), t, t*(.72+.2*g.random())))
        if g.random() < .5:
            q = a+o*abs(g.normal(.15, .22))
            litter(m, (*q, z(*q)+.004), .55, .5, 7, int(g.integers(9999)))
    C, K = np.array(C), np.array(K)
    big_ = np.linalg.norm(C[:, 1]-C[:, 0], axis=1) > .20
    if big_.any():
        stones(m, C[big_], STONE, K[big_], .05, .016, g, skip=(0,))
    chips(m, C[~big_], K[~big_], g=g)


def sprout(m, at, h=.45, seed=0, out=(0, 0), kind="fern"):
    """A small fern that has rooted in a floor's joint or a wall's foot; out: which way it leans, away from the wall."""
    g, at = np.random.default_rng(seed), np.asarray(at, float)
    u0, v0, u1, v1 = CELL[kind]
    for i in range(7):
        a = i*math.tau/7+g.uniform(-.3, .3)
        d = np.array([math.cos(a)+out[0]*1.2, math.sin(a)+out[1]*1.2, 0])*.5
        e = np.array([-math.sin(a), math.cos(a), 0])*h*.24
        k = h*g.uniform(.95, 1.35)
        L = [at+d*k*(t**1.3)*1.2+[0, 0, k*(1.35*t-.75*t*t)-.02] for t in (0, .35, .7, 1.)]
        P = np.array([[q-e*(.5+.5*t), q+e*(.5+.5*t)] for q, t in zip(L, (0, .35, .7, 1.))])
        V = np.array([[(u0, 1-(v1+(v0-v1)*t)), (u1, 1-(v1+(v0-v1)*t))] for t in (0, .35, .7, 1.)])
        m.grid(LEAF, P, V, np.clip(np.array([.5, .75, .95, 1.])[:, None, None]*np.array([.85, 1., .7])*g.uniform(.75, 1.), 0, 1)*np.ones((4, 2, 3)))


def hanging_cloth(w=1.3, h=1.15, colour="red", seed=0):
    """A dyed cloth hung on a wall by loops from a pole (x, z = 0, the wall at y = 0): soft folds from loop to loop, three woven bands in a second colour and a frayed foot."""
    m = Mesh()
    craft.member(m, (-w/2-.14, -.07, .035), (w/2+.14, -.07, .035), .045, .045, TIMBER, "beam0", arris=.014)
    n, g = max(8, round(w*18)), np.random.default_rng(seed)
    k = max(3, round(w/.26))
    u = np.linspace(0, 1, n+1)
    cuts = [(.10, .16), (.74, .84), (.87, .90)]
    T_ = np.unique(np.r_[np.linspace(0, 1, 8), [e+d for q in cuts for e in q for d in (-.002, .002)]])
    ph = np.cumsum(np.r_[0, g.uniform(.6, 1.4, k)])
    q = np.interp(u*k, np.arange(k+1), ph/ph[-1]*k)
    P = np.array([np.column_stack((-w/2+w*u*(1-.02*t), -.060-(.016+.022*t)*(1+np.cos(q*math.tau))/2-.014*t*np.sin(u*5+seed)**2, -.025-.030*np.abs(np.sin(u*k*math.pi))*(1-t)-h*t*(1+.02*np.sin(u*4+seed)))) for t in T_])
    tint = np.array([DYE[BAND[colour]] if any(a <= t <= b for a, b in cuts) else DYE[colour] for t in T_])[:, None]
    cloth._paint(m, P, WOOL, "wool", tint, np.array([0, -1., 0]), np.ones(P.shape[:2]))
    cloth._fray(m, P[-1], -np.array([0, 0, 1.]), WOOL, np.array(DYE[colour])*.95, g, .07, out=np.array([0, -1., 0]))
    F = lambda a, b: np.array([[np.interp(b, T_, [np.interp(a, u, P[r, :, c]) for r in range(len(T_))]) for c in range(3)]])[0]
    V = lambda t: float(np.asarray(WOOL.v("wool", .03+.94*min(t*h/(WOOL.tall("wool")*.94), .98))))
    n_ = max(3, round(w/.17))
    for row, (t0, hh) in enumerate(((.27, .075), (.45, .10), (.63, .075))):       # lozenges woven in, each with its heart in a third colour
        for i in range(n_-(row % 2)):
            a = (i+.5+(row % 2)*.5)/n_
            for z_, c in ((1., BAND[colour]), (.48, "pale" if colour != "pale" else "red")):
                du, dv = .40/n_*z_, hh*z_
                q = [F(a+x*du, t0+y*dv)-[0, .007 if z_ == 1. else .010, 0] for x, y in ((-1, 0), (0, 1), (1, 0), (0, -1))]
                uv = [((a+x*du)*w/WOOL.metres, V(t0+y*dv)) for x, y in ((-1, 0), (0, 1), (1, 0), (0, -1))]
                m.quad(WOOL.mat, *q, uv, np.array(DYE[c])*(.80+.2*((i+row) % 2)))
    for i in range(round(w/.11)):                            # the warp's ends, knotted in tassels
        p = F((i+.5)/round(w/.11), 1.)
        craft.rope(m, [p+[0, 0, .01], p-[g.normal(0, .004), 0, .055], p-[g.normal(0, .008), .004, .13*g.uniform(.85, 1.15)]], .0085, NEW, sides=4, col=np.array(DYE[BAND[colour] if i % 3 else colour])*1.1, tail=True)
    for i in range(k+1):
        x = -w/2+w*i/k
        craft.rope(m, [(x, -.05, .0), (x, -.10, .03), (x, -.07, .072), (x, -.04, .03), (x, -.05, .0)], .008, NEW, sides=3, col=(.8, .7, .5), tail=False)
    return m


def bracket_lamp(m, r, a, z=1.55, seed=0):
    """An oil lamp of clay on a stone let into a round wall of radius r at `a` degrees. Gives where its flame stands."""
    c, s_, D_ = math.cos(a*D), math.sin(a*D), np.array([math.cos(a*D), math.sin(a*D), 0])
    stones(m, [cuboid((*(D_[:2]*(r-.08)), z-.10), (.42, .30, .10), a*D, top=1.04), cuboid((*(D_[:2]*(r+.02)), z-.27), (.20, .20, .18), a*D, top=1.3)], STONE, .9, .022, .006)
    p = D_*(r-.17)+[0, 0, z]
    m.lathe(CLAY, tuple(p), [(.0, 0), (.055, .004), (.092, .030), (.098, .046), (.080, .054), (.030, .050)], 14, (.86, .56, .40))
    m.lathe(CLAY, tuple(p-D_*.085+[0, 0, .012]), [(.0, 0), (.022, .004), (.030, .026), (.020, .036)], 8, (.62, .42, .30))
    return p-D_*.085+[0, 0, .05]

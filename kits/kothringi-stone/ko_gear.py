"""Fixed furniture of the Kothringi and the Chime-Keepers: what nobody holds and what sets their rooms apart. Every top is sized to the held things that lie on it.

What was tried first: the held stone benches, beds and hearths are Nordic or Imperial and square; the held weapon rack and work table are used where a
straight wall takes them. A round room has no straight wall, so its hearth, shelf, bunk and bench are cut to the curve here."""
import math

import numpy as np

from ko_base import (CLAY, COAL, COPPER, FIELD, IRON, LAMP, NEW, OLD, PAVE, ROCK, STONE, TIMBER, Mesh, arch, craft, cuboid, heap, skin, stones, tone, wave)  # noqa: F401
import ko_metal as T
import ko_stone as K
from lite import cover
from lite import hearth as fires
from lite.grown import root as craft_root
from lite.hand import smooth
TIMBER_ = craft.Stock(TIMBER.mat, {"rope": TIMBER.rows["beam1"]}, 2.)


def hearth(r=.62, seed=0, pot=False, cold=False, far=False):
    """A round hearth of set stones in the middle of a floor, a bed of ash in it; pot: a copper crane over it with a chain's hook at (0, 0, 1.02). Its fire is at z = .10."""
    m, g = Mesh(), np.random.default_rng(seed)
    if not cold: fires.fire(m, (0, 0, 0), r*.74, COAL, TIMBER, seed=seed, logs=5)
    else:                                                    # five hundred years cold: a slumped heap of grey ash, charcoal in it, two ends of burnt logs
        T_, A_ = np.linspace(0, 1, 13), np.linspace(0, math.tau, 41); X_ = np.array([[(t*r*.95*math.cos(a), t*r*.95*math.sin(a), 0) for a in A_] for t in T_]); X_[..., 2] = .012+.105*(1-T_[:, None]**2)**1.5+(.022*wave(X_, .16, seed)+.012*wave(X_, .06, seed+2))*(1-T_[:, None]**4)
        m.grid(STONE, X_, X_[..., :2]*1.1, (np.array([.66, .64, .61])*(1+.34*wave(X_, .13, seed+4)+.30*wave(X_, .05, seed+9))[..., None]*(.45+.55*T_[:, None, None]**.7)).clip(.10, .9), True, back=True)
        for i in range(12 if far else 60):
            a, q, s = g.uniform(0, math.tau), r*.70*math.sqrt(g.random()), g.uniform(.018, .046); fires.lump(m, (q*math.cos(a), q*math.sin(a), .012+.105*max(0, 1-(q/(r*.95))**2)**1.5+s*.2), (s*1.4, s, s*.8), STONE, None, g, np.array([.11, .105, .10])*g.uniform(.6, 1.6), 5, .8)
        for a, l in ((.5, .44), (2.9, .36), (4.4, .30)):
            d_ = np.array([math.cos(a), math.sin(a), 0]); craft_root(m, smooth(np.array([d_*.07+[0, 0, .15], d_*(.07+l*.5)+[0, 0, .12], d_*(.07+l)+[0, 0, .085]]), 2), .030, .046, TIMBER, "beam0", None, .17, seed=seed+int(a*3), sides=8)
    k = round(math.tau*(r+.03)/.30); C, K_ = [], []          # a ring of fieldstones as big as a head, each against the next, blackened toward the fire
    for i in range(k):
        a, w = (i+g.uniform(-.10, .10))*math.tau/k, math.tau*(r+.03)/k; h_, q = g.uniform(.19, .27), r+.03+g.uniform(-.02, .03)
        C.append(cuboid((q*math.cos(a), q*math.sin(a), -.05), (g.uniform(.22, .28), w*g.uniform(.90, 1.0), h_), a+g.normal(0, .10), lean=tuple(g.normal(0, .012, 2)), top=g.uniform(.80, .95))); K_.append(g.uniform(.50, .74))
    stones(m, C, STONE, np.array(K_)[:, None]*np.array([1., .97, .91]), .060, .022, g)
    P_, U_, C_, N_ = m.parts[STONE][-1]; hot = np.clip((r+.10-np.hypot(P_[..., 0], P_[..., 1]))/.20, 0, 1)[..., None]; m.parts[STONE][-1] = (P_, U_, C_*(1-.78*hot), N_)
    for i in range(0 if far else 26):                                      # small stones wedged between the great ones, inside and out, where ash has been raked over them
        a, q, s = i*math.tau/26+g.uniform(-.08, .08), r+(.155 if i % 2 else -.135)+g.uniform(-.03, .03), g.uniform(.045, .080)
        fires.lump(m, (q*math.cos(a), q*math.sin(a), s*.22), (s*g.uniform(.9, 1.3), s, s*g.uniform(.55, .8)), STONE, None, g, (.36 if i % 2 == 0 else .74)*g.uniform(.8, 1.2)*np.array([1., .96, .90]), 7, .8)
    A = np.linspace(0, math.tau, 13)
    if pot:                                                  # nobody holds a pot of the Kothringi's copper; the station that cooks is the game's, put here at the intake
        q = [(.0, 0), (.10, .010), (.155, .055), (.178, .12), (.163, .185), (.140, .208), (.155, .226)]
        m.lathe("KoMetal", (0, 0, .60), q, 14, .82 if not cold else .7)
        m.lathe("KoMetal", (0, 0, .60), [(.0, .012), (.095, .02), (.148, .06), (.170, .12), (.156, .185), (.133, .208), (.150, .226)], 14, .40)
        P_, U_, C_, N_ = m.parts["KoMetal"][-1]
        m.parts["KoMetal"][-1] = (P_[:, ::-1], U_[:, ::-1], C_[:, ::-1], -N_[:, ::-1])          # its inside
        m.lathe("KoMetal", (0, 0, .605), [(.0, .15), (.16, .155)], 14, .22 if cold else .36)
        A_ = np.linspace(0, math.pi, 8)
        craft.rope(m, [(.155*math.cos(t), 0, .81+.22*math.sin(t)) for t in A_], .010, T.WIRE, sides=4, tail=False)
        bar = lambda P, q: craft.rope(m, smooth(np.array(P, float), 2), q, IRON, "bar", sides=7, tail=True)
        for s in (-1, 1):                                    # forged standards: each rises from a splayed foot and ends in an open hook that the bar lies in
            bar([(s*(r+.14), 0, -.05), (s*(r+.13), 0, .5), (s*(r+.10), 0, 1.0), (s*(r+.06), 0, 1.33)], .019)
            bar([(s*(r+.06), 0, 1.30), (s*(r+.06), -.035, 1.325), (s*(r+.06), -.040, 1.375), (s*(r+.06), -.022, 1.40)], .012)
            for q in (-1, 1):
                bar([(s*(r+.13), 0, .16), (s*(r+.135), q*.07, .07), (s*(r+.14), q*.15, .010)], .012)
            craft.turned(m, (s*(r+.13), 0, .12), (0, 0, 1), [(0, .021), (.012, .030), (.045, .030), (.057, .021)], IRON, "bar", 8)
        bar([(-r-.20, 0, 1.40), (-r-.16, 0, 1.355), (-r*.5, 0, 1.352), (r*.5, 0, 1.350), (r+.16, 0, 1.355), (r+.20, 0, 1.40)], .016)
        craft.chain(m, [(0, 0, 1.34), (0, 0, 1.02)], IRON, "bar", .08, .010)
    m.hull([(1.1*r*math.cos(a), 1.1*r*math.sin(a), z) for a in A[:-1:2] for z in (0, .22)])
    return m


def curved_shelf(r, a0, a1, zs=(.95, 1.45, 1.95), deep=.34, seed=0):
    """Stone shelves on corbels, bowed to a round wall of inside radius r: for jars (.45 high), urns and folded cloth."""
    m, g = Mesh(), np.random.default_rng(seed)
    n = max(2, round((a1-a0)*K.D*r/.75))
    E = np.linspace(a0, a1, n+1)*K.D
    C, B = [], []
    for z in zs:
        for i, (a, b) in enumerate(zip(E, E[1:])):
            q = r-deep/2+.03
            C.append(cuboid((q*math.cos((a+b)/2), q*math.sin((a+b)/2), z-.055), (deep+.08, q*(b-a)*1.04, .055), (a+b)/2))
            m.solid((q*math.cos((a+b)/2), q*math.sin((a+b)/2), z-.03), (deep+.06, q*(b-a), .06), (a+b)/2)
        for a in E:
            q = r-.08
            B.append(cuboid((q*math.cos(a), q*math.sin(a), z-.24), (.30, .13, .19), a, top=1.05, lean=(-.04, 0)))
    stones(m, C, STONE, tone(g, len(C), .84, 1.), .014, .004, g)
    stones(m, B, STONE, tone(g, len(B), .6, .8), .03, .012, g)
    return m


def shelf(w=1.6, zs=(.95, 1.45), deep=.34, seed=0):
    """The same against a straight wall: its back is y = 0, its front toward -y."""
    m, g = Mesh(), np.random.default_rng(seed)
    n = max(1, round(w/.9))
    C = [cuboid((-w/2+w*(i+.5)/n, -deep/2+.02, z-.055), (w/n-.006, deep+.06, .055), 0) for z in zs for i in range(n)]
    B = [cuboid((x, -.10, z-.24), (.13, .28, .19), 0, top=1.05) for z in zs for x in np.linspace(-w/2+.12, w/2-.12, n+1)]
    stones(m, C, STONE, tone(g, len(C), .84, 1.), .014, .004, g)
    stones(m, B, STONE, tone(g, len(B), .6, .8), .03, .012, g)
    for z in zs:
        m.solid((0, -deep/2, z-.03), (w, deep, .06))
    return m


def bunk(L=2.12, w=.96, seed=0, head=1):
    """A stone bunk with its long side to a wall (y = 0) and its open side toward -y: a slab on two walls, a raised head, a niche below for a knight's boots. Top at .50, for the sleeping pallet."""
    m, g = Mesh(), np.random.default_rng(seed)
    C = [cuboid((x, -w/2, .38), (L/2-.006, w, .12), 0) for x in (-L/4, L/4)]
    F = [cuboid((x, -w/2, -.03), (.26, w*.94, .42), 0) for x in (-L/2+.15, 0, L/2-.15)]
    H = [cuboid((head*(L/2+.07), -w/2, -.03), (.16, w+.04, .92), 0, top=.94)]
    stones(m, C, STONE, tone(g, 2, .86, 1.), .022, .006, g)
    stones(m, F, STONE, tone(g, 3, .55, .75), .035, .015, g, skip=(0, 1))
    stones(m, H, STONE, tone(g, 1, .8, .95), .035, .01, g, skip=(0,))
    stones(m, [cuboid((head*(L/2+.07), -w/2, .87), (.24, w+.12, .09), 0)], STONE, .92, .025, .006, g)      # a coping on the head, a rounded nosing along the slab
    stones(m, [cuboid((x, -w-.015, .40), (L/3-.01, .10, .11), 0) for x in (-L/3, 0, L/3)], STONE, tone(g, 3, .86, 1.), .035, .006, g)
    cover.mat_over(m, [(-L/2+.04, -w+.05, .515), (L/2-.04, -w+.05, .515), (L/2-.04, -.05, .515), (-L/2+.04, -.05, .515)], OLD, fringe=.10, seed=seed)
    K.disc_cut(m, (head*(L/2-.015), -w/2, .68), (-head, 0, 0), .34, ("wind", "tri1", "harp")[seed % 3])
    m.solid((0, -w/2, .25), (L, w, .5))
    m.solid((head*(L/2+.07), -w/2, .45), (.16, w, .9))
    return m


def bier(L=2.2, w=.95, seed=0, lid=None):
    """A bier or a stone coffin: carved sides, a top at .82; lid: None, 'shut' or 'slid'."""
    m, g = Mesh(), np.random.default_rng(seed)
    C = [cuboid((0, 0, -.05), (L+.24, w+.24, .22), 0), cuboid((0, 0, .17), (L, w, .53), 0, top=.97)]
    C.append(cuboid((0, 0, .70), (L+.12, w+.12, .12), 0) if not lid else cuboid((.0 if lid == "shut" else .18, .0 if lid == "shut" else .22, .70), (L+.12, w+.12, .17), 0 if lid == "shut" else .16, top=.93))
    stones(m, C, STONE, tone(g, 3, .82, 1.), .03, .008, g)
    for s in (-1, 1):
        for i, c in enumerate(("band0", "hand", "band0")):
            K.disc_cut(m, ((i-1)*L*.31, s*(w/2+.012), .43), (0, s, 0), .42, c, square=c != "hand")
    if lid == "shut":                                         # a row of spirals along the lid's edge
        for s in (-1, 1):
            for i in range(12):
                K.disc_cut(m, ((i-5.5)*(L+.02)/12, s*((w+.12)/2+.006), .775), (0, s, 0), .15, "spiral")
    m.solid((0, 0, .4), (L+.1, w+.1, .84))
    return m


def rack(w=1.8, h=1.75, seed=0, hung=True):
    """Pegs of copper in two carved boards on a wall (y = 0): takes held swords, axes and shields hung flat, a spear upright in its foot."""
    m = Mesh()
    for s in (-1, 1):                                        # two posts a hand and a half thick, each tenoned into a foot that runs out before it
        x = s*(w/2-.10)
        craft.member(m, (x, -.085, .10), (x, -.085, h+.10), .145, .135, TIMBER, "beam1", arris=.02, seed=seed+s)
        craft.member(m, (x, -.01, .065), (x, -.47, .055), .17, .13, TIMBER, "beam0", arris=.02, seed=seed+s+4)
        craft.member(m, (x, -.40, .12), (x, -.14, .52), .07, .06, TIMBER, "beam1", arris=.01, seed=seed+7)
        for z in (.62, h-.18):
            craft.lashing(m, (x, -.105, z), (0, 0, 1), .20, .24, 4, .012, NEW, up=(0, 1, 0))
        craft.hoop(m, (x, -.085, h+.02), (0, 0, 1), .155, .145, .05, COPPER, "strap")
    for z in (.62, h-.18):
        craft.member(m, (-w/2-.05, -.175, z), (w/2+.05, -.175, z), .085, .15, TIMBER, "beam0", up=(0, 0, 1), arris=.014, seed=int(z*9))
        n = max(3, round(w/.42))
        for i in range(n):
            x = -w/2+.24+(w-.48)*i/max(1, n-1)
            craft.member(m, (x, -.20, z), (x, -.37, z+.07), .040, .040, TIMBER, "beam1", arris=.008, seed=i)
            T.wire(m, [(x+.030*math.cos(a), -.225-.003*math.sin(a), z+.012+.030*math.sin(a)) for a in np.linspace(0, math.tau, 8)], .008, sides=3)
    craft.member(m, (-w/2, -.30, .15), (w/2, -.30, .15), .26, .07, TIMBER, "board1", up=(0, 0, 1), arris=.012)
    if hung:                                                 # what nobody takes: a shirt of old mail over the upper bar, straps, and rags to oil it
        from ko_base import DYE, WOOL
        from lite import drape
        drape.over(m, (-w/2+.20, -.175, h-.13), (-w/2+.58, -.175, h-.13), .62, WOOL, np.array([.30, .29, .27]), seed+3, r=.075, folds=9., uneven=.10, fringe=0)
        drape.over(m, (w/2-.50, -.175, .685), (w/2-.26, -.175, .685), .30, WOOL, np.array(DYE["hide"])*.6, seed+5, r=.075, folds=8., uneven=.5)
        for x in (.05, .16): craft.rope(m, [(x, -.26, h-.10), (x+.01, -.30, h-.35), (x+.05, -.28, h-.62), (x+.07, -.30, h-.55)], .014, TIMBER_, sides=4, col=(.55, .36, .24), tail=False)
    m.solid((0, -.05, h/2), (w, .1, h))
    m.solid((0, -.17, .05), (w, .3, .1))
    return m


def workbench(w=1.9, d=.74, seed=0, vice=True):
    """A Chime-Keepers' bench: old Kothringi slab for a top at .88 on lashed poles, a rail of hooks over it. Its back is y = 0."""
    m, g = Mesh(), np.random.default_rng(seed)
    stones(m, [cuboid((0, -d/2, .78), (w, d, .10), 0)], STONE, .95, .022, .006, g)
    for x in (-w/2+.16, w/2-.16):
        for y in (-.12, -d+.12):
            craft.member(m, (x*1.03, y, 0), (x, y, .78), .10, .10, TIMBER, "beam0", arris=.014)
        craft.member(m, (x, -.12, .30), (x, -d+.12, .30), .07, .07, TIMBER, "beam1", arris=.01)
        craft.turns(m, (x, -d+.12, .30), (0, 0, 1), .10, .10, 4, .012, NEW)
        craft.member(m, (x, -.06, .88), (x, -.06, 1.72), .07, .07, TIMBER, "beam0", arris=.01)
    craft.member(m, (-w/2+.2, -d/2, .30), (w/2-.2, -d/2, .30), .07, .07, TIMBER, "beam0", arris=.01)
    craft.member(m, (-w/2+.05, -.06, 1.66), (w/2-.05, -.06, 1.66), .06, .08, TIMBER, "beam1", arris=.01)
    for i in range(6):
        x = -w/2+.24+(w-.48)*i/5
        craft.member(m, (x, -.08, 1.64), (x, -.19, 1.68), .018, .018, COPPER, "bar", arris=0)
    m.solid((0, -d/2, .44), (w, d, .88))
    return m


def forge(seed=0, top=3.5):
    """An open casting forge: a horseshoe of fieldstone, waist high, with a bed for the fire at (0, 0, .78), .9 wide, a hood of old copper over it on two posts, its flue run up to `top`, and a quench trough."""
    m, g = Mesh(), np.random.default_rng(seed)
    m.add(K.drum(.62, .86, .42, a0=-40, a1=220, seed=seed, moss=.05, foot=False, cap=True, batter=.03))
    ends = [cuboid((.80*math.cos(a), .10*0+.80*math.sin(a), -.05), (.50, .24, .97), a, top=.96) for a in (math.radians(-40), math.radians(220))]
    stones(m, ends, STONE, .84, .035, .015, g)               # a dressed stone closes each end of the ring
    K.disc(m, .66, .76, CLAY, seed=seed, tint=lambda P, s, v: .10+.05*wave(P, .3, seed))
    fires.fire(m, (0, 0, .77), .28, COAL, None, seed=seed)
    stones(m, [cuboid((0, -.62, -.05), (1.15, .42, .74), 0)], STONE, .72, .045, .02, g)
    A = np.linspace(-.15, math.pi+.15, 10)
    P = np.array([[(q*math.cos(a), .12+q*math.sin(a), z+(.05*math.sin(3*a))) for a in A] for q, z in ((1.02, 1.72), (.70, 2.05), (.30, 2.62), (.24, top))])
    v0, v1 = IRON.v("plate", .02), IRON.v("plate", .98)
    U = np.array([[(i*.16, v0+(v1-v0)*j/3) for i in range(10)] for j in range(4)])
    m.grid("KoMetal", P, U, (1., .74, .56))
    for q, z in ((1.025, 1.74), (.705, 2.06), (.305, 2.63), (.25, top-.5)):               # hoops where its sheets lap, and the rivets that hold them
        L_ = [np.array([q*math.cos(a), .12+q*math.sin(a), z+(.05*math.sin(3*a) if z < 3 else 0)]) for a in np.linspace(-.15, math.pi+.15, 12)]
        T.wire(m, L_, .020, col=(.62, .56, .46))
        stones(m, [cuboid(p*[1.01, 1.01, 1]+[0, 0, -.055], (.034, .034, .034), 0) for p in L_], IRON.mat, .8, .012, .001, g)
    m.grid("KoMetal", P*[.97, .97, 1], U, .5, back=True)
    for s in (-1, 1):
        craft.member(m, (s*.98, .05, .8), (s*.98, .05, 1.78), .07, .07, IRON, "bar", arris=.006)
        T.tie(m, (s*.98, .05, 1.7), (0, 0, 1), .05, 3, .012)
    stones(m, [cuboid((1.62, -.3, -.04), (.62, 1.1, .16), 0), cuboid((1.36, -.3, .1), (.12, 1.1, .42), 0), cuboid((1.88, -.3, .1), (.12, 1.1, .42), 0), cuboid((1.62, .2, .1), (.5, .12, .42), 0), cuboid((1.62, -.8, .1), (.5, .12, .42), 0)], STONE, None, .025, .008, g)
    m.solid((1.62, -.3, .26), (.64, 1.1, .52))
    m.solid((0, -.62, .35), (1.15, .42, .7))
    return m


def moulds(n=9, wide=3.2, seed=0):
    """A founder's casting bed: a kerb of stones filled with sand, and the clay moulds of his bells and tubes bedded in it to their shoulders, each bound with cord, a pouring cup in its head."""
    m, g = Mesh(), np.random.default_rng(seed); d = 1.15; k = round(wide/.42)
    C = [cuboid((-wide/2+wide*(i+.5)/k, s*d/2, -.06), (wide/k*.97, .20, g.uniform(.24, .31)), 0, top=.93) for i in range(k) for s in (-1, 1)]+[cuboid((s*(wide/2+.02), y, -.06), (.20, .36, g.uniform(.24, .31)), 0, top=.93) for s in (-1, 1) for y in (-.36, 0, .36)]
    stones(m, C, STONE, tone(g, len(C), .6, .9), .04, .015, g)
    X, Y = np.meshgrid(np.linspace(-wide/2+.05, wide/2-.05, 15), np.linspace(-d/2+.06, d/2-.06, 8)); Z = .15+.05*wave(np.stack([X, Y, 0*X], -1), .5, seed)
    m.grid(CLAY, np.stack([X, Y, Z], -1), np.stack([X, Y], -1)*1.4, np.array([.50, .40, .30])*np.ones((8, 15, 3)), True)
    A = np.linspace(0, math.tau, 15)
    for i in range(n):
        x, y = -wide/2+.30+(wide-.6)*(i % ((n+1)//2)+.25*(i % 2))/max(1, (n+1)//2-.6), (-.26, .24)[i*2//max(n, 1) % 2]+g.uniform(-.05, .05); r, h = g.uniform(.11, .19), g.uniform(.20, .34)
        if i % 3 == 2: r, h = .085, h*1.35          # a tube's mould stands tall
        prof = ((1.06, -.3), (1.05, 0.), (1.0, .35), (.90, .62), (.70, .80), (.50, .88), (.46, 1.0), (.36, 1.02), (.26, .90), (.0, .88)) if i % 3 != 2 else ((1.04, -.3), (1.02, 0.), (1., .5), (.98, .85), (.8, .96), (.72, 1.0), (.5, 1.0), (.42, .92), (.0, .90))
        P = np.array([[(x+q*r*(1+.05*math.sin(a*3+i+z*4))*math.cos(a), y+q*r*math.sin(a), .15+h*z) for a in A] for q, z in prof]); t = np.linspace(.55, 1., len(prof)); t[-3:] = .6, .25, .12
        m.grid(CLAY, P, P[..., :2]*1.7+P[..., 2:]*1.7, t[:, None, None]*np.array([.80, .50, .34])*g.uniform(.75, 1.05)*np.ones((len(prof), 15, 3)), True)
        for z in (.22, .55): craft.rope(m, [(x+1.05*r*(1. if z < .5 or i % 3 == 2 else .94)*math.cos(a), y+1.05*r*(1. if z < .5 or i % 3 == 2 else .94)*math.sin(a), .15+h*z+.006*math.sin(a*2)) for a in A], .008, NEW, sides=4, tail=False)
    m.solid((0, 0, .1), (wide+.2, d+.2, .34))
    return m


def prop(h, w, seed=0, chimes=True):
    """Crooked pit props with a lintel between, w apart, as the miners set them; hung with new chimes by those who live there now."""
    m, g = Mesh(), np.random.default_rng(seed)
    for s in (-1, 1):
        P = [np.array([s*w/2+g.uniform(-.08, .08)*(0 < t < 1), g.uniform(-.06, .06), h*t-.05*(t == 0)]) for t in (0, .35, .7, 1.)]
        P[0][2], P[-1][2] = -.08, h+.02                       # one crooked trunk with its bark off, set on a stone
        craft_root(m, smooth(np.array(P), 2), .118, .100, TIMBER, "beam0", None, .95, seed=seed*2+s, sides=9)
        stones(m, [cuboid((s*w/2, 0, -.06), (.5, .46, .14), g.uniform(0, 1))], STONE, .8, .035, .015, g)
        m.solid((s*w/2, 0, h/2), (.24, .22, h))
    craft.member(m, (-w/2-.35, 0, h+.09), (w/2+.3, .03, h+.09+g.uniform(-.06, .06)), .24, .20, TIMBER, "beam1", arris=.03, seed=seed)
    for s in (-1, 1):
        for q in (-.15, .15):                                # round the lintel on both sides of the post, and round the post's head under it: a lashing goes round wood, never through it
            craft.lashing(m, (s*w/2+q, .01, h+.09), (1, 0, 0), .212, .252, 4, .012, OLD)
        craft.lashing(m, (s*w/2, 0, h-.11), (0, 0, 1), .222, .202, 5, .012, OLD, up=(0, 1, 0))
    if chimes:
        for i in range(3):
            T.tube(m, (w*(-.22+.22*i), -.04, h+.03), .46+.16*((i*2+seed) % 3), .042, seed+i)
    return m


def hoist(h=5.2, reach=2.4, seed=0, drop=3.):
    """A leaning miners' hoist: two legs and a back stay lashed at the head with wire, a wheel, a hook on metal rope, a hand drum between the legs, and beads strung on its stays. The hook hangs at (0, -reach, h-drop)."""
    from lite import hoist as gear
    m, g = Mesh(), np.random.default_rng(seed)
    head = np.array([0, -reach, h])
    for s in (-1, 1):
        a = np.array([s*1.15, .0, -.1])
        craft.member(m, a, head+[s*.10, .05, .25], .24, .26, TIMBER, "beam0", arris=.03, seed=seed)
        stones(m, [cuboid((s*1.15, 0, -.12), (.7, .6, .26), .2*s)], STONE, .8, .05, .02, g)
        m.hull([a+[u, v, 0] for u in (-.15, .15) for v in (-.15, .15)]+[head+[s*.10+u, v, .2] for u in (-.12, .12) for v in (-.12, .12)])
    craft.member(m, (-.86, -.42, .98), (.86, -.42, .98), .12, .12, TIMBER, "beam1", arris=.02)
    for t in (.36,):
        p, q = np.array([-1.15, 0, 0])*(1-t)+head*t, np.array([1.15, 0, 0])*(1-t)+head*t
        craft.member(m, p-[.25, 0, 0], q+[.25, 0, 0], .16, .16, TIMBER, "beam1", arris=.02)
    T.tie(m, head+[0, 0, .05], (0, -.5, 1), .22, 6, .022)
    m.lathe("KoWood", (0, 0, 0), [(.0, 0)]*2, 3) if False else None
    A = np.linspace(0, math.tau, 15)
    c = head+[0, -.02, -.36]
    for r, w in ((.30, .09),):
        P = np.array([[c+[x, q*math.cos(a), q*math.sin(a)] for a in A] for q, x in ((.03, -w/2), (r, -w/2), (r-.05, 0), (r, w/2), (.03, w/2))])
        m.grid("KoWood", P, np.stack(np.broadcast_arrays(A*r/2, np.array([.02, .10, .12, .10, .02])[:, None]+.02), -1), .8)
    craft.member(m, c-[.14, 0, 0], c+[.14, 0, 0], .05, .05, IRON, "bar", arris=0)
    d = np.array([0, -.42, .98])
    P = np.array([[d+[x, q*math.cos(a), q*math.sin(a)] for a in A] for q, x in ((.05, -.57), (.21, -.57), (.21, -.52), (.17, -.50), (.17, .50), (.21, .52), (.21, .57), (.05, .57))])
    m.grid("KoMetal", P, np.stack(np.broadcast_arrays(A*.2, np.linspace(.55, .98, 8)[:, None]), -1), (.9, 1, .9))
    for s in (-1, 1):
        for a in (.4, 1.97, 3.54, 5.11):
            craft.member(m, d+[s*.72, 0, 0], d+[s*.72, .46*math.cos(a), .46*math.sin(a)], .05, .05, TIMBER, "beam0", arris=.006)
    hook = np.array([0, -reach-.32, h-drop])
    T.wire(m, [d+[0, -.12, .12], c+[0, .22, .22], c+[0, 0, .31], c+[0, -.22, .22], c+[0, -.30, 0], hook+[0, 0, .08]], .02)
    for a, b in zip(*(lambda Q: (Q, Q[1:]))([hook+[0, .11*math.sin(t), .10*math.cos(t)] for t in np.linspace(0, 4.4, 7)])):
        craft.member(m, a, b, .035, .035, IRON, "bar", arris=0)
    for s in (-1, 1):
        T.string(m, head+[s*.05, .1, .15], (s*2.1, 3.4, .1), .05, .24, seed+s+5, (.03, .05), .016)
        craft.member(m, (s*2.1, 3.45, -.3), (s*2.1, 3.3, .35), .12, .12, IRON, "bar", arris=.01)
    return m


def stall(w=2.4, d=1.1, seed=0):
    """A Chime-Keepers' counter: reed mat front, plank top at .92, a shade of dyed cloth on two bent poles, a rail over it to hang wares from. The buyer stands toward -y."""
    from lite import wares
    from sheets import cloth as clothes
    m, g = Mesh(), np.random.default_rng(seed)
    cover.boards(m, (-w/2, -d/2), (1, 0), (0, 1), w, d*.62, .92, TIMBER, wide=.22, thick=.05)
    for x in (-w/2+.08, w/2-.08):
        for y in (-d/2+.06, d*.10):
            craft.member(m, (x, y, 0), (x, y, .87), .08, .08, TIMBER, "beam0", arris=.012)
    cover.mat(m, (-w/2+.06, -d/2+.02), (w/2-.06, -d/2+.02), .06, .80, NEW)
    P = {}
    for s in (-1, 1):
        L = [np.array([s*(w/2+.05), d*.45, -.1]), np.array([s*(w/2+.10), d*.42, 1.4]), np.array([s*(w/2+.04), d*.1, 2.35]), np.array([s*(w/2-.02), -d*.75, 2.45])]
        P[s] = L
        for a, b in zip(L, L[1:]):
            craft.member(m, a, b, .07, .07, TIMBER, "beam0", arris=.012)
    craft.member(m, P[-1][3], P[1][3], .06, .06, TIMBER, "beam1", arris=.01)
    craft.member(m, P[-1][2], P[1][2], .06, .06, TIMBER, "beam1", arris=.01)
    m.solid((0, -d*.19, .46), (w, d*.62, .92))
    return m, [P[-1][3], P[1][3], P[1][2]+[0, .25, .06], P[-1][2]+[0, .25, .06]]

"""Fixed furniture of the Kothringi and the Chime-Keepers: what nobody holds and what sets their rooms apart. Every top is sized to the held things that lie on it.

What was tried first: the held stone benches, beds and hearths are Nordic or Imperial and square; the held weapon rack and work table are used where a
straight wall takes them. A round room has no straight wall, so its hearth, shelf, bunk and bench are cut to the curve here."""
import math

import numpy as np

from ko_base import (CLAY, COPPER, EMBER, FIELD, IRON, LAMP, NEW, OLD, PAVE, ROCK, STONE, TIMBER, Mesh, arch, craft, cuboid, heap, skin, stones, tone, wave)  # noqa: F401
import ko_metal as T
import ko_stone as K
from lite import cover


def hearth(r=.62, seed=0, pot=False, cold=False):
    """A round hearth of set stones in the middle of a floor, a bed of ash in it; pot: a copper crane over it with a chain's hook at (0, 0, 1.02). Its fire is at z = .10."""
    m, g = Mesh(), np.random.default_rng(seed)
    n = round(math.tau*r/.36)
    C = [cuboid((r*q*math.cos(a), r*q*math.sin(a), -.06), (g.uniform(.20, .34), math.tau*r/n*g.uniform(.84, 1.02), g.uniform(.20, .36)), a+g.uniform(-.16, .16), lean=(g.uniform(-.05, .05), g.uniform(-.04, .04)), top=g.uniform(.72, .95)) for a in np.linspace(0, math.tau, n+1)[:-1] for q in (g.uniform(.97, 1.05),)]
    soot = np.outer(g.uniform(.34, .80, n), (1., .97, .92))    # no two alike, and fire-blackened as each stood to the flame
    stones(m, C, STONE, soot, .055, .028, g, skip=(0,))
    A = np.linspace(0, math.tau, 13)
    P = np.array([[(q*math.cos(a), q*math.sin(a), z+.02*wave(np.array([q*math.cos(a), q*math.sin(a), 0.]), .2, seed)) for a in A] for q, z in ((r*.92, .04), (r*.5, .08), (0., .10))])
    m.grid(CLAY, P, P[..., :2]/4, .10 if not cold else .32)
    if not cold:                                             # what burns: round billets laid to one middle, charred to their hearts, on a bed of coals
        import ko_green
        for i in range(8):                                   # split billets and round ones, bark on, burnt black where they meet
            a = i*math.tau/8+.5*g.random()
            d, e = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            hi, L_ = .19+.045*(i % 3), r*g.uniform(.66, .86)
            P = np.array([d*(.02+(L_-.02)*t)+e*.025*math.sin(t*4+i)+[0, 0, hi+(.10-hi)*t] for t in np.linspace(0, 1, 7)])
            q, k_ = g.uniform(.034, .052), 9
            A_, R_ = np.linspace(0, math.tau, k_+1), g.uniform(.80, 1.14, k_)
            R_ = np.r_[R_, R_[0]]
            split = np.where(np.cos(A_-i*2.1) > .45, .62, 1.)
            Q = np.array([p+q*(1-.12*(1-t))*((R_*split*(1+.10*np.sin(A_*4+t*9+i)))[:, None]*(np.cos(A_)[:, None]*e+np.sin(A_)[:, None]*[0, 0, 1.])) for p, t in zip(P, np.linspace(0, 1, 7))])
            v0, v1 = TIMBER.v("beam0", .05), TIMBER.v("beam0", .95)
            char = np.array([.05, .07, .12, .26, .46, .56, .60])[:, None, None]*np.array([1., .86, .72])*np.ones((7, k_+1, 3))
            m.grid(TIMBER.mat, Q, np.stack(np.broadcast_arrays((np.linspace(0, L_, 7)*.6+i*.3)[:, None], (v0+(v1-v0)*np.linspace(0, .5, k_+1))[None]), -1), char)
            for end, c_ in ((0, .05), (-1, .62)):
                o = Q[end][:-1]
                m.poly(TIMBER.mat, o if end else o[::-1], [(.02*math.cos(b), v0+.02+.02*math.sin(b)) for b in A_[:-1]], c_)
                m.poly(TIMBER.mat, o[::-1] if end else o, [(.02*math.cos(b), v0+.02+.02*math.sin(b)) for b in A_[:-1]], c_)
        B_ = np.array([[(q*math.cos(b), q*math.sin(b), z+.012*math.sin(b*5+q*20)) for b in np.linspace(0, math.tau, 15)] for q, z in ((r*.78, .055), (r*.55, .105), (r*.28, .135), (0., .145))])
        m.grid(EMBER, B_, B_[..., :2]/.8, 1.)
        heap(m, (0, 0, .09), r*.66, .06, 30, g, (.035, .075), mat=CLAY, bevel=.014, col=(.12, .10, .095))
    else:                                                    # what went out five hundred years ago: ends of billets in a heap of ash
        for i in range(4):
            a = i*1.7+g.random()
            d = np.array([math.cos(a), math.sin(a), 0])
            craft.member(m, d*g.uniform(.05, .16)+[0, 0, .13], d*r*g.uniform(.45, .7)+[0, 0, .10], .075, .06, TIMBER, "beam0", arris=.02, seed=i, col=.22)
        heap(m, (0, 0, .06), r*.62, .10, 22, g, (.05, .12), mat=CLAY, bevel=.02, col=(.30, .29, .28))
    if pot:                                                  # nobody holds a pot of the Kothringi's copper; the station that cooks is the game's, put here at the intake
        q = [(.0, 0), (.10, .010), (.155, .055), (.178, .12), (.163, .185), (.140, .208), (.155, .226)]
        m.lathe("KoMetal", (0, 0, .60), q, 14, .82 if not cold else .7)
        m.lathe("KoMetal", (0, 0, .60), [(.0, .012), (.095, .02), (.148, .06), (.170, .12), (.156, .185), (.133, .208), (.150, .226)], 14, .40)
        P_, U_, C_, N_ = m.parts["KoMetal"][-1]
        m.parts["KoMetal"][-1] = (P_[:, ::-1], U_[:, ::-1], C_[:, ::-1], -N_[:, ::-1])          # its inside
        m.lathe("KoMetal", (0, 0, .605), [(.0, .15), (.16, .155)], 14, .22 if cold else .36)
        A_ = np.linspace(0, math.pi, 8)
        craft.rope(m, [(.155*math.cos(t), 0, .81+.22*math.sin(t)) for t in A_], .010, T.WIRE, sides=4, tail=False)
        for s in (-1, 1):
            craft.member(m, (s*(r+.12), 0, -.05), (s*(r+.02), 0, 1.36), .05, .05, IRON, "bar", arris=.004)
        craft.member(m, (-r-.16, 0, 1.36), (r+.16, 0, 1.36), .05, .05, IRON, "bar", arris=.004)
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


def rack(w=1.8, h=1.75, seed=0):
    """Pegs of copper in two carved boards on a wall (y = 0): takes held swords, axes and shields hung flat, a spear upright in its foot."""
    m = Mesh()
    for z in (.62, h-.18):
        craft.member(m, (-w/2, -.04, z), (w/2, -.04, z), .07, .16, TIMBER, "beam0", up=(0, 0, 1), arris=.01)
        for i in range(max(3, round(w/.42))):
            x = -w/2+.18+(w-.36)*i/max(1, round(w/.42)-1)
            craft.member(m, (x, -.06, z), (x, -.24, z+.05), .028, .028, COPPER, "bar", arris=.003)
    craft.member(m, (-w/2, -.17, .05), (w/2, -.17, .05), .30, .10, TIMBER, "beam1", arris=.012)
    for s in (-1, 1):
        craft.member(m, (s*(w/2-.10), -.045, 0), (s*(w/2-.10), -.045, h), .10, .09, TIMBER, "beam1", arris=.01)
        craft.hoop(m, (s*(w/2-.10), -.045, h-.05), (0, 0, 1), .11, .10, .05, COPPER, "strap")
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
    stones(m, [cuboid((0, -.62, -.05), (1.15, .42, .74), 0)], STONE, .72, .045, .02, g)
    A = np.linspace(-.15, math.pi+.15, 10)
    P = np.array([[(q*math.cos(a), .12+q*math.sin(a), z+(.05*math.sin(3*a))) for a in A] for q, z in ((1.02, 1.72), (.70, 2.05), (.30, 2.62), (.24, top))])
    v0, v1 = IRON.v("plate", .02), IRON.v("plate", .98)
    U = np.array([[(i*.16, v0+(v1-v0)*j/3) for i in range(10)] for j in range(4)])
    m.grid("KoMetal", P, U, (1., .74, .56))
    for q, z in ((1.025, 1.74), (.705, 2.06), (.305, 2.63), (.25, top-.5)):               # hoops where its sheets lap, and the rivets that hold them
        L_ = [np.array([q*math.cos(a), .12+q*math.sin(a), z+(.05*math.sin(3*a) if z < 3 else 0)]) for a in np.linspace(-.15, math.pi+.15, 14)]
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
    """A casting floor's clay moulds, whole and broken open, in two rows: half cylinders for tubes, one round for a small bell."""
    m, g = Mesh(), np.random.default_rng(seed)
    for i in range(n):
        x, y = -wide/2+wide*(i % 5+.5)/5+g.uniform(-.08, .08), (i//5)*1.0+g.uniform(-.1, .1)
        L, r, yaw = g.uniform(.6, 1.), g.uniform(.10, .15), math.pi/2+g.uniform(-.2, .2)
        op = False                                           # each is bound shut on its casting: a bar lying in an open one would look like a thing to take
        A = np.linspace(-.35, math.pi+.35, 9)
        d, q = np.array([math.cos(yaw), math.sin(yaw), 0]), np.array([-math.sin(yaw), math.cos(yaw), 0])
        c = np.array([x, y, 0.])
        c0 = np.array([.80, .60, .46])*g.uniform(.7, 1.)
        P = np.array([[c+d*s*L/2+q*r*math.cos(a)+[0, 0, r*(.35+math.sin(a)*(.35 if op else 1.))] for a in A] for s in (-1, -.94, .94, 1)])
        P[[0, 3]] = P[[0, 3]]*.0+(c+d*np.array([-1, 1])[:, None]*L/2)[:, None]+(P[[0, 3]]-(c+d*np.array([-1, 1])[:, None]*L/2)[:, None])*.82
        m.grid(CLAY, P, np.stack(np.broadcast_arrays(np.arange(9)*.02, np.arange(4)[:, None]*.08), -1)[..., ::-1], c0)
        for s, k in ((-1, 0), (1, 3)):
            pts = list(P[k])
            m.poly(CLAY, pts, None, c0*.6)
            m.poly(CLAY, pts[::-1], None, c0*.6)
        for s in (-1, 1):
            m.quad(CLAY, *([c+q*s*r-d*L/2, c+q*s*r+d*L/2, c+q*s*r+d*L/2+[0, 0, r*.36], c+q*s*r-d*L/2+[0, 0, r*.36]] if s < 0 else [c+q*s*r+d*L/2, c+q*s*r-d*L/2, c+q*s*r-d*L/2+[0, 0, r*.36], c+q*s*r+d*L/2+[0, 0, r*.36]]), None, c0*.8)
        if op:
            craft.member(m, c-d*L*.42+[0, 0, r*.72], c+d*L*.42+[0, 0, r*.72], r*.7, r*.35, COPPER, "strap", arris=.006)
    return m


def prop(h, w, seed=0, chimes=True):
    """Crooked pit props with a lintel between, w apart, as the miners set them; hung with new chimes by those who live there now."""
    m, g = Mesh(), np.random.default_rng(seed)
    for s in (-1, 1):
        P = [np.array([s*w/2+g.uniform(-.08, .08)*(0 < t < 1), g.uniform(-.06, .06), h*t-.05*(t == 0)]) for t in (0, .35, .7, 1.)]
        for a, b in zip(P, P[1:]):
            craft.member(m, a-(b-a)*.06, b+(b-a)*.06*(b[2] < h-.1), .21, .19, TIMBER, "beam0", arris=.03, seed=seed)
        stones(m, [cuboid((s*w/2, 0, -.06), (.5, .46, .14), g.uniform(0, 1))], STONE, .8, .035, .015, g)
        m.solid((s*w/2, 0, h/2), (.24, .22, h))
    craft.member(m, (-w/2-.35, 0, h+.09), (w/2+.3, .03, h+.09+g.uniform(-.06, .06)), .24, .20, TIMBER, "beam1", arris=.03, seed=seed)
    for s in (-1, 1):
        for q in (-.15, .15):                                # round the lintel on both sides of the post, and round the post's head under it: a lashing goes round wood, never through it
            craft.lashing(m, (s*w/2+q, .01, h+.09), (1, 0, 0), .212, .252, 4, .012, OLD)
        craft.lashing(m, (s*w/2, 0, h-.11), (0, 0, 1), .222, .202, 5, .012, OLD, up=(0, 1, 0))
    if chimes:
        for i in range(3):
            T.tube(m, (w*(-.22+.22*i), -.04, h-.02), .42+.13*((i*2+seed) % 3), .026, seed+i)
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
    P = np.array([[d+[x, q*math.cos(a), q*math.sin(a)] for a in A] for q, x in ((.17, -.55), (.17, .55))])
    m.grid("KoMetal", P, np.stack(np.broadcast_arrays(A*.2, np.array([.55, .98])[:, None]), -1), (.9, 1, .9))
    for s in (-1, 1):
        for a in (.4, 1.97, 3.54, 5.11):
            craft.member(m, d+[s*.72, 0, 0], d+[s*.72, .46*math.cos(a), .46*math.sin(a)], .05, .05, TIMBER, "beam0", arris=.006)
    hook = np.array([0, -reach-.32, h-drop])
    T.wire(m, [d+[0, -.12, .12], c+[0, .22, .22], c+[0, 0, .31], c+[0, -.22, .22], c+[0, -.30, 0], hook+[0, 0, .2]], .02)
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

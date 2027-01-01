"""The hall of raised swords: pairs of curved stone blades that meet overhead the whole length of a paved way, and at its end the knights' long barracks,
barred from outside in the year of the Flu. Behind the barracks' end wall is their captain's tomb. Kothringi."""
import math

import numpy as np

import ko_deep as Q
import ko_carve as V
import ko_dress as X
import ko_gear as G
import ko_green as L_
import ko_metal as T
import ko_stone as K
from ko_base import COPPER, FIELD, IRON, MOON, PAVE, ROCK, STONE, TIMBER, Mesh, arch, box, craft, cuboid, heap, skin, stones, tone, wave
from site_ import D, FOOT, LOW, Scene, Space, piece

STEP, HALF, H = 5.2, 5.4, 10.5
N = 5
BY = 13.5                                                # the barracks' front
L, W, WALL = 15.6, 5.6, 1.9


def ground(x, y):
    n = .16*wave(np.stack([x, y, 0*x], -1), 6., 9)
    on = np.clip((np.abs(x)-HALF-1.2)/3, 0, 1)
    end = np.clip((np.abs(y-3)-22)/6, 0, 1)
    k = np.maximum(on, end)
    return .9+(n-.75*np.clip((np.hypot(x*.9, (y-2)*.7)-15)/14, 0, 1))*k


def paving():
    m = Mesh()
    f = lambda x, y: np.stack([x, y, .03*wave(np.stack([x, y, 0*x], -1), 1.6, 4)*0+.02+0*x], -1)
    skin(m, PAVE, box(-2.7, -2.6, 2.7, 2.6), f, 1.3, tint=lambda P, s, z: .86+.12*wave(P, 1.9, 2))
    g = np.random.default_rng(2)
    C = [cuboid((s*2.86, -2.6+5.2*(i+.5)/6, -.2), (.34, .84, .30), 0) for s in (-1, 1) for i in range(6)]
    stones(m, C, STONE, tone(g, len(C), .7, .95), .04, .015, g, skip=(0,))
    m.solid((0, 0, -.18), (5.9, 5.2, .4))
    return m


def ridge():
    """One length of the stone ridge along the tips, with strips of old copper hung under it."""
    m, g = Mesh(), np.random.default_rng(6)
    C = [cuboid((0, -STEP/2+STEP*(i+.5)/4, -.26), (.62, STEP/4-.02, .52), 0, top=.7) for i in range(4)]
    stones(m, C, STONE, tone(g, 4, .8, 1.), .05, .012, g)
    for i in range(6):
        y = -STEP/2+STEP*(i+.5)/6
        craft.member(m, (0, y, -.24), (g.uniform(-.05, .05), y, -1.2-g.uniform(0, .9)), .13, .012, COPPER, "strap", up=(1, 0, 0), arris=0)
    m.add(T.cluster(6, 1.7, .2, 4), (0, 0, -.24))
    for x in (-.17, .17):                                    # the two great wires it lies on, from point to point, and a strap of copper at every joint
        T.wire(m, [(x, -STEP/2-.25, -.27), (x, 0, -.30), (x, STEP/2+.25, -.27)], .035)
    for i in range(5):
        craft.hoop(m, (0, -STEP/2+STEP*i/4*.98+.05, 0), (0, 1, 0), .60, .60, .09, COPPER, "strap")
    m.solid((0, 0, 0), (.6, STEP, .5))
    return m


def shell(inside):
    """The barracks: a long low hall under one round vault, its outer roof of lapped slabs."""
    m = Mesh()
    if inside:
        path = Q.line((0, 0, 0), (0, L, 0))
        holes = [dict(side=s, s=y, w=.8, h=1.05, z=1.0, kind="window", depth=.42, day=True) for s in "lr" for y in (3.2, 8.0, 12.8)]
        m.add(Q.gallery(path, W, WALL, holes, rib=5.2, seed=8, moss=.03, rough=.04)[0])
        return m
    R = W/2+.8
    for s in (-1, 1):
        w = K.wall(L, WALL+.5, .8, [dict(x=x, w=.8, h=1.05, z=1.0) for x in (-4.6, .2, 5.0)], seed=5+s, side="out", moss=.4, cap=False, ends=False)
        m.add(w, (s*(R-.4), L/2, 0), s*math.pi/2)
    A = np.linspace(0, math.pi, 13)
    g = np.random.default_rng(3)
    C = []
    for i, (a, b) in enumerate(zip(A, A[1:])):
        am = (a+b)/2
        n = 11
        for j in range(n):
            y = L*(j+.5+(.5 if i % 2 else 0)*0)/n
            q = R*1.02+.05*(j % 2)
            c = np.array([-q*math.cos(am), y, WALL+.35+q*.86*math.sin(am)])
            tx, nx = np.array([math.sin(am), 0, .86*math.cos(am)]), np.array([-.86*math.cos(am), 0, math.sin(am)])
            M = np.stack([tx/np.linalg.norm(tx), [0, 1, 0], nx/np.linalg.norm(nx)], 1)
            k = cuboid((0, 0, -.06), (2*R*math.sin((b-a)/2)*1.22, L/n*1.04, .16), 0)
            C.append(k @ M.T+c)
        m.hull([(-R*math.cos(v)*o, y, WALL+.35+R*.86*math.sin(v)*o) for v in (a, b) for y in (0, L) for o in (1., .85)])
    vault = lambda y, v: np.stack([-R*np.cos(v), y, WALL+.35+R*.86*np.sin(v)], -1)          # the vault the slabs lie on, and the gable at its far end
    skin(m, STONE, box(0, 0, L, math.pi), vault, xs=np.linspace(0, L, 5), zs=A, col=.45)
    m.add(K.wall(2*R, WALL+.35+R*.86, .5, top=lambda x: WALL+.30+.86*np.sqrt(np.maximum(R*R-np.asarray(x)**2, 0)), seed=9, side="out", moss=.45, cap=False, ends=False), (0, L-.2, 0), math.pi)
    col = tone(g, len(C), .62, .92)*(1-.25*np.clip(wave(np.array([c.mean(0) for c in C]), 2.2, 4), 0, 1)[:, None]*np.array([.7, .3, 1.]))
    stones(m, C, STONE, col, .04, .03, g, skip=(0,))
    return m


def front():
    m = K.wall(W+3.4, 6.2, 1., [dict(x=0, w=1.5, h=2.5)], top=lambda x: np.maximum(2.6, 6.2-np.floor((np.abs(np.asarray(x))/.6)**1.25)*.42), near=True, seed=15, moss=.4)
    for x, z, c, s in ((-1.55, 3.6, "wind", 1.1), (0, 4.5, "wave1", 1.3), (1.55, 3.6, "wind", 1.1), (-2.6, 1.6, "tri0", .9), (2.6, 1.6, "tri2", .9)):
        K.disc_cut(m, (x, -.71, z), (0, -1, 0), s, c)
    L_.flat(m, (-4.4, -.62), (4.4, -.62), 0, 2.9, root=1.2, high=2.8, wide=1.8, seed=3)
    L_.flat(m, (-4.4, -.62), (4.4, -.62), 0, 2.9, root=7.8, high=2.3, wide=1.6, seed=5)
    for s in (-1, 1):                                     # the brackets for a bar, on the outside
        for p, q in (((s*1.0, -.55, 1.18), (s*1.0, -.86, 1.18)), ((s*1.0, -.86, 1.14), (s*1.0, -.86, 1.42))):
            craft.member(m, p, q, .09, .07, IRON, "bar", arris=.006)
    return m


def models():
    piece("Paving", paving)
    piece("Blade", lambda: sword(1), big=True)
    piece("Blade2", lambda: sword(5), big=True)
    piece("BladeBroken", lambda: sword(3, .46))
    piece("Ridge", ridge)
    piece("BladeTip", fallen)
    piece("KnightsFront", front, big=True)
    piece("KnightsRoof", lambda: shell(False), big=True)
    piece("KnightsIn", lambda: shell(True), big=True)
    piece("KnightsEnds", ends)
    piece("DoorOld", lambda: K.leaf(1.5, 2.48, seed=4))
    piece("Bar", bar)
    piece("Bunk0", lambda: G.bunk(seed=0)); piece("Bunk1", lambda: G.bunk(seed=1)); piece("Bunk2", lambda: G.bunk(seed=2, head=-1))
    piece("Rack", lambda: G.rack(1.7))
    piece("HearthPot", lambda: G.hearth(.7, 3, True))
    def tombdome():
        m = K.drum(2.9, 2.35, .5, holes=[dict(a=-90, w=1.2, h=2.05)], side="in", seed=9, moss=.03).add(K.corbel(2.9, 2.35, 1.85, 9, side="in", seed=3)).add(K.string(2.9, 2.36, 4)).add(K.disc(Mesh(), 3.1, 0, seed=4, near="body"))
        for z, n, dip in ((2.62, 10, .16), (3.22, 8, .14)):          # glass strung on cord from peg to peg round the rings, like a night sky
            q = 2.9*math.sqrt(max(0, 1-((z-2.35)/1.85*.985)**2.1))-.05; A = np.linspace(0, math.tau, n+1)
            for i, (a, b) in enumerate(zip(A, A[1:])):
                p, r_ = (np.array([q*math.cos(t), q*math.sin(t), z]) for t in (a, b)); craft.member(m, p*[1.06, 1.06, 1], p*[.985, .985, 1], .03, .03, TIMBER, "beam0", arris=.004)
                T.string(m, p, r_*1., dip, .13, i+int(z*9), (.011, .019), .004, dull=True)
        return m
    piece("TombDome", tombdome, big=True)
    piece("TombDoor", lambda: tombdoor())
    def captain():
        """His coffin: the lid is hollowed like a bed, and he lies on it in his mail with both hands on his sword, cut from the one stone (ko_sculpt.py)."""
        import ko_sculpt
        m, g = G.bier(seed=2, lid="shut"), np.random.default_rng(12)
        L_, w_, z_ = 2.30, 1.05, .865
        C = []
        for s in (-1, 1):                                    # the rim he lies within: worn blocks, longer and shorter
            E = np.linspace(-L_/2, L_/2, 8)+np.r_[0, g.uniform(-.05, .05, 6), 0]
            C += [cuboid(((x0+x1)/2, s*(w_/2-.045), z_-.02), (x1-x0-.006, .09, .075*g.uniform(.85, 1.1)), 0) for x0, x1 in zip(E, E[1:])]
            C += [cuboid((s*(L_/2-.045), y, z_-.02), (.09, .285, .075*g.uniform(.85, 1.1)), 0) for y in (-.29, 0, .29)]
        stones(m, C, STONE, tone(g, len(C), .84, 1.), .016, .004, g)
        ko_sculpt.put(m, "captain", (.02, 0, z_-.005), col=np.array([.74, .72, .66]))
        return m
    piece("CaptainBier", captain, big=True)
    piece("TombDress", tombdress, big=True); piece("BarracksDress", barracksdress, big=True)
    piece("Cairn4", lambda: K.cairn(1.7, "hive", 4, 26, True, .46))
    piece("ShelfC2", lambda: G.curved_shelf(2.9, -32, 32, (.8, 1.3)))
    piece("Rubble", lambda: (lambda m: (heap(m, (0, 0, 0), 1.7, .5, 22, np.random.default_rng(3), (.16, .6)), m)[1])(Mesh()))
    piece("Lamp2", lambda: T.lamp(2, .8)[0])


def sword(seed, upto=1.):
    m = K.blade(H, HALF+.42, 1.9, .95, seed, upto)
    L_.flat(m, (-.75, -.46), (.75, -.46), 0, 5.0, root=.4+.1*seed, high=3.4+.25*seed, wide=1.2, seed=seed)
    L_.flat(m, (.7, .46), (-.7, .46), 0, 5.0, root=.7, high=2.6, wide=1.1, seed=seed+7)
    return m


def fallen():
    m = Mesh()
    b = K.blade(H*.56, 1.4, 1.2, .55, 7)
    for mat, rows in b.parts.items():
        for P, UV, C, Nn in rows:
            R = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])
            m._put(mat, P @ R.T+[0, 0, .14], UV, C, Nn @ R.T)
    m.hull([(x, y, z) for x in (-.6, 1.6) for y in (0, H*.5) for z in (0, .6)])
    return m


def ends():
    """The two end walls of the hall's inside: the door scored with marks, and the captain's door of stone."""
    m = Mesh()
    top = lambda x: WALL+np.sqrt(np.maximum((W/2+.1)**2-np.asarray(x)**2, .01))
    m.add(K.wall(W+.1, 4.8, .5, [dict(x=0, w=1.5, h=2.5)], top=top, near=True, seed=5, side="out", moss=.02, cap=False, ends=False), (0, -.0, 0), math.pi)
    m.add(K.wall(W+.1, 4.8, .5, [dict(x=0, w=1.2, h=2.05)], top=top, near=True, seed=6, side="out", moss=.02, cap=False, ends=False), (0, L, 0), 0)
    K.disc_cut(m, (0, L-.36, 3.1), (0, -1, 0), 1.2, "wind")
    return m


WAX = ((-1.02, -.02, .17), (.92, -.02, .17), (-1.5, .9, .03), (1.42, 1.2, .03), (.1, -.03, .17))
DISHES = ((-.55, -.06, .17, -110), (1.16, -.42, .03, 200), (-1.35, -.35, .03, -40), (.48, 2.64, 1.325, -100), (-.72, 2.56, .825, -80))


def tombdress():
    """Glass in the rings of the dome like a night sky, the kings' black stone low on one side, a ring cut in the floor, wax on the step."""
    m, g = Mesh(), np.random.default_rng(8)
    C = []
    for row, (z, h) in enumerate(((0, .62), (.63, .52))):
        for i in range(5-row):
            b = (-22+17*i+8*row)*D
            C.append(cuboid((2.92*math.cos(b), 2.92*math.sin(b), z), (.42, .84, h), b, top=.985))
    stones(m, C, STONE, np.array([.50, .51, .52])*g.uniform(.8, 1.1, len(C))[:, None], .035, .008, g)
    for i, b in enumerate((-13, 4, 21)):
        K.disc_cut(m, (2.695*math.cos(b*D), 2.695*math.sin(b*D), .33), (-math.cos(b*D), -math.sin(b*D), 0), .46, ("ring0", "wave0", "ring0")[i], col=.32)
    X.litter(m, (0, -1.6, .012), 3.2, 1.8, 50, 9)
    for i, a in enumerate((-70, -112, -125, 60, 118)):
        X.sprout(m, (2.74*math.cos(a*D), 2.74*math.sin(a*D), 0), .28, i, (-math.cos(a*D), -math.sin(a*D)))
    k = 26
    R_ = [cuboid((1.62*math.cos(q), .55+1.62*math.sin(q), -.17), (.26, math.tau*1.62/k*.97, .20), q) for q in np.linspace(0, math.tau, k+1)[:-1]]
    stones(m, R_, STONE, tone(g, k, .8, 1.), .02, .006, g)
    for i, (x, y, z) in enumerate(WAX):
        X.wax(m, (x, y, z), 6, i+20, .10)
    for x, y, z, a in DISHES: X.claylamp(m, (x, y, z), a*D)
    T.targe(m, (0, 2.79, 1.98), (0, -1, 0), .44)
    for s in (-1, 1):                                        # two copper dishes on their chains beside the coffin
        m.add(T.lamp(5+s, .9)[0], (s*1.55, .9, 3.0)); T.wire(m, [(s*1.55, .9, 3.0), (s*1.55, .9, 3.72)], .009, sides=3)
    X.litter(m, (0, -.55, .012), 2.6, .8, 45, 12); X.litter(m, (0, -.05, .17), 1.9, .25, 40, 13)
    for i in range(7): X.bunch(m, (-.62+.2*i+.03*math.sin(i*5), -.04, .30), .16, .07, i, .9) if i % 3 == 1 else None
    return m


def barracksdress():
    """What time has let in and what the sick were given: roots through the vault, blankets on the bunks, cold lamps, leaves of wax, tallies cut in the wall."""
    m, g = Mesh(), np.random.default_rng(4)
    top = lambda x: WALL+math.sqrt((W/2)**2-x*x)+.10
    for s in (-1, 1):
        for j, y in enumerate((1.75, 4.95, 6.95 if s < 0 else 7.15, 10.0, 13.5)):
            if (s, j) in ((-1, 2), (1, 3)):
                continue
            blanket(m, (s*(W/2-.51), y+g.uniform(-.2, .2), .50), g.uniform(.9, 1.3), ("hide", "blue", "red")[int(g.integers(3))], s, int(g.integers(99)))
    from lite import drape as DP
    from ko_base import DYE, WOOL
    for s, j, y, c, q in ((1, 0, 1.75, "hide", .62), (-1, 1, 4.95, "red", .55), (1, 1, 4.95, "blue", .5), (-1, 3, 10.0, "hide", .6), (1, 2, 7.15, "red", .46), (1, 4, 13.5, "hide", .6)):      # a cloak or a rag thrown over the bunk's head by whoever lay down there last
        x, yh = s*(W/2-.51), y-s*1.13
        DP.over(m, (x-.26, yh, .965), (x+.24, yh, .965), q, WOOL, np.array(DYE[c])*.55, j*3+int(s > 0), r=.135, folds=11., uneven=.45, fringe=.07)
    for s, y, c, k in ((1, 5.5, "hide", 1), (-1, 5.6, "blue", 2), (1, 14.5, "hide", 3), (-1, 10.6, "red", 4)):                    # cloaks on pegs between the windows
        x = s*(W/2-.03)
        craft.member(m, (x-s*.03, y-.34, 1.72), (x-s*.03, y+.34, 1.72), .05, .11, TIMBER, "beam1", arris=.01)
        for q in (-.2, .2): craft.member(m, (x-s*.05, y+q, 1.72), (x-s*.17, y+q, 1.76), .032, .032, TIMBER, "beam0", arris=.006)
        DP.curtain(m, (x-s*.14, y-.27, 1.745), (x-s*.14, y+.05, 1.745), 1.05, WOOL, np.array(DYE[c])*.5, folds=13., deep=.075, seed=k, gather=.10, out=(-s, 0, 0))
    for s in (-1, 1):
        for y, z in ((.28, 2.5), (3.95, 2.1), (9.0, 2.0), (15.3, 2.4)): X.web(m, (s*(W/2+.05), y, z), (0, 1 if y < 9 else -1, .1), (-s*.5, .2, -.9), .55, int(y*3)+s+1)
    for y in (2.6, 7.8, 13.0):
        l, _ = T.lamp(int(y), .8)
        m.add(l, (0, y, 3.9))
        T.wire(m, [(0, y, 3.9), (0, y, 4.78)], .010, sides=3)
    for i, (x, y, z) in enumerate(((-2.7, 3.2, .98), (2.7, 8.0, .98), (-2.3, 9.0, .03), (2.2, 5.9, .03))):
        X.wax(m, (x, y, z), 5, i+3, .12)
    for s in (-1, 1):                                        # the last straw of the bunks, and what has been trodden off them
        for j, y in enumerate((1.75, 4.95, 6.95 if s < 0 else 7.15, 10.0, 13.5)):
            if (s, j) not in ((-1, 2), (1, 3)):
                X.straw(m, (s*(W/2-.51), y, .50), .8, 1.8, 190, j+7*s+20); X.straw(m, (s*(W/2-.55), y+.5*(j % 3-1), .53), .5, .7, 150, j+7*s+40); X.straw(m, (s*(W/2-.95), y+.3, .25), .25, 1.2, 40, j+7*s+80)
                X.straw(m, (s*(W/2-1.25), y, .02), .8, 2.0, 110, j+7*s+60)
    X.litter(m, (0, 1.6, .012), 3.8, 2.8, 300, 5); X.litter(m, (0, 8., .012), 3.2, 13., 200, 6)
    for i, (x, y) in enumerate(((-2.6, .5), (2.6, .9), (-2.6, 3.4), (2.6, 6.0), (-2.6, 8.6), (2.6, 12.2), (-2.62, 14.8))):
        X.sprout(m, (x, y, 0), .30+.05*(i % 3), i, (-x/2.6, 0))
    for i in range(23):                                     # days, cut in fives beside the door
        x = -1.9+.055*(i % 5)+.42*(i//5 % 3)
        m.beam(STONE, (x, .30, 1.45-.32*(i//15)), (x+.01, .30, 1.65-.32*(i//15)), .014, .012, .30)
    return m


def blanket(m, at, L, colour, s, seed):
    """The blanket of a stone bunk, somebody's last, turned back at its head and hanging over the side toward the way."""
    from lite import drape
    from ko_base import DYE, WOOL
    drape.blanket(m, (at[0], at[1], at[2]+.03), 1.9, .86, WOOL, np.array(DYE[colour])*.72, min(.95, L/1.4), .30, math.pi/2 if s < 0 else -math.pi/2, seed, both=False)


def bar():
    m = Mesh()
    craft.member(m, (-1.35, 0, 0), (1.45, 0, .06), .17, .19, TIMBER, "beam0", arris=.02)
    m.solid((0, 0, .0), (2.8, .2, .2))
    return m


def tombdoor():
    """A slab of stone on a pivot, a keystone's socket in it."""
    m = Mesh()
    stones(m, [cuboid((.595, 0, 0), (1.19, .16, 2.02), 0, top=.985)], STONE, .95, .02, .004)
    for s in (-1, 1):
        K.disc_cut(m, (.6, s*.09, 1.32), (0, s, 0), .62, "tri1")
        stones(m, [cuboid((.6, s*.085, z), (1.0, .05, .10), 0) for z in (.10, 1.80)]+[cuboid((x, s*.085, .20), (.10, .05, 1.60), 0) for x in (.13, 1.07)], STONE, .86, .015, .003)
        A = np.linspace(0, math.tau, 13)
        T.wire(m, [(1.0-.0+.085*math.sin(a), s*.135, .86-.085*math.cos(a)) for a in A], .014)
        T.wire(m, [(1.0, s*.08, .955), (1.0, s*.16, .955)], .022)
    m.solid((.585, 0, 1.), (1.15, .18, 2.))
    return m


def build():
    models()
    S = Scene("knights", (400, 0), ground, title="The hall of raised swords", hour="morning")
    y0 = -STEP*(N-1)+BY-4.6
    for i in range(N):
        y = y0+i*STEP
        S.put("Paving", 0, y, None, 0, "the hall's floor")
        for s in (-1, 1):
            k = "BladeBroken" if (i, s) in ((1, 1), (3, -1)) else "Blade" if i % 2 else "Blade2"
            S.put(k, s*HALF, y+s*.34, .8, 0 if s < 0 else math.pi, "a knight's sword in stone")
        if i in (0, 2) or i == 3:
            pass
    for y in (y0+.5*STEP, y0+1.5*STEP, y0+3.5*STEP):          # each length lies from one pair's points to the next's
        S.put("Ridge", 0, y, .8+H-.02, 0, "the ridge along the points")
    S.put("BladeTip", 3.6, y0+STEP*1.15, None, 1.0, "the broken half of a sword"); S.put("BladeTip", -8.6, y0+STEP*2.7, None, .5, "the broken half of a sword")
    piece("Blocks", lambda: (lambda m: (heap(m, (0, 0, 0), 1.5, .8, 13, np.random.default_rng(8), (.38, .95), bevel=.07), X.foot(m, [(-1.6, -.9), (0, -1.5), (1.6, -.9)], 3, big=.24), m)[2])(Mesh())); S.put("Blocks", 4.5, y0+STEP*.62, None, .4, "blocks of the broken sword"); S.put("Blocks", -6.2, y0+STEP*2.3, None, 2.1, "blocks of the broken sword"); S.put("Rubble", 5.2, y0+STEP*.9, None, 1, "broken stone"); S.put("Rubble", -5.6, y0+STEP*3.1, None, 2, "broken stone")
    S.put("KnightsFront", 0, BY, .85, 0, "the barracks' front"); S.put("KnightsRoof", 0, BY+.4, .85, 0, "the barracks")
    S.put("DoorOld", -.75, BY+.1, .88, 0, "the barracks' door", door="knights/barracks/out")
    S.put("Bar", 2.6, BY-1.0, 1.02, .35, "the bar that shut them in")
    S.doors.append(dict(id="barracks", slot="knights/barracks/out", building="KnightsFront", key="DoorOld", to="Barracks", at=[0, BY+.1, .88], turn=0., arrival=[0, BY-1.7, .92], w=1.5, h=2.5))
    S.put("Rubble", -4.3, BY-.2, None, .3, "stones that Gideon's builders left")
    S.views = {"from the road": ((-10.5, -27, 2.5), (.5, 0, 5.4), 26), "under the swords": ((.3, -14.7, 2.6), (-.2, 12, 4.6), 22), "from the side": ((23, -8, 3.2), (0, 2, 5), 26), "the barracks' front": ((-3.3, 4.2, 2.6), (.5, 13.5, 3.7), 22), "from the air": ((-26, -24, 22), (0, 2, 4), 28), "from behind": ((13, 36, 4), (0, 12, 5), 26)}
    clear = [(0, y, 3.2) for y in range(-34, 14, 2)]+[(23, -8, 3), (13, 36, 3), (-26, -24, 7), (0, 21, 5.6), (0, 27, 5.6)]
    S.grow(FOOT, [(s*(HALF+dx), y0+i*STEP+dy) for i in range(N) for s in (-1, 1) for dx, dy in ((1.35, .5), (.4, -1.15), (-1.2, .9), (1.0, 1.5))], 3, [(0, y, 2.9) for y in range(-12, 14)])
    S.grow(FOOT, [(s*(4.4+.4*(i % 2)), BY+1.2+1.5*i) for i in range(10) for s in (-1, 1)]+[(s*(2.4+.7*i), BY-1.0) for i in range(4) for s in (-1, 1)], 4)
    S.grow(LOW, [(s*(HALF+3+2.2*(i % 3)), -22+2.3*i) for i in range(20) for s in (-1, 1)], 5, clear)
    S.forest(12.5, 62, 120, 41, gaps=[(258, 276)], clear=clear)
    for i, (k, x, y, h) in enumerate((("fern", 4.4, -11, .8), ("fern", -4.3, -4.8, .7), ("shrub", 8, 6, 1.4), ("leafy", -7.8, 8.6, 1.5), ("fern", 5.6, 11.6, .9), ("tree", -20, 4, 11), ("tree", 19, 16, 12), ("tallpalm", 16, -22, 13), ("shrub", -9.5, -16, 1.2))):
        S.plants.append(dict(id=f"knights/p{i}", kind=k, at=[x, y, S.g(x, y)], tall=h))
    camp(S, y0)
    barracks(S)
    tomb(S)
    return S


def camp(S, y0):
    Y = Space(S, "GuardCamp", "The guards' camp", "the first pair of swords, where a patrol eats its supper and tells recruits about the hall", "works", "Gideon's guards", by="Kothringi", outdoors=(0, y0, S.g(0, y0)+.02), zone=(-2.6, -2.5, 2.6, 2.5), tall=5.)
    Y.arrival = [0, -2.2, 0, 0]
    S.put("HearthPot", 1.0, y0+.7, S.g(0, y0)+.02, .4, "the patrol's fire")
    S.fire("camp", "hearth", (1.0, y0+.7, S.g(0, y0)+.15), .6, "HearthPot", what="the patrol's fire", own_logs=True)
    for i, (p, r, x, y, a, why, k) in enumerate((("sleeping pallet", "bed", -2.0, .9, 0, "a guard's", {}), ("stool", "seat", 1.5, -.5, 100, "by the fire", {}), ("stool", "seat", .3, 1.7, -60, "by the fire", {}), ("crate", "store", -1.6, -1.2, 0, "rations", {}), ("household chest", "container", 2.0, 1.95, -90, "the patrol's gear", dict(owner="Gideon's guards", contents="household", lock=2)), ("short firewood", "store", 2.2, -.9, 180, "cut this morning", {}), ("tied sack", "store", -2.1, -1.7, 0, "meal", {}))):
        Y.stand(f"k{i}", p, r, x, y, a, why, user="a guard" if r in ("bed", "seat") else None, **k)
    Y.goods("supper", "k4", "kitchen", "bread, ale and a bowl on the lid", "food bread a|ale|bowl", "few")
    Y.left += [dict(id="way", at="zone:A", why="the hall's own way runs through")]


def barracks(S):
    R = Space(S, "Barracks", "The knights' barracks", "a long low hall of stone bunks with sick-beds down the middle, where the knights were shut in with the Flu", "guard", "the dead knights", ambient=.05, tone=(.80, .90, 1.), tall=3.4, exposure=.8, zone=(-2.75, .3, 2.75, L-.3))
    R.put("KnightsIn"); R.put("BarracksDress"); R.put("KnightsEnds")
    R.door("barracks/in", 0, -.12, 0, 90, 1.5, 2.5, "knights", "out to the hall of swords", leaf="DoorOld", partner="knights/barracks/out")
    R.door("tomb/door", 0, L+.12, 0, -90, 1.2, 2.05, "CaptainsTomb", "the captain's tomb", leaf="TombDoor", partner="knights/tomb/in")
    i = 0
    for s in (-1, 1):
        for j, y in enumerate((1.75, 4.95, 6.95 if s < 0 else 7.15, 10.0, 13.5)):
            if (s, j) in ((-1, 2), (1, 3)):
                R.put("Rack", s*(W/2-.03), y+.4, 0, -math.pi/2 if s > 0 else math.pi/2, "a rack on the wall")
                R.spot(f"rack{i}", "top", s*(W/2-.20), y+.4, .10, math.pi/2 if s > 0 else -math.pi/2, (1.5, .26, 1.2), True)
                R.goods(f"arms{i}", f"rack{i}", "tools", "their shields and their masks, stood where they left them", "kothringi wheel shield|kothringi heavy shield|kothringi headdress" if s > 0 else "kothringi heavy shield|corroded sword blade|kothringi wheel shield|corroded sword blade", "some")
            else:
                R.put(f"Bunk{(i+j) % 3}", s*(W/2-.03), y, 0, -math.pi/2 if s > 0 else math.pi/2, "a knight's bunk")
                R.spot(f"bunk{i}", "top", s*(W/2-.51), y, .50, math.pi/2 if s > 0 else -math.pi/2, (1.9, .8, 1.), True)
                if i >= 0:
                    R.goods(f"b{i}", f"bunk{i}", "household", ("a skull, a cloak drawn up and the owner's shield", "a burial mask laid on a folded cloak, a bowl beside it", "a skull, a silver necklace and a cloak")[i % 3], ("skull|cloak|kothringi wheel shield|kothringi headdress", "kothringi burial mask|cloak|bowl", "skull|silver jeweled necklace|cloak")[i % 3], "some")
            i += 1
    for k, (y, why, p) in enumerate(((4.1, "a sick-bed carried in when the bunks were full", "sleeping pallet"), (7.2, "a sick-bed", "sleeping pallet"), (11.2, "a sick-bed", "sleeping pallet"))):
        R.stand(f"sick{k}", p, "bed", (-.35, .35, -.3)[k], y, 90 if k % 2 else -90, why, user="a sick knight")
        R.stand(f"by{k}", "stool", "seat", (.75, -.75, .8)[k], y+1.1, (180, 0, 180)[k], "whoever watched", user="a well knight")
    R.stand("mail", "armour stand", "store", -2.35, 8.55, 0, "a knight's own, waiting for him")
    R.stand("water", "store barrel", "container", -2.3, 12.0, 0, "the last of the water", owner="the dead knights", contents="food", lock=0)
    R.stand("chest", "household chest", "container", 2.35, 11.75, 180, "the company's pay and a letter to their captain", owner="the dead knights", contents="household", lock=3, must=True)
    R.stand("sack", "tied sack", "store", -2.3, .7, 0, "clean linen, never used"); R.stand("jar2", "wide jar", "store", 1.6, L-.7, -90, "lamp oil"); R.stand("urn", "painted urn", "store", -1.6, L-.65, -90, "the captain's horn stood in it once"); R.stand("jar", "tall jar", "store", 2.35, .55, 180, "medicine, dried"); R.stand("table", "small table", "table", 1.9, 3.3, 180, "where the sick were bled")
    R.goods("physic", "table", "kitchen", "bottles, a bowl and a mortar", "bottle|bowl|mortar|candle|beaker|glazed pot|bottle|bowl", "full")
    R.lights += [dict(id=f"w{s}{j}", kind="daylight", at=[s*2.75, y, 1.6], radius=4.2, strength=.75 if s > 0 else .4, colour=[.86, .92, 1.] if s < 0 else [1., .86, .66], shadow=s > 0, fixture="a window slit") for s in (-1, 1) for j, y in enumerate((3.2, 8.0, 12.8))]
    R.fires += [dict(id="c", kind="candle", fixture="held", at=[1.9, 3.3, .95], light=True, why="the diggers left it")]
    R.gives = [dict(kind="treasure", what="Kothringi shields and masks on the racks, and the pay chest")]
    R.left += [dict(id="mid", at="zone:A", why="the way between the bunks")]+[dict(id=f"w{q}", at="zone:A", wall=q, why="bunks, racks and windows") for q in "nesw"]
    R.view("from the door", (.8, .6, 1.8), (-.3, 11, 1.0), 16); R.view("from the captain's door", (-.9, 14.6, 1.8), (.6, 3, .9), 17); R.view("a bunk and a rack", (-1.4, 6.0, 1.6), (2.4, 10.6, .7), 20)


def tomb(S):
    R = Space(S, "CaptainsTomb", "The captain's tomb", "a dry-stone dome built across an older road, with the captain in the middle of it", "temple", "the dead knights", ambient=.06, tone=(.8, .9, 1.), tall=3.4, exposure=1., zone=(-2.6, -2.6, 2.6, 2.6))
    R.put("TombDome"); R.put("TombDress"); R.put("CaptainBier", 0, .55, 0, 0, "the captain's coffin"); R.put("ShelfC2", 0, 0, 0, math.pi/2, "shelves for what he owned")
    piece("LampWire2", lambda: (lambda m: (T.wire(m, [(0, 0, 0), (0, 0, .62)], .010, sides=4), m)[1])(Mesh())); R.put("LampWire2", 0, .1, 3.55, 0, "the lamp's wire"); R.put("Lamp2", 0, .1, 3.55)
    R.fires.append(dict(id="lamp", kind="candle", fixture="ARGKoLamp2", at=[0, .1, 2.80], light=True, why="lit again by those who opened the door"))
    for i, q in enumerate(WAX):
        if q[1] < 0:                                         # the two behind the coffin have burnt out
            R.flames(q, 6, i+20, .10, few=2)
    for i, (x, y, z, a) in enumerate(DISHES):
        if i != 2: R.fires.append(dict(id=f"dish{i}", kind="candle", fixture="built in", at=[round(x+.109*math.cos(a*D), 3), round(y+.109*math.sin(a*D), 3), z+.056], light=False, width=.03, height=.06, why="somebody has been here since"))
    for s in (-1, 1): R.fires.append(dict(id=f"bowl{s}", kind="candle", fixture="built in", at=[s*1.55, .9, 2.14], light=False, width=.06, height=.10, why="lit again by those who opened the door"))
    R.lights.append(dict(id="wax", kind="glow", at=[0, -.6, .55], radius=3.2, strength=.7, colour=[1., .66, .34], shadow=False, fixture="the candles on the coffin's step"))
    R.door("tomb/in", 0, -3.15, 0, 90, 1.2, 2.05, "Barracks", "back to the barracks", leaf="TombDoor", partner="knights/tomb/door")
    R.spot("lid", "top", 0, .55, .88, 0, (1.7, .7, .6), True); R.spot("shelf", "top", 0, 2.70, .80, math.pi, (2.2, .28, .44), True); R.spot("shelf2", "top", 0, 2.70, 1.30, math.pi, (2.2, .28, .44), True)
    R.goods("arms", "lid", "offerings", "his shield, his mask and a silver necklace", "silver jeweled necklace|coin", "few")
    R.goods("low", "shelf", "offerings", "urns of coin, a flute and candles", "saxhleel bone flute|glazed pot|candle|coin|glazed bowl|crock", "full"); R.goods("high", "shelf2", "offerings", "glazed bowls and a skull", "glazed bowl|skull|glazed pot|kothringi burial mask", "full")
    R.by_wall("chest", "household chest", "container", 2.85, 12, "the captain's own armour, folded in cloth", owner="the dead knights", contents="treasure", lock=4, must=True)
    R.by_wall("urn", "painted urn", "store", 2.85, 168, "the ashes of his house"); R.by_wall("urn2", "painted urn", "store", 2.85, -148, "the ashes of his house"); R.by_wall("jar", "wide jar", "store", 2.85, -34, "oil")
    R.gives = [dict(kind="treasure", what="the captain's chest, and the shield on his coffin")]
    R.left += [dict(id=f"w{q}", at="zone:A", wall=q, why="a tomb's bare stone, by custom") for q in "nesw"]
    R.view("from the door", (.55, -2.3, 1.75), (-.1, 1.4, .95), 16); R.view("from the shelf", (-1.5, 1.7, 1.75), (1.2, -1.6, .9), 16)

"""Scene 5, the wind-thrown tree: a hollow trunk as long as a ship lying across a rise, its root plate on edge with decks in it; a leaning tree on props; a great bird's nest on dead trunks."""
import math

import numpy as np

from place import Place, rk
import crown
import decks
import fungus
import hang
import hung
import roots
import trade
import trunk
from lite import craft, mesh, wares, works
from village import far, lamp_arm, mid, recentre

S = math.pi/2
LUMP = 1.5


def ground(x, y):
    z = -1.4+2.3*np.exp(-((x/19)**4+((y-1)/11)**4))+.5*np.exp(-(((x-17)/7)**2+((y-12)/6)**2))
    z = z+LUMP*np.exp(-(np.hypot(x+12.4, y+6.2)/4.2)**4)          # the earth it tore up with it, heaped at the leaning tree's foot
    return z+.10*np.sin(x*.5+np.sin(y*.4))*np.sin(y*.6)


def outside():
    P = Place("fallen-tree", (110, -210), ground)
    g = P.g
    G = lambda x, y: float(g(x, y))
    # the hollow trunk, lying west to east, its thick end east where the roots stand up
    q = trunk.Trunk(3.0, 19.0, 5, flare=.4, foot=2.0, lobes=8, jag=1.3, tint=(.95, .96, .92), taper=.16, around=90)
    q.deep = 1.9
    d = q.door(math.pi/2+.0, 9.2, w=1.34, h=2.2) if False else None
    q.build(solid=False)
    z0 = 2.35
    M, R = trunk.lay(q.M, (9.0, 1.0, z0), math.pi, 0., 0.)
    for x in np.arange(-9, 8.5, 2.9):
        a = np.linspace(0, 2*math.pi, 9)[:-1]
        M.hull(np.array([(x_, 1+2.75*math.cos(b), z0+2.75*math.sin(b)) for x_ in (x, x+2.9) for b in a]))
    door_frame(M, 0., 1.0-3.02, .92)
    from rooms import PORTS
    for x_, k_ in PORTS:          # the same knot-holes as the hall has inside
        c_ = np.array([x_, 1.0+k_*.1, z0+.75])
        o_ = rk.unit(np.array([0, k_, .30]))
        T = np.concatenate([np.asarray(p[0]) for p in (M.parts.get(rk.BARK) or M.parts[rk.STRAND])[:1]])
        near = np.linalg.norm((T.reshape(-1, 3)-c_)*(1, 0, 0), axis=1) < 1.6
        V = T.reshape(-1, 3)[near]
        d_ = (V-c_) @ o_
        off = np.linalg.norm((V-c_)-d_[:, None]*o_, axis=1)
        trunk.porthole(M, c_+o_*float(np.median(d_[d_ > 1.][np.argsort(off[d_ > 1.])[:4]])), o_, .34, seed=int(abs(x_)*10))
    ax = np.stack([np.linspace(-9.2, 8.6, 20), np.full(20, 1.0), np.full(20, z0)], 1)
    TR_ = mesh.Mesh()
    hang.green(TR_, ax, 2.97, 330, 5, 1.35, tint=(.66, .74, .38), side=.95, kinds=("mat", "mat", "mat", "fern", "trails", "ivy"), keep=lambda p: not (-3.9 < p[0] < 8. and abs(p[1]-1) < 1.5))
    trunk.plates(M, ax, 2.98, 60, 9, rk.DEAD, keep=lambda p: not (abs(p[0]) < 1.6 and p[1] < 0) and not (-3.9 < p[0] < 8. and abs(p[1]-1) < 1.3 and p[2] > 4))
    hang.green(M, ax-(0, 0, 0), 2.95, 60, 12, 1.0, side=.5, bare=1.55, kinds=("mat", "fern", "ivy"), keep=lambda p: not abs(p[0]) < 1.6)
    hang.hair(M, ax[12:], 2.9, 24, 1.2, 6, rk.DEAD, floor=.9)
    for x_, b_, l_ in ((-7.6, .55, 1.3), (-5.2, -.35, .9), (2.4, .7, 1.5), (4.9, -.6, 1.0), (-2.9, 1.15, .7)):          # stubs of the boughs it broke when it fell
        o_ = np.array([-.35, math.sin(b_), math.cos(b_)])
        p_ = np.array([x_, 1.0, z0])+o_*(1, 2.7, 2.7)
        rk.tube(M, [p_-o_*.3, p_+o_*l_*.5+(0, 0, .05), p_+o_*l_], [.34, .24, .17], 8, rk.STRAND, rk.DEAD*.85, tip=False)
        rk.tube(M, [p_+o_*l_*.93, p_+o_*(l_+.22)], [.15, .10], 7, rk.HEART, .45, tip=True)
    g5 = rk.rng(55)
    for i in range(34):          # shelf fungus in steps along its flank, where the bark is wet
        x_ = g5.uniform(-8.6, 8.2)
        if abs(x_) < 1.7:
            continue
        a_ = g5.uniform(-.55, .25)
        p_ = np.array([x_, 1.0-2.98*math.cos(a_), z0+2.98*math.sin(a_)])
        for k_ in range(int(g5.integers(1, 5))):          # a few together, a broad one over small ones, no row of them alike
            e_ = np.array([g5.normal(0, .22), .10+.03*k_, -.11*k_+g5.normal(0, .03)])
            fungus.shelf(M, p_+e_, -S+g5.normal(0, .3), g5.uniform(.10, .36)*(1-.13*k_), g5.uniform(.2, .75)*(1-.13*k_), 400+i*5+k_, thick=g5.uniform(.04, .10), back=.05, top_=(rk.FLESH, rk.CAP)[i % 3 == 0])
    TM = TR_
    for x_ in (3.3, 6.1, -4.6, -7.2, 7.6):          # and mats of root that hang where the earth fell out from under
        for i in range(26):
            u_, l_ = x_+g5.normal(0, .32), g5.uniform(.4, 1.35)
            a_ = -.12
            t_ = np.linspace(0, 1, 8)
            Q_ = np.stack([u_+g5.uniform(-.3, .3)*t_+.05*np.sin(t_*9+i), 1.0-2.90*math.cos(a_)-.10*np.minimum(t_*6, 1)-.10*np.sin(t_*3), z0+2.90*math.sin(a_)-l_*t_], 1)
            rk.tube(TM, Q_, [.020, .012, .004], 4, rk.STRAND, rk.DEAD*np.array([.9, .74, .56])*g5.uniform(.6, 1.1), tip=True)
    P.put("TrunkMats", 0, 0, 0, 0, "root hair where the earth fell away", TM, True)
    hang.mossy(M, 1., seed=5, sides=-.12, tint=(.52, .74, .30))
    PD = mesh.Mesh()          # moss in cushions along its back and in the lee of its plates
    hang.cushions(M, 400, (.08, .24), up=-.05, seed=5, into=PD, drift_=.40, keep=lambda p: not (abs(p[0]) < 1.1 and p[1] < 0) and not (-3.9 < p[0] < 8. and abs(p[1]-1) < 1.4 and p[2] > 4.6))
    P.put("TrunkMoss", 0, 0, 0, 0, "moss on the fallen trunk", PD, True)
    P.put("LongTrunk", 0, 0, 0, 0, "a cypress thrown by the wind and hollowed from end to end", hang.held_up(M), True)
    P.door("TrunkHall", dict(at=(0., 1.0-3.05, .95), angle=-S, w=1.32, h=2.26), what="the door cut in the trunk's flank")
    P.put("RootPlate", 9.2, 1.0, 3.6, math.pi, "the plate of its roots, on edge", hang.held_up(hang.mossy(roots.disc(4.3, 3, n=52), .7, seed=9)), True)
    # decks up through the roots
    P.put("LowDeck", 12.2, -1.2, 0, 0, "a deck among the roots", recentre(decks.span((10.6, -3.6, 2.6), (10.6, 4.6, 2.6), 2.1, foot=lambda x, y: G(x, y), rails=(1, 0), seed=3), (12.2, -1.2)))
    hd = decks.span((7.6, 1.0, 5.75), (-3.4, 1.0, 5.45), 2.4, rails=(1, 1), seed=4, gaps=([(.06, .28)], [(.31, .42)]))
    hd.solid((2.7, 1.0, 5.0), (12.0, 2.2, 1.0))          # the trunk's back under it is no floor
    P.put("HighDeck", 0, 0, 0, 0, "a deck on the trunk's back", hd)
    P.put("LadderHead", 0, 0, 0, 0, "where the ladder comes up", decks.span((3.6, -.15, 5.64), (3.6, -2.38, 5.64), 1.15, rails=(1, 1), seed=14))
    P.put("DeckStair", 0, 0, 0, 0, "plank steps from the ground to the deck", decks.span((13.6, -9.0, G(13.6, -9.0)+.05), (10.9, -4.4, 2.6), 1.3, foot=None, rails=(1, 1), seed=5))
    P.put("DeckStair2", 0, 0, 0, 0, "plank steps up to the trunk's back", decks.span((10.7, 5.0, 2.62), (5.9, 2.25, 5.68), 1.2, rails=(1, 1), seed=6))
    # the leaning tree, on props and cables
    t = trunk.Trunk(1.7, 20, 15, flare=1.1, top="bough", taper=.45)
    t.build(solid=False)
    e = crown.boughs(t, [(-2.4, 14, 7, 2), (-.4, 15, 7, 2.6), (1.3, 13.4, 7, 2.2), (2.6, 16, 6, 3), (-1.4, 18, 5, 3.4)], seed=9)
    crown.leaves(t.M, e, "hang", 2.0, 11, 9, (.95, 1., .75), 3.4)
    M, _ = trunk.lay(t.M, (0, 0, 0), math.pi*.76, .62)
    for h in (0,):
        f = np.array([math.cos(math.pi*.76)*math.cos(.62), math.sin(math.pi*.76)*math.cos(.62), math.sin(.62)])
        for k in range(0, 16, 4):
            c0, c1 = f*k, f*(k+4)
            M.hull(np.array([c+(a, b, z) for c in (c0, c1) for a in (-1.2, 1.2) for b in (-1.2, 1.2) for z in (-1.2, 1.2)]))
    lx, ly = -13.0, -5.5
    for i, k in enumerate((5.5, 7.5, 9.5, 11.5, 13.)):
        for side in (-1, 1):
            c = f*k-np.array([0, 0, 1.45-.04*k])+np.array([-f[1], f[0], 0])*side*.55
            b = np.array([c[0]+side*(-f[1])*(1.2+.1*k)+.3*i, c[1]+side*f[0]*(1.2+.1*k), 0])
            b[2] = G(lx+b[0], ly+b[1])-G(lx, ly)+1.5
            decks.prop(M, b, c, .12, old=(i+side) % 3 == 0, seed=i*2+side)
    h = roots.disc(2.6, 12, rk.LIVE, 26)
    q, _ = trunk.lay(mesh.Mesh().add(tilt_up(h)), (0, 0, 0), math.pi*.76, .62)
    M.add(q, tuple(f*1.2))
    L_ = np.array([f*k for k in np.linspace(1.5, 15, 14)])
    hang.green(M, L_, np.linspace(1.75, 1.0, 14), 60, 8, 1., side=.9)
    hang.mossy(M, .8, seed=6)
    P.put("LeaningTrunk", lx, ly, G(lx, ly)-LUMP-1.5, 0, "a tree the storm half threw, held up on a prop for every child", M, True)
    # the nest
    nx, ny = 18.5, 13.5
    M = mesh.Mesh()
    for i, (x, y, r, h) in enumerate(((-3.2, -1.6, 1.0, 9.4), (3.0, -2.2, .9, 9.2), (.2, 3.4, 1.15, 9.6))):
        q = trunk.Trunk(r, h, 70+i, flare=.7, foot=1.3, jag=.6, lobes=6, tint=rk.DEAD, around=20)
        q.build()
        q.roots(1.5, .22, sides=5)
        M.add(q.M, (x, y, G(nx+x, ny+y)-G(nx, ny)))
    M.add(hung.nest(5.0, seed=4, n=330, fine=420), (0, 0, 9.6))
    P.put("GreatNest", nx, ny, None, 0, "a nest as wide as a barn on three dead trunks", hang.held_up(M), True)
    q = trunk.Trunk(.95, 17.5, 77, flare=.3, foot=1.2, jag=.5, lobes=6, tint=rk.DEAD, around=20)
    q.build(solid=False)
    M, _ = trunk.lay(q.M, (0, 0, .2), 1.05, .56)
    P.put("NestRamp", 11.0, .0+7.2, None, 0, "a trunk fallen against it, the way up", ramp_solid(M, 1.05, .56, 17.5), True)
    # the yard of whoever shapes wood here
    P.put("Shade", -4.6, -6.4, None, .1, "hides laced over the shaping yard", trade.awning(3.8, 3., 8))
    M = mesh.Mesh()          # the shapers' litter, and staves leant to season
    for i, (x, y, r_, n_) in enumerate(((-3.6, -5.6, 1.1, 60), (-6.6, -7.4, 1.2, 90), (-1.4, -6.6, 1.1, 80), (-3.8, -8.4, 1.0, 70))):
        hang.shavings(M, (x, y, G(x, y)+.02), r_, n_, i, .12)
    for i in range(12):
        x = -3.9+.17*i+.04*math.sin(i*3)
        y = -2.25-.06*(i % 3)
        rk.tube(M, [(x, y-.55, G(x, y-.55)-.02), (x+.03, y-.18, G(x, y)+1.2), (x-.02+.05*math.sin(i), y+.12, G(x, y)+2.3+.12*(i % 4))], [.024, .028, .018], 5, rk.HEART, np.array([1.2, 1.05, .8])*(.7+.07*(i % 5)), tip=True)
    hang.litter(M, (-4., -6.2, G(-4., -6.2)+.02), 2.6, 50, 5)
    hang.hanks(M, (-6.0, -4.95, G(-6., -5.)+2.35), (-3.2, -4.7, G(-6., -5.)+2.35), 7, .5, 6, ("brown", "straw", "red"))
    U_ = mesh.Mesh()
    hang.undergrowth(U_, g, ((6.4, -4.2, 2.6, 34), (-9.6, -2.4, 2.8, 34), (4.6, -8.6, 2.8, 30), (-10.6, -9.6, 3., 30), (-1.2, -9.4, 2.6, 24), (12.4, -4.6, 2.4, 28), (-6., -2.6, 1.8, 16), (15.6, -7.8, 2.4, 20)), 45, keep=lambda x, y: abs(x) > 1.3 or y < -7.8)
    P.put("Undergrowth", 0, 0, 0, 0, "moss, fern and creeper round the trunk", U_)
    BK = mesh.Mesh()          # stones and moss along the foot of the trunk
    g5 = rk.rng(56)
    for i in range(170):
        x_, y_ = g5.uniform(-9, 9), -2.0-abs(g5.normal(0, .55))
        if abs(x_) > 1.4:
            trade.stone(BK, (x_, y_, G(x_, y_)+.02), g5.uniform(.05, .20), g5, (.90, .88, .80))
    P.put("TrunkFoot", 0, 0, 0, 0, "stones at the foot of the trunk", BK, True)
    F = mesh.Mesh()          # the shaping yard: a bench, staves on their frame, blanks and split wood
    P.bench = trade.bench(F, "yard-bench", (-5.3, -5.35, G(-5.3, -5.6)-.02), (0, -1.), 1.9, .66, .82, 21, 1)
    trade.staves(F, (-2.4, -4.9, G(-2.4, -4.9)-.03), .25, 1.35, 1.72, 7, 24)
    for x, y, r_, h_, f_ in ((-4.4, -8.1, .24, .6, "staves"), (2.4, -4.4, .22, .6, "withies")):
        trade.creel(F, (x, y, G(x, y)-.02), r_, h_, f_, int(-x*9)+30)
    hang.billets(F, (-7.0, -9.2, G(-7.0, -9.2)), (1, .3, 0), (4, 3, 2), .85, .08, 8)
    hang.billets(F, (-1.9, -3.05, G(-1.9, -3.05)), (1, 0, 0), (6, 5, 4, 3), .8, .085, 9)
    trade.blanks(F, (-4.2, -9.1, G(-4.2, -9.1)), (1, .5, 0), (4, 3, 2), .9, .12, 10)
    trade.stretched(F, (3.4, -5.6, G(3.4, -5.6)+.1), (-.5, -.85, 0), .9, 1.3, 7, lean=-.15)
    P.put("ShapingWork", 0, 0, 0, 0, "the shapers' bench, their staves, creels and wood", F, True)
    for k_, m_ in zip(("Reeds", "Sward"), hang.margin(g, (-15, -14, 17, -3), 1950, 91, keep=lambda x, y: not (-7. < x < -1. and -8.6 < y < -2.) and abs(x) > .9 and not (abs(x+.9) < 2.7 and abs(y+9.) < 1.5) and not (abs(x-8.4) < 1.2 and y < -6.8))):
        P.put(k_, 0, 0, 0, 0, "what grows at the water's edge", m_, True)
    P.put("Jetty", 8.4, -7.4, 0, -S, "a plank landing for the shapers' boats", works.jetty([(0, 0), (4.6, 0)], 1.7, rk.WOOD, rk.FIBRE, z=.62, start=True, seed=13), True)
    P.put("Canoe", -.9, -8.6, max(G(-.9, -8.6)-.04, -.02), .35, "a canoe drawn up on the bank", works.boat(4.4, 1.05, .42, rk.WOOD, "smooth", rk.FIBRE, seed=12))
    P.put("YardLitter", 0, 0, 0, 0, "curls of wood and staves leant to season", M, True)
    P.put("Ladder", 3.6, -2.45, None, 0, "a ladder to the deck", works.ladder(4.6, rk.WOOD, rk.FIBRE, seed=4))
    for i, (x, y, z, q) in enumerate(((1.6, -2.7, 3.2, -1.2), (9.4, -4.2, 4.9, -2.2), (-6.8, -4.6, 3.5, -.6))):
        P.put("LampArm", x, y, z, q, "a bent withy for a lamp", lamp_arm() if i == 0 else None)
        P.lantern(f"lamp{i}", (x+.72*math.cos(q), y+.72*math.sin(q), z), q)
    a_, b_ = np.array([-3.6, 1.0, 5.45]), np.array([-13.2, 6.0, 7.0])
    P.put("CutBridge", 0, 0, 0, 0, "a rope bridge, cut", decks.bridge(a_, b_, seed=4, cut=.35))
    far(P, ((-26, 12, .2), (29, 0, 1.3), (3, 22, 2.8), (-9, 21, 4), (-28, -14, .8), (27, -17, 2.0)))
    P.start = (1.4, -7.4, .5, 355)
    return P


def tilt_up(m):
    """A root plate, made with its trunk along +x, turned so that the trunk goes along +z."""
    out = mesh.Mesh()
    R = np.array([[0, 0, -1.], [0, 1., 0], [1., 0, 0]])
    for k, rows in m.parts.items():
        for P, V, C, N in rows:
            out._put(k, P @ R.T, V, C, N @ R.T)
    return out


def ramp_solid(M, turn, tilt, L):
    f = np.array([math.cos(turn)*math.cos(tilt), math.sin(turn)*math.cos(tilt), math.sin(tilt)])
    s = np.array([-math.sin(turn), math.cos(turn), 0])
    for k in np.arange(0, L, 3.5):
        M.hull(np.array([f*q+s*u*.8+(0, 0, .2+z) for q in (k, min(L, k+3.5)) for u in (-1, 1) for z in (.95, -.4)]))
    return M


def door_frame(M, x, y, z):
    """The doorway in the flank of a lying trunk: a porch of its own bark, since the trunk's grid is not cut."""
    w, h = 1.32, 2.26
    A = rk.arch(w, h, 17)
    F = np.column_stack([x+A[:, 0], np.full(17, y-.42), z+A[:, 1]])
    B = F+(0, .47, 0)
    O = np.column_stack([x+A[:, 0]*1.55, np.full(17, y+1.05), z+A[:, 1]*1.30-.15])
    cen = np.array([x, y, z+1.1])
    rk.loft(M, rk.STRAND, O, F, .8, n=25, look=(0, -1., .3))
    rk.loft(M, rk.HEART, F, B, .6, n=25, look=("to", cen))
    M.poly(rk.HEART, B if np.cross(B[4]-B[0], B[-1]-B[0])[1] < 0 else B[::-1], None, .05)
    for k in (-1, 1):
        half = F[:10] if (F[0, 0]-x)*k > 0 else F[::-1][:10]
        P = [half[0]+(k*.10, -.02, -.9)]+[p+(k*.08, -.03, .05) for p in half[1::2]]+[half[-1]+(-k*.40, -.05*(k > 0), .14), half[-1]+(-k*.75, .25, .02)]
        rk.tube(M, rk.spline(P, 15), [.20, .15, .14, .08], 7, rk.STRAND, rk.LIVE*.8, tip=False)
    X = np.array([(x-1.1, y-1.5, z), (x+1.1, y-1.5, z), (x+1.1, y+.05, z), (x-1.1, y+.05, z)])
    from shapely import Polygon
    decks.deckboards(M, Polygon(X[:, :2]), (1, 0), z)
    decks.under(M, Polygon(X[:, :2]), z)
    M.solid((x, y-.72, z-.12), (2.2, 1.55, .24))
    for i in (0, 1, 2):
        craft.member(M, (x-.9, y-1.72-.32*i, z-.22-.24*i), (x+.9, y-1.72-.32*i, z-.22-.24*i), .34, .09, rk.WOOD, f"board{i}")
        M.solid((x, y-1.72-.32*i, z-.30-.24*i), (1.8, .36, .24))
    for k in (-1, 1):
        decks.pole(M, (x+k*.95, y-1.4, z-1.4), (x+k*.95, y-1.4, z-.03), .10, .7)

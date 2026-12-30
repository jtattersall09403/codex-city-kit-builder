"""The Mine-Burners' yard: a headframe moved bodily and lived in, homes in trunks of black glass, a clay hill that breathes through two necks, and the burning galleries under it."""
import math

import numpy as np

import deep
import growth as g
import peoples as p
from base import Space, carved, pads, trod
from jungle import dark
from stock import shine
from stock import ASH, BURN, CHAR, CHARRED, COLD, HIDE, FIRED, GLASS, REED, RUST, VEIN, ease, mesh, rand, unit
from lite import craft, hoist, works
from lite.hollow import Hollow, Rock, noise

HILL = (17.5, 9.)
POOLS = ((-3.4, -12.2, 1.9), (6.4, -20.4, 1.7), (-9.2, -17.4, 1.5))


def land(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = .22*np.sin(x*.19+.5)*np.sin(y*.23)+.12*np.sin(x*.41-y*.3)
    d = np.hypot((x-HILL[0])/12.5, (y-HILL[1])/10.5)
    z = z+8.6*(1-ease(d+.05*np.sin(np.arctan2(y-HILL[1], x-HILL[0])*5), .30, .98))
    for a, b, q in POOLS:                                               # where the rain stands
        z = z-.34*(1-ease(np.hypot((x-a)/q, (y-b)/(q*.62)), .35, 1.15))
    return z-1.0*(1-ease(np.hypot((x+17)/7.5, (y-17)/4.6), .5, 1.))*2.2                  # the pit the slab was lifted from


def seam(x, y):
    """How near a fire seam a place lies, 0 far to 1 on it."""
    a = np.abs(y+7.5+3.2*np.sin(x*.17+1.2)+1.1*np.sin(x*.5))
    b = np.abs(x+11+2.6*np.sin(y*.22)+.9*np.sin(y*.63))
    return np.maximum(1-ease(a, .1, .85), (1-ease(b, .1, .75))*ease(y, 2, 6))*ease(np.sin(x*.31+y*.27+.8), -.6, .1)


def around(x, y):
    return np.where((np.abs(x) < 31) & (np.abs(y) < 27), -5., land(x, y)-.05)


def yard():
    H = Hollow((-32.5, -28, -4.6), (32.5, 28, 19.4), deep.BURNT.rock(seed=51, out=.62), h=.31).level((.4, -11.6, 1.2), (5.8, -11.4, 1.5), (-11, -7, 1.4), (-1.4, -8.2, 1.2), (-10.6, -3.6, 1.), (6, -8.2, 1.), (-13, -6.6, 1.3), (3.2, -9.6, 2.4))
    H.port((14.2, 3.4, .3), (.35, 1), "walk")
    H.sky(land)
    P = H.P
    # two hollow necks, banded, as tall as trees: one warm, one cold
    for i, (x, y, r0, r1, top) in enumerate(((14.8, 9.6, 3.0, 1.15, 18.0), (20.6, 10.8, 2.7, .98, 15.4))):
        def neck(q, x=x, y=y, r0=r0, r1=r1, top=top, i=i):
            z = q[..., 2]
            t = np.clip((z-5.)/(top-5.), 0, 1)
            r = r1+(r0-r1)*(1-t)**2.6+.09*np.sin(z*2.6+i)+.16*ease(t, .90, 1.)
            d = np.hypot(q[..., 0]-x-.5*np.sin(z*.3+i), q[..., 1]-y-.3*np.cos(z*.27))
            return np.maximum.reduce([d-r, z-top-.10*np.sin(3*np.arctan2(q[..., 1]-y, q[..., 0]-x)), (r-.62)-d-9.*(z < top-1.6)])
        H.stone((x-5, y-5, 1.), (x+5, y+5, 19.4), neck)
    H.way([(14.2, 3.4, .3), (13.2, .8, .2), (12.3, -1.8, .0), (11.6, -4.6, -.05)], ["walk", (3.0, 3.), (3.8, 3.4), (5, 4)])
    # the lid of crust, tipped up on one edge
    c, s_ = math.cos(.86), math.sin(.86)
    def slab(q):
        u, v, w = q[..., 0]+17, q[..., 1]-14., q[..., 2]+.2
        a, b = v*c+w*s_, -v*s_+w*c
        edge = np.maximum(np.abs(u+.3*np.sin(b*3))-7.4-.9*np.sin(a*1.1+u*.3), np.abs(a-4.6)-5.4-.9*np.sin(u*.8)-.4*np.sin(u*2.1))
        return np.maximum(edge, np.abs(b)-.50-.10*np.sin(u*1.7)-.08*np.sin(a*2.3))+.10*noise(q, 5, .9, 2)
    H.stone((-27, 8, -2.4), (-7, 25, 11.5), slab)
    pads(H, "BurnerYard")
    return H, H.cut(34000)


def glows(m, n, up):
    a = np.full(len(m), "", object)
    a[(m[:, 2] > 1.0) & (np.hypot((m[:, 0]-HILL[0])/13.5, (m[:, 1]-HILL[1])/11.5) < 1) & (m[:, 1] > -1.6)] = FIRED
    pit = (np.hypot((m[:, 0]+17)/6.6, (m[:, 1]-16.6)/3.8) < 1) & (m[:, 2] < .2)
    a[pit & (n[:, 2] > .5)] = VEIN
    under = (m[:, 1] > 13) & (m[:, 0] < -9.5) & (m[:, 0] > -25) & (n[:, 1] < -.2) & (n[:, 2] < .2) & (m[:, 2] < 5.4) & (np.sin(m[:, 0]*1.1+m[:, 2]*.8) > .45)
    return a


# ---- spaces
def burner_yard():
    s = Space("BurnerYard", "The yard under the great wheel", "Families of the Mine-Burners live in what they took from the Empire's mines: a gallery hung in a headframe, and hollow trunks of black glass on ground that is still warm.", "burnt", inside=False, kind="yard", people="mine-burners", hour="dusk")
    C, R = deep.BURNT, rand("burner yard")
    H, V = carved("yard", yard)
    c = C.colour(V, low=.36)
    band = np.sin(V.V[:, 2]*3.3+.9*np.sin(V.V[:, 0]*.3)+.5*noise(V.V[None], 9, 3., 2)[0])
    thin = np.sin(V.V[:, 2]*8.1+1.2*np.sin(V.V[:, 1]*.4))
    hill = (np.hypot((V.V[:, 0]-HILL[0])/12.5, (V.V[:, 1]-HILL[1])/10.5) < 1) & (V.V[:, 2] > .8)
    clay = np.where(band[:, None] > .25, np.array([.60, .25, .16]), np.where(band[:, None] < -.55, np.array([.74, .60, .46]), np.array([.62, .37, .23])))*np.where(thin[:, None] > .6, .72, 1.)
    trod = np.maximum.reduce([1-ease(np.abs(V.V[:, 1]+11.+.05*(V.V[:, 0]-2)**2*.35), .6, 2.6), 1-ease(np.abs(V.V[:, 0]-10.6-.3*(V.V[:, 1]+4)), .5, 1.7)*(V.V[:, 1] > -12)])          # where feet have gone
    wet = np.max([1-ease(np.hypot((V.V[:, 0]-a)/q, (V.V[:, 1]-b)/(q*.62)), .7, 1.7) for a, b, q in POOLS], 0)
    c = np.where(hill[:, None], np.clip(V.tone(low=.36)*1.12, 0, 1.15)[:, None]*clay, np.clip(c, 0, 1.1)*np.array([.36, .325, .31])*(1+.40*trod[:, None]*np.array([1.1, .95, .8]))*(1-.5*wet[:, None]))
    s.shell("YardGround", V, *C.sheets, colour=c, cell=22., pick=glows, rim={VEIN: .05})
    # the headframe and the gallery hung in it
    F = 3.3
    s.piece("Headframe", p.headframe(14., 6.6, rake=(-12.6, 5.2)), kind="building", at=(0, 0, float(land(0, 0))-.1), yaw=0.)
    s.piece("HungGallery", p.gallery(15., 4.2, 2.9, 2.15, "yard gallery", ("hide", "door"), holes=((1, -1), (3, 1), (5, -1), (5, 1)), legs=F+.5), kind="building", at=(-6.4, 0, F))
    m = mesh.Mesh()
    p.deck(m, -9.2, -1.5, -6.5, 1.5, F, CHARRED, R, "y")
    for x, y in ((-9., -1.3), (-9., 1.3)):
        p.bar(m, (x, y, -.4), (x, y, F-.1), .24, .24, R, up=(1, 0, 0))
        p.solid_bar(m, (x, y, -.4), (x, y, F-.1), .24)
    p.treads(m, (-8., -5.4, .0), (-8., -1.5, F), 1.5, R, CHARRED)
    p.rails(m, [(-9.15, -1.4, F), (-9.15, 1.4, F), (-6.6, 1.4, F)], R, CHARRED)
    s.piece("GalleryStair", m, kind="building")
    m = mesh.Mesh()                                                    # patched with what the mines had: boiler plate over the reed, hides on poles before the bays
    for x, z, w_, h_, a in ((-3.6, 1.0, 1.25, 1.5, .03), (-2.5, 1.9, 1.1, .8, -.05), (1.7, .9, 1.4, 1.3, -.04), (4.4, 1.6, 1.2, 1.6, .05), (6.9, .8, 1.3, 1.2, .02), (7.6, 1.9, .9, .9, -.07)):
        craft.member(m, (x-w_/2, -2.17, F+z-a), (x+w_/2, -2.19, F+z+a), .03, h_, RUST, "plate", seed=int(x*7))
        for u in (-.42, 0, .42):
            for v in (-.42, .42):
                m.lathe(RUST.mat, (x+u*w_, -2.21, F+z+v*h_), [(.03, 0), (.022, .02), (0, .03)], n=5)
    for x0, x1 in ((-1.2, .7), (2.9, 4.6)):
        for x in (x0, x1):
            p.bar(m, (x, -2.1, F+1.55), (x, -3.5, F+1.95), .07, .07, R)
        p.bar(m, (x0-.15, -3.45, F+1.98), (x1+.15, -3.45, F+1.98), .07, .07, R)
        p.bar(m, (x0-.15, -2.2, F+2.55), (x1+.15, -2.2, F+2.55), .08, .08, R)
        U, Q_ = np.linspace(0, 1, 13), np.linspace(0, 1, 6)
        G = np.array([[(x0+(x1-x0)*u, -2.22-1.27*q, F+2.55-.55*q-.20*math.sin(math.pi*q)*math.sin(math.pi*u)-.05*abs(math.sin(u*9))*(1-q)) for u in U] for q in Q_])
        for sg in (1, -1):
            m.grid(HIDE, G+(0, 0, .008*sg), np.array([[(u*(x1-x0)/2., q*.7) for u in U] for q in Q_]), np.array([.95, .8, .68])*(1. if sg > 0 else .6), True, flip=np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2]*sg < 0)
        p.hidedrop(m, (x0+.05, -3.47, F+1.95), (x1-.05, -3.47, F+1.95), .45, 1, R, np.array([.95, .8, .68]))
    s.piece("GalleryPatches", m, kind="building")
    # the glass trunks
    big = [(-17.5, -4., 12.6, 2.35, 3, -.55, ()), (-13.4, 5.0, 10.4, 1.7, 5, -.95, ()), (-22.6, -16.4, 9.2, 1.7, 7, -.2, ()), (-23.6, -10.2, 15.4, 2.05, 9, -.35, ((-.75, 7.4, .30), (-.9, 4.8, .26)))]
    for i, (x, y, h, r, seed, door, win) in enumerate(big):
        m = mesh.Mesh()
        g.made(m, "bole", (0, 0, 0), (door if door is not None else seed)+math.pi/2, h, (.95, 1.0, 1.12, .82)[i], (1., .96, 1.), solid=False)
        m.hull([(r*.95*math.cos(a), r*.95*math.sin(a), z) for a in np.linspace(0, math.tau, 13)[:-1] for z in (0, h*.7)])
        s.piece(f"GlassTrunk{i+1}", m, kind="building", at=(x, y, float(land(x, y))-.35), big=True)
    m = mesh.Mesh()                                                    # hides over the doors, laced to a pole
    for x, y, h, r, seed, door, win in big:
        if door is None:
            continue
        o = np.array([math.cos(door), math.sin(door), 0])
        t = np.array([-o[1], o[0], 0])
        q = np.array([x, y, float(land(x, y))-.25])+o*(h*.255+.12)
        p.bar(m, q-t*1.3+(0, 0, 2.72), q+t*1.3+(0, 0, 2.76), .11, .11, R)
        p.hidedrop(m, q-t*1.1+(0, 0, 2.70), q+t*.05+(0, 0, 2.70), 2.2, 1, R)
        p.hidedrop(m, q+t*.45+(0, 0, 2.72), q+t*1.15+(0, 0, 2.72), 1.0, 1, R, np.array([1., .8, .7]))
        for e in (-1.2, 1.2):
            craft.member(m, q+t*e+(0, 0, 2.74), q+t*e-o*.7+(0, 0, 3.0), .06, .06, RUST, "bar", seed=1)
    s.piece("TrunkHide", m, kind="furniture")
    for i in range(1):
        m = mesh.Mesh()
        for k in range(26):                                            # casts of the roots, washed out of the ground
            j = k % 4
            a = k*2.4+j
            X, Y, h, r = big[j][:4]
            q = [(X+(r+.2+e)*math.cos(a+.1*e), Y+(r+.2+e)*math.sin(a+.1*e)) for e in (0, .9, 1.9, 2.8)]
            g.tube(m, GLASS, g.smooth([(u, v, float(land(u, v))+w) for (u, v), w in zip(q, (.30, .16, .05, -.2))], 8), np.linspace(.30, .07, 8)*R.uniform(.6, 1.1), 7, col=R.uniform(.9, 1.3))
        s.piece("GlassRoots", m, kind="building")
    # the fire in the middle, the salvage, the old mouth
    K, bed, wide = p.kiln(1.75, 2.9)
    kx, ky = 3.2, -9.6
    s.piece("EverKiln", K, kind="building", at=(kx, ky, float(land(kx, ky))-.05), yaw=-.5)
    b = np.array([[math.cos(-.5), -math.sin(-.5)], [math.sin(-.5), math.cos(-.5)]])@np.array(bed[:2])
    s.fire("ever-fire", "forge", (kx+b[0], ky+b[1], float(land(kx, ky))+bed[2]), .8, light_at=[round(float(kx+b[0]*1.7), 2), round(float(ky+b[1]*1.7), 2), 1.3], shadow=False, fixture="built in")
    s.fire("ever-smoke", "smoke", (kx, ky, float(land(kx, ky))+3.2), light=False, why="the head of the kiln")
    s.piece("Rail", p.rail(9.), kind="furniture", at=(4.4, -4.9, float(land(8, -4.6))-.02), yaw=.06)
    s.store("OreCart", p.ore_cart(), kind="furniture")
    s.use("OreCart", (7.4, -4.72, float(land(7.4, -4.7))+.18), .06, what="slag for the kiln")
    s.store("OreCartEmpty", p.ore_cart("empty", None), kind="furniture")
    s.use("OreCartEmpty", (-1.2, -14.4, float(land(-1.2, -14.4))-.02), .9, what="turned to a planter for reed cuttings")
    for i, (x, y, z, q) in enumerate(((14.8, 9.6, 18.0, .9), (20.6, 10.8, 15.4, .7))):
        s.fire(f"neck-smoke-{i+1}", "smoke", (x, y, z), light=False, why="the old mine breathes out here")
    s.piece("SlagHeap", p.slagheap(3.0, 1.6), kind="furniture", at=(9.4, -12.4, float(land(9.4, -12.4))))
    s.piece("SlagHeapSmall", p.slagheap(1.7, .8, "slag two", 50), kind="furniture", at=(-4.6, -17.6, float(land(-4.6, -17.6))))
    s.piece("GlassHeap", p.slagheap(1.5, .7, "glass heap", 60), kind="furniture", at=(1.6, -18.9, float(land(1.6, -18.9))), yaw=1.)
    m = mesh.Mesh()
    hoist.wheel(m, (0, 0, 1.18), (0, 1, 0), 1.25, p.RUST_WOOD, "bar", deep=.12, wide=.12, spokes=7, spoke=.06, hub=(.13, .3), n=18)
    s.piece("OldWheel", m, kind="furniture", at=(6.6, -14.9, float(land(6.6, -14.9))-.1), yaw=.5)
    m = mesh.Mesh()                                                    # the old mouth kept as a shrine: its burnt frame stands before the hole in the hill
    g.made(m, "portal", tall=3.15, wide=1.06, deep=.62, solid=False)
    for k in (-1, 1):
        m.solid((k*1.62, 0, 1.4), (.46, 1.9, 2.8))
    m.solid((0, 0, 2.98), (3.6, 1.9, .3))
    s.piece("MouthShrine", m, kind="building", at=(13.25, .75, float(land(13.25, .75))*.0+.12), yaw=-.32)
    m = mesh.Mesh()                                                    # hides laced in frames to dry
    g.made(m, "hide", tall=2.35)
    s.store("HideFrame", m, kind="furniture")
    for x, y, a, k in ((-9.6, -12.6, -.5, 1.), (6.8, -18.6, .9, .95), (-13.2, -10.2, -.9, .92), (-20.4, -6.6, .5, .95), (3.4, -17.0, .35, .9), (16.6, -4.6, .2, 1.)):
        s.use("HideFrame", (x, y, float(land(x, y))-.05), a, k)
    s.piece("DarkMine", dark("walk"), at=(14.15, 3.3, .3), yaw=-.34, door=True, what="the old mine")
    m = mesh.Mesh()
    g.talus(m, V, R, 210, (.06, .55), BURN, (1.2, 1.1, 1.05))
    s.piece("YardStones", m, kind="building")
    m = mesh.Mesh()                                                    # the fire that still runs under the crust: a few cracks at the yard's edges, sulphur beside them
    runs = [g.fissure(m, V, (x, y, float(land(x, y))+.1), (math.cos(a), math.sin(a), 0), L, R, w, k) for x, y, a, L, w, k in ((-10., -13.6, 2.6, 6., .50, 4), (5.4, -5.2, -.3, 4.2, .34, 3), (-10.8, 5.0, 1.7, 7.5, .60, 5), (12.6, -11.4, -.5, 6.5, .55, 4), (-5., 13., .5, 6., .45, 3), (2., -22.8, 3.0, 5.5, .42, 3))]
    P = np.concatenate(runs)
    g.crust(m, V, R, (.95, .82, .20), 190, (.03, .12), lambda v: (np.linalg.norm(v[:, None, :2]-P[None, ::4, :2], axis=-1).min(1) > .3) & (np.linalg.norm(v[:, None, :2]-P[None, ::4, :2], axis=-1).min(1) < .8), beds=16, wide=.4)
    s.piece("YardFire", m, kind="building")
    m = mesh.Mesh()
    p.stump(m, (0, 0, 0), .5, 1.6, R)
    s.store("BurntStump", m, kind="furniture")
    m = mesh.Mesh()                                                    # stumps the fire left, and the dead sedge that comes back between
    for x, y, q, h in ((3.6, -21.4, .55, 1.5), (-5.6, -22.4, .5, 1.1), (13.6, -16.8, .52, 1.9), (-7.4, -20.6, .40, 1.3), (-15.8, -17.2, .45, 1.6), (17.2, -10.6, .5, 2.3), (-26., -15.4, .5, 1.5), (9., 19., .5, 2.1), (22.6, -18.4, .55, 1.4), (-28., 9.4, .5, 2.4)):
        s.use("BurntStump", (x, y, float(land(x, y))-.08), x*1.7, h/1.6)
    T = [(x, y, float(land(x, y))) for x, y in ((R.uniform(-30, 30), R.uniform(-26, 24)) for _ in range(420)) if (abs(x) > 11 or y < -15.5 or y > 7) and np.hypot((x-HILL[0])/12.5, (y-HILL[1])/10.5) > 1.02 and np.sin(x*.7+1)*np.sin(y*.6+2) > .1 and np.hypot((x+17)/8.5, (y-16)/8) > 1]
    from furnishing import SPOTS
    T = [q for q in T if all(np.hypot(q[0]-k[2], q[1]-k[3]) > 1.6 for k in SPOTS["BurnerYard"])]
    g.grass(m, T[:170], R, (.35, 1.0), (.74, .60, .44), 12)
    s.piece("BurntSedge", m, kind="building")
    for i, (a, b, q) in enumerate(POOLS):
        s.water.append(dict(id=f"rain-{i+1}", level=float(land(a, b))+.21, outline=[(a+q*1.5*math.cos(u), b+q*.95*math.sin(u)) for u in np.linspace(0, math.tau, 17)[:-1]], what="rain standing on baked clay, black"))
    z = H.drop((-17.4, 11.6, 1.5))
    s.fire("pit-1", "hearth", (-17.4, 11.6, z), 1.5, own_logs=True, fixture="built in: the fire that lifted the crust")
    for i, (x, y) in enumerate(((-8.5, -9.6), (-10.6, 6.))):
        s.light(f"seam-{i+1}", (x, y, .7), 6., (1., .34, .10), 1.0, fixture="fire in the cracks of the ground")
    m, P = mesh.Mesh(), []
    for x, y, a in ((-3.6, -17.6, .4), (8.6, -8.2, 2.6), (-12.4, -15.4, 3.4), (12.6, -7.8, .8)):
        P.append(p.lamppost(m, (x, y, float(land(x, y))), R, way=a))
    s.piece("YardLampPosts", m, kind="furniture")
    for i, q in enumerate(P):
        s.fire(f"post-{i+1}", "lantern", q, light=i != 1, **({"why": "the kiln's fire lights it"} if i == 1 else {}), fixture="held: a lantern on the post's arm")
    for i, (x, y, z) in enumerate(((-6.9, -1., F+2.0), (8.9, .8, F+2.0), (-15.0, -5.5, 2.3))):
        s.fire(f"lamp-{i+1}", "lantern", (x, y, z), fixture="held: a lantern on its hook")
    for x, y, h, k in ((-30, 14, 12, "tree"), (-14, 27, 11, "tree"), (4, 26, 12.5, "tree"), (-34, -4, 12, "tree"), (31, -8, 11, "tree"), (28, 24, 12.5, "tree"), (-26, 26, 10, "tree"), (-38, 24, 12, "tree"), (14, 34, 12, "tree"), (-4, 38, 11, "tree"), (38, 10, 12, "tree"), (-44, 8, 12, "tree"), (-24, 40, 12, "tree"), (26, 40, 12, "tree"), (46, -2, 12, "tree"), (40, 30, 12, "tree"), (-9, 23, 1.6, "shrub"), (-28, 20, 1.8, "shrub"), (1, 23, 1.4, "leafy"), (29, -14, 1.5, "shrub")):
        s.plant(k, (x, y, float(land(x, y))-.08 if abs(x) < 31 and abs(y) < 27 else float(land(x, y))-.1), h, h*.7 if k == "tree" else None)
    s.ground = (-100, -100, 100, 100, around, ASH)
    s.door("burnt/hall", "HideWest", (-6.35, 0, F), -math.pi/2, (-7.7, 0, F, -math.pi/2), "hall/in", "into the hung gallery", clear=(1.25, 2.1))
    s.door("burnt/trunk", "HideTrunk", (*(np.array([-17.5, -4.])+o[:2]*3.05), float(land(-17.5, -4))), math.atan2(-o[0], o[1]) if False else -.55+math.pi/2, (*(np.array([-17.5, -4.])+o[:2]*4.5), .0, -.55-math.pi/2), "glass/in", "into the glass trunk", clear=(1.2, 2.2))
    s.door("burnt/mine", "DarkMine", (14.15, 3.3, .3), math.pi-.34, (13.55, 1.35, .25, math.pi-.34), "fire/in", "down into the old mine", clear=(2.6, 2.9))
    s.extra.update(exposure=1.35, haze=.0)
    s.view("the yard at dusk", (-1.6, -25.6, 2.4), (-2.2, 0, 6.0), 16)
    s.view("among the glass trunks", (-7.2, -8.6, 1.7), (-21, -4.5, 5.0), 18)
    s.view("the lifted crust", (-8.6, 5.6, 1.8), (-17.4, 15.5, 2.6), 18)
    s.view("the old mouth and the hill", (4.6, -9.2, 1.75), (15.6, 6, 4.6), 20)
    return s


def glass_in():
    return p.trunk(6.6, 3.7, 4, None, tuple((w-.1, q, a*.46) for w, q, a, b in THINS), .42, 14000, inside=True)


THINS = ((2.72, 1.55, 1.05, 2.2), (-2.42, 1.65, .85, 1.9), (1.72, 1.5, .95, 2.0), (2.5, 4.7, .9, 1.7), (-1.1, 4.8, 1.0, 1.8), (.7, 4.9, .8, 1.5))          # thin places in the knapper's walls: angle from the door's, height, breadth, length
SHELVES = ((2.32, 1.62, 1.15), (2.32, 2.06, .95), (-2.02, 1.60, 1.10), (-2.02, 2.04, .90))          # angle, height of the top, length


def glass_home():
    s = Space("GlassHome", "A knapper's home in a glass trunk", "One round room over another in a trunk of black glass. The knapper works below, on the warm side; the family sleeps above.", "burnt", kind="home", people="mine-burners")
    R = rand("glass home")
    T, W = carved("glasshome", glass_in)
    d = np.linalg.norm(W.V[:, :2], axis=1)
    for q in W.meshes(GLASS, None, None, colour=np.clip(p.glass_colour(W, .3, .35)*1.2, 0, 1.), cell=None, pick=lambda m, n, up: np.where((n*m*(1, 1, 0)).sum(1) > 0, "drop", "")).values():
        M = mesh.Mesh()
        for k, v in q.merged().items():
            if k != "drop":
                M.tris(k, v[0], v[1], v[2], v[3])
        A = np.linspace(0, math.tau, 17)
        for a, b in zip(A[:-1], A[1:]):
            M.hull([(r*math.cos(w), r*math.sin(w), z) for w in (a, b) for r in (3.2, 3.9) for z in (-.3, 6.4)])
        s.piece("GlassHomeWall", M, kind="room")
    m = mesh.Mesh()
    for w, q, a, b in THINS:
        w -= .1
        o= np.array([math.cos(w), math.sin(w), 0])            # a web of glass as thin as a hand, behind the hole its own chips have left
        h = 2.95 if q < 3 else 2.3
        g.panel(m, "pane", o*3.74+np.array([0, 0, q-h*.5]), -o, h, .86, .44, 0., face=.5, edge=.10)
        s.light(f"thin-{w:.1f}", (2.35*math.cos(w), 2.35*math.sin(w), q), 3.4, (1., .62, .58), .22, False, "daylight", "the low sun through a thin place in the glass")
    s.piece("ThinGlass", m, kind="room")
    m = mesh.Mesh()
    for i, (w, q, L) in enumerate(SHELVES):
        w -= .1
        c = (2.72*math.cos(w), 2.72*math.sin(w), q)
        p.wallshelf(m, c, w+math.pi/2, L, R)
        s.reserve(f"shelf-{i+1}", "top", (*c[:2], q+.005), w+math.pi/2, (L-.08, .24, .36), True)
    for a, b in (((-2.75, .9, 2.52), (2.3, 1.5, 2.55)), ((-2.6, -1.3, 2.50), (1.2, -2.6, 2.56))):                    # lines under the beams: scraped hides, reeds put by
        L = craft.sag(np.array(a), np.array(b), .12, 9)
        craft.rope(m, L, .012, REED, sides=4)
        for i in range(1, 8):
            q = np.array(L[i])
            d = (np.array(b)-np.array(a))/np.linalg.norm(np.array(b)-np.array(a))
            if i % 3 == 1:
                p.hidedrop(m, q-d*.20, q+d*.22, R.uniform(.45, .62), 1, R, (np.array([1., .8, .66]), np.array([1., .9, .8]))[i % 2], 2)
            elif i % 3 == 2:
                for _ in range(9):
                    e = q+(R.uniform(-.06, .06), R.uniform(-.06, .06), -R.uniform(.30, .5))
                    g.tube(m, REED.mat, [q+(R.uniform(-.015, .015), R.uniform(-.015, .015), .02), (q+e)/2, e], [.006, .007, .003], 3, tile=1., col=R.uniform(.6, 1.05))
                craft.bind(m, q-(0, 0, .05), (0, 0, 1), .022, 3, REED, rope=.008, sides=5)
    p.shards(m, [(-1.55+R.gauss(0, .55), .95+R.gauss(0, .42), .0) for _ in range(150)], R)
    for w, z in ((1.25, 2.05), (-1.62, 2.15)):
        g.coil(m, (2.98*math.cos(w), 2.98*math.sin(w), z), (-math.cos(w), -math.sin(w), 0), R, .2)
    p.netswag(m, (-2.5, 1.35, 2.5), (-1.3, 2.4, 2.5), .7, R, .30, 0)
    s.piece("KnapperFittings", m, kind="room")
    m = mesh.Mesh()
    from shapely.geometry import Point, box
    from lite import cover
    disc = Point(0, 0).buffer(3.30, 32)
    F2 = 3.05
    cover.boards_over(m, disc, (1, 0), 0., CHARRED, w=.27, seed=3)
    hole = box(-.55, 1.5, .85, 3.0)
    m.poly(CHAR, [(3.4*math.cos(a), 3.4*math.sin(a), -.045) for a in np.linspace(0, math.tau, 25)[:-1]], [(0, .6)]*24, .12)
    cover.boards_over(m, disc.difference(hole), (0, 1), F2, CHARRED, w=.26, seed=5)
    A = np.linspace(0, math.tau, 13)
    m.hull([(3.3*math.cos(a), 3.3*math.sin(a), z) for a in A[:-1] for z in (-.3, 0.)])
    for x0, y0, x1, y1 in ((-3.1, -3.0, 3.1, 1.5), (-2.9, 1.5, -.55, 2.8), (.85, 1.5, 2.9, 2.8)):
        m.solid(((x0+x1)/2, (y0+y1)/2, F2-.1), (x1-x0, y1-y0, .2))
    for y in (-2.0, -.7, .7, 1.42):
        h = math.sqrt(3.42**2-y*y)
        p.bar(m, (-h, y, F2-.19), (h, y, F2-.19), .20, .24, R)
    for x in (-.62, .92):
        p.bar(m, (x, 1.42, F2-.19), (x, 3.1, F2-.19), .18, .22, R)
    m.add(works.ladder(F2, CHARRED, REED, w=.6, kind="pole", seed=4), at=(.15, 2.72, 0.))
    for x in (-.62, .92):
        works.pole(m, (x, 1.5, F2-.1), (x, 1.5, F2+1.0), .05, CHARRED, sides=6, seed=1)
    works.pole(m, (-.62, 1.5, F2+.92), (-.62, 3.0, F2+.92), .04, CHARRED, sides=6, seed=2)
    works.pole(m, (-.62, 1.5, F2+.92), (.92, 1.5, F2+.92), .04, CHARRED, sides=6, seed=5)
    s.piece("GlassHomeFloors", p.shade(m, (.62, .54, .50), (CHAR,)), kind="room")
    m = mesh.Mesh()                                                    # the top closed with poles and hide, a smoke hole in it
    top = 5.75
    for i in range(12):
        a = math.tau*i/12
        g.tube(m, CHAR, [(3.35*math.cos(a), 3.35*math.sin(a), top-.5), (1.9*math.cos(a), 1.9*math.sin(a), top+.45), (.5*math.cos(a+.2), .5*math.sin(a+.2), top+.95)], [.07, .06, .045], 6, col=1.1)
    from stock import HIDE
    A = np.linspace(0, math.tau, 25)
    G = np.array([[(r*math.cos(a)*(1+.015*(i % 2)), r*math.sin(a)*(1+.015*(i % 2)), z+.05) for i, a in enumerate(A)] for r, z in ((3.38, top-.95), (1.95, top+.5), (.5, top+1.))])
    m.grid(HIDE, G, np.array([[(a*1.3, r) for a in A] for r in (0, .9, 1.7)]), .85, True, flip=True)
    s.piece("GlassHomeRoof", m, kind="room")
    s.piece("KnapHearth", knap_hearth(), kind="furniture", at=(-2.2, -.75, 0.), yaw=math.pi/2-.3)
    s.fire("knap-fire", "coals", (-2.05, -.80, .46), .5, light_at=[-1.55, -.55, 1.15], shadow=True, fixture="built in")
    x, y = 2.84*math.cos(-.1), 2.84*math.sin(-.1)
    m = mesh.Mesh()
    p.hidedrop(m, (0-.62, 0, 2.12), (.62, 0, 2.12), 2.1, 1, R)
    for k in (-1, 1):
        p.bar(m, (k*.70, .02, 0), (k*.70, .02, 2.2), .15, .17, R, up=(0, 1, 0))
    p.bar(m, (-.92, .02, 2.26), (.92, .02, 2.26), .18, .18, R)
    s.piece("HideTrunkIn", m, kind="furniture", at=(x, y, 0), yaw=-.1+math.pi/2-math.pi, door=True, what="out to the yard")
    s.door("glass/in", "HideTrunkIn", (x, y, 0), -.1+math.pi/2-math.pi+math.pi, (1.68, -.17, 0., -.1+math.pi/2), "burnt/trunk", "out to the yard", clear=(1.24, 2.1))
    s.zone("A", (-2.75, -2.75, 0), (2.75, 2.75, 2.8), 2.7)
    s.zone("B", (-2.75, -2.75, F2), (2.75, 1.4, F2+2.6), 2.4)
    s.light("day-high", (.6, -.6, F2+2.3), 5., (1., .66, .46), 2.6, True, "daylight", "the smoke hole and the thin glass")
    s.fire("work-lamp", "lantern", (-1.0, .9, 2.32), fixture="held: a lantern on the beam over the bench")
    s.ambient = (.070, .046, .038), (.040, .024, .020), (.054, .036, .030)
    s.extra.update(exposure=1.0, haze=.004)
    s.lives = [dict(who="the knapper", use="sleep", at="bed-1"), dict(who="the knapper's mate", use="sleep", at="bed-2")]
    s.view("from the door", (2.35, -.35, 1.65), (-2.4, -.4, 1.0), 15)
    s.view("the sleeping floor", (2.2, .9, F2+1.6), (-1.8, -1.2, F2+.7), 15)
    s.view("from the hearth", (-2.1, .9, 1.7), (2.2, -.3, 1.1), 15)
    return s


def knap_hearth():
    """A ring of slag stones with a hood of clay over its coals, where glass is kept hot to be knapped. It is worked from -y."""
    m = mesh.Mesh()
    g.made(m, "forge", tall=1.12, col=(.62, .56, .54), low=.7)
    return m


COILS = ((2.35, -1, 2.05), (9.4, 1, 2.05))


def gallery_hall():
    s = Space("GalleryHall", "The hung gallery", "The hall of the yard: a mine gallery lifted into the headframe. Its people eat, mend and quarrel here, before a small kiln lit from the fire outside.", "burnt", kind="hall", people="mine-burners")
    R = rand("gallery hall")
    L, w = 15.4, 5.2
    s.piece("GalleryHallShell", p.shade(p.shade(p.gallery(L, w, 3.0, 2.2, "hall inside", ("hide", "closed"), inside=True, holes=((1, -1), (3, 1), (5, -1), (5, 1))), (.50, .40, .30), (REED.mat,)), (.80, .72, .66), (CHAR,)), kind="room")
    K, bed, wide = p.kiln(1.0, 1.9, "hall kiln", .38)
    s.piece("HallKiln", K, kind="furniture", at=(L-1.5, 0, .02), yaw=-math.pi/2)
    s.fire("hall-fire", "forge", (L-1.5-.75, 0, .20), .60, light_at=[L-3.5, 0, 1.15], shadow=True, fixture="built in")
    m = mesh.Mesh()                                                    # a bed of slag and clay under the kiln, a hood of hide over it
    m.box(BURN, (L-1.5, 0, -.0), (2.9, 3.0, .055), 0., 1.3)
    s.piece("HallKilnBed", m, kind="furniture")
    m = mesh.Mesh()
    p.hidedrop(m, (0, -.62, 2.1), (0, .62, 2.1), 2.08, 1, R)
    s.piece("HideHall", m, kind="furniture", at=(.09, 0, 0), door=True, what="out to the stair")
    m = mesh.Mesh()                                                    # what is told: iron from nine burnt mines, hung along one wall
    for i, x in enumerate(np.arange(4.75, 6.4, .3)):
        craft.chain(m, [(x, w/2+.06, 2.45), (x, w/2+.06, 2.45-.2-.1*(i % 3))], RUST, "bar", link=.07, bar=.008)
        z = 2.15-.1*(i % 3)
        if i % 3 == 0:
            hoist.wheel(m, (x, w/2+.04, z-.16), (0, 1, 0), .16, p.RUST_WOOD, "bar", deep=.04, wide=.04, spokes=5, spoke=.03, hub=(.04, .06), n=10)
        elif i % 3 == 1:
            craft.member(m, (x, w/2+.04, z), (x+.03, w/2+.02, z-.5), .05, .025, RUST, "bar", seed=i)
        else:
            m.lathe(RUST.mat, (x, w/2+.04, z-.24), [(.10, 0), (.09, .08), (.05, .18), (.02, .22)], n=9)
    works.pole(m, (4.6, w/2+.08, 2.47), (6.5, w/2+.08, 2.47), .04, CHARRED, sides=6, seed=9)
    s.piece("MineIrons", m, kind="furniture")
    m = mesh.Mesh()
    for x, k, z in COILS:
        g.coil(m, (x, k*(w/2-.10), z), (0, -k, 0), R, .22)
    for x in np.arange(2.2, L-1.5, 2.2):                              # straps of old iron round each cap, a hook and a cord under it
        for y in (-1.5, -.1, 1.35):
            for z, h_ in ((2.98, .02), (3.33, .02)):
                m.box(RUST.mat, (x, y, z), (.33, .07, h_), 0., .8)
            for k in (-1, 1):
                m.box(RUST.mat, (x+k*.165, y, 2.99), (.016, .07, .35), 0., .8)
                for z in (3.05, 3.26):
                    m.lathe(RUST.mat, (x+k*.176, y, z), [(.016, -.008), (.016, .008), (.0, .012)], n=5)
        y = -.6 if int(x*3) % 2 else .75
        craft.chain(m, [(x, y, 2.97), (x, y, 2.78)], RUST, "bar", link=.05, bar=.006)
        craft.rope(m, [(x, y, 2.80), (x+.02, y+.015, 2.6), (x-.01, y, 2.42)], .010, REED, sides=3)
    s.piece("HallCoils", m, kind="room")
    s.zone("A", (.15, -w/2+.12, 0), (L-3.1, w/2-.12, 2.9), 2.8)
    s.door("hall/in", "HideHall", (.06, 0, 0), math.pi/2, (1.3, 0, 0., -math.pi/2), "burnt/hall", "out to the stair", clear=(1.25, 2.1))
    for i, (x, k) in enumerate(((3.3, -1), (7.7, 1), (12.1, -1), (12.1, 1))):
        s.windows.append(dict(id=f"gap-{i+1}", at=[x, k*w/2, 1.6], size=[2., 1.], yaw=0. if k < 0 else math.pi))
        s.light(f"gap-{i+1}", (x, k*(w/2-.35), 1.9), 4.4, (1., .60, .38), 2.2, i < 2, "daylight", "the evening through an open bay")
    s.fire("hall-lamp-1", "lantern", (4.4, 0, 2.35), fixture="held: a lantern hung from a cap")
    s.fire("hall-lamp-2", "lantern", (8.8, 0, 2.35), fixture="held: a lantern hung from a cap")
    s.ambient = (.085, .062, .048), (.050, .034, .026), (.066, .048, .036)
    s.extra.update(exposure=1.1, haze=.004)
    s.view("from the stair", (.7, .5, 1.7), (12, -.4, 1.2), 17)
    s.view("from the kiln", (11.6, -1.7, 1.7), (2, .8, 1.2), 17)
    s.view("the wall of irons", (7.8, -1.7, 1.6), (5.4, 2.6, 1.4), 18)
    return s


def galleries():
    H = Hollow((-10, -9.5, -7), (38, 27, 8.4), deep.BURNT.rock(seed=61, out=.8, rough=.26), h=.21).level((17.4, 17., 1.6), (21., 17.4, 1.6), (18.8, 13.4, 1.), (14.2, 11.8, 1.3), (20.8, 13.2, 1.4), (9.1, 3.7, 1.6), (4., 1., 2.))
    trod(H, [(-9, 0), (-3, 0), (-.4, .4), (4, .9), (9, 2)], [(9, 2), (14, 4.4), (17.4, 8.6), (19.6, 11), (20.5, 14)], [(24, 11), (27, 9.6), (29, 5.4), (28.4, .8), (25., -2.6), (21, -3.4)], [(20, -3.4), (16.2, -2.2), (13.4, -.8), (11.2, .4), (8., .9)])
    H.port((-8.2, 0, 4.0), (-1, 0), "walk")
    H.way([(-8.2, 0, 4.0), (-6.2, 0, 3.9), (-3.6, 0, 2.7), (-1.0, .3, 1.3), (1.4, .7, .1)], ["walk", (3., 3.), (3.4, 3.2), (3.6, 3.4), (5, 4)])
    H.room((6.6, 1.2, 0), (5.4, 4.4), 4.4, shape=Hollow.DOME, seed=2)                                    # the shrine chamber
    H.way([(10, 2, 0), (14, 4.4, -.4), (17.4, 8.6, -1.4), (19.6, 11, -1.9)], [(3.4, 3.1), (2.6, 2.7), (2.9, 2.7), (5, 3)])
    H.room((21.5, 14.4, -2.1), (12.4, 7.6), 3.7, shape=Hollow.LOW, seed=5, bays=.10, roof=.25, bed=lambda x, y: -2.1+.5*ease(np.hypot((x-21.5)/12.4, (y-14.4)/7.6), .6, 1.)-1.4*(1-ease(np.hypot((x-28.6)/3.0, (y-15.5)/2.1), .35, 1.)))       # the burnt hollow
    H.way([(27, 9.6, -2.), (29, 5.4, -2.4), (28.4, .8, -2.9), (25., -2.6, -3.1)], [(3.6, 3), (2.4, 2.6), (2.6, 2.7), (4.6, 3.4)])
    H.room((21.4, -3.6, -3.2), (6.2, 3.8), 4.2, seed=7, bays=.11)                                         # the crystal gallery
    H.way([(16.2, -2.2, -3.1), (13.4, -.8, -2.2), (11.2, .4, -.7), (9.6, .9, .0)], [(2.6, 2.6), (2.2, 2.4), (2.2, 2.5), (3, 3)])                 # and round again to the shrine
    H.shelf([(-7.0, 0, 3.97), (-6.0, 0, 3.86), (-3.6, 0, 2.7), (-1.0, .3, 1.3), (1.6, .7, .03)], 2.9, thick=1.6, under=.1, rough=.1)              # the stair's own floor, laid over what the beds have left
    pads(H, "FireGalleries")
    return H, H.cut(30000)


WAYS = np.concatenate([np.stack([np.interp(np.linspace(0, len(w)-1, 12*len(w)), range(len(w)), [q[i] for q in w]) for i in (0, 1)], -1) for w in (
    ((-8.2, 0), (-5.6, 0), (-3, 0), (-.4, .4), (2.4, .9)), ((10, 2), (14, 4.4), (17.4, 8.6), (19.6, 11)), ((27, 9.6), (29, 5.4), (28.4, .8), (25., -2.6)), ((16.2, -2.2), (13.4, -.8), (11.2, .4), (9.6, .9)))])          # where one walks from room to room


def burning(m, n, up):
    x, y, z = m.T
    a = np.sin(x*.62+1.3*np.sin(y*.45)+.5*z)+.5*np.sin(y*.9+z*.7+x*.2)
    wall = (n[:, 2] < .75) & (((x > 12.) & (y > 3.5) & (a > 1.02)) | ((x > 24) & (y < 6) & (y > -1.) & (a > .55)))
    floor = (n[:, 2] > .6) & (np.hypot((x-28.6)/2.9, (y-15.5)/2.0) < 1)
    crack = (n[:, 2] > .6) & (x > 14) & (y > 4) & (np.abs(y-14.2-2.4*np.sin(x*.42)) < .30) & (x < 27)
    return np.where(floor, VEIN, "")


def fire_galleries():
    s = Space("FireGalleries", "The burning galleries", "The old mine under the hill. Its first chamber is a shrine. Below, the peat has burnt away to a low black hollow where fire stands in the walls, and salts have grown back on the rock in colours.", "burnt", kind="lair", people="mine-burners")
    C, R = deep.BURNT, rand("fire galleries")
    H, V = carved("galleries", galleries)
    c = np.clip(C.colour(V, low=.34), 0, 1.3)*np.array([.34, .43, .56])
    v = V.V
    near = np.exp(-np.maximum(0, np.hypot((v[:, 0]-28.6), (v[:, 1]-15.5))-2.6)/2.4)[:, None]
    c = c*(1+near*np.array([.9, .15, -.1]))
    s.shell("FireRock", V, *C.sheets, colour=c, cell=24., pick=burning, rim={VEIN: .05})
    m = mesh.Mesh()
    g.talus(m, V, R, 170, (.1, .85), BURN, (.9, .8, .76))
    s.piece("FireStones", m, kind="room")
    m = mesh.Mesh()
    g.made(m, "rubble", tall=1.)
    s.store("BurntFall", m, kind="furniture")
    for i, (x, y, k) in enumerate(((18.6, 21.0, 1.3), (15.4, 19.4, 1.5), (25.4, 20.2, 1.4), (32.0, 17.6, 1.6), (24.2, 9.2, 1.1), (32.2, 11.8, 1.2), (12.4, 17.0, .9), (10.4, 4.6, 1.), (3.6, 4.0, 1.2), (24.6, -6.2, 1.1), (17.0, -5.4, .9), (28.4, 19.6, 1.))):
        z = H.drop((x, y, 1.0 if x < 12 else -.6 if y > 4 else -1.6))
        if z is not None:
            s.use("BurntFall", (x, y, z-.10*k), i*2.1, k)
    m = mesh.Mesh()                                                    # the fire that is still in the rock: cracks that fork up the walls and across the floor
    for i, (x, y, k) in enumerate(((25.3, 15.6, 1.), (14.2, 18.4, 1.), (24.2, 9.1, .9), (27.4, 18.9, 1.))):       # and where the floor has split
        f = H.drop((x, y, -.6))
        g.made(m, "wall", (x, y, f-.22), i*1.9+.4, .34*k, 1.02, lay=1, solid=False, ground=H, edge=.30, low=1.)
    g.crust(m, V, R, (.92, .80, .20), 200, (.04, .20), lambda v: (np.hypot(v[:, 0]-28.6, v[:, 1]-15.5) > 2.9) & (np.hypot(v[:, 0]-28.6, v[:, 1]-15.5) < 5.2) & (v[:, 2] < -.6), beds=12)
    s.piece("FireCracks", m, kind="room")
    for i, (x, y, z, r, h) in enumerate(((15.2, 18.8, -.8, 1.5, .34), (25.8, 19.4, -.8, 1.9, .42), (12.6, 15.2, -.8, 1.3, .30), (31.4, 18.4, -1., 1.4, .3), (23.2, 9.6, -.8, 1.2, .26), (24.0, 16.4, -.8, 1.5, .26), (27.0, 11.2, -.8, 1.4, .30), (31.6, 13.0, -.8, 1.3, .28))):       # ash that has drifted against the walls
        f = H.drop((x, y, z))
        if f is not None:
            m = mesh.Mesh()
            A = np.linspace(0, math.tau, 15)
            m.grid(ASH, np.array([[(x+r*q*(1+.2*math.sin(2*a+i))*math.cos(a), y+r*q*(1+.2*math.sin(3*a+i))*math.sin(a), f+k*h-.05) for a in A] for q, k in ((1.2, -.2), (.85, .28), (.45, .82), (.03, 1.))]), np.array([[(x+r*q*math.cos(a), y+r*q*math.sin(a)) for a in A] for q in (1.2, .85, .45, .03)])/1.5, np.array([1., .97, .92]), True)
            s.piece(f"AshDrift{i+1}", m, kind="rock")
    # what did not burn: pillars from floor to roof, and the walls, blocky, split by cracks with fire still in them
    m = mesh.Mesh()
    g.made(m, "pillar", tall=3.4)
    s.store("BurntPillar", m, kind="rock")
    for i, (x, y) in enumerate(((16.6, 14.4), (23.8, 18.2), (25.2, 12.0), (18.6, 19.2), (28.4, 11.0), (12.0, 16.4))):
        lo, hi = H.drop((x, y, -.8)), H.roof((x, y, -.8))
        if lo is not None and hi is not None:
            s.use("BurntPillar", (x, y, lo-.15), i*1.3+.4, (hi-lo+.45)/3.4)
    for n_, roll, mat in (("SeamWallA", 0, None), ("SeamWallB", 2, None), ("BurntWallA", 1, COLD), ("BurntWallB", 3, COLD)):
        m = mesh.Mesh()
        g.made(m, "wall", (0, 0, 0), 0., 3., 1., deep=2.4, roll=roll, mat=mat, solid=False, edge=.35)
        s.store(n_, m, kind="rock")
    WALLS = ("BurntWallA", "SeamWallA", "SeamWallB", "BurntWallB", "BurntWallA", "BurntWallB")
    j = 0
    for cx, cy, cz, rx, ry, reach, step in ((21.5, 14.4, -.7, 12.4, 7.6, 14.2, 2.3), (6.6, 1.2, 1.3, 5.4, 4.4, 6.6, 2.4), (28.2, 3.4, -1.2, 1.4, 3.2, 3.0, 2.8), (14.6, 5.2, .9, 2.2, 1.6, 2.4, 2.8)):
        t = np.linspace(0, math.tau, 721)
        L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(rx*np.cos(t)), np.diff(ry*np.sin(t))))])
        for u in np.interp(np.arange(0, L[-1]-step*.6, step), L, t):
            d = np.array([rx*math.cos(u), ry*math.sin(u), 0.])
            q = H.hit((cx, cy, cz), d)
            if q is None or np.hypot(*(q-(cx, cy, cz))[:2]) > np.hypot(*d[:2])*1.12+.9:
                continue                                               # a way on
            o = unit(H.out_(q)*(1, 1, 0))
            w = np.array([-o[1], o[0], 0])
            if any((lambda e: e is None or np.linalg.norm(e-q) > 2.6)(H.hit(q+o*1.1+w*k, -o, 4.)) for k in (-1.2, 1.2)):
                continue                                               # it would stand across the edge of one
            if np.linalg.norm(np.array([q+o*.55+w*k for k in (-1.4, -.7, 0, .7, 1.4)])[:, None, :2]-WAYS[None], axis=-1).min() < 1.25:
                continue                                               # it would stand in a passage
            f = H.drop(tuple(q+o*.9))
            r_ = H.roof(tuple(q+o*.9))
            if f is None or r_ is None:
                continue
            s.use(WALLS[j % 6], tuple(q+o*.16+(0, 0, f-q[2]-.25)), math.atan2(o[0], -o[1]), float(np.clip((r_-f+.3)/3., .95, 1.4)))
            j += 1
    m = mesh.Mesh()
    g.made(m, "wall", (0, 0, 0), 0., .80, .56, lay=-1, mat=COLD, solid=False, edge=.35)
    s.store("BurntRoof", m, kind="rock")
    for i, (x, y) in enumerate(((13.4, 14.6), (16.2, 17.2), (17.0, 11.6), (19.6, 14.8), (22.0, 11.2), (21.8, 17.8), (25.4, 15.2), (28.6, 13.6), (28.4, 17.6), (31.2, 15.4), (25.0, 9.4), (19.2, 17.8), (14.6, 12.0), (22.4, 14.2), (27.0, 11.0), (12.0, 17.0))):
        z = H.roof((x, y, -.8))
        if z is not None:
            s.use("BurntRoof", (x, y, z-.38), i*1.571+.2, 1.05)
    # the shrine chamber: a burnt set over the stair's foot, the first cart, hands on the wall
    s.piece("ShrineSet", p.portal(2.7, 2.7, "shrine set", 1.7), kind="furniture", at=(3.0, 1.0, .25), yaw=-math.pi/2)
    s.piece("ShrineTable", shrine_table(), kind="furniture", at=(9.1, 3.7, .02), yaw=-.65)
    s.fire("shrine-fire", "brazier", (9.1, 3.7, 1.02), .62, light_at=[8.4, 2.9, 1.7], shadow=True, fixture="built in")
    s.piece("DarkFire", dark("walk"), at=(-8.1, 0, 4.0), yaw=math.pi/2, door=True, what="up to the yard")
    # crystal, by its salt: green from copper, yellow, violet, red
    m = mesh.Mesh()
    for i, (x, y, z, col, n, k) in enumerate(((17.4, -6.2, -2.6, (.18, .85, .42), 13, 1.5), (21.6, -7.0, -2.4, (.95, .72, .12), 11, 1.3), (25.6, -5.4, -2.4, (.58, .28, .95), 13, 1.6), (17.0, -1.6, -2.4, (.95, .22, .12), 9, 1.0), (22.6, -.2, -2.6, (.20, .62, .95), 11, 1.2), (20., -3.6, 1.2, (.18, .85, .42), 9, 1.0), (24., -3.8, 1.0, (.95, .72, .12), 8, .9))):
        g.crystals(m, H, (x, y, z), R, col, n, (.2, k), .75)
    for col, f in (((.18, .85, .42), lambda q: (q[:, 0] < 19.5) & (q[:, 1] < -2.)), ((.95, .72, .12), lambda q: (q[:, 0] > 19.5) & (q[:, 0] < 23) & (q[:, 1] < -2.)), ((.58, .28, .95), lambda q: (q[:, 0] > 23) & (q[:, 0] < 28) & (q[:, 1] < -2.)), ((.95, .22, .12), lambda q: (q[:, 0] < 20) & (q[:, 0] > 15) & (q[:, 1] > -3) & (q[:, 1] < 2) & (q[:, 2] < 1.5))):
        g.crust(m, V, R, col, 230, (.04, .34), lambda q, f=f: f(q) & (q[:, 1] < 2.) & (q[:, 2] < 1.6))
    s.piece("SaltCrystal", m, kind="room")
    m = mesh.Mesh()                                                    # and what has grown at the foot of the burnt hollow's walls
    for x, y, col, n in ((24.6, 6.7, (.58, .28, .95), 7), (30.4, 9.0, (.18, .85, .42), 7), (31.9, 12.0, (.92, .92, .95), 6), (22.0, 21.0, (.95, .72, .12), 7), (13.0, 19.0, (.18, .85, .42), 6)):
        g.crystals(m, H, (x, y, -1.5), R, col, n, (.10, .55), .45)
    s.piece("HollowSalt", m, kind="room")
    m = mesh.Mesh()
    for i in range(9):
        a = i*2.1
        q = H.snap((28.6+3.6*math.cos(a), 15.5+2.7*math.sin(a), -1.6), 0)
        g.crystals(m, H, q, R, (.95, .82, .14), 6, (.08, .3), .4)
    s.piece("Sulphur", m, kind="plant" if m.count < 1790 else "room")
    for i, (x, y, col) in enumerate(((18.2, -4.4, (.30, .95, .55)), (24.6, -4.2, (.72, .45, 1.)), (21.4, -2., (.95, .75, .35)))):
        s.light(f"salt-{i+1}", (x, y, -1.9), 5.5, col, 2.2, i == 0, fixture="crystal lit by the fire in the wall behind it")
    for i, (x, y, w, on) in enumerate(((28.0, 15.0, 1.4, True), (29.6, 16.0, 1.1, False), (28.9, 14.6, .9, False), (27.4, 16.2, .8, False))):
        z = H.drop((x, y, -.8))
        s.fire(f"vent-{i+1}", "hearth" if w > 1 else "brazier", (x, y, z), w, light=on, **({} if on else {"why": "the first of them lights the pit"}), own_logs=True, **({"light_at": [27.2, 14.6, -.2], "shadow": True} if on else {}), fixture="built in")
    for i, (x, y, d) in enumerate(((21., 21., (0, 1, 0)), (12.2, 14., (-1, 0, 0)), (33., 11., (1, 0, 0)), (17., 9.2, (-.6, -.6, 0)))):
        q = H.hit((21.5 if i != 3 else 19., 14.4 if i != 3 else 11., -1.0), np.array([x, y, 0])-np.array([21.5 if i != 3 else 19., 14.4 if i != 3 else 11., 0]))
        if q is not None:
            s.light(f"wall-{i+1}", q+(np.array([21.5, 14.4, -1.])-q)*.12+(0, 0, .3), 4.6, (1., .68, .44), .9, i < 2, fixture="fire in the cracks of the wall")
    s.light("passage-1", (15.4, 5.6, .8), 5., (1., .62, .38), .9, fixture="fire in the cracks of the wall")
    s.light("passage-2", (28.4, 3.2, -1.4), 5., (1., .62, .38), .9, fixture="fire in the cracks of the wall")
    s.light("stair", (-4.6, .1, 5.4), 5.5, (.78, .82, .80), 1.0, False, "daylight", "the day down the cold neck")
    s.light("back-way", (13., -.7, -.4), 4.5, (1., .42, .16), .8, fixture="fire in the cracks of the wall")
    # the salt-gatherers' camp in the hollow
    s.piece("BoilingPans", pans(), kind="furniture", at=(20.8, 13.2, H.drop((20.8, 13.2, 0))+.0), yaw=.4)
    s.fire("pan-fire", "cook", (20.8, 13.2, H.drop((20.8, 13.2, 0))+.12), .7, light=True, shadow=True, fixture="built in")
    s.zone("C", (13.6, 9.6, -2.07), (25.6, 18.6, .8), 2.6)
    s.door("fire/in", "DarkFire", (-8.1, 0, 4.0), -math.pi/2, (-6.3, 0, 3.95, -math.pi/2), "burnt/mine", "up to the yard", clear=(2.6, 2.9))
    s.ambient = (.046, .042, .042), (.030, .022, .018), (.036, .031, .029)
    s.fog = dict(near=5., far=60., most=.35, colour=(.040, .030, .027))
    s.extra.update(exposure=1.25, haze=.005)
    s.view("down the stair", (-3.2, 0, 4.7), (6.8, 1.4, .9), 18)
    s.view("the shrine in the first chamber", (5.2, -1.9, 1.75), (9., 3.6, 1.3), 16)
    s.view("the burnt hollow", (17.0, 16.6, -.3), (25.6, 11.4, -1.3), 16)
    s.view("the wall of fire", (21.4, 16.4, -.4), (29.4, 14.6, -1.3), 18)
    s.view("the salt gallery", (25.2, -2.4, -1.5), (18.4, -4.8, -2.0), 16)
    return s


def shrine_table():
    """Two sleepers and a sheet of boiler iron, the fire dish on it, clay pressed along its edge by every guest."""
    m, R = mesh.Mesh(), rand("shrine table")
    for x in (-.75, .75):
        for z in (.14, .42, .70):
            p.bar(m, (x, -.45, z), (x, .45, z), .28, .27, R)
    craft.member(m, (-1.15, 0, .88), (1.15, 0, .88), .95, .07, RUST, "plate", seed=2)
    m.lathe(RUST.mat, (0, 0, .92), [(.18, 0), (.36, .06), (.44, .16), (.41, .17), (.33, .08), (.0, .06)], n=14)
    for i in range(16):
        x = -1.1+2.2*i/15
        m.lathe(ASH, (x, -.46, .90), [(.055, 0), (.05, .04), (.02, .07), (.001, .075)], n=6, col=R.uniform(1., 1.5))
    m.solid((0, 0, .46), (2.3, .95, .92))
    return m


def pans():
    """Two iron pans over a trench of coals, where salt and sulphur are boiled down."""
    m = mesh.Mesh()
    g.made(m, "pans", tall=.42)
    return m
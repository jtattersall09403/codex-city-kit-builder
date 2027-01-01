"""Scene 3, the egg bank: a root of Helstrom's Hist humps over black water with a woven room under it, and on the far bank the Sedge-Wardens camp by their young Hist. Two peoples side by side."""
import math

import numpy as np

from place import Place, rk
import crown
import decks
import hang
import lodge
import road
import roots
import sap
import trade
from lite import mesh, wares, works
from village import far, hearth, lamp_arm, mid, recentre

S = math.pi/2


def ground(x, y):
    """West the root's bank, east the Wardens' low fen, a channel between."""
    w = 1.15+1.9*np.clip((y-6)/7, 0, 1)**2*(3-2*np.clip((y-6)/7, 0, 1))
    c = np.abs(x+1.2+1.8*np.sin(y*.12))
    k = np.clip((c-3.6)/3.4, 0, 1)
    k = k*k*(3-2*k)
    side = np.where(x < -1.2, w, .62+.10*np.sin(x*.5)*np.sin(y*.4))
    front = np.clip((y+17+1.5*np.sin(x*.2))/5, 0, 1)
    z = -1.6+(side+1.6)*k*front*front*(3-2*front)
    p = np.exp(-(np.hypot(x-15.5, y+7.5)/4.1)**10)          # the Hist's own ground is level: its pool lies in it
    z = z*(1-p)+.62*p
    m = np.exp(-(((x+14.6)/3.0)**6+((y-9.2)/3.8)**6))          # the way to the eggs is trodden level
    return z*(1-m)+1.15*m


def door_hide(w, h, y, z=0.):
    """A hide hung in a door as wide as w and as high as h, `y` before the origin, drawn to its left side and tied."""
    M = mesh.Mesh()
    u, v = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 12))
    pinch = 1-.62*np.exp(-((v-.60)/.22)**2)-.30*v
    wave = np.sin(u*17+v*2)
    X = np.stack([-w/2-.01+u*w*.73*pinch, -y-.05*wave*(.5+v), z+h-(h-.08)*v], -1)
    N = rk.unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1))+(0, -1e-3, 0))
    N = np.where(N[..., 1:2] > 0, -N, N)
    a, b = rk.strand.rise(rk.DYES, "hide")
    for k in (1, -1):
        rk.sheet(M, rk.CLOTH, X-(0, .004*k, 0), np.stack([u*.5, a+(b-a)*(.04+.92*v)], -1), N*k, np.repeat((.95-.18*wave)[..., None], 3, -1)*np.array([.95, .72, .50])*(1 if k > 0 else .6))
    q = z+h*.43
    rk.wand(M, [(-w/2-.05, -y, q), (-w/2+.20, -y-.09, q-.03), (-w/2+.43, -y, q)], .014, row="rope", sides=5, col=.8)
    return M


def outside():
    P = Place("egg-bank", (0, 220), ground)
    g = P.g
    a, top = roots.arch(15.5, 5.0, .95, seed=3, wide=1.3)
    x_ = np.linspace(-6.6, 6.6, 23)
    top = np.stack([x_, .35*np.sin(x_*.4+3), top(x_)], 1)
    hang.green(a, top[:, :3]-(0, 0, .95), .97, 260, 21, .8, ("mat", "mat", "mat", "mat", "fern", "trails"), 1.5, (.66, .76, .38), bare=.75)
    hang.hair(a, top[:, :3]-(0, 0, .95), .95, 46, 1.5, 22, rk.LIVE)
    crown.vines(a, [p_-(0, sd*.8, 1.0) for p_ in top[2:-2] for sd in (-1, 1)], 2, 1.8, 23)
    hang.mossy(a, 1., seed=3)
    PD = mesh.Mesh()
    hang.cushions(a, 115, (.10, .36), up=.05, seed=3, into=PD, keep=lambda p: not (abs(p[1]) < .75 and p[2] > 1.))
    P.put("ArchMoss", -1.2, -2.0, .55, .08, "moss on the flanks of the arch", PD, True)
    P.put("Arch", -1.2, -2.0, .55, .08, "the root's great hump, steps pared along its back", a, True)
    M = mesh.Mesh()          # it goes under and comes up again, and so into the bank
    A_, r_ = roots.great(M, [(6.0, -1.0, -1.6), (8.6, .2, .4), (11.2, 1.0, 1.0), (13.8, .8, .2), (16.4, 0, -1.2)], [.95, .95, .85, .7, .5], seed=6, strands=5)
    hang.green(M, A_, r_, 40, 3, .8, side=1.3)
    A_, r_ = roots.great(M, [(-8.9, -2.0, -1.2), (-9.9, -1.0, 1.1), (-10.9, 1.6, 2.4), (-10.9, 5.4, 2.6), (-11.0, 9.0, 1.9), (-11.4, 13., .5)], [1.1, 1.15, 1.2, 1.15, 1.1, 1.0], seed=7, strands=6, sides=56, n=60)
    hang.green(M, A_, r_, 170, 4, 1., ("mat", "mat", "mat", "fern", "ivy", "trails"), 1.4)
    hang.hair(M, A_, r_, 30, .9, 5, rk.LIVE, floor=1.)
    roots.great(M, [(-17.5, 1.5, -.6), (-17.6, 4.5, 1.4), (-17.4, 8.0, 3.6), (-16.0, 11.5, 3.2)], [.5, .5, .5, .45], seed=8, strands=2, sides=10)
    hang.mossy(M, 1., seed=4)
    PD = mesh.Mesh()
    hang.cushions(M, 90, (.10, .36), up=.20, seed=4, into=PD)
    P.put("RunsMoss", 0, 0, 0, 0, "moss on the root where it runs", PD, True)
    P.put("Runs", 0, 0, 0, 0, "the same root, going under and coming up", M, True)
    # the egg-minders' woven room, leaning into the root where it lands
    from rooms import minder_ball
    b = minder_ball()
    z = float(g(-9.6, -7.4))
    P.put("MinderBall", -9.6, -7.4, z+.10, .35, "the egg-minders' woven room, let into the bank", b.outside(rope=None), True)
    P.put("MinderRoots", -9.6, -7.4, z, .35, "living roots that hold it down", roots.cage(3.25, 3.75, (-S,), 11, seed=8, thick=.17, weave=1, way=1.9), True)
    c, q = math.cos(.35), math.sin(.35)
    P.door("MinderLodge", dict(at=(0, -b.prof(b.fz)-.05, z+.10), angle=-S, w=1.15, h=1.95), -9.6, -7.4, .35, "the round mouth of the woven room, a hide drawn aside", leaf=None)
    P.put("BallHide", -9.6, -7.4, z+.10, .35, "a hide drawn aside in the round door", door_hide(1.15, 1.92, b.prof(b.fz)+.10))
    ly = -(b.prof(b.fz)+.55)
    lp = np.array([-9.6+c*.95-q*ly, -7.4+q*.95+c*ly, z+2.35])
    LP = mesh.Mesh()
    decks.pole(LP, (0, 0, -2.6), (0, 0, .12), .045, .7, 6)
    P.put("DoorPost", *(lp-(.10, 0, 0)), 0, "a post for the lamp by the door", LP)
    P.lantern("lampball", tuple(lp), 0)
    BR = mesh.Mesh()          # roots the water has washed bare along the near bank
    g6 = rk.rng(66)
    for i in range(46):
        x0, y0 = g6.uniform(-12.5, -5.0), g6.uniform(-13.2, -9.6)
        h_ = g6.uniform(-.9, .9)-.9
        t_ = np.linspace(0, 1, 11)
        l_, r_ = g6.uniform(1.0, 3.2), g6.uniform(.025, .10)
        xs, ys = x0+l_*t_*np.cos(h_+.7*np.sin(t_*4+i)), y0+l_*t_*np.sin(h_+.7*np.sin(t_*4+i))
        zs = np.array([float(g(a, b_)) for a, b_ in zip(xs, ys)])+r_*(.5+.7*np.sin(t_*8+i))
        rk.tube(BR, np.stack([xs, ys, zs], 1), [r_*1.3, r_, r_*.7, r_*.3], 7, rk.STRAND, rk.LIVE*g6.uniform(.6, 1.), tip=True)
    P.put("BankRoots", 0, 0, 0, 0, "roots washed bare along the bank", BR, True)
    m = road.mouth(5)
    x, y = -14.6, 8.4
    P.put("GalleryMouth", x, y, 1.15, 0, "where the rootlets part: the way to the eggs", m.M, True)
    P.door("EggGallery", dict(at=(x, y, 1.15), angle=-S, w=2.6, h=2.6), what="the dark between the rootlets", leaf=None)
    # the Wardens: a long lodge, a pen of cane round the young Hist
    l = lodge.Lodge(5.6, 8.2, 3.8, seed=2)
    P.put("WardenLodge", 14.5, 9.5, None, -.28, "the Sedge-Wardens' long lodge", l.outside(), True)
    P.put("LodgeHide", 14.5, 9.5, None, -.28, "the hide in the lodge's door, tied back", door_hide(1.3, 2.06, 2.93))
    P.put("WardenFringe", 14.5, 9.5, None, -.28, "the loose ends of its sedge", l.fringe(), True)
    P.door("SedgeLodge", dict(at=(0, -2.85, .05+float(g(14.5, 9.5))), angle=-S, w=1.3, h=2.1), 14.5, 9.5, -.28, "the lodge's door, a hide hung in a hoop of poles", leaf=None)
    hx, hy = 15.5, -7.5
    A = np.linspace(-S+2*math.pi*.09-.9, -S+2*math.pi*.91-.9, 10)+math.pi*.0
    for i, (u, v) in enumerate(zip(A, A[1:])):
        p, r = np.array([hx+6.2*math.cos(u), hy+6.2*math.sin(u)]), np.array([hx+6.2*math.cos(v), hy+6.2*math.sin(v)])
        z0, z1 = float(g(*p)), float(g(*r))
        c = (p+r)/2
        P.put(f"Fence{i%3}", *c, float(g(*c)), math.atan2(*(r-p)[::-1]), "the woven fence round the young Hist", lodge.screen((-np.hypot(*(r-p))/2, 0, 0), (np.hypot(*(r-p))/2, 0, 0), 1.75, 30+i) if i < 3 else None)
    cage = roots.cage(3.4, 1.35, n=9, ways=(-2.2,), thick=.16, weave=0, seed=5) if False else None
    M = mesh.Mesh()
    sap.pool(M, sap.blob(0, 0, 2.3, 4, 1.15), .045)
    for i in range(9):
        a0 = i*.698+.2
        d = np.array([math.cos(a0), math.sin(a0), 0])
        rk.tube(M, rk.spline([d*.5+(0, 0, .5), d*1.5+(0, 0, .22), d*2.5+(0, 0, .16), d*3.4-(0, 0, .2)], 9), [.22, .17, .12, .06], 6, rk.STRAND, rk.LIVE*.9, tip=False)
    P.put("HistPool", hx, hy, None, 0, "the pool of sap round the Hist's foot", M)
    P.hist.append(dict(at=(hx, hy, float(g(hx, hy))), r=1.6, high=9., what="a young living Hist"))
    # between them
    a_, b_ = np.array([7.3, -10.2, .72]), np.array([-6.3, -11.2, 1.22])
    P.put("FenBridge", *mid(a_, b_), 0, 0, "a low bridge of planks and rope", recentre(decks.bridge(a_, b_, seed=8, sag=.45), mid(a_, b_)))
    P.put("NotchedLog", -10.1, .2, None, 0, "a notched log up to the root's back", decks.notched((1.6, -1.6, 0), (-.3, .6, 2.35)))
    for k_, m_ in zip(("Reeds", "Sward"), hang.margin(g, (-13, -15, 19, 11), 2450, 91, keep=lambda x, y: not (-7.5 < x < 9. and abs(y+10.7-.0735*(x-.5)) < 1.3) and math.hypot(x-7.8, y-3.6) > 1.6 and math.hypot(x-8.9, y-5.6) > 1.05 and math.hypot(x-6.2, y-.9) > 1.05 and math.hypot(x-15.5, y+7.5) > 4.4 and math.hypot((x-14.5)/4.6, (y-9.)/3.6) > 1)):
        P.put(k_, 0, 0, 0, 0, "what grows at the water's edge", m_, True)
    P.put("CampSward", 0, 0, 0, 0, "trodden grass and fallen sedge in the Wardens' yard", hang.margin(g, (6.5, .5, 20, 14), 1750, 95, keep=lambda x, y: math.hypot(x-7.8, y-3.6) > 1.6 and math.hypot(x-8.9, y-5.6) > 1.05 and math.hypot(x-6.2, y-.9) > 1.05 and math.hypot(x-15.5, y+7.5) > 4.4 and math.hypot((x-14.5)/4.4, (y-9.)/3.) > 1)[1], True)
    P.put("Hearth", 7.8, 3.6, None, .3, "a ring of clay and root for the fire", hearth())
    TR = mesh.Mesh()          # three poles tied at their heads over the fire, straw where they sit, coils of rope left by it
    hz = float(g(7.8, 3.6))
    top_ = np.array([0, 0, 2.05])
    for k in range(0):          # the forked poles stand in the hearth itself now
        t_ = k*2.094+.5
        decks.pole(TR, np.array([1.05*math.cos(t_), 1.05*math.sin(t_), -.1]), top_+np.array([-.16*math.cos(t_), -.16*math.sin(t_), .28]), .036, .7, 6)
    gg = rk.rng(37)
    for i in range(1300):
        q_, b_, h_ = 1.15+2.6*gg.random()**1.4, gg.uniform(0, 6.28), gg.uniform(0, 6.28)
        x_, y_ = q_*math.cos(b_), q_*math.sin(b_)
        d_ = np.array([math.cos(h_), math.sin(h_), 0])*gg.uniform(.06, .17)
        p_ = np.array([x_, y_, float(g(7.8+x_, 3.6+y_))-hz+.012+.02*gg.random()])
        hang.straw(TR, [p_-d_, p_+(0, 0, .012), p_+d_], [.007, .011, .004], np.array([1., .84, .54])*gg.uniform(.6, 1.05))
    for x_, y_ in ((1.55, -1.1), (-1.5, 1.35)):
        z_ = float(g(7.8+x_, 3.6+y_))-hz
        for i in range(9):
            t_ = np.linspace(0, 2*math.pi, 17)
            R_ = .24-.018*(i % 3)
            rk.wand(TR, np.stack([x_+R_*np.cos(t_)+.012*math.sin(i*2), y_+R_*np.sin(t_), 0*t_+z_+.03+.026*(i//3)+.006*np.sin(t_*3+i)], 1), .016, row="rope", sides=5, col=.75+.05*(i % 4))
    P.put("CampFire", 7.8, 3.6, None, 0, "straw and rope about the fire", TR, True)
    P.stand("pot", "Skyrim.esm:0318FA", "a cooking pot", (7.8, 3.6, float(g(7.8, 3.6))+.55), .3, "it hangs from the bar over the fire, black with use")
    P.fire("camp", "cook", (7.8, 3.6, float(g(7.8, 3.6))+.13), .9, own_logs=True)
    for i, (x, y) in enumerate(((-18.5, -4), (-20.3, -2.2), (-19.2, .4), (-21.6, 1.4), (-22.3, -4.6), (-17.8, -7.4))):
        P.put(f"Stake{i%3}", x, y, None, i*1.3, "a grave-stake", lodge.stake((2.2, 2.9, 4.6)[i % 3], 40+i) if i < 3 else None)
    for i, (x, y, z, q) in enumerate(((-6.6, -9.6, 3.3, 2.9), (10.2, 5.2, 2.7, .6), (-12.4, 7.2, 3.5, 2.9), (9.6, -10.4, 2.7, .9))):
        P.put("LampArm", x, y, z, q, "a bent withy for a lamp", lamp_arm() if i == 0 else None)
        P.lantern(f"lamp{i}", (x+.72*math.cos(q), y+.72*math.sin(q), z), q)
    P.put("WeaveScreen", 10.4, .6, None, .9, "a work screen, half woven", works.screen(2.2, 1.75, rk.FIBRE, rk.WOOD, "weave", broken=.02, seed=4))
    from rooms import hurdle
    FN = mesh.Mesh()          # the Wardens' fence along the back of the yard, and a screen in their zigzag at the lodge's end
    G9 = lambda x, y: float(g(x, y))
    L_ = [(8.9, 9.3), (7.4, 11.0), (5.4, 12.3), (3.0, 13.0)]
    for i, (p_, q_) in enumerate(zip(L_, L_[1:])):
        z_ = (G9(*p_)+G9(*q_))/2
        hurdle(FN, (*p_, 0.), (*q_, 0.), z_+.05, z_+1.05, 60+i, .075)
    hang.zigzag(FN, (9.0, 8.1), (10.0, 9.4), G9(9.5, 8.8)+.22, G9(9.5, 8.8)+1.95, ("green", "straw", "black", "straw"), step=.085, n=5, seed=13)
    P.put("WardenFence", 0, 0, 0, 0, "a wattle fence, and the Wardens' zigzag at its end", FN, True)
    FR = mesh.Mesh()          # a rack of fish by the egg-minders' path
    R_ = [np.array([11.6, 1.2]), np.array([13.8, 1.9])]
    for p_ in R_:
        decks.pole(FR, (*p_, G9(*p_)-.4), (*p_, G9(*p_)+1.85), .050, .7, 7)
    zr = max(G9(*p_) for p_ in R_)
    for dz in (1.72, 1.20):
        decks.pole(FR, (*(R_[0]-(.2, .06)), zr+dz), (*(R_[1]+(.2, .06)), zr+dz), .030, .7, 6)
        for p_ in R_:
            decks.lash(FR, (*p_, zr+dz), (0, 0, 1.), .055, 4)
        for k in range(9):
            t_ = (k+.7)/9.4
            hang.leave(FR, "HungFish", (*(R_[0]+(R_[1]-R_[0])*t_), zr+dz-.02), .3+.2*math.sin(k*3))
    P.put("FishRack", 0, 0, 0, 0, "a rack of pond fish drying", FR, True)
    P.put("CaneScreen", 9.2, 12.4, None, 1.7, "a drying screen of cane", works.screen(2.2, 1.75, rk.FIBRE, rk.WOOD, "cane", loose=.1, broken=.05, seed=5))
    M = mesh.Mesh()          # the Wardens' work, standing where they left it at the last meal
    G = lambda x, y: float(g(x, y))
    for i, (x, y, h, dye) in enumerate(((5.4, 9.3, 1.35, "green"), (5.9, 9.8, 1.2, "straw"), (4.9, 9.9, 1.25, "straw"), (12.6, 3.1, 1.2, "green"), (12.9, 2.5, 1.05, "straw"))):
        hang.sheaf(M, (x, y, G(x, y)), h, .22, dye, i)
    U_ = mesh.Mesh()
    hang.undergrowth(U_, g, ((-6.6, -4.6, 2.6, 36), (-7.6, -11.6, 2.4, 30), (-11.5, -11., 2.6, 30), (-7.4, 1.6, 2.6, 34), (5.6, -4.4, 2.4, 34), (6.4, -13., 2.4, 26), (5.2, 1.6, 2.2, 26), (11., 12.5, 3., 26), (18.5, 4.6, 2.6, 26), (-10.5, 7., 2.6, 26), (8.8, .2, 1.8, 14)), 43, keep=lambda x, y: math.hypot(x+9.6, y+7.4) > 3.3 and math.hypot(x-7.8, y-3.6) > 1.6 and math.hypot(x-8.9, y-5.6) > 1.05 and math.hypot(x-6.2, y-.9) > 1.05)
    P.put("Undergrowth", 0, 0, 0, 0, "moss, fern and creeper by the water", U_)
    P.put("Stooks", 0, 0, 0, 0, "stooks of cut sedge", M)
    M = mesh.Mesh()
    hang.zigzag(M, (4.7, 6.1), (6.5, 8.3), G(5.6, 7.2)+.25, G(5.6, 7.2)+1.95, step=.095, n=5, seed=3)
    hang.zigzag(M, (9.0, 8.2), (9.3, 10.0), G(9.1, 9.1)+.3, G(9.1, 9.1)+1.7, ("straw", "brown", "green", "straw"), step=.095, n=5, seed=5)
    for i, (x, y) in enumerate(((10.2, 4.3), (10.6, 4.6))):
        hang.rolled(M, (x, y, G(x, y)+.12), (x+.4, y+1.5, G(x+.4, y+1.5)+.12), .12, ("straw", "green")[i])
    hang.litter(M, (8.7, 5.2, G(8.7, 5.2)+.02), 3.0, 90, 7, long=(.15, .45))
    hang.litter(M, (12.2, 6.6, G(12.2, 6.6)+.02), 1.6, 30, 8, long=(.15, .45))
    P.put("WardenMats", 0, 0, 0, 0, "mats in the Wardens' zigzag, stood up to dry", M)
    M = mesh.Mesh()
    b_ = np.array([7.2, 5.6, G(7.2, 5.6)])          # a basket as big as its maker, its ribs still up
    for i in range(18):
        t = i*2*math.pi/18
        e = np.array([math.cos(t), math.sin(t), 0])
        rk.wand(M, [b_+e*.36, b_+e*.60+(0, 0, .35), b_+e*.66+(0, 0, .75), b_+e*(.60+.10*math.sin(i*3))+(0, 0, 1.15+.12*math.sin(i*5))], [.014, .013, .008], row="bark", sides=4, col=.9)
    t = np.linspace(0, 2*math.pi, 25)
    X = np.stack([b_+np.stack([k*np.cos(t), k*np.sin(t), 0*t+z], 1) for k, z in ((.33, .02), (.50, .20), (.61, .38), (.65, .58))])
    for s_ in (1, -1):
        rk.sheet(M, rk.WICK, X, np.stack([np.broadcast_to(t[None]*.6/1.2, (4, 25)), np.broadcast_to(np.array([0, .25, .45, .65])[:, None]/1.2, (4, 25))], -1), np.broadcast_to(np.stack([np.cos(t), np.sin(t), 0*t], 1)*s_, X.shape), 1.15 if s_ > 0 else .55)
    F = mesh.Mesh()          # the camp as it stands at the end of a morning's cutting
    for x, y, r_, h_, f_ in ((5.2, 3.0, .26, .44, "none"), (5.9, 2.6, .20, .5, "withies"), (10.9, 7.2, .24, .6, "mats"), (9.9, 2.6, .30, .36, "moss"), (16.9, 5.9, .24, .5, "none"), (12.0, 5.9, .22, .5, "withies")):
        trade.creel(F, (x, y, G(x, y)-.02), r_, h_, f_, int(x*9))
    for i, (x, y, a_) in enumerate(((6.4, 4.9, .4), (6.7, 5.2, .6), (5.5, 7.6, 2.0), (11.6, 4.0, 1.1), (11.9, 4.3, 1.3))):          # cut sedge laid down in bundles
        d_ = np.array([math.cos(a_), math.sin(a_), 0])
        c0 = np.array([x, y, G(x, y)+.13])
        rk.wand(F, [c0-d_*.75, c0-d_*.2, c0+d_*.3, c0+d_*.7], [.10, .085, .11, .13], row="thatch", sides=8, col=np.array(hang.DYE[("green", "straw")[i % 2]])*.8)
        hang.bound(F, c0-d_*.15, d_, .088, 4, .010)
        for j in range(16):
            o_ = np.array([-d_[1], d_[0], 0])*.10*math.cos(j*2.4)+np.array([0, 0, .10])*math.sin(j*2.4)
            rk.wand(F, [c0+d_*.5+o_*.8, c0+d_*(.85+.02*(j % 5))+o_*1.5], [.010, .003], row="reed", sides=3, col=np.array(hang.DYE[("green", "straw")[i % 2]])*(.7+.05*(j % 7)))
    for x, y, a_, w_, l_, dye in ((8.9, 5.6, .5, 1.1, 1.9, "straw"), (6.2, .9, 1.2, 1.0, 1.7, "brown")):
        trade.mat(F, (x, y, G(x, y)+.03), a_, w_, l_, dye, int(x))
    hang.billets(F, (9.4, 2.0, G(9.4, 2.0)), (1, .5, 0), (4, 3, 2), .7, .07, 8)
    trade.stretched(F, (3.9, 4.4, G(3.9, 4.4)+.1), (.5, -.85, 0), .9, 1.3, 5, lean=-.15)
    for x, y in ((8.2, 6.6), (12.6, 8.2)):
        hang.litter(F, (x, y, G(x, y)+.02), 2.2, 170, int(x), long=(.15, .5))
    P.put("WardenYard", 0, 0, 0, 0, "creels, cut sedge in bundles and a skin to dry", F, True)
    P.put("WardenWork", 0, 0, 0, 0, "a basket half made, as big as its maker", M)
    M = mesh.Mesh()
    c_ = lambda x, y, z: (x, y, G(x, y)+z)
    hang.charms(M, c_(-18.5, -4, 1.9), c_(-20.3, -2.2, 2.0), 9, .5, 6)
    hang.charms(M, c_(-12.9, -5.2, 2.6), c_(-11.6, -4.5, 2.5), 7, .6, 7)
    for x_, y_, z_ in ((-12.9, -5.2, 2.6), (-11.6, -4.5, 2.5)):
        decks.pole(M, c_(x_, y_, -.5), c_(x_+.03, y_, z_+.14), .042, .7, 7)
    P.put("ArchFoot", 0, 0, 0, 0, "a boarded place to turn at the foot of the steps", decks.span((-9.15, -2.42, 1.44), (-7.72, -2.28, 1.44), 1.35, foot=lambda x, y: G(x, y), rails=(0, 0), seed=17))
    P.put("StakeStrings", 0, 0, 0, 0, "shells for the dead and for the unhatched", M, True)
    P.put("Boat", -.6, -9.0, -.20, 1.45, "a reed-cutter's boat", works.boat(4.4, 1.15, .45, rk.WOOD, "lapped", rk.FIBRE, seed=9))
    far(P, ((-25, 12, .2), (25, 18, 1.3), (3, 25, 2.8), (-9, 24, 4), (28, 2, .8), (-29, -6, 2.0), (27, -16, 5)), ring=5)
    P.start = (8.6, -11.6, .6, 325)
    return P

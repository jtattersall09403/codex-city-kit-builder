"""The boat on leaf 3, the player's first home. The boat is held (ArgoniaOwn.esp:00C014, the pack's small open boat with one mast; its bounds are known:
10 m long, 3.6 wide, 0.64 of keel under its zero, its mast 7.46 over it). It stands here at 0.85 of its size.

Ours: the bed of reed bundles that it lies on, the mat tilt over its stern on four poles that stand on the leaf, and its mooring rope.
Its own metres: x along the keel to the bow, y to its left, z 0 on the leaf.
"""
import math

import numpy as np

from stock import FIBRE, HORN, HORNS, ROPE, mat, mesh, pole, rand, spike, unit
from lite import collide, craft
from sheets import fibre

BASE, SIZE, KEEL = "ArgoniaOwn.esp:00C014", .85, .64
LONG, BEAM = 5.0*SIZE, 1.8*SIZE
FLOOR = .42                      # the boat's boards over the leaf, as near as its bounds tell
BED, CHEST, LANTERN = (-2.35, 0., FLOOR), (.35, .45, FLOOR), (-1.05, 0., 2.52)
KNOT = (LONG+1.15, -1.7)
POST, RIDGE, EAVE = 1.98, 3.55, 2.05


def fibre_rows():
    return fibre.rows()


def on(p):
    import plan
    x, y, z, a = plan.BOAT
    c, s = math.cos(a), math.sin(a)
    return x+c*p[0]-s*p[1], y+s*p[0]+c*p[1], z+p[2]


def spots(face):
    import plan
    a = plan.BOAT[3]
    return [("home.bed", "bed", *on(BED), a+math.pi/2, "the player's bunk under the tilt, head to the stern"),
            ("home.chest", "container", *on(CHEST), a+math.pi, "the player's chest, before the mast"),
            ("home.lantern", "light", *on(LANTERN), a, "a lantern hung from the front end of the tilt's ridge")]


def bundle(M, a, b, r, R, ties=3, fine=12, frays=20):
    """A bundle of reeds tied by hand: it bends, it lies flat where it rests, each tie bites in at its own place and the reeds swell between; the ends are cut uneven,
    some reeds have slipped, some are broken over."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    f, x, y = craft.frame(a, b)
    if y[2] < 0:
        x, y = -x, -y
    fine += fine % 2                       # the picture is folded at its top and its foot: an odd number would leave a side with none
    v0, v1 = fibre.rows()["thatch"]
    L = np.linalg.norm(b-a)
    at = sorted(np.clip((i+.5)/ties+R.uniform(-.09, .09), .12, .88) for i in range(ties))
    s = [0., .05]
    for k, t in enumerate(at):
        s += [t-.035, t, t+.035]
        if k+1 < len(at):
            s.append((t+at[k+1])/2)
    s = np.array(sorted({*s, .95, 1.}))
    bite = [R.uniform(.70, .84) for _ in at]
    q = np.array([min([1.06]+[w+(1.06-w)*min(1, abs(t-c)/.10)**.7 for c, w in zip(at, bite)]) for t in s])
    q[0], q[-1] = q[1]*R.uniform(.80, 1.05), q[-2]*R.uniform(.80, 1.05)
    A = np.linspace(0, math.tau, fine+1)
    ph = [R.uniform(0, 6) for _ in range(4)]
    lump = lambda t, k: 1+.055*math.sin(3*k+ph[0]+t*3)+.045*math.sin(5*k+ph[1]-t*4)
    bow, lift = R.uniform(-.10, .10)*r*3, R.uniform(-.02, .08)
    mid = np.array([a+(b-a)*t+x*bow*math.sin(math.pi*t)+y*lift*(2*t-1)**2 for t in s])
    P = np.array([[m+(x*math.cos(k)*1.05+y*max(math.sin(k), -.62)*.90)*r*w*lump(t, k) for k in A] for m, t, w in zip(mid, s, q)])
    UV = np.stack([np.broadcast_to((s*L/2+R.random())[:, None], P.shape[:2]), np.array([[1-(v0+(v1-v0)*(.03+.94*abs((j/fine*2) % 2-1))) for j in range(fine+1)] for t in s])], -1)
    c = R.uniform(.70, .98)*np.array([1., R.uniform(.93, 1.), R.uniform(.82, 1.)])
    C = np.array([[c*(.72+.28*min(1, max(0, .75+math.sin(k)*.5)))*(.62+.38*min(1, min(abs(t-z) for z in at)/.05)) for k in A] for t in s])
    M.grid(FIBRE, P, UV, C, True, flip=np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ (P[0, 0]-mid[0]) < 0)
    for k, e in ((0, -f), (-1, f)):       # its end: a hollow face of cut reeds, and those that stand out of it
        ring = P[k, :-1]
        o = mid[k]-e*.05
        h0 = R.random()
        for i in range(fine):
            z = [o, ring[i], ring[(i+1) % fine]]
            if np.cross(z[1]-z[0], z[2]-z[0]) @ e < 0:
                z = [z[0], z[2], z[1]]
            M.tris(FIBRE, z, [(h0+.045*j, 1-(v0+.05+.030*(j % 2))) for j in range(3)], [.34*c, .80*c, .80*c])
        for _ in range(frays//2):
            t, w = R.uniform(0, math.tau), math.sqrt(R.uniform(.05, 1.))
            p = mid[k]+(x*math.cos(t)+y*max(math.sin(t), -.6)*.9)*r*q[k]*w*.94
            g, h = R.uniform(v0+.01, v1-.03), R.random()
            tip = p+e*R.uniform(.03, .10)+(x*math.cos(t)+y*math.sin(t))*R.uniform(0, .03)*w-np.array([0, 0, R.uniform(0, .02)])
            spike(M, p-e*.04, tip, R.uniform(.013, .021), [(h, 1-g), (h, 1-g-.015), (h+.10, 1-g)], c*R.uniform(.7, 1.1))
    for t, w in zip(at, bite):
        m = a+(b-a)*t+x*bow*math.sin(math.pi*t)+y*(lift*(2*t-1)**2+.13*r*w)
        n = R.choice((2, 3))
        craft.turns(M, m, f+x*R.uniform(-.10, .10), 2.16*r*w, 1.62*r*w, n, .013, ROPE)
        if frays > 8:                         # the knot, and its two ends
            k0 = m+y*.80*r*w+x*R.uniform(-.4, .4)*r
            for d in (-1, 1):
                craft.rope(M, [k0, k0+x*d*.05+y*.03, k0+x*d*R.uniform(.08, .13)+f*R.uniform(-.05, .05)+y*.004], .009, ROPE, sides=3)
    return M


def pieces():
    M, R = mesh.Mesh(), rand("highwater boat")
    # reed bundles across under the keel's sides, where a hull would roll
    for x in (-2.9, -1.0, .9, 2.8):
        w = 1.32 if abs(x) < 2 else 1.0
        for s in (-1, 1):
            bundle(M, (x+R.uniform(-.1, .1)-.55, s*w*.62, .19), (x+R.uniform(-.1, .1)+.62, s*w*.62, .19), .21, R, 2, 8, 2)
            bundle(M, (x-.45, s*(w*.62+.36), .16), (x+.55, s*(w*.62+.34), .16), .17, R, 1, 8, 2)
    # the tilt: four poles on the leaf, a ridge, two eaves, mats over them
    x0, x1 = -LONG-.15, -.95
    for x in (x0, x1):
        top = np.array([x, 0, RIDGE])
        for s in (-1, 1):
            foot = np.array([x+R.uniform(-.06, .06), s*POST, -.03])
            end = top+(np.array([0, -s*.16, .22]))
            pole(M, foot, end, .052, R)
            M.solid((x, s*(POST-.12), .7), (.14, .3, 1.5))
        craft.turns(M, top+(0, 0, .02), (1., 0, 0), .15, .17, 4, .015, ROPE)
    pole(M, (x0-.30, 0, RIDGE), (x1+.42, 0, RIDGE), .05, R)
    e = POST*(1-(EAVE/ (RIDGE+.1)))+.10
    for s in (-1, 1):
        pole(M, (x0-.22, s*(e+.06), EAVE), (x1+.22, s*(e+.06), EAVE+.02), .036, R, 5)
    slope = lambda s, t: np.array([0, s*t*(e+.06), RIDGE+.07-(RIDGE-EAVE+.02)*t])
    for s in (-1, 1):
        for x in np.linspace(x0+.95, x1-.95, 2):       # rafters between, thin and not straight
            pole(M, (x+R.uniform(-.1, .1), 0, RIDGE+.05), np.array([x, 0, 0])+slope(s, 1.10), .030, R, 5)
        span = np.linspace(x0-.16, x1+.16, 4)
        for i in range(3):                         # three mats to a side, each lapped over the next, each with its own sag
            a_, b_ = span[i]-.09, span[i+1]+.09
            over, long = .050+.030*(i != 1), R.uniform(1.10, 1.24)
            deep, lean = R.uniform(.09, .15), R.uniform(-.05, .05)
            P = []
            for k, t in enumerate(np.linspace(0, long, 7)):
                row = []
                for x in np.linspace(0, 1, 7):
                    p = slope(s, t)+(a_+(b_-a_)*x+lean*t, 0, over)
                    p[2] -= deep*math.sin(math.pi*min(1, t))*math.sin(math.pi*x)+max(0, t-1)*.22*(1+.7*math.sin(x*9+i))
                    if k == 0:
                        p[1] = s*.012
                    row.append(p)
                P.append(row)
            mat(M, P, (0, s*.5, 1.), R, .036, R.uniform(.80, 1.)*np.array([1., .97, R.uniform(.82, .96)]), .17)
            for x in (a_+.14, b_-.14):              # tied down to the pole at the eave
                craft.turns(M, (x, s*(e+.06), EAVE+.035), (1., 0, 0), .10, .14, 2, .011, ROPE)
                q = np.array([x, s*(e+.13), EAVE-.02])
                craft.rope(M, [q, q+(.02, s*.02, -.12), q+(R.uniform(-.04, .04), s*.01, -R.uniform(.2, .34))], .008, ROPE, sides=3)
    for x in (x0, x1):
        for s in (-1, 1):
            craft.turns(M, (x, s*(e+.06), EAVE+.02), (1., 0, 0), .085, .09, 3, .012, ROPE)
    # the knot of the leaf, and the rope from it over the bow
    k = np.array([*KNOT, 0.])
    prof = [(.30, -.05), (.20, .07), (.13, .20), (.20, .33), (.15, .42), (0., .44)]
    A = np.linspace(0, math.tau, 9)
    Q = np.array([[k+(r*math.cos(a), r*math.sin(a), h) for a in A] for r, h in prof])
    UV = np.stack(np.broadcast_arrays(np.linspace(0, .3, 9)[None], HORNS.v("rib", np.linspace(0, 1, 6))[:, None]), -1)
    M.grid(HORN, Q, UV, .9, True)
    M.solid((*KNOT, .2), (.4, .4, .45))
    craft.lashing(M, k+(0, 0, .17), (0, 0, 1.), .24, .24, 3, .020, ROPE, sides=8)
    bow = np.array([LONG-.75, -.18, 1.32])
    s = k+unit(bow-k)*(1, 1, 0)*.15+(0, 0, .17)
    path = craft.sag(s, bow, .22, 9)+[bow+(-.30, .10, .02), bow+(-.50, .14, -.35)]
    craft.rope(M, path, .021, ROPE, sides=6)
    M.add(coil(R), (KNOT[0]-.75, KNOT[1]-.45, .01))
    collide.underfoot(M, np.concatenate([r[0] for r in M.parts["YsaFibre"]]), below=.6, above=.1, skin=.08)          # the bundles
    return dict(BoatBed=M)


def coil(R):
    """The rope's spare end, laid down round and round."""
    M = mesh.Mesh()
    P = []
    for i in range(41):
        a = i*math.tau/12
        P.append(((.30-.012*(i % 12)/3)*math.cos(a), (.28-.01*(i % 7)/3)*math.sin(a), .022+.036*(i//12)))
    craft.rope(M, P, .020, ROPE, sides=5)
    return M

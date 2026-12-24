"""The boat on leaf 3, the player's first home. The boat is held (ArgoniaOwn.esp:00C014, the pack's small open boat with one mast; its bounds are known:
10 m long, 3.6 wide, 0.64 of keel under its zero, its mast 7.46 over it). It stands here at 0.85 of its size.

Ours: the bed of reed bundles that it lies on, the mat tilt over its stern on four poles that stand on the leaf, and its mooring rope.
Its own metres: x along the keel to the bow, y to its left, z 0 on the leaf.
"""
import math

import numpy as np

from stock import FIBRE, HORN, HORNS, ROPE, mesh, pole, rand, unit
from lite import craft

BASE, SIZE, KEEL = "ArgoniaOwn.esp:00C014", .85, .64
LONG, BEAM = 5.0*SIZE, 1.8*SIZE
FLOOR = .42                      # the boat's boards over the leaf, as near as its bounds tell
BED, CHEST, LANTERN = (-2.35, 0., FLOOR), (.35, .45, FLOOR), (-1.05, 0., 2.52)
KNOT = (LONG+1.15, -1.7)
POST, RIDGE, EAVE = 1.98, 3.55, 2.05


def fibre_rows():
    from sheets import fibre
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


def bundle(M, a, b, r, R, ties=3):
    """A bundle of reeds, tied: a soft thick roll."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    f, x, y = craft.frame(a, b)
    from sheets import fibre
    v0, v1 = fibre.rows()["reed"]
    L = np.linalg.norm(b-a)
    s = np.array([0, .04, .28, .5, .72, .96, 1.])
    q = r*np.array([.62, .95, .86, 1.04, .88, .97, .60])
    A = np.linspace(0, math.tau, 9)
    P = np.array([[a+(b-a)*t+(x*math.cos(k)+y*.82*math.sin(k))*w for k in A] for t, w in zip(s, q)])
    UV = np.stack(np.broadcast_arrays((s*L/2+R.random())[:, None], 1-(v0+(v1-v0)*(.04+.92*np.abs((np.linspace(0, 2, 9)) % 2-1)))[None]), -1)
    M.grid(FIBRE, P, UV, R.uniform(.72, .95), True, flip=True)
    for k, t in ((0, .55), (-1, .7)):       # the cut ends of the reeds
        q = P[k, :-1]
        c = q.mean(0)+(f if k else -f)*.02
        for i in range(8):
            z = [c, q[i], q[(i+1) % 8]]
            if np.cross(z[1]-z[0], z[2]-z[0]) @ (f if k else -f) < 0:
                z = z[::-1]
            M.tris(FIBRE, z, [(.02*j, 1-(v0+.01+.02*(j % 2))) for j in range(3)], t)
    for t in np.linspace(.2, .8, ties):
        craft.turns(M, a+(b-a)*t, f, r*1.55, r*1.35, 2, .016, ROPE)
    return M


def pieces():
    from sheets import fibre
    M, R = mesh.Mesh(), rand("highwater boat")
    # reed bundles across under the keel's sides, where a hull would roll
    for x in (-2.9, -1.0, .9, 2.8):
        w = 1.32 if abs(x) < 2 else 1.0
        for s in (-1, 1):
            bundle(M, (x+R.uniform(-.1, .1)-.55, s*w*.62, .19), (x+R.uniform(-.1, .1)+.62, s*w*.62, .19), .21, R, 2)
            bundle(M, (x-.45, s*(w*.62+.36), .16), (x+.55, s*(w*.62+.34), .16), .17, R, 2)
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
    v0, v1 = fibre.rows()["mat"]
    n, m = 8, 4
    X = np.linspace(x0-.16, x1+.16, n+1)
    for s in (-1, 1):
        t = np.linspace(0, 1, m+1)
        dip = .07*np.sin(np.pi*t)
        P = np.array([[(x+.03*math.sin(i*2.1+k), s*(k/m*(e+.34)), RIDGE+.10-(RIDGE-EAVE+.30)*k/m-dip[k]*(1+.5*math.sin(i*1.3))-(.05*(i % 2) if k == m else 0)) for i, x in enumerate(X)] for k in range(m+1)])
        L = 2.1
        UV = np.array([[((x-x0)/2, 1-(v0+(v1-v0)*min(1, max(0, (k/m*L*1.0) % 1.0001 if k < m else 1.)))) for x in X] for k in range(m+1)])
        UV = np.array([[((x-x0)/2.*1.0, 1-(v0+(v1-v0)*(.02+.96*abs((k/m*2) % 2-1)))) for x in X] for k in range(m+1)])
        skin = []
        for up in (0, 1):
            Q = P-up*.040*unit(np.array([0, s*(RIDGE-EAVE+.30), e+.34]))       # inward from the slope, not straight down: on a steep mat the two would cross
            Q[0, :, 1] = 0.             # at the ridge the two sides meet
            skin.append(Q)
            M.grid(FIBRE, Q, UV, .66 if up else .92, True, flip=(s > 0) == bool(up))
        A, B = skin                  # the hem: the mat's edge, a hand's turn of reed that closes it at both ends and along the eave
        edge = [(k, 0) for k in range(m+1)]+[(m, i) for i in range(1, n+1)]+[(k, n) for k in range(m-1, -1, -1)]
        mid = A.reshape(-1, 3).mean(0)
        for a, b in zip(edge, edge[1:]):
            q = [A[a], A[b], B[b], B[a]]
            uv = [(0, 1-v0-.01), (.2, 1-v0-.01), (.2, 1-v0-.03), (0, 1-v0-.03)]
            if np.cross(q[1]-q[0], q[2]-q[0]) @ (q[0]+q[1]-2*mid) < 0:
                q, uv = q[::-1], uv[::-1]
            M.quad(FIBRE, *q, uv, .75)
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
    craft.lashing(M, k+(0, 0, .17), (0, 0, 1.), .24, .24, 3, .020, ROPE)
    bow = np.array([LONG-.75, -.18, 1.32])
    s = k+unit(bow-k)*(1, 1, 0)*.15+(0, 0, .17)
    path = craft.sag(s, bow, .22, 9)+[bow+(-.30, .10, .02), bow+(-.50, .14, -.35)]
    craft.rope(M, path, .021, ROPE, sides=6)
    M.add(coil(R), (KNOT[0]-.75, KNOT[1]-.45, .01))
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

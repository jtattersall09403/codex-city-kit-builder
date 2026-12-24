"""What has come down round the giant: scale stones the sea let go, half sunk on their edges, and shards between them.

It is laid along the very line where the giant meets the ground, found from its triangles and the place's heights, thick in some reaches and
bare in others. Nothing in it stands higher than a step, so it needs no solid of its own. The pieces have the giant's own metres.
"""
import json
import math

import numpy as np

import plan
from haul import shard
from stock import HERE, SEA, STONE, block, mesh, rand, spin

LITTER = plan.LITTER
CLEAR = 2.3         # metres left open about every way up onto the giant


def line(tris, G):
    """Points, and which way is out, where triangles in the giant's metres cross the ground."""
    x0, y0, a, z0 = plan.GIANT
    c, s = math.cos(a), math.sin(a)
    T = tris.reshape(-1, 3, 3)
    T = T[(T[:, :, 2].min(1) < 1.) & (T[:, :, 2].max(1) > -1.5)]
    X, Y = x0+c*T[..., 0]-s*T[..., 1], y0+s*T[..., 0]+c*T[..., 1]
    i, j = (X-G["x0"])/G["step"], (Y-G["y0"])/G["step"]
    p, q = i.astype(int), j.astype(int)
    f, g, z = i-p, j-q, np.array(G["z"])
    d = T[..., 2]+z0-(z[q, p]*(1-f)*(1-g)+z[q, p+1]*f*(1-g)+z[q+1, p]*(1-f)*g+z[q+1, p+1]*f*g)
    out = []
    for t, h in zip(T, d):
        E = [t[k]+(t[(k+1) % 3]-t[k])*h[k]/(h[k]-h[(k+1) % 3]) for k in range(3) if (h[k] > 0) != (h[(k+1) % 3] > 0)]
        n = np.cross(t[1]-t[0], t[2]-t[0])[:2]
        if len(E) == 2 and np.linalg.norm(n) > 1e-9 and np.linalg.norm(E[1]-E[0]) > .02:
            out.append((*E[0], *E[1], *(n/np.linalg.norm(n))))
    return np.array(out)


def ways(world=False):
    """Where people stand, sleep, go up or set a thing down, in the giant's metres: (x, y, how much is left open)."""
    d, x0, y0, a = HERE/"draft", *plan.GIANT[:3]
    P = [(*s["metres"][:2], CLEAR) for s in json.loads((d/"spots.json").read_text())]
    for f in sorted((d/"outdoors").glob("*/room.json")):
        P.append((*json.loads(f.read_text())["arrival"][:2], CLEAR))
        P += [(*t["pose"][:2], 1.2) for t in json.loads((f.parent/"furnish.json").read_text())["things"] if "pose" in t]
    if world:
        return np.array(P)
    c, s = math.cos(a), math.sin(a)
    return np.array([(c*(x-x0)+s*(y-y0), -s*(x-x0)+c*(y-y0), r) for x, y, r in P])


def litter(G):
    """What lies at the feet of the piles: chips off the arrises, and by three of them a block that slid off its sling and broke in two."""
    from stacks import PILES
    M, R, W = mesh.Mesh(), rand("ysan litter"), ways(True)
    ox, oy = LITTER
    free = lambda p, r: not np.any(np.hypot(*(W[:, :2]-p).T) < np.minimum(W[:, 2], r))
    stand = [(k, np.array([x, y]), a) for k, x, y, a, *_ in plan.SITE if k.startswith("Pile")]
    rest = np.array([(x, y) for k, x, y, *_ in plan.SITE if not k.startswith(("Pile", "Fallen", "Litter"))]+[(x, y) for _, x, y, *_ in haul_laid()])
    z = lambda p: plan.ground(G, *p)
    for k, at, turn in stand:
        q = PILES[k[4:]]
        w, a, h, stair = q["n"]*q["a"]/2, q["a"], q["h"], q.get("stair")
        side = [spin(turn+i*math.pi/2) for i in range(4) if not (stair and i in (0, 1))]
        for A in side:
            for _ in range(R.randrange(12, 20)):
                p = at+(A @ np.array([R.uniform(-w-.2, w+.2), -w-abs(R.gauss(0, .30))-.10, 0]))[:2]
                if free(p, .6):
                    s = R.choice((.06, .08, .12, .17, .24))
                    shard(M, R, *(p-(ox, oy)), s, z(p)-.01, STONE)
        if stair or k == "PileLow":
            continue
        for A in R.sample(side, len(side)):       # a side with room to spare
            e = R.uniform(-.45, .45)*w
            c = at+(A @ np.array([e, -w-a*.95, 0]))[:2]
            if not free(c, 2.2) or min(np.hypot(*(rest-c).T)) < 3.2 or any(o is not at and np.abs(spin(-t)[:2, :2] @ (c-o)).max() < PILES[n[4:]]["n"]*PILES[n[4:]]["a"]/2+2.4 for n, o, t in stand):
                continue
            for u, l, yaw, lean in ((-.5, .62, .16, .26), (.5, .46, -.30, -.20)):       # it lies in two, the break between them
                size = np.array([a*l*1.15, a*.78, h*.88])
                m = c+(A @ np.array([u*(a*1.25), R.uniform(-.08, .08), 0]))[:2]
                o = np.array([*(m-(ox, oy)), z(m)+h*.26])
                B = A @ spin(yaw) @ np.array([[math.cos(lean), 0, math.sin(lean)], [0, 1, 0], [-math.sin(lean), 0, math.cos(lean)]])
                block(M, o-size/2, o+size/2, R, np.array([1., .95, .86])*R.uniform(.78, .95), show="nsewt", chip=1., turn=(B, o), wear=.05)
                M.solid(o, size, turn+math.atan2(A[1, 0], A[0, 0])-turn+yaw)
            for _ in range(16):
                p = c+(A @ np.array([R.gauss(0, .55), R.gauss(0, .45), 0]))[:2]
                shard(M, R, *(p-(ox, oy)), R.choice((.08, .12, .2, .3)), z(p)-.01, STONE)
            break
    return M


def haul_laid():
    from haul import LAID
    return LAID


def pieces():
    import models
    G, R = plan.heights(), rand("ysan foot")
    P = models.pieces(["giant"])
    tris = np.concatenate([np.asarray(v[0], float).reshape(-1, 3, 3) for k, m in P.items() if k.startswith("Giant") for v in m.merged().values()])
    L = line(tris, G)
    # the outermost line only: a point just outside it has none of the giant's own line close in front
    mid = (L[:, :3]+L[:, 3:6])/2
    n = L[:, 6:8]
    use = []
    for k in range(len(L)):
        r = mid[:, :2]-mid[k, :2]
        t = r @ n[k]
        if not np.any((t > .12) & (t < 1.8) & (np.abs(r @ [-n[k, 1], n[k, 0]]) < .35)):
            use.append(k)
    W = ways()
    out = dict(FallenA=mesh.Mesh(), FallenB=mesh.Mesh())
    last = []
    R.shuffle(use)
    for k in use:
        m, o = mid[k], n[k]
        if np.any(np.hypot(*(W[:, :2]-m[:2]).T) < W[:, 2]) or any(np.hypot(*(m[:2]-q)) < .55 for q in last):
            continue
        thick = .5+.5*math.sin(.55*m[0]+1.3)*math.cos(.47*m[1]-.4)+R.uniform(-.25, .25)
        if thick < .18:
            continue
        last.append(m[:2])
        M = out["FallenA" if m[0] < -1.5 else "FallenB"]
        t = np.array([-o[1], o[0]])
        for _ in range(1+(thick > .5)+(thick > .85)):
            s = R.choice((.12, .18, .28, .42))
            c = m[:2]+o*(R.uniform(.05, .55)+s)+t*R.uniform(-.4, .4)
            shard(M, R, *c, s, m[2]-.03, SEA if R.random() < .72 else STONE, np.array([.80, .82, .72])*R.uniform(.7, 1.05))
        if thick > .72 and R.random() < .45:       # a whole scale stone, down on its edge
            a, b, h = R.uniform(.55, .95), R.uniform(.28, .4), R.uniform(.5, .8)
            c = np.array([*(m[:2]+o*(b+.25)), m[2]+R.uniform(-.05, .08)])
            tilt = spin(math.atan2(t[1], t[0])+R.uniform(-.4, .4)) @ np.array([[1, 0, 0], [0, math.cos(.6), -math.sin(.6)], [0, math.sin(.6), math.cos(.6)]])
            block(M, c-(a/2, b/2, h/2), c+(a/2, b/2, h/2), R, np.array([.78, .80, .70])*R.uniform(.8, 1.), show="nsewt", mat=SEA, chip=.5, turn=(tilt, c), wear=.05)
    out["Litter"] = litter(G)
    return out

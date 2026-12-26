"""How the blocks are moved: the haulway from the jetty to the giant's ramp, and what the work leaves along it.

The haulway is two rails of hewn timber, greased pale by the sledges, on logs sunk in the sand: men and ropes, no wheel. It is made
where it lies, on the real ground, so its models have the place's own metres less their first point. Heaps of spoil, chips, a block
split by wedges and a stone fresh out of the sea are single models. Nothing here is a thing a player can carry.
"""
import math

import numpy as np

import plan
from stock import FIBRE, ROPE, RUBBLE, SEA, STONE, WOOD, beam, block, craft, mesh, rand, spin, tone

GAUGE = .56                # half the way between the rails
ROUTES = dict(HaulShore=[(-3.3, 4.3), (-8.6, 4.55), (-15, 5.2), (-23, 7.0), (-30, 8.6), (-37, 9.2), (-46, 10.2), (-55, 11.6), (-65, 12.6)],
              HaulGiant=[(-65, 12.6), (-74, 11.4), (-82, 9.6), (-87.6, 5.6), (-89.6, -1.5), (-89.4, -11), (-86.6, -20.5), (-81.5, -27.4), (-74.6, -31.6)])
# piece, x, y, turn, what it is: laid beside the haulway and the work it serves
LAID = [("Spoil", -80.2, -20.6, .4, "spoil by the mason's bench"), ("Spoil", -51.6, 22.4, 2.2, "spoil between the piles"), ("Spoil", -88.0, 21.4, 4.1, "spoil where the road comes in"),
        ("Spoil", -30.4, 12.4, 1.2, "burnt stone and spoil by the kiln"), ("Chips", -78.6, -26.2, 0., "chips at the ramp's foot"), ("Chips", -66.4, 26.4, 1.1, "chips in the lane"),
        ("Chips", -55.6, 26.0, 2.9, "chips in the second lane"), ("Chips", -44.6, 15.6, 4., "chips by the shore's piles"), ("Chips", -91.5, 13.0, 5., "chips on the road"), ("Chips", -39.2, 3.4, 2., "chips by the lintel"),
        ("Split", -46.2, 5.2, .5, "a great block split by wedges"), ("Split", -83.6, -14.4, 2.0, "a second block split by wedges"), ("Raised", -11.6, 4.75, .09, "a stone fresh out of the sea, on its sledge"),
        ("Levers", -70.2, 14.9, .3, "levers and rollers beside the haulway"), ("Levers", -79.4, -33.6, 2.7, "levers and rollers at the ramp")]


def line(P, step=.25):
    """The route rounded at its corners: points, headings and the way run."""
    Q = np.asarray(P, float)
    Q = np.vstack([2*Q[0]-Q[1], Q, 2*Q[-1]-Q[-2]])
    t = np.arange(40)[:, None]/40
    C = np.vstack([*(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])), Q[-2]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    S = np.arange(0, s[-1], step)
    X = np.stack([np.interp(S, s, C[:, k]) for k in (0, 1)], 1)
    F = np.gradient(X, axis=0)
    return X, F/np.linalg.norm(F, axis=1)[:, None], S


F3 = lambda f: np.array([f[0], f[1], 0.])


def haulway(name, G):
    M, R = mesh.Mesh(), rand("ysan "+name)
    X, F, S = line(ROUTES[name])
    side = np.stack([-F[:, 1], F[:, 0]], 1)
    lie = np.array([max(plan.ground(G, *x), max(plan.ground(G, *(x+s*n*GAUGE)) for s in (-1, 1))) for x, n in zip(X, side)])
    lie = np.convolve(np.pad(lie, 4, "edge"), np.ones(9)/9, "valid")       # a road is laid level where the ground is not
    o = np.array([*X[0], lie[0]])
    P = np.column_stack([X, lie])-o
    N = np.column_stack([side, np.zeros(len(side))])
    j = np.arange(0, len(P)+2, 3).clip(0, len(P)-1)       # its bed: struck stone and lime trodden in under the logs, spilling out unevenly
    W = np.array([[-1.55, -1.02, -.30, .34, 1.05, 1.58]]).repeat(len(j), 0)*np.array([[R.uniform(.82, 1.22) if e in (0, 5) else R.uniform(.92, 1.08) for e in range(6)] for _ in j])
    Z = np.array([[-.10, .005+R.uniform(-.02, .03), .03+R.uniform(-.02, .02), .03+R.uniform(-.02, .02), .005+R.uniform(-.02, .03), -.10] for _ in j])
    B = P[j][:, None]+N[j][:, None]*W[..., None]
    B[..., 2] = np.array([[plan.ground(G, *(o+b)[:2]) for b in r_] for r_ in B])-o[2]
    B[..., 2] = np.where(np.abs(Z) < .09, np.maximum(B[..., 2]+.02, Z+P[j][:, 2:]), B[..., 2]-.05)
    wear = np.array([.62, .92, .74, .76, .94, .60])*np.array([[R.uniform(.88, 1.06)] for _ in j])
    M.grid(RUBBLE, B, np.stack(np.broadcast_arrays(S[j][:, None]/4, W/4), -1), wear[..., None]*np.array([1.12, 1.06, .95]), flip=True)
    for _ in range(int(S[-1]*1.1)):       # and what has rolled off it
        i, s_ = R.randrange(len(P)), R.choice((-1, 1))
        q = P[i]+N[i]*s_*R.uniform(1.15, 1.9)
        shard(M, R, q[0], q[1], R.choice((.05, .07, .09, .13)), plan.ground(G, *(o+q)[:2])-o[2])
    k = 1
    while k < len(P)-1:       # the logs under it, sunk to half
        w = [R.uniform(.78, 1.42), R.uniform(.78, 1.42)]
        r = R.uniform(.075, .135)
        d = N[k]*1.+np.array([*(F[k]*R.uniform(-.14, .14)), 0])
        craft.turned(M, P[k]-d*w[0]+(0, 0, .0), d, [(0, r), (w[0]+w[1], r*.9)], WOOD, f"b{R.randrange(5)}", sides=6, col=R.uniform(.42, .92))
        if R.random() < .16:       # a second log pushed in beside one that split
            q = P[k]+F3(F[k])*R.uniform(.16, .24)
            craft.turned(M, q-N[k]*R.uniform(.5, 1.1), N[k]+F3(F[k])*R.uniform(-.2, .2), [(0, r*.7), (R.uniform(1.1, 1.9), r*.6)], WOOD, f"b{R.randrange(7)}", sides=5, col=R.uniform(.7, 1.05))
        k += R.choice((2, 3, 3, 3, 4, 5))
    for s in (-1, 1):       # the rails, in lengths that overlap at a peg
        a = 0
        while a < len(P)-2:
            b = min(a+R.randrange(10, 15), len(P)-1)
            b = len(P)-1 if len(P)-1-b < 5 else b
            p = [P[i]+N[i]*(s*(GAUGE+dy))+(0, 0, .155) for i, dy in ((a, -.03), (b, .03))]
            if R.random() > .06:       # here and there a length is gone, and its bed lies bare
                beam(M, *p, .15, .14, R, col=R.uniform(.92, 1.12), arris=.018)
                for i in (a+1, b-1):
                    q = P[i]+N[i]*(s*(GAUGE+.11))
                    craft.turned(M, q+(0, 0, -.05), (0, 0, 1), [(0, .030), (.25, .026)], WOOD, "b2", sides=4, col=.6)
            a = b
    return M, o


def shard(M, R, x, y, s, z=0., mat=STONE, col=None):
    """A chip as it is struck off: one flat face, one thin edge, no two alike."""
    n = R.choice((4, 5, 5, 6))
    a0, lean = R.uniform(0, 6), (R.uniform(-.3, .3), R.uniform(-.3, .3))
    rim = [np.array([x+s*R.uniform(.7, 1.1)*math.cos(a0+i*math.tau/n), y+s*R.uniform(.45, .8)*math.sin(a0+i*math.tau/n), z-.02]) for i in range(n)]
    top = [np.array([x, y, 0])+(p-(x, y, 0))*(.62, .62, 0)+(0, 0, z+s*R.uniform(.22, .42)+(p[0]-x)*lean[0]+(p[1]-y)*lean[1]) for p in rim]
    c = tone(R, .62, .95) if col is None else col*R.uniform(.8, 1.1)
    M.poly(mat, top, None, c)
    for i in range(n):
        j = (i+1) % n
        M.quad(mat, rim[i], rim[j], top[j], top[i], None, c*[.62, .62, .95, .95][0])


def chips(n=46, r=2.6):
    M, R = mesh.Mesh(), rand("ysan chips")
    for _ in range(n):
        a, d = R.uniform(0, math.tau), r*R.random()**.7
        shard(M, R, d*math.cos(a), .7*d*math.sin(a), R.choice((.05, .06, .08, .11, .17)))
    return M


def spoil():
    """A heap thrown down basket by basket: a ragged mound, its bigger pieces rolled to the foot."""
    M, R = mesh.Mesh(), rand("ysan spoil")
    n = 14
    A = np.linspace(0, math.tau, n+1)[:-1]
    foot = 1.5+.28*np.sin(2*A+.6)+.16*np.sin(5*A)
    ring = lambda k, z, j: np.array([np.array([q*k*math.cos(a)+R.uniform(-j, j), .82*q*k*math.sin(a)+R.uniform(-j, j), z+R.uniform(-j, j)]) for a, q in zip(A, foot)])
    G = np.array([ring(1.08, -.12, .04), ring(.84, .22, .07), ring(.56, .52, .08), ring(.27, .74, .06), np.repeat([[.05, 0, .83]], n, 0)])
    G = np.concatenate([G, G[:, :1]], 1)
    u = np.stack(np.broadcast_arrays(np.linspace(0, 2.6, n+1)[None], np.array([0, .16, .32, .46, .6])[:, None]), -1)
    M.grid(STONE, G, u, np.array([.40, .58, .68, .74, .76])[:, None, None]*np.ones((1, n+1, 3)))
    for _ in range(64):
        a, t = R.uniform(0, math.tau), R.random()
        q = float(np.interp(a, A, foot))*(1.12-1.0*t)
        z = float(np.interp(1.12-1.0*t, [0, .27, .56, .84, 1.08, 1.2], [.80, .72, .50, .20, -.02, -.02]))
        shard(M, R, q*math.cos(a), .82*q*math.sin(a), R.uniform(.07, .15)+(.12 if t < .12 else 0), z)
    M.solid((0, 0, .15), (2.0, 1.6, .7))
    return M


def split():
    """A great block opened along a row of wedges. One half has rolled over a little; the wedge slots are cut in both."""
    M, R = mesh.Mesh(), rand("ysan split")
    c, L, D, H = tone(R, .84, .9), 1.72, 1.2, 1.1
    n = 9
    Z = np.linspace(-.25, H, 6)
    for s, (yaw, lean, dx) in ((-1, (0, 0, -.06)), (1, (.10, -.13, .13))):
        A = spin(yaw) @ np.array([[math.cos(lean), 0, math.sin(lean)], [0, 1, 0], [-math.sin(lean), 0, math.cos(lean)]])
        at = lambda p: A @ np.array(p, float)+(dx, 0, 0)
        x1 = s*(L/2+(.12 if s < 0 else 0))
        # the torn face: hollow to the middle, with a flute for each wedge along its head
        Y = np.linspace(-D/2, D/2, n)
        rip = lambda y, z: s*.02+.05*math.sin(3.1*y+2.2*z)+.03*math.sin(9*y-5*z)
        G = np.array([[at((rip(y, z)+(s*.05 if z > H-.05 and i % 2 else 0), y, z)) for i, y in enumerate(Y)] for z in Z])
        UV = np.stack(np.broadcast_arrays(Y[None]/4, Z[:, None]/4), -1)
        M.grid(STONE, G, UV+R.random(), c*1.06*np.ones(G.shape), flip=s > 0)
        for i in range(n-1):       # the top, up to the torn edge
            P = [G[-1, i], G[-1, i+1], at((x1, Y[i+1], H)), at((x1, Y[i], H))]
            M.poly(STONE, P if s < 0 else P[::-1], None, c)
        for y, k in ((-D/2, 0), (D/2, -1)):
            for a in range(5):
                P = [G[a, k], G[a+1, k], at((x1, y, Z[a+1])), at((x1, y, Z[a]))]
                M.poly(STONE, P if (s > 0) == (y > 0) else P[::-1], None, c*.94)
        P = [at((x1, y, z)) for y, z in ((-D/2, -.25), (D/2, -.25), (D/2, H), (-D/2, H))]
        M.poly(STONE, P if s > 0 else P[::-1], None, c*.92)
        M.solid((dx+s*L/4, 0, .45), (L/2, D, H+.1), yaw)
    for i in (1, 3, 5):       # three wedges still in the cut
        beam(M, (.05, Y[i], H-.16), (.06, Y[i], H+.13), .05, .09, R, col=.8, arris=0)
    for _ in range(16):
        shard(M, R, R.uniform(-.7, .9), R.choice((-1, 1))*R.uniform(.7, 1.1), R.uniform(.05, .13))
    M.shade(lambda P, N: np.interp(P[:, 2], [0, .3, .9], [.66, .86, 1.]))
    return M


def sledge(M, R, z=.24):
    for y in (-.40, .40):
        beam(M, (-1.25, y, z), (1.25, y, z), .15, .17, R)
        beam(M, (1.25, y, z), (1.62, y, z+.13), .14, .15, R)
    for x in (-.66, 0, .66):       # under the load, whose ends stand past them
        beam(M, (x, -.54, z+.13), (x, .54, z+.13), .15, .09, R)
        for y in (-.40, .40):
            craft.turns(M, (x, y, z+.06), (0, 1, 0), .19, .25, 3, .013, ROPE)


def raised():
    """A stone of the old temple as the divers bring it up: black, bored, bearded with weed, roped to its sledge on the haulway."""
    M, R = mesh.Mesh(), rand("ysan raised")
    sledge(M, R)
    z0, h = .42, .96
    block(M, (-.86, -.48, z0), (.84, .48, z0+h), R, np.array([.86, .90, .80]), wear=.07, mat=SEA, chip=.9)
    from scipy.spatial import ConvexHull
    T = np.concatenate([np.asarray(q[0]).reshape(-1, 3, 3) for q in M.parts[SEA]])
    for x in (-.45, .40):       # two turns, tight round the stone's own outline and under the runners
        for v in (x-.023, x+.023):
            cut = [a+(b-a)*(v-a[0])/(b[0]-a[0]) for t in T for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if (a[0]-v)*(b[0]-v) < 0]
            P = np.array([p[1:] for p in cut]+[(s*.475, z) for s in (-1, 1) for z in (.155, .325)])
            P = P[ConvexHull(P).vertices]
            m_ = P.mean(0)
            keep = [P[0]]
            for p in P[1:]:
                if np.linalg.norm(p-keep[-1]) > .05: keep.append(p)
            P = np.array(keep)
            P = P+(P-m_)/np.linalg.norm(P-m_, axis=1)[:, None]*.026
            P = np.vstack([P, P[:1]])
            craft.rope(M, np.column_stack([np.full(len(P), v), P]), .022, ROPE, sides=5, tail=False)
    for i in range(30):       # weed hanging from its upper edges, already drying
        s = R.choice((-1, 1))
        if R.random() < .75:
            x, p, q = R.uniform(-.68, .66), np.array([0, s*.480, 0]), np.array([1., 0, 0])
            b = np.array([x, 0, z0+h-R.uniform(.13, .45)])+p
        else:
            b, q = np.array([-.01+s*.85, R.uniform(-.32, .32), z0+h-R.uniform(.14, .4)]), np.array([0, 1., 0])
            p = np.array([s, 0, 0])
        out = p/np.linalg.norm(p)
        L, w = R.uniform(.16, .42), R.uniform(.02, .04)
        va, vb = ROPE.v("reed", 0), ROPE.v("reed", .3)
        g = np.array([.70, .86, .36])*R.uniform(.8, 1.3)
        a, c = b+out*.006, b+out*R.uniform(.012, .022)-(0, 0, L)       # it lies wet against the stone
        for P in ([a-q*w*.5, a+q*w*.5, a+(c-a)*.35+q*w, a+(c-a)*.35-q*w], [a+(c-a)*.35-q*w, a+(c-a)*.35+q*w, c+q*w*.15, c-q*w*.15]):
            M.quad(FIBRE, *P, [(0, va), (0, vb), (L/2, vb), (L/2, va)], g)
            M.quad(FIBRE, *P[::-1], [(L/2, va), (L/2, vb), (0, vb), (0, va)], g*.8)
    craft.rope(M, [np.array([1.6, -.4, .36]), np.array([2.1, -.1, .14]), np.array([2.9, .1, .20]), np.array([3.5, -.05, .20])], .024, ROPE, sides=5)
    craft.rope(M, [np.array([1.6, .4, .36]), np.array([2.15, .15, .15]), np.array([2.9, .1, .22])], .024, ROPE, sides=5)
    M.solid((0, 0, .72), (2.4, 1.0, 1.35))
    return M


def levers():
    """What a gang lays down between two stones: five rollers, three long levers with shod ends, two fulcrum blocks."""
    M, R = mesh.Mesh(), rand("ysan levers")
    for i, (y, z) in enumerate(((-.36, .10), (-.12, .10), (.12, .10), (.36, .10), (-.24, .29), (0, .29))):
        e = R.uniform(-.1, .1)
        craft.turned(M, (-.85+e, y, z), (1, 0, 0), [(0, .09), (.1, .11), (1.6, .11), (1.7, .09)], WOOD, f"b{i % 4}", sides=7, col=R.uniform(.7, .95))
    for y, a in ((.78, .05), (.95, -.04), (1.10, .07)):
        d = np.array([math.cos(a), math.sin(a), 0])
        craft.turned(M, np.array([-1.5, y, .07]), d, [(0, .045), (2.6, .06), (3.0, .035), (3.05, .02)], WOOD, "b6", sides=6, col=.85)
    for x, y in ((1.4, -.3), (1.75, .12)):
        block(M, (x-.17, y-.15, -.05), (x+.17, y+.15, .26), R, tone(R, .7), wear=.03)
    return M


def places(G):
    """Where the pieces stand, for plan.SITE."""
    out = []
    for k in ROUTES:
        X, F, S = line(ROUTES[k])
        out.append((k, *X[0], 0., None, dict(HaulShore="the haulway from the jetty to the piles", HaulGiant="the haulway from the piles to the giant's ramp")[k]))
    return out+[(k, x, y, a, None, w) for k, x, y, a, w in LAID]


def pieces():
    G = plan.heights()
    out = {k: haulway(k, G)[0] for k in ROUTES}
    out.update(Spoil=spoil(), Chips=chips(), Split=split(), Raised=raised(), Levers=levers())
    return out


if __name__ == "__main__":
    for k, m in pieces().items():
        print(k, m.count, len(m.merged()), [b.round(2).tolist() for b in m.bounds()])

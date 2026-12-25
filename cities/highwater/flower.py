"""The dried water lily on leaf 1: three rings of petals like old paper, half closed, and the room inside it. Its own frame: the middle of its floor at 0, z 0 on the leaf.

The way in is between two petals of the inner ring, towards DOOR; the outer petal that stood before it has fallen flat and is walked over.
"""
import math

import numpy as np

import leaf
from lite import collide, craft
from stock import HORN, HORNS, PETAL, PETAL2, ROPE, mesh, rand, unit

DOOR = 40.                       # degrees against the clock from east
GAP = 1.5                        # metres clear between the two petals at the floor
FLOOR = 2.95                     # the room's radius
LAMP = (0., 0., 3.35)
# the sheet's cells: a petal from its foot (v 0) to its tip, seen from inside, from outside, and the green one
CELL = dict(inside=(PETAL, 0., 1.), outside=(PETAL2, 0., .74), sepal=(PETAL2, .74, 1.))
Z = np.array([0, 0, 1.])


def petal(M, a, spine, half, R, cell="outside", thick=.13, wave=.07, rows=15, cols=10, keel=.11, col=1., back="inside", limp=0., tip=.10, roll=.0, splits=2):
    """spine: (radius, height) from foot to tip. half: half the width in metres along it, as (share, metres). It has a body: as thick as a hand at its foot, thin as a leaf at
    its lips, pleated along its veins, its sides rolled, its tip dried into a curl, its edge split in places. roll: how far the lips turn back, metres."""
    S = leaf.curve(np.array([(r, 0, z) for r, z in spine]), rows+1)[:, [0, 2]]
    t = np.linspace(0, 1, rows+1)
    w = np.interp(t, *half)
    v = np.sin(np.linspace(-1, 1, cols+1)*math.pi/2*.86)/math.sin(math.pi/2*.86)              # closer together at the lips, where it curls
    ph, ph2 = R.uniform(0, 6), R.uniform(0, 6)
    a0 = math.radians(a)
    T, V = np.meshgrid(t, v, indexing="ij")
    skew = R.uniform(-.07, .07)
    E = np.ones_like(T)                                                  # its edge: uneven, and split
    for s in (0, -1):
        E[:, s] += [R.uniform(-.035, .035) for _ in t]
        for _ in range(splits):
            i = R.randrange(rows//3, rows-1)
            d = R.uniform(.10, .26)
            E[i, s] -= d
            E[i, 1 if s == 0 else -2] -= d*.35
    W = w[:, None]*V*E
    bend = np.clip(1-T*.75, .2, 1)                                       # it wraps about the flower's middle near its foot, and flattens towards its tip
    r0 = S[:, :1]
    rr = np.maximum(r0, 1.2)
    th = W/rr*bend
    out = -.5*W**2/np.maximum(3.2, rr)*(1-bend)
    rip = wave*np.sin(T*9+ph+V*2.2)*np.abs(V)**2*(.3+T)+.5*wave*np.sin(T*17+ph2)*np.abs(V)**3
    rip = rip+.030*np.cos(V*math.pi*4.5+ph)*(1-V**6)*np.clip(T*5, 0, 1)*(1-.4*T)                  # long pleats
    rip = rip+keel*np.exp(-(V/.20)**2)*np.clip(T*4, 0, 1)*(1-.5*T)
    lips = np.clip((np.abs(V)-.62)/.38, 0, 1)**2*np.clip(T*3-.4, 0, 1)
    rip = rip+(.13+roll*(1+.5*np.sin(T*7+ph2+V)))*lips
    W = W*(1-.10*lips*(roll > .1))
    side = np.stack([-math.sin(a0)*np.ones_like(T), math.cos(a0)*np.ones_like(T)], -1)
    d = np.stack([np.cos(a0+th), np.sin(a0+th)], -1)
    P = np.concatenate([d*(r0+out+rip)[..., None]+side*(W*(1-bend)+skew*T**2*3)[..., None], (np.broadcast_to(S[:, 1:], T.shape)-limp*np.abs(V)**2*T)[..., None]], -1)
    P[-1, :, 2] += np.array([R.uniform(-1, 1) for _ in range(cols+1)])*tip*np.linspace(.4, 1, cols+1)
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1)
    N = unit(np.cross(dv, du))
    c0 = np.array([math.cos(a0), math.sin(a0), 0])
    if np.sum(N[rows//2] @ c0) < 0:
        N = -N
    e = np.maximum(thick*(1-.86*np.abs(V)**2.2)*(1-.72*T**.8)*(1+.35*np.exp(-(V/.2)**2)), .040)
    A, B = P+N*(e/2)[..., None], P-N*(e/2)[..., None]
    fl = R.random() < .5
    old = R.uniform(0, 1)
    blot = np.clip(np.sin(P[..., 2]*2.1+ph*3)*np.sin(W*2.6+ph2)*1.6-.75, 0, 1)[..., None]           # its bruises are its own
    for Q, NN, c in ((A, N, cell), (B, -N, back)):
        mat, x0, x1 = CELL[c]
        U = np.stack([x0+.006+(x1-x0-.012)*((-V if fl else V)+1)/2, .01+.98*T], -1)
        shade = np.asarray(col)*(.70+.30*np.clip(T*2.2, 0, 1))
        C = np.clip(shade[..., None]*(1-old*np.array([.02, .07, .10]))*(1-blot*np.array([.22, .36, .42])), 0, 1)
        down = np.cross(Q[rows//2+1, cols//2]-Q[rows//2, cols//2], Q[rows//2, cols//2+1]-Q[rows//2, cols//2]) @ NN[rows//2, cols//2] < 0
        uv = np.stack([U[:-1, :-1], U[1:, :-1], U[1:, 1:], U[:-1, 1:]], 2)
        leaf.Leaf.faces(M, mat, Q, NN, uv, C, np.ones((rows, cols), bool), down)
    ring = [(i, 0) for i in range(rows)]+[(rows, j) for j in range(cols)]+[(i, cols) for i in range(rows, -1, -1)]
    mat, x0, _ = CELL[cell]
    for p, q in zip(ring, ring[1:]):
        f = [A[p], A[q], B[q], B[p]]
        m = (P[p]+P[q])/2-P[min(p[0], rows-1), cols//2]
        if np.cross(f[1]-f[0], f[2]-f[0]) @ m < 0:
            f = f[::-1]
        M.quad(mat, *f, [(x0+.004, .3), (x0+.004, .5), (x0+.012, .5), (x0+.012, .3)], .9)
    return P


WIDE = ((0, .15, .36, .55, .74, .90, 1.), (1.30, 1.62, 1.80, 1.52, .92, .36, .04))
INNER = ((2.95, -.02), (3.45, 1.1), (3.75, 2.5), (3.60, 4.2), (3.10, 5.7), (2.72, 6.7), (2.95, 7.1))
OUTER = ((3.10, -.04), (3.80, 1.0), (4.40, 2.2), (4.90, 3.6), (5.35, 4.9), (5.95, 5.6), (6.35, 5.5))


def shell():
    M, R = mesh.Mesh(), rand("highwater flower")
    g = math.degrees(GAP/2/2.95)+math.degrees(1.40/2.95)       # from the way's middle to the middle of the petal beside it
    n = 7
    step = (360-2*g)/(n-1)
    P = []
    for i in range(n):
        a = DOOR+g+step*i
        k = R.uniform(.94, 1.03)
        s = [(r+R.uniform(-.10, .10)*z/4, z*k) for r, z in INNER]
        P.append(petal(M, a, s, (WIDE[0], [w*(1. if j else .95) for j, w in enumerate(WIDE[1])]), R, col=R.uniform(.88, 1.), wave=.08, tip=.16, roll=R.uniform(.0, .28)))
    for i in range(6):       # the outer ring stands behind the joints; the one before the way has fallen
        a = DOOR+g+step*(i+.5)+R.uniform(-3, 3)
        k = R.uniform(.80, 1.0)
        s = [(r+R.uniform(0, .5)*z/5, z*k) for r, z in OUTER]
        if i == 3:           # one has folded over outward
            s = [(3.1, -.04), (3.8, 1.1), (4.4, 2.3), (5.1, 3.0), (5.75, 2.6), (5.95, 1.6)]
        petal(M, a, s, WIDE, R, col=R.uniform(.80, .94), wave=.13, rows=13, tip=.25, limp=.2, roll=R.uniform(.1, .5), splits=3)
    petal(M, DOOR+3, [(2.7, .10), (3.6, .09), (4.6, .07), (5.5, .10), (6.3, .13), (6.9, .24)], (WIDE[0], [w*.8 for w in WIDE[1]]), R, cell="inside", back="outside", col=.85, wave=.0, rows=8, cols=8, keel=0., thick=.07)
    for i in range(5):       # the green ones that once wrapped the bud lie back on the leaf
        a = DOOR+62+59*i+R.uniform(-8, 8)
        petal(M, a, [(3.0, .06), (3.9, .22), (4.6, .75), (5.2, 1.05), (5.9, .95)] if i % 2 else [(3.0, .06), (4.0, .25), (4.8, .52), (5.6, .50), (6.3, .22)], ((0, .3, .7, 1.), (1.0, 1.15, .75, .08)), R, cell="sepal", back="sepal", rows=8, cols=6, keel=.06, wave=.05, thick=.12, col=.95, roll=.10)
    # the floor: the flower's own seat, a hand above the leaf
    ring = [(FLOOR*1.04*math.cos(t), FLOOR*1.04*math.sin(t)) for t in np.linspace(0, math.tau, 25)[:-1]]
    z = .10
    for i in range(24):
        p, q = ring[i], ring[(i+1) % 24]
        M.quad(PETAL, (p[0], p[1], -.08), (q[0], q[1], -.08), (q[0], q[1], z), (p[0], p[1], z), [(.1, .02), (.2, .02), (.2, .06), (.1, .06)], .5)
    # where the petals leave the floor: a row of thick short scales, each over the joint of the next two
    for i in range(24):
        a = math.tau*(i+R.uniform(-.16, .16))/24+.05
        if abs((math.degrees(a)-DOOR+180) % 360-180) < math.degrees(GAP/2/2.95)+3.5:
            continue
        h, r = R.uniform(.42, .92), 2.80+.05*(i % 2)
        petal(M, math.degrees(a), [(r+.16, z-.05), (r+.08, z+h*.35), (r+.14, z+h*.72), (r+R.uniform(.02, .20), z+h)], ((0, .4, .75, 1.), (.40, .46, .34, .05)), R, thick=.085, wave=.02, rows=5, cols=4, keel=.03, col=R.uniform(.62, .84), tip=.03, splits=0)
    # three rings of old scales, each ring's ends lying on the feet of the next, their tips lifting
    for r0, r1, n_, lift in ((1.90, FLOOR*1.04, 17, 0.), (1.08, 2.08, 12, .022), (.40, 1.24, 8, .044)):
        for i in range(n_):
            a, w = math.tau*(i+R.uniform(-.10, .10))/n_, math.pi/n_*1.16
            up = z+lift+.007*(i % 2)
            tip = R.uniform(.010, .042)
            K = np.linspace(-1, 1, 7)
            rows_ = []
            for q, h in ((r0, -.004), ((r0+r1)/2, .006), (r1*.86+r0*.14, tip*.35), (r1, tip)):
                far = 1 if q < r1 else None
                rows_.append([((q if far else q-(r1-r0)*.17*abs(k)**2.4+R.uniform(-.018, .018))*math.cos(a+k*w), (q if far else q-(r1-r0)*.17*abs(k)**2.4)*math.sin(a+k*w), up+h*(1-.5*abs(k))+.010*math.cos(k*math.pi)) for k in K])
            Q = np.array(rows_)
            c = R.uniform(.60, .84)*np.array([1., R.uniform(.90, 1.), R.uniform(.84, 1.)])
            x0, v0, s_ = R.uniform(.10, .52), R.uniform(.05, .45), R.choice((-1, 1))
            UV = np.stack(np.broadcast_arrays(x0+.18+s_*.17*K[None]*np.linspace(.75, 1., 4)[:, None], (v0+np.array([0, .5, .86, 1.])*(r1-r0)/5)[:, None]), -1)
            M.grid(PETAL, Q, UV, np.clip(c*np.array([.55, .92, 1., .86])[:, None, None]*np.ones((4, 7, 3)), 0, 1), True, flip=np.cross(Q[0, 1]-Q[0, 0], Q[1, 0]-Q[0, 0])[2] < 0)
            L = np.array([Q[-1], Q[-1]-(0, 0, tip+.030)])
            M.grid(PETAL, L, np.stack(np.broadcast_arrays(np.linspace(.3, .6, 7)[None], np.array([.99, .985])[:, None]), -1), c*.5, True, flip=np.cross(L[0, 1]-L[0, 0], L[1, 0]-L[0, 0]) @ np.array([math.cos(a), math.sin(a), 0]) < 0)
    # its heart: a broad cup, grooved from its middle, each ridge ending in a blunt finger that curls up and in
    n_ = 15
    A = np.linspace(0, math.tau, n_*4+1)
    g_ = .5+.5*np.cos(A*n_)
    prof = [(.50, z-.02, 0.), (.40, .20, .05), (.39, .32, .08), (.50, .44, .10), (.58, .50, .16), (.60, .575, .30), (.52, .585, .30), (.40, .530, .10), (.24, .500, .06), (.10, .500, .02), (0., .520, 0.)]
    Q = np.array([[(r*(1-.5*k*(1-c_))*math.cos(a), r*(1-.5*k*(1-c_))*math.sin(a), h-.16*k*(1-c_)) for a, c_ in zip(A, g_)] for r, h, k in prof])
    UV = np.stack(np.broadcast_arrays(np.linspace(0, .6, len(prof))[:, None], HORNS.v("rib", np.abs(((A/math.tau*n_) % 1)*2-1)*.8+.1)[None]), -1)
    M.grid(HORN, Q, UV, np.clip((.55+.45*g_)[None, :, None]*np.array([1.0, .92, .72])*np.interp(np.arange(len(prof)), [0, 3, 6, 10], [.55, .85, 1.05, .80])[:, None, None], 0, 1), True)
    # stamens in two rows: broad flat feet, round necks that lean in, each with a long double sac at its head that has split and shed
    pegs = []
    for i in range(25):
        inner = i % 2
        a = math.radians(DOOR+31+(360-62)*i/24)+R.uniform(-.06, .06)
        h = R.uniform(1.6, 2.4) if inner else R.uniform(2.4, 3.9)
        gone = i in (5, 12, 19)                     # snapped off, its head lost
        h *= .55 if gone else 1.
        r0, r1 = (2.36, R.uniform(1.75, 2.0)) if inner else (2.70, R.uniform(1.95, 2.35))
        q, b = R.uniform(-.10, .10), R.uniform(.02, .22)
        path = leaf.curve([(r0*math.cos(a), r0*math.sin(a), .06), ((r0+b)*math.cos(a+q*.3), (r0+b)*math.sin(a+q*.3), h*.5), ((r1+.16)*math.cos(a+q*.8), (r1+.16)*math.sin(a+q*.8), h*.90), (r1*math.cos(a+q), r1*math.sin(a+q), h)], 11)
        c = np.array([.92, .84, .66])*R.uniform(.82, 1.)
        thread(M, path, np.interp(np.linspace(0, 1, 11), [0, .06, .2, .6, 1.], [.105, .085, .055, .040, .034]), R, 8, .72, [c*k for k in np.linspace(.70, 1., 11)])
        if not inner:
            pegs.append(path[7])
        if gone:
            continue
        e = unit(path[-1]-path[-2])
        o = -np.array([math.cos(a), math.sin(a), 0])                   # it nods in
        nod = R.uniform(.5, 1.5)
        side = np.array([-o[1], o[0], 0])
        long = R.uniform(.30, .46)
        for s in (-1, 1):
            p0 = path[-1]-e*.03
            f = unit(e*math.cos(nod)+o*math.sin(nod))
            sac = leaf.curve([p0+side*s*.012, p0+e*.05+side*s*.036+f*long*.25, p0+e*.04+side*s*.046+f*long*.65-Z*.02, p0+side*s*.020+f*long-Z*.07], 8)
            thread(M, sac, [.016, .036, .044, .046, .044, .038, .026, .008], R, 6, 1., [np.array([1.0, .74, .36])*k for k in np.linspace(.62, 1.02, 8)])
    solids(M, g, step, n)
    mend(M, P, R)
    M.pegs = pegs
    return M


def mend(M, P, R):
    # where a petal has torn somebody has sewn it: a slack seam from the lip inward, stitches across it, a longer end left hanging
    for i, t0, t1, v0, v1, n_ in ((0, .58, .36, .78, .12, 9), (0, .30, .22, -.72, -.20, 6), (6, .42, .60, -.80, -.10, 9), (6, .24, .30, .70, .25, 6), (1, .50, .42, .8, .3, 7), (3, .46, .56, -.75, -.1, 8), (4, .34, .44, .72, .2, 7), (5, .62, .48, .7, .1, 7)):
        sew(M, P[i], t0, t1, v0, v1, n_, R)
    # and two are tied to each other over the way in
    a, b = (max((P[i][9, j] for j in (0, -1)), key=lambda p: p[:2] @ np.array([math.cos(math.radians(DOOR)), math.sin(math.radians(DOOR))])) for i in (0, -1))
    line = craft.sag(a, b, .16, 12)
    craft.rope(M, line, .018, ROPE, sides=4)
    from dress import cobble
    for i, p in enumerate(line[1:-1]):               # shells and stones on strings: they click when the wind comes, and nobody walks in unheard
        l = R.uniform(.35, 1.15)
        craft.rope(M, [p, p+(R.uniform(-.02, .02), 0, -l*.5), p-(0, 0, l)], .006, ROPE, sides=3)
        for k in np.arange(.3, 1.01, .7/(2+i % 2)):
            cobble(M, p-(0, 0, l*k+.05), (R.uniform(.06, .11), R.uniform(.03, .05), R.uniform(.07, .13)), R, R.uniform(.8, 1.2))
    for p in (a, b):
        craft.lashing(M, p, unit(b-a), .06, .10, 3, .014, ROPE)


def sew(M, G, t0, t1, v0, v1, n, R):
    """A mended tear: G a petal's middle surface (rows, across); from (t0, v0) to (t1, v1), shares of its length and half width."""
    H, W = G.shape[0]-1, G.shape[1]-1

    def at(t, v):
        a, b = np.clip(t*H, 0, H-1e-6), np.clip((v+1)/2*W, 0, W-1e-6)
        i, j = int(a), int(b)
        a, b = a-i, b-j
        return (G[i, j]*(1-a)+G[i+1, j]*a)*(1-b)+(G[i, j+1]*(1-a)+G[i+1, j+1]*a)*b
    k = np.linspace(0, 1, n)
    wob = np.array([R.uniform(-.014, .014) for _ in k])
    C = np.array([at(t0+(t1-t0)*q+w, v0+(v1-v0)*q) for q, w in zip(k, wob)])
    D = unit(np.gradient(C, axis=0))
    up = np.array([at(t0+(t1-t0)*q+.04, v0+(v1-v0)*q) for q in k])-C
    N = unit(np.cross(D, up))
    o = np.sign((N*(C*(1, 1, 0))).sum(1))[:, None]
    N = N*np.where(o == 0, 1, o)
    S = unit(np.cross(N, D))
    for face in (1, -1):
        off = .075
        craft.rope(M, C+N*face*off, .010, ROPE, sides=3)
        for c, d, nn, s in list(zip(C, D, N, S))[::1 if face > 0 else 2]:
            w, sl = R.uniform(.075, .125), R.uniform(-.05, .05)
            craft.rope(M, [c-s*w-d*sl+nn*face*(off-.045), c+nn*face*(off+.016), c+s*w+d*sl+nn*face*(off-.045)], .011, ROPE, sides=3)


def thread(M, P, rad, R, sides=4, flat=1., col=.95):
    from lite import craft
    T = unit(np.gradient(P, axis=0))
    A = np.linspace(0, math.tau, sides+1)
    x = unit(np.cross(T[0], (0, 1., 0) if abs(T[0][1]) < .8 else (1., 0, 0)))
    Q = []
    for p, t, r in zip(P, T, rad):
        x = unit(x-t*(x @ t))
        y = np.cross(t, x)
        Q.append([p+(x*math.cos(a)*flat+y*math.sin(a))*r for a in A])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/3+R.random()
    v = HORNS.v("rib", 1-np.abs(np.linspace(-1, 1, sides+1)))
    M.grid(HORN, np.array(Q), np.stack(np.broadcast_arrays(L[:, None], v[None]), -1), np.repeat(np.asarray(col, float)[:, None], sides+1, 1) if np.ndim(col) else col, True)
    M.poly(HORN, np.array(Q[-1][:-1]), [(.1, HORNS.v("rib", .5))]*sides, .9)


def solids(M, g, step, n):
    from lite import craft  # noqa: F401
    M.hull([(FLOOR*math.cos(t), FLOOR*math.sin(t), h) for t in np.linspace(0, math.tau, 17)[:-1] for h in (-.05, .12)])
    M.hull([(.62*math.cos(t), .62*math.sin(t), h) for t in np.linspace(0, math.tau, 9)[:-1] for h in (.1, .52)])
    first, last = DOOR+math.degrees(GAP/2/2.95)+1, DOOR+360-math.degrees(GAP/2/2.95)-1
    k = np.linspace(first, last, 11)
    for a, b in zip(np.radians(k), np.radians(k[1:])):
        M.hull([(r*math.cos(t), r*math.sin(t), z) for t in (a, b) for r, z in ((3.05, -.1), (3.6, -.1), (3.70, 2.6), (4.05, 2.6))])
    collide.underfoot(M, np.concatenate([r[0] for k, rows in M.parts.items() if k != HORN for r in rows]), below=1.2, above=.1, skin=.12, thick=.12, least=1.2)          # the petals that lie

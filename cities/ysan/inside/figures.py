"""What stands in the drowned hall: the small seated figures, the three fresh lintels, the empty block, the eye's block, the lid from below. Metres."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import form  # noqa: E402
from lay import DEEP as OLD, noise  # noqa: E402
from stock import STONE, block, mesh, rand  # noqa: E402

def loft(M, path, up, col=1., cut=.3, ends="ab", seam=None, n=8, dull=.55):
    """A worn bar through stations (middle, wide, high): each a rectangle with its corners cut. up is the way `high` points; ends: which are closed."""
    C = np.array([p[0] for p in path], float)
    d = np.gradient(C, axis=0) if len(C) > 2 else np.repeat((C[1]-C[0])[None], 2, 0)
    up = np.asarray(up, float)
    G, K = [], []
    for c, t, (_, w, h, *k) in zip(C, d, path):
        t = form.unit(t)
        a = form.unit(np.cross(t, up))
        u = np.cross(a, t)
        w, h = w/2, h/2
        q = cut*min(w, h)*(1.6 if n == 8 else 0)
        S = [(w, -h+q), (w, h-q), (w-q, h), (-w+q, h), (-w, h-q), (-w, -h+q), (-w+q, -h), (w-q, -h)] if n == 8 else [(w, -h), (w, h), (-w, h), (-w, -h)]
        S.append(S[0])
        G.append([c+a*x+u*y for x, y in S])
        K.append([(k[0] if k else 1.)*(1.08 if y > 0 else dull if y <= -h+q and n == 8 or y < 0 and n == 4 else 1.) for x, y in S])
    G, K = np.array(G), np.array(K)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))])
    P = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[len(G)//2], axis=0), axis=1))])
    uv = np.stack(np.broadcast_arrays(P[None]/2.6, L[:, None]/2.6), -1)+np.array([C[0][0]*.7+C[0][2]*.9, C[0][1]])
    M.grid(OLD, G, uv, np.clip(np.asarray(col)*K[..., None]*TINT, 0, 1), flip=True)
    for e, r, k in (("a", G[0][:-1], K[0]), ("b", G[-1][:-1][::-1], K[-1])):
        if e in ends:
            M.poly(OLD, list(r), None, np.clip(np.asarray(col)*k.mean()*TINT, 0, 1))


TINT = np.array([1.18, 1.15, 1.04])


def figure(kind):
    """One small copy of the giant, z = 0 its bench, looking along +y. kind 0 hands on its knees; 1 hands together in its lap; 2 an arm and the end of the snout lost to the water."""
    M, Z = mesh.Mesh(), (0, 0, 1.)
    F = (0, 1., 0)
    B = lambda *a, **k: loft(M, *a, **{**dict(n=4), **k})
    B([((0, -.12, -.02), .82, .66), ((0, -.12, .36), .78, .62)], F, .7, ends="b")                                        # its seat
    loft(M, [((0, -.17, .32), .54, .44, .7), ((0, -.18, .80), .66, .45), ((0, -.18, 1.00), .88, .37), ((0, -.18, 1.17), .50, .33)], F, 1., ends="b", cut=.36)
    for s in (-1, 1):
        B([((s*.18, -.05, .47), .29, .28), ((s*.215, .42, .535), .25, .25), ((s*.215, .53, .49), .21, .19)], Z, .95, ends="b")               # thigh and knee
        B([((s*.215, .43, .46), .23, .23, .6), ((s*.215, .45, .07), .20, .21, .8)], F, .8, ends="")
        B([((s*.215, .33, .06), .22, .13), ((s*.24, .78, .03), .30, .07)], Z, .8, ends="b")
        if kind == 2 and s > 0:
            B([((s*.355, -.17, 1.04), .13, .19), ((s*.435, -.12, .82), .17, .19)], F, 1.02, ends="b")
            continue
        hand = np.array([s*.24, .36, .70]) if kind != 1 else np.array([s*.085, .27, .70])
        B([((s*.355, -.17, 1.04), .13, .19), ((s*.455, .045, .60), .18, .18)], F, 1.02, ends="")
        B([((s*.450, -.02, .635), .16, .17), (tuple(hand), .125, .11), (tuple(hand+(-s*.01, .17, -.05)), .17, .045)], Z, 1.02, ends="b")
    nod = -.055 if kind == 1 else 0.
    # neck, then skull and long flat snout in one run, the jaw under it
    loft(M, [((0, -.19, 1.08), .34, .34, .7), ((0, -.15, 1.42), .26, .29, .8)], F, .95, ends="")
    tip = [((0, .30, 1.440+nod), .165, .115), ((0, .435, 1.424+nod), .140, .092), ((0, .475, 1.412+nod), .075, .045)] if kind != 2 else [((0, .235, 1.450+nod), .175, .12)]
    loft(M, [((0, -.33, 1.48), .22, .19), ((0, -.22, 1.515), .32, .27), ((0, -.0, 1.525+nod*.3), .335, .245), ((0, .085, 1.480+nod*.6), .245, .16), *tip], Z, 1.04, dull=.5)
    B([((0, -.10, 1.37+nod*.3), .26, .11), (((0, .40, 1.342+nod), .135, .055) if kind != 2 else ((0, .24, 1.365+nod), .16, .06))], Z, .82, ends="b")
    for s in (-1, 1):       # a heavy brow over a shut eye
        A = [np.array([s*x, y, z+nod*.4]) for x, y, z in ((.085, .115, 1.565), (.180, .07, 1.575), (.192, -.12, 1.630), (.10, -.12, 1.662))]
        q = np.array(A if s > 0 else A[::-1])
        q = q if np.cross(q[1]-q[0], q[2]-q[0])[2] > 0 else q[::-1]
        M.quad(OLD, *q, None, np.clip(1.14*TINT, 0, 1))
        e = np.array([s*.1675, -.01, 1.512+nod*.4])
        ring = [e+np.array(v) for v in ((0, .070, -.004), (0, 0, .036), (0, -.075, .004), (0, 0, -.040))]
        o = e+np.array([s*.024, 0, 0])
        for i in range(4):
            t = [ring[i], ring[(i+1) % 4], o]
            M.tris(OLD, t if s > 0 else t[::-1], np.array([(.1, .1), (.13, .1), (.11, .13)]), np.clip((1.15 if i < 2 else .55)*TINT, 0, 1))
    for y, z, h, w in ((-.24, 1.60, .10, .05), (-.33, 1.42, .14, .06), (-.35, 1.18, .16, .07), (-.40, .90, .16, .07)):       # spines down its back
        v = [np.array([0, y+.05, z+.09]), np.array([0, y+.05, z-.10]), np.array([0, y-h, z+.05])]
        for i, k in (((0, 1, 2), 1), ((1, 0, 2), -1)):       # a fin worn thin
            M.tris(OLD, [v[j]+np.array([k*(w*.5 if j < 2 else 0), 0, 0]) for j in i], np.array([(.3, .3), (.33, .3), (.31, .34)]), np.clip(np.array([[.8], [.8], [1.15]])*TINT, 0, 1), np.repeat([[k*.9, 0, .45]], 3, 0))
    side = -1 if kind == 1 else 1
    B([((0, -.42, .11), .22, .20), ((side*.50, -.36, .07), .10, .10)], Z, .85, ends="b")
    # dark in the laps and the hollow of the throat, and no two of a kind worn alike
    M.shade(lambda P, N: np.clip((1.02+.16*noise(P*3.2, 1., 2.*kind))*np.interp(P[:, 2], [0, .4, .8], [.75, .85, 1.]), 0, 1.3)[:, None]*np.ones(3))
    M.solid((0, -.05, .28), (.95, .95, .56))
    M.solid((0, -.17, .85), (1.05, .42, .7))
    M.solid((0, .02, 1.45), (.34, .75, .36))
    return M


def boss(M, at, U, V, pts, out, bevel, col, mat=STONE):
    """A raised shape with a cut edge on a face: its outline (s, t) counter-clockwise, seen from the front."""
    at, U, V = (np.asarray(v, float) for v in (at, U, V))
    W = np.cross(U, V)
    A = np.asarray(pts, float)
    x, y = A.T
    if (x*np.roll(y, -1)-y*np.roll(x, -1)).sum() < 0:
        A = A[::-1]
    I = mesh.inset(A, bevel)
    p = lambda q, z: at+q[0]*U+q[1]*V+z*W
    M.poly(mat, [p(q, out) for q in I], None, col)
    for i in range(len(A)):
        j = (i+1) % len(A)
        M.quad(mat, p(A[i], 0), p(A[j], 0), p(I[j], out), p(I[i], out), None, np.asarray(col)*.72)


def tube(line, w):
    """The outline of a line of points with a width at each."""
    L = np.asarray(line, float)
    t = np.gradient(L, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([-t[:, 1], t[:, 0]], 1)*np.asarray(w, float)[:, None]
    return np.concatenate([L-n, (L+n)[::-1]])


WIDE, HIGH, THICK = 2.30, .54, .62


def lintel(kind):
    """A new lintel: middle of its under side's front edge at 0, its face towards +y. Sharp, pale, bedded in old stone."""
    M, R = mesh.Mesh(), rand(f"ysan fresh lintel {kind}")
    c = np.array([1., .975, .92])
    block(M, (-WIDE/2, -THICK, 0), (WIDE/2, 0, HIGH), R, c*.97, wear=.006, show="nbewt", mat=STONE)
    U, V = np.array([-1., 0, 0]), np.array([0, 0, 1.])       # seen from +y, left is +x
    put = lambda pts, out=.034, bevel=.012, k=1.: boss(M, (0, .001, 0), U, V, pts, out, bevel, np.clip(c*k, 0, 1))
    for z in (.035, HIGH-.075):       # a fillet along the foot and the head
        for t0, t1, d0, d1, k in ((z, z+.006, 0, .020, .6), (z+.006, z+.034, .020, .020, 1.), (z+.034, z+.04, .020, 0, 1.05)):
            M.quad(STONE, *[np.array([x, d, t]) for x, d, t in ((WIDE/2-.02, d0, t0), (-WIDE/2+.02, d0, t0), (-WIDE/2+.02, d1, t1), (WIDE/2-.02, d1, t1))], None, np.clip(c*k, 0, 1))
    z0 = HIGH/2
    ell = lambda x, z, a, b, n=12, p=0.: [(x+a*math.cos(t), z+b*math.sin(t)) for t in np.arange(n)*math.tau/n+p]
    if kind == 0:       # a long lizard asleep, its tail laid back over it
        x = np.linspace(-.52, .62, 6)
        body = np.stack([x, z0-.045+.05*np.sin((x+.52)/1.14*math.pi)], 1)
        put(tube(body, [.055, .098, .116, .115, .092, .055]), .042, .018)
        t = np.linspace(0, 1, 8)
        tail = np.stack([.60+.30*np.sin(t*math.pi*.98)-.42*t**2*1.2, z0-.05+.16*(1-np.cos(t*math.pi))/2+.03*t], 1)
        put(tube(tail, .052*(1-t*.82)), .034, .010)
        put([(-.50, z0-.09), (-.56, z0+.03), (-.70, z0+.075), (-.80, z0+.03), (-.99, z0-.035), (-1.02, z0-.085), (-.97, z0-.115), (-.72, z0-.125)], .050, .018)
        put(ell(-.735, z0+.005, .040, .014, 8), .058, .004, .6)
        for a, b in ((-.34, 1), (.36, 1)):
            put(tube([(a, z0-.03), (a-.08*b, z0-.10), (a-.20*b, z0-.125), (a-.30*b, z0-.125)], [.055, .045, .034, .030]), .052, .012)
        for i in range(5):
            q = -.33+i*.17
            put([(q, z0+.075), (q+.085, z0+.075), (q+.06, z0+.135)], .030, .008)
    elif kind == 1:       # five shut eyes
        for i in range(5):
            x = (i-2)*.44
            a = np.linspace(0, math.pi, 6)
            put([(x-.19*math.cos(q), z0-.01+.110*math.sin(q)) for q in a]+[(x+.19*math.cos(q), z0-.01-.090*math.sin(q)) for q in a[1:-1]], .034, .048)
            put(tube([(x-.19*math.cos(q), z0-.004-.034*math.sin(q)) for q in np.linspace(.12, math.pi-.12, 4)], [.004, .009, .009, .004]), .040, .003, .38)
    else:       # two open hands, and between them a round thing with a slit
        for s in (-1, 1):
            f = lambda pts: [(s*(q[0]+.62), q[1]) for q in pts]
            put(f([(-.17, z0-.13), (.13, z0-.15), (.17, z0+.0), (.10, z0+.05), (-.15, z0+.05), (-.20, z0-.04)]), .044, .018)
            for i in range(4):
                a = -.15+i*.083
                put(f([(a-.033, z0+.040), (a+.033, z0+.040), (a+.030+.012*(i-1.5), z0+.135), (a+.012*(i-1.5), z0+.188-.012*abs(i-1.5)), (a-.030+.012*(i-1.5), z0+.135)]), .040, .012)
            put(f([(-.19, z0-.09), (-.18, z0-.02), (-.27, z0+.055), (-.33, z0+.075), (-.29, z0+.0)]), .040, .012)
        put(ell(0, z0, .185, .165, 12), .050, .030)
        put(ell(0, z0, .030, .110, 8), .056, .006, .42)
    M.solid((0, -THICK/2, HIGH/2), (WIDE, THICK, HIGH))
    return M


def empty_block():
    """The block they look at: a step, a block, and a shallow square print on its top where nothing stands. z = 0 is the floor under the water."""
    M, R = mesh.Mesh(), rand("ysan empty block")
    block(M, (-1.12, -1.12, 0), (1.12, 1.12, .46), R, .9, wear=.07, show="nsewt", mat=OLD)
    a, h = .74, 1.24
    block(M, (-a, -a, .46), (a, a, h-.30), R, .92, wear=.05, show="nsew", mat=OLD)
    b, c = a+.07, a-.17
    block(M, (-b, -b, h-.31), (b, b, h-.02), R, 1., wear=.05, show="nsew", mat=OLD)
    ring = lambda q, z: [np.array([x*q, y*q, z]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    A, B, C = ring(b-.04, h), ring(c, h), ring(c-.03, h-.05)
    Z = ring(b, h-.05)
    for i in range(4):
        j = (i+1) % 4
        M.quad(OLD, Z[i], Z[j], A[j], A[i], None, .95)
        M.quad(OLD, A[i], A[j], B[j], B[i], None, 1.12)
        M.quad(OLD, B[i], B[j], C[j], C[i], None, .55)
    M.quad(OLD, *C, None, .80)
    M.solid((0, 0, .23), (2.24, 2.24, .46))
    M.solid((0, 0, h/2+.2), (2*a+.1, 2*a+.1, h-.42))
    return M


def eye_block():
    """The block for the other eye: a drum whose top is carved as a socket, two heavy lids round a shallow bowl. z = 0 the dry floor; the bowl's bottom is at BOWL."""
    M = mesh.Mesh()
    n = 18
    M.lathe(OLD, (0, 0, 0), [(.93, 0), (.92, .16), (.88, .20), (.74, .205), (.71, .23), (.70, .70), (.74, .74), (.78, .76), (.78, .87), (.74, .905), (.50, .905)], n=n, col=1.02, wraps=2, vscale=1.)
    M.lathe(OLD, (0, 0, 0), [(.50, .905), (.43, .885), (.36, .835), (.22, .800), (.0, .790)], n=n, col=.72, wraps=1, vscale=1.)
    for s in (-1, 1):       # the lids: a crescent each side, meeting at the two corners
        m = 9
        T = np.linspace(.10, math.pi-.10, m)
        rows = []
        for k, (dr, z) in enumerate(((.0, .895), (.03, .985), (.13, 1.01), (.26, .90))):
            fat = np.sin(T)**.6
            rows.append([np.array([.60*math.cos(t)*(1+dr*f*.55), s*(.36*math.sin(t)+dr*f), .895+(z-.895)*f]) for t, f in zip(T, fat)])
        P = np.array(rows)
        uv = np.stack(np.broadcast_arrays(np.linspace(0, .5, m)[None], np.linspace(0, .1, 4)[:, None]), -1)
        c = np.array([.55, 1.05, 1.12, .8])[:, None]*np.ones(m)
        M.grid(OLD, P, uv, c, flip=s > 0)
    for i in range(9):       # and round its waist a row of worn scales
        a = i*math.tau/9
        r = .70
        t, u = np.array([-math.sin(a), math.cos(a), 0]), np.array([0, 0, 1.])
        boss(M, (r*math.cos(a), r*math.sin(a), .30), t, u, [(-.20, .38), (-.21, .20), (-.12, .04), (0, -.04), (.12, .04), (.21, .20), (.20, .38)], .05, .05, .98, mat=OLD)
    M.solid((0, 0, .45), (1.4, 1.4, .90))
    return M


BOWL = .79


def hall_lid():
    """The lid over the shaft, from below: z = 0 is its under side. Two bars left proud for the hands."""
    M, R = mesh.Mesh(), rand("ysan lid from below")
    block(M, (-.625, -.625, 0), (.625, .625, .16), R, .95, wear=.03, show="nsewb", mat=OLD)
    for s in (-1, 1):
        block(M, (s*.27-.07, -.34, -.07), (s*.27+.07, .34, .01), R, 1.15, wear=.03, show="nsewb", mat=OLD)
    M.solid((0, 0, .08), (1.25, 1.25, .16))
    return M


def unseen(m, hid):
    """Leave out the triangles nobody can come to see: hid(middle, normal) says which."""
    for rows in m.parts.values():
        for i, (P, *rest) in enumerate(rows):
            T = P.reshape(-1, 3, 3)
            n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
            on = ~hid(T.mean(1), n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None])
            rows[i] = tuple(v.reshape(len(T), 3, *v.shape[1:])[on].reshape(-1, *v.shape[1:]) if len(v) == 3*len(T) else v[on] for v in (P, *rest))
    return m


def pieces():
    out = {f"HallSleeper{'ABC'[k]}": figure(k) for k in range(3)}
    out.update({f"HallLintel{k+1}": lintel(k) for k in range(3)})
    for k in "ABC":       # its under side is under the water
        unseen(out["HallSleeper"+k], lambda c, n: (n[:, 2] < -.8) & (c[:, 2] < .8))
    out.update(HallBlock=empty_block(), HallEyeBlock=eye_block(), HallLid=hall_lid())
    return out


if __name__ == "__main__":
    print({k: m.count for k, m in pieces().items()})

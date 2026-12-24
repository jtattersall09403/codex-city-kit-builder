"""Old coursed stone laid on flat faces: each stone one worn face and its rim, 10 triangles. For rooms, where nobody sees a wall's back.

    lay(M, (x, y, z), U, V, wide, high, R, holes=[(s0, s1, t0, t1)], ...)       U x V looks at the viewer; s runs along U, t along V

A face cut by form.built costs four times as much on square rooms, because every stone that turns a corner is cut in many pieces.
"""
import numpy as np

from stock import LOOKS, mesh

DEEP = "YsaDeep"       # the same stone where no sun has been (sheet.py here)
mesh.TILE[DEEP] = 4.
LOOKS[DEEP] = dict(gloss=46, spec=.42)

RIM, SINK = .045, .045


def unit(v):
    v = np.asarray(v, float)
    return v/np.linalg.norm(v)


def noise(P, k=1., s=0.):
    x, y, z = np.asarray(P, float).T*k
    return (np.sin(.71*x+1.13*z+s)+np.sin(.93*y-.57*z+1.7*s)+np.sin(.37*x-.61*y+.83*z+2.3+s))/3


def wash(P):
    """What the water has done to a stone, by its height: black and furred below, a pale line where the tide stops, plain above."""
    P = np.asarray(P, float).reshape(-1, 3)
    z = P[:, 2]+.10*noise(P, 1.7, 1.)
    k = np.interp(z, [-3, -1, -.2, .05, .45, 1.6, 5], [.42, .50, .56, .60, .82, .98, .86])
    line = np.exp(-((z-.16)/.10)**2)
    green = np.clip(1.1-abs(z+.05)*.75, 0, 1)*(.6+.4*noise(P, 1.3, 4.))
    c = np.stack([k*(1-.26*green), k*(1-.04*green), k*(1-.40*green)], 1)
    return c*(1+.40*line)[:, None]*(1+.10*noise(P, .8, 9.))[:, None]


def spans(R, a, b, L, first):
    """Cuts from a to b about L long, none shorter than half of that."""
    out, x = [a], a+L*(R.uniform(.45, .7) if first else R.uniform(.85, 1.15))
    while x < b-.5*L:
        out.append(x)
        x += L*R.uniform(.75, 1.25)
    return out+[b]


def lay(M, O, U, V, wide, high, R, holes=(), long=1.25, course=.55, mat=DEEP, tone=1., keep=None, rough=.016, rim=RIM, sink=SINK, bond=True, over=.03, dark=.50, shade=wash, tint=(1., .98, .93), sides=False):
    O, U, V = np.asarray(O, float), unit(U), unit(V)
    N = np.cross(U, V)
    ts = {0., high, *[t for h in holes for t in h[2:] if 0 < t < high]}
    rows = []
    for a, b in zip(sorted(ts), sorted(ts)[1:]):
        n = max(1, round((b-a)/course))
        q = [a, *[a+(b-a)*(i+(R.uniform(-.16, .16) if 0 < i < n else 0))/n for i in range(1, n)], b]
        rows += list(zip(q, q[1:]))
    laid = 0
    for k, (t0, t1) in enumerate(rows):
        gaps = sorted((h[0], h[1]) for h in holes if h[2] < t1-.01 and h[3] > t0+.01)
        runs, a = [], 0.
        for g0, g1 in gaps:
            runs.append((a, g0))
            a = g1
        runs.append((a, wide))
        for a, b in runs:
            if b-a < .04:
                continue
            c = spans(R, a, b, long, bond and k % 2)
            a, b = c[0], c[-1]
            lean = [0 if i in (0, len(c)-1) else R.uniform(-.045, .045)*min(1, (t1-t0)/.5) for i in range(len(c))]
            for i in range(len(c)-1):
                S = np.array([(c[i]-lean[i], t0), (c[i+1]-lean[i+1], t0), (c[i+1]+lean[i+1], t1), (c[i]+lean[i], t1)])
                if keep and not keep(*S.mean(0), S):
                    continue
                r = min(rim, .3*min(t1-t0, c[i+1]-c[i]))
                I = mesh.inset(S, r)
                if len(I) != 4:
                    continue
                if sides:
                    I[:, 1] = S[:, 1]
                I = I+np.array([[R.uniform(0, 1.3)*r, 0 if sides else R.uniform(0, .9)*r] for _ in range(4)])*np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)])       # worn corners
                edge = lambda q, lo, hi: abs(q-lo) < 1e-6 or abs(q-hi) < 1e-6
                seam = [[edge(c[i], a, b), t0 == 0], [edge(c[i+1], a, b), t0 == 0], [edge(c[i+1], a, b), t1 == high], [edge(c[i], a, b), t1 == high]]       # where this face ends another begins: that edge lies true, so no crack opens
                E = S+over*np.sign(S-S.mean(0))*~np.array(seam)
                P = lambda q, z: O+q[:, :1]*U+q[:, 1:2]*V+np.asarray(z)[:, None]*N
                push = R.gauss(0, rough)
                push = 0 if sides else push
                F = P(I, push+np.array([0 if sides else R.gauss(0, rough*.45) for _ in range(4)]))
                B = P(E, [0. if any(q) else -sink for q in seam])
                g = R.uniform(.80, 1.10)*tone
                col = np.asarray(tint)*[1, R.uniform(.97, 1.), R.uniform(.91, 1.)]*g
                off = np.array([R.random(), R.random()])
                uv = lambda q: mesh.planar(q, mat, N)+off
                cf, cb = np.clip(col*shade(F), 0, 1), np.clip(col*shade(B)*dark, 0, 1)
                M.quad(mat, *F, uv(F), cf)
                fall = np.array([sink if not any(q) else 0. for q in seam])+push       # the sheet runs on down the edge, not straight through it
                out = np.sign(S-S.mean(0))*np.maximum(fall, 0)[:, None]
                uf, ub = uv(F), uv(B+out[:, :1]*U+out[:, 1:]*V)
                for j in (1, 3) if sides else range(4):       # sides: a course on its own needs a rim only between its stones
                    z = (j+1) % 4
                    M.quad(mat, B[j], B[z], F[z], F[j], [ub[j], ub[z], uf[z], uf[j]], np.array([cb[j], cb[z], cf[z], cf[j]]))
                laid += 1
    return laid


def plain(M, O, U, V, wide, high, col=.3, mat=DEEP, shade=wash):
    """One flat face where nobody looks twice."""
    O, U, V = np.asarray(O, float), unit(U), unit(V)
    Q = np.array([O, O+U*wide, O+U*wide+V*high, O+V*high])
    M.quad(mat, *Q, None, np.clip(shade(Q)*col, 0, 1))

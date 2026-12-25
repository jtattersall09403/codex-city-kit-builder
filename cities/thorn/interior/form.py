"""Form: the edges light catches. Boxes with eased edges, hewn beams, cut arch stones, moulded cornices, worn steps.

Every eased edge carries the normals of the two faces it joins, so a few triangles read as a round arris. Sizes are
metres. These stand in for the plain shapes of kits/core/lite wherever a room is built.
"""
import math
import numpy as np
from lite.mesh import TILE, Mesh, inset, cross, normal
from palette import TRIM

T = lambda k: TRIM[k][:2]
AX = np.eye(3)


def faces(P, n):
    """Does the quad's first corner turn towards n?"""
    (a, b, c), (d, e, f), (g, h, i) = P[0], P[1], P[2]; d, e, f, g, h, i = d-a, e-b, f-c, g-a, h-b, i-c; return (e*i-f*h)*n[0]+(f*g-d*i)*n[1]+(d*h-e*g)*n[2] >= 0


def arch(s, h, w, t, rise, n=7):
    """A wide pointed arch, drawn as masons set one out from four centres: round shoulders, a low point. Same order as parts.outline."""
    a = np.linspace(0, math.pi/2, n+1); x = np.cos(a); y = .84*np.sin(a)**.9+.16*(1-x); y = y/y[-1]; k = h+t-rise; side = [(s+w/2*p, k+rise*q) for p, q in zip(x, y)]
    return np.array([(s-w/2, h), (s+w/2, h)]+side+[(2*s-p, q) for p, q in side[-2::-1]])


def turned(P, at, yaw):
    if not yaw: return np.asarray(P, float)+at
    c, s = math.cos(yaw), math.sin(yaw); P = np.asarray(P, float); return P@np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])+at


def cbox(m, mat, x0, x1, y0, y1, z0, z1, col=1., skip='', strip=None, turn=False, c=None, at=(0, 0, 0), yaw=0., uvf=None):
    """A box by its extents with eased edges. skip: faces nobody sees (s y0, n y1, w x0, e x1, b, t); edges beside them stay square."""
    lo, hi = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float); d = hi-lo; c = min(.022, .16*d.min()) if c is None else c; k = TILE[mat]; o = (x0*.31+z0*.17) % 1; long = int(np.argmax(d)); wood = mat in ('beam', 'boards', 'deck')
    F = {n: (a, s) for n, a, s in (('s', 1, -1), ('n', 1, 1), ('w', 0, -1), ('e', 0, 1), ('b', 2, -1), ('t', 2, 1)) if n not in skip}; kept = {v for v in F.values()}; v = T(strip) if strip else T('plain') if mat == 'trim' else None
    def uv(p, a):
        if uvf is not None: return uvf(np.asarray(p), a, lo, d)
        p = np.asarray(p); h = p[:, 1] if a == 0 else p[:, 0]; g = p[:, 2] if a != 2 else p[:, 1]
        if v is not None:
            t = (g-lo[2 if a != 2 else 1])/max(d[2 if a != 2 else 1], 1e-6); w = v[1]-v[0] if a != 2 else min(v[1]-v[0], d[1]/k); return np.column_stack((h/k+o, v[0]+t*w))
        U = np.column_stack((h/k+o, g/k+o))
        if wood and (turn or (long == 2 if a != 2 else long == 1)) == (mat == 'beam'): U = U[:, ::-1]
        return U
    lim = lambda a: (lo[a]+(c if (a, -1) in kept else 0), hi[a]-(c if (a, 1) in kept else 0)); face = lambda a, s: hi[a] if s > 0 else lo[a]
    def put(P, N, a, shade=1.):
        P, N = np.array(P), np.array(N); U = uv(P, a); 
        if not faces(P, N.sum(0)): P, N, U = P[::-1], N[::-1], U[::-1]
        P = turned(P, at, yaw); N = turned(N, 0, yaw)
        if len(P) == 4: m.quad(mat, *P, U, np.asarray(col)*shade, N)
        else: m.tris(mat, P, U, np.asarray(col)*shade, N)
    def pt(**q): return np.array([q['a0'], q['a1'], q['a2']])
    for a, s in kept:
        b, e = [i for i in range(3) if i != a]; B, E = lim(b), lim(e); P = []
        for x, y in ((B[0], E[0]), (B[1], E[0]), (B[1], E[1]), (B[0], E[1])): p = np.zeros(3); p[a], p[b], p[e] = face(a, s), x, y; P.append(p)
        put(P, [AX[a]*s]*4, a)
    L = sorted(kept)
    for i, (a, s) in enumerate(L):
        for b, r in L[i+1:]:
            if b == a: continue
            e = 3-a-b; P = []; N = []
            for x, on in ((lim(e)[0], 0), (lim(e)[1], 0), (lim(e)[1], 1), (lim(e)[0], 1)):
                p = np.zeros(3); p[e] = x; p[a] = face(a, s)-(s*c if on else 0); p[b] = face(b, r)-(0 if on else r*c); P.append(p); N.append(AX[b]*r if on else AX[a]*s)
            put(P, N, a if a != 2 else b)
    for s in (-1, 1):
        for r in (-1, 1):
            for q in (-1, 1):
                if {(0, s), (1, r), (2, q)} <= kept:
                    X, Y, Z = face(0, s), face(1, r), face(2, q); put([[X, Y-r*c, Z-q*c], [X-s*c, Y, Z-q*c], [X-s*c, Y-r*c, Z]], [AX[0]*s, AX[1]*r, AX[2]*q], 1)


def sweep(m, mat, P, S, O, off, V, N2, col, run):
    """Strips along a line. off: section points (side, out); V: v of each; N2: (side, out) normal of each strip end."""
    n = len(P)
    for (i, j, ni, nj, sh) in off:
        for k in range(n-1):
            A = lambda q, z: P[z]+S[z]*V[q][0]+O[z]*V[q][1]; Q = [A(i, k), A(j, k), A(j, k+1), A(i, k+1)]; W = lambda q, z: S[z]*q[0]+O[z]*q[1]; N = [W(ni, k), W(nj, k), W(nj, k+1), W(ni, k+1)]
            U = [(run[k], V[i][2]), (run[k], V[j][2]), (run[k+1], V[j][2]), (run[k+1], V[i][2])]; C = np.array([col[k], col[k], col[k+1], col[k+1]])*sh; C = np.repeat(C[:, None], 3, 1) if C.ndim == 1 else C
            if not faces(Q, sum(N)): Q, N, U, C = Q[::-1], N[::-1], U[::-1], C[::-1]
            m.quad(mat, *Q, U, C, N)


def path(m, mat, P, w, d, strip=None, col=1., up=None, sides=True, normal=None, c=None):
    """A bar of width w and depth d swept along points, its two outer edges eased. normal: which way its front looks."""
    P = np.asarray(P, float); n = len(P); Tn = np.gradient(P, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]; k = TILE.get(mat, 1.); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/k
    N = np.asarray(normal if normal is not None else (0, 0, -1.), float); N = np.broadcast_to(N, P.shape); S = np.cross(Tn, N); S /= np.maximum(np.linalg.norm(S, axis=1), 1e-9)[:, None]; F = np.cross(S, Tn); C = np.broadcast_to(np.asarray(col, float), n); c = min(.03, .2*min(w, d)) if c is None else c
    v0, v1 = strip or (0., (w+2*d)/k); full = w if strip else w+2*d; o = 0 if strip else d; f = lambda x: v0+(v1-v0)*np.clip(x/full, 0, 1); q = min(d, .3*w) if strip else d
    V = [(-w/2, 0, f(o-q if not strip else q)), (-w/2, d-c, f(o)), (-w/2+c, d, f(o+c)), (w/2-c, d, f(o+w-c)), (w/2, d-c, f(o+w)), (w/2, 0, f(o+w+q if not strip else w-q))]; l, r, z = (-1, 0), (1, 0), (0, 1)
    sweep(m, mat, P, S, F, ([(0, 1, l, l, .78)] if sides else [])+[(1, 2, l, z, .95), (2, 3, z, z, 1.), (3, 4, z, r, .95)]+([(4, 5, r, r, .78)] if sides else []), V, None, C, run)


def bar(m, mat, a, b, w, h, col=1.):
    """A hewn beam hung below the line a-b: its faces wander by a few millimetres, its lower edges are eased."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b-a); n = max(2, round(L/1.1)); G = np.random.default_rng(abs(int((a[0]*37+a[1]*61+b[0]*13)*100)) % 2**31); t = np.linspace(0, 1, n+1); P = a+(b-a)*t[:, None]; u = (b-a)/L; S = np.cross(u, (0, 0, 1.)); S /= np.linalg.norm(S)
    P = P+S*(G.normal(0, .007, n+1)*np.r_[0, np.ones(n-1), 0])[:, None]+np.array([0, 0, 1.])*(np.abs(G.normal(0, .007, n+1))*np.r_[0, np.ones(n-1), 0])[:, None]; path(m, mat, P, w, h, None, col, normal=(0, 0, -1.), c=min(.035, .2*w))


def stones(m, f, o, w, out, skipbase=True, col=1., size=.29, seed=1, alternate=.10):
    """An opening's surround of separate cut stones on the voussoir strip: eased, no two the same, a real joint between."""
    pts = np.roll(o, -1, 0) if skipbase else np.vstack((o, o[:1])); keep = np.r_[True, np.hypot(*np.diff(pts, axis=0).T) > 1e-4]; pts = pts[keep]; d = np.diff(pts, axis=0); L = np.hypot(*d.T); u = d/L[:, None]; nrm = np.column_stack((u[:, 1], -u[:, 0])); run = np.r_[0, np.cumsum(L)]; m_ = len(pts)
    N = np.zeros((m_, 2)); sharp = np.zeros(m_, bool)
    for i in range(m_):
        a, b = (nrm[i-1] if i else (nrm[-1] if not skipbase else nrm[0])), (nrm[i] if i < m_-1 else (nrm[0] if not skipbase else nrm[-1])); N[i] = (a+b)/max(1+a@b, 1.15); sharp[i] = a@b < .92 or i in (0, m_-1)
    at = lambda s: np.array([np.interp(s, run, pts[:, 0]), np.interp(s, run, pts[:, 1])]); nat = lambda s: np.array([np.interp(s, run, N[:, 0]), np.interp(s, run, N[:, 1])]); G = np.random.default_rng(seed); cut = np.flatnonzero(sharp); peak = [run[i] for i in cut[1:-1] if skipbase and pts[i, 1] > pts[:, 1].max()-1e-3 and -.95 < nrm[i-1]@nrm[i] < .92]          # a pointed head is closed by one stone, never by two that meet in a slit
    cut = [c for c in cut if run[c] not in peak]; v0, v1 = T('voussoir'); v_ = v0+(v1-v0)*.06, v1-(v1-v0)*.06; x = 0
    for a, b in zip(run[cut], run[cut][1:]):
        n = max(1, round((b-a)/size)); n += (n % 2 == 0) and any(a < p < b for p in peak); e = np.linspace(a, b, n+1); e[1:-1] += G.uniform(-.1, .1, n-1)*(b-a)/n
        for p in peak:
            if a < p < b and n > 2: k = n//2; g_ = min(p-e[k-1], e[k+2]-p, size)*.55; e[k], e[k+1] = p-g_, p+g_
        for i in range(n):
            s0, s1 = e[i]+.0025, e[i+1]-.0025; al = alternate if b-a > .9 or skipbase is False else alternate*.4; W = w*(1+al*((x % 2)*2-1)+G.uniform(-.03, .03)); p = out+G.uniform(-.006, .006); c = min(.014, p*.45); tone = col*G.uniform(.86, 1.); j = int(G.integers(13)); U = lambda t: (j+.17+.66*t)*4/13/4; x += 1
            tall = min(v_[1]-v_[0], W*.66*4/13/max(s1-s0, .05)/4); v0 = v_[0]+G.uniform(0, 1)*(v_[1]-v_[0]-tall); v1 = v0+tall          # the stone's grain at one size both ways: drawn out along one it looks like wood
            mid = next((p for p in peak if s0 < p < s1), (s0+s1)/2); S = [s0, s1] if mid not in peak and abs(nat(s0)@nat(s1)/np.linalg.norm(nat(s0))/np.linalg.norm(nat(s1))) > .995 else [s0, mid, s1]; q = lambda s, r: at(s)+nat(s)*r; t = [(s-s0)/(s1-s0) for s in S]; M = lambda s, r, h: f.at(*q(s, r), h)
            up = f.at(0, 0, 1)-f.at(0, 0, 0); side = lambda s, r: (lambda g: f.at(*(g), 0)-f.at(0, 0, 0))(nat(s)/np.linalg.norm(nat(s))*r)
            C = lambda k: np.full((4, 3), k*tone)
            def quad(Q, NN, UV, k):
                if not faces(Q, sum(NN)): Q, NN, UV = Q[::-1], NN[::-1], UV[::-1]
                m.quad('trim', *Q, UV, C(k), NN)
            for k, (g, h) in enumerate(zip(S, S[1:])):
                ga, hb = g+(c if k == 0 else 0), h-(c if k == len(S)-2 else 0); y0, y1 = U(t[k]), U(t[k+1])
                quad([M(ga, c, p), M(hb, c, p), M(hb, W-c, p), M(ga, W-c, p)], [up]*4, [(y0, v0), (y1, v0), (y1, v1), (y0, v1)], 1.)
                quad([M(ga, c, p), M(hb, c, p), M(h, 0, p-c), M(g, 0, p-c)], [up, up, side(h, -1), side(g, -1)], [(y0, v0), (y1, v0), (y1, v0-.001), (y0, v0-.001)], .95)
                quad([M(ga, W-c, p), M(hb, W-c, p), M(h, W, p-c), M(g, W, p-c)], [up, up, side(h, 1), side(g, 1)], [(y0, v1), (y1, v1), (y1, v1+.001), (y0, v1+.001)], .95)
                quad([M(g, 0, p-c), M(h, 0, p-c), M(h, 0, 0), M(g, 0, 0)], [side(g, -1), side(h, -1)]*1+[side(h, -1), side(g, -1)], [(y0, v0), (y1, v0), (y1, v0+.012), (y0, v0+.012)], .72)
                quad([M(g, W, p-c), M(h, W, p-c), M(h, W, 0), M(g, W, 0)], [side(g, 1), side(h, 1), side(h, 1), side(g, 1)], [(y0, v1), (y1, v1), (y1, v1-.012), (y0, v1-.012)], .72)
            for g, sg, y in ((S[0], 1, U(0)), (S[-1], -1, U(1))):
                h = g+sg*c; along = (at(g-sg*.004)-at(g+sg*.004)); along = f.at(*(along/max(np.linalg.norm(along), 1e-9)), 0)-f.at(0, 0, 0)
                if np.linalg.norm(along) < .5: along = -sg*(f.at(*(at(S[-1])-at(S[0])), 0)-f.at(0, 0, 0)); along /= np.linalg.norm(along)
                quad([M(h, c, p), M(h, W-c, p), M(g, W, p-c), M(g, 0, p-c)], [up, up, along, along], [(y, v0), (y, v1), (y, v1), (y, v0)], .9); quad([M(g, 0, p-c), M(g, W, p-c), M(g, W, 0), M(g, 0, 0)], [along]*4, [(y, v0), (y, v1), (y, v1), (y, v0)], .66)


PROFILE = dict(mould=((0, 0.), (0, .012), (.16, .020), (.24, .046), (.42, .054), (.58, .070), (.74, .098), (.82, .118), (1., .122), (1., 0.)), flat=((0, 0.), (0, .008), (.05, .032), (.88, .034), (.93, .060), (1., .062), (1., 0.)))


def cornice(m, room, z0, z1, strip, col, kind='flat', holes=None):
    """A moulded band round the whole room, mitred at every corner. col(wall, metres along) shades it; holes(wall) gives the stretches an arch takes out of it."""
    ring = np.asarray(room.ring); n = len(ring); pr = PROFILE[kind]; v0, v1 = T(strip); R = [np.asarray(inset(ring, [o]*n)) for _, o in pr]; Z = [z0+(z1-z0)*a for a, _ in pr]; u = 0.
    for i in range(n):
        j = (i+1) % n; L = np.hypot(*(ring[j]-ring[i])); w = np.array([-(ring[j]-ring[i])[1], (ring[j]-ring[i])[0]])/max(L, 1e-9)
        if L < .02: continue
        cuts = [0., 1.] if L < 1.2 else [0., .4/L, 1-.4/L, 1.]; gone = [(a/L, b/L) for a, b in (holes(i) if holes else [])]; cuts = sorted({*cuts, *(min(1., max(0., x)) for g in gone for x in g)})
        e = (ring[j]-ring[i])/L
        for g0, g1 in gone:          # the cut ends, seen from inside the arch
            for x, d in ((g0, 1), (g1, -1)):
                if not .001 < x < .999: continue
                Q = [[*(R[b][i]+(R[b][j]-R[b][i])*x), Z[b]] for b in range(len(pr))]; at = ring[i]+(ring[j]-ring[i])*x; Q = [[*at, z0], *Q, [*at, z1]]; Q = [p for k, p in enumerate(Q) if math.dist(p, Q[k-1]) > 1e-4]; nn = np.array([*(e*d), 0.])
                if normal(np.array(Q)) @ nn < 0: Q = Q[::-1]
                m.poly('trim', Q, [((p[2]-z0)/4+u/4, v0+(v1-v0)*.5) for p in Q], .85)
        for a in range(len(pr)-1):
            sl = np.array([Z[a+1]-Z[a], pr[a+1][1]-pr[a][1]]); nn = np.array([*(w*sl[0]), -sl[1]]); nn /= np.linalg.norm(nn)   # up and out
            for s0, s1 in zip(cuts, cuts[1:]):
                if s1-s0 < 1e-6 or any(x < (s0+s1)/2 < y for x, y in gone): continue
                P = [[*(R[b][i]+(R[b][j]-R[b][i])*s), Z[b]] for s, b in ((s0, a), (s1, a), (s1, a+1), (s0, a+1))]; U = [((u+s*L)/4, v0+(v1-v0)*pr[b][0]) for s, b in ((s0, a), (s1, a), (s1, a+1), (s0, a+1))]; C = np.array([col(i, s*L)*(.80+.2*pr[b][0]) for s, b in ((s0, a), (s1, a), (s1, a+1), (s0, a+1))]); P = np.array(P)
                if not faces(P, nn): P, U, C = P[::-1], U[::-1], C[::-1]
                m.quad('trim', *P, U, np.repeat(np.clip(C, 0, 1)[:, None], 3, 1))
        u += L


def tread(m, mat, a, b, back, z, tone=1., worn=.011):
    """One step worn in the middle, its nose standing out and rounded. a-b its front edge, back: from front to back."""
    a, b, back = (np.asarray(x, float) for x in (a, b, back)); L = np.hypot(*(b-a)); g = np.hypot(*back); w = back/g; t = np.linspace(0, 1, 8); dip = worn*np.exp(-((t-.5)/.24)**2); k = TILE[mat]; rows = ((-.018, -.050, 0.), (-.026, -.030, .3), (-.020, -.008, .9), (0., 0., 1.), (g*.5, 0., .45), (g, 0., 0.))
    P = np.array([[[*(a+(b-a)*x+w*o), z+h-q*d] for x, d in zip(t, dip)] for o, h, q in rows]); deep = np.array([0, .02, .045, .07, .07+g*.5, .07+g]); U = np.array([[(x*L/k+z*.37, s/k+z*.61) for x in t] for s in deep]); U = U[..., ::-1] if mat in ('boards', 'deck') else U
    C = np.array([.62, .85, 1., 1., .96, .80])[:, None]*np.ones(8)[None]; C = (C[..., None]*np.asarray(tone)*np.ones(3)).reshape(-1, 3); up = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0])@np.array([-w[0], -w[1], 1.]) < 0; m.grid(mat, P, U, np.clip(C, 0, 1), True, up)

"""The keepers' timber, reed and rope: the shared joints (lite/craft.py) on the fort's own sheets, spar and reed.

The grain runs along every piece, a cut end shows its rings, a deck is split boards pegged to bearers, and a reed roof is laid in courses of
sheaves, each lapping the one under it with a ragged lip, as Gideon's thatchers lay theirs. The ways are shared; the sections, the cord, the
hoops and the roll at the ridge are this fort's."""
import math
import numpy as np
from kit import *
from lite import craft
from lite.mesh import inset
from lite.parts import planes, reach
from sheets import wood as _w, fibre as _f

SPAR = TIMBER = craft.Stock('spar', _w.rows(), 2.); _r = _f.rows(); _t = _r['thatch']; _r = {**_r, 'thatch': (_t[0], _t[0]+(_t[1]-_t[0])*.585), 'fringe': (_t[0]+(_t[1]-_t[0])*.602, _t[1])}; REED = craft.Stock('reed', _r, 2., 'fibre'); ROPE = REED
BOARDS = ('board0', 'board1', 'board2', 'board3')


def _rng(*p): return np.random.default_rng([int(abs(v)*53) % 65521 for v in np.ravel(p)])


def twoface(m, q, uv, col=1., back=.75, N=None):
    """A sheet seen from both sides. Both faces part along the same diagonal, so that each lies exactly behind the other."""
    c = np.broadcast_to(np.array([np.broadcast_to(v, 3) for v in col]) if np.ndim(col) or isinstance(col, list) else float(col), (4, 3)); i = [2, 1, 0, 3]; m.quad('reed', *q, uv, c, None if N is None else [N]*4); m.quad('reed', *[q[k] for k in i], [uv[k] for k in i], c[i]*back, None if N is None else [-np.asarray(N)]*4)


def beam(m, a, b, w, h=None, col=1., ends=True, taper=1., arris=0, row=None):
    """A squared timber with its grain along it and its rings at the ends."""
    r = _rng(a, b); craft.member(m, a, b, w, h or w, SPAR, row or ('beam0', 'beam1')[int(r.integers(2))], arris=arris, col=col*r.uniform(.9, 1.06), seed=int(r.integers(999)), taper=taper, ends=(ends, ends))


def trunk(m, a, b, r0, r1=None, col=1., n=5, cap=True, bend=0., steps=1, tide=None):
    """A river pole from a to b: grain along it, a strip of the sheet to each side, thinner at its head, cut ends with rings. tide: height the water stands at; it is dark and green below."""
    a, b = np.asarray(a, float), np.asarray(b, float); g = _rng(a, b); r1 = r0*.86 if r1 is None else r1; f, x, y = craft.frame(a, b); L = np.linalg.norm(b-a); ts = {0., 1.}
    if steps > 1: ts |= set(np.linspace(0, 1, steps+1))
    if tide is not None and abs(b[2]-a[2]) > .5: ts |= {t for t in ((tide-.1-a[2])/(b[2]-a[2]), (tide+.75-a[2])/(b[2]-a[2])) if .02 < t < .98}
    T = np.array(sorted(ts)); A = g.uniform(0, 1)+np.linspace(0, math.tau, n+1); sway = np.array([1., 0, 0]) if abs(f[0]) < .9 else np.array([0, 1., 0]); C0 = a+(b-a)*T[:, None]+sway*(bend*np.sin(math.pi*T))[:, None]; R = r0+(r1-r0)*T; N = np.stack([x*math.cos(t)+y*math.sin(t) for t in A]); u0 = g.uniform(0, 1); v = [SPAR.v(k, s) for k in ('beam0', 'beam1') for s in (0., .5, 1.)]; strips = [(v[0], v[1]), (v[1], v[2]), (v[3], v[4]), (v[4], v[5])]
    shade_ = lambda z: np.ones(3) if tide is None else np.array([1., 1., 1.])-np.clip(1-(z-tide)/.75, 0, 1)*np.array([.58, .48, .66]); c = col*g.uniform(.9, 1.06)
    for i in range(n):
        va, vb = strips[(i+int(u0*7)) % 4]
        for j in range(len(T)-1): P = [C0[j]+N[i]*R[j], C0[j]+N[i+1]*R[j], C0[j+1]+N[i+1]*R[j+1], C0[j+1]+N[i]*R[j+1]]; ua, ub = u0+T[j]*L/2, u0+T[j+1]*L/2; k0, k1 = c*shade_(C0[j][2]), c*shade_(C0[j+1][2]); craft._quad(m, 'spar', P, [(ua, va), (ua, vb), (ub, vb), (ub, va)], [k0, k0, k1, k1], [N[i], N[i+1], N[i+1], N[i]])
    if cap:
        va, vb = SPAR.v('end', .04), SPAR.v('end', .96); s = abs(va-vb); o = math.floor(u0*8)*s*1.087
        for C_, r_, q in ((C0[-1], R[-1], f), (C0[0], R[0], -f)):
            if C_[2] < -1 or (abs(f[2]) > .9 and q[2] < 0): continue
            P = [C_+N[i]*r_ for i in range(n)]; uv = [(o+s/2+s*.48*math.cos(t), (va+vb)/2+s*.48*math.sin(t)) for t in A[:n]]
            for i in range(1, n-1): t = [P[0], P[i], P[i+1]]; w = [uv[0], uv[i], uv[i+1]]; ok = np.cross(t[1]-t[0], t[2]-t[0])@q > 0; m.tris('spar', t if ok else t[::-1], w if ok else w[::-1], c*.95)


def bind(m, at, axis, w, n=4, r=.018, h=None, up=(0, 0, 1), close=False):
    """Turns of cord round a joint. close: each turn modelled, for one at the eye; else a sleeve of the drawn cord, 10 triangles."""
    if close: craft.turns(m, at, axis, w, h or w, n, r, ROPE, up=up); return
    at = np.asarray(at, float); f, x, y = craft.frame(at, at+np.asarray(axis, float), up); L = max(.06, 2.1*r*n); va, vb = REED.v('rope', .04), REED.v('rope', .96); k = 5; A = np.linspace(0, math.tau, k+1)+math.pi/5; a, b = w*.60, (h or w)*.60
    for i in range(k):
        N0, N1 = (x*math.cos(t)+y*math.sin(t) for t in (A[i], A[i+1])); P = [at+f*L*t+x*math.cos(q)*a+y*math.sin(q)*b for t, q in ((-.5, A[i]), (-.5, A[i+1]), (.5, A[i+1]), (.5, A[i]))]; u = i*w*.5; craft._quad(m, 'reed', P, [(u, va), (u+w*.5, va), (u+w*.5, vb), (u, vb)], .84, [N0, N1, N1, N0])


def boards(m, P, u, v, L, W, z, w=.24, thick=.06, col=.9, seed=0, gap=.014, over=.07, under=True, pegs=True, u3=None):
    """Split boards laid side by side across W, each L long along u: no two of one width, tone or length; the odd one new. P: the corner; u, v: flat directions."""
    g = np.random.default_rng(seed); n = max(1, round(W/w)); c = g.uniform(.74, 1.26, n); c = np.r_[0, np.cumsum(c)]/c.sum()*W; u = np.array([*u, 0.])[:3] if u3 is None else np.asarray(u3, float); v = np.array([*v, 0.])[:3]; P = np.array([*np.asarray(P, float)[:2], z])
    for i in range(n):
        wd = c[i+1]-c[i]-gap; o = P+v*(c[i]+c[i+1])/2-[0, 0, thick/2]+[0, 0, g.uniform(-.008, .008)]; a, b = o-u*g.uniform(0, over), o+u*(L+g.uniform(0, over)); t = col*g.uniform(.70, 1.02) if g.random() > .08 else col*1.28; row = BOARDS[int(g.integers(4))]; f, r, q = craft.frame(a, b); u0 = g.uniform(0, 1); va, vb = SPAR.v(row, .06), SPAR.v(row, .94); W2, H2 = wd/2, thick/2; LL = np.linalg.norm(b-a)
        craft._quad(m, 'spar', [a-r*W2+q*H2, b-r*W2+q*H2, b+r*W2+q*H2, a+r*W2+q*H2], [(u0, va), (u0+LL/2, va), (u0+LL/2, vb), (u0, vb)], t, [q]*4)
        e0, e1 = SPAR.v('edge', .1), SPAR.v('edge', .9)
        for s in (-1, 1): craft._quad(m, 'spar', [a+r*s*W2-q*H2, b+r*s*W2-q*H2, b+r*s*W2+q*H2, a+r*s*W2+q*H2], [(u0, e0), (u0+LL/2, e0), (u0+LL/2, e1), (u0, e1)], t*.6, [r*s]*4)
        for p, s in ((a, -1), (b, 1)): craft._quad(m, 'spar', [p-r*W2-q*H2, p+r*W2-q*H2, p+r*W2+q*H2, p-r*W2+q*H2], [(u0, SPAR.v('end', .3)), (u0+wd/2, SPAR.v('end', .3)), (u0+wd/2, SPAR.v('end', .7)), (u0, SPAR.v('end', .7))], t*.95, [f*s]*4)
        if under: craft._quad(m, 'spar', [a-r*W2-q*H2, b-r*W2-q*H2, b+r*W2-q*H2, a+r*W2-q*H2], [(u0, va), (u0+LL/2, va), (u0+LL/2, vb), (u0, vb)], t*.42, [-q]*4)


def canes(m, a, b, z0, h0, h1=None, col=1., seed=0, both=True, ragged=.10, lean=0., ties=(.12, .55, .9)):
    """A wall of upright reed from a to b, sewn in panels a pace wide: each its own height, uneven along the top, held by withies on both faces."""
    a, b = np.array(a, float)[:2], np.array(b, float)[:2]; h1 = h0 if h1 is None else h1; L = np.hypot(*(b-a)); u = (b-a)/L; o = np.array([u[1], -u[0]]); n3 = np.array([*o, 0.]); g = np.random.default_rng([seed, int(L*100)]); N = max(1, round(L/.35)); z0 = np.broadcast_to(z0, 2); K = g.uniform(-ragged, ragged, N+1)
    P = lambda s, z, d=0.: np.array([*(a+u*s+o*(d+lean*max(0, z)/max(h0, h1))), z0[0]+(z0[1]-z0[0])*s/L+z]); H = lambda s: h0+(h1-h0)*s/L; va, vb = REED.v('reed', .03), REED.v('reed', .97)
    for i in range(N):
        s, e = L*i/N, L*(i+1)/N; ts, te = H(s)+K[i], H(e)+K[i]+g.uniform(-.04, .04); f = g.uniform(0, 1); c = col*g.uniform(.84, 1.12); d = np.full(3, c*.62), np.full(3, c)
        uv = [(f, va), (f, vb), (f+te/2, vb), (f+ts/2, va)]; m.quad('reed', P(s, -.02), P(e, -.02), P(e, te), P(s, ts), uv, [d[0], d[0], d[1], d[1]], [n3]*4)
        if both: m.quad('reed', P(e, te), P(e, -.02), P(s, -.02), P(s, ts), [uv[2], uv[1], uv[0], uv[3]], .74*c, [-n3]*4)
    for t in ties:
        for d in (.028, -.028) if both else (.028,): craft.rope(m, [P(-.02, H(0)*t, d), P(L/2, H(L/2)*t-.015, d*1.2), P(L+.02, H(L)*t, d)], .020, REED, 'bark', sides=3, col=.8, tail=False)


def matting(m, a, b, z0, h, col=1., both=True, lean=0., seed=0):
    """Mats sewn in widths of .44 one over the other, hung between two points."""
    a, b = np.array(a, float)[:2], np.array(b, float)[:2]; L = np.hypot(*(b-a)); u = (b-a)/L; o = np.array([u[1], -u[0]]); k = max(1, round(h/.44)); va, vb = REED.v('mat', .97), REED.v('mat', .03); z0 = np.broadcast_to(z0, 2); g = np.random.default_rng(seed)
    P = lambda s, t: np.array([*(a+u*s+o*lean*t), z0[0]+(z0[1]-z0[0])*s/L+h*t])
    for i in range(k):
        f = g.uniform(0, 1); c = col*g.uniform(.88, 1.08); q = [P(0, i/k), P(L, i/k), P(L, (i+1)/k), P(0, (i+1)/k)]; uv = [(f, va), (f+L/2, va), (f+L/2, vb), (f, vb)]; m.quad('reed', *q, uv, c)
        if both: m.quad('reed', *[q[k] for k in (2, 1, 0, 3)], [uv[k] for k in (2, 1, 0, 3)], .7*c)


def fringe(m, A, B, dn, L, N, col=1., g=None, lift=.012):
    """Loose ends over a lip: a strip from the edge A..B along dn, cut out of the reed's own fringe row. It looks along N."""
    g = g or _rng(A, B); A, B, N = np.asarray(A, float), np.asarray(B, float), craft.unit(N); dn = craft.unit(dn); u = .2*int(g.integers(5))+.004; W = np.linalg.norm(B-A); k = min(1., W/.40); t = g.uniform(0, 1-k); v0, v1 = REED.v('fringe', .02+.96*t), REED.v('fringe', .02+.96*(t+k)); b = -dn*L*.34; h = N*lift
    P = [A+b+h, B+b+h, B+dn*L*.66+h, A+dn*L*.66+h]; uv = [(u, v0), (u, v1), (u+.168, v1), (u+.168, v0)]; c = [np.full(3, col)]*2+[np.full(3, col*1.02)]*2
    if np.cross(P[1]-P[0], P[3]-P[0])@N < 0: P, uv, c = P[::-1], uv[::-1], c[::-1]
    m.quad('reed', *P, uv, c, [N]*4)


def thatched(m, poly, z, sec, over=.6, gables=(), course=.78, sheaf=.55, thick=.15, col=1., seed=0, lining=True, ridge=True, hips=True, gable_over=.45, fine=False):
    """A reed roof in courses. Each sheaf runs from its ragged lip up under the course above; the lip has its own cut face. sec(d): height at d in from the eave. fine: each sheaf rounded, for a roof at the eye. Returns the ridge's height."""
    g = np.random.default_rng(seed+5); p = np.asarray(poly, float); n = len(p); o = inset(p, [-(gable_over if i in gables else over) for i in range(n)]); R = reach(o, gables); run = np.linspace(0, R, 60); arc = np.r_[0, np.cumsum(np.hypot(np.diff(run), np.diff([sec(x) for x in run])))]; K = max(2, round(arc[-1]/course)); D = np.interp(np.linspace(0, arc[-1], K+1), arc, run); va, vb = REED.v('thatch', .02), REED.v('thatch', .98); up = lambda d: z+sec(min(max(d, 0), R))
    for i, q, d in planes(o, gables, (0., 1e3)):
        a, b = o[i], o[(i+1) % n]; e = (b-a)/np.hypot(*(b-a)); w = np.array([-e[1], e[0]]); S, dd = (q-a)@e, (q-a)@w
        def span(t):          # how far along the eave this face reaches at d = t
            x = []
            for j in range(len(q)):
                k = (j+1) % len(q); s0, d0, s1, d1 = S[j], dd[j], S[k], dd[k]
                if abs(d1-d0) < 1e-6:
                    if abs(d0-t) < 1e-3: x += [s0, s1]
                elif min(d0, d1)-1e-6 <= t <= max(d0, d1)+1e-6: x.append(s0+(s1-s0)*(t-d0)/(d1-d0))
            return (min(x), max(x)) if x else (0., 0.)
        for c in range(K):
            d0, d1 = D[c], D[c+1]; (l0, r0), (l1, r1) = span(d0+1e-4), span(min(d1, R-1e-3)); N = max(1, round((r0-l0)/sheaf)); tilt = np.array([*(-w), 0.]); sl = (sec(min(d1, R))-sec(d0))/max(d1-d0, .01); nn = np.array([-w[0]*sl, -w[1]*sl, 1.]); nn /= np.linalg.norm(nn); cut = np.linspace(0, 1, N+1); cut[1:-1] += g.uniform(-.18, .18, N-1)/N if N > 1 else 0; th = thick*(1.25 if c == 0 else 1.); drop = g.uniform(.0, .13, N+1)*(1.3 if c == 0 else 1.)
            low = lambda t, dr: np.array([*(a+e*(l0+(r0-l0)*t)+w*(d0-dr)), up(d0)-dr*sl*.6]); high = lambda t: np.array([*(a+e*(l1+(r1-l1)*t)+w*d1), up(d1)])
            for j in range(N):
                A, B = low(cut[j], drop[j]), low(cut[j+1], drop[j+1]+g.uniform(-.03, .03)); C, E = high(cut[j+1]), high(cut[j]); lift = nn*th; f = g.uniform(0, 1); t = col*g.uniform(.84, 1.10); La = np.linalg.norm(E-A)/2+.05; m1 = (A+B)/2+nn*(th+.035)-np.array([*w, 0.])*g.uniform(.0, .06); rn = [np.array([*(e*s*.35), 0.]) for s in (-1, 0, 1)]; hi = (C+E)/2+nn*.03; vm = (va+vb)/2
                k0, k1 = np.full(3, t), np.full(3, t*.60 if c < K-1 else t*.9)          # dark where the course above shades it
                N4 = [craft.unit(nn+rn[0]), craft.unit(nn+rn[2]), craft.unit(nn+rn[2]), craft.unit(nn+rn[0])]
                if not fine: craft._quad(m, 'reed', [A+lift, B+lift, C, E], [(f, va), (f, vb), (f+La, vb), (f+La, va)], [k0, k0, k1, k1], N4)
                for P, V, X in () if not fine else (([A+lift, m1, hi, E], (va, vm), (0, 1)), ([m1, B+lift, C, hi], (vm, vb), (1, 2))): N4 = [craft.unit(nn+rn[X[0]]), craft.unit(nn+rn[X[1]]), craft.unit(nn+rn[X[1]]), craft.unit(nn+rn[X[0]])]; craft._quad(m, 'reed', P, [(f, V[0]), (f, V[1]), (f+La, V[1]), (f+La, V[0])], [k0, k0, k1, k1], N4)
                lo = -nn*(.03 if c else .02); for_lip = [A+lo, B+lo, B+lift, m1, A+lift]; x = np.array([*(-w), -.25]); x /= np.linalg.norm(x)          # the cut ends
                if not fine: craft._quad(m, 'reed', [A+lo, B+lo, B+lift, A+lift], [(f, va), (f, vb), (f+.05, vb), (f+.05, va)], [np.full(3, t*.45)]*2+[np.full(3, t*.86)]*2, [x]*4)
                for P, uv in () if not fine else (([for_lip[0], (A+B)/2+lo, m1, for_lip[4]], (va, vm)), ([(A+B)/2+lo, for_lip[1], for_lip[2], m1], (vm, vb))): craft._quad(m, 'reed', P, [(f, uv[0]), (f, uv[1]), (f+.05, uv[1]), (f+.05, uv[0])], [np.full(3, t*.45)]*2+[np.full(3, t*.86)]*2, [x]*4)
                dn = craft.unit((A+B)/2-(C+E)/2); X = [A+lift, m1, B+lift] if fine or (r0-l0)/N > .5 else [A+lift, B+lift]
                for x0, x1 in zip(X, X[1:]): fringe(m, x0, x1, dn-np.array([0, 0, .16]), .36 if c else .44, nn, t*.97, g)
                if c == 0: fringe(m, A+lo+lift*.35, B+lo+lift*.35, dn-np.array([0, 0, .75]), .40, np.array([*(-w), .1]), t*.62, g)
        if lining:
            for c in range(K):          # what is seen from below: reed on its battens, dark
                (l0, r0), (l1, r1) = span(D[c]+1e-4), span(min(D[c+1], R-1e-3)); P = [np.array([*(a+e*s+w*d_), up(d_)-.05]) for s, d_ in ((l0, D[c]), (r0, D[c]), (r1, D[c+1]), (l1, D[c+1]))]; W = max(r0-l0, .1)/2; V = REED.v('reed', .03), REED.v('reed', .97); k = max(1, round((r0-l0)/2.2))
                for j in range(k): t0, t1 = j/k, (j+1)/k; Q = [P[1]+(P[0]-P[1])*t0, P[1]+(P[0]-P[1])*t1, P[2]+(P[3]-P[2])*t1, P[2]+(P[3]-P[2])*t0]; m.quad('reed', *Q, [(0, V[0]), (0, V[1]), (.4, V[1]), (.4, V[0])], .46*col)
    top = z+sec(R)
    if gables:          # the cut verge at each gable: thickness of the reed, dark in its heart
        for i in gables:
            a, b = o[i], o[(i+1) % n]; e = (b-a)/np.hypot(*(b-a)); w = np.array([-e[1], e[0]]); L = np.hypot(*(b-a)); half = np.r_[D[D <= L/2+.01], L/2] if D[-1] < L/2 else D
            for s0, s1 in zip(half, half[1:]):
                for sd in (0, 1): X = (lambda s: a+e*s) if sd == 0 else (lambda s: b-e*s); P = [[*X(s0), up(s0)-.06], [*X(s1), up(s1)-.06], [*X(s1), up(s1)+thick*1.05], [*X(s0), up(s0)+thick*1.2]]; craft._quad(m, 'reed', P, [(0, va), (0, vb), (.07, vb), (.07, va)], .62*col, [np.array([*(-w), 0.])]*4)
    if ridge:
        from lite.parts import ridges
        for a, b in ridges(p, gables, over, sec, z):
            a, b = np.array(a), np.array(b); flat = abs(a[2]-b[2]) < .3
            if math.dist(a, b) < .5: continue
            if flat: d = craft.unit(b-a); roll(m, a-d*(gable_over+.25 if gables else .3), b+d*(gable_over+.25 if gables else .3), .21, col, seed)
            elif hips and a[2] != b[2]:          # a pole down each hip, tied through the reed
                trunk(m, a+[0, 0, thick+.05], b+[0, 0, thick+.05], .055, .05, .9, 5); [bind(m, a+(b-a)*t+[0, 0, thick+.04], b-a, .15, 3, .018) for t in (.25, .62)]
    return top


def roll(m, a, b, r, col=1., seed=0):
    """The ridge: long reed rolled over a pole, bound every pace, its ends spread like a brush."""
    a, b = np.asarray(a, float), np.asarray(b, float); f, x, y = craft.frame(a, b); L = np.linalg.norm(b-a); g = np.random.default_rng(seed+9); n = 7; N = max(2, round(L/1.0)); T = np.linspace(0, 1, N*2+1); R = np.array([r*(1.0 if i % 2 else .84) for i in range(len(T))]); R[0] = R[-1] = r*.92; A = np.linspace(0, math.tau, n+1); c = [a+(b-a)*t+[0, 0, .10*(2*t-1)**4] for t in T]; va, vb = REED.v('thatch', .02), REED.v('thatch', .98)
    for i in range(len(T)-1):
        for j in range(n): N0, N1 = (x*math.cos(t)+y*math.sin(t) for t in (A[j], A[j+1])); v0, v1 = va+(vb-va)*(j % 3)/3, va+(vb-va)*(j % 3+1)/3; craft._quad(m, 'reed', [c[i]+N0*R[i], c[i+1]+N0*R[i+1], c[i+1]+N1*R[i+1], c[i]+N1*R[i]], [(T[i]*L/2, v0), (T[i+1]*L/2, v0), (T[i+1]*L/2, v1), (T[i]*L/2, v1)], col*(.95+.1*math.sin(A[j])), [N0, N0, N1, N1])
    for q, s, k in ((c[0], -1, 0), (c[-1], 1, -1)):
        P = [q+(x*math.cos(t)+y*math.sin(t))*R[k] for t in A[:n]]; h = q+f*s*r*.55
        for j in range(n): t = [h, P[j], P[(j+1) % n]]; ok = np.cross(t[1]-t[0], t[2]-t[0])@(f*s) > 0; uv = [(0, (va+vb)/2), (.06, va), (.06, vb)]; m.tris('reed', t if ok else t[::-1], uv if ok else uv[::-1], .5*col)
    for i in range(2, len(T)-1, 2): bind(m, c[i], f, 2*r*.80, 3, .02)


def mudded(m, P, uvw, col=1.):
    """Mud brick under its coat laid on a rectangle P (bottom left, bottom right, top right, top left), in lifts of .36 m."""
    P = [np.asarray(p, float) for p in P]; W = np.linalg.norm(P[1]-P[0]); H = (np.linalg.norm(P[3]-P[0])+np.linalg.norm(P[2]-P[1]))/2; k = max(1, round(H/.36)); va, vb = REED.v('cane', .97), REED.v('cane', .03); g = _rng(P[0])
    for i in range(k): t0, t1 = i/k, (i+1)/k; f = uvw+g.uniform(0, 1); m.quad('reed', P[0]+(P[3]-P[0])*t0, P[1]+(P[2]-P[1])*t0, P[1]+(P[2]-P[1])*t1, P[0]+(P[3]-P[0])*t1, [(f, va), (f+W/2, va), (f+W/2, vb), (f, vb)], col*g.uniform(.92, 1.05))

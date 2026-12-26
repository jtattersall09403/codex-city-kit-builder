"""What two centuries of keepers have put on the Legion's fort, in the marsh's own forms: the reed hive over the split tower, the covered way down the cliff, and the strangler that holds the wall up. From studies/afar.jpg."""
import math
import numpy as np
from kit import *
from masons import *
from carpentry import SPAR, REED, ROPE, trunk, bind, boards, twoface
from lite import craft
from lite.mesh import Mesh

TH = REED.v('thatch', .02), REED.v('thatch', .98)
def _q(m, mat, P, uv, col, N):
    if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])) @ np.sum(N, 0) < 0: P, uv, N = P[::-1], uv[::-1], N[::-1]; col = col[::-1] if isinstance(col, list) else col
    m.quad(mat, *P, uv, col, N)


from carpentry import BOARDS
V3 = lambda *p: np.array(p, float)


def tube(m, P, R, mat='reed', row='rope', n=6, col=1., sy=1., long=.5, vary=0., closed=False, gen=None):
    """A bent round thing along points: its strip of the sheet goes once round it. A row is narrow, so its fibres run along."""
    if np.ndim(col) == 1 and len(col) == 3 and len(P) != 3: col = np.tile(np.asarray(col, float), (len(P), 1))          # one colour, not one shade a point
    P = np.asarray(P, float); R = np.broadcast_to(np.asarray(R, float), len(P)); K = REED if mat == 'reed' else SPAR; T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; x = np.cross(T[0], (0, 0, 1.) if abs(T[0][2]) < .9 else (1., 0, 0)); x /= np.linalg.norm(x); X = []
    for t in T: x = x-t*(x@t); x /= np.linalg.norm(x); X.append(x)
    X = np.array(X); Y = np.cross(T, X); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; A = np.linspace(0, math.tau, n+1); lob = np.ones((len(P), n+1)) if gen is None else 1+vary*gen.uniform(-1, 1, (len(P), n+1)); lob[:, -1] = lob[:, 0]
    N = X[:, None]*np.cos(A)[None, :, None]+Y[:, None]*np.sin(A)[None, :, None]; Q = P[:, None]+N*(R[:, None]*lob)[..., None]; c = np.broadcast_to(np.asarray(col, float).reshape(-1, 1) if np.ndim(col) == 1 else np.asarray(col, float), (len(P), 3) if np.ndim(col) != 0 else ()) if np.ndim(col) else np.full((len(P), 3), float(col)); va, vb = K.v(row, .06), K.v(row, .94)
    for i in range(len(P)-1):
        for j in range(n):
            a, b = (va, vb) if j % 2 == 0 else (vb, va); _q(m, mat, [Q[i, j], Q[i, j+1], Q[i+1, j+1], Q[i+1, j]], [(s[i]*long, a), (s[i]*long, b), (s[i+1]*long, b), (s[i+1]*long, a)], [c[i], c[i], c[i+1], c[i+1]], [N[i, j], N[i, j+1], N[i+1, j+1], N[i+1, j]])
    return Q


# ---- the hive -------------------------------------------------------------------------------------------------------------------------------
HZ = Z+6.5; HC = np.array([X1-1.6, Y1-1.6]); DOOR_A, DOOR_W, LOFT = math.radians(-24), .74, HZ+1.0
_h = np.array([-.55, .6, 1.8, 3.2, 4.8, 6.4, 7.9, 9.2, 10.3, 11.2, 11.9]); _r = np.array([3.70, 3.86, 4.05, 4.12, 4.0, 3.62, 3.0, 2.22, 1.42, .72, .24])
def hr(h):
    from scipy.interpolate import PchipInterpolator
    return float(PchipInterpolator(_h, _r)(np.clip(h, _h[0], _h[-1])))
def ha(a, h, d=0.): r = (hr(h)+d)*(1+.018*math.sin(3*a+1.)+.012*math.sin(5*a)); lean = .035*max(h, 0); return V3(HC[0]+r*math.cos(a)+lean, HC[1]+r*math.sin(a)+lean*.4, HZ+h)


def hive(lofty=True):
    """A basket as tall as the tower under it: reed in thirteen courses over bent poles that spring from the broken stone, hooped with withies, a round door and a stage over the river stair."""
    m = Mesh(); g = np.random.default_rng(612); H = np.r_[-.55, np.cumsum(np.full(13, 1.))*(11.7+.55)/13-.55]; dz = LOFT-HZ
    WAYS = (math.pi-.104, -math.pi/2+.104); by = lambda a, d: abs((a-d+math.pi) % math.tau-math.pi)          # and where the wall walk goes through, west and south: each hoop stands on the middle of the tower's own door
    inside = lambda a, h0, h1: h0 < .3 and any(by(a, d)*hr((h0+h1)/2) < .70 for d in WAYS) or abs((a-DOOR_A+math.pi) % math.tau-math.pi)*hr((h0+h1)/2) < DOOR_W-.06 and h1 > dz+.05 and h0 < dz+1.86
    for c in range(13):
        h0, h1 = H[c], H[c+1]; n = max(7, round(math.tau*hr(h0)/.75)); off = g.uniform(0, 1); A = (np.arange(n+1)+off+np.r_[g.uniform(-.17, .17, n), 0])*math.tau/n; A[-1] = A[0]+math.tau
        if c < 2:          # the skirt is cut to the hoops: its sheaves end at each leg, and a short one goes over the head
            E_ = [A[0]+(d+s*.72/hr(.3)-A[0]) % math.tau for d in WAYS for s in (-1, 1)]; A = np.array(sorted([a for a in A if all(abs(a-e) > .06 for e in E_) and not any(by(a, d)*hr(.3) < .72 for d in WAYS)]+E_)); n = len(A)-1
        th = .20 if c else .26; dr = g.uniform(0, .17, n+1); dr[-1] = dr[0]; slope = (hr(h1)-hr(h0))/(h1-h0)
        for i in range(n):
            a0, a1 = A[i], A[i+1]; am = (a0+a1)/2
            if inside(am, h0, h1): continue
            h0 = 1.0 if c == 1 and any(by(am, d)*hr(.3) < .70 for d in WAYS) else H[c]
            k = g.uniform(.80, 1.12); o = [V3(math.cos(a), math.sin(a), -slope*.8) for a in (a0, am, a1)]; o = [v/np.linalg.norm(v) for v in o]; lo = [ha(a0, h0-dr[i], th), ha(am, h0-(dr[i]+dr[i+1])/2-g.uniform(0, .07), th+.055), ha(a1, h0-dr[i+1], th)]; hi = [ha(a, h1+.05, .045) for a in (a0, am, a1)]; f = g.uniform(0, 1); La = np.linalg.norm(hi[0]-lo[0])/2; vm = (TH[0]+TH[1])/2; c0, c1 = np.full(3, k), np.full(3, k*.58)
            green = np.array([.92, 1.02, .78]) if g.random() < .16+.02*c else 1.; c0 = c0*green
            for j, (va, vb) in enumerate(((TH[0], vm), (vm, TH[1]))): _q(m, 'reed', [lo[j], lo[j+1], hi[j+1], hi[j]], [(f, va), (f, vb), (f+La, vb), (f+La, va)], [c0, c0, c1, c1], [o[j]*1.+V3(-math.sin(am), math.cos(am), 0)*(-.3 if j == 0 else 0), o[j+1]+V3(-math.sin(am), math.cos(am), 0)*(.3 if j == 1 else 0), o[j+1], o[j]])
            u = [ha(a, h0-.02, -.02) for a in (a0, am, a1)]; dn = V3(math.cos(am)*.6, math.sin(am)*.6, -.8)
            for j, (va, vb) in enumerate(((TH[0], vm), (vm, TH[1]))): _q(m, 'reed', [u[j], u[j+1], lo[j+1], lo[j]], [(f, va), (f, vb), (f+.06, vb), (f+.06, va)], [np.full(3, k*.30)]*2+[c0*.8]*2, [dn]*4)
    # withies round every other course, tied where they pass a pole
    ribs = np.arange(9)*math.tau/9+.18
    for c, h in enumerate((.95, 2.7, 4.6, 6.5, 8.4, 10.2)):
        A = np.linspace(0, math.tau, 16 if h < 7 else 13); near = [abs((a-DOOR_A+math.pi) % math.tau-math.pi)*hr(h) < DOOR_W+.1 and dz < h < dz+1.9 for a in A]; P = [ha(a, h+.05*math.sin(4*a+c), .20) for a in A]; run = []
        if any(near): i = [k for k in range(len(A)) if near[k]]; P = P[max(i):-1]+P[:min(i)+1]
        tube(m, P, .062 if c % 2 else .05, row='rope' if c % 2 else 'bark', n=4, col=.95)
    # the poles: sprung from the broken stone outside, bent over the reed, tied together above it like a brush
    for i, a in enumerate(ribs):
        if abs((a-DOOR_A+math.pi) % math.tau-math.pi) < .30: a += .36 if (a-DOOR_A) > 0 else -.36
        if by(a, WAYS[0])*hr(0) < 1.2: a -= .20          # and clear of the wall walk's way in from the west
        Hh = [-1.75, -.7, .6, 2.6, 4.8, 7., 9., 10.8, 11.9]; P = [ha(a, max(h, -.55), .28)+V3(0, 0, min(h+.55, 0)) for h in Hh]; P[0] = P[0]-V3(math.cos(a), math.sin(a), 0)*.05; tip = ha(a+math.pi, 11.9, .10+.05*(i % 3))+V3(-math.cos(a)*.34, -math.sin(a)*.34, .95+.35*((i*5) % 4)/3); P.append(tip); tube(m, P, np.r_[np.linspace(.105, .055, len(P)-1), .022], 'spar', 'beam0' if i % 2 else 'beam1', 5, .95)
        for h in (.95, 4.2)+((7.5,) if i % 2 else ()): bind(m, ha(a, h, .26), (0, 0, 1), .24, 4, .02)
        q = P[0]; b = V3(math.cos(a), math.sin(a), 0); trunk(m, q-b*1.1+[0, 0, .25], q+b*.30+[0, 0, .25], .055, .045, 1.5, 5); bind(m, q+[0, 0, .28], (0, 0, 1), .26, 4, .022)          # a bone pin through the stone holds its foot
    bind(m, ha(0, 11.9)-[hr(11.9), 0, -.10], (0, 0, 1), .62, 9, .03)
    # the lining: what is seen from the loft and through the door
    A = np.linspace(0, math.tau, 15); L = [-.3, 1.0, 2.9, 6., 11.2]; va, vb = REED.v('reed', .03), REED.v('reed', .97)
    for h0, h1 in zip(L, L[1:]):
        for i in range(14):
            am = (A[i]+A[i+1])/2
            if abs((am-DOOR_A+math.pi) % math.tau-math.pi) < .20 and h0 == 1.0: continue
            if h0 < 0 and any(by(am, d) < .24 for d in WAYS): continue
            q = [ha(A[i+1], h0, -.06), ha(A[i], h0, -.06), ha(A[i], h1, -.06), ha(A[i+1], h1, -.06)]; n = -V3(math.cos(am), math.sin(am), .2); _q(m, 'reed', q, [(0, va), (0, vb), ((h1-h0)/2, vb), ((h1-h0)/2, va)], [np.full(3, .52)]*2+[np.full(3, .38)]*2, [n]*4)
    # the door: a rolled hoop of long reed, and the thickness of the wall behind it
    u = V3(-math.sin(DOOR_A), math.cos(DOOR_A), 0); o = V3(math.cos(DOOR_A), math.sin(DOOR_A), 0); mid = lambda s, h, d: ha(DOOR_A+s/hr(h), h, d); arc = [(-DOOR_W, 0.)]+[(-DOOR_W*math.cos(t), .98+.96*math.sin(t)) for t in np.linspace(0, math.pi, 9)]+[(DOOR_W, 0.)]; P = [mid(s, dz+h, .26) for s, h in arc]; tube(m, P, .165, row='thatch', n=7, col=1.02, long=.5); [bind(m, P[i], P[i+1]-P[i-1], .35, 4, .022) for i in (1, 3, 5, 7, 9)]
    Q = [mid(s*1.02, dz+h, -.10) for s, h in arc]
    for i in range(len(P)-1): c = (P[i]+Q[i+1])/2; n = mid(0, dz+.9, .1)-c; _q(m, 'reed', [P[i], P[i+1], Q[i+1], Q[i]], [(0, va), (0, vb), (.2, vb), (.2, va)], .5, [n/np.linalg.norm(n)]*4)
    for d in WAYS:          # the walk's own two doors: the skirt is lifted over a bent hoop, reed laid back to the stone
        arc = [(-.70, -1.32), (-.71, -.5)]+[(-.70*math.cos(t), .28+.70*math.sin(t)) for t in np.linspace(0, math.pi, 7)]+[(.71, -.5), (.70, -1.32)]; hoop = lambda s, h, o_: ha(d+s/hr(.3), max(h, -.55), o_)+V3(0, 0, min(h+.55, 0)); P = [hoop(s, h, .24) for s, h in arc]; tube(m, P, .15, row='thatch', n=5, col=1.0, long=.5); [bind(m, P[i], P[i+1]-P[i-1], .32, 4, .022) for i in (1, 3, 5, 7, 9)]; Q = [hoop(s*1.01, h, -.95) for s, h in arc]; [m.box('ashlar', hoop(s, -1.58, .10), (.62, .40, .27), d, .8, 1., '') for s in (-.70, .70)]          # each leg on a stone built into the drum
        for i in range(len(P)-1): c = (P[i]+Q[i+1])/2; n = hoop(0, -.2, -.3)-c; _q(m, 'reed', [P[i], P[i+1], Q[i+1], Q[i]], [(0, va), (0, vb), (.5, vb), (.5, va)], .55, [n/np.linalg.norm(n)]*4)
    # the stage before it, on poles braced to the drum
    c = ha(DOOR_A, dz, 0); w, l = 2.9, 1.75; base = c-o*.75; corner = base-u*(w/2); boards(m, corner, o[:2], u[:2], l+.75, w, LOFT, .27, .07, .95, 9, over=.12)
    for s in (-.42, .42): a = base+u*w*s-[0, 0, .16]; b = a+o*(l+.62); trunk(m, a, b, .10, .085, .9, 6); trunk(m, b-o*.35-[0, 0, .05], a+o*.15-[0, 0, 2.05], .085, .075, .85, 6); bind(m, b-o*.4-[0, 0, .05], o, .28, 5, .024)
    f = base+o*(l+.42); trunk(m, f-u*(w/2+.25)-[0, 0, .03]-[0, 0, .10], f+u*(w/2+.25)-[0, 0, .13], .07, .065, .9, 5)
    R = [f+u*(w/2-.08), f-u*(w/2-.08)]; B = [base+o*.95+u*(w/2-.08), base+o*.95-u*(w/2-.08)]
    for q, h in ((R[0], 1.15), (R[1], 1.9), (B[0], 1.05), (B[1], 1.05), (f+u*.1, 1.0)): trunk(m, q-[0, 0, .3], q+[0, 0, h], .055, .048, .9, 5)
    for a, b in ((B[0], R[0]), (R[0], R[1]), (R[1], B[1])): [trunk(m, a+[0, 0, h]-(b-a)*.04, b+[0, 0, h]+(b-a)*.04, .04, .036, .9, 5) for h in (.92,)]; e = [a+[0, 0, .10], b+[0, 0, .10], b+[0, 0, .84], a+[0, 0, .84]]; W = np.linalg.norm(b-a)/2; q0, q1 = REED.v('mat', .97), REED.v('mat', .03); twoface(m, e, [(0, q0), (W, q0), (W, q1), (0, q1)], .92)
    craft.rope(m, craft.sag(R[1]+[0, 0, 1.75], R[1]+o*.35+[0, 0, .75], .02, 3), .016, ROPE, sides=3, tail=False)
    m.solid(base+o*1.2-[0, 0, .06], (2.4, w, .14), DOOR_A)
    for i in range(12): a = (i+.5)*math.tau/12; abs((a-DOOR_A+math.pi) % math.tau-math.pi) > .3 and m.solid(ha(a, 2.4+(.75 if min(by(a, d) for d in WAYS) < .5 else 0), 0), (.4, 2.05, 6.-(1.5 if min(by(a, d) for d in WAYS) < .5 else 0)), a)
    return m


# ---- the covered way ------------------------------------------------------------------------------------------------------------------------
def tunnel(m, C_, half, spring, rise, seed=0, step=1.15, mats=((0, 1),), mouth=(1, 1), open_=()):
    """A walk under bent poles, reeded like a boat turned over: C_ its floor line. Each course of reed runs from a ragged lip up under the next; the ends show the reed's thickness and a rolled lip."""
    g = np.random.default_rng(seed); C_ = np.asarray(C_, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]; n = round(s[-1]/step); S = np.linspace(0, s[-1], n+1); P = np.column_stack([np.interp(S, s, C_[:, k]) for k in range(3)]); T = np.gradient(P, axis=0)[:, :2]; T /= np.hypot(*T.T)[:, None]; N = np.column_stack((T[:, 1], -T[:, 0]))
    at = lambda i, t, d=0.: V3(*(P[i][:2]+N[i]*(half+d)*math.cos(t)), P[i][2]+spring+(rise+d)*math.sin(t)); lerp = lambda x, t, d=0.: (lambda i, f: at(i, t, d)*(1-f)+at(min(i+1, n), t, d)*f)(min(int(x), n-1), x-min(int(x), n-1)); G_ = np.linspace(-.20, math.pi/2, 5)
    for i in range(n+1):
        for a in (0, math.pi): q = at(i, a); trunk(m, (q[0], q[1], P[i][2]-.25), q+[0, 0, .05], .085, .075, .88, 6); bind(m, q-[0, 0, .1], (0, 0, 1), .18, 4, .02)
        tube(m, [at(i, t) for t in np.linspace(0, math.pi, 9)], .062, 'spar', 'beam0', 5, .8)
    for a in (0, math.pi, math.pi*.28, math.pi*.72): tube(m, [at(i, a, -.02) for i in range(n+1)], .05, 'spar', 'beam1', 4, .8)
    JX = g.uniform(-.05, .05, (2, 4, 2*n+1)); JX[..., ::2] = 0; JD = g.uniform(-.045, .035, (2, 4, 2*n+1)); from carpentry import fringe
    for i in range(n):
        for side in (0, 1):
            A = [t if side == 0 else math.pi-t for t in G_]
            for c in range(4):
                for h in (0, 1):
                    J = 2*i+h; x0, x1 = i+h*.5+JX[side, c, J], i+(h+1)*.5+JX[side, c, J+1]; x0, x1 = (x0 if i or h else -.32), (x1 if i < n-1 or not h else n+.32); k = g.uniform(.80, 1.12); f = g.uniform(0, 1); th = .19 if c == 0 else .165; d = [JD[side, c, J], g.uniform(-.045, .035), JD[side, c, J+1]]; xm = (x0+x1)/2
                    e = lambda x, t, w: lerp(min(max(x, 0), n), t, w)+np.append(T[0 if x < 0 else -1], (P[1][2]-P[0][2] if x < 0 else P[-1][2]-P[-2][2])/max(np.hypot(*(P[1]-P[0])[:2]), .1))*step*(x-min(max(x, 0), n))
                    lo = [e(x0, A[c]+(-1 if side == 0 else 1)*(.03-d[0]), th), e(xm, A[c]+(-1 if side == 0 else 1)*(.05-d[1]), th+.05), e(x1, A[c]+(-1 if side == 0 else 1)*(.03-d[2]), th)]; hi = [e(x, A[c+1], (.15, .055, .055, .15)[c]) for x in (x0, xm, x1)]; La = np.linalg.norm(hi[0]-lo[0])/2; vm = (TH[0]+TH[1])/2; tm = (A[c]+A[c+1])/2; o = V3(*(N[i]*math.cos(tm)), math.sin(tm)); c0, c1 = np.full(3, k), np.full(3, k*(.58 if c < 3 else .95)); flip = side == 0
                    for j, (va, vb) in enumerate(((TH[0], vm), (vm, TH[1]))):
                        _q(m, 'reed', [lo[j], lo[j+1], hi[j+1], hi[j]], [(f, va), (f, vb), (f+La, vb), (f+La, va)], [c0, c0, c1, c1], [o]*4); u = [e(x, A[c], -.01) for x in (x0, xm, x1)]; w = o*.4+V3(0, 0, -.9); _q(m, 'reed', [u[j], u[j+1], lo[j+1], lo[j]], [(f, va), (f, vb), (f+.06, vb), (f+.06, va)], [np.full(3, k*.3)]*2+[c0*.8]*2, [w]*4)
                        nf = V3(*(N[i]*math.cos(A[c])), math.sin(A[c])+.12); fringe(m, lo[j], lo[j+1], (lo[j]+lo[j+1]-hi[j]-hi[j+1])/2-V3(0, 0, .12), .38, nf, k*.98, g)
                    if h == 0: a, b = lerp(i, A[c], -.015), lerp(i+1, A[c], -.015); r0, r1 = REED.v('reed', .03), REED.v('reed', .97); q = [b, a, lerp(i, A[c+1], -.015), lerp(i+1, A[c+1], -.015)]; _q(m, 'reed', q, [(0, r0), (0, r1), (La, r1), (La, r0)], .5, [-o]*4)
    tube(m, [e_ for e_ in [at(i, math.pi/2, .20) for i in range(n+1)]], .17, row='thatch', n=6, col=1.0); [bind(m, at(i, math.pi/2, .20), P[min(i+1, n)]-P[max(i-1, 0)], .37, 4, .022) for i in range(0, n+1, 2)]
    for k, i, g_ in ((0, 0, -1), (1, n, 1)):
        if mouth[k]: x = np.append(T[i], 0)*g_*.36; tube(m, [at(i, t, .09)+x for t in np.linspace(-.2, math.pi+.2, 13)], .14, row='thatch', n=7, col=1.05); [bind(m, at(i, t, .09)+x, np.cross((*T[i], 0), at(i, t, 1)-at(i, t, 0)), .30, 4, .022) for t in (.25, .95, math.pi/2, 2.2, 2.9)]; tube(m, [at(i, t, .20)+x*.6 for t in np.linspace(-.2, math.pi+.2, 13)], .09, row='bark', n=4, col=.8)
    for i in range(n):          # mats hung on the weather side, some rolled up
        if i in open_: continue
        for a, h in ((0, .86), (math.pi, .86)):
            p, q = at(i, a), at(i+1, a); W = np.linalg.norm(q-p)/2; q0, q1 = REED.v('mat', .97), REED.v('mat', .03); lift = .05 if (i*7+int(a)) % 4 else .32; zz = [p-[0, 0, spring-.12-lift], q-[0, 0, spring-.12-lift], q-[0, 0, .10], p-[0, 0, .10]]; f = g.uniform(0, 1); twoface(m, zz, [(f, q0), (f+W, q0), (f+W, q1), (f, q1)], g.uniform(.85, 1.05), .7)


def reedway():
    """From the river door's terrace down over the upper flight to the landing: the study's covered way."""
    m = Mesh(); x1 = -209.9; tunnel(m, [(-219.6, -22., Z), (-217.4, -22., Z-.02), (-211.4, -22., 6.22), (x1, -22., 6.2)], 1.42, 1.15, 1.75, 31, 1.12, open_=(3, 4)); return m


# ---- in the court ---------------------------------------------------------------------------------------------------------------------------
MUSTER, WELL = (-256.4, -29.1), (-255.4, -41.6)


def muster():
    """An open hall of bent poles by the barracks, where the watch eats, is counted and gets out of the rain; its posts stand on Legion stones."""
    m = Mesh(); x, y = MUSTER; tunnel(m, [(x-4.1, y, Z+.02), (x+4.1, y, Z+.02)], 2.05, 1.95, 1.95, 57, 1.64, open_=(0, 1, 2, 3, 4))
    for i in range(6):
        for g in (-1, 1): q = (x-4.1+1.64*i, y+g*2.05); m.box('ashlar', (*q, Z-.08), (.42, .42, .30), .1*i, .85, .9, 'b'); m.solid((*q, Z+1.), (.3, .3, 2.))
    for i in (1, 3): matting(m, (x-4.1+1.64*(i+1), y+2.07), (x-4.1+1.64*i, y+2.07), Z+1.15, .78, 1., True, 0., i)
    boards(m, (x-2.6, y-.42, 0), (1, 0), (0, 1), 5.2, .84, Z+.74, .28, .06, .95, 4); [trunk(m, (x+d, y+e, Z), (x+d, y+e, Z+.68), .06, .055, .9) for d in (-2.2, 2.2) for e in (-.28, .28)]; [trunk(m, (x+d, y-.40, Z+.62), (x+d, y+.40, Z+.62), .05, .05, .8, 5) for d in (-2.2, 2.2)]; m.solid((x, y, Z+.4), (5.2, .84, .78))
    for e in (-.98, .98): boards(m, (x-2.4, y+e-.17, 0), (1, 0), (0, 1), 4.8, .34, Z+.44, .34, .07, .85, 7); [trunk(m, (x+d, y+e, Z), (x+d, y+e, Z+.38), .10, .09, .8) for d in (-1.9, 0, 1.9)]; m.solid((x, y+e, Z+.22), (4.8, .34, .44))
    return m


def well():
    """The Legion's cistern under the keepers' hood: eight dressed stones worn by rope, a woven cap on three bent poles, a pail on its cord."""
    m = Mesh(); x, y = WELL; A = np.arange(9)*math.tau/8+.2; g = np.random.default_rng(5); R0, R1, H = 1.15, .82, .82; V = lambda r, a, z: V3(x+r*math.cos(a), y+r*math.sin(a), Z+z)
    for i in range(8):
        a, b = A[i], A[i+1]; h = H+g.uniform(-.03, .02); c = g.uniform(.82, 1.02); m.quad('bond', V(R0, a, -.1), V(R0, b, -.1), V(R0-.05, b, h-.16), V(R0-.05, a, h-.16), None, weather(Z, None)(np.array([V(R0, a, 0), V(R0, b, 0), V(R0, b, h), V(R0, a, h)]))); e = R0+.06; q = [V(e, a, h), V(e, b, h), V(R1, b, h-.03), V(R1, a, h-.03)]; m.quad('ashlar', *q, None, c); m.quad('ashlar', V(e, a, h-.17), V(e, b, h-.17), V(e, b, h), V(e, a, h), None, c*.95); m.quad('ashlar', V(R1, b, -1.2), V(R1, a, -1.2), V(R1, a, h-.03), V(R1, b, h-.03), None, [.2, .2, .8, .8]); m.quad('ashlar', V(R0-.05, a, h-.17), V(R0-.05, b, h-.17), V(e, b, h-.17), V(e, a, h-.17), None, .4); m.quad('ashlar', V(1.75, a, .012), V(1.75, b, .012), V(R0, b, .05), V(R0, a, .05), None, c*[.8, .84, .68][0]); m.solid(V((R0+R1)/2, (a+b)/2, H/2), (.34, .86, H), (a+b)/2)
    m.poly('ashlar', [V(R1, a, -.55) for a in A[:-1]], None, (.10, .14, .11))
    P = [.35+i*math.tau/3 for i in range(3)]
    for a in P: tube(m, [V(1.42, a, -.2), V(1.40, a, 1.2), V(1.22, a, 2.3), V(.55, a, 3.35), V(-.10, a, 3.95)], [.085, .08, .07, .06, .04], 'spar', 'beam0', 6, .9); m.solid(V(1.4, a, 1.), (.24, .24, 2.1), a)
    prof = [(1.95, 1.95), (1.72, 2.45), (1.30, 2.98), (.78, 3.42), (.16, 3.80)]
    for c, ((r0, h0), (r1, h1)) in enumerate(zip(prof, prof[1:])):
        n = max(8, round(math.tau*r0/.48)); Dn = g.uniform(0, .10, n+1); Dn[-1] = Dn[0]; from carpentry import fringe; B = (np.arange(n+1)+.4*c)*math.tau/n; o_ = V3(h1-h0, 0, r0-r1); o_ /= np.linalg.norm(o_)
        for j_, (a, b) in enumerate(zip(B, B[1:])):
            d = Dn[j_:j_+2]; no = lambda t: V3(math.cos(t)*o_[0], math.sin(t)*o_[0], o_[2]); o = V3(math.cos((a+b)/2)*o_[0], math.sin((a+b)/2)*o_[0], o_[2]); f = g.uniform(0, 1); k = g.uniform(.85, 1.1); lo = [V(r0+.05, a, h0+.13-d[0]), V(r0+.05, b, h0+.13-d[1])]; hi = [V(r1, b, h1+.03), V(r1, a, h1+.03)]; L = np.linalg.norm(hi[1]-lo[0])/2; _q(m, 'reed', [*lo, *hi], [(f, TH[0]), (f, TH[1]), (f+L, TH[1]), (f+L, TH[0])], [np.full(3, k)]*2+[np.full(3, k*.6)]*2, [no(a), no(b), no(b), no(a)]); fringe(m, lo[0], lo[1], lo[0]+lo[1]-hi[0]-hi[1]-V3(0, 0, .5), .36, o, k, g); u = [V(r0, a, h0-.04-d[0]*.5), V(r0, b, h0-.04-d[1]*.5)]; _q(m, 'reed', [*u, *lo[::-1]], [(f, TH[0]), (f, TH[1]), (f+.05, TH[1]), (f+.05, TH[0])], [np.full(3, .35)]*2+[np.full(3, .85)]*2, [V3(math.cos(a), math.sin(a), -.5)]*4); q = [V(r0, b, h0-.02), V(r0, a, h0-.02), V(r1, a, h1-.02), V(r1, b, h1-.02)]; _q(m, 'reed', q, [(0, TH[0]), (0, TH[1]), (L, TH[1]), (L, TH[0])], .42, [-o]*4)
    tube(m, [V(1.62, t, 2.12) for t in np.linspace(0, math.tau, 13)], .05, row='rope', n=4); tube(m, [V(0, 0, 3.62), V(0, 0, 3.86), V(0, 0, 4.0), V(0, 0, 4.22)], [.34, .20, .13, .20], row='thatch', n=9, col=1.); [fringe(m, V(.19, t, 4.18), V(.19, t+.8, 4.18), V(.12, t+.4, 1.)-V(0, 0, 0.6), .34, V(1, t+.4, 0)-V(0, 0, 0), 1., g) for t in np.arange(8)*math.tau/8]; bind(m, V(0, 0, 3.96), (0, 0, 1), .27, 6, .024); [trunk(m, V(0, 0, 3.7), V(.22, a, 4.55+.12*i), .025, .008, 1., 4, cap=False) for i, a in enumerate(np.arange(5)*1.26)]
    craft.rope(m, [V(0, 0, 3.5), V(0, 0, 1.55)], .02, ROPE, sides=3, tail=False); import wares; m.add(wares.pail(1), V(0, 0, 1.15)); return m


def cords():
    """Knotted cords over the court from tower to gatehouse: who is on watch, who is away, how many came through. Nobody here reads them aloud."""
    from fittings import pennant
    m = Mesh(); g = np.random.default_rng(15)
    for A, B, n, sag in ((V3(-262.6, -33.6, Z+8.1), V3(-227.2, -31.5, Z+8.0), 13, 2.1), (V3(-262.6, -49.6, Z+7.8), V3(-227.2, -38.4, Z+8.0), 12, 2.3)):
        Q = np.array(craft.sag(A, B, sag, 12)); craft.rope(m, Q, .024, ROPE, sides=4, tail=False); u = (B-A)[:2]/np.hypot(*(B-A)[:2]); s = np.linspace(0, 1, len(Q))
        for i in range(n):
            t = (i+1+g.uniform(-.25, .25))/(n+1); q = np.array([np.interp(t, s, Q[:, k]) for k in range(3)])
            if g.random() < .6: pennant(m, q-[0, 0, .02], .34, g.uniform(1., 1.9), u, i, g.uniform(.9, 1.1))
            else: craft.rope(m, [q, q-[0, 0, g.uniform(.5, 1.)]], .014, ROPE, sides=3); m.lathe('reed', q-[0, 0, g.uniform(.35, .5)], [(0, 0), (.055, .05), (0, .11)], 5, 1.)
    return m


# ---- the strangler --------------------------------------------------------------------------------------------------------------------------
class Lie:
    """The top of the rock and the ground, from the pieces themselves."""
    def __init__(self, tris, height, box_=(-285., -72., -204., 0.), q=.22):
        x0, y0, x1, y1 = box_; self.o, self.q, self.h = (x0, y0), q, height; nx, ny = int((x1-x0)/q)+1, int((y1-y0)/q)+1; g = np.full((ny, nx), -99.)
        for t in tris:
            a, b = t[:, :2].min(0), t[:, :2].max(0)
            if a[0] > x1 or b[0] < x0 or a[1] > y1 or b[1] < y0: continue
            i0, j0 = np.maximum(((a-(x0, y0))/q).astype(int), 0); i1, j1 = np.minimum(((b-(x0, y0))/q).astype(int)+1, (nx-1, ny-1)); X, Y = np.meshgrid(x0+np.arange(i0, i1+1)*q, y0+np.arange(j0, j1+1)*q); d = turn2(t[1]-t[0], t[2]-t[0])
            if abs(d) < 1e-6: continue
            u = ((X-t[0, 0])*(t[2, 1]-t[0, 1])-(Y-t[0, 1])*(t[2, 0]-t[0, 0]))/d; v = ((t[1, 0]-t[0, 0])*(Y-t[0, 1])-(t[1, 1]-t[0, 1])*(X-t[0, 0]))/d; k = (u > -.02) & (v > -.02) & (u+v < 1.02); zz = t[0, 2]+u*(t[1, 2]-t[0, 2])+v*(t[2, 2]-t[0, 2]); s = g[j0:j1+1, i0:i1+1]; s[k] = np.maximum(s[k], zz[k])
        self.g = g
    def __call__(self, x, y):
        i, j = int(round((x-self.o[0])/self.q)), int(round((y-self.o[1])/self.q)); z = self.g[j, i] if 0 <= j < self.g.shape[0] and 0 <= i < self.g.shape[1] else -99.; return max(z, float(self.h(x, y)))


def strangler(m, a, u, n, lean, s0, s1, top, lie, seed, count=11, thick=.20, spread=1.5, reach=8., inner=None, behind=.75):
    """Roots of one tree poured over a wall and down the rock. a, u, n: the wall's outer foot at FOOT, along, out. s0..s1: where they come over its head at `top`."""
    g = np.random.default_rng(seed); a, u, n = np.asarray(a, float), np.asarray(u, float), np.asarray(n, float); on = lambda s, z, d: V3(*(a+u*s+n*(d-lean*(z-FOOT))), z); mid = (s0+s1)/2
    def run(s, z, r, first, ds):
        r0 = r; P, R = list(first), [r]*len(first); foot = lie(*(on(s, Z, .5)[:2])); w = g.uniform(-.25, .25)+ds
        while z > foot+.15:
            z -= g.uniform(.34, .58); w = .62*w+g.uniform(-.62, .62)+ds*.22; s += w*.55; r *= .985; foot = lie(*(on(s, z, .35)[:2])); P.append(on(s, max(z, foot), r*.55+g.uniform(0, .05))); R.append(r)
        d = .25; o = n+u*g.uniform(-.25, .25)+u*ds*.5; q = P[-1][:2]; gone = 0; end = reach*g.uniform(.55, 1.1); zl = P[-1][2]
        while gone < end:
            o = o+u*g.uniform(-.38, .38); o = o/np.hypot(*o)
            if o@n < .35: o = o+n*.4; o /= np.hypot(*o)
            q2 = q+o*g.uniform(.40, .58); t = lie(*q2); r = max(r*(.955 if gone < end*.5 else .86), .018)
            if t < zl-1.0:          # over an edge: hang down the face of the rock, then on
                k = int((zl-t)/.7); qf = q+o*.30
                for i in range(1, k+1): zz = zl-(zl-t)*i/(k+1); P.append(V3(*(qf+u*g.uniform(-.09, .09)+o*.05*i), zz)); R.append(r)
                q2 = qf+o*.25; t = max(lie(*q2), t)
            P.append(V3(*q2, t+r*.35)); R.append(r); gone += np.hypot(*(q2-q)); q = q2; zl = t
        P.append(P[-1]+V3(*(o*.4), -.25)); R.append(.012); tone = np.clip(np.interp(np.arange(len(P)), [0, len(P)*.5, len(P)-1], [1.18, 1.05, .72]), 0, 2)*g.uniform(.86, 1.1); C_ = tone[:, None]*np.array([1.02, 1.0, .90]); tube(m, P, R, 'spar', BOARDS[int(g.integers(4))], 5 if r0 > .15 else 4, C_, vary=.16, gen=g); return P, R
    for i in range(count):
        s = s0+(s1-s0)*(i+g.uniform(.1, .9))/count; r = thick*g.uniform(.45, 1.15)*(1.3 if i in (count//3, 2*count//3) else 1.); ds = (s-mid)/max(s1-s0, .1)*spread*.5; back = on(s*.75+mid*.25, top+.10, -behind); first = [back+[0, 0, -.35], back+[0, 0, .15], on(s*.9+mid*.1, top+.22, -min(.28, behind)), on(s, top+.05, r*.8)]; P, R = run(s, top, r, first, ds)
        if r > thick*.8:
            j = int(len(P)*g.uniform(.25, .45)); q = P[j]; run((q[:2]-a)@u, q[2], r*.55, [q-V3(0, 0, -.1)], ds+g.choice([-.9, .9]))
        if inner is not None and i % 3 == 0:          # and some go down on the court's side
            zz = [top+.1, *np.arange(top-.5, inner+.1, -.75), inner-.05]; w = 0; Q = [back+[0, 0, .1]]
            for z in zz: w += g.uniform(-.22, .22); Q.append(V3(*(a+u*(s+w)-n*(T+.05)), z))
            Q += [Q[-1]+V3(*(-n*.5+u*g.uniform(-.3, .3)), .03), Q[-1]+V3(*(-n*1.1), -.12)]; tube(m, Q, np.linspace(r*.8, .02, len(Q)), 'spar', BOARDS[2], 5, .95, vary=.14, gen=g)


def bole(m, c, z, h, r, seed, shy=None, down=None):
    """The old stem itself, sat on the wall's head: fluted, split in two, broken off short where the storm took it."""
    g = np.random.default_rng(seed); P = [V3(c[0]+g.normal(0, .08), c[1]+g.normal(0, .08), z+h*t) for t in (-.1, .12, .35, .6, .8)]; T_ = np.linspace(-.12, .86, 8)
    for j in range(6):          # not one stem but the stems of a strangler, grown together round what they killed
        a0 = j*math.tau/6+g.uniform(-.3, .3); tw = g.uniform(.5, 1.1)*(1 if j % 3 else -1); tube(m, [V3(c[0]+math.cos(a0+tw*t)*r*(1.15-.62*t+.25*(t < 0)), c[1]+math.sin(a0+tw*t)*r*(1.15-.62*t+.25*(t < 0)), z+h*t) for t in T_], [r*q*g.uniform(.85, 1.15) for q in (.46, .44, .40, .37, .35, .33, .30, .16)], 'spar', BOARDS[j % 4], 5, np.array([[.62], [.8], [.95], [1.], [1.05], [1.05], [1.], [.9]])*np.array([1.02, 1., .9]), vary=.12, gen=g)
        if down is not None:          # the stems on the outside go on down the wall as its great roots
            u, n, foot = down; o = np.array([math.cos(a0), math.sin(a0)])
            if o@n > -.2:
                q0 = V3(c[0]+math.cos(a0-tw*.12)*r*1.4, c[1]+math.sin(a0-tw*.12)*r*1.4, z-.12*h); sg = 1 if o@u >= 0 else -1; hi = lambda t, k: V3(c[0]+(q0[0]-c[0])*k, c[1]+(q0[1]-c[1])*k, z+t*h); Q = [hi(.52, .30), hi(.28, .72), q0]; k = 0.; zz = q0[2]
                while zz > foot(*Q[-1][:2])+.1: zz -= g.uniform(.45, .7); k = min(k+g.uniform(.10, .34), 1.5); f = min(1, (q0[2]-zz)/1.2); e = max(0, (np.array(q0[:2])-c[:2])@n)*(1-f)+.42*f+LEAN*(q0[2]-zz); w = (np.array(q0[:2])-c[:2])@u; Q.append(V3(*(np.array(c[:2])+u*(w+sg*k)+n*e), max(zz, foot(*Q[-1][:2])-.05)))
                e = Q[-1]; Q += [V3(*(e[:2]+n*.5+u*sg*.3), foot(*(e[:2]+n*.5+u*sg*.3))+.02), V3(*(e[:2]+n*1.1+u*sg*.5), foot(*(e[:2]+n*1.1+u*sg*.5))-.2)]; tube(m, Q, np.r_[r*.16, r*.40, np.linspace(r*.50, r*.36, len(Q)-3), .03], 'spar', BOARDS[j % 4], 6, np.linspace(1., .7, len(Q))[:, None]*np.array([1.02, 1., .9]), vary=.14, gen=g)
    for i in range(6):
        a = i*1.05+g.uniform(-.35, .35)
        if shy is not None and math.cos(a+.15)*shy[0]+math.sin(a+.15)*shy[1] > .25: continue          # no bough grows into a roof
        l = g.uniform(1.1, 2.1); up = g.uniform(.35, .9); b = P[-1]-[0, 0, g.uniform(0, .5)]; Q = [b]+[b+V3(math.cos(a+.25*t)*l*t, math.sin(a+.25*t)*l*t, up*math.sin(t*2.6)*l*.55)+g.normal(0, .05, 3) for t in (.25, .5, .75, 1.)]; tube(m, Q, [r*k for k in (.42, .32, .22, .13, .03)], 'spar', BOARDS[2], 5, 1.0, vary=.15, gen=g)
        for t_ in (2, 3):          # and its twigs
            for y in (-1, 1): d = V3(math.cos(a+y*.9), math.sin(a+y*.9), g.uniform(.2, .7))*l*g.uniform(.18, .34); tube(m, [Q[t_], Q[t_]+d*.55+V3(0, 0, .04), Q[t_]+d], [r*.11, r*.07, .008], 'spar', BOARDS[2], 3, .95)


HOSTS = [('RootsEast', 1, 25.2, 28.4, 7, 1.5), ('RootsWest', 3, 31.0, 35.0, 8, 2.0), ('RootsNorth', 2, 24.2, 28.6, 9, 1.7), ('RootsSouth', 0, 4.6, 8.2, 10, 1.7)]


OUT = dict(RootsEast=.42, RootsWest=.2, RootsSouth=.2)          # how far out from the wall's foot each old stem stands


def roots(lie):
    """{piece: mesh}: where the wall would have fallen without it."""
    out = {}
    for k, side, s0, s1, seed, sp in HOSTS:
        a, u, n, _ = SIDES[side]; m = Mesh(); top = Z+6.3 if k != 'RootsNorth' else Z+4.4; top = Z+5.6 if k == 'RootsSouth' else top; strangler(m, a, u, n, LEAN, s0, s1, top, lie, seed, 7 if k == 'RootsNorth' else 6, .19, sp, 8. if k != 'RootsEast' else 5., inner=Z if k == 'RootsNorth' else None, behind=.75 if k == 'RootsNorth' else -.1); c = a+u*(s0+s1)/2+n*OUT.get(k, 0.)          # out over the parapet: the walk is 1.2 m and a body needs .6 of it
        if k != 'RootsNorth': bole(m, c, top-.4, 1.6, .42, seed+50, shy={'RootsWest': (1., 0)}.get(k, (0, 1.)), down=(np.asarray(u, float), np.asarray(n, float), lie))
        from rampart import LOOK, climber; h = top+.5-FOOT; q = lambda s, d, z: V3(*(a+u*s+n*(d-LEAN*(z-FOOT))), z); climber.spill(m, Face(q(s0-.8, .30, FOOT), q(s1+.8, .30, FOOT), q(s0-.8, .30, top+.5), q(s1+.8, .30, top+.5)), .1, s1-s0+1.5, LOOK, drop=1.5, holes=[], over=.12, seed=seed+3)
        out[k] = m
    from crown import AT, HALF
    c = AT[2]; m = Mesh(); n = np.array([0., 1.]); u = np.array([-1., 0]); strangler(m, c+[3.3, 3.3], u, n, .045, .4, 4.2, Z+7.2, lie, 77, 6, .17, 1.4, 5.); n = np.array([1., 0]); u = np.array([0., 1.]); strangler(m, c+[3.3, -3.3], u, n, .045, 3.6, 6.2, Z+7.4, lie, 78, 5, .17, 1.2, 1.6); out['RootsTower'] = m; return out

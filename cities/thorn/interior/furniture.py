"""Thorn's own furniture, modelled from the studies of furnished rooms (studies/furnished-*.jpg).

Four hands made it. Dres joiners: dark oiled hardwood, square legs that taper to stepped feet, pointed arches cut in every rail, teal stones let
into the posts. Marsh families: poles lashed with cord, woven work, one chest painted teal. The watch: heavy boards, tenons driven through and
wedged. The city's halls: tables on stepped piers, tall chairs in wine cloth. Each piece is one function, drawn in its own frame (metres, from its
lowest point, front to -y), and says what is stood on it. `python furniture.py` writes kits/core/furnish/made/thorn.json, from which rooms are
furnished, and `--show` draws them all.
"""
import hashlib, json, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; TABLE = ROOT/'kits/core/furnish/made/thorn.json'
sys.path[:0] = [p for p in (str(HERE), str(ROOT/'kits/core')) if p not in sys.path]
import backs
import shells                                    # sets the sheets' sizes
import form
from lite.mesh import Mesh, normal
from palette import CLOTH, JOIN, PANEL
form.TILE.update(joiner=2., cloth=2.)
STAND, REACH = .36, .2                           # from an edge to whoever stands at it, or sits down on it
PIECES = {}


def piece(name, like, kind, suits, why, front='-y', tops=(), **more):
    """Registers a piece. like: the held piece whose place it takes. why: what was tried first and why this was made."""
    def keep(f): PIECES[name] = dict(make=f, like=like, kind=kind, suits=suits, why=why, front=front, tops=tops, more=more); return f
    return keep


# ---------------------------------------------------------------- the joiner's few cuts
PLANK = ((0, .73, .54), (1, .19, .61), (2, .125, .75), (3, .035, .93), (4, .60, .80), (5, .155, .69), (6, .655, .69), (7, .625, .75))          # one board of the boards sheet: which of its eight, where its longest whole piece starts and how long it is
def plank(p, a, lo, d, o):
    """One sawn board shows one board of the sheet: never a seam between boards, nor a butt joint, across its face, its edge or its end."""
    g = int(np.argmax(d)); s, t = [i for i in range(3) if i != a]; s, t = (s, t) if s == g or (t != g and d[s] >= d[t]) else (t, s); fit = [q for q in PLANK if q[2] >= min(d[s]/2, .93)]; c, v0, span = fit[int(o*97) % len(fit)]
    r = min(1., .196/max(d[t], 1e-6)); w = d[t]*r/2; u0 = c*.125+.0135+(o*53 % 1)*max(0., .098-w); L = d[s]/2; k = min(1., span/max(L, 1e-6)); v = v0+(o*31 % 1)*max(0., span-L); return np.column_stack((u0+(p[:, t]-lo[t])*r/2, v+(p[:, s]-lo[s])*k/2))


def wood(m, x0, x1, y0, y1, z0, z1, strip=None, col=1., skip='', c=None, mat='joiner', at=(0, 0, 0), yaw=0., faces=(0, 1)):
    """A board or post with eased edges, grain along its length. strip: a carved band on its upright faces."""
    o = (x0*.37+y0*.53+z0*.71+x1*.19) % 1
    def uv(p, a, lo, d):
        s, t = [i for i in range(3) if i != a]; s, t = (s, t) if d[s] >= d[t] else (t, s); q = p[:, t]-lo[t]
        if strip and a in faces: v0, v1, _ = JOIN[strip]; return np.column_stack((p[:, s]/2+o, v0+.002+(v1-v0-.004)*q/d[t]))
        r = min(1., .48/d[t]); f = (o*7 % 1)*(.49-d[t]*r); return np.column_stack((p[:, s]/2+o, (f+q*r)/2+.002))
    one = mat == 'boards' and sorted((x1-x0, y1-y0, z1-z0))[1] <= .33; form.cbox(m, mat, x0, x1, y0, y1, z0, z1, col, skip, c=c, at=at, yaw=yaw, uvf=uv if mat == 'joiner' else (lambda p, a, lo, d: plank(p, a, lo, d, o)) if one else None)


def loft(m, rings, mat='joiner', col=1., cap=True):
    """A square post through (x, y, z, half width, half depth[, chamfer]), its corners eased: tapers, steps and turned blocks."""
    R = [(*r, .18*min(r[3], r[4])) if len(r) == 5 else r for r in rings]; o = (R[0][0]*.7+R[0][1]*.3) % 1; k = form.TILE[mat]
    def ring(r): x, y, z, a, b, c = r; return np.array([[x+i, y+j, z] for i, j in ((-a+c, -b), (a-c, -b), (a, -b+c), (a, b-c), (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c))])
    N = np.array([(0, -1, 0), (0, -1, 0), (1, 0, 0), (1, 0, 0), (0, 1, 0), (0, 1, 0), (-1, 0, 0), (-1, 0, 0)], float); run = 0.
    for A, B in zip(R, R[1:]):
        P, Q = ring(A), ring(B); flat = abs(B[2]-A[2]) < 1e-4; up = 1. if (B[3] < A[3]) == (B[2] >= A[2]) else -1.; h = math.dist(A[:3], B[:3])+max(abs(A[3]-B[3]), abs(A[4]-B[4]))
        for i in range(8):
            j = (i+1) % 8; n = np.array([[0, 0, up]]*4) if flat else np.array([N[i], N[j], N[j], N[i]]); w = np.linalg.norm(P[j]-P[i]); v = .004+(i*.057) % .16
            uv = np.array([(run/k+o, v), (run/k+o, v+w/k), ((run+h)/k+o, v+w/k), ((run+h)/k+o, v)]); m.quad(mat, P[i], P[j], Q[j], Q[i], uv[:, ::-1]+[.13*(i % 4), 0] if mat == 'boards' else uv, col, n)
        run += h
    if cap: m.poly(mat, ring(R[-1]), np.column_stack(((ring(R[-1])[:, 0]-R[-1][0])/k+o, (ring(R[-1])[:, 1]-R[-1][1]+.2)/k)), col)


def plate(m, ring, at, U, W, t, mat='joiner', col=1., back=True):
    """A board sawn to an outline. ring: (u, w) points; it stands at `at`, spanned by U and W, t thick about its middle."""
    ring = np.asarray(ring, float); U, W = np.asarray(U, float), np.asarray(W, float); n = np.cross(U, W); at = np.asarray(at, float); k = form.TILE[mat]
    nx = np.roll(ring, -1, 0); ring = ring[::-1] if (ring[:, 0]*nx[:, 1]-ring[:, 1]*nx[:, 0]).sum() < 0 else ring
    P = at+ring[:, :1]*U+ring[:, 1:]*W; lo, d = ring.min(0), np.ptp(ring, axis=0); a = int(d[1] > d[0]); q = ring-lo; r = min(1., .48/d[1-a]); uv = np.column_stack((q[:, a]/k+(at @ (.3, .5, .7)) % 1, q[:, 1-a]*r/k+.004)); uv = uv[:, ::-1]+[(at[0]*3) % 1, 0] if mat == 'boards' else uv
    m.poly(mat, P+n*t/2, uv, col)
    if back: m.poly(mat, (P-n*t/2)[::-1], uv[::-1], col)
    run = 0.
    for i in range(len(P)):
        j = (i+1) % len(P); L = math.dist(P[i], P[j]); e = [(run/k, .01), ((run+L)/k, .01), ((run+L)/k, .01+t/k), (run/k, .01+t/k)]; m.quad(mat, P[i]-n*t/2, P[j]-n*t/2, P[j]+n*t/2, P[i]+n*t/2, [(v+.05, u) for u, v in e] if mat == 'boards' else e, np.asarray(col)*.92); run += L


def pointed(w, h, rise=.55, n=5):
    """The line of a pointed arch over (0, 0), left foot to right foot."""
    t = np.linspace(0, 1, n+1); s = h*(1-rise); R = [(w/2*(1-a**1.8), s+(h-s)*a) for a in t]; L = [(-x, y) for x, y in R]; return np.array(([(-w/2, 0)] if s > .001 else [])+L+R[::-1][1:]+([(w/2, 0)] if s > .001 else []))


def apron(m, a, b, z1, h, t=.026, arch=None, strip='jfret', col=1.):
    """A rail between two legs with a carved band and, under it, brackets that meet in a pointed arch."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = math.dist(a, b); U = np.append((b-a)/L, 0); n = np.array([U[1], -U[0], 0]); mid = np.append((a+b)/2, 0); band = .07; yaw = math.atan2(U[1], U[0])
    wood(m, -L/2, L/2, -t/2, t/2, z1-band, z1, strip, col, 'twe', at=mid, yaw=yaw)
    if arch is None: arch = L-.02
    if h > band+.02:
        A = pointed(arch, h-band-.012, .96, 5); g = np.r_[[(-L/2, 0)], A, [(L/2, 0)], [(L/2, h-band)], [(-L/2, h-band)]]; plate(m, g, mid+[0, 0, z1-h], U, (0, 0, 1), t*.7, col=np.asarray(col)*.94)


def stone(m, at, n, r=.02, h=.62):
    """A teal lozenge let into the wood at `at`, looking along n."""
    n = np.asarray(n, float); s = np.array([-n[1], n[0], 0.]) if abs(n[2]) < .9 else np.array([1., 0, 0]); up = np.cross(n, s); at = np.asarray(at, float)+n*.0025; top = at+n*.006; u, v = .125, .8225; Q = [at+up*r*1.4*k[1]+s*r*k[0] for k in ((0, -1), (1, 0), (0, 1), (-1, 0))]; W = [(u+x*.011, v+y*.0145) for x, y in ((0, -1), (1, 0), (0, 1), (-1, 0))]
    for i in range(4): j = (i+1) % 4; m.tris('joiner', [Q[i], Q[j], top], [W[i], W[j], (u, v)])


def leg(m, x, y, h, w=.036, splay=(0., 0.), foot=.05, gem=(), z0=0., col=1.):
    """Thorn's leg: a stepped foot, a shaft that swells as it rises, a square head. splay: how far the foot stands out from the head."""
    f = lambda z: (x+splay[0]*(1-z/h), y+splay[1]*(1-z/h)); a, b = w*1.22, w*.80
    R = [(*f(z), z0+z, q, q) for z, q in ((0, a), (foot, a), (foot, w*1.04), (foot+.022, w*1.04), (foot+.03, b), (h*.74, w), (h*.74, w*1.13), (h, w*1.13))]; loft(m, R, col=col, cap=False)
    for n in gem: q = f(h*.62); stone(m, (*(np.array(q)+np.array(n[:2])*w*.955), z0+h*.62), (*n[:2], 0), w*.42)


def boards(m, x0, x1, y0, y1, z0, z1, n=3, gap=.0025, col=1., mat='joiner', along='x', seed=1, ends=True):
    """A top of n boards, each its own shade, with a cleat across each end."""
    G = np.random.default_rng(seed); e = .06 if ends else 0.; q = np.linspace(0, 1, n+1); q[1:-1] += G.uniform(-.05, .05, n-1)
    for a, b in zip(q, q[1:]):
        if along == 'x': wood(m, x0+e, x1-e, y0+(y1-y0)*a+gap, y0+(y1-y0)*b-gap, z0, z1-G.uniform(0, .0015), None, np.asarray(col)*G.uniform(.88, 1.), 'we' if ends else '', c=.004, mat=mat)
        else: wood(m, x0+(x1-x0)*a+gap, x0+(x1-x0)*b-gap, y0, y1, z0, z1-G.uniform(0, .0015), None, np.asarray(col)*G.uniform(.88, 1.), c=.004, mat=mat)
    if ends:
        for a, b in ((x0, x0+e), (x1-e, x1)): wood(m, a, b, y0-.004, y1+.004, z0-.004, z1+.001, None, np.asarray(col)*.93, c=.007, mat=mat)


def panel(m, kind, x0, x1, z0, z1, y, col=1., n=(0, -1), size=None):
    """A carved panel on an upright face; its rows of steps, arches or lattice come from the sheet."""
    u0, v0, u1, v1 = PANEL[kind]; e = .002; n = np.asarray(n, float); s = np.array([-n[1], n[0]]); P = [(*(s*a-n*y), z) for a, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))] if n[1] != -1 else [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]; m.quad('joiner', *P, [(u0+e, v0+e), (u1-e, v0+e), (u1-e, v1-e), (u0+e, v1-e)], col)


def strap(m, x0, x1, y0, y1, z0, z1): wood(m, x0, x1, y0, y1, z0, z1, 'jstrap', faces=(0, 1, 2), c=.0015)


def round_(m, a, b, r, n=6, mat='beam', col=1., r1=None, ends=True, rows=None):
    """A round pole. rows: a strip of the joiner's sheet wound about it."""
    a, b = np.asarray(a, float), np.asarray(b, float); f = b-a; L = np.linalg.norm(f); f = f/L; s = np.cross(f, (0, 0, 1.) if abs(f[2]) < .9 else (1., 0, 0)); s /= np.linalg.norm(s); t = np.cross(f, s); A = np.linspace(0, math.tau, n+1); D = np.cos(A)[:, None]*s+np.sin(A)[:, None]*t; r1 = r if r1 is None else r1; k = form.TILE[mat]; o = (a @ (.3, .5, .7)) % 1
    V = np.linspace(*(JOIN[rows][:2] if rows else (.02, .06) if mat == 'cloth' else (o, o+math.tau*r/k)), n+1); U = (.90, .95) if mat == 'cloth' else (0, max(L/k, .02)) if not rows else (o, o+L*.5)
    for i in range(n): m.quad(mat, a+D[i]*r, a+D[i+1]*r, b+D[i+1]*r1, b+D[i]*r1, [(U[0], V[i]), (U[0], V[i+1]), (U[1], V[i+1]), (U[1], V[i])], col, [D[i], D[i+1], D[i+1], D[i]])
    if ends:
        for c, q, z in ((a, r, -1), (b, r1, 1)): P = c+D[:-1]*q; m.poly(mat, P if z > 0 else P[::-1], np.column_stack((np.cos(A[:-1])*.02+(.93 if mat == 'cloth' else .3), np.sin(A[:-1])*.02+.04)), np.asarray(col)*1.0)


def turn(m, mat, c, prof, n, rgb, squash=1.): m.lathe(mat, c, prof, n, 1., squash); P, U, C, N = m.parts[mat][-1]; m.parts[mat][-1] = (P, U, C*np.asarray(rgb), N)
def inside(m, region): P, U, C, N = m.parts['cloth'][-1]; u0, v0, u1, v1 = CLOTH[region]; m.parts['cloth'][-1] = (P, (U % 1)*[(u1-u0)*.9, .45]+[u0+.005, v0+.02], C, N)
def lash(m, c, f, r, w=.05): c, f = np.asarray(c, float), np.asarray(f, float); f = f/np.linalg.norm(f); round_(m, c-f*w/2, c+f*w/2, r*1.18, 6, 'joiner', rows='jlash', ends=False); round_(m, c-f*w/2, c-f*w*.62, r*1.18, 6, 'joiner', r1=r*.95, rows='jlash', ends=False); round_(m, c+f*w/2, c+f*w*.62, r*1.18, 6, 'joiner', r1=r*.95, rows='jlash', ends=False)


# ---------------------------------------------------------------- cloth
def lay(m, P, region, wide, long, col=1., flip=False, both=False):
    """A surface of cloth P[r, c]; its rows run `long` metres up the pattern and `wide` across it, folded back where the pattern ends."""
    P = np.asarray(P, float); u0, v0, u1, v1 = CLOTH[region]; r, c = P.shape[:2]; W, H = (u1-u0)*2, (v1-v0)*2; f = lambda x, L: (lambda q: L*np.minimum(q, 2-q))((x/L) % 2)
    def whole(x, L, n): return x if x <= L*1.02 else L*min((k for k in range(1, n+1) if n % k == 0), key=lambda k: abs(math.log(k*L/x)))          # the pattern turns back only at a row of points, or it smears between two
    wide, long = whole(wide, W, c-1), whole(long, H, r-1)
    e = .006; U = u0+e+f(np.linspace(0, wide, c), W)/W*(u1-u0-2*e); V = v0+e+f(np.linspace(0, long, r), H)/H*(v1-v0-2*e);          # kept off the next cloth on the sheet
    g = np.stack(np.broadcast_arrays(U[None], V[:, None]), -1); m.grid('cloth', P, g, col, flip=flip)
    if both: m.grid('cloth', P, g, np.asarray(col)*.8, flip=not flip)


PLAIT = (.180, .465, .500, .690)          # the plaited field between two battens of the woven wall sheet
def matting(m, x0, x1, y0, y1, z, lift=None, wob=.0, seed=1, col=1.):
    """Floor matting: lengths of plaited reed sewn edge to edge, each turned over against the last so the plait meets at every seam."""
    G = np.random.default_rng(seed); i, j = max(1, math.ceil((x1-x0)/.66)), max(1, math.ceil((y1-y0)/.47)); u0, v0, u1, v1 = PLAIT; tri = lambda k: abs((k+2) % 4-2)/2
    P = np.array([[(x0+(x1-x0)*a/(2*i)+G.uniform(-wob, wob), y0+(y1-y0)*b/(2*j)+G.uniform(-wob, wob), z+(0 if lift is None else lift(a/(2*i), b/(2*j)))) for a in range(2*i+1)] for b in range(2*j+1)])
    m.grid('weave', P, np.array([[(u0+(u1-u0)*tri(a), v0+(v1-v0)*tri(b)) for a in range(2*i+1)] for b in range(2*j+1)]), col); return P


def cushion(m, c, w, d, h, region='wine', nx=6, ny=5, yaw=0., seed=1, col=1.):
    """A stuffed cushion, mattress or folded stack: full in the middle, thin at its seam."""
    if w < .75: nx, ny = max(nx, 8), max(ny, 6)
    s, t = (np.sin(np.linspace(-1, 1, k+1)*math.pi/2*.86)/math.sin(math.pi/2*.86) for k in (nx, ny)); S, T_ = np.meshgrid(s, t); G = np.random.default_rng(seed); q = np.clip((1-np.abs(S)**5)*(1-np.abs(T_)**5), 0, 1)**.5; b = 1+G.uniform(-.07, .07, S.shape); q = np.where((np.abs(S) > .999) | (np.abs(T_) > .999), 0, np.maximum(q, .30)); pinch = 1-.05*(1-np.abs(S)**2)*(np.abs(T_) == 1)-.0
    n = 1-.075*np.abs(S)**3*np.abs(T_)**3; X = S*w/2*(1-.04*(1-T_**2)*(np.abs(S) > .999))*n; Y = T_*d/2*pinch*n; R = np.array([[math.cos(yaw), math.sin(yaw)], [-math.sin(yaw), math.cos(yaw)]]); XY = np.stack([X, Y], -1)@R
    for z, fl in ((q*h*.74*b, False), (-np.minimum(q*2.6, 1)*h*.26, True)): lay(m, np.dstack((XY+np.array(c[:2]), z+c[2]+h*.26)), region, w, d, col, fl)


def drape(m, x0, x1, y0, y1, z, drop, region='stripe', n=8, seed=1, col=1., fold=1., out=1.):
    """A blanket over a bed: slack folds that run across the top from where it was pulled straight, deeper ones where it hangs at the sides and the foot (y0),
    and an edge with a thickness at the head."""
    G = np.random.default_rng(seed); w = x1-x0; a = np.array([0, .40, .78, 1.]); K = 9; X = np.r_[x0-out*(.012+.020*a[::-1]), np.linspace(x0+.025, x1-.025, K), x1+out*(.012+.020*a)]; Z = np.r_[z-.026-drop*a[::-1], z-.007, np.full(K-2, z), z-.007, z-.026-drop*a]
    y = np.linspace(y0, y1, n+1); s = np.abs(np.r_[a[::-1], np.zeros(K), a]); top = s == 0; P = np.empty((n+1, len(X), 3)); F = [(G.uniform(.15, .85), G.uniform(-.7, .7), G.uniform(.05, .09), G.uniform(.011, .021)) for _ in range(5)]
    def slack(x, v): t, u = (v-y0)/(y1-y0), (x-x0)/w-.5; return fold*sum(h*np.exp(-((t-c-k*u*.6)/q)**2)*np.clip(1.15-abs(2*u)**4, 0, 1) for c, k, q, h in F)
    q = 2*math.pi/G.uniform(.19, .26); ph = G.uniform(0, 6)
    for i, v in enumerate(y):
        e = np.sin(q*v+ph)+.4*np.sin(2.3*q*v+2*ph); P[i, :, 0] = X+np.sign(X-(x0+x1)/2)*np.abs(s)*e*.017*out; P[i, :, 1] = v; P[i, :, 2] = Z+np.where(top | (s == 0), slack(X, v), 0)+s*(.016*np.sin(.5*q*v+ph)+.009*e)
    wide = w+2*drop; lay(m, P, region, wide*.9, y1-y0, col); f = P[-1].copy(); g = f+np.array([0, .010, -.022]); lay(m, np.stack([f, g]), region, wide*.9, .04, np.asarray(col)*.9)
    if drop > .1 and region in ('wine', 'ochre', 'linen'):          # a plain cover is woven with stripes across its foot and its head, and hemmed: narrow lengths laid on it that follow its folds
        up = np.stack([np.sign(X-(x0+x1)/2)*(s > 0), np.zeros(len(X)), 1.*(s < .5)], -1)*.0035; at = lambda q: np.stack([np.interp(q, np.arange(n+1), P[:, j, k]) for j in range(len(X)) for k in range(3)]).reshape(len(X), 3)+up; other = {'wine': 'ochre', 'ochre': 'wine', 'linen': 'wine'}[region]
        for q, h, reg, c_ in ((.10, .10, region, .55), (.55, .34, other, .92), (1.02, .10, 'linen', .9), (n-1.55, .10, 'linen', .9), (n-1.30, .34, other, .92)): lay(m, np.stack([at(q), at(min(n-.02, q+h))]), reg, wide*.9, .05, np.asarray(col)*c_)
    f = P[0].copy(); mid = np.r_[np.zeros(4, bool), np.ones(K, bool), np.zeros(4, bool)]; u = (f[:, 0]-x0)/w; b1, b2 = f.copy(), f.copy(); e = np.sin(u*17+ph)
    b1[:, 1] -= .014+.010*e; b2[:, 1] -= .018+.020*e; b1[mid, 2] -= drop*.42; b2[mid, 2] -= drop*(.86+.05*e[mid]); b1[~mid, 2] = np.minimum(f[~mid, 2], z-drop*.42); b2[~mid, 2] = np.minimum(f[~mid, 2], z-drop*.84); lay(m, np.stack([b2, b1, f]), region, wide*.9, drop*.86, np.asarray(col)*.94)


def fringe(m, a, b, L=.05, n=16, region='ochre', down=(0, 0, -1.), lift=0.):
    """A row of twisted ends along a-b."""
    a, b, d = (np.asarray(v, float) for v in (a, b, down)); t = np.linspace(0, 1, n+1); G = np.random.default_rng(n); u0, v0, u1, v1 = CLOTH[region]
    for i in range(n):
        p, q = a+(b-a)*(t[i]+.12/n), a+(b-a)*(t[i+1]-.12/n); w = q-p; e = d*L*G.uniform(.85, 1.1)+w*G.uniform(-.2, .2); P = [p, q, (p+q)/2+w*.18+e, (p+q)/2-w*.18+e]; N = normal(P)
        for Q in ((P, P[::-1]) if lift == 0 else (P if N[2] > 0 else P[::-1],)): m.quad('cloth', *Q, [(u0+.02, v0+.1), (u0+.025, v0+.1), (u0+.025, v0+.13), (u0+.02, v0+.13)], .85)


# ---------------------------------------------------------------- Dres joinery
MADE = 'held tables, beds and seats are Saxhleel driftwood or Nordic; a Dres room needs a joiner\'s work'


def table(m, w, d, h, gems=True, n=3, stretcher=True, seed=1):
    boards(m, -w/2, w/2, -d/2, d/2, h-.045, h, n, seed=seed); x, y = w/2-.085, d/2-.085; g = h-.045
    for i in (-1, 1):
        for j in (-1, 1): leg(m, i*x, j*y, g, .038, (i*.012, j*.012), gem=((i, 0), (0, j)) if gems else ())
    for j in (-1, 1): apron(m, (-x*j, j*-y)[::1] if j > 0 else (x, y), (x, -y) if j > 0 else (-x, y), g, .20)
    apron(m, (x, -y), (x, y), g, .17); apron(m, (-x, y), (-x, -y), g, .17)
    if stretcher:
        for i in (-1, 1): wood(m, i*x-.018, i*x+.018, -y, y, .13, .19, col=.9, skip='sn')
        wood(m, -x, x, -.03, .03, .135, .185, col=.92, skip='we')


@piece('dres small table', 'small table', 'table', 'Dunmer', MADE, tops=[(.84, .44, .40)])
def _(m): table(m, .92, .84, .84)
@piece('dres work table', 'work table', 'table', 'Dunmer', MADE, tops=[(.84, .69, .40)])
def _(m): table(m, 1.42, .84, .84, n=4, seed=3)


def disc(m, r, z, t, n=5, sides=20, seed=1):
    """A round top of n boards, each its own shade, sawn to the circle, with a carved rim bent round it."""
    from shapely.geometry import Point, box
    G = np.random.default_rng(seed); C = Point(0, 0).buffer(r-.012, quad_segs=sides//4); q = np.linspace(-r, r, n+1); q[1:-1] += G.uniform(-.03, .03, n-1); A = np.linspace(0, math.tau, sides+1); v0, v1, _ = JOIN['jstep']
    for a, b in zip(q, q[1:]): plate(m, np.array(C.intersection(box(-r, a+.002, r, b-.002)).exterior.coords)[:-1], (0, 0, z-t/2-G.uniform(0, .0015)), (1, 0, 0), (0, 1, 0), t, col=G.uniform(.86, 1.), back=False)
    D = np.column_stack((np.cos(A), np.sin(A), A*0)); up = np.array([0, 0, 1.]); at = lambda i, k, h: D[i]*k+up*h
    for i in range(sides):
        j = i+1; u, w = i*math.tau*r/sides/2, j*math.tau*r/sides/2; m.quad('joiner', at(i, r, z-.055), at(j, r, z-.055), at(j, r, z-.008), at(i, r, z-.008), [(u, v0), (w, v0), (w, v1), (u, v1)], 1., [D[i], D[j], D[j], D[i]])
        m.quad('joiner', at(i, r, z-.008), at(j, r, z-.008), at(j, r-.014, z+.001), at(i, r-.014, z+.001), [(u, .02), (w, .02), (w, .03), (u, .03)], .95); m.quad('joiner', at(j, r, z-.055), at(i, r, z-.055), at(i, r-.06, z-.055), at(j, r-.06, z-.055), [(w, .02), (u, .02), (u, .05), (w, .05)], .6)


@piece('dres round table', 'round table', 'table', 'Dunmer', MADE, tops=[(.84, .40, .40)])
def _(m):
    h, r = .84, .60; disc(m, r, h, .034, seed=6)
    loft(m, [(0, 0, .10, .085, .085), (0, 0, .17, .085, .085), (0, 0, .19, .062, .062), (0, 0, .30, .056, .056), (0, 0, .46, .088, .088), (0, 0, .52, .092, .092), (0, 0, .60, .060, .060), (0, 0, .64, .080, .080), (0, 0, h-.05, .080, .080)], cap=False)
    F = [(.06, .17), (.06, .085), (.24, .055), (.34, 0), (.47, 0), (.47, .05), (.40, .075), (.30, .13), (.16, .20)]; B = [(.06, h-.05), (.06, h-.24), (.10, h-.22), (.20, h-.13), (.34, h-.095), (.46, h-.085), (.46, h-.05)]
    for k in range(4):
        a = math.pi/4+k*math.pi/2; U = (math.cos(a), math.sin(a), 0)
        for o in (F, B): plate(m, o, (0, 0, 0), U, (0, 0, 1), .046, col=.95)
        c = k*math.pi/2; n = (math.cos(c), math.sin(c), 0); stone(m, (n[0]*.0915, n[1]*.0915, .505), n, .022)
@piece('hall round table', 'fine round table', 'table', 'hall', 'as the hall\'s other tables', tops=[(.84, .40, .40)])
def _(m): PIECES['dres round table']['make'](m)


@piece('dres desk', 'desk', 'table', 'Dunmer', 'no desk is held but Nordic ones', tops=[(.82, .60, .30)])
def _(m):
    w, d, h = 1.26, .66, .82; boards(m, -w/2, w/2, -d/2, d/2, h-.032, h, 2, seed=5); x, y = w/2-.07, d/2-.07; g = h-.032
    for i in (-1, 1):
        for j in (-1, 1): leg(m, i*x, j*y, g, .032, (0, 0), gem=((0, j),) if j < 0 else ())
    wood(m, -x+.03, x-.03, -y-.018, y+.018, g-.13, g, skip='tns'); v0, v1, _ = JOIN['jdrawer']
    for i in range(3): a, b = -x+.035+i*(2*x-.07)/3, -x+.035+(i+1)*(2*x-.07)/3; c = (a+b)/2; m.quad('joiner', (a, -y-.018, g-.13), (b, -y-.018, g-.13), (b, -y-.018, g), (a, -y-.018, g), [(0, v0), (.125, v0), (.125, v1), (0, v1)]); wood(m, a+.004, a+.012, -y-.026, -y-.016, g-.125, g-.005, skip='n')
    m.quad('joiner', (x, y+.018, g-.13), (-x, y+.018, g-.13), (-x, y+.018, g), (x, y+.018, g), [(0, .02), (.6, .02), (.6, .085), (0, .085)]); apron(m, (-x, -y), (x, -y), g-.13, .13, strip='jstep')
    for i in (-1, 1): wood(m, i*x-.014, i*x+.014, -y, y, .12, .16, col=.9, skip='sn')
    wood(m, -x, x, y-.02, y+.01, .12, .16, col=.9, skip='we')


def dished(m, w, d, z, t=.034, dip=.022, col=1., nx=8):
    """A seat hollowed across its width, its ends lifted."""
    x = np.linspace(-w/2, w/2, nx+1); up = lambda q: z-dip+dip*(2*np.abs(q)/w)**2.2; o = .3; e = .008
    row = lambda y, dz: np.column_stack((x, np.full(nx+1, y), up(x)+dz)); R = [row(-d/2+e, -t), row(-d/2, -t+e), row(-d/2, -e), row(-d/2+e, 0), row(-d/2+d*.35, -.004), row(d/2-d*.35, -.004), row(d/2-e, 0), row(d/2, -e), row(d/2, -t+e), row(d/2-e, -t), row(-d/2+e, -t)]; run = np.r_[0, np.cumsum([np.linalg.norm(a[0]-b[0]) for a, b in zip(R, R[1:])])]
    for a, b, i in zip(R, R[1:], range(20)): m.grid('joiner', np.stack([a, b]), np.stack(np.broadcast_arrays((x/2+o)[None], (.01+run[i:i+2]/2.2)[:, None]), -1), col, smooth=i in (0, 2, 3, 4, 5, 6))
    for s in (-1, 1):
        q = np.array([r[0 if s < 0 else -1] for r in R[:-1]]); m.poly('joiner', q[::-1] if s < 0 else q, np.column_stack((q[:, 1]/2+.2, (q[:, 2]-z+.1)/2)), np.asarray(col)*.85)


@piece('dres stool', 'stool', 'seat', 'Dunmer', 'the held stool is a driftwood stump', front='+y', round=True)
def _(m):
    w, d, h = .46, .36, .46; dished(m, w, d, h); x, y = .155, .115
    for i in (-1, 1):
        for j in (-1, 1): leg(m, i*x, j*y, h-.05, .021, (i*.045, j*.035), .04)
    apron(m, (-x, -y), (x, -y), h-.045, .13, .02, strip='jstep'); apron(m, (x, y), (-x, y), h-.045, .13, .02, strip='jstep')
    for i in (-1, 1): wood(m, i*(x+.03)-.011, i*(x+.03)+.011, -y-.02, y+.02, .13, .165, col=.9, skip='sn')
    wood(m, -x-.03, x+.03, -.012, .012, .135, .162, col=.9, skip='we')


def gothic(w, h, steps=2, n=5):
    """The outline of a Dres back: a pointed crown rising from stepped shoulders."""
    s = [(-w/2, 0)]; a = .055*w; x, z = -w/2, h*.52
    for i in range(steps): s += [(x, z), (x+a, z)]; x += a; z += h*.055; 
    top = pointed(-2*x, h-z, .99, n)+[0, z]; L = s+list(map(tuple, top))[0:]; L += [(-p, q) for p, q in s[::-1]]; return np.array([p for i, p in enumerate(L) if i == 0 or math.dist(p, L[i-1]) > 1e-4])


def ribs(m, w, h, at, d=.012, wide=.022, n=6, col=1.1):
    """A raised pointed arch on a board."""
    A = pointed(w, h, .6, n); P = np.column_stack((A[:, 0], np.zeros(len(A)), A[:, 1]))+np.asarray(at, float); form.path(m, 'joiner', P, wide, d, (.03, .05), min(col, 1.), normal=(0, -1, 0))


@piece('dres chair', 'chair', 'seat', 'Dunmer', 'held chairs are Nordic', round=True)
def _(m):
    w, d, h = .48, .46, .45; dished(m, w, d-.02, h, .03, .014); x, y = .19, .175
    for i in (-1, 1): leg(m, i*x, -y, h-.04, .021, (i*.008, -.01), .04); loft(m, [(i*x, y+.02, 0, .026, .026), (i*x, y+.02, .05, .026, .026), (i*x, y+.016, .06, .018, .018), (i*x, y, h, .021, .021), (i*x, y+.05, .94, .019, .017), (i*x, y+.05, .94, .026, .024), (i*x, y+.052, .97, .026, .024), (i*x, y+.053, 1.02, .006, .006)])
    apron(m, (-x, -y), (x, -y), h-.04, .13, .02, strip='jstep')
    for i in (-1, 1): apron(m, (i*x, -y*i), (i*x, y*i), h-.04, .07, .018, strip='jstep'); wood(m, i*x-.009, i*x+.009, -y, y, .15, .18, col=.9, skip='sn')
    wood(m, -x, x, -.01, .01, .152, .176, col=.9, skip='we')
    G = gothic(2*x-.02, .62); tilt = np.array([0, .10, 1.]); tilt /= np.linalg.norm(tilt); plate(m, G, (0, y+.012, h+.03), (1, 0, 0), tilt, .02); q = Mesh(); ribs(q, .15, .40, (0, 0, .06), n=5)
    for s in (0,): m.add(q, (0, y+.000, h+.03))
    stone(m, (0, y+.035, h+.40), (0, -1, 0), .02)


def back_panels(m, x0, x1, z0, z1, y, n, kind='arch'):
    for a, b in zip(np.linspace(x0, x1, n+1), np.linspace(x0, x1, n+1)[1:]): panel(m, kind, a+.012, b-.012, z0, z1, y)
    for a in np.linspace(x0, x1, n+1): wood(m, a-.02, a+.02, y-.014, y+.012, z0-.01, z1+.01, skip='nbt', c=.006)


@piece('dres settle', 'back bench', 'seat', 'Dunmer', 'the held bench with a back is driftwood', spots=2)
def _(m):
    w, h = 1.48, .45
    for s in (-1, 1):
        x = s*(w/2-.02); E = [(-.27, 0), (-.17, 0), (-.13, .06), (.10, .06), (.14, 0), (.26, 0), (.26, 1.16), (.22, 1.21), (.18, 1.16), (.155, .74), (-.18, .70), (-.27, .64)]; plate(m, E, (x, 0, 0), (0, 1, 0), (0, 0, 1), .04); stone(m, (x+s*.021, -.20, .50), (s, 0, 0), .018); wood(m, x-.03, x+.03, -.285, .17, .665+.0, .70, c=.008)
    boards(m, -w/2+.04, w/2-.04, -.25, .20, h-.035, h, 2, ends=False, seed=4); wood(m, -w/2+.04, w/2-.04, .185, .215, h, 1.10, skip='bt', col=.86); back_panels(m, -w/2+.06, w/2-.06, h+.07, 1.02, .182, 4, 'arch'); wood(m, -w/2+.03, w/2-.03, .165, .225, 1.02, 1.10, 'jfret'); wood(m, -w/2+.01, w/2-.01, .150, .235, 1.10, 1.125)
    apron(m, (-w/2+.04, -.225), (w/2-.04, -.225), h-.035, .15, .022); cushion(m, (-.36, -.03, h), .62, .40, .06, 'wine', 6, 4, seed=2); cushion(m, (.36, -.03, h), .62, .40, .055, 'wine', 6, 4, seed=5)


@piece('dres bench', 'bench', 'seat', 'Dunmer', 'the held bench is driftwood', spots=2)
def _(m):
    w, d, h = 1.52, .34, .46; boards(m, -w/2, w/2, -d/2, d/2, h-.038, h, 2, seed=8); x, y = w/2-.16, d/2-.055
    for i in (-1, 1):
        for j in (-1, 1): leg(m, i*x, j*y, h-.038, .024, (i*.03, j*.03), .045)
        wood(m, i*x-.012, i*x+.012, -y, y, .13, .165, col=.9, skip='sn')
    apron(m, (-x, -y), (x, -y), h-.038, .14, .02); apron(m, (x, y), (-x, y), h-.038, .14, .02); wood(m, -x, x, -.013, .013, .135, .162, col=.9, skip='we')


def carcass(m, w, d, z0, z1, t=.03, back=True, col=1.):
    for s in (-1, 1): wood(m, s*(w/2)-t*(s > 0), s*(w/2)+t*(s < 0), -d/2, d/2, z0, z1, skip='bt', col=col)
    if back: wood(m, -w/2+t, w/2-t, d/2-.02, d/2, z0, z1, skip='webtn', col=np.asarray(col)*.72)


def crown(m, w, d, z, stone_=True, strip='jfret'):
    """A cornice of three steps with a carved band."""
    wood(m, -w/2-.005, w/2+.005, -d/2-.008, d/2, z, z+.065, strip, skip='n'); wood(m, -w/2-.022, w/2+.022, -d/2-.026, d/2, z+.065, z+.088, skip='n'); wood(m, -w/2-.04, w/2+.04, -d/2-.044, d/2, z+.088, z+.118, skip='n')


def plinth(m, w, d, h=.09):
    for x in (-w/2+.04, w/2-.04): loft(m, [(x, -d/2+.035, 0, .05, .045), (x, -d/2+.035, h*.5, .05, .045), (x, -d/2+.035, h*.5, .042, .038), (x, -d/2+.035, h, .042, .038)]); loft(m, [(x, d/2-.04, 0, .045, .04), (x, d/2-.04, h, .045, .04)])
    apron(m, (-w/2+.07, -d/2+.02), (w/2-.07, -d/2+.02), h+.02, h+.0, .018, strip='jplain')


def cupboard(m, w, d, z0, z1, n=2, kind='arch', y=None):
    y = -d/2 if y is None else y; X = np.linspace(-w/2+.03, w/2-.03, n+1)
    for a, b in zip(X, X[1:]): wood(m, a+.004, b-.004, y-.006, y+.016, z0+.004, z1-.004, skip='nsbt'); panel(m, kind, a+.004, b-.004, z0+.004, z1-.004, y-.006); s = -1 if a < 0 else 1; k = b-.022 if a < -.01 else a+.022; round_(m, (k, y-.004, (z0+z1)/2), (k, y-.026, (z0+z1)/2), .009, 6, 'bronze')


def drawers(m, x0, x1, z0, z1, y, cols, rows=1):
    v0, v1, _ = JOIN['jdrawer']; G = np.random.default_rng(int(cols*7+rows))
    for r in range(rows):
        a, b = z0+(z1-z0)*r/rows, z0+(z1-z0)*(r+1)/rows; o = G.integers(0, 8)/8; m.quad('joiner', (x0, y, a), (x1, y, a), (x1, y, b), (x0, y, b), [(o, v0), (o+cols/8, v0), (o+cols/8, v1), (o, v1)])


def shelves(m, w, d, Z, t=.024, y0=None, lip=True):
    for z in Z: wood(m, -w/2+.03, w/2-.03, -d/2+.012 if y0 is None else y0, d/2-.02, z-t, z, skip='wen', c=.005)


@piece('dres dresser', 'open shelf', 'shelf', 'Dunmer', 'held shelves are driftwood or Nordic', tops=[(.86, .46, .15, .0), (1.20, .46, .125, .03), (1.52, .46, .125, .03), (1.945, .47, .14, .0)])
def _(m):
    w, d = 1.04, .42; plinth(m, w, d); carcass(m, w, d, .09, .84); wood(m, -w/2+.03, w/2-.03, -d/2+.004, d/2-.02, .09, .84, skip='webtn', col=.5); cupboard(m, w, d, .11, .66, 2, 'arch'); drawers(m, -w/2+.03, w/2-.03, .67, .82, -d/2-.004, 4); wood(m, -w/2+.03, w/2-.03, -d/2-.008, -d/2+.01, .655, .672, skip='nwe')
    wood(m, -w/2-.018, w/2+.018, -d/2-.024, d/2, .835, .86); q = Mesh(); carcass(q, w-.04, d-.08, .86, 1.83, .028); shelves(q, w-.04, d-.08, (1.20, 1.52)); m.add(q, (0, .04, 0)); q = Mesh(); crown(q, w-.03, d-.07, 1.827); m.add(q, (0, .035, 0))
    A = pointed(w-.13, .10, .97, 5)+[0, 1.72]; g = np.r_[[(-w/2+.045, 1.72)], A, [(w/2-.045, 1.72), (w/2-.045, 1.83), (-w/2+.045, 1.83)]]; plate(m, g, (0, -d/2+.092, 0), (1, 0, 0), (0, 0, 1), .018)
    for s in (-1, 1): stone(m, (s*(w/2-.035), -d/2+.078, 1.775), (0, -1, 0), .012)


@piece('dres drawer shelf', 'drawer shelf', 'shelf', 'Dunmer', 'nothing held has an apothecary\'s drawers', tops=[(.90, .54, .16, .0), (1.52, .52, .12, .03), (1.80, .52, .12, .03), (2.215, .54, .14, .0)])
def _(m):
    w, d = 1.22, .44; plinth(m, w, d); carcass(m, w, d, .09, .875); wood(m, -w/2+.03, w/2-.03, -d/2+.004, d/2-.02, .09, .875, skip='webtn', col=.5); cupboard(m, w, d, .11, .86, 3, 'square'); wood(m, -w/2-.02, w/2+.02, -d/2-.026, d/2, .872, .90)
    q = Mesh(); carcass(q, w-.04, d-.09, .90, 2.10, .028); wood(q, -w/2+.05, w/2-.05, -.17, .16, .90, 1.24, skip='webtn', col=.5); drawers(q, -w/2+.048, w/2-.048, .905, 1.235, -.174, 8, 3); shelves(q, w-.04, d-.09, (1.26, 1.52, 1.80)); wood(q, -.014, .014, -.17, .15, 1.24, 2.10, skip='btn'); m.add(q, (0, .045, 0)); q = Mesh(); crown(q, w-.03, d-.08, 2.097); m.add(q, (0, .04, 0))


@piece('dres lattice shelf', 'scroll shelf', 'shelf', 'Dunmer', 'nothing held keeps papers but Nordic bookcases', tops=[(.84, .52, .16, .0), (1.945, .54, .15, .0)])
def _(m):
    w, d = 1.16, .42; plinth(m, w, d); carcass(m, w, d, .09, .82); wood(m, -w/2+.03, w/2-.03, -d/2+.004, d/2-.02, .09, .82, skip='webtn', col=.5); cupboard(m, w, d, .11, .80, 2, 'square'); wood(m, -w/2-.018, w/2+.018, -d/2-.024, d/2, .815, .84)
    q = Mesh(); carcass(q, w-.04, d-.08, .84, 1.83, .028); wood(q, -w/2+.05, w/2-.05, -.145, .15, .84, 1.83, skip='webtn', col=.35); cupboard(q, w-.04, d-.08, 1.20, 1.80, 2, 'lattice', y=-.150); m.add(q, (0, .04, 0)); q = Mesh(); crown(q, w-.03, d-.07, 1.827, strip='jteal'); m.add(q, (0, .035, 0))
    wood(m, -w/2+.05, w/2-.05, -.12, .10, 1.008, 1.022, skip='wen', c=.003)


@piece('dres sideboard', 'long shelf', 'shelf', 'Dunmer', 'the held long shelf is driftwood', tops=[(.20, .88, .16, .0), (.56, .88, .16, .0), (.93, .90, .18, .0)])
def _(m):
    w, d = 1.86, .44
    for i in (-1, 0, 1):
        for j in (-1, 1): x = i*(w/2-.05); loft(m, [(x, j*.17, 0, .036, .036), (x, j*.17, .05, .036, .036), (x, j*.17, .05, .028, .028), (x, j*.17, .82, .028, .028), (x, j*.17, .82, .034, .034), (x, j*.17, .90, .034, .034)], cap=False); 
        for j in (-1,): stone(m, (i*(w/2-.05), j*.198, .74), (0, j, 0), .012)
    for z in (.20, .56): boards(m, -w/2+.02, w/2-.02, -.19, .19, z-.028, z, 2, ends=False, seed=int(z*10))
    boards(m, -w/2-.01, w/2+.01, -d/2, d/2, .895, .93, 3, seed=2)
    for a, b in ((-w/2+.05, 0), (0, w/2-.05)): apron(m, (a+.03, -.17), (b-.03, -.17), .895, .18, .02)
    for i in (-1, 1): apron(m, (i*(w/2-.05), -.15*i), (i*(w/2-.05), .15*i), .895, .09, .02)
    wood(m, -w/2+.05, w/2-.05, .175, .19, .20, .86, skip='webt', col=.7)


def chest(m, w, d, h, kind='square', n=2, straps=False, paint=None):
    mat, col = ('boards', paint) if paint is not None else ('joiner', 1.); b = h-.12; t = .035
    for i in (-1, 1):
        for j in (-1, 1): x, y = i*(w/2-.035), j*(d/2-.035); loft(m, [(x, y, 0, .046, .046), (x, y, .035, .046, .046), (x, y, .035, .038, .038), (x, y, b, .038, .038)], mat, col, False)
    wood(m, -w/2+.03, w/2-.03, -d/2+.014, d/2-.014, .055, b, col=np.asarray(col)*.97, skip='t', mat=mat); X = np.linspace(-w/2+.07, w/2-.07, n+1)
    if paint is None:
        for a, c in zip(X, X[1:]): panel(m, kind, a, c, .11, b-.03, -d/2+.0125)
        for s in (-1, 1): panel(m, kind, -d/2+.075, d/2-.075, .11, b-.03, -(w/2-.0285), n=(s, 0))
    for y in ((-1, 1) if paint is None else (-1,)): wood(m, -w/2+.03, w/2-.03, min(y*(d/2-.012), y*(d/2-.0)), max(y*(d/2-.012), y*d/2), .055, .105, 'jteal' if paint is None else 'jfret', skip='b')
    if paint is not None:
        for x in (-w*.27, w*.27): wood(m, x-.13, x+.13, -d/2+.004, -d/2+.018, .15, b-.06, 'jteal', skip='n', c=.003); wood(m, x-.09, x+.09, -d/2-.001, -d/2+.018, .20, b-.11, 'jteal', skip='n', c=.003)
    z = b+.003; wood(m, -w/2-.012, w/2+.012, -d/2-.014, d/2+.004, z, z+.05, None if paint is not None else 'jfret', col, mat=mat); wood(m, -w/2+.012, w/2-.012, -d/2+.01, d/2-.018, z+.05, z+.085, None, np.asarray(col)*.96, mat=mat, skip='b'); wood(m, -w/2+.05, w/2-.05, -d/2+.048, d/2-.055, z+.085, h, None, np.asarray(col)*.93, mat=mat, skip='b')
    if straps:
        for x in ((-w*.30, w*.30) if w < 1.2 else (-w*.33, 0, w*.33)): strap(m, x-.024, x+.024, -d/2-.02, -d/2+.02, .06, z+.055); strap(m, x-.024, x+.024, -d/2-.016, d/2+.008, z+.052, z+.056); strap(m, x-.024, x+.024, -d/2+.006, d/2-.014, z+.05, z+.089); strap(m, x-.024, x+.024, -d/2+.044, d/2-.05, z+.085, h+.003)
        for s in (-1, 1): strap(m, min(s*(w/2-.10), s*(w/2+.004)), max(s*(w/2-.10), s*(w/2+.004)), -d/2-.006, -d/2+.03, .07, .11); strap(m, min(s*(w/2-.10), s*(w/2+.004)), max(s*(w/2-.10), s*(w/2+.004)), -d/2-.006, -d/2+.03, b-.05, b-.012)
    y = -d/2-(.022 if straps else .016); plate(m, [(-.045, .045), (.045, .045), (.045, -.03), (0, -.075), (-.045, -.03)], (0, y, b+.0), (1, 0, 0), (0, 0, 1), .008, 'bronze', back=False); round_(m, (0, y-.003, b-.012), (0, y-.014, b-.012), .012, 6, 'bronze')
    for s in (-1, 1): form.path(m, 'bronze', [(s*(w/2-.002), -.07, b*.62), (s*(w/2+.022), -.06, b*.58), (s*(w/2+.026), 0, b*.55), (s*(w/2+.022), .06, b*.58), (s*(w/2-.002), .07, b*.62)], .012, .010, normal=(s, 0, 0))


CH = dict(lid=.6)
@piece('dres carved chest', 'household chest', 'container', 'Dunmer', 'held chests are Nordic or driftwood', tops=[(.60, .42, .17)], **CH)
def _(m): chest(m, 1.0, .50, .60)
@piece('dres strapped chest', 'strong chest', 'container', 'any', 'a chest for money and seized goods has to look it', tops=[(.60, .42, .17)], **CH)
def _(m): chest(m, 1.0, .52, .60, straps=True)
@piece('reed painted chest', 'reed chest', 'container', 'Saxhleel', 'the held driftwood chest is kept in poor homes; a family\'s good chest is painted', tops=[(.56, .40, .17)], **CH)
def _(m): chest(m, .96, .50, .56, paint=(.17, .50, .56))


def bedding(m, w, y0, y1, z, region='stripe', pillows=1, seed=1, base='linen'):
    cushion(m, (0, (y0+y1)/2, z), w, y1-y0, .15, base, 6, 6, seed=seed); a = y0-.004; drape(m, -w/2, w/2, a, y1-.54, z+.160, .16, region, 8, seed, 1., 1., -.2); drape(m, -w/2+.004, w/2-.004, y1-.64, y1-.49, z+.182, .13, 'linen', 2, seed+1, 1., .2, -.1)
    for i in range(pillows): x = 0 if pillows == 1 else (i-.5)*w*.48; cushion(m, (x, y1-.21, z+.135), min(.58, w/pillows*.92), .34, .13, 'linen', 6, 5, .06*(-1)**i, seed+i)
    cushion(m, (.04, y1-.35, z+.185), .36, .22, .11, 'wine' if region != 'wine' else 'ochre', 5, 4, -.08, seed+3)


def dres_bed(m, w, pillows, region, seed):
    L = 2.06; x, y = w/2-.035, L/2-.035; top = 1.30 if pillows == 1 else 1.42
    for i in (-1, 1): loft(m, [(i*x, y, 0, .044, .040), (i*x, y, .06, .044, .040), (i*x, y, .06, .035, .033), (i*x, y, .98, .033, .031), (i*x, y, .98, .042, .038), (i*x, y, 1.01, .042, .038), (i*x, y, 1.01, .034, .031), (i*x, y, 1.035, .034, .031), (i*x, y, 1.12, .006, .006)]); loft(m, [(i*x, -y, 0, .044, .040), (i*x, -y, .06, .044, .040), (i*x, -y, .06, .034, .033), (i*x, -y, .56, .032, .031), (i*x, -y, .56, .041, .038), (i*x, -y, .59, .041, .038), (i*x, -y, .59, .032, .031), (i*x, -y, .67, .006, .006)]); stone(m, (i*x, -y-.033, .47), (0, -1, 0), .015); wood(m, i*x-.014, i*x+.014, -y, y, .20, .36, 'jfret', skip='sn')
    wood(m, -x, x, -y-.014, -y+.014, .20, .36, 'jfret', skip='we'); P = [(-x+.03, .36), (-x+.03, .49)]+list(map(tuple, pointed(2*x-.10, .07, .97, 5)+[0, .49]))+[(x-.03, .49), (x-.03, .36)]; plate(m, P, (0, -y, 0), (1, 0, 0), (0, 0, 1), .022)
    G = gothic(2*x-.05, top-.30, 3, 7); plate(m, G, (0, y+.004, .30), (1, 0, 0), (0, 0, 1), .03); form.path(m, 'joiner', np.column_stack((G[7:-7, 0]*.985, np.full(len(G)-14, y+.004), G[7:-7, 1]+.292)), .035, .024, (.03, .06), normal=(0, -1, 0)); W = .30 if pillows == 1 else .36
    for s in ((0,) if pillows == 1 else (-.62, .62)): ribs(m, W, top-.78, (s*W, y-.011, .56), .012, .026, 6)
    if pillows == 1: ribs(m, W*.55, top-.92, (0, y-.011, .56), .009, .018, 5)
    for s in (-1, 1): stone(m, (s*(x-.15), y-.011, .80), (0, -1, 0), .017)
    stone(m, (0, y-.011, top-.13), (0, -1, 0), .02); wood(m, -x+.02, x-.02, -y+.02, y-.02, .30, .33, col=.6, skip='nswe'); bedding(m, 2*x-.05, -y+.045, y-.035, .33, region, pillows, seed)


BED = dict(sides='x')
@piece('dres bed', 'sleeping pallet', 'bed', 'Dunmer', 'held beds are pallets or Nordic', front='+x', **BED)
def _(m): dres_bed(m, .94, 1, 'stripe', 3)
@piece('dres wine bed', 'sleeping pallet', 'bed', 'Dunmer', 'held beds are pallets or Nordic', front='+x', **BED)
def _(m): dres_bed(m, .94, 1, 'wine', 11)
@piece('dres low bed', 'low bed', 'bed', 'any', 'servants, lodgers and apprentices sleep plainer', front='+x', **BED)
def _(m):
    w, L = .90, 2.02; x, y = w/2-.035, L/2-.035
    for i in (-1, 1): leg(m, i*x, y, .74, .032, foot=.05); leg(m, i*x, -y, .42, .032, foot=.05); wood(m, i*x-.014, i*x+.014, -y, y, .19, .32, skip='sn')
    wood(m, -x, x, -y-.014, -y+.014, .19, .36, 'jstep', skip='we'); P = [(-x, .40), (-x, .70)]+list(map(tuple, pointed(2*x-.12, .08, .97, 5)+[0, .70]))+[(x, .70), (x, .40)]; plate(m, P, (0, y, 0), (1, 0, 0), (0, 0, 1), .024); stone(m, (0, y-.013, .70), (0, -1, 0), .016); wood(m, -x+.02, x-.02, -y+.02, y-.02, .27, .30, col=.6, skip='nswe'); bedding(m, 2*x-.05, -y+.03, y-.025, .30, 'ochre', 1, 6)


# ---------------------------------------------------------------- marsh families
MARSH = 'the King of the Murkmire piece was tried first and is kept in some homes; these share the poles and cord of the house itself'
def rack_top(m, x0, x1, y0, y1, z, r=.022, seed=1, along='y'):
    G = np.random.default_rng(seed); L = x1-x0; n = max(4, round(L/(2.05*r))); 
    for i in range(n): x = x0+(i+.5)*L/n; q = r*G.uniform(.9, 1.06); round_(m, (x+G.uniform(-.004, .004), y0-G.uniform(0, .02), z-r), (x, y1+G.uniform(0, .02), z-r), q, 6, 'beam', G.uniform(.8, 1.))


def poletable(m, w, d, h, seed=1):
    rack_top(m, -w/2+.02, w/2-.02, -d/2+.02, d/2-.02, h, .023, seed); z = h-.075; x, y = w/2-.12, d/2-.11; r = .026
    for j in (-1, 1): round_(m, (-w/2+.01, j*y, z), (w/2-.01, j*y, z), .025, 7)
    for i in (-1, 1):
        for j in (-1, 1): a, b = np.array([i*(x+.05), j*(y+.05), 0]), np.array([i*(x-.01), j*(y-.02), h-.05]); round_(m, a, b, r*1.1, 7, r1=r); lash(m, (i*(x-.008), j*(y-.01), z), b-a, r*1.5, .07); lash(m, (i*(x+.03), j*(y+.03), .25), b-a, r*1.2, .045); f = b+(a-b)*.52; round_(m, f, (i*(x-.22), j*y, z-.015), .015, 5)
        round_(m, (i*(x+.036), -y-.08, .25), (i*(x+.036), y+.08, .25), .019, 6)
    round_(m, (-x-.08, 0, .27), (x+.08, 0, .27), .019, 6)
    for i in (-1, 1): lash(m, (i*(x+.036), 0, .262), (1, 0, 0), .024, .045)


@piece('reed small table', 'small table', 'table', 'Saxhleel', MARSH, tops=[(.80, .43, .38)])
def _(m): poletable(m, .92, .82, .80)
@piece('reed work table', 'work table', 'table', 'Saxhleel', MARSH, tops=[(.80, .68, .38)])
def _(m): poletable(m, 1.42, .82, .80, 4)


def woven(m, c, prof, n=12, squash=1., mat='joiner', col=1., step=.045):
    """Basket work: a cord of twisted reed laid round and round, each turn standing a little proud."""
    P = np.array(prof, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = max(1, round(d[-1]/step)); t = np.linspace(0, d[-1], k+1); R, Z = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1]); A = np.linspace(0, math.tau, n+1); v0, v1, _ = JOIN['jlash']; G = np.random.default_rng(k); D = np.stack([np.cos(A), np.sin(A)*squash], -1)
    for i in range(k):
        g = np.array([R[i+1]-R[i], Z[i+1]-Z[i]]); g /= np.linalg.norm(g); o = np.array([g[1], -g[0]]); q = np.array([(R[i], Z[i]), (R[i+1], Z[i+1])]); X = np.stack([np.column_stack((c[0]+D[:, 0]*a, c[1]+D[:, 1]*a, np.full(n+1, c[2]+z))) for a, z in q]); u = np.linspace(0, max(1, round(math.tau*R[i:i+2].max()*1.2, 1)), n+1)+G.random(); N = []
        for s_ in (-.55, .55): w = o+g*s_; w /= np.linalg.norm(w); N.append(np.column_stack((D[:, 0]*w[0], D[:, 1]*w[0], np.full(n+1, w[1]))))
        tone = np.asarray(col)*G.uniform(.84, 1.)
        for j in range(n): m.quad(mat, X[0, j], X[0, j+1], X[1, j+1], X[1, j], [(u[j], v0+.001), (u[j+1], v0+.001), (u[j+1], v1-.001), (u[j], v1-.001)], tone, [N[0][j], N[0][j+1], N[1][j+1], N[1][j]])
def coil(m, c, R, z, r=.014, n=12, squash=1.):
    """A rope of twisted reed round a rim."""
    A = np.linspace(0, math.tau, n+1); B = np.linspace(0, math.tau, 6); v0, v1, _ = JOIN['jlash']; P = np.stack([np.stack([c[0]+(R+r*np.cos(b))*np.cos(A), c[1]+(R+r*np.cos(b))*np.sin(A)*squash, np.full(n+1, c[2]+z+r*np.sin(b))], -1) for b in B]); UV = np.stack(np.broadcast_arrays(np.linspace(0, round(math.tau*R*1.4, 1), n+1)[None], np.linspace(v0+.002, v1-.002, 6)[:, None]), -1); m.grid('joiner', P, UV, .95)


@piece('reed stool', 'stool', 'seat', 'Saxhleel', 'the held stump is kept beside fires; a coiled drum is light enough to carry to the fire', front='+y', round=True)
def _(m):
    h, n = .44, 12; woven(m, (0, 0, 0), [(.178, .0), (.192, .03), (.186, .12), (.170, .23), (.176, .35), (.192, .415), (.186, .435), (.03, .445), (0, .446)], n); coil(m, (0, 0, 0), .186, .012, .013, n)
    prof = [(.186, .02), (.194, .035), (.189, .12), (.174, .23), (.180, .35), (.196, .415), (.190, .436)]
    for i in range(8):          # split cane stitched over the coils, leaning as it climbs
        A = [math.tau*(i+.5)/8+.55*z for _, z in prof]
        form.path(m, 'joiner', [((q-.009)*math.cos(a), (q-.009)*math.sin(a), z) for (q, z), a in zip(prof, A)], .014, .006, JOIN['jlash'][:2], col=1.3, normal=[(math.cos(a), math.sin(a), 0) for a in A])
    u0, v0, u1, v1 = PLAIT; t = np.linspace(0, math.tau, n+1); C = lambda q, z: [np.array([q*math.cos(a), q*math.sin(a), z]) for a in t]; uv = lambda q: [((u0+u1)/2+q*math.cos(a)*.7, (v0+v1)/2+q*math.sin(a)*.55) for a in t]
    m.grid('weave', np.array([C(.150, .4475), C(.075, .4495), C(.001, .450)]), np.array([uv(.150), uv(.075), uv(.001)]), .95); [round_(m, p, q, .008, 4, 'cloth', (.55, .20, .16), ends=False) for R in (C(.153, .448),) for p, q in zip(R, R[1:])]


@piece('reed round table', 'round table', 'table', 'Saxhleel', MARSH, tops=[(.80, .38, .38)])
def _(m):
    h, n = .80, 9          # canes crossed about a waist and bound there, a plaited top inside a coiled rim
    for s_ in (1, -1):
        for k in range(n):
            a = math.tau*k/n+(.17 if s_ < 0 else 0); b = a+s_*math.tau*.36; r = .40+(.012 if s_ > 0 else -.012); round_(m, (r*math.cos(a), r*math.sin(a), 0), (r*math.cos(b), r*math.sin(b), h-.05), .016, 6, col=.88+.12*(k % 3)/2)
    coil(m, (0, 0, 0), .405, .055, .017, 16); coil(m, (0, 0, 0), .20, .375, .022, 14); coil(m, (0, 0, 0), .42, h-.065, .018, 16)
    N = 20; u0, v0, u1, v1 = PLAIT; t = np.linspace(0, math.tau, N+1); C = lambda q, z: [np.array([q*math.cos(a), q*math.sin(a), z]) for a in t]; uv = lambda q: [((u0+u1)/2+(u1-u0)*.5*q/.56*math.cos(a), (v0+v1)/2+(v1-v0)*.5*q/.56*math.sin(a)) for a in t]
    woven(m, (0, 0, 0), [(.42, h-.05), (.555, h-.035), (.575, h-.01)], N); woven(m, (0, 0, h), [(.556, -.004), (.030, 0)], N, step=.044); m.poly('joiner', [[.034*math.cos(a), .034*math.sin(a), h+.0005] for a in t[:-1]], np.column_stack((np.cos(t[:-1])*.01+.3, np.sin(t[:-1])*.01+sum(JOIN['jlash'][:2])/2)), .8); coil(m, (0, 0, 0), .565, h-.012, .017, N)          # coiled out from its middle as a basket is


@piece('reed shelf', 'open shelf', 'shelf', 'Saxhleel', MARSH, tops=[(.30, .42, .17), (.72, .42, .17), (1.12, .42, .17), (1.50, .42, .17)])
def _(m):
    w, d = 1.0, .42; x, y = w/2-.05, d/2-.04
    for i in (-1, 1):
        for j in (-1, 1): round_(m, (i*x, j*(y+.01), 0), (i*x*.985, j*y, 1.62+.05*(i*j)), .026, 7, r1=.021)
    for z in (.30, .72, 1.12, 1.50):
        for i in (-1, 1): round_(m, (i*x, -d/2, z-.05), (i*x, d/2, z-.05), .018, 6); [lash(m, (i*x*.99, j*y, z-.05), (0, 0, 1), .03, .05) for j in (-1, 1)]
        for k, (a, b) in enumerate(((-.19, -.066), (-.062, .062), (.066, .19))): wood(m, -w/2+.0+.012*k, w/2-.01*k, a, b, z-.028, z, mat='boards', col=.82+.06*k, c=.006)
    round_(m, (-x, y, .36), (x, y, 1.08), .015, 5)


@piece('reed long shelf', 'long shelf', 'shelf', 'Saxhleel', MARSH, tops=[(.22, .86, .17), (.58, .86, .17), (.94, .86, .17)])
def _(m):
    w, d = 1.84, .44; x, y = w/2-.06, d/2-.05
    for i in (-1, 0, 1):
        for j in (-1, 1): round_(m, (i*x, j*y, 0), (i*x, j*y, 1.0+.03*i), .027, 7, r1=.023); [lash(m, (i*x, j*y, z-.045), (0, 0, 1), .031, .05) for z in (.22, .58, .94)]
        for z in (.22, .58, .94): round_(m, (i*x, -d/2, z-.045), (i*x, d/2, z-.045), .018, 6)
    for z in (.22, .58, .94):
        for k, (a, b) in enumerate(((-.20, -.07), (-.066, .066), (.07, .20))): wood(m, -w/2+.01*k, w/2-.012*k, a, b, z-.026, z, mat='boards', col=.8+.06*k, c=.006)


def reed_bed(m, dye, seed):
    """Lashed poles, a slung rack, a thick mattress of plaited rush bound at its edges, a linen sheet, a plaited bolster and one good blanket."""
    w, L = .88, 2.00; x, y = w/2-.05, L/2-.06
    for i in (-1, 1):
        for j in (-1, 1): h = .78 if j > 0 else .44; round_(m, (i*x, j*y, 0), (i*(x+.004), j*(y+.01), h), .031, 8, r1=.026); lash(m, (i*x, j*y, .255), (0, 0, 1), .036, .11)
        round_(m, (i*x, -L/2-.01, .255), (i*x, L/2+.01, .25), .028, 8, r1=.025); lash(m, (i*(x+.003), y+.006, .70), (0, 0, 1), .031, .05); lash(m, (i*(x+.003), y+.006, .46), (0, 0, 1), .031, .04); lash(m, (i*x, -y, .38), (0, 0, 1), .031, .05)
    for z, j, q in ((.225, -1, .025), (.225, 1, .025), (.70, 1, .024), (.46, 1, .020), (.38, -1, .022)): round_(m, (-w/2-.03, j*(y+.005), z), (w/2+.03, j*(y+.005), z+.006), q, 7)
    f = lambda k: k/6; P = np.array([[(-x+.02+(2*x-.04)*f(a), y+.004+.010*math.sin(2.6*a), .47+.22*b/2) for a in range(7)] for b in range(3)]); u0, v0, u1, v1 = PLAIT; uv = np.array([[(u0+(u1-u0)*abs((a/3+2) % 2-1), v0+(v1-v0)*b/2*.6) for a in range(7)] for b in range(3)])          # a plaited panel between the head poles
    m.grid('weave', P, uv, .86); m.grid('weave', P+[0, .006, 0], uv, .7, flip=True); [round_(m, (-x-.03, q, .272), (x+.03, q+.01*(k % 2), .272), .015, 5) for k, q in enumerate(np.linspace(-y+.07, y-.07, 9))]
    a, b, z0, z1 = w/2-.075, y-.045, .286, .372          # the mattress: sides that bulge, a bound edge, a plaited top that dips where they lie
    ring = lambda q, z: [(-a+q, -b+q, z), (0, -b+q-.006, z), (a-q, -b+q, z), (a-q+.006, -b/3, z), (a-q+.006, b/3, z), (a-q, b-q, z), (0, b-q, z), (-a+q, b-q, z), (-a+q-.006, b/3, z), (-a+q-.006, -b/3, z), (-a+q, -b+q, z)]
    R = np.array([ring(.022, z0), ring(-.004, (z0+z1)/2), ring(.014, z1)]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R[1], axis=0), axis=1))]; m.grid('weave', R, np.array([[(u0+(u1-u0)*abs((v/.33+1) % 2-1), v0+(v1-v0)*k*.10) for v in s] for k in range(3)]), .82)
    for p, q in zip(R[2], R[2][1:]): round_(m, p, q, .010, 5, 'cloth', (.62, .48, .30), ends=False)
    matting(m, -a+.012, a-.012, -b+.012, b-.012, z1+.004, lambda s_, t: .012*(1-(2*s_-1)**2)-.010*math.exp(-((t-.5)/.22)**2), .0, seed, .96)
    drape(m, -a-.002, a+.002, b-.80, b-.30, z1+.018, .06, 'linen', 4, seed+2, .96, .25); drape(m, -a-.008, a+.008, -b-.012, b-.72, z1+.042, .125, dye, 8, seed)
    c, t = np.array([0, b-.155, z1+.073]), np.linspace(0, math.tau, 11); H = [(-.335, .030), (-.325, .056), (-.18, .068), (0, .064), (.18, .068), (.325, .056), (.335, .030)]          # the bolster, plaited round and tied at its ends
    m.grid('weave', np.array([[c+[h, q*math.cos(g), q*math.sin(g)*.92] for h, q in H] for g in t]), np.array([[(u0+(u1-u0)*abs((k/2+1) % 2-1), v0+(v1-v0)*abs((g/5+1) % 2-1)) for k in range(7)] for g in range(11)]), .98, flip=True)
    for i in (-1, 1):
        for p, q in zip(t, t[1:]): m.tris('weave', [c+[i*.335, 0, 0], c+[i*.335, .030*math.cos(p), .028*math.sin(p)], c+[i*.335, .030*math.cos(q), .028*math.sin(q)]][::i], [(u0+.01, v0), (u0+.02, v0), (u0+.02, v0+.01)], .6)
        lash(m, c+[i*.27, 0, 0], (1, 0, 0), .060, .025)


@piece('reed bed', 'sleeping pallet', 'bed', 'Saxhleel', MARSH, front='+x', **BED)
def _(m): reed_bed(m, 'ochre', 4)
@piece('reed striped bed', 'sleeping pallet', 'bed', 'Saxhleel', MARSH, front='+x', **BED)
def _(m): reed_bed(m, 'stripe', 9)
@piece('reed wine bed', 'sleeping pallet', 'bed', 'Saxhleel', MARSH, front='+x', **BED)
def _(m): reed_bed(m, 'wine', 14)


@piece('reed rug', 'rush rug', 'rug', 'Saxhleel', MARSH)
def _(m): rug(m, 1.7, .95, 'weave')
def rug(m, w, d, mat='cloth', region='rug', seed=1):
    G = np.random.default_rng(seed); nx, ny = (7, 5); X = np.linspace(-w/2, w/2, 7); Y = np.linspace(-d/2, d/2, 5); wob = lambda: G.uniform(-.006, .006); P = np.array([[(a+wob(), b+wob(), .012+G.uniform(-.001, .001)) for a in X] for b in Y])
    if mat == 'cloth': u0, v0, u1, v1 = CLOTH[region]; UV = np.array([[(u0+.003+(u1-u0-.006)*i/6, v0+.003+(v1-v0-.006)*j/4) for i in range(7)] for j in range(5)])
    if mat == 'cloth': m.grid(mat, P, UV)
    else: P = matting(m, -w/2, w/2, -d/2, d/2, .0105, None, .004, seed)          # bound round with cord; kept as thin as this so that two may overlap
    edge = np.concatenate([P[0], P[1:, -1], P[-1, -2::-1], P[-2:0:-1, 0]]); 
    for a, b in zip(edge, np.roll(edge, -1, 0)): o = np.array([b[1]-a[1], a[0]-b[0], 0]); o = o/np.linalg.norm(o)*.008; m.quad(mat, [a[0]+o[0], a[1]+o[1], 0], [b[0]+o[0], b[1]+o[1], 0], b, a, [(.01, .51), (.05, .51), (.05, .515), (.01, .515)] if mat == 'cloth' else None, .7)
    if mat != 'cloth': [round_(m, a, b, .0056, 6, 'joiner', rows='jlash', ends=False) for a, b in zip(edge+[0, 0, -.0047], np.roll(edge, -1, 0)+[0, 0, -.0047])]; [lay(m, np.array([[(x, s*(d/2-y), .0117) for x in np.linspace(-w/2+.01, w/2-.01, 9)] for y in (.012, .062)]), 'wine', w, .05, .9, flip=s > 0) for s in (-1, 1)]
    for s in (-1, 1): fringe(m, (s*w/2, -d/2, .010), (s*w/2, d/2, .010), .06, 22, 'linen' if mat != 'cloth' else 'ochre', (s, 0, -.12), 1.)
RUG = 'no held rug but Nordic hides and one rush mat'
@piece('thorn rug', 'rush rug', 'rug', 'Dunmer', RUG)
def _(m): rug(m, 1.86, .98)
@piece('thorn great rug', 'great rug', 'rug', 'any', RUG)
def _(m): rug(m, 2.9, 1.7)


@piece('loom', 'loom', 'station', 'any', 'no loom is held', tops=())
def _(m):
    w = 1.30
    for i in (-1, 1): x = i*(w/2-.05); wood(m, x-.035, x+.035, .12, .18, 0, 1.78, c=.008); wood(m, x-.04, x+.04, -.36, .34, 0, .07, c=.01); round_(m, (x, -.30, .06), (x, .12, .95), .024, 6); wood(m, x-.025, x+.025, -.20, .20, .80, .86, c=.008); stone(m, (x, .119, 1.62), (0, -1, 0), .02)
    round_(m, (-w/2-.05, .15, 1.68), (w/2+.05, .15, 1.68), .040, 8); round_(m, (-w/2-.05, -.12, .62), (w/2+.05, -.12, .62), .042, 8); round_(m, (-w/2, .06, 1.22), (w/2, .06, 1.22), .017, 6); wood(m, -w/2, w/2, .13, .17, .14, .22, 'jstep', skip='we')
    a, b = np.array([0, .108, 1.70]), np.array([0, -.160, .63]); f = lambda t: a+(b-a)*t; W = .50
    for i in range(27): x = -W+i*2*W/26; s = f(.02); e = f(.56); m.quad('cloth', (x-.004, *e[1:]), (x+.004, *e[1:]), (x+.004, *s[1:]), (x-.004, *s[1:]), [(.88, .1), (.885, .1), (.885, .3), (.88, .3)], .95); m.quad('cloth', (x-.004, *s[1:]), (x+.004, *s[1:]), (x+.004, *e[1:]), (x-.004, *e[1:]), [(.88, .1), (.885, .1), (.885, .3), (.88, .3)], .7)
    P = np.array([[(x, *f(t)[1:]) for x in np.linspace(-W, W, 5)] for t in (1., .8, .56)]); lay(m, P, 'stripe', 1., .8, both=True); wood(m, -W-.08, W+.08, f(.55)[1]-.02, f(.55)[1]+.01, f(.55)[2], f(.55)[2]+.05, c=.005)
    for i in range(4): x = -.36+i*.24; round_(m, (x, .30, .07), (x, .30, .20), .035, 7, 'cloth', [(1, .9, .7), (.9, .3, .2), (.9, .6, .2), (.3, .7, .7)][i], r1=.012)


# ---------------------------------------------------------------- the watch
WATCH = 'held barrack furniture is Nordic; the watch has its own heavy oak with wedged tenons'
OAK = dict(mat='boards', col=.80)
def trestle(m, w, d, h, t=.05, seed=1):
    boards(m, -w/2, w/2, -d/2, d/2, h-t, h, 3, .003, .85, 'boards', seed=seed); x = w/2-.24
    for i in (-1, 1):
        wood(m, i*x-.05, i*x+.05, -d/2+.04, d/2-.04, 0, .075, c=.012, **OAK); wood(m, i*x-.045, i*x+.045, -d/2+.03, d/2-.03, h-t-.075, h-t, c=.012, **OAK)
        for j in (-1, 1): a, b = np.array([i*x, j*(d/2-.12), .07]), np.array([i*x, j*(d/2-.20), h-t-.07]); loft(m, [(*a, .040, .045), (*b, .036, .042)], 'boards', .82, False)
        wood(m, i*(x+.10)-.05, i*(x+.10)+.05, -.028, .028, .27, .36, c=.006, **OAK); wood(m, i*(x+.075)-.012, i*(x+.075)+.012, -.016, .016, .235, .40, c=.003, mat='boards', col=.62)
    wood(m, -x, x, -.026, .026, .27, .36, c=.008, skip='we', **OAK)
    for i in (-1, 1): wood(m, i*x-.022, i*x+.022, -d/2+.14, d/2-.14, .255, .375, c=.008, **OAK)
    for i in (-1, 1): wood(m, w/2*i-.09 if i > 0 else -w/2+.045, w/2-.045 if i > 0 else -w/2+.09, -.03, .03, h-.004, h+.0025, mat='boards', col=.6, skip='b', c=.001)


@piece('watch work table', 'work table', 'table', 'watch', WATCH, tops=[(.82, .69, .40)])
def _(m): trestle(m, 1.42, .84, .82)
@piece('watch small table', 'small table', 'table', 'watch', WATCH, tops=[(.82, .44, .39)])
def _(m): trestle(m, .94, .82, .82, seed=4)
def plank_seat(m, w, d, h, ends):
    N = max(3, round(w/.25)); X = np.linspace(-w/2, w/2, N+1); G = np.random.default_rng(int(w*100))          # two boards, each edge worn hollow where people sit, and battens under them
    for k, (a, b) in enumerate(((-d/2, -.004), (.004, d/2))):
        dip = lambda x: .007*math.exp(-((abs(x)-w*.24)/(w*.16))**2); jag = [G.uniform(-.004, .004) for _ in X]
        for i in range(N):
            x0, x1, e0, e1 = X[i], X[i+1], jag[i], jag[i+1]; y0, y1 = (a+e0+dip(x0), a+e1+dip(x1)) if k == 0 else (a, a); q0, q1 = (b, b) if k == 0 else (b+e0-dip(x0)*.5, b+e1-dip(x1)*.5); z0, z1 = h-dip(x0)*.8, h-dip(x1)*.8; f = [(x0+w)/1.3, (x1+w)/1.3]; g = .10+.31*k; c = .85+.05*k; W = d/2/1.3
            m.quad('boards', (x0, y0+.007, z0), (x1, y1+.007, z1), (x1, q1-.003, z1), (x0, q0-.003, z0), [(g, f[0]), (g, f[1]), (g+W, f[1]), (g+W, f[0])], c); m.quad('boards', (x0, q0, h-.042), (x0, q0, z0-.005), (x1, q1, z1-.005), (x1, q1, h-.042), [(g, f[0]), (g+.03, f[0]), (g+.03, f[1]), (g, f[1])], c*.85)
            m.quad('boards', (x0, y0, h-.042), (x1, y1, h-.042), (x1, y1, z1-.008), (x0, y0, z0-.008), [(g, f[0]), (g, f[1]), (g+.03, f[1]), (g+.03, f[0])], c*.92); m.quad('boards', (x0, y0, z0-.008), (x1, y1, z1-.008), (x1, y1+.007, z1), (x0, y0+.007, z0), [(g+.03, f[0]), (g+.03, f[1]), (g+.036, f[1]), (g+.036, f[0])], c*1.25)
            m.quad('boards', (x0, q0, h-.042), (x1, q1, h-.042), (x1, y1, h-.042), (x0, y0, h-.042), [(g, f[0]), (g, f[1]), (g+W, f[1]), (g+W, f[0])], c*.6)
        for x, s in ((-w/2, -1), (w/2, 1)): P = [(x, a, h-.042), (x, b, h-.042), (x, b, h-.003), (x, a, h-.003)]; m.quad('boards', *(P if s > 0 else P[::-1]), [(g, .02), (g+W, .02), (g+W, .05), (g, .05)], .7)
    for x in ends: wood(m, x-.045, x+.045, -d/2+.03, d/2-.03, h-.066, h-.042, mat='boards', col=.72, skip='t', c=.004)
    for x in ends: E = [(-d/2+.02, 0), (-.05, 0), (-.035, .07), (0, .115), (.035, .07), (.05, 0), (d/2-.02, 0), (d/2-.05, h-.042), (-d/2+.05, h-.042)]; plate(m, E, (x, 0, 0), (0, 1, 0), (0, 0, 1), .042, 'boards', .8); wood(m, x-.018, x+.018, -.05, .05, h-.003, h+.0025, mat='boards', col=.6, skip='b', c=.001)
    a, b = ends[0], ends[-1]; wood(m, a-.055, b+.055, -.02, .02, h*.46, h*.46+.07, c=.006, **OAK); [wood(m, x+s*.034-.008, x+s*.034+.008, -.012, .012, h*.46-.025, h*.46+.095, c=.002, mat='boards', col=.62) for x, s in ((a, -1), (b, 1))]
@piece('watch stool', 'stool', 'seat', 'watch', WATCH, front='+y', round=True)
def _(m): plank_seat(m, .42, .32, .46, (-.12, .12))
@piece('watch bench', 'bench', 'seat', 'watch', WATCH, spots=2)
def _(m): plank_seat(m, 1.50, .32, .46, (-.52, .52))
@piece('watch settle', 'back bench', 'seat', 'watch', WATCH, spots=2)
def _(m):
    plank_seat(m, 1.46, .42, .46, (-.56, .56))
    for i in (-1, 1): loft(m, [(i*.62, .20, .40, .032, .024), (i*.62, .27, 1.02, .028, .022)], 'boards', .8)
    for z in (.66, .84): y = .215+.07*(z-.46)/.56; wood(m, -.70, .70, y-.005, y+.022, z, z+.13, c=.008, **OAK)


@piece('watch bunk', 'sleeping pallet', 'bed', 'watch', WATCH, front='+x', **BED)
def _(m):
    w, L = .92, 2.04; x, y = w/2-.045, L/2-.045
    for i in (-1, 1):
        for j in (-1, 1): h = .86 if j > 0 else .62; loft(m, [(i*x, j*y, 0, .045, .045), (i*x, j*y, h, .043, .043)], 'boards', .82)
        wood(m, i*x-.018, i*x+.018, -y, y, .22, .37, skip='sn', c=.008, **OAK)
        for j in (-1, 1): wood(m, i*x-.022, i*x+.022, j*(y+.055)-.022, j*(y+.055)+.022, .265, .325, c=.004, mat='boards', col=.62)
    for j, Z in ((-1, ((.22, .37), (.44, .56))), (1, ((.22, .37), (.46, .60), (.66, .80)))):
        for a, b in Z: wood(m, -x, x, j*y-.016, j*y+.016, a, b, skip='we', c=.006, **OAK)
    wood(m, -x+.02, x-.02, -y+.02, y-.02, .29, .32, skip='nswe', **OAK); cushion(m, (0, 0, .32), 2*x-.06, 2*y-.06, .12, 'linen', 6, 6, seed=2, col=.8); cushion(m, (0, y-.22, .425), .56, .32, .11, 'linen', 6, 5, .08, 4); drape(m, -x+.035, x-.035, -y+.05, .10, .456, .12, 'wine', 7, 7, (.62, .95, .8), 1., -.2)


@piece('watch locker', 'household chest', 'container', 'watch', WATCH, tops=[(.54, .40, .17)], **CH)
def _(m):
    w, d, h = .94, .48, .54; wood(m, -w/2, w/2, -d/2, d/2, .05, .43, mat='boards', col=.82); wood(m, -w/2-.012, w/2+.012, -d/2-.012, d/2, .434, .50, mat='boards', col=.88); wood(m, -w/2+.03, w/2-.03, -d/2+.03, d/2-.04, .50, .54, mat='boards', col=.84, skip='b')
    for s in (-1, 1): wood(m, s*(w/2-.09)-.05, s*(w/2-.09)+.05, -d/2+.01, d/2-.01, 0, .05, mat='boards', col=.7)
    for x in (-w*.30, w*.30): strap(m, x-.022, x+.022, -d/2-.005, -d/2+.02, .05, .43); strap(m, x-.022, x+.022, -d/2-.016, d/2+.004, .436, .503); strap(m, x-.022, x+.022, -d/2+.026, d/2-.036, .50, .543)
    plate(m, [(-.04, .04), (.04, .04), (.04, -.03), (0, -.07), (-.04, -.03)], (0, -d/2-.016, .43), (1, 0, 0), (0, 0, 1), .008, 'bronze', back=False); round_(m, (0, -d/2-.018, .415), (0, -d/2-.03, .415), .011, 6, 'bronze')


@piece('watch shelf', 'long shelf', 'shelf', 'watch', WATCH, tops=[(.20, .86, .18), (.58, .86, .18), (.96, .88, .19)])
def _(m):
    w, d = 1.84, .46
    for x in (-w/2+.06, 0, w/2-.06): E = [(-d/2, 0), (-.08, 0), (0, .07), (.08, 0), (d/2, 0), (d/2, .92), (-d/2, .92)]; plate(m, E, (x, 0, 0), (0, 1, 0), (0, 0, 1), .042, 'boards', .8)
    for z in (.20, .58): boards(m, -w/2+.02, w/2-.02, -d/2+.01, d/2-.01, z-.032, z, 2, .003, .86, 'boards', ends=False, seed=int(z*20)); [wood(m, x-.018, x+.018, -d/2-.012, -d/2+.02, z-.026, z-.006, mat='boards', col=.6, c=.002) for x in (-w/2+.06, 0, w/2-.06)]
    boards(m, -w/2, w/2, -d/2-.01, d/2+.01, .92, .96, 2, .003, .88, 'boards', seed=6)


@piece('watch open shelf', 'open shelf', 'shelf', 'watch', WATCH, tops=[(.20, .42, .15), (.62, .42, .15), (1.04, .42, .15), (1.46, .44, .16)])
def _(m):
    w, d = 1.0, .40
    for x in (-w/2+.03, w/2-.03): E = [(-d/2, 0), (-.07, 0), (0, .06), (.07, 0), (d/2, 0), (d/2, 1.42), (-d/2, 1.42)]; plate(m, E, (x, 0, 0), (0, 1, 0), (0, 0, 1), .04, 'boards', .8)
    for z in (.20, .62, 1.04): boards(m, -w/2+.02, w/2-.02, -d/2+.01, d/2-.01, z-.03, z, 2, .003, .86, 'boards', ends=False, seed=int(z*20)); [wood(m, s*(w/2)-.022, s*(w/2)+.022, -.03, .03, z-.027, z-.004, mat='boards', col=.6, c=.002) for s in (-1, 1)]
    boards(m, -w/2-.01, w/2+.01, -d/2-.01, d/2, 1.42, 1.46, 2, .003, .88, 'boards', seed=6); round_(m, (-w/2+.03, d/2-.02, .3), (w/2-.03, d/2-.02, 1.3), .014, 5)


@piece('thorn arms rack', 'arms rack', 'store', 'any', 'held arms racks are Nordic')
def _(m):
    w = 1.16
    for i in (-1, 1):
        x = i*(w/2-.05); wood(m, x-.045, x+.045, -.22, .22, 0, .06, c=.01); loft(m, [(x, 0, .06, .034, .050), (x, 0, .16, .034, .050), (x, 0, .16, .030, .034), (x, 0, .98, .028, .030), (x, 0, .98, .037, .040), (x, 0, 1.02, .037, .040), (x, 0, 1.08, .008, .008)]); [plate(m, [(j*.03, 0), (j*.19, 0), (j*.10, .07), (j*.03, .30)], (x, 0, .06), (0, 1, 0), (0, 0, 1), .03) for j in (-1, 1)]; stone(m, (x, -.031, .86), (0, -1, 0), .016)
    wood(m, -w/2+.05, w/2-.05, -.075, .075, .07, .19, 'jfret', skip='we'); wood(m, -w/2+.05, w/2-.05, .02, .05, .84, .91, 'jstep', skip='we'); X = np.linspace(-w/2+.16, w/2-.16, 7)
    for i, x in enumerate(X):
        for s in (-1, 1): wood(m, x+s*.030-.009, x+s*.030+.009, -.045, .03, .86, .885, c=.003)
    wood(m, -w/2+.05, w/2-.05, .02, .05, .50, .55, 'jstep', skip='we')      # the arms themselves are the game's, laid by a goods row


# ---------------------------------------------------------------- the city's halls
HALL = 'nothing held suits the city\'s halls; the stepped piers are the stepped stone of the hall itself'
def ziggurat(m, w, d, h, piers):
    boards(m, -w/2, w/2, -d/2, d/2, h-.035, h, 4, seed=7); wood(m, -w/2+.03, w/2-.03, -d/2+.03, d/2-.03, h-.115, h-.035, 'jfret', skip='t')
    for x in piers:
        for a, b, z0, z1 in ((.17, .34, 0, .06), (.15, .30, .06, .10)): wood(m, x-a, x+a, -b, b, z0, z1, c=.008)
        for k, (b, z0, z1) in enumerate(((.26, .10, .19), (.205, .19, .28), (.15, .28, h-.33), (.205, h-.33, h-.24), (.26, h-.24, h-.115))): wood(m, x-.10+.004*k, x+.10-.004*k, -b, b, z0, z1, None, c=.006); 
        for s in (-1, 1): wood(m, *sorted((x+s*.096, x+s*.112)), -.06, .06, .11, h-.12, 'jteal', c=.003, faces=(0,)); stone(m, (x, s*.151, h*.5), (0, s, 0), .022)
    if len(piers) > 1: wood(m, piers[0], piers[-1], -.035, .035, .20, .29, 'jteal', skip='we')
@piece('hall work table', 'work table', 'table', 'hall', HALL, tops=[(.84, .70, .42)])
def _(m): ziggurat(m, 1.44, .88, .84, (-.42, .42))
@piece('hall small table', 'small table', 'table', 'hall', HALL, tops=[(.84, .45, .41)])
def _(m): ziggurat(m, .96, .86, .84, (0,))
@piece('hall chair', 'stool', 'seat', 'hall', HALL, round=True)
def _(m):
    w, d, h = .50, .48, .46; x, y = .205, .19
    for i in (-1, 1): leg(m, i*x, -y, h-.05, .022, (0, 0), .05, gem=((0, -1),)); loft(m, [(i*x, y+.03, 0, .026, .026), (i*x, y+.024, .06, .021, .021), (i*x, y, h, .022, .022), (i*x, y+.06, 1.26, .020, .018), (i*x, y+.06, 1.26, .027, .024), (i*x, y+.062, 1.29, .027, .024), (i*x, y+.063, 1.36, .005, .005)])
    for a, b in (((-x, -y), (x, -y)), ((x, -y), (x, y)), ((x, y), (-x, y)), ((-x, y), (-x, -y))): front = a[1] == b[1] < 0; apron(m, a, b, h-.03, .12 if front else .07, .022, strip='jteal')          # the bracketed arch on the front alone
    wood(m, -w/2, w/2, -d/2+.01, d/2-.03, h-.04, h-.012); cushion(m, (0, -.01, h-.022), w-.03, d-.06, .06, 'wine', 5, 4)
    tilt = np.array([0, .073, 1.]); tilt /= np.linalg.norm(tilt); G = [(-x+.015, 0), (x-.015, 0), (x-.015, .70), (x-.07, .76), (x-.07, .80), (0, .97), (-x+.07, .80), (-x+.07, .76), (-x+.015, .70)]; plate(m, G, (0, y+.012, h+.05), (1, 0, 0), tilt, .024); stone(m, (0, y+.064, h+.93), (0, -1, 0), .022)
    n = np.cross(tilt, (1, 0, 0))*1.; n = n if n[1] < 0 else -n; P = np.array([[np.array([0, y+.012, h+.05])+np.array([1, 0, 0])*a+tilt*b+n*(.013+.022*(1-abs(a/.15)**4)*(1-abs((b-.40)/.33)**6)) for a in np.linspace(-.15, .15, 5)] for b in np.linspace(.07, .73, 5)]); lay(m, P, 'wine', .3, .66)
    for a, b in ((-.156, .07), (.156, .07)): q = [np.array([0, y+.012, h+.05])+np.array([a, 0, 0])+tilt*t+n*.012 for t in (.05, .75)]; round_(m, *q, .007, 4, 'bronze', ends=False)
@piece('hall settle', 'back bench', 'seat', 'hall', HALL, spots=2)
def _(m): PIECES['dres settle']['make'](m)
@piece('hall chest', 'household chest', 'container', 'hall', HALL, tops=[(.60, .42, .17)], **CH)
def _(m): chest(m, 1.02, .50, .60, 'arch', 3, True)
@piece('hall rug', 'rush rug', 'rug', 'hall', RUG)
def _(m): rug(m, 1.96, 1.0, seed=3)


# ---------------------------------------------------------------- what hangs on walls
def hanging(m, w, h, region='hanging', seed=1, rod=True):
    G = np.random.default_rng(seed); X = np.linspace(-w/2, w/2, 7); Z = np.linspace(.07, h-.05, 7); wave = G.uniform(-1, 1, 7); u0, v0, u1, v1 = CLOTH[region]
    P = np.array([[(x*(1-.012*(6-j)/6), .035+.024*(1-j/6)-.014*math.sin(i*1.9+seed)*(1-j/6)-.008*wave[i]*(1-j/6), z) for i, x in enumerate(X)] for j, z in enumerate(Z)]); UV = np.array([[(u0+.004+(u1-u0-.008)*i/6, v0+.004+(v1-v0-.008)*j/6) for i in range(7)] for j in range(7)]); m.grid('cloth', P, UV)
    round_(m, (-w/2-.07, .035, h-.03), (w/2+.07, .035, h-.03), .016, 7, 'joiner'); [round_(m, (s*(w/2+.07), .035, h-.03), (s*(w/2+.11), .035, h-.03), .026, 6, 'bronze', r1=.006) for s in (-1, 1)]
    for x in np.linspace(-w/2+.05, w/2-.05, 6): wood(m, x-.022, x+.022, .014, .056, h-.055, h-.006, mat='bronze', c=.004)
    fringe(m, P[0, 0], P[0, -1], .07, 18)
    for s in (-1, 1): wood(m, s*(w/2+.045)-.012, s*(w/2+.045)+.012, .03, .06, h-.05, h+.0, mat='bronze', c=.002, col=1.)
def pier_cloth():
    """A narrow woven cloth for the face of a pier: part of the room, as the pier is."""
    m = Mesh(); q = Mesh(); hanging(q, .40, 1.32, 'stripe', 5)
    for k, V in q.parts.items(): m.parts[k] = [(P-np.array([0, .06, 0]), U, C, N) for P, U, C, N in V]          # its back on the stone
    return m
HUNG = 'held hangings are Saxhleel weaving or Nordic banners'
@piece('thorn hanging', 'woven panel', 'hung', 'Dunmer', HUNG)
def _(m): hanging(m, .92, 1.50)
@piece('thorn small hanging', 'flat basket', 'hung', 'Dunmer', HUNG)
def _(m): hanging(m, .56, .84, 'stripe', seed=4)
@piece('hall hanging', 'tall hanging', 'hung', 'hall', HUNG)
def _(m): hanging(m, 1.0, 1.95, seed=2)


@piece('reed flat basket', 'flat basket', 'hung', 'Saxhleel', 'the King of the Murkmire basket was the pattern; made so a wall of them can differ')
def _(m):
    q = Mesh(); woven(q, (0, 0, 0), [(.36, .05), (.33, .03), (.20, .012), (.03, .004), (0, .004)], 14); coil(q, (0, 0, 0), .355, .05, .014, 14); P, U, C, N = (np.concatenate([x[i] for x in q.parts['joiner']]) for i in range(4)); R = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); f = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1); d = np.linalg.norm(P[..., :2], axis=-1); band = (np.abs(d.mean(1)-.24) < .035)[:, None, None]; C = np.where(band, C*np.array([.55, .25, .2]), C); m.parts['joiner'] = [(f(P)+[0, .055, .37], U, C, f(N))]
@piece('reed woven panel', 'woven panel', 'hung', 'Saxhleel', 'the King of the Murkmire panel was the pattern; this one hangs from the poles of the house')
def _(m):
    X = np.linspace(-.5, .5, 5); P = np.array([[(x, .045-.012*math.sin(i*1.7+j), z) for i, x in enumerate(X)] for j, z in enumerate((.10, .55, 1.0, 1.46))]); m.grid('weave', P, P[..., [0, 2]]/1.1, 1.); round_(m, (-.60, .04, 1.48), (.60, .04, 1.48), .022, 7); round_(m, (-.54, .035, .09), (.54, .035, .09), .016, 6); [lash(m, (x, .04, 1.48), (1, 0, 0), .023, .04) for x in (-.42, 0, .42)]; fringe(m, (-.5, .024, .095), (.5, .024, .095), .10, 40, 'ochre')
    for k, x in enumerate((-.3, -.1, .1, .3)): round_(m, (x, .015, .30), (x, .012, .30-.12-.03*(k % 2)), .003, 3, 'cloth', ends=False); turn(m, 'lime', (x, .012, .13-.03*(k % 2)), [(0, 0), (.026, .02), (.02, .05), (0, .065)], 6, (.9, .8, .62), .45)
@piece('reed star', 'woven star', 'hung', 'Saxhleel', 'the King of the Murkmire star was the pattern')
def _(m):
    c = np.array([0, .05, .485]); f = lambda a, q, y=0.: c+np.array([math.cos(a)*q, y, math.sin(a)*q]); A = [i*math.tau/16+math.pi/2 for i in range(17)]          # yarn wound over crossed sticks: long points and short, one colour inside the next
    for i in range(16): round_(m, c, f(A[i], .375 if i % 2 == 0 else .235), .009 if i % 2 == 0 else .007, 5, r1=.006)
    W = ((0., .075, 'linen'), (.075, .115, 'wine'), (.115, .175, 'ochre'), (.175, .205, 'linen'), (.205, .265, 'wine'), (.265, .285, 'ochre'), (.285, .345, 'linen'))
    for k, (a, b, reg) in enumerate(W):
        u0, v0, u1, v1 = CLOTH[reg]; tint = (.16, .40, .40) if k in (0, 6) else 1.; y = -.004-.0035*(6-k)
        for i in range(16):
            g = lambda j, q: q if j % 2 == 0 else q*.60; P = [f(A[i], g(i, a), y-.004), f(A[i+1], g(i+1, a), y-.004), f(A[i+1], g(i+1, b), y+.004), f(A[i], g(i, b), y+.004)]
            m.quad('cloth', *(P[::-1] if a else P[::-1]), [(u0+.02, v0+.10+(b-a)), (u0+.08, v0+.10+(b-a)), (u0+.08, v0+.10), (u0+.02, v0+.10)], np.asarray(tint)*(1. if i % 2 else .86))
    for a in (-3, -2, -1): p = f(a*math.pi/4, .352); round_(m, p, p-[0, 0, .035], .0035, 4, 'cloth', (.6, .4, .3), ends=False); round_(m, p-[0, 0, .030], p-[0, 0, .052], .010, 6, 'cloth', (.8, .55, .3)); fringe(m, p-[.014, 0, .046], p+[.014, 0, -.046], .075, 4, 'wine')          # a tassel tied to each of the three lowest points


def cloaks(m, x0, x1, z, L, cols, seed=1, y=.0):
    """Cloaks hung by a loop at the neck: gathered at the peg, shoulders that slope, then six deep folds that open to an uneven hem; the two front edges lap,
    bound with braid, and the hood hangs open down the front, dark inside. Each is one skin wrapped round, no flat strip."""
    G = np.random.default_rng(seed)
    for k, (reg, tint) in enumerate(cols):
        c = x0+(x1-x0)*(k+.5)/len(cols); l = L*G.uniform(.86, 1.); n, F = 36, 7; ph = G.uniform(0, 6); lean = G.uniform(-.02, .02); w0, d0 = G.uniform(.140, .160), .053; tint = np.asarray(tint, float)*np.ones(3)
        T = np.array([0, .04, .10, .20, .36, .56, .78, 1.]); W = np.array([.16, .42, .78, .90, .88, .90, .97, 1.04])*w0; D = np.array([.30, .60, .86, .90, .84, .88, .95, 1.])*d0; A = np.array([0, .04, .10, .17, .23, .27, .30, .32]); a = np.linspace(0, math.tau, n+1); P = np.empty((len(T), n+1, 3)); C = np.empty((len(T), n+1))
        for i, t in enumerate(T):
            e = F*a+ph+.7*math.sin(2.2*t+k)+.35*np.sin(2*a+k); q = 1+A[i]*(np.sin(e)+.35*np.sin(1.7*e+k)); j = len(T)-1-i; dy = .022-D[i]*(1.0-q*np.sin(a))
            P[j] = np.column_stack((c+lean*t+W[i]*(.82+.18*q)*np.cos(a), np.minimum(dy, .024), np.full(n+1, z+.006-l*t)+t*(.012*np.sin(2*a+ph)+.010*np.sin(e))-.04*(t > .1)*np.abs(np.cos(a))**3*(1-t))); C[j] = np.clip(.80+.24*np.sin(e)*min(1, t*4), .5, 1.04)          # the hollows of the folds hold shade
        lay(m, P, reg, .62, l, (C.reshape(-1, 1)*tint).clip(0, 1), flip=False); Q = P.copy(); Q[..., 0] = c+(P[..., 0]-c)*.965; Q[..., 1] = .014+(P[..., 1]-.022)*.93; lay(m, Q[:, ::2], reg, .62, l, tint*.7, flip=True); hem = P[0]; mid = hem.mean(0)+[0, 0, .10]; I = np.stack([hem, hem*.45+mid*.55]); lay(m, I, reg, .62, .1, tint*.50, flip=True)
        f0 = P[:, int(n*.75)+1]+[0, -.004, 0]; braid = 'ochre' if reg != 'ochre' else 'wine'; lay(m, np.stack([f0[:5]-[.017, .004, 0], f0[:5]+[0, -.009, 0], f0[:5]+[.015, .000, 0]], 1), braid, .04, l, tint*.9+.08)          # where the fronts lap
        h = c+lean*.1; s, t = np.linspace(-1, 1, 11), np.linspace(0, 1, 8)          # the hood: a pouch that falls from the neck, its mouth open upward and its lip rolled
        H = np.array([[(h+u*w0*.78*math.sin(math.pi*min(.18+v*.72, .5+.32*v)), -.026-(.024+.052*math.sin(math.pi*min(v*.8+.15, 1)))*(1-.62*u*u)*(1+.16*math.sin(5*u+k)*v), z-.030-.225*v*(1-.42*abs(u)**2.2)-.003*math.sin(4*u+k)) for u in s] for v in t[::-1]]); shade = np.array([[.74+.30*(1-abs(u))*(.5+.5*v)-.13*(math.sin(6*u+k) > .4) for u in s] for v in t[::-1]]); lay(m, H, reg, .30, .22, (shade.reshape(-1, 1)*tint*1.05).clip(0, 1))
        top = H[-1]; deep = top.copy(); deep[:, 1] = -.020; deep[:, 2] -= .035; lay(m, np.stack([top, deep]), reg, .30, .05, tint*.22); [round_(m, p, q, .008, 5, 'cloth', tint*dict(wine=(.42, .07, .09), ochre=(.78, .50, .12)).get(reg, (.8, .8, .8)), ends=False) for p, q in zip(top, top[1:])]
        O = [(h+.013*math.sin(b), -.034, z+.012+.024*math.cos(b)) for b in np.linspace(0, math.tau, 9)]; [round_(m, p, q, .0035, 4, 'cloth', (.5, .42, .3), ends=False) for p, q in zip(O, O[1:])]          # the loop it hangs by


@piece('dres pegs', 'cloak pegs', 'hung', 'Dunmer', 'the held peg rail is driftwood')
def _(m):
    h = 1.12; wood(m, -.48, .48, .025, .055, h-.12, h-.01, 'jfret'); wood(m, -.50, .50, .012, .058, h-.012, h+.012)
    for x in np.linspace(-.40, .40, 5): round_(m, (x, .03, h-.075), (x, -.055, h-.045), .011, 6, 'joiner', r1=.013)
    cloaks(m, -.48, .16, h-.055, 1.0, [('ochre', .9), ('linen', (.16, .36, .36)), ('wine', 1.)])
@piece('watch pegs', 'watch pegs', 'hung', 'watch', WATCH)
def _(m):
    h = 1.12; wood(m, -.48, .48, .025, .058, h-.13, h, mat='boards', col=.8)
    for x in np.linspace(-.40, .40, 5): round_(m, (x, .03, h-.075), (x, -.055, h-.045), .011, 6)
    cloaks(m, -.30, .30, h-.055, .98, [('wine', (.6, .75, .6)), ('linen', (.45, .40, .33))], 3)
@piece('reed pegs', 'reed pegs', 'hung', 'Saxhleel', MARSH)
def _(m):
    h = 1.05; round_(m, (-.50, .03, h-.05), (.50, .03, h-.05), .024, 7)
    for x in (-.42, .42): lash(m, (x, .03, h-.05), (1, 0, 0), .024, .05)
    for x in np.linspace(-.34, .34, 4): round_(m, (x, .03, h-.05), (x+.01, -.05, h-.005), .011, 5)
    cloaks(m, -.40, .20, h-.05, .92, [('linen', (.7, .6, .4)), ('ochre', .7)], 5)


SH = 'the held wall shelf is driftwood'
@piece('dres wall shelf', 'wall shelf', 'hung', 'Dunmer', SH, tops=[(.30, .64, .105, .0)])
def _(m):
    wood(m, -.66, .66, -.125, .135, .272, .30); wood(m, -.64, .64, -.112, -.092, .215, .272, 'jstep', skip='tn'); wood(m, -.64, .64, .11, .135, .215, .272, skip='tn')
    for x in (-.46, .46): C = [(.135, 0), (.11, 0), (.105, .05), (.075, .06), (.07, .11), (.03, .13), (.0, .18), (-.09, .225), (-.095, .272), (.135, .272)]; plate(m, C, (x, 0, 0), (0, 1, 0), (0, 0, 1), .034); stone(m, (x, -.113, .245), (0, -1, 0), .012)
@piece('reed wall shelf', 'reed wall shelf', 'hung', 'Saxhleel', SH, tops=[(.30, .62, .105, .0)])
def _(m):
    for k, (a, b) in enumerate(((-.13, -.004), (0, .13))): wood(m, -.65+.02*k, .66-.015*k, a, b, .272, .30, mat='boards', col=.8+.08*k)
    for x in (-.45, .45): round_(m, (x, .11, 0), (x, .11, .34), .022, 7); round_(m, (x, .12, .252), (x, -.13, .252), .018, 6); round_(m, (x, .11, .06), (x, -.09, .245), .014, 5); lash(m, (x, .11, .25), (0, 0, 1), .028, .06); lash(m, (x, .11, .06), (0, 0, 1), .026, .04)
@piece('watch wall shelf', 'watch wall shelf', 'hung', 'watch', SH, tops=[(.30, .64, .105, .0)])
def _(m):
    wood(m, -.66, .66, -.125, .135, .265, .30, mat='boards', col=.86)
    wood(m, -.64, .64, .112, .135, .165, .265, mat='boards', col=.74, skip='n', c=.006); wood(m, -.655, .655, -.135, -.122, .278, .318, mat='boards', col=.8, c=.004)          # a back rail pegged to the wall, a lip so nothing rolls off
    for x in (-.44, .44):
        wood(m, x-.03, x+.03, .10, .135, 0, .265, mat='boards', col=.78, c=.005); plate(m, [(.10, .02), (.10, .075), (-.075, .262), (-.105, .262), (-.105, .235)], (x, 0, 0), (0, 1, 0), (0, 0, 1), .036, 'boards', .78)
        for z in (.05, .215): round_(m, (x, .11, z), (x, .092, z), .011, 6, 'bronze')


# ---------------------------------------------------------------- what says a room's use at a glance (studies/furnished-timber, -practice, -bookshop, -planning)
IRON = (.45, .50, .56)
USE = 'nothing held says this use; what is held is one loose thing at a time'
def rope(m, c, R, H, seed=1):
    """A rope hung in a coil over a peg: long loops, bound at the neck."""
    G = np.random.default_rng(seed); x, y, z = c
    for k in range(6):
        r, h, o = R*(.55+.10*k)*G.uniform(.95, 1.05), H*G.uniform(.80, 1.), y-.010*(k % 3)-.004; A = np.linspace(math.pi/2, math.pi/2+math.tau, 13); q = G.uniform(-.02, .02); P = np.column_stack((x+q*(1-np.sin(A))/2+r*np.cos(A)*(1-.45*np.sin(A)), np.full(13, o), z-h/2+h/2*np.sin(A)))
        for a, b in zip(P, P[1:]): round_(m, a, b, .0125, 4, 'joiner', ends=False, rows='jlash')
    lash(m, (x, y-.018, z-H*.20), (0, 0, 1), R*.62, .06)


@piece('thorn timber rack', 'timber rack', 'store', 'any', USE)
def _(m):
    w, h = 2.1, 1.95; G = np.random.default_rng(3); Z = (.16, .62, 1.10, 1.52)
    for x in (-.78, .78):
        wood(m, x-.05, x+.05, .24, .34, 0, h, mat='boards', col=.82); wood(m, x-.05, x+.05, -.34, .34, 0, .07, mat='boards', col=.78)
        for z in Z: wood(m, x-.035, x+.035, -.32, .30, z-.06, z, mat='boards', col=.74); round_(m, (x, -.29, z-.01), (x, -.31, z+.10), .016, 5); z > .3 and round_(m, (x, .22, z-.26), (x, -.12, z-.05), .018, 5)
    wood(m, -.92, .92, .26, .32, h-.20, h-.08, mat='boards', col=.80)
    def log(y, z, r, L, o): round_(m, (o-L/2, y, z+r), (o+L/2, y, z+r), r, 9, 'beam', (1.15, 1.0, .82), r1=r*.96, ends=False); [round_(m, (o+s*(L/2-.004), y, z+r), (o+s*(L/2+.004), y, z+r), r*.97, 9, 'lime', (.78, .58, .36)) for s in (-1, 1)]
    for y, r in ((-.17, .105), (.06, .10)): log(y, Z[0], r, w*G.uniform(.9, 1.), G.uniform(-.05, .05))
    log(-.06, Z[0]+.175, .085, w*.88, .04)
    for k, z in enumerate(Z[1:]):          # sawn stock, laid with a little of every length
        y = -.27; row = 0
        while row < 2:
            b = G.uniform(.10, .17); t = (.045, .06, .032)[k]
            if y+b > .23: y = -.27+.03*(row+1); row += 1; continue
            if row == 1 and G.random() < .35: y += b+.01; continue
            L = w*G.uniform(.78, 1.); o = G.uniform(-.08, .08); wood(m, o-L/2, o+L/2, y, y+b, z+row*(t+.003), z+row*(t+.003)+t, mat='boards', col=G.uniform(1.0, 1.45), c=.004); y += b+.008


@piece('thorn measuring bench', 'measuring bench', 'table', 'any', USE, tops=[(.84, .30, .22)])
def _(m):
    w, d, h = 2.0, .68, .84; boards(m, -w/2, w/2, -d/2, d/2, h-.06, h, 3, seed=5, mat='boards', col=.92, ends=False)
    for x in (-.80, .80):
        for y in (-.25, .25): wood(m, x-.05, x+.05, y-.05, y+.05, 0, h-.06, mat='boards', col=.78)
        wood(m, x-.04, x+.04, -.20, .20, .16, .26, mat='boards', col=.72); wood(m, x-.045, x+.045, -.30, .30, h-.15, h-.06, mat='boards', col=.74)
    wood(m, -.95, .95, -.03, .03, .18, .25, mat='boards', col=.74)
    wood(m, -w/2, w/2, -d/2-.012, -d/2, h-.045, h-.005, mat='bronze', c=.002)          # the rule let into the edge, a deep notch to every fifth
    for i, x in enumerate(np.linspace(-w/2+.05, w/2-.05, 25)): wood(m, x-.003, x+.003, -d/2-.0145, -d/2-.0115, h-(.040 if i % 5 == 0 else .026), h-.006, mat='beam', col=.25, c=.0005)
    wood(m, -.86, .52, .02, .19, h, h+.05, mat='boards', col=1.4); [(wood(m, x-.03, x+.03, -.02, .23, h+.05, h+.085, mat='boards', col=.7), round_(m, (x, .245, h-.10), (x, .245, h+.20), .016, 6), round_(m, (x-.07, .245, h+.17), (x+.07, .245, h+.17), .011, 5)) for x in (-.60, .28)]
    plate(m, [(0, 0), (.30, 0), (.30, .035), (.035, .035), (.035, .20), (0, .20)], (.62, -.20, h+.006), (1, 0, 0), (0, 1, 0), .012, 'boards', .8)          # a square


@piece('thorn craft board', 'saw board', 'hung', 'any', USE)
def _(m):
    wood(m, -.85, .85, .03, .06, .98, 1.08, mat='boards', col=.8); [round_(m, (x, .04, 1.03), (x, -.05, 1.05), .012, 5) for x in (-.62, -.10, .30, .74)]
    z0, z1 = .50, .94          # the frame saw
    for x in (-.70, .0): wood(m, x-.022, x+.022, -.012, .022, z0-.03, z1+.05, mat='boards', col=1.05)
    wood(m, -.68, -.02, -.006, .016, (z0+z1)/2-.018, (z0+z1)/2+.018, mat='boards', col=.95); round_(m, (-.70, .005, z1+.02), (0, .005, z1+.02), .008, 5, 'joiner', rows='jlash', ends=False); wood(m, -.41, -.29, -.004, .012, (z0+z1)/2+.01, z1+.04, mat='boards', col=.8)
    T = [(x, 0 if i % 2 else .014) for i, x in enumerate(np.linspace(0, .70, 29))]; plate(m, T+[(.70, .055), (0, .055)], (-.70, .004, z0-.025), (1, 0, 0), (0, 0, 1), .004, 'bronze', (.55, .62, .70))
    for k, (z, L) in enumerate(((.86, .92), (.66, .84), (.46, .96))):          # staves half made into bows
        X = np.linspace(-1, 1, 9); P = np.column_stack((.50+X*L*.36, np.full(9, -.01), z+.055*(1-X**2)-.03*np.abs(X)**5)); [round_(m, a, b, .013-.005*abs(u), 5, 'boards', 1.2, r1=.013-.005*abs(v), ends=False) for a, b, u, v in zip(P, P[1:], X, X[1:])]; lash(m, P[4], (1, 0, 0), .014, .09)
        round_(m, (.50, .04, z+.06), (.50, -.03, z+.035), .010, 5)


@piece('thorn practice post', 'straw post', 'store', 'any', 'the held straw post is a figure on a pole; a post that is struck all day is timber, rope and leather')
def _(m):
    for a in (0, 1):
        q = Mesh(); wood(q, -.46, .46, -.055, .055, 0, .10, mat='boards', col=.75); [plate(q, [(.09, .10), (.36, .10), (.09, .46)], (0, 0, 0), (s, 0, 0), (0, 0, 1), .06, 'boards', .78) for s in (-1, 1)]; m.add(q, (0, 0, .003*a), a*math.pi/2)
    turn(m, 'beam', (0, 0, 0), [(.125, .06), (.120, 1.0), (.118, 1.84), (.095, 1.88), (0, 1.885)], 10, (1.1, .95, .8))
    turn(m, 'cloth', (0, 0, 0), [(.135, 1.02), (.172, 1.05), (.180, 1.22), (.174, 1.40), (.166, 1.50), (.13, 1.53)], 12, (.95, .50, .30)); P, U, C, N = m.parts['cloth'][-1]; inside(m, 'ochre')
    for z0, z1 in ((.60, .84), (1.53, 1.70)): [round_(m, (0, 0, z), (0, 0, z+.034), .137+.004*(i % 2), 10, 'joiner', rows='jlash', ends=False) for i, z in enumerate(np.arange(z0, z1, .034))]
    for z in (1.10, 1.44): round_(m, (0, 0, z-.012), (0, 0, z+.012), .186, 12, 'joiner', rows='jstrap', ends=False)
    for z, a in ((1.30, .5), (1.62, 2.4), (.95, 3.9)): d = np.array([math.cos(a), math.sin(a), 0]); round_(m, d*.05+[0, 0, z], d*.46+[0, 0, z-.01], .032, 7, 'boards', 1.05); round_(m, d*.44+[0, 0, z-.01], d*.475+[0, 0, z-.01], .036, 7, 'joiner', rows='jlash')


@piece('thorn practice wall', 'practice wall', 'hung', 'any', USE)
def _(m):
    w, h = 2.0, 1.55
    for z in (.12, .52, .98, 1.42): wood(m, -w/2, w/2, .035, .058, z-.05, z+.05, mat='boards', col=.72)
    for x in (-w/2+.05, -.22, .44, w/2-.05): wood(m, x-.045, x+.045, .008, .036, 0, h, mat='boards', col=.80); wood(m, x-.05, x+.05, .0, .04, h, h+.035, 'jstep')
    def sword(x, z, L, cur=0.):          # wood, blunt, its grip bound
        plate(m, [(-.022, 0), (-.026, L*.55), (-.020+cur, L*.93), (cur, L), (.020+cur, L*.93), (.026, L*.55), (.022, 0)], (x, -.012, z), (1, 0, 0), (0, 0, -1), .020, 'boards', 1.35); wood(m, x-.075, x+.075, -.030, .006, z, z+.026, mat='boards', col=.9); round_(m, (x, -.012, z+.026), (x, -.012, z+.16), .015, 6, 'joiner', rows='jlash'); round_(m, (x, -.012, z+.16), (x, -.012, z+.19), .024, 6, 'boards')
    for i, x in enumerate((-.83, -.68, -.53, -.38)): sword(x, 1.27, (.58, .52, .60, .48)[i], .02*(i % 2))
    wood(m, -.92, -.28, -.035, .035, 1.205, 1.24, mat='boards', col=.7)
    for x in (-.755, -.435):          # two round shields of coiled reed
        q = Mesh(); woven(q, (0, 0, 0), [(.155, .0), (.11, .035), (.05, .055), (0, .06)], 12); coil(q, (0, 0, 0), .155, .0, .013, 12); f = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)
        for k, R in q.parts.items(): m.parts.setdefault(k, []).extend((f(P)+[x, .0, .33], U, C, f(N)) for P, U, C, N in R)
        round_(m, (x, -.05, .33), (x, -.085, .33), .042, 8, 'bronze', r1=.026)
    for i in range(6): z = .30+i*.20; round_(m, (-.17, -.028, z), (.39, -.028, z), .015, 6, 'boards', 1.25-.06*(i % 3)); [round_(m, (x, .02, z-.022), (x, -.055, z-.018), .009, 4) for x in (-.10, .32)]          # staves
    for i, x in enumerate((.54, .63, .72, .81)): round_(m, (x, -.022, .05), (x, -.022, 1.44+.03*(i % 2)), .013, 6, 'boards', 1.2); turn(m, 'cloth', (x, -.022, 1.40+.03*(i % 2)), [(.015, 0), (.030, .02), (.028, .07), (0, .09)], 6, (.8, .7, .55)); inside(m, 'linen')          # blunted spears
    for z in (.62, 1.18): wood(m, .48, .88, -.045, -.034, z-.02, z+.02, mat='boards', col=.75); [wood(m, x-.012, x+.012, -.04, .02, z-.015, z+.015, mat='boards', col=.7) for x in (.49, .87)]


BIND = [('wine', (.85, .75, .7)), ('ochre', (.55, .42, .30)), ('linen', (.22, .30, .28)), ('wine', (.45, .40, .42)), ('ochre', (.85, .70, .5)), ('linen', (.40, .26, .18)), ('linen', (.62, .54, .42)), ('linen', (.16, .20, .34)), ('ochre', (.34, .30, .18)), ('wine', (1., .62, .5)), ('linen', (.30, .16, .22)), ('linen', (.82, .74, .60)), ('ochre', (.62, .28, .16))]
def book(m, x, y, z, t, d, h, k, lean=0., flat=False):
    """A bound book: boards and a rounded spine towards the room, two raised bands, its leaves showing above."""
    reg, tint = BIND[k % len(BIND)]; tint = np.array(tint); u0, v0, u1, v1 = CLOTH[reg]; q = Mesh(); uv = [(u0+.02, v0+.05), (u0+.05, v0+.05), (u0+.05, v0+.05+h/3), (u0+.02, v0+.05+h/3)]
    F = [(-t/2, d), (-t/2, .012), (-t*.28, 0), (t*.28, 0), (t/2, .012), (t/2, d)]
    for i, (a, b) in enumerate(zip(F, F[1:])): q.quad('cloth', (*a, 0), (*b, 0), (*b, h), (*a, h), uv, tint*(1. if i == 2 else .85))
    q.quad('lime', (-t/2, .012, h-.006), (t/2, .012, h-.006), (t/2, d, h-.006), (-t/2, d, h-.006), None, (.86, .74, .55))
    for f in (.2, .8): q.quad('joiner', (-t*.29, -.003, h*f-.008), (t*.29, -.003, h*f-.008), (t*.29, -.003, h*f+.008), (-t*.29, -.003, h*f+.008), [(.1, .72), (.13, .72), (.13, .73), (.1, .73)], 1.3)
    c, s = (0., 1.) if flat else (math.cos(lean), math.sin(lean)); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for mat, V in q.parts.items(): m.parts.setdefault(mat, []).extend((P@R.T+[x, y, z], U, C, N@R.T) for P, U, C, N in V)
def bookcase(m, w, seed):
    d, h = .40, 2.12; G = np.random.default_rng(seed)
    for s in (-1, 1): wood(m, s*(w/2-.02)-.02, s*(w/2-.02)+.02, -d/2+.02, d/2, .04, h-.10); wood(m, s*(w/2-.045)-.045, s*(w/2-.045)+.045, -d/2, -d/2+.022, .14, h-.12, 'jplain')
    wood(m, -w/2-.03, w/2+.03, -d/2-.03, d/2, 0, .13, 'jstep'); wood(m, -w/2+.03, w/2-.03, d/2-.02, d/2, .13, h-.10, col=.62, skip='we')
    for a, b, e, st in ((h-.13, h-.03, .015, 'jfret'), (h-.03, h+.005, .045, None), (h+.005, h+.035, .075, None)): wood(m, -w/2-e, w/2+e, -d/2-e, d/2, a, b, st)
    Z = (.135, .52, .90, 1.27, 1.63)
    for z in Z[1:]: wood(m, -w/2+.03, w/2-.03, -d/2+.02, d/2-.02, z-.028, z, skip='we')
    other = G.permutation(5)[:2]          # no two cases alike: one shelf of each holds rolls, one a box and a gap where something is lent out
    for n, z in enumerate(Z):
        x = -w/2+.10; top = (.32 if n < 3 else .30)
        if n == other[0]:          # rolls, stacked as they lie
            r = .030; k = int(w*.52/(2*r)); s0 = -w/2+.12 if seed % 2 else w/2-.12-2*r*k
            for row in range(3):
                for i in range(k-row):
                    if G.random() < .12*row: continue
                    q = np.array([s0+r*(2*i+1+row), 0, z+r+row*r*1.72]); e = G.uniform(0, .03); tint = np.array([(.86, .74, .55), (.78, .64, .44), (.92, .82, .64)][int(G.integers(3))]); round_(m, q+[0, -d/2+.06+e, 0], q+[0, d/2-.05, 0], r*.96, 9, 'cloth', tint); round_(m, q+[0, -d/2+.055+e, 0], q+[0, -d/2+.06+e, 0], r*.66, 9, 'cloth', tint*.55); round_(m, q+[0, -d/2+.050+e, 0], q+[0, -d/2+.055+e, 0], r*.54, 9, 'cloth', tint); round_(m, q+[0, -d/2+.046+e, 0], q+[0, -d/2+.050+e, 0], r*.28, 6, 'joiner', .5)
            if seed % 2: x = s0+2*r*k+.05
            else: end = s0-.05
        if n == other[1]: b = .24; wood(m, x+.01, x+.01+b, -d/2+.06, d/2-.08, z, z+.17, 'jstep', .9); wood(m, x, x+b+.02, -d/2+.05, d/2-.07, z+.17, z+.195, col=.8); x += b+.05
        full_ = w/2-.12 if n != other[0] or seed % 2 else end
        while x < full_:
            r = G.random(); k = int(G.integers(0, len(BIND)))
            if r < .10 and x < full_-.26:          # a few laid flat, one on another
                y = z
                for j in range(int(G.integers(2, 4))): t = G.uniform(.035, .055); book(m, x+.0, -d/2+.07, y+t/2, t, .20, G.uniform(.22, .26), k+j, flat=True); y += t+.001
                x += .29
            elif r < .19: x += G.uniform(.05, .14)
            else:
                t = G.uniform(.032, .062); lean = -.20 if r > .90 and x < full_-.12 else 0.; h_ = G.uniform(.17, .29); x += .055 if lean else 0; book(m, x+t/2, -d/2+.05+G.uniform(0, .02), z, t, .21, min(h_, top), k, lean); x += t+.002
CASES = {'dres bookcase': ('dres bookcase', 'dres bookcase b', 'dres bookcase c', 'dres bookcase d'), 'dres narrow bookcase': ('dres narrow bookcase', 'dres narrow bookcase b', 'dres narrow bookcase c')}          # the same case with other books: no two of a house are alike (furnishing.cases)
for name, w, seed in ((n, w, s+7*i) for (_, N), w, s in zip(CASES.items(), (1.22, .92), (11, 23)) for i, n in enumerate(N)): piece(name, 'bookcase', 'shelf', 'any', 'held bookcases are Nordic')(lambda m, w=w, seed=seed: bookcase(m, w, seed))


@piece('thorn map table', 'map table', 'table', 'any', USE)
def _(m):
    w, d, h = 2.0, 1.16, .84; boards(m, -w/2, w/2, -d/2, d/2, h-.07, h, 5, seed=9, mat='boards', col=.9, along='y', ends=False)
    for x in (-.80, .80):
        for y in (-.40, .40): wood(m, x-.06, x+.06, y-.06, y+.06, 0, h-.07, mat='boards', col=.78)
        wood(m, x-.045, x+.045, -.36, .36, .15, .25, mat='boards', col=.72)
    wood(m, -.92, .92, -.04, .04, .16, .24, mat='boards', col=.72); [wood(m, -.80, .80, y-.02, y+.02, h-.17, h-.07, 'jfret', skip='we') for y in (-.42, .42)]
    G = np.random.default_rng(2); X, Y = np.linspace(-.78, .78, 9), np.linspace(-.44, .44, 5); S = np.array([[(x, y, h+.004+.012*(abs(i-4) == 4)*G.random()+.006*(j in (0, 4))*G.random()) for i, x in enumerate(X)] for j, y in enumerate(Y)]); lay(m, S, 'linen', 1.5, .9, (1.05, .92, .70))
    ink = (.10, .07, .05); z = h+.0068; u0, v0, u1, v1 = CLOTH['linen']; U4 = [(u0+.03, v0+.1), (u0+.04, v0+.1), (u0+.04, v0+.11), (u0+.03, v0+.11)]
    def line(a, b, t=.004): a, b = np.array([*a, z]), np.array([*b, z]); n = np.array([-(b-a)[1], (b-a)[0], 0]); n = n/np.linalg.norm(n)*t; m.quad('cloth', a-n, b-n, b+n, a+n, U4, ink)
    for r in (.36, .28, .20, .12): Q = [(-.25-r, -r), (-.25+r, -r), (-.25+r, r), (-.25-r, r)]; [line(a, b) for a, b in zip(Q, Q[1:]+Q[:1])]          # the stepped house seen from above, its stair, the ways under it
    [line((-.25-.05+x, -.36), (-.25-.05+x, -.12), .003) for x in (0, .10)]; [line((-.30, y), (-.20, y), .002) for y in np.linspace(-.34, -.14, 6)]; [line(a, b, .005) for a, b in (((.11, .0), (.35, .0)), ((.35, 0), (.35, .22)), ((.35, .22), (.62, .22)), ((.35, 0), (.35, -.25)), ((.35, -.25), (.55, -.25)), ((.62, .16), (.62, .30)), ((.62, .30), (.72, .30)))]
    for x, y in ((-.70, -.38), (.70, -.37), (.71, .38), (-.69, .37)): q = Mesh(); wood(q, -.05, .05, -.035, .035, 0, .045, mat='dressed', c=.010); m.add(q, (x, y, h+.004), G.uniform(0, 3))


@piece('thorn rubbings', 'rubbings', 'hung', 'any', USE)
def _(m):
    h = 1.28; w = 2.1; wood(m, -w/2, w/2, .025, .055, h-.05, h+.03, mat='boards', col=.75); G = np.random.default_rng(6); u0, v0, u1, v1 = CLOTH['linen']; U4 = [(u0+.03, v0+.1), (u0+.04, v0+.1), (u0+.04, v0+.11), (u0+.03, v0+.11)]
    for i, (x, W, L) in enumerate(((-.80, .34, .98), (-.40, .36, 1.18), (0., .32, .80), (.40, .36, 1.06), (.81, .34, .94))):
        c = h-.07; T = np.linspace(0, 1, 6); y0 = lambda t, u: .030-.028*t**2-.012*math.sin(3*t+i)*abs(u)
        P = np.array([[(x+u*W/2+G.uniform(-.004, .004), y0(t, u), c-t*L) for u in (-1, 0, 1)] for t in T[::-1]]); lay(m, P, 'linen', W, L, np.array((1.05, .95, .76))*G.uniform(.9, 1.04)); lay(m, P+[0, .004, 0], 'linen', W, L, (.6, .54, .44), flip=True)
        for s in (-1, 1): round_(m, (x+s*W*.36, .028, h-.075), (x+s*W*.36, .002, h-.06), .008, 5, 'bronze')
        def ink(a, b, c_, d, k=1.):          # one stroke of the charcoal: a block of the carving that took it
            f = lambda a, q: (x+a*W, y0(q, 2*a)-(.006 if k > 3 else .013), c-q*L); m.quad('cloth', f(a, d), f(c_, d), f(c_, b), f(a, b), U4, np.array((.17, .15, .14))*k)
        full = ink
        for a_, b_ in ((.05, .36), (.36, .66), (.66, .93)): full(-.42, a_, .42, b_, 4.2+G.uniform(-.3, .3))          # the charcoal took the flat of the stone too
        for col, t in ((-1, .07), (1, .07)):
          while t < .84:
            e = .085*(1.6 if G.random() < .25 else 1.); kind = G.integers(0, 4); k = G.uniform(.7, 1.6); ink = lambda a, b, c_, d, k=1., col=col: full(col*.205+a*.50, b, col*.205+c_*.50, d, k)
            if kind == 0:
                for j in range(4): ink(-.36+.09*j, t+e*(.75-.25*j), -.27+.09*j, t+e*.95, k); ink(.27-.09*j, t+e*(.75-.25*j), .36-.09*j, t+e*.95, k)          # steps up to a door
            elif kind == 1:
                for a, b, c_, d in ((-.36, 0, .36, .16), (-.36, .16, -.26, .95), (-.26, .80, .22, .95), (.12, .36, .22, .80), (-.10, .36, .12, .52), (.28, .16, .36, .95)): ink(a, t+e*b, c_, t+e*d, k)          # a square spiral
            elif kind == 2:
                for a in (-.36, -.10, .16): ink(a, t+.1*e, a+.20, t+.32*e, k); ink(a, t+.42*e, a+.07, t+.9*e, k); ink(a+.13, t+.42*e, a+.20, t+.9*e, k); ink(a+.07, t+.7*e, a+.13, t+.9*e, k)
            else:
                ink(-.30, t+.10*e, .30, t+.22*e, k); ink(-.30, t+.82*e, .30, t+.94*e, k); ink(-.36, t+.22*e, -.28, t+.82*e, k); ink(.28, t+.22*e, .36, t+.82*e, k); ink(-.16, t+.38*e, -.04, t+.60*e, k); ink(.04, t+.38*e, .16, t+.60*e, k)          # a face with two eyes
            t += e+.022


@piece('thorn climbing gear', 'climbing gear', 'hung', 'any', USE)
def _(m):
    h = 1.42; wood(m, -.95, .95, .025, .06, h-.10, h, mat='boards', col=.78); X = (-.78, -.44, -.10, .30, .72)
    for x in X: round_(m, (x, .03, h-.05), (x, -.07, h-.03), .013, 6, 'bronze')
    rope(m, (-.78, -.02, h-.035), .105, .60, 1); rope(m, (.72, -.02, h-.035), .12, .72, 4)
    for x, z, a in ((-.44, h-.05, 1.),):          # a grapnel: ring, shank, four hooks
        round_(m, (x, -.035, z), (x, -.035, z-.36), .012, 6, 'bronze', IRON); A = np.linspace(0, 2.5, 6)
        for q in np.arange(4)*math.pi/2+.5: d = np.array([math.cos(q), math.sin(q)*.55, 0]); P = [np.array([x, -.035, z-.36])+d*.075*(1-math.cos(t))-np.array([0, 0, .055*math.sin(t)]) for t in A]; [round_(m, p, r, (.010-.0012*i), 5, 'bronze', IRON, r1=.0088-.0012*i, ends=False) for i, (p, r) in enumerate(zip(P, P[1:]))]
    x = -.10; round_(m, (x, -.03, h-.02), (x+.02, -.03, h-.62), .016, 6, 'boards', 1.1); plate(m, [(-.20, -.055), (-.10, -.012), (0, .0), (.12, -.014), (.13, .010), (0, .040), (-.10, .022)], (x, -.03, h-.09), (1, 0, 0), (0, 0, 1), .024, 'bronze', IRON)          # a short pick
    for s in (-.12, .12): round_(m, (.30+s*.4, -.03, h-.035), (.30+s, -.025, h-.16), .009, 5, 'joiner', rows='jlash', ends=False); round_(m, (.30+s, -.025, h-.16), (.30+s, -.02, h-1.36), .009, 5, 'joiner', rows='jlash', ends=False)          # a ladder of rope
    for i in range(6): z = h-.22-.215*i; round_(m, (.30-.155, -.03, z), (.30+.155, -.03, z), .014, 6, 'boards', 1.15)


# ---------------------------------------------------------------- what says whose a room is (PROGRAMME.md, the owners' looks)
WHOSE = 'nothing held is this thing at a room\'s size'
@piece('thorn long crate', 'long crate', 'store', 'any', WHOSE, tops=[(.56, .92, .26)])
def _(m):
    """As long as a coffin, and nailed like any other crate."""
    w, d, h = 1.98, .64, .56
    for s in (-1, 1):
        for k in range(3): wood(m, -w/2+.03, w/2-.03, s*(d/2-.022)-.011, s*(d/2-.022)+.011, .07+k*.152, .07+k*.152+.147, mat='boards', col=(1.0, .9, 1.06)[(k+s) % 3])
        for x in (-.90, -.30, .30, .90): wood(m, x-.04, x+.04, s*(d/2-.006)-.010, s*(d/2-.006)+.010, .055, h-.03, mat='boards', col=.80)
        for k in range(3): wood(m, s*(w/2-.03)-.012, s*(w/2-.03)+.012, -d/2+.03, d/2-.03, .07+k*.152, .07+k*.152+.147, mat='boards', col=(.9, 1.02, .95)[k])
        round_(m, (s*(w/2-.01), -.13, .36), (s*(w/2+.045), -.10, .30), .012, 5, 'joiner', rows='jlash'); round_(m, (s*(w/2+.045), -.10, .30), (s*(w/2+.045), .10, .30), .012, 5, 'joiner', rows='jlash'); round_(m, (s*(w/2+.045), .10, .30), (s*(w/2-.01), .13, .36), .012, 5, 'joiner', rows='jlash')
    boards(m, -w/2, w/2, -d/2, d/2, h-.03, h, 3, seed=8, mat='boards', col=.98, ends=False)
    for x in (-.72, 0., .72): wood(m, x-.045, x+.045, -d/2-.004, d/2+.004, h-.002, h+.016, mat='boards', col=.78); wood(m, x-.05, x+.05, -d/2+.02, d/2-.02, 0, .06, mat='boards', col=.7)


@piece('dres roll rack', 'roll rack', 'shelf', 'any', 'held scroll racks are one shelf high')
def _(m):
    """Rolls in their holes from the skirting to the ceiling: a house's whole paper."""
    w, d, h = 1.42, .36, 2.62; G = np.random.default_rng(21); X = np.linspace(-w/2+.045, w/2-.045, 6); Z = np.linspace(.42, h-.16, 9)
    wood(m, -w/2-.02, w/2+.02, -d/2-.02, d/2, 0, .10, 'jstep'); wood(m, -w/2, w/2, -d/2, d/2, .10, .42-.02, 'jplain'); wood(m, -w/2+.02, w/2-.02, d/2-.02, d/2, .40, h-.1, col=.5, skip='we')
    for e, a, b, st in ((.015, h-.14, h-.04, 'jfret'), (.05, h-.04, h, None)): wood(m, -w/2-e, w/2+e, -d/2-e, d/2, a, b, st)
    for x in X: wood(m, x-.014, x+.014, -d/2+.01, d/2-.02, .40, h-.14, skip='n')
    for z in Z[:-1]: wood(m, -w/2+.02, w/2-.02, -d/2+.015, d/2-.02, z-.022, z, skip='we')
    for s in (-1, 1): wood(m, s*(w/2-.02)-.03, s*(w/2-.02)+.03, -d/2-.012, -d/2+.012, .10, h-.14, 'jplain')
    for i in range(5):
        for j in range(8):
            a, b, z, H = X[i]+.016, X[i+1]-.016, Z[j], Z[j+1]-Z[j]-.03; x = a; n = 0
            if G.random() < .06: continue
            def roll(x, y, z, r, tint):
                T = np.linspace(0, math.tau, 8)[:-1]; round_(m, (x, y, z), (x, d/2-.03, z), r, 7, 'cloth', tint, ends=False); u0, v0, _, _ = CLOTH['linen']; U = [(u0+.04+math.cos(t)*.012, v0+.1+math.sin(t)*.012) for t in T]
                for q, e, k in ((r, 0, .72), (r*.45, .001, .16)): m.poly('cloth', np.array([(x+math.cos(t)*q, y-e, z+math.sin(t)*q) for t in T]), U, tint*k)
            full = G.random() < .45
            while x < b-.05:
                r = min(G.uniform(.028, .040), (b-x)/2); tint = np.array((1.0, .90, .70) if G.random() < .8 else (.62, .30, .22))*G.uniform(.62, 1.05); roll(x+r, -d/2+G.uniform(0, .07), z+r, r, tint); x += 2*r+.002; n += 1
            if n > 1: [roll((a+b)/2+q+G.uniform(-.01, .01), -d/2+G.uniform(.01, .06), z+.098, .032, np.array((1., .88, .68))*G.uniform(.7, 1.)) for q in ((-.035, .035) if full else (0.,))]


def hide(L, W, seed, n=22):
    """The outline of a skin laid open: neck, four short legs, the root of a tail; about (0, 0), its length along y."""
    G = np.random.default_rng(seed); K = [(0, .50), (.12, .49), (.17, .38), (.44, .43), (.50, .35), (.35, .23), (.32, 0), (.35, -.20), (.50, -.34), (.45, -.44), (.17, -.40), (.05, -.45), (.0, -.56)]; K = np.array([(x*W*G.uniform(.95, 1.05), y*L*G.uniform(.97, 1.03)) for x, y in K+[(-x, y) for x, y in K[-2:0:-1]]])
    P = []
    for a, b, c, d in zip(np.roll(K, 1, 0), K, np.roll(K, -1, 0), np.roll(K, -2, 0)): P += [b, (9*(b+c)-(a+d))/16]
    return np.array(P)
def skin(m, seed, L, W, f, tint, flip=False):
    """A hide as one skin: rings from its middle to its edge, each point where f puts it, the rim darker than the back."""
    O = hide(L, W, seed); T = (0., .5, .85, 1.); tint = np.asarray(tint, float); V = [[f(*(o*t), t) for o in O] for t in T]; n = len(O); uv = lambda o, t: (.31+o[0]*t*.9, .27+o[1]*t*.9)
    for a in range(3):
        for i in range(n):
            j = (i+1) % n; k = tint*(1., .90, .66)[a]; Q = [V[a][i], V[a+1][i], V[a+1][j], V[a][j]]; U = [uv(O[i], T[a]), uv(O[i], T[a+1]), uv(O[j], T[a+1]), uv(O[j], T[a])]
            if a == 0: Q, U = Q[1:], U[1:]; Q[2] = V[0][0]
            if flip: Q, U = Q[::-1], U[::-1]
            (m.tris if a == 0 else m.quad)('lime', *((Q, U) if a == 0 else (*Q, U)), k)
@piece('thorn leather pile', 'hide pile', 'store', 'any', WHOSE)
def _(m):
    G = np.random.default_rng(4); w, d = 1.3, .95; T = [(.52, .40, .27), (.36, .33, .22), (.62, .52, .38), (.30, .24, .18), (.46, .42, .28), (.58, .44, .30), (.34, .30, .24)]
    for x in (-.45, .45): wood(m, x-.05, x+.05, -d/2+.05, d/2-.05, 0, .07, mat='boards', col=.75)
    boards(m, -w/2, w/2, -d/2, d/2, .07, .095, 4, seed=2, mat='boards', col=.85, ends=False); z = .095
    for k in range(7):          # folded in three, each edge its own
        t = G.uniform(.055, .085); a, b = w/2-G.uniform(.03, .12), d/2-G.uniform(.03, .10); o = G.uniform(-.03, .03, 2); A = np.linspace(0, math.tau, 17); r = 1+.045*np.sin(3*A+k)+.03*np.sin(5*A+2*k); S = [np.sign(np.cos(A))*np.abs(np.cos(A))**.45*a*r, np.sign(np.sin(A))*np.abs(np.sin(A))**.45*b*r]
        R = np.array([np.column_stack((o[0]+S[0]*q, o[1]+S[1]*q, np.full(17, z+t*v)+(.012*np.sin(4*A+k) if 0 < v < 1 else 0))) for q, v in ((.96, 0), (1., .3), (1., .72), (.94, 1.), (0, 1.02))]); m.grid('lime', R, np.stack([np.broadcast_to(A*.35, R.shape[:2]), np.linspace(0, .5, len(R))[:, None]+np.zeros(R.shape[:2])], -1), T[k]); z += t
    skin(m, 5, 1.55, 1.25, lambda x, y, t: (x+.05, y*.0+np.clip(y, -d/2-.02, d/2+.02), z+.012+.01*math.sin(9*x+5*y)-max(0, abs(y)-d/2)*.85), (.60, .48, .33), flip=False)
@piece('thorn leather frame', 'hide frame', 'hung', 'any', WHOSE)
def _(m):
    w, h = 1.24, 1.62
    for s in (-1, 1): round_(m, (s*w/2, .045, .0), (s*(w/2-.02), .045, h), .028, 7)
    for z in (.10, h-.10): round_(m, (-w/2-.08, .02, z), (w/2+.08, .02, z), .026, 7); [lash(m, (s*w/2, .033, z), (0, 0, 1), .036, .07) for s in (-1, 1)]
    c = h/2; skin(m, 3, 1.28, 1.02, lambda x, y, t: (x, -.004-.030*(1-t*t), c+y), (.66, .54, .38), flip=True); O = hide(1.28, 1.02, 3)
    for o in O[::4]:          # laced to the poles all round
        x, z = o[0], c+o[1]; e = (math.copysign(w/2, x), z) if abs(x)/w > abs(o[1])/h*.72 else (x*1.1, .10 if o[1] < 0 else h-.10); round_(m, (x*.97, -.002, c+o[1]*.97), (e[0], .0, e[1]), .009, 4, 'joiner', .55, rows='jlash', ends=False)


@piece('thorn great pot', 'great pot', 'store', 'any', 'held pots are for one household')
def _(m):
    """A pot for thirty, on three feet, with its ladle and its lid against it."""
    P = [(.10, .10), (.30, .14), (.40, .26), (.43, .42), (.40, .56), (.355, .63), (.35, .66), (.385, .69), (.385, .71), (.36, .715)]; turn(m, 'bronze', (0, 0, 0), P, 18, (.62, .58, .55)); I = [(.36, .715), (.34, .66), (.33, .60)]
    turn(m, 'bronze', (0, 0, 0), I, 18, (.35, .33, .31)); turn(m, 'cloth', (0, 0, 0), [(.345, .612), (.0, .618)], 18, (.80, .66, .40)); inside(m, 'ochre')
    for a in (.5, 2.6, 4.7): d = np.array([math.cos(a), math.sin(a), 0]); round_(m, d*.24+[0, 0, .20], d*.34, .034, 6, 'bronze', (.6, .56, .53), r1=.024)
    for s in (-1, 1): A = np.linspace(0, math.pi, 6); Q = [np.array([s*(.395+.055*math.sin(t)), -.07*math.cos(t), .55+.03*math.sin(t)]) for t in A]; [round_(m, a, b, .013, 5, 'bronze', (.7, .66, .62), ends=False) for a, b in zip(Q, Q[1:])]
    round_(m, (.10, .06, .60), (.33, .20, 1.02), .013, 6, 'boards', 1.1)


@piece('thorn sickle rack', 'sickle rack', 'hung', 'any', WHOSE)
def _(m):
    h = .98; wood(m, -.75, .75, .025, .06, h-.11, h, mat='boards', col=.82); wood(m, -.75, .75, .03, .05, .42, .49, mat='boards', col=.72)
    for i, x in enumerate((-.60, -.36, -.12, .12, .60)):          # one lent out
        round_(m, (x, .03, h-.05), (x, -.075, h-.035), .012, 6); s = 1 if i % 2 else -1; round_(m, (x, -.045, h-.02), (x, -.045, h-.20), .017, 6, 'boards', 1.15); round_(m, (x, -.045, h-.20), (x, -.045, h-.225), .021, 6, 'bronze')
        A = np.linspace(-.25, 3.0, 11); C = np.array([x, h-.375]); O = [(x+s*.150*math.sin(t)*1., C[1]+.150*math.cos(t)) for t in A]; I = [(x+s*(.150-.034*math.sin(max(0, min(math.pi, (t+.25)/3.25*math.pi))))*math.sin(t), C[1]+(.150-.034*math.sin((t+.25)/3.25*math.pi))*math.cos(t)) for t in A]
        for k in range(10): a, b, c, d = O[k], O[k+1], I[k+1], I[k]; Q = [(p[0], -.045, p[1]) for p in (a, b, c, d)]; U = [(.2+k*.03, .2), (.23+k*.03, .2), (.23+k*.03, .24), (.2+k*.03, .24)]; m.quad('bronze', *Q, U, 1.1); m.quad('bronze', *Q[::-1], U[::-1], 1.0)


@piece('thorn candle bank', 'candle bank', 'store', 'any', 'held stands carry one candle or three')
def _(m):
    """Steps of dark wood with a candle for everybody who came: the wax has run and set where it fell."""
    G = np.random.default_rng(13); w = 1.10
    for k, (y0, z) in enumerate(((-.22, .62), (-.07, .76), (.08, .90))): wood(m, -w/2, w/2, y0, y0+.145, z-.03, z, 'jfret'); wood(m, -w/2+.02, w/2-.02, y0+.01, y0+.03, z-.14 if k else z-.10, z-.03, 'jstep', skip='we')
    for x in (-w/2+.05, w/2-.05): plate(m, [(-.20, 0), (.20, 0), (.215, .87), (.08, .87), (.07, .73), (-.07, .73), (-.08, .59), (-.215, .59)], (x, 0, 0), (0, 1, 0), (0, 0, 1), .035)
    wood(m, -w/2+.06, w/2-.06, -.02, .02, .16, .22)
    for k, (y, z) in enumerate(((-.15, .62), (.0, .76), (.15, .90))):
        n = 7-k % 2
        for x in np.linspace(-w/2+.10, w/2-.10, n)+G.uniform(-.015, .015, n):
            L = G.uniform(.05, .17); r = G.uniform(.018, .026); c = (.95, .88, .70); turn(m, 'lime', (x, y, z), [(r*2.1, 0), (r*1.7, .010), (r*1.05, .022), (r, L*.8), (r*1.04, L), (r*.6, L-.006), (0, L-.008)], 7, c); round_(m, (x, y, z+L-.008), (x+.003, y, z+L+.014), .0025, 3, 'beam', .15)


# ---------------------------------------------------------------- stores: wood, clay and basket work, made in Thorn
# ---------------------------------------------------------------- a warehouse's goods, by the ton (studies/furnished-countinghouse.jpg)
TON = 'nothing held is goods in bulk: held sacks and crates come one at a time, and forty of them are forty draws'
def bale(m, c, w, d, h, yaw=0., col=1.):
    """Goods pressed into matting and roped twice: it swells between the ropes."""
    R = np.array([[math.cos(yaw), math.sin(yaw), 0], [-math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]]); c = np.asarray(c, float); X = np.array([-1, -.74, -.46, 0, .46, .74, 1]); S = np.array([-.5, .7, -.25, 1, -.25, .7, -.5])*.062; T = np.array([-1, -.45, .45, 1]); B = 1-T**2; u0, v0, u1, v1 = PLAIT
    def put(P, UV, k=1.): m.grid('weave', P@R+c, UV, np.asarray(col)*k)
    ease = lambda s, t: 1-.05*s**4*t**4
    for ax, side in ((1, -1), (1, 1), (2, 1), (2, -1)):          # the four long faces
        a, b = (d/2, h/2) if ax == 1 else (h/2, d/2); P = np.zeros((4, 7, 3))
        for j, t in enumerate(T):
            for i, x in enumerate(X): P[j, i, 0] = x*w/2*(1-.03*t*t); P[j, i, ax] = side*(a+S[i]*B[j]*(ax == 1 or side > 0)-.02*t**4); P[j, i, 3-ax] = t*b*ease(x, t)
        put(P+[0, 0, h/2], np.array([[(u0+(u1-u0)*(x+1)/2, v0+(v1-v0)*(t+1)/2) for x in X] for t in T]), .93+.07*(ax == 2))
    for s in (-1, 1):          # and its two sewn ends
        P = np.array([[(s*(w/2*(1-.03*t*t)+.03*(1-t*t)*(1-u*u)), u*d/2*ease(1, t)-0*.02*u, h/2+t*h/2*ease(1, u)) for u in T] for t in T]); put(P, np.array([[(u0+(u1-u0)*(u+1)/2, v0+(v1-v0)*(t+1)/2) for u in T] for t in T]), .86)
    v0_, v1_, _ = JOIN['jlash']
    for x in (-.46, .46):
        L = [(-d/2, .02), (-d/2-.012, h*.5), (-d/2, h-.02), (-d*.2, h+.012), (d*.2, h+.012), (d/2, h-.02), (d/2+.012, h*.5), (d/2, .02)]; Y = np.array(L)
        P = np.array([[(x*w/2+q, y*(1+k), h/2+(z-h/2)*(1+k)) for y, z in Y] for q, k in ((-.018, .0), (-.012, .035), (.012, .035), (.018, .0))]); m.grid('joiner', P@R+c, np.stack(np.broadcast_arrays(np.linspace(0, 1.6, len(Y))[None], np.linspace(v0_+.003, v1_-.003, 4)[:, None]), -1))
def sack(m, c, w, d, h, yaw=0., seed=1, col=1.):
    """A full grain sack on its side: round where the grain is, flat where it lies, each end sewn to a lip with two ears."""
    G = np.random.default_rng(seed); S = np.array([-1, -.955, -.90, -.72, -.30, .22, .70, .90, .955, 1]); N = 11; A = np.linspace(-.5*math.pi, 1.5*math.pi, N); R = np.array([[math.cos(yaw), math.sin(yaw)], [-math.sin(yaw), math.cos(yaw)]]); P = np.zeros((N, len(S), 3)); lump = 1+G.uniform(-.05, .05, (N, len(S))); lump[-1] = lump[0]
    for i, s in enumerate(S):
        e = abs(s); full = max(.075, (1-min(1, e/.97)**4.5)**.55); wide = 1+.06*(e > .99) if e > .93 else .90+.10*(1-e**4); wide = .90 if .93 < e < .99 else wide; y = np.sign(np.cos(A))*np.abs(np.cos(A))**.72; z = np.sign(np.sin(A))*np.abs(np.sin(A))**.80
        L = lump[:, i] if e < .85 else 1; P[:, i, 0] = s*w/2-np.sign(s)*.018*(1-y*y)*(e > .93); P[:, i, 1] = y*wide*d/2*L; P[:, i, 2] = h*.46+np.where(z < 0, z*.46, z*.54)*h*full*L-.05*h*(e > .93)
    P[..., :2] = P[..., :2]@R; P += np.asarray(c, float); lay(m, P, 'linen', w, 2*(d+h)*.86, col)
    for i in (0, -1): v = P[:, i]; k = (N-1)//2; lay(m, np.stack([v[:k+1], v[:k-1:-1]]), 'linen', d, .02, np.asarray(col)*.62, i == 0)          # the sewn lip has a thickness
@piece('thorn bales', 'bales', 'store', 'any', TON)
def _(m):
    for k, (x, y, z, yaw) in enumerate(((-.47, .02, 0, 1.55), (.47, -.02, 0, 1.60), (-.03, -.22, .53, .03), (.02, .24, .53, -.02), (-.30, .02, 1.06, 1.50))): bale(m, (x, y, z), .94, .88 if k < 2 or k == 4 else .46, .52, yaw, (1.0, .97, .9) if k % 2 else (.92, .84, .72))
@piece('thorn sack pile', 'sack pile', 'store', 'any', TON)
def _(m):
    G = np.random.default_rng(4); n = 0
    for k in range(5):
        for s in (-1, 1):
            if k == 4 and s > 0: continue
            q = s*.225; turned = k % 2; x, y = (q, 0) if turned else (0, q); sack(m, (x+G.uniform(-.02, .02), y+G.uniform(-.02, .02), k*.183), .88, .46, .215, (math.pi/2 if turned else 0)+G.uniform(-.06, .06), n, np.array(((.80, .66, .46), (.72, .62, .47), (.86, .70, .44))[n % 3])*G.uniform(.86, 1.06)); n += 1
@piece('thorn rice bin', 'rice bin', 'store', 'any', TON)
def _(m):
    w, d, h = 1.5, .78, .74
    for k in range(3):
        z0, z1 = .05+k*.23, .05+k*.23+.224
        for s in (-1, 1): wood(m, -w/2, w/2, *sorted((s*(d/2-.035), s*d/2)), z0, z1, mat='boards', col=.74+.07*((k+s) % 3), c=.005)
        for x in (-w/2+.017, 0, w/2-.017): wood(m, x-.017, x+.017, -d/2+.03, d/2-.03, z0, z1, mat='boards', col=.72+.05*k, c=.004)
    for x in (-w/2, 0, w/2):
        for s in (-1, 1): wood(m, x-.045, x+.045, *sorted((s*(d/2-.005), s*(d/2+.035))), 0, h+.03, mat='boards', col=.62, c=.006)
    for x, lift, seed in ((-w/4, .13, 1), (w/4, .02, 2)):
        G = np.random.default_rng(seed); A, B = np.linspace(-1, 1, 7), np.linspace(-1, 1, 5); a, b = w/4-.02, d/2-.036
        P = np.array([[(x+u*a, v*b, h-.16+lift*(1-u*u)*(1-v*v*.8)+G.uniform(-.008, .008)) for u in A] for v in B]); lay(m, P, 'linen', .7, .6, (.95, .80, .50))
    bowl = [(.05, 0), (.10, .03), (.13, .075), (.12, .078), (.09, .035), (0, .02)]; m.lathe('beam', (.36, -.05, h-.13), bowl, 10, 1.)


STORE = 'held stores of this kind are mixed Nordic and Saxhleel; the city\'s own carry its bands'
CLAY_ = dict(red=(.40, .21, .13), brown=(.26, .17, .10), green=(.17, .19, .09), blue=(.11, .19, .18), pale=(.60, .50, .36))
def jar(m, prof, col, n=14, glaze=None, c=(0, 0, 0)):
    P = np.array(prof); m.lathe('lime', c, prof, n, np.array(CLAY_[col]).mean() if np.ndim(col) else 1., vscale=2., wraps=1); P_, U, C, N = m.parts['lime'][-1]; k = np.array(CLAY_[col]); C = np.ones_like(C)*k
    if glaze: z = P_[..., 2]-c[2]; a = P[:, 1].max()*.52+.03*np.sin(np.arctan2(P_[..., 1]-c[1], P_[..., 0]-c[0])*5); C = np.where((z > a)[..., None], np.array(CLAY_[glaze]), C)
    m.parts['lime'][-1] = (P_, U, C, N)


@piece('thorn tall jar', 'tall jar', 'store', 'any', STORE)
def _(m):
    jar(m, [(.12, 0), (.13, .02), (.20, .30), (.232, .52), (.225, .68), (.165, .84), (.105, .90), (.10, .96), (.128, .985), (.128, 1.005), (.10, 1.0), (.085, .93)], 'red', 16, 'green'); [round_(m, (s*.10, 0, .955), (s*.185, 0, .93), .016, 6, 'lime', CLAY_['green'], ends=False) or round_(m, (s*.185, 0, .93), (s*.205, 0, .77), .016, 6, 'lime', CLAY_['green'], r1=.02, ends=False) for s in (-1, 1)]
    m.lathe('beam', (0, 0, .97), [(.10, 0), (.10, .035), (.03, .045), (.028, .075), (0, .08)], 10, .9)
@piece('thorn wide jar', 'wide jar', 'store', 'any', STORE)
def _(m): jar(m, [(.13, 0), (.14, .015), (.215, .16), (.235, .30), (.21, .43), (.15, .52), (.145, .55), (.172, .57), (.172, .59), (.14, .585), (.13, .52)], 'brown', 16, 'blue'); turn(m, 'cloth', (0, 0, .565), [(.185, -.03), (.18, .03), (.12, .045), (0, .05)], 12, (.9, .8, .6)); inside(m, 'linen'); lash(m, (0, 0, .565), (0, 0, 1), .150, .02)


def basket(m, prof, lid=False, handles=False, n=14, sq=1.):
    woven(m, (0, 0, 0), prof, n, sq); R, H = prof[-1]; coil(m, (0, 0, 0), R, H, .013, n, sq); coil(m, (0, 0, 0), prof[0][0], .012, .012, n, sq); inner = [(prof[0][0]*.9, .04), (R-.012, H)]; m.lathe('joiner', (0, 0, 0), inner, n, .5, sq, wraps=1); P, U, C, N = m.parts['joiner'][-1]; v0, v1, _ = JOIN['jlash']; m.parts['joiner'][-1] = (P[:, ::-1], np.dstack((U[:, ::-1, 0], v0+.003+(U[:, ::-1, 1] % 1)*(v1-v0)*.9)), C, -N[:, ::-1])
    if lid: woven(m, (0, 0, H), [(R+.012, .0), (R+.014, .03), (R*.7, .06), (.03, .078), (.028, .1), (0, .104)], n, sq); coil(m, (0, 0, H), R+.012, .012, .012, n, sq)
    if handles:
        for s in (-1, 1): a = np.linspace(0, math.pi, 6); P = np.column_stack((np.full(6, s*(R+.004)), .055*np.cos(a), H-.01+.085*np.sin(a))); [round_(m, p, q, .010, 5, 'joiner', rows='jlash', ends=False) for p, q in zip(P, P[1:])]
@piece('thorn lidded basket', 'lidded basket', 'store', 'any', STORE)
def _(m): basket(m, [(.15, 0), (.19, .10), (.208, .22), (.195, .36), (.17, .43)], True)
@piece('thorn wide basket', 'wide basket', 'store', 'any', STORE)
def _(m): basket(m, [(.15, 0), (.185, .08), (.20, .20), (.198, .26)], False, True); cushion(m, (0, 0, .15), .33, .31, .13, 'linen', 5, 5, .4, 8)


@piece('thorn crate', 'crate', 'store', 'any', STORE)
def _(m):
    w, d, h = .64, .44, .36
    for k in range(3): z = .012+k*(h-.02)/3; [wood(m, -w/2+.012, w/2-.012, s*(d/2-.018)-.01, s*(d/2-.018)+.01, z, z+(h-.02)/3-.006, mat='boards', col=.72+.09*((k+s) % 3), c=.004) for s in (-1, 1)]; [wood(m, s*(w/2-.018)-.01, s*(w/2-.018)+.01, -d/2+.03, d/2-.03, z, z+(h-.02)/3-.006, mat='boards', col=.74+.08*((k+s) % 2), c=.004) for s in (-1, 1)]
    for i in (-1, 1):
        for j in (-1, 1): wood(m, i*(w/2-.03)-.03, i*(w/2-.03)+.03, *sorted((j*(d/2-.012), j*d/2)), 0, h, mat='boards', col=.66, c=.004)
    boards(m, -w/2, w/2, -d/2, d/2, h-.004, h+.02, 3, .003, .84, 'boards', ends=False); [wood(m, x-.03, x+.03, -d/2+.01, d/2-.01, h+.02, h+.036, mat='boards', col=.68, c=.004, skip='b') for x in (-.22, .22)]
@piece('thorn barrel', 'store barrel', 'container', 'any', STORE, tops=[(.90, .24, .24)])
def _(m):
    n = 16; prof = [(.245, 0), (.275, .16), (.298, .34), (.302, .46), (.298, .58), (.275, .76), (.245, .92)]; r, z = np.array(prof).T; A = np.linspace(0, math.tau, n+1); G = np.random.default_rng(2)
    for i in range(n):
        c = (.66, .88, .76, .94)[i%4]*G.uniform(.95, 1.03); o = G.integers(0, 8)/8; P = np.array([[[q*math.cos(a), q*math.sin(a), h] for a in (A[i], A[i+1])] for q, h in zip(r, z)]); N = np.array([math.cos((A[i]+A[i+1])/2), math.sin((A[i]+A[i+1])/2), 0]); UV = np.stack(np.broadcast_arrays(np.array([o+.01, o+.075])[None], (z/2)[:, None]), -1)
        for j in range(6): m.quad('boards', P[j, 0], P[j, 1], P[j+1, 1], P[j+1, 0], [UV[j, 0], UV[j, 1], UV[j+1, 1], UV[j+1, 0]], c, [N*.7+P[j, 0]*[.9, .9, 0], N*.7+P[j, 1]*[.9, .9, 0], N*.7+P[j+1, 1]*[.9, .9, 0], N*.7+P[j+1, 0]*[.9, .9, 0]])
    v0, v1, _ = JOIN['jstrap']
    for a in (.05, .24, .64, .83): b = a+.04; q = np.interp([a, b], z, r)+.004; P = np.stack([np.column_stack((k*np.cos(A), k*np.sin(A), np.full(n+1, h))) for k, h in ((q[0]-.004, a), (q[0], a), (q[1], b), (q[1]-.004, b))]); m.grid('joiner', P, np.stack(np.broadcast_arrays(np.linspace(0, 1, n+1)[None], np.array([v0, v0+.002, v1-.002, v1])[:, None]), -1))
    R = np.column_stack((.232*np.cos(A[:-1]), .232*np.sin(A[:-1]), np.full(n, .90))); m.poly('boards', R, R[:, :2]/2, .8); m.lathe('boards', (0, 0, 0), [(.245, .92), (.232, .92), (.232, .90)], n, .6)
@piece('thorn firewood', 'firewood', 'store', 'any', 'fire logs are held as loose pieces; a tidy stack that reaches the wall is not')
def _(m): logs(m, .94, 4)
@piece('thorn short firewood', 'short firewood', 'store', 'any', 'as the long stack')
def _(m): logs(m, .56, 3)
def logs(m, w, rows):
    G = np.random.default_rng(rows); r = .052; z = r+.03
    for y in (-.13, .13): wood(m, -w/2, w/2, y-.02, y+.02, 0, .03, mat='boards', col=.6)
    for i in (-1, 1): [round_(m, (i*(w/2-.015), y, .02), (i*(w/2-.015), y, rows*.105+.12), .014, 5) for y in (-.13, .13)]
    for k in range(rows):
        n = int((w-.06)/(2*r+.004)); X = (np.arange(n)-(n-1)/2)*(w-.06)/n+(.03 if k % 2 else -.01)
        for x in X[: n-(k == rows-1)]:
            q = r*G.uniform(.85, 1.08); a = np.array([x, -.19+G.uniform(-.015, .015), z+G.uniform(-.004, .004)]); b = a*[1, 0, 1]+[0, .19, 0]; round_(m, a, b, q, 6, 'beam', G.uniform(.72, 1.), ends=False); P = np.array([a+[q*math.cos(t), 0, q*math.sin(t)] for t in np.arange(6)*math.tau/6]); m.poly('boards', P, np.column_stack((P[:, 0], P[:, 2])), (1., .92, .8))
        z += .098


@piece('thorn washstand', 'washstand', 'store', 'any', 'the held washstand is a driftwood trough')
def _(m):
    for k in range(3): a = k*math.tau/3+math.pi/6; c, s = math.cos(a), math.sin(a); loft(m, [(.21*c, .21*s, 0, .024, .024), (.21*c, .21*s, .04, .024, .024), (.20*c, .20*s, .05, .017, .017), (.155*c, .155*s, .78, .020, .020)])
    ring = [(.19*math.cos(a), .19*math.sin(a)) for a in np.linspace(0, math.tau, 13)[:-1]]; plate(m, ring, (0, 0, .755), (1, 0, 0), (0, 1, 0), .035); plate(m, [(x*.86, y*.86) for x, y in ring], (0, 0, .28), (1, 0, 0), (0, 1, 0), .024)
    m.lathe('bronze', (0, 0, .69), [(.05, 0), (.13, .02), (.165, .08), (.165, .11), (.215, .112), (.222, .12), (.20, .126), (.155, .108), (.12, .035), (0, .025)], 18)
@piece('thorn coffer', 'scroll chest', 'store', 'any', 'no small coffer is held but Nordic ones')
def _(m): chest(m, .62, .36, .46, 'square', 1, True)


@piece('thorn screen', 'screen', 'store', 'Dunmer', 'no screen is held')
def _(m):
    q = Mesh(); w, h = .56, 1.72
    for s in (-1, 1): wood(q, s*(w/2-.018)-.018, s*(w/2-.018)+.018, -.016, .016, 0, h-.10)
    for z in (.10, .62, 1.50): wood(q, -w/2+.03, w/2-.03, -.013, .013, z, z+.05, skip='we')
    for y, n in ((-.006, 1), (.006, -1)):
        for kind, a, b in (('square', .15, .62), ('lattice', .67, 1.50)):
            t = Mesh(); panel(t, kind, -w/2+.036, w/2-.036, a, b, -.006); q.add(t, (0, 0, 0), 0 if n > 0 else math.pi)
    plate(q, [(-w/2, h-.17), (w/2, h-.17), (w/2, h-.08), (w/2-.07, h-.08), (w/2-.07, h-.03), (w/2-.14, h-.03), (w/2-.14, h+.02), (.06, h+.02), (.06, h+.06), (-.06, h+.06), (-.06, h+.02), (-w/2+.14, h+.02), (-w/2+.14, h-.03), (-w/2+.07, h-.03), (-w/2+.07, h-.08), (-w/2, h-.08)], (0, 0, 0), (1, 0, 0), (0, 0, 1), .028); stone(q, (0, -.014, h-.05), (0, -1, 0), .022)
    for i, a in enumerate((.42, -.42, .42)): m.add(q, ((i-1)*w*math.cos(a), .0, 0), a)
@piece('thorn wardrobe', 'wardrobe', 'store', 'Dunmer', 'held wardrobes are Nordic')
def _(m):
    w, d = 1.04, .54; plinth(m, w, d); carcass(m, w, d, .09, 1.90); wood(m, -w/2+.03, w/2-.03, -d/2+.006, d/2-.02, .09, 1.90, skip='webtn', col=.5); cupboard(m, w, d, .74, 1.88, 2, 'arch'); cupboard(m, w, d, .11, .72, 2, 'square'); crown(m, w, d, 1.90); [strap(m, s*(w/2-.10)-.06, s*(w/2-.10)+.06, -d/2-.012, -d/2+.0, z, z+.03) for s in (-1, 1) for z in (.90, 1.68)]
@piece('thorn drying rack', 'drying rack', 'store', 'Saxhleel', 'the held rack is one fish on a branch')
def _(m):
    w = 1.2
    for i in (-1, 1): [round_(m, (i*w/2, j*.26, 0), (i*(w/2-.06), -j*.05, 1.62), .022, 6, r1=.018) for j in (-1, 1)]; lash(m, (i*(w/2-.055), 0, 1.48), (0, 0, 1), .045, .08)
    round_(m, (-w/2-.04, 0, 1.50), (w/2+.04, 0, 1.50), .020, 7); round_(m, (-w/2+.03, 0, .74), (w/2-.03, 0, .74), .015, 6)          # under the hems, never through them
    for x, u, c, L in ((-.27, .30, 'ochre', .62), (.12, .20, 'linen', .50)): hang_over(m, x, u, 1.524, L, c)          # two lengths of washed cloth; fish and hides are the game's, hung by a goods row

# ---------------------------------------------------------------- the big working things of a full room (docs/rooms-for-furnishing.md, "How full a room is")
FULL = 'nothing the held sets have in this hand stands for this work at this size'
@piece('dres pantry', 'cupboard', 'shelf', 'Dunmer', FULL, tops=[(.82, .54, .17, .0), (2.068, .54, .16, .0)])
def _(m):
    """A larder: closed below, a ledge to work on, lattice doors above so the food can breathe."""
    w, d = 1.24, .50; plinth(m, w, d); carcass(m, w, d, .09, 1.95); wood(m, -w/2+.03, w/2-.03, -d/2+.008, d/2-.02, .09, .80, skip='webtn', col=.5); cupboard(m, w, d, .11, .775, 2, 'square'); boards(m, -w/2-.012, w/2+.012, -d/2-.02, d/2-.02, .79, .82, 2, ends=False, seed=3)
    wood(m, -w/2+.03, w/2-.03, -d/2+.06, d/2-.02, 1.22, 1.95, skip='webtn', col=.4); wood(m, -w/2+.03, w/2-.03, -d/2+.03, d/2-.02, 1.19, 1.22, skip='wen'); cupboard(m, w, d, 1.23, 1.93, 3, 'lattice', -d/2+.05); crown(m, w, d, 1.95)
    for s in (-1, 1): stone(m, (s*(w/2-.015), -d/2-.002, 1.02), (0, -1, 0), .012); [strap(m, s*(w/2-.10)-.05, s*(w/2-.10)+.05, -d/2-.012, -d/2, z, z+.025) for z in (.20, .66)]
@piece('reed cupboard', 'saxhleel cupboard', 'shelf', 'Saxhleel', MARSH, tops=[(.84, .50, .18), (1.24, .50, .18), (1.64, .52, .18)])
def _(m):
    """Poles and boards, its lower half shut with two doors of plaited reed on frames."""
    w, d = 1.20, .48; x, y = w/2-.04, d/2-.04
    for i in (-1, 1):
        for j in (-1, 1): round_(m, (i*x, j*y, 0), (i*x*.99, j*y, 1.74+.04*i*j), .027, 7, r1=.021)
    for z in (.14, .84, 1.24, 1.64):
        for i in (-1, 1): round_(m, (i*x, -d/2, z-.045), (i*x, d/2, z-.045), .017, 6); [lash(m, (i*x*.995, j*y, z-.045), (0, 0, 1), .031, .05) for j in (-1, 1)]
        for k, (a, b) in enumerate(((-.215, -.076), (-.072, .072), (.076, .215))): wood(m, -w/2+.01*k, w/2-.012*k, a, b, z-.028, z, mat='boards', col=.80+.07*k, c=.006)
    u0, v0, u1, v1 = PLAIT
    def mat_(a, b, n, z0=.17, z1=.785):          # a plaited sheet in its frame, a : b across, n the way it looks
        a, b, n = (np.asarray(q, float) for q in (a, b, n)); P = np.array([[(*(a+(b-a)*s+n*.008*math.sin(s*math.pi)), z) for s in (0, .5, 1)] for z in (z0, z1)]); m.grid('weave', P, np.array([[(u0+(u1-u0)*s, v0+(v1-v0)*t) for s in (0, .5, 1)] for t in (0, 1)]), .92)
    for s in (-1, 1):
        a, b = sorted((s*.012, s*(x-.035))); mat_((a, -y-.004), (b, -y-.004), (0, -1))
        for p, q in (((a, .17), (b, .17)), ((a, .785), (b, .785)), ((a+.008, .16), (a+.008, .795)), ((b-.008, .16), (b-.008, .795))): round_(m, (p[0], -y-.014, p[1]), (q[0], -y-.014, q[1]), .012, 5)
        round_(m, (s*.045, -y-.024, .42), (s*.045, -y-.024, .54), .009, 5, 'joiner', rows='jlash')
        mat_((s*(x+.006), -s*(y-.02)), (s*(x+.006), s*(y-.02)), (s, 0))
@piece('watch press', 'wardrobe', 'store', 'watch', WATCH)
def _(m):
    """The tall plank cupboard a guard room hangs its coats and keeps its spare kit in."""
    w, d, h = 1.16, .52, 1.86; E = [(-d/2, 0), (-.10, 0), (0, .08), (.10, 0), (d/2, 0), (d/2, h), (-d/2+.02, h)]
    for s in (-1, 1): plate(m, E, (s*(w/2-.02), 0, 0), (0, 1, 0), (0, 0, 1), .04, 'boards', .78)
    wood(m, -w/2+.04, w/2-.04, d/2-.03, d/2, .10, h, mat='boards', col=.55, skip='we'); wood(m, -w/2+.04, w/2-.04, -d/2+.03, d/2-.03, .10, .13, mat='boards', col=.7); boards(m, -w/2-.03, w/2+.03, -d/2-.03, d/2, h, h+.035, 2, .003, .86, 'boards', seed=4)
    X = np.linspace(-w/2+.045, w/2-.045, 7)
    for k, (a, b) in enumerate(zip(X, X[1:])): wood(m, a+.002+.003*(k == 3), b-.002-.003*(k == 2), -d/2+.004, -d/2+.028, .115, h-.012, mat='boards', col=(.80, .90, .84, .92, .82, .88)[k], c=.003)
    for s in (-1, 1):
        a, b = sorted((s*.02, s*(w/2-.05))); [(wood(m, a, b, -d/2-.014, -d/2+.004, z, z+.075, mat='boards', col=.70, c=.004), plate(m, [(0, -.028), (.26, -.020), (.31, -.034), (.355, 0), (.31, .034), (.26, .020), (0, .028)] if s < 0 else [(0, -.028), (0, .028), (-.26, .020), (-.31, .034), (-.355, 0), (-.31, -.034), (-.26, -.020)], (s*(w/2-.028), -d/2-.020, z+.0375), (1, 0, 0), (0, 0, 1), .010, 'bronze', .9, back=False), round_(m, (s*(w/2-.030), -d/2-.026, z-.02), (s*(w/2-.030), -d/2-.026, z+.095), .015, 8, 'bronze')) for z in (.30, 1.50)]
        n = math.atan2(1.12, s*(w/2-.11)); q = np.array([math.cos(n), math.sin(n)]); p = np.array([-q[1], q[0]])*.032; A, B = np.array([s*.045, .385]), np.array([s*(w/2-.08), 1.49]); plate(m, [tuple(A-p), tuple(B-p), tuple(B+p), tuple(A+p)] if s > 0 else [tuple(A+p), tuple(B+p), tuple(B-p), tuple(A-p)], (0, -d/2-.005, 0), (1, 0, 0), (0, 0, 1), .016, 'boards', .72)
    for s in (-1, 1): wood(m, *sorted((s*(w/2+.004), s*(w/2-.050))), -d/2-.012, -d/2+.03, .02, h-.004, mat='boards', col=.52)          # the frame stands proud of the doors, and is darker
    wood(m, -w/2+.05, w/2-.05, -d/2-.012, -d/2+.03, .02, .112, mat='boards', col=.55); wood(m, -w/2+.05, w/2-.05, -d/2-.012, -d/2+.03, h-.07, h-.004, mat='boards', col=.55); round_(m, (.075, -d/2-.016, 1.02), (.075, -d/2-.050, 1.02), .010, 6, 'bronze'); round_(m, (-.075, -d/2-.016, 1.02), (-.075, -d/2-.050, 1.02), .010, 6, 'bronze'); [round_(m, (s*.075, -d/2-.046, 1.02), (s*.075, -d/2-.046, .90), .008, 6, 'bronze') for s in (-1, 1)]
    wood(m, -.13, .13, -d/2-.030, -d/2-.014, .93, .975, mat='bronze', c=.003); plate(m, [(-.035, .03), (.035, .03), (.035, -.03), (0, -.055), (-.035, -.03)], (.0, -d/2-.036, .92), (1, 0, 0), (0, 0, 1), .014, 'bronze')
@piece('thorn store rack', 'rough open shelf', 'shelf', 'any', FULL, tops=[(.20, .92, .28), (.82, .92, .28), (1.44, .92, .28)])
def _(m):
    """Deep staging for a store: squared posts, a brace at each end, boards a sack can be dropped on."""
    w, d, h = 2.0, .68, 1.86; x, y = w/2-.05, d/2-.045
    for i in (-1, 0, 1):
        for j in (-1, 1): wood(m, i*x-.045, i*x+.045, j*y-.04, j*y+.04, 0, h+.03*i*j, mat='boards', col=.70+.04*j)
        for z in (.20, .82, 1.44): wood(m, i*x-.035, i*x+.035, -y+.04, y-.04, z-.115, z-.032, mat='boards', col=.66)
    for z in (.20, .82, 1.44):
        for j in (-1, 1): wood(m, -w/2-.03, w/2+.03, j*(y-.055)-.022, j*(y-.055)+.022, z-.105, z-.034, mat='boards', col=.74)
        boards(m, -w/2+.0, w/2-.0, -y+.045, y-.045, z-.032, z, 3, .004, .86, 'boards', ends=False, seed=int(z*30))
    for i in (-1, 1): a, b = (-y*i, .24), (y*i, 1.36); round_(m, (i*(x+.052), a[0], a[1]), (i*(x+.052), b[0], b[1]), .020, 6)
    wood(m, -w/2+.02, w/2-.02, y+.005, y+.032, 1.66, 1.74, mat='boards', col=.72)
@piece('thorn cask cradle', 'cask cradle', 'store', 'any', TON)
def _(m):
    """Three casks on their sides in a cradle, a tap in each of the lower two."""
    R = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)          # stood up -> laid along y
    for x, z in ((-.325, .40), (.325, .40), (0, .925)):
        q = Mesh(); PIECES['thorn barrel']['make'](q)
        for mat, rows in q.parts.items():
            for P, U, C, N in rows: m.parts.setdefault(mat, []).append((np.asarray(P)@R+[x, .46, z], U, C, np.asarray(N)@R))
        for y, s in ((.445, 1),): round_(m, (x, y-.02, z), (x, y+.005, z), .234, 14, 'boards', .62)
        if z < .5: round_(m, (x, -.42, z-.13), (x, -.55, z-.14), .016, 7, 'bronze'); round_(m, (x, -.525, z-.13), (x, -.525, z-.075), .008, 5, 'bronze'); round_(m, (x-.03, -.525, z-.075), (x+.03, -.525, z-.075), .008, 5, 'bronze')
    for y in (-.27, .27):
        wood(m, -.72, .72, y-.05, y+.05, 0, .10, mat='boards', col=.70)
        for x, s in ((-.66, 1), (.66, -1), (-.0, 1), (0, -1)): b = [(0, .10), (s*.16, .10), (0, .30)] if x else [(0, .10), (s*.13, .10), (0, .22)]; plate(m, b if s > 0 else b[::-1], (x, y, 0), (1, 0, 0), (0, 0, 1), .07, 'boards', .76)
    for x in (-.62, .62): wood(m, x-.04, x+.04, -.40, .40, .10, .135, mat='boards', col=.66)
@piece('dres long table', 'dunmer long table', 'table', 'Dunmer', FULL, tops=[(.84, 1.22, .44)])
def _(m): table(m, 2.50, .94, .84, n=5, seed=8); [leg(m, 0, s*.36, .80, .036, (0, 0), .05, gem=((0, s),)) for s in (-1, 1)]
@piece('hall long table', 'dunmer fine long table', 'table', 'hall', HALL, tops=[(.84, 1.28, .48)])
def _(m): ziggurat(m, 2.60, 1.0, .84, (-.92, 0, .92))
@piece('watch long table', 'long table', 'table', 'watch', WATCH, tops=[(.82, 1.16, .40)])
def _(m): trestle(m, 2.40, .86, .82, seed=7)
@piece('reed long table', 'saxhleel long table', 'table', 'Saxhleel', MARSH, tops=[(.80, 1.10, .38)])
def _(m): poletable(m, 2.28, .86, .80, 6); [round_(m, (0, j*.30, 0), (0, j*.32, .74), .026, 7) for j in (-1, 1)]
@piece('dres day bed', 'day bed', 'seat', 'Dunmer', FULL, spots=2)
def _(m):
    """A low couch with two scrolled ends, for whoever sits long or sleeps an hour."""
    w, d, h = 1.92, .70, .40
    for s in (-1, 1):
        E = [(-d/2, 0), (-d/2+.10, 0), (-d/2+.14, .06), (d/2-.14, .06), (d/2-.10, 0), (d/2, 0), (d/2, .74), (d/2-.05, .80), (d/2-.12, .74), (.06, .66), (-.06, .66), (-d/2+.12, .74), (-d/2+.05, .80), (-d/2, .74)]; plate(m, E, (s*(w/2-.02), 0, 0), (0, 1, 0), (0, 0, 1), .042); stone(m, (s*(w/2+.001), 0, .56), (s, 0, 0), .022); wood(m, s*(w/2-.02)-.028, s*(w/2-.02)+.028, -d/2+.10, d/2-.10, .655, .685, c=.006)
    boards(m, -w/2+.04, w/2-.04, -d/2+.03, d/2-.03, h-.035, h, 3, ends=False, seed=4)
    for j in (-1, 1): apron(m, (j*(-w/2+.04), j*(d/2-.05)), (j*(w/2-.04), j*(d/2-.05)), h-.035, .17, .022)
    for x, k in ((-.60, 1), (0, 2), (.60, 3)): cushion(m, (x, 0, h), .60, .60, .075, 'wine', 6, 5, seed=k)
    round_(m, (-w/2+.13, -.27, h+.145), (-w/2+.13, .27, h+.145), .075, 10, 'cloth', .8) if False else cushion(m, (-w/2+.15, 0, h+.065), .20, .56, .15, 'ochre', 5, 6, seed=9)
@piece('thorn cook table', 'cook table', 'table', 'any', FULL, tops=[(.88, .74, .30)])
def _(m):
    """A cook's bench: a thick block to cut on, a stone let in at one end for dough and fish, a slatted shelf for the pots below."""
    w, d, h = 1.60, .70, .88; x, y = w/2-.09, d/2-.09
    boards(m, -w/2, w/2-.52, -d/2, d/2, h-.09, h, 4, .003, .92, 'boards', ends=False, seed=5); wood(m, w/2-.518, w/2, -d/2, d/2, h-.09, h-.045, mat='boards', col=.74); wood(m, w/2-.512, w/2-.004, -d/2+.004, d/2-.004, h-.045, h, mat='flag', c=.008)
    for i in (-1, 1):
        for j in (-1, 1): wood(m, i*x-.045, i*x+.045, j*y-.045, j*y+.045, 0, h-.09, mat='boards', col=.78)
        wood(m, i*x-.03, i*x+.03, -y+.045, y-.045, .20, .28, mat='boards', col=.70); wood(m, i*x-.03, i*x+.03, -y+.045, y-.045, h-.20, h-.09, mat='boards', col=.72)
    for j in (-1, 1): wood(m, -x+.045, x-.045, j*y-.025, j*y+.025, h-.20, h-.09, mat='boards', col=.80)
    for k, q in enumerate(np.linspace(-y+.04, y-.04, 6)): wood(m, -x-.05, x+.05, q-.038, q+.038, .28, .302, mat='boards', col=.76+.05*(k % 3), c=.003)
    round_(m, (-w/2+.10, -d/2-.045, h-.13), (.10, -d/2-.045, h-.13), .012, 6, 'bronze'); [round_(m, (q, -d/2+.05, h-.13), (q, -d/2-.045, h-.13), .010, 5, 'bronze') for q in (-w/2+.14, .06)]
    round_(m, (-.20, -d/2-.045, h-.12), (-.20, -d/2-.050, h-.36), .006, 4, 'cloth', .9); plate(m, [(-.10, 0), (.10, 0), (.11, -.34), (.03, -.31), (-.04, -.35), (-.10, -.31)], (-.42, -d/2-.060, h-.125), (1, 0, 0), (0, 0, 1), .010, 'cloth', 1.)
    inside(m, 'linen')
@piece('thorn vat', 'vat', 'store', 'any', FULL)
def _(m):
    """A staved tub for soaking hides, reed or washing, its pole laid across the rim."""
    n, H = 18, .70; A = np.linspace(0, math.tau, n+1); G = np.random.default_rng(6); r0, r1, t = .50, .56, .034
    for i in range(n):
        a, b = A[i]+.006, A[i+1]-.006; e = H+G.uniform(-.012, .012); c = G.uniform(.70, .92); o = G.integers(0, 8)/8; at = lambda q, k, z: (q*math.cos(k), q*math.sin(k), z); mid = np.array([math.cos((a+b)/2), math.sin((a+b)/2), 0])
        uv = [(o+.01, 0), (o+.085, 0), (o+.085, .36), (o+.01, .36)]; m.quad('boards', at(r0, a, 0), at(r0, b, 0), at(r1, b, e), at(r1, a, e), uv, c, [mid]*4); m.quad('boards', at(r1-t, b, .30), at(r1-t, a, .30), at(r1-t, a, e), at(r1-t, b, e), uv, c*.7, [-mid]*4); m.quad('boards', at(r1, a, e), at(r1, b, e), at(r1-t, b, e), at(r1-t, a, e), uv, c*1.05, [np.array([0, 0, 1.])]*4)
    v0, v1, _ = JOIN['jstrap']
    for z in (.09, .52):
        q = np.interp([z, z+.05], [0, H], [r0, r1])+.005; P = np.stack([np.column_stack((k*np.cos(A), k*np.sin(A), np.full(n+1, h))) for k, h in ((q[0]-.005, z), (q[0], z), (q[1], z+.05), (q[1]-.005, z+.05))]); m.grid('joiner', P, np.stack(np.broadcast_arrays(np.linspace(0, 2, n+1)[None], np.array([v0, v0+.002, v1-.002, v1])[:, None]), -1))
    turn(m, 'lime', (0, 0, .56), [(r1-t-.008, 0), (.25, .004), (0, .006)], n, (.13, .15, .12)); round_(m, (-.60, -.16, H+.020), (.62, .10, H+.022), .020, 7); wood(m, -.70, -.52, -.215, -.125, H+.004, H+.028, mat='boards', col=.8)
@piece('thorn work bench', 'joiner bench', 'table', 'any', FULL, tops=[(.86, .60, .28)])
def _(m):
    """A bench to make things on: a thick top, a screw vice at one end, a rail of tools behind and a shelf for work begun."""
    w, d, h = 1.76, .68, .86; x, y = w/2-.16, d/2-.08
    boards(m, -w/2, w/2, -d/2, d/2, h-.08, h, 3, .003, .90, 'boards', ends=False, seed=12)
    for i in (-1, 1):
        for j in (-1, 1): plate(m, [(-.05, 0), (.05, 0), (.045, h-.08), (-.045, h-.08)], (i*x, j*y, 0), (1, 0, 0), (0, 0, 1), .085, 'boards', .76)
        wood(m, i*x-.03, i*x+.03, -y+.04, y-.04, .14, .23, mat='boards', col=.70); wood(m, i*x-.035, i*x+.035, -y+.04, y-.04, h-.18, h-.08, mat='boards', col=.72)
    for j in (-1, 1): wood(m, -x-.10, x+.10, j*(y-.01)-.022, j*(y-.01)+.022, .15, .22, mat='boards', col=.74)
    boards(m, -x-.02, x+.02, -y+.04, y-.04, .23, .255, 3, .004, .80, 'boards', ends=False, seed=2)
    wood(m, -w/2+.02, -w/2+.30, -d/2-.085, -d/2-.035, h-.24, h-.004, mat='boards', col=.84); round_(m, (-w/2+.16, -d/2-.16, h-.12), (-w/2+.16, -d/2+.02, h-.12), .022, 8, 'beam'); round_(m, (-w/2+.03, -d/2-.15, h-.12), (-w/2+.29, -d/2-.15, h-.12), .011, 6, 'beam')
    wood(m, -w/2+.04, w/2-.04, d/2-.03, d/2-.004, h, h+.09, mat='boards', col=.72)
    for k, q in enumerate(np.linspace(-.62, .66, 6)): L = (.12, .16, .10, .14, .18, .11)[k]; round_(m, (q, d/2-.045, h+.03), (q, d/2-.045, h+.03+L), .011, 6, 'beam', .9); round_(m, (q, d/2-.045, h+.03+L), (q, d/2-.045, h+.05+L), .014, 6, 'bronze')



# ---------------------------------------------------------------- a house that stands empty, and a house of divers
def sheeted(m, boxes, w, d, at=(0., 0.), region='linen', col=1., step=.066, seed=1, turns=420, slip=.25, tuck=None, bands=()):
    """A cloth w by d let fall over blocks (x0, x1, y0, y1, top) and drawn where it comes to rest: its folds and its corners are those the blocks give it. tuck: the line (y, z) it is first laid it is first laid along, from its front hem. bands: stripes woven across it, (rows from the front hem, rows wide, cloth, shade)."""
    G = np.random.default_rng(seed); nx, ny = round(w/step)+1, round(d/step)+1; X, Y = np.meshgrid(np.linspace(-w/2, w/2, nx)+at[0], np.linspace(-d/2, d/2, ny)+at[1]); P = np.stack([X, Y, np.full(X.shape, max(b[4] for b in boxes)+.05)+G.uniform(0, .012, X.shape)], -1)
    if tuck: T = np.array(tuck, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(T, axis=0).T))]; f = np.linspace(0, d, ny)[:, None]; P[..., 1], P[..., 2] = np.interp(f, L, T[:, 0]), np.interp(f, L, T[:, 1])+G.uniform(0, .008, X.shape)
    Q = P.copy(); lx, ly = w/(nx-1), d/(ny-1); B = [np.array(b)+(-.011, .011, -.011, .011, .009) for b in boxes]
    pairs = [((slice(None), slice(a, nx-k, 2*k)), (slice(None), slice(a+k, nx, 2*k)), k*lx, g) for k, g in ((1, .5), (2, .10)) for a in range(2*k)]+[((slice(a, ny-k, 2*k), slice(None)), (slice(a+k, ny, 2*k), slice(None)), k*ly, g) for k, g in ((1, .5), (2, .10)) for a in range(2*k)]
    pairs += [((slice(a, ny-1, 2), slice(0, nx-1)), (slice(a+1, ny, 2), slice(1, nx)), math.hypot(lx, ly), .18) for a in (0, 1)]+[((slice(a, ny-1, 2), slice(1, nx)), (slice(a+1, ny, 2), slice(0, nx-1)), math.hypot(lx, ly), .18) for a in (0, 1)]
    for k in range(turns):
        V = (P-Q)*.965; Q = P.copy(); W = P.copy(); P = P+V; P[..., 2] -= .0021
        for _ in range(5):
            for a, b, L, g in pairs:
                n = min(P[a].shape[0], P[b].shape[0]), min(P[a].shape[1], P[b].shape[1]); A, C = P[a][:n[0], :n[1]], P[b][:n[0], :n[1]]; e = C-A; l = np.linalg.norm(e, axis=-1, keepdims=True); f = g*(l-L)/np.maximum(l, 1e-9)*e; A += f; C -= f
        for x0, x1, y0, y1, z in B:          # out of a block by the side it came in at, and held there by its own weight
            D, O = (np.stack([V[..., 0]-x0, x1-V[..., 0], V[..., 1]-y0, y1-V[..., 1], z-V[..., 2]], -1) for V in (P, W)); k_ = (D > 0).all(-1); i = O.argmin(-1)
            for j, (ax, v) in enumerate(((0, x0), (0, x1), (1, y0), (1, y1), (2, z))): q = k_ & (i == j); P[q, ax] = v; Q[q] = P[q]-(P[q]-Q[q])*slip
        q = P[..., 2] < .012; P[q, 2] = .012; Q[q] = P[q]-(P[q]-Q[q])*.3
    P = np.round(P, 4); N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); lay(m, P, region, w, d, col); V, U, C, M = m.parts['cloth'][-1]; m.parts['cloth'].append((V[:, ::-1]-M[:, ::-1]*.006, U[:, ::-1], C[:, ::-1]*.7, -M[:, ::-1]))          # its inner face, cut along the same lines
    for E, M in ((P[0], N[0]), (P[-1][::-1], N[-1][::-1]), (P[:, -1], N[:, -1]), (P[::-1, 0], N[::-1, 0])): lay(m, np.stack([E-M*.012, E+M*.004]), region, len(E)*step, .03, np.asarray(col)*.72)          # the hem, twice as thick
    R = np.arange(len(P)); at_ = lambda A, q: np.stack([np.interp(q, R, A[:, j, k]) for j in range(A.shape[1]) for k in range(3)]).reshape(-1, 3)
    for q, h, reg, c_ in bands:
        rows = sorted({q, q+h, *(x for x in R if q+.02 < x < q+h-.02)}); lay(m, np.stack([at_(P, x)+at_(N, x)*.004 for x in rows]), reg, w, h*step, np.asarray(col)*c_)
    return P


@piece('thorn sheeted settle', 'settle', 'store', 'any', 'tried the held corner settle: its picture shows a bare seat in use, and nothing held is furniture under a sheet')
def _(m):
    w = 1.42
    for x in (-w/2+.05, w/2-.05): y_ = x*.93; leg(m, y_, -.17, .38, .030); wood(m, y_-.028, y_+.028, .185, .225, 0, .92); wood(m, y_-.016, y_+.016, -.16, .18, .11, .16)
    wood(m, -w/2+.10, w/2-.10, -.20, -.17, .29, .38, 'jfret')
    sheeted(m, [(-w/2, w/2, -.25, .24, .43), (-w/2, w/2, .16, .245, 1.06), (-w/2, -w/2+.07, -.24, .24, .66), (w/2-.07, w/2, -.24, .24, .66)], 2.16, 2.016, (.02, 0), seed=3, col=(1.0, .97, .90), tuck=[(-.30, .10), (-.27, .46), (.145, .46), (.145, 1.08), (.262, 1.08), (.275, 0), (.275, -1)], bands=[(1, 1, 'wine', .8), (12, 1, 'wine', .8), (14, 1, 'wine', .8)], step=.072)


@piece('thorn sheeted table', 'table under a sheet', 'store', 'any', 'tried the held clothes line and cloth rack for the sheet: their pictures show washing, and nothing held is furniture under a sheet')
def _(m):
    """A small table with what was on the shelves boxed and set down on it, as a house is left, and one sheet over all."""
    for x in (-.57, .57):
        for y in (-.28, .28): leg(m, x, y, .72, .034)
        wood(m, x-.018, x+.018, -.27, .27, .13, .18)
    wood(m, -.57, .57, -.018, .018, .135, .175)
    sheeted(m, [(-.70, .70, -.40, .40, .78), (-.50, .02, -.24, .20, 1.13), (.16, .56, -.18, .22, .96)], 2.50, 1.85, (-.03, .02), 'stripe', seed=8, col=(.80, .77, .72), step=.070)          # an old bed cover did for this one


@piece('thorn kick wheel', "potter's wheel", 'store', 'any', "tried the held potter's tool board and spinning wheel: the first is a board of outlines and the second is for yarn; nobody holds a potter's wheel")
def _(m):
    """A potter's kick wheel: a stone below for the foot, a turned head above, a board to sit on and a shelf for wet pots."""
    for x in (-.56, .50):
        for y in (-.36, .36): wood(m, x-.04, x+.04, y-.04, y+.04, 0, .80 if y > 0 else .60, mat='boards', col=.80)
        wood(m, x-.032, x+.032, -.36, .36, .06, .14, mat='boards', col=.72); wood(m, x-.03, x+.03, .30, .36, .64, .74, mat='boards', col=.76)
    for y, z in ((.36, .10), (-.36, .10)): wood(m, -.56, .50, y-.03, y+.03, z, z+.08, mat='boards', col=.74)
    boards(m, -.64, .58, -.47, -.20, .56, .60, 2, seed=4, mat='boards', col=1.0); boards(m, -.64, .58, .17, .47, .80, .835, 2, seed=9, mat='boards', col=.95)
    wood(m, -.56, .50, .01, .07, .60, .66, mat='boards', col=.74); [wood(m, x-.03, x+.03, -.20, .36, .60, .655, mat='boards', col=.72) for x in (-.56, .50)]          # the yoke the shaft turns in
    c = (-.03, .0); wood(m, -.56, .50, -.05, .05, .0, .05, mat='boards', col=.66); round_(m, (*c, .05), (*c, .74), .024, 8, 'bronze', IRON, ends=False)
    m.lathe('dressed', (*c, .13), [(.02, 0), (.30, 0), (.335, .012), (.345, .045), (.335, .078), (.30, .09), (.10, .092), (.085, .115), (.03, .118)], 22, .92); m.lathe('boards', (*c, .72), [(.03, -.03), (.075, -.025), (.085, 0), (.165, .004), (.172, .016), (.166, .03), (0, .034)], 18, 1.05)
    turn(m, 'lime', (c[0], c[1], .752), [(.135, 0), (.150, .006), (.120, .016), (.085, .018), (.04, .026), (0, .024)], 14, CLAY_['pale'])          # clay dried on the head
    jar(m, [(.075, 0), (.08, .01), (.125, .09), (.12, .15), (.085, .20), (.088, .225), (.078, .22), (.07, .16)], 'pale', 14, c=(-.42, .32, .835)); jar(m, [(.06, 0), (.095, .05), (.125, .085), (.128, .095), (.115, .09), (.08, .045), (0, .02)], 'red', 14, c=(.36, .30, .835))
    turn(m, 'lime', (.02, .33, .835), [(.10, 0), (.115, .03), (.10, .085), (.055, .115), (0, .12)], 10, np.array(CLAY_['brown'])*1.3)          # a lump of clay, wedged and left


@piece('thorn wreck timbers', 'timbers of a wreck', 'store', 'any', "tried the held boat's rib on trestles: its picture shows clean new work on a builder's trestles, and no broken plank or ship's wheel is held")
def _(m):
    """What came up from a wreck and was too good to burn: a rib and planks of her side on two bearers, her wheel leaning on them."""
    G = np.random.default_rng(12); sea = (.80, .84, .78)
    for x in (-.70, .62): wood(m, x-.055, x+.055, -.30, .30, 0, .09, mat='boards', col=.62)
    for k, (y, z, L, o, t) in enumerate(((-.17, .09, 1.80, -.02, .05), (.04, .09, 1.62, .06, .06), (.21, .09, 1.86, .0, .05), (-.10, .145, 1.50, -.10, .045), (.13, .155, 1.70, .05, .05))):          # planks, their ends broken where she struck
        b = .085+.012*(k % 2); n = 5; Y = np.linspace(-b, b, n+1); e = [G.uniform(.0, .13, n+1), G.uniform(.0, .10, n+1)]; top = np.array([[(o+s*(L/2-e[0 if s < 0 else 1][i]), y+Y[i], z+t) for i in range(n+1)] for s in (-1, 1)]); c = np.array(sea)*G.uniform(.75, 1.15); u = .02+.125*k
        for i in range(n):
            p, q, r_, s_ = top[0, i], top[1, i], top[1, i+1], top[0, i+1]; dn = np.array([0, 0, -t]); uv = [(u+i*.018, p[0]/2), (u+i*.018, q[0]/2), (u+(i+1)*.018, r_[0]/2), (u+(i+1)*.018, s_[0]/2)]; m.quad('boards', p, q, r_, s_, uv, c); m.quad('boards', q+dn, r_+dn, r_, q, [(u, 0), (u+.02, 0), (u+.02, t/2), (u, t/2)], c*.62); m.quad('boards', s_+dn, p+dn, p, s_, [(u, 0), (u+.02, 0), (u+.02, t/2), (u, t/2)], c*.62)
        for i, fl in ((0, 1), (n, -1)): p, q = top[0, i], top[1, i]; V = [p+dn, q+dn, q, p][::fl]; m.quad('boards', *V, [(u, p[0]/2), (u, q[0]/2), (u+t/2, q[0]/2), (u+t/2, p[0]/2)][::fl], c*.85)
        for x in (-.52, .10, .50): round_(m, (o+x*L/1.8, y+.03*(-1)**k, z+t-.004), (o+x*L/1.8, y+.03*(-1)**k, z+t+.006), .013, 6, 'bronze', (.30, .62, .50))          # copper nails, green
    A = np.linspace(-.62, .52, 11); C = [np.array([-.04+1.45*math.sin(a)*.98, .215, .27+1.45*(1-math.cos(a))*.95]) for a in A]          # one rib, sawn to its curve
    loft_ = [(p, np.array([-math.sin(a), 0, math.cos(a)])) for p, a in zip(C, A)]
    for j, ((p, n), (q, n_)) in enumerate(zip(loft_, loft_[1:])):
        h, d = .062, .05; O = lambda c, k, i, y: c+k*i*h+np.array([0, y*d, 0]); U = lambda v: [(v, j*.07), (v, j*.07+.07), (v+.055, j*.07+.07), (v+.055, j*.07)]
        for a, b, k in (((1, -1), (1, 1), .95), ((1, 1), (-1, 1), .7), ((-1, 1), (-1, -1), .5), ((-1, -1), (1, -1), .85)): m.quad('boards', O(p, n, *a), O(q, n_, *a), O(q, n_, *b), O(p, n, *b), U(.30), np.array(sea)*k)
    for (p, n), s in ((loft_[0], -1), (loft_[-1], 1)): V = [p+n*i*.062+np.array([0, y*.05, 0]) for i, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.quad('boards', *(V if s > 0 else V[::-1]), [(.4, .1), (.45, .1), (.45, .15), (.4, .15)], np.array(sea)*.6)
    lean = .36; up, nor = np.array([0, math.sin(lean), math.cos(lean)]), np.array([0, -math.cos(lean), math.sin(lean)]); R = .36; c = np.array([.34, -.40, .012])+up*(R+.115)          # the wheel, leaning on the planks
    at = lambda a, r, o=0.: c+(np.array([1., 0, 0])*math.cos(a)+up*math.sin(a))*r+nor*o; S = 24; W = (.95, .62, .40)
    for i in range(S):
        a, b = math.tau*i/S, math.tau*(i+1)/S; ring = ((R-.045, -.022), (R+.012, -.026), (R+.018, 0.), (R+.012, .026), (R-.045, .022))
        for (r0, o0), (r1, o1), k in zip(ring, ring[1:]+ring[:1], (.6, .9, .9, 1., .7)): m.quad('boards', at(a, r0, o0), at(b, r0, o0), at(b, r1, o1), at(a, r1, o1), [(.55, i*.06), (.55, i*.06+.06), (.58, i*.06+.06), (.58, i*.06)], np.array(W)*k)
    for i in range(8):
        a = math.tau*(i+.5)/8
        if i == 2: round_(m, at(a, .06), at(a, .19), .016, 6, 'boards', W, r1=.010); continue          # one spoke went with her
        round_(m, at(a, .06), at(a, R-.03), .015, 7, 'boards', W, ends=False); low_ = c[2]+up[2]*math.sin(a)*(R+.12) < .02; round_(m, at(a, R+.01), at(a, R+(.03 if low_ else .055)), .012, 7, 'boards', W, r1=.019, ends=False); round_(m, at(a, R+(.03 if low_ else .055)), at(a, R+(.05 if low_ else .112)), .019, 7, 'boards', W, r1=.012)
    P = [(0., -.034), (.045, -.034), (.075, -.028), (.075, .028), (.045, .036), (.02, .046), (0, .046)]
    for (r0, o0), (r1, o1) in zip(P, P[1:]):
        for i in range(12): a, b = math.tau*i/12, math.tau*(i+1)/12; m.quad('bronze', at(a, r0, o0), at(b, r0, o0), at(b, r1, o1), at(a, r1, o1), [(.1+.02*i, r0), (.12+.02*i, r0), (.12+.02*i, r1+.02), (.1+.02*i, r1+.02)], (.55, .72, .55))


def hang_over(m, x, w, z, L, c, n=11):
    """A length of cloth folded over a pole: one skin that rounds the pole and falls in two leaves, its folds deeper toward uneven hems."""
    U = np.linspace(-1, 1, n); H = np.array([1., .72, .42, .16, .035, 0]); rows = []; ph = x*9
    for s, l in ((-1, L*.82), (1, L)):
        G = [[(x+u*w*(1-.12*h)+.012*h*math.sin(5*u+ph+s), s*(.020*min(h/.03, 1)+.014*h+.030*h**.7*math.sin(7.5*u+ph+s*.8)*(h > 0)), z+.004-l*h-.022*h*math.sin(3.1*u+ph)-.030*h*abs(u)**3) for u in U] for h in H]; rows += G if s < 0 else G[-2::-1]
    P = np.array(rows); lay(m, P, c, 2*w, L*1.82); Q = P.copy(); Q[..., 1] -= np.sign(Q[..., 1])*.006; Q[..., 2] -= .005; lay(m, Q, c, 2*w, L*1.82, .72, flip=True)


# ---------------------------------------------------------------- built, measured, written down
# The game's raised beds are lain on at 0.47 to 0.65 m and its seats sat on at 0.42 to 0.46 (measured from its files by the furnishing side), and people are
# drawn to those heights: a bed or seat of ours is set to them as it is built, the legs taking up the difference.
LIE, SIT = (.50, .57, .52), (.42, .46, .45)
def surface(m, x, y):          # the highest of a hand's breadth, so a gap between two boards is not taken for the seat
    return max(under(m, x, y+d) for d in (-.03, 0., .03))
def under(m, x, y):
    """How high the piece stands over one point: what a person lies or sits on."""
    T = np.concatenate([q[0] for rows in m.parts.values() for q in rows]); a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]); k = np.abs(d) > 1e-9; a, b, c, d = a[k], b[k], c[k], d[k]
    u = ((b[:, 0]-x)*(c[:, 1]-y)-(b[:, 1]-y)*(c[:, 0]-x))/d; v = ((c[:, 0]-x)*(a[:, 1]-y)-(c[:, 1]-y)*(a[:, 0]-x))/d; w = 1-u-v; k = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6); return float((u*a[:, 2]+v*b[:, 2]+w*c[:, 2])[k].max()) if k.any() else 0.
def spots(name): return [(0., 0.)] if PIECES[name]['more'].get('round') else [(-.36, 0.), (.36, 0.)]
def level(name, m):
    q = PIECES[name]['kind']
    if q not in ('bed', 'seat'): return
    lo, hi, want = LIE if q == 'bed' else SIT; z = surface(m, 0., -.10) if q == 'bed' else max(surface(m, *p) for p in spots(name))
    if lo <= z <= hi: return
    d = want-z; foot = .16
    for rows in m.parts.values():
        for P, *_ in rows: h = P[..., 2]; h[:] = np.where(h < foot, h*(foot+d)/foot, h+d)


def build(name):
    m = Mesh(); PIECES[name]['make'](m); level(name, m); lo, hi = m.bounds(); assert lo[2] > -.02, (name, lo)
    def dim(P, N):                              # shade where light seldom comes: undersides, and close to the floor
        z = P[:, 2]-lo[2]; return (1-.42*np.clip(-N[:, 2], 0, 1))*(1-.22*np.exp(-z/.10)*(PIECES[name]['kind'] not in ('hung', 'rug')))
    m.shade(dim); T, _ = backs.stock(m); E = backs.furniture_eyes(T, PIECES[name]['kind']); return backs.close(backs.bare(backs.right(m, E), E), lambda T: backs.furniture_eyes(T, PIECES[name]['kind']))


def outline(P, tol=.006):
    """The upright shadow of triangles P[n, 3, 2]: outlines, simplified."""
    import shapely
    from shapely.geometry import MultiPoint
    T = shapely.polygons(np.concatenate([P, P[:, :1]], 1)); g = shapely.union_all(shapely.buffer(T, .004, quad_segs=1)); g = shapely.buffer(shapely.buffer(g, .02), -.02).simplify(tol); return [np.round(np.array(q.exterior.coords)[:-1], 3).tolist() for q in shapely.get_parts(g) if q.area > 2e-4]


def cut(T, a, b):
    """The parts of triangles between heights a and b, as triangles."""
    out = []
    for t in T[(T[..., 2].max(1) > a) & (T[..., 2].min(1) < b)]:
        p = [v for v in t]
        for z, s in ((a, 1), (b, -1)):
            q = []
            for u, v in zip(p, p[1:]+p[:1]):
                du, dv = s*(u[2]-z), s*(v[2]-z)
                if du >= 0: q.append(u)
                if du*dv < 0: q.append(u+(v-u)*du/(du-dv))
            p = q
        out += [(p[0], p[i], p[i+1]) for i in range(1, len(p)-1)]
    return np.array(out).reshape(-1, 3, 3)


PARTED = ('thorn kick wheel', 'thorn wreck timbers', 'thorn cook table', 'thorn work bench')
HELD = ('thorn timber rack', 'thorn washstand')      # long timbers and a basin: nobody lays a thing on them
def parted(name, e):
    """The bands of a piece whose drawn boards lie a little over a band's foot, cut at each board, so that nothing solid stands over it."""
    from lite import shelved
    m = build(name); T = np.concatenate([r[0] for rows in m.parts.values() for r in rows]); T = T-[0, 0, T[..., 2].min()]; h = e['size'][2]; Z = sorted({round(t[4]+.004, 3) for t in shelved.tops(T)})
    B = sorted([b for b in BANDS if b < h-.02 and all(abs(b-z) > .06 for z in Z)]+Z+[h]); return [dict(z=[a, b], outlines=o) for a, b in zip(B, B[1:]) if b-a > .01 for o in [outline(cut(T, a, b)[..., :2])] if o]


SOLID = {          # pieces whose solids are given part by part: (x0, x1, y0, y1, z0, z1)
 'thorn sheeted table': [(-.76, .76, -.46, .46, 0, .789), (-.51, .03, -.25, .21, .789, 1.139), (.15, .57, -.19, .23, .789, .969)]}


def solids(name):
    """What stops a body or a cup: blocks over each band's outlines; for shelves the boards, back and ends, so that what lies inside lies free."""
    from shapely.geometry import MultiPoint
    e = json.loads(TABLE.read_text())['pieces'][name]; w, d, h = e['size']; x, y = e['middle']; H = []
    if e['kind'] in ('rug', 'hung') and not e['tops']: return []
    def block(x0, x1, y0, y1, z0, z1): H.append(np.array([(a, b, c) for a in (x0, x1) for b in (y0, y1) for c in (z0, z1)]))
    if name in SOLID: [block(*b) for b in SOLID[name]]; return H
    if e['kind'] == 'shelf' or e['kind'] == 'hung':
        Z = [t['z'] for t in e['tops']]; x0, x1, y0, y1 = x-w/2, x+w/2, y-d/2, y+d/2
        for i, z in enumerate(Z): block(x0, x1, y0, y1, 0. if i == 0 and z > .6 else z-.04, z)
        if e['kind'] == 'shelf': block(x0, x1, y1-.03, y1, 0, h); block(x0, x0+.012, y0, y1, 0, h); block(x1-.012, x1, y0, y1, 0, h)
        return H
    for l in e['layers'] if name not in PARTED else parted(name, e):
        for o in l['outlines']:
            g = MultiPoint(o).convex_hull
            if g.geom_type != 'Polygon' or g.area < 4e-4: continue
            r = np.array(g.simplify(.02).exterior.coords)[:-1]; a, b = l['z']; H.append(np.concatenate([np.c_[r, np.full(len(r), z)] for z in (a, b)]))
    return H


BEDDING = {'dres bed': 'a mattress, a linen sheet turned back, a pillow, a small red cushion, a striped blanket', 'dres wine bed': 'a mattress, a linen sheet turned back, a pillow, a small ochre cushion, a red blanket', 'dres low bed': 'a mattress, a linen sheet turned back, a pillow, a small red cushion, an ochre blanket', 'watch bunk': 'a straw mattress, a pillow, a dark red blanket',
           'reed bed': 'a plaited mattress, a linen sheet, a plaited bolster, an ochre blanket', 'reed striped bed': 'a plaited mattress, a linen sheet, a plaited bolster, a striped blanket', 'reed wine bed': 'a plaited mattress, a linen sheet, a plaited bolster, a red blanket'}
BANDS = (0, .05, .3, .6, .9, 1.3, 1.7, 2.3)
def entry(name):
    """The piece as kits/core/furnish/table.json words one, measured off the model."""
    q = PIECES[name]; m = build(name); T = np.concatenate([r[0] for rows in m.parts.values() for r in rows]); T = T-[0, 0, T[..., 2].min()]; lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); mid = (lo+hi)/2; h = hi[2]; out = dict(form=f'thorn:{model(name)}', kind=q['kind'], suits=q['suits'], like=q['like'], made=q['why'], size=np.round(hi-lo, 3).tolist(), middle=np.round(mid[:2], 3).tolist(), front=q['front'])
    B = [b for b in BANDS if b == 0 or b < h-.02]+[round(float(h), 3)]; out['layers'] = [dict(z=[float(a), float(b)], outlines=o) for a, b in zip(B, B[1:]) for o in [outline(cut(T, a, b)[..., :2])] if o]
    out['tops'] = [dict(z=t[0], outline=[[-t[1], -t[2]+y], [t[1], -t[2]+y], [t[1], t[2]+y], [-t[1], t[2]+y]]) for t in q['tops'] for y in [t[3] if len(t) > 3 else 0.]]
    if q['kind'] in ('table', 'shelf', 'station', 'container'): out['use'] = [dict(side='-y', stand=[0., round(float(lo[1])-STAND, 3)])]
    if q['kind'] == 'bed': out['enter'] = [dict(side='+x', stand=[round(float(hi[0])+REACH, 3), -.16]), dict(side='-x', stand=[round(float(lo[0])-REACH, 3), -.16])]
    if q['kind'] == 'bed':
        out['lie'] = dict(bedding=BEDDING[name], z=round(surface(m, 0., -.10), 3), head='+y', pillow=[0., round(float(hi[1])-.27, 2)], size=[round(float(hi[0]-lo[0])-.16, 2), round(float(hi[1]-lo[1])-.18, 2)])
    if q['kind'] == 'seat':
        out['sit'] = dict(z=round(max(surface(m, *p) for p in spots(name)), 3), at=[list(p) for p in spots(name)], faces=q['front'])
        f = q['front']; s = -1 if f == '-y' else 1; e = float(hi[1] if s > 0 else -lo[1])+REACH
        out['enter'] = [dict(side=f, stand=[x, round(s*e, 3)]) for x in ((0.,) if q['more'].get('round') else (.36, -.36))]+([dict(side='+x', stand=[round(float(hi[0])+REACH, 3), 0.]), dict(side='-x', stand=[round(float(lo[0])-REACH, 3), 0.])] if q['more'].get('round') else [])
        if name.endswith('bench'): out['enter'] += [dict(side='+y', stand=[x, round(float(hi[1])+REACH, 3)]) for x in (.36, -.36)]
    if 'lid' in q['more']: out['lid'] = q['more']['lid']
    if q['kind'] == 'table': out['bears'] = BEARS
    out['digest'] = hashlib.sha1(np.round(T, 3).tobytes()).hexdigest()[:12]; return name, out, dict(triangles=int(m.count), shapes=len(m.parts))


BEARS = ['table candle', 'alchemy set', 'still', 'cooking pot', 'scroll chest', 'crate', 'wide jar', 'lidded basket', 'wide basket', 'firewood', 'short firewood', 'thorn coffer', 'thorn crate', 'thorn wide jar', 'thorn lidded basket', 'thorn wide basket']
def model(name): return 'Furniture'+''.join(w.capitalize() for w in name.split())


# Things a player expects to pick up or roll away are the game's own and are never exported from here. These drawings stand in for them in our pictures.
STAND_INS = {'flat basket': 'reed flat basket', 'tall jar': 'thorn tall jar', 'wide jar': 'thorn wide jar', 'lidded basket': 'thorn lidded basket', 'wide basket': 'thorn wide basket', 'crate': 'thorn crate', 'store barrel': 'thorn barrel', 'firewood': 'thorn firewood', 'short firewood': 'thorn short firewood'}
MADE = [n for n in PIECES if n not in STAND_INS.values()]


def write():
    from multiprocessing import Pool
    with Pool(4) as p: R = p.map(entry, MADE)
    TABLE.parent.mkdir(parents=True, exist_ok=True); TABLE.write_text(json.dumps(dict(about='Thorn\'s own furniture, measured off its models by cities/thorn/interior/furniture.py. `like`: the held piece whose place it takes; `made`: what was tried first.', pieces={n: e for n, e, _ in R}), separators=(',', ':'))+'\n')
    for n, e, c in R: print(f'{n:24} {c["triangles"]:5} triangles {c["shapes"]} shapes  {e["size"]}')
    big = [n for n, _, c in R if c['triangles'] > 4900 or c['shapes'] > 7]; print(len(R), 'pieces;', 'over budget:' if big else 'all in budget', *big)


def show(out, names=None, cols=3, size=(1600, 640), cell=(1.75, 2.1), lens=50):
    """Every piece on one floor under a room's light."""
    from lite.inside import Inside
    import build as B, palette
    s = Inside(palette.SKINS, palette.MAPS, palette.CUTOUT, ambient=.34); names = names or list(PIECES); f = Mesh(); rows = -(-len(names)//cols); W, D = cols*cell[0], rows*cell[1]; f.quad('flag', (-3, -D-3, 0), (W+3, -D-3, 0), (W+3, 4, 0), (-3, 4, 0), None, .9); f.quad('lime', (-3, 1.6, 0), (W+3, 1.6, 0), (W+3, 1.6, 5), (-3, 1.6, 5)); s.piece('floor', f.merged()); s.place('floor', (0, 0, 0), 0, 1)
    for i, n in enumerate(names): m = B.merge_sheets(build(n)); k = PIECES[n]['kind']; s.piece(n, m.merged()); s.place(n, ((i % cols+.5)*cell[0], -(i//cols+.5)*cell[1]+.4, .35 if k == 'hung' else 0), {'bed': -.5, '+y': math.pi+.45}.get(k if k == 'bed' else PIECES[n]['front'], .45), 1)
    c = np.array([W/2, -D/2, .5]); s.lamp((W*.2, -D-1, 4.5), (1, .93, .84), 260*W*D/20, .5); s.lamp((W*.8, 0, 3.5), (1., .72, .45), 90*W*D/20, .25)
    dist = W*lens/36*.92; s.shoot(Path(out), c+np.array([0, -dist, dist*.24+.5]), c+[0, D/2-.6, .25], lens, size, 16, .35)


if __name__ == '__main__':
    if '--show' in sys.argv: i = sys.argv.index('--show'); show(sys.argv[i+1], [n for n in PIECES if any(w in n for w in sys.argv[i+2:])] if sys.argv[i+2:] else None)
    else: write()

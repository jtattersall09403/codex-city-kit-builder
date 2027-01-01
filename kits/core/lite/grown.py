"""Roots and overgrowth: what grips a wall, spreads over ground, hangs from a roof and takes a ruin back.

    R = craft.Stock('CbRoot', grown.ROWS, 2.)                              # sheets/root.py strand(), or any bark whose furrows run along u
    F = grown.wall((0, 0, 0), (1, 0, 0), (0, -1, 0))                       # a face: (along, up) -> point and the way out. Or grown.ground(height), or your own function
    grown.grip(m, F, (1.2, 2.6), R, r=.09, long=2.6, seed=3)               # one root and all its forks over that face, rooted at (along, up), going down it
    grown.spread(m, (x, y, z), R, r=.22, n=6, long=2.2, ground=height)     # the foot of a tree, or a stump: buttresses that run out over the ground and dive
    grown.hang(m, points, R, long=.8)                                      # root hair from a roof, a lip, a broken floor
    grown.root(m, points, .07, .02, R)                                     # one root along a line of your own
    grown.overgrow(m, F, (0, 3.4), (0, 2.6), R, leaf=LOOK, seed=2)         # all of it over a stretch of wall: roots, then leaf where they are thickest (lite/climber.py)

Roots in kit after kit were tubes: one thickness, straight from corner to corner, laid against the wall. A root swells where it forks, its section is a few strands grown together and never
a circle, it lies a third sunk in what it crosses and now and then arches clear of it, it wanders and looks for cracks, and its last third is thin. Its upper side is paler and may be
mossed, its underside is dark. Metres."""
import math

import numpy as np

from . import craft
from .hand import smooth

unit, UP, ROWS = craft.unit, np.array([0, 0, 1.]), dict(bark=(0., 1.))
LIVE, DEAD, WET = (1., .96, .90), (1.05, 1.05, 1.08), (.62, .60, .54)
MOSS = np.array([.52, .66, .34])


def wall(foot, along, out):
    """A plane face: (s along, h up) -> (point, way out)."""
    f, a, o = np.asarray(foot, float), unit(along), unit(out); u = unit(np.cross(o, a)); u = u if u[2] >= 0 else -u; return lambda s, h: (f+a*s+u*h, o)


def ground(height=lambda x, y: 0., e=.05):
    """The land as a face: (x, y) -> (point, way up)."""
    def at(x, y): z = height(x, y); return np.array([x, y, z]), unit([height(x-e, y)-height(x+e, y), height(x, y-e)-height(x, y+e), 2*e])
    return at


def root(m, path, r0, r1, stock, row='bark', out=None, col=LIVE, moss=0., seed=0, flare=0., sides=None, near=True, tip=True):
    """One root along a line: lobed, twisting, thinning from r0 to r1, bark along it. out: the way off what it lies on, one for all or one a point; its far side from that is flat and dark.
    flare: how much wider its start is, where it leaves a trunk. 16 triangles a step at 8 sides."""
    X = np.asarray(path, float); g = np.random.default_rng([abs(int(seed)), 91]); n = len(X); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; t = s/max(s[-1], 1e-9); k = np.arange(n)
    R = (r0+(r1-r0)*t**.8)*(1+.10*np.sin(k*1.7+g.uniform(0, 6))+.06*np.sin(k*3.3+g.uniform(0, 6)))*(1+flare*np.exp(-s/max(2.2*r0, 1e-6))); sides = sides or (9 if r0 > .10 else 7 if r0 > .05 else 5 if r0 > .025 else 4 if r0 > .012 else 3); sides = sides if near else max(3, sides-2)
    T = np.gradient(X, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12); A = np.linspace(0, math.tau, sides+1); O = None if out is None else np.broadcast_to(np.asarray(out, float), X.shape); x = np.cross(T[0], UP if abs(T[0][2]) < .9 else [1., 0, 0]); p2, p3, tw = g.uniform(0, 6), g.uniform(0, 6), g.uniform(-1.6, 1.6); G, C = [], []
    for i in range(n):
        if O is not None: y = O[i]-T[i]*(O[i] @ T[i]); y = unit(y if np.linalg.norm(y) > 1e-6 else np.cross(T[i], [1., .3, 0])); x = np.cross(y, T[i])
        else: x = unit(x-T[i]*(x @ T[i])); y = np.cross(T[i], x)
        lobe = 1+(.15*np.cos(2*A+p2+tw*s[i]*2)+.11*np.cos(3*A+p3-tw*s[i]*3)) if sides > 3 else np.ones(sides+1); lobe[-1] = lobe[0]; c, d = np.cos(A), np.sin(A); dy = np.where(d < 0, d*(.55 if O is not None else 1.), d); G.append(X[i]+R[i]*lobe[:, None]*(c[:, None]*x+dy[:, None]*y))
        lit = (.66+.34*np.clip(d+.35, 0, 1) if O is not None else .84+.16*np.clip(c*x[2]+d*y[2], -1, 1))*(.72+.28*np.clip((lobe-.80)/.3, 0, 1)); q = lit[:, None]*np.broadcast_to(np.asarray(col, float), 3)
        if moss: w = np.clip(moss*(1.1+.5*math.sin(s[i]*3.1+p2))*np.clip(c*x[2]+d*y[2]+.1, 0, 1), 0, .85)[:, None]; q = q*(1-w)+MOSS*w*(.8+.2*lit[:, None])
        C.append(q)
    G, C = np.array(G), np.array(C).clip(0, 1.25); half = sides//2; f = np.r_[np.linspace(0, 1, half+1), np.linspace(1, 0, sides-half+1)[1:]]; wide = min(.96, math.pi*max(R.max(), .012)/stock.tall(row)); v0 = .02+g.random()*(.96-wide); UV = np.stack(np.broadcast_arrays((g.random()+s/stock.metres)[:, None], stock.v(row, v0+wide*f)[None]), -1)
    m.grid(stock.mat, G, UV, C, True, back=bool(np.cross(G[1, 1]-G[1, 0], G[-1 if n == 2 else 2, 0]-G[1, 0])*(-1 if n == 2 else 1) @ (G[1, 0]-X[1]) < 0) if n > 2 else False)
    return X


def _walk(F, at, way, long, r, g, wander, pull, grip, step):
    """A way over a face in its own two measures: it wanders, keeps falling along `pull`, and stands off the face where it arches."""
    p, d = np.array(at, float), unit(way); n = max(3, math.ceil(long/step)); turn = 0.; P, N, Q = [], [], []; rise = g.uniform(0, 6)
    for i in range(n+1):
        q, o = F(*p); t = i/n; rr = r*(1-.8*t); lift = rr*(.30-.45*grip)+(max(0, math.sin(i*.9+rise)-.55)*r*1.7 if 0 < i < n else 0); P.append(q+o*lift); N.append(o); Q.append(p.copy()); turn = .35*turn+g.normal(0, wander); a = turn; c, s = math.cos(a), math.sin(a); d = unit(np.array([d[0]*c-d[1]*s, d[0]*s+d[1]*c])+np.asarray(pull, float)*(.34 if r > .03 else .20)); p = p+d*long/n
    return np.array(P), np.array(N), np.array(Q)


def grip(m, F, at, stock, r=.08, long=2.4, way=(0, -1), pull=(0, -1), seed=0, forks=3, depth=2, wander=.30, grip=.5, row='bark', col=LIVE, moss=0., near=True, hair=True, bounds=None, head=None):
    """A root over a face with its forks and their forks. way, pull: the two measures of the face it starts along and is drawn to. bounds: (s0, s1, h0, h1) it stops at.
    head: how far it comes over the wall's top from behind, so that it starts out of sight and not at an edge.
    About 130 triangles a metre of thick root; 1,500 to 3,000 for one of 2.4 m with everything on it. near=False for what stays 8 m off: about half."""
    g = np.random.default_rng([abs(int(seed)), 17]); ends = []
    def one(at, way, long, r, left, flare):
        P, N, Q = _walk(F, at, way, long, r, g, wander*(1 if r > .03 else 1.3), pull, grip, max(.13 if near else .24, 2.2*r)*(1 if r > .02 else .8))
        if bounds is not None: ok = (Q[:, 0] >= bounds[0]) & (Q[:, 0] <= bounds[1]) & (Q[:, 1] >= bounds[2]) & (Q[:, 1] <= bounds[3]); k = len(ok) if ok.all() else int(np.argmin(ok)); P, N, Q = P[:k], N[:k], Q[:k]
        if len(P) < 3: return
        if head and flare == .35: q, o = P[0], N[0]; u = unit(q-P[1]); P = np.vstack([[q-o*head+u*r*.2, q-o*head*.45+u*r*.9, q+u*r*.75+o*r*.1], P]); N = np.vstack([[u, u, unit(u+o)], N])
        k = 2 if near and r > .05 else 1; X = smooth(P, k); O = smooth(N, k); O /= np.linalg.norm(O, axis=1, keepdims=True); tip = max(.0035, r*.14); root(m, X, r, tip, stock, row, O, np.asarray(col)*g.uniform(.86, 1.08), moss, int(g.integers(1 << 30)), flare, near=near)
        for i in range(left and forks):
            j = int(np.clip(round((.16+.66*(i+g.uniform(.1, .9))/forks)*(len(Q)-1)), 1, len(Q)-2)); d = unit(Q[j+1]-Q[j-1]); a = (1 if (i+seed) % 2 else -1)*g.uniform(.45, 1.0); w = np.array([d[0]*math.cos(a)-d[1]*math.sin(a), d[0]*math.sin(a)+d[1]*math.cos(a)]); t = j/(len(Q)-1); rr = r*(1-.75*t)
            one(Q[j], w, long*(1-t)*g.uniform(.55, .95)+.15, rr*g.uniform(.55, .80), left-1, .55)
        ends.append((Q[-1], r))
        if hair and near and r < .05:
            for _ in range(int(g.integers(2, 5))):
                j = int(g.integers(1, len(Q)-1)); q = smooth(_walk(F, Q[j], g.normal(0, 1, 2)+np.asarray(pull)*.4, g.uniform(.12, .34), .004, g, .5, pull, .5, .09)[0], 1)
                if bounds is None or abs(Q[j][1]-bounds[3]) > .4: root(m, q, .0055, .0015, stock, row, None, np.asarray(col)*.72, seed=int(g.integers(1 << 30)), sides=3)
    one(np.asarray(at, float), way, long, r, depth, .35); return ends


def spread(m, at, stock, r=.20, n=6, long=2.0, ground=None, trunk=0., seed=0, row='bark', col=LIVE, moss=0., fork=True, facing=None, near=True):
    """The foot of a tree: buttress roots that leave it high, sweep down, run out over the ground and dive. trunk: the radius they leave it at. ground(x, y): the land. facing: (angle, half width) in
    radians if it grows against something. 300 to 500 triangles a root."""
    at, g, H = np.asarray(at, float), np.random.default_rng([abs(int(seed)), 23]), ground or (lambda x, y: at[2] if np.ndim(at) else 0.); mid, half = facing or (0., math.pi)
    for i in range(n):
        a = mid+half*(2*(i+g.uniform(.25, .75))/n-1); L = long*g.uniform(.6, 1.25); rr = r*g.uniform(.65, 1.15)*(1.25 if i % 3 == 0 else .9); k = max(6, round(L/.22)) if near else 5; t = np.linspace(0, 1, k+1); turn = np.cumsum(g.normal(0, .17, k+1)); d = np.stack([np.cos(a+turn), np.sin(a+turn)], 1); xy = at[:2]+np.array([math.cos(a), math.sin(a)])*trunk*.72+np.cumsum(d, 0)*L/k-d[:1]*L/k
        high = (2.1*rr+.9*trunk)*np.exp(-t*L/max(.30*L, .9*rr+.5*trunk)*1.6); R = rr*(1-.8*t); wave = np.maximum(0, np.sin(t*9+g.uniform(0, 6))-.3)*rr*.5*(t > .2); z = np.array([H(*p) for p in xy])+high+R*.25+wave-np.clip((t-.82)/.18, 0, 1)**2*(rr*1.1+.05); Q0 = np.column_stack((xy, z))
        if trunk: e = np.array([math.cos(a), math.sin(a), 0]); Q0 = np.vstack([[*(at[:2]+e[:2]*trunk*.10), z[0]+1.5*trunk+rr], Q0]); R = np.r_[rr, R]
        P = smooth(Q0, 1); O = np.tile([0, 0, 1.], (len(P), 1)); root(m, P, rr, .18*rr, stock, row, O, np.asarray(col)*g.uniform(.88, 1.08), moss, int(g.integers(1 << 30)), 0. if trunk else .8, near=near)
        if fork:
            for j in (k//3, k//2, (2*k)//3)[:2 if not near else 3]:
                b = math.atan2(*d[j][::-1])+g.choice([-1, 1])*g.uniform(.4, .9); l = L*(1-t[j])*g.uniform(.5, .9); u = np.linspace(0, 1, 6); q = xy[j]+np.stack([np.cos(b+u*g.normal(0, .6)), np.sin(b+u*g.normal(0, .6))], 1)*(u*l)[:, None]; r2 = R[j+bool(trunk)]*g.uniform(.45, .7); zz = np.array([H(*p) for p in q])+(P[j+bool(trunk)][2]-H(*xy[j]))*(1-u)**2+r2*.2*(1-u)-u**3*(r2+.04); root(m, smooth(np.column_stack((q, zz)), 2 if near else 1), r2, .004, stock, row, UP, np.asarray(col)*g.uniform(.8, 1.05), moss, int(g.integers(1 << 30)), .5, near=near)


def hang(m, points, stock, long=.7, r=.006, seed=0, row='bark', col=LIVE, each=3, sway=.10, out=None):
    """Root hair from each point: a few that fall, curl and fork, no two of one length. out: the way off a wall behind them, which they never go back through. 20 to 30 triangles each."""
    o2 = None if out is None else unit(out)[:2]
    g = np.random.default_rng([abs(int(seed)), 29])
    for p in np.atleast_2d(np.asarray(points, float)):
        for _ in range(each):
            L = long*g.uniform(.25, 1.25); n = max(3, round(L/.16)); d = np.cumsum(g.normal(0, sway*.35, (n+1, 2)), 0); d -= d[0]; d = d if o2 is None else d+o2*(np.abs(d @ o2)-d @ o2)[:, None]; q = np.column_stack((p[:2]+g.normal(0, .03, 2)+d, p[2]+.03-np.linspace(0, L+.03, n+1))); c = np.asarray(col)*g.uniform(.65, 1.0); root(m, q, r*g.uniform(.6, 1.7), .0012, stock, row, None, c, seed=int(g.integers(1 << 30)), sides=3)
            if L > .3: j = n//2; w = g.normal(0, .12, 2); w = w if o2 is None else w+o2*(abs(w @ o2)-w @ o2); root(m, [q[j], q[j]+[*w*.5, -L*.14], q[j]+[*w*.8, -L*.36]], r*.5, .001, stock, row, None, c*.9, seed=int(g.integers(1 << 30)), sides=3)


def overgrow(m, F, along, up, stock, leaf=None, seed=0, r=.11, every=.75, full=1., moss=.35, col=LIVE, face=None, holes=(), near=True):
    """A stretch of wall the marsh is taking back: roots come over its head and grip it, thick ones few and thin ones many, root hair hangs from its lip, and with `leaf` (a climber.Look) creepers
    stand where the roots are and nowhere else. along, up: the stretch, in the face's measures. face: the same wall as a mesh.Face, which climber needs."""
    g = np.random.default_rng([abs(int(seed)), 31]); s0, s1, h0, h1 = *along, *up; n = max(1, round((s1-s0)/every*full)); S = s0+(s1-s0)*(np.arange(n)+g.uniform(.15, .85, n))/n; tall = h1-h0
    for i, s in enumerate(S):
        big = i % 3 == seed % 3; grip(m, F, (s, h1+.02), stock, r*(g.uniform(.8, 1.25) if big else g.uniform(.22, .48)), tall*(g.uniform(1.1, 1.5) if big else g.uniform(.5, 1.1)), seed=seed*37+i, forks=3 if big else 2, depth=2 if big else 1, col=col, moss=moss, near=near, head=.45, bounds=(s0-.3, s1+.3, h0-.02, h1+.1))
    hang(m, [F(s, h1)[0]+F(s, h1)[1]*.05 for s in g.uniform(s0, s1, max(2, round(3*(s1-s0)*full)))], stock, .35*tall, seed=seed, col=col, out=F(s0, h1)[1])
    if leaf is not None and face is not None:
        from . import climber
        for i in range(0, n, 2): climber.climb(m, face, float(S[i]), leaf, high=tall*g.uniform(.7, 1.05), wide=every*g.uniform(1.0, 1.7), holes=list(holes), seed=seed+i)

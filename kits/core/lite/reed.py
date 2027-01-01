"""Reed and straw laid as a thatcher lays it: a thick coat of round bundles, no two alike, whose lips wander, held down by rods and capped along the ridge.

    S = fibre.stock('CbFibre')                                  # the sheet: fibre.sheet, its straw laid stem by stem by strand.shag at n=2048
    reed.coat(m, surface, S)                                    # surface(u, t) as in cover.thatch
    cover.thatch_roof(m, plan, z, rise, S, lay=reed.coat, wood=W)      # a whole roof, with its ridge
    reed.crest(m, points, S, wood=W)                            # the cap of a ridge: bundles bent over it, rods and ties

What made the older coat (`cover.thatch`) read as steps: one thickness from side to side, lips in a ruled line, a hem of one length, one colour. Here every bundle has its own
drop, swell, age and tone; the lip wanders along the roof; loose ends lie on the coat as well as at its lips; the eave is a hand and a half thick, and dark under.

Ages: `age` 0 is this year's straw and 1 grey and sunken; `patch` is how much was mended since. `moss` greens what lies in the wet. They are vertex colour, so one sheet serves
a whole town. Metres."""
import math
from dataclasses import replace

import numpy as np

from . import craft

unit = craft.unit
FRESH, OLD, ROT, MOSS = (np.array(c) for c in ((1., .97, .86), (.80, .80, .80), (.56, .50, .44), (.40, .52, .26)))


def _wander(g, x, size, step):
    """A slow line over x, about nought."""
    k = np.arange(math.floor(x.min()/step)-1, math.ceil(x.max()/step)+3); v = g.normal(0, size, len(k)); i = np.searchsorted(k*step, x, 'right')-1; f = x/step-k[i]; f = f*f*(3-2*f)
    return v[i]*(1-f)+v[i+1]*f


def _normal(S, way, u, t, e=2e-3):
    n = np.cross(S(min(1, u+e), t)-S(max(0, u-e), t), S(u, min(1, t+e))-S(u, max(0, t-e))); n = unit(n); return n if n @ way(u, t) > 0 else -n


def _fold(g, x, tile, va, vb):
    """The sheet's row over columns at x, turning back on itself at columns alone: a turn inside a column would smear it."""
    step = np.median(np.diff(x)); c = max(1, round(tile/step)); w = np.arange(len(x))/c+g.integers(c)/c; return va+(vb-va)*np.abs(w % 2-1)


def _card(m, stock, a, b, down, N, long, lift, col, g, root=.3):
    """Loose ends from a to b: one of the sheet's five tufts, its root on the coat and its tips clear of it, bent once so that it never lies like a card."""
    k = min(1., np.linalg.norm(b-a)/.40); u = .2*int(g.integers(5))+.004; t = g.uniform(0, 1-k); v0, v1 = stock.v('fringe', .02+.96*t), stock.v('fringe', .02+.96*(t+k))
    if g.random() < .5: v0, v1 = v1, v0
    P = [[p+down*long*s+N*h for p in (a, b)] for s, h in ((-root, -.045), (.10, lift), (1-root, lift*g.uniform(-.3, .9)))]; U = [u, u+.168*(.10+root), u+.168]
    for i in (0, 1): craft._quad(m, stock.mat, [P[i][0], P[i][1], P[i+1][1], P[i+1][0]], [(U[i], v0), (U[i], v1), (U[i+1], v1), (U[i+1], v0)], np.asarray(col)*(.66 if i == 0 else .80), [unit(N+down*.15*i)]*4)


def tone(g, n, age, patch, moss, near):
    """A colour for each of n bundles in a row: this year's straw in patches, the old coat, and green where it is wet. near: 0 at the ridge to 1 at the eave."""
    x = np.arange(n)*1.; a = np.clip(age+_wander(g, x, .22, 5.)+g.normal(0, .10, n), 0, 1)[:, None]; new = (_wander(g, x, .5, 4.) > 1.05-1.5*patch)[:, None] if patch else False
    c = FRESH*(1-a)+OLD*a; c = np.where(new, FRESH*1.04, c); rot = np.clip(_wander(g, x, .4, 3.)-.25+.35*near*age, 0, .8)[:, None]; c = c*(1-rot)+ROT*rot
    w = np.clip(moss*(1.3+near)*.6+_wander(g, x, .35, 3.)-.45, 0, .85)[:, None]*(moss > 0); return (c*(1-w)+MOSS*w)*g.uniform(.86, 1.10, (n, 1))


def coat(m, surface, stock, course=.56, bundle=.40, thick=.15, col=1., seed=0, out=(0, 0, 1), under=True, tint=None, age=.45, patch=.15, moss=0., eave=1.7, rods=(), wood=None, rag=1., fine=True, **_):
    """The coat over any roof shape. surface, out, under and tint are those of `cover.thatch`, which it may stand in for.

    bundle: how wide a bundle is. eave: how many times `thick` the lowest course is. rods: shares of the way up (.12, .9) where a split rod is pinned over the coat, in `wood` or the sheet's
    withy. rag: 0 a clipped coat, 1 a country roof, 1.6 a neglected one. fine=False halves it, for what nobody comes within 15 m of. About 75 triangles a square metre; 40 without fine."""
    S = lambda u, t: np.asarray(surface(float(np.clip(u, 0, 1)), float(np.clip(t, 0, 1))), float); way = (lambda u, t: np.asarray(out(u, t), float)) if callable(out) else (lambda u, t: np.asarray(out, float))
    shade = (lambda p: 1.) if tint is None else tint; g = np.random.default_rng(seed+31); T = np.linspace(0, 1, 41); line = np.array([[S(u, t) for t in T] for u in (.25, .5, .75)])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=1), axis=2).mean(0))]; L = arc[-1]; K = max(2, round(L/course)); cuts = np.linspace(0, L, K+1); cuts[1:-1] += g.uniform(-.14, .14, K-1)*course*rag
    D = np.interp(cuts, arc, T); normal = lambda u, t: _normal(S, way, u, t); va, vb = float(stock.v('thatch', .02)), float(stock.v('thatch', .98)); mid = np.linspace(0, 1, 9)
    if callable(under): under(m, S, normal); return D
    for c in range(K):
        d0, d1 = D[c], D[c+1]; wide = np.linalg.norm(np.diff([S(u, d0+1e-4) for u in mid], axis=0), axis=1).sum(); up = np.linalg.norm(S(.5, d1)-S(.5, d0))
        if wide < .08: continue
        N = max(1, round(wide/(bundle*(1 if fine else 1.7)))); cut = np.linspace(0, 1, N+1); cut[1:-1] += g.uniform(-.24, .24, N-1)/N
        q = 2 if fine else 1; U = np.r_[np.stack([cut[:-1], (cut[:-1]+cut[1:])/2], 1)[:, :q].ravel(), 1.]; n = len(U); crown = np.arange(n) % 2 == 1 if fine else np.ones(n, bool)
        C0 = tone(g, N+1, age, patch, moss, 1-c/K)*np.asarray(col, float); own = np.minimum(np.arange(n)//q, N-1)
        x = U*wide; low = _wander(g, x, .055*rag, .9)+(g.uniform(-.05, .09, N+1)*rag)[own]+np.where(crown, .025, -.030)*rag; slip = np.where(g.random(N+1) < .12*rag, g.uniform(.07, .16, N+1), 0)+np.where(g.random(N+1) < .07*rag, -.10, 0); low = np.maximum(low*(.55 if c % 2 else 1.1)+slip[own], -.15)+(.02 if c else .05)
        th = thick*(eave if c == 0 else 1.)*(g.uniform(.84, 1.20, N+1))[own]*np.where(crown, 1.12, .80 if fine else 1.); rows = [[] for _ in range(5)]; lit = [[] for _ in range(5)]
        for i, u in enumerate(U):
            nn = normal(min(max(u, .004), .996), (d0+d1)/2); fall = unit(S(u, d0)-S(u, min(1, d0+.03))); A, E = S(u, d0), S(u, d1); body = A+(E-A)*.46
            for k, p in enumerate((E+(E-A)*(.10 if c < K-1 else 0)+nn*.02, body+nn*(th[i]*.80), A+fall*(low[i]-.05)+nn*th[i], A+fall*(low[i]+.012)+nn*(th[i]*.66), A+fall*(low[i]-.05 if c else low[i]-.09)-nn*.03)): rows[k].append(p)
            w = C0[own[i]]*np.broadcast_to(np.asarray(shade(body), float), 3); v = 1. if crown[i] else .70
            for k, a in enumerate((.10 if c < K-1 else .85, .74*v if c < K-1 else .92*v, 1.14*v, .66*v, .16)): lit[k].append(w*a)
        P = np.array(rows); run = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1).cumsum()]/stock.metres; uv = np.stack(np.broadcast_arrays(g.random()-run[:, None], _fold(g, x, stock.tall('thatch'), va, vb)[None]), -1)
        m.grid(stock.mat, P, uv, np.array(lit).clip(0, 1.2), True, flip=bool(np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ normal(.5, (d0+d1)/2) < 0))
        for i in range(0, n-1, q):                                   # the loose ends: over every lip, and now and then on the coat itself
            j = min(n-1, i+q); a, b = P[2, i], P[2, j]; nn = normal(min(.99, (U[i]+U[j])/2), (d0+d1)/2); fall = unit((a+b)/2-(P[1, i]+P[1, j])/2); s = (b-a)*.14; t = np.array(lit[2][min(i+1, n-1)])
            _card(m, stock, a-s, b+s, unit(fall-np.array([0, 0, .34])), nn, (g.uniform(.30, .50) if c == 0 else g.uniform(.19, .32))*(.75+.25*rag), .030, t*g.uniform(1.0, 1.24), g, .2)
            if c == 0: _card(m, stock, P[3, i]-s, P[3, j]+s, unit(fall-np.array([0, 0, 1.1])), unit(nn*.3+fall), g.uniform(.30, .50), .016, t*.62, g, .2)
            if fine and g.random() < .5*rag: f = g.uniform(.30, .75); e = (P[1, i]*(1-f)+P[2, i]*f, P[1, j]*(1-f)+P[2, j]*f); o = (b-a)*g.normal(0, .10); _card(m, stock, e[0], e[1]+o, unit(fall+unit(b-a)*g.normal(0, .22)), nn, g.uniform(.20, .32), .026, t*g.uniform(.95, 1.16), g)
        if under:
            k = max(1, round(wide/1.4)); V = [float(stock.v(under if isinstance(under, str) else 'reed', z)) for z in (.03, .97)]; La = up/stock.metres
            for j in range(k):
                z = [S(u, d)-normal(u, max(d, .01))*.05 for u, d in ((j/k, d0), (j/k, d1), ((j+1)/k, d1), ((j+1)/k, d0))]; craft._quad(m, stock.mat, z, [(0, V[0]), (La, V[0]), (La, V[1]), (0, V[1])], .46*np.asarray(col, float), [-normal((j+.5)/k, (d0+d1)/2)]*4)
    for t in rods: rod(m, lambda u: S(u, t)+normal(min(max(u, .01), .99), t)*(thick*1.02), stock, wood, g, normal=lambda u: normal(min(max(u, .01), .99), t))
    return D


def rod(m, line, stock, wood=None, g=None, r=.017, normal=None, every=.62, col=1.):
    """A split rod pinned over a coat, one length lapping the next, with a twist of withy every `every` metres. line(u): where it runs."""
    g = g or np.random.default_rng(3); U = np.linspace(0, 1, 9); L = np.linalg.norm(np.diff([line(u) for u in U], axis=0), axis=1).sum(); n = max(1, round(L/2.1)); W, row = (wood, 'beam0') if wood is not None else (stock, 'bark')
    from .hand import limb
    for i in range(n):
        q = np.linspace(max(0, (i-.06)/n), min(1, (i+1.06)/n), max(3, round(L/n/.45)+1)); P = np.array([line(u) for u in q]); o = np.array([normal(u) for u in q]) if normal else np.tile([0, 0, 1.], (len(q), 1))
        P += o*(g.normal(0, .010, len(q))+.008+.018*(i % 2))[:, None]; limb(m, P, r*g.uniform(.8, 1.2)*np.linspace(1.15, .85, len(q)), W, row, 5, np.asarray(col)*g.uniform(.75, 1.0))
    for s in np.arange(every*.5, L, every):
        u = s/L; p = line(u); f = unit(line(min(1, u+.01))-line(max(0, u-.01))); N = normal(u) if normal else np.array([0, 0, 1.]); w = np.cross(f, N); a = g.normal(0, .25); w = unit(w+f*a)
        for e in (0.,): craft.rope(m, [p-w*.075-N*.05+f*e, p+N*.034+f*e*.3, p+w*.075-N*.05+f*e], .0125, stock, 'rope', sides=3, tail=False, col=np.asarray(col)*g.uniform(.8, 1.05))


def crest(m, path, stock, wood=None, skirt=.46, r=.13, col=1., seed=0, age=.35, bundle=.34, slope=(1., 1.), side=None, pegs=0., rag=1., every=None):
    """The cap of a ridge: bundles bent over it like saddles, their ends cut in scallops on both sides, two rods a side and a tied roll along the top.

    path: the ridge, which may dip or rise. slope: how steeply each side falls (height over run). side: the level way to the first side, if not square to the path. pegs: metres between crossed
    pegs driven through the cap, none at 0. About 190 triangles a metre."""
    P = np.asarray(path, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]; at = lambda s: np.array([np.interp(s, d, P[:, k]) for k in range(3)]); g = np.random.default_rng(seed+41)
    f = unit((P[-1]-P[0])*[1, 1, 0]); w = unit(np.cross(f, [0, 0, 1.])) if side is None else unit(side); n = max(2, round(L/bundle)); S = np.linspace(0, L, 2*n+1); S[1:-1] += g.uniform(-.2, .2, 2*n-1)*bundle/2; C0 = tone(g, n+1, age, .2, 0., .3)*np.asarray(col, float)
    va, vb = float(stock.v('thatch', .02)), float(stock.v('thatch', .98)); drop = g.uniform(-.05, .07, n+1)*rag
    for sg, sl in ((1, slope[0]), (-1, slope[1])):
        out = unit(w*sg-np.array([0, 0, sl])); N = unit(w*sg*sl+np.array([0, 0, 1.])); rows, lit = [[] for _ in range(5)], [[] for _ in range(5)]
        for i, s in enumerate(S):
            k = min(i//2, n-1); odd = i % 2; p = at(s); h = .075*(1.15 if odd else .78); long = skirt+(.06 if odd else -.05)*rag+drop[k]; top = p+[0, 0, r*.55]
            for j, q in enumerate((top, p+out*long*.35+N*h*1.25, p+out*(long-.04)+N*h, p+out*long+N*h*.45, p+out*(long-.06)-N*.03)): rows[j].append(q)
            for j, a in enumerate((.85, .96, 1.04, .72, .3)): lit[j].append(C0[k]*a*(1. if odd else .72))
        Q = np.array(rows); run = np.r_[0, np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(1).cumsum()]/stock.metres; v = _fold(g, S, stock.tall('thatch'), va, vb)
        m.grid(stock.mat, Q, np.stack(np.broadcast_arrays(-run[:, None]+g.random(), v[None]), -1), np.array(lit).clip(0, 1.2), True, flip=bool(np.cross(Q[1, 1]-Q[1, 0], Q[2, 0]-Q[1, 0]) @ N < 0))
        for i in range(0, 2*n, 2): _card(m, stock, Q[2, i], Q[2, i+2], unit(out-np.array([0, 0, .15])), N, g.uniform(.16, .28), .016, lit[2][i+1]*g.uniform(.9, 1.1), g)
        for x in (.34, .80): rod(m, lambda u: at(u*L)+out*skirt*x+N*(.096 if x < .5 else .088), stock, wood, g, normal=lambda u: N, every=.5)
    roll(m, [at(s)+[0, 0, r*.72] for s in np.linspace(0, L, max(3, round(L/.5)+1))], stock, r, C0[0], seed, every or .62)
    for s in np.arange(pegs/2, L, pegs) if pegs else ():
        p = at(s)+[0, 0, r*.7]
        for sg in (-1, 1): a = f*g.normal(0, .02)*sg; craft.turned(m, p+w*sg*.20-[0, 0, .22]+f*sg*.03+a, unit(-w*sg*.62+[0, 0, 1.]), [(0, .020), (.30, .024), (.52, .017), (.56, .006)], wood or stock, 'beam0' if wood else 'bark', 6)


def roll(m, path, stock, r=.13, col=1., seed=0, every=.6, sides=8, brush=True):
    """A roll of reed bound along a path: it swells between its ties and is drawn in under each, and its two ends spread like a brush."""
    P = np.asarray(path, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]; g = np.random.default_rng(seed+43); k = max(1, round(L/every)); s = np.linspace(0, L, 2*k+1); C = np.stack([np.interp(s, d, P[:, i]) for i in range(3)], 1)
    R = np.where(np.arange(2*k+1) % 2 == 0, 1.06, .80)*r*g.uniform(.95, 1.05, 2*k+1); A = np.linspace(0, math.tau, sides+1); va, vb = float(stock.v('thatch', .02)), float(stock.v('thatch', .98)); G = []; T = unit_rows(np.gradient(C, axis=0))
    _, x, y = craft.frame(C[0], C[0]+T[0]); lump = 1+.07*np.sin(3*A+g.uniform(0, 6)); lump[-1] = lump[0]
    for c, t, q in zip(C, T, R): x = unit(x-t*(x @ t)); y = np.cross(t, x); G.append(c+q*lump[:, None]*(np.cos(A)[:, None]*x+np.sin(A)[:, None]*y))
    G = np.array(G); v = va+(vb-va)*np.abs(A/math.pi-1); flip = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-C[0]) < 0
    m.grid(stock.mat, G, np.stack(np.broadcast_arrays((s/stock.metres)[:, None], v[None]), -1), np.where(np.arange(2*k+1) % 2 == 0, 1., .62)[:, None, None]*np.broadcast_to(np.asarray(col, float), 3)*np.ones(G.shape), True, flip=bool(flip))
    for i in range(1, 2*k, 2): craft.bind(m, C[i], T[i], R[i]*.97, 2, replace(stock, coat=False), .015, 6)          # high up, where no one sees a knot
    for i, sg in ((0, -1), (-1, 1)):
        o = T[i]*sg; q = G[i, :-1]; q = q if np.cross(q[1]-q[0], q[2]-q[0]) @ o > 0 else q[::-1]; m.poly(stock.mat, q+o*.02, [(.02*math.cos(a), (va+vb)/2+.02*math.sin(a)) for a in A[:-1]], .34)
        if brush:
            for j in range(0, sides, 2): a, b = G[i, j], G[i, min(sides, j+2)]; _card(m, stock, a, b, o, unit((a+b)/2-C[i]), g.uniform(.20, .30), .03, np.asarray(col)*.9, g)


def edge(m, surface, u, stock, thick=.15, col=1., seed=0, age=.45, r=.085):
    """The side of a coat on a gable (u = 0 or 1): its cut end, and a roll of reed bound down it from ridge to eave, which is what the eye follows against the sky."""
    from . import cover
    P = lambda t: np.asarray(surface(u, t), float); cover.verge(m, surface, u, stock, thick, np.mean(col)*.8); o = unit(np.asarray(surface(0., .3), float)-np.asarray(surface(1., .3), float))*(1 if u < .5 else -1); g = np.random.default_rng(seed+47)
    c = tone(g, 1, age, 0, 0, .5)[0]*np.asarray(col, float); roll(m, [P(t)+o*r*.25+[0, 0, thick*(1.0-.25*(t < .05))] for t in np.linspace(0, .99, 6)], stock, r, c, seed, .55, 6, brush=True)


def unit_rows(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

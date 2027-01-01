"""Solved coverings: thatch, reed walls, hung mats, wattle, board floors, hanging moss. Call these first. The shape is yours, the covering is not.

    S = fibre.stock('CbFibre')                                  # your sheet, painted by fibre.sheet(your colours)
    cover.thatch_roof(m, plan, z, lambda d: d*1.1, S)           # a pitched roof over any convex outline
    cover.thatch(m, lambda u, t: point, S)                      # the same thatch on any roof shape: a hull, a dome, a horned ridge
    cover.shingles(m, lambda u, t: point, W)                    # split shingles on any roof shape
    cover.reed_wall(m, a, b, z0, 2.1, S)    cover.mat(m, a, b, z0, .9, S)    cover.wattle(m, a, b, z0, z1, S, wood)
    cover.boards(m, corner, along, across, 4., 3., z, wood)     cover.moss(m, points, 'Moss')
    cover.woven(m, grid, S, bands=stripes)                      # a soft cloth in folds: blanket, curtain, throw
    cover.mat_over(m, corners, S, sag=.1, fringe=.14)           cover.boards_over(m, outline, along, z, wood)      # on any outline

Each was the best of what the cities had made (tools/solved.py list). `python tools/solved.py check <city>` fails a kit that lays one of these
sheet rows by hand. What stays yours: outline, pitch, thickness, course, colours (sheets/fibre.py Fibre), wear (lite/weather.py), what ties it.
Something these cannot do yet: add it here, for every city, and not beside your model.
"""
import math

import numpy as np

from . import craft
from .mesh import inset

unit = craft.unit


def _rng(*p):
    return np.random.default_rng([int(abs(v)*53) % 65521 for v in np.ravel(p)])


def _sheet(m, mat, q, uv, col, n, back=None):
    """A quad lit along n; back: how bright its other side is, or None for one side."""
    craft._quad(m, mat, q, uv, col, [n]*4)
    if back is not None:                                        # 6 mm behind: a cut-out sheet is drawn from both sides, and two in one place flicker
        q = [np.asarray(p, float)-unit(n)*.006 for p in q]
        craft._quad(m, mat, [q[0], q[3], q[2], q[1]], [uv[0], uv[3], uv[2], uv[1]], np.asarray(col)*back, [-np.asarray(n)]*4)


# ---------------------------------------------------------------- thatch
def fringe(m, A, B, down, length, N, stock, col=1., g=None, lift=.012):
    """Loose ends over a lip from A to B: one card cut from the sheet's fringe row, hanging along `down`, looking along N."""
    g = g or _rng(A, B)
    A, B, N, down = np.asarray(A, float), np.asarray(B, float), unit(N), unit(down)
    u, k = .2*int(g.integers(5))+.004, min(1., np.linalg.norm(B-A)/.40)
    t = g.uniform(0, 1-k)
    v0, v1 = stock.v('fringe', .02+.96*t), stock.v('fringe', .02+.96*(t+k))
    a, b = -down*length*.34+N*lift, down*length*.66+N*lift
    craft._quad(m, stock.mat, [A+a, B+a, B+b, A+b], [(u, v0), (u, v1), (u+.168, v1), (u+.168, v0)], col, [N]*4)


def thatch(m, surface, stock, course=.78, sheaf=.55, thick=.15, col=1., seed=0, fine=False, under=True, out=(0, 0, 1), tint=None):
    """Reed laid in courses of sheaves, each lapping the one under it, with a ragged cut lip and loose ends.

    surface(u, t): the roof's face as a point; u 0 to 1 along it, t 0 at the eave to 1 at the ridge. It may curve both ways and narrow to a point.
    out: roughly which way is up and out, a vector or a function of (u, t). fine: every sheaf rounded, for a roof within 4 m of an eye.
    under: what is seen from below, dark reed on its battens, or the name of another row (`thatch`, for a room open to its roof). tint(point): a colour or a number, for soot, a new patch, a wet side.
    under may also be a function: then only that is called, with (m, S, normal), and no roof is laid over it: a room's own lining (`soffit`).
    About 25 triangles a square metre; 45 with fine. A stock with `coat` is laid by reed.coat."""
    if stock.coat:
        from . import reed
        return reed.coat(m, surface, stock, course=.72*course, thick=thick, col=col, seed=seed, under=under, out=out, tint=tint)
    S = lambda u, t: np.asarray(surface(float(np.clip(u, 0, 1)), float(np.clip(t, 0, 1))), float)
    way = (lambda u, t: np.asarray(out(u, t), float)) if callable(out) else (lambda u, t: np.asarray(out, float))
    shade = (lambda p: 1.) if tint is None else tint
    g = np.random.default_rng(seed+5)
    va, vb = stock.v('thatch', .02), stock.v('thatch', .98)
    vm = (va+vb)/2
    U = np.linspace(0, 1, 9)
    T = np.linspace(0, 1, 41)
    line = np.array([[S(u, t) for t in T] for u in (.25, .5, .75)])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=1), axis=2).mean(0))]
    K = max(2, round(arc[-1]/course))
    D = np.interp(np.linspace(0, arc[-1], K+1), arc, T)

    def normal(u, t):
        e = 1e-3
        n = np.cross(S(u+e, t)-S(u-e, t), S(u, t+e)-S(u, t-e))
        return unit(n if n @ way(u, t) > 0 else -n)
    if callable(under):
        under(m, S, normal)
        return D
    for c in range(K):
        d0, d1 = D[c], D[c+1]
        wide = np.linalg.norm(np.diff([S(u, d0+1e-4) for u in U], axis=0), axis=1).sum()
        if wide < .08:
            continue
        N = max(1, round(wide/sheaf))
        cut = np.linspace(0, 1, N+1)
        cut[1:-1] += g.uniform(-.18, .18, N-1)/N
        th = thick*(1.25 if c == 0 else 1.)
        drop = g.uniform(0, .13, N+1)*(1.3 if c == 0 else 1.)
        for j in range(N):
            u0, u1 = cut[j], cut[j+1]
            fall = [unit(S(u, d0)-S(u, d0+.02)) for u in (u0, u1)]
            A, B = S(u0, d0)+fall[0]*drop[j], S(u1, d0)+fall[1]*(drop[j+1]+g.uniform(-.03, .03))
            E, C = S(u0, d1), S(u1, d1)
            um = (u0+u1)/2
            nn = normal(um, (d0+d1)/2)
            side = unit(B-A) if np.linalg.norm(B-A) > 1e-6 else unit(np.cross(fall[0], nn))
            lift, lo = nn*th, -nn*(.03 if c else .02)
            f, t = g.uniform(0, 1), col*g.uniform(.84, 1.10)*np.broadcast_to(np.asarray(shade((A+B)/2), float), 3)
            La = np.linalg.norm(E-A)/stock.metres+.05
            low, high = t, t*(.60 if c < K-1 else .9)              # dark where the course above shades it
            nl, nr = unit(nn-side*.35), unit(nn+side*.35)          # each sheaf is lit as if round
            mid, hi = (A+B)/2+nn*(th+.035)+(fall[0]+fall[1])*g.uniform(0, .03), (C+E)/2+nn*.03
            face = unit((fall[0]+fall[1])/2+nn*.25)                # the cut ends
            parts = [((A, B, C, E), A+lift, B+lift, va, vb, nl, nr)] if not fine else [((A, (A+B)/2, hi, E), A+lift, mid, va, vm, nl, nn), (((A+B)/2, B, C, hi), mid, B+lift, vm, vb, nn, nr)]
            for (a, b, top_r, top_l), pa, pb, v0, v1, n0, n1 in parts:
                craft._quad(m, stock.mat, [pa, pb, top_r, top_l], [(f, v0), (f, v1), (f+La, v1), (f+La, v0)], [low, low, high, high], [n0, n1, n1, n0])
                craft._quad(m, stock.mat, [a+lo, b+lo, pb, pa], [(f, v0), (f, v1), (f+.05, v1), (f+.05, v0)], [t*.45, t*.45, t*.86, t*.86], [face]*4)
            down = unit((A+B)/2-(C+E)/2)-np.array([0, 0, .16])
            edge = [A+lift, mid, B+lift] if fine or wide/N > .5 else [A+lift, B+lift]
            for x0, x1 in zip(edge, edge[1:]):
                fringe(m, x0, x1, down, .36 if c else .44, nn, stock, t*.97, g)
            if c == 0:
                fringe(m, A+lo+lift*.35, B+lo+lift*.35, down-np.array([0, 0, .6]), .40, unit(face+[0, 0, .1]), stock, t*.62, g)
        if under:
            k = max(1, round(wide/1.4))
            V = [stock.v(under if isinstance(under, str) else 'reed', q) for q in (.03, .97)]
            for j in range(k):
                q = [S(u, d)-normal(u, max(d, .01))*.05 for u, d in ((j/k, d0), (j/k, d1), ((j+1)/k, d1), ((j+1)/k, d0))]
                _sheet(m, stock.mat, q, [(0, V[0]), (La, V[0]), (La, V[1]), (0, V[1])], .46*col, -normal((j+.5)/k, (d0+d1)/2))
    return D


def soffit(m, S, normal, stock, cuts, sheaf=.36, hang=.030, belly=.024, col=1., seed=0, tint=None, loose=2.2, step=.12, lip=.055, age=0., shag=0., rolls=0.):
    """Thatch as it is seen from the room under it: one thick coat with the bundles standing out of it, each course come down over the head of the next with a rounded, closed foot, and a few
    stalks that have worked loose. No card and no gap: whoever looks along it sees straw. S and normal: as `thatch` hands them to its `under`.

    cuts: where the laths run, as shares of the way from eave to ridge, 0 and 1 included. stock: row `under` (sheets/strand.py). hang + belly: how far it comes down, less than the laths before it stand
    off. loose: stalks a metre of course. age: 0 to 1, the smoke and the years on it: each bundle its own brown, blacker behind the laths and up towards the ridge. shag: 1 hangs
    tufts of loose straw out of every course and its foot, which is the depth a room sees; 4 triangles a tuft, where a loose stalk is 12, so take loose down to .2. Row `tuft`. About 85 triangles a square metre.
    rolls: .8 for a ceiling near the eye, each bundle a round roll with the dark between it and the next: give it points to be round with (sheaf=.22, step=.055, belly=.055, hang=.012), 320 a square metre."""
    g = np.random.default_rng(seed+15)
    shade = (lambda p: 1.) if tint is None else tint
    T = np.array([0., .40, .82, 1., 1.])
    tile = stock.tall('under')*.94
    for k, (d1, d0) in enumerate(zip(cuts[1:], cuts[:-1])):          # d1 the higher
        U = np.linspace(0, 1, 9)
        wide = np.linalg.norm(np.diff([S(u, (d0+d1)/2) for u in U], axis=0), axis=1).sum()
        foot = np.linalg.norm(np.diff([S(u, d0) for u in U], axis=0), axis=1).sum()
        if foot < .08:
            continue
        c = max(1, round(tile/step))          # columns to a width of the sheet, which turns back on itself at each end
        n = max(2, math.ceil(foot/(tile/c)))
        u_ = np.arange(n+1)/n
        x = u_*foot
        at = [0.]
        while at[-1] < foot:
            at.append(at[-1]+sheaf*g.uniform(.7, 1.35))
        j = np.searchsorted(at, x, side='right')-1
        at = np.r_[at, at[-1]+sheaf]
        q = (x-at[j])/(at[j+1]-at[j])
        round_ = np.sin(np.pi*np.clip(q, .06, .94))**.7*g.uniform(.55, 1.25, len(at))[j]
        fall = np.array([unit(S(u, d0)-S(u, d1)) for u in u_])
        N = -np.array([normal(float(np.clip(u, .01, .99)), (d0+d1)/2) for u in u_])
        past = lip*g.uniform(.55, 1.25, n+1)
        rough = g.uniform(-.008, .008, (5, n+1))
        deep = np.array([.012+hang*t**1.2+belly*round_*(.30+.70*t) for t in T])+rough
        deep[0] = np.minimum(deep[0], .016)
        deep[-1] = -.004          # the foot goes back up behind the head of the course under it
        P = np.array([[S(u, d1+(d0-d1)*t)+N[i]*deep[r, i]+fall[i]*(past[i]*(0, 0, .3, 1., .75)[r]) for i, u in enumerate(u_)] for r, t in enumerate(T)])
        long = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1).cumsum()]/stock.metres
        w = np.arange(n+1)/c+g.integers(2)
        v = np.asarray(stock.v('under', .03+.94*np.abs(w % 2-1)), float)
        uv = np.stack([np.broadcast_to((g.random()+long)[:, None], (5, n+1)), np.broadcast_to(v[None], (5, n+1))], -1)
        C = np.array([[np.asarray(col, float)*np.broadcast_to(np.asarray(shade(P[1, i]), float), 3)*a*(.70+.34*min(1., round_[i]))*g.uniform(.93, 1.05) for i in range(n+1)] for a in (.34, .86, 1., .82, .22)])
        if age:          # its own numbers, so that age 0 lays what it always laid
            h = np.random.default_rng([abs(int(seed)), k, 7]); own = h.uniform(0, 1, len(at))[j]**1.3; up = (d0+d1)/2; brown = np.array([.40, .33, .27])
            C *= (1-age*(.30+.34*own+h.uniform(-.10, .10, n+1)).clip(0, 1)[None, :, None]*(1-brown))*(1-age*.34*up)*(1-age*np.array([.86, .34, 0., -.08, .6])[:, None, None])
        if rolls:
            C = C*(1-rolls*(1-np.sin(np.pi*np.clip(q, 0, 1))**.55))[None, :, None]*(1+.18*rolls)
        out = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ N[0] > 0
        m.grid(stock.mat, P, uv, C, True, flip=not out)
        if shag:
            h = np.random.default_rng([abs(int(seed)), k, 11]); ends = stock.v('tuft', .02), stock.v('tuft', .98); width = stock.tall('tuft')
            for r_, lift, each in ((2, .030, .5), (3, .014, .36))[:1 if not k else 2]:          # some half way down a course, more along its foot, none at the foot that meets the wall
                s_ = h.uniform(0, each)
                while s_ < foot-.10:
                    w_ = min(width, foot-s_)*h.uniform(.75, 1.); ia, ib = (min(n-1, max(0, int(np.searchsorted(x, q)))) for q in (s_, s_+w_)); ib = max(ib, ia+1); n_ = N[(ia+ib)//2]; long = h.uniform(.24, .38); lean = unit(P[r_, ib]-P[r_, ia])*h.normal(0, .18)
                    A, B = P[r_, ia], P[r_, ib]; d_ = unit(unit(fall[(ia+ib)//2])+lean); z0 = int(h.integers(4))*.25+.004; f_ = -h.uniform(.25, .45)
                    Q = np.array([[q+d_*long*e+n_*o for q in (A, B)] for e, o in ((f_, -.020), (f_+.5, lift*h.uniform(.7, 1.3)), (f_+1., lift*h.uniform(.5, 2.2)))]); va, vb = ends if h.random() < .5 else ends[::-1]
                    U_ = [[(z0+.235*(1-min(1., long/.47)*(1-e)), v) for v in (va, vb)] for e in (0, .5, 1.)]; tone = C[r_, [ia, ib]]*h.uniform(.75, 1.25); m.grid(stock.mat, Q, U_, np.array([.80, 1.04, 1.16])[:, None, None]*tone[None], True, flip=bool(np.cross(Q[0, 1]-Q[0, 0], Q[1, 0]-Q[0, 0]) @ n_ < 0)); s_ += w_+h.exponential(each/shag*.6)
        for _ in range(int(loose*(wide+foot)/2*g.uniform(.7, 1.3))):
            i = int(g.integers(0, n)); f = g.random(); r = int(g.integers(1, 3))
            p = P[r, i]*(1-f)+P[r, i+1]*f
            d = unit(fall[i]+unit(P[1, i+1]-P[1, i])*g.normal(0, .55))
            L = g.uniform(.10, .30)
            craft.rope(m, [p-d*L*.5-N[i]*.004, p+N[i]*g.uniform(.006, .016), p+d*L*.5+N[i]*g.uniform(.002, .030)], g.uniform(.0022, .0042), stock, 'under', sides=3, tail=False, col=np.asarray(col, float)*g.uniform(.8, 1.15))


def locks(m, S, normal, stock, cuts, rows=3, wide=.34, long=.44, gap=.030, lift=.045, col=1., seed=0, tint=None, slack=.5, dark=.42):
    """Thatch seen from the room under it, in locks: `soffit` for a bed, in shade, and over it row on row of ragged tufts, each lifting off the bed at its tips and lying over the roots of
    the row below. A bed alone is a picture of straw however well it is painted: what says straw is the torn edge of one lock against the shadow of the next.

    S, normal, cuts, tint: as for `soffit`. stock: rows `under` and `tuft` (sheets/strand.py), cut out. rows: of locks from lath to lath. wide, long: a lock. gap, lift: how far its root and
    its tips stand off the bed. slack: loose cords a metre of course. About 150 triangles a square metre."""
    g = np.random.default_rng(seed+23)
    shade = (lambda p: 1.) if tint is None else tint
    col = np.asarray(col, float)*np.ones(3)
    soffit(m, S, normal, stock, cuts, hang=.004, belly=.010, col=col*.72, seed=seed, tint=tint, loose=0., step=.24, sheaf=.5)
    lo, hi = cuts[0], cuts[-1]
    U = np.linspace(0, 1, 9)
    a, b = stock.rows['tuft']
    for d0, d1 in zip(cuts[:-1], cuts[1:]):
        for r in range(rows):
            t = d1+(d0-d1)*(r+.15)/rows
            run = np.r_[0, np.linalg.norm(np.diff([S(u, t) for u in U], axis=0), axis=1).cumsum()]
            if run[-1] < .10:
                continue
            k = max(1, round(run[-1]/(wide*.74)))
            for i in range(k):
                x = (i+.5+g.uniform(-.28, .28))/k*run[-1]
                u = float(np.interp(x, run, U))
                p, n_ = S(u, t), -np.asarray(normal(float(np.clip(u, .01, .99)), t), float)
                e = 2e-3
                down = unit(S(u, max(lo, t-e))-S(u, t+e))
                side = unit(np.cross(n_, down))
                turn = g.normal(0, .13)
                way, over = down*math.cos(turn)+side*math.sin(turn), side*math.cos(turn)-down*math.sin(turn)
                w, L = wide*g.uniform(.78, 1.25)/2, long*g.uniform(.74, 1.15)
                w = min(w, .5*run[-1])
                q = np.clip(x+over @ side*np.array([-w, w]), 0, run[-1])-x          # never through the hip beside it
                up = lift*g.uniform(.5, 1.5)
                pace = np.linalg.norm(S(u, max(lo, t-e))-S(u, t+e))/(t+e-max(lo, t-e))
                lie = {}
                for v in (0, .5, 1.):          # it lies along the roof as the roof bends: laid straight, it would run into a round one and the bed would show through in patches
                    s_ = t-L*v*math.cos(turn)/max(pace, 1e-6)
                    lie[v] = S(u, max(lo, s_))+down*max(0., lo-s_)*pace-side*math.sin(turn)*L*v
                P = np.array([[lie[v]+over*o+n_*(gap+up*v**1.3+.010*math.sin(3*v+i)+s_*.010) for o, s_ in zip(q, (g.uniform(-1, 1), g.uniform(-1, 1)))] for v in (0, .5, 1.)])
                c0 = g.integers(4)/4+.002
                share = (q[1]-q[0])/(b-a)/stock.metres
                v0 = a+(b-a)*(1-min(1., share))*g.random()
                vs = np.asarray([1-v0, 1-v0-(b-a)*min(1., share)])
                uv = np.array([[(c0+.236*v, y) for y in vs] for v in (0, .5, 1.)])
                tone = col*np.broadcast_to(np.asarray(shade(p), float), 3)*g.uniform(.66, 1.30)
                C = np.array([[tone*f]*2 for f in (dark, .86, 1.12)])
                m.grid(stock.mat, P, uv, C, True, flip=bool(np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ n_ > 0))
            for _ in range(int(slack*run[-1]/rows+g.random())):          # a cord that has come loose, lying across the locks
                u = g.uniform(.1, .9); n_ = -np.asarray(normal(u, t), float); w = g.uniform(.10, .26)/run[-1]
                craft.rope(m, [S(float(np.clip(u+w*q, .01, .99)), float(np.clip(t+(d1-d0)*z, lo, hi)))+n_*(gap+lift+.02+y) for q, z, y in ((-1, g.uniform(-.2, .2), -.03), (-.4, g.uniform(-.2, .2), .01), (.3, g.uniform(-.2, .2), .012), (1, g.uniform(-.2, .2), -.03))], .0045, stock, 'under', sides=3, tail=False, col=col*1.15)



def combed(m, S, normal, stock, cuts, pitch=.30, long=.50, wide=.36, across=2, gap=.020, lift=.015, col=1., seed=0, tint=None, slack=.3, root=.66, feet=(.90, .98), coat=.72, bays=False, straws=0.):
    """Thatch seen from the room under it, as it is laid: long straw combed down the fall in courses, the ends of each lying over the heads of the next, over a closed coat in shade. Each
    course is broad pieces side by side, of one tone with their neighbours, rough only at their feet, so that no edge but a foot is ever seen.

    S, normal, cuts, tint: as for `soffit`. stock: rows `under` and `tuft` (sheets/strand.py, with a `tuft` closed for two thirds of its length). pitch: from one course to the next. long:
    a straw. wide, across: a piece, and its cuts. gap, lift: how far head and foot stand off the coat. root, feet: how
    dark the heads are, the middle and the feet. coat: the coat behind. It is lit as the roof is, not as each piece lies, so no foot is brighter than its neighbour. About 8 triangles a piece, 130 a square metre.
    bays: one course to each bay between two laths (the cuts), its feet tucked behind the lower lath, so that no ragged edge crosses a bay; dark under the lath it starts from and again at its feet, as
    `root` and the last of `feet` say. pitch and long are then the laths' own.
    straws: single straws that have worked loose, so many a square metre, each bowed out of the coat with both its ends in it. 12 triangles each."""
    g = np.random.default_rng(seed+29)
    shade = (lambda p: 1.) if tint is None else tint
    col = np.asarray(col, float)*np.ones(3)
    soffit(m, S, normal, stock, cuts, hang=-.008, belly=0., col=col*coat, seed=seed, tint=tint, loose=0., step=.30, sheaf=.6)
    lo, hi = cuts[0], cuts[-1]
    U = np.linspace(0, 1, 9)
    T = np.linspace(lo, hi, 33)
    line = np.array([[S(u, t) for t in T] for u in (.25, .5, .75)])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=1), axis=2).mean(0))]
    a, b = stock.rows['tuft']
    n = len(cuts)-1 if bays else max(2, round(arc[-1]/pitch))
    at_ = np.interp(cuts, T, arc)
    fs = (0, .16, .55, 1.) if bays else (0, .5, 1.)
    dark = (root, feet[0], 1., feet[1]) if bays else (root, *feet)
    tone = 1.
    for r in range(n):
        s0 = at_[r+1]+.01 if bays else arc[-1]*(r+1)/n-.01          # its head; its foot is `long` lower
        t = float(np.interp(s0, arc, T))
        run = np.r_[0, np.linalg.norm(np.diff([S(u, t) for u in U], axis=0), axis=1).cumsum()]
        foot = np.r_[0, np.linalg.norm(np.diff([S(u, max(lo, t-.1)) for u in U], axis=0), axis=1).cumsum()][-1]
        if foot < .08:
            continue
        k = max(1, round(max(run[-1], foot*.6)/(wide*.92)))
        edge = (np.arange(k+1)+np.r_[0, g.uniform(-.22, .22, max(0, k-1)), 0])/k
        for i in range(k):
            us = np.linspace(edge[i], edge[i+1], across+1)
            us[0], us[-1] = max(0, us[0]-.02*(i > 0)), min(1, us[-1]+.02*(i < k-1))
            L = long*g.uniform(.88, 1.10) if not bays else at_[r+1]-at_[r]+g.uniform(.055, .115)*(r > 0)+.05*(r == 0)
            up = lift*g.uniform(.75, 1.3)+.006*(i % 2)
            um = float(np.clip(us.mean(), .01, .99))
            nn = -np.asarray(normal(um, t), float)
            P = []
            for v in fs:
                s_ = s0-L*v
                q = float(np.interp(max(s_, 0), arc, T))
                row = []
                for j, u in enumerate(us):
                    fall = unit(S(u, max(lo, q-2e-3))-S(u, min(hi, q+2e-3)))
                    full = .010*math.sin(math.pi*j/across)
                    row.append(S(u, q)+fall*max(0., -s_)+nn*(gap+up*v**1.4+full*(.4+.6*v)+g.uniform(-.004, .004)))
                P.append(row)
            P = np.array(P)
            share = min(1., np.linalg.norm(P[-1, -1]-P[-1, 0])/(b-a)/stock.metres)
            v0 = a+(b-a)*(1-share)*g.random()
            vs = 1-v0-(b-a)*share*np.linspace(0, 1, across+1)
            vs = vs[::-1] if g.random() < .5 else vs
            c0 = g.integers(4)/4+.003
            uv = np.array([[(c0+.240*v, y) for y in vs] for v in fs])
            tone = .6*tone+.4*g.uniform(.86, 1.12)
            C = np.array([[col*np.broadcast_to(np.asarray(shade(P[1, 0]), float), 3)*tone*f]*(across+1) for f in dark])
            m.grid(stock.mat, P, uv, C, True, flip=bool(np.cross(P[2, 1]-P[2, 0], P[1, 0]-P[2, 0]) @ nn > 0))          # its front to the room: a two-sided sheet seen from behind is lit from behind
            T_, U_, C_, N_ = m.parts[stock.mat][-1]
            m.parts[stock.mat][-1] = T_, U_, C_, np.broadcast_to(nn, np.shape(N_)).copy()
        for _ in range(int(straws*run[-1]*(at_[r+1]-at_[r])+g.random()) if bays else 0):
            u, w = g.uniform(.03, .97), g.uniform(.15, .40)
            a_ = g.normal(0, .35) if g.random() < .6 else g.choice((-1, 1))*g.uniform(.5, 1.3)          # most near the fall, some well across it
            s_ = g.uniform(at_[r]+.04, at_[r+1]-.04)
            e_, h_ = np.array([w*math.sin(a_), w*math.cos(a_)])/2, g.uniform(.008, .028)
            bow = g.normal(0, .10)*w
            Q = [S(float(np.clip(u+(e_[0]*q+bow*(1-q*q)*math.cos(a_))/max(run[-1], .3), .005, .995)), float(np.interp(np.clip(s_+e_[1]*q-bow*(1-q*q)*math.sin(a_), at_[0], at_[-1]), arc, T)))+nn*(gap+lift*.5+h_*(1-q*q)-.004*q*q) for q in (-1, .1, 1)]
            k_ = np.asarray(shade(Q[1]), float)*np.array([1., g.uniform(.9, 1.), g.uniform(.74, .96)])*g.uniform(.6, 1.35)
            craft.rope(m, Q, g.uniform(.0016, .0028), stock, 'under', sides=3, tail=False, col=col*k_)
        for _ in range(int(slack*run[-1]+g.random())):          # a cord that has come loose, lying across the courses
            u, w, d = g.uniform(.1, .9), g.uniform(.12, .32)/max(run[-1], .3), (hi-lo)/n
            a_, b_, p_ = g.uniform(-.45, .45), g.uniform(-.45, .45), g.uniform(0, 6.3)
            craft.rope(m, [S(float(np.clip(u+w*q, .01, .99)), float(np.clip(t+d*(a_*(1-q)/2+b_*(1+q)/2-.22*(1-q*q)+.05*math.sin(5*q+p_)), lo, hi)))+nn*(gap+lift+.016-.05*abs(q)**6) for q in np.linspace(-1, 1, 9 if bays else 5)], .0046 if bays else .0036, stock, 'under', sides=3, tail=False, col=col*.9)


def sarking(m, S, normal, stock, cuts, board=.20, col=1., seed=0, tint=None):
    """A roof boarded over its rafters, as it is seen from the room: split boards along the roof, each lapped on the one below it, butted where they are too short. S, normal, cuts: as for `soffit`.
    stock: a timber sheet. About 45 triangles a square metre."""
    g = np.random.default_rng(seed+19)
    shade = (lambda p: 1.) if tint is None else tint
    lo, hi = cuts[0], cuts[-1]
    tall = np.linalg.norm(np.diff([S(.5, lo+(hi-lo)*t) for t in np.linspace(0, 1, 13)], axis=0), axis=1).sum()
    e = [0.]
    while e[-1] < 1:
        e.append(e[-1]+board*g.uniform(.75, 1.3)/tall)
    e = np.array(e[:-1]+[1.]) if 1-e[-2] > .3*board/tall else np.array(e[:-2]+[1.])
    for d0, d1 in zip(lo+(hi-lo)*e[:-1], lo+(hi-lo)*e[1:]):
        wide = np.linalg.norm(S(1., d0)-S(0., d0))
        if wide < .10:
            continue
        cut = [0.]
        while cut[-1] < 1:
            cut.append(cut[-1]+g.uniform(1.1, 2.6)/wide)
        cut = np.array(cut[:-1]+[1.])
        for u0, u1 in zip(cut[:-1], cut[1:]):
            if (u1-u0)*wide < .05:
                continue
            gap = .003/wide
            n = -normal((u0+u1)/2, (d0+d1)/2)
            U = np.linspace(u0+gap*(u0 > 0), u1-gap*(u1 < 1), max(2, round((u1-u0)*wide/.8)+1))
            t0, t1 = g.uniform(.020, .034, 2)          # its two ends never lie quite alike
            P = []
            for k in range(4):
                P.append([S(u, (d1, d0, d0, d0)[k])+n*((.004, f, f-.004, -.004)[k])+(unit(S(u, d0)-S(u, d1))*(0, .006, .012, .012)[k]) for u, f in zip(U, np.linspace(t0, t1, len(U)))])
            P = np.array(P)
            v = [float(stock.v(f"board{int(g.integers(4))}", q)) for q in (.04, .90, .95, .99)]
            run_ = np.linspace(0, (u1-u0)*wide/stock.metres, len(U))+g.random()
            uv = np.stack([np.broadcast_to(run_[None], (4, len(U))), np.broadcast_to(np.array(v)[:, None], (4, len(U)))], -1)
            c = np.asarray(col, float)*g.uniform(.72, 1.1)*np.broadcast_to(np.asarray(shade(P[1, 0]), float), 3)
            C = np.array([[c*a]*len(U) for a in (.55, 1., .7, .25)])
            out = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ n > 0
            m.grid(stock.mat, P, uv, C, False, flip=not out)


def verge(m, surface, u, stock, thick=.15, col=1., steps=6, outward=None):
    """The cut end of a thatch along u = 0 or 1: the reed's thickness, dark in its heart."""
    va, vb = stock.v('thatch', .02), stock.v('thatch', .98)
    S = lambda t: np.asarray(surface(u, t), float)
    n = unit(np.asarray(surface(0., .3), float)-np.asarray(surface(1., .3), float))*(1 if u < .5 else -1) if outward is None else unit(outward)
    T = np.linspace(0, 1, steps+1)
    for a, b in zip(T, T[1:]):
        q = [S(a)-[0, 0, .06], S(b)-[0, 0, .06], S(b)+[0, 0, thick*1.05], S(a)+[0, 0, thick*1.2]]
        craft._quad(m, stock.mat, q, [(0, va), (0, vb), (.07, vb), (.07, va)], .62*col, [n]*4)


def ridge(m, path, stock, r=.21, col=1., seed=0, tie=1.):
    """Long reed rolled over a pole along a path (it may dip or rise), bound every `tie` metres, its two ends spread like a brush."""
    if stock.coat:
        from . import reed
        return reed.roll(m, path, stock, .85*r, col, seed, .62*tie)
    P = np.asarray(path, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    N = max(2, round(L[-1]/tie))*2
    s = np.linspace(0, L[-1], N+1)
    C = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
    R = np.array([r*(1. if i % 2 else .84) for i in range(N+1)])
    R[0] = R[-1] = r*.92
    n, A = 7, np.linspace(0, math.tau, 8)
    va, vb = stock.v('thatch', .02), stock.v('thatch', .98)
    way = [unit(C[min(i+1, N)]-C[max(i-1, 0)]) for i in range(N+1)]
    F = [craft.frame(c, c+w)[1:] for c, w in zip(C, way)]
    ring = [[c+(x*math.cos(a)+y*math.sin(a))*q for a in A] for c, (x, y), q in zip(C, F, R)]
    for i in range(N):
        for j in range(n):
            N0, N1 = unit(ring[i][j]-C[i]), unit(ring[i][j+1]-C[i])
            v0, v1 = va+(vb-va)*(j % 3)/3, va+(vb-va)*(j % 3+1)/3
            craft._quad(m, stock.mat, [ring[i][j], ring[i+1][j], ring[i+1][j+1], ring[i][j+1]], [(s[i]/stock.metres, v0), (s[i+1]/stock.metres, v0), (s[i+1]/stock.metres, v1), (s[i]/stock.metres, v1)], col*(.95+.1*math.sin(A[j])), [N0, N0, N1, N1])
    for k, sg in ((0, -1), (N, 1)):
        tip = C[k]+way[k]*sg*r*.55
        for j in range(n):
            q, uv = [tip, ring[k][j], ring[k][j+1]], [(0, (va+vb)/2), (.06, va), (.06, vb)]
            ok = np.cross(q[1]-q[0], q[2]-q[0]) @ (way[k]*sg) > 0
            m.tris(stock.mat, q if ok else q[::-1], uv if ok else uv[::-1], .5*col)
        for j in range(n):
            fringe(m, ring[k][j], ring[k][j+1], way[k]*sg, .34, unit(ring[k][j]-C[k]), stock, .8*col)
    for i in range(2, N, 2):
        craft.turns(m, C[i], way[i], 2*R[i]*.80, 2*R[i]*.80, 3, .02, stock)


def thatch_roof(m, poly, z, section, stock, over=.6, gables=(), gable_over=.45, thick=.15, cap=True, cap_r=.21, wood=None, lay=None, **k):
    """A pitched reed roof on a convex outline (counter-clockwise). section(d): height above the eave at distance d in. gables: edges that stand as gable walls.
    wood: a timber Stock, for a pole down each hip. lay: what lays each face, `thatch` if nothing is said; `reed.coat` lays round bundles that wander, and then the ridge is
    a `reed.crest`. The rest goes to it. Returns the ridge's height."""
    from .parts import planes, reach, ridges
    if stock.coat and lay is None:
        from . import reed
        lay = reed.coat
        k = {q: v for q, v in k.items() if q not in ('sheaf', 'fine')} | ({'course': .72*k['course']} if 'course' in k else {})
    p = np.asarray(poly, float)
    o = inset(p, [-(gable_over if i in gables else over) for i in range(len(p))])
    R = reach(o, gables)
    faces = []
    for i, q, d in planes(o, gables, (0., 1e3)):
        a, b = o[i], o[(i+1) % len(p)]
        e = (b-a)/np.hypot(*(b-a))
        w = np.array([-e[1], e[0]])
        s, dd = (q-a) @ e, (q-a) @ w
        top = dd.max()

        def span(t, s=s, dd=dd):
            x = []
            for j in range(len(s)):
                n = (j+1) % len(s)
                if abs(dd[n]-dd[j]) < 1e-6:
                    x += [s[j], s[n]] if abs(dd[j]-t) < 2e-3 else []
                elif min(dd[j], dd[n])-1e-6 <= t <= max(dd[j], dd[n])+1e-6:
                    x.append(s[j]+(s[n]-s[j])*(t-dd[j])/(dd[n]-dd[j]))
            return (min(x), max(x)) if x else (0., 0.)

        def face(u, t, a=a, e=e, w=w, top=top, span=span):
            d = min(max(t*top, 1e-4), top-1e-4)
            l, r = span(d)
            return np.array([*(a+e*(l+(r-l)*u)+w*d), z+section(d)])
        (lay or thatch)(m, face, stock, thick=thick, **(k if lay is None else {'wood': wood, 'seed': 7*i, **k}))
        faces.append((i, face))
    for i, face in faces:
        for u, near in ((0., (i-1) % len(p)), (1., (i+1) % len(p))):
            if near in gables and lay is not None:
                from . import reed
                reed.edge(m, face, u, stock, thick, k.get('col', 1.), int(i*5+u*2), k.get('age', .45))
            elif near in gables:
                verge(m, face, u, stock, thick, k.get('col', 1.))
    if cap:
        for a, b in ridges(p, gables, over, section, z):
            a, b = np.array(a), np.array(b)
            if math.dist(a, b) < .5:
                continue
            if abs(a[2]-b[2]) < .3:
                d = unit(b-a)*(gable_over+.25 if gables else .3)
                x = np.linspace(0, 1, 7)[:, None]
                if lay is not None:
                    from . import reed
                    fall = (section(.6)-section(.1))/.5
                    reed.crest(m, (a-d)+(b-a+2*d)*x+np.array([0, 0, thick*.9]), stock, wood, col=k.get('col', 1.), age=max(0, k.get('age', .45)-.12), slope=(fall, fall), rag=k.get('rag', 1.))
                    continue
                ridge(m, (a-d)+(b-a+2*d)*x+np.array([0, 0, .10])*(2*x-1)**4, stock, cap_r, k.get('col', 1.))
            elif wood is not None:
                up = np.array([0, 0, thick+.05])
                craft.member(m, a+up, b+up, .10, .10, wood, 'beam0')
                for t in (.25, .62):
                    craft.turns(m, a+(b-a)*t+up, b-a, .15, .15, 3, .018, stock)
    return z+section(R)


def shingles(m, surface, stock, course=.34, wide=.30, thick=.034, col=1., seed=0, out=(0, 0, 1), under=True):
    """Split shingles on any roof shape, each its own width, tone and drop, the rows lapping and the joints broken: a tarred hull, a turret, a lean-to.
    surface and out as in `thatch`. About 60 triangles a square metre. For flat fields of tile or slate use parts.roof with sheets/roof.py. From Coldbrine."""
    S = lambda u, t: np.asarray(surface(float(np.clip(u, 0, 1)), float(np.clip(t, 0, 1))), float)
    way = (lambda u, t: np.asarray(out(u, t), float)) if callable(out) else (lambda u, t: np.asarray(out, float))
    g, T = np.random.default_rng(seed+9), np.linspace(0, 1, 41)
    line = np.array([S(.5, t) for t in T])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    K = max(2, round(arc[-1]/course))
    D, e = np.interp(np.linspace(0, arc[-1], K+1), arc, T), 1e-3

    def normal(u, t):
        n = np.cross(S(u+e, t)-S(u-e, t), S(u, t+e)-S(u, t-e))
        return unit(n if n @ way(u, t) > 0 else -n)
    for c in range(K):
        d0, d1 = D[c], min(1, D[c+1]+.18*(D[c+1]-D[c]))
        U = np.linspace(0, 1, 33)
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff([S(u, d0+1e-4) for u in U], axis=0), axis=1))]
        L = run[-1]
        if L < .1:
            continue
        N = max(1, round(L/wide))
        cut = np.r_[0, np.cumsum(g.uniform(.72, 1.28, N))]
        cut = cut/cut[-1]*L                                     # by true width, so that a drawn-in end has no wider shingles than the middle
        for s0, s1 in zip(cut, cut[1:]):
            u0, u1 = np.interp((s0+.003, s1-.003), run, U)
            um = (u0+u1)/2
            n = normal(um, (d0+d1)/2)
            fall, side = unit(S(um, d0)-S(um, d0+.02)), unit(S(u1, d0)-S(u0, d0))
            lift, t = n*(thick+g.uniform(.012, .036)), col*g.uniform(.58, 1.)*(1.25 if g.random() < .06 else 1)
            A, B = S(u0, d0)+lift+fall*g.uniform(-.012, .012), S(u1, d0)+lift+fall*g.uniform(-.012, .012)
            M, E, C = (A+B)/2+fall*.022, S(u0, d1)+n*.012, S(u1, d1)+n*.012
            row, f, r = f'board{int(g.integers(4))}', g.uniform(0, 1), np.linalg.norm(E-A)/stock.metres
            va, vb = stock.v(row, .06), stock.v(row, .06+.88*min(1, np.linalg.norm(B-A)/stock.tall(row)))
            P, uv = [A, M, B, C, E], [(f, va), (f-.01, (va+vb)/2), (f, vb), (f+r, vb), (f+r, va)]
            for i, j in ((1, 2), (2, 3), (3, 4)):
                q, w = [P[0], P[i], P[j]], [uv[0], uv[i], uv[j]]
                ok = np.cross(q[1]-q[0], q[2]-q[0]) @ n > 0
                m.tris(stock.mat, q if ok else q[::-1], w if ok else w[::-1], t, [n]*3)
            ea, eb = stock.v('end', .3), stock.v('end', .7)
            for a, b in ((A, M), (M, B)):
                craft._quad(m, stock.mat, [a-n*thick, b-n*thick, b, a], [(f, ea), (f+.05, ea), (f+.05, eb), (f, eb)], t*.45, [unit(fall+n*.2)]*4)
        if under:
            k, V = max(1, round(L/1.4)), (stock.v('board1', .05), stock.v('board1', .95))
            for j in range(k):
                q = [S(u, d)-normal(u, max(d, .01))*.02 for u, d in ((j/k, d0), (j/k, d1), ((j+1)/k, d1), ((j+1)/k, d0))]
                for w in (-1, 1):                               # the boards beneath: dark between two shingles, and a ceiling from below
                    craft._quad(m, stock.mat, [p+w*.004*normal((j+.5)/k, (d0+d1)/2) for p in q], [(j*.7, V[0]), (j*.7, V[1]), (j*.7+.7, V[1]), (j*.7+.7, V[0])], (.42 if w < 0 else .2)*col, [w*normal((j+.5)/k, (d0+d1)/2)]*4)


# ---------------------------------------------------------------- reed, mats, wattle
def reed_wall(m, a, b, z0, high, stock, high1=None, col=1., seed=0, both=True, ragged=.10, lean=0., ties=(.12, .55, .9)):
    """A wall of upright reed from a to b, sewn in panels a hand wide: each its own height, uneven along the top, held by withies on both faces. 20 to 30 triangles a metre and its ties."""
    a, b = np.array(a, float)[:2], np.array(b, float)[:2]
    h0, h1 = high, high if high1 is None else high1
    L = np.hypot(*(b-a))
    u = (b-a)/L
    o = np.array([u[1], -u[0]])
    n = np.array([*o, 0.])
    g = np.random.default_rng([seed, int(L*100)])
    N, z = max(1, round(L/.35)), np.broadcast_to(z0, 2)
    K = g.uniform(-ragged, ragged, N+1)
    P = lambda s, h, d=0.: np.array([*(a+u*s+o*(d+lean*max(0, h)/max(h0, h1))), z[0]+(z[1]-z[0])*s/L+h])
    H = lambda s: h0+(h1-h0)*s/L
    va, vb = stock.v('reed', .03), stock.v('reed', .97)
    for i in range(N):
        s, e = L*i/N, L*(i+1)/N
        ts, te = H(s)+K[i], H(e)+K[i]+g.uniform(-.04, .04)
        f, c = g.uniform(0, 1), col*g.uniform(.84, 1.12)
        _sheet(m, stock.mat, [P(s, -.02), P(e, -.02), P(e, te), P(s, ts)], [(f, va), (f, vb), (f+te/2, vb), (f+ts/2, va)], [np.full(3, c*k) for k in (.62, .62, 1, 1)], n, .74 if both else None)
    for t in ties:
        for d in (.028, -.028) if both else (.028,):
            craft.rope(m, [P(-.02, H(0)*t, d), P(L/2, H(L/2)*t-.015, d*1.2), P(L+.02, H(L)*t, d)], .020, stock, 'bark', sides=3, col=.8, tail=False)


def mat(m, a, b, z0, high, stock, col=1., both=True, lean=0., seed=0, row='mat', sag=.0):
    """Woven mats sewn in widths of the sheet's row one over the other, hung between two points; sag: how far the middle bellies out. 4 triangles a width, 16 with sag."""
    a, b = np.array(a, float)[:2], np.array(b, float)[:2]
    L = np.hypot(*(b-a))
    u = (b-a)/L
    o = np.array([u[1], -u[0]])
    k, X = max(1, round(high/stock.tall(row))), np.linspace(0, 1, 5 if sag else 2)
    va, vb = stock.v(row, .97), stock.v(row, .03)
    z, g = np.broadcast_to(z0, 2), np.random.default_rng(seed)
    P = lambda s, t: np.array([*(a+u*L*s+o*(lean*t+sag*4*s*(1-s)*math.sin(math.pi*min(1, t+.1)))), z[0]+(z[1]-z[0])*s+high*t])
    for i in range(k):
        f, c = g.uniform(0, 1), col*g.uniform(.88, 1.08)
        for s, e in zip(X, X[1:]):
            _sheet(m, stock.mat, [P(s, i/k), P(e, i/k), P(e, (i+1)/k), P(s, (i+1)/k)], [(f+s*L/2, va), (f+e*L/2, va), (f+e*L/2, vb), (f+s*L/2, vb)], c, [*o, 0.], .7 if both else None)


def patterned(m, a, b, z0, z1, stock, dyes, step=.075, n=6, seed=1):
    """A mat woven of dyed splints in a zigzag, upright between a and b (x, y) from z0 to z1: `dyes` are its colours in the order they climb, `step` one splint,
    n how many splints a zigzag runs before it turns. Both faces. Gives the way its front looks. (Root-canopy lane: the Sedge-Wardens' screens.)"""
    g = np.random.default_rng(seed); a, b = np.asarray(a, float)[:2], np.asarray(b, float)[:2]; L = float(np.linalg.norm(b-a)); f = np.append((b-a)/L, 0); o = np.array([f[1], -f[0], 0])
    nu, nv = max(4, round(L/step)), max(4, round((z1-z0)/step)); u, v = np.arange(nu+1)*L/nu, np.linspace(z0, z1, nv+1); i, j = np.meshgrid(np.arange(nu), np.arange(nv))
    C = np.array(dyes, float)[(j+np.abs(i % (2*n)-n)) % (2*len(dyes))//2]*g.uniform(.82, 1.1, i.shape)[..., None]
    X = lambda p, q: np.append(a, 0)+f*u[p][..., None]+np.array([0, 0, 1.])*v[q][..., None]+o*(.02*np.sin(u[p]*4)*np.sin((v[q]-z0)*3))[..., None]
    P = np.stack([X(i, j), X(i+1, j), X(i+1, j+1), X(i, j+1)], -2).reshape(-1, 4, 3); v1, v0 = (1-q for q in stock.rows['mat']); w = min(step/stock.metres, (v1-v0)/6); k = (j % 4)*w
    U = np.stack([np.stack([u[i], u[i+1], u[i+1], u[i]], -1)/stock.metres, v0+.006+np.stack([k, k, k+w, k+w], -1)], -1).reshape(-1, 4, 2); C = np.repeat(C.reshape(-1, 1, 3), 4, 1)
    for s in (1, -1):
        t = [0, 1, 2, 0, 2, 3] if s > 0 else [0, 2, 1, 0, 3, 2]
        m.tris(stock.mat, (P+o*s*.006)[:, t].reshape(-1, 3, 3), U[:, t].reshape(-1, 3, 2), C[:, t].reshape(-1, 3, 3).clip(0, 1), np.broadcast_to(o*s, (len(P)*2, 3, 3)))
    return o


def _net(q, S, T):
    s, t = np.meshgrid(S, T); s, t = s[..., None], t[..., None]; q = np.asarray(q); return (1-t)*((1-s)*q[0]+s*q[1])+t*((1-s)*q[3]+s*q[2])


def _skins(m, stock, P, UV, col, thick, under, out=(0, 0, 1), shut=None):
    """The two faces of one sheet of cloth, `thick` apart. out: the way its upper face looks. shut: the row where they meet, against another sheet."""
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); up = (N @ np.asarray(out)).mean() >= 0; N = N if up else -N; col = np.broadcast_to(np.asarray(col), (*P.shape[:2], 3))
    H = np.full((len(P), 1, 1), thick/2); H[[] if shut is None else [shut]] = 0
    for s, k in ((1, 1.), (-1, under)): Q = P+N*s*H; flip = np.cross(Q[0, 1]-Q[0, 0], Q[1, 0]-Q[0, 0]) @ N[0, 0]*s < 0; m.grid(stock.mat, Q, UV, col*k, True, flip=bool(flip))


def _spike(m, a, b, r, stock, g, col):
    """One loose reed: three sides to a point."""
    f, x, y = craft.frame(a, b); p = [a+(x*math.cos(t)+y*math.sin(t))*r for t in (0, math.tau/3, 2*math.tau/3)]; h, t = g.random(), g.uniform(.05, .9); uv = [(h, float(stock.v('reed', t))), (h, float(stock.v('reed', t+.04))), (h+.12, float(stock.v('reed', t)))]
    for i in range(3):
        q = [p[i], p[(i+1) % 3], b]
        if np.cross(q[1]-q[0], q[2]-q[0]) @ (q[0]+q[1]-2*a) < 0: q = [q[1], q[0], q[2]]
        m.tris(stock.mat, q, uv, col)


def mat_over(m, outline, stock, sag=0., fringe=.14, hem=True, thick=.034, col=.9, out=None, seed=0):
    """The mat of `mat` over any four corners or any bent grid, flat, sloped or hung: two skins, a rolled hem of twisted reed round it, and along its last edge the loose reed ends nobody trimmed.

    outline: four corners (top left, top right, bottom right, bottom left), or a grid of points, rows down it. out: which way
    its better face looks; a hanging takes -y, a floor or an awning up. fringe: how long the loose ends are, 0 for a trimmed mat."""
    P, g = np.asarray(outline, float), np.random.default_rng(seed)
    if P.ndim == 2:
        w, d = np.linalg.norm(P[1]-P[0]), np.linalg.norm(P[3]-P[0]); S, T = np.linspace(0, 1, max(2, round(w/.42))+1), np.linspace(0, 1, max(2, round(d/.42))+1); P = _net(P, S, T); s, t = S[None], T[:, None]; soft = np.sin(np.pi*t)*np.sin(np.pi*s); P[..., 2] -= sag*(4*s*(1-s)*.55*(.3+.7*np.sin(np.pi*t))+.45*np.sin(np.pi*t))
        way = np.cross(P[-1, 0]-P[0, 0], P[0, -1]-P[0, 0]); way /= np.linalg.norm(way); P += way*(.02*np.sin(5*s+3*t+seed)*soft)[..., None]*(1 if abs(way[2]) < .9 or sag else .3)
    out = np.asarray(out if out is not None else ((0, 0, 1.) if abs(np.cross(P[-1, 0]-P[0, 0], P[0, -1]-P[0, 0])[2]) > 1e-3 else (0, -1., 0)))
    wide = stock.tall('mat'); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; folds = [k*wide for k in range(1, int(d[-1]/wide)+1) if d[-1]-k*wide > .02]          # where the picture turns back there is a row of points, or it smears
    at = np.array(sorted([*[q for q in d if all(abs(q-f) > .03 for f in folds) or q in (0, d[-1])], *folds])); P = np.stack([np.stack([np.interp(at, d, P[:, j, k]) for k in range(3)], -1) for j in range(P.shape[1])], 1); n, c = P.shape[0]-1, P.shape[1]-1
    w = np.concatenate([np.zeros((n+1, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); UV = np.stack([w/stock.metres+g.random(), stock.v('mat', .02+.96*np.abs((np.broadcast_to(at[:, None], w.shape)/wide+1) % 2-1))], -1)
    i, j = np.mgrid[:n+1, :c+1]; cloud = 1+.10*np.sin(i*1.7+j*2.3+seed)+.06*np.sin(j*4.1-i); _skins(m, stock, P, UV, col*cloud[..., None]*np.ones(3), thick, .70, out)
    if hem: craft.rope(m, [*P[:, 0], *P[-1, 1:], *P[-2::-1, -1], *P[0, -2::-1]], thick*.80, stock, 'rope', sides=4, col=.8, tail=False)
    if fringe:
        down = P[-1]-P[-2]; down /= np.linalg.norm(down, axis=1)[:, None]
        for _ in range(int(w[-1, -1]/.085)): t = g.uniform(0, c-.001); j = int(t); a = P[-1, j]+(P[-1, j+1]-P[-1, j])*(t-j); q = down[j]+[g.uniform(-.3, .3), g.uniform(-.3, .3), -.35 if abs(down[j][2]) > .2 else 0]; _spike(m, a-down[j]*.03, a+craft.unit(q)*fringe*g.uniform(.35, 1.3), .008, stock, g, g.uniform(.6, 1.))


def osiers(m, at, X, z0, z1, stock, out, pitch=.038, deep=.020, high=.051, col=1., seed=0, skip=None, stakes=None, closed=False, r=.015):
    """A wall of withies seen from a step away: each strip carries two or three round rods cut out of the gaps between them (sheets.root.osiers), bulges over one stake and dives behind the next, so the stakes show as short pieces between the rods and the dark behind them.

    at(x, z, o): points of the wall, o metres towards the eye; x and z arrays. X: where the stakes stand, .18 to .3 m apart, in whatever `at` takes; an even number of spaces where closed (a ring).
    out(x): which way it looks, a row of vectors. skip(x, z): True where a door, window or hide leaves it open, x the middles of the spaces. stakes: (stock, colour) for the uprights, None where there are some already; r: their radius.
    high: how tall a strip is, and with it how thick its rods: .044 a withy of 11 mm, .051 one of 12, .064 one of 16; pitch: from one strip to the next, a little over half of that.
    Put something dark .03 m behind it. 4 triangles a stake and course: about 600 a square metre with its stakes, a quarter of what rods one by one cost."""
    from sheets.root import OSIERS; from . import strand
    X = np.asarray(X, float); n = len(X); g = np.random.default_rng([seed, n]); mid = (X[1:]+X[:-1])/2; x = np.empty(2*n-1); x[::2], x[1::2] = X, mid; O = np.asarray(out(x), float); up = np.array([0, 0, 1.]); j, z = 0, z0
    def runs(ok):
        e = np.flatnonzero(np.diff(np.r_[0, np.asarray(ok, int), 0])); return zip(e[::2], e[1::2])
    while z < z1:
        way = np.zeros(2*n-1); way[::2] = np.where((np.arange(n)+j) % 2, 1., -1.); zz = z+.010*np.sin(x*3+j*1.7)+.005*np.sin(x*9+j)
        if closed: zz[-1], way[-1] = zz[0], way[0]
        hi, b, turn, tone = high*.5*g.uniform(.90, 1.12), int(g.integers(OSIERS)), (1 if g.random() < .5 else -1), g.uniform(.66, 1.12)
        P = np.stack([np.asarray(at(x, zz+q*hi, deep*way+e), float) for q, e in ((-1, .007), (1, -.007))]); lie = np.gradient(P.mean(0), axis=0); lie = craft.unit(lie-(lie*O).sum(-1, keepdims=True)*O); turn_ = np.zeros(2*n-1); turn_[1::2] = (way[2::2]-way[:-2:2])*.42          # halfway between two stakes a rod runs in or out of the wall, and the light on it turns
        N = np.stack([craft.unit(O+q*.55*up-lie*turn_[:, None]) for q in (-1, 1)])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[1], axis=0), axis=1))]/(stock.metres*high/.05); s = s*(round(s[-1]) or 1)/s[-1] if closed and s[-1] > 1 else s
        U = np.stack(np.broadcast_arrays((s*turn+g.random())[None], (1-(b+np.array([.995, .005]))/OSIERS)[:, None]), -1); C = tone*(.86+.28*way-.08*(way < 0))[None, :, None]*np.ones((2, 2*n-1, 3))*col
        for a, e in runs(np.ones(n-1, bool) if skip is None else ~np.asarray(skip(mid, z))): q = slice(2*a, 2*e+1); strand.sheet(m, stock.mat, P[:, q], U[:, q], N[:, q], np.clip(C[:, q], 0, 1))
        z += pitch*g.uniform(.85, 1.13); j += 1
    if stakes:
        H = np.linspace(z0-high/2, z1+high/2, max(3, round((z1-z0)/.02)+1)); q = H[1:]/2+H[:-1]/2; w = np.diff(X).mean()
        for i, x0 in enumerate(X[:-1] if closed else X):          # cut off where an opening begins, to a finger's breadth
            for a, e in runs(np.ones(len(q), bool) if skip is None else [not (np.asarray(skip(np.array([x0-w*.5, x0+w*.5]), v)).all()) for v in q]):
                k = np.linspace(H[a], H[e], max(2, math.ceil((H[e]-H[a])/.42)+1)); strand.wand(m, np.asarray(at(x0+.03*w*np.sin(k*4+i*9), k, 0*k-.010), float), r, stakes[0], 'bark', 3, np.clip(np.asarray(stakes[1])*g.uniform(.8, 1.1), 0, 1))


def rushes(m, at, yaw, w, l, stock, cords, step=.032, col=1., cord_col=.8, seed=0, tie=.135):
    """A floor mat of rushes laid side by side and tied down by a cord every hand's breadth: no two of one length, so that both its sides are ragged, and the floor shows through where it has worn.
    w: along the rushes, l: across them; stock: a sheet of sheets.root.osiers; cords: a fibre stock. Lies from .002 to .03 m above `at`. 900 triangles for a mat of 1.5 by 1.1."""
    from sheets.root import OSIERS; from . import strand
    g = np.random.default_rng([abs(int(seed)), 131]); at = np.asarray(at, float); c, s = math.cos(yaw), math.sin(yaw); n, k = max(2, round(l/step)), max(3, round(w/.30)+1); high = step*2.; up = np.array([0, 0, 1.]); p = g.uniform(0, 6.3, 3)
    rise = lambda x, y: .0035*(1+np.sin(x*4.1+p[0])*np.sin(y*3.3+p[1])); to = lambda x, y, z: np.stack([at[0]+x*c-y*s, at[1]+x*s+y*c, at[2]+z], -1); askew = lambda x, y: y+.018*np.sin(x*2.3+p[2])+.010*x
    for i in range(n):
        for part in range(2):          # the long bunch, and over it a shorter one whose ends stand out past it
            e0, e1 = -w/2-g.uniform(-.05, .045), w/2+g.uniform(-.05, .045); x = np.linspace(e0, e1, k); y = -l/2+(i+.5+part*.5)*l/n
            if part and g.random() < .35: q = g.uniform(.25, .6)*w; x = np.linspace(e0, e0+q, 2) if g.random() < .5 else np.linspace(e1-q, e1, 2)
            b, tone = int(g.integers(OSIERS)), g.uniform(.66, 1.08); hi = high*(.5 if part == 0 else .36); P = np.stack([to(x, askew(x, y)+q*hi, .004+rise(x, y)+part*.005+.0025*q) for q in (-1, 1)]); N = np.broadcast_to(up, P.shape)
            u = (x-x[0])/(stock.metres*.66)+g.random(); U = np.stack(np.broadcast_arrays(u[None], (1-(b+np.array([.995, .005]))/OSIERS)[:, None]), -1); strand.sheet(m, stock.mat, P, U, N, np.clip(tone*np.ones((2, len(x), 3))*col, 0, 1))
    for x0 in np.linspace(-w/2+.05, w/2-.05, max(2, round((w-.1)/tie)+1)):
        y = np.linspace(-l/2-g.uniform(.02, .07), l/2+g.uniform(.02, .07), max(4, round(l/.14)+1)); x = x0+.011*np.sin(y*7+x0*9)+g.normal(0, .003, len(y)); strand.wand(m, to(x, askew(x, y), .0115+rise(x, y)), .0046, cords, 'bark', 3, np.clip(np.asarray(cord_col)*g.uniform(.75, 1.1), 0, 1))


def wattle(m, a, b, z0, z1, stock, wood, gap=.32, col=1., seed=0, ragged=.09, broken=0.):
    """Stakes with split withies passed before one and behind the next, each course the other way about, the top left ragged.
    broken: the share of withies snapped off part way. 470 triangles a square metre, 300 with a gap of .42."""
    a, b = np.array(a, float)[:2], np.array(b, float)[:2]
    L = np.hypot(*(b-a))
    u = (b-a)/L
    o = np.array([u[1], -u[0]])
    g = np.random.default_rng([seed, int(L*100)])
    at = lambda s, d, z: np.array([*(a+u*s+o*d), z])
    n = max(3, round(L/gap)+1)
    X = np.linspace(.04, L-.04, n)
    for x in X:
        craft.member(m, at(x, 0, z0-.06), at(x+g.uniform(-.02, .02), 0, z1+g.uniform(.03, .14)), .044, .044, wood, 'beam1', arris=0, seed=int(g.integers(999)), ends=(False, True))
    k, z = 0, z0
    while z < z1-.03:
        h = g.uniform(.062, .088)
        S = np.r_[-g.uniform(0, ragged), np.sort(np.r_[X, (X[1:]+X[:-1])/2]), L+g.uniform(0, ragged)]
        way = [0. if i % 2 == 0 else (1 if ((i-1)//2+k) % 2 else -1) for i in range(len(S))]
        way[0], way[-1] = -way[1]*.6, -way[-2]*.6
        lift = g.uniform(-.008, .008, len(S))
        t0, tone = g.uniform(0, .45), col*np.array((1, .95, .84))*g.uniform(.62, 1.04)
        va, vb = stock.v('bark', t0), stock.v('bark', t0+.5)
        whole = range(len(S)-1)
        if broken and g.random() < broken:
            i = int(g.integers(2, len(S)-2))
            whole = range(i) if g.random() < .5 else range(i, len(S)-1)
        for i in whole:
            p, q = ((S[j], way[j]*.034, z+lift[j]) for j in (i, i+1))
            c = [tone*(.72+.28*w) for w in (way[i], way[i+1])]
            for t, w in ((.011, 1), (-.011, -1)):
                craft._quad(m, stock.mat, [at(p[0], p[1]+t, p[2]), at(q[0], q[1]+t, q[2]), at(q[0], q[1], q[2]+h), at(p[0], p[1], p[2]+h)], [(S[i]/2, va), (S[i+1]/2, va), (S[i+1]/2, vb), (S[i]/2, vb)], [c[0]*.8, c[1]*.8, c[1], c[0]], [np.array([*(o*w), .25])]*4)
        z += h*.92
        k += 1


# ---------------------------------------------------------------- boards and moss
def boards(m, corner, along, across, length, width, z, stock, wide=.24, thick=.06, col=.9, seed=0, gap=.014, over=.07, under=True):
    """Split boards side by side, each `length` long: no two of one width, tone or end; the odd one new. For a floor, a deck, a stage, a table top. 10 triangles a board."""
    g = np.random.default_rng(seed)
    n = max(1, round(width/wide))
    c = g.uniform(.74, 1.26, n)
    c = np.r_[0, np.cumsum(c)]/c.sum()*width
    flat = lambda v: np.array([*np.asarray(v, float), 0.])[:3]
    u, v = flat(along), flat(across)
    P = np.array([*np.asarray(corner, float)[:2], z])
    k = stock.metres
    for i in range(n):
        wd = c[i+1]-c[i]-gap
        o = P+v*(c[i]+c[i+1])/2-[0, 0, thick/2]+[0, 0, g.uniform(-.008, .008)]
        a, b = o-u*g.uniform(0, over), o+u*(length+g.uniform(0, over))
        t = col*g.uniform(.70, 1.02) if g.random() > .08 else col*1.28
        row, u0 = f'board{int(g.integers(4))}', g.uniform(0, 1)
        if stock.hewn:
            from . import joinery
            joinery.plank(m, a+[0, 0, thick/2], b+[0, 0, thick/2], wd, thick, stock, col=np.minimum(t, 1.15*np.asarray(col)), seed=seed+i, hewn=stock.hewn, under=under)
            continue
        f, r, q = craft.frame(a, b)
        va, vb, e0, e1 = stock.v(row, .06), stock.v(row, .94), stock.v('edge', .1), stock.v('edge', .9)
        W, H, L = r*wd/2, q*thick/2, np.linalg.norm(b-a)/k
        craft._quad(m, stock.mat, [a-W+H, b-W+H, b+W+H, a+W+H], [(u0, va), (u0+L, va), (u0+L, vb), (u0, vb)], t, [q]*4)
        for s in (-1, 1):
            craft._quad(m, stock.mat, [a+W*s-H, b+W*s-H, b+W*s+H, a+W*s+H], [(u0, e0), (u0+L, e0), (u0+L, e1), (u0, e1)], t*.6, [r*s]*4)
        for p, s in ((a, -1), (b, 1)):
            craft._quad(m, stock.mat, [p-W-H, p+W-H, p+W+H, p-W+H], [(u0, stock.v('end', .3)), (u0+wd/k, stock.v('end', .3)), (u0+wd/k, stock.v('end', .7)), (u0, stock.v('end', .7))], t*.95, [f*s]*4)
        if under:
            craft._quad(m, stock.mat, [a-W-H, b-W-H, b+W-H, a+W-H], [(u0, va), (u0+L, va), (u0+L, vb), (u0, vb)], t*.42, [-q]*4)


def boards_over(m, g, u, z, stock, w=.24, thick=.05, col=.92, over=(.0, .07), gap=.013, seed=0, under=True, new=.08, close=0., rise=.005):
    """The boards of `boards` over any shapely outline: split boards laid along u over any outline g (metres, flat), top at z: no two of one width, tone or length, the odd one new, cut to the outline where it is not square to them.
    close: joinery.plank's: .5 with gap=.016 for an old floor near the eye. Its seams stay open and dark: laid tight (1, .006) it read as one sheet. rise: how unevenly the boards lie."""
    import shapely
    from shapely.geometry import box
    r = np.random.default_rng(seed); u = craft.unit(np.r_[u, 0.][:2]); v = np.array([-u[1], u[0]]); R = np.stack([u, v]); q = shapely.transform(g, lambda P: P @ R.T); x0, y0, x1, y1 = q.bounds; n = max(1, round((y1-y0)/w)); c = r.uniform(.78, 1.24, n); c = y0+np.r_[0, np.cumsum(c)]/c.sum()*(y1-y0)
    for i in range(n):
        for p in shapely.get_parts(q & box(x0-1, c[i]+gap/2, x1+1, c[i+1]-gap/2)):
            if p.geom_type != 'Polygon' or p.area < .004: continue
            a, _, b, _ = p.bounds; square = p.area > .995*(b-a)*(p.bounds[3]-p.bounds[1]); lo, hi = p.bounds[1], p.bounds[3]
            P = np.asarray([(a-r.uniform(*over), lo), (b+r.uniform(*over), lo), (b, hi), (a, hi)]) if square else np.array(shapely.orient_polygons(p).exterior.coords)[:-1]
            if square: P[2, 0], P[3, 0] = P[1, 0]+r.uniform(-.004, .004), P[0, 0]+r.uniform(-.004, .004)
            if stock.hewn and square and hi-lo > .04 and b-a > .3:
                from . import joinery
                e = [np.r_[np.array([x, (lo+hi)/2]) @ R, z+r.uniform(-rise, rise)] for x in (P[0, 0], P[1, 0])]
                joinery.plank(m, *e, hi-lo, thick, stock, col=np.asarray(col)*(r.uniform(.72, 1.03) if r.random() > new else 1.18), seed=seed+i, hewn=stock.hewn, under=under, close=close, bevel=1. if close else None)
                continue
            h = z+r.uniform(-.006, .006); tilt = r.uniform(-.004, .004, 2); H = h+tilt[0]*(P[:, 0]-a)/max(b-a, 1e-6)+tilt[1]*(P[:, 1]-lo)/(hi-lo); T = np.column_stack((P @ R, H)); B = T-[0, 0, thick]; k = col*(r.uniform(.72, 1.03) if r.random() > new else 1.26); row = f'board{int(r.integers(4))}'; u0 = r.random(); k0 = r.uniform(0, max(.001, .94-min(.94, (hi-lo)/stock.tall(row)))); s = min(.94, (hi-lo)/stock.tall(row)); uv = np.column_stack((u0+P[:, 0]/stock.metres, stock.v(row, .03+k0+s*(P[:, 1]-lo)/(hi-lo))))
            m.poly(stock.mat, T, uv, k)
            if under: m.poly(stock.mat, B[::-1], uv[::-1], .45*k)
            for j in range(len(P)):
                o = (j+1) % len(P); d = P[o]-P[j]; L = math.hypot(*d)
                if L < 1e-4: continue
                cut = abs(d[0]) < .5*L; e = [float(stock.v('end' if cut else 'edge', y)) for y in ((.35, .62) if cut else (.1, .5))]; m.quad(stock.mat, B[j], B[o], T[o], T[j], [(u0+P[j, 0]/2, e[0]), (u0+P[j, 0]/2+L/stock.metres, e[0]), (u0+P[j, 0]/2+L/stock.metres, e[1]), (u0+P[j, 0]/2, e[1])], (.95 if cut else .62)*k)


def moss(m, points, mat, seed=0, long=(.35, 1.1), wide=(.30, .55), col=1.):
    """Grey moss hanging from points (a branch, an eave, a rope): locks of unlike length in drifts, two crossed cards each, from sheets/moss.py. 4 triangles a lock."""
    g = np.random.default_rng(seed)
    for p in points:
        p, turn = np.asarray(p, float), g.uniform(0, math.pi)
        L, W, cell = g.uniform(*long), g.uniform(*wide), int(g.integers(8))
        u, v = cell % 4*.25+.004, 1-cell//4*.5
        c = [np.full(3, col*k*g.uniform(.9, 1.1)) for k in (.62, .62, 1, 1)]
        for q in (turn, turn+math.pi/2):
            d = np.array([math.cos(q), math.sin(q), 0])*W/2
            sway = np.array([*g.uniform(-.05, .05, 2), 0])*L
            n = [-d[1], d[0], 0]
            craft._quad(m, mat, [p-d, p+d, p+d+sway-[0, 0, L], p-d+sway-[0, 0, L]], [(u, v-.004), (u+.242, v-.004), (u+.242, v-.488), (u, v-.488)], c, [n]*4)


def run(P):
    """How far along its first axis each line of a grid lies, in metres."""
    P = np.asarray(P, float)
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1))]


def woven(m, P, stock, row="cane", col=1., fine=1.8, thick=.012, bands=None, hem=True, under=.62, out=(0, 0, 1), tone=None, deep=1.):
    """A soft cloth with two faces draped over a bent grid P[i, j], in the weave of the sheet's `cane` or two-coloured `mat` row laid `fine` times smaller, its hollows darkened: a blanket, a curtain, a throw, a floor mat. bands: a colour for each cell along i. under: the tone of its other face, None for a cloth whose back nobody sees. hem: a rolled edge round it, or the sides that have one ('lrtb': j=0, j=last, i=0, i=last).
    deep: how much its hollows are darkened. out: the way its face looks at the middle of the grid."""
    P = np.asarray(P, float)
    n, k = P.shape[:2]
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]
    if N[n//2, k//2] @ np.asarray(out, float) < 0:
        N = -N
    wide = np.linalg.norm(np.diff(P, axis=1), axis=-1).mean()
    tall = stock.tall(row)*.94/fine
    c = max(1, int(round(tall/max(wide, 1e-6))))
    w = np.arange(k)/c
    v = np.asarray(stock.v(row, .03+.94*(1-np.abs(w % 2-1))*min(1., c*wide/tall)), float)
    u = run(P)*fine/stock.metres
    Q = np.pad(P, ((1, 1), (1, 1), (0, 0)), mode="reflect", reflect_type="odd")
    lap = (Q[2:, 1:-1]+Q[:-2, 1:-1]+Q[1:-1, 2:]+Q[1:-1, :-2])/4-P
    hollow = (lap*N).sum(-1)/max(wide, 1e-6)
    C = np.clip(1-deep*np.clip(2.6*hollow, -.12, .55), .3, 1.12)[..., None]*np.asarray(1. if tone is None else tone, float)*np.asarray(col, float)*np.ones((n, k, 3))
    I = np.arange(n)
    if bands is not None:
        bands = [tuple(map(float, b)) for b in bands]
        I, T = [0], [bands[0]]
        for i in range(1, n):
            I.append(i)
            T.append(bands[i-1])
            if i < n-1 and bands[i] != bands[i-1]:
                I.append(i)
                T.append(bands[i])
        I = np.array(I)
        C = C[I]*np.array(T)[:, None]
    UV = np.stack(np.broadcast_arrays(u[I][:, None], v[None]), -1)
    for s in (1, -1) if under is not None else (1,):
        G = P[I]+N[I]*s*thick/2
        m.grid(stock.mat, G, UV, np.clip(C*(1 if s > 0 else under), 0, 1), True, flip=bool(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))[n//2, k//2] @ N[n//2, k//2]*s < 0))
    if hem:
        sides = dict(l=P[:, 0], r=P[:, -1], t=P[0], b=P[-1])
        for q in "lrtb" if hem is True else hem:
            c_ = np.asarray(col, float)*(np.mean(bands, 0) if bands is not None else 1.)
            craft.rope(m, list(sides[q]), thick*.62, stock, "braid", sides=3, tail=False, col=np.clip(c_*.9, 0, 1))
    return N


# ---------------------------------------------------------------- bent-pole houses: bundled reed, one skin on any curve, shell scales
def bundle(m, path, r, stock, tie=.6, sides=7, col=1., seed=0, pinch=.84, brush=(False, False), row='thatch', taper=1., rope=.014, over=None, turns=2):
    """Reed bound into a pole along any path: an arch, a raft's edge, a rail, a mast. It swells between its ties and is drawn in under each.
    r: one radius or one a point. brush: loose ends spread at the start, at the end. taper: what is left of r at the end. over: only this arc of its
    round is made, (from, to) in turns with 0 up, for what lies half in something. turns: how often its rope goes round at each tie: five read as a lashing near the eye. About 14 triangles a tie and side, and 32 a tie for its rope."""
    P = np.asarray(path, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    g = np.random.default_rng(seed+31)
    N = max(1, round(L[-1]/tie))*2
    s, bound = np.linspace(0, L[-1], N+1), True
    if N < len(P)-1:                                        # fewer ties than the path has points: it keeps its own bends, or a ring would become a bar
        s, bound, N = L, False, len(P)-1
    C = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
    R = np.interp(s, L, np.broadcast_to(np.asarray(r, float), len(P)))*np.linspace(1, taper, N+1)
    R = R*np.array([pinch if i % 2 and bound else 1.+g.uniform(-.03, .05) for i in range(N+1)])
    way = np.array([unit(C[min(i+1, N)]-C[max(i-1, 0)]) for i in range(N+1)])
    up = np.array([0, 0, 1.]) if abs(way[0][2]) < .9 else np.array([1., 0, 0])
    A = np.linspace(0, math.tau, sides+1) if over is None else np.linspace(over[0], over[1], sides+1)*math.tau
    va, vb = stock.v(row, .03), stock.v(row, .97)
    V = np.array([va+(vb-va)*(1-abs(2*(j % 6)/6-1)) for j in range(sides+1)]) if over is None else np.linspace(va, vb, sides+1)
    X, F = [], []
    for c, w, q in zip(C, way, R):
        up = unit(up-w*(up @ w))
        x = np.cross(w, up)
        F.append((x, up))
        X.append(c+(up[None]*np.cos(A)[:, None]+x[None]*np.sin(A)[:, None])*q)
    tone = np.asarray(col, float)*np.ones(3)
    C3 = np.array([[tone*(.62 if i % 2 and bound else 1.)*(.80+.24*math.cos(a)) for a in A] for i in range(N+1)])
    u0 = g.random()
    X = np.array(X)
    flip = np.cross(X[1, 0]-X[0, 0], X[0, 1]-X[0, 0]) @ (X[0, 0]-C[0]) > 0
    m.grid(stock.mat, X, np.stack(np.broadcast_arrays((u0+s/stock.metres)[:, None], V[None]), -1), C3, True, flip=bool(flip))
    if rope and over is None:
        for i in range(1, N, 2) if bound else ():
            craft.bind(m, C[i], way[i], R[i]*.96, turns, stock, rope, sides=sides if sides > 8 else min(sides, 6), col=.9)          # a round body takes a round lashing
    for k, sg, on in ((0, -1, brush[0]), (N, 1, brush[1])):
        ring = X[k][:sides]
        tip = C[k]+way[k]*sg*R[k]*.4
        for j in range(sides if over is None else 0):
            q, uv = [tip, ring[j], ring[(j+1) % sides]], [(0, (va+vb)/2), (.05, va), (.05, vb)]
            ok = np.cross(q[1]-q[0], q[2]-q[0]) @ (way[k]*sg) > 0
            m.tris(stock.mat, q if ok else q[::-1], uv if ok else uv[::-1], .5*tone)
            if on:
                n = unit(ring[j]-C[k])
                fringe(m, ring[j], ring[(j+1) % sides], unit(way[k]*sg+n*.22), .30+R[k], n, stock, .86*tone, g)
    return C, R


def skin(m, surface, stock, row, out, wide=.8, high=None, col=1., along='u', seed=0, both=False, off=0., metres=None):
    """One skin of a row of the sheet on any curved face: hide over ribs, woven mat, the reed lining seen from inside.

    surface(u, t), out: as in `thatch`; the face looks along out. along: the way the strands run, 'u' or 't'. col: a number, a colour or a function
    of (u, t). wide: metres to a facet along u. high: metres to a facet up t, or the row's own width where the strands run along u, so that the
    picture turns back at a row of points. both: the other side too. About 2/(wide*high) triangles a square metre."""
    S = lambda u, t: np.asarray(surface(float(np.clip(u, 0, 1)), float(np.clip(t, 0, 1))), float)
    way = (lambda u, t: np.asarray(out(u, t), float)) if callable(out) else (lambda u, t: np.asarray(out, float))
    tint = col if callable(col) else (lambda u, t: col)
    T = np.linspace(0, 1, 41)
    U = np.linspace(0, 1, 25)
    up = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.mean([[S(u, t) for t in T] for u in (.2, .5, .8)], 0), axis=0), axis=1))]
    ac = np.r_[0, np.cumsum(np.max([np.linalg.norm(np.diff([S(u, t) for u in U], axis=0), axis=1) for t in (.02, .35, .7)], 0))]
    tall = stock.tall(row) if metres is None else metres
    nt = max(1, round(up[-1]/(tall if along == 'u' else high or 1.)))
    if along == 'u' and high:
        nt *= max(1, round(tall/high))
    nu = max(1, round(ac[-1]/(tall if along == 't' else wide)))
    if along == 't' and wide < tall:
        nu *= max(1, round(tall/wide))
    ts, us = np.interp(np.linspace(0, up[-1], nt+1), up, T), np.interp(np.linspace(0, ac[-1], nu+1), ac, U)
    g = np.random.default_rng(seed+77)
    va, vb, f = stock.v(row, .03), stock.v(row, .97), g.random()
    N = np.array([[unit(way(u, t)) for u in us] for t in ts])
    P = np.array([[S(u, t) for u in us] for t in ts])+N*off
    if along == 'u':
        k = max(1, round(tall/(up[-1]/nt)))
        w = [abs((i/k+1) % 2-1) for i in range(nt+1)]
        UV = np.array([[(f+a/stock.metres, va+(vb-va)*q) for a in np.interp(us, U, ac)] for q in w])
    else:
        k = max(1, round(tall/(ac[-1]/nu)))
        w = [abs((i/k+1) % 2-1) for i in range(nu+1)]
        UV = np.array([[(f+b/stock.metres, va+(vb-va)*q) for q in w] for b in np.interp(ts, T, up)])
    C = np.array([[np.asarray(tint(u, t), float)*np.ones(3)*(1+.06*math.sin(9*u+seed)*math.sin(7*t+1)) for u in us] for t in ts])
    n = np.cross(P[0, min(1, nu)]-P[0, 0], P[min(1, nt), 0]-P[0, 0]) if nt else np.zeros(3)
    if np.linalg.norm(n) < 1e-9:
        n = np.cross(P[nt//2, 1]-P[nt//2, 0], P[nt//2+(nt > 1), 0]-P[nt//2-(nt//2 > 0), 0])
    i, j = nt//2, nu//2
    d = np.cross(P[i, min(j+1, nu)]-P[i, max(j-1, 0)], P[min(i+1, nt), j]-P[max(i-1, 0), j]) @ N[i, j]
    m.grid(stock.mat, P, UV, C, True, flip=bool(d < 0))
    if both:
        m.grid(stock.mat, P-N*.012, UV, C*.62, True, flip=bool(d < 0), back=True)


def _valve(m, mat, a, x, y, o, k, h, hinge, q0, cells, va, vb, tone):
    """One shell of `scales` near the eye: a fan of ten whose belly stands out and whose rim is scalloped."""
    A = np.linspace(-1, 1, 11); rim = np.stack([.52*np.sin(A*1.46)/math.sin(1.46), .44-.47*np.cos(A*1.46)/1.-.02*(np.arange(11) % 2)+.0*A], 1); rim[:, 1] = np.clip(rim[:, 1], -.06, .42); uv = lambda q, r: ((q0+.5+q*.92)/cells, va+(vb-va)*(1-(r+.05)/.90))
    P, U, C = [], [], []
    for t, lift, sh in ((1., 1., .62), (.94, 1.15, 1.), (.62, 1.9, 1.06), (.26, 1.35, .92), (.0, .0, .60)):          # rim, its thickness, the belly, the shoulder, the hinge
        w = rim*[t, 1]; w = np.stack([rim[:, 0]*(t if t > .2 else .13/.52), rim[:, 1]*t+.80*(1-t)], 1); b = h*lift*(1-.30*np.abs(A)**2)+.05*k*(lift-1)*2*(1-A*A); P.append([a+x*p*k+y*r*k+o*(e if t else .012) for (p, r), e in zip(w, b)]); U.append([uv(p, r) for p, r in w]); C.append(np.ones(11)*sh*(1-.16*np.abs(A)**3))
    P, C = np.array(P), np.array(C)[..., None]*tone; f = bool(np.cross(P[2, 5]-P[2, 4], P[3, 4]-P[2, 4]) @ o < 0); m.grid(mat, P, np.array(U), C, True, flip=f)


def scales(m, surface, stock, row='shell', size=.40, cells=5, col=1., seed=0, out=(0, 0, 1), lift=.05, under=None, fine=False):
    """Shells laid as scales, lapping, on any curved face: each a fan of six, bellied, its rim off the one below. surface and out as in `thatch`.
    row: a row of the sheet holding `cells` shells side by side, hinge up. under: the tone of the bed they lie in, or None. About 90 triangles a
    square metre at .4: for a small dome or a door, or give a larger size to what is far. fine: seen from a stride away, its rim round and its belly domed, for three times as many."""
    S = lambda u, t: np.asarray(surface(float(np.clip(u, 0, 1)), float(np.clip(t, 0, 1))), float)
    way = (lambda u, t: np.asarray(out(u, t), float)) if callable(out) else (lambda u, t: np.asarray(out, float))
    g, T, U = np.random.default_rng(seed+13), np.linspace(0, 1, 61), np.linspace(0, 1, 49)
    up = np.r_[0, np.cumsum(np.linalg.norm(np.diff([S(.5, t) for t in T], axis=0), axis=1))]
    K = max(2, round(up[-1]/(size*.62)))
    va, vb = stock.v(row, .02), stock.v(row, .98)
    for c in range(K):
        s0 = up[-1]*c/K
        t0 = float(np.interp(s0, up, T))
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff([S(u, t0) for u in U], axis=0), axis=1))]
        n = int(run[-1]/(size*.88))
        if n < 2:
            continue
        for i in range(n):
            s = (i+(.5 if c % 2 else 0.)+g.uniform(-.08, .08))*run[-1]/n
            u = float(np.interp(s % run[-1], run, U))
            k = size*g.uniform(.88, 1.14)
            a, o = S(u, t0), unit(way(u, t0))
            top = S(u, float(np.interp(min(up[-1], s0+k*.9), up, T)))
            y = unit(top-a)
            x = unit(np.cross(y, o))
            o = unit(np.cross(x, y))
            turn = g.uniform(-.10, .10)
            x, y = x*math.cos(turn)+y*math.sin(turn), y*math.cos(turn)-x*math.sin(turn)
            h = lift*g.uniform(.8, 1.5)
            hinge = a+y*k*.80+o*.012
            rim = [(-.50, .42), (-.44, .16), (-.22, .02), (0., -.03), (.22, .02), (.44, .16), (.50, .42)]
            mid = a+y*k*.30+o*(h+.045*k/.4)
            if fine:
                _valve(m, stock.mat, a, x, y, o, k, h, hinge, int(g.integers(cells)), cells, va, vb, np.asarray(col, float)*np.ones(3)*g.uniform(.66, 1.08)*np.array([1, g.uniform(.94, 1.02), g.uniform(.86, 1.04)])); continue
            R = [a+x*q*k+y*r*k+o*h*(1.-.35*abs(q)) for q, r in rim]
            q0 = int(g.integers(cells))
            uv = lambda q, r: ((q0+.5+q*.94)/cells, va+(vb-va)*(1-(r+.05)/.90))
            tone = np.asarray(col, float)*np.ones(3)*g.uniform(.74, 1.06)
            E = [hinge-x*.13*k, *R, hinge+x*.13*k]
            W = [uv(-.13, .80), *[uv(*p) for p in rim], uv(.13, .80)]
            for j in range(len(E)):
                p, q, w1, w2 = E[j], E[(j+1) % len(E)], W[j], W[(j+1) % len(E)]
                tri, w, sh = [mid, p, q], [uv(0, .30), w1, w2], [1., .72 if j in (0, 8) else .92, .72 if j in (7, 8) else .92]
                if np.cross(p-mid, q-mid) @ o < 0:
                    tri, w, sh = [mid, q, p], [w[0], w[2], w[1]], [sh[0], sh[2], sh[1]]
                nn = [unit(o+(v-mid)*1.1) for v in tri]
                m.tris(stock.mat, tri, w, np.array(sh)[:, None]*tone, nn)
    if under is not None:
        skin(m, surface, stock, row, out, wide=.9, high=.6, col=under, off=-.01)


def withy(m, a, b, z0, z1, stock, col=1., seed=0, close=False, both=True, foot=None, wet=None, true=False):
    """Withies woven round stakes from a to b, on the sheet that is laid stem by stem: it bellies between its uprights, and is dark at the foot where the wet comes up.
    wet=(z, h): it stands in water whose top is z, and is black and green to h above it.
    close: seen from a stride away, so it is cut finer. foot: over what height it darkens. true: both its faces are cut along the same lines. Without it they cross in the middle of a bent
    piece, and the far one shows through as a small black square."""
    high = z1-z0
    a, b = np.asarray(a, float)[:2], np.asarray(b, float)[:2]
    L = np.hypot(*(b-a))
    u = (b-a)/L
    o = np.array([u[1], -u[0]])
    g = np.random.default_rng([abs(int(seed)), int(L*100), int(high*100)])
    nx, nz = max(1, round(L/(.31 if close else .8))), max(1, round(high/(.33 if close else .99)))
    row = stock.tall('withy')
    Zs = np.unique(np.r_[np.linspace(0, high, nz+1), np.arange(row, high-.02, row), [z for z in ((wet[0]-z0, wet[0]+wet[1]*.5-z0, wet[0]+wet[1]-z0) if wet else ()) if .05 < z < high-.05]])
    Zs = Zs[np.r_[True, np.diff(Zs) > 1e-4]]
    S = np.linspace(0, 1, nx+1)
    off = g.uniform(-1, 1, (len(Zs), nx+1))*(.013 if close else .010)
    off[:, [0, -1]] *= .3
    u0 = .125*int(g.integers(16))
    foot = foot or .45
    for lo in np.arange(0, high-.021, row):          # one width of the sheet over the next
        k = [i for i, z in enumerate(Zs) if lo-1e-6 <= z <= lo+row+.0211]          # the last course is drawn out over what is less than a withy
        if len(k) < 2:
            continue
        shift = .0 if high > row else g.uniform(0, max(1e-3, 1-high/row-.02))
        P = np.array([[[*(a+u*L*s+o*off[i, j]), z0+Zs[i]] for j, s in enumerate(S)] for i in k])
        uv = np.array([[((L*s)/stock.metres+u0+.125*round(lo*9), float(stock.v('withy', 1-min(1, shift+(Zs[i]-lo)/row)))) for s in S] for i in k])
        c = np.asarray(col, float)*np.ones(3)*(1-.34*np.clip(1-(Zs[k]+(0 if z0 < .3 else 9))/foot, 0, 1))[:, None, None]*(1+.10*g.uniform(-1, 1, (len(k), nx+1)))[..., None]
        if wet:
            q = np.clip(1-(Zs[k]+z0-wet[0])/wet[1], 0, 1)[:, None, None]
            c = c*(1-q)+c*q*np.array([.30, .40, .24])
        for d in (1, -1) if both else (1,):
            m.grid(stock.mat, P+np.array([*o, 0])*.004*d, uv, c, True, flip=d < 0 and not true, back=d < 0 and true)


def mire(m, at, w, d, stock, yaw=0., seed=0, high=.016, col=1., n=9, clods=0., clear=()):
    """Mud trodden over a floor (sheets/mire.py): a low crust w by d that sinks into the boards at its edge and has none of its own. 160 triangles. Lay two or three over each other, turned, and never one
    alone in the middle of a floor: it comes from a door, a hatch or a bank.
    clods: for a floor seen from standing height, how high the lumps stand that feet push up, .012 to .02; take n=20 with it, 800 triangles.
    clear: boxes (x0, y0, x1, y1) in `at`'s own space that it stops short of: a hatch, a well, a threshold."""
    g = np.random.default_rng([abs(int(seed)), 109]); at = np.asarray(at, float); t = np.linspace(-1, 1, n+1); X, Y = np.meshgrid(t, t); far = np.clip(np.hypot(X, Y), 0, 1); p = g.uniform(0, 6.3, 3); H = .004+high*(1-far**2)*(.7+.3*np.sin(3*X+p[0])*np.cos(4*Y+p[1])); c, s = math.cos(yaw), math.sin(yaw); x, y = X*w/2, Y*d/2
    if clods:          # ridges squeezed up between one tread and the next, sunk again at the rim
        q = g.uniform(-.75, .75, (26, 2))*(w/2, d/2); near = np.sort(np.hypot(x[..., None]-q[:, 0], (y[..., None]-q[:, 1])*1.25), axis=-1); ridge = np.exp(-((near[..., 1]-near[..., 0])/.055)**2); lump = (ridge*g.uniform(.6, 1.2, X.shape)+.30*g.uniform(-1, 1, X.shape)).clip(-.25, 1.3); H = H+clods*np.clip(1-far**3, 0, 1)*lump
    for x0, y0, x1, y1 in clear:          # it lies on the side of the hole that its middle is on, and what would reach over or past the edge is drawn back to it
        wx, wy = at[0]+x*c-y*s, at[1]+x*s+y*c; past = (x0-at[0], at[0]-x1, y0-at[1], at[1]-y1); k_ = int(np.argmax(past)); e_ = 1.5*max(w, d)/n
        if k_ < 2: on = (wy > y0-e_) & (wy < y1+e_); wx = np.where(on, np.minimum(wx, x0) if k_ == 0 else np.maximum(wx, x1), wx)
        else: on = (wx > x0-e_) & (wx < x1+e_); wy = np.where(on, np.minimum(wy, y0) if k_ == 2 else np.maximum(wy, y1), wy)
        x, y = (wx-at[0])*c+(wy-at[1])*s, -(wx-at[0])*s+(wy-at[1])*c
    P = np.stack([at[0]+x*c-y*s, at[1]+x*s+y*c, at[2]+H], -1); U, V = (X*g.choice([-1, 1])+1)/2, (Y*g.choice([-1, 1])+1)/2; row = next(iter(stock.rows)); m.grid(stock.mat, P, np.stack([.004+.992*U, np.asarray(stock.v(row, .004+.992*V))], -1), np.asarray(col, float)*((.78+.34*lump)[..., None] if clods else 1.)*np.ones((n+1, n+1, 3)), True)
    if clear:          # at a corner of the hole a few slivers fold under: out
        q = m.parts[stock.mat][-1]; up = np.cross(q[0][:, 1]-q[0][:, 0], q[0][:, 2]-q[0][:, 0])[:, 2] > 0; m.parts[stock.mat][-1] = tuple(a[up] for a in q)

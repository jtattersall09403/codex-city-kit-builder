"""Cloth as it lies: sacks, bedding, curtains, what hangs over a rail, hides. One sheet for all of it (sheets/weave.py), dyed by vertex colour.

    S = weave.stock('CbCloth')
    drape.sack(m, (x, y, z), S, h=.68, r=.24, tie=FIBRE)                 # full and tied; slump .3 makes it sit, full .5 half empties it
    drape.laid(m, (x, y, z), yaw, S, tie=FIBRE)                          # the same lying down; drape.stack(m, at, yaw, S, rows=3) for a pile
    drape.bed(m, (x, y, z), 2.0, .95, S, col=RED, yaw=a)                 # tick, sheet, pillow and a blanket somebody has slept under, z the top of the boards
    drape.blanket(m, top, 2.0, .9, S, col=RED, part=.7)                  # the blanket alone, over the game's own pallet
    drape.curtain(m, a, b, 1.9, S, col=BLUE)                             # on rings or a rod, in folds that open downward
    drape.over(m, a, b, .8, S, col=DYE)                                  # thrown over a rail, a line, a bench's back: two uneven sides
    drape.hide(m, face, S_BEAST, 'scraped')                              # a skin with its neck and legs, its edge curling, over any face
    drape.fur(m, drape.lying(top, yaw, .95), F, size=(1.1, 1.2))         # a long-haired pelt (sheets/pelt.py) thrown over a bed; drape.lying is the face of any bed or bench
    drape.throw(m, drape.lying(top, yaw, .9), S, (1.2, 1.3), col=DYE, turn=.6)     # a cloth cast over a bed or a bench, askew, a corner hanging
    drape.fur(m, drape.resting(drape.lying(top, yaw, .9), cushions), F)  # laid on what is really there: a Mesh of cushions, sacks, a heap
    drape.seam(m, line, out, FIBRE)                                      # two skins sewn edge to edge: a puckered lip and a stitch over it every finger
    drape.cushion(m, at, .5, .38, .16, S)

Cloth in kit after kit was a slab: one thickness, a ruled edge, no fold. Cloth falls. Its folds start where it is held and open as they go down, it gathers at a tie, sinks where weight lay,
and its edge is never in one plane. The hollow of each fold is darkened from the shape itself (`_crease`). Metres."""
import math

import numpy as np

from . import craft

unit, Z, TAU = craft.unit, np.array([0, 0, 1.]), math.tau


def _rgb(c): return np.broadcast_to(np.asarray(c, float), 3)


def _turns(down, tall):
    """Where each row of a cloth lies in its row of the sheet, 0 to 1: as long as the cloth, turning back on a row of the grid and never between two, where it would smear."""
    t = np.asarray(down, float)/tall; k = max(1, round(t[-1]-.15)) if t[-1] > 1.35 else 1; n = len(t)
    if t[-1] <= 1: return t
    at = sorted({0, n-1, *(int(np.argmin(np.abs(t-t[-1]*i/k))) for i in range(1, k))}); return np.interp(t, t[at], np.arange(len(at)) % 2)


def _crease(P, wrap=False, deep=5.):
    """How dark each corner of a grid is, from how far it lies under its neighbours, and its way out (not turned)."""
    Q = np.pad(P, ((1, 1), (0, 0), (0, 0)), mode='edge'); Q = np.concatenate([Q[:, -2:-1], Q, Q[:, 1:2]], 1) if wrap else np.pad(Q, ((0, 0), (1, 1), (0, 0)), mode='reflect', reflect_type='odd'); du, dv = Q[1:-1, 2:]-Q[1:-1, :-2], Q[2:, 1:-1]-Q[:-2, 1:-1]; N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12); step = np.linalg.norm(du, axis=-1)/2
    lap = ((Q[1:-1, 2:]+Q[1:-1, :-2])/2-P); return np.einsum('ijk,ijk->ij', lap, N)/np.maximum(step, 1e-5), N


def _lay(m, P, S, row, col, out, wrap=False, two=False, deep=1., shade=None, thick=0., v=None, fine=1.):
    """A grid of cloth, its yarn at its own size, its hollows dark. out: a way its faces look at their middle, or a point inside it with wrap."""
    P = np.asarray(P, float); n, k = P.shape[:2]; h, N = _crease(P, wrap); c = P.reshape(-1, 3).mean(0); i, j = n//2, k//3; sg = 1 if N[i, j] @ ((P[i, j]-c) if out is None else np.asarray(out, float)) > 0 else -1; dark = np.clip(1-deep*np.clip(2.1*h*sg, -.16, .62), .30, 1.18); dark = dark if shade is None else dark*shade
    run = np.r_[0, np.linalg.norm(np.diff(P, axis=1), axis=-1).mean(0).cumsum()]/S.metres*fine; tall = S.tall(row)*.94/fine; down = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1).cumsum()]; L = down[-1]; 
    if wrap: run = run*max(1, round(run[-1]*1))/run[-1] if run[-1] > .7 else run
    w = _turns(down, tall) if v is None else v[0]+(v[1]-v[0])*down/L; u0 = float(np.random.default_rng([int(abs(x)*97) % 65521 for x in P[0, 0]]).random()); UV = np.stack(np.broadcast_arrays(u0+run[None], np.asarray(S.v(row, .03+.94*w))[:, None]), -1); C = dark[..., None]*_rgb(col)
    flip = (np.cross(P[i, j+1]-P[i, j], P[i+1 if i+1 < n else i, j]-P[i, j]) @ N[i, j])*sg < 0
    m.grid(S.mat, P, UV, np.clip(C, 0, 1.15), True, back=bool(flip))
    if two: m.grid(S.mat, P-N*sg*max(thick, .004), UV, np.clip(C*.60, 0, 1), True, back=not flip)
    return N*sg, UV, C


def _fray(m, edge, down, S, col, g, long=.07, row='torn', out=None):
    """The loose ends of a torn or fringed edge along a line of points."""
    E = np.asarray(edge, float); s = np.r_[0, np.linalg.norm(np.diff(E, axis=0), axis=1).cumsum()]/S.metres+g.random(); d = np.broadcast_to(np.asarray(down, float), E.shape); o = np.broadcast_to(np.asarray(out if out is not None else (0, 0, 0), float), E.shape); k = long/.85
    P = np.stack([E-d*.15*k, E+d*.40*k+o*.006, E+d*.85*k+o*g.normal(0, .012, (len(E), 1))]); v = np.asarray(S.v(row, np.array([.06, .5, .97]))); UV = np.stack(np.broadcast_arrays(s[None], v[:, None]), -1); m.grid(S.mat, P, UV, _rgb(col)*np.array([.95, 1., .92])[:, None, None]*np.ones((3, len(E), 1)), True)


def _ring(A, g, k, amp, phase=None):
    """Folds round a ring: k of them, uneven."""
    p = g.uniform(0, TAU) if phase is None else phase; return amp*(.72*np.abs(np.sin(k*A/2+p))**.8+.28*np.cos(3*A+p*2)-.45)


def sack(m, at, S, h=.66, r=.23, col=1., tie=None, full=.9, slump=.15, lean=(0., 0.), yaw=0., seed=0, open_=False, row='sacking', n=22):
    """A standing sack. It bulges over what it stands on, has an ear at each lower corner, its folds run from the neck down and die on its belly, and its mouth fans out over the tie.
    open_: the mouth is rolled down instead and the sack stands open to (the height it gives back), for a heap of goods. 560 triangles."""
    g = np.random.default_rng([abs(int(seed)), 53]); A = np.linspace(0, TAU, n+1); ca, sa = np.cos(A), np.sin(A); sq = 1/(np.abs(ca)**3.2+np.abs(sa)**3.2)**(1/3.2); w = full
    prof = [(.0, .80, .9, 0), (.035, 1.02, .8, .1), (.13, 1.11, .5, .2), (.28, 1.12-.05*(1-w), .3, .35), (.44, 1.04-.16*(1-w), .2, .55), (.58, .90-.20*(1-w), .1, .8), (.69, .66, 0, 1.1), (.765, .36, 0, 1.25), (.80, .20, 0, .9)]; top = [(.835, .28, 0, 1.5), (.895, .43, 0, 2.1), (.95, .47, 0, 2.3)]
    if open_: prof = [*prof[:5], (.62, 1.0, .2, .3), (.74, 1.01, .2, .15), (.79, 1.12, .2, .2), (.84, 1.13, .2, .2), (.875, 1.02, .2, .1), (.83, .93, .2, 0), (.70, .90, .2, 0)]; top = []
    p0 = g.uniform(0, TAU); big = 1+.07*np.cos(A-g.uniform(0, TAU))+.05*np.cos(2*A+g.uniform(0, TAU)); P = []
    for i, (z, q, box, fold) in enumerate(prof+top):
        R = r*q*(1+(sq-1)*box)*(1+(big-1)*(z < .7)); R = R*(1+_ring(A, g, 5, .34*fold, p0+.25*z)+.018*g.standard_normal(1)); R[-1] = R[0]; zz = h*(z*(1-slump*.5)+.02*np.cos(A*2+p0)*(0 < z < .7)); zz = zz-h*slump*.16*np.cos(A-p0)*min(1, z*2)
        if z == 0: zz = zz*0
        elif z < .05: zz = zz+.02*h*np.clip(sq-1.05, 0, 1)*6*box
        P.append(np.stack([R*ca+lean[0]*z*h+slump*.20*r*z*math.cos(p0), R*sa*.90+lean[1]*z*h+slump*.20*r*z*math.sin(p0), zz], -1))
    P = np.array(P); c, s = math.cos(yaw), math.sin(yaw); P = P @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])+np.asarray(at, float); z = np.array([q[0] for q in prof+top]); sh = np.interp(z, [0, .06, .25, 1], [.42, .74, 1., 1.12])[:, None]*np.ones(n+1)
    if open_: sh[-2:] *= np.array([.7, .35])[:, None]
    _lay(m, P, S, row, col, None, wrap=True, shade=sh, deep=.9)
    if not open_:
        q = P[-1]; mid = q.mean(0)-Z*.05*h; U = [(.3+.02*i, float(S.v(row, .4))) for i in range(n+1)]; m.tris(S.mat, [[q[i], q[i+1], mid] for i in range(n)], [[U[i], U[i+1], U[i]] for i in range(n)], np.array([[.45]*3, [.45]*3, [.16]*3])[None].repeat(n, 0)*_rgb(col)); _fray(m, q, unit(Z+[0, 0, 0]), S, np.asarray(col)*.95, g, .04)
        if tie is not None: c = P[8].mean(0); craft.bind(m, c, unit(P[9].mean(0)-P[7].mean(0)), .21*r, 3, tie, .009, 8); a = g.uniform(0, TAU); o = np.array([math.cos(a), math.sin(a), 0]); craft.rope(m, [c+o*.22*r, c+o*.45*r-Z*.02, c+o*.62*r-Z*.10, c+o*.66*r-Z*.17], .006, tie, sides=4)
    return float(P[9 if open_ else 8][:, 2].mean())


def laid(m, at, yaw, S, long=.74, r=.20, col=1., tie=None, seed=0, under=None, row='sacking', n=20):
    """A full sack lying down, its weight on its side: flat below, folds running back from its neck, ears at its sewn end. under(x, y): what it lies on, so that it moulds to the sacks beneath.
    480 triangles."""
    g = np.random.default_rng([abs(int(seed)), 59]); A = np.linspace(0, TAU, n+1)-math.pi/2; ca, sa = np.cos(A), np.sin(A); p0 = g.uniform(0, TAU); X = [-.50, -.475, -.40, -.24, -.04, .15, .28, .36, .405, .45, .50]; Q = [.05, .55, .93, 1.05, 1.06, .98, .74, .40, .20, .34, .44]; F = [0, .2, .3, .2, .15, .3, .8, 1.2, .9, 1.3, 1.6]; P = []
    for x, q, f in zip(X, Q, F):
        ear = .24*np.abs(ca)**6*np.exp(-((x+.47)/.05)**2); R = r*(1+_ring(A, g, 5, .22*f, p0))*(1+.03*g.standard_normal()); wide = max(q, .92 if x < -.46 else 0); y, z = ca*R*(wide*1.16+ear), sa*R*q*.84; z = np.maximum(z, -.56*r*q-.01)+.56*r*(1 if q > .5 else .9 if x > 0 else .8); P.append(np.stack([np.full(n+1, x*long)+.02*np.sin(3*A+p0)*(f > .5), y, z], -1))
    P = np.array(P); P[-1, :, 0] += long*(.022*np.sin(4*A+p0)+.014*np.sin(7*A+2*p0)); P[-1, :, 1:] *= (1+.16*np.sin(5*A+p0))[:, None]; P[:, -1] = P[:, 0]; P[..., 1] += .05*long*np.sin(P[..., 0]/long*3+p0); c, s = math.cos(yaw), math.sin(yaw); W = P @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])+np.asarray(at, float)
    if under is not None: low = np.array([[under(*p[:2]) for p in q] for q in W]); W[..., 2] = np.maximum(W[..., 2], low+.004)
    sh = np.clip(.52+1.25*(P[..., 2]/(1.5*r)), .45, 1.04); sh[-3:] = np.maximum(sh[-3:], .9); _lay(m, W, S, row, col, None, wrap=True, shade=sh, deep=.9)
    for i, o in ((0, -1), (-1, 1)): q = W[i]; mid = q.mean(0)-np.array([c, s, 0])*o*(.11 if o > 0 else 0)*long; e = [q[:-1], q[1:]]; t = np.array([[a, b, mid] for a, b in zip(*e)]); t = t if np.cross(t[0, 1]-t[0, 0], t[0, 2]-t[0, 0]) @ np.array([c, s, 0])*o > 0 else t[:, ::-1]; m.tris(S.mat, t, np.broadcast_to(np.array([[.3, float(S.v(row, .4))], [.31, float(S.v(row, .4))], [.305, float(S.v(row, .42))]]), (len(t), 3, 2)), .55*_rgb(col) if o < 0 else np.where((np.abs(t-mid) < 1e-9).all(-1)[..., None], .30, .78)*_rgb(col))      # the mouth is dark only in its depth
    if tie is not None: craft.bind(m, W[8].mean(0), np.array([c, s, 0]), .21*r, 3, tie, .008, 7)


def stack(m, at, yaw, S, rows=3, wide=3, col=1., tie=None, seed=0, r=.20, long=.74, flip=True):
    """Full sacks in courses, each lying in the hollow of two and sagging into it. flip: some lie the other way about; without it every tied mouth is at the far end, to a wall."""
    g = np.random.default_rng([abs(int(seed)), 61]); c, s = math.cos(yaw), math.sin(yaw); at = np.asarray(at, float)
    for i in range(min(rows, wide)):
        for j in range(wide-i): x, y = g.normal(0, .03), (j-(wide-i-1)/2)*2.12*r+g.normal(0, .012); laid(m, at+[c*x-s*y, s*x+c*y, i*1.20*r], yaw+g.normal(0, .07)+(math.pi if g.random() < .4 and flip else 0), S, long*g.uniform(.94, 1.05), r*g.uniform(.95, 1.05), _rgb(col)*g.uniform(.84, 1.08), tie, seed*31+i*7+j)


def cushion(m, at, w, d, h, S, yaw=0., col=1., seed=0, row='linen', dent=.3, n=10, hem=False, slump=0.):
    """A pillow or a cushion: full in its middle, thin along its seams, its corners pulled into points, creased where a head lay. hem: its seam sewn with a turned edge, its corners round.
    slump: 1 for a sack of chaff that has been slept on for a year, with wrinkles and hollows. 400 triangles, 800 at n=14."""
    g = np.random.default_rng([abs(int(seed)), 67]); u = np.linspace(-1, 1, n+1); u = u if not hem else np.sign(u)*(1-(1-np.abs(u))**1.35); X, Y = np.meshgrid(u, u); pull = 1-.10*(1-np.abs(X)**2)*np.abs(Y)**3; pu2 = 1-.10*(1-np.abs(Y)**2)*np.abs(X)**3; body = (np.clip(1-np.abs(X)**(2.6 if not hem else 3.4), 0, 1)*np.clip(1-np.abs(Y)**(2.6 if not hem else 3.4), 0, 1))**(.5 if not hem else .62); a = g.uniform(0, TAU); cr = .09*np.sin(5*np.arctan2(Y, X)+a)*np.clip(np.hypot(X, Y)-.35, 0, 1)*body; round_ = 1-(.17*np.abs(X*Y)**5 if hem else 0); x, y = X*w/2*pu2*round_, Y*d/2*pull*round_; c, s = math.cos(yaw), math.sin(yaw)
    for sg in (1, -1): z = h*(.42+sg*body*(.58 if sg > 0 else .40)+(cr-dent*np.exp(-((X-.15)**2+(Y)**2)/.22)*.5 if sg > 0 else 0)+(.05*np.sin(X*3+a)*np.cos(Y*2.2) if sg > 0 else 0)); z = z+(slump*body*_bump(x, y, np.random.default_rng([abs(int(seed)), 68]), 9, .42, .030)-slump*body*h*.16*(1+np.sin(5*X+a)*np.cos(4*Y+2*a)) if slump and sg > 0 else 0); P = np.stack([x*c-y*s, x*s+y*c, z], -1)+np.asarray(at, float); _lay(m, P, S, row, col, (0, 0, sg), shade=(.60+.45*body if sg > 0 else .35+0*body), deep=.8+.5*slump)
    if hem:
        E = np.concatenate([np.stack([x[i], y[i], 0*x[i]], -1) for i in (0,)]+[np.stack([x[:, -1], y[:, -1], 0*y[:, -1]], -1)[1:], np.stack([x[-1], y[-1], 0*x[-1]], -1)[::-1][1:], np.stack([x[:, 0], y[:, 0], 0*y[:, 0]], -1)[::-1][1:]]); E = np.stack([E[:, 0]*c-E[:, 1]*s, E[:, 0]*s+E[:, 1]*c, E[:, 2]+h*.42], -1)+np.asarray(at, float); craft.rope(m, E[::2] if len(E) % 2 else E, .0115, S, row, sides=5, tail=False, col=_rgb(col)*.80)
    return float(at[2]+h)


def _bump(x, y, g, n, size, high):
    """Long soft wrinkles over a bed: each a ridge that starts, runs and dies."""
    z = np.zeros(np.broadcast(x, y).shape)
    for _ in range(n): a, px, py, l, w = g.uniform(-.9, .9)+(math.pi/2 if g.random() < .3 else 0), g.uniform(x.min(), x.max()), g.uniform(y.min(), y.max()), size*g.uniform(.5, 1.3), size*g.uniform(.05, .11); s, t = (x-px)*math.cos(a)+(y-py)*math.sin(a), -(x-px)*math.sin(a)+(y-py)*math.cos(a)+.10*size*np.sin(((x-px)*math.cos(a)+(y-py)*math.sin(a))/size*4); z += high*g.uniform(.5, 1.)*np.exp(-(s/l)**4-(t/w)**2)
    return z


def bed(m, at, long, wide, S, col=(.62, .24, .18), sheet=1., tick=(.96, .90, .78), yaw=0., over=.24, tick_h=.14, seed=0, pillow=True, slept=True, row='wool', stripes=None, part=None):
    """What lies on a bed's boards: a straw tick that bulges, a sheet, a pillow at +x, and a blanket that falls over both sides in folds, turned down at its head and pushed about. at: the middle
    of the boards' top. over: how far it hangs. stripes: [(from, to, colour)] in metres from its foot. part: how much of the bed the blanket covers from its foot, all but the pillow's end when None, no blanket at 0. Returns the height of its top. 1,700 triangles."""
    g = np.random.default_rng([abs(int(seed)), 71]); c, s = math.cos(yaw), math.sin(yaw); at = np.asarray(at, float); put = lambda X, Y, H: np.stack([X*c-Y*s, X*s+Y*c, H], -1)+at; up = np.zeros(3)+Z
    u, v = np.linspace(-1, 1, 15), np.linspace(-1, 1, 9); X, Y = np.meshgrid(u, v); e = (np.clip(1-np.abs(X)**9, 0, 1)*np.clip(1-np.abs(Y)**6, 0, 1))**.5; H = tick_h*(.34+.66*e)+.010*np.sin(7*X+seed)*np.cos(5*Y); k = 1+.03*np.clip(1-e, 0, 1); _lay(m, put(X*long/2, Y*wide/2*k, H), S, 'sacking', tick, up, shade=.62+.38*e); R = np.concatenate([np.stack([a, b], 1) for a, b in ((u*long/2, 0*u-wide/2), (0*v+long/2, v*wide/2), (-u*long/2, 0*u+wide/2), (0*v-long/2, -v*wide/2))]); q = np.stack([put(R[:, 0], R[:, 1], tick_h*t+0*R[:, 0]) for t in (0, .18, .34)]); q[1, :, :2] += (q[1, :, :2]-at[:2])*.02; _lay(m, q, S, 'sacking', np.asarray(tick)*.72, None, wrap=True)
    top = tick_h+.008; head = long/2-.50
    if pillow: cushion(m, put(np.array(long/2-.235), np.array(g.normal(0, .03)), np.array(top-.03)), .40, wide*.74, .15, S, yaw+g.normal(0, .05), sheet, seed+3)
    if part != 0: blanket(m, at+Z*(top+.028), long, wide, S, col, 1-.47/long if part is None else part, over, yaw, seed, slept, row, stripes, sheet, both=True); return float(at[2]+top+.06)


def blanket(m, at, long, wide, S, col=(.62, .24, .18), part=.72, over=.24, yaw=0., seed=0, slept=True, row='wool', stripes=None, sheet=None, both=True):
    """The blanket alone, over any bed or pallet whose top is at `at` (its middle), head at +x: it covers `part` of the length, falls over its sides in folds, or with both=False over the side at
    -y alone, and is turned back at its head, showing `sheet` (or its own other side). 1,200 triangles."""
    g = np.random.default_rng([abs(int(seed)), 71]); c, s = math.cos(yaw), math.sin(yaw); at = np.asarray(at, float); put = lambda X, Y, H: np.stack([X*c-Y*s, X*s+Y*c, H], -1)+at; head = -long/2+long*part; far = over if both else .02
    ys = np.r_[[-wide/2-.030-a*.02 for a in (1, .6, .2)], np.linspace(-wide/2+.015, wide/2-.015, 9), [wide/2+(.030+a*.02)*both+.006*a for a in (.2, .6, 1)]]; fall = np.r_[[over, over*.52, .035], np.zeros(9), [.035*(far > .03)+.004, far*.52, far]]; xs = np.linspace(-long/2-.03, head, 17); cuts = [xs[0]+e for q in stripes or () for e in q[:2]]; xs = np.sort(np.r_[xs, *[(e-.002, e+.002) for e in cuts]]); nx = len(xs); X, Y = np.meshgrid(xs, ys)
    F = fall[:, None]*(1+.16*np.sin(X*3.1+seed)+.10*np.sin(X*7.3+seed*2)); flat = fall[:, None] == 0; body = (.045*np.exp(-(Y/(.24*wide))**2)*(.6+.4*np.sin(X*2.2+1)) if slept else 0)+_bump(X, Y, g, 9 if slept else 5, .55, .044); wave = .036*np.sin(X*17+1.7*np.sin(X*5+seed)+seed)*np.clip(F/max(over, .01), 0, 1)
    Y2 = Y+np.sign(Y)*(wave+.012*np.clip(F, 0, 1))*(~flat); foot = np.clip((xs-xs[0])/.10, 0, 1)[None]; H = body*flat*foot-F-(1-foot)*.05*flat; tint = np.broadcast_to(_rgb(col), (nx, 3)).copy()
    for a, b, k in stripes or (): tint[(xs-xs[0] >= a) & (xs-xs[0] <= b)] = k
    P = put(X, Y2, H); _paint(m, P, S, row, tint[None], Z, np.where(flat, 1., .84)*np.ones_like(H))
    for side, o in ((0, -1), (-1, 1)) if both else ((0, -1),): _fray(m, P[side], -Z, S, np.mean(tint, 0)*.92, g, .05, out=np.array([-s*o, c*o, 0]))
    t = np.array([-.03, .09, .16, .19, .15]); hh = np.array([.060, .076, .072, .056, .032]); X3, Y3 = np.meshgrid(head-.02-t, ys*1.004); F3 = fall[:, None]*.97*(1+.16*np.sin(head*3.1+seed)); H3 = hh[None]-F3+.006*np.sin(Y3*23+seed); wv = .036*np.sin(head*17+1.7*np.sin(head*5+seed)+seed)*np.clip(F3/max(over, .01), 0, 1)
    _paint(m, put(X3, Y3+np.sign(Y3)*(wv+.010)*(fall[:, None] > 0), H3), S, row if sheet is None else 'linen', (_rgb(tint[-1])*.86 if sheet is None else _rgb(sheet))[None, None], Z, np.array([.8, 1., 1., .85, .5])[None]*np.ones_like(H3))


def _paint(m, P, S, row, tint, out, shade):
    """A two-sided cloth whose colour changes along its second measure."""
    h, N = _crease(P); i, j = P.shape[0]//2, P.shape[1]//2; sg = 1 if N[i, j] @ out > 0 else -1; d = np.clip(1-np.clip(2.1*h*sg, -.16, .6), .32, 1.16)*shade; d2, _ = _crease(P.transpose(1, 0, 2)); d = d*np.clip(1+np.clip(2.1*d2.T*sg, -.5, .12), .4, 1.12); C = d[..., None]*np.broadcast_to(tint, (*d.shape, 3))
    run = np.r_[0, np.linalg.norm(np.diff(P, axis=1), axis=-1).mean(0).cumsum()]/S.metres; down = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1).cumsum()]; w = _turns(down, S.tall(row)*.94); UV = np.stack(np.broadcast_arrays(run[None]+.3, np.asarray(S.v(row, .03+.94*w))[:, None]), -1); f = bool((np.cross(P[i, j+1]-P[i, j], P[i+1, j]-P[i, j]) @ N[i, j])*sg < 0)
    m.grid(S.mat, P, UV, np.clip(C, 0, 1.15), True, back=f); m.grid(S.mat, P-N*sg*.006, UV, np.clip(C*.5, 0, 1), True, back=not f)


def curtain(m, a, b, drop, S, col=1., folds=7., deep=.05, open_=0., seed=0, row='wool', rings=None, hem=True, gather=None, out=None, per=6, band=None):
    """A cloth hung along a rod from a to b. Its folds are tight where it is held and open and wander as they fall, and its foot swings out. folds: how many a metre. gather: share of the way down where
    it is tied back to one side. open_: share of the run it is drawn back to a. band: a second colour for its last hand. 200 triangles a metre of rod and more where folds are close."""
    a, b = np.asarray(a, float), np.asarray(b, float); g = np.random.default_rng([abs(int(seed)), 73]); d = unit((b-a)*[1, 1, 0]); o = unit(np.cross(d, Z)) if out is None else unit(out); L = np.linalg.norm(b-a); run = L*(1-open_); k = max(2, round(folds*L)); n = k*per; u = np.linspace(0, 1, n+1); T = np.array([0., .05, .22, .45, .70, .90, 1.]) if gather is None else np.unique(np.r_[0., .05, .14, .24, np.clip(gather+np.array([-.24, -.16, -.09, -.04, 0., .04, .09, .17, .27]), .3, .93), 1.]); ph = np.cumsum(np.r_[0, g.uniform(.45, 1.6, k)]); w = np.interp(u*k, np.arange(k+1), ph/ph[-1]*k); amp = g.uniform(.40, 1.45, k+1); am = np.interp(u*k, np.arange(k+1), amp); P = []
    for t in T: sw = .5*np.sin(w*TAU)+.14*np.sin(w*TAU*2+2*t+seed); x = u*run+.20/k*L*np.sin(u*9+t*3+seed)*t; y = deep*(.55+.75*t)*am*sw*2+.02*t*np.sin(u*5+seed); x = x if gather is None else x*(1-.74*math.exp(-((t-gather)/(.26 if t < gather else .17))**2)); y = y if gather is None else y*(1-.45*math.exp(-((t-gather)/.10)**2)); P.append(a+d*x[:, None]+(b-a)*[0, 0, 1]*(x/L)[:, None]+o*y[:, None]-Z*(drop*t*(1+.012*np.sin(u*11+seed)*t)+.012*(1-math.cos(0))*t)[:, None])
    P = np.array(P); tint = np.array([_rgb(col)]*(len(T)-1)+[_rgb(band if band is not None else col)])[:, None]; h, N = _crease(P); i, j = (3, per//4) if gather is None else (4, per//4); C = np.clip(1-np.clip(1.5*h*(1 if N[i].mean(0) @ o > 0 else -1), -.2, .6), .34, 1.16)*np.interp(T, (0., .05, .22, .45, .70, .90, 1.), (.72, .9, 1., 1., 1., .98, .92))[:, None]*(1 if gather is None else 1-.25*np.exp(-((T-gather)/.05)**2)[:, None]); flat = np.linspace(0, L*1.55, n+1)/S.metres+g.random(); UV = np.stack(np.broadcast_arrays(flat[None], np.asarray(S.v(row, .03+.94*_turns(T*drop, S.tall(row)*.94)))[:, None]), -1); sg = 1 if N[i].mean(0) @ o > 0 else -1; f = bool((np.cross(P[i, j+1]-P[i, j], P[i+1, j]-P[i, j]) @ N[i, j])*sg < 0)
    m.grid(S.mat, P, UV, np.clip(C[..., None]*tint, 0, 1.15), True, back=f); m.grid(S.mat, P-N*sg*.005, UV, np.clip(C[..., None]*tint*.62, 0, 1), True, back=not f)
    if hem: _fray(m, P[-1], -Z, S, tint[-1, 0]*.95, g, .055, out=o)
    if rings is not None:
        for q in range(k+1): p = a+(b-a)*min(1, q/k*(1-open_)); craft.bind(m, p, d, .020, 1, rings, .007, 6); craft.rope(m, [p-Z*.02, p-Z*.055], .006, rings, sides=3, tail=False)


def over(m, a, b, long, S, col=1., seed=0, row='wool', r=.03, uneven=.25, folds=5., stripes=None, fringe=.06):
    """A cloth thrown over a rail from a to b: two sides of their own length, folds that run from the rail, corners that hang lower. r: the rail's radius. 450 triangles a metre."""
    a, b = np.asarray(a, float), np.asarray(b, float); g = np.random.default_rng([abs(int(seed)), 79]); d = unit(b-a); o = unit(np.cross(d, Z)); L = np.linalg.norm(b-a); n = max(6, round(L*folds*4)); u = np.linspace(0, 1, n+1); l = [long*(1+uneven*g.uniform(-1, 1)) for _ in (0, 1)]; T = [(-1, 1.), (-1, .66), (-1, .33), (-1, .08), (0, 0), (1, .08), (1, .33), (1, .66), (1, 1.)]
    for s0, s1, _ in stripes or (): T += [(sg, (e+f)/l[sg > 0]) for sg in (-1, 1) for e in (s0, s1) for f in (-.002, .002) if 0 < e+f < l[sg > 0]]
    T = sorted(T, key=lambda q: q[0]*q[1]); z0 = T.index((0, 0)); p = g.uniform(0, TAU, 3); P = []
    for sg, t in T: q = l[sg > 0]*t*(1+.06*np.sin(u*4+p[1])+.05*np.abs(2*u-1)**3); amp = .026*(t**.8 if t else 0); y = sg*(r+.006+.02*t)+amp*(np.sin(u*L*folds*TAU+p[0]+2.2*np.sin(u*6+p[2])+(sg > 0)*1.3)*(.6+.5*np.sin(u*9+p[1]))+.5*np.sin(u*L*folds*2.9+p[2])); P.append(a+d*(u*L*(1-.05*t)+.025*L*t)[:, None]+o*y[:, None]-Z*(q-(r+.006)*(t == 0))[:, None]-Z*.02*(np.sin(u*3.1)*0)[:, None])
    P = np.array(P); h, N = _crease(P); tint = np.broadcast_to(_rgb(col), (len(T), 3)).copy(); run = np.array([sg*t*l[sg > 0] for sg, t in T])
    for s0, s1, k in stripes or (): tint[(np.abs(run) >= s0) & (np.abs(run) <= s1)] = k
    for half, way in ((slice(0, z0+1), -o), (slice(z0, len(T)), o)): _paint(m, P[half], S, row, tint[half][:, None], way, np.ones((len(P[half]), n+1)))
    if fringe: _fray(m, P[0], -Z, S, tint[0]*.95, g, fringe, out=-o); _fray(m, P[-1], -Z, S, tint[-1]*.95, g, fringe, out=o)


def hide(m, face, S, row='scraped', size=(1.5, 1.2), col=1., seed=0, curl=.06, lift=.010, out=None, n=60, legs=.34, spine=.45):
    """A skin with its neck, its four legs and its tail, its edge curled and thin, over any face: face(x, y) gives the point, x along its back from -.5 to .5 of size[0]. spine: how much darker its back is than its belly, as on every beast. 1,260 triangles; n=36 for 750."""
    g = np.random.default_rng([abs(int(seed)), 83]); A = np.linspace(0, TAU, 1441); R = .5*np.ones(1441); bump = lambda c, w, h, p=2: h*np.exp(-np.abs(np.angle(np.exp(1j*(A-c)))/w)**p); R += sum(bump(c+g.normal(0, .06), .19, legs*.5*g.uniform(.8, 1.15), 5) for c in (.72, -.72, 2.42, -2.42))+bump(0, .24, .15, 4)+bump(math.pi, .10, .10)-bump(1.57, .5, .05)-bump(-1.57, .5, .05)-bump(.35, .14, .05)-bump(-.35, .14, .05); R *= 1+.03*np.sin(9*A+seed)+.02*np.sin(17*A+2*seed); R[-1] = R[0]; way = np.r_[0, np.hypot(np.diff(R*np.cos(A)*size[0]), np.diff(R*np.sin(A)*size[1])).cumsum()]; q = np.linspace(0, way[-1], n+1); A, R = np.interp(q, way, A), np.interp(q, way, R); R[-1] = R[0]          # its points as far apart round a leg as along a flank
    T = np.array([.04, .18, .34, .55, .76, .90, 1.]); x, y = np.cos(A), np.sin(A); G = []; W = []
    for t in T: X, Y = R*t*x*size[0], R*t*y*size[1]; q = np.array([face(a, b) for a, b in zip(X, Y)]); G.append(q); W.append(np.stack([X, Y], -1))
    G, W = np.array(G), np.array(W); _, N = _crease(G, True); ref = np.asarray(out, float) if out is not None else Z; sg = np.where(np.einsum('ijk,k->ij', N, ref) > 0, 1, -1)[..., None]; N = N*sg; rip = np.interp(T, [0, .6, .9, 1], [0, .10, .55, 1.])[:, None]*curl*(.5+.5*np.sin(5*A+seed)*np.sin(2*A+1)); fold = .012*(np.sin(W[..., 0]*7+seed+2*np.sin(W[..., 1]*4))+1)*np.interp(T, [0, .3, 1], [.4, 1, .8])[:, None]+_bump(W[..., 0], W[..., 1], g, 3, .6, .022); P = G+N*(lift+fold+np.maximum(rip, 0))[..., None]; v0 = np.asarray(S.v(row, np.clip(.5+W[..., 1]/max(S.tall(row), size[1]*1.9)*.96, .02, .98))); UV = np.stack([W[..., 0]/S.metres+.5, v0], -1); C = np.interp(T, [0, .5, .85, 1], [.94, 1., .86, .70])[:, None, None]*_rgb(col)*(1+.05*np.sin(3*A+seed))[None, :, None]*(1.06-spine*np.exp(-(W[..., 1]/(.11*size[1]))**2))[..., None]
    f = bool(np.cross(P[2, 1]-P[2, 0], P[3, 0]-P[2, 0]) @ N[2, 0] < 0); m.grid(S.mat, P, UV, C, True, back=f); m.grid(S.mat, P-N*.006, UV, C*.55, True, back=not f); E = np.array([P[-1], P[-1]-N[-1]*.006]); m.grid(S.mat, E, np.stack([UV[-1], UV[-1]+[0, .004]]), np.array([1.5, 1.2])[:, None, None]*C[-1][None]*.9, True, flip=bool(np.cross(E[0, 1]-E[0, 0], E[1, 0]-E[0, 0]) @ (P[-1, 0]-P[-2, 0]) < 0)); q = P[0, :-1]; q = q if np.cross(q[1]-q[0], q[2]-q[0]) @ N[0, 0] > 0 else q[::-1]; m.poly(S.mat, q, [(.5, float(S.v(row, .5)))]*len(q), C[0, 0])


def lying(at, yaw=0., wide=.9, sides=(-1, 1), seed=0, puff=.020, crown=0.):
    """The face of whatever lies on a bed: face(x, y), x along it and y across, flat on its top with what is under showing through, then over its edge and down. at: the middle of its top.
    crown: how much lower its top is at its edges than in its middle, over cushions: laid flat and low instead, what is under comes through."""
    at = np.asarray(at, float); c, s = math.cos(yaw), math.sin(yaw); h = wide/2-.045; r = .05
    def face(x, y):
        a, sg = abs(y), 1 if y > 0 else -1; e = a-h; z = puff*(1+math.sin(x*6.1+seed)*math.cos(y*5.3+seed*2))-crown*min(1, a/h)**2.5
        if e > 0 and sg in sides: k = min(e/r, math.pi/2); y, z = sg*(h+r*math.sin(k)+.012*max(0, math.sin(x*14+seed))*min(1, e*4)), z-r*(1-math.cos(k))-max(0, e-r*math.pi/2)
        return at+np.array([x*c-y*s, x*s+y*c, z])
    return face


def fur(m, face, S, size=(1.2, 1.1), col=(.50, .36, .25), rim=(.98, .90, .76), seed=0, long=.105, legs=.24, out=None, n=48, lift=.017, turn=0., loft=.030, near=False):
    """A long-haired pelt over any face: its hair lies away from the spine, dark along the back and pale at the belly, and its edge is locks with nothing behind them.
    face(x, y), x along its back; long: its hair at the edge; turn: how it lies askew. S: pelt.stock. 1,770 triangles; n=32 for 1,180. near: for a pelt at arm's length,
    its rim is small cards of hair four deep, each with its own lean and curl, where one cut-out band alone reads as a saw: 3,100. loft: how deep the hair stands and folds."""
    from . import strand as _strand
    g = np.random.default_rng([abs(int(seed)), 89]); A = np.linspace(0, TAU, n+1); bump = lambda c, w, h: h*np.exp(-np.abs(np.angle(np.exp(1j*(A-c)))/w)**3); R = .5*np.ones(n+1)+sum(bump(c+g.normal(0, .08), .26, legs*.5*g.uniform(.7, 1.3)) for c in (.72, -.72, 2.42, -2.42))+bump(0, .30, .10)-bump(1.57, .5, .05)-bump(-1.57, .5, .05)
    R *= 1+.035*np.sin(5*A+seed)+.030*np.sin(11*A+2*seed)*g.uniform(.5, 1.5); R[-1] = R[0]; ct, st = math.cos(turn), math.sin(turn); ref = Z if out is None else np.asarray(out, float); jit = g.normal(0, 1, (4, n+1)); jit[:, -1] = jit[:, 0]
    def at(t, e=0.): X, Y = (R*t*size[0]+np.asarray(e))*np.cos(A), (R*t*size[1]+np.asarray(e))*np.sin(A); X, Y = X*ct-Y*st, X*st+Y*ct; return np.array([face(a, b) for a, b in zip(X, Y)]), np.stack([X, Y], -1)
    T = np.array([.03, .15, .29, .43, .57, .70, .82, .92, 1.]); G = np.array([at(t)[0] for t in T]); G[:, -1] = G[:, 0]; _, N = _crease(G, True); N = N*np.where(np.einsum('ijk,k->ij', N, ref) >= 0, 1, -1)[..., None]; N[0] = N[0].mean(0); arc = np.r_[0, np.linalg.norm(np.diff(G[-1], axis=0), axis=1).cumsum()]; L = arc[-1]; u0 = g.random(); tint = lambda t: (np.asarray(col, float)[None]*(1-k)+np.asarray(rim, float)[None]*k)*(1+.10*np.sin(3*A+seed))[:, None] if (k := np.clip((t-.58+.18*np.sin(2*A+seed*1.7)+.10*np.sin(5*A+seed))/.34, 0, 1)[:, None]**1.2) is not None else None
    patch = [(g.uniform(-.42, .42)*size[0], g.uniform(-.42, .42)*size[1], g.uniform(.07, .17)*max(size), g.choice([-1, 1], p=[.35, .65])) for _ in range(11)]          # cream and dark blotches, as on a calf
    mott = lambda W: sum(q*np.exp(-((W[..., 0]-a)**2+(W[..., 1]-e)**2)/r**2) for a, e, r, q in patch)
    def pied(W, c): m_ = np.clip(mott(W), -1, 1)[..., None]; return c*(1-.30*np.clip(-m_, 0, 1))*(1-.42*np.clip(m_, 0, 1))+np.asarray(rim, float)*.42*np.clip(m_, 0, 1)
    spine = lambda W: 1-.30*np.exp(-((W[:, 0]*st-W[:, 1]*ct)/(.10*size[1]))**2)[:, None]; W = np.array([at(t)[1] for t in T]); x, y = W[..., 0]*ct+W[..., 1]*st, np.abs(W[..., 1]*ct-W[..., 0]*st); v = np.asarray(S.v('coat', .03+.94*(y+.10*np.abs(x))/max(S.tall('coat'), (y+.10*np.abs(x)).max()))); fold = _bump(x, W[..., 1]*ct-W[..., 0]*st, g, 9, .55*max(size), loft*1.25); fold[:, -1] = fold[:, 0]; fold *= np.interp(T, [0, .8, 1], [1, 1, .45])[:, None]; pile = loft*np.sqrt(np.clip(1-T**9, 0, 1))[:, None]; P = G+N*(lift*.6+pile+fold)[..., None]; dark, _ = _crease(P, True); h_ = (fold-fold.mean())/max(np.ptp(fold), 1e-6); shade = np.clip(1-2.2*dark*np.sign(np.einsum('ijk,ijk->ij', _, N))+.55*h_+.12*np.sin(x*11+2.5*np.sin(y*9+seed))+.10*np.sin(y*17+x*5+seed), .45, 1.5)
    f = bool(np.cross(P[2, 1]-P[2, 0], P[3, 0]-P[2, 0]) @ N[2, 0] < 0); C = np.array([pied(w, tint(t)*spine(w)) for t, w in zip(T, W)])*shade[..., None]; lick = .030*np.sin(x*6+3*y+seed)+.012*np.sin(x*13-9*y+2*seed); m.grid(S.mat, P, np.stack([u0+(x+.25*y+lick)/S.metres, v], -1), C.clip(0, 1.2), True, back=f); q = P[0, :-1]; q = q if np.cross(q[1]-q[0], q[2]-q[0]) @ N[0, 0] > 0 else q[::-1]; m.poly(S.mat, q, [(.5, float(S.v('coat', .1)))]*len(q), C[0, 0])
    lv = np.asarray(S.v('locks', np.array([.34, .62, .97])))
    for j, (t, reach, up) in enumerate(((.985, long*.44, .004),) if near else ((.84, long*.62, .004), (.92, long*.66, .006), (.975, long*.72, .004), (.995, long*.55, -.004))):          # laps of locks over the coat, and the last over its edge
        a = [at(t)[0], at(t, reach*.5)[0], at(t, reach*(1+.50*np.clip(jit[j], -1.3, 1.6)))[0]]; k = [np.interp(t, T, np.arange(9))]; i0 = int(k[0]); nn = N[i0]*(1-k[0]+i0)+N[min(8, i0+1)]*(k[0]-i0); on = np.einsum('ij,ij->i', (P-G)[i0]*(1-k[0]+i0)+(P-G)[min(8, i0+1)]*(k[0]-i0), nn)[:, None]; q = np.array([a[0]+nn*(on+.002), a[1]+nn*(on*.80+up*(1+.5*jit[j])[:, None]), a[2]+nn*(on*((.12,) if near else (.62, .48, .16, 0.))[j]+.006+up*.30*(1+.6*jit[(j+1) % 4]*.8)[:, None])]); q[:, -1] = q[:, 0]; w = g.random()+arc/L*max(1, round(L*t/S.metres*.9)); tt = t+.14; c = np.array([tint(t)*1.0, tint(tt)*1.03, tint(min(1, tt+.1))*1.08])*spine(at(t)[1])[None]
        uv = np.stack(np.broadcast_arrays(w[None], lv[:, None]), -1); ff = bool(np.cross(q[0, 1]-q[0, 0], q[1, 0]-q[0, 0]) @ nn[0] < 0); m.grid(S.mat, q, uv, c.clip(0, 1.2), True, back=ff)
        if j == 2 and not near: m.grid(S.mat, q-nn*.006, uv, c.clip(0, 1.2)*.5, True, back=not ff)
    if not near: return
    lim = np.interp
    def brim(s, t):          # a point of the outline between its cuts: where it is, the way out of the skin there, and the skin's own way
        k = s*n; q = int(k) % n; f_ = k-int(k); i0 = min(8, int(lim(t, T, np.arange(9)))); o = lim(t, T, np.arange(9))-i0; base = (P[i0, q]*(1-f_)+P[i0, q+1]*f_)*(1-o)+(P[min(8, i0+1), q]*(1-f_)+P[min(8, i0+1), q+1]*f_)*o; out_ = (G[8, q]-G[6, q])*(1-f_)+(G[8, q+1]-G[6, q+1])*f_; return base, unit(out_), unit(N[i0, q]*(1-f_)+N[i0, q+1]*f_), (((C[i0, q]*(1-f_)+C[i0, q+1]*f_)*(1-o)+(C[min(8, i0+1), q]*(1-f_)+C[min(8, i0+1), q+1]*f_)*o)*1.06)[None]
    lv = np.asarray(S.v('locks', np.array([.20, .55, .97])))          # small cards of the hair itself, four deep, each with its own lean, length and curl, narrow and buried where it grows: solid blades read as leaves or cut straw, one cut-out band as a saw
    for t, reach, up in ((.78, .60, .006), (.86, .62, .008), (.93, .64, .010), (.99, .62, .004)):
        s, per = g.random()*.02, arc[-1]*t
        while s < 1:
            wide = g.uniform(.030, .075); q0, o_, u_, k_ = brim(s % 1, min(t, .999)); side = unit(np.cross(u_, o_)); l_ = long*reach*g.uniform(.55, 1.15); lean, curl, tone, roll = g.normal(0, .40), g.uniform(.5, 1.5), g.uniform(.78, 1.12), g.normal(0, .15); ru = g.random(); across = side*math.cos(roll)+u_*math.sin(roll)
            A_ = np.array([[c+across*wide*w*e for e in (-.5, .5)] for h, w in ((-.30, .42), (.34, 1.), (1., .80)) for c in [q0+o_*l_*h+side*lean*l_*max(h, 0)**1.5+u_*((up*(1-.6*h) if h > 0 else -.012)-curl*l_*max(h, 0)**2*.50)]])
            _strand.sheet(m, S.mat, A_, np.stack(np.broadcast_arrays(ru+np.array([0, wide/S.metres]), lv[:, None]), -1), np.broadcast_to(np.array([unit(u_+o_*q) for q in (.0, .25, .6)])[:, None], (3, 2, 3)), np.array([.84, .98, 1.12])[:, None, None]*min(tone, .88/max(k_.max(), 1e-6))*k_[None, 0]*np.ones((3, 2, 1))); s += wide*.56/per          # lit as the skin it grows from: by its own face, one that leans back is a black hole


def seam(m, line, out, cord, every=.048, wide=.054, r=.0056, lip=.010, col=(1., .74, .52), dark=.16, row='rope', lip_row='bark', seed=0):
    """Two skins sewn edge to edge along a line: the lip where they meet, drawn in at each stitch, and short stitches over it that slant as the hand that made them. line: points on the skin;
    out: the way the skin looks, one for all or one for each. cord: a fibre stock. 200 triangles a metre."""
    P = np.asarray(line, float); O = np.broadcast_to(np.asarray(out, float), P.shape); d = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=1).cumsum()]; L = d[-1]; n = max(2, round(L/every)); g = np.random.default_rng([abs(int(seed)), 97]); at = lambda s, Q: np.array([np.interp(s, d, Q[:, i]) for i in range(3)]); c = _rgb(col)
    s = np.linspace(0, L, n+1); C = np.array([at(x, P) for x in s]); N = np.array([unit(at(x, O)) for x in s]); T = np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); W = np.cross(N, T); w = .30*wide*(1+.35*g.uniform(-1, 1, n+1))[:, None]; h = lip*(.75+.5*(np.arange(n+1) % 2))[:, None]
    Q = np.array([C-W*w-N*.002, C+N*h, C+W*w-N*.002]); uv = np.stack(np.broadcast_arrays((s/cord.metres)[None], np.asarray(cord.v(lip_row, np.array([.1, .5, .9])))[:, None]), -1); m.grid(cord.mat, Q, uv, c*np.array([dark*.5, dark*1.3, dark*.5])[:, None, None]*np.ones((3, n+1, 1)), True, flip=bool(np.cross(Q[0, 1]-Q[0, 0], Q[1, 0]-Q[0, 0]) @ N[0] < 0))
    for i in range(n):
        x0 = g.random(); x = (s[i]+s[i+1])/2+g.normal(0, .08)*every; p, o = at(x, P), unit(at(x, O)); f = unit(T[i]); y = np.cross(o, f); k = f*every*g.uniform(.12, .34); e = wide*.5*g.uniform(.8, 1.25); b = f*r*g.uniform(.9, 1.3); q = np.array([[z-b, z+b] for z in (p-y*e-k-o*.001, p+o*(lip+r*.9), p+y*e+k-o*.001)]); u = e*2/cord.metres; hole = f*r*1.3; side_ = y*r*1.1; kk = 1 if np.cross(side_, hole) @ o > 0 else -1
        for e_ in (p-y*e-k, p+y*e+k): h4 = [e_-side_+o*.0012, e_+hole+o*.0012, e_+side_+o*.0012, e_-hole+o*.0012]; m.poly(cord.mat, h4[::-kk], [(x0, float(cord.v(lip_row, .5)))]*4, .05)          # the hole it goes through
        m.grid(cord.mat, q, [[(x0+u*j/2, float(cord.v(row, z))) for z in (.15, .85)] for j in range(3)], c*g.uniform(.8, 1.15), True, flip=bool(np.cross(q[0, 1]-q[0, 0], q[1, 0]-q[0, 0]) @ o < 0))


def knotted(m, line, out, cord, every=.042, r=.0038, bead=.0135, col=(.40, .24, .13), seed=0, row='rope', lip_row='bark'):
    """Where a skin is sewn down to a post, or two skins to each other, seen from across a room: a dark drawn-in crease with a small hard knot at every hole, no two quite in line.
    line: points on the skin; out: the way it looks, one for all or one for each. 10 triangles a knot and its piece of crease: 250 a metre. `seam` is for one at arm's length."""
    P = np.asarray(line, float); O = np.broadcast_to(np.asarray(out, float), P.shape); d = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=1).cumsum()]; n = max(2, round(d[-1]/every)); g = np.random.default_rng([abs(int(seed)), 139]); at = lambda s, Q: np.stack([np.interp(s, d, Q[:, i]) for i in range(3)], -1); c = _rgb(col)
    s = np.linspace(0, d[-1], n+1); C = at(s, P); N = np.array([unit(q) for q in at(s, O)]); T = np.array([unit(q) for q in np.gradient(C, axis=0)]); W = np.cross(N, T); w = r*g.uniform(.7, 1.3, n+1)[:, None]; C = C+W*g.normal(0, .12*every, n+1)[:, None]
    Q = np.array([C-W*w+N*.0015, C+N*r, C+W*w+N*.0015]); uv = np.stack(np.broadcast_arrays((s/cord.metres+g.random())[None], np.asarray(cord.v(lip_row, np.array([.2, .5, .8])))[:, None]), -1); m.grid(cord.mat, Q, uv, c*np.array([.22, .50, .22])[:, None, None]*np.ones((3, n+1, 1)), True, flip=bool(np.cross(Q[0, 1]-Q[0, 0], Q[1, 0]-Q[0, 0]) @ N[0] < 0))
    for i in range(n+1):          # the knot: a low faceted bead, longer across the crease than along it
        b = bead*g.uniform(.75, 1.25); a = g.normal(0, .35); x, y = W[i]*math.cos(a)+T[i]*math.sin(a), T[i]*math.cos(a)-W[i]*math.sin(a); rim = [C[i]+N[i]*.001+q for q in (x*b*1.1, y*b*.9, -x*b*1.1, -y*b*.9)]; top = C[i]+N[i]*b*.85; u0 = g.random(); f = np.cross(rim[1]-rim[0], top-rim[0]) @ N[i] > 0; k = c*g.uniform(1.1, 1.7)
        tri = np.array([[rim[j], rim[(j+1) % 4], top] if f else [rim[(j+1) % 4], rim[j], top] for j in range(4)]); nn = np.array([[unit(q-C[i]+N[i]*b*.4) if z < 2 else N[i] for z, q in enumerate(tr)] for tr in tri]); col_ = np.array([k*.55, k*.55, k*1.25]); m.tris(cord.mat, tri, [[(u0, float(cord.v(row, .2))), (u0+.01, float(cord.v(row, .8))), (u0+.005, float(cord.v(row, .5)))]]*4, np.broadcast_to(col_, (4, 3, 3)).clip(0, 1), nn)


def throw(m, face, S, size=(1.2, 1.1), col=(.62, .36, .18), turn=.5, row='wool', seed=0, high=.040, stripes=None, lift=.014, fringe=.05, n=(16, 15)):
    """A cloth cast over whatever a face gives (`lying` for a bed or a bench), askew, so that a corner hangs; folds run from where it is dragged, and its edge is frayed.
    stripes: [(from, to, colour)] in shares of its length. 1,000 triangles."""
    g = np.random.default_rng([abs(int(seed)), 101]); u, v = np.linspace(-.5, .5, n[0]), np.linspace(-.5, .5, n[1]); X, Y = np.meshgrid(u*size[0], v*size[1]); X, Y = X+.05*size[0]*np.sin(Y/size[1]*4+seed), Y+.04*size[1]*np.sin(X/size[0]*5+2*seed); c, s = math.cos(turn), math.sin(turn); x, y = X*c-Y*s, X*s+Y*c
    G = np.array([[face(a, b) for a, b in zip(p, q)] for p, q in zip(x, y)]); _, N = _crease(G); i, j = n[1]//2, n[0]//2; N = N*np.where(np.einsum('ijk,k->ij', N, np.array([0, 0, 1.])) < -.05, -1, 1)[..., None]; a = g.uniform(-.5, .5); w = np.sin((X*math.cos(a)+Y*math.sin(a))*19/max(size)+1.6*np.sin(Y*4+seed)+seed); fold = _bump(X, Y, g, 8, .5*max(size), high)+high*.45*(w+1)*np.clip(.35+abs(Y)/size[1]*1.3, 0, 1)
    P = G+N*(lift+fold)[..., None]; tint = np.broadcast_to(_rgb(col), (n[0], 3)).copy()
    for lo, hi, k in stripes or (): tint[(u+.5 >= lo) & (u+.5 <= hi)] = k
    _paint(m, P, S, row, tint[None], N[i, j], np.ones(P.shape[:2]))
    if fringe:
        for e, d, k in ((P[0], P[0]-P[1], tint[j]), (P[-1], P[-1]-P[-2], tint[j]), (P[:, 0], P[:, 0]-P[:, 1], tint[0]), (P[:, -1], P[:, -1]-P[:, -2], tint[-1])): _fray(m, e, d/np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9), S, k*.95, g, fringe)


def resting(face, under, clear=.015, cell=.03, soft=1.2):
    """The same face, lifted wherever something lies beneath it: a pelt or a throw over cushions, over sacks, over a saddle, lying on their real shape. under: a Mesh, or several, in the face's own
    frame. A height chosen by eye lets a round cushion come through by a hand."""
    from scipy import ndimage as ndi
    T = np.concatenate([p[0] for m in (under if isinstance(under, (list, tuple)) else [under]) for v in m.parts.values() for p in v]); w = np.array([(i/8, j/8, 1-(i+j)/8) for i in range(9) for j in range(9-i)]); P = np.einsum('kj,tjd->tkd', w, T).reshape(-1, 3); lo = P[:, :2].min(0)-4*cell; n = np.ceil((P[:, :2].max(0)+4*cell-lo)/cell).astype(int)+1
    H = np.full(n, -np.inf); i = ((P[:, :2]-lo)/cell).round().astype(int); np.maximum.at(H, (i[:, 0], i[:, 1]), P[:, 2]); low = P[:, 2].min(); F = ndi.grey_dilation(np.where(np.isfinite(H), H, low), size=3); F = np.maximum(ndi.gaussian_filter(F, soft), ndi.grey_dilation(np.where(np.isfinite(H), H, low), size=3))
    def rest(x, y):
        p = np.array(face(x, y), float); q = (p[:2]-lo)/cell; a = np.floor(q).astype(int)
        if (a < 0).any() or (a+1 >= n).any(): return p
        f = q-a; h = (F[a[0], a[1]]*(1-f[0])+F[a[0]+1, a[1]]*f[0])*(1-f[1])+(F[a[0], a[1]+1]*(1-f[0])+F[a[0]+1, a[1]+1]*f[0])*f[1]
        if h > low+.02: p[2] = max(p[2], h+clear)
        return p
    return rest

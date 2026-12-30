"""What finishes a hull and the rooms in it: hooks, curtains on poles, shelves let in between ribs, ports with lids, barnacles, tide wrack and the gear of people
who live by boats. Every call returns a Mesh in metres; `sideshelf` returns its boards as well, so that goods are laid on the board and never beside it.

A room's own numbers come from `back(x, h)`: how far the lining stands from her middle line at x and at the height h over the floor.
"""
from wt_parts import *  # noqa: F401,F403
from wt_parts import BR, D, F, FE, G, GD, GL, N, O, NET, WEED, SALTW, TARW, arr, Z, timber, plank, loft
import math
import numpy as np


# ------------------------------------------------------------------------------------------------ small joints
def grid_cloth(m, W, row, col=1., u0=0., across=1., flip=False):
    """A sheet of sailcloth over a grid of points W[t][s]: s runs along the cloth's width, t down it. across: metres of cloth in a row's height."""
    W = np.asarray(W, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W[0], axis=0), axis=1))]; t = np.linspace(0, 1, len(W)); uv = np.stack(np.broadcast_arrays((u0+s/D.metres)[None], D.v(row, .05+.88*t*across)[:, None]), -1); m.grid(D.mat, W, uv, np.asarray(col)*np.ones(W.shape[:2]), True, flip=flip)


def eye(m, p, n, metal=None, s=1.):
    """An iron eye bolted into a rib at p, standing out along n. Returns where a rope is made fast."""
    p, n = np.asarray(p, float), craft.unit(np.asarray(n, float)); I = metal or FE; craft.turned(m, p-n*.02, n, [(0, .045*s), (.032, .045*s), (.040, .018*s), (.085*s, .014*s)], I, 'worn', 8); q = p+n*.115*s; u = craft.unit(np.cross(n, Z) if abs(n[2]) < .9 else np.cross(n, (1, 0, 0))); v = np.cross(n, u); A = np.linspace(0, math.tau, 9); craft.rope(m, [q+(n*math.cos(a)+v*math.sin(a))*.038*s for a in A], .009*s, I, 'bar', 5, tail=False); return q+n*.03*s


def rib_at(L, x, z, side, off=.27):
    """The room's face of a rib at frame x and height z over her keel: where an eye, a peg or a shelf is made fast."""
    x = round(x/hull.STEP)*hull.STEP; return L.skin(x, z, side, -off), -L.normal(x, z, side)


def cut_board(m, st, Q, n, t, row='board0', col=.95):
    """A board of any outline: Q its corners in order (metres, flat), t thick along n, the grain along the first edge."""
    Q, n = np.asarray(Q, float), craft.unit(np.asarray(n, float)); u = craft.unit(Q[1]-Q[0]); v = np.cross(n, u); a, b = (Q-Q[0]) @ u, (Q-Q[0]) @ v; b = (b-b.min())/max(np.ptp(b), .01); uv = np.column_stack((a/st.metres+.37*abs(Q[0].sum()) % 1, st.v(row, .06+.88*b))); ccw = np.cross(Q[1]-Q[0], Q[2]-Q[1]) @ n > 0; Q, uv = (Q, uv) if ccw else (Q[::-1], uv[::-1]); m.poly(st.mat, Q+n*t/2, uv, col); m.poly(st.mat, (Q-n*t/2)[::-1], uv[::-1], .7*col); e = [float(st.v('edge', q)) for q in (.3, .6)]
    for p, q in zip(range(len(Q)), [*range(1, len(Q)), 0]): d = np.linalg.norm(Q[q]-Q[p])/st.metres; m.quad(st.mat, Q[p]-n*t/2, Q[q]-n*t/2, Q[q]+n*t/2, Q[p]+n*t/2, [(0, e[0]), (d, e[0]), (d, e[1]), (0, e[1])], .85*col)


def ribbon(m, line, w, n, col, u0=0., both=True):
    """One strap of weed along a line, w wide at its middle and run out to a point, its face to n. Opaque, a few triangles: it never shows a cut card's edge."""
    P_ = np.asarray(line, float); d = np.gradient(P_, axis=0); s = np.cross(d, np.asarray(n, float)); s /= np.maximum(np.linalg.norm(s, axis=1), 1e-6)[:, None]; k = len(P_); wd = w*np.interp(np.linspace(0, 1, k), [0, .3, .75, 1], [.6, 1, .8, .08]); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; W = np.stack((P_+s*wd[:, None]/2, P_-s*wd[:, None]/2), 1); uv = np.stack(np.broadcast_arrays((u0+run/D.metres)[:, None], D.v('canvas', arr(.3, .36))[None]), -1); m.grid(D.mat, W, uv, np.asarray(col)*np.linspace(1.15, .75, k)[:, None, None]*np.ones((k, 2, 1)), both, flip=True)


# ------------------------------------------------------------------------------------------------ in the rooms
def sideshelf(P, back, x0, x1, hs=(.95, 1.36, 1.77), side=1, deep=.30, z=0., lip=True, seed=0, cheeks=True, gap=.38, back_boards=False):
    """Shelves let into her side from rib to rib, every board cut to her round and a lip along its front. side: 1 the +y side. Returns (Mesh, [(x, y, z, yaw, (w, d, free height))])
    of the boards, each to be reserved as a `top`: goods asked for on it lie on it. Set x0 and x1 on two ribs."""
    m = Mesh(); X = np.linspace(x0, x1, 5); yf = min(back(x, h) for x in X for h in hs)-deep; tops = []; hi = hs[-1]+gap; n = (0, 0, 1)
    for i, h in enumerate(hs):
        cut_board(m, O, [(x0, side*yf, z+h-.016), (x1, side*yf, z+h-.016), *[(x, side*(back(x, h)+.03), z+h-.016) for x in X[::-1]]], n, .032, f'board{(i+seed) % 4}', .9+.05*(i % 2)); d = min(back(x, h) for x in (x0, x1))-yf
        if lip: plank(m, (x0, side*(yf-.008), z+h+.018), (x1, side*(yf-.008), z+h+.018), .022, .085, P.trim, seed=i+seed, col=.95)
        for x in np.linspace(x0, x1, max(2, round((x1-x0)/1.2)+1)): craft.bent(m, [(x, side*(yf+.05), z+h-.045), (x, side*(yf+d*.55), z+h-.10), (x, side*(back(x, h-.26)+.02), z+h-.27)], .05, .045, P.trim, 'edge', up=(1, 0, 0), arris=.004)
        m.solid(((x0+x1)/2, side*(yf+d/2), z+h-.016), (x1-x0, d, .03)); w = x1-x0-.12; free = (hs[i+1]-h if i+1 < len(hs) else gap)-.05; tops.append(((x0+x1)/2, side*(yf+min(d, .52)/2+.012), z+h, 0. if side > 0 else math.pi, (w, min(d, .52)-.03, free)))
    if cheeks:
        for x in (x0, x1):
            foot = 0. if hs[0] < .8 else hs[0]-.16; timber(m, (x, side*(yf+.028), z+foot), (x, side*(yf+.028), z+hi), .06, .065, P.trim, seed=seed+2, arris=.008); m.solid((x, side*(yf+.05), z+(foot+hi)/2), (.06, .12, hi-foot))          # a slim post at each end, her own rib behind it: never a broad cheek
        plank(m, (x0-.04, side*(yf+.03), z+hi+.015), (x1+.04, side*(yf+.03), z+hi+.015), .09, .045, P.trim, seed=seed+3)
    return m, tops


def curtain(P, a, b, drop=1.6, row=None, open=0., seed=0, up=0., folds=.24, deep=.065, rings=True, lean=0., solid=False):
    """Sailcloth on a pole from a to b, in deep folds, hung by rope rings. open: the share of the pole left bare at b's end. up: how far over the pole
    its two ropes are made fast (a beam, a rib); 0: the pole's ends sit in blocks on what stands there. solid: whether it stops a walker."""
    a, b = np.asarray(a, float), np.asarray(b, float); m = Mesh(); g = np.random.default_rng(seed); L = np.linalg.norm(b-a); u = (b-a)/L; n = craft.unit(np.cross(u, Z)); row = row or P.sail; works.pole(m, a-u*.10, b+u*.10, .026, P.trim, seed=seed, col=.95, sides=7, taper=1.)
    for e, s in ((a, -1), (b, 1)):
        craft.turned(m, e+u*s*.10, u*s, [(0, .026), (.01, .042), (.05, .042), (.075, .015)], P.trim, 'beam1', 7)
        if up: q = e+u*s*.04; craft.rope(m, [q-Z*.03, q+Z*up], .012, P.fibre, sides=4, tail=False); craft.turns(m, q, u, .06, .06, 3, .011, P.fibre); eye(m, q+Z*(up+.09), (0, 0, -1), s=.8)
        else: timber(m, e+u*s*.03-n*.0-Z*.07, e+u*s*.03+Z*.07, .06, .07, P.trim, seed=2, arris=.006)
    # no two folds alike; a turned hem, its stitching a dark line
    w = L*(1-open)-.06; k = max(6, round(w/.055)); S = np.linspace(.03, .03+w, k+1); waves = folds*(1-.45*open); v = S+waves*(.55*np.sin(S*2.3+seed)+.30*np.sin(S*5.1+3*seed)); f = deep*(1+.5*open)*(.62+.38*np.sin(S*1.7+2*seed))*(np.sin(v*math.tau/waves+seed)+.34*np.sin(v*math.tau/waves*.47+2*seed)); T_ = np.r_[0, .03, .22, .45, .68, 1-.10/drop, 1-.075/drop, 1]; foot = .025*np.sin(S*7+seed)+g.normal(0, .006, k+1); W = np.array([[a+u*(s+.02*math.sin(t*3+s*5))+n*(q*(.45+.65*t)+lean*t)-Z*(.055+.022*abs(math.sin(s*math.pi/waves))*(1-t)+t*(drop+(e if t == 1 else 0))) for s, q, e in zip(S, f, foot)] for t in T_])
    wear = 1-(.0 if not solid else 1.)*np.clip(.16*np.sin(S[None]*1.9+3*T_[:, None]+seed)*np.sin(S[None]*.7-seed)+.30*np.clip(T_[:, None]-.62, 0, 1)*(1+.5*np.sin(S[None]*3.3)), 0, .5)          # rain at the head, mud at the foot
    grid_cloth(m, W, row, wear*(np.clip(.86+2.6*f, .55, 1.04))[None]*np.array([.70, .96, 1, 1, .97, .90, .58, .92])[:, None], g.random(), 1. if row in ('red', 'canvas', 'tarred') else 1., flip=True)

    if rings:
        for s in np.arange(.06, w, waves): c = a+u*s; q = [c+(n*math.cos(t)+Z*math.sin(t))*.040-Z*.012 for t in np.linspace(0, math.tau, 8)]; craft.rope(m, q, .007, P.fibre, sides=4, tail=False)
    if solid and drop > 1.4:          # a sail that is a wall has been mended: patches of other cloth, sewn on both faces, and a rope along its foot
        o = 'tarred' if row != 'tarred' else P.sail; W_ = np.asarray(W)
        for q in range(3):
            i0 = int(g.integers(2, max(3, k-15))); r0 = int(g.integers(1, 4)); sub = W_[r0:r0+2, i0:i0+int(g.integers(10, 15))]
            if sub.shape[1] > 2:
                [grid_cloth(m, sub+n*e*.014, o, .80, g.random(), .35, flip=True) for e in (-1, 1)]; rim = [*sub[0], *sub[1:, -1], *sub[-1][::-1], *sub[:-1, 0][::-1]]
                for e in (-1, 1): craft.rope(m, [p+n*e*.018 for p in rim[::2]]+[rim[0]+n*e*.018], .007, P.fibre, sides=3, tail=False, col=.7)          # the stitched edge
        for s_ in range(6, k-3, 12): craft.rope(m, [W_[t_][s_]+n*.008 for t_ in range(1, len(W_))], .006, P.fibre, sides=3, tail=False, col=.6)          # the seams of its widths
        craft.rope(m, [p-Z*.01 for p in W_[-1][::3]], .014, P.fibre, sides=4, tail=False)
    if solid: c = (a+u*w/2)-Z*drop/2; m.solid(c, (w, .10, drop), math.atan2(u[1], u[0]))
    return m


def bedding(m, l, w, z, row='canvas', seed=0, y=0.):
    """A straw mattress, a pillow and a blanket thrown back, on a berth l long whose back is at y = 0 and whose bed is at z."""
    g = np.random.default_rng(seed); S, Y = np.linspace(-1, 1, 11), np.linspace(0, 1, 7); top = lambda s, t: z+.15*(1-abs(2*t-1)**6)*(1-abs(s)**14)+.010*math.sin(s*11+t*5+seed); grid_cloth(m, [[(s*(l/2-.05), y-.04-t*(w-.08), top(s, t)) for s in S] for t in Y], 'canvas', .86, g.random(), .9, flip=True)
    a = l/2-.34; loft(m, D, [(-a-.02, y-.12, z+.17), (-a, y-.20, z+.215), (-a, y-w/2, z+.225), (-a, y-w+.20, z+.215), (-a-.02, y-w+.12, z+.17)], [.05, .15, .17, .15, .05], [.02, .055, .07, .055, .02], (0, 0, 1), 10, 'canvas', 1.)
    s0 = g.uniform(-.40, -.15); S2, T2 = np.linspace(s0, 1, 12), np.linspace(0, 1, 9)          # the blanket: tucked at the back, over the lee board at the front, its head turned down
    def at(s, t):
        yy = y-.03-t*(w+.02); h = top(min(s, .97), min(max(t, .04), .95))+.028+.014*math.sin(s*9+t*7+seed)+(.030 if s < s0+.14 else 0)
        if t > .86: h = z+.19-(t-.86)/.14*.26-.03*math.sin(s*8+seed); yy = y-w-.035-.012*math.sin(s*17)
        return (s*(l/2-.02), yy, h)
    grid_cloth(m, [[at(s, t) for s in S2] for t in T2], row, np.where(np.arange(12) < 2, .80, .98)[None]*np.ones((9, 1)), g.random(), 1., flip=True)


def berth(P, l=2.05, w=.90, z=.46, over=None, row=None, drawers=True, seed=0):
    """A berth built against her side, made up: mattress, pillow and blanket, a lee board, two lockers with rope pulls under it, a second one above at `over` with a step cut in the post."""
    m = Mesh(); rows_ = (row or P.sail, 'tarred', 'canvas', P.sail)
    for i, lev in enumerate((z, *([over] if over else []))):
        for k in range(4): plank(m, (-l/2, -(k+.5)*w/4, lev-.02), (l/2, -(k+.5)*w/4, lev-.02), w/4-.006, .035, O, seed=k+seed)
        plank(m, (-l/2, -w, lev+.03), (l/2, -w, lev+.03), .035, .24, P.trim, seed=seed+i+1); plank(m, (-l/2, -.02, lev+.12), (l/2, -.02, lev+.12), .03, .28, P.trim, seed=seed+2)
        for s in (-1, 1): plank(m, (s*l/2, 0, lev+.10), (s*l/2, -w, lev+.10), .04, .36, P.trim, seed=5+s)
        bedding(m, l-.06, w-.04, lev, rows_[(i+seed) % 4], seed+i*3); m.solid((0, -w/2, lev+.05), (l, w, .24))
    top = (over or z)+.62
    for s in (-1, 1):
        for y in (-w+.01, -.05): timber(m, (s*(l/2-.02), y, 0), (s*(l/2-.02), y, top if y < -.5 else (over or z)+.35), .085, .085, P.trim, seed=2, arris=.010); craft.turned(m, (s*(l/2-.02), y, top if y < -.5 else (over or z)+.35), Z, [(0, .05), (.02, .062), (.05, .045), (.075, .02)], P.trim, 'beam1', 7)
    if drawers:
        plank(m, (-l/2, -w+.03, .05), (l/2, -w+.03, .05), .04, .10, P.trim, seed=4); n = 2; h = z-.17
        for i in range(n):
            x = (i-(n-1)/2)*(l-.1)/n; q = (l-.1)/n; plank(m, (x-q/2+.02, -w+.025, .10+h/2), (x+q/2-.02, -w+.025, .10+h/2), .035, h-.03, O, seed=i+seed+3); A = np.linspace(math.pi, math.tau, 6); craft.rope(m, [(x+.09*math.cos(a), -w-.005-.025*abs(math.sin(a)), .12+h/2+.05*math.sin(a)) for a in A], .010, P.fibre, sides=4, tail=False)
            for e in (-1, 1): craft.member(m, (x+e*(q/2-.09), -w+.004, .10+h-.05), (x+e*(q/2-.09), -w+.004, .13+h-.17), .035, .006, P.metal, 'strap', arris=.001, up=(0, 1, 0))
        m.solid((0, -w/2, z/2-.05), (l, w-.04, z-.12))
    return m


def pegs(P, l=1.5, what=('coil', 'net', 'floats', 'lead'), h=1.75, seed=0):
    """A rail of turned pegs on a wall (its back at y = 0) with the gear that hangs there: 'coil' of line, 'net', 'floats', 'lead' line, or None for a bare peg. Clothes and bags are items: a goods row lays them."""
    m = Mesh(); g = np.random.default_rng(seed); plank(m, (-l/2, -.02, h), (l/2, -.02, h), .035, .12, P.trim, seed=seed); n = len(what)
    for i, w in enumerate(what):
        x = -l/2+(i+.5)*l/n; craft.turned(m, (x, -.03, h), (0, -1, .25), [(0, .016), (.07, .013), (.085, .022), (.10, .018)], P.trim, 'beam1', 6); c = arr(x, -.085, h+.0)
        if w in ('coil', 'lead'):
            r = .17 if w == 'coil' else .11
            for k in range(4): A = np.linspace(0, math.tau, 13); e = 1+.10*g.normal(); craft.rope(m, [c+arr(r*e*.62*math.sin(a), -.012-.017*k, -.01-r*1.25*e*(1-math.cos(a))) for a in A], .013, P.fibre, sides=4, tail=False)
            craft.turns(m, c-Z*r*.55-arr(0, .035, 0), Z, .12*r/.17, .09, 3, .012, P.fibre)
        elif w == 'net':
            S, T_ = np.linspace(-1, 1, 7), np.linspace(0, 1, 7); W = [[c+arr(s*(.05+.20*math.sin(math.pi*min(1, t*.72))), -.03-.07*math.cos(s*2.2)*math.sin(math.pi*t*.9), -t*.85-.06*abs(s)*t) for s in S] for t in T_]
            for k in (0, 1): m.grid(NET, np.asarray(W)+arr(0, -.05*k, 0), np.stack(np.broadcast_arrays((S*.35+.2*k)[None], T_[:, None]*1.0), -1), .95-.25*k, True)
            [craft.turned(m, np.asarray(W[6][j])-arr(0, .02, .02), (g.uniform(-1, 1), -.4, .5), [(0, .02), (.02, .042), (.07, .042), (.09, .02)], SALTW, 'edge', 6, col=1.4) for j in range(0, 7, 2)]
        elif w == 'floats': [(craft.rope(m, [c, c-Z*(.10+.12*k)+arr(.03*(-1)**k, -.02, 0)], .006, P.fibre, sides=3, tail=False), craft.turned(m, c-Z*(.22+.12*k)+arr(.03*(-1)**k, -.02, 0), Z, [(0, .03), (.03, .06), (.09, .062), (.12, .03)], SALTW, 'edge', 7, col=1.45)) for k in range(4)]
    return m


def hung_fish(P, n=4, seed=0):
    """Split fish smoked on a cord, its zero at the hook: harvested where it hangs (items.json)."""
    m = Mesh(); g = np.random.default_rng(seed); craft.rope(m, [(0, 0, 0), (0, 0, -.34), (0, 0, -.62)], .008, P.fibre, sides=4, tail=False)
    for i in range(n):
        f = Mesh(); a = i*2.4+g.uniform(-.3, .3); u = arr(math.cos(a), math.sin(a), 0); v = arr(-u[1], u[0], 0); l = g.uniform(.26, .34); c = arr(0, 0, -.20-.12*i)+u*.03
        loft(f, D, [c, c-Z*l*.12+u*.012, c-Z*l*.38+u*.025, c-Z*l*.70+u*.018, c-Z*l*.86+u*.008], [.012, .034, .046, .026, .009], [.010, .017, .020, .012, .005], u, 8, 'canvas', [.75, .9, 1., .9, .7])
        for w in (-1, 1): T = [c-Z*l*.84+u*.008, c-Z*l*1.02+v*w*.045, c-Z*l*.95]; f.tris(D.mat, [*T, *T[::-1]], [(.1, float(D.v('canvas', .4)))]*6, .8)
        tone = np.array((.52, .40, .27))*g.uniform(.8, 1.1); f.shade(lambda P_, N_: np.ones((len(P_), 3))*tone); m.add(f); craft.turned(m, c-Z*.005, u, [(0, .014), (.012, .010)], P.fibre, 'rope', 5)
    return m


def hung_herbs(P, kind='leaf', seed=0):
    """A bunch tied by its stems, its zero at the hook, harvested where it hangs (items.json): 'leaf' a broad leaf, 'flower' a grey stem with violet heads, 'garlic' a plait of bulbs."""
    m = Mesh(); g = np.random.default_rng(seed+len(kind)); craft.rope(m, [(0, 0, 0), (0, 0, -.10)], .008, P.fibre, sides=4, tail=False)
    if kind == 'garlic':
        craft.rope(m, [(0, 0, -.08), (.01, 0, -.35), (0, .01, -.62)], .020, P.fibre, sides=5, tail=False)
        for i in range(13): a = i*2.4; r = g.uniform(.030, .042); c = arr(.042*math.cos(a), .042*math.sin(a), -.16-.036*i); u = craft.unit(arr(math.cos(a), math.sin(a), -.7)); q = Mesh(); craft.turned(q, c, u, [(-.02, .008), (.0, r*.7), (r*.6, r), (r*1.3, r*.7), (r*1.8, .006)], D, 'canvas', 7); q.shade(lambda P_, N_: np.ones((len(P_), 3))*np.array((1.1, 1.02, .95))*g.uniform(.85, 1.)); m.add(q)
        return m
    craft.turns(m, (0, 0, -.13), Z, .05, .05, 4, .007, P.fibre); green, tip = ((.24, .27, .12), (.30, .30, .15)) if kind == 'leaf' else ((.27, .28, .18), (.36, .24, .40))
    for i in range(22):
        a, sp = g.uniform(0, 6.28), g.uniform(.02, .11); l = g.uniform(.30, .46); d = arr(math.cos(a), math.sin(a), 0); L_ = [arr(0, 0, -.10)+d*.012, arr(0, 0, -.10-l*.4)+d*sp*.5, arr(0, 0, -.10-l)+d*sp]; ribbon(m, L_, .012, d, np.array(green)*g.uniform(.7, 1.2), g.random())
        for t in (.55, .72, .88, 1.) if kind == 'leaf' else (.80, .90, 1.):
            c = arr(0, 0, -.10-l*t)+d*sp*t; b = g.uniform(0, 6.28); e = arr(math.cos(b), math.sin(b), -g.uniform(.4, 1.1))*(.085 if kind == 'leaf' else .030); ribbon(m, [c, c+e*.5, c+e], .040 if kind == 'leaf' else .026, arr(-e[1], e[0], .3), np.array(tip)*g.uniform(.6, 1.25), g.random())
    return m


def panels(m, L, P, x0, x1, z0, z1, off=.115, tint=(.86, .40, .32), sides=(-1, 1), skip=()):
    """Framed panels between her ribs from z0 to z1 over the keel: a painted field in a moulded frame, bent to her side."""
    for i in range(math.ceil(x0/hull.STEP), math.floor(x1/hull.STEP)):
        a, b = i*hull.STEP+.13, (i+1)*hull.STEP-.13
        for s in sides:
            if (s, i) in skip: continue
            Zs = np.linspace(z0, z1, 5); f = lambda x, z, o=0.: L.skin(x, z, s, -(off+o)); W = np.array([[f(x, z) for x in (a, b)] for z in Zs]); st = P.trim; uv = np.stack(np.broadcast_arrays(np.linspace(0, (b-a)/st.metres, 2)[None], st.v('beam1', np.linspace(.05, .95, 5))[:, None]), -1); m.grid(st.mat, W, uv, np.ones((5, 2, 1))*np.array(tint)*1.1, True, back=s < 0)
            for z in (z0, z1): craft.member(m, f(a-.05, z, .02), f(b+.05, z, .02), .05, .075, st, 'edge', arris=.010, up=L.normal((a+b)/2, z, s), col=1.05)
            for x in (a, b): craft.bent(m, [f(x, z, .02) for z in Zs], .07, .05, st, 'edge', up=(1, 0, 0), arris=.010, col=1.0)
    return m


def grating(P, l=1.5, w=1.1):
    """A hatch grating let into a floor, its top a finger over the boards; z = 0 is the floor."""
    m = Mesh()
    for s in (-1, 1): timber(m, (-l/2-.05, s*(w/2+.03), .015), (l/2+.05, s*(w/2+.03), .015), .10, .07, P.trim, seed=s+2, arris=.008); timber(m, (s*(l/2+.03), -w/2, .013), (s*(l/2+.03), w/2, .013), .10, .066, P.trim, seed=s+5, arris=.008)
    m.quad(P.trim.mat, (-l/2, -w/2, .002), (l/2, -w/2, .002), (l/2, w/2, .002), (-l/2, w/2, .002), [(0, float(P.trim.v('edge', .5)))]*4, .05)
    for x in np.linspace(-l/2+.07, l/2-.07, round(l/.13)): timber(m, (x, -w/2, .014), (x, w/2, .014), .045, .03, P.trim, seed=1, arris=.003)
    for y in np.linspace(-w/2+.07, w/2-.07, round(w/.13)): timber(m, (-l/2, y, .018), (l/2, y, .018), .045, .03, P.trim, seed=2, arris=.003)
    return m


def staves(m, prof, st, n=14, seed=0):
    """A cooper's work: n staves on end, the grain running up each, a dark joint between, no two of one tone."""
    g = np.random.default_rng(seed+31); H = arr(*[q[0] for q in prof]); R_ = arr(*[q[1] for q in prof])
    for i in range(n):
        a, b = i*math.tau/n, (i+1)*math.tau/n; w = (b-a)*.13; A = ((a, .985), (a+w, 1.), (b-w, 1.), (b, .985)); u0, row, t = g.random(), f'board{int(g.integers(4))}', g.uniform(.66, .98); W = [[(r*k*math.cos(q), r*k*math.sin(q), h) for h, r in zip(H, R_)] for q, k in A]
        m.grid(st.mat, W, np.stack(np.broadcast_arrays((u0+H/st.metres)[None], st.v(row, arr(.10, .25, .75, .90))[:, None]), -1), t*arr(.38, .95, 1., .42)[:, None]*np.ones((4, len(H))), True, flip=True)


def keg(P, h=.72, r=.27, lying=False, seed=0, tap=False):
    """A small cask of ship's oak in iron hoops, standing on its head, or lying along x with its bilge on z = 0."""
    m = Mesh(); q = Mesh(); prof = [(0, r*.84), (h*.12, r*.90), (h*.3, r*.98), (h*.5, r), (h*.7, r*.98), (h*.88, r*.90), (h, r*.84)]; staves(q, prof, O, 14, seed); R = lambda z: np.interp(z, *zip(*prof))
    for z in (.045*h, .27*h, .73*h, .955*h): craft.turned(q, (0, 0, z-.014), Z, [(0, R(z)+.001), (.003, R(z)+.007), (.025, R(z)+.007), (.028, R(z)+.001)], P.metal, 'strap', 14, cap=False)
    for z, s in ((h-.035, 1), (.035, -1)): A = np.linspace(0, math.tau, 13)[:-1]; pts = [(r*.82*math.cos(a), r*.82*math.sin(a), z) for a in A]; m2 = [(.2+p[0]/2, float(O.v('beam1', .5+p[1]/(2*r)*.9))) for p in pts]; q.poly(O.mat, pts if s > 0 else pts[::-1], m2 if s > 0 else m2[::-1], .72)
    if tap: craft.turned(q, (r*.0, .10, h-.03), Z, [(0, .02), (.08, .018), (.09, .028), (.12, .02)], O, 'edge', 6)
    m.add(pose(q, 0, math.pi/2, at=(-h/2, 0, r)) if lying else q); m.solid((0, 0, r if lying else h/2), (h, 2*r, 2*r) if lying else (2*r, 2*r, h)); return m


def keg_counter(P, l=2.0, w=.66, h=1.0, name=None, seed=0):
    """A counter of a hatch cover on casks, a lost ship's name hung on its front by two chains. Its front looks to -y, its back is at y = 0."""
    m = Mesh(); n = max(2, round(l/.72)); hk = h-.07
    for i in range(n): m.add(keg(P, hk, .30, seed=i+seed), ((i-(n-1)/2)*(l-.62)/max(1, n-1), -w/2, 0), i*1.3)
    for i in range(4): plank(m, (-l/2, -(i+.5)*w/4+.02, h-.028), (l/2, -(i+.5)*w/4+.02, h-.028), w/4+.008, .056, O, seed=i+seed, col=1.)
    for x in (-l/2+.10, l/2-.10): craft.member(m, (x, .03, h+.002), (x, -w-.01, h+.002), .075, .010, P.metal, 'strap', arris=.002); timber(m, (x, .0, h-.085), (x, -w+.02, h-.085), .09, .06, P.trim, seed=2)
    if name is not None:
        nw = min(1.7, l*.78); plank(m, (-nw/2-.05, -w+.0, h*.60), (nw/2+.05, -w+.0, h*.60), .045, nw*.125+.06, P.trim, seed=5); nameboard(m, name, (0, -w-.03, h*.60), (1, 0, 0), Z, (0, -1, 0), nw)
        for s in (-1, 1): craft.chain(m, [(s*nw*.42, -w-.035, h*.60+nw*.055), (s*nw*.42, -w-.005, h-.06)], P.metal, 'bar', .05, .006)
    m.solid((0, -w/2, h-.03), (l, w+.03, .06)); m.solid((0, -w/2, hk/2), (l-.1, .5, hk)); return m


# ------------------------------------------------------------------------------------------------ on her sides
def port(L, P, x, q, side, w=.62, high=.52, lid=62, lit=True):
    """A square port in her side with its lid propped up, a lit pane set deep behind it (or none): (Mesh, Hole, the middle of the light). In the ship's own metres."""
    m = Mesh(); z0 = float(L.z(x, q)); a = L.skin(x, z0, side, .02); n = L.normal(x, z0, side); u = arr(1, 0, 0); v = craft.unit(np.cross(n, u)*side); v = v if v[2] > 0 else -v; k = lambda i, j, o=0.: a+u*i*w/2+v*j*high/2+n*o
    if lit: pane(m, P, a-n*.07, u, v, n, w, high, sill=False)
    else: m.quad(P.trim.mat, *([k(-1, -1, -.12), k(1, -1, -.12), k(1, 1, -.12), k(-1, 1, -.12)] if np.cross(u, v) @ n > 0 else [k(-1, 1, -.12), k(1, 1, -.12), k(1, -1, -.12), k(-1, -1, -.12)]), [(0, float(P.trim.v('edge', .5)))]*4, .06)
    for p, q_, up in ((k(-1.1, -1), k(-1.1, 1), u), (k(1.1, -1), k(1.1, 1), u), (k(-1.25, 1.12), k(1.25, 1.12), v), (k(-1.25, -1.12), k(1.25, -1.12), v)): craft.member(m, p+n*.01, q_+n*.01, .09 if up is u else .15, .15 if up is u else .09, P.trim, 'beam1', arris=.010, up=n if up is u else v, col=.85*P.tone)
    t = math.radians(lid); d = -v*math.cos(t)+n*math.sin(t); h0 = k(0, 1.12, .10); nn = craft.unit(np.cross(u, d)); nn = nn if nn[2] > 0 else -nn
    for i in range(3): c = h0+d*(high+.06)*(i+.5)/3; plank(m, c-u*(w/2+.07), c+u*(w/2+.07), (high+.06)/3-.006, .05, P.hull, seed=i+int(abs(x)*3), up=nn, col=(.80+.06*i)*P.tone)
    for s in (-1, 1): e = h0+u*s*w*.33; craft.member(m, e-d*.02+nn*.031, e+d*high*.96+nn*.031, .055, .010, P.metal, 'strap', arris=.002, up=nn); craft.turned(m, e-u*.035+nn*.02, u, [(0, .02), (.07, .02)], P.metal, 'bar', 6)
    craft.rope(m, [h0+d*(high)+u*w*.30+nn*.04, h0+v*.35+u*w*.30-n*.04], .010, P.fibre, sides=4, tail=False); craft.member(m, k(-.55, -1., .06), h0+d*high*.86-u*w*.25-nn*.03, .035, .035, P.trim, 'edge', arris=.004)
    return m, Hole(side, x-w/2-.02, x+w/2+.02, z0-(high/2+.02)*v[2], z0+(high/2+.02)*v[2]), a


def fender(P, l=.75, r=.12):
    """A rope fender on its lanyard: hung from z = 0."""
    m = Mesh(); craft.rope(m, [(0, 0, 0), (0, 0, -1.0)], .018, P.fibre, sides=5, tail=False); craft.turned(m, (0, 0, -1.0-l), Z, [(0, .03), (.05, r*.7), (.16, r), (l*.6, r*.95), (l-.12, r*.55), (l, .025)], P.fibre, 'rope', 9)
    [craft.bind(m, (0, 0, z), Z, r*k, 2, P.fibre, .014, 9) for z, k in ((-1.0-l*.42, .97), (-1.0-l*.80, .85), (-1.06, .30))]
    return m


def channel(m, L, P, xs, side, q=.80, top=None):
    """The shelf along her side that spreads the shrouds, with a pair of deadeyes and an iron plate for each foot in xs."""
    z = float(L.z(np.mean(xs), q)); Y = lambda x, o: L.skin(x, z, side, o); a, b = min(xs)-.35, max(xs)+.35; craft.bent(m, [Y(x, .22) for x in np.linspace(a, b, 5)], .40, .10, P.trim, 'beam0', up=Z, arris=.012, col=.85)
    for x in (a+.12, (a+b)/2, b-.12): craft.bent(m, [Y(x, .36)-Z*.07, Y(x, .22)-Z*.22, Y(x, .06)-Z*.45], .08, .10, P.trim, 'beam1', up=(1, 0, 0), arris=.008)
    for x in xs:
        p = Y(x, .33)+Z*.05; craft.member(m, Y(x, .33)-Z*.05, L.skin(x, z-.75, side, .03), .05, .014, P.metal, 'strap', arris=.002); out = []
        for k in (0, .42): craft.turned(m, p+Z*(k+.09)-arr(.0, side*.03, 0), (0, side, 0), [(0, .07), (.01, .085), (.05, .085), (.06, .07)], P.trim, 'end', 9); out.append(p+Z*(k+.09))
        for d in (-.04, 0, .04): craft.rope(m, [out[0]+arr(d, 0, .05), out[1]+arr(d, 0, -.05)], .008, P.fibre, sides=3, tail=False)
    return [L.skin(x, z, side, .33)+Z*.60 for x in xs]


def barnacles(m, at, seed=0, n=260, size=(.009, .026), clump=.085):
    """Shell on what has stood in the sea. at(g) -> (point, normal) of a place on the skin; they grow in clumps."""
    g = np.random.default_rng(seed); st = SALTW; k = 0
    while k < n:
        c, nrm = at(g); nrm = craft.unit(np.asarray(nrm, float)); u = craft.unit(np.cross(nrm, Z)); v = np.cross(nrm, u)
        for _ in range(int(g.integers(35, 95))):
            r = g.uniform(*size); p = np.asarray(c, float)+u*g.normal(0, clump)+v*g.normal(0, clump*.6)-nrm*.01; t = g.uniform(0, 6.28); B = [p+(u*math.cos(t+i*math.tau/5)+v*math.sin(t+i*math.tau/5))*r for i in range(5)]; tip = p+nrm*r*g.uniform(.8, 1.3); col = (np.array((1.18, 1.10, .94)) if g.random() < .72 else np.array((.40, .43, .50)))*g.uniform(.6, 1.05); w = float(st.v('edge', .5)); k += 1
            m.tris(st.mat, [np.array([B[i], B[(i+1) % 5], tip]) for i in range(5)], [np.array([(.1, w), (.12, w), (.11, w+.004)])]*5, np.broadcast_to(np.array([col*.7, col*.7, col]), (5, 3, 3)))
    return m


def growth(m, at, seed=0, n=40, big=.16):
    """The mat that the sea leaves on a hull: short weed pressed to the planks, dense at its middle, shell among it. at(g) -> (point, normal)."""
    g = np.random.default_rng(seed+5)
    for i in range(n):
        c, nr = at(g); c, nr = np.asarray(c, float), craft.unit(np.asarray(nr, float)); u = craft.unit(np.cross(nr, Z)); v = np.cross(nr, u); v = v if v[2] > 0 else -v; s = big*g.uniform(.6, 1.6); tone = np.array(((.075, .10, .045), (.10, .10, .05), (.06, .075, .04))[int(g.integers(3))])
        for _ in range(int(9+80*s)):
            p = c+u*g.normal(0, s)+v*g.normal(0, s*.45); d = -v*g.uniform(.6, 1.)+u*g.normal(0, .55); l = g.uniform(.05, .17); ribbon(m, [p+nr*.004, p+d*l*.5+nr*g.uniform(.012, .030), p+d*l+nr*.008], g.uniform(.016, .034), nr, tone*g.uniform(.6, 1.4), g.random(), both=False)
    barnacles(m, at, seed+1, n*14, (.008, .022), .07); return m


def hangcoil(m, p, n, P, r=.26, seed=0):
    """A coil of line hung over a pin on her side at p, n out of the planks."""
    g = np.random.default_rng(seed); p, n = np.asarray(p, float), craft.unit(np.asarray(n, float)); u = craft.unit(np.cross(Z, n)); craft.turned(m, p-n*.03, n, [(0, .028), (.16, .022), (.17, .032), (.20, .026)], P.trim, 'beam1', 7)
    for k in range(8): e = 1+.09*g.normal(); A = np.linspace(0, math.tau, 17); craft.rope(m, [p+n*(.035+.017*k)+u*r*.62*e*math.sin(a)+Z*(-r*1.35*e*(1-math.cos(a))+.02) for a in A], .017, P.fibre, sides=5, tail=False)
    craft.turns(m, p+n*.10-Z*r*.6, Z, .17, .12, 4, .015, P.fibre)


def bale(P, w=.95, d=.6, h=.5, row='tarred', seed=0):
    """A bale of hides or cloth corded for the hold, too big for one back: slumped, creased, its cords biting in."""
    m = Mesh(); g = np.random.default_rng(seed); nx, na = 13, 17; A = np.linspace(0, math.tau, na); X = np.linspace(-1, 1, nx); sq = lambda q: math.copysign(abs(q)**.45, q); cord = np.array([min(abs(x-q) for q in (-.5, .5)) for x in X]); rows_ = []
    for x, c in zip(X, cord): k = (1-abs(x)**7*.30)*(1-.10*math.exp(-(c/.07)**2)); rows_.append([(x*w/2, sq(math.cos(a))*d/2*k*(1+.035*math.sin(3*a+x*4+seed)), h/2+sq(math.sin(a))*h/2*k*(1+.05*math.sin(5*a-x*6+seed)*(math.sin(a) > -.5))) for a in A])
    grid_cloth(m, np.transpose(np.array(rows_), (1, 0, 2)), row, (.80+.16*np.sin(A*5+seed))[:, None]*(.72+.28*np.clip(cord/.12, 0, 1))[None], g.random(), 1.6, flip=False)
    for e, i in ((-1, 0), (1, nx-1)): Q = np.array(rows_[i])[:-1]; Q = Q if e > 0 else Q[::-1]; m.poly(D.mat, Q, [(.2+p[1]/3, float(D.v(row, .5+p[2]*.2-.1))) for p in Q], .72)
    for q in (-.5, .5): i = int(np.argmin(np.abs(X-q))); craft.rope(m, [np.array(p)*[1, 1.012, 1.012] for p in rows_[i]], .013, P.fibre, sides=5, tail=False)
    craft.rope(m, [(-w*.49, -d*.0, h*.99), (-w*.2, .02, h*1.0), (w*.2, -.02, h*1.0), (w*.49, 0, h*.99)], .013, P.fibre, sides=5, tail=False); m.solid((0, 0, h/2), (w, d, h)); return m


def patch(m, L, P, x, q, side, w=1.1, rows=3, seed=0, wood=None):
    """Planks nailed over a hole: unlike lengths, a pin in every corner."""
    g = np.random.default_rng(seed); st = wood or (O if P.hull is TARW else TARW); step = .245/(L.D+L.B*.38)
    for k in range(rows):
        a, b = x-w/2+g.uniform(-.12, .10), x+w/2+g.uniform(-.10, .14); qq = q+k*step; z0, z1 = (float(L.z(v, qq)) for v in (a, b)); n = L.normal(x, float(L.z(x, qq)), side); A, B = L.skin(a, z0+g.uniform(-.03, .03), side, .045), L.skin(b, z1+g.uniform(-.03, .03), side, .045); plank(m, A, B, .24, .05, st, seed=int(g.integers(99)), up=n, col=g.uniform(.8, 1.05))
        for e in (.06, .94):
            for o in (-.07, .07): p = A+(B-A)*e+craft.unit(np.cross(n, B-A))*o; craft.pin(m, p+n*.01, p+n*.032, .013, P.metal, 'worn', 5, (False, True))
    return m


# ------------------------------------------------------------------------------------------------ on the shore
def oars(P, n=4, l=3.2, lean=.32, seed=0):
    """Oars and a boat hook leaning on a wall at y = 0, blades up."""
    m = Mesh(); g = np.random.default_rng(seed)
    for i in range(n):
        x = (i-(n-1)/2)*.17+g.uniform(-.04, .04); k = l*g.uniform(.82, 1.); y0 = -k*lean*g.uniform(.9, 1.1); a, b = arr(x+g.uniform(-.1, .1), y0, .02), arr(x+g.uniform(-.12, .12), -.05, math.sqrt(k*k-y0*y0)); d = craft.unit(b-a); works.pole(m, a, b-d*.7, .030, SALTW, seed=i, taper=.9, sides=6)
        if i == n-1: craft.bent(m, [b-d*.75, b-d*.45, b-d*.40+arr(.12, 0, -.02), b-d*.52+arr(.17, 0, 0)], .03, .025, P.metal, 'bar', up=(0, 1, 0), arris=.004); craft.member(m, b-d*.55, b-d*.18, .03, .025, P.metal, 'bar', arris=.004, taper=.3)
        else: craft.member(m, b-d*.78, b, .19, .028, SALTW, f'board{i % 4}', arris=.006, up=(0, 1, .2), taper=.80, col=1.1)
    m.solid((0, -l*lean/2, l*.35), (n*.18, l*lean, l*.7)); return m


def stack_planks(P, l=3.2, n=14, wide=4, seed=0, st=None):
    """Salvaged plank stacked on two bearers, no two of a length."""
    m = Mesh(); g = np.random.default_rng(seed); st = st or P.deck
    for x in (-l*.3, l*.3): timber(m, (x, -wide*.15, .05), (x, wide*.15, .05), .12, .14, P.trim, seed=3)
    for i in range(n): k = i//wide; a = l*g.uniform(.72, 1.05)/2; y = (i % wide-(wide-1)/2)*.27+g.uniform(-.03, .03); x = g.uniform(-.2, .2); t = g.uniform(-.03, .03); plank(m, (x-a, y-t, .15+k*.068), (x+a, y+t, .15+k*.068), .25, .06, st if g.random() < .7 else SALTW, seed=i+seed, col=g.uniform(.72, 1.02))
    m.solid((0, 0, .12+.034*n/wide), (l*.9, wide*.27, .24+.068*n/wide)); return m


def crabpot(P, r=.36, seed=0):
    """A crab pot: bent hoops on a plank floor, netted, a rope and a float."""
    m = Mesh(); [plank(m, (-r*1.3, y, .03), (r*1.3, y, .03), .15, .03, SALTW, seed=i) for i, y in enumerate((-r*.62, 0, r*.62))]
    for x in (-r*1.2, 0, r*1.2): craft.rope(m, [(x, r*.9*math.cos(a), .05+r*1.15*math.sin(a)) for a in np.linspace(0, math.pi, 9)], .013, SALTW, 'edge', 5, tail=False)
    for a in (.25, 1.0, math.pi/2, math.pi-1.0, math.pi-.25): works.pole(m, (-r*1.25, r*.9*math.cos(a), .05+r*1.15*math.sin(a)), (r*1.25, r*.9*math.cos(a), .05+r*1.15*math.sin(a)), .010, SALTW, sides=4)
    A = np.linspace(0, math.pi, 9); m.grid(NET, [[(x, r*.92*math.cos(a), .05+r*1.17*math.sin(a)) for a in A] for x in (-r*1.2, 0, r*1.2)], np.stack(np.broadcast_arrays(np.linspace(0, 1, 3)[:, None]*1.4, (A*.5)[None]), -1), .9, True)
    for x in (-r*1.2, r*1.2): m.poly(NET, [(x, r*.9*math.cos(a), .05+r*1.15*math.sin(a)) for a in A], [(.5+.5*math.cos(a), math.sin(a)*.6) for a in A], .85); m.poly(NET, [(x, r*.9*math.cos(a), .05+r*1.15*math.sin(a)) for a in A[::-1]], [(.5+.5*math.cos(a), math.sin(a)*.6) for a in A[::-1]], .85)
    g = np.random.default_rng(seed); craft.rope(m, craft.smooth_path([(r*1.2, 0, .3), (r*1.7, .1, .03), (r*1.9, .5, .02), (r*1.4, .75, .02)], .15), .012, P.fibre, sides=4); craft.turned(m, (r*1.35, .78, .06), (1, .3, 0), [(0, .03), (.03, .065), (.12, .065), (.15, .03)], SALTW, 'edge', 7, col=1.45); m.solid((0, 0, r*.55), (2.4*r, 1.8*r, 1.1*r)); return m


def wrack(ground, xs, seed=0, w=.9, stuff=1.):
    """The tide's line: strap weed in heaps, twigs and a branch or two along a line of points (x, y). ground(x, y): the sand's height there."""
    m = Mesh(); g = np.random.default_rng(seed); P_ = [np.asarray(p, float) for p in xs]
    for a, b in zip(P_, P_[1:]):
        L = np.linalg.norm(b-a); u = (b-a)/L; v = arr(-u[1], u[0])
        for _ in range(int(L*5.2*stuff)):          # heaps of strap weed, brown and wet, thrown one over another
            c = a+u*g.uniform(0, L)+v*g.normal(0, w*.26); big = g.uniform(.14, .34); tone = np.array(((.24, .15, .08), (.17, .16, .07), (.13, .10, .06))[int(g.integers(3))])
            for _ in range(int(8+21*big)):
                t = math.atan2(u[1], u[0])*(g.random() < .5)+g.uniform(0, 6.28); q = c+v*g.normal(0, big*.5)+u*g.normal(0, big*.8); ln = g.uniform(.18, .5); bend = g.normal(0, 1.6); wd = g.uniform(.016, .036); hh = .55*big*math.exp(-((q-c) @ (q-c))/(big*big))*g.uniform(.3, 1); line = [q]
                for k in range(5): t += bend/5+g.normal(0, .35); line.append(line[-1]+arr(math.cos(t), math.sin(t))*ln/5)
                ribbon(m, [(*p, ground(*p)+.012+hh*(1-k/5)**.8+.012*g.random()) for k, p in enumerate(line)], wd, (0, 0, 1), tone*g.uniform(.6, 1.25), g.random(), both=False)
        for _ in range(int(L*1.6*stuff)):
            c = a+u*g.uniform(0, L)+v*g.normal(0, w*.4); t = g.uniform(0, 6.28); l = g.uniform(.25, .9); d = arr(math.cos(t), math.sin(t))*l; e = c+d; craft.bent(m, [(*c, ground(*c)+.02), (*(c+d*.5+v*.04), ground(*(c+d*.5))+.05), (*e, ground(*e)+.02)], .03, .028, SALTW, 'edge', arris=0, taper=.4, col=g.uniform(.6, 1.1))
    return m


def branch(seed=0, l=2.6, r=.11):
    """A driftwood limb, bark gone, forked and knotted, half sunk: along x."""
    m = Mesh(); g = np.random.default_rng(seed)
    def limb(A, r0, r1, k):
        C = np.array(craft.smooth_path(A, .14)); t = np.linspace(0, 1, len(C)); C[1:-1] += g.normal(0, r0*.10, (len(C)-2, 3)); W = (r0+(r1-r0)*t)*(1+.12*np.sin(t*17+k)+.10*g.normal(size=len(C))); W[-1] = r1*.3; loft(m, SALTW, C, W, W*g.uniform(.8, 1.), (0, 0, 1), 8, 'beam0', np.clip(1.02+.16*np.sin(t*11+k), .7, 1.15)); return C
    C = limb([(-l/2, 0, -.05), (-l*.25, g.uniform(-.25, .25), .12), (l*.15, g.uniform(-.25, .3), .10), (l*.5, g.uniform(-.35, .35), .30)], r, r*.38, 0)
    for i, (f, s) in enumerate(((.38, 1), (.58, -1), (.76, 1))): a = C[int(f*(len(C)-1))]; q = g.uniform(.5, 1.); limb([a, a+arr(.22, s*.22, .16)*q, a+arr(.50, s*.40, .22+.1*g.random())*q, a+arr(.80, s*.46, .20)*q], r*.45, r*.10, i+1)
    for f in g.uniform(.1, .8, 4): a = C[int(f*(len(C)-1))]; u = craft.unit(arr(g.normal(0, .3), g.choice((-1, 1)), g.uniform(.2, 1.))); craft.turned(m, a+u*r*.5, u, [(0, r*.42), (r*.6, r*.26), (r*1.1, r*.18), (r*1.25, r*.04)], SALTW, 'end', 6)
    m.hull([p+arr(0, q, w) for p in C[::4] for q in (-r, r) for w in (-r, r)]); return m


def sawhorse(P, l=1.0, h=.72):
    m = Mesh(); timber(m, (-l/2, 0, h), (l/2, 0, h), .12, .14, P.trim, seed=2)
    for x in (-1, 1): [timber(m, (x*l*.36, 0, h-.04), (x*l*.46, s*.28, 0), .08, .07, P.trim, seed=s+3) for s in (-1, 1)]; plank(m, (x*l*.415, -.15, h*.42), (x*l*.415, .15, h*.42), .035, .12, P.deck, seed=1)
    m.solid((0, 0, h/2), (l, .4, h)); return m


def tub(P, r=.34, h=.38, fill=None, seed=0):
    """Half a cask: a wash tub, a quench tub or, filled with earth, a bed for a fern. fill: a colour or None."""
    m = Mesh(); staves(m, [(0, r*.86), (h*.5, r*.95), (h, r)], O, 14, seed); craft.turned(m, (0, 0, h), (0, 0, -1), [(0, r), (.002, r-.03), (h*.4, r-.05)], O, 'edge', 14, col=.6, cap=False); [craft.turned(m, (0, 0, z), Z, [(0, r*.86+z/h*r*.14+.002), (.004, r*.87+z/h*r*.14+.008), (.036, r*.87+z/h*r*.14+.008), (.04, r*.87+z/h*r*.14+.002)], P.metal, 'strap', 14, cap=False) for z in (.05, h-.10)]
    A = np.arange(12)*math.tau/12; c = fill if fill is not None else (.10, .12, .11); m.poly(O.mat, [((r-.045)*math.cos(a), (r-.045)*math.sin(a), h*.78) for a in A], [(.1+.1*math.cos(a), float(O.v('edge', .5))) for a in A], np.array(c)); m.solid((0, 0, h/2), (2*r, 2*r, h)); return m

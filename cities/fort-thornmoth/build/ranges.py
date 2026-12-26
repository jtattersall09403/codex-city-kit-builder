"""The four ranges under red tile: the Legion's plan and lower walls, the settlers' upper walls, the keepers' porches, shutters and reed."""
import math
import numpy as np
import shapely as sh
import plan, carpentry
from kit import *
from masons import *
from fittings import *
from gates import tilt, unlit

STY = {          # what each part of a range is made of, and what it does toward the court: (window places, their kind)
    'MothBarracks.0': dict(low='bond', high='mud', win=(.17, .83), up=(.2, .5, .8), lit=(1,), shut=(0,)), 'MothBarracks.1': dict(low='rubble', win=(.2, .82), lit=(0,), shut=(1,)),
    'MothCaptain.0': dict(low='bond', win=(.18, .84), lit=(), shut=(1,)), 'MothCaptain.1': dict(low='bond', high='bond', win=(.18, .82), up=(.3, .7), lit=(1,), shut=()),
    'MothBond.0': dict(low='bond', high='rubble', win=(.16, .84), up=(.25, .75), lit=(), shut=(), bars=True), 'MothBond.1': dict(low='bond', win=(.18, .82), lit=(1,), shut=(), bars=True),
    'MothArms.0': dict(low='rubble', win=(.2, .82), lit=(0,), shut=(0,)), 'MothArms.1': dict(low='bond', high='mud', win=(.2, .82), up=(.28, .72), lit=(0,), shut=(1,))}


def one(l, r):
    """One lot: (mesh, its door's place)."""
    m = Mesh(); S = STY[l['id']]; q = np.array(l['poly'], float); b, e = l['base'], l['eave']; two = l['storeys'] == 2; k0 = l['doors'][0]['edge']; z1 = l['floor']+l['storey_m']; other = [v for v in LOTS if v['block'] == l['block'] and v['id'] != l['id']][0]; oq = np.array(other['poly']); door = None
    for k in range(4):
        a, c = q[k], q[(k+1) % 4]; mid = (a+c)/2; party = bool(np.min(np.abs(oq[:, 0]-mid[0])) < .01 and abs(a[0]-c[0]) < .01); out = np.array([(c-a)[1], -(c-a)[0]])/np.hypot(*(c-a)); court = k == k0; back = abs(a[1]-c[1]) < .01 and not court; z0 = other['eave']-.1 if party else (WALK-.2 if back and two else b-.35)
        if party and not two: continue
        if back and not two: z0 = e-.9
        f = Face([*a, z0], [*c, z0], [*a, e], [*c, e]); tn = weather(b, e); h = lambda z: z-z0; hs = []; hu = []
        if court:
            s = f.L/2; d = outline('round', s, h(l['floor']), 1.2, 2.2, 4); hs.append(d); opening(m, f, d, .32, 'ashlar', back=False, col=.8, proud=.07); band(m, f, d, .30, .07, 'ashlar', (0, .13)); door = (f.at(s, h(l['floor']), -.16), f.yaw(), l['id'], l['doors'][0]['id']); m.box('ashlar', [*f.at(s, 0, .22)[:2], b-.2], (1.75, .62, l['floor']-b+.2), f.yaw(), .8, .9, 'b'); m.quad('ashlar', *f.at([s-.6, s+.6, s+.6, s-.6], h(l['floor'])+.004, [.0, .0, -.4, -.4]), None, .62)
            for i, x in enumerate(S['win']): window(m, f, f.L*x, h(l['floor']+1.05), i in S['lit'], i in S['shut'], S.get('bars'), hs)
            if two: [window(m, f, f.L*x, h(z1+.75), i in S['lit'], i in S['shut'] and i != 0, False, hu, .8, 1.3) for i, x in enumerate(S['up'])]
        elif two and not back and not party: window(m, f, f.L*.45, h(z1+.8), False, False, False, hu, .7, 1.2)
        elif two and party: window(m, f, f.L*.32, h(z1+1.5), True, False, False, hu, .7, 1.1) if False else None
        elif not back: window(m, f, f.L*.4, h(l['floor']+1.2), True, False, S.get('bars'), hs, .7, 1.2)
        low = min(h(z1), f.H); mat = S['low']; pt = [patch(f, f.L*r.choice([.33, .68]), h(b)+.75, 1.5, 1.3, r)] if mat == 'bond' and court and False else []
        if low > .1:
            for s0, s1 in zip(cuts(f.L, 4), cuts(f.L, 4)[1:]):
                for h0, h1 in ((0, h(b)+1.2), (h(b)+1.2, low)):
                    if h1-max(h0, 0) > .05: panel(m, f, mat, hs, max(h0, 0), h1, s0, s1, tn)
        if two and f.H > low+.05:
            hi = S['high']; h0 = max(low, 0)
            if hi == 'mud':          # posts and rails of river timber, mud brick between, its coat worn
                X = np.linspace(0, f.L, max(2, round(f.L/1.9))+1); panel(m, f, 'reed', hu, h0, f.H, tint=lambda V: tn(V)) if False else coat(m, f, hu, h0, f.H, tn)
                for x in X: beam(m, f.at(min(max(x, .1), f.L-.1), h0, .02), f.at(min(max(x, .1), f.L-.1), f.H, .02), .17, .14, .85, ends=False) if not any(o[:, 0].min()-.12 < x < o[:, 0].max()+.12 for o in hu) else None
                [beam(m, f.at(-.05, y, .03), f.at(f.L+.05, y, .03), .16, .20, .8) for y in (h0+.08, f.H-.12)]
            else: [panel(m, f, hi, hu, h0, f.H, s0, s1, tn) for s0, s1 in zip(cuts(f.L, 4), cuts(f.L, 4)[1:])]
            if hi != 'mud' and not party: v = [f.at(x, h0+j, .07) for x, j in ((-.06, -.08), (f.L+.06, -.08), (f.L+.06, .1), (-.06, .1))]; m.quad('ashlar', *v, None, .95); m.quad('ashlar', v[3], v[2], f.at(f.L, h0+.1), f.at(0, h0+.1), None, .9)
        if mat == 'bond' and not party and not back: quoins(m, f, (0, 1), max(0, h(b)), min(low, f.H), r)
        elif not back and not party: quoins(m, f, (0,) if (k+1) % 4 else (1,), max(0, h(b)), min(low, f.H), r)
    over = .62; Q = q.copy(); wall = 1 if l['poly'][0][1] > -30 else -1; yb = max(q[:, 1]) if wall > 0 else min(q[:, 1]); Q[np.abs(Q[:, 1]-yb) < .01, 1] -= wall*(over-.12)
    if l['id'] in ('MothBond.1', 'MothArms.0'): g = 1 if q[:, 0].mean() < -245 else -1; xb = (g*q[:, 0]).max()*g; Q[np.abs(Q[:, 0]-xb) < .01, 0] -= g*(over-.12)          # the eave is cut back where the smith's roof stands between the two houses
    sec = lambda d: d*.60; top, R = roof(m, Q, e, sec, 'tile', over, (), (0., 9.), 0., tails=1.75, thick=.16, soffit='spar', col=r.uniform(.88, 1.02))
    rolls(m, Q, e, sec, over, col=.95)
    for a, c in ridges(Q, (), over, sec, e):
        if math.dist(a, c) > .3: bedded(m, a, c)
    c = q.mean(0); m.solid((*c, (b+e)/2), (abs(np.ptp(q[:, 0])), abs(np.ptp(q[:, 1])), e-b)); return m, door


def coat(m, f, holes, h0, h1, tn):
    """The keepers' mud wall on any face, in the coat's own rows of .36 m, cut round its openings."""
    from shapely.geometry import Polygon, box
    H = sh.union_all([Polygon(o) for o in holes]) if holes else Polygon(); V = lambda t: REED.v('cane', .97-.94*t); g = np.random.default_rng(abs(int(f.at(0, 0)[0]*7+f.at(0, 0)[1]*13+f.L*100)))
    def lay(x0, y0, x1, y1, uv, c):
        for p in sh.get_parts(box(x0, y0, x1, y1).difference(H)):
            if p.geom_type != 'Polygon' or p.area < .004: continue
            q = np.array(sh.geometry.polygon.orient(p).exterior.coords)[:-1]; m.poly('reed', f.at(q[:, 0], q[:, 1]), uv(q[:, 0], q[:, 1]), tn(f.at(q[:, 0], q[:, 1]))*c*np.array([1.05, 1., .9]))
    foot = min(h0+.36, h1); u = g.uniform(0, 1); lay(0, h0, f.L, foot, lambda x, y: np.column_stack((u+x/2, [V((t-h0)/.36) for t in y])), .95)          # the coat has fallen from the lowest courses, where the rain splashes
    n = max(1, round((h1-foot)/.9)); k = max(1, round(f.L/.8)); w, t = f.L/k, max(h1-foot, .01)/n; far_ = g.integers(0, 2)
    for i in range(k):          # above them one skin of river mud, trowelled on
        for j in range(n):
            if h1-foot < .05: continue
            a, b = (.605, .660) if (i+far_) % 2 else (.660, .605); lay(i*w, foot+j*t, (i+1)*w, foot+(j+1)*t, lambda x, y, i=i, j=j, a=a, b=b: np.column_stack((a+(b-a)*(x/w-i), [V(.25+.70*(s if j % 2 else 1-s)) for s in (y-foot)/t-j])), 1.)


def window(m, f, s, y, lit, shut, bars, hs, w=.85, t=1.35):
    o = outline('round', s, y, w, t, 2); hs.append(o); opening(m, f, o, .3, 'ashlar', rect=lambda uv: cell(OPEN['win_grille'], uv), proud=.05); lit or bars or unlit(m); band(m, f, o, .16, .05, 'ashlar', (0, .08)); c = f.at(s, y, .05); m.box('ashlar', [*c[:2], c[2]-.13], (w+.42, .3, .13), f.yaw(), .9, .9)
    if bars: [m.beam('metal', f.at(x, y, -.06), f.at(x, y+t-.05-.3*abs(x-s)/w, -.06), .035, .035, .6) for x in np.linspace(s-w/2+.12, s+w/2-.12, 4)]
    if shut: tilt(m, f, s, y, w+.12, t-.02)


LOTS = [l for k in plan.FORT for l in plan.buildings()[k]['lots']]


def porch(m, l, s0, s1, d=2.0, seed=0, thatch=True):
    """The keepers' lean-to on a range's court side: reed on poles bound with cord, over a bench or a store of wood."""
    q = np.array(l['poly'], float); k = l['doors'][0]['edge']; a, c = q[k], q[(k+1) % 4]; u = (c-a)/np.hypot(*(c-a)); n = np.array([u[1], -u[0]]); P = lambda s, e, z: np.array([*(a+u*s+n*e), Z+z]); hi, lo = 3.05, 2.25; N = max(2, round((s1-s0)/2.3)+1)
    for s in np.linspace(s0, s1, N): m.box('ashlar', P(s, d, -.1), (.36, .36, .3), 0, .85, .85, 'b'); trunk(m, P(s, d, .18), P(s, d, lo+.02), .09, .08, .9, bend=.02); trunk(m, P(s, -.05, hi-.1), P(s, d+.25, lo-.03), .07, .06, .8, cap=False); bind(m, P(s, d, lo-.12), (0, 0, 1), .2, 4, .018); m.solid(P(s, d, 1.2), (.24, .24, 2.4))
    trunk(m, P(s0-.3, d, lo), P(s1+.3, d, lo), .075, .065, .85); g = np.random.default_rng(seed); K = 3; X = np.linspace(s0-.4, s1+.4, max(2, round((s1-s0+.8)/.6))+1); va, vb = REED.v('thatch', .02), REED.v('thatch', .98); slope = (hi-lo)/d; E = np.linspace(d+.45, 0, K+1)
    nn = np.array([*(n*slope), 1.]); nn /= np.linalg.norm(nn)
    for i in range(K):
        Dr = g.uniform(0, .12, len(X))
        for j_, (x0, x1) in enumerate(zip(X, X[1:])):
            dr = Dr[j_:j_+2]; y = lambda e: hi-e*slope+.12; f = g.uniform(0, 1); t = g.uniform(.84, 1.08); L = (E[i]-E[i+1])*.6; Q = [P(x0, E[i]+dr[0], y(E[i]+dr[0]))+nn*.13, P(x1, E[i]+dr[1], y(E[i]+dr[1]))+nn*.13, P(x1, E[i+1], y(E[i+1])), P(x0, E[i+1], y(E[i+1]))]; B = [Q[0]-nn*.15, Q[1]-nn*.15]; uv = [(f, va), (f, vb), (f+L, vb), (f+L, va)]; fl = np.cross(Q[1]-Q[0], Q[3]-Q[0])[2] > 0; o = slice(None) if fl else slice(None, None, -1)
            m.quad('reed', *Q[o], uv[o], [t, t, t*.62, t*.62][o]); lip = [B[0], B[1], Q[1], Q[0]]; m.quad('reed', *lip[o], [(f, va), (f, vb), (f+.05, vb), (f+.05, va)][o], t*.45); carpentry.fringe(m, Q[0], Q[1], Q[0]-Q[3]-[0, 0, .2], .40, nn, t, g)
    Q = [P(s0-.4, d+.45, lo-.1), P(s1+.4, d+.45, lo-.1), P(s1+.4, 0, hi+.06), P(s0-.4, 0, hi+.06)]; fl = np.cross(Q[1]-Q[0], Q[3]-Q[0])[2] < 0; W = (s1-s0+.8)/2; a_, b_ = REED.v('reed', .03), REED.v('reed', .97); M = max(1, round(W/1.1))
    for j in range(M): t0, t1 = j/M, (j+1)/M; q_ = [Q[0]+(Q[1]-Q[0])*t0, Q[0]+(Q[1]-Q[0])*t1, Q[3]+(Q[2]-Q[3])*t1, Q[3]+(Q[2]-Q[3])*t0]; uv = [(0, a_), (0, b_), (d/2, b_), (d/2, a_)]; m.quad('reed', *(q_ if fl else q_[::-1]), uv if fl else uv[::-1], .46)
    return P


def bench(m, P, s0, s1, e=.42):
    A, B = P(s0, e, 0), P(s1, e, 0); v = (B-A)[:2]; L = np.hypot(*v); v /= L; w = np.array([-v[1], v[0]]); boards(m, A[:2]-w*.2, v, w, L, .4, Z+.47, .2, .06, .9, int(s0*10)); [trunk(m, P(s, e, -.05), P(s, e, .42), .08, .08, .8, 5) for s in (s0+.25, s1-.25)]; m.solid(P((s0+s1)/2, e, .24), (L, .4, .48), math.atan2(v[1], v[0]))


def woodpile(m, P, s0, s1, e=.45, rows=5):
    g = np.random.default_rng(3); r = .085
    for i in range(rows):
        for s in np.arange(s0+(r if i % 2 else 0), s1-r, 2*r+.01): R = r*g.uniform(.8, 1.05); trunk(m, P(s, e-.33+g.uniform(-.04, .04), .10+i*.155), P(s, e+.33+g.uniform(-.04, .04), .10+i*.155), R, R*.95, g.uniform(.8, 1.15), 5)
    m.solid(P((s0+s1)/2, e, rows*.08), (s1-s0, .7, rows*.16))


def build():
    r = np.random.default_rng(71); O = {}; D = []
    for l in LOTS: m, d = one(l, r); O['House_'+l['id'].replace('.', '_')] = m; D.append(d)
    L = {l['id']: l for l in LOTS}; w = Mesh(); P = porch(w, L['MothBarracks.1'], .55, 2.75, seed=1); bench(w, P, .7, 2.6); P = porch(w, L['MothArms.1'], 4.1, 6.0, 1.9, seed=2); woodpile(w, P, 4.2, 5.9, .42, 4); P = porch(w, L['MothBond.0'], .4, 2.6, 1.8, seed=3); bench(w, P, .6, 2.4)
    O['Porches'] = w; return O, D

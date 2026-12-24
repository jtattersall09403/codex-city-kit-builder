"""How the fort is laid: the Legion's squared stone and tile courses, the settlers' rough stone toothed into it, the keepers' reed, rope and mud.

The first half is Thorn's own fort.py of 52fcc431, copied so that the fort may change it."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, box
from kit import *
from skins import OPEN, cell
from lite import craft, collide
from lite.mesh import Mesh, Face, inset, TILE
from lite.parts import outline, opening, band, panel, roof, ridges, ringstrip
from sheets import wood as _w, metal as _m

TIMBER = craft.Stock('timber', _w.rows(), 2.); IRON = craft.Stock('metal', _m.rows(1), .5, 'iron', whole=_m.EDGED); BRONZE = craft.Stock('metal', _m.rows(0), .5, 'bronze', whole=_m.EDGED)
ROPE = craft.Stock('wares', {k: (1-b-.0, 1-a) for k, (a, b) in skins.WARES.items()}, 4., 'fibre')


def noise(P, k=0): P = np.asarray(P, float); return .5*np.sin(P[..., 0]*.71+P[..., 1]*.53+k*2.1)*np.sin(P[..., 2]*.9+P[..., 0]*.31-P[..., 1]*.44+k)+.5*np.sin(P[..., 0]*2.3-P[..., 1]*1.9+P[..., 2]*1.7+k*5)


def weather(ground=Z, top=None, green=.75):
    """Vertex colour of old stone: green and dark at its foot, dark under its head, uneven between."""
    def f(P):
        P = np.asarray(P, float); h = P[..., 2]-ground; wet = np.clip(1-h/1.7, 0, 1)**1.2; k = 1.02+.13*noise(P)-.30*wet
        if top is not None: k = k-.16*np.clip(1-(top-P[..., 2])/.9, 0, 1)
        return k[..., None]*(1-wet[..., None]*green*np.array([.30, .04, .46]))
    return f


def cuts(L, step): return np.linspace(0, L, max(1, round(L/step))+1)


def skin(m, f, holes, tint, mat='bond', step=3.2, rows=(3.5, 4.4, 5.6)):
    """A wall face in pieces small enough to carry its weather."""
    H = [0, *[r for r in rows if r < f.H-.8], f.H-.7, f.H]; S = cuts(f.L, step)
    for a, b in zip(S, S[1:]):
        for c, d in zip(H, H[1:]): panel(m, f, mat, holes, c, d, a, b, tint)


def quoins(m, f, ends, h0, h1, r):
    """Dressed corner stones, long and short by turns, a finger proud of the wall."""
    h = h0; k = int(r.integers(2))
    while h < h1-.2:
        t = min(float(r.uniform(.34, .52)), h1-h)
        for e in ends:
            w = (.62, .36)[(k+e) % 2]*r.uniform(.9, 1.1); a, b = (0, w) if e == 0 else (f.L-w, f.L); q = f.at([a, b, b, a], [h+.012, h+.012, h+t-.012, h+t-.012], .035); u = r.random()*3; c = r.uniform(.72, 1.02)*(.72+.28*min(1, max(0, (h-3.4)/1.6)))
            m.quad('ashlar', *q, [(u, h/3), (u+w/3, h/3), (u+w/3, (h+t)/3), (u, (h+t)/3)], np.array([1., .96, .88])*c)
            x = b if e == 0 else a; m.quad('ashlar', *(f.at([x, x, x, x], [h+.012, h+.012, h+t-.012, h+t-.012], [.035, 0, 0, .035])[::1 if e == 0 else -1]), None, .55*c)
        h += t; k += 1


def patch(f, s, y, w, t, r):
    """The outline of a hole once breached and walled up again."""
    A = np.sort(r.uniform(0, math.tau, 11)); return np.column_stack((s+w/2*np.cos(A)*r.uniform(.75, 1.05, 11), y+t/2*np.sin(A)*r.uniform(.75, 1.05, 11)))


def fill(m, f, o, tint, mat='rubble'):
    P = f.at(o[:, 0], o[:, 1], .02); m.poly(mat, P, f.uv(o[:, 0], o[:, 1], mat)+.37, tint(P)*np.array([1.25, 1.12, .95]))


def merlons(m, a, u, n, s0, s1, z, r, y, every=1.85, thick=.55, off=.62, lost=.07):
    k = max(1, int((s1-s0-.9)/every)); g = (s1-s0-.9)/max(k, 1)
    for i in range(k+1):
        c = a+u*(s0+.45+g*i)-n*off; x = r.random(); h = .86 if x > lost*2 else .34 if x > lost else 0
        if not h: continue
        q = [*c, z]; m.box('bond', q, (1.02, thick, h), y, r.uniform(.78, .98), .97, 'b')
        if h > .5: m.box('ashlar', [*c, z+h], (1.14, thick+.14, .13), y, r.uniform(.7, .95), .86, 'b')


def stretch(m, a, u, n, s0, s1, H, holes, r, ends=(1, 1), low=0., patches=()):
    """One length of curtain wall: its outer face leans in, its walk lies behind a battlement."""
    y = math.atan2(u[1], u[0]); L = s1-s0; h = Z+H-FOOT; o = LEAN*h; A, B = a+u*s0, a+u*s1; f = Face([*A, FOOT], [*B, FOOT], [*(A-n*o), Z+H], [*(B-n*o), Z+H]); tint = weather(Z, Z+H); hs = [q-[s0, 0] for q in holes if s0 < q[:, 0].mean() < s1]; pt = [patch(f, s-s0, y_, w, t, r) for s, y_, w, t in patches if s0 < s < s1]
    skin(m, f, hs+pt, tint); [fill(m, f, q, tint) for q in pt]; w = Z+H-1.1
    g = Face([*(B-n*T), Z-.4], [*(A-n*T), Z-.4], [*(B-n*T), w], [*(A-n*T), w]); back = [np.column_stack((L-q[::-1, 0], q[::-1, 1]+FOOT-Z+.4)) for q in hs]; back = [np.roll(q, -(int(np.argmin(q[:, 1]+q[:, 0]*1e-3))), 0) for q in back]; panel(m, g, 'bond', back, tint=lambda P: np.full((len(P), 3), .86))
    P = lambda s, d, z: [*(a+u*s-n*d), z]
    for p, q in zip(cuts(L, 4)+s0, (cuts(L, 4)+s0)[1:]):
        m.quad('flags', P(p, .92, w), P(q, .92, w), P(q, T, w), P(p, T, w), None, .82); m.quad('bond', P(q, .92, w), P(p, .92, w), P(p, .92, Z+H), P(q, .92, Z+H), None, .75); m.quad('ashlar', P(p, o, Z+H), P(q, o, Z+H), P(q, .92, Z+H), P(p, .92, Z+H), None, .85)
    e = [f.at(x, h-.98+k*.17, d) for x in (0, L) for k, d in ((0, .0), (0, .11), (1, .11), (1, .0))]; m.quad('ashlar', e[1], e[5], e[6], e[2], None, .9); m.quad('ashlar', e[0], e[4], e[5], e[1], None, .5); m.quad('ashlar', e[2], e[6], e[7], e[3], None, .9)
    for x, on, sg in ((s0, ends[0], -1), (s1, ends[1], 1)):          # where it stands higher than its neighbour
        if on: q = [P(x, o*.6, Z+low-.6), P(x, T, Z+low-.6), P(x, T, w), P(x, .92, w), P(x, .92, Z+H), P(x, o, Z+H)]; m.poly('bond', q if sg > 0 else q[::-1], None, .85)
    merlons(m, a, u, n, s0, s1, Z+H, r, y); gaps = sorted([(q[:, 0].min()+s0, q[:, 0].max()+s0, q[:, 1].max()+FOOT) for q in hs]); c = [s0]+[v for p, q, _ in gaps for v in (p, q)]+[s1]
    for p, q in zip(c[::2], c[1::2]): m.solid([*(a+u*(p+q)/2-n*T/2), Z+H/2-1], (q-p, T, H+1), y)
    for p, q, t in gaps: m.solid([*(a+u*(p+q)/2-n*T/2), (t+Z+H)/2], (q-p, T, Z+H-t), y)
    return f


def buttress(m, a, u, n, s, H, y, r):
    """A leaning pier against the wall, with a sloped weathering of tile at its head."""
    w, d = r.uniform(1.25, 1.55), 1.05; b = a+u*s; P = lambda x, e, z: np.array([*(b+u*x+n*e), z]); top = Z+H-1.55; tint = weather(Z, None); q0, q1 = [P(-w/2, d, FOOT), P(w/2, d, FOOT)], [P(-w/2*.86, .34, top), P(w/2*.86, .34, top)]
    f = Face(q0[0], q0[1], q1[0], q1[1]); skin(m, f, [], tint, step=9, rows=(3.5, 4.6)); quoins(m, f, (0, 1), 3.2, f.H, r)
    for g in (-1, 1): q = [P(g*w/2, d, FOOT), P(g*w/2, -.5, FOOT), P(g*w/2*.86, -.5, top), P(g*w/2*.86, .34, top)]; m.quad('bond', *(q if g > 0 else q[::-1]), None, tint(np.array(q if g > 0 else q[::-1]))*.92)
    m.quad('tile', P(-w/2, .46, top-.05), P(w/2, .46, top-.05), P(w/2, -.42, top+.62), P(-w/2, -.42, top+.62), [(0, 0), (w/2.4, 0), (w/2.4, .45), (0, .45)], .95); m.quad('tile', P(-w/2, .46, top-.17), P(w/2, .46, top-.17), P(w/2, .46, top-.05), P(-w/2, .46, top-.05), None, .6)
    for g in (-1, 1): q = [P(g*w/2, .46, top-.17), P(g*w/2, -.42, top-.17), P(g*w/2, -.42, top+.62), P(g*w/2, .46, top-.05)]; m.quad('bond', *(q if g > 0 else q[::-1]), None, .8)
    m.solid([*(b+n*d*.4), Z+1.5], (w, d*1.1, H+1), y)


def skirt(m, a, u, n, s0, s1, r):
    """The rough spread foot the wall stands on."""
    P = lambda s, d, z: [*(a+u*s+n*d), z]; S = cuts(s1-s0, 2.6)+s0; h = [r.uniform(.35, .75) for _ in S]; d = [r.uniform(.38, .62) for _ in S]
    for i in range(len(S)-1): m.quad('rubble', P(S[i], d[i], Z-1.), P(S[i+1], d[i+1], Z-1.), P(S[i+1], .0, Z+h[i+1]), P(S[i], .0, Z+h[i]), None, [[.50, .56, .36], [.50, .56, .36], [.86, .88, .76], [.86, .88, .76]])
    for i, g in ((0, 1), (-1, -1)): q = [P(S[i], 0, Z-1), P(S[i], d[i], Z-1), P(S[i], 0, Z+h[i])]; m.tris('rubble', np.array([q if g > 0 else q[::-1]]), np.zeros((1, 3, 2))+np.array([[0, 0], [.2, 0], [0, .3]]), .6)


def square(x, y, h): return np.array([(x-h, y-h), (x+h, y-h), (x+h, y+h), (x-h, y+h)])


def slit(s, h, w=.34, t=1.25): return outline('rect', s, h, w, t)


def storey(m, q, z0, z1, r, arches=3, lit=(1,), w=.85, t=1.45):
    """A watch room that stands out over the shaft on stone brackets, arched openings on every side."""
    for k in range(4):
        a, b = q[k], q[(k+1) % 4]; f = Face([*a, z0], [*b, z0], [*a, z1], [*b, z1]); hs = []; tint = weather(z0-9, z1)
        for i in range(arches):
            o = outline('round', f.L*(i+.5)/arches+(0 if arches > 1 else 0), .72, w, t, 3); hs.append(o); opening(m, f, o, .3, 'ashlar', rect=lambda uv, i=i: cell(OPEN['win_grille' if i in lit else 'dark'], uv)); band(m, f, o, .16, .045, 'ashlar', (0, .08))
        panel(m, f, 'bond', hs, tint=tint); quoins(m, f, (0, 1), 0, f.H, r)
        for h, e in ((-.02, .16), (.52, .07)): v = [f.at(x, h+c, d) for x, c, d in ((-e, 0, e), (f.L+e, 0, e), (f.L+e, .15, e), (-e, .15, e))]; m.quad('ashlar', *v, None, .95); m.quad('ashlar', v[3], v[2], f.at(f.L, h+.15), f.at(0, h+.15), None, .95); m.quad('ashlar', f.at(0, h), f.at(f.L, h), v[1], v[0], None, .45)
        n = f.out[:2]; y = f.yaw(); K = max(4, round(f.L/.95))
        for i in range(K): c = f.at(f.L*(i+.5)/K, 0)[:2]; m.box('ashlar', [*(c-n*.02), z0-.46], (.26, .42, .46), y, .82, 1., 't'); 
    m.poly('ashlar', np.column_stack((q[::-1], np.full(4, z0))), None, .4)


def shaft(m, c, h, top, taper, r, slits=(), foot=FOOT, mat='bond', lit=()):
    """A leaning square tower up to `top`. Returns its outline there."""
    q = square(*c, h); t = inset(q, taper); tint = weather(Z, top)
    for k in range(4):
        f = Face([*q[k], foot], [*q[(k+1) % 4], foot], [*t[k], top], [*t[(k+1) % 4], top]); hs = []
        for i, (s, z) in enumerate(slits):
            glow = (k, i) in lit; o = outline('round', f.L*s, z-foot, .8, 1.5, 3) if glow else slit(f.L*s, z-foot); hs.append(o); opening(m, f, o, .34, 'ashlar', rect=lambda uv, g=glow: cell(OPEN['win_grille' if g else 'dark'], uv)); band(m, f, o, .15, .04, 'ashlar', (0, .08), skipbase=False)
        p = [patch(f, f.L*r.uniform(.3, .7), r.uniform(4.4, 5.6), r.uniform(1.2, 2.), r.uniform(.8, 1.4), r)] if r.random() < .6 and not any(z < Z+3.4 for _, z in slits) else []
        skin(m, f, hs+p, tint, mat, 3.4, (3.5, 4.5, 6., 9., 12.)); [fill(m, f, x, tint) for x in p]; quoins(m, f, (0, 1), 3., f.H, r)
    m.solid((*c, (foot+top)/2), (2*h-taper, 2*h-taper, top-foot)); return t


def cap(m, q, z, over, pitch, mat='tile', col=1.):
    sec = lambda d: d*pitch; top, R = roof(m, q, z, sec, mat, over, (), (0., 9.), 0., tails=1.0 if mat == 'tile' else 0., thick=.16 if mat == 'tile' else .34, soffit='wood' if mat == 'tile' else 'thatch', col=col)
    if mat == 'tile':
        for a, b in ridges(q, (), over, sec, z):
            if math.dist(a, b) > .3: m.beam('tile', np.add(a, (0, 0, .05)), np.add(b, (0, 0, .05)), .3, .2, .9)
        c = q.mean(0); m.lathe('ashlar', (*c, top-.12), [(.30, 0), (.22, .22), (.12, .30), (.24, .46), (.24, .62), (.02, .84)], 6, .85)
    return top


def revet(m, P, z0, top, thick=1.5, cop=True):
    """A retaining wall along points, its face on the right hand of the way walked, its head at `top` for each."""
    P = np.array(P, float); top = np.array(top, float)
    for i in range(len(P)-1):
        a, b = P[i], P[i+1]; L = np.hypot(*(b-a)); u = (b-a)/L; n = np.array([u[1], -u[0]]); y = math.atan2(u[1], u[0]); ta, tb = top[i], top[i+1]; K = cuts(L, 3.)/L
        for s, e in zip(K, K[1:]):
            A, B = a+(b-a)*s, a+(b-a)*e; za, zb = ta+(tb-ta)*s, ta+(tb-ta)*e; q = np.array([[*(A+n*.14), z0-2.4], [*(B+n*.14), z0-2.4], [*B, zb], [*A, za]]); tn = weather(z0, None); mid = [(q[0]*(1-k)+q[3]*k, q[1]*(1-k)+q[2]*k) for k in ((2.4+k)/(max(za, zb)-z0+2.4) for k in (.9, 2.))]; R = [(q[0], q[1]), *[v for v in mid if v[0][2] < za-.3 and v[1][2] < zb-.3], (q[3], q[2])]
            for (c0, c1), (d0, d1) in zip(R, R[1:]): v = np.array([c0, c1, d1, d0]); s0 = L*s; m.quad('bond', *v, [((s0 if j in (0, 3) else L*e)/4, x[2]/4) for j, x in enumerate(v)], tn(v))
            m.quad('ashlar', [*(A+n*.1), za+.16], [*(B+n*.1), zb+.16], [*(B-n*thick), zb+.16], [*(A-n*thick), za+.16], None, .9); m.quad('ashlar', [*(A+n*.1), za-.02], [*(B+n*.1), zb-.02], [*(B+n*.1), zb+.16], [*(A+n*.1), za+.16], None, .95); m.quad('bond', [*(B-n*thick), min(za, zb)-1.], [*(A-n*thick), min(za, zb)-1.], [*(A-n*thick), za+.16], [*(B-n*thick), zb+.16], None, .6)
        for q, t, g in ((a, ta, -1), (b, tb, 1)): v = [[*(q+n*.14), z0-2.4], [*(q-n*thick), z0-2.4], [*(q-n*thick), t+.16], [*(q+n*.1), t+.16]]; m.quad('bond', *(v if g > 0 else v[::-1]), None, .75)
        m.hull([(*(q+n*d), z) for q, t in ((a, ta), (b, tb)) for d in (.1, -thick) for z in (z0-1, t+.16)])


def steps(m, c, yaw, w, z1, z0, run, r):
    """A flight worn in its middle, stones of three to a tread. Returns its length."""
    n = max(1, round((z1-z0)/.205)); h = (z1-z0)/n; u = np.array([math.cos(yaw), math.sin(yaw)]); v = np.array([-u[1], u[0]]); c = np.array(c, float); P = lambda s, t, z: np.array([*(c+u*s+v*t), z]); T_ = [-w/2, -w/5, w/5, w/2]
    for i in range(n):
        z = z1-h*(i+1); k = r.uniform(.8, 1.02, 3)
        for j in range(3):
            a, b = T_[j], T_[j+1]; dip = [.0 if abs(t) > w/3 else .025 for t in (a, b)]; U = [(a/3+i*.37, 0), (b/3+i*.37, 0), (b/3+i*.37, run/3), (a/3+i*.37, run/3)]
            m.quad('ashlar', P(i*run+.03, a, z), P(i*run+.03, b, z), P(i*run, b, z+h-dip[1]), P(i*run, a, z+h-dip[0]), None, .58*k[j]); m.quad('ashlar', P(i*run, a, z-dip[0]), P((i+1)*run+.03, a, z-dip[0]), P((i+1)*run+.03, b, z-dip[1]), P(i*run, b, z-dip[1]), U, k[j]*np.array([1., .98, .90]))
    m.hull([P(s, g*w/2, q) for g in (-1, 1) for s, q in ((0, z1), (0, z1-1.2), (n*run, z0), (n*run, z0-1.2))]); return n*run


def gallery(m, a, u, n, s0, s1, H):
    """The keepers' fighting gallery: timber brackets, reed screens, a reed roof, hung over the river door."""
    P = lambda s, d, z: np.array([*(a+u*s+n*d), z]); w = Z+H-.35; o = LEAN*(H+3.5); d = 1.25; S = np.linspace(s0, s1, 6)
    for s in S:
        m.beam('timber', P(s, -.9, w), P(s, d+.18, w), .20, .22, .85, ends=True); m.beam('timber', P(s, -o+.10, w-1.7), P(s, d-.1, w-.1), .16, .18, .8); m.beam('timber', P(s, d, w), P(s, d, w+2.1), .16, .16, .9); m.beam('timber', P(s, -.75, w+.3), P(s, -.75, w+3.1), .16, .16, .8)
    for t in np.linspace(-.35, d, 5)[:-1]: m.quad('wood', P(s0-.2, t+.36, w+.12), P(s1+.2, t+.36, w+.12), P(s1+.2, t, w+.12), P(s0-.2, t, w+.12), [(0, t), ((s1-s0)/2, t), ((s1-s0)/2, t+.18), (0, t+.18)], .8); m.quad('wood', P(s0-.2, t, w+.06), P(s1+.2, t, w+.06), P(s1+.2, t+.36, w+.06), P(s0-.2, t+.36, w+.06), None, .4)
    r = np.random.default_rng(3)
    for i, (p, q) in enumerate(zip(S, S[1:])):
        h = 1.15 if i % 2 else 1.75; v = [P(p+.05, d+.09, w+.05), P(q-.05, d+.09, w+.05), P(q-.05, d+.09+.05, w+h), P(p+.05, d+.14, w+h+.04)]; m.quad('weave', *v, [(0, 0), (.7, 0), (.7, h/2), (0, h/2)], r.uniform(.8, 1.05)); m.quad('weave', *v[::-1], None, .5); m.beam('timber', P(p, d+.1, w+h), P(q, d+.1, w+h), .09, .10, .85)
    for s, g in ((s0, -1), (s1, 1)): v = [P(s+g*.09, d, w+.05), P(s+g*.09, -.3, w+.05), P(s+g*.09, -.3, w+1.3), P(s+g*.09, d, w+1.3)]; m.quad('weave', *(v if g > 0 else v[::-1]), None, .9); m.quad('weave', *(v[::-1] if g > 0 else v), None, .5)
    q = np.array([P(s0-.1, d+.05, 0)[:2], P(s1+.1, d+.05, 0)[:2], P(s1+.1, -.95, 0)[:2], P(s0-.1, -.95, 0)[:2]]); cap(m, q, w+2.15, .55, .85, 'thatch'); m.solid([*(a+u*(s0+s1)/2+n*.45), w-.05], (s1-s0, 1.9, .3), math.atan2(u[1], u[0]))


def leanto(m, a, u, n, s0, s1, d, z, hi, lo, floor=None, mat='tile'):
    """A tiled roof on posts against a wall; n points away from the wall."""
    P = lambda s, e, h: np.array([*(a+u*s+n*e), z+h]); L = s1-s0; k = TILE[mat]; r_ = math.hypot(d+.4, hi-lo)
    q = [P(s0-.3, d+.4, lo-.1), P(s1+.3, d+.4, lo-.1), P(s1+.3, 0, hi), P(s0-.3, 0, hi)]; m.quad(mat, *q, [(0, 0), ((L+.6)/k, 0), ((L+.6)/k, r_/k), (0, r_/k)], [.72, .72, 1., 1.]); under = [v-[0, 0, .14] for v in q]; m.quad('wood', *under[::-1], None, .45); m.quad('wood', under[0], under[1], q[1], q[0], None, .8)
    for i, j in ((1, 2), (3, 0)): m.quad('wood', under[i], under[j], q[j], q[i], None, .8)
    N = max(2, round(L/2.6)+1)
    for s in np.linspace(s0+.1, s1-.1, N):
        m.box('wood', P(s, d, -.1), (.22, .22, lo+.02), math.atan2(u[1], u[0]), .95, 1., 'tb'); m.box('ashlar', P(s, d, -.1), (.42, .42, .34), math.atan2(u[1], u[0]), .85, .85, 'b'); m.beam('wood', P(s, 0, lo+.2), P(s, d, lo-.02), .13, .16, .7); m.beam('wood', P(s, d, lo-.7), P(s+(.55 if s < s1-.5 else -.55), d, lo-.12), .10, .11, .8); m.solid(P(s, d, lo/2), (.25, .25, lo), 0.)
    m.beam('wood', P(s0-.1, d, lo-.1), P(s1+.1, d, lo-.1), .2, .22, .85)



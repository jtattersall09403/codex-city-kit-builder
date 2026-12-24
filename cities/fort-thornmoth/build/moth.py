"""Fort Thornmoth: an Imperial toll fort on a river bluff, mended for two centuries by the Argonians who hold it.

Squared stone tied with red tile, four leaning towers no two alike, a roofed gatehouse to the city, and the keepers' own work wherever
the Legion's has gone: a reed roof on a broken tower, a reed fighting gallery over the river door. Below it the bluff, a stair that turns
on a landing, a river gate and a stone quay with the watch boat's shed.
"""
import math
from functools import lru_cache
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, box
import skins
from kit import *
from skins import OPEN, TRIM, cell
from lite import climber
from lite.mesh import Mesh, Face, inset, TILE
from lite.parts import outline, opening, band, panel, roof, ridges

Z = 10.29                                   # the yard
X0, Y0, X1, Y1 = -265., -55., -225., -15.   # the wall's outer foot
FOOT, T, LEAN = Z-3.5, 1.8, .055
C = np.array([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)])
QUAY = 1.45
HEAD, TURN, STEP = (-217.6, -22.), (-208.4, -22.4), 6.2     # the stair: its head, its landing's middle, the landing's height
QUAYS = Polygon([(-206.6, -32.4), (-193.6, -32.4), (-193.6, -9.2), (-210.6, -9.2), (-210.6, -13.4), (-206.6, -13.4)])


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


def towers():
    m = Mesh(); r = np.random.default_rng(41); c = C+np.array([(1.6, 1.6), (-1.6, 1.6), (-1.6, -1.6), (1.6, -1.6)])
    # South-east, by the road: whole, as the Legion left it.
    t = shaft(m, c[1], 3.3, Z+8.6, .62, r, ((.5, Z+2.6), (.5, Z+5.6)), lit=((0, 1), (1, 1))); s = inset(t, -.38); storey(m, s, Z+8.6, Z+11.2, r, lit=(0, 2)); cap(m, s, Z+11.2, .85, .62)
    # North-east, over the river: the watch tower, two rooms high with an open lantern where the watch stands.
    t = shaft(m, c[2], 3.3, Z+11.2, .80, r, ((.5, Z+3.4), (.5, Z+7.4)), lit=((1, 1), (2, 1))); s = inset(t, -.36); storey(m, s, Z+11.2, Z+13.7, r, lit=(1,)); z = Z+13.7; q = inset(s, -.12)
    m.poly('flags', np.column_stack((s, np.full(4, z))), None, .85)
    for k in range(4): a, b = q[k], q[(k+1) % 4]; L = np.hypot(*(b-a)); u = (b-a)/L; y = math.atan2(u[1], u[0]); m.box('bond', [*(a+b)/2+np.array([-u[1], u[0]])*.2, z-.05], (L, .4, .95), y, .92, 1., 'b'); m.box('ashlar', [*(a+b)/2+np.array([-u[1], u[0]])*.2, z+.9], (L+.12, .54, .13), y, .92, .97, 'b')
    p = inset(s, .30)
    for k in range(4): a, b = p[k], p[(k+1) % 4]; m.box('wood', [*a, z+.9], (.30, .30, 2.15), 0, .95, 1., 'tb'); m.beam('wood', [*a, z+2.92], [*b, z+2.92], .24, .26, .8); m.beam('wood', [*(a+(b-a)*.02), z+2.1], [*(a+(b-a)*.22), z+2.85], .13, .15, .8); m.beam('wood', [*(b+(a-b)*.02), z+2.1], [*(b+(a-b)*.22), z+2.85], .13, .15, .8)
    cap(m, inset(s, .1), z+3.05, .95, .86); m.lathe('metal', (*s.mean(0), z+1.45), [(.52, 0), (.44, .12), (.36, .5), (.26, .78), (.05, .9)], 10, .9); m.beam('wood', [*(s.mean(0)-[2.1, 0]), z+2.92], [*(s.mean(0)+[2.1, 0]), z+2.92], .2, .24, .7); m.beam('metal', [*s.mean(0), z+2.3], [*s.mean(0), z+2.9], .06, .06, .6)          # the watch bell
    # North-west: a low drum of a tower, never roofed, with the signal mast.
    t = shaft(m, c[3], 3.3, Z+7.4, .5, r, ((.5, Z+2.8),)); w = Z+6.5; i = inset(t, .62); m.poly('flags', np.column_stack((i, np.full(4, w))), None, .8)
    for k in range(4):
        a, b = t[k], t[(k+1) % 4]; L = np.hypot(*(b-a)); u = (b-a)/L; n = np.array([u[1], -u[0]]); m.quad('ashlar', [*a, Z+7.4], [*b, Z+7.4], [*i[(k+1) % 4], Z+7.4], [*i[k], Z+7.4], None, .9); m.quad('bond', [*i[(k+1) % 4], w], [*i[k], w], [*i[k], Z+7.4], [*i[(k+1) % 4], Z+7.4], None, .7); merlons(m, a, u, n, 0, L, Z+7.4, r, math.atan2(u[1], u[0]), 1.55, .55, .31, .1)
    o = c[3]; m.beam('wood', [*o, w-.1], [o[0]+.1, o[1], w+7.6], .26, .26, .9); m.beam('wood', [o[0]-1.9, o[1]+.4, w+5.9], [o[0]+2.0, o[1]-.4, w+6.25], .13, .13, .9, ends=True); m.box('wood', [*o, w-.05], (.7, .7, .5), .2, .8, .85, 'b')
    for g in (-1, 1): m.beam('wood', [o[0]+g*1.3, o[1]+g*.9, w], [o[0]+.05, o[1], w+3.2], .12, .12, .8)
    for g, k in ((-1.7, 'ochre'), (-.75, 'indigo'), (1.0, 'wine'), (1.85, 'ochre')): pennant(m, np.array([o[0]+g, o[1]-g*.2, w+6.02+g*.09]), .34, 2.3+.3*g % .7, k)
    # South-west: its head came down long ago. The keepers put a reed roof on posts over what was left.
    t = shaft(m, c[0], 3.3, Z+6.7, .5, r, ((.5, Z+2.8),)); H = [.0, 1.1, 1.9, .9]; i = inset(t, .6)
    for k in range(4):          # a broken crown, high at one corner
        a, b, j = t[k], t[(k+1) % 4], (k+1) % 4; S = np.linspace(0, 1, 6); h = H[k]+(H[j]-H[k])*S+np.r_[0, r.uniform(-.30, .30, 4), 0]; h = np.maximum(h, .05); o_, n_ = a+(b-a)*S[:, None], i[k]+(i[j]-i[k])*S[:, None]
        for x in range(5):
            z0, za, zb = Z+6.7, Z+6.7+h[x], Z+6.7+h[x+1]; m.quad('bond', [*o_[x], z0], [*o_[x+1], z0], [*o_[x+1], zb], [*o_[x], za], None, .9); m.quad('rubble', [*o_[x], za], [*o_[x+1], zb], [*n_[x+1], zb], [*n_[x], za], None, .9); m.quad('rubble', [*n_[x+1], z0-.2], [*n_[x], z0-.2], [*n_[x], za], [*n_[x+1], zb], None, .6)
    m.poly('wood', np.column_stack((i, np.full(4, Z+6.6))), None, .7); p = inset(t, .35)
    for k in range(4):
        a, b = p[k], p[(k+1) % 4]; m.beam('timber', [*a, Z+6.4], [*a, Z+9.7], .22, .22, .9); m.beam('timber', [*a, Z+9.6], [*b, Z+9.6], .18, .2, .8)
        if k != 2: u = (b-a)/np.hypot(*(b-a)); q = [[*(a+(b-a)*x), z] for x, z in ((.06, Z+7.3+max(0, H[k]-.6)), (.94, Z+7.3+max(0, H[(k+1) % 4]-.6)), (.94, Z+8.7), (.06, Z+8.7))]; m.quad('weave', *q, None, .95); m.quad('weave', *q[::-1], None, .6)
    cap(m, p, Z+9.65, 1.0, .72, 'thatch'); return m


def pennant(m, top, w, L, k):
    """A strip of dyed reed cloth from a yard, with a forked tail."""
    u0, v0, u1, v1 = skins.CLOTH[k]; Q = [np.array([x, y, 0]) for x, y in ((-w/2, 0), (w/2, .02))]; rows = np.linspace(0, 1, 4)
    for a, b in zip(rows, rows[1:]):
        f = lambda s, t: top+Q[s]*(1-.35*t)+[.10*math.sin(3*t), .16*math.sin(4.2*t+.5)*t, -L*t]; uv = lambda s, t: (u0+(u1-u0)*(.1+.2*s), v1-(v1-v0)*(.08+.84*t)); m.quad('cloth', f(0, b), f(1, b), f(1, a), f(0, a), [uv(0, b), uv(1, b), uv(1, a), uv(0, a)], .95)


def gate(m, a, u, n, s, r, roofed, H=6.4, out=1.5, wide=8.8):
    """A gatehouse: a deep arch between leaning piers, a watch room or a battlement over it."""
    y = math.atan2(u[1], u[0]); c = a+u*s; P = lambda x, d, z: np.array([*(c+u*x+n*d), z]); w = wide/2; h = Z+H-FOOT; d1 = -T-.5; e = .05*h; tint = weather(Z, Z+H)
    f = Face(P(-w, out+e, FOOT), P(w, out+e, FOOT), P(-w, out, Z+H), P(w, out, Z+H)); g = Face(P(w, d1, FOOT), P(-w, d1, FOOT), P(w, d1, Z+H), P(-w, d1, Z+H)); o = outline('round', w, Z-FOOT, 3.4, 4.2, 6); o2 = o.copy()
    skin(m, f, [o], tint, step=3.); skin(m, g, [o2], tint, step=3.); A, B = f.at(o[:, 0], o[:, 1]), g.at(2*w-o[:, 0], o[:, 1])
    for q in range(1, len(o)):
        k = (q+1) % len(o); S = np.linspace(0, 1, 3)
        for s0, s1 in zip(S, S[1:]): m.quad('bond', A[k]+(B[k]-A[k])*s0, A[q]+(B[q]-A[q])*s0, A[q]+(B[q]-A[q])*s1, A[k]+(B[k]-A[k])*s1, None, .66)
    m.quad('setts', P(-1.7, out+.4, Z+.03), P(1.7, out+.4, Z+.03), P(1.7, d1, Z+.03), P(-1.7, d1, Z+.03), None, .85)
    for F in (f, g):
        band(m, F, o, .52, .14, 'ashlar', (0, .17)); quoins(m, F, (0, 1), 3.2, F.H, r); k = F.at([w-.27, w+.27, w+.36, w-.36], [Z-FOOT+4.12]*2+[Z-FOOT+4.95]*2, .24); b = F.at([w-.27, w+.27, w+.36, w-.36], [Z-FOOT+4.12]*2+[Z-FOOT+4.95]*2, 0); m.quad('ashlar', *k, None, 1.05); [m.quad('ashlar', b[i], b[(i+1) % 4], k[(i+1) % 4], k[i], None, .7) for i in range(4)]
        for v, t, d in ((Z-FOOT+5.45, .2, .16),): q = [F.at(x, v+j, z) for x, j, z in ((-.1, 0, d), (F.L+.1, 0, d), (F.L+.1, t, d), (-.1, t, d))]; m.quad('ashlar', *q, None, .95); m.quad('ashlar', q[3], q[2], F.at(F.L, v+t), F.at(0, v+t), None, .95); m.quad('ashlar', F.at(0, v), F.at(F.L, v), q[1], q[0], None, .45)
    for x in (-w, w):
        q = [P(x, out+e, FOOT), P(x, d1, FOOT), P(x, d1, Z+H), P(x, out, Z+H)]; q = q if x > 0 else q[::-1]; m.quad('bond', *q, None, tint(np.array(q))*.95)
        for x_ in (x-math.copysign(1.15, x),):          # leaning piers each side of the way
            q0, q1 = square(0, 0, .5)*[1.5, 1.3], square(0, 0, .5)*[1.2, .7]; F = [np.array([*(c+u*(x_+i)+n*(out+.55+j)), FOOT]) for i, j in q0], [np.array([*(c+u*(x_+i)+n*(out+.28+j)), Z+3.5]) for i, j in q1]
            for k in range(4): j = (k+1) % 4; q = [F[0][j], F[0][k], F[1][k], F[1][j]]; q = np.array(q); nn = np.cross(q[1]-q[0], q[3]-q[0]); mid = q.mean(0)-np.mean(F[0]+F[1], 0); q = q if nn@mid > 0 else q[::-1]; m.quad('bond', *q, None, tint(q))
            m.box('ashlar', [*(c+u*x_+n*(out+.28)), Z+3.5], (1.4, .95, .24), y, .95, .8, 'b'); m.solid([*(c+u*x_+n*(out+.5)), Z+1.], (1.45, 1.25, 5.), y)
    for i in np.linspace(-1.35, 1.35, 6): m.beam('metal', P(i, .55, Z+3.0+.9*math.sqrt(max(0, 1-(i/1.7)**2))), P(i, .55, Z+4.6), .07, .07, .5, (.55, .60))          # the grille, drawn up
    for x in (-1, 1): m.solid([*(c+u*x*(w+1.7)/2+n*(out+d1)/2), Z+H/2-1], (w-1.7, out-d1, H+1), y)
    m.solid([*(c+n*(out+d1)/2), Z+(4.2+H)/2], (3.4, out-d1, H-4.2), y); q = np.array([P(-w, out, 0)[:2], P(w, out, 0)[:2], P(w, d1, 0)[:2], P(-w, d1, 0)[:2]])
    if roofed:
        s_ = inset(q, -.30); N = 5; z0, z1 = Z+H, Z+H+3.; 
        for k in range(4):
            a_, b_ = s_[k], s_[(k+1) % 4]; F = Face([*a_, z0], [*b_, z0], [*a_, z1], [*b_, z1]); hs = []; K = N if F.L > 6 else 2
            for i in range(K): o_ = outline('round', F.L*(i+.5)/K, .85, .95, 1.55, 3); hs.append(o_); opening(m, F, o_, .3, 'ashlar', rect=lambda uv, i=i: cell(OPEN['win_grille' if i % 2 else 'dark'], uv)); band(m, F, o_, .17, .05, 'ashlar', (0, .08))
            skin(m, F, hs, weather(z0-9, z1), step=5, rows=()); quoins(m, F, (0, 1), 0, F.H, r); G = round(F.L/.85)
            for i in range(G): m.box('ashlar', [*(F.at(F.L*(i+.5)/G, 0)[:2]), z0-.48], (.26, .40, .48), F.yaw(), .82, 1., 't')
            v = [F.at(x, .60+j, .08) for x, j in ((-.08, 0), (F.L+.08, 0), (F.L+.08, .16), (-.08, .16))]; m.quad('ashlar', *v, None, .95)
        m.poly('ashlar', np.column_stack((s_[::-1], np.full(4, z0))), None, .4); cap(m, s_, z1, .95, .58)
    else:
        w0 = Z+H-1.; i = inset(q, .6); m.poly('flags', np.column_stack((i, np.full(4, w0))), None, .8)
        for k in range(4): j = (k+1) % 4; a_, b_ = q[k], q[j]; L = np.hypot(*(b_-a_)); v = (b_-a_)/L; m.quad('ashlar', [*a_, Z+H], [*b_, Z+H], [*i[j], Z+H], [*i[k], Z+H], None, .9); m.quad('bond', [*i[j], w0], [*i[k], w0], [*i[k], Z+H], [*i[j], Z+H], None, .7); merlons(m, a_, v, np.array([v[1], -v[0]]), 0, L, Z+H, r, math.atan2(v[1], v[0]), 1.7, .5, .30)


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


def build():
    """The fort on its hill: (pieces, what hangs on them)."""
    W, G, K = Mesh(), Mesh(), Mesh(); hang = []; r = np.random.default_rng(17)
    side = []
    for i in range(4): a, b = C[i], C[(i+1) % 4]; u = (b-a)/40.; side.append((a, u, np.array([u[1], -u[0]]), math.atan2(u[1], u[0])))
    # South wall: a stretch by the broken tower came down with it and was built up lower, in the keepers' own stone.
    a, u, n, y = side[0]; stretch(W, a, u, n, 4., 15., 5., [], r, (0, 0), patches=((10, 6.2, 4.5, 2.6),)); stretch(W, a, u, n, 15., 36., 6.3, [], r, (1, 0), 5., patches=((27, 5.6, 2.2, 1.5),)); [buttress(W, a, u, n, s, H, y, r) for s, H in ((9.5, 5.), (16., 6.3), (22.5, 6.3), (30., 6.3))]; skirt(W, a, u, n, 4.8, 35.2, r)
    # East, to the city: gatehouse, river door, and the wall climbing toward the watch tower.
    a, u, n, y = side[1]; o = outline('round', 33., Z-FOOT, 1.7, 2.7, 5); stretch(W, a, u, n, 4., 16., 6.1, [], r, (0, 0), patches=((11.6, 6.4, 1.8, 1.3),)); f = stretch(W, a, u, n, 24., 36., 7.1, [o], r, (0, 0)); [buttress(W, a, u, n, s, H, y, r) for s, H in ((8.6, 6.1), (27.4, 7.1))]; gate(G, a, u, n, 20., r, True); skirt(W, a, u, n, 4.8, 15.6, r); skirt(W, a, u, n, 24.4, 31.8, r); skirt(W, a, u, n, 34.2, 35.3, r)
    q = o-[24., 0]; A, B = f.at(q[:, 0], q[:, 1]), np.array([[*(a+u*s-n*T), FOOT+h] for s, h in o])
    for i in range(1, len(q)): j = (i+1) % len(q); W.quad('bond', A[j], A[i], B[i], B[j], None, .62)
    band(W, f, q, .42, .12, 'ashlar', (0, .14)); W.quad('setts', [*(a+u*32.15+n*.3), Z+.03], [*(a+u*33.85+n*.3), Z+.03], [*(a+u*33.85-n*T), Z+.03], [*(a+u*32.15-n*T), Z+.03], None, .8); gallery(K, a, u, n, 28.8, 35.2, 7.1); leanto(K, a+n*.0, u, n, 10., 14.8, 2.5, Z, 3.3, 2.35)
    # North, over the river, and west, to the world's road.
    a, u, n, y = side[2]; stretch(W, a, u, n, 4., 17., 6.9, [], r, (0, 1), 6., patches=((13, 5.4, 2., 1.7),)); stretch(W, a, u, n, 17., 36., 6., [], r, (0, 0), patches=((29, 6., 2.6, 1.6),)); [buttress(W, a, u, n, s, H, y, r) for s, H in ((9.5, 6.9), (16.2, 6.9), (23., 6.), (30.5, 6.))]; skirt(W, a, u, n, 4.8, 35.2, r)
    a, u, n, y = side[3]; stretch(W, a, u, n, 4., 16., 5.8, [], r, (0, 0)); stretch(W, a, u, n, 24., 36., 5.4, [], r, (0, 0), patches=((30, 5.8, 2.4, 1.6),)); [buttress(W, a, u, n, s, H, y, r) for s, H in ((9.6, 5.8), (30.4, 5.4))]; gate(G, a, u, n, 20., r, False, 7.4); skirt(W, a, u, n, 4.8, 15.6, r); skirt(W, a, u, n, 24.4, 35.2, r)
    for i, k in ((1, 'E'), (3, 'W')):
        a, u, n, y = side[i]; hang += [dict(piece='FireBowl', at=np.array([*(a+u*(20+g*3.9)+n*3.1), Z]), yaw=0.) for g in (-1, 1)]; hang.append(dict(piece='GateLeaves', at=np.array([*(a+u*20-n*1.2), Z+.02]), yaw=y, door=f'Fort{k}'))
        for s0, s1 in ((9.8, 15.2), (24.8, 30.)) if k == 'W' else ((24.8, 28.8),): leanto(K, a-n*T, u, -n, s0, s1, 2.4, Z, 3.4, 2.5)
    for (a, u, n, y), s0, s1, H, d, seed in ((side[1], 5., 9., 6.1, 2.6, 5), (side[0], 24., 29., 6.3, 2.8, 8), (side[3], 25.2, 29., 5.4, 2.4, 11), (side[2], 18., 22.4, 6., 2.2, 14)):          # what flowers here climbs the fort too
        import green; h = Z+H-FOOT; A, B = a+u*s0, a+u*s1; climber.spill(K, Face([*A, FOOT], [*B, FOOT], [*(A-n*LEAN*h), Z+H], [*(B-n*LEAN*h), Z+H]), .1, s1-s0-.1, green.LOOK, drop=d, holes=[], over=.05, seed=seed)
    return dict(FortWall=W, FortGates=G, FortTowers=towers(), FortWorks=K, FortYard=yard()), hang


def yard():
    """Setts worn and dirty where men drill and carts turn."""
    import harbour; m = Mesh(); harbour.pave(m, box(X0+T, Y0+T, X1-T, Y1-T), Z+.02, 'setts'); g = np.random.default_rng(5); spots = [(-245, -35, 9), (-256, -34, 5), (-233, -33, 5), (-238, -45, 4), (-252, -27, 4)]
    for i, (P, U, c, N) in enumerate(m.parts.get('setts', [])):
        d = np.min([np.hypot(P[..., 0]-x, P[..., 1]-y)/q for x, y, q in spots], 0); k = np.clip(1.15-d, 0, 1); wall = np.clip(np.minimum.reduce([P[..., 0]-X0-T, X1-T-P[..., 0], P[..., 1]-Y0-T, Y1-T-P[..., 1]])/2.5, 0, 1); m.parts['setts'][i] = (P, U, np.broadcast_to(c, P.shape)*(.62+.38*wall)[..., None]*(1+k[..., None]*np.array([.10, .02, -.10])), N)
    return m


# ---------------------------------------------------------------- the bluff, the stair and the quay
def ground(X, Y, z):
    """The hill cut back for the quay and the stair, and stepped into banks where the rock stands. Nothing else of it moves."""
    P = sh.points(X, Y); d = sh.distance(QUAYS, P); z = np.where(d < 1.25, np.minimum(z, QUAY-.4), z)
    for g, lv in ((box(-211.2, -24.9, -206.4, -19.8), STEP), (box(-210.6, -20.5, -206.3, -13.2), None), (box(-218., -23.6, -210., -20.4), 'down')):
        m = sh.distance(g, P) < .95
        if lv is None: t = np.interp(Y, [-20.2, -13.4], [STEP, QUAY])[()]; q = np.interp(Y, [-20.2-.9, -13.4-.9], [STEP, QUAY])
        elif lv == 'down': q = np.interp(X, [HEAD[0]-.9, -210.8-.9], [Z, STEP])
        else: q = lv
        z = np.where(m, np.minimum(z, q-.45), z)
    d = sh.distance(box(-190.6, -32., -186., -9.6), P); z = np.where((X > -193.) & (d < 9), np.minimum(z, -1.5+(np.maximum(d-2.6, 0)/6.4)**1.4*3.6), z)          # deep water along the quay's front
    for (a, b), cut, wide in BANKS:          # a bank: the slope falls more at once, below its rock
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b-a)); u = (b-a)/L; n = np.array([u[1], -u[0]]); s = (X-a[0])*u[0]+(Y-a[1])*u[1]; e = (X-a[0])*n[0]+(Y-a[1])*n[1]; along = np.clip(np.minimum(s, L-s)/3+.6, 0, 1); z = np.where((e > -.2) & (e < wide), np.maximum(z-cut*along*np.sin(np.clip((e+.2)/wide, 0, 1)*math.pi)**.7, np.minimum(z, .15)), z)
    return z


BANKS = [(((-212., -33.), (-213.4, -26.)), 2.2, 5.), (((-212.6, -11.5), (-216., 1.)), 2.2, 5.), (((-262., -61.), (-219., -58.5)), 2.2, 7.), (((-222., 1.5), (-262., 2.5)), 2.2, 6.)]


@lru_cache(1)
def stones():
    """Ten shapes of the bluff's dark bedded river rock, by the shared sculptor."""
    from lite.rock import carve
    B = dict(worn=.10, rough=.16, moss=.42, sides=11); R = dict(worn=.26, rough=.10, moss=.45, sides=12); K = {}
    K['ShelfA'] = carve(311, [((0, 0, .7), (3.0, 1.5, 1.35)), ((2.2, -.5, .2), (1.7, 1.2, .9))], 720, beds=(.62, .34, (.10, -.05)), joints=[((1, .2, 0), .5, .08, .35)], depth=1.2, grid=84, **B)
    K['ShelfB'] = carve(322, [((-1.4, 0, .9), (2.0, 1.6, 1.7)), ((1.3, .2, .5), (2.3, 1.5, 1.2))], 760, beds=(.70, .36, (-.08, .09)), joints=[((1, -.2, 0), .1, .09, .4)], depth=1.3, grid=84, **B)
    K['BluffA'] = carve(333, [((-2., .3, 1.2), (2.4, 1.7, 2.3)), ((1.6, .4, 1.5), (2.6, 1.8, 2.8)), ((.1, -1.0, .2), (1.9, 1., 1.1))], 1250, beds=(.88, .42, (.07, .08)), joints=[((1, .1, .05), -.2, .12, .5), ((1, -.25, 0), 2.4, .10, .45)], depth=1.8, grid=96, **B)
    K['BluffB'] = carve(344, [((0, 0, 1.5), (2.2, 1.9, 2.9)), ((2.0, -.4, .6), (1.8, 1.5, 1.7)), ((-1.9, -.2, .4), (1.6, 1.3, 1.5))], 1150, beds=(.80, .40, (-.10, .12)), joints=[((1, .3, .06), .7, .10, .45)], depth=1.8, grid=96, **B)
    K['BoulderA'] = carve(355, [((0, 0, .4), (1.3, 1.0, .9))], 240, depth=.6, **R); K['BoulderB'] = carve(366, [((0, 0, .5), (1.0, 1.25, 1.05)), ((.95, -.5, .1), (.75, .7, .55))], 300, depth=.6, **R)
    K['Cobbles'] = carve(377, [((0, 0, .15), (.6, .5, .4)), ((.75, .35, .05), (.42, .36, .30)), ((.3, -.62, .0), (.34, .38, .26))], 200, depth=.3, **R)
    return {'FortRock'+k: m for k, m in K.items()}


# hand-set round the hill, shelf over shelf so that they read as one bed of stone breaking out of it: shape, metres east and north, turn (its face looks along -y at 0), size
SET = [('BluffA', -212.4, -27.6, 1.70, 1.1), ('BluffB', -211.2, -32.0, 1.30, 1.15), ('ShelfA', -207.4, -35.2, .75, 1.1), ('ShelfB', -201.0, -35.4, .15, .9), ('BoulderB', -208.6, -30.0, .4, .8), ('BoulderA', -194.6, -34.6, 1.1, .8), ('ShelfA', -215.4, -30.4, 1.60, .9),
       ('BluffB', -213.6, -15.4, 1.75, 1.15), ('BluffA', -213.8, -9.8, 1.95, 1.05), ('ShelfB', -209.4, -6.4, 2.70, 1.1), ('ShelfA', -203.0, -6.9, 3.05, .95), ('BoulderB', -196.4, -7.2, 2.2, .9), ('ShelfA', -217.2, -4.4, 2.05, 1.1), ('Cobbles', -192.0, -8.4, .3, 1.1),
       ('BluffB', -220.6, .8, 2.60, 1.0), ('ShelfB', -226.2, 2.6, 3.05, 1.15), ('BluffA', -232.6, 2.9, 3.15, 1.1), ('ShelfA', -239.4, 3.2, 3.2, 1.15), ('BluffB', -245.4, 3.0, 3.05, 1.05), ('ShelfB', -251.6, 3.3, 3.2, 1.1), ('ShelfA', -258.4, 2.6, 3.35, 1.05), ('BoulderA', -235.8, 6.6, 1., 1.2), ('BoulderB', -254., 7.2, 2., 1.1), ('ShelfB', -269.6, -4.4, 4.1, 1.0),
       ('ShelfB', -216.4, -61.6, .55, 1.05), ('BluffA', -222.6, -62.6, .10, 1.1), ('ShelfA', -229.4, -62.2, -.05, 1.15), ('BluffB', -235.6, -62.8, .1, 1.1), ('ShelfB', -241.8, -62.5, .0, 1.15), ('BluffA', -248.4, -62.8, .05, 1.05), ('ShelfA', -255.6, -62.4, -.1, 1.1), ('BluffB', -262.2, -61.6, -.3, 1.0), ('ShelfB', -268.6, -58.8, -.7, 1.0), ('BoulderA', -231.8, -67.2, .6, 1.3), ('BoulderB', -243.4, -67.2, 1.6, 1.2), ('Cobbles', -221.4, -66.8, .2, 1.4), ('BoulderA', -253.2, -67.4, 2.4, 1.1),
       ('ShelfA', -274.4, -47.0, 4.65, 1.0), ('ShelfB', -275.6, -23.2, 4.75, 1.05), ('BluffB', -274.8, -17.2, 4.6, .9), ('Cobbles', -271.6, -28.6, 1., 1.2), ('ShelfB', -211.4, -52.6, .9, .7)]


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


def landing(height):
    """From the river door down to the watch boat: a terrace, a stair that turns, the river gate, the quay and its jetty."""
    import harbour; m = Mesh(); r = np.random.default_rng(23); L = Mesh()
    harbour.pave(m, box(-223.4, -24.6, HEAD[0], -19.4), Z-.02, 'flags'); a = steps(m, HEAD, 0., 2.5, Z-.02, STEP, .345, r); tx = HEAD[0]+a; harbour.pave(m, box(tx-.05, -24.6, -206.4, -20.2), STEP, 'flags'); b = steps(m, (-208.4, -20.25), math.pi/2, 2.5, STEP, QUAY, .325, r); yb = -20.25+b
    # the great revetment under the landing and beside the lower flight, seen across the water
    revet(m, [(-206.4, -24.6), (-206.4, -20.2)], QUAY, [STEP+.85]*2, .42); revet(m, [(-206.7, -20.2), (-206.7, yb)], QUAY, [STEP+.85, QUAY+.95], .42); revet(m, [(-210.1, -20.1), (-210.1, yb+.1)], QUAY, [STEP+1.15, QUAY+3.6], 1.5)
    h = lambda x, y: float(height(x, y))
    revet(m, [(-210.2, -20.05), (tx+.2, -20.45), (HEAD[0], -20.45)], STEP, [STEP+1.2, STEP+1.2, Z+.75], .5); revet(m, [(HEAD[0], -23.55), (tx+.2, -23.55)], STEP, [Z+.75, STEP+1.0], .5); revet(m, [(tx+.2, -24.6), (-206.4, -24.6)], STEP-3, [STEP+.85]*2, .42)
    revet(m, [(HEAD[0], -24.6), (HEAD[0], -23.5)], Z-2, [Z+.8]*2, .4); revet(m, [(HEAD[0], -20.5), (HEAD[0], -19.4)], Z-2, [Z+.8]*2, .4); revet(m, [(HEAD[0], -19.4), (-223.2, -19.4)], Z-2, [Z+.8]*2, .4); revet(m, [(-223.2, -24.6), (HEAD[0], -24.6)], Z-2, [Z+.8]*2, .4)
    revet(m, [(-206.6, -32.4), (-206.6, -24.7)], QUAY, [QUAY+3.6, QUAY+3.0], 1.5); revet(m, [(-193.9, -32.6), (-206.7, -32.6)], QUAY, [QUAY+.7, QUAY+3.4], 1.4); revet(m, [(-210.8, -9.0), (-193.9, -9.0)], QUAY, [QUAY+3.2, QUAY+.5], 1.4); revet(m, [(-210.7, -13.4), (-210.7, -9.0)], QUAY, [QUAY+3.6, QUAY+3.2], 1.4)
    gatehouse(m, r); harbour.pave(m, QUAYS, QUAY, 'flags')
    for i, (P, U, c, N) in enumerate(m.parts['flags']): e = np.clip((P[..., 0]+193.6+7)/7, 0, 1)*(P[..., 2] < QUAY+.5); m.parts['flags'][i] = (P, U, np.broadcast_to(c, P.shape)*(1-e[..., None]*np.array([.34, .22, .40])), N)
    revet(m, [(-193.6, -32.4), (-193.6, -9.2)], -1.2, [QUAY-.14]*2, .7); harbour.jetty(m, (-193.5, -22.), 0., 15.2, 2.2, z=QUAY); harbour.jetty(m, (-179.5, -22.9), -math.pi/2, 4.4, 2.6, z=QUAY)
    for y in (-28.6, -25.2, -18.6, -14.4, -10.6): m.lathe('ashlar', (-194.15, y, QUAY), [(.22, 0), (.19, .34), (.26, .42), (.26, .56), (.06, .64)], 7, .85); m.solid((-194.15, y, QUAY+.3), (.4, .4, .6))
    for t, w in ((-.55, .5), (.6, .4)): m.beam('timber', (-206.5, -17+t, QUAY+.9), (-206.5, -17+t, QUAY+.9001+w), .1, .1)
    shed(m); return m


def gatehouse(m, r):
    """The river gate: a squat arch over the stair's foot with a watch room of one window."""
    y0, y1, x0, x1 = -13.3, -10.9, -210.7, -206.1; H = 4.6; z = QUAY; w = (x1-x0)/2; tint = weather(z, None); top = z+H
    for p, q in (((x1, y1), (x0, y1)), ((x0, y0), (x1, y0))):
        f = Face([*p, z-2], [*q, z-2], [*p, top], [*q, top]); o = outline('round', w, 2., 2., 2.7, 5); skin(m, f, [o], tint, step=2.4, rows=(2., 3.2)); band(m, f, o, .36, .1, 'ashlar', (0, .12)); quoins(m, f, (0, 1), 1.6, f.H, r)
        A = f.at(o[:, 0], o[:, 1]); d = np.array([0, y0-y1 if f.out[1] > 0 else y1-y0, 0])/2
        for i in range(1, len(o)): j = (i+1) % len(o); m.quad('bond', A[j], A[i], A[i]+d, A[j]+d, None, .6)
    for x, g in ((x0, -1), (x1, 1)): q = [[x, y0, z-2], [x, y1, z-2], [x, y1, top], [x, y0, top]]; q = q if g > 0 else q[::-1]; m.quad('bond', *q, None, tint(np.array(q)))
    for x in (-1, 1): m.solid(((x0+x1)/2+x*(w+1.)/2, (y0+y1)/2, z+1.8), (w-1., y1-y0, H+.4))
    m.solid(((x0+x1)/2, (y0+y1)/2, z+(2.7+H)/2), (2., y1-y0, H-2.7)); s = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); s = inset(s, -.24); storey(m, s, top, top+2.1, r, 2, (1,), .7, 1.1); cap(m, s, top+2.1, .75, .66)


def shed(m):
    """The watch boat's shed: open to the river, reed roof on river poles, a slip of rollers down to the water."""
    x0, x1, y0, y1 = -204.2, -195.2, -31.6, -26.6; z = QUAY
    for x in np.linspace(x0, x1, 4):
        for y in (y0, y1): m.lathe('bark', (x, y, z-.2), [(.17, 0), (.14, 3.15)], 6, .85); m.solid((x, y, z+1.4), (.3, .3, 3.))
        m.beam('timber', (x, y0-.3, z+2.9), (x, y1+.3, z+2.9), .16, .2, .8, ends=True); m.beam('timber', (x, y0, z+2.1), (x, y0+.8, z+2.85), .1, .12, .8); m.beam('timber', (x, y1, z+2.1), (x, y1-.8, z+2.85), .1, .12, .8)
    for y in (y0, y1): m.beam('timber', (x0-.4, y, z+2.74), (x1+.4, y, z+2.74), .17, .17, .85, ends=True)
    q = np.array([(x0-.1, y0-.1), (x1+.1, y0-.1), (x1+.1, y1+.1), (x0-.1, y1+.1)]); R = 2.5+.75; roof(m, q, z+2.95, lambda d: 2.35*math.sin(min(d/R, 1)*math.pi/2)**.9, 'thatch', .75, (1, 3), (0., R*.35, R*.7, R+1), .2, .32, 'thatch', wall='weave')
    for v in ([(x0, y0, z), (x0, y1, z), (x0, y1, z+2.2), (x0, y0, z+2.2)],): m.quad('weave', *v, None, .85); m.quad('weave', *[(a-.04, b, c) for a, b, c in v[::-1]], None, .7)
    v = [(x0, y0, z), (x0+6, y0, z), (x0+6, y0, z+1.7), (x0, y0, z+2.2)]; m.quad('weave', *v, None, .85); m.quad('weave', *[(a, b+.04, c) for a, b, c in v[::-1]], None, .7)
    for i, x in enumerate(np.arange(-202.6, -194, 1.5)): m.beam('bark', (x, y0+1.1, z+.05), (x+.1, y1-1.2, z+.05), .16, .16, .8, ends=True)
    for y in (y0+1.5, y1-1.6): m.beam('timber', (-203, y, z+.16), (-189.6, y, -.9), .2, .16, .75, ends=True) if False else m.beam('timber', (-194.2, y, z+.08), (-188.6, y, -.8), .22, .2, .75, ends=True)
    for x in np.arange(-193.4, -188.8, .9): t = (x+194.2)/5.6; m.beam('bark', (x, y0+1.2, z+.2-(z+.88)*t), (x, y1-1.3, z+.2-(z+.88)*t), .14, .14, .7, ends=True)


def stakes(m, a, b, height, r):
    """Sharpened stakes along the brow, leaning out."""
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b-a)); u = (b-a)/L; n = np.array([u[1], -u[0]])
    for s in np.arange(0, L, .62):
        if r.random() < .10: continue
        q = a+u*(s+r.uniform(-.1, .1)); z = float(height(*q)); h = r.uniform(1.7, 2.3); e = np.array([*(q+n*(.55+r.uniform(-.1, .2))+u*r.uniform(-.12, .12)), z+h]); o = np.array([*q, z-.4]); w = r.uniform(.16, .21); m.beam('bark', o, e, w, w, r.uniform(.7, .95)); d = (e-o)/np.linalg.norm(e-o); x = np.cross(d, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(x, d); K = [e+(x*i+y*j)*w/2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): m.tris('timber', np.array([[K[(i+1) % 4], K[i], e+d*.42]]), np.array([[[0, .1], [.1, .1], [.05, .3]]]), 1.15)
    m.beam('timber', [*(a+n*.18), float(height(*a))+.75], [*(b+n*.18), float(height(*b))+.75], .1, .12, .8)


def outworks(height):
    """What stands before the walls: stakes on the brow, and the broken end of an older wall by the toll bar."""
    m = Mesh(); r = np.random.default_rng(9); stakes(m, (-219.6, -18.4), (-220.6, -8.4), height, r); stakes(m, (-222.6, -7.4), (-262., -7.0), height, r); stakes(m, (-219.8, -45.5), (-219.8, -56.4), height, r); stakes(m, (-271., -47.), (-271., -23.) if False else (-271.6, -41.6), height, r)
    d = np.array([math.cos(math.pi/4), math.sin(math.pi/4)]); o = np.array([-219., -36.]); n = np.array([d[1], -d[0]]); S = np.array([3.1, 4.0, 4.9, 5.8, 6.7, 7.4]); H = np.array([2.5, 2.7, 1.9, 1.6, .8, .3]); g = [float(height(*(o+d*s))) for s in S]
    for i in range(5):
        A, B = o+d*S[i], o+d*S[i+1]; za, zb = g[i], g[i+1]
        for k in (-1, 1): q = [[*(A+n*k*.42), za-.8], [*(B+n*k*.42), zb-.8], [*(B+n*k*.34), zb+H[i+1]], [*(A+n*k*.34), za+H[i]]]; q = np.array(q if k > 0 else q[::-1]); m.quad('bond', *q, None, weather(za, None)(q))
        m.quad('rubble', [*(A+n*.34), za+H[i]], [*(B+n*.34), zb+H[i+1]], [*(B-n*.34), zb+H[i+1]], [*(A-n*.34), za+H[i]], None, .9); m.solid([*(A+B)/2, za+H[i]/2-.2], (.95, .8, H[i]), math.pi/4)
    A = o+d*S[0]; m.quad('ashlar', [*(A-n*.36), g[0]-.8], [*(A+n*.36), g[0]-.8], [*(A+n*.36), g[0]+2.5], [*(A-n*.36), g[0]+2.5], None, .85) if False else m.quad('ashlar', [*(A-n*.42), g[0]-.8], [*(A+n*.42), g[0]-.8], [*(A+n*.34), g[0]+2.5], [*(A-n*.34), g[0]+2.5], None, .85); return m


def path(height):
    """The guard's worn way from the gate along the wall to the river door, and the mud where boats are hauled."""
    m = Mesh(); r = np.random.default_rng(12); q = np.array([(-218.4, -33.6), (-219.8, -30.), (-221., -27.6), (-221.2, -25.8), (-220.6, -24.2)]); S = np.linspace(0, 1, 9); i = np.interp(S*4, range(5), range(5)); P = np.column_stack([np.interp(i, range(5), q[:, k]) for k in (0, 1)]); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; v = np.stack([-t[:, 1], t[:, 0]], 1); o = np.array([-.85, -.6, 0, .6, .85])
    E = P[:, None]+v[:, None]*(o[None, :, None]*r.uniform(.85, 1.15, (9, 5, 1))); H = height(E[..., 0], E[..., 1])+.05; H[:, [0, -1]] -= .15; m.grid('flags', np.dstack([E, H]), E/4, np.broadcast_to(np.array([.45, .8, .95, .8, .45])[None, :, None]*np.array([1., .92, .78]), (9, 5, 3)), True, True); return m


def place(p, height):
    """Everything outside the walls; returns the deck's height for the watchman."""
    own = 'FortThornmoth'; p.world('FortJetty', landing(height), own); p.world('FortOutworks', outworks(height).add(path(height)), own); r = np.random.default_rng(77)
    for k, m in stones().items(): p.piece(k, m)
    for k, x, y, yaw, s in SET: g = min(float(height(x+a, y+b)) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))); p.put('FortRock'+k, (x, y, max(g, -.6)-(.55*s if k[:2] in ('Bl', 'Sh') else .15)), yaw, s, own)
    out = sh.union_all([QUAYS.buffer(.8), box(-219, -25.5, -205.8, -13)]); got = 0
    for _ in range(400):          # small stone gathers at the feet of great stone and along the water
        k, x, y, yaw, s = SET[int(r.integers(len(SET)))]; q = np.array([x, y])+r.uniform(2, 4.5)*np.array([math.sin(yaw), -math.cos(yaw)])+r.normal(0, 1.4, 2); z = float(height(*q))
        if got >= 26 or z < -.7 or z > Z-.4 or out.contains(sh.Point(q)): continue
        p.put('FortRock'+('Cobbles' if r.random() < .75 else 'BoulderA'), (*q, z-.08), float(r.uniform(0, 6.3)), float(r.uniform(.55, 1.05)), own); got += 1
    p.put('Skiff', (-181.6, -19.6, -.02), .06, 1.15, own); p.put('Skiff', (-199.6, -29.1, QUAY+.18), .03, 1.05, own); p.put('LampPost', (-194.8, -20.2, QUAY), 0., 1., own); p.put('LampPost', (-205.6, -23.4, STEP), 0., .9, own) if False else None; p.put('FireBowl', (-205.4, -15.4, QUAY), 0., 1., own)
    return QUAY

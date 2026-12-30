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
from sheets import metal as _m
from carpentry import SPAR, TIMBER, REED, ROPE, beam, trunk, bind, boards, canes, matting, thatched, roll, mudded

IRON = craft.Stock('metal', _m.rows(1), .5, 'iron', whole=_m.EDGED); BRONZE = craft.Stock('metal', _m.rows(0), .5, 'bronze', whole=_m.EDGED)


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
    """Dressed corner stones, long and short by turns, just proud of the wall."""
    h = h0; k = int(r.integers(2))
    while h < h1-.2:
        t = min(float(r.uniform(.40, .60)), h1-h)
        for e in ends:
            w = (.62, .36)[(k+e) % 2]*r.uniform(.9, 1.1); a, b = (0, w) if e == 0 else (f.L-w, f.L); q = f.at([a, b, b, a], [h+.012, h+.012, h+t-.012, h+t-.012], .015); u = r.random()*3; c = r.uniform(.72, 1.02)*(.72+.28*min(1, max(0, (h-3.4)/1.6)))
            m.quad('ashlar', *q, [(u, h/3), (u+w/3, h/3), (u+w/3, (h+t)/3), (u, (h+t)/3)], np.array([1., .96, .88])*c)
        h += t; k += 1


def patch(f, s, y, w, t, r):
    """The outline of a hole once breached and walled up again: it steps from stone to stone, as a mason toothed it in."""
    n = max(2, round(t/.42)); h = np.linspace(y-t/2, y+t/2, n+1); half = lambda k: w/2*math.sqrt(max(.12, 1-(2*(k+.5)/n-1)**2)); L = [s-half(k)*r.uniform(.8, 1.12) for k in range(n)]; R = [s+half(k)*r.uniform(.8, 1.12) for k in range(n)]
    return np.array([v for k in range(n) for v in ((R[k], h[k]), (R[k], h[k+1]))]+[v for k in range(n)[::-1] for v in ((L[k], h[k+1]), (L[k], h[k]))])


def fill(m, f, o, tint, mat='rubble'):
    """The stone in a walled-up hole, laid just proud and 4 cm over the wall round it: no light comes through the seam."""
    o = np.array(sh.geometry.polygon.orient(Polygon(o).buffer(.04, join_style='mitre')).exterior.coords)[:-1]
    P = f.at(o[:, 0], o[:, 1], .02); m.poly(mat, P, f.uv(o[:, 0], o[:, 1], mat)+.37, tint(P)*np.array([1.25, 1.12, .95]))


STONES = np.array([(0.457, 0.4873, 0.0723, 0.0576), (0.6309, 0.4854, 0.0645, 0.0557), (0.1421, 0.4858, 0.0659, 0.0571), (0.6577, 0.7788, 0.0552, 0.0435), (0.6782, 0.6816, 0.0522, 0.0449), (0.8472, 0.4868, 0.0483, 0.0542), (0.7993, 0.6816, 0.0542, 0.0469), (0.7578, 0.2856, 0.0879, 0.0454), (0.8691, 0.7817, 0.126, 0.0425), (0.5718, 0.6802, 0.0425, 0.0454), (0.5654, 0.2847, 0.0732, 0.0425), (0.353, 0.2866, 0.0923, 0.0425), (0.4795, 0.7788, 0.0762, 0.0425), (0.1846, 0.2871, 0.0664, 0.043), (0.2568, 0.7798, 0.0898, 0.0415), (0.4575, 0.7793, 0.0991, 0.042), (0.6841, 0.5903, 0.064, 0.0376)])          # single stones of the ashlar sheet, found between its joints: the middle of each and half its width and height


def onestone(g, w, h):
    """uv of a face w by h that shows one stone and no joint: (middle, scale a metre each way)."""
    k = STONES[g.integers(len(STONES), size=5)]; q = np.minimum(k[:, 2]*.86/(w/2), k[:, 3]*.86/(h/2)); r = k[int(np.argmax(np.minimum(q, 1/3.)))]; return r[:2], np.minimum(1/3., r[2:]*.86/np.array([w/2, h/2]))


def stonebox(m, c, size, yaw, col, top, skip, g):
    """A block with one stone of the sheet on every face."""
    for k in 'senwtb':
        if k in skip: continue
        w, h = (size[1 if k in 'ew' else 0], size[1] if k in 'tb' else size[2]); o, s_ = onestone(g, w, h); a, b = w/2*s_[0], h/2*s_[1]; m.box('ashlar', c, size, yaw, col, top, ''.join(q for q in 'senwtb' if q != k), uv=[(o[0]-a, o[1]-b), (o[0]+a, o[1]-b), (o[0]+a, o[1]+b), (o[0]-a, o[1]+b)])


def merlons(m, a, u, n, s0, s1, z, r, y, every=1.85, thick=.55, off=.62, lost=.07, gaps=()):
    k = max(1, int((s1-s0-.9)/every)); g = (s1-s0-.9)/max(k, 1)
    for i in range(k+1):
        c = a+u*(s0+.45+g*i)-n*off; x = r.random(); h = .86 if x > lost*2 else .34 if x > lost else 0
        if not h or any(abs(s0+.45+g*i-q) < e/2+.5 for q, e in gaps): continue
        zz = z          # laid, not cut: courses of squared stone, each with its own length and joint
        while zz < z+h-.05:
            t = min(r.uniform(.24, .36), z+h-zz); t = z+h-zz if z+h-zz-t < .14 else t; x0 = r.uniform(-.18, .18)
            for p_, q_, hid in ((-.51, x0-.003, 'e'), (x0+.003, .51, 'w')): stonebox(m, [*(c+u*((p_+q_)/2+r.uniform(-.006, .006))+n*r.uniform(-.004, .004)), zz], (q_-p_, thick*r.uniform(.985, 1.015), t-.002), y, np.array([1., .97, .90])*r.uniform(.74, 1.02), 1. if zz+t < z+h-.01 else .97, 'b'+hid+('t' if zz+t < z+h-.01 else ''), r)
            zz += t
        m.box('ashlar', [*c, z], (1.012, thick-.006, h-.02), y, .42, 1., 't')          # the mortared heart: no light comes through a joint
        x0 = r.uniform(-.12, .12)          # two coping stones, their own joint, laid over the heart
        if h > .5: [stonebox(m, [*(c+u*(p_+q_)/2), z+h-.01+dz], (q_-p_-.006, thick+.10, .12), y, np.array([1., .98, .93])*r.uniform(.68, .95), .93, '', r) for p_, q_, dz in ((-.55, x0, 0.), (x0, .55, r.uniform(-.006, .012)))]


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
            o = outline('round', f.L*(i+.5)/arches+(0 if arches > 1 else 0), .72, w, t, 2); hs.append(o); opening(m, f, o, .3, 'ashlar', rect=lambda uv, i=i: cell(OPEN['win_grille' if i in lit else 'win_lattice'], uv), proud=.045); band(m, f, o, .16, .045, 'ashlar', (0, .08))
        panel(m, f, 'bond', hs, tint=tint); quoins(m, f, (0, 1), 0, f.H, r)
        for h, e in ((-.02, .16), (.52, .07)): v = [f.at(x, h+c, d) for x, c, d in ((-e, 0, e), (f.L+e, 0, e), (f.L+e, .15, e), (-e, .15, e))]; m.quad('ashlar', *v, None, .95); m.quad('ashlar', v[3], v[2], f.at(f.L, h+.15), f.at(0, h+.15), None, .95); m.quad('ashlar', f.at(0, h), f.at(f.L, h), v[1], v[0], None, .45)
        n = f.out[:2]; y = f.yaw(); K = max(4, round(f.L/.95))
        for i in range(K): c = f.at(f.L*(i+.5)/K, 0)[:2]; m.box('ashlar', [*(c-n*.02), z0-.46], (.26, .42, .46), y, .82, 1., 'tn'); 
    m.poly('ashlar', np.column_stack((q[::-1], np.full(4, z0))), None, .4)


def shaft(m, c, h, top, taper, r, slits=(), foot=FOOT, mat='bond', lit=()):
    """A leaning square tower up to `top`. Returns its outline there."""
    q = square(*c, h); t = inset(q, taper); tint = weather(Z, top)
    for k in range(4):
        f = Face([*q[k], foot], [*q[(k+1) % 4], foot], [*t[k], top], [*t[(k+1) % 4], top]); hs = []
        for i, (s, z) in enumerate(slits):
            glow = (k, i) in lit; o = outline('round', f.L*s, z-foot, .8, 1.5, 3) if glow else slit(f.L*s, z-foot); hs.append(o); opening(m, f, o, .34, 'ashlar', rect=lambda uv, g=glow: cell(OPEN['win_grille' if g else 'dark'], uv), proud=.04); band(m, f, o, .15, .04, 'ashlar', (0, .08), skipbase=False)
        p = [patch(f, f.L*r.uniform(.3, .7), r.uniform(4.4, 5.6), r.uniform(1.2, 2.), r.uniform(.8, 1.4), r)] if r.random() < .6 and not any(z < Z+3.4 for _, z in slits) else []
        skin(m, f, hs+p, tint, mat, 3.4, (3.5, 4.5, 6., 9., 12.)); [fill(m, f, x, tint) for x in p]; quoins(m, f, (0, 1), 3., f.H, r)
    m.solid((*c, (foot+top)/2), (2*h-taper, 2*h-taper, top-foot)); return t


def rolls(m, q, z, sec, over, gables=(), col=1., mat='tile'):
    """The round cover tiles of a roof as shapes: one from eave to ridge over every joint of the sheet's pans."""
    from lite.parts import planes
    p = np.asarray(q, float); n = len(p); o = inset(p, [-over*(.6 if i in gables else 1) for i in range(n)]); k = TILE[mat]; g = np.random.default_rng(int(abs(p.sum())*7) % 9999)
    for i, f, d in planes(o, gables, (0., 1e3)):
        a, b = o[i], o[(i+1) % n]; e = (b-a)/np.hypot(*(b-a)); w = np.array([-e[1], e[0]]); S, D = (f-a)@e, (f-a)@w; sl = math.hypot(1, sec(1.)-sec(0.)); nn = craft.unit(np.array([*(-w*(sec(1.)-sec(0.))), 1.])); e3 = np.array([*e, 0.])
        for s in np.arange(math.ceil((S.min()+.05)*12/k), (S.max()-.05)*12/k)*k/12:
            x = [D[j]+(D[(j+1) % len(f)]-D[j])*(s-S[j])/(S[(j+1) % len(f)]-S[j]) for j in range(len(f)) if (S[j]-s)*(S[(j+1) % len(f)]-s) <= 0 and abs(S[j]-S[(j+1) % len(f)]) > 1e-6]
            if len(x) < 2 or max(x)-min(x) < .3: continue
            d0, d1 = min(x)-(.05 if min(x) < .02 else 0), max(x)-.04; P = lambda d, y, h: np.array([*(a+e*(s+y)+w*d), z+sec(d)])+nn*h; r_ = .056*g.uniform(.92, 1.08); h = .070; u = (s/k+(.5+int(g.integers(12)))/12) % 1; c = col*g.uniform(.86, 1.10)
            for y in (-1, 1): Q = [P(d0, y*r_, -.01), P(d0, 0, h), P(d1, 0, h), P(d1, y*r_, -.01)]; uv = [(u+y*.022, d0*sl/k), (u, d0*sl/k), (u, d1*sl/k), (u+y*.022, d1*sl/k)]; N = [craft.unit(nn*.5+e3*y), nn, nn, craft.unit(nn*.5+e3*y)]; o_ = slice(None) if np.cross(Q[1]-Q[0], Q[3]-Q[0])@nn > 0 else slice(None, None, -1); m.quad(mat, *Q[o_], uv[o_], [c*.8, c*1.08, c*1.08, c*.8][o_], N[o_])
            if d0 < 0: m.tris(mat, np.array([[P(d0, -r_, -.01), P(d0, r_, -.01), P(d0, 0, h)]]), np.array([[(u-.02, .1), (u+.02, .1), (u, .13)]]), .22)


def ridgetiles(m, a, b, r=.15, col=1., seed=0):
    """Half-round tiles lapped up a hip or along a ridge, each a little wider at its lower end, bedded in mortar; the lowest closed."""
    a, b = np.asarray(a, float), np.asarray(b, float); a, b = (a, b) if a[2] <= b[2] else (b, a); d = b-a; L = np.linalg.norm(d); t = d/L; x = craft.unit(np.cross(t, (0, 0, 1.))); y = np.cross(x, t); y = y if y[2] > 0 else -y; n = max(1, round(L/.48)); g = np.random.default_rng(int(abs(a.sum()+b.sum())*13) % 9999+seed); A = np.linspace(0, math.pi, 4)
    for i in range(n):
        p, q = a+d*i/n-t*.05, a+d*(i+1)/n; w = g.uniform(-.008, .008); c = col*np.array([1., .96, .94])*g.uniform(.80, 1.14); R0, R1 = r*1.12, r*.92; u = (int(g.integers(12))+.5)/12; v = g.uniform(0, 1)
        E = [[o+x*(math.cos(k)*R+w)+y*(math.sin(k)*R*.92-.05) for k in A] for o, R in ((p, R0), (q, R1))]; N = [x*math.cos(k)+y*math.sin(k) for k in A]
        for j in range(3):
            Q = [E[0][j], E[0][j+1], E[1][j+1], E[1][j]]; f = np.cross(Q[1]-Q[0], Q[3]-Q[0])@(N[j]+N[j+1]) > 0; U = [(u-.03+.06*j/3, v), (u-.03+.06*(j+1)/3, v), (u-.03+.06*(j+1)/3, v+.21), (u-.03+.06*j/3, v+.21)]; M = [N[j], N[j+1], N[j+1], N[j]]; K = [c*.86, c*.86, c*1.04, c*1.04]; o_ = slice(None) if f else slice(None, None, -1); m.quad('tile', *Q[o_], U[o_], K[o_], M[o_])
        e = E[0]; T_ = [[e[0], e[k+1], e[k]] for k in (1, 2)]; T_ = [w_ if np.cross(w_[1]-w_[0], w_[2]-w_[0])@t < 0 else w_[::-1] for w_ in T_]; m.tris('ashlar' if i == 0 else 'tile', np.array(T_), np.tile([[u-.02, v], [u+.02, v], [u, v+.03]], (2, 1, 1)), .8 if i == 0 else .32)


def bedded(m, a, b):
    """A hip or ridge as it is made: a fillet of mortar over the cut ends of the tiles, then the round tiles. No sky through it."""
    a, b = np.asarray(a, float), np.asarray(b, float); m.beam('ashlar', a+[0, 0, .015], b+[0, 0, .015], .30, .13, np.array([.80, .70, .62]), None, ends=True); ridgetiles(m, a+[0, 0, .06], b+[0, 0, .06])


def cap(m, q, z, over, pitch, mat='tile', col=1.):
    if mat == 'thatch': return thatched(m, q, z, lambda d: d*pitch, over, col=col, seed=int(abs(q[0][0]*7)) % 99)
    sec = lambda d: d*pitch; top, R = roof(m, q, z, sec, mat, over, (), (0., 9.), 0., tails=1.7 if mat == 'tile' else 0., thick=.16 if mat == 'tile' else .34, soffit='spar' if mat == 'tile' else 'thatch', col=col)
    if mat == 'tile':
        rolls(m, q, z, sec, over, col=col)
        for a, b in ridges(q, (), over, sec, z):
            if math.dist(a, b) > .3: bedded(m, a, b)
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
            m.quad('bond', [*(B-n*thick), min(za, zb)-1.], [*(A-n*thick), min(za, zb)-1.], [*(A-n*thick), za+.16], [*(B-n*thick), zb+.16], None, .6)
        g_ = np.random.default_rng(int(abs(a.sum()*31+b.sum()*17)) % 9973); C = cuts(L, 3.)/L; wd = thick+.1; o, k = onestone(g_, .4, wd+.18); kv = k[1] if wd < 1. else 1/3; e0 = g_.random(); sl = math.hypot(L, tb-ta)/3; y0 = o[1]-(wd+.18)/2*kv; y1, y2 = y0+.18*kv, y0+(.18+wd)*kv
        for s, e in zip(C, C[1:]):          # the coping: one course of the sheet's stones laid along the wall's slope, over its edge and its top, so its joints run through both
            A, B = a+(b-a)*s, a+(b-a)*e; za, zb = ta+(tb-ta)*s, ta+(tb-ta)*e; x0, x1 = e0+sl*s, e0+sl*e
            m.quad('ashlar', [*(A+n*.1), za+.16], [*(B+n*.1), zb+.16], [*(B-n*thick), zb+.16], [*(A-n*thick), za+.16], [(x0, y1), (x1, y1), (x1, y2), (x0, y2)], .9); m.quad('ashlar', [*(A+n*.1), za-.02], [*(B+n*.1), zb-.02], [*(B+n*.1), zb+.16], [*(A+n*.1), za+.16], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .95); m.quad('ashlar', [*(A-n*.02), za-.02], [*(B-n*.02), zb-.02], [*(B+n*.1), zb-.02], [*(A+n*.1), za-.02], None, .5)
        for q, t, g in ((a, ta, -1), (b, tb, 1)): v = [[*(q+n*.14), z0-2.4], [*(q-n*thick), z0-2.4], [*(q-n*thick), t+.16], [*q, t+.16]]; m.quad('bond', *(v if g > 0 else v[::-1]), None, .75); v = [[*q, t-.02], [*(q+n*.1), t-.02], [*(q+n*.1), t+.16], [*q, t+.16]]; m.quad('ashlar', *(v[::-1] if g > 0 else v), None, .85)
        m.hull([(*(q+n*d), z) for q, t in ((a, ta), (b, tb)) for d in (.1, -thick) for z in (z0-1, t+.16)])


def steps(m, c, yaw, w, z1, z0, run, r):
    """A flight worn in its middle, two stones to a tread, each with its lip over the riser. Returns its length."""
    LIP = .055; r_ = np.random.default_rng(int(abs(z1*97+w*31)) % 9973); n = max(1, round((z1-z0)/.205)); h = (z1-z0)/n; u = np.array([math.cos(yaw), math.sin(yaw)]); v = np.array([-u[1], u[0]]); c = np.array(c, float); P = lambda s, t, z: np.array([*(c+u*s+v*t), z]); T_ = [-w/2, r.uniform(-.12, .12)*w, w/2]
    for i in range(n):
        z = z1-h*(i+1); k = r.uniform(.8, 1.02, 2); T_[1] = r.uniform(-.14, .14)*w
        o, q = onestone(r_, .4, h); e = r_.random(); m.quad('ashlar', P(i*run, -w/2, z-.03), P(i*run, w/2, z-.03), P(i*run, w/2, z+h-.028), P(i*run, -w/2, z+h-.028), [(e, o[1]-h/2*q[1]), (e+w/3, o[1]-h/2*q[1]), (e+w/3, o[1]+h/2*q[1]), (e, o[1]+h/2*q[1])], .42)          # the riser: the stones of one course, up behind the lip and down behind the tread
        for j in range(2):
            a, b = T_[j], T_[j+1]; da, db = [.0 if abs(t) > w/3 else .025 for t in (a, b)]; o, q = onestone(r_, b-a, run); hu, ht = (b-a)/2*q[0], run/2*q[1]; col = k[j]*np.array([1., .98, .90]); ux = lambda lo, hi: [(o[0]-hu, o[1]+lo*ht), (o[0]+hu, o[1]+lo*ht), (o[0]+hu, o[1]+hi*ht), (o[0]-hu, o[1]+hi*ht)]; e = i*run+.03
            m.quad('ashlar', P(e, a, z+h-LIP-da), P(e, b, z+h-LIP-db), P(e, b, z+h-db), P(e, a, z+h-da), ux(.6, 1), col*.86)          # the lip the feet have worn
            m.quad('ashlar', P(i*run, a, z-da), P((i+1)*run+.03, a, z-da), P((i+1)*run+.03, b, z-db), P(i*run, b, z-db), [(o[0]-hu, o[1]-ht), (o[0]-hu, o[1]+ht), (o[0]+hu, o[1]+ht), (o[0]+hu, o[1]-ht)], col)
    m.hull([P(s, g*w/2, q) for g in (-1, 1) for s, q in ((0, z1), (0, z1-1.2), (n*run, z0), (n*run, z0-1.2))]); return n*run


def gallery(m, a, u, n, s0, s1, H):
    """The keepers' fighting gallery over the river door: river poles on struts, a split-board floor, upright reed bound with withies, a deep reed roof."""
    P = lambda s, d, z: np.array([*(a+u*s+n*d), z]); w = Z+H-.35; o = LEAN*(H+3.5); d = 1.25; S = np.linspace(s0, s1, 5)
    for i, s in enumerate(S):
        trunk(m, P(s, -.9, w-.02), P(s, d+.32, w), .105, .095, .85); trunk(m, P(s, -o+.06, w-1.75), P(s, d+.02, w-.08), .085, .075, .8, cap=False); trunk(m, P(s, d, w-.05), P(s, d, w+2.25), .08, .07, .9, bend=.02); trunk(m, P(s, -.75, w+.2), P(s, -.75, w+3.0), .08, .07, .8, cap=False); bind(m, P(s, d, w), (0, 0, 1), .24, 4, .02)
    boards(m, P(s0-.15, -.4, 0), u, n, s1-s0+.3, d+.45, w+.15, .27, seed=8); [trunk(m, P(s0-.3, x, z), P(s1+.3, x, z), .065, .055, .85) for x, z in ((d+.03, w+2.2), (-.75, w+2.95), (d+.08, w+1.02))]
    for i, (p, q) in enumerate(zip(S, S[1:])): canes(m, P(p+.05, d+.10, 0)[:2], P(q-.05, d+.10, 0)[:2], w-.18, (1.35, 1.95, 1.2, 1.7)[i], (1.35, 1.85, 1.3, 1.55)[i], seed=i, ragged=.07, ties=(.18, .82))
    canes(m, P(s0-.08, -.35, 0)[:2], P(s0-.08, d, 0)[:2], w, 1.45, seed=7, ties=(.5,)); canes(m, P(s1+.08, d, 0)[:2], P(s1+.08, -.35, 0)[:2], w, 1.45, seed=8, ties=(.5,))
    q = np.array([P(s0-.1, d+.05, 0)[:2], P(s1+.1, d+.05, 0)[:2], P(s1+.1, -.95, 0)[:2], P(s0-.1, -.95, 0)[:2]]); thatched(m, q, w+2.05, lambda x: 1.75*math.sin(min(x/1.65, 1)*1.45)**.95, .55, (1, 3), .62, .62, .13, seed=4); m.solid([*(a+u*(s0+s1)/2+n*.45), w], (s1-s0, 1.9, .3), math.atan2(u[1], u[0]))
    from fittings import REED; rv = lambda k: REED.v('mat', .04+.9*min(max(k, 0), 1.75)/1.75)
    for s in (s0+.02, s1-.02):          # the ends closed with a plaited panel under the straw
        E = np.linspace(-.95, d+.05, 9); hz = [max(0., 1.75*math.sin(max(0., min(min(e+.95, d+.05-e)/1.65, 1))*1.45)**.95-.03) for e in E]
        for i in range(8): q_ = [P(s, E[i], w+2.0), P(s, E[i+1], w+2.0), P(s, E[i+1], w+2.05+hz[i+1]), P(s, E[i], w+2.05+hz[i])]; uv = [(E[i]/2, rv(0)), (E[i+1]/2, rv(0)), (E[i+1]/2, rv(hz[i+1])), (E[i]/2, rv(hz[i]))]; [m.quad('reed', *q_[::o], uv[::o], .8) for o in (1, -1)]


def leanto(m, a, u, n, s0, s1, d, z, hi, lo, mat='tile', seed=0, verge=.3):
    """A roof on river poles against a wall; n points away from the wall. verge: how far it runs past its end posts' line."""
    P = lambda s, e, h: np.array([*(a+u*s+n*e), z+h]); L = s1-s0; N = max(2, round(L/2.6)+1); y = math.atan2(u[1], u[0])
    if mat == 'tile':
        k = TILE[mat]; r_ = math.hypot(d+.4, hi-lo); q = [P(s0-verge, d+.4, lo-.1), P(s1+verge, d+.4, lo-.1), P(s1+verge, 0, hi), P(s0-verge, 0, hi)]; q = q if np.cross(q[1]-q[0], q[3]-q[0])[2] > 0 else [q[1], q[0], q[3], q[2]]; m.quad(mat, *q, [(0, 0), ((L+2*verge)/k, 0), ((L+2*verge)/k, r_/k), (0, r_/k)], [.72, .72, 1., 1.]); under = [v-[0, 0, .14] for v in q]; m.quad('wood', *under[::-1], None, .45)
        for i, j in ((0, 1), (1, 2), (3, 0)): m.quad('spar', under[i], under[j], q[j], q[i], None, .8)
    for s in np.linspace(s0+.1, s1-.1, N):
        m.box('ashlar', P(s, d, -.1), (.42, .42, .34), y, .85, .85, 'b'); trunk(m, P(s, d, .2), P(s, d, lo-.02), .10, .09, .9, bend=.02); beam(m, P(s, 0, hi-.32), P(s, d+.3, lo-.18), .11, .14, .75); bind(m, P(s, d, lo-.22), (0, 0, 1), .22, 4, .018); m.solid(P(s, d, lo/2), (.25, .25, lo), 0.)
    for s, g in ((s, g) for s in np.linspace(s0+.1, s1-.1, N) for g in (-1, 1)):          # knee braces, and a stone built into the wall where there is one
        if s0-.05 < s+g*.62 < s1+.05: beam(m, P(s, d, lo-.80), P(s+g*.62, d, lo-.17), .085, .085, .78)
    if N == 2: [m.box('ashlar', P(s, d, lo-.52), (.36, .34, .36), y, .85, 1.12, '') for s in (s0-.12, s1+.12)]
    if mat == 'tile':          # the round cover tiles, seen from below as a row of ends past the eave; the two outermost run up the verge
        dn = P(0, d+.4, lo-.1)-P(0, 0, hi); up = np.cross(np.array([*u, 0.]), dn/np.linalg.norm(dn)); up *= np.sign(up[2]); W = np.array([*u, 0.]); n_ = max(2, round((L+2*verge)/.26)); g = np.random.default_rng(seed)
        for i in range(n_+1):
            s = s0-verge+(L+2*verge)*i/n_; e1 = d+.47+g.uniform(-.015, .02); e0 = 0. if i in (0, n_) else d-.55; at = lambda e: P(s, e, hi)+[0, 0, dn[2]*e/(d+.4)]; A = np.linspace(0, math.pi, 5); R = .085; ring = lambda e, k=1.: [at(e)+W*math.cos(t)*R*k+up*(math.sin(t)*R*k-.01) for t in A]; c = g.uniform(.72, 1.0); Lh = (e1-e0)/TILE[mat]
            m.grid(mat, np.array([ring(e0), ring(e1)]), np.array([[(.02+.10*j/4, v) for j in range(5)] for v in (0, Lh)]), c, True, float(np.cross(ring(e1)[2]-ring(e0)[2], ring(e0)[3]-ring(e0)[2])@up) > 0); lip, hole = ring(e1), ring(e1, .74)
            for j in range(4): f = [lip[j], lip[j+1], hole[j+1], hole[j]]; f = f if np.cross(f[1]-f[0], f[2]-f[1])@dn > 0 else f[::-1]; m.quad(mat, *f, [(.02, .02), (.06, .02), (.06, .04), (.02, .04)], c*.9)
            f = np.array(hole); f = f if np.cross(f[1]-f[0], f[2]-f[1])@dn > 0 else f[::-1]; m.poly(mat, f, np.array([(.05+.02*math.cos(t), .05+.02*math.sin(t)) for t in A]), .22)
    if mat == 'tile': [beam(m, P(s, d-.35, lo+.02), P(s, d+.52, lo-.30), .08, .10, .82) for s in np.arange(s0+.15, s1, .47)]
    trunk(m, P(s0-.35, d, lo-.1), P(s1+.35, d, lo-.1), .09, .08, .85)

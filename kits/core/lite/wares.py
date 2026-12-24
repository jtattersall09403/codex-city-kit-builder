"""The small things every place needs, made once: cloth, matting, lamps, and goods in what they are kept in.

    from lite import craft, wares
    WOOD  = craft.Stock('wood', wood.rows(), 2.)                                    # a city's own sheets, one stock each
    FIBRE = craft.Stock('fibre', fibre.rows(), 2., 'fibre')
    IRON  = craft.Stock('metal', metal.rows(0), metal.METRES, 'iron', whole=metal.EDGED)
    DYES  = wares.dyes(cloth_look)                                                  # the cloth sheet, a row for each cloth
    GOODS = wares.shelf(goods_look)                                                 # sheets/goods.py: pottery, sacking, heaps

    m.add(wares.cloth([bl, br, fr, fl], DYES, 'red', sag=.25, hem='swag', tie=FIBRE))
    m.add(wares.mat([tl, tr, br, bl], FIBRE, fringe=.14))
    m.add(wares.basket('greens', FIBRE, GOODS), (x, y, z), yaw)
    lamp, fires = wares.lantern('cage', 'bracket', metal=IRON, glass=GLASS)
    rows += wares.burn(fires, 'quay-lamp-1', (x, y, z), yaw, fixture='ARGColQuayLamp')

Everything returns a Mesh, stands on z = 0 with its front to -y, and wears the sheets it is given and no others. Nothing here
carries a city: the measures, the sheets, what lies in the basket and the pattern on the jar are the caller's.

Look in kits/core/furnish/table.json first. A shut crate, a shut barrel, a tied sack, an empty basket and a plain pot are held
there, the game's own, and are not made again: so a basket, a sack, a crate and a barrel here always show their goods, a jar is
the place's own pottery, and a pile is the stock of a store that nobody carries off.

From Thorn (cloth, lamps, goods), Highwater (mat), Tsonac (rolled hem, bowl), Ysan (gourd lamp) and Gideon (cage lamp).
"""
from dataclasses import dataclass, field
import math
import numpy as np
from . import craft, ironwork
from .mesh import Mesh

Z = np.array([0, 0, 1.])
_arr = lambda v: np.asarray(v, float)


# ------------------------------------------------------------------------------------------- stocks
def dyes(look, mat='cloth'):
    """The stock of a sheet painted by sheets/cloth.py: a row for each cloth, from its fixing to its free edge."""
    from sheets import cloth as c
    return craft.Stock(mat, {k: (b[1], b[3]) for k, b in c.cells(look).items()}, c.METRES, 'cloth')


@dataclass
class Shelf(craft.Stock):
    heaps: dict = field(default_factory=dict)       # {heap: (u0, v0, u1, v1)}, v from the sheet's top


def shelf(look, mat='goods'):
    """The stock of a sheet painted by sheets/goods.py."""
    from sheets import goods as g
    return Shelf(mat, g.rows(), g.METRES, 'clay', heaps=g.heaps(look))


# ------------------------------------------------------------------------------------------- cloth and matting
def _net(q, S, T):
    s, t = np.meshgrid(S, T); s, t = s[..., None], t[..., None]; q = _arr(q); return (1-t)*((1-s)*q[0]+s*q[1])+t*((1-s)*q[3]+s*q[2])


def _skins(m, stock, P, UV, col, thick, under, out=Z, shut=None):
    """The two faces of one sheet of cloth, `thick` apart. out: the way its upper face looks. shut: the row where they meet, against another sheet."""
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); up = (N @ _arr(out)).mean() >= 0; N = N if up else -N; col = np.broadcast_to(_arr(col), (*P.shape[:2], 3))
    H = np.full((len(P), 1, 1), thick/2); H[[] if shut is None else [shut]] = 0
    for s, k in ((1, 1.), (-1, under)): Q = P+N*s*H; flip = np.cross(Q[0, 1]-Q[0, 0], Q[1, 0]-Q[0, 0]) @ N[0, 0]*s < 0; m.grid(stock.mat, Q, UV, col*k, True, flip=bool(flip))


def cloth(outline, stock, row, sag=.25, hem='swag', drop=.34, swag=.13, tie=None, held=False, torn=0., thick=.015, col=1., seed=0):
    """A heavy cloth between four corners: back left, back right, front right, front left, seen from above.

    It is sewn of widths, bellies between its ties, and its sides are rolled. hem says how the front edge ends:
      'swag'    it dips from tie to tie, and a valance `drop` long falls from it, cut to the sheet's own edge
      'fringe'  a short fall whose threads were never tied off
      'roll'    turned in and sewn round a cord, all round
      'raw'     cut and left, `torn` metres uneven
    tie: a fibre stock; a cord then holds the front edge at each tie. held: the back and the front lie along rails and cannot dip.
    A stock of kind 'fibre' gives a woven mat instead (`mat`)."""
    if stock.kind == 'fibre': return mat(outline, stock, sag=sag, fringe=drop*.4 if hem in ('swag', 'fringe') else 0., seed=seed)
    if hem not in ('swag', 'fringe', 'roll', 'raw'): raise ValueError(f'no hem {hem!r}')
    m, q, g = Mesh(), _arr(outline), np.random.default_rng(seed); wide, deep = np.linalg.norm(q[1]-q[0]+q[2]-q[3])/2, np.linalg.norm(q[3]-q[0]+q[2]-q[1])/2
    k = max(2, round(wide/1.15)); n = max(1, round(deep/.62)); S, T = np.linspace(0, 1, 3*k+1), np.linspace(0, 1, 2*n+1 if n > 1 else 4); dip = swag*np.abs(np.sin(np.pi*S*k)) if hem in ('swag', 'fringe') and not held else 0*S
    P = _net(q, S, T); s, t = S[None], T[:, None]; belly = sag*4*t*(1-t)*(.20+.80*4*s*(1-s)) if held else sag*4*s*(1-s)*(.4+.6*t)*(1-.6*t)+.64*sag*np.sin(np.pi*t)
    P[..., 2] -= belly+dip[None]*t; P[..., 2] += .012*np.sin(7*S*k+3*T[:, None]*n)*np.sin(np.pi*t)
    if hem == 'raw' and torn: P[-1, 1:-1] += (q[0]+q[1]-q[2]-q[3])/2/deep*g.uniform(0, torn, 3*k-1)[:, None]
    u0 = g.random(); U = u0+S*wide/stock.metres; fold = np.abs((T*n+1) % 2-1) if n > 1 else T          # each width is turned over against the last, so the picture runs on
    V = stock.v(row, .03+.52*fold); UV = np.stack(np.broadcast_arrays(U[None], V[:, None]), -1); seam = np.where((np.arange(len(T)) % 2 == 0) & (T > 0) & (T < 1), .84, 1.) if n > 1 else np.ones(len(T))
    tone = ((1.04-.20*(dip[None]/max(swag, 1e-6))*t)*seam[:, None])[..., None]*np.ones(3)*col; _skins(m, stock, P, UV, tone, thick, .55, shut=-1 if hem in ('swag', 'fringe') and drop > 0 else None)
    a, b = stock.rows[row]; roll = craft.Stock(stock.mat, {'roll': (a+.06*(b-a), a+.20*(b-a))}, stock.metres, 'cloth'); lip = lambda line, r=.013: craft.rope(m, line, r, roll, 'roll', 4, .82*_arr(col), tail=True)
    lip(P[:, 0]); lip(P[:, -1]); lip(P[0]); edge = P[-1]
    out = q[3]+q[2]-q[0]-q[1]; out[2] = 0; out = out/max(np.linalg.norm(out), 1e-9)
    if hem == 'roll' or drop <= 0 and hem != 'raw': lip(edge)
    elif hem == 'raw': lip(edge, .007)
    else:
        fall = drop if hem == 'swag' else min(drop, .22); L = fall*(1+.10*np.sin(7*S*k/3+1)+g.uniform(-.03, .03, len(S))); sway = .05*np.sin(9*S*k/3)
        R = np.stack([edge, edge+out*(.02+.3*sway[:, None])-Z*(L*.45)[:, None], edge+out*(.012+sway[:, None])-Z*L[:, None]]); tt = np.array([.56, .77, 1.])
        _skins(m, stock, R, np.stack(np.broadcast_arrays(U[None], stock.v(row, tt)[:, None]), -1), (tone[-1][None]*np.array([.96, .95, .90])[:, None, None]), .012, .62, out, 0)
    if hem == 'fringe':          # the last threads, loose
        for i in range(len(S)-1):
            for f in (.2, .5, .8):
                p = R[-1, i]+(R[-1, i+1]-R[-1, i])*f; e = (R[-1, i+1]-R[-1, i])*.10; tip = p-Z*g.uniform(.05, .10)+out*g.uniform(-.02, .02); uv = [(U[i], float(stock.v(row, .60))), (U[i]+.01, float(stock.v(row, .66))), (U[i]+.02, float(stock.v(row, .60)))]; T3 = [p-e+Z*.02, tip, p+e+Z*.02]; w = 1 if np.cross(T3[1]-T3[0], T3[2]-T3[0]) @ out > 0 else -1; m.tris(stock.mat, T3[::w], uv[::w], .85*_arr(col)); m.tris(stock.mat, T3[::-w], uv[::-w], .55*_arr(col))
    if tie:          # a cord through the edge at each tie, over what it is tied to, the end left hanging
        for i in range(0, 3*k+1, 3): p = edge[i]; e = out*.024; craft.rope(m, [p-e+Z*.03, p+e+Z*.012, p+e*1.2-Z*.05, p+e*1.4-Z*g.uniform(.13, .19)], .009, tie, sides=3, col=.8)
    return m


def _spike(m, a, b, r, stock, g, col):
    """One loose reed: three sides to a point."""
    f, x, y = craft.frame(a, b); p = [a+(x*math.cos(t)+y*math.sin(t))*r for t in (0, math.tau/3, 2*math.tau/3)]; h, t = g.random(), g.uniform(.05, .9); uv = [(h, float(stock.v('reed', t))), (h, float(stock.v('reed', t+.04))), (h+.12, float(stock.v('reed', t)))]
    for i in range(3):
        q = [p[i], p[(i+1) % 3], b]
        if np.cross(q[1]-q[0], q[2]-q[0]) @ (q[0]+q[1]-2*a) < 0: q = [q[1], q[0], q[2]]
        m.tris(stock.mat, q, uv, col)


def mat(outline, stock, sag=0., fringe=.14, hem=True, thick=.034, col=.9, out=None, seed=0):
    """A woven mat: two skins, a rolled hem of twisted reed round it, and along its last edge the loose reed ends nobody trimmed.

    outline: four corners (top left, top right, bottom right, bottom left), or a grid of points, rows down it. out: which way
    its better face looks; a hanging takes -y, a floor or an awning up. fringe: how long the loose ends are, 0 for a trimmed mat."""
    P, g, m = _arr(outline), np.random.default_rng(seed), Mesh()
    if P.ndim == 2:
        w, d = np.linalg.norm(P[1]-P[0]), np.linalg.norm(P[3]-P[0]); S, T = np.linspace(0, 1, max(2, round(w/.42))+1), np.linspace(0, 1, max(2, round(d/.42))+1); P = _net(P, S, T); s, t = S[None], T[:, None]; soft = np.sin(np.pi*t)*np.sin(np.pi*s); P[..., 2] -= sag*(4*s*(1-s)*.55*(.3+.7*np.sin(np.pi*t))+.45*np.sin(np.pi*t))
        way = np.cross(P[-1, 0]-P[0, 0], P[0, -1]-P[0, 0]); way /= np.linalg.norm(way); P += way*(.02*np.sin(5*s+3*t+seed)*soft)[..., None]*(1 if abs(way[2]) < .9 or sag else .3)
    out = _arr(out if out is not None else ((0, 0, 1.) if abs(np.cross(P[-1, 0]-P[0, 0], P[0, -1]-P[0, 0])[2]) > 1e-3 else (0, -1., 0)))
    wide = stock.tall('mat'); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; folds = [k*wide for k in range(1, int(d[-1]/wide)+1) if d[-1]-k*wide > .02]          # where the picture turns back there is a row of points, or it smears
    at = np.array(sorted([*[q for q in d if all(abs(q-f) > .03 for f in folds) or q in (0, d[-1])], *folds])); P = np.stack([np.stack([np.interp(at, d, P[:, j, k]) for k in range(3)], -1) for j in range(P.shape[1])], 1); n, c = P.shape[0]-1, P.shape[1]-1
    w = np.concatenate([np.zeros((n+1, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); UV = np.stack([w/stock.metres+g.random(), stock.v('mat', .02+.96*np.abs((np.broadcast_to(at[:, None], w.shape)/wide+1) % 2-1))], -1)
    i, j = np.mgrid[:n+1, :c+1]; cloud = 1+.10*np.sin(i*1.7+j*2.3+seed)+.06*np.sin(j*4.1-i); _skins(m, stock, P, UV, col*cloud[..., None]*np.ones(3), thick, .70, out)
    if hem: craft.rope(m, [*P[:, 0], *P[-1, 1:], *P[-2::-1, -1], *P[0, -2::-1]], thick*.80, stock, 'rope', sides=4, col=.8, tail=False)
    if fringe:
        down = P[-1]-P[-2]; down /= np.linalg.norm(down, axis=1)[:, None]
        for _ in range(int(w[-1, -1]/.085)): t = g.uniform(0, c-.001); j = int(t); a = P[-1, j]+(P[-1, j+1]-P[-1, j])*(t-j); q = down[j]+[g.uniform(-.3, .3), g.uniform(-.3, .3), -.35 if abs(down[j][2]) > .2 else 0]; _spike(m, a-down[j]*.03, a+craft.unit(q)*fringe*g.uniform(.35, 1.3), .008, stock, g, g.uniform(.6, 1.))
    return m


# ------------------------------------------------------------------------------------------- goods, and what they are kept in
def _turn(m, stock, row, at, prof, n=10, wrap=None, col=1., squash=1., v=None, lump=0., g=None, u0=0., turn=math.pi/2):
    """A turned body: prof = (radius, height) from the foot; the row's own foot and top meet the body's. The seam is at the back."""
    p = _arr(prof); A = np.linspace(0, math.tau, n+1)+turn; w = np.ones((len(p), n+1))
    if lump: w = 1+lump*g.uniform(-1, 1, (len(p), n)); w = np.c_[w, w[:, :1]]
    P = np.stack([p[:, :1]*np.cos(A)*w, p[:, :1]*np.sin(A)*squash*w, np.broadcast_to(p[:, 1:], w.shape)], -1)+at; t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = t/t[-1] if v is None else _arr(v); wrap = wrap or max(1, round(math.tau*p[:, 0].max()/stock.metres*4))/4
    m.grid(stock.mat, P, np.stack(np.broadcast_arrays(u0+np.linspace(0, wrap, n+1)[None], stock.v(row, 1-t)[:, None]), -1), np.broadcast_to(_arr(col), (len(p),))[:, None]*np.ones(n+1), True)


def heap(goods, kind, r, h, n=9, col=1., squash=1., seed=0):
    """A mound of something, its picture laid over it from above; its rim is uneven, as a mound's is."""
    if kind not in goods.heaps: raise ValueError(f'no heap {kind!r} on this sheet: it has {", ".join(goods.heaps)}')
    m, q = Mesh(), np.random.default_rng(seed); a, b, c, d = goods.heaps[kind]; b, d = 1-d, 1-b; rings = 4 if r > .2 else 3; A = np.arange(n)*math.tau/n+q.uniform(-.12, .12, n); R = np.array([1., .82, .56, .27] if rings == 4 else [1., .74, .38])[:, None]*q.uniform(.96, 1.04, (rings, n)); H = np.array([0, .45, .80, .97] if rings == 4 else [0, .55, .92])[:, None]+q.uniform(-.045, .045, (rings, n)); X, Y = np.cos(A)*R, np.sin(A)*R
    P = np.stack([X*r, Y*r*squash, H*h], -1); k = min(.48, r/.62); U = np.stack([(a+c)/2+X*(c-a)*k, (b+d)/2+Y*(d-b)*k*squash], -1); P, U = np.concatenate([P, P[:, :1]], 1), np.concatenate([U, U[:, :1]], 1); m.grid(goods.mat, P, U, np.array([.62, .88, 1., 1.04])[:rings, None]*np.ones(n+1)*col)
    top, mid = np.array([0, 0, h]), np.array([(a+c)/2, (b+d)/2]); m.tris(goods.mat, [[P[-1, i], P[-1, i+1], top] for i in range(n)], [[U[-1, i], U[-1, i+1], mid] for i in range(n)], 1.06*col); return m


def basket(fill, fibre, goods, r=.27, h=.34, ears=True, full=1., seed=0):
    """A wicker basket with a rolled rim, heaped with one of the goods sheet's heaps."""
    m, big = Mesh(), r > .22; n = 14 if big else 11
    if big: _turn(m, fibre, 'cane', (0, 0, 0), [(r*.72, 0), (r*.92, h*.45), (r, h*.94), (r*1.08, h*.97), (r*1.10, h+.022), (r*1.02, h+.045), (r*.93, h+.02), (r*.88, h*.72)], n, 1., [.55, .85, .8, .95, 1.1, 1.2, .8, .4], u0=seed*.3, v=[.02, .4, .84, .88, .93, .98, .92, .6])
    else: _turn(m, fibre, 'cane', (0, 0, 0), [(r*.74, 0), (r, h-.012), (r*1.05, h), (r*1.0, h+.02), (r*.9, h), (r*.86, h*.7)], n, .5, [.55, .95, 1.1, 1.15, .8, .4], u0=seed*.3, v=[.02, .8, .86, .93, .88, .6])
    m.add(heap(goods, fill, r*.93, (.07+.08*full)*r/.27, n, seed=seed), (0, 0, h*(.66+.20*min(full, 1))))
    if ears and big:
        for s in (-1, 1): craft.rope(m, [(s*(r*1.04+.03*math.sin(a)), .10*math.cos(a), h-.015+.11*math.sin(a)) for a in np.linspace(0, math.pi, 7)], .013, fibre, 'rope', sides=4, col=.9)
    m.solid((0, 0, h/2), (r*1.8, r*1.8, h)); return m


def jar(goods, ware='ware0', h=.78, r=.25, belly=.55, handles=None, lid=None, seed=0):
    """A store jar of the place's own pottery, foot to lip, the ware's belt round its shoulder. lid: a wood stock."""
    m = Mesh(); f = r*.52; n = 16 if h > .6 else 13; handles = h > .72 if handles is None else handles
    q = [(f, 0), (f*1.05, h*.04), (r*.86, h*.26), (r*.97, h*(belly*.5+.13)), (r, h*belly), (r*.95, h*(belly+.10)), (r*.80, h*(belly+.22)), (r*.50, h*.90), (r*.46, h*.94), (r*.60, h*.985), (r*.61, h), (r*.50, h), (r*.40, h*.88)]; c = [.55, .7, .92, 1., 1.05, 1.05, 1., .9, .82, 1.05, 1.12, .8, .25]; v = [.01, .06, .30, .46, .60, .68, .80, .92, .95, .97, .99, .98, .95]
    keep = range(13) if h > .45 else (0, 2, 4, 6, 7, 8, 10, 11, 12); _turn(m, goods, ware, (0, 0, 0), [q[i] for i in keep], n, .25*max(2, round(r/.125)), [c[i] for i in keep], v=[v[i] for i in keep], u0=seed*.37)
    if handles:
        a, b = goods.rows[ware]; clay = craft.Stock(goods.mat, {'clay': (a+.02*(b-a), a+.12*(b-a))}, goods.metres)
        for s in (-1, 1): craft.rope(m, [(s*r*x, 0, h*z) for x, z in ((.44, .90), (.62, .943), (.80, .955), (.95, .93), (1.05, .875), (1.05, .81), (.95, .745), (.74, .70))], .020, clay, 'clay', sides=5, tail=False)
    if lid: craft.turned(m, (0, 0, h-.004), Z, [(0, r*.66), (.022, r*.68), (.034, r*.62), (.036, .035), (.060, .030), (.072, .042), (.084, .018)], lid, 'board1', sides=n, col=.95)
    else: A = np.arange(n)*math.tau/n; m.poly(goods.mat, [(r*.42*math.cos(a), r*.42*math.sin(a), h*.885) for a in A], [(.02*math.cos(a), float(goods.v(ware, .97))+.004*math.sin(a)) for a in A], .10)
    m.solid((0, 0, h/2), (r*1.7, r*1.7, h)); return m


def sack(fill, goods, h=.62, r=.24, col=1., seed=0):
    """An open sack with its mouth rolled down, showing what is in it. A tied one is held: see the top of the file."""
    m, q = Mesh(), np.random.default_rng(seed); _turn(m, goods, 'sack', (0, 0, 0), [(r*.88, 0), (r*1.08, h*.09), (r*1.13, h*.30), (r*1.04, h*.55), (r*.96, h*.74), (r*1.08, h*.77), (r*1.14, h*.82), (r*1.06, h*.88), (r*.90, h*.85), (r*.80, h*.70)], 14, .5, _arr([.5, .78, .92, .97, .72, .95, 1.1, 1.1, .8, .45])*col, v=[0, .08, .28, .55, .74, .80, .87, .94, .99, .9], lump=.045, g=q, squash=.88, u0=.25+seed*.02)
    m.add(heap(goods, fill, r*.92, .11, 12, squash=.88, seed=seed), (0, 0, h*.79)); m.solid((0, 0, h*.42), (r*1.9, r*1.6, h*.84)); return m


def _laid(goods, tie, seed, L=.70, r=.19):
    """A full sack lying down along x, flat where it bears, its neck tied and its two bottom corners standing out like ears."""
    m, q = Mesh(), np.random.default_rng(seed); X = _arr([-.50, -.47, -.36, -.14, .10, .27, .36, .40, .46, .50])*L; R = _arr([.35, .80, .97, 1.05, 1.02, .80, .42, .24, .38, .44])*r; n = 12; A = np.linspace(0, math.tau, n+1)-math.pi/2; lump = 1+.05*q.uniform(-1, 1, (len(X), n)); lump = np.c_[lump, lump[:, :1]]
    y, z = np.cos(A)*1.12, np.sin(A)*.86; z = np.where(z < -.62, -.62+(z+.62)*.15, z); axis = np.interp(X/L, [-.5, .2, .5], [.128, .128, .10]); P = np.stack([np.broadcast_to(X[:, None], lump.shape), y*R[:, None]*lump, np.maximum(axis[:, None]+z*R[:, None]*lump, 0)], -1); t = (X/L+.5); shade = np.clip(.62+P[..., 2]*1.9, .45, 1.08)*np.array([.8, .95, 1, 1, 1, .95, .75, .55, 1., 1.1])[:, None]
    m.grid(goods.mat, P, np.stack(np.broadcast_arrays(np.linspace(0, .5, n+1)[None]+.02*seed, goods.v('sack', 1-(.03+.94*t))[:, None]), -1), shade, True)
    for e, s in ((0, -1), (len(X)-1, 1)): c = P[e].mean(0)+[s*(.004 if s < 0 else -.03), 0, 0]; ring = P[e]; m.tris(goods.mat, [[ring[i], ring[i+1], c][::s] for i in range(n)], [[(.3+.02*i, float(goods.v('sack', .9 if s < 0 else .1))), (.32+.02*i, float(goods.v('sack', .9 if s < 0 else .1))), (.31+.02*i, float(goods.v('sack', .8 if s < 0 else .15)))][::s] for i in range(n)], .75 if s < 0 else .35)
    craft.turns(m, (.395*L, 0, float(np.interp(.395, [.2, .5], [.128, .10]))), (1, 0, 0), .24*r*2.1, .24*r*1.7, 2, .008, tie, col=.85); return m


def pile(goods, tie, rows=3, wide=3, seed=0):
    """Full sacks laid in courses, each row lying in the hollows of the one below. rows high, `wide` across the foot."""
    m, r = Mesh(), np.random.default_rng(seed); k = 0
    for i in range(min(rows, wide)):
        for j in range(wide-i): m.add(_laid(goods, tie, seed+k), (r.uniform(-.035, .035), (j-(wide-i-1)/2)*.40+r.uniform(-.012, .012), i*.225), r.uniform(-.09, .09)+(math.pi if r.random() < .45 else 0), (1, 1, r.uniform(.94, 1.05)), r.uniform(.86, 1.06)); k += 1
        m.solid((0, 0, i*.225+.13), (.72, .40*(wide-i)-.04, .24))
    return m


def crate(fill, wood, goods, w=.72, d=.52, h=.46, seed=0):
    """An open crate of split boards with a gap between, on corner battens, heaped with goods."""
    m, r = Mesh(), np.random.default_rng(seed); t = .022; k = max(2, round(h/.15)); hh = h/k; row = lambda: f'board{int(r.integers(4))}'; bar = lambda a, b, x, y, c, up=(0, 0, 1), ends=(True, True): craft.member(m, a, b, x, y, wood, row(), arris=.0035, col=c, seed=int(r.integers(999)), up=up, ends=ends)
    for y in (-1, 1):
        for i in range(k): z = (i+.5)*hh+r.uniform(-.004, .004); e = r.uniform(0, .008, 2); bar((-w/2-e[0], y*(d/2-t/2), z), (w/2+e[1], y*(d/2-t/2), z+r.uniform(-.004, .004)), t, hh-.020, r.uniform(.80, 1.10))
    for x in (-1, 1):
        for i in range(k): z = (i+.5)*hh; bar((x*(w/2-t/2-.004), -d/2+t, z), (x*(w/2-t/2-.004), d/2-t, z), t, hh-.022, r.uniform(.78, 1.05), ends=(False, False))
        for y in (-1, 1): bar((x*(w/2-.045), y*(d/2+.010), 0), (x*(w/2-.045), y*(d/2+.010), h+.012), .062, .022, .80, up=(0, 1, 0))
    u = .5; m.quad(wood.mat, *[(x*(w/2-t), y*(d/2-t), h*.5) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(u, float(wood.v('board2', .1))), (u+w/2, float(wood.v('board2', .1))), (u+w/2, float(wood.v('board2', .9))), (u, float(wood.v('board2', .9)))], .18)          # the dark behind the gaps
    m.add(heap(goods, fill, w*.485, .17, 12, squash=(d-2*t)/(w*.95), seed=seed), (0, 0, h*.74)); m.solid((0, 0, h/2), (w, d+.02, h)); return m


def barrel(fill, wood, goods, hoop, row='strap', h=.86, r=.29, seed=0):
    """An open barrel, each stave a plank of its own, hooped, and filled near its rim. hoop, row: metal and its 'strap', or fibre and its 'bark' for split withies."""
    m = Mesh(); P = _arr([(r*.82, 0), (r*.95, h*.22), (r, h*.5), (r*.95, h*.78), (r*.82, h)]); n = 14; t = np.random.default_rng(seed+5); rim = P[-1]
    for i in range(n):
        A = np.array([i+.012, i+.988])*math.tau/n; k = t.uniform(.84, 1.10); G = np.stack([P[:, :1]*np.cos(A), P[:, :1]*np.sin(A), np.broadcast_to(P[:, 1:], (5, 2))], -1); N = G*[1, 1, 0]; N /= np.linalg.norm(N, axis=-1, keepdims=True); u, b = t.uniform(0, 1), f'board{int(t.integers(4))}'; v0 = t.uniform(.05, .35); uv = np.stack(np.broadcast_arrays((u+P[:, 1]/wood.metres)[:, None], wood.v(b, _arr([v0, v0+.55]))[None]), -1)
        m.grid(wood.mat, G, uv, np.array([.55, .88, 1., .98, .92])[:, None]*np.ones(2)*k, True)
        I = [(q*math.cos(a), q*math.sin(a), z) for q, z, a in ((rim[0], h, A[0]), (rim[0], h, A[1]), (rim[0]-.030, h-.002, A[1]), (rim[0]-.030, h-.002, A[0]))]; e = [float(wood.v('end', q)) for q in (.3, .42)]; m.quad(wood.mat, *I, [(u, e[0]), (u+.06, e[0]), (u+.06, e[1]), (u, e[1])], 1.05*k)
        B = [(q*math.cos(a), q*math.sin(a), z) for q, z, a in ((rim[0]-.030, h-.002, A[0]), (rim[0]-.030, h-.002, A[1]), (rim[0]-.045, h-.15, A[1]), (rim[0]-.045, h-.15, A[0]))]; m.quad(wood.mat, *B, [(u, uv[0, 0, 1]), (u, uv[0, 1, 1]), (u+.075, uv[0, 1, 1]), (u+.075, uv[0, 0, 1])], [.8*k, .8*k, .35, .35])
    for z in (.10, .27, .73, .90): q = np.interp(z*h, P[:, 1], P[:, 0]); s = (np.interp(z*h+.02, P[:, 1], P[:, 0])-np.interp(z*h-.02, P[:, 1], P[:, 0]))/.04; _turn(m, hoop, row, (0, 0, z*h), [(q-.02*s-.003, -.024), (q-.02*s+.007, -.020), (q+.02*s+.007, .020), (q+.02*s-.003, .024)], n, None, [.7, 1., 1., .8], v=[0, .1, .9, 1.], turn=0.)
    m.add(heap(goods, fill, rim[0]-.035, .13, 12, seed=seed), (0, 0, h-.10)); m.solid((0, 0, h/2), (r*1.7, r*1.7, h)); return m


# ------------------------------------------------------------------------------------------- lamps
def _pane(m, glass, prof, n, turn=0., row='pane', at=(0, 0, 0), stretch=(.24, .5)):
    """Glazing between the bars: n flat panes a round, each its own cut of the glass sheet. prof: (radius to the corner, height)."""
    A = np.linspace(0, math.tau, n+1)+turn; z = _arr([q[1] for q in prof])
    for i in range(n):
        P = np.stack([np.stack([_arr(at)+[q*math.cos(a), q*math.sin(a), h] for a in A[i:i+2]]) for q, h in prof]); t = (z-z[0])/(z[-1]-z[0]); u = .02+(i % 4)*.25
        m.grid(glass.mat, P, np.stack(np.broadcast_arrays(_arr([u, u+stretch[0]])[None], glass.v(row, 1-(.02+stretch[1]*t))[:, None]), -1), 1., False)


def _cage(m, metal, glass, s):
    """Gideon's: an iron cage of six bars round leaning glass, a wide eaved hood with a chimney, an oil cup under it. Top of its eye at 0."""
    T = lambda z, prof, row='plate', n=12: craft.turned(m, (0, 0, z*s), Z, [(a*s, b*s) for a, b in prof], metal, row, n, cap=False); n = 6; b = lambda i: math.tau*i/n; lo, hi = (.128, -.560), (.156, -.262)
    ironwork.ring(m, (0, 0, 0), (0, 1, 0), .040*s, .008*s, metal, sides=10); T(-.115, [(0, .046), (.036, .044), (.044, .020), (.050, .0)]); T(-.262, [(-.012, .165), (-.008, .205), (.004, .222), (.016, .218), (.030, .200), (.055, .150), (.090, .098), (.118, .068), (.150, .054)], n=n*2)
    T(-.262, [(-.013, .02), (-.012, .205)], n=n*2); T(-.594, [(-.001, .12), (0, .145), (.006, .160), (.024, .160), (.032, .140), (.034, .02)], n=n*2); T(-.700, [(0, .0), (.006, .022), (.024, .026), (.036, .048), (.048, .046), (.058, .070), (.080, .072), (.106, .135)])
    for i in range(n): c, q = math.cos(b(i)), math.sin(b(i)); craft.member(m, (lo[0]*s*c, lo[0]*s*q, (lo[1]-.01)*s), (hi[0]*s*c, hi[0]*s*q, (hi[1]+.005)*s), .015*s, .015*s, metal, 'bar', arris=.002, up=(c, q, 0), ends=(False, False))
    for z, r in ((-.462, .133), (-.36, .1425)): T(z, [(-.006, r+.001), (-.005, r+.010), (.005, r+.010), (.006, r+.001)], 'bar', n)
    _pane(m, glass, [(q*s*.985, z*s) for q, z in (lo, hi)], n); return -.42*s, .72*s


def _box(m, metal, glass, s):
    """Thorn's: a square glazed box with a corner post at each edge, a stepped foot and a swept hood."""
    T = lambda z, prof, n=4: craft.turned(m, (0, 0, z*s), Z, [(a*s, b*s*1.414) for a, b in prof], metal, 'plate', n, cap=False)          # turned with four sides
    ironwork.ring(m, (0, 0, 0), (0, 1, 0), .038*s, .008*s, metal, sides=10); keep, m = m, Mesh()
    T(-.27, [(0, .118), (.004, .142), (.022, .146), (.034, .130), (.066, .080), (.104, .050), (.150, .030), (.185, .018), (.190, 0)]); T(-.27, [(-.001, .01), (0, .135)]); T(-.628, [(0, .0), (.002, .098), (.016, .102), (.018, .128), (.032, .146), (.046, .146), (.050, .118), (.051, .01)])
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):          # the same turn the four sided rings have: their corners lie on the axes
        a = math.atan2(y, x)-math.pi/4; p = .160*s; craft.member(m, (p*math.cos(a), p*math.sin(a), -.58*s), (p*math.cos(a), p*math.sin(a), -.262*s), .024*s, .024*s, metal, 'bar', arris=.003, up=(math.cos(a+math.pi/4), math.sin(a+math.pi/4), 0), ends=(False, False))
    _pane(m, glass, [(.158*s, -.58*s), (.158*s, -.265*s)], 4); keep.add(m, yaw=math.pi/4); return -.44*s, .64*s


def _gourd(m, fibre, wood, glass, s):
    """Ysan's and Thorn's: thin horn or oiled paper on bent canes, between two turned caps, bound with cord."""
    prof = [(.055, -.60), (.125, -.52), (.165, -.42), (.160, -.32), (.105, -.215), (.055, -.165)]; n = 8; _pane(m, glass, [(q*s, z*s) for q, z in prof], n, stretch=(.24, .9))
    for i in range(n): a = math.tau*i/n; craft.rope(m, [((q+.004)*s*math.cos(a), (q+.004)*s*math.sin(a), z*s) for q, z in prof], .0065*s, fibre, 'bark', sides=3, tail=False)
    for z, q in ((-.52, .125), (-.32, .160)): craft.rope(m, [((q+.009)*s*math.cos(a), (q+.009)*s*math.sin(a), z*s) for a in np.linspace(0, math.tau, n+1)], .007*s, fibre, 'bark', sides=3, tail=False)
    craft.turned(m, (0, 0, -.175*s), Z, [(0, .068*s), (.012*s, .078*s), (.030*s, .074*s), (.044*s, .040*s), (.075*s, .026*s)], wood, 'board1', 10); craft.turned(m, (0, 0, -.655*s), Z, [(0, .020*s), (.014*s, .042*s), (.036*s, .062*s), (.060*s, .072*s), (.068*s, .062*s)], wood, 'board1', 10)
    craft.rope(m, [(.034*s*math.sin(a), 0, (-.062-.045*math.cos(a))*s) for a in np.linspace(0, math.tau, 9)], .008*s, fibre, 'rope', sides=4, tail=False); return -.44*s, .67*s


def _bowl(m, metal, s):
    """Tsonac's: a cast oil bowl on three cords of wire, its wick bare."""
    ironwork.ring(m, (0, 0, 0), (0, 1, 0), .036*s, .007*s, metal, sides=10); r = .21*s; craft.turned(m, (0, 0, -.62*s), Z, [(-.045*s, .0), (-.036*s, .022*s), (-.020*s, .030*s), (-.012*s, .055*s), (.0, .078*s), (.055*s, r*.88), (.115*s, r*.985), (.128*s, r*1.05), (.140*s, r*1.05), (.142*s, r*.95), (.105*s, r*.80), (.088*s, .0)], metal, 'plate', 14, cap=False)
    craft.turned(m, (0, 0, -.115*s), Z, [(-.03*s, .012*s), (-.02*s, .030*s), (.010*s, .026*s), (.036*s, .008*s)], metal, 'worn', 8)
    for i in range(3): a = math.tau*i/3+.5; c = _arr((math.cos(a), math.sin(a), 0)); craft.rope(m, [c*r*.98-Z*.485*s, c*.022*s-Z*.125*s], .0055*s, metal, 'bar', sides=4, tail=False); craft.pin(m, c*r*.97-Z*.485*s, c*r*1.07-Z*.485*s, .009*s, metal, 'worn', 6, (False, True))
    craft.turned(m, (0, 0, -.534*s), Z, [(0, .030*s), (.012*s, .026*s), (.028*s, .010*s)], metal, 'worn', 7); return -.505*s, .66*s


BODIES = ('cage', 'box', 'gourd', 'bowl')


def lantern(body='cage', hang='rope', metal=None, glass=None, fibre=None, wood=None, s=1., drop=.6, reach=.42, high=2.7, arms=1, beam=.12):
    """A caged lamp and what it hangs from: (Mesh, fires). `burn` turns the fires into rows of the export.

    body: 'cage' and 'box' take metal and glass, 'gourd' fibre, wood and glass, 'bowl' metal alone (an open wick).
    hang: 'rope'     from a beam whose underside is z = 0: `drop` of rope, turned round the `beam` thick, its end tucked in
          'bracket'  from a wall at y = 0, `reach` out: forged and plated, or of wood with a knee where no metal is given to it
          'post'     on a post `high`, its foot let into the ground, a lamp at one end of its arm or, arms=2, at both"""
    if body not in BODIES or hang not in ('rope', 'bracket', 'post'): raise ValueError(f'no lantern {body!r} on a {hang!r}')
    one = Mesh(); z, tall = dict(cage=lambda: _cage(one, metal, glass, s), box=lambda: _box(one, metal, glass, s), gourd=lambda: _gourd(one, fibre, wood, glass, s), bowl=lambda: _bowl(one, metal, s))[body](); m = Mesh(); line = fibre or None; eye = .085*s          # the eye stands from 0 down to here
    def loop(p, length, w):          # a rope from the eye up to a bar at p, turned round it
        if line is None: craft.chain(m, [p, p-Z*(length+.03)], metal, 'bar', .055*s, .006*s); return
        craft.rope(m, [p+Z*.01, p-Z*(length+.012), p-Z*(length+eye*.62)+[.016*s, 0, 0], p-Z*(length+eye*.62)-[.016*s, 0, 0], p-Z*(length-.05)], .010, line, sides=4, tail=False); craft.turns(m, p-Z*max(length-.05, .02), Z, .026, .026, 3, .008, line)
        if w: craft.turns(m, p+Z*w/2, (1, 0, 0), w, w, 3, .011, line)
    if hang == 'rope': spots = [_arr((0, 0, -drop))]; loop(_arr((0, 0, 0.)), drop, beam)
    elif hang == 'bracket':
        if metal is not None:
            c = [(0, 0, 0), (0, -.10, .10), (0, -reach*.45, .165), (0, -reach*.8, .160), (0, -reach, .115), (0, -reach, .070)]; craft.bent(m, craft.smooth_path([_arr(q) for q in c], .2), .026, .030, metal, 'bar', up=(1, 0, 0), arris=.004, taper=.7); craft.bent(m, [(0, 0, -.22), (0, -.09, -.15), (0, -reach*.34, -.02), (0, -reach*.36, .145)], .020, .022, metal, 'bar', up=(1, 0, 0), arris=.003)
            P = [(0, -.32), (.055, -.255), (.055, .055), (0, .12), (-.055, .055), (-.055, -.255)]; e = [float(metal.v('plate', q)) for q in (.1, .9)]; m.poly(metal.mat, [(x, -.012, y) for x, y in P], [(.2+x/metal.metres, e[0]+(e[1]-e[0])*(y+.32)/.44) for x, y in P], .9)
            for (a, b), (c_, d) in zip(P, P[1:]+P[:1]): m.quad(metal.mat, (a, 0, b), (c_, 0, d), (c_, -.012, d), (a, -.012, b), [(0, e[0]), (.1, e[0]), (.1, e[0]+.01), (0, e[0]+.01)], .8)
            for y in (-.24, .06): craft.pin(m, (0, .0, y), (0, -.012, y), .011, metal, 'worn', 6, (False, True))
            spots = [_arr((0, -reach, .072))]; craft.turned(m, (0, -reach, .060), Z, [(-.004, .010), (.004, .018), (.016, .018), (.024, .008)], metal, 'worn', 7)
        else:
            craft.member(m, (0, .0, .10), (0, -reach-.10, .13), .065, .075, wood, 'beam0', arris=.006, ends=(False, True)); craft.member(m, (0, 0, -.30), (0, -reach*.62, .085), .050, .055, wood, 'beam1', arris=.005, ends=(False, False)); craft.member(m, (0, -.022, -.40), (0, -.022, .24), .09, .044, wood, 'board1', arris=.006, up=(0, 1, 0)); craft.turns(m, (0, -reach*.60, .098), (0, 1, 0), .068, .10, 3, .010, fibre)
            spots = [_arr((0, -reach, .02))]; craft.rope(m, [(.0, -reach, .16), (.012, -reach, .05), (.012, -reach, -.030), (-.012, -reach, -.030), (-.012, -reach, .05), (0, -reach, .16)], .009, fibre, sides=4, tail=False); craft.turns(m, (0, -reach, .125), (0, 1, 0), .066, .076, 3, .010, fibre)
    else:
        craft.member(m, (0, 0, -.35), (0, 0, high), .155, .155, wood, 'beam0', arris=.012, taper=.88); a = reach+.10; craft.member(m, (-a if arms == 2 else -.16, 0, high-.17), (a, 0, high-.17), .10, .11, wood, 'beam1', arris=.008); craft.turned(m, (0, 0, high-.002), Z, [(0, .105), (.022, .112), (.060, .060), (.074, .018)], wood, 'beam1', 8)
        for q in (-1, 1) if arms == 2 else (1,): craft.member(m, (q*.06, 0, high-.58), (q*reach*.72, 0, high-.205), .058, .066, wood, 'beam1', arris=.005, ends=(False, False)); craft.pin(m, (q*reach*.6, -.055, high-.245), (q*reach*.6, .055, high-.245), .012, wood, 'end')
        if fibre is not None: craft.turns(m, (0, 0, high-.17), (0, 0, 1), .17, .17, 4, .013, fibre)
        spots = [_arr((q*reach, 0, high-.225-.10)) for q in ((-1, 1) if arms == 2 else (1,))]
        for p in spots:
            loop(p+Z*.10, .10, 0)
            if fibre is not None: craft.turns(m, p+Z*.155, (1, 0, 0), .10, .11, 2, .010, fibre)
        m.solid((0, 0, high/2), (.2, .2, high))
    for p in spots: m.add(one, p)
    return m, [dict(kind='candle' if body == 'bowl' else 'lantern', at=(p+Z*z).round(3).tolist(), light=True) for p in spots]


def burn(fires, id, at=(0, 0, 0), yaw=0., scale=1., unit=1., fixture='built in', **more):
    """The fires of a placed lamp as rows for kits/core/lite/fire.py: in metres for a room, unit=70 for draft/fires.json."""
    c, s = math.cos(yaw), math.sin(yaw); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); return [dict(f, id=id if len(fires) == 1 else f'{id}-{i+1}', at=((R @ _arr(f['at'])*scale)*unit+_arr(at)).round(3).tolist(), fixture=fixture, **more) for i, f in enumerate(fires)]

"""What people live with, built into a room: reed mats with worn ends, folded cloth, cushions, kettles over a fire, baskets, a plasterer's board, litter on a floor.

    s.fit.add(living.floor_mat(1.9, 1.0, 3), (x, y, z), turn)          # a room's `fit` is a model of its own beside its shell

Each returns a Mesh on z = 0. Nothing here can be carried off: what can is in takes.py. Tried: the held rugs and blankets; they are flat pictures, and northern."""
import math

import numpy as np

import takes
from stock import CLOTH_, COIL, DYES, FIBRE, METAL, RED, SHELF, SLIP, TROD, WOOD
from lite import cover, craft, wares, works
from lite.mesh import Mesh

WORN = np.array([.62, .58, .54])          # cloth that has been washed in the river for years
RINGS = np.linspace(0, math.tau, 17)


def turned(m, mat, prof, col=1., n=16, at=(0, 0, 0), wrap=None, tile=.8, lump=0., seed=0):
    """A thing off the wheel: (radius, height) from foot to lip and down inside; round to the eye at arm's length."""
    p = np.asarray(prof, float); g = np.random.default_rng(seed); q = 1+lump*np.sin(np.linspace(0, math.tau, n+1)[None]*g.integers(2, 4)+g.uniform(0, 6)+p[:, 1:]*9); A = np.linspace(0, math.tau, n+1); P = np.stack([p[:, :1]*np.cos(A)*q, p[:, :1]*np.sin(A)*q, np.broadcast_to(p[:, 1:], (len(p), n+1))], -1)+np.asarray(at, float)
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]/tile; w = wrap or max(1, round(math.tau*p[:, 0].max()/tile)); c = np.asarray(col, float); c = c if c.ndim == 1 and len(c) == len(p) and len(p) != 3 else np.ones(len(p))[:, None]*c if c.ndim else np.full(len(p), float(c))
    c = np.repeat((c if c.ndim == 2 else np.repeat(c[:, None], 3, 1))[:, None], n+1, 1); m.grid(mat, P, np.stack(np.broadcast_arrays((A/math.tau*w)[None], t[:, None]), -1), c, True)


def loft(prof, k=3):
    """The corners of a profile rounded, k points to a side."""
    p = np.asarray(prof, float); t = np.arange(len(p)); T = np.linspace(0, len(p)-1, (len(p)-1)*k+1); from_ = np.gradient(p, axis=0)*.9; i = np.minimum(T.astype(int), len(p)-2); u = (T-i)[:, None]; del t
    return (2*u**3-3*u**2+1)*p[i]+(u**3-2*u**2+u)*from_[i]+(-2*u**3+3*u**2)*p[i+1]+(u**3-u**2)*from_[i+1]


def floor_mat(l=1.9, w=1.0, seed=0, col=.95):
    """A reed mat that has lain and been walked on: it rises and dips, its corners curl, its two ends are loose warp."""
    m = Mesh(); g = np.random.default_rng(seed); q = g.uniform(0, 6, 6); at = lambda s, t: (w*s*(1+.02*math.sin(t*7+q[0])), l*t+.02*math.sin(s*6+q[1]), .018+.010*math.sin(t*9+q[2])*math.cos(s*5+q[3])+.045*(2*abs(s))**6*(2*abs(t))**8); mat = FIBRE.mat; band = min(.17, l*.12)/l
    tone = lambda s, t: col*(.94+.12*math.exp(-(s/.22)**2)-.20*max(0., math.sin(s*7+q[4])*math.sin(t*l*4.1+q[5]))**2-.10*(2*abs(t))**6)          # paler where it is walked on, dark where something was spilt
    def piece(S, T, uv, flip): P = np.array([[at(s, t) for s in S] for t in T]); m.grid(mat, P, np.array([[uv(s, t) for s in S] for t in T]), np.array([[tone(s, t) for s in S] for t in T]), True, flip=flip)
    k = max(2, round(w/.34)); E = np.linspace(-.5, .5, k+1); T = np.linspace(.5-band, -.5+band, max(4, round(l/.24))+1); u0 = g.random()
    for i, (s0, s1) in enumerate(zip(E, E[1:])): piece(np.linspace(s0, s1, 3), T, lambda s, t: (u0+.37*i+l*t/FIBRE.metres, float(FIBRE.v('cane', .02+.96*(s-s0)/(s1-s0)))), False)
    for sg in (1, -1): piece(np.linspace(-.5, .5, 2*k+1), [sg*.5, sg*(.5-band)][::sg], lambda s, t: (u0+w*s/FIBRE.metres, float(FIBRE.v('mat', .30+.40*(.5-abs(t))/band))), False)
    hem = [np.array(at(s, .5)) for s in np.linspace(-.5, .5, 6)]; e = np.array(hem); [craft.rope(m, [np.array(at(sd, t))+[0, 0, .002] for t in np.linspace(-.5, .5, 7)], .010, FIBRE, 'rope', sides=4, tail=False, col=.7) for sd in (-.5, .5)]
    for _ in range(int(w/.040)): t = g.uniform(0, len(e)-1.001); j = int(t); a = e[j]+(e[j+1]-e[j])*(t-j); cover._spike(m, a-[0, .03, 0], a+craft.unit([g.uniform(-.3, .3), 1, g.uniform(-.1, .05)])*.11*g.uniform(.4, 1.3), .008, FIBRE, g, g.uniform(.6, 1.))
    return m


def _v(row, t): a, b = DYES.rows[row]; return 1-a-(b-a)*np.asarray(t, float)


def cushion(l=.46, w=.32, h=.15, row='brown', seed=0, col=1.):
    """A stuffed cushion: full in the middle, dented where a head lay, puckered along its seam, an ear at each corner."""
    m = Mesh(); g = np.random.default_rng(seed); n, k = 21, 9; A = np.linspace(0, math.tau, n); q = lambda t: np.sign(t)*np.abs(t)**.52; ear = 1+.10*np.abs(np.sin(2*A))**6
    for sg in (1, -1):
        R = np.sin(np.linspace(0, math.pi/2, k))[:, None]; X, Y = l/2*q(np.cos(A))*ear*R, w/2*q(np.sin(A))*ear*R; z = h*(.62 if sg > 0 else .38)*(1-R**2.6)**.75*(1+.10*np.sin(X*19+g.uniform(0, 6))*np.cos(Y*23))+.006*np.sin(A*13+sg)*R**8; z = z-sg*(sg > 0)*.045*np.exp(-((X-.04)**2+Y**2)/.012); P = np.stack((X, Y, h*.40+sg*z), -1); UV = np.stack((X/l*.55+.4, _v(row, .30+.35*(Y/w+.5))), -1); s = (.62+.5*(P[..., 2]/h))*col
        s = s[..., None]*WORN; m.grid(CLOTH_, P if sg > 0 else P[:, ::-1], UV if sg > 0 else UV[:, ::-1], s if sg > 0 else s[:, ::-1], True)
    return m


def folded(rows=('red', 'brown', 'yellow'), l=.46, w=.34, seed=0):
    """A stack of folded cloth: each folded twice, so its front is a soft roll with two edges showing under it, none lying quite true on the one beneath."""
    m = Mesh(); g = np.random.default_rng(seed); z = 0.
    for i, row in enumerate(rows):
        h = g.uniform(.045, .062); dx, dy, a = g.uniform(-.02, .02), g.uniform(-.02, .015), g.uniform(-.10, .10); L, W = l*g.uniform(.90, 1.02), w*g.uniform(.9, 1.); C = [(W/2, h*.05), (W/2-.01, 0), (0, 0), (-W/2+.02, 0), (-W/2-.006, h*.22), (-W/2-.004, h*.36), (-W/2+.022, h*.40), (-W/2+.022, h*.44), (-W/2-.008, h*.54), (-W/2-.012, h*.78), (-W/2+.012, h*.98), (0, h*1.03), (W/2-.02, h*.97), (W/2, h*.8), (W/2, h*.05)]; X = np.linspace(-L/2, L/2, 7); s = np.array([.45, .4, .4, .5, .8, .6, .28, .28, .8, 1., 1.08, 1.05, .95, .7, .5])
        P = np.array([[(x, y+.006*math.sin(x*21+i), z+t*(1+.10*math.sin(x*9+i*2+y*7))) for x in X] for y, t in C]); co, si = math.cos(a), math.sin(a); P = np.stack((P[..., 0]*co-P[..., 1]*si+dx, P[..., 0]*si+P[..., 1]*co+dy, P[..., 2]), -1); run = np.r_[0, np.cumsum([math.dist(p, q) for p, q in zip(C, C[1:])])]; UV = np.stack(np.broadcast_arrays((X/2+.3*i)[None], _v(row, .06+.80*run/run[-1])[:, None]), -1); m.grid(CLOTH_, P[:, ::-1], UV[:, ::-1], np.repeat(s[:, None], 7, 1)[..., None]*WORN, True)
        for e in (0, -1): c = P[:, e].mean(0); ring = P[:, e]; m.tris(CLOTH_, [[ring[j], ring[j+1], c][::1 if e else -1] for j in range(len(ring)-1)], [[(.1+.03*j, float(_v(row, .3))), (.13+.03*j, float(_v(row, .3))), (.12+.03*j, float(_v(row, .42)))][::1 if e else -1] for j in range(len(ring)-1)], .62)
        z += h*.97
    return m


def throw(w=.62, on=.5, down=.32, row='red', seed=0, fold=.028):
    """A blanket thrown over the edge of a bench or a bed: it lies back `on` metres from the edge (y = 0) and falls `down` in front, in folds, its fringe loose."""
    m = Mesh(); g = np.random.default_rng(seed); n = 15; X = np.linspace(-w/2, w/2, n); q = g.uniform(0, 6, 3); path = [(on, .012), (on*.6, .024), (on*.25, .026), (.03, .026), (-.012, .016), (-.028, -.03), (-.036, -down*.5), (-.044, -down)]; run = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(path, path[1:])])]; amp = [.2, .5, .6, .4, .5, .8, 1.2, 1.5]
    P = np.array([[(x*(1+.05*(j > 4)*math.sin(q[2])), y-fold*k*(.5+.5*math.sin(x*22+q[0]))*(j > 3), z+(fold*.5*k*math.sin(x*17+q[1]+y*4) if j < 4 else (.03*math.sin(x*5+q[2]) if j == 7 else 0))) for x in X] for j, ((y, z), k) in enumerate(zip(path, amp))]); P[:4, :, 2] = np.maximum(P[:4, :, 2], .008)
    UV = np.stack(np.broadcast_arrays((X*.8+.4)[None], _v(row, .04+.94*run/run[-1])[:, None]), -1); s = .80+.35*np.sin(X*22+q[0]+math.pi)[None]*(np.arange(8) > 3)[:, None]+np.zeros((8, n)); m.grid(CLOTH_, P[:, ::-1], UV[:, ::-1], s[:, ::-1, None]*WORN, True); return m


def kettle(r=.19, black=(.14, .16, .175)):
    """A round-bellied cooking pot of sooted clay with a rope-thick rim and a bail to hang it by; its middle top (the bail's crown) is at 0."""
    m = Mesh(); h = r*1.35; turned(m, COIL, loft([(.001, -2.35*r), (r*.55, -2.30*r), (r*.95, -1.75*r), (r*1.0, -1.42*r), (r*.86, -1.10*r), (r*.80, -1.02*r), (r*.94, -.96*r), (r*.92, -.92*r), (r*.76, -.96*r), (r*.76, -1.2*r)], 2), np.array(black), 18); craft.rope(m, [(r*.92*math.cos(t), 0, -.98*r+r*.98*math.sin(t)) for t in np.linspace(0, math.pi, 13)], .009, METAL, 'bar', sides=6, col=.6, tail=False); del h
    A = np.arange(16)*math.tau/16; m.poly(TROD, [(r*.75*math.cos(t), r*.75*math.sin(t), -1.13*r) for t in A], None, (.7, .5, .3)); return m


def embers(r=.28, seed=0, n=26):
    """What is left of a fire, and still hot: lumps of charred wood with the glow between and under them, grey ash at the edge."""
    m = Mesh(); g = np.random.default_rng(seed); A = np.linspace(0, math.tau, 15)[:-1]; m.poly('RcSilk', [(r*.86*math.cos(t)*g.uniform(.85, 1.1), r*.86*math.sin(t)*g.uniform(.85, 1.1), .012) for t in A], [(.38+.10*math.cos(t), .5+.3*math.sin(t)) for t in A], (.95, .30, .12)); turned(m, SLIP, [(r*1.25, -.01), (r*1.05, .014), (r*.86, .010)], (.40, .37, .35), 16, lump=.05, seed=seed)
    for i in range(n): q, t = r*math.sqrt(g.random())*.98, g.uniform(0, math.tau); e = g.uniform(.020, .048); turned(m, TROD, [(e*.8, -.004), (e, e*.35), (e*.75, e*.85), (.001, e*1.05)], (.16, .13, .12) if i % 4 else (.52, .47, .44), 7, (q*math.cos(t), q*math.sin(t), .008), lump=.22, seed=int(g.integers(999)))
    return m


def spit(high=1.0, reach=.95, r=.17, seed=0):
    """A forked post and a bent pole over a fire with a kettle on it. The post stands at 0; the kettle hangs `reach` out along x."""
    m = Mesh(); craft.bent(m, [(0, 0, -.1), (.02, .015, high*.5), (0, 0, high+.02)], .055, .055, WOOD, 'beam0', col=.7, seed=seed); works.pole(m, (0, 0, high-.10), (-.10, .02, high+.10), .024, WOOD, seed=seed+1, col=.7); works.pole(m, (0, 0, high-.10), (.09, -.03, high+.12), .022, WOOD, seed=seed+2, col=.7)
    craft.bent(m, [(-.55, .05, high-.22), (-.1, .01, high+.02), (reach*.5, 0, high+.13), (reach+.12, -.01, high+.10)], .045, .045, WOOD, 'beam1', col=.62, seed=seed+3); craft.rope(m, [(reach, 0, high+.13), (reach, 0, high-.05)], .012, FIBRE, sides=5, tail=False); craft.bind(m, (reach, 0, high+.105), (1, 0, 0), .034, 3, FIBRE, .010); m.add(kettle(r), (reach, 0, high-.03)); m.add(basket_stone(), (-.5, .05, 0)); return m


def basket_stone():
    m = Mesh(); turned(m, SLIP, loft([(.16, -.02), (.17, .05), (.12, .11), (.001, .13)], 2), (.52, .47, .42), 10, lump=.09, seed=3); return m


def basket(r=.24, h=.30, lid=False, seed=0, fill=None):
    """A woven basket, bellied, with bands in its weave, a plaited rim and two ears. lid: a woven lid with a knob. fill: a heap of the goods sheet, or 'roots' of this kit's."""
    m = Mesh(); k = r*(1.16 if lid else 1.05); prof = loft([(r*.74, 0), (r*.96, h*.22), (k, h*.52), (r*1.0, h*.86), (r*.94, h)], 2); A = np.linspace(0, math.tau, 19)
    def woven(p, col=.95):          # four mats sewn edge to edge round it, a rib of cane over each seam
        for q in range(4):
            T = np.linspace(q, q+1, 6)*math.pi/2; o = (math.cos((q+.5)*math.pi/2), math.sin((q+.5)*math.pi/2), .3); cover.mat_over(m, [[(x*math.cos(t), x*math.sin(t), z) for t in T] for x, z in p[::-1]], FIBRE, fringe=0, hem=False, thick=.012, col=col, out=o, seed=seed+q); craft.rope(m, [(x*1.012*math.cos(T[0]), x*1.012*math.sin(T[0]), z) for x, z in p], .008, FIBRE, 'cane', sides=5, col=.8, tail=False)
    woven(prof)
    for z, rr, q in ((.012, r*.76, .013), (h*.50, k*1.012, .009), (h, r*.95, .017)): craft.rope(m, [(rr*math.cos(t), rr*math.sin(t), z) for t in A], q, FIBRE, 'braid' if q > .015 else 'rope', sides=5, col=.95, tail=False)
    if lid:
        woven(loft([(r*1.02, h+.008), (r*.98, h+.035), (r*.62, h+.10), (r*.16, h+.135), (r*.04, h+.14)], 2), 1.); craft.rope(m, [(r*1.02*math.cos(t), r*1.02*math.sin(t), h+.014) for t in A], .012, FIBRE, 'braid', sides=5, tail=False); turned(m, WOOD.mat, loft([(.02, h+.13), (.032, h+.155), (.028, h+.18), (.001, h+.19)], 2), .8, 10)
    else:
        for sg in (-1, 1): craft.rope(m, [(sg*(r*.96+.028*math.sin(t)), .07*math.cos(t), h-.02+.085*math.sin(t)) for t in np.linspace(-.25, math.pi+.25, 9)], .011, FIBRE, 'rope', sides=5, tail=False)
        if fill == 'cloth': m.add(folded(('yellow', 'red'), r*1.35, r*1.05, seed), (0, 0, h*.62))
        elif fill: m.add(wares.heap(SHELF, fill, r*.86, .10, 14, seed=seed), (0, 0, h*.72))
        else: turned(m, FIBRE.mat, [(r*.8, h*.5), (.001, h*.5)], .22, 14)
    m.solid((0, 0, h/2), (r*1.8, r*1.8, h)); return m


def bucket(r=.15, h=.28, seed=0, full='clay'):
    """A staved bucket bound with withies, a rope to carry it by, wet clay or water-dark inside."""
    m = Mesh(); n = 12; g = np.random.default_rng(seed)
    for i in range(n):
        A = np.array([i+.03, i+.97])*math.tau/n; z = np.array([0, h*.5, h*g.uniform(.97, 1.03)]); R = np.interp(z, (0, h), (r*.86, r)); G = np.array([[(q*math.cos(t), q*math.sin(t), y) for t in A] for q, y in zip(R, z)]); I = np.array([[((q-.018)*math.cos(t), (q-.018)*math.sin(t), y) for t in A[::-1]] for q, y in zip(R, z)]); u = g.uniform(0, 1); v0 = g.uniform(.05, .5); row = f'board{i % 4}'; uv = np.stack(np.broadcast_arrays((u+z/WOOD.metres)[:, None], WOOD.v(row, np.array([v0, v0+.3]))[None]), -1); k = g.uniform(.6, .9); m.grid(WOOD.mat, G, uv, np.array([.6, .95, 1.])[:, None]*k*np.ones(2)); m.grid(WOOD.mat, I, uv, .4*k); T = [G[-1, 0], G[-1, 1], I[-1, 0], I[-1, 1]]; m.quad(WOOD.mat, *T, [(u, uv[0, 0, 1]), (u+.03, uv[0, 0, 1]), (u+.03, uv[0, 1, 1]), (u, uv[0, 1, 1])], k)
    for z in (h*.16, h*.80): q = r*(.86+.14*z/h)+.006; craft.rope(m, [(q*math.cos(t), q*math.sin(t), z) for t in RINGS], .010, FIBRE, 'cane', sides=5, col=.8, tail=False)
    A = np.arange(12)*math.tau/12; m.poly(RED if full == 'clay' else TROD, [(r*.93*math.cos(t), r*.93*math.sin(t), h*(.80+.04*math.sin(3*t))) for t in A], [(.1*math.cos(t), .1*math.sin(t)) for t in A], (.8, .62, .55) if full == 'clay' else (.25, .22, .2)); craft.rope(m, [(r*math.cos(t), .05*math.sin(t), h*.93+.10*math.sin(t)) for t in np.linspace(0, math.pi, 11)], .010, FIBRE, sides=5, tail=False); m.solid((0, 0, h/2), (2*r, 2*r, h)); return m


def plaster_board(seed=0):
    """The work of whoever keeps the wall whole: a board on the floor with red clay worked on it, the float laid down in it, dropped clods round it."""
    m = Mesh(); g = np.random.default_rng(seed); cover.boards(m, (-.42, -.28), (1, 0), (0, 1), .84, .56, .045, WOOD, wide=.19, thick=.032, seed=seed)
    for x in (-.3, .3): craft.member(m, (x, -.26, .006), (x, .26, .006), .05, .022, WOOD, 'board1', col=.6, seed=seed)
    n, k = 18, 5; A = np.linspace(0, math.tau, n+1); rag = 1+.18*np.sin(A*3+seed)+.10*np.sin(A*7); R = np.linspace(1, 0, k); P = np.array([[(.30*r*q*math.cos(t), .19*r*q*math.sin(t), .047+.055*(1-r**2)**.8+.010*math.sin(9*r*q*math.cos(t)*3+t*2)*(0 < r < 1)) for t, q in zip(A, rag)] for r in R]); m.grid(RED, P, P[..., :2]/1.2, np.linspace(.62, .95, k)[:, None]*np.ones((1, n+1)), True)
    craft.member(m, (-.05, -.06, .110), (.21, .02, .100), .10, .018, WOOD, 'board2', col=.9, seed=4, arris=.004); works.pole(m, (.0, -.045, .145), (.15, .0, .138), .014, WOOD, col=.75, taper=1.); [works.pole(m, (x, y, .112), (x, y, .145), .010, WOOD, sides=5, col=.7) for x, y in ((.02, -.04), (.13, -.005))]
    for i in range(16): t, q = g.uniform(0, math.tau), g.uniform(.45, .72); r = g.uniform(.012, .04); turned(m, RED, [(r, -.004), (r*.9, r*.35), (r*.4, r*.6), (.001, r*.62)], .8, 7, (q*math.cos(t), .8*q*math.sin(t), 0), lump=.15, seed=i)
    return m


def litter(s, c, r, z=0., n=26, seed=0, kinds=('straw', 'crumb', 'shard')):
    """What a day leaves on a floor: straw, crumbs of clay, a shard or two, thicker by the middle of c. Laid on the floor as it is, an eighth of an inch high: nobody trips on it."""
    g = np.random.default_rng(seed); m = s.fit
    for i in range(n):
        q, a = r*g.random()**.7, g.uniform(0, math.tau); p = np.array([c[0]+q*math.cos(a), c[1]+q*math.sin(a), z]); k = kinds[int(g.choice(len(kinds), p=np.array([.6, .28, .12][:len(kinds)])/sum([.6, .28, .12][:len(kinds)])))]; t = g.uniform(0, math.tau); d = np.array([math.cos(t), math.sin(t), 0])
        if k == 'straw': L = g.uniform(.05, .16); cover._spike(m, p-d*L/2+[0, 0, .006], p+d*L/2+[0, 0, .012], .0045, FIBRE, g, g.uniform(.6, 1.))
        elif k == 'crumb': e = g.uniform(.008, .026); turned(m, RED, [(e, -.003), (e*.85, e*.4), (.001, e*.7)], g.uniform(.5, .85), 6, p, lump=.2, seed=i)
        else: e = g.uniform(.03, .06); v = np.array([-d[1], d[0], 0]); u = [p+d*e*x+v*e*y+[0, 0, .006+h] for x, y, h in ((-1, -.5, 0), (.6, -.7, .004), (.9, .5, .012), (-.4, .7, .004))]; m.quad(COIL, *u, [(0, 0), (.1, 0), (.1, .1), (0, .1)], .8); m.quad(COIL, *[w_-[0, 0, .005] for w_ in u[::-1]], [(0, 0), (.1, 0), (.1, .1), (0, .1)], .5)


def firewood(l=.6, n=12, r=.045, long=.5, seed=0):
    """Split and round wood stacked as it is by a hearth, along x, each stick its own; bark on some, pale split faces on others."""
    m = Mesh(); g = np.random.default_rng(seed); z, row = 0., 0
    while n > 0:
        k = max(1, int(l/(2.1*r))-row); x0 = -(k-1)*r*1.05
        for i in range(min(k, n)): q = r*g.uniform(.75, 1.1); x = x0+i*2.1*r; a = g.uniform(-.06, .06); works.pole(m, (x+a, -long/2*g.uniform(.86, 1.05), z+r), (x-a, long/2*g.uniform(.86, 1.05), z+r), q, WOOD, sides=8, seed=int(g.integers(99)), taper=g.uniform(.8, 1.), col=g.uniform(.45, .95))
        n -= k; row += 1; z += r*1.75
    m.solid((0, 0, z/2), (l, long, z+.03)); return m


def ware(m, at, out, n=5, wide=1., seed=0, tall=.34, kinds=None, size=1.):
    """A shelf or a sill filled as people fill one: things of unlike height shoulder to shoulder, some behind others. at: the middle of its front edge; out: the way it looks; tall: what fits."""
    g = np.random.default_rng(seed); out = np.asarray(out, float)[:2]; out = out/np.hypot(*out); v = np.array([-out[1], out[0]]); K = [k for k in (kinds or ('PotSmall', 'PotTall', 'Bowl', 'PotPlain', 'BowlPlain', 'Jug', 'JarGreen', 'Gourd', 'RawPot')) if takes.SIZE[k][1] < tall]; x = -wide/2; i = 0
    while x < wide/2-.08 and i < n*2:
        k = K[int(g.integers(len(K)))]; r, h = takes.SIZE[k]; e = min(g.uniform(.72, 1.08)*size, .97*tall/h); x += r*e
        if x+r*e > wide/2+.02: break
        takes.lay(m, k, (*(np.asarray(at[:2], float)-out*(r*e+g.uniform(.01, .05))+v*x), at[2]+.003), g.uniform(0, 6), e); x += r*e+g.uniform(.004, .03); i += 1


def rug(l=2.6, w=1.8, seed=0, rows=('red', 'yellow', 'brown'), col=1., ends=(-1, 1)):
    """A woven carpet of three borders about a field, worn paler down its middle, lying as cloth lies on an uneven floor, its two ends knotted."""
    m = Mesh(); g = np.random.default_rng(seed); q = g.uniform(0, 6, 4); up = lambda x, y: .012+.006*math.sin(x*4+q[0])*math.cos(y*5+q[1])+.004*math.sin(x*11+y*7+q[2])+.030*(2*abs(x)/w)**9*(2*abs(y)/l)**9; ins = (0, .16, .24, .44)
    def strip(x0, y0, x1, y1, across, row, v0, v1):          # from an outer edge inward
        d = np.array([x1-x0, y1-y0]); L = math.hypot(*d); d = d/L; n = np.array([-d[1], d[0]]); N = max(2, round(L/.22)); a, b = across; P = []; U = []
        for t in (a, (a+b)/2, b):
            r = [np.array([x0, y0])+d*(t+(L-2*t)*i/N)+n*t for i in range(N+1)]; P.append([(*p, up(*p)) for p in r]); U.append([(float((p-[x0, y0]) @ d)*.9+.13*seed, float(_v(row, v0+(v1-v0)*(t-a)/(b-a)))) for p in r])
        P = np.array(P); s = .80+.22*np.exp(-(P[..., 0]/.4)**2)+.05*np.sin(P[..., 1]*9); m.grid(CLOTH_, P, np.array(U), (s*col)[..., None]*WORN, True)
    C = [(-w/2, -l/2), (w/2, -l/2), (w/2, l/2), (-w/2, l/2)]
    for i, row in enumerate(rows):
        for a, b in zip(C, C[1:]+C[:1]): strip(*a, *b, (ins[i], ins[i+1]), row, (.05, .52, .30)[i], (.45, .90, .80)[i])
    X, Y = w/2-ins[-1], l/2-ins[-1]; nx = max(1, round(2*X/.46)); S = np.linspace(-X, X, 2*nx+1); T = np.linspace(-Y, Y, max(3, round(2*Y/.25))+1); P = np.array([[(x, y, up(x, y)) for x in S] for y in T]); U = np.array([[(y*.9, float(_v(rows[0], .10+.75*(i % 2)))) for i, x in enumerate(S)] for y in T]); m.grid(CLOTH_, P, U, (.86+.20*np.exp(-(P[..., 0]/.4)**2)*col)[..., None]*WORN*.96, True)
    for sg in ends:
        for _ in range(int(w/.03)): x = g.uniform(-w/2, w/2); a = np.array([x, sg*l/2, .012]); cover._spike(m, a-[0, sg*.02, 0], a+[g.uniform(-.02, .02), sg*g.uniform(.05, .09), -.008], .006, FIBRE, g, g.uniform(.7, 1.05))
    return m


def hanging(w=.8, h=1.6, seed=0, rows=('red', 'yellow', 'brown')):
    """A cloth for a wall: a rod through its head, a cord to hang it by, three borders about a field, a deep fringe; it hangs in slow waves. Its top is at 0, its back to +y."""
    m = Mesh(); r = rug(h, w, seed, rows, ends=(-1,))
    for k, L in r.parts.items():
        for P, U, C, N in L: x, y, z = P[..., 0], P[..., 1], P[..., 2]; m._put(k, np.stack((x, -.03-z-.018*np.sin(x*9+seed)*(1-y/h)/1.5, y-h/2), -1), U, C, np.stack((N[..., 0], -N[..., 2], N[..., 1]), -1))
    works.pole(m, (-w/2-.10, -.05, .01), (w/2+.10, -.05, .01), .020, WOOD, seed=seed, taper=1., col=.6); [turned(m, WOOD.mat, [(.001, -.03), (.03, -.012), (.03, .012), (.001, .03)], .6, 10, (x, -.05, .01)) for x in (-w/2-.10, w/2+.10)]; craft.rope(m, [(-w/2, -.05, .03), (0, -.02, .24), (w/2, -.05, .03)], .007, FIBRE, sides=5, tail=False); return m


def screen(w=.62, h=1.75, leaves=3, fold=.42, seed=0):
    """A folding screen of pierced wood: each leaf a frame, a lattice of crossed laths in it, a solid foot panel, a cut crest. Along x."""
    m = Mesh(); p = np.array([0., 0., 0.]); bar = lambda a, b, x, y, c, r='beam1': craft.member(m, a, b, x, y, WOOD, r, col=c, arris=.004, seed=int(abs(a[0]*31+a[2]*17))+seed)
    for i in range(leaves):
        a = fold*(1 if i % 2 else -1); u = np.array([math.cos(a), math.sin(a), 0]); n = np.array([-u[1], u[0], 0]); e = lambda x, z: p+u*x+[0, 0, z]
        for x in (.022, w-.022): bar(e(x, 0), e(x, h), .044, .036, .62)
        for z in (.08, .52, 1.0, h-.10): bar(e(.03, z), e(w-.03, z), .036, .05, .6)
        for x in (.13, .31, .49): craft.member(m, e(w*x/.62, .10), e(w*x/.62, .50), w*.275, .016, WOOD, f'board{int(x*7) % 4}', col=.55+.1*(i % 2), arris=.003, seed=int(x*50)+i, up=tuple(n))
        for z0, z1 in ((.545, .975), (1.025, h-.125)):
            H = z1-z0; W = w-.088; k = max(2, round(W/.12))
            for sg in (-1, 1):
                for t in np.arange(-k, 2*k+1):
                    x0 = W*t/k; q = [(x, z) for x, z in ((x0+sg*s*H, s*H) for s in np.linspace(0, 1, 41)) if 0 <= x <= W]
                    if len(q) > 3: craft.member(m, e(.044+q[0][0], z0+q[0][1])+n*sg*.005, e(.044+q[-1][0], z0+q[-1][1])+n*sg*.005, .016, .012, WOOD, 'board2', col=.66, arris=0., seed=int(t)+7, up=tuple(n))
            for x in np.arange(.5, k)/k: turned_ = e(.044+W*x, (z0+z1)/2)-n*.014; m.lathe(WOOD.mat, turned_-[0, 0, .013], [(.001, 0), (.016, .013), (.001, .026)], 6, .7)
        A = np.linspace(0, math.pi, 9); L = [e(w/2-(w/2-.02)*math.cos(t), h-.02+.13*math.sin(t)**1.5) for t in A]; [craft.member(m, a_, b_, .034, .05, WOOD, 'beam1', col=.6, arris=.004, seed=j) for j, (a_, b_) in enumerate(zip(L, L[1:]))]; bar(e(w/2, h-.05), e(w/2, h+.10), .10, .022, .66, 'board2')
        m.solid(p+u*w/2+[0, 0, h/2], (w, .06, h), a); p = p+u*w
    return m


def yarn(m, at, dye=(.60, .13, .08), long=.55, w=.13, seed=0, way=0.):
    """A hank of dyed yarn over a pole at `at`: loops of thread, tied once, the last of the dye still dripping down it."""
    g = np.random.default_rng(seed); at = np.asarray(at, float); u = np.array([math.cos(way), math.sin(way), 0]); n = np.array([-u[1], u[0], 0]); dye = np.asarray(dye, float)
    for i in range(9):
        x = w*((i+.5)/9-.5); L = long*g.uniform(.86, 1.06); q = lambda t, s, d: at+u*x*t+n*s*d+[0, 0, 0]; P = [q(1, -1, .03)*1.-[0, 0, L*.97], q(.9, -1, .045)-[0, 0, L*.7], q(.55, -1, .05)-[0, 0, L*.35], q(1, -1, .052)-[0, 0, .03], q(1., 0, 0)+[0, 0, .055], q(1, 1, .052)-[0, 0, .03], q(.55, 1, .05)-[0, 0, L*.35], q(.9, 1, .045)-[0, 0, L*.7], q(1, 1, .03)-[0, 0, L*.97], q(1, 0, 0)-[0, 0, L*1.02], q(1, -1, .03)-[0, 0, L*.97]]; craft.rope(m, P, .0098, FIBRE, 'rope', sides=3, col=dye*g.uniform(.75, 1.25), tail=False)
    craft.bind(m, at-[0, 0, long*.35], (0, 0, 1), .046, 3, FIBRE, .006, col=.8)


def stock(s, id, tall=.34, seed=0, kinds=None, share=1., lift=0., size=1.):
    """A niche or a shelf of the room (by the id it is held under) filled across with what is taken one by one."""
    r = next(q for q in s.reserves if q['id'] == id); x, y, z, a = r['position']; o = np.array([-math.sin(a), math.cos(a)]); w, d = r['extent'][:2]; ware(s.m, (x+o[0]*d*.42, y+o[1]*d*.42, z+lift), o, 14, w*share, seed, tall, kinds, size)


def stand(s, m, id, at, turn=0., w=None, d=None):
    """A thing of this file set on the floor of a room and its place kept."""
    s.fit.add(m, at, turn)
    if w: s.hold(id, 'store', at[:2], turn, (w, d or w, .6), at[2])



def lay_mat(s, l, w, at, turn=0., seed=0):
    """A mat laid down on the floor as that floor is: it is put down when the room is finished and its skin is known (rooms.Room.finish)."""
    s.__dict__.setdefault('mats', []).append((floor_mat(l, w, seed), at, turn))


def drape(s, shell):
    """The mats of a room laid over its own floor: every point is lifted by as much as the skin of the floor stands over the level it was made at."""
    from scipy.interpolate import LinearNDInterpolator
    T = np.concatenate([r[0] for k, rows in shell.parts.items() if k != 'RcEdges' for r in rows]); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); up = n[:, 2] > .7*np.linalg.norm(n, axis=1)
    for m, at, turn in getattr(s, 'mats', ()):
        q = T[up & (np.abs(T[..., 2].mean(1)-at[2]) < .15) & (np.hypot(*(T[..., :2].mean(1)-at[:2]).T) < 2.4)].reshape(-1, 3); q = q[np.unique(np.round(q[:, :2], 3), axis=0, return_index=True)[1]]; f = LinearNDInterpolator(q[:, :2], q[:, 2], fill_value=at[2]); co, si = math.cos(turn), math.sin(turn); new = Mesh()
        for k, rows in m.parts.items():
            for P, U, C, N in rows: X = np.stack((P[..., 0]*co-P[..., 1]*si+at[0], P[..., 0]*si+P[..., 1]*co+at[1]), -1); h = np.maximum.reduce([f(X+d) for d in ((0, 0), (.06, 0), (-.06, 0), (0, .06), (0, -.06))]); new._put(k, np.concatenate((X, (P[..., 2]+h+.006)[..., None]), -1), U, C, np.stack((N[..., 0]*co-N[..., 1]*si, N[..., 0]*si+N[..., 1]*co, N[..., 2]), -1))
        s.fit.add(new)

"""What stands round a clay village: racks of cloth and pots, dye pools, stores on posts, benches, shards, roots, totems, balconies."""
import math

import numpy as np

import clay
from clay import Round
from stock import BAND, CLOTH_, DARK, DYES, FIBRE, GOODS_, MUD, RED, SHELF, SLIP, STRAW, TROD, WOOD, moved, spin, WOOD_, OCHRE
import living
import takes
from lite import cover, craft, wares, works
from lite.mesh import Mesh


def hang(m, a, b, long, row, seed=0, stir=.16, back=.35):
    """One length of dyed cloth over a pole from a to b, its two ends falling unevenly and stirring."""
    g = np.random.default_rng(seed); a, b = np.asarray(a, float), np.asarray(b, float); u = (b-a)/np.linalg.norm(b-a); n = np.cross(u, [0, 0, 1.]); v0, v1 = DYES.rows[row]; W = np.linalg.norm(b-a); ph = g.uniform(0, 6, 3); X = np.linspace(0, 1, max(5, round(W/.22)))
    for sg, L in ((1, long), (-1, long*back)):
        T = np.linspace(0, 1, max(3, round(L/.45))+1); P = np.array([[a+(b-a)*x*(1)+[0, 0, .045]+n*sg*(.05+stir*t*t*math.sin(2.2*x*W+ph[0]+2*t)+.07*t*math.sin(5.5*x*W+ph[1])+.10*t)-np.array([0, 0, L*t*(1-.05*math.sin(3*x+ph[2]))]) for x in X] for t in T]); UV = np.stack(np.broadcast_arrays(((X/4+(seed % 4)/4) if row == 'hide' else (X*W/4+g.uniform(0, 1)))[None], (1-(v0+(v1-v0)*np.clip(T*.98+.01, 0, 1)))[:, None]), -1); c = np.repeat((.78+.22*np.cos(T*2))[:, None], len(X), 1)
        flip = (np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ n)*sg < 0; m.grid(CLOTH_, P, UV, c, True, flip=flip)


def laced(m, w=1.25, h=1.5, cell=0, seed=0, frame=(1.0, .86)):
    """A whole skin laced out taut in the plane y = 0 about its own middle: drawn into points where the thongs pull it, hollow between them, two-sided. frame: how far off the bars are it is tied to, sideways and up."""
    v0, v1 = DYES.rows['hide']; X, Y = np.linspace(0, 1, 11), np.linspace(0, 1, 13); g = np.random.default_rng(seed); ties = [(.50, .01), (.10, .24), (.90, .24), (.23, .50), (.77, .50), (.09, .77), (.91, .77), (.50, .97)]; at = lambda u, v: np.array([(u-.5)*w, 0., (.5-v)*h]); x, y = np.meshgrid(X, Y); pull = np.max([np.exp(-((x-a)/.13)**2-((y-b)/.11)**2) for a, b in ties], 0); d = -.055*(1-pull)*np.sin(math.pi*np.clip(x, 0, 1))**.5+.012*np.sin(x*17+seed)*np.sin(y*13)
    P = np.stack(((x-.5)*w*(1-.05*np.sin(math.pi*y)), d, (.5-y)*h), -1); UV = np.stack(((x+cell % 4)/4, 1-(v0+(v1-v0)*np.clip(y*.98+.01, 0, 1))), -1); c = .72+.28*np.exp(-((x-.5)/.26)**2-((y-.5)/.34)**2); m.grid(CLOTH_, P, UV, c, True, flip=False); m.grid(CLOTH_, P+[0, .012, 0], UV, c*.6, True, flip=True)
    for a, b in ties:
        p = at(a, b); q = p.copy(); side = abs(a-.5) > .2; q[0 if side else 2] = math.copysign(frame[0] if side else frame[1], p[0 if side else 2]); q[2 if side else 0] += g.uniform(-.06, .06); craft.rope(m, [p, (p+q)/2-[0, 0, .012], q], .008, FIBRE, sides=5, tail=False); craft.bind(m, q, (0, 0, 1) if side else (1, 0, 0), .058, 3, FIBRE, .010); m.lathe(FIBRE.mat, p-[0, .02, .014], [(.001, 0), (.018, .014), (.001, .028)], 6, .6)


def drying_rack(l=5., high=2.7, rows=('red', 'yellow'), long=1.9, bays=2, seed=0):
    """Forked posts and two rails, cloth hung over them to dry."""
    m, g = Mesh(), np.random.default_rng(seed)
    for i in range(bays+1):
        x = -l/2+l*i/bays
        for y in (-.42, .42): works.pole(m, (x, y*1.5, -.4), (x+g.uniform(-.05, .05), y*.12, high+.22), .055, WOOD, seed=seed+i*3+int(y > 0), sides=6)
        craft.bind(m, (x, 0, high-.02), (0, 0, 1), .10, 4, FIBRE, .014)
    works.pole(m, (-l/2-.4, 0, high+.02), (l/2+.4, 0, high+.05), .05, WOOD, seed=seed+40, sides=6); x = -l/2+.15; i = 0
    while x < l/2-.7: w = min(g.uniform(.9, 1.5), l/2-.1-x); hang(m, (x, 0, high+.07), (x+w, 0, high+.08), long*g.uniform(.8, 1.05), rows[i % len(rows)], seed+i); x += w+g.uniform(.08, .3); i += 1
    for i in range(bays+1): x = -l/2+l*i/bays; m.solid((x, 0, high/2), (.2, 1.1, high))
    return m


def pot_rack(l=2.6, boards=3, seed=0, full=.8):
    """Boards on clay piers and poles with raw pots drying on them, each a thing one can take (takes.py)."""
    m, g = Mesh(), np.random.default_rng(seed); H = .5
    for x in (-l/2+.1, 0, l/2-.1)[:3]:
        for y in (-.24, .24): works.pole(m, (x, y, -.3), (x, y, H*boards+.25), .04, WOOD, sides=6, seed=seed+int(x*9))
    for b in range(boards):
        z = .28+H*b; cover.boards(m, (-l/2, -.29), (1, 0), (0, 1), l, .58, z, WOOD, wide=.19, thick=.035, seed=seed+b); m.solid((0, 0, z-.02), (l, .58, .04)); [works.pole(m, (x, -.29, z-.065), (x, .29, z-.065), .028, WOOD, sides=5, seed=b) for x in (-l/2+.1, 0, l/2-.1)]; x = -l/2+.2
        while x < l/2-.15:
            r = g.uniform(.09, .16); h = min(H-.14, r*g.uniform(1.3, 2.3))
            if g.random() < full: takes.pot(m, (x+r*.4, g.uniform(-.08, .08), z), r, h, True, int(g.integers(99)))
            x += 2*r+g.uniform(.03, .10)
    return m


def small_pot(r, h, seed=0, raw=False):
    """A small pot: painted and fired, or raw off the wheel. What lies about in a room is laid by takes.pot, never cast in."""
    from living import loft
    m, g = Mesh(), np.random.default_rng(seed); b, k = g.uniform(.35, .6), g.uniform(.45, .85); v0, v1 = SHELF.rows[['ware0', 'ware1'][int(g.random() < .25)]]; prof = loft([(r*.55, 0), (r*.88, h*.2), (r, h*b), (r*k, h*.86), (r*(k+.14), h), (r*(k-.04), h*.98), (r*k*.7, h*.7)], 3); t = np.linspace(0, 6, len(prof)); f = lambda *v: np.interp(t, range(7), v); n = 17
    P = np.array([[(q*math.cos(a), q*math.sin(a), z) for a in np.linspace(0, math.tau, n)] for q, z in prof]); UV = np.stack(np.broadcast_arrays(np.linspace(0, 1, n)[None]*round(max(1, r*8)), (1-(v1+(v0-v1)*f(0, .2, b, .85, .97, .97, .3)*.94))[:, None]), -1); m.grid(RED if raw else GOODS_, P, UV*(.3 if raw else 1.), np.repeat(f(.6, .92, 1, .95, .92, .4, .12)[:, None], n, 1), True); return m


def pool(s, c, r, z, colour, wall=.55, seed=0, thick=.28):
    """A dye pool: a thin wall of clay round coloured water, stained where hands lean. Returns the water's row (middle, radius, height)."""
    s.b.put(clay.drum(c, r+thick, z-.5, z+wall, .1, .12, soft=.16, seed=seed, uneven=.10), k=.22); s.b.dig(clay.drum(c, r, z-.28, z+wall+.6, -.04, 0., soft=.1, seed=seed, uneven=.10), k=.09); s.b.chart(Round(c, r+thick/2, z-.3, z+wall+.1, .5)); w = z+wall-.20
    s.b.rule(lambda C, n: (np.hypot(C[:, 0]-c[0], C[:, 1]-c[1]) < r+.12) & (C[:, 2] > z-.6) & (C[:, 2] < z+wall+.1), SLIP, tuple(np.clip(np.array(colour)*1.5+.12, 0, 1))); import earth; R = clay.outline(r+thick, seed, .10); earth.ring(s.m, c, R, z-.3, z+wall, thick, n=12)
    A = np.linspace(0, math.tau, 25)[:-1]; Q = clay.outline(r+.02, seed, .10); s.m.poly('dye', [(c[0]+Q(a)*math.cos(a), c[1]+Q(a)*math.sin(a), w) for a in A], None, colour); return c, r, w


def granary(r=1.15, high=1.9, wall=1.5, seed=0):
    """A store on five posts with rat-stones of clay, a jar-shaped body of coiled clay, a hatch and a reed cap; a notched pole to climb."""
    import earth
    s = earth.Site('Granary', seed, uneven=(.02, .9), hand=(.010, .3)); s.b.put(clay.drum((0, 0), r, high, high+wall, -.05, .0, seed=seed, uneven=.03, soft=.25)); s.b.chart(Round((0, 0), r)); s.b.band(Round((0, 0), r, reach=.6), high+wall*.52, .4, __import__('stock').BANDS['eggs'], BAND, where=lambda C, n: np.abs(np.arctan2(C[:, 1], C[:, 0])+math.pi/2)*r > .42)
    s.b.put(clay.block((0, -r-.02, high+.78), (.80, .2, .80), 0, .05), k=.06); s.b.dig(clay.block((0, -r-.05, high+.78), (.56, .5, .56), 0, .04), k=.03); m = s.finish(1500, h=.09, part=False)['Granary']; c = Mesh(); cover.boards(c, (-.27, -.27), (0, 1), (1, 0), .54, .54, 0, WOOD, wide=.18, thick=.04); m.add(moved(c, __import__('stock').pitch(math.pi/2), (0, -r+.10, high+.78)))
    for i in range(5):
        a = math.tau*i/5+.3; x, y = (r*.78)*math.cos(a), (r*.78)*math.sin(a); works.pole(m, (x*1.08, y*1.08, -.4), (x, y, high-.1), .085, WOOD, sides=7, seed=seed+i); m.lathe(RED, (x*1.02, y*1.02, high-.50), [(.09, 0), (.25, .05), (.27, .10), (.10, .15)], 9, .8); m.solid((x, y, high/2), (.2, .2, high))
    for t in (0, 1): works.pole(m, (-r*.95+.0*t, (t-.5)*1.1, high-.07), (r*.95, (t-.5)*1.1, high-.07), .08, WOOD, seed=9+t); works.pole(m, ((t-.5)*1.1, -r*.95, high-.20), ((t-.5)*1.1, r*.95, high-.20), .08, WOOD, seed=12+t)
    from houses import roof
    roof(m, (0, 0), lambda a: r*1.03, high+wall-.05, 1.25, .42, .10, seed+3, rafters=8, cap=False); craft.bind(m, (0, 0, high+wall+1.12), (0, 0, 1), .15, 5, FIBRE, .02); m.solid((0, 0, high+wall/2), (r*1.6, r*1.6, wall))
    works.pole(m, (.1, -r-1.0, -.1), (.05, -r-.12, high+.35), .10, WOOD, sides=7, seed=5); [m.box(WOOD.mat, (.1-.05*k/6, -r-1.0+.88*k/6-.10, .3*k+.05), (.24, .10, .05), 0, .8, uv=[(.1, .3), (.2, .3), (.2, .32), (.1, .32)]) for k in range(1, 7)]; return m


def bench(s, line, z, high=.45, deep=.5, mat=None):
    """A seat of clay along a line, rounded at its edge."""
    L = np.asarray(line, float)[:, :2]; s.b.put(clay.wall(L, deep, z-.3, z+high, 0., .05, .14), k=.10)
    for a, b in zip(L, L[1:]): d = b-a; s.m.solid((*((a+b)/2), z+high/2), (np.hypot(*d)+.1, deep, high), math.atan2(d[1], d[0]))


def shards(r=2.6, high=.7, n=150, seed=0, mat=GOODS_):
    """A heap of wasters: broken pots, curved as they were, thrown where the last lot was thrown."""
    m, g = Mesh(), np.random.default_rng(seed); D = np.array([(q*math.cos(a), q*math.sin(a), high*(1-(q/r)**2)-.03) for q in np.linspace(.01, 1, 5)*r for a in np.linspace(0, math.tau, 15)]).reshape(5, 15, 3); D[..., 2] += .06*np.sin(D[..., 0]*4)*np.cos(D[..., 1]*3.4)*(D[..., 2] > 0); m.grid(TROD, D[:, ::-1], D[:, ::-1, :2]/4, .7)
    for _ in range(round(n*1.5)):
        q, a = r*math.sqrt(g.random())*1.12, g.uniform(0, math.tau); c = np.array([q*math.cos(a), q*math.sin(a), max(0, high*(1-(q/r)**2))+.03]); R = g.uniform(.08, .17); t0, dt, h = g.uniform(0, 6), g.uniform(.9, 1.9), g.uniform(.07, .16); T = np.linspace(t0, t0+dt, 6); Z = np.array([0, .5, 1])*h; P = np.array([[(R*(1+.28*math.sin(z/h*2.8))*math.cos(t), R*(1+.28*math.sin(z/h*2.8))*math.sin(t), z+(.35*h*math.sin(5*t+t0) if z == h else -.3*h*math.sin(4*t+t0) if z == 0 else 0)) for t in T] for z in Z]); P = P-P.mean((0, 1)); M = spin(g.uniform(0, 6)) @ __import__('stock').pitch(math.pi/2+g.normal()*.32) @ spin(g.uniform(0, 6)); P = P @ M.T+c; v0, v1 = SHELF.rows[['ware0', 'ware1'][int(g.random() < .3)]]; UV = np.stack(np.broadcast_arrays(np.linspace(0, .3, 6)[None]+g.random(), (1-(v0+(v1-v0)*np.linspace(.1, .9, 3)))[:, None]), -1); k = g.uniform(.6, 1.)
        N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]; P[..., 2] -= max(0, P[..., 2].min()-max(0, high*(1-min(1, q/r)**2))+.01); Q = P-N*.026; m.grid(mat if g.random() < .4 else 'RcCoil', P, UV, k); m.grid('RcCoil', Q, UV*.3, k*.62, back=True)
        for e, i in ((np.s_[0, :], 0), (np.s_[-1, :], 1), (np.s_[:, 0], 1), (np.s_[:, -1], 0)): X = np.stack((P[e], Q[e])[::1 if i else -1]); m.grid(RED, X, np.stack(np.broadcast_arrays(np.linspace(0, .1, X.shape[1])[None], np.array([0, .01])[:, None]), -1), k*.9)          # the broken edge, raw clay
    m.hull([(q*r*math.cos(a), q*r*math.sin(a), z) for a in np.linspace(0, math.tau, 10)[:-1] for q, z in ((1., 0.), (.45, high*.8))]+[(0, 0, high)]); return m


def sherds(r=1.2, n=60, seed=0, wide=1.):
    """What lies about on a potter's floor: flat broken pieces of wall and rim, trodden in, dark and light, with crumbs of clay between them. No solids: one walks on it."""
    m, g = Mesh(), np.random.default_rng(seed)
    for i in range(n):
        q, a = r*g.random()**.7, g.uniform(0, math.tau); x, y = q*math.cos(a)*wide, q*math.sin(a); e = g.choice((.018, .035, .06, .085), p=(.35, .30, .25, .10))*g.uniform(.8, 1.2); k = int(g.integers(4, 7)); T = np.sort((np.arange(k)+g.uniform(-.3, .3, k))/k*math.tau); th = .005+.10*e; lean = g.uniform(-.22, .22, 2); up = np.array([(x+e*math.cos(t)*g.uniform(.75, 1.2), y+e*math.sin(t)*g.uniform(.6, 1.1), 0) for t in T]); up[:, 2] = th+.012+(up[:, :2]-[x, y]) @ lean; lo = up-[0, 0, th+.014]; mat, col = (('RcCoil', .95), (RED, .8), ('RcCoil', .42), ('RcOchre', .8))[int(g.choice(4, p=(.4, .25, .22, .13)))]; o = g.random(2); u = up[:, :2]*.6+o
        m.poly(mat, up, u, col); [m.tris(mat, np.array([[lo[j], lo[(j+1) % k], up[(j+1) % k]], [lo[j], up[(j+1) % k], up[j]]]), np.array([[u[j], u[(j+1) % k], u[(j+1) % k]+.01], [u[j], u[(j+1) % k]+.01, u[j]+.01]]), col*.6) for j in range(k)]
    return m


def root(s, line, r0=.35, r1=.12, mat=FIBRE, skin='bark', col=(.74, .65, .50)):
    """A root that breaks out of the clay and goes in again. It holds the place of the root lane's own."""
    line = np.asarray(line, float); line = np.concatenate(([line[0]+(line[0]-line[1])/np.linalg.norm(line[0]-line[1])*3.*(r0 > .25)], line)) if r0 > .25 else line; P = craft.smooth_path(line, .17 if r0 > .2 else .12); n = len(P); w = np.linspace(0, 1, n); q = np.asarray(line, float).sum()*1.7; P = P+np.stack([np.sin(w*9*k+q*k)+.5*np.sin(w*21+q*3*k) for k in (1., 1.37, .8)], -1)*np.sin(np.pi*w)[:, None]*r0*[.75, .75, .45]; q_ = float(P[0].sum()); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.linspace(0, math.tau, 13); up = np.array([.3, .2, 1.]); v0, v1 = mat.rows[skin]; rows = []
    for i in range(n): x = np.cross(T[i], up); x /= np.linalg.norm(x); y = np.cross(x, T[i]); q = (r0+(r1-r0)*i/(n-1))*(1+.13*np.sin(3*A+i*.5)+.05*np.sin(i*2.1)); q[-1] = q[0]; rows.append(P[i]+(q*np.cos(A))[:, None]*x+(q*np.sin(A))[:, None]*y)
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; UV = np.stack(np.broadcast_arrays(run[:, None]/2, (1-(v0+(v1-v0)*(.06+.88*np.abs((np.linspace(0, 4, 13) % 2)-1))))[None]), -1); s.m.grid(mat.mat, np.array(rows), UV, np.array(col), True, flip=np.cross(rows[0][1]-rows[0][0], rows[1][0]-rows[0][0]) @ (rows[0][0]-P[0]) < 0)
    if r0 > .25:          # what splits off it and finds its own way
        for j, i in enumerate((n//3, n//2, 2*n//3)): d = T[i]*[1, 1, .6]+np.array([math.sin(j*2.3+q_), math.cos(j*2.3+q_), -.5])*.8; root(s, [P[i], P[i]+d*.45+[0, 0, .05], P[i]+d*.8-[0, 0, .15], P[i]+d*1.05-[0, 0, .5], P[i]+d*1.2-[0, 0, 1.1]], r0*.30, r0*.08, mat, skin)
    for p, q in zip(P[::2], P[2::2]): s.m.hull([a+d for a in (p, q) for d in np.array([(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])*r0*.6])


def totem(s, at, a, high=2.4, z=0., tris=7000, tint=(.66, .58, .46), water=None):
    """The Paatru's own: a seated toad of river clay, rolled and pressed by hand. Its mouth runs from side to side, its lids are heavy, its arms are folded down to its knees and its
    lap holds what is given. A body of its own, so that it is as fine as a face must be. Returns the middle of its lap."""
    o, v = np.array([math.cos(a), math.sin(a), 0.]), np.array([-math.sin(a), math.cos(a), 0.]); at = np.r_[np.asarray(at, float)[:2], z]; k = high/2.4; p = lambda f, l, h: at+(o*f+v*l+[0, 0, h])*k; b = clay.Clay(int(abs(at[0]*7+at[1])) % 90, uneven=(.012, .7), hand=(.008, .22))
    def egg(f, l, h, rf, rl, rh):          # an egg in the figure's own frame
        c, r = p(f, l, h).astype('f4'), np.array([rf, rl, rh], 'f4')*k; F = np.stack((o, v, [0, 0, 1.])).astype('f4')
        def d(P): q = ((P-c) @ F.T)/r; n = np.linalg.norm(q, axis=1); return np.where(n < .3, -r.min()*.7, (n-1)*n/np.maximum(np.linalg.norm(q/r, axis=1), 1e-6))
        return clay.Shape(d, c-r.max(), c+r.max())
    b.add(egg(-.10, 0, .62, .66, .74, .72), egg(.0, 0, 1.12, .52, .60, .52), k=.30); b.add(egg(.10, 0, 1.78, .60, .74, .40), k=.16); b.add(egg(.34, 0, 1.62, .46, .70, .24), k=.12); b.add(egg(.14, 0, 1.40, .44, .56, .26), k=.14)
    for sg in (-1, 1):
        b.add(egg(.40, .37*sg, 2.05, .27, .26, .26), k=.08); b.add(clay.limb([p(-.10, .70*sg, .34), p(.42, .74*sg, .42), p(.78, .62*sg, .34)], np.array([.40, .37, .28])*k), k=.10); b.add(clay.limb([p(.66, .64*sg, .16), p(1.06, .56*sg, .06)], np.array([.24, .15])*k), k=.10)
        for j in (-1, 0, 1): b.add(clay.limb([p(.96, (.56+.10*j)*sg, .07), p(1.20, (.56+.17*j)*sg, .04)], np.array([.075, .05])*k), k=.04)
        b.add(clay.limb([p(-.02, .56*sg, 1.30), p(.12, .84*sg, .98), p(.52, .66*sg, .84), p(.72, .44*sg, .76)], np.array([.20, .18, .15, .12])*k, .10), k=.045)
        for j in range(4): b.add(clay.limb([p(.70, (.46-.05*j)*sg, .77), p(.90-.02*j, (.52-.12*j)*sg, .70-.02*j), p(.98-.03*j, (.54-.13*j)*sg, .60-.02*j)], np.array([.080, .064, .046])*k), k=.018)
        b.cut(egg(.72, .38*sg, 2.00, .22, .22, .125), k=.02); b.add(egg(.46, .37*sg, 2.13, .23, .235, .105), k=.02); b.add(egg(.47, .37*sg, 1.90, .21, .215, .085), k=.02); [b.cut(clay.limb([p(.16+.02*i, (.60+.02*i)*sg, 1.92-.10*i), p(.42+.02*i, (.60+.015*i)*sg, 1.99-.10*i), p(.60, .50*sg, 1.86-.10*i)], .013*k, .0), k=.018) for i in range(2)]
        b.cut(egg(.66, .10*sg, 1.80, .05, .03, .03), k=.03)
    A = np.linspace(-1, 1, 15); b.cut(clay.limb([p(.10+.70*math.sqrt(max(0, 1-(t*.99)**2))*1.0, .74*t, 1.63+.09*t*t) for t in A], .032*k, .0), k=.04); b.add(clay.limb([p(.13+.68*math.sqrt(max(0, 1-(t*.98)**2)), .725*t, 1.55+.09*t*t) for t in A], .050*k, .0), k=.05)
    b.add(egg(.56, 0, .52, .34, .44, .16), k=.10); b.cut(egg(.58, 0, .66, .26, .34, .14), k=.05)
    for sg in (-1, 1): [b.cut(clay.limb([p(.02+.17*j, (1.06-.02*j)*sg, .06), p(.10+.17*j, (1.08-.03*j)*sg, .30), p(.30+.13*j, (1.00-.04*j)*sg, .56)], .020*k, .0), k=.035) for j in range(5)]; [b.add(clay.limb([p(.10+.17*j, (1.03-.02*j)*sg, .05), p(.18+.17*j, (1.03-.03*j)*sg, .30), p(.36+.12*j, (.95-.04*j)*sg, .54)], .035*k, .0), k=.05) for j in range(4)]; [b.cut(clay.limb([p(.30+.30*math.cos(u_), (.36+.10*i)*sg, 1.30-.14*i+.03*math.cos(u_*2)) for u_ in np.linspace(-.7, .7, 5)], .010*k, .0), k=.03) for i in range(3)]
    for i in range(16): t = -.8+1.6*(i % 8)/7; h = 1.98+.10*(i//8); b.add(egg(-.12-.16*(i//8)+.10*(1-t*t), .52*t, h-.16*t*t, .06, .05, .04), k=.03)
    for sg in (-1, 1):          # eyes of amber glaze with a level slit, set in under the lids
        A, B = np.linspace(0, math.tau, 17), np.linspace(-math.pi/2, math.pi/2, 9); ball = lambda r, h, e, l: np.array([[p(.50, .37*sg, 2.02)+(o*(r*math.cos(b_)*math.cos(a_)+e)+v*(l*math.cos(b_)*math.sin(a_))+np.array([0, 0, h*math.sin(b_)]))*k for a_ in A] for b_ in B]); UV = np.stack(np.broadcast_arrays((A/math.tau)[None]*.4, np.linspace(0, .2, 9)[:, None]), -1)
        s.m.grid('RcGlaze', ball(.166, .156, .0, .166), UV, np.array([.50, .40, .17]), True); s.m.grid('RcGlaze', ball(.034, .062, .140, .024), UV, np.array([.035, .028, .02]), True)
    b.rule(lambda C, n: (C[:, 2]-at[2])/k < .30+.05*np.sin((C[:, :2] @ v[:2])*9), MUD, (.62, .70, .46)); b.mark(p(.30, -.5, .55), o-v, .7*k, .5*k, 'moss-2'); b.chart(Round(at[:2], .7*k, z-1, z+high+.5, 1.2*k)); m = Mesh(); b.skin(m, tris, SLIP, tint, h=(.052 if tris < 9000 else .026)*k); import age; age.wear(m, int(k*10), lambda x, y: np.full(np.shape(x), at[2]+.25*k), [], .62, .50*k, .5, .24, np.array([.46, .54, .30])); water is None or m.shade(lambda P, N: 1-.55*np.clip((water+.16+.05*np.sin(P[:, 0]*9+P[:, 1]*7)-P[:, 2])/.10, 0, 1)); s.m.add(m); s.m.lathe(RED, p(.60, 0, .575), [(.10*k, 0), (.20*k, .05*k), (.245*k, .13*k), (.225*k, .135*k), (.17*k, .06*k), (.001, .045*k)], 14, np.array([.8, .9, 1., .9, .5, .4])); [s.m.lathe(OCHRE if i % 2 else SLIP, p(.60+.08*math.cos(i*2.1), .09*math.sin(i*2.1), .62), [(.001, 0), (.035*k, .015*k), (.03*k, .05*k), (.001, .062*k)], 7, .8) for i in range(5)]; s.m.solid(p(.05, 0, 1.0), (1.3*k, 1.4*k, 2.0*k), a); s.m.solid(p(.7, 0, .3), (.8*k, 1.7*k, .6*k), a); return p(.58, 0, .55)


def kiln_shelf(l=1.7, boards=3, deep=.46, seed=0, full=.85, rise=.42):
    """Shelves as a kiln has them: slabs of fired clay on stubs of clay, bowls and jars in rows (takes.py). Nothing in it burns. Tried: the open shelf, which is timber."""
    m, g = Mesh(), np.random.default_rng(seed); X = np.linspace(-l/2+.12, l/2-.12, max(2, round(l/.7)+1))
    for b in range(boards):
        z = .16+rise*b
        for x in X:
            for y in (-deep/2+.09, deep/2-.09): r = g.uniform(.055, .075); h = rise-.05 if b else .16; H_ = h+.06*(not b); living.turned(m, 'RcCoil', living.loft([(r*1.35, 0), (r*.95, H_*.22), (r*.82, H_*.55), (r*.95, H_*.82), (r*1.4, H_)], 2), g.uniform(.5, .72), 10, (x+g.normal()*.012, y, z-h-.045+(.0 if b else -.06)), lump=.05, seed=int(g.integers(999)), tile=1.6)
        for x0, x1 in zip(X, X[1:]): c = (x0+x1)/2; w = x1-x0+(.10 if x0 == X[0] else 0)+(.10 if x1 == X[-1] else 0); e = (.05 if x1 == X[-1] else 0)-(.05 if x0 == X[0] else 0); m.box('RcCoil', (c+e, 0, z-.045), (w-.012, deep+g.uniform(-.03, .03), .045), g.normal()*.012, g.uniform(.5, .75))
        m.solid((0, 0, z-.02), (l, deep, .05)); x = -l/2+.12
        while x < l/2-.10:
            r = g.uniform(.075, .15); h = min(rise-.12, r*g.uniform(.8, 2.4)) if b < boards-1 else r*g.uniform(1., 2.6)
            if x+2*r > l/2-.03: break
            if g.random() < full: takes.pot(m, (x+r, g.uniform(-.06, .06), z), r, h, False, int(g.integers(99)))
            x += 2*r+g.uniform(.01, .07)
    return m


def skein(m, at, row, long=.62, seed=0, w=.15):
    """A hank of dyed yarn or a folded length of cloth over a pole, part of the pole."""
    import living
    living.yarn(m, at, dict(red=(.62, .12, .08), yellow=(.88, .58, .12), brown=(.14, .26, .46))[row], long, w, seed)


def bedding(m, at, turn=0., l=1.05, w=.5, seed=0):
    """A place made up for a guest on a bench of clay: a reed mat over its edge, a stuffed cushion, two lengths of cloth folded. Part of the bench. l: along it."""
    import living
    b = Mesh(); cover.mat_over(b, [[(x, y, .028+.006*math.sin(x*9+seed)) for x in np.linspace(-l/2, l/2, 6)] for y in np.linspace(w/2-.02, -w/2-.03, 4)], FIBRE, fringe=.12, thick=.020, seed=seed); b.add(living.cushion(.42, .31, .15, 'brown', seed), (-l/2+.25, .03, .042), .15); b.add(living.folded(('red', 'brown', 'yellow')[:2+seed % 2], .36, .32, seed), (l/2-.24, .03, .042), math.pi/2-.08); b.add(living.throw(.34, w*.8, .24, ('yellow', 'red')[seed % 2], seed), (.06, -w/2-.03, .042)); m.add(b, at, turn)


def pegs(m, p, o, l=1.15, seed=0):
    """A rail of pegs on a wall with what a household by the water hangs there: a net, a coil of rope, a rope with floats. Hung tools: part of the room. p: its middle on the wall; o: the way the wall looks."""
    o = np.asarray(o, float); o = o/np.linalg.norm(o); v = np.array([-o[1], o[0], 0.]); p = np.asarray(p, float)+o*.03; g = np.random.default_rng(seed); at = lambda x, d=0., z=0.: p+v*x+o*d+[0, 0, z]
    craft.member(m, at(-l/2), at(l/2), .09, .035, WOOD, 'beam0', col=.7, seed=seed, arris=.006); X = np.linspace(-l/2+.10, l/2-.10, 5); [works.pole(m, at(x, .0), at(x, .13, .03), .014, WOOD, sides=6, seed=i, taper=.9) for i, x in enumerate(X)]
    N, D = 7, 8; W = X[2]-X[0]+.08; net = np.array([[at(X[0]-.04+W*i/(N-1)+.05*math.sin(j*.9+i)*j/D, .07+.02*math.sin(i*1.7+j), .02-(.09*j)-.13*math.sin(math.pi*((i/(N-1)*2) % 1))*(1-.4*j/D)) for i in range(N)] for j in range(D)])
    [craft.rope(m, net[j], .005, FIBRE, sides=3, tail=False) for j in range(D)]; [craft.rope(m, net[:, i], .005, FIBRE, sides=3, tail=False) for i in range(N)]
    for n in range(4): r = .13+.012*(n % 2); craft.rope(m, [at(X[3]+r*math.sin(t)+.006*n, .05+.016*n, .02-r*1.25+r*1.25*math.cos(t)) for t in np.linspace(0, math.tau, 13)], .011, FIBRE, sides=5, tail=False)
    L = [at(X[4]+.02*math.sin(j*2), .06, .03-.07*j) for j in range(9)]; craft.rope(m, L, .008, FIBRE, sides=4, tail=False); [m.lathe(WOOD_, q-[0, 0, .03], [(.012, 0), (.034, .014), (.034, .046), (.012, .06)], 8, .55) for q in L[2::2]]; m.solid(p+o*.06-[0, 0, .3], (.12, l, .7), math.atan2(o[1], o[0]))


def hurdle(l=2.4, h=1.15, seed=0):
    """A wattle hurdle: stakes in the ground and withies woven in and out of them, some ends sprung."""
    m, g = Mesh(), np.random.default_rng(seed); n = max(3, round(l/.34)); X = np.linspace(-l/2, l/2, n+1)
    for i, x in enumerate(X): works.pole(m, (x, 0, -.4), (x+g.normal()*.03, g.normal()*.03, h+g.uniform(.05, .28)), .026, WOOD, sides=6, seed=seed+i)
    cover.withy(m, (X[0]-.04, 0), (X[-1]+.04, 0), .02, h, STRAW, 1., seed, close=True)
    for r in range(14):          # ends that sprang, and the last course left loose
        x = g.uniform(-l/2, l/2-.5) if r > 4 else X[-1]*(1 if r % 2 else -1); z = h+g.uniform(-.02, .05) if r > 4 else g.uniform(.1, h); s_ = 1 if x > 0 and r < 5 else -1 if r < 5 else 1; craft.rope(m, [(x, .02, z), (x+s_*.12, -.03, z+g.normal()*.02), (x+s_*g.uniform(.2, .5), .04*g.normal(), z+g.uniform(-.03, .08))], g.uniform(.007, .011), FIBRE, 'bark', sides=5, col=np.array([1.5, 1.15, .82])*g.uniform(.6, 1.), tail=False)
    m.solid((0, 0, h/2), (l, .12, h)); return m


def herb_rack(l=2.2, h=1.75, seed=0):
    """A frame of poles with bunches drying on it, two rows: each is harvested where it hangs."""
    m, g = Mesh(), np.random.default_rng(seed); [works.pole(m, (x*1.06, y, -.35), (x, y*.15, h+.1), .04, WOOD, sides=6, seed=int(x*9+y*5)+9) for x in (-l/2, l/2) for y in (-.42, .42)]
    for z, n in ((h, 7), (h*.60, 6)):
        works.pole(m, (-l/2-.12, 0, z), (l/2+.12, 0, z+.02), .032, WOOD, sides=6, seed=int(z*9), taper=1.)
        for i in range(n): takes.lay(m, ('BunchBush', 'BunchReed', 'BunchBeard', 'BunchMadder', 'BunchFern', 'BunchMat')[int(g.integers(6))], (-l/2+l*(i+.5+g.uniform(-.2, .2))/n, 0, z-.02), g.uniform(0, 6), g.uniform(.7, 1.05))
    m.solid((-l/2, 0, h/2), (.15, .8, h)); m.solid((l/2, 0, h/2), (.15, .8, h)); return m


def net_rack(l=2.6, h=1.75, seed=0):
    """A net thrown over a rail to dry and be mended: it hangs in bights between the points it was caught on, its corks along the foot, its slack heaped below."""
    m, g = Mesh(), np.random.default_rng(seed); [works.pole(m, (x*1.04, y*1.3, -.35), (x, y*.1, h+.12), .042, WOOD, sides=7, seed=int(x*9+y*5)+9) for x in (-l/2, l/2) for y in (-.40, .40)]; works.pole(m, (-l/2-.2, 0, h), (l/2+.2, 0, h+.03), .036, WOOD, sides=7, seed=seed+4, taper=1.); [craft.bind(m, (x, 0, h), (0, 0, 1), .065, 4, FIBRE, .012) for x in (-l/2, l/2)]
    N, D = 25, 11; X = np.linspace(-l/2+.06, l/2-.06, N); bight = np.abs(np.sin(np.arange(N)/(N-1)*math.pi*4)); low = .55+.12*np.sin(np.arange(N)*.8+seed)
    P = np.array([[(X[i]+.035*(j % 2)*(1 if i < N-1 else 0)+.03*math.sin(j*.7+i*.5), -.05-.16*(j/D)*(1+.6*math.sin(i*1.1+j*.35)), h+.03-.10*bight[i]*(1-j/D)-(j/(D-1))*(h-low[i]+.25)*(1-.10*bight[i])) for i in range(N)] for j in range(D)])
    for j in range(D): craft.rope(m, P[j], .0045 if 0 < j < D-1 else .009, FIBRE, sides=3, tail=False, col=.72)
    for i in range(N): craft.rope(m, P[:, i], .0045, FIBRE, sides=3, tail=False, col=.72)
    for i in range(1, N, 3): living.turned(m, WOOD.mat, [(.001, -.035), (.030, -.026), (.036, 0), (.030, .026), (.001, .035)], .85, 8, tuple(P[-1, i]-[0, .01, .03]))
    for q in range(5): a = g.uniform(0, 6); c = (g.uniform(-.9, .9), -.42+g.uniform(-.1, .1)); craft.rope(m, [(c[0]+.30*math.cos(a+t)*(1+.2*math.sin(3*t+q)), c[1]+.17*math.sin(a+t), .02+.03*(1+math.sin(2*t+q))) for t in np.linspace(0, 5.6, 15)], .010, FIBRE, sides=4, tail=False, col=.7)
    m.solid((-l/2, 0, h/2), (.15, .8, h)); m.solid((l/2, 0, h/2), (.15, .8, h)); return m


def eel_rack(l=2.1, h=1.7, n=9, seed=0):
    """Two poles on forked posts with eels hung over the smoke of the shore to dry. Each is taken where it hangs."""
    m, g = Mesh(), np.random.default_rng(seed); [works.pole(m, (x, y*1.5, -.35), (x, y, h+.1), .04, WOOD, sides=6, seed=int(x*9+y*5)+9) for x in (-l/2, l/2) for y in (-.26, .26)]
    for y in (-.26, .26): works.pole(m, (-l/2-.15, y, h), (l/2+.15, y, h+.02), .03, WOOD, sides=6, seed=int(y*9)+3, taper=1.); [takes.lay(m, 'HungEel', (-l/2+l*(i+.5+g.uniform(-.2, .2))/n, y, h-.03), g.uniform(0, 6), g.uniform(.8, 1.15)) for i in range(n)]
    m.solid((-l/2, 0, h/2), (.12, .7, h)); m.solid((l/2, 0, h/2), (.12, .7, h)); return m


def shutter(m, p, o, h=.66, w=.42, seed=0):
    """A shutter of three boards standing open against the wall beside its window. p: the middle of its foot on the wall; o: the way the wall looks."""
    o = np.asarray(o, float); v = np.array([-o[1], o[0], 0.]); p = np.asarray(p, float)+o*.05; n = 3
    for i in range(n): q = p+v*w*((i+.5)/n-.5); craft.member(m, q, q+[0, 0, h-.03*(i % 2)], w/n-.012, .03, WOOD, f'board{(i+seed) % 3}', col=.62+.08*i, seed=seed+i, arris=.0, up=tuple(o))
    for z in (.14, h-.16): craft.member(m, p-v*w*.52+o*.03+[0, 0, z], p+v*w*.52+o*.03+[0, 0, z], .05, .03, WOOD, 'beam0', col=.5, seed=seed+9, arris=.004)


def lath(s, x, y, w=1.5, l=1.1, turn=0., high=4.2, seed=0):
    """The woven lath of a clay roof, bare where the clay has dropped off it: rods both ways, following the vault over (x, y)."""
    g = np.random.default_rng(seed); co, si = math.cos(turn), math.sin(turn)
    def top(a, b): X, Y = x+a*co-b*si, y+a*si+b*co; Z = np.arange(1.9, high+1, .02); f = s.b.field(np.column_stack((np.full(len(Z), X), np.full(len(Z), Y), Z)).astype('f4')); i = int(np.argmax(f > 0)); return np.array([X, Y, Z[i]-.02]) if f[i] > 0 else None
    for n, m_, L, along in ((round(w/.17), w, l, 0), (round(l/.17), l, w, 1)):
        for i in range(n):
            a = -m_/2+m_*(i+.5)/n; e = L/2*g.uniform(.55, 1.15); P = [top(*((a, t) if not along else (t, a))) for t in np.linspace(-e, e*g.uniform(.6, 1.), 6)]
            for p, q in zip(P, P[1:]):
                if p is not None and q is not None and abs(p[2]-q[2]) < .3: works.pole(s.m, p-[0, 0, .012*along], q-[0, 0, .012*along], .013, WOOD, sides=5, seed=i, taper=1., col=.55, caps=(False, False))


def pot_lamp(s, at, top, r=.13, id=None, shadow=False):
    """A pierced pot with a wick in it, hung by a cord: the clay peoples' lamp. Its middle is oiled hide that glows. Tried: the hanging lantern, held: it is iron and glass."""
    at = np.asarray(at, float); h = r*2.1; t = Mesh(); __import__('living').turned(s.m, RED, __import__('living').loft([(.001, 0), (r*.62, .006), (r*.98, h*.24), (r*.90, h*.28)]), .7, 20, at); __import__('living').turned(s.m, RED, __import__('living').loft([(r*.90, h*.66), (r*1.0, h*.70), (r*.80, h*.90), (r*.42, h), (r*.46, h+.03), (r*.3, h+.03)]), .62, 20, at)
    t.lathe('RcSilk', at, [(r*.90, h*.26), (r*.96, h*.36), (r*.99, h*.47), (r*.96, h*.58), (r*.90, h*.68)], 20, 1.); [s.m._put('RcSilk', P, np.stack(((.06+.88*np.abs(U[..., 0] % 2-1))/3, .2+.6*np.clip((P[..., 2]-at[2])/h, 0, 1)), -1), C, N) for P, U, C, N in t.parts['RcSilk']]
    for a in (0, 2.1, 4.2): o = np.array([math.cos(a), math.sin(a), 0])*r; works.pole(s.m, at+o*.98+[0, 0, h*.25], at+o*.98+[0, 0, h*.69], .012, WOOD, sides=5, seed=int(a), col=.5, caps=(False, False)); craft.rope(s.m, [at+o*.5+[0, 0, h], at+[0, 0, h+.16]], .006, FIBRE, sides=4, tail=False)
    craft.rope(s.m, [at+[0, 0, h+.16], (*at[:2], top)], .009, FIBRE, sides=5, tail=False); s.fires.append(dict(kind='lantern', at=[round(float(q), 3) for q in at+[0, 0, h*.45]], light=True, fixture='built in', id=id or f'pot-lamp-{len(s.fires)}', shadow=shadow))


def rail(s, line, side, w, z=.95, every=1.3, coping=True, posts=True, r=.15, mat=SLIP):
    """The outer edge of a clay stair or a way: a fat coil along it, posts let into the clay and two ropes. side: 1 or -1, which edge; w: the way's width."""
    L = np.asarray(line, float); T = np.gradient(L, axis=0); T[:, 2] = 0; T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; V = np.column_stack((-T[:, 1], T[:, 0], np.zeros(len(T))))*side; E = L+V*(w/2+.12); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; at = lambda q: np.array([np.interp(q, run, E[:, i]) for i in range(3)])
    if coping:
        P = np.array([at(q) for q in np.linspace(0, run[-1], max(3, round(run[-1]/.22)))]); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; B = np.cross(D, [0, 0, 1.]); B /= np.linalg.norm(B, axis=1)[:, None]; A = np.linspace(0, math.tau, 9); k = r*(1+.07*np.sin(np.arange(len(P))*1.3))*(1-.22*(np.arange(len(P)) % 6 == 5)); G = P[:, None]+[0, 0, .10]+(k[:, None]*np.cos(A))[..., None]*B[:, None]+(k[:, None]*np.sin(A))[..., None]*np.array([0, 0, .85]); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; UV = np.stack(np.broadcast_arrays(q[:, None]/4, (A*r/4)[None]), -1); flip = np.cross(G[0, 3]-G[0, 2], G[1, 2]-G[0, 2]) @ (G[0, 2]-P[0]-[0, 0, .1]) < 0; s.m.grid(mat, G, UV, .88, True, flip=flip)
    if not posts: return
    Q = [at(q) for q in np.linspace(.15, run[-1]-.15, max(2, round(run[-1]/every)+1))]
    for i, p in enumerate(Q): works.pole(s.m, p-[0, 0, .3], p+[0, 0, z+.06], .05, WOOD, sides=6, seed=i); s.m.solid(p+[0, 0, z/2], (.10, .10, z), 0)
    for h in (z-.05, z*.55):
        for a, b in zip(Q, Q[1:]): craft.rope(s.m, craft.sag(a+[0, 0, h], b+[0, 0, h], .05), .016, FIBRE, sides=5, tail=False)


def log_ends(s, at, way, face, z, spans, out=.42, r=.085, every=1.1):
    """A row of beam ends that stand out of a clay wall under a floor or a roof. at, way: a wall's own (earth.long_wall). face(q, z): a point on its skin. spans: (from, to) metres along."""
    for a, b in spans:
        for i, q in enumerate(np.arange(a, b, every)): p = np.asarray(face(q, z), float); o = np.array([way(q)[1], -way(q)[0], 0]); o = o if (p[:2]-at(q)) @ o[:2] > 0 else -o; works.pole(s.m, p-o*.95+[0, 0, .05], p+o*(out+.14*math.sin(i*2.7))-[0, 0, .02], r*(1+.15*math.sin(i*1.9)), WOOD, sides=8, seed=i+int(z*7), taper=1.)


def sunk_jar(s, at, tilt, turn, h=.7, r=.24, ware='ware0'):
    """A jar half buried where the water left it: part of the silt, not for taking."""
    from stock import pitch
    s.m.add(moved(wares.jar(SHELF, ware, h, r), spin(turn) @ pitch(tilt), np.asarray(at, float))); s.m.solid(np.asarray(at, float)+[0, 0, .1], (2*r, 2*r, .4), turn)


def balcony(s, at, a, z, w=2., deep=.95, cloth=None):
    """A small balcony of poles let into a clay wall, floored and railed with cane, a pot on its corner. cloth: a row of the dyed cloths, stretched over it."""
    from houses import window; window(s, np.r_[np.asarray(at, float)[:2], z+1.0], a, .46, tall=1.95)          # the way out on to it
    o, v = np.array([math.cos(a), math.sin(a), 0.]), np.array([-math.sin(a), math.cos(a), 0.]); at = np.r_[np.asarray(at, float)[:2], z]; m = Mesh()
    for x in (-w/2+.1, 0, w/2-.1): works.pole(m, (x, .5, -.12), (x, -deep-.12, -.10), .07, WOOD, sides=6, seed=int(x*9)+9); works.pole(m, (x, .30, -1.05), (x, -deep*.8, -.14), .05, WOOD, sides=6, seed=int(x*9)+19)
    cover.boards(m, (-w/2, -deep), (1, 0), (0, 1), w, deep+.1, 0, WOOD, wide=.2, thick=.045, seed=3); rail = [(-w/2+.05, 0), (-w/2+.05, -deep+.05), (w/2-.05, -deep+.05), (w/2-.05, 0)]
    for x, y in rail[1:3]: works.pole(m, (x, y, -.1), (x, y, .98), .045, WOOD, sides=6, seed=2)
    for (x0, y0), (x1, y1) in zip(rail, rail[1:]): works.pole(m, (x0, y0, .92), (x1, y1, .92), .035, WOOD, sides=6, seed=3); [craft.member(m, (x0+(x1-x0)*t, y0+(y1-y0)*t, .03), (x0+(x1-x0)*t, y0+(y1-y0)*t, .80-.05*math.sin(t*23)), .15, .028, WOOD, f'board{int(t*31) % 4}', col=.62+.25*abs(math.sin(t*40)), seed=int(t*50), arris=0., up=(0, 1, 0) if abs(x1-x0) > .1 else (1, 0, 0)) for t in np.arange(.5, math.dist((x0, y0), (x1, y1))/.165)/(math.dist((x0, y0), (x1, y1))/.165)]; [works.pole(m, (x0+(x1-x0)*t, y0+(y1-y0)*t, .4), (x0+(x1-x0)*t, y0+(y1-y0)*t, .92), .018, WOOD, sides=5, seed=int(t*9)) for t in (.2, .4, .6, .8)]; m.solid(((x0+x1)/2, (y0+y1)/2, .5), (max(abs(x1-x0), .06), max(abs(y1-y0), .06), 1.))
    if cloth: C = [(-w/2-.15, .1, 2.5), (w/2+.15, .1, 2.55), (w/2+.12, -deep-.25, 2.02), (-w/2-.12, -deep-.25, 1.98)]; [works.pole(m, (x, -deep+.05, -.1), (x, -deep-.12, 2.05), .035, WOOD, sides=6, seed=int(x*9)+31) for x in (-w/2+.05, w/2-.05)]; m.add(wares.cloth(C, DYES, cloth, sag=.12, hem='swag'))
    m.solid((0, -deep/2, -.03), (w, deep, .06)); s.m.add(m, at, a+math.pi/2)

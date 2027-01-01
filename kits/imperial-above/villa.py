"""The drowned villas: rose or lime plaster over brick, stone at every edge, round tile; their lower storey under water and green to the tide, the upper one lived in. And what joins them: walks over the roofs, a stair down through a floor, the bronze pipes of the sunken shrine.

A villa's zero is the middle of its plan at the WATER; its ground floor lies `down` under that, its upper floor `up` over it."""
import math
import numpy as np
import stone as S
import tower as T
from looks import BAY, B, F, I, W, WH, WV                                         # noqa: F401
from lite import craft, drape, joinery, works
from lite.mesh import Mesh
from stone import WARM, hole
from vault import block, rnd
STONE = craft.Stock('iwdress', {k: (0., .5) for k in ('a', *W.rows)}, BAY, 'stone')
COLUMN = ((0, 1.30), (.02, 1.34), (.045, 1.12), (.06, 1.18), (.075, 1.02), (.09, 1.), (.35, 1.01), (.60, .95), (.86, .84), (.875, .92), (.89, .84), (.92, .92), (.95, 1.16), (.965, 1.22))
TIDE = np.array([.46, .54, .32])


def column(high=3.0, r=.19, seed=0, broken=None):
    """A round column with a moulded foot and head on a square tile; broken: the share of it that stands."""
    m = Mesh(); block(m, (0, 0, 0), (r*3, r*3, .12), arris=.02, seed=seed, skip='b'); L = high-.26; k_ = min(L, 2.74); zz = lambda h: h*k_ if h <= .09 else L-(1-h)*k_ if h >= .86 else .09*k_+(h-.09)/.77*(L-.23*k_); pr = [(zz(h), q*r) for h, q in (*COLUMN, (1.01, 1.24)) if broken is None or h <= broken]; craft.turned(m, (0, 0, .12), (0, 0, 1), pr, STONE, 'a', 14, .96)          # its mouldings keep their size however tall it is, and its head bears its cap
    if broken is None: block(m, (0, 0, high-.15), (r*3.1, r*3.1, .15), arris=.025, seed=seed+1, skip='')
    m.solid((0, 0, high*(broken or 1)/2), (r*2.1, r*2.1, high*(broken or 1))); return m


def cornice(m, a, b, z, out, seed=0, deep=.34, dentils=True):
    """A run of moulded stone along a wall's head from a to b (2D): a bead, dentils, a broad crown."""
    a, b, o = np.array(a, float), np.array(b, float), np.array(out, float); L = float(np.linalg.norm(b-a)); u = (b-a)/L; y = math.atan2(u[1], u[0]); P = lambda s, d, h: (*(a+u*s+o*d), z+h); g = rnd(seed, 501); n = max(1, round(L/1.9))
    for i in range(n):
        s, w = (i+.5)*L/n, L/n-.008; c = g.uniform(.84, 1.06)*WARM; block(m, P(s, .04, 0), (w, .24, .10), yaw=y, arris=.02, seed=i, skip='', col=c)
        if g.random() > .05: block(m, P(s, deep*.5-.10, .24), (w, deep+.20, .09), yaw=y, arris=.02, seed=i+1, skip='', col=c); block(m, P(s, deep*.5-.06, .33), (w, deep+.32, .12), yaw=y, arris=.04, seed=i+2, skip='', jag=.006, col=c)
        block(m, P(s, -.02, .10), (w, .26, .15), yaw=y, arris=.01, seed=i+3, skip='', col=c*.9)
    if dentils: k = round(L/.34); [m.box('iwdress', P((i+.5)*L/k, .17, .11), (.16, .20, .12), y, .95, skip='tn') for i in range(k) if g.random() > .07]


def shutter(w=.5, h=1.7, seed=0, paint=(.44, .58, .54)):
    """One leaf of a louvred shutter, hung at its left edge, its paint mostly gone."""
    m = Mesh(); g = rnd(seed, 511); c = np.array(paint); [craft.member(m, (x, 0, 0), (x, 0, h), .065, .045, WH, 'beam1', seed=seed+k, col=c*g.uniform(.85, 1.2)) for k, x in enumerate((.033, w-.033))]; [craft.member(m, (.03, 0, z), (w-.03, 0, z), .045, .09, WH, 'beam1', seed=k, col=c*g.uniform(.85, 1.2)) for k, z in enumerate((.045, h*.5, h-.045))]
    n = int(h/.085)
    for i in range(n):
        z = .12+i*(h-.2)/n
        if abs(z-h*.5) > .06 and g.random() > .09: craft.member(m, (.06, .0, z), (w-.06, .0, z+g.uniform(-.006, .006)), .055, .012, WH, f'board{i % 4}', seed=i, col=c*g.uniform(.75, 1.3), up=(0, -.6, .8), ends=(False, False))
    return m


def shutters(m, x, z, w, h, seed=0, spread=(3.25, 3.23), paint=(.44, .58, .54)):
    """A pair on a wall at y = 0 with a window `w` wide at x, folded back; now and then one is gone, or hangs by one hinge."""
    g = rnd(seed, 521); q = (w+.60)/2
    for s, a in ((-1, spread[0]), (1, spread[1])):
        r = g.random()
        if r < .16: continue
        lf = shutter(w/2+.06, h, seed+s, paint); a += g.uniform(-.05, .03)
        for t_, zz in ((.5, .12), (.5, .86), (.94, .10), (.94, .36), (.94, .62), (.94, .88)): xs = x+s*(q-.24+(w/2+.06)*t_); craft.member(m, (xs, .03, z+h*zz), (xs, -.10+.05*t_+.03, z+h*zz), .05, .035, I, 'bar', arris=.004)          # iron dogs the leaf lies back on
        if s < 0: m.add(lf, (x-q+.24, -.10, z), -a)
        else: m.add(lf, (x+q-.24, -.10, z), a-math.pi) if False else m.add(lf, (x+q-.24, -.10, z), math.pi+a)


def balcony(w=2.8, d=1.05, seed=0, stone=True):
    """A balcony on scrolled brackets, its rail of turned balusters with Gideon's bud on each newel. Its zero is on the wall at its floor; it stands out to -y."""
    m = Mesh(); n = 3
    for i in range(n): x = (i-(n-1)/2)*(w/n); block(m, (x, -d/2, -.18), (w/n-.008, d+.14, .18), arris=.04, seed=i+seed, skip='', jag=.008)
    block(m, (0, -d/2, -.26), (w-.14, d-.02, .08), arris=.03, seed=3, skip='')
    for x in (-w/2+.35, w/2-.35): joinery.bracket(m, (x, .0, -.26), (0, -1, 0), STONE, d*.82, .78, thick=.24, kind='scroll')
    C = [(-w/2+.10, -.06), (-w/2+.10, -d+.06), (w/2-.10, -d+.06), (w/2-.10, -.06)]; stock = STONE if stone else WH
    for (a, b), e in zip(zip(C, C[1:]), ((False, True), (False, True), (False, False))): joinery.balustrade(m, (*a, 0), (*b, 0), stock, 'vase', high=.90, every=.19, r=.062, newel=.17, top='bud', rail=.13, ends=e)
    m.solid((0, -d/2, -.1), (w, d, .22)); [m.solid(((a[0]+b[0])/2, (a[1]+b[1])/2, .48), (abs(a[0]-b[0])+.12, abs(a[1]-b[1])+.12, .96)) for a, b in zip(C, C[1:])]; return m


STONE_R = craft.Stock('iwdress', {k: (0., .5) for k in W.rows}, BAY, 'stone')


def villa(w=11.2, d=8.4, up=.75, down=3.3, high=3.5, finish='rose', seed=0, front='loggia', fallen=.0, cover='iwtile', door=None, rise=2.0, tower_=None, windows=2, roof=True, paint=(.44, .58, .54), balcony_=True, torn=None, way=()):
    """One villa of two storeys, its front to the south. front: loggia (three arches on columns with a gallery over it), plain (a balcony), bow (a projecting middle). door: the side whose upper middle window is a door. tower_: 'nw', 'ne'...: a look-out a storey higher.
    way: the bays of a loggia's rail that are left open, for a walk or a boat to come in by. fallen: the share of its roof that is gone; torn: a side whose wall has come down to the floor."""
    m = Mesh(); g = rnd(seed, 531); z1 = up+high; foot = -down; t = .62; SD = dict(s=((-w/2, -d/2), 0., w), e=((w/2, -d/2), math.pi/2, d), n=((w/2, d/2), math.pi, w), w=((-w/2, d/2), -math.pi/2, d)); C = []
    for k, (at, yaw, L) in SD.items():
        n = max(2, round(L/3.0)) if k in 'sn' else max(2, round(L/3.4)); X = [(i+.5)*L/n for i in range(n)]; H_ = []; mid = n//2
        for i, x in enumerate(X):
            if door == k and i == mid: H_.append(hole(x, 'door', up, glass=False)); continue
            H_.append(hole(x, 'casement', up+.72, 1.02, 1.72, lit=.5+.5*(g.random() < .4), **({} if roof else dict(glass=False))))          # nobody lights a house without a roof
            if x-w < 99: H_.append(hole(x, 'arch' if k == 's' and front != 'plain' else 'window', -down+.15 if k == 's' and front != 'plain' else -down+1.0, 1.7 if k == 's' and front != 'plain' else .95, down-.55 if k == 's' and front != 'plain' else 1.3, dark=True, bars=False, glass=False, bare=True))
        tp = None
        if torn == k: tp = lambda x, L=L: z1+.01 if x < L*.18 or x > L*.9 else up+.35+1.1*abs(math.sin(1.3*x+seed))+.4*math.sin(4*x)
        q = S.wall(L, z1, t, H_, finish, top=tp, seed=seed*11+ord(k), inside='rose' if finish != 'lime' else 'lime', foot=foot, cell=.9, proud=0, inner=torn is not None, dado=None)
        for i, x in enumerate(X):
            if not (door == k and i == mid) and (tp is None or tp(x) > z1): shutters(q, x, up+.72, 1.02, 1.72, seed*5+i+ord(k), paint=paint)
            if balcony_ and front == 'plain' and k == 's' and i == mid: q.add(balcony(2.6, seed=seed), (x, 0, up+.02))
        m.add(q, (*at, 0), yaw); u = np.array([math.cos(yaw), math.sin(yaw)]); o = np.array([u[1], -u[0]]); a, b = np.array(at), np.array(at)+u*L
        nn = max(1, round(L/1.1))                                           # the string course at the upper floor, the plinth at the tide, the cornice
        for i in range(nn):
            c = a+u*(i+.5)*L/nn; near_door = door == k and abs((i+.5)*L/nn-X[mid]) < .9
            if not near_door: block(m, (*(c+o*.02), up-.20), (L/nn-.008, .22, .20), yaw=yaw, arris=.03, seed=i+seed, skip='', jag=.006, col=g.uniform(.84, 1.06)*WARM)
            block(m, (*(c+o*.0), -.42), (L/nn-.008, .18, .12), yaw=yaw, arris=.03, seed=i+3, skip='', jag=.006, col=TIDE*g.uniform(.8, 1.2))
        if tp is None: cornice(m, a-u*.0, b, z1-.12, o, seed+ord(k))
    for ax, ay in ((-1, -1), (1, -1), (1, 1), (-1, 1)): S.quoin(m, ax*w/2, ay*d/2, max(foot, -1.4), z1-.14, ax, ay, seed+ax+2*ay+5, big=.80, out=.05)
    if front == 'loggia':                                                   # a gallery on columns out of the water, before the whole front
        n = max(3, round(w/2.7)); dl = 2.3; y = -d/2-dl
        for i in range(n+1): x = -w/2+.25+(w-.5)*i/n; lower = column(down+up-.25, .24, seed+i); m.add(lower, (x, y, -down)); m.add(column(high-1.10, .165, seed+i+9), (x, y, up+.02)); m.boxes[-1:] = m.boxes[-1:]
        for i in range(n): x0, x1 = -w/2+.25+(w-.5)*i/n, -w/2+.25+(w-.5)*(i+1)/n; i in way or (joinery.balustrade(m, (x0+.18, y, up+.02), (x1-.18, y, up+.02), STONE, 'vase', high=.84, every=.25, r=.058, newel=.12, rail=.12, ends=(False, False)), m.solid(((x0+x1)/2, y, up+.45), (x1-x0, .2, .9))); block(m, ((x0+x1)/2, y, up-.26), (x1-x0-.01, .46, .27), arris=.04, seed=i, skip='', jag=.008); block(m, ((x0+x1)/2, y, z1-1.08), (x1-x0-.01, .36, .26), arris=.035, seed=i+2, skip='', jag=.008)
        for s in (-1, 1): joinery.balustrade(m, (s*(w/2-.25), y+.15, up+.02), (s*(w/2-.25), -d/2-.1, up+.02), STONE, 'vase', high=.84, every=.25, r=.058, newel=.12, rail=.12, ends=(False, False)); m.solid((s*(w/2-.25), y/2-d/4, up+.45), (.2, dl, .9)); block(m, (s*(w/2-.25), y/2-d/4, up-.26), (.42, dl-.2, .27), arris=.04, seed=7, skip='', jag=.008); block(m, (s*(w/2-.25), y/2-d/4, z1-1.08), (.34, dl-.1, .26), arris=.035, seed=8, skip='')
        S.flagged(m, [(-w/2, y-.1), (w/2, y-.1), (w/2, -d/2), (-w/2, -d/2)], up); T.facing(m, 'iwwood', [(-w/2, y-.1, up-.28), (w/2, y-.1, up-.28), (w/2, -d/2, up-.28), (-w/2, -d/2, up-.28)], (0, 0, -1), None, .45); m.solid((0, y/2-d/4, up-.14), (w, dl+.2, .28))
        lean_ = S.leanto(w+.2, dl+.25, z1-.34-.10, seed=seed, cover=cover, posts=2, rise=.55) if False else _pent(w+.5, dl+.55, z1-.24, .62, cover, seed); m.add(lean_, (0, -d/2, 0))
    elif front == 'bow':
        bw, bd = w*.36, 1.5; [m.add(S.wall(L, z1+.2, .5, hs, finish, seed=seed+k, foot=foot, proud=0, inner=False), (*at, 0), yaw) for k, (at, yaw, L, hs) in enumerate((((-bw/2, -d/2-bd), 0., bw, [hole(bw/2, 'casement', up+.6, 1.5, 2.0, lit=.9), hole(bw/2, 'arch', -down+.15, 2.0, down-.5, dark=True)]), ((bw/2, -d/2-bd), math.pi/2, bd, []), ((-bw/2, -d/2), -math.pi/2, bd, [])))]
        for ax in (-1, 1): S.quoin(m, ax*bw/2, -d/2-bd, max(foot, -1.4), z1, ax, -1, seed+ax+9, big=.7, out=.05)
        cornice(m, (-bw/2, -d/2-bd), (bw/2, -d/2-bd), z1+.08, (0, -1), seed); ga = [(-bw/2-.3, -d/2-bd-.28, z1+.42), (bw/2+.3, -d/2-bd-.28, z1+.42), (0, -d/2-bd-.28, z1+1.5)]; m.tris('iw'+finish, [[(-bw/2, -d/2-bd+.02, z1+.4), (bw/2, -d/2-bd+.02, z1+.4), (0, -d/2-bd+.02, z1+1.4)]], [[(0, 0), (bw/4, 0), (bw/8, .25)]], .95)
        for s in (-1, 1):
            a, b = np.array([s*(bw/2+.34), -d/2-bd-.30, z1+.42]), np.array([0, -d/2-bd-.30, z1+1.52]); e = np.array([0, bd+2.2, 0]); Q = [a, b, b+e, a+e]; L = np.linalg.norm(b-a); T.facing(m, cover, Q, (s*.5, 0, 1), [(0, 0), (0, L/4), ((bd+2.2)/4, L/4), ((bd+2.2)/4, 0)]); T.facing(m, 'iwwood', [q-[0, 0, .07] for q in Q], (-s*.5, 0, -1), None, .4); nb = 5
            for i in range(nb): p, q = a+(b-a)*i/nb, a+(b-a)*(i+1)/nb; craft.member(m, p-[0, -.1, .06], q-[0, -.1, .06], .36, .15, STONE_R, 'beam0', arris=.03, seed=i, col=g.uniform(.84, 1.02)*WARM)          # the raking cornice follows the slope
            i == nb-1 and s > 0 and block(m, b-[0, -.1, .10], (.46, .44, .34), arris=.04, seed=3, skip='', col=WARM)
    if roof:
        r = S.covered(w+.25, d+.25, rise, fallen, seed, cover); m.add(r, (0, 0, z1+.62))
        if fallen: [craft.member(m, (x, -d/2+.1, z1+.1), (x, d/2-.1, z1+.1), .20, .24, W, 'beam0', seed=i, col=.55) for i, x in enumerate(np.linspace(-w/2+.8, w/2-.8, 6))]; T.facing(m, 'iwearth', [(-w/2+.5, -d/2+.5, up+.02), (w/2-.5, -d/2+.5, up+.02), (w/2-.5, d/2-.5, up+.02), (-w/2+.5, d/2-.5, up+.02)], (0, 0, 1), None, .25)
        cx = (-1 if seed % 2 else 1)*w*.24; m.add(S.stack(2.9, seed, .74), (cx, d*.16, z1+.9))
    if tower_:
        ax, ay = (-1 if 'w' in tower_ else 1), (-1 if 's' in tower_ else 1); tw = 3.5; c = np.array([ax*(w/2-tw/2+.05), ay*(d/2-tw/2+.05)]); hz = z1+2.9
        for k, (dx, dy, yaw) in enumerate(((-1, -1, 0.), (1, -1, math.pi/2), (1, 1, math.pi), (-1, 1, -math.pi/2))): q = S.wall(tw, 2.9, .4, [hole(tw/2-.55, 'casement', 1.05, .62, 1.30, lit=.9), hole(tw/2+.55, 'casement', 1.05, .62, 1.30, lit=.9)], finish, seed=seed+k, foot=-.6, proud=0, inner=False); m.add(q, (*(c+np.array([dx, dy])*tw/2), z1), yaw); u = np.array([math.cos(yaw), math.sin(yaw)]); p = c+np.array([dx, dy])*tw/2; cornice(m, p, p+u*tw, hz-.1, (u[1], -u[0]), seed+k); S.quoin(m, *(c+np.array([dx, dy])*tw/2), z1+.3, hz-.1, dx, dy, seed+k, big=.6)
        m.add(S.covered(tw+.25, tw+.25, 1.5, 0., seed+2, cover), (*c, hz+.60)); joinery.finial(m, (*c, hz+2.1), (0, 0, 1), STONE, 'bud', r=.17, h=.75)
    _tide(m, foot); m.solid((0, 0, -down-.1), (w, d, .2)); return S.weathered(m, .15, sills=())


def _tide(m, foot, top=.25):
    """What the water has done: green and dark to a hand over the line it stands at, paler above where salt has dried."""
    for mat, rows in m.parts.items():
        if mat in ('iwglass', 'iwmetal'): continue
        for i, (P, U, C, N) in enumerate(rows):
            z = P[..., 2]+.07*np.sin(P[..., 0]*2.3+P[..., 1]*1.9); k = np.clip((top-z)/.32, 0, 1)[..., None]; pale = np.exp(-((z-top-.16)/.10)**2)[..., None]; rows[i] = (P, U, C*(1-k)+C*(np.array([.24, .46, .30]) if mat == 'iwrose' else np.array([.34, .44, .30]) if mat == 'iwlime' else np.array([.40, .50, .30]))*k+.10*pale*C, N)


def _pent(w, d, z, fall, cover, seed=0):
    """The low roof over a gallery: its head on the wall at z, falling by `fall` over d to -y."""
    m = Mesh(); g = rnd(seed, 541); S_ = lambda x, t: np.array([x, .02-d*t, z-fall*t]); nn = craft.unit((0, -fall, d)); n = max(3, round(w/.7)); k = 4. if cover == 'iwtile' else 2.
    for i in range(n):
        for j in range(4): V = [S_(-w/2+w*a/n, b/4)+nn*.05 for a, b in ((i, j+1), (i+1, j+1), (i+1, j), (i, j))]; m.quad(cover, *V, [(w*a/n/k, d*(1-b/4)/k) for a, b in ((i, j+1), (i+1, j+1), (i+1, j), (i, j))], g.uniform(.86, 1.06)); m.quad('iwwood', *[v-nn*.05 for v in V[::-1]], None, .40)
    for x in np.linspace(-w/2+.2, w/2-.2, max(3, round(w/.9))): craft.member(m, S_(x, 0)-nn*.07, S_(x, 1.)-nn*.07, .10, .14, W, 'beam0', seed=int(x*9)+50, col=.6, up=nn)
    clay = np.array([.95, .58, .46])
    for x in np.arange(-w/2+.1, w/2, .222):
        if g.random() > .06:
            a, b = S_(x, .86)+nn*.07, S_(x, 1.03)+nn*.075; A = np.linspace(-.1, math.pi+.1, 5); u = craft.unit(b-a); s = np.array([1., 0, 0]); v = nn; c = g.uniform(.7, 1.15); R = [[p+s*.10*math.cos(q)+v*.10*math.sin(q) for q in A] for p in (a, b)]
            for i in range(4): T.facing(m, 'iwdress', [R[0][i], R[0][i+1], R[1][i+1], R[1][i]], s*math.cos((A[i]+A[i+1])/2)+v*math.sin((A[i]+A[i+1])/2), None, clay*c); T.facing(m, 'iwdress', [b, R[1][i], R[1][i+1]], u, None, clay*c*.3)
    return m


def tube(m, r, z0, z1, n=12, col=lambda z: 1., seed=0, step=1.3):
    """A tube of beaten bronze in lengths: the plate runs round it and up it, folded back and forth so that no join shows, darker under each collar and streaked below it."""
    g = rnd(seed, 571); A = np.linspace(0, math.tau, n+1); Z = np.array(sorted({z0, z1, *np.arange(z0, z1, step)})); v0, v1 = B.v('plate', .03), B.v('plate', .97); k = max(2, 2*round(math.tau*r/(2*.45))); f = np.abs(((A/math.tau*k) % 2)-1); V = v0+(v1-v0)*f; u0 = g.uniform(0, 1)
    P = np.array([[T.polar(a, r*(1+.006*math.sin(3*a+z)), z) for a in A] for z in Z]); C = np.array([[np.asarray(col(z), float)*(.86+.16*math.sin(2*a+1.3*z+seed)*math.sin(5*a+seed)+.10*math.sin(z*3.1+a)) for a in A] for z in Z]); m.grid('iwmetal', P, np.stack((np.broadcast_to((u0+Z/2.)[:, None], P.shape[:2]), np.broadcast_to(V[None], P.shape[:2])), -1), C, True)
    for z in np.arange(z0+1.6, z1-.6, 2.1): craft.hoop(m, (0, 0, z), (0, 0, 1), 2*r*.94, 2*r*.94, .12, B, 'strap') if False else m.lathe('iwmetal', (0, 0, z), [(r, 0), (r*1.09, .025), (r*1.11, .07), (r*1.09, .115), (r, .14)], n, np.array([.92, .96, .88]), vscale=8., wraps=2)


def pipes(n=11, r=(.20, .34), high=(6.5, 11.5), seed=0, foot=-3.4):
    """The rank of the sunken shrine: tall bronze pipes out of the water in two rows, the longest in the middle, each with its cut mouth and lip, held by two bowed bars; green with age, one fallen against its neighbour."""
    m = Mesh(); g = rnd(seed, 551); gap = .92; X = [(i-(n-1)/2)*gap for i in range(n)]; v = (B.v('plate', 0), B.v('plate', 1)) if 'plate' in B.rows else (0, .3)
    for i, x in enumerate(X):
        k = 1-abs(x)/(X[-1]+.01); h = high[0]+(high[1]-high[0])*k**.8+g.uniform(-.45, .45); h = 3.1 if i == 2 else h; q = (r[0]+(r[1]-r[0])*k)*g.uniform(.86, 1.16); lean_ = (g.uniform(-1.6, 1.6), g.uniform(-1.4, 1.4)); y = .42*math.cos(i*math.pi)+.0; p = Mesh(); green = lambda z: np.array([.42, .78, .74]) if z < 1.2 else np.array([.56, .84, .76])*g.uniform(.9, 1.1); L = h-foot
        tube(p, q, 0, L-.45, seed=i, col=lambda zz: np.array([.62, .84, .76]) if zz+foot < 1.0 else np.array([.92, 1., .96]) if (zz+foot) % 3.1 < 1.3 else np.array([1., .98, .90])); craft.turned(p, (0, 0, L-.5), (0, 0, 1), [(0, q*1.02), (.06, q*1.14), (.12, q*1.03), (.34, q*1.05), (.44, q*1.20), (.5, q*1.18)], B, 'plate', 16, np.array([.96, 1., .95]))
        A = np.linspace(0, math.tau, 15); [T.facing(p, 'iwearth', [(q*1.05*math.cos(a), q*1.05*math.sin(a), L-.02), (q*1.05*math.cos(b), q*1.05*math.sin(b), L-.02), (0, 0, L-.3)], (0, 0, 1), None, .08) for a, b in zip(A, A[1:])]
        zm = 3.4-foot*.0+1.2; w = q*.95                                     # its mouth: a cut with a lip over it, turned to the sea
        T.facing(p, 'iwearth', [(-w*.8, -q*1.005, -foot+1.0), (w*.8, -q*1.005, -foot+1.0), (w*.8, -q*1.005, -foot+1.42), (0, -q*1.005, -foot+1.75), (-w*.8, -q*1.005, -foot+1.42)], (0, -1, 0), None, .05); craft.bent(p, [(-w*.85, -q*.92, -foot+1.42), (0, -q*1.20, -foot+1.80), (w*.85, -q*.92, -foot+1.42)], .13, .10, B, 'bar', col=green(2)); craft.bent(p, [(-w*.85, -q*.92, -foot+.98), (0, -q*1.18, -foot+.95), (w*.85, -q*.92, -foot+.98)], .14, .12, B, 'bar', col=green(1))
        for zc, kk in ((-foot+2.55+.22*math.sin(i*2.3), (0, 2, 1)[i % 3]), (-foot+.30, 1), (L*.62+.3*math.sin(i*1.7), (1, 0)[i % 2]), (L-1.05, 2)):            # three cast collars: a rope, a row of studs, a wreath of leaves
            if zc > L-.7: continue
            p.lathe('iwmetal', (0, 0, zc), [(q*1.0, -.16), (q*1.14, -.14), (q*1.17, -.10), (q*1.10, -.07), (q*1.10, .07), (q*1.17, .10), (q*1.14, .14), (q*1.0, .16)], 14, np.array([1.02, 1., .84])*g.uniform(.85, 1.1), vscale=8., wraps=2); ns = 10
            for j_ in range(ns):
                v = math.tau*j_/ns; d_ = np.array([math.cos(v), math.sin(v), 0]); c_ = d_*q*1.09+[0, 0, zc]
                if kk != 2: craft.turned(p, c_, d_, [(0, .050), (.018, .044), (.034, .022), (.040, .004)], B, 'worn', 7, np.array([1.1, 1.05, .8]))
                else: t_ = np.array([-d_[1], d_[0], 0]); T.facing(p, 'iwmetal', [c_-t_*.055+[0, 0, .10]+d_*.01, c_+d_*.045+[0, 0, -.02], c_+t_*.055+[0, 0, .10]+d_*.01, c_+[0, 0, .24]+d_*.03], d_, [(0, B.v('worn', .2)), (.1, B.v('worn', .5)), (.2, B.v('worn', .2)), (.1, B.v('worn', .9))], np.array([1.1, 1.1, .8]))
        p.solid((0, 0, L/2), (q*2, q*2, L)); p = T.tilt(p, 0, 7.5) if i == n-2 else T.tilt(p, *lean_); m.add(p, (x-(.9 if i == n-2 else 0), y, foot))
    for z in (2.4, 5.2): pts = [(x, .0+.02*math.cos(x), z+.25*math.cos(x/X[-1]*1.5)) for x in np.linspace(X[0]-1.2, X[-1]+(1.2 if z < 3 else .24), 9)]; [craft.bent(m, [(a, b+s*.0, c) for a, b, c in pts], .10, .05, B, 'bar', col=np.array([.62, .74, .60])) for s in (0,)]
    for x0, x1, y0 in ((X[0]-.9, X[-1]+.9, 0),):                             # the head of the shrine's wall, just under the water
        k = round((x1-x0)/1.1); [block(m, (x0+(x1-x0)*(i+.5)/k, y0, -1.0), ((x1-x0)/k-.01, 2.1, 1.30), arris=.07, seed=i, jag=.02, skip='b', col=TIDE*g.uniform(.9, 1.3)) for i in range(k)]
        [block(m, (x0+(x1-x0)*(i+.5)/k, y0, .30), ((x1-x0)/k-.01, 1.84, .30), arris=.06, seed=i+30, jag=.02, skip='', col=g.uniform(.72, 1.0)) for i in range(k) if i not in (3, 8)]; m.solid((0, y0, -.35), (x1-x0, 2.1, 1.3))
        for s, hh in ((-1, 9), (1, 4)):                                      # the piers of the shrine's front, one of them broken off; the bars run into them
            xp = s*(X[-1]+1.35); [block(m, (xp+g.uniform(-.015, .015), y0, -1.0+.62*j), (1.20, 1.5, .632), arris=.05, seed=j*2+s+5, jag=.02, skip='', col=TIDE*1.2 if j < 2 else g.uniform(.76, 1.04)) for j in range(hh+3)]; zt = -1.0+.62*(hh+3); m.solid((xp, y0, zt/2-.5), (1.2, 1.5, zt+1))
            if s < 0: block(m, (xp, y0, zt), (1.46, 1.76, .16), arris=.04, seed=2, skip=''); block(m, (xp, y0, zt+.16), (1.62, 1.92, .20), arris=.05, seed=3, skip=''); block(m, (xp, y0, zt+.36), (1.1, 1.4, .30), arris=.10, seed=4, skip='')
            else: block(m, (xp-.16, .1, zt), (.74, .9, .34), yaw=.12, arris=.08, seed=6, skip='', jag=.05)
        for i, (x, y, yaw, w_) in enumerate(((X[2]+.1, .62, .3, .62), (X[-3], -.66, -.2, .74), (X[4]+.3, .78, .5, .5), (X[-2]+.5, .70, 1.2, .56))): block(m, (x, y, .58), (w_, w_*.7, .26), yaw=yaw, arris=.06, jag=.03, seed=i+60, skip='b', col=g.uniform(.7, .95)*WARM)          # what fell from the shrine's head and stayed on the sill
        L_ = high[0]*.72; q_ = Mesh(); tube(q_, r[0]*.96, 0, L_, seed=77, col=lambda zz: np.array([.66, .88, .80])); craft.turned(q_, (0, 0, L_-.05), (0, 0, 1), [(0, r[0]), (.05, r[0]*1.14), (.12, r[0]*1.02), (.34, r[0]*1.18), (.40, r[0]*1.1)], B, 'plate', 14, .9); q_ = T.tilt(q_, 62, 0); m.add(q_, (X[2]-.1, 1.9, -.9))          # the one that fell: its foot in the silt, its head on the sill
    return m


def downstair(fall=3.3, wide=1.25, seed=0, lost=(), run=.29):
    """A stone flight down through a floor: its head at the origin at z = 0, falling to +x, its back on the wall at y = 0, `wide` to -y. The treads lowest down are slick and green. lost: treads that have gone."""
    m = Mesh(); g = rnd(seed, 561); n = round(fall/.20); r = fall/n
    for i in range(n):
        if i in lost: continue
        x, z = i*run, -i*r-r; c = (TIDE*1.1 if z < -.75 else WARM)*g.uniform(.82, 1.08); block(m, (x+run/2, -wide/2, z-r), (run+.05, wide+g.uniform(0, .03), r), arris=.03, jag=.009, seed=int(g.integers(999)), skip='', col=c); m.solid((x+run/2, -wide/2, z-.3), (run, wide, .6))
        P = [(x, -wide+.02, z-r-.9), (x+run, -wide+.02, z-r-.9), (x+run, -wide+.02, z-r), (x, -wide+.02, z-r)]; m.quad('iwstone', *P, None, .6)
    return m


def wetroom(w, d, deep=3.2, water=-.9, seed=0, well=None, finish='rose'):
    """The room below a room, seen down its stair: four walls green to the water, the floor of the one above over it. Its corner is (0, 0); it runs from -deep to -.30."""
    m = Mesh(); Hl = {'n': [hole(w*.3, 'window', .9, glass=True, bars=False), hole(w*.72, 'window', .9, glass=True, bars=False)]}; q = S.room(w, d, deep-.3, Hl, finish, seed+40, ceiling=None, dado=.8); m.add(q, (0, 0, -deep))
    for (x0, y0, x1, y1) in ([(0, 0, w, d)] if not well else [(0, 0, w, well[1]), (0, well[3], w, d), (0, well[1], well[0], well[3]), (well[2], well[1], w, well[3])]):
        if x1-x0 > .1 and y1-y0 > .1: T.facing(m, 'iwwood', [(x0, y0, -.30), (x1, y0, -.30), (x1, y1, -.30), (x0, y1, -.30)], (0, 0, -1), None, .38)
    if well:
        for a, b, o in (((well[0], well[1]), (well[2], well[1]), (0, 1, 0)), ((well[2], well[1]), (well[2], well[3]), (-1, 0, 0)), ((well[2], well[3]), (well[0], well[3]), (0, -1, 0)), ((well[0], well[3]), (well[0], well[1]), (1, 0, 0))): T.facing(m, 'iwdress', [(*a, -.32), (*b, -.32), (*b, 0), (*a, 0)], o, None, .8)
    _tide(m, 0, water+.25); return m


def fret(m, a, b, z, out, seed=0, high=.34, col=(.30, .42, .31), line=(.62, .46, .24), lost=.06, mat='iwlime'):
    """A painted border along an inside wall from a to b (2D) at height z: a key pattern between two lines, in green gone pale, flaked away where the wall has sweated. It lies two millimetres off the coat. out: the way the wall looks."""
    g = rnd(seed, 581); a, b, o = np.array(a, float), np.array(b, float), np.array(out, float); L = float(np.linalg.norm(b-a)); u = (b-a)/L; n = max(1, round(L/(high*1.28))); w = L/n; e = high/9; k = w/8; P = lambda s, h: (*(a+u*s+o*.004), z+h); bare = [(g.uniform(0, L), g.uniform(.25, .8)) for _ in range(max(1, round(L*lost)))]
    T.facing(m, mat, [(*(a+o*.002), z-.055), (*(b+o*.002), z-.055), (*(b+o*.002), z+high+.055), (*(a+o*.002), z+high+.055)], (*o, 0), [(0, z/4.), (L/4., z/4.), (L/4., (z+high)/4.), (0, (z+high)/4.)], np.array([.80, .66, .42]))          # the band's own ground
    def bar(s0, h0, s1, h1, c):
        m_ = (s0+s1)/2
        if any(abs(m_-q) < r*(.6+.4*math.sin(9*h0+q)) for q, r in bare) or g.random() < .03: return
        t = np.array(c)*g.uniform(.80, 1.15); T.facing(m, mat, [P(s0, h0), P(s1, h0), P(s1, h1), P(s0, h1)], (*o, 0), [(s0/4, h0/4), (s1/4, h0/4), (s1/4, h1/4), (s0/4, h1/4)], t)
    for i in range(n*2): s = i*w/2; [bar(s, h, s+w/2, h+q, line) for h, q in ((-.055, .020), (high+.035, .020))]; [bar(s, h, s+w/2, h+q, col) for h, q in ((-.025, .012), (high+.012, .012))]
    for i in range(n):                                                      # the key: up, over, down, back and in
        s = i*w; [bar(s+p*k, q*e, s+(p+dp)*k, (q+dq)*e, col) for p, q, dp, dq in ((0, 0, 1, 9), (1, 8, 6, 1), (6, 2, 1, 6), (3, 2, 3, 1), (3, 3, 1, 3), (4, 5, 1, 1), (1, 0, 7, 1))]


def bust_niche(w=.9, h=1.45, seed=0):
    """What stands in a villa's wall niche now that the bust has been sold: its turned foot of stone, a bracket for a lamp, a shelf. Its zero is the niche's sill, on the wall's face."""
    m = Mesh(); block(m, (0, .16, 0), (.34, .30, .10), arris=.025, seed=seed, skip='b'); craft.turned(m, (0, .16, .10), (0, 0, 1), [(0, .13), (.03, .14), (.06, .09), (.16, .075), (.20, .11), (.24, .12)], STONE, 'a', 12, .98); m.solid((0, .16, .17), (.3, .3, .34)); return m

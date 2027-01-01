"""The ground of a scene, for the show alone: a sheet of mud and turf over a height, with water where it is low. A real place has its own land."""
import math
import numpy as np
from lite.mesh import Mesh
from lite.rock import _noise


def ground(f, half=46, step=1.6, seed=1, green=(.62, .86, .42), mud=(1.15, 1.05, .92), paths=(), hole=None, mat='iwearth'):
    """f(X, Y): heights. paths: ((x0, y0, x1, y1, half), ...) trodden bare. hole(X, Y): True where the ground is left out."""
    m = Mesh(); q = np.arange(-half, half+step/2, step); X, Y = np.meshgrid(q, q); Z = f(X, Y); P = np.stack((X, Y, Z), -1); n = _noise(P, seed, 7., 4); s = np.hypot(*np.gradient(Z, step)); g = np.clip(.75+.9*n-1.6*s, 0, 1)*np.clip((Z-.05)/.5, 0, 1); d = np.full(X.shape, 9.)
    for a, b, c, e, w in paths: t = np.clip(((X-a)*(c-a)+(Y-b)*(e-b))/max((c-a)**2+(e-b)**2, 1e-6), 0, 1); d = np.minimum(d, np.hypot(X-a-t*(c-a), Y-b-t*(e-b))/w)
    g = g*np.clip(d-.6, 0, 1); C = np.array(mud)*(1-g[..., None])+np.array(green)*g[..., None]; C = C*(.86+.16*n[..., None])*(1-.45*np.clip((.25-Z)/.5, 0, 1)[..., None]); U = np.stack((X, Y), -1)/4.2
    if hole is None: m.grid(mat, P, U, C, True)
    else:
        keep = ~hole(X, Y)
        for i in range(len(q)-1):
            for j in range(len(q)-1):
                c = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]
                if all(keep[v] for v in c): m.quad(mat, *[P[v] for v in c], [U[v] for v in c], np.array([C[v] for v in c]))
    return m


def roofed(d):
    """under(x, y, z): True where a deck, a hull or a wall lies over a root there. Ask it once all that is built stands."""
    T = d.shell(); T = T[np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1) > .004]; lo, hi = T[:, :, :2].min(1), T[:, :, :2].max(1); top = T[:, :, 2].max(1)
    return lambda x, y, z: bool((top[(lo[:, 0] < x+.35) & (hi[:, 0] > x-.35) & (lo[:, 1] < y+.35) & (hi[:, 1] > y-.35)] > z+.12).any())


def green(d, f, n, half, seed, kinds=('fern', 'leafy', 'shrub'), clear=(), wet=(-.35, .8), tall=(.5, 1.5), min_r=0., views=()):
    """Rows for what grows by itself: the game's own plants, at the water's edge and in the lee of things."""
    g = np.random.default_rng(seed); k = 0; under = roofed(d)
    for _ in range(n*30):
        if k >= n: break
        x, y = g.uniform(-half, half, 2); z = float(f(np.array([[x]]), np.array([[y]]))[0, 0])
        if not wet[0] < z < wet[1] or math.hypot(x, y) < min_r or any(a-r < x < c+r and b-r < y < e+r for a, b, c, e, r in clear) or seen(views, x, y, .3, .25, 3.6) or under(x, y, z): continue
        k += 1; d.plants.append(dict(id=f'{d.name}-plant-{k}', kind=kinds[int(g.integers(len(kinds)))], at=[round(x, 2), round(y, 2), round(z-.03, 2)], tall=round(float(g.uniform(*tall)), 2)))
def trees(d, spots, f, tall=(8, 13), seed=3):
    g = np.random.default_rng(seed)
    for i, (x, y) in enumerate(spots): d.trees.append((x, y, float(f(np.array([[x]]), np.array([[y]]))[0, 0]), float(g.uniform(*tall))))


CELL = None


def _card(m, base, along, across, cell, col, n=(0, 0, 1.)):
    """One spray of leaves: its stalk at base, `along` its length, `across` half its width."""
    import dress
    from sheets import leaf
    u0, v0, u1, v1 = leaf.cells(dress.LEAF)[cell]; b, a, c = (np.asarray(q, float) for q in (base, along, across)); nn = np.asarray(n, float); nn = nn/np.linalg.norm(nn); k = np.asarray(col, float)
    m.quad('iwleaf', b-c, b+c, b+a+c, b+a-c, [(u0, 1-v1), (u1, 1-v1), (u1, 1-v0), (u0, 1-v0)], np.array([k*.62, k*.62, k*1.08, k*1.08]), [nn]*4)


def swamp_tree(seed=0, h=15., kind='cypress', thin=False):
    """A likeness of the game's own swamp trees, for the show alone: a flared foot of knees, a straight grey bole, flat sprays, long moss. The game plants its own where draft/trees.json says."""
    from lite import cover
    import dress
    m = Mesh(); g = np.random.default_rng([seed, 77]); cy = kind == 'cypress'; bark = np.array((.80, .76, .66) if cy else (.62, .58, .48)); w = g.uniform(-.5, .5, 2); X = lambda t: np.array([w[0]*math.sin(t*2.4)*h*.05, w[1]*math.sin(t*2.9)*h*.05, -.6+(h+.6)*t]); R = h*(.040 if cy else .034)
    dress.limb(m, [X(t) for t in np.linspace(0, 1, 6 if thin else 11)], [R*1.35, R*1.05, R*.82, R*.66, R*.5, R*.28, R*.08], 6 if thin else 9, bark)
    if not thin:
        for i in range(8 if cy else 5):
            a = i*math.tau/(8 if cy else 5)+g.uniform(-.2, .2); q = np.array([math.cos(a), math.sin(a), 0]); e = R*g.uniform(2.6, 4.2); dress.limb(m, [X(.20)+q*R*.55, X(.10)+q*R*1.0, X(.05)+q*e*.50, X(.035)*[1, 1, 0]+q*e*.8+[0, 0, .10], q*e*1.25-[0, 0, .5]], [R*.30, R*.42, R*.36, R*.22, R*.10], 6, bark*g.uniform(.82, 1.02))
        if cy:
            for i in range(7): a = g.uniform(0, 6.3); r = g.uniform(1.4, 3.2); k = g.uniform(.3, .85); p = np.array([r*math.cos(a), r*math.sin(a), 0]); dress.limb(m, [p-[0, 0, .4], p+[.03, 0, k*.6], p+[0, .04, k]], [.13, .10, .05], 5, bark*.85)
    n = (12 if thin else 26) if cy else (9 if thin else 17); tips = []
    for i in range(n):
        t = min(.96, (.34 if cy else .42)+(.62 if cy else .52)*((i+.5)/n)**.9+g.uniform(-.045, .045)); a = i*2.4+g.uniform(-.4, .4); L = h*((.25*(1-t)**.7+.05) if cy else (.30*math.sin(min(1, (1-t)*1.9+.25)*math.pi*.5)))*g.uniform(.75, 1.2); d = np.array([math.cos(a), math.sin(a), 0]); p = X(t); up = g.uniform(-.12, .28)*L if cy else g.uniform(.2, .6)*L; e = p+d*L+[0, 0, up]; mid = p+d*L*.5+[0, 0, up*.8]
        dress.limb(m, [p, mid, e], [R*.24*(1.2-t), R*.14*(1.2-t), .012], 4, bark*.8); s = np.array([-d[1], d[0], 0])
        k = (4 if thin else 9) if cy else (5 if thin else 13)
        for j in range(k):
            q = p+(e-p)*g.uniform(.35, 1.)+[0, 0, g.uniform(-.1, .2)]; b = a+g.uniform(-1.1, 1.1); v = np.array([math.cos(b), math.sin(b), g.uniform(-.25, .18)]); c = np.array([-math.sin(b), math.cos(b), g.uniform(-.45, .45)]); z = h*g.uniform(.115, .185)*(1.3 if thin else 1.); col = g.uniform(.62, 1.15)*(np.array((.66, .84, .62)) if cy else np.array((.72, .95, .52)))
            if g.random() < (.55 if cy else .30): _card(m, q+[0, 0, .15], np.array([v[0]*.45, v[1]*.45, -.85])*z*1.15, c*z*.55, 'ivy', col, (v[0]*.8, v[1]*.8, .6))          # what hangs
            else: _card(m, q-v*z*.4+[0, 0, g.uniform(-.3, .3)], (v+[0, 0, g.uniform(-.1, .5)])*z*1.1, c*z*.62, 'bush', col, (v[0]*.5, v[1]*.5, 1))
        tips += [p+(e-p)*f for f in (.45, .8)]
    for j in range(3 if thin else 8): a = j*2.4; v = np.array([math.cos(a)*.5, math.sin(a)*.5, 1.]); z = h*.12; _card(m, X(.94)-[0, 0, .3], v*z, np.array([-math.sin(a), math.cos(a), 0])*z*.45, 'bush', g.uniform(.8, 1.1)*np.array((.7, .9, .6)), (0, 0, 1))
    if not thin: cover.moss(m, [q for q in tips if g.random() < .9], 'iwmoss', seed=seed, long=(h*.10, h*.27), wide=(.6, 1.3), col=.80); m.solid((0, 0, 1.5), (R*2.2, R*2.2, 4.)); m.far = swamp_tree(seed, h, kind, True)
    return m


SHOW = 'show: the game stands its own tree here'
def seen(views, x, y, wide, far=.8, near=0.):
    """True where a thing at x, y would stand before an eye."""
    for v in views:
        if v[1]: continue
        a, b = np.array(v[2][:2]), np.array(v[3][:2]); L = math.dist(a, b); u = (b-a)/L; q = np.array([x, y])-a; t = q @ u; w = abs(q[0]*u[1]-q[1]*u[0])
        if (-1 < t < L*far and w < wide+t*.16) or math.hypot(*q) < near: return True
    return False


def wood(d, f, spots, seed=3, tall=(13, 20), mix=.7, views=()):
    """Swamp trees at spots, for the show; the same places go to the game as rows of `trees`."""
    g = np.random.default_rng(seed)
    for i, (x, y) in enumerate(spots):
        if seen(views, x, y, 2.0, 1.1, 5.): continue
        z = float(f(np.array([[x]]), np.array([[y]]))[0, 0]); cy = g.random() < mix; k = int(g.integers(3)) if cy else int(g.integers(2)); h = float(g.uniform(*tall))*(1. if cy else .8); base = 15. if cy else 12.; d.trees.append((x, y, z, h)); d.put(swamp_tree, (x, y, z-.05), float(g.uniform(0, 6.3)), name='TreeStandIn', section=SHOW, scale=round(h/base, 3), seed=k, h=base, kind='cypress' if cy else 'broad')


def ring_of_trees(n, r0, r1, seed, keep=lambda x, y: True, near=4.):
    """Places for n trees between two rings, none nearer another than `near`; keep(x, y) says where one may stand."""
    g = np.random.default_rng(seed); out = []
    for _ in range(n*60):
        if len(out) >= n: break
        a, r = g.uniform(0, math.tau), math.sqrt(g.uniform(r0*r0, r1*r1)); x, y = r*math.cos(a), r*math.sin(a)
        if keep(x, y) and all(math.hypot(x-p, y-q) > near for p, q in out): out.append((round(x, 1), round(y, 1)))
    return out


def yard(f, lo, hi, seed=1, step=.55, ruts=(), col=(.62, .52, .42), wet=.5):
    """Trodden mud laid a hand over the land, its edge torn: ruts ((x0, y0, x1, y1), ...) are pressed by wheels, and the low places shine."""
    m = Mesh(); X, Y = np.meshgrid(np.arange(lo[0], hi[0]+step/2, step), np.arange(lo[1], hi[1]+step/2, step)); Z = f(X, Y)+.055; P = np.stack((X, Y, Z), -1); n = _noise(P*[1, 1, 0], seed, 3.2, 4); k = _noise(P*[1, 1, 0], seed+5, .9, 3); r = np.zeros(X.shape)
    for a, b, c, e in ruts:
        L = math.hypot(c-a, e-b); u = ((c-a)/L, (e-b)/L); t = (X-a)*u[0]+(Y-b)*u[1]; w = (X-a)*u[1]-(Y-b)*u[0]+.35*np.sin(t*.5); on = np.clip(t/1.5, 0, 1)*np.clip((L-t)/1.5, 0, 1)
        for q in (-.42, .42): r = np.maximum(r, on*np.exp(-((w-q)/.20)**2))
    Z = Z+.035*n+.018*k-.085*r; e = np.minimum(np.minimum(X-lo[0], hi[0]-X), np.minimum(Y-lo[1], hi[1]-Y))+1.1*n; low = np.clip((-n-.25)*1.6, 0, 1)*wet+.5*r; C = np.array(col)*(1.05+.20*k[..., None]-.42*low[..., None]); P[..., 2] = Z-np.clip(.5-e, 0, 1)*.10
    for i in range(X.shape[0]-1):
        for j in range(X.shape[1]-1):
            c = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]
            if min(e[v] for v in c) > 0: m.quad('iwearth', *[P[v] for v in c], [(P[v][0]/BAY_, P[v][1]/BAY_) for v in c], np.array([C[v] for v in c]))
    return m


BAY_ = 4.2


def snags(d, f, n, level, half, seed=1, views=(), clear=()):
    """What lies and stands in still water: drowned trunks, stumps with their knees, rushes in clumps, weed."""
    import dress
    g = np.random.default_rng(seed); k = 0; under = roofed(d)
    for _ in range(n*40):
        if k >= n: break
        x, y = g.uniform(-half, half, 2); z = float(f(np.array([[x]]), np.array([[y]]))[0, 0])
        if z > level-.25 or seen(views, x, y, 1.0, .5, 6.5) or any(a-r < x < c+r and b-r < y < e+r for a, b, c, e, r in clear): continue
        k += 1; kind = k % 4
        if kind == 0: d.put(dress.log, (x, y, level-.20), float(g.uniform(0, 6.3)), scale=round(float(g.uniform(1.3, 2.4)), 2), seed=int(g.integers(3)), long=3.2, section='green')
        elif kind == 1: d.put(stump, (x, y, level-.6), float(g.uniform(0, 6.3)), scale=round(float(g.uniform(.7, 1.3)), 2), seed=int(g.integers(3)), section='green')
        for i in range(int(g.integers(4, 9))): a, r = g.uniform(0, 6.3), g.uniform(.2, 1.9); under(x+r*math.cos(a), y+r*math.sin(a), level) or d.plants.append(dict(id=f'{d.name}-rush-{k}-{i}', kind='reed', at=[round(x+r*math.cos(a), 2), round(y+r*math.sin(a), 2), round(level-.35, 2)], tall=round(float(g.uniform(1.2, 2.3)), 2)))
        d.put(dress.pads, (x+g.uniform(-1.5, 1.5), y+g.uniform(-1.5, 1.5), level), float(g.uniform(0, 6.3)), seed=int(g.integers(3)), section='green')


def stump(seed=0):
    """A swamp tree that broke off long ago, its knees about it."""
    import dress
    m = Mesh(); g = np.random.default_rng([seed, 91]); h = g.uniform(1.6, 3.0); c = np.array((.62, .58, .50)); dress.limb(m, [(0, 0, -.6), (.02, 0, .2), (.05, .03, h*.5), (.08, .05, h)], [.62, .46, .36, .33], 11, c)
    for i in range(6): a = i*1.05+g.uniform(-.2, .2); q = np.array([math.cos(a), math.sin(a), 0]); dress.limb(m, [q*.25+[0, 0, .9], q*.62+[0, 0, .35], q*1.3+[0, 0, -.5]], [.13, .20, .07], 6, c*.9)
    for i in range(9): a = i*.7; r = .30; p = np.array([.08+r*math.cos(a), .05+r*math.sin(a), h-.05]); m.tris('iwwood', [[p-[.07*math.sin(a), -.07*math.cos(a), 0], p+[-.07*math.sin(a), .07*math.cos(a), 0], p+[0, 0, g.uniform(.15, .55)]]], [[(0, .4), (.1, .4), (.05, .7)]], c)
    for i in range(5): a = g.uniform(0, 6.3); r = g.uniform(1., 1.9); dress.limb(m, [(r*math.cos(a), r*math.sin(a), -.4), (r*math.cos(a), r*math.sin(a), g.uniform(.6, 1.1))], [.11, .05], 6, c*.85)
    m.solid((0, 0, h/2), (.7, .7, h)); return m

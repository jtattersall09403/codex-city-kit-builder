"""Planting: the Hist, palms, trees, bloom, and the paddies. Leaf cards share one cut-out atlas."""
import json, math
import numpy as np
import skins
import wares as W
from skins import LEAF, cell
from lite.mesh import Mesh
from ground import SITE

SQ = np.array([(0, 0), (1, 0), (1, 1), (0, 1)])


def card(m, c, w, h, yaw=0., tilt=0., name='broad', col=1., two=False, up=None):
    """One leaf card, base centre c."""
    u = np.array([math.cos(yaw), math.sin(yaw), 0])*w/2; o = np.array([-math.sin(yaw), math.cos(yaw), 0]); v = (o*math.sin(tilt)+np.array([0, 0, math.cos(tilt)]))*h; c = np.asarray(c, float); q = [c-u, c+u, c+u+v, c-u+v]; uv = cell(LEAF[name], SQ if name not in ('bloom', 'ivy') or h > 2.2 else SQ[[3, 2, 1, 0]]); N = np.array([0, 0, 1.])*.8+o*.2; C = np.array([.62, .62, 1., 1.])*col
    m.quad('leaf', *q, uv, C, np.broadcast_to(N, (4, 3)))
    if two: m.quad('leaf', *q[::-1], uv[::-1], C[::-1]*.85, np.broadcast_to(N, (4, 3)))


def tube(m, a, b, r0, r1, n, mat, v=0., col=1.):
    f = b-a; L = np.linalg.norm(f); f = f/L; x = np.cross(f, [0, 1, .01] if abs(f[2]) > .8 else [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(f, x); A = np.linspace(0, math.tau, n+1); C = np.cos(A)[:, None]*x+np.sin(A)[:, None]*y
    m.grid(mat, np.stack([a+C*r0, b+C*r1]), np.stack(np.broadcast_arrays(np.linspace(0, max(1, round(math.tau*r0/2)), n+1)[None], np.array([v, v+L/2])[:, None]), -1), col, True)


def limb(m, path, rad, n=8, v=0., col=1., knots=0., seed=0, mat='bark'):
    """A root or a bough in one skin along its points, thickness at each: rings share their edges, so no joint opens at a bend. `knots` swells it unevenly, as wood grows."""
    X = np.asarray(path, float); rad = np.asarray(rad, float); f = np.gradient(X, axis=0); f /= np.linalg.norm(f, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if abs(f[0, 2]) < .8 else np.array([0, 1., 0]); A = np.linspace(0, math.tau, n+1); P = []
    for i, (x, d, q) in enumerate(zip(X, f, rad)):
        a = np.cross(d, up); a /= np.linalg.norm(a); up = np.cross(a, d); w = q*(1+knots*(.6*np.cos(2*A+seed+i*.5)+.4*np.cos(3*A+seed*2-i*.4))); P.append(x+w[:, None]*(np.cos(A)[:, None]*a-np.sin(A)[:, None]*up))
    L = v+np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]/2.4; col = np.asarray(col, float); m.grid(mat, np.array(P), np.stack(np.broadcast_arrays(np.linspace(0, max(1, round(math.tau*rad.max()/2)), n+1)[None], L[:, None]), -1), np.broadcast_to(col.reshape(-1, 1), (len(X), n+1)), True)


def hist(R=22., H=24.):
    """The Hist: buttressed trunk, great level limbs, a broad flat crown and hanging moss."""
    m = Mesh(); r = np.random.default_rng(7); swell = np.random.default_rng(8); n = 22; A = np.linspace(0, math.tau, n+1); lobes = lambda z: 1+(.42*np.clip(1-z/9, 0, 1)**1.5+.10)*np.cos(A*7+z*.12)+.10*np.cos(A*3+1)
    zs = np.array([-5.5, .6, 2.2, 4.5, 7.5, 11, 14.5]); rad = np.array([8.6, 5.4, 4.1, 3.2, 2.7, 2.6, 3.0]); P = np.stack([np.stack([q*lobes(z)*np.cos(A), q*lobes(z)*np.sin(A), np.full(n+1, z)], -1) for z, q in zip(zs, rad)]); m.grid('bark', P, np.stack(np.broadcast_arrays(np.linspace(0, 9, n+1)[None], (zs/2.4)[:, None]), -1), np.array([.5, .62, .8, .95, 1, .95, .85])[:, None]*np.ones(n+1), True)
    for k in range(9):          # roots over the bank
        a = k*math.tau/9+r.uniform(-.2, .2); L = r.uniform(9, 14); w = r.uniform(-.5, .5); T = np.linspace(0, 1, 7); g = T*L          # each leaves the flank of the trunk high and broad, runs over the bank and goes under
        limb(m, [(math.cos(a+w*t)*(2.6+q), math.sin(a+w*t)*(2.6+q), 3.1*(1-t)**2.2-.9*t-5.*t**3+.30*math.sin(t*9+k)*min(1, 3*t)) for t, q in zip(T, g)], (1.45*(1-T)**1.25+.16)*swell.uniform(.85, 1.15), 7, k*.7, .62+.30*np.minimum(1, 2.2*T)*(1-.5*T), .16, k, 'bark+'); pts = [np.array([math.cos(a+w*t)*(3.5+L*t), math.sin(a+w*t)*(3.5+L*t), 2.6*(1-t)**2-.9*t-5.*t**3+.35*math.sin(t*7)]) for t in np.linspace(0, 1, 5)]
        for i in range(4): tube(m, pts[i], pts[i+1], 1.05*(1-i*.23), 1.05*(1-(i+1)*.23), 6, 'bark-', i*1.5, .8)
    tips = []
    for k in range(8):
        a = k*math.tau/8+r.uniform(-.25, .25); L = R*r.uniform(.72, .95); z1 = H*r.uniform(.66, .84); pts = [np.array([math.cos(a)*L*t, math.sin(a)*L*t, 12.5+(z1-12.5)*(t**.6)+1.3*math.sin(t*5+k)*.4]) for t in (0.06, .2, .35, .68, 1.)]
        limb(m, pts, 1.35*(1-.9*np.array([.06, .2, .35, .68, 1.])), 6, k*.6, .9, .10, k, 'bark+'); pts = [pts[0], *pts[2:]]; tips += pts[1:]
        for i in range(3): tube(m, pts[i], pts[i+1], 1.35*(1-i*.3), 1.35*(1-(i+1)*.3), 6, 'bark-', i*3, .9)
    for k in range(5): a = k*1.3; tube(m, np.array([math.cos(a)*1.2, math.sin(a)*1.2, 13.5]), np.array([math.cos(a)*5.5, math.sin(a)*5.5, H*.9]), 1.1, .4, 6, 'bark', 0, .9); tips.append(np.array([math.cos(a)*5.5, math.sin(a)*5.5, H*.88]))
    for t in tips:
        for _ in range(7): c = t+r.normal(0, 1, 3)*[2.6, 2.6, .8]; tube(m, t, c, .16, .05, 3, 'bark', 0, .8); card(m, c+[0, 0, -.8], 6.4, 4.6, r.uniform(0, 3.1), r.uniform(-.9, .9), 'bush', r.uniform(.72, 1.))
        for _ in range(3): c = t+r.normal(0, 1, 3)*[1.7, 1.7, .3]; h = r.uniform(3.5, 6.5); tube(m, t, c, .16, .06, 3, 'bark', 0, .8); card(m, c+[0, 0, -h], 2., h, r.uniform(0, 3.1), 0., 'ivy', .8)
    m.solid((0, 0, 5), (6, 6, 12)); return m


def kit():
    r = np.random.default_rng(3); K = dict(Hist=hist())
    m = Mesh(); n = 12; A = np.arange(n)*math.tau/n; at = lambda q, z: [np.array([q*math.cos(a), q*math.sin(a), z]) for a in A]; o, t, i_, e = at(1.0, -.1), at(.98, .16), at(.74, .16), at(.72, .05)          # the kerb and bare earth round a tree in paving
    for k in range(n): j = (k+1) % n; c = r.uniform(.8, 1.05); m.quad('ashlar', o[k], o[j], t[j], t[k], None, [.6*c, .6*c, c, c]); m.quad('ashlar', t[k], t[j], i_[j], i_[k], None, c); m.quad('ashlar', i_[k], i_[j], e[j], e[k], None, .5*c)
    m.poly('ashlar', e, np.array(e)[:, :2]*.12, np.array([.34, .25, .17])); K['TreeRing'] = m
    m = Mesh(); W.turn(m, 'earth', (0, 0, 0), [(.22, 0), (.36, .25), (.34, .46), (.26, .58), (.34, .65), (.34, .69), (.27, .59)], n=9, close=False); A = np.linspace(0, math.tau, 10)[:-1]; e = np.stack([.27*np.cos(A), .27*np.sin(A), .59+.018*np.sin(A*5)], -1); m.poly('wares', e, W.band('sack', e[:, 0]*.4+.5, .5+e[:, 1]*.5), np.array([.30, .20, .13])); m.solid((0, 0, .35), (.6, .6, .7)); K['PlantPot'] = m          # earth a hand below the rim: the plant is the game's own
    m = Mesh()
    for i in range(4): c = np.array([(i-1.5)*1.7, 0, 0]); card(m, c+[0, .3, 0], 1.8, .85, 0, .15, 'grass'); card(m, c+[0, -.4, 0], 1.8, .85, 0, -.15, 'grass')
    K['RiceRow'] = m
    return K


def fields(height):
    """Paddies: each plot a still sheet of water with its rows, and banks of earth round it."""
    F = json.loads((SITE/'fields/network.json').read_text()); m = Mesh(); refs = []; b = Mesh(); r = np.random.default_rng(12)
    for p in F['plots']:
        x0, y0, x1, y1 = p['bounds']; z = p['water']; m.quad('mud', (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), None, np.array([.62, .80, .52]))
        for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            L = math.hypot(bx-ax, by-ay); u = np.array([bx-ax, by-ay])/L; n = np.array([u[1], -u[0]]); k = max(2, int(L/4)); S = np.linspace(-.6, L+.6, k+1); prof = [(-.7, z-.25), (-.2, z+.3), (.35, z+.34), (1.3, z-.6)]
            G = np.array([[[*(np.array([ax, ay])+u*s+n*(d+r.uniform(-.08, .08))), h+(r.uniform(-.05, .05) if h > z else 0)] for d, h in prof] for s in S]); b.grid('land', G, G[..., :2]/6, np.array([[.5, 1., 1., .8]]*(k+1)), True, False)
        for y in np.arange(y0+.7, y1-.4, .95):
            for x in np.arange(x0+3.7, x1-3, 6.9): refs.append(('RiceRow', (x+r.uniform(-.3, .3), y, z-.06), r.uniform(-.04, .04), float(r.uniform(.85, 1.15))))
    return m, b, refs


def wild(height, blocked):
    """Trees and reeds on open ground round the city, off roads, plots and water."""
    import shapely as sh
    r = np.random.default_rng(21); out = []; pts = []
    def scatter(kind, n, box, gap, lo, hi, scale):
        k = 0; got = []
        while k < n*30 and len(got) < n:
            k += 1; q = np.array([r.uniform(box[0], box[2]), r.uniform(box[1], box[3])]); z = float(height(*q))
            if not lo < z < hi or sh.contains_xy(blocked, *q) or any(np.hypot(*(q-p)) < gap for p in pts[-400:]): continue
            pts.append(q); got.append(q); out.append((kind[int(r.integers(len(kind)))], (*q, z-.12), float(r.uniform(0, 6.28)), float(r.uniform(*scale))))
    scatter(['PalmTall', 'PalmMid'], 70, (-230, -215, 60, -100), 5., .5, 8, (.85, 1.2)); scatter(['TreeWide', 'TreeSmall'], 60, (-230, -215, 60, -105), 6., .9, 12, (1., 1.6)); scatter(['PalmMid', 'TreeSmall', 'PalmTall'], 40, (-215, -75, -160, 0), 5., .5, 14, (.9, 1.3)); scatter(['PalmMid', 'TreeWide'], 26, (-160, -45, -15, 0), 4., .4, 9, (.8, 1.1)); scatter(['Reeds'], 90, (-170, -200, 70, -100), 2.2, -.35, .5, (.8, 1.3)); scatter(['Shrub', 'BloomBush'], 70, (-200, -170, 40, -95), 3., .7, 8, (1., 1.7)); scatter(['TreeWide', 'PalmTall'], 90, (-260, 30, 60, 160), 7., .6, 20, (1.2, 2.)); return out

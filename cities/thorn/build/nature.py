"""Planting: the Hist, palms, trees, bloom, and the paddies. Leaf cards share one cut-out atlas."""
import json, math
import numpy as np
import skins
from skins import LEAF, cell
from lite.mesh import Mesh
from ground import SITE

SQ = np.array([(0, 0), (1, 0), (1, 1), (0, 1)])


def card(m, c, w, h, yaw=0., tilt=0., name='broad', col=1., two=False, up=None):
    """One leaf card, base centre c."""
    u = np.array([math.cos(yaw), math.sin(yaw), 0])*w/2; o = np.array([-math.sin(yaw), math.cos(yaw), 0]); v = (o*math.sin(tilt)+np.array([0, 0, math.cos(tilt)]))*h; c = np.asarray(c, float); q = [c-u, c+u, c+u+v, c-u+v]; uv = cell(LEAF[name], SQ if name not in ('bloom', 'ivy') or h > 2.2 else SQ[[3, 2, 1, 0]]); N = np.array([0, 0, 1.])*.8+o*.2; C = np.array([.62, .62, 1., 1.])*col
    m.quad('leaf', *q, uv, C, np.broadcast_to(N, (4, 3)))
    if two: m.quad('leaf', *q[::-1], uv[::-1], C[::-1]*.85, np.broadcast_to(N, (4, 3)))


def fold(m, c, w, h, yaw, tilt, name, col, bend=.55):
    """A leaf card creased down its middle, so it never turns edge-on to the eye."""
    v = np.array([-math.sin(yaw)*math.sin(tilt), math.cos(yaw)*math.sin(tilt), math.cos(tilt)])*h; c = np.asarray(c, float); a, b, d, e = LEAF[name]; mid = (a+d)/2
    for g, cell_ in ((-1, (a, b, mid, e)), (1, (mid, b, d, e))):
        u = np.array([math.cos(yaw+g*bend), math.sin(yaw+g*bend), 0])*w/2; q = [c-u, c, c+v, c-u+v] if g < 0 else [c, c+u, c+u+v, c+v]; N = np.array([-math.sin(yaw), math.cos(yaw), 0])*.25+[0, 0, .9]; m.quad('leaf', *q, cell(cell_, SQ), np.array([.55, .55, 1., 1.])*col, np.broadcast_to(N, (4, 3)))


def clump(m, c, r, h, n, name, rng, col=1., flat=.0):
    for k in range(n): a = k*math.pi/n+rng.uniform(-.3, .3); q = np.array(c)+[*(rng.uniform(-r, r, 2)*.25), 0]; fold(m, q, r*2.1*rng.uniform(.85, 1.1), h*rng.uniform(.85, 1.1), a, rng.uniform(-.2, .2)+flat, name, col*rng.uniform(.85, 1.))


def palm(H=6.5, seed=1, n=11):
    m = Mesh(); r = np.random.default_rng(seed); b = r.uniform(-.7, .7, 2); P = [np.array([*(b*t**2), H*t]) for t in np.linspace(0, 1, 5)]
    for i in range(4): tube(m, P[i], P[i+1], .22-.03*i, .19-.03*i, 6, 'bark', i)
    top = P[-1]
    for k in range(n):
        a = k*math.tau/n+r.uniform(-.2, .2); up = [.9, .35, -.15][k % 3]; L = r.uniform(2.4, 3.1); u = np.array([math.cos(a), math.sin(a)]); s = np.array([-u[1], u[0], 0])*.48; pts = [top+[*(u*L*t), up*L*t*.55-.62*L*t*t] for t in (0, .35, .7, 1.)]; uv = LEAF['palm']
        for i in range(3):
            q = [pts[i]-s, pts[i]+s, pts[i+1]+s, pts[i+1]-s]; t0, t1 = i/3, (i+1)/3; U = cell(uv, [(t0, 0), (t0, 1), (t1, 1), (t1, 0)]); C = .75+.25*t1; N = np.broadcast_to([u[0]*.3, u[1]*.3, .9], (4, 3)); m.quad('leaf', *q, U, C, N)
    m.solid((0, 0, 1.5), (.4, .4, 3)); return m


def tube(m, a, b, r0, r1, n, mat, v=0., col=1.):
    f = b-a; L = np.linalg.norm(f); f = f/L; x = np.cross(f, [0, 1, .01] if abs(f[2]) > .8 else [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(f, x); A = np.linspace(0, math.tau, n+1); C = np.cos(A)[:, None]*x+np.sin(A)[:, None]*y
    m.grid(mat, np.stack([a+C*r0, b+C*r1]), np.stack(np.broadcast_arrays(np.linspace(0, max(1, round(math.tau*r0/2)), n+1)[None], np.array([v, v+L/2])[:, None]), -1), col, True)


def tree(H=5., R=2.4, seed=1, name='canopy', cards=12, trunk=.24):
    """A leaning trunk that forks into limbs, each with its own mound of leaf, so the crown is lobed and shows sky."""
    m = Mesh(); r = np.random.default_rng(seed); k = H*.42; b = r.uniform(-.28, .28, 2); K = np.array([*b, k]); M = np.array([*(b*.35), k*.45]); tube(m, np.array([0, 0, -.1]), M, trunk*1.45, trunk*.95, 7, 'bark'); tube(m, M, K, trunk*.95, trunk*.75, 7, 'bark', 1.); n = 5; a0 = r.uniform(0, 6)
    for i in range(n):
        a = a0+i*math.tau/(n-1); d = R*r.uniform(.5, .66) if i < n-1 else R*.12; z = H*(r.uniform(.66, .78) if i < n-1 else .9); t = np.array([K[0]+math.cos(a)*d, K[1]+math.sin(a)*d, z]); h = K+(t-K)*.5+[0, 0, -.12*R]; tube(m, K, h, trunk*.55, trunk*.38, 5, 'bark'); tube(m, h, t, trunk*.38, trunk*.16, 4, 'bark')
        w = R*r.uniform(.42, .56); c = max(3, round(cards/n))
        for q in range(c): g = q*math.pi/c+r.uniform(-.3, .3); o = r.uniform(-.25, .25, 3)*w; fold(m, t+o+[0, 0, -w*.75], w*2.2, w*1.6, g, r.uniform(-.4, .4), name, r.uniform(.72, 1.)*(1. if i % 2 else .9))
    m.solid((0, 0, 1.2), (.5, .5, 2.4)); return m


def hist(R=22., H=24.):
    """The Hist: buttressed trunk, great level limbs, a broad flat crown and hanging moss."""
    m = Mesh(); r = np.random.default_rng(7); n = 22; A = np.linspace(0, math.tau, n+1); lobes = lambda z: 1+(.42*np.clip(1-z/9, 0, 1)**1.5+.10)*np.cos(A*7+z*.12)+.10*np.cos(A*3+1)
    zs = np.array([-1.2, .6, 2.2, 4.5, 7.5, 11, 14.5]); rad = np.array([7.2, 5.4, 4.1, 3.2, 2.7, 2.6, 3.0]); P = np.stack([np.stack([q*lobes(z)*np.cos(A), q*lobes(z)*np.sin(A), np.full(n+1, z)], -1) for z, q in zip(zs, rad)]); m.grid('bark', P, np.stack(np.broadcast_arrays(np.linspace(0, 9, n+1)[None], (zs/2.4)[:, None]), -1), np.array([.5, .62, .8, .95, 1, .95, .85])[:, None]*np.ones(n+1), True)
    for k in range(9):          # roots over the bank
        a = k*math.tau/9+r.uniform(-.2, .2); L = r.uniform(9, 14); w = r.uniform(-.5, .5); pts = [np.array([math.cos(a+w*t)*(3.5+L*t), math.sin(a+w*t)*(3.5+L*t), 2.6*(1-t)**2-.9*t+.35*math.sin(t*7)]) for t in np.linspace(0, 1, 5)]
        for i in range(4): tube(m, pts[i], pts[i+1], 1.05*(1-i*.23), 1.05*(1-(i+1)*.23), 6, 'bark', i*1.5, .8)
    tips = []
    for k in range(8):
        a = k*math.tau/8+r.uniform(-.25, .25); L = R*r.uniform(.72, .95); z1 = H*r.uniform(.66, .84); pts = [np.array([math.cos(a)*L*t, math.sin(a)*L*t, 12.5+(z1-12.5)*(t**.6)+1.3*math.sin(t*5+k)*.4]) for t in (0.06, .35, .68, 1.)]
        for i in range(3): tube(m, pts[i], pts[i+1], 1.35*(1-i*.3), 1.35*(1-(i+1)*.3), 6, 'bark', i*3, .9)
        tips += pts[1:]
    for k in range(5): a = k*1.3; tube(m, np.array([math.cos(a)*1.2, math.sin(a)*1.2, 13.5]), np.array([math.cos(a)*5.5, math.sin(a)*5.5, H*.9]), 1.1, .4, 6, 'bark', 0, .9); tips.append(np.array([math.cos(a)*5.5, math.sin(a)*5.5, H*.88]))
    for t in tips:
        for _ in range(7): c = t+r.normal(0, 1, 3)*[2.6, 2.6, .8]; card(m, c+[0, 0, -.8], 6.4, 4.6, r.uniform(0, 3.1), r.uniform(-.9, .9), 'canopy', r.uniform(.72, 1.))
        for _ in range(3): c = t+r.normal(0, 1, 3)*[2.6, 2.6, .3]; h = r.uniform(3.5, 6.5); card(m, c+[0, 0, -h], 2., h, r.uniform(0, 3.1), 0., 'ivy', .8)
    m.solid((0, 0, 5), (6, 6, 12)); return m


def glazed(m):
    """A pot's glaze lives on the leaf sheet, so a potted plant is one shape."""
    for P, U, C, N in m.parts.pop('glaze'): m.tris('leaf', P, cell(LEAF['pot'], np.stack([U[..., 0]*.7 % 1, np.clip(P[..., 2]/.7, 0, 1)], -1)), C, N)


def kit():
    r = np.random.default_rng(3); K = dict(PalmTall=palm(8., 2), PalmMid=palm(5.6, 5, 10), TreeSmall=tree(4.6, 2.2, 3, cards=22), TreeWide=tree(6.5, 3.6, 8, cards=34, trunk=.34), Hist=hist())
    m = Mesh(); n = 12; A = np.arange(n)*math.tau/n; at = lambda q, z: [np.array([q*math.cos(a), q*math.sin(a), z]) for a in A]; o, t, i_, e = at(1.0, -.1), at(.98, .16), at(.74, .16), at(.72, .05)          # the kerb and bare earth round a tree in paving
    for k in range(n): j = (k+1) % n; c = r.uniform(.8, 1.05); m.quad('ashlar', o[k], o[j], t[j], t[k], None, [.6*c, .6*c, c, c]); m.quad('ashlar', t[k], t[j], i_[j], i_[k], None, c); m.quad('ashlar', i_[k], i_[j], e[j], e[k], None, .5*c)
    m.poly('ashlar', e, np.array(e)[:, :2]*.12, np.array([.34, .25, .17])); K['TreeRing'] = m
    m = Mesh(); clump(m, (0, 0, 0), .52, 4.8, 3, 'canopy', r, .62); K['Cypress'] = m
    m = Mesh(); clump(m, (0, 0, 0), .8, 1.3, 3, 'broad', r); K['Shrub'] = m
    m = Mesh(); clump(m, (0, 0, 0), 1.05, 1.5, 4, 'bloom', r); clump(m, (.2, .1, 0), .7, .8, 2, 'broad', r); K['BloomBush'] = m
    m = Mesh(); m.lathe('glaze', (0, 0, 0), [(.22, 0), (.33, .16), (.37, .32), (.33, .5), (.26, .58), (.27, .62), (.34, .65), (.34, .69), (.27, .69), (.25, .6)], 14, np.array([.6, .9, 1, 1, .8, .9, 1.1, 1.15, .7, .3])); glazed(m); clump(m, (0, 0, .55), .85, 1.5, 3, 'fern', r); m.solid((0, 0, .35), (.6, .6, .7)); K['PotPalm'] = m
    m = Mesh()
    for s, w, h, d in ((-.8, 1.7, 2.0, .16), (.6, 2.0, 2.7, .10), (0., 2.2, 1.5, .26), (1.15, 1.1, 1.3, .3), (-.35, 1.1, 2.5, .2)): fold(m, (s, -d-.12, -h), w*1.1, h+.12, r.uniform(-.25, .25), r.uniform(.0, .1), 'bloom', r.uniform(.8, 1.05), -.5)
    K['BloomHang'] = m
    # A climber: woody foot at the wall, up, then out along a beam or parapet. The wall looks to -y.
    m = Mesh(); P = [np.array(q) for q in ((0, -.16, -.15), (.07, -.11, .8), (-.05, -.10, 1.7), (.10, -.12, 2.5), (.75, -.14, 3.0))]
    for i in range(4): tube(m, P[i], P[i+1], .062-.011*i, .051-.011*i, 5, 'wood', i, .8)
    tube(m, P[2], np.array([-.62, -.12, 2.75]), .032, .015, 4, 'wood', 0, .8)
    for x, z, w, h, d, a in ((-.55, 2.0, 1.5, 1.25, .13, .10), (.15, 2.35, 1.7, 1.35, .22, -.12), (1.0, 2.35, 1.6, 1.2, .16, .14), (.45, 1.75, 1.1, .95, .30, .3), (-.15, 1.35, .8, .8, .2, -.3), (1.55, 2.6, 1.0, .85, .24, -.2)): card(m, (x, -d, z), w*.82, h*.8, a*2, .16*(1 if a > 0 else -1), 'bloom', r.uniform(.68, 1.05))
    for x, z, w, h, d in ((-.7, 1.7, .9, 1.4, .07), (.5, 1.5, 1.1, 1.8, .06), (1.35, 1.9, .9, 1.3, .08)): card(m, (x, -d, z), w, h, .05, .02, 'ivy', .85)
    for x, z, w in ((-.3, 2.75, .9), (.6, 2.95, 1.)): card(m, (x, -.1, z), w, w*.8, .1, .1, 'broad', .9)
    K['BloomClimb'] = m        # and BloomHang is against a wall that looks to -y, hung from its head
    m = Mesh(); a = np.array([0, -.08, 0]); q = [a+[-1.2, 0, -3.4], a+[1.2, 0, -3.4], a+[1.2, 0, .1], a+[-1.2, 0, .1]]; m.quad('leaf', *q, cell(LEAF['ivy'], SQ), .9, np.broadcast_to([0, -.7, .7], (4, 3))); K['IvyHang'] = m
    m = Mesh()
    for i in range(4): c = np.array([(i-1.5)*1.7, 0, 0]); card(m, c+[0, .3, 0], 1.8, .85, 0, .15, 'grass'); card(m, c+[0, -.4, 0], 1.8, .85, 0, -.15, 'grass')
    K['RiceRow'] = m
    m = Mesh(); clump(m, (0, 0, -.1), .9, 1.9, 3, 'grass', r); K['Reeds'] = m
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

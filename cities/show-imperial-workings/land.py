"""The ground of a scene, for the show alone: a sheet of mud and turf over a height, with water where it is low. A real place has its own land."""
import math
import numpy as np
from scenekit import Mesh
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


def green(d, f, n, half, seed, kinds=('fern', 'leafy', 'shrub'), clear=(), wet=(-.35, .8), tall=(.5, 1.5), min_r=0.):
    """Rows for what grows by itself: the game's own plants, at the water's edge and in the lee of things."""
    g = np.random.default_rng(seed); k = 0
    for _ in range(n*30):
        if k >= n: break
        x, y = g.uniform(-half, half, 2); z = float(f(np.array([[x]]), np.array([[y]]))[0, 0])
        if not wet[0] < z < wet[1] or math.hypot(x, y) < min_r or any(a-r < x < c+r and b-r < y < e+r for a, b, c, e, r in clear): continue
        k += 1; d.plants.append(dict(id=f'{d.name}-plant-{k}', kind=kinds[int(g.integers(len(kinds)))], at=[round(x, 2), round(y, 2), round(z-.03, 2)], tall=round(float(g.uniform(*tall)), 2)))
def trees(d, spots, f, tall=(8, 13), seed=3):
    g = np.random.default_rng(seed)
    for i, (x, y) in enumerate(spots): d.trees.append((x, y, float(f(np.array([[x]]), np.array([[y]]))[0, 0]), float(g.uniform(*tall))))


def swamp_trees(d, seed=2):
    """Likenesses of the game's swamp trees for our pictures: a flared foot, a bent stem, hanging crowns. Never exported."""
    from lite import cover, craft
    import dress
    m = Mesh(); g = np.random.default_rng(seed)
    for x, y, z, h in d.trees:
        b = g.uniform(-.8, .8, 2); P = [(x+b[0]*math.sin(t*2.2), y+b[1]*math.sin(t*2.6), z-.4+h*t) for t in np.linspace(0, 1, 9)]; dress.limb(m, P, [h*.075, h*.040, h*.030, h*.024, h*.012], 8, (.62, .60, .54))
        for i in range(7): a = i*.9+g.uniform(0, .5); q = np.array(P[3]); dress.limb(m, [q*0+(x+math.cos(a)*r*h*.13, y+math.sin(a)*r*h*.13, z+(1-r)**2*h*.22-.25) for r in (0, .4, .75, 1.1)], [h*.030, h*.018, h*.008], 5, (.58, .56, .50))
        for i in range(9):
            a = i*.72+g.uniform(0, .6); t = g.uniform(.55, .98); p = np.array(P[int(t*8)]); L = h*g.uniform(.16, .30); e = p+[math.cos(a)*L, math.sin(a)*L, h*g.uniform(.0, .12)]; dress.limb(m, [p, (p+e)/2+[0, 0, .3], e], [h*.012, h*.004], 4, (.6, .58, .52))
            for k in range(9):
                c = e+g.normal(0, 1, 3)*[h*.075, h*.075, h*.035]; s = h*g.uniform(.10, .17); u = g.uniform(0, 6.3); U = np.array([math.cos(u), math.sin(u), g.uniform(-.3, .3)])*s; V = np.array([-math.sin(u)*g.uniform(.4, 1), math.cos(u)*g.uniform(.4, 1), g.uniform(-.5, .5)])*s; cell = int(g.integers(4)); u0, v0 = cell/4, .5; m.quad('iwleaf', c-U-V, c+U-V, c+U+V, c-U+V, [(u0, v0), (u0+.25, v0), (u0+.25, 1.), (u0, 1.)], g.uniform(.7, 1.15)*np.array([.85, 1, .75]))
            cover.moss(m, [e+[g.normal(0, .5), g.normal(0, .5), -.1] for _ in range(4)], 'iwmoss', seed=i, long=(.8, 2.2), wide=(.3, .6))
    return m

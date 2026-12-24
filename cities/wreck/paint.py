"""The wreck's sheets: her planking, her lining, sacking with rope, iron, and one cut-out sheet of what grew on her.

    python cities/wreck/paint.py            # maps/*.png, about half a minute
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1]/'kits/core'))
from sheets import wood, fibre, metal, field      # noqa: E402
MAPS = HERE/'maps'
HULL = wood.Wood(base=(92, 80, 62), grey=.55, smoke=.18, wear=.25, checks=.9, knots=4, tool='adze', moss=.45, depth=1.15, seed=33)
LINING = wood.Wood(base=(84, 60, 40), grey=.12, smoke=.35, wear=.2, checks=.7, knots=5, tool='sawn', moss=.12, depth=1.1, seed=67)
SACK = fibre.Fibre(straw=(128, 104, 70), cane=(104, 84, 58), rope=(112, 96, 70), dark=(38, 30, 22), age=.35, wet=.55, weave='plain', strand=.012, lay=.06, depth=1.1, seed=5)
IRON = metal.of(metal.IRON, rust=.9, rub=.05, pits=.8, gloss=.35, seed=9)
CELL = dict(shoots=(0, .5, .5, 1), barnacle=(.5, .5, 1, 1), sail=(0, 0, .5, .5), weed=(.5, 0, 1, .5))        # u0 v0 u1 v1, v up


def lin(c): return (np.asarray(c, 'f4')/255)**2.2


def blades(n, count, colour, tip, seed, wide, curl, long=(.55, 1.)):
    """Long thin blades hanging from the cell's top edge."""
    g = np.random.default_rng(seed); C = np.zeros((n, n, 3), 'f4'); A = np.zeros((n, n), 'f4'); Z = np.zeros((n, n), 'f4'); y = np.arange(n)
    for i in range(count):
        q = g.uniform(*long)*n; t = np.clip(y/q, 0, 1); x = g.uniform(.06, .94)*n+curl*n*(t**1.6)*g.normal()+.012*n*np.sin(t*g.uniform(4, 9)+g.uniform(0, 6)); w = wide*g.uniform(.6, 1.25)*np.clip(1.02-t, 0, 1)**.45; k = g.uniform(.72, 1.08)
        for r in range(int(q)):
            a, b = int(max(0, np.floor(x[r]-w[r]))), int(min(n-1, np.ceil(x[r]+w[r])))
            if b <= a: continue
            d = (np.arange(a, b+1)-x[r])/max(w[r], .5); on = np.clip(1.25-np.abs(d), 0, 1)
            c = (lin(colour)*(1-t[r])+lin(tip)*t[r])*k*(1-.35*np.abs(d))[:, None]
            C[r, a:b+1] = C[r, a:b+1]*(1-on[:, None])+c*on[:, None]; A[r, a:b+1] = np.maximum(A[r, a:b+1], on); Z[r, a:b+1] = np.where(on > .3, .002*(1-d*d)+.0004*(i % 5), Z[r, a:b+1])
    return C, A, Z


def growth(n=1024):
    m = n//2; g = np.random.default_rng(4)
    S = blades(m, 74, (226, 220, 188), (214, 222, 170), 1, 3.1, .055)
    W = blades(m, 34, (58, 66, 30), (92, 84, 34), 2, 11, .10, (.6, 1.))
    # barnacles: cones of many sizes crowded in clumps, open at the top
    yy, xx = np.mgrid[:m, :m]; Cb = np.zeros((m, m, 3), 'f4'); Ab = np.zeros((m, m), 'f4'); Zb = np.zeros((m, m), 'f4')
    P = []
    for _ in range(9): c = g.uniform(.2, .8, 2)*m; P += [(*(c+g.normal(0, .085*m, 2)), g.uniform(5, 17)) for _ in range(34)]
    for x, y, r in sorted(P, key=lambda p: p[2]):
        if not (r*1.2 < x < m-r*1.2 and r*1.2 < y < m-r*1.2): continue
        a, b = slice(int(y-r-2), int(y+r+3)), slice(int(x-r-2), int(x+r+3)); d = np.hypot(yy[a, b]-y, xx[a, b]-x)/r*(1+.07*np.sin(9*np.arctan2(yy[a, b]-y, xx[a, b]-x)+x)); on = d < 1
        rim = np.clip(1-np.abs(d-.42)/.58, 0, 1); hole = d < .3; k = g.uniform(.7, 1.05); ribs = .86+.14*np.cos(11*np.arctan2(yy[a, b]-y, xx[a, b]-x)+x)
        c = lin((168, 158, 134))*(k*(.35+.65*rim)*ribs)[..., None]; c[hole] = lin((34, 30, 26))
        Cb[a, b][on] = c[on]; Ab[a, b][on] = 1; Zb[a, b] = np.where(on, r*.00095*rim*(1-.7*hole)+.004, Zb[a, b])
    # the sail: rotted canvas, its foot in ribbons, seams across it
    f = field.noise(11, 2, 60, 1.4, shape=(m, m)); f = (f-f.min())/(f.max()-f.min()); v = yy/m; weave = .93+.07*np.sin(xx*1.7)*np.sin(yy*1.7); seam = np.exp(-(((xx/m*4) % 1-.5)/.02)**2)
    edge = .62+.34*np.interp(np.arange(m), np.linspace(0, m, 23), g.uniform(-1, 1, 23)); hole = ndi.gaussian_filter(g.normal(size=(m, m)), 16); hole = hole/hole.std()
    As = ((v < edge[None]) & ~((hole > 1.75) & (v > .16))).astype('f4'); Cs = lin((150, 138, 108))*((.55+.5*f)*weave*(1-.3*seam)*(1-.45*np.clip(v-.45, 0, 1)))[..., None]; Zs = .0012*weave+.0025*seam+.004*f
    q = lambda a, b, c, d: np.concatenate([np.concatenate([a, b], 1), np.concatenate([c, d], 1)])
    C, A, Z = (q(S[i], (Cb, Ab, Zb)[i], (Cs, As, Zs)[i], W[i]) for i in range(3))
    # colour bled under the cut, so no pale or black rim shows
    i = ndi.distance_transform_edt(A < .5, return_distances=False, return_indices=True); C = C[tuple(i)]
    return C, Z, np.full((n, n), .12, 'f4'), 1., A


def one(k):
    if k == 'hull': r = wood.timber(HULL)
    if k == 'lining': r = wood.timber(LINING)
    if k == 'sack': r = fibre.fibre(SACK)
    if k == 'iron': r = metal.pair(IRON, metal.LEAD)
    if k == 'growth': r = growth()
    if k == 'gleam': n = 64; v = np.abs(np.linspace(-1, 1, n))[:, None]*np.ones(n); c = lin((120, 168, 140))*np.clip(1.1-v**2, 0, 1)[..., None]; field.save(MAPS, k, c*.4, np.zeros((n, n), 'f4'), np.zeros((n, n), 'f4'), 1., glow=c); (MAPS/f'{k}_d.png').replace(MAPS/f'{k}.png'); return k
    field.save(MAPS, k, *r[:4], alpha=r[4] if len(r) > 4 else None); (MAPS/f'{k}_d.png').replace(MAPS/f'{k}.png'); return k


if __name__ == '__main__':
    MAPS.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as p: print(*p.map(one, sys.argv[1:] or ('hull', 'lining', 'sack', 'iron', 'growth', 'gleam')))

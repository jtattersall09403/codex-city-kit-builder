"""The hill under the fort: the game's own relief inside our box, cut and stepped for the bluff, the road and the quay; Thorn's published land outside it."""
import json
from functools import lru_cache
import numpy as np
import shapely as sh
from scipy.ndimage import map_coordinates
from kit import *
import bluff


@lru_cache(1)
def thorn():
    A = json.loads((THORN/'terrain/trial.json').read_text())['anchor_units']; d = np.load(THORN/'draft/land.npz'); return (d['x']-A[0])/70, (d['y']-A[1])/70, d['z']/70


@lru_cache(1)
def raw():
    from ground import relief
    r = relief(); return r.east, r.north, r.z/70


@lru_cache(1)
def land():
    e, n, t = thorn(); z = raw()[2]; X, Y = np.meshgrid(e, n); near = (X > BOX[0]-20) & (X < BOX[2]+20) & (Y > BOX[1]-20) & (Y < BOX[3]+20); r, c = np.where(near); s = np.s_[r.min():r.max()+1, c.min():c.max()+1]; X, Y, q = X[s], Y[s], z[s].copy()
    f = sh.distance(sh.box(X0-1, Y0-1, X1+1, Y1+1), sh.points(X, Y)); k = np.clip((20-f)/9., 0, 1); q = q+(Z-.05-q)*k*k*(3-2*k); q = bluff.ground(X, Y, q)
    inside = np.minimum.reduce([X-BOX[0], BOX[2]-X, Y-BOX[1], BOX[3]-Y]); w = np.clip(inside/5., 0, 1); out = t.copy(); out[s] = t[s]*(1-w)+q*w; return e, n, out


def height(x, y):
    e, n, z = land(); x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return map_coordinates(z, [((y-n[0])/(n[1]-n[0])).ravel(), ((x-e[0])/(e[1]-e[0])).ravel()], order=1, mode='nearest').reshape(x.shape)


def tint(X, Y, z):
    """The preview's ground: the jungle's floor of moss and fallen leaf, with earth where feet, hooves and rain keep it open."""
    from scipy.ndimage import gaussian_filter
    r = np.random.default_rng(8); f = lambda s: (lambda n: n/n.std())(gaussian_filter(r.normal(size=z.shape), s)); a, b = f(3), f(12); wet = np.interp(z, [-.5, .2, 1.4, 6, 14], [1., .85, .35, .1, 0.]); k = np.clip(.80+.07*a+.09*b-.20*wet, .4, 1.1); g = k[..., None]*(np.array([1., 1., 1.])+np.clip(b, -1.5, 1.5)[..., None]*[.10, .0, -.05]-wet[..., None]*[.14, .0, .02]); w = bare(X, Y)
    litter = np.clip(.5+.45*b+.30*a, 0, 1)[..., None]; g = g*(np.array([.66, .66, .50])*(1-litter)+np.array([.60, .47, .40])*litter); w = np.clip(w*(1+.35*a)+.10*np.clip(a, 0, 2), 0, 1)[..., None]; return g*(1-w)+k[..., None]*np.array([.84, .66, .58])*w


PATHS = [[(-216.5, -31.), (-214.8, -26.5), (-217., -22.6)]]          # where the watch walks outside its walls


def bare(X, Y):
    """0 grass to 1 trodden earth."""
    P = sh.points(X, Y); d = lambda l: sh.distance(sh.LineString(l), P); c = lambda e, a, b: np.clip((b-e)/(b-a), 0, 1); w = np.maximum(c(d(bluff.ROAD), 2.0, 3.8), c(d(bluff.TOLL), 2.0, 3.8)); w = np.maximum(w, c(sh.distance(sh.box(-224.5, -41, -215, -29), P), .3, 2.5)); w = np.maximum(w, c(sh.distance(sh.box(-271.5, -40, -265, -29), P), 0, 2.4))
    for l in PATHS: w = np.maximum(w, .85*c(d(l), .4, 1.5))
    return np.maximum(w, .75*c(sh.distance(sh.box(X0-.4, Y0-.4, X1+.4, Y1+.4), P), 0, 1.8))


def landmesh():
    x, y, z = land(); m = mesh.Mesh(); X, Y = np.meshgrid(x, y); P = np.stack([X, Y, z], -1); m.grid('land', P, P[..., :2]/6., tint(X, Y, z), True, True); w = 900.; m.quad('water', (-w, -w, 0), (w, -w, 0), (w, w, 0), (-w, w, 0)); return m

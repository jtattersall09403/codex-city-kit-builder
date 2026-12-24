"""The Pale Harvest's lines: one hull form, read by the outside and by the hold, so the two always agree.

Metres in the ship's own frame: x forward from midships, y to port, z up from the keel. She is 28 m long, 9 m in the beam
and 5.6 m deep: a rice freighter, nearly as round as a barrel. HEEL lays her over to port, the deep side of the slope.
"""
import math
import numpy as np

L, B, DECK, RAIL = 28., 9., 5.6, 1.0
HEEL = math.radians(8)
FLOOR = .95                 # the hold's floor over the keel
THICK = .28                 # planking, frame and lining together
BULK = -6.                  # the bulkhead between the hold and the after hold
DOOR = dict(x=7.0, wide=1.5, sill=2.95, high=1.9)       # the loading port in the starboard flank
H = L/2


def sheer(x):
    s = np.asarray(x, float)/H
    return np.where(s > 0, .75*np.abs(s)**2.2, .55*np.abs(s)**2)


def deck(x): return DECK+sheer(x)


def half(x, z):
    """Half breadth to the outside of the planking."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    s = np.clip(x/H, -1, 1)
    plan = np.where(s > 0, (1-np.abs(s)**2.7)**.6, 1-.30*np.abs(s)**2.3)
    t = np.clip(z/(DECK+.4), 0, 1.6)
    low = np.clip(1-t/.52, 0, 1)
    f = (1-low**2.5)**.55*(1-.10*np.clip((t-.55)/.65, 0, 2)**1.6)
    sharp = 1+np.where(s > 0, 1.5*np.abs(s)**4, 1.1*np.abs(s)**3)      # the ends are finer below
    return B/2*plan*np.where(t < .55, f**sharp, f)


def rake(x, z):
    """The stem leans forward and the transom aft, more as they rise."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    s = x/H; t = z/DECK
    return x+np.where(s > 0, 1.7*np.clip(s, 0, 1)**6*(t-.5), -.7*np.clip(-s, 0, 1)**6*(t-.4))


def skin(x, z, side, off=0.):
    """A point of the planking; off metres outward (minus: into the ship), square to the plan and section."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); e = .05
    P = lambda a, b: np.stack([rake(a, b), side*half(a, b), b], -1)
    p = P(x, z)
    if np.ndim(off) == 0 and off == 0: return p
    n = np.cross(P(np.minimum(x+e, H), z)-P(np.maximum(x-e, -H), z), P(x, z+e)-P(x, np.maximum(z-e, 0)))*(-side)
    n = n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    n = np.where((n[..., 1:2]*side < 0), -n, n)
    return p+n*np.asarray(off, float)[..., None]


def heel(M):
    """Lay a mesh over by HEEL. Its boxes become hulls, since a box only turns about the upright."""
    c, s = math.cos(HEEL), math.sin(HEEL); R = np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    for mat, rows in M.parts.items(): M.parts[mat] = [(P@R.T, U, C, N@R.T) for P, U, C, N in rows]
    for x, y, z, w, d, h, a in M.boxes:
        u, v = np.array([math.cos(a), math.sin(a), 0])*w/2, np.array([-math.sin(a), math.cos(a), 0])*d/2
        M.hulls.append(np.array([[x, y, z]+i*u+j*v+[0, 0, k*h/2] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]))
    M.boxes = []; M.hulls = [np.asarray(h)@R.T for h in M.hulls]; return M


def lay(p):
    c, s = math.cos(HEEL), math.sin(HEEL); return np.asarray(p, float)@np.array([[1, 0, 0], [0, c, s], [0, -s, c]]).T

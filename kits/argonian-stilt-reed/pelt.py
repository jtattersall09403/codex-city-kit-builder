"""Skins that were worked: a spotted fur, tanned leather, and leather gone dark with use. One sheet, SrPelt, and the seams that join skins.

    PELT                         rows fur, tan, dark: for beasts.skin, beasts.pelt, weave.tube
    seam(m, A, B, N)             two edges that touch, sewn over with short stitches
    skullet(m, p, r, turn, k)    a small beast's skull with its sockets, to hang on a cord"""
import math

import numpy as np

import stock
from stock import BEAST, REED, V, Z, beasts, craft
from sheets import beast, field
from sheets.field import ease, mix
from sheets.masonry import lin

METRES = 2.
ROWS = dict(fur=(.002, .318), tan=(.322, .658), dark=(.662, .998))


def paint(n=1024):
    C, H, S = np.zeros((n, n, 3), 'f4'), np.zeros((n, n), 'f4'), np.zeros((n, n), 'f4')
    px = n/METRES
    N = lambda i, lo, hi, b=1., st=1.: field.noise(900+i, lo, hi, b, stretch=st, shape=(n, n))
    # fur: short hair that lies along u, parted in clumps; a dark back, pale flanks, spots as a fawn has
    i, j = (round(q*n) for q in ROWS["fur"])
    h = j-i
    hair, tuft, broad = N(1, 60, 500, .25, .12)[:h], N(2, 14, 110, .9, .22)[:h], N(3, 2, 12, 1.3)[:h]
    t = (np.arange(h)+.5)[:, None]/h
    c = mix(np.broadcast_to(lin((142, 104, 70)), (h, n, 3)), lin((70, 46, 30)), ease(t+.10*broad+.06*tuft, .55, .98))
    c = mix(c, lin((196, 158, 112)), .8*ease(.30-t+.09*broad+.05*tuft, 0, .22))
    from scipy.spatial import cKDTree
    g = np.random.default_rng(9)
    k = 120
    P = np.column_stack((g.random(k)*n, g.random(k)*h))
    R = g.uniform(.013, .027, k)*px
    Q = np.vstack([P, P+[n, 0], P-[n, 0]])
    y, x = np.mgrid[0:h, 0:n].astype('f4')
    d, e = cKDTree(Q).query(np.column_stack(((x+.9*hair+1.2*tuft).ravel(), ((y+.8*tuft)).ravel())))
    d, e = d.reshape(h, n), e.reshape(h, n) % k
    spot = ease(d/R[e], 1.12, .78)*(g.random(k) < .86)[e]
    halo = ease(d/R[e], 2.1, 1.2)*(1-spot)
    c = mix(c, c*.55, .55*halo)
    c = mix(c, lin((222, 200, 160)), .88*spot)
    c = c*np.clip(1+.05*hair+.10*tuft, .35, 1.6)[..., None]
    C[i:j], H[i:j], S[i:j] = c, .0004*hair+.0013*tuft+.002*broad, .10
    for name, base, blood, seed in (("tan", (140, 104, 72), (82, 46, 30), 31), ("dark", (88, 66, 50), (42, 29, 23), 44)):
        i, j = (round(q*n) for q in ROWS[name])
        C[i:j], H[i:j], S[i:j] = beast.rawhide((j-i, n), px*.62, base=base, blood=blood, seed=seed)
    return field.develop(C.clip(0, 1).astype('f4'), np.nan_to_num(H).astype('f4'), S.clip(0, 1).astype('f4'), METRES, 'wood', .8)


stock.PAINT["SrPelt"] = (paint, METRES)
stock.LOOKS["SrPelt"] = dict(gloss=24, spec=.22, solid="cloth")
stock.mesh.TILE["SrPelt"] = METRES
PELT = craft.Stock("SrPelt", ROWS, METRES, "cloth")


def seam(m, A, B, N, r=.006, every=.055, across=.030, col=.62, seed=0, sides=3, stock=REED, row="rope", plain=False):
    """Two edges that touch, or one line given twice, sewn over: short stitches set square to the seam, each a raised bar that goes down into the skin at both ends, no two alike.
    A, B: points along each edge, in the same order; N: which way is out, one vector or one a point. plain: an arch of three points, for a long seam seen from across a room."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    M = (A+B)/2
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(M, axis=0), axis=1))]
    n = int(d[-1]/every)
    if n < 1:
        return
    N = np.broadcast_to(np.asarray(N, float), A.shape)
    g = np.random.default_rng(abs(int(seed))+7)
    s = (np.arange(n)+.5)/n*d[-1]+g.uniform(-.2, .2, n)*every
    at = lambda Q: np.stack([np.interp(s, d, Q[:, k]) for k in range(3)], -1)
    a, b, o = at(A), at(B), at(N)
    way = np.gradient(M, axis=0)
    way = at(way/np.maximum(np.linalg.norm(way, axis=1), 1e-9)[:, None])
    for p, q, f, w in zip(a, b, o, way):
        f = f/np.linalg.norm(f)
        x = np.cross(f, w)
        x /= max(np.linalg.norm(x), 1e-9)
        x = x if (q-p) @ x >= -1e-6 else -x
        L = across*g.uniform(.8, 1.3)
        k = w*L*g.uniform(-.30, .45)
        p, q = p-x*L-k, q+x*L+k
        t = r*g.uniform(.85, 1.15)
        craft.rope(m, [p-f*t*1.1, (p+q)/2+f*t*2.1, q-f*t*1.1] if plain else [p-f*t*1.2, p*.72+q*.28+f*t*1.9, p*.28+q*.72+f*t*1.9, q-f*t*1.2], t, stock, row, sides=sides, tail=False, col=np.asarray(col)*g.uniform(.75, 1.15))


def skullet(m, p, r, turn=0., k=0, col=1., tris=300):
    """A small beast's skull hung by its crown at p, looking along (cos turn, sin turn): a round case, a short snout, sockets one can look into, a row of teeth. r: half its width."""
    g = np.random.default_rng(k % 4+3)
    long = (1.15, .80, 1.45, 1.0)[k % 4]
    eye = g.uniform(.34, .42)

    def space(P):
        from lite.hollow import any_of
        q = P/r
        case = np.linalg.norm(q/np.array([1.12, 1., 1.02]), axis=-1)-1.
        lid = [((.55, s*.18, -.35), (.62+long, s*.10, -.86), .52, .26) for s in (-1, 1)]+[((.55, s*.62, .18), (.95, s*.50, .30), .22, .20) for s in (-1, 1)]+[((.30, s*.86, -.30), (.85, s*.58, -.52), .19, .15) for s in (-1, 1)]
        teeth = [((.62+long*t, s*(.34-.10*t), -.72-.28*t), (.62+long*t, s*(.34-.10*t), -1.28-.25*t), .13, .03) for t in (.15, .5, .85) for s in (-1, 1)]
        d = any_of(case, beasts.capsules(q, lid, .14), soft=.16)
        d = np.minimum(d, beasts.capsules(q, teeth, .05))
        for s in (-1, 1):
            d = np.maximum(d, -(np.linalg.norm((q-np.array([.92, s*.50, -.06]))*[.72, 1., 1.], axis=-1)-eye))
            d = np.maximum(d, -(np.linalg.norm((q-np.array([.70+long, s*.11, -.62]))*[.8, 1.5, 1.], axis=-1)-.15))
        return d*r
    c, s = math.cos(turn), math.sin(turn)
    lo, hi = np.array([-1.25, -1.2, -1.75])*r, np.array([1.1+long, 1.2, 1.2])*r
    beasts.carved(m, space, lo, hi, r*.13, tris, BEAST, "bone", (1, 0, 0), np.array([.94, .86, .70])*col, at=(np.asarray(p, float)-Z*r*1.0, np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])), deep=r*.30, dark=.88, sharp=.35, seed=k, size=.6)

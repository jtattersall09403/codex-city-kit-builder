"""The countries of rock, and the standard pieces that snap together.

    C = deep.JUNGLE                                     # or LIME, SEA, BURN, SILT: how it breaks, its sheets, its colours
    H = hollow.Hollow(lo, hi, C.rock(seed=4)); ...      # carve any plan
    V = H.cut(26000); space.shell("Name", V, *C.sheets, colour=C.colour(V, wet=-.3))
    M = deep.run(C, 8., "walk", turn=45, rise=1.)       # or a piece of the set, its ends the ring that all of that width share
    M = deep.fork(C, "walk"), deep.end(C, "walk"), deep.chamber(C, 9., 7., 5., ways=[("w", "walk"), ("e", "wide")])
"""
from dataclasses import dataclass, field, replace
import math

import numpy as np

import stock
from stock import ASH, BURN, FLOW, JUNGLE as J_, LIME as L_, LOAM, SEA as S_, SHINGLE, SILT as C_, VEIN, ease
from lite import hollow
from lite.hollow import Hollow, Rock, noise


@dataclass(frozen=True)
class Country:
    face: str
    floor: str
    breaks: Rock
    tint: tuple = (1., 1., 1.)
    moss: tuple = (1., 1., 1.)              # what lies on ledges and tops multiplies by this
    mossy: float = 0.
    band: tuple = ()                        # ((height of one stripe, colour), ...): stripes that run level through every wall
    light: float = 1.
    drip: str = FLOW

    @property
    def sheets(self):
        return self.face, self.floor, self.drip

    def rock(self, **k):
        return replace(self.breaks, **k)

    def colour(self, V, wet=None, green=1., low=.30):
        """Colours at the corners of a cut: the light a hollow lets in, damp under `wet`, moss on what looks up."""
        t = V.tone(wet=wet, low=low)*self.light
        n = noise(V.V[None], 61, 3.4, 3)[0]
        c = t[:, None]*np.asarray(self.tint)
        up = self.mossy*green*ease(V.N[:, 2]+.35*n, .15, .75)*ease(V.up, .0, .5)*(1-ease(V.deep, .35, .8))
        c = c*(1+up[:, None]*(np.asarray(self.moss)-1))
        for every, col in self.band:
            k = ease(np.sin((V.V[:, 2]+.35*noise(V.V[None], 63, 6., 2)[0])*math.tau/every+every*3), .55, .8)*(V.N[:, 2] < .8)
            c = c*(1+k[:, None]*(np.asarray(col)-1))
        q = ease(noise(V.V[None], 67, 7., 2)[0], .1, .9)[:, None]
        return np.clip(c*(1+q*np.array([.10, .02, -.10])), 0, 1.6)


JUNGLE = Country(J_, LOAM, Rock(beds=(.5, 1.7), block=(3., 9.), out=1.25, whole=.45), tint=(1.16, 1.08, .94), moss=(.80, 1.18, .50), mossy=.95, light=1.12)
LIME = Country(L_, SHINGLE, Rock(beds=(.6, 2.2), block=(2.4, 7.), out=1.0, whole=.60, round=.26, rough=.20), tint=(1.10, 1.06, .96), moss=(.86, 1.0, .66), mossy=.45, light=1.08)
SEA = Country(S_, SHINGLE, Rock(beds=(.5, 1.5), block=(1.8, 5.5), out=1.35, whole=.30, round=.18, lost=.14, dip=(.10, -.06)), tint=(1.06, 1.08, 1.04), moss=(.78, .86, .50), mossy=.6, light=1.15)
BURNT = Country(BURN, ASH, Rock.soft(beds=(.22, .8), out=.55, join=.16, rough=.20, sway=1.1), tint=(1.25, 1.08, 1.0), light=1.25, band=((2.9, (1.7, 1.02, .62)), (4.7, (1.5, .72, .52))))
CLAY = Country(C_, ASH, Rock.soft(), tint=(1.08, 1.02, .95), light=1.05, band=((1.9, (1.22, 1.12, .95)), (3.1, (.74, .72, .72))))
COUNTRIES = dict(jungle=JUNGLE, lime=LIME, sea=SEA, burnt=BURNT, clay=CLAY)


# ---------------------------------------------------------------- the set that snaps: lengths 4 and 8, turns 0, 45 and 90, rises 0 and 2 (a slope of rock steps)
def _arc(length, turn, rise):
    n = max(3, int(length/2)+1)
    t = np.linspace(0, 1, n)
    if not turn:
        return np.column_stack((t*length, 0*t, rise*ease(t))), (1., 0.)
    a = math.radians(turn)
    r = length/abs(a)
    s = math.copysign(1, a)
    return np.column_stack((r*np.sin(abs(a)*t), s*r*(1-np.cos(abs(a)*t)), rise*ease(t))), (math.cos(a), math.sin(a))


def _piece(C, H, tris, wet=None):
    V = H.cut(tris)
    return V.meshes(*C.sheets, colour=C.colour(V, wet), cell=None)[(0, 0)]


def _box(P, size, more=3.2):
    w, h = max((hollow.WAYS[s] for s in ([size] if isinstance(size, str) else size)))
    lo, hi = P.min(0), P.max(0)
    return lo-(w/2+more, w/2+more, 2.2), hi+(w/2+more, w/2+more, h+more)


def run(C, length=8., size="walk", turn=0, rise=0., seed=1, wet=None):
    """A stretch of passage from (0, 0, 0) along +x. Its two ends are the shared ring of its width. 5 seconds; about 90 triangles a square metre of its floor."""
    P, d = _arc(length, turn, rise)
    H = Hollow(*_box(P, size), C.rock(seed=seed))
    H.port(P[0], (-1, 0), size).port(P[-1], d, size).way(P, size)
    return _piece(C, H, int(length*{"crawl": 130, "walk": 170, "wide": 260, "great": 420}[size]), wet)


def fork(C, size="walk", side="walk", length=8., at=.5, turn=70, seed=1):
    """A passage with another leaving it to the left."""
    P, d = _arc(length, 0, 0.)
    a = math.radians(turn)
    q = P[0]+(P[-1]-P[0])*at
    e = q+np.array([math.cos(a), math.sin(a), 0])*(hollow.WAYS[size][0]/2+3.)
    lo, hi = _box(np.concatenate((P, [e])), size)
    H = Hollow(lo, hi, C.rock(seed=seed))
    H.port(P[0], (-1, 0), size).port(P[-1], d, size).port(e, (math.cos(a), math.sin(a)), side).way(P, size).way([q, (q+e)/2, e], side)
    return _piece(C, H, int((length+4)*210))


def end(C, size="walk", length=4., seed=1):
    """Where a passage gives out."""
    P, _ = _arc(length, 0, 0.)
    w, h = hollow.WAYS[size]
    H = Hollow(*_box(P, size), C.rock(seed=seed))
    H.port(P[0], (-1, 0), size).way(P, [size, size, (w*.6, h*.55)] if len(P) == 3 else size)
    return _piece(C, H, 700)


def chamber(C, long=9., wide=7., high=5., ways=(("w", "walk"), ("e", "walk")), shape="dome", seed=1, bed=None, wet=None, tris=None, skylight=0.):
    """A room with a way out of each side named: (n, e, s or w, a width of WAYS). skylight: how wide the hole in its roof is."""
    lo, hi = np.array([-long/2-4, -wide/2-4, -4.]), np.array([long/2+4, wide/2+4, high+(5 if skylight else 2.4)])
    H = Hollow(lo, hi, C.rock(seed=seed))
    D = dict(e=(1, 0), w=(-1, 0), n=(0, 1), s=(0, -1))
    for s, k in ways:
        d = np.array([*D[s], 0.])
        H.port(d*(long/2+2.6 if s in "ew" else wide/2+2.6), D[s], k)
    for s, k in ways:
        d = np.array([*D[s], 0.])
        H.way([d*(long/2+2.6 if s in "ew" else wide/2+2.6), d*(long/2-1 if s in "ew" else wide/2-1)], k)
    H.room((0, 0, 0), (long/2, wide/2), high, bed=bed, shape=getattr(Hollow, shape.upper()), seed=seed)
    if skylight:
        H.shaft((long*.08, wide*.06), skylight/2, high*.7, high+5., seed=seed)
    return _piece(C, H, tris or int(long*wide*70), wet)

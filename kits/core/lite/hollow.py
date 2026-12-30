"""Hollows: caves, drifts, sinkholes, burrows and holed cliffs, cut out of rock, clay or peat. Any kit's underground. Two ways, by what is dug:

**A block of living rock is carved**: beds, joints and lost blocks are in every wall. For a cavern, a cliff, a shaft, a ledge, whatever is seen whole.

    R = hollow.Rock(beds=(.5, 1.8), block=(3., 9.))            # how this country's rock breaks; Rock.soft() for clay, silt and peat
    H = hollow.Hollow((-20, -12, -4), (20, 12, 12), R)         # the block of rock, metres
    H.way([(-18, 0, 0), (-9, 2, 0), (0, 0, -1)], 'walk')       # a passage along the middle of its floor; widths: crawl, walk, wide, great, or (wide, high)
    H.room((8, 0, -1), (10, 8), 8., bed=lambda x, y: ...)      # a chamber; bed says how its floor lies (a pool, a river)
    H.shaft((8, 0), 5., 4., 14.)                               # up through the roof to the sky
    H.shelf([(2, 6, 1), (8, 7, 2)], 1.8)                       # a ledge on a wall, a bridge over a drop, a ramp: rock under it, headroom over it
    H.pillar(...), H.drape(...), H.block(...)                  # dripstone and fallen stone, grown into the rest
    H.port((-18, 0, 0), (-1, 0), 'walk')                       # an end that meets every other end of the same width: the same ring of points
    V = H.cut(24000)                                           # the surface, one side, facing the air
    for name, mesh in V.meshes(ROCK, FLOOR, cell=20.).items(): ...

One order of work: carve, add, carve again; each call acts on what stands. A cavern 60 m across: 25 seconds.

**An empty space is said and given its skin**: for a drift, a cell or a small room in clay, chalk or worked rock, in a second or two.

    d = hollow.any_of(hollow.way(P, [(0, -3, 0), (0, 3, -2)], 1.3, 2.6), hollow.room(P, (0, 0, 0), (6, 4, 3), .5))
    hollow.skin(m, 'rock', space, lo, hi, cell=.28, rough=.14)       # into a Mesh, seen from inside

`space(P)` gives metres to the edge of the empty space at each point, below nought inside it. Shapes: `room` (a rounded box), `way` (a passage along a
line, flat under foot), `ball`; joined by `any_of`, taken from each other by `less`, melted together with `soft` metres. The skin is cut off clean at the
planes of lo and hi, and roughness fades within `ease` metres of them, so every mouth of one shape meets every other. The same shapes carve a block of
rock: `H.air(lo, hi, lambda P: hollow.room(P, (0, 0, 0), (6, 4, 3)))`.

Earth, mud or clay that swells, with painted bands and a sheet that runs round it, inside or out, is `lite/clay.py`."""
from dataclasses import dataclass
import math

import numpy as np

from .rock import _noise

WAYS = dict(crawl=(1.7, 1.9), walk=(2.6, 2.9), wide=(4.8, 4.0), great=(9.6, 7.5))      # width, height in the clear
RING = 28                                    # points of a port's ring


@dataclass(frozen=True)
class Rock:
    beds: tuple = (.45, 1.7)                 # how thick its beds are
    block: tuple = (3., 9.)                  # how far apart its joints stand
    out: float = 1.2                         # metres between the block that stands out most and the one worn back most
    join: float = .40                        # how deep the joints are open
    rough: float = .16
    sway: float = 1.0                        # metres by which walls swell and draw in over 12 m
    round: float = .20                       # how worn the blocks' edges are
    lost: float = .10                        # share of blocks that have fallen out
    whole: float = .5                        # 1: a bed stands out all along, as a ledge; 0: block by block
    dip: tuple = (.03, -.02)
    turn: float = .5
    sag: float = .25
    seed: int = 1

    @staticmethod
    def soft(**k):
        """Clay, silt, peat, sand: thin beds that hardly stand out, no joints."""
        return Rock(**{**dict(beds=(.18, .7), block=(30., 60.), out=.34, join=.10, rough=.12, sway=.7, round=.10, lost=0., whole=1., sag=.4), **k})


def noise(P, seed, wave, octaves=3):
    return _noise(P, seed, wave, octaves).astype('f4')


def unit(v):
    v = np.asarray(v, float); return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def ease(a, lo=0., hi=1.):
    t = np.clip((a-lo)/(hi-lo), 0, 1); return t*t*(3-2*t)


def beds(P, R):
    """(own 0..1.5, join 0..1): how far each block is worn back, and how near an open joint."""
    g = np.random.default_rng(R.seed); n = 120; at = np.cumsum(g.uniform(*R.beds, n)); at = at-at[n//2]; W = noise(P, R.seed+1, 9., 2)*R.sag
    z = P[..., 2]+R.dip[0]*P[..., 0]+R.dip[1]*P[..., 1]+W; b = np.clip(np.searchsorted(at, z), 1, n-1); near = np.minimum(z-at[b-1], at[b]-z).astype('f4')
    c, s = math.cos(R.turn), math.sin(R.turn); u, v = P[..., 0]*c+P[..., 1]*s+.5*W, -P[..., 0]*s+P[..., 1]*c-.4*W; key = b.astype(np.int64)
    for q in (u, v):
        w = g.uniform(*R.block, n)[b].astype('f4'); t = (q+g.uniform(0, 9, n)[b].astype('f4'))/w; i = np.floor(t); f = t-i; near = np.minimum(near, np.minimum(f, 1-f)*w*1.25); key = key*1009+i.astype(np.int64)+500
    H = lambda m: ((np.sin((key % 1000003).astype('f8')*12.9898+m*78.233)*43758.5453) % 1).astype('f4')
    own = H(1)**1.3*(1-R.whole)+R.whole*(g.random(n)**1.2)[b].astype('f4'); own = np.where(H(2) < R.lost, 1.5, own)
    return own.astype('f4'), (np.clip(1-near/R.round, 0, 1)**2*np.clip(.35+1.2*noise(P, R.seed+3, 3.1, 2), .1, 1)).astype('f4')


def curve(pts, step=.3):
    """A smooth line through points, and where along the given points each stands (0..n-1)."""
    P = np.asarray(pts, float)
    if len(P) < 3: n = max(2, int(np.linalg.norm(P[-1]-P[0])/step)); t = np.linspace(0, len(P)-1, n); return P[0]+(P[-1]-P[0])*(t/max(len(P)-1, 1))[:, None], t
    from scipy.interpolate import PchipInterpolator, CubicSpline
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(4, int(d[-1]/step)); s = np.linspace(0, d[-1], n); xy = CubicSpline(d, P[:, :2], bc_type='natural')(s); z = PchipInterpolator(d, P[:, 2])(s)
    return np.column_stack((xy, z)), np.interp(s, d, np.arange(len(P)))


class Hollow:
    def __init__(self, lo, hi, rock=Rock(), h=.2):
        self.R, self.h = rock, h; self.ax = [np.arange(a, b+h, h, dtype='f4') for a, b in zip(lo, hi)]; self.P = np.stack(np.meshgrid(*self.ax, indexing='ij'), -1); self.o = np.array(lo, float); self.ports = []; self.marks = {}
        own, join = beds(self.P, rock); self.own = own
        self.D = rock.out*(own-.45)+rock.join*join*np.clip(.3+own, 0, 1)+rock.rough*noise(self.P, rock.seed+9, 1.6, 3)+.55*rock.sway*noise(self.P, rock.seed+5, 12., 2)      # how much farther the air goes, at every point
        self.E = .05*noise(self.P, rock.seed+12, 1.3, 2)+min(.10, .12*rock.out)*(own-.4)                                                                             # the same for a floor: low steps
        self.F = np.full(own.shape, 9., 'f4'); self.up = np.full(own.shape, 9., 'f4')              # F < 0: air. up: metres over the floor that a place belongs to

    def level(self, *spots):
        """Where furniture will stand: (x, y, radius) of floor laid smooth. Say it before what is carved there."""
        for x, y, r in spots: b = self._box((x-r, y-r, -99), (x+r, y+r, 99)); d = np.hypot(self.P[b][..., 0]-x, self.P[b][..., 1]-y)/r; self.E[b] = self.E[b]*ease(d, .8, 1.)
        return self

    def pad(self, x, y, r, z):
        """A flat place on the floor under a point, for furniture: radius r, blended into what is round it. Said last, before the cut."""
        i, j = (int(round((v-o)/self.h)) for v, o in zip((x, y), self.o)); c = self.F[i, j]; k = int((z-self.o[2])/self.h)
        while k > 0 and c[k] < 0: k -= 1
        z0 = self.o[2]+self.h*(k+c[k]/max(c[k]-c[k+1], 1e-3)); b = self._box((x-r, y-r, z0-1.1), (x+r, y+r, z0+1.6)); P = self.P[b]; w = (1-ease(np.hypot(P[..., 0]-x, P[..., 1]-y)/r, .72, 1.))*(1-ease(np.abs(P[..., 2]-z0-.2), .9, 1.3))
        self.F[b] = (self.F[b]*(1-w)+(z0-P[..., 2])*w).astype('f4'); self.up[b] = np.where(w > .3, np.abs(P[..., 2]-z0), self.up[b]).astype('f4'); return self

    # ---- pieces of the grid
    def _box(self, lo, hi):
        i = [slice(max(0, int(math.floor((a-o)/self.h))), min(len(x), int(math.ceil((b-o)/self.h))+1)) for a, b, o, x in zip(lo, hi, self.o, self.ax)]; return tuple(i)

    def _still(self, P):
        """0 at a port, 1 from 1.5 m off it: rock is quiet where two pieces meet."""
        k = np.ones(P.shape[:-1], 'f4')
        for c, d, w, z in self.ports:
            q = P-c; along = np.abs(q[..., 0]*d[0]+q[..., 1]*d[1]); side = np.abs(q[..., 0]*d[1]-q[..., 1]*d[0]); k = np.minimum(k, np.where((side < w) & (np.abs(q[..., 2]-z/2) < z), ease(along, .15, 1.7), 1.))
        return k.astype('f4')

    def _carve(self, b, wall, foot, rough=1., floor=1.):
        """Air where wall < 0 and above foot. rough: how strongly the rock's own breaks show."""
        P = self.P[b]; k = self._still(P)*rough; z = P[..., 2]; low = ease(z-foot, .0, .9)*.65+.35             # near a floor blocks have been worn away, or a walker trips
        A = np.maximum(wall-k*low*self.D[b], foot-z-k*floor*self.E[b]).astype('f4'); self.F[b] = np.minimum(self.F[b], A); inside = wall < .8; self.up[b] = np.where(inside, np.minimum(np.where(z-foot > -.6, z-foot, 9.), self.up[b]), self.up[b]).astype('f4')

    # ---- what carves
    def port(self, at, out, size='walk'):
        """An end cut square, for the next piece: `out` points away from this one. Say every port before what it belongs to."""
        w, z = WAYS[size] if isinstance(size, str) else size; self.ports.append((np.asarray(at, float), unit(np.asarray(out, float)[:2]), w, z)); return self

    def way(self, pts, size='walk', high=None, rough=1., square=2.6):
        """A passage along points on the middle of its floor. size: a word of WAYS, (wide, high), or one of these for each point."""
        C, t = curve(pts); S = [WAYS[s] if isinstance(s, str) else s for s in (size if isinstance(size, list) else [size]*len(pts))]; w, z = (np.interp(t, range(len(S)), [s[i] for s in S]) for i in (0, 1)); m = max(w.max(), 2.)/2+1.6
        for c, d, *_ in self.ports:                                      # the way runs on past its port, so the cut there is clean
            for e in (0, -1):
                if np.linalg.norm(C[e]-c) < .3: x = C[e]+np.r_[d, 0]*np.array([.4, .8, 1.2])[:, None]; C = np.concatenate((x[::-1], C) if e == 0 else (C, x)); w = np.r_[[w[0]]*3, w] if e == 0 else np.r_[w, [w[-1]]*3]; z = np.r_[[z[0]]*3, z] if e == 0 else np.r_[z, [z[-1]]*3]
        from scipy.spatial import cKDTree
        for a in range(0, len(C), 24):                                   # by lengths, so that a long way does not ask the whole block
            q = slice(max(0, a-1), min(len(C), a+26)); c, W, Z = C[q], w[q], z[q]; b = self._box(c.min(0)-(m, m, 1.2), c.max(0)+(m, m, Z.max()+1.6)); P = self.P[b]
            if not P.size: continue
            i = cKDTree(c*(1, 1, .7)).query(P.reshape(-1, 3)*(1, 1, .7), workers=-1)[1].reshape(P.shape[:3]); s = np.hypot(P[..., 0]-c[i, 0], P[..., 1]-c[i, 1])/(W[i]/2); foot = c[i, 2]; v = (P[..., 2]-foot-Z[i]*.42)/(Z[i]*.58); v = np.where(v < 0, v*.72, v)
            wall = np.where(self._elsewhere(i, a, len(c), len(C)), 9., ((s**square+np.abs(v)**square)**(1/square)-1)*np.minimum(W[i], Z[i])/2).astype('f4'); self._carve(b, wall, foot+.10*np.clip(s-.55, 0, 1), rough)
        return self

    @staticmethod
    def _elsewhere(i, a, n, whole):
        """Points whose nearest place on the line is where one length of it was cut off: the next length has them. Left in, each length rounds off its end at one height, and a stair gets a step as high as half its width falls."""
        return (i == 0) & (a > 0) | (i == n-1) & (a+26 < whole)

    DOME = ((0, 1.), (.30, .99), (.50, .93), (.68, .80), (.82, .62), (.93, .38), (1., .0)); LOW = ((0, 1.), (.45, .99), (.72, .93), (.88, .76), (1., .0)); BELL = ((0, 1.), (.25, .94), (.5, .74), (.72, .56), (.9, .40), (1., .0)); JAR = ((0, .8), (.2, .95), (.45, 1.), (.7, .82), (.88, .5), (1., .0))

    def room(self, at, half, high, bed=None, shape=DOME, turn=0., bays=.07, rough=1., seed=0, roof=1.):
        """A chamber: half its length and breadth, its height in the clear. roof: how strongly the rock's own breaks show overhead, less for a low roof of thin beds, or a lost bed reads as a hole. bed(x, y): the height of its floor; none, and it is level at at[2]."""
        x, y, z0 = at; r = max(half)*(1+2*bays)+1.8; b = self._box((x-r, y-r, z0-9), (x+r, y+r, z0+high+1.8)); P = self.P[b]; X, Y = P[..., 0]-x, P[..., 1]-y; c, s = math.cos(turn), math.sin(turn); u, v = X*c+Y*s, -X*s+Y*c; a = np.arctan2(v, u)
        R = (1/np.sqrt((np.cos(a)/half[0])**2+(np.sin(a)/half[1])**2)*(1+bays*(np.sin(3*a+seed)+.7*np.sin(5*a+2.1*seed+1)+.4*np.sin(8*a+3.7*seed)))).astype('f4')
        zs, f = np.array(shape, float).T; zs = np.r_[-9., zs*high, high*1.25]; f = np.r_[f[0], f, -.35]; q = P[..., 2]-z0+.07*high*noise(P, self.R.seed+31+seed, high*1.1+2, 2)
        far = np.hypot(u, v)-R*np.interp(q, zs, f).astype('f4'); far = far/np.sqrt(1+(R*np.interp(q, (zs[1:]+zs[:-1])/2, np.diff(f)/np.diff(zs)))**2); self._carve(b, far.astype('f4'), np.asarray(bed(P[..., 0], P[..., 1]) if bed else z0, 'f4'), rough*(1-(1-roof)*ease(q, .62*high, .92*high))); return self

    def shaft(self, at, r, z0, z1, rough=1., flare=.15, seed=0):
        """Straight up from z0 to z1, through the roof of whatever lies under it. r: a number, or its radius at the foot and at the head. flare: how much wider it is at both ends."""
        r0, r1 = (r, r) if np.isscalar(r) else r; m = max(r0, r1)*(1+flare)+2.; b = self._box((at[0]-m, at[1]-m, z0-.3), (at[0]+m, at[1]+m, z1+.4)); P = self.P[b]; X, Y = P[..., 0]-at[0], P[..., 1]-at[1]; a = np.arctan2(Y, X); t = np.clip((P[..., 2]-z0)/(z1-z0), 0, 1)
        R = (r0+(r1-r0)*t)*(1+flare*np.abs(2*t-1)**2)*(1+.06*np.sin(3*a+seed)+.05*np.sin(5*a+1+seed)); wall = np.maximum(np.hypot(X, Y)-R, z0-.2-P[..., 2]); self._carve(b, wall.astype('f4'), np.float32(z0-3.), rough); return self

    def sky(self, height):
        """Everything over height(x, y) is open air: the land outside. height: a function of the plan, or a level."""
        X, Y, Z = (self.P[..., i] for i in range(3)); g = np.asarray(height(X[..., 0], Y[..., 0]), 'f4')+np.zeros(X.shape[:2], 'f4'); s = np.sqrt(1+sum(np.gradient(g, self.h, axis=i)**2 for i in (0, 1))); A = ((g[..., None]-Z)/s[..., None]).astype('f4'); steep = ease(s, 1.15, 2.2)[..., None]
        self.F = np.minimum(self.F, A-self._still(self.P)*(steep*self.D+(1-steep)*self.E)).astype('f4'); self.up = np.where(steep < .5, np.minimum(self.up, np.abs(Z-g[..., None])), self.up).astype('f4'); return self

    def cliff(self, front, top, foot, lean=.06, rough=1.):
        """A cliff: rock where y > front(x), up to top(x, y), with the ground at foot(x, y) before it. lean: how far it draws back for each metre up."""
        X, Y, Z = (self.P[..., i] for i in range(3)); f = np.asarray(foot(X[..., 0], Y[..., 0]), 'f4')[..., None]; t = np.asarray(top(X[..., 0], Y[..., 0]), 'f4')[..., None]; y = np.asarray(front(X[..., 0]), 'f4')[..., None]+lean*(Z-f); k = rough*self._still(self.P)
        rock = np.maximum(y-Y+k*self.D*np.clip(.35+.65*ease(Z-f, 0, .9), 0, 1), Z-t+k*self.E); self.F = np.minimum(self.F, np.maximum(-rock, f-Z-self.E)).astype('f4')
        self.up = np.minimum(self.up, np.where(Y < y, np.abs(Z-f), np.abs(Z-t))).astype('f4'); return self

    # ---- what adds stone
    def _add(self, b, inside, top=None):
        """Stone where inside < 0."""
        self.F[b] = np.maximum(self.F[b], -inside).astype('f4')
        if top is not None: self.up[b] = np.where(inside < 1.2, np.minimum(self.up[b], np.maximum(self.P[b][..., 2]-top, -.2)), self.up[b]).astype('f4')

    def shelf(self, pts, wide=1.8, thick=1.1, under=.55, head=2.5, arch=0., rough=.6):
        """A ledge along points on its walked middle. under: how much thinner it is at its edge; arch: a bridge, this much thicker at its two ends than in the middle.
        head: the clear height cut over it, 0 for none."""
        C, t = curve(pts); L = t/max(t[-1], 1e-6); from_ = arch*np.abs(2*L-1)**2.2; m = wide/2+2.4; from scipy.spatial import cKDTree
        for add in (True, False):
            if not add and not head: break
            for a in range(0, len(C), 24):
                q = slice(max(0, a-1), min(len(C), a+26)); c, T = C[q], thick+from_[q]; b = self._box(c.min(0)-(m, m, T.max()+1.), c.max(0)+(m, m, head+1.5)); P = self.P[b]
                if not P.size: continue
                i = cKDTree(c[:, :2]).query(P[..., :2].reshape(-1, 2), workers=-1)[1].reshape(P.shape[:3]) if len(c) > 1 else np.zeros(P.shape[:3], int); s = np.hypot(P[..., 0]-c[i, 0], P[..., 1]-c[i, 1]); z = P[..., 2]-c[i, 2]; no = self._elsewhere(i, a, len(c), len(C))
                if add: self._add(b, np.where(no, 9., np.maximum.reduce([s-wide/2+rough*self.D[b]*.5, z-.3*self.E[b], -z-T[i]*(1-under*np.clip(s/(wide/2), 0, 1)**2)-.35*self.D[b]*rough])).astype('f4'), c[i, 2])
                else: v = np.clip(z-head*.45, None, 9); A = np.maximum((np.maximum(s-wide/2+.15, 0)**2+0)**.5-.05+np.maximum(v-head*.35, 0)*.8-.15*self.D[b], -z-.3*self.E[b]); self.F[b] = np.minimum(self.F[b], np.where(no, 9., A).astype('f4'))
        return self

    def spiral(self, at, r, z0, turns, rise, wide=1.8, start=0., way=1, **k):
        """A ledge winding round a shaft's wall. r: how far its middle stands from the shaft's, one number or several from its foot to its head. Returns the points of its middle, for what stands on it."""
        n = max(8, int(turns*20)); a = start+way*np.linspace(0, math.tau*turns, n); z = z0+rise*np.linspace(0, turns, n); r = np.broadcast_to(r, n) if np.isscalar(r) else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r); C = np.column_stack((at[0]+r*np.cos(a), at[1]+r*np.sin(a), z)); self.shelf(C, wide, **k); return C

    def block(self, at, half, turn=0., tip=.1, seed=0):
        """A great fallen block, or a rock that stands in a pool."""
        g = np.random.default_rng(seed+77); r = max(half)*1.5; b = self._box(np.subtract(at, r), np.add(at, r)); P = self.P[b]-np.asarray(at, 'f4'); c, s = math.cos(turn), math.sin(turn); u, v, w = P[..., 0]*c+P[..., 1]*s, -P[..., 0]*s+P[..., 1]*c, P[..., 2]+tip*(P[..., 0]*g.uniform(-1, 1)+P[..., 1]*g.uniform(-1, 1))
        N = unit(np.r_[np.eye(3), -np.eye(3), g.normal(0, 1, (7, 3))]); d = np.full(P.shape[:3], -9., 'f4')
        for n in N: d = np.maximum(d, (u*n[0]+v*n[1]+w*n[2]-g.uniform(.86, 1.05)*np.sqrt(((np.asarray(half)*n)**2).sum())).astype('f4'))
        self._add(b, d+.10*noise(self.P[b], self.R.seed+40, .9, 2)); return self

    def pillar(self, at, r, z0, z1, seed=0, waist=.62, tiers=0.):
        """Dripstone from floor to roof, thin in its waist, fluted. tiers: how far it swells in rings one over another, each hanging over the next, 0 to .3."""
        m = r*4.6; b = self._box((at[0]-m, at[1]-m, z0-.6), (at[0]+m, at[1]+m, z1+.8)); P = self.P[b]; H = P[..., 2]; X, Y = P[..., 0]-at[0]-.12*np.sin(H*.9+seed), P[..., 1]-at[1]-.12*np.cos(H*.7+seed); k = np.abs(H-(z0+z1)/2)/((z1-z0)/2)
        rr = r*(waist+1.05*np.clip(k, 0, 1.15)**2.3+.07*np.sin(H*1.3+seed))*(1+.22*np.abs(np.sin(4*np.arctan2(Y, X)+seed+.2*H)))*(1+tiers*(((H*.62+.21*seed+.05*np.sin(3*np.arctan2(Y, X)+seed)) % 1)*1.6-.8)); self._drip(b, np.hypot(X, Y)-rr); return self

    def drape(self, at, top, foot, r, seed=0):
        """Stone laid down against a wall by drops: at is a point of the wall; it starts at top and swells down to foot in tiers."""
        m = r*2.2+1; b = self._box((at[0]-m, at[1]-m, foot-.6), (at[0]+m, at[1]+m, top+1.2)); P = self.P[b]; X, Y, H = P[..., 0]-at[0], P[..., 1]-at[1], P[..., 2]; s = np.clip((top-H)/(top-foot), 0, 1); tier = 1-((H*(.42+.08*(seed % 3))+.16*np.sin(X*1.7+Y*1.3)+seed*.37) % 1); n = 4+seed % 3
        n *= 1.5; rr = r*(.22+.78*s**.8+.09*tier*(.35+s))*(1+.20*np.abs(np.sin(n*np.arctan2(Y, X)+seed+.35*np.sin(H*.9)))-.10*np.abs(np.sin(2.3*n*np.arctan2(Y, X)-seed))); self._drip(b, np.sqrt(X**2+Y**2+np.maximum(H-top, 0)**2*2.2)-rr); return self

    def stone(self, lo, hi, inside, mark=None):
        """Any stone of your own: inside(points) < 0 is rock, within the box lo to hi."""
        b = self._box(lo, hi); d = np.asarray(inside(self.P[b]), 'f4'); self.F[b] = np.maximum(self.F[b], -d)
        if mark: a = self.marks.setdefault(mark, np.full(self.F.shape, -9., 'f4')); a[b] = np.maximum(a[b], -d)
        return self

    def air(self, lo, hi, inside, floor=None):
        """Any hollow of your own: inside(points) < 0 is air. floor: its level, for the walk."""
        b = self._box(lo, hi); d = np.asarray(inside(self.P[b]), 'f4'); self.F[b] = np.minimum(self.F[b], d)
        if floor is not None: self.up[b] = np.where(d < .8, np.minimum(self.up[b], np.maximum(self.P[b][..., 2]-floor, -.2)), self.up[b]).astype('f4')
        return self

    def light(self):
        """Without the working grids, once it is cut: small enough to keep in a file."""
        for k in ('P', 'D', 'E', 'F', 'up', 'own'): self.__dict__.pop(k, None)
        self.S = self.S.astype('f2').astype('f4'); self.marks = {}; return self

    # ---- asking where the rock is, for what grows on it (after cut)
    def at(self, P):
        from scipy.ndimage import map_coordinates
        return map_coordinates(self.S, ((np.asarray(P, float)-self.o)/self.h).reshape(-1, 3).T, order=1, mode='nearest').reshape(np.shape(P)[:-1])

    def out_(self, P):
        """The way from the rock into the air."""
        P = np.asarray(P, float); e = np.eye(3)*self.h*1.5; return -unit(np.stack([self.at(P+e[i])-self.at(P-e[i]) for i in range(3)], -1))

    def snap(self, P, off=0.):
        """The nearest point of the surface, `off` metres out into the air."""
        P = np.array(P, float)
        for _ in range(12): f = self.at(P)+off; P = P+self.out_(P)*np.clip(f, -.6, .6)[..., None]*.8
        return P

    def drop(self, p, most=40., way=-1):
        """The floor under a point in the air (way=1: the roof over it), or None."""
        if self.at(p) >= 0:                                              # asked from inside the rock: from the nearest air over it, then under it
            up = [d for d in np.arange(.1, 6., .1) if self.at((p[0], p[1], p[2]+d)) < -.2] or [-d for d in np.arange(.1, 6., .1) if self.at((p[0], p[1], p[2]-d)) < -.2]
            if not up: return None
            p = (p[0], p[1], p[2]+up[0])
        z = np.arange(0, most, self.h*.5)*way+p[2]; Q = np.column_stack((np.full(len(z), p[0]), np.full(len(z), p[1]), z)); f = self.at(Q); i = np.flatnonzero((f[:-1] < 0) & (f[1:] >= 0))
        if not len(i) or z[i[0]] < self.o[2] or z[i[0]] > self.ax[2][-1]: return None
        i = i[0]; return float(z[i]+(z[i+1]-z[i])*f[i]/(f[i]-f[i+1]))

    def hit(self, p, d, most=40.):
        """Where a line from p along d first meets rock, or None."""
        d = unit(d); t = np.arange(0, most, self.h*.5); Q = np.asarray(p, float)+d*t[:, None]; i = np.flatnonzero(self.at(Q) >= 0); return Q[i[0]] if len(i) else None

    def roof(self, p, most=40.): return self.drop(p, most, 1)

    def _drip(self, b, inside):
        if 'drip' not in self.marks: self.marks['drip'] = np.full(self.F.shape, -9., 'f4')
        new = (-inside).astype('f4'); m = np.clip(.5+.5*(new-self.F[b])/.25, 0, 1); self.F[b] = self.F[b]*(1-m)+new*m+.25*m*(1-m); self.marks['drip'][b] = np.maximum(self.marks['drip'][b], new)

    # ---- the surface
    def cut(self, tris, thin=.22, soften=.55, agg=5, keep=None):
        """The surface between rock and air, `tris` triangles of it. What hangs by nothing goes. keep(middles): which faces stay."""
        import fast_simplification as fs
        from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, label, map_coordinates
        from skimage.measure import marching_cubes
        F, h = self.F, self.h
        if thin: core = edt(F >= 0)*h > thin/2; stays = edt(~core)*h <= thin/2+h; F = np.where((F >= 0) & ~stays, -.02, F).astype('f4')
        F = gaussian_filter(F, soften)
        for air in (True, False):                                        # a bubble in the rock goes, and so does a stone that hangs by nothing
            part, n = label(F < 0 if air else F >= 0)
            if n > 1: F = np.where((part > 0) & (part != np.bincount(part.ravel())[1:].argmax()+1), .1 if air else -.1, F)
        self.S = F; V, T, *_ = marching_cubes(F, 0, spacing=(h,)*3); G = np.stack(np.gradient(F, h), -1); at = lambda A, p: map_coordinates(A, (p/h).T, order=1, mode='nearest'); m = V[T].mean(1); n_ = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
        if (n_*np.stack([at(G[..., i], m) for i in range(3)], -1)).sum() > 0: T = T[:, ::-1]
        ok = np.ones(len(T), bool); hi = np.array([a[-1] for a in self.ax])-self.o
        m = V[T].mean(1)
        for c, d, w, z in self.ports: q = m+self.o-c; ok &= ~((q[:, 0]*d[0]+q[:, 1]*d[1] > 0) & (q[:, 0]*d[0]+q[:, 1]*d[1] < 2.2) & (np.abs(q[:, 0]*d[1]-q[:, 1]*d[0]) < w/2+.45) & (q[:, 2] > -.6) & (q[:, 2] < z+.35))
        if keep is not None: ok &= keep(m+self.o)
        if self.ports:                                                   # what is left hanging past an open end, cut off from the rest, goes too
            from scipy.sparse import coo_matrix
            from scipy.sparse.csgraph import connected_components
            k = np.flatnonzero(ok); t = T[k]; own = np.unique(connected_components(coo_matrix((np.ones(2*len(t)), (np.r_[t[:, 0], t[:, 0]], np.r_[t[:, 1], t[:, 2]])), (len(V),)*2), directed=False)[1][t[:, 0]], return_inverse=True)[1].ravel(); far = np.zeros(own.max()+1, bool)
            for c, d, w, z in self.ports:
                q = m[k]+self.o-c; past = q[:, 0]*d[0]+q[:, 1]*d[1]; low = np.full(len(far), np.inf); np.minimum.at(low, own, past); wide = np.zeros(len(far)); np.maximum.at(wide, own, np.maximum(np.abs(q[:, 0]*d[1]-q[:, 1]*d[0])-w/2, past-2.)); far |= (low > 1.) & (wide < 6.)
            ok[k[far[own]]] = False
        V, T = fs.simplify(V.astype('f4'), T[ok].astype('i4'), target_count=int(tris), agg=agg); V = V.astype(float); n_ = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); g = np.linalg.norm(n_, axis=1) > 1e-6; T, n_ = T[g], n_[g]
        N = np.zeros_like(V); np.add.at(N, T.ravel(), np.repeat(n_, 3, 0)); N = unit(N); deep = np.zeros(len(V))
        for d in (.25, .6, 1.2): deep += np.clip(1+at(F, V+N*d)/d, 0, 1)/3
        return Skin(self, V+self.o, T, np.clip(deep, 0, 1), N, at(self.up, V+N*.1), {k: at(a, V) for k, a in self.marks.items()}, at(self.own, V-N*.1))

    def ring(self, port):
        """The points every end of this width shares, from its floor's right corner round over the roof."""
        c, d, w, z = port; a = np.linspace(0, math.tau, RING, endpoint=False); s, v = np.cos(a), np.sin(a); p = 2.6; k = (np.abs(s)**p+np.abs(v)**p)**(-1/p); u = s*k*w/2; q = v*k; q = np.where(q < 0, q/.72, q)*z*.58+z*.42
        return np.column_stack((c[0]+d[1]*u, c[1]-d[0]*u, c[2]+np.maximum(q, 0)))


class Skin:
    """A cut surface: corners V, faces T, deep 0..1 how far a corner lies in a hollow, N, up metres over the floor, marks."""
    def __init__(self, H, V, T, deep, N, up, marks, own):
        self.H, self.V, self.T, self.deep, self.N, self.up, self.marks, self.own = H, V, T, deep, N, up, marks, own; self.close()

    def close(self):
        """Each port's ragged edge is drawn onto the ring that every piece of that width shares."""
        for p in self.H.ports:
            c, d, w, z = p; ring = self.H.ring(p); e = np.sort(np.concatenate([self.T[:, [0, 1]], self.T[:, [1, 2]], self.T[:, [2, 0]]]), 1); u, n = np.unique(e, axis=0, return_counts=True); q = np.unique(u[n == 1]); s = self.V[q]-c
            q = q[(np.abs(s[:, 0]*d[0]+s[:, 1]*d[1]) < .5) & (np.hypot(s[:, 0], s[:, 1]) < w) & (np.abs(s[:, 2]-z/2) < z)]
            if len(q) < 6: continue
            m = np.array([c[0], c[1], c[2]+z*.4]); ang = lambda P: np.arctan2(P[:, 2]-m[2], (P[:, 0]-m[0])*d[1]-(P[:, 1]-m[1])*d[0]); a = ang(self.V[q]); ra = ang(ring); k = np.argsort(ra); A = np.r_[ra[k]-math.tau, ra[k], ra[k]+math.tau]; self.V[q] = np.column_stack([np.interp(a, A, np.tile(ring[k, i], 3)) for i in range(3)])

    def tone(self, wet=None, seed=7, low=.30):
        """How light each corner is: dark in joints and under ledges, pale on edges and tops, damp below `wet`."""
        t = np.interp(self.deep, [0, .10, .30, .55, .85], [1.12, 1., .76, .50, low])*np.interp(self.N[:, 2], [-1, -.3, .3, .9], [.70, .84, 1., 1.12])*(1+.10*noise(self.V[None], seed, 2.4, 2)[0])*(1.08-.18*np.clip(self.own, 0, 1.3))
        if wet is not None: t = t*np.interp(self.V[:, 2]-wet, [-3., -.3, .05, .5, 1.1], [.75, .62, .40, .62, 1.])
        return t

    def meshes(self, rock, floor=None, drip=None, colour=None, cell=22., tiles=4., pick=None, sharp=.70, level=.80, reach=.42, solid=True, rim=None):
        """{(i, j): Mesh}: the surface in models of `cell` metres. rock, floor, drip: materials; colour [n, 3] a corner, or None for its tone; pick(middle, normal, up) -> a material's name a face, '' for the usual one. rim: {material: share}: how much of its colour, and so of its glow, is left where it meets another."""
        from . import cliff, mesh
        V, T = self.V, self.T; C = self.tone()[:, None]*np.ones(3) if colour is None else colour; n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); u = unit(n); m = V[T].mean(1); mat = np.full(len(T), rock, object); N = cliff.normals(V, T, sharp)[0]; up = self.up[T].mean(1)
        if floor: mat[(u[:, 2] > level) & (up < reach)] = floor
        if drip and 'drip' in self.marks: mat[(self.marks['drip'][T].mean(1) > -.10)] = drip
        if pick is not None: q = pick(m, u, up); mat = np.where(q == '', mat, q)
        self.mat = mat; out = {}; ij = np.floor((m[:, :2]-self.H.o[:2])/cell).astype(int) if cell else np.zeros((len(T), 2), int); axis = np.abs(u*(1, 1, .95)).argmax(1); P = V[T]
        for key in map(tuple, np.unique(ij, axis=0)):
            M = out[key] = mesh.Mesh(); here = (ij == key).all(1)
            for k in np.unique(mat[here]):
                f = here & (mat == k); t = mesh.TILE.get(k, tiles); uv = np.empty((f.sum(), 3, 2)); Q, ax = P[f], axis[f]
                for a, (x, y) in enumerate(((1, 2), (0, 2), (0, 1))): g = ax == a; uv[g] = np.stack([Q[g][..., x], Q[g][..., y]], -1)/t+a*.37
                c = np.clip(C, 0, 1)[T[f]]
                if rim and k in rim: edge = np.zeros(len(V), bool); edge[T[mat != k].ravel()] = True; c = c*np.where(edge[T[f]], rim[k], 1.)[..., None]
                M.tris(k, Q, uv, c, N[f])
            if solid: self.solid(M, here, skin=.16 if cell else .06)          # a room is furnished: nothing of its floor may stand in a chair
        return out

    def solid(self, M, here, wall=1.8, high=4.5, skin=.16):
        """What a body meets: floors as they are drawn, walls as leaned blocks behind their faces, up to `high` over a floor."""
        from . import collide
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        P = self.V[self.T]; n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); u = unit(n); m = P.mean(1); up = self.up[self.T].mean(1); walk = here & (u[:, 2] > .55) & (up < 3.); ij = np.floor(m/6.).astype(int)
        for k in np.unique(ij[walk], axis=0):
            i = np.flatnonzero(walk & (ij == k).all(1)); t = self.T[i]                       # a floor that runs over another, a tunnel's roof over its floor, has solids of its own: `follow` sees one height a place
            own = connected_components(coo_matrix((np.ones(2*len(t)), (np.r_[t[:, 0], t[:, 0]], np.r_[t[:, 1], t[:, 2]])), (len(self.V),)*2), directed=False)[1][t[:, 0]]; at = np.floor(m[i, :2]/.45).astype(int); layers = []
            for c in np.argsort(-np.bincount(own)):                      # floors side by side stay one; only what lies over another goes to a layer of its own
                p = own == c
                if not p.any(): break
                q = set(map(tuple, at[p])); L = next((L for L in layers if len(q & L[0]) <= .2*len(q)), None)
                if L is None: layers.append([q, i[p]])
                else: L[0] |= q; L[1] = np.r_[L[1], i[p]]
            for _, p in layers:
                if np.linalg.norm(n[p], axis=1).sum()/2 > .3: M.hulls += [q-(0, 0, 0 if skin > .1 else .03) for q in collide.follow(P[p], pitch=.3, skin=skin, least=.9 if skin > .1 else .6, most=26 if skin > .1 else 48)]
        side = here & ~(u[:, 2] > .55) & (u[:, 2] > -.75) & (up < high) & (up > -.5); ij = np.c_[np.floor(m/wall).astype(int), np.round(np.arctan2(u[:, 1], u[:, 0])/(math.pi/3)).astype(int) % 6]
        for k in np.unique(ij[side], axis=0):
            f = side & (ij == k).all(1); q = P[f].reshape(-1, 3); b = q-unit(n[f].sum(0)*(1, 1, .3))*.5
            if np.linalg.norm(n[f], axis=1).sum() > .3: M.hulls.append(np.concatenate((q, b)))


# ---- an empty space said by its shape, and its skin
def room(P, at, size, r=.4):
    """A rounded box standing on `at` (the middle of its floor): size is wide, deep, high."""
    h = np.asarray(size, float)/2; q = np.abs(P-(np.asarray(at, float)+[0, 0, h[2]]))-(h-r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-r


def way(P, line, half, high, r=None):
    """A passage along a line of floor points: `half` its half width, `high` its height, its shoulders rounded by r, its floor level across."""
    L = np.asarray(line, float); r = min(half, high/2)*.75 if r is None else r; best = np.full(P.shape[:-1], 1e9)
    for a, b in zip(L, L[1:]):
        d = b-a; n = d[:2]@d[:2]; t = np.clip(((P[..., :2]-a[:2])@d[:2])/max(n, 1e-9), 0, 1); s = np.linalg.norm(P[..., :2]-(a[:2]+t[..., None]*d[:2]), axis=-1); z = P[..., 2]-(a[2]+t*d[2])
        top = np.stack((s-(half-r), z-(high-r)), -1); arch = np.where(z > high-r, np.linalg.norm(np.maximum(top, 0), axis=-1)+np.minimum(top.max(-1), 0)-r, s-half); best = np.minimum(best, np.maximum(arch, -z))
    return best


def ball(P, at, size): q = (P-np.asarray(at, float))/np.asarray(size, float); k = np.linalg.norm(q, axis=-1); return (k-1)*float(np.min(size))


def any_of(*D, soft=0.):
    out = D[0]
    for d in D[1:]:
        if soft: h = np.clip(.5+.5*(d-out)/soft, 0, 1); out = d*(1-h)+out*h-soft*h*(1-h)
        else: out = np.minimum(out, d)
    return out


def less(a, *B, soft=0.):
    for b in B: a = -any_of(-a, b, soft=soft) if soft else np.maximum(a, -b)
    return a


def skin(m, mat, space, lo, hi, cell=.28, rough=.12, wave=1.3, seed=1, floor=.3, ease=.8, tris=None, col=1., tint=None, open_='xy', sharp=.55, floors=None):
    """floor: the share of the roughness left on what faces up. floors: another material for what is walked on. tint(P, N): colour. Gives (corners, triangles)."""
    from skimage.measure import marching_cubes
    from .cliff import normals, simplify
    from .mesh import TILE
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.maximum(np.rint((hi-lo)/cell).astype(int), 2); ax = [np.linspace(a, b, k+1) for a, b, k in zip(lo, hi, n)]; X = np.stack(np.meshgrid(*ax, indexing='ij'), -1); D = space(X)
    if rough:
        e = np.ones(D.shape)
        for i, k in enumerate('xyz'):
            if k in open_: e = np.minimum(e, np.clip(np.minimum(X[..., i]-lo[i], hi[i]-X[..., i])/ease, 0, 1))
        g = np.gradient(D, *ax); up = np.clip(-g[2]*1.4, 0, 1); near = np.abs(D) < 3*cell+rough*2; q = np.zeros(D.shape); q[near] = _noise(X[near], seed, wave, 4); D = D+rough*q*e*(1-(1-floor)*up)
    V, T, _, _ = marching_cubes(D, 0., spacing=tuple((hi-lo)/n)); V = V+lo
    if tris: V, T = simplify(V, T, tris)
    c = V[T].mean(1); e = .3*cell; f = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); f /= np.maximum(np.linalg.norm(f, axis=1), 1e-12)[:, None]
    if np.median(space(c+f*e)-space(c-f*e)) > 0: T = T[:, ::-1]; f = -f
    N = normals(V, T, sharp)[0]; P = V[T]; k = np.abs(f)*[1., 1., 1.15]; a = k.argmax(1); U = np.where((a == 0)[:, None, None], P[..., [1, 2]], np.where((a == 1)[:, None, None], P[..., [0, 2]], P[..., [0, 1]]))
    C = np.ones(P.shape)*np.asarray(col, float) if tint is None else np.asarray(tint(P.reshape(-1, 3), N.reshape(-1, 3))).reshape(P.shape); walk = f[:, 2] > .72
    for name, on in ((mat, ~walk if floors else np.ones(len(T), bool)), (floors, walk)):
        if name and on.any(): m._put(name, P[on], U[on]/TILE.get(name, 1.), C[on], N[on])
    return V, T

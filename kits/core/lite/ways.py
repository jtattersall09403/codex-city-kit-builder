"""A stair that cannot be laid wrong: its well, its headroom and its landings come with it. And a way kept clear of solids.

    from lite import ways
    st = ways.Flight((x, y, z), turn, rise, width=1.1)        foot, the way one climbs (counter-clockwise from +x), floor to floor
    st.lay(m, others)                                          its solids into m; it refuses, and says what is in the way, where `others` (convex corner lists) leave no room
    st.well                                                    the outline to leave open in the floor above;  st.foot_landing, st.head_landing   floor to keep free
    for ring, z in st.treads: ...                              what you draw: each tread's four corners and height
    a, b = ways.turned((x, y, z), turn, rise, side=1)          two flights and the half landing between them, one above the other's side
    ways.clear(m, line, wide=.9, high=2.)                      takes out of m's own solids whatever stands in a dug or built way whose floor is `line` [(x, y, z)]

The sizes are the body's of lite/layout.py with room to spare: a riser of .19 at most, a tread of .27 at least, 2.1 m over every nosing and over both landings, a landing as deep as the flight is wide.
"""
import math

import numpy as np
from scipy.spatial import ConvexHull

RISER, GOING, HEAD, LANDING = .19, .28, 2.1, .95


def _faces(P): return ConvexHull(np.asarray(P, float), qhull_options='QJ').equations


def cut(P, n, d):
    """The part of a convex solid P (corners) where n.x <= d, or None."""
    P = np.asarray(P, float); s = P@n-d
    if (s <= 1e-9).all(): return P
    if (s >= -1e-9).all(): return None
    i, j = np.nonzero((s[:, None] < -1e-9) & (s[None] > 1e-9)); t = (s[i]/(s[i]-s[j]))[:, None]; Q = np.concatenate((P[s <= 1e-9], P[i]+(P[j]-P[i])*t))
    if len(Q) < 4 or np.linalg.matrix_rank(Q-Q[0], tol=1e-4) < 3: return None
    try: return Q[ConvexHull(Q).vertices]
    except Exception: return None


def common(P, Q):
    """What two convex solids have in common, or None."""
    for *n, d in _faces(Q):
        P = cut(P, np.array(n), -d)
        if P is None: return None
    return P


def less(P, Q, thin=.03):
    """A convex solid P without the convex solid Q: convex pieces that touch and do not overlap. Flakes thinner than `thin` are let go."""
    if common(P, Q) is None: return [P]
    F = _faces(Q); F = F[np.unique(np.round(F, 5), axis=0, return_index=True)[1]]; F = F[np.argsort([-float(np.max(np.asarray(P)@f[:3]+f[3])) for f in F])]; out = []; rest = np.asarray(P, float)
    for *n, d in F:
        n = np.array(n); off = cut(rest, -n, d)
        if off is not None and np.ptp(off@n) > thin and min(np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(off.T)), 0)))*3.4 > thin: out.append(off)
        rest = cut(rest, n, -d)
        if rest is None: break
    return out


def bodies(m):
    """A mesh's solids as corner lists: its boxes, then its hulls."""
    out = []
    for c, size, R in map(_box, m.boxes): out.append(np.array([(i, j, k) for i in (-.5, .5) for j in (-.5, .5) for k in (-.5, .5)])*size@R.T+c)
    return out+[np.asarray(h, float).reshape(-1, 3) for h in m.hulls]


def _box(b):
    """A row of Mesh.boxes: middle, size, and its turn about the upright."""
    b = np.asarray(b, float).ravel(); c, d = math.cos(b[6]), math.sin(b[6]); return b[:3], b[3:6], np.array([[c, -d, 0], [d, c, 0], [0, 0, 1.]])


def prism(a, b, wide, low, high, back=0., on=0.):
    """The room over one length of a way: from a to b (floor heights and all), `wide`, from `low` to `high` over its floor."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; n = max(math.hypot(d[0], d[1]), 1e-9); u = np.array([d[0], d[1], 0])/n; v = np.array([-u[1], u[0], 0])*wide/2; return np.array([p+v*s+[0, 0, h] for p in (a-u*back, b+u*on) for s in (-1, 1) for h in (low, high)])


def clear(m, line, wide=.9, high=2., low=.06, upright=None):
    """Cuts a way's own room out of the solids of m, and nothing more: for solids that were made in courses, or from a plan, and reach into it. What is drawn there stays, so
    never use it to hide a low vault: the check asks for what is drawn too. upright: cut in lengths of so many metres with level tops and feet, so that upright
    solids stay upright; call it then before the way's own floor is laid, for it takes the whole height of each length. Returns how many solids it touched."""
    L = np.asarray(line, float)
    if upright:
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; slope = np.ptp(L[:, 2])/max(run[-1], 1e-6); q = np.unique(np.r_[run, np.linspace(0, run[-1], max(1, math.ceil(run[-1]/upright))+1)]) if slope > .04 else run; L = np.column_stack([np.interp(q, run, L[:, j]) for j in range(3)])
        rooms = [prism([*a[:2], 0], [*b[:2], 0], wide, min(a[2], b[2])+(low if slope <= .04 else 0), max(a[2], b[2])+high, .05, .05) for a, b in zip(L, L[1:]) if math.dist(a[:2], b[:2]) > .02]
    else: rooms = [prism(a, b, wide, low, high, .1, .1) for a, b in zip(L, L[1:]) if math.dist(a[:2], b[:2]) > .02]
    lo, hi = np.min([r.min(0) for r in rooms], 0), np.max([r.max(0) for r in rooms], 0); nb = len(m.boxes); keep = [True]*nb; hulls = []; n = 0
    for i, P in enumerate(bodies(m)):
        R = [] if (P.max(0) < lo).any() or (P.min(0) > hi).any() else [r for r in rooms if (P.max(0) > r.min(0)).all() and (P.min(0) < r.max(0)).all() and common(P, r) is not None]; parts = [P]
        for r in R: parts = [q for p in parts for q in less(p, r)]
        if i < nb: keep[i] = not R; hulls += parts if R else []
        else: hulls += parts
        n += bool(R)
    m.boxes[:] = [b for b, k in zip(m.boxes, keep) if k]; m.hulls[:] = hulls; return n


class Flight:
    """One straight flight. Everything in metres; `turn` is the way one climbs."""
    def __init__(self, foot, turn, rise, width=1.1, going=GOING, riser=RISER, head=HEAD, landing=None, slab=.3):
        if going < .24: raise ValueError('a tread is 0.24 m deep at the least')
        self.foot = np.asarray(foot, float); self.turn, self.rise, self.width, self.going, self.head, self.slab = turn, rise, width, going, head, slab; self.n = max(1, math.ceil(rise/riser-1e-6)); self.riser = rise/self.n; self.run = (self.n-1)*going; self.landing = max(LANDING, width) if landing is None else landing
        if width < .7 or self.landing < .8: raise ValueError('a flight is 0.7 m wide and a landing 0.8 m deep at the least')
        self.u = np.array([math.cos(turn), math.sin(turn), 0.]); self.v = np.array([-self.u[1], self.u[0], 0.]); self.top = self.foot+self.u*self.run+[0, 0, rise]

    def at(self, s, x=0., z=0.): return self.foot+self.u*s+self.v*x+[0, 0, z]

    def _ring(self, a, b, out=0.): w = self.width/2+out; return np.array([self.at(a, -w)[:2], self.at(b, -w)[:2], self.at(b, w)[:2], self.at(a, w)[:2]])

    @property
    def treads(self): return [(self._ring(i*self.going, (i+1)*self.going), float(self.foot[2]+(i+1)*self.riser)) for i in range(self.n-1)]

    @property
    def foot_landing(self): return self._ring(-self.landing, 0)

    @property
    def head_landing(self): return self._ring(self.run, self.run+self.landing)

    @property
    def well(self):
        """What the floor at its head leaves open: from where that floor would be too low over the treads, to the flight's head."""
        s = (self.rise-self.slab-self.head)/self.riser*self.going; return self._ring(max(-self.landing, min(s-self.going, self.run-self.going)), self.run, .04)

    @property
    def room(self):
        """The three convex spaces that stay empty: over the foot landing, over the treads, over the head landing."""
        w = self.width-.02; f, t, L = self.foot, self.top, self.landing-.02; nose = self.at(0, z=self.riser); return [prism(self.at(-L), f, w, .06, self.head), prism(nose, self.at(self.run, z=self.rise), w, .06, self.head-self.riser), prism(t, t+self.u*L, w, .06, self.head)]

    def blocked(self, others):
        """Which of `others` [(name, corners)] or [corners] stand in its room: [(name, where)]."""
        out = []
        for i, o in enumerate(others):
            n, P = o if isinstance(o, tuple) and isinstance(o[0], str) else (f'solid {i}', o); P = np.asarray(P, float).reshape(-1, 3)
            for R in self.room:
                c = common(P, R) if (P.max(0) > R.min(0)).all() and (P.min(0) < R.max(0)).all() else None
                if c is not None and np.ptp(c, 0).min() > .02: out.append((n, c.mean(0))); break
        return out

    def solids(self, thick=.25):
        """A block for each tread, each resting on the one before."""
        return [((*self.at((i+.5)*self.going, z=(i+1)*self.riser-(thick+self.riser)/2),), (self.going, self.width, thick+self.riser), self.turn) for i in range(self.n-1)]

    def lay(self, m, others=(), thick=.25):
        """Its solids into m, once there is room for it: the floor over it with its well cut, the walls and the other flights are `others`."""
        bad = self.blocked(others)
        if bad: raise ValueError('no room for the flight: '+'; '.join(f'{n} stands in it at ({p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f})' for n, p in bad[:4])+'. Cut its well, move it, or turn it')
        for c, size, yaw in self.solids(thick): m.solid(c, size, yaw)
        return self


def turned(foot, turn, rise, side=1, gap=.12, share=.5, **k):
    """A stair that doubles back: up, a half landing as deep as the flights are wide, and up again beside itself. side: 1 turns left. Returns both flights; the landing is the
    outline between them, first.head_landing to second.foot_landing."""
    a = Flight(foot, turn, rise*share, **k); w = a.width+gap; b = Flight(a.top+a.v*side*w, turn+math.pi, rise-rise*share, **k); return a, b


def half_landing(a, b):
    """The outline of the landing between two flights of `turned`, and its height."""
    from shapely import MultiPoint
    return np.array(MultiPoint(np.concatenate((a.head_landing, b.foot_landing))).convex_hull.exterior.coords)[:-1], float(a.top[2])

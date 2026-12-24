"""A chamber or a tunnel of grown root: its wall and floor along a winding line, the roots that run over it, and the opening one comes in by.

    C = Chamber(line, half, seed)     line: points on the floor. half(s): half its width and its height, s metres along
    C.skin(s, f, out)                 a point of the wall. f goes over the floor: 0 on the right hand, pi/2 overhead, pi on the left
    C.wall(M, s0, s1)  C.floor(M, s0, s1)  C.vein(M, S, F, r)  C.ribs(M, s0, s1)  C.opening(M)  C.solids(M, s0, s1)

Everything is asked by (s, f), so whatever is put on a wall sits on it. One surface has no seams: cut it into lengths where the game should leave some out.
"""
import math

import numpy as np

from grown import STRAND, mesh, sheet, spline, tube, unit

MUD = "RooMud"
mesh.TILE.setdefault(MUD, 2.4)


class Chamber:
    def __init__(self, line, half, seed=17, short=0.):
        self.path = spline(line, 240)
        self.len = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.path, axis=0), axis=1))]
        self.end = float(self.len[-1])-short
        self.cuts = [0., self.end]          # where it is cut into lengths: set this before the first wall
        self._half, self.w = half, np.random.default_rng(seed).uniform(0, 6.28, 3)
        self.around, self.step = 22, .36          # how closely the wall is drawn: points round it, metres along it
        self.shade = lambda s: .75+0*np.asarray(s, float)

    def mid(self, s):
        s = np.clip(s, 0, self.end)
        return np.stack([np.interp(s, self.len, self.path[:, i]) for i in (0, 1)], -1)

    def along(self, s):
        s = np.asarray(s, float)
        return unit(self.mid(s+.35)-self.mid(s-.35))

    def half(self, s):
        return self._half(np.asarray(s, float))

    def skin(self, s, f, out=0.):
        """A point of the wall, `out` metres into the room from it. The wall leans in like a loaf, not like a barrel, and swells and dips."""
        s, f = np.broadcast_arrays(np.asarray(s, float), np.asarray(f, float))
        w, h = self.half(s)
        a = self.w
        b = .085*np.sin(f*3+s*1.1+a[0])+.06*np.sin(f*5-s*2.1+a[1])+.05*np.sin(s*3.1+f*2+a[2])
        k = np.clip(np.sin(f), 0, 1)
        c, z = np.cos(f), np.sin(f)
        X = np.sign(c)*abs(c)**.72*(w-(out+b*(.3+.7*k)))
        Z = np.sign(z)*abs(z)**.80*(h-(out+b)*k)-.06
        m, t = self.mid(s), self.along(s)
        return np.stack([m[..., 0]+t[..., 1]*X, m[..., 1]-t[..., 0]*X, Z], -1)

    def inward(self, s, f, e=.03):
        """The way the wall looks."""
        s, f = np.asarray(s, float), np.asarray(f, float)
        n = unit(np.cross(self.skin(s+e, f)-self.skin(s-e, f), self.skin(s, f+e)-self.skin(s, f-e)))
        m = self.mid(s)
        c = np.stack([m[..., 0], m[..., 1], np.full(np.shape(m[..., 0]), 1.2)], -1)-self.skin(s, f)
        return np.where((n*c).sum(-1, keepdims=True) < 0, -n, n)

    def face(self, s, f, e=1e-4):
        """The same point on the wall as it is drawn: on its flat triangles, which stand off the smooth `skin` by some centimetres. Whatever grows out of the wall starts here."""
        s, f = np.broadcast_arrays(np.asarray(s, float), np.asarray(f, float))
        around = self.around
        F = np.linspace(-.03, math.pi+.03, around)
        S = np.unique(np.concatenate([self.rows(a, b) for a, b in zip(self.cuts, self.cuts[1:])]).round(9))
        i, j = np.clip(np.searchsorted(S, s, "right")-1, 0, len(S)-2), np.clip(np.searchsorted(F, f, "right")-1, 0, around-2)
        u, v = ((s-S[i])/(S[i+1]-S[i]))[..., None], ((f-F[j])/(F[j+1]-F[j]))[..., None]
        a, b, c, d = self.skin(S[i], F[j]), self.skin(S[i], F[j+1]), self.skin(S[i+1], F[j+1]), self.skin(S[i+1], F[j])
        return np.where(v >= u, a+v*(b-a)+u*(c-b), a+u*(d-a)+v*(c-d))

    def beside(self, s, f, D):
        """The points of the drawn wall that lie D (vectors along the wall, in metres) from the point (s, f), and where they lie on its bark."""
        D, e = np.atleast_2d(D), .02
        a, b = (self.skin(s+e, f)-self.skin(s-e, f))/(2*e), (self.skin(s, f+e)-self.skin(s, f-e))/(2*e)
        s, f = np.clip(s+D @ a/(a @ a), .03, self.end-.03), np.clip(f+D @ b/(b @ b), 0, math.pi)
        return self.face(s, f), self.grain(s, f)

    def grain(self, s, f):
        """Where the point (s, f) of the wall lies on its bark."""
        return np.stack([s*1.9, (f-math.pi/2)*2.1*2.6+.35*np.sin(s*.8)], -1)/mesh.TILE[STRAND]          # strands as thick as an arm, not as thick as a person

    def rows(self, s0, s1):
        return np.linspace(s0, s1, round((s1-s0)/self.step)+1)

    def wall(self, M, s0, s1, hole=None):
        """The wall from s0 to s1. hole: (s, f) of a hole about a metre wide. Gives back its edge, all the way round."""
        around = self.around
        S, F = self.rows(s0, s1), np.linspace(-.03, math.pi+.03, around)
        s, f = np.meshgrid(S, F, indexing="ij")
        P, N = self.skin(s, f), self.inward(np.clip(s, .05, self.end-.06), f)
        UV = self.grain(s, f)
        a = np.searchsorted(S, hole[0])-1 if hole else -1
        b = np.searchsorted(F, hole[1])-1 if hole else 0
        for i in range(len(S)-1):
            for lo, hi in ([(0, b-1), (b+2, around-1)] if hole and abs(i-a) < 2 else [(0, around-1)]):
                sheet(M, STRAND, P[i:i+2, lo:hi+1], UV[i:i+2, lo:hi+1], N[i:i+2, lo:hi+1], np.stack([self.shade(S[i:i+2])]*3, -1))
        if hole:
            r, c = (a-1, a+2), (b-1, b+2)
            return np.array([P[r[0], k] for k in range(c[0], c[1])]+[P[k, c[1]] for k in range(r[0], r[1])]+[P[r[1], k] for k in range(c[1], c[0], -1)]+[P[k, c[0]] for k in range(r[1], r[0], -1)])

    def floor(self, M, s0, s1, mat=MUD):
        """Level mud from wall to wall, darker along its edges."""
        S, x = self.rows(s0, s1), np.array([-1, -.82, -.55, -.2, .2, .55, .82, 1])
        m, t = self.mid(S), self.along(S)
        X = x[None]*(self.half(S)[0]+.03)[:, None]
        Q = np.stack([m[:, :1]+t[:, 1:]*X, m[:, 1:]-t[:, :1]*X, 0*X], -1)
        Q[..., 2] = .016*np.sin(Q[..., 0]*2.9+1)*np.sin(Q[..., 1]*2.3)+.05*np.clip((abs(x)-.8)/.2, 0, 1)**2          # trodden hollows, and mud that has crept up the wall
        M.grid(mat, Q, Q[..., :2]/mesh.TILE[mat], np.interp(abs(x), [.55, 1], [1., .55])[None]*self.shade(S)[:, None])

    def vein(self, M, S, F, r, tip=.4, mat=STRAND, col=.9, n=None, sides=5):
        """A root laid along the wall through the points (S, F), its lower half sunk in it."""
        n = n or max(4, round(np.linalg.norm(np.diff(self.skin(S, F), axis=0), axis=1).sum()/.30))
        q = spline(np.stack([S, F], 1), n)
        P, N = self.face(q[:, 0], np.clip(q[:, 1], 0, math.pi)), self.inward(q[:, 0], q[:, 1])
        T = unit(np.gradient(P, axis=0))
        B = unit(np.cross(N, T))
        t = np.linspace(0, 1, n)
        R = r*np.interp(t, [0, .18, .65, 1], [min(tip, .3), 1, .85, tip])*(1+.15*np.sin(t*11+r*90))
        sink = [0 if min(f, math.pi-f) < .06 else .9 for f in (q[0, 1], q[-1, 1])]
        P = P-N*(r*np.interp(t, [0, .1, .9, 1], [.45*sink[0], 0, 0, .45*sink[1]]))[:, None]          # an end that is not in the mud goes back into the wall
        A = np.linspace(-1.5, 1.5, sides)
        X = P[:, None]+(B[:, None]*np.sin(A)[None, :, None]*1.1+N[:, None]*(np.cos(A)*1.35-.35-.35*(abs(A) > 1.4))[None, :, None])*R[:, None, None]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        UV = np.stack(np.broadcast_arrays((s+r*70)[:, None], A[None]*R[:, None]*1.2+r*31), -1)/mesh.TILE[mat]
        sheet(M, mat, X, UV, unit(B[:, None]*np.sin(A)[None, :, None]+N[:, None]*np.cos(A)[None, :, None]), col)

    def ribs(self, M, s0, s1, every=1.65, long=2, seed=60, clear=()):
        """Roots over the wall: some that go up one side and across, and `long` that run with it. clear: places along the way that none of the first go over."""
        g = np.random.default_rng(seed)
        for c in np.arange(s0+.5, s1-.2, every):
            c += g.uniform(-.3, .3)
            c = next((q-1.1 for q in clear if abs(c-q) < 1.1), c)
            a, b = [(-.02, 3.16), (3.16, -.02)][g.integers(2)]          # from the mud on one side to the mud on the other
            k = np.linspace(0, 1, 5)
            self.vein(M, c+g.uniform(-.5, .5)*k+.24*np.sin(np.arange(5)*2.1+c), a+(b-a)*k, g.uniform(.06, .11), tip=.55, n=15, col=float(self.shade(c))*1.2)
        for k in range(long):
            a = g.uniform(.3, 2.8)
            S = np.linspace(s0+.1, s1-.1, 6)
            f = np.clip(a+.38*np.sin(S*1.5+k*2), .12, 3.02)
            f[[0, -1]] = [0 if q < math.pi/2 else math.pi for q in f[[0, -1]]]          # both its ends go down into the mud
            self.vein(M, S, f, g.uniform(.04, .08), tip=.1, n=18, col=float(self.shade(S.mean()))*1.1)

    def roots(self, M, s0, s1, thin=9., thick=2.6, seed=0, free=None):
        """What the wall is made of: roots that run with it side by side, thin ones close together and thick ones over them that wander, cross and split. thin, thick: how many to a metre."""
        g = np.random.default_rng(seed)
        for k, (n, r, L, c, sway) in enumerate(((thin, (.022, .052), (1.6, 4.2), (.62, .98), .10), (thick, (.055, .105), (2.5, 6.), (.95, 1.25), .30))):
            for i in range(round(n*(s1-s0))):
                l = min(g.uniform(*L), s1-s0-.1)
                a, f, q = g.uniform(s0+.05, s1-.05-l), g.uniform(.05, math.pi-.05), np.linspace(0, 1, 7)
                S, w = a+l*q, g.uniform(-1, 1)*sway*2.2
                F = np.clip(f+w*(q-.5)+sway*.62*np.sin(q*g.uniform(4, 9)+i), .03, math.pi-.03)
                if free is not None and free(S, F).any():
                    continue
                t = g.uniform(*r)
                h = float(self.shade(S.mean()))*g.uniform(*c)
                self.vein(M, S, F, t, .07, n=max(7, round(l/.27)), col=h)
                if k and g.random() < .7:
                    e = np.clip(F[3:]+g.choice([-1, 1])*g.uniform(.25, .6)*np.linspace(0, 1, 4)**.8, .03, math.pi-.03)
                    if free is None or not free(S[3:], e).any():
                        self.vein(M, S[3:], e, t*.65, .07, n=max(5, round(l/.6)), col=h*.95)

    def solids(self, M, s0, s1, step=1.5):
        """What one walks into: the wall as upright solids, the floor as flat ones."""
        c = np.linspace(s0, s1, max(2, round((s1-s0)/step)+1))
        for a, b in zip(c, c[1:]):
            for u, v in ((-.03, .75), (.75, 1.35), (1.79, 2.39), (2.39, math.pi+.03)):
                M.hull(np.array([self.skin(q, e, o) for q in (a, b) for e in (u, v) for o in (0, -.35)]))
            M.hull(np.array([np.append(self.mid(q)+np.array([self.along(q)[1], -self.along(q)[0]])*e*3., z) for q in (a, b) for e in (-1, 1) for z in (0, -.4)]))

    def opening(self, M, wide=1.46, high=2.34, n=12):
        """The end wall at s = 0 with a way through it, and two roots that lean together over that."""
        F, a = np.linspace(-.03, math.pi+.03, n), np.linspace(0, math.pi, n)
        w = wide/2
        inner = np.stack([np.sign(np.cos(a))*abs(np.cos(a))**.7*w, 0*a, np.sin(a)**.8*high-.04], -1)
        m, t = self.mid(0), self.along(0)
        R = np.array([[t[1], t[0], 0], [-t[0], t[1], 0], [0, 0, 1.]])          # from the opening's own frame, y into the room
        place = lambda Q: np.asarray(Q, float) @ R.T+(*m, 0)
        P = np.array([self.skin(0., F), place(inner)])
        flat = np.array([(self.skin(0., F)-(*m, 0)) @ R, inner])
        sheet(M, STRAND, P, flat[..., [2, 0]]/mesh.TILE[STRAND], np.broadcast_to(R @ (0, 1, 0), P.shape), .55)
        for q in (-1, 1):
            tube(M, place([(q*(w+.52), .10, -.2), (q*(w+.17), .13, .7), (q*(w+.07), .12, 1.5), (q*(w-.31), .15, high-.02), (-q*.42, .14, high+.24), (-q*.75, -.12, high+.52)]), [.17, .15, .14, .14, .11, .07], 6, STRAND, .8, tip=False)
            M.hull(place([(q*x, y, z) for x in (w+.03, w+1.2) for y in (-.3, .15) for z in (-.1, 2.6)]))

"""What stands over a den: turf domes, their leaf roofs, their mouths, vents, and the ridges that run over a passage. Metres; z 0 is the ground at the dome's middle.

    h = Hump((0, 0, 0), R=4.6, H=2.9, seed=2, mouths=[(-1.6, "two")]);  h.build(m)      # its mouth is an arch of den_form.WIDTHS: carved posts and a door fit it
    leaves(m, h, seed=2)                                                                # the roof of big leaves, laid in one winding course, with a tail at its crown
    fallen: Hump(..., ruin=(angle, width));   sunk: a lower H and `sink`;   Bank(line, wide, high) for a ridge
"""
import math

import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import den_form as F
from den_stock import EARTH, LEAF, S, W, craft
from lite import cliff

TAU = math.tau
SIZES = dict(kit=(2.2, 1.7), home=(3.6, 2.6), clan=(5.0, 3.3), hill=(9.0, 5.2))       # name: (radius at the ground, height)
GREEN, DRY = np.array((1.0, 1.0, .92)), np.array((1.25, 1.05, .72))


def ease(x, a, b):
    t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def turf(m, T, f, away, tint, e=.02, flat=False):
    """Triangles of a surface as turf: the library's grass row, folded where the surface is wider than it."""
    P = f(T[..., 0], T[..., 1])
    n = np.cross(f(T[..., 0]+e, T[..., 1])-f(T[..., 0]-e, T[..., 1]), f(T[..., 0], T[..., 1]+e)-f(T[..., 0], T[..., 1]-e))
    way = away(P)
    n = np.where((np.linalg.norm(n, axis=-1) < 1e-9)[..., None], way, n)
    n = F.unit(n)
    n = np.where((np.sum(n*way, -1) < 0)[..., None], -n, n)
    g = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    ok = np.linalg.norm(g, axis=1) > 1e-6
    P, n, g, T = P[ok], n[ok], g[ok], T[ok].copy()
    turn = np.sum(g*n.mean(1), -1) < 0
    for X in (P, n, T):
        X[turn] = X[turn][:, ::-1]
    cliff.lay(m, "turf", P, T[..., 0]*.9, T[..., 1]*.9+T[..., 0]*.07, np.clip(tint(P, n), 0, 1.6), n)


def turf_grid(m, G, away, col, seed=0):
    """A bent sheet of points as turf. away: the way it looks, for each point or for all. col: a tone for each row."""
    r, n = G.shape[:2]
    N = F.unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)))
    N = np.where(np.sum(N*away, -1, keepdims=True) < 0, -N, N)
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[r//2], axis=0), axis=1))][None]*np.ones((r, 1))
    v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, n//2], axis=0), axis=1))][:, None]*np.ones((1, n))
    q = np.arange(r*n).reshape(r, n)
    t = np.concatenate([np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:]], -1).reshape(-1, 3), np.stack([q[:-1, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 3)])
    P, NN, U, V = G.reshape(-1, 3)[t], N.reshape(-1, 3)[t], u.reshape(-1)[t], v.reshape(-1)[t]
    k = np.clip(.5+.5*F.noise3(P, seed+4, 1.3, 3), 0, 1)[..., None]*.6
    C = (GREEN*(1-k)+DRY*k)*1.5*(np.broadcast_to(np.asarray(col, float)[:, None], (r, n)).reshape(-1)[t])[..., None]
    f = np.sum(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])*NN.mean(1), -1) < 0
    for X in (P, NN, U, V, C):
        X[f] = X[f][:, ::-1]
    cliff.lay(m, "turf", P, U*.9, V*.9+.07*U, np.clip(C, 0, 1.6), NN)


def CLAY_T():
    from den_room import CLAY
    return CLAY[EARTH]


def tufts(m, P, N, seed, tall=(.18, .5), cells=("tuft", "tuft", "tuft", "fern", "fern2"), col=1.):
    """Grass and fern standing on turf, two crossed cards each."""
    g = np.random.default_rng(seed)
    for p, n in zip(np.asarray(P, float), np.asarray(N, float)):
        h, a = g.uniform(*tall), g.uniform(0, math.pi)
        up = F.unit(np.array([0, 0, 1.])+.5*n)
        for q in (a, a+1.45):
            d = np.array([math.cos(q), math.sin(q), 0])*h*.62
            cliff.card(m, p+up*h-d, p+up*h+d, -up*h*1.06, cells[int(g.integers(len(cells)))], N=up, col=np.clip(np.asarray(col)*g.uniform(.75, 1.15), 0, 1.3))


class Hump:
    """A dome of turf over a den. mouths: (turn, width of WIDTHS); each pushes the turf out into a snout, as earth thrown up round a hole."""
    def __init__(self, at, R=None, H=None, size=None, seed=0, mouths=(), sink=0., ruin=None, snout=1.15, step=.46, dry=.45, foot=.55, lift=None):
        if size:
            R, H = SIZES[size]
        self.at, self.R, self.H, self.seed, self.ruin, self.snout, self.step, self.dry, self.foot = np.asarray(at, float)-[0, 0, sink], R, H, seed, ruin, snout, step, dry, foot
        self.mouths = [(a, *(F.WIDTHS[w] if isinstance(w, str) else w)) for a, w in mouths]
        self.sink = sink
        t = np.linspace(0, 1, 60)
        self.z_, self.r_ = H*np.sin(t*math.pi/2)**.92, R*np.cos(t*math.pi/2)**.72
        self.v_ = np.r_[0, np.cumsum(np.hypot(np.diff(self.r_), np.diff(self.z_)))]
        self.L = self.v_[-1]

    def r_at(self, a, z):
        r = np.interp(z, self.z_, self.r_)
        out = self.foot*np.exp(-np.maximum(z, 0)/.32)
        for b, w, h in self.mouths:
            d = np.abs((np.asarray(a)-b+math.pi) % TAU-math.pi)*self.R
            out = out+(self.snout+(self.R-r)*.72)*np.exp(-(d/(w*.5+.62))**4)*(1-ease(z, h+.12, h+1.05))
        return r+out

    def f(self, u, v):
        a, v = np.asarray(u, float)/self.R, np.asarray(v, float)
        z = np.where(v < 0, v, np.interp(v, self.v_, self.z_))
        r = np.where(v >= self.L-1e-9, 0., self.r_at(a, z))
        P = self.at+np.stack([r*np.cos(a), r*np.sin(a), z], -1)
        k = noise = F.noise3(P, self.seed, 2.6, 3)*np.clip(r/1.2, 0, 1)
        sod = ((v/.58+.35*np.sin(a*3+self.seed)+.2*np.sin(a*7)) % 1-.5)*.21*np.clip(r/1.2, 0, 1)*ease(v, .1, .5)      # sods laid in courses, each lip over the last
        k = k-sod/.13
        return P+np.stack([.13*k*np.cos(a), .13*k*np.sin(a), .10*noise], -1)

    def away(self, P):
        return F.unit(P-(self.at-[0, 0, self.R*.4]))

    def dir(self, a):
        return np.array([math.cos(a), math.sin(a), 0.])

    def lay(self, a, s):
        """The arch s as (u, v) of the turf, so that straight in from it is the door's own plane."""
        x, z = s.T
        th = np.full(len(x), a)
        for _ in range(8):
            th = a+np.arcsin(np.clip(x/np.maximum(self.r_at(th, z), .3), -.9, .9))
        return np.stack([th*self.R, np.interp(z, self.z_, self.v_)], -1)

    def face(self, i=0, back=.95):
        """Where a mouth's door plane is: (point on the ground, turn it looks out by, width, height). `back`: how deep in the turf."""
        a, w, h = self.mouths[i]
        far = float(self.r_at(a, h*.55))
        z = self.at[2]+self.sink
        return np.array([*(self.at+self.dir(a)*(far-back))[:2], z]), a, w, h, far

    def build(self, m, solid=True, plants=None, stones=True, creep=9):
        R2 = TAU*self.R
        cuts, lines = [], []
        for a, w, h in self.mouths:
            s = F.arch(w+.10, h+.06, 17)
            s[:, 1] += self.sink
            q = self.lay(a, s)
            cuts.append(Polygon(np.r_[q, [[q[-1, 0], -.6], [q[0, 0], -.6]]]).buffer(0))
            lines.append((a, s, q))
        start = (self.mouths[0][0]+math.pi)*self.R if self.mouths else 0.
        if self.ruin:
            a, w = self.ruin
            g = np.random.default_rng(self.seed)
            n = 72
            t = np.linspace(0, TAU, n, endpoint=False)
            c = np.array([a*self.R, self.L*.52])
            ring = c+np.stack([np.cos(t)*w*self.R*(1+.10*np.sin(t*3+1)+g.uniform(-.09, .06, n)), np.sin(t)*self.L*.40*(1+.12*np.sin(t*5)+g.uniform(-.10, .06, n))], -1)
            hole = Polygon(ring).buffer(.12).buffer(-.12)
            cuts.append(hole)
            start = (a+math.pi)*self.R
        region = box(start, -.5, start+R2, self.L)
        if cuts:
            af = shapely.affinity
            region = region.difference(unary_union([af.translate(c, k*R2) for c in cuts for k in (-1, 0, 1)]))
        us = np.linspace(start, start+R2, max(14, round(R2/self.step))+1)
        vs = np.r_[-.5, np.linspace(0, self.L, max(4, round(self.L/self.step))+1)]
        def tint(P, n):
            z = (P[..., 2]-self.at[2])/self.H
            k = np.clip(.5+.5*F.noise3(P, self.seed+4, 2.1, 3), 0, 1)*self.dry*1.6
            c = GREEN*(1-k[..., None])+DRY*k[..., None]
            return c*(.62+.38*ease(z, .0, .3))[..., None]*(1+.12*F.noise3(P, self.seed+8, .8, 2))[..., None]*1.5
        turf(m, F.tiles(region, us, vs), self.f, self.away, tint)
        for a, s, q in lines:                               # the reveal: earth, with sods hanging over its lip
            A = self.f(q[:, 0], q[:, 1])
            far = float(self.r_at(a, s[:, 1].max()*.55))-.95-.12
            B = self.at+self.dir(a)*far+np.array([-math.sin(a), math.cos(a), 0])*s[:, :1]*.985+np.array([0, 0, 1.])*s[:, 1:]
            F.loft(m, EARTH, A, B, 4., (.62, .60, .56), 2, away=(A.mean(0)+B.mean(0))/2-[0, 0, .3])
            from den_room import CLAY
            from den_green import boulder
            o_, s_ = self.dir(a), np.array([-math.sin(a), math.cos(a), 0.])
            F.limb(m, B+o_*.10, .062, W, "beam1", 6, (.95, .88, .78), tip=False)      # the frame that the door shuts against
            w_ = np.ptp(s[:, 0])
            X = np.array([[self.at+o_*(far-.05+d)+s_*x*w_/2*(1.+.10*d)+[0, 0, self.sink+.035-.03*d*d+.012*math.sin(x*5+d*3)] for x in np.linspace(-1, 1, 7)] for d in np.linspace(0, 1.35, 5)])
            m.grid("LmFloor", X, X[..., :2]/4, np.linspace(.6, .95, 5)[:, None, None]*np.ones(X.shape), True, back=bool(np.cross(X[0, 1]-X[0, 0], X[1, 0]-X[0, 0])[2] < 0))      # trodden earth from the door to the sill
            mid_ = A.mean(0)-[0, 0, .5]                      # the sods of the cheek and the brow, thick as a man's arm is long: from the mouth's edge out and back into the mound
            Q_ = np.array([F.unit((p_-mid_)-o_*((p_-mid_) @ o_)) for p_ in A])
            j_ = np.arange(len(A))
            S_ = np.array([A+Q_*(d_*(1+.18*np.sin(j_*2.3+b_*9)))[:, None]+o_*b_ for d_, b_ in ((-.02, -.03), (.09, .06), (.18, .10), (.30, .06), (.42, -.06), (.52, -.24), (.60, -.46), (.64, -.72), (.60, -1.0), (.50, -1.35))])
            S_ += F.noise3(S_, self.seed+13, .42, 3)[..., None]*.075
            S_[:, [0, -1], 2] -= .25
            back_ = np.cross(S_[1, 9]-S_[1, 8], S_[2, 8]-S_[1, 8]) @ (Q_[8]+o_*.3) < 0
            m.grid(EARTH, S_[:3], np.stack(np.broadcast_arrays(j_[None]*.12, np.array([0, .06, .12])[:, None]), -1), np.array([.40, .62, .70])[:, None, None]*np.array((.70, .66, .56))*np.ones(S_[:3].shape), True, back=bool(back_))      # raw earth only where hands go in; the rest is sod
            turf_grid(m, S_[2:], Q_[None]+o_*.4, np.linspace(.72, 1., 8), self.seed)
            from den_green import sward as sward_
            g_ = np.random.default_rng(self.seed+17)
            T_ = [S_[i_, k_]+(S_[i_+1, k_]-S_[i_, k_])*g_.random() for i_, k_ in ((int(g_.integers(2, 9)), int(g_.integers(1, len(A)-1))) for _ in range(120))]
            sward_(m, T_[:80], self.seed+18, "mixed", (.12, .34), [F.unit(q_-mid_) for q_ in T_[:80]])
            sward_(m, T_[80:], self.seed+19, "fern", (.16, .42), [F.unit(q_-mid_) for q_ in T_[80:]])
            F.limb(m, A-self.dir(a)*.03, .085+.03*np.sin(np.arange(len(A))*1.9), CLAY[EARTH], "all", 6, (.60, .58, .44), tip=False)       # the edge is a roll of sod, as thick as an arm
            c = A.mean(0)
            for i in (*range(1, 4), *range(len(A)-5, len(A)-2)):      # grass leans over it down both cheeks
                out = self.dir(a)*.06+F.unit(A[i]-c)*.08
                cliff.card(m, A[i]+out, A[i+1]+out, (c-A[i])*[.12, .12, 0]+[0, 0, -.30], row="fringe", slide=i*.7, bow=.10, col=(1.25, 1.2, .9), N=self.dir(a)+[0, 0, .4])
            for i in range(3, len(A)-4):
                out = self.dir(a)*.07+F.unit(A[i]-c)*.05
                cliff.card(m, A[i]+out+[0, 0, .05], A[i+1]+out+[0, 0, .05], F.unit(np.array([0, 0, -1.])+self.dir(a)*.35)*(.30+.05*(i % 3)), row="fringe", slide=i*.7, bow=.12, col=(1.35, 1.25, 1.), N=self.dir(a)+[0, 0, .6])
        if self.ruin:
            self.hole = hole
            self._broken(m, hole)
        plants = round(R2*19) if plants is None else plants
        if plants:                                          # never bare: fern and grass, thick in the damp at the foot, thin where the roof keeps it dry
            from den_green import sward
            g = np.random.default_rng(self.seed+1)
            u, v = g.uniform(start, start+R2, plants), self.L*.66*g.random(plants)**1.05
            v[:plants//4] *= .10
            keep = shapely.contains_xy(region.buffer(-.14), u, np.maximum(v, .15))
            P = self.f(u[keep], v[keep])
            n = self.away(P)
            k = P[:, 2]-self.at[2] < .5
            sward(m, P[k], self.seed+2, "fern", None, n[k]*.5)
            sward(m, P[~k], self.seed+3, "mixed", (.18, .46), n[~k])
        g = np.random.default_rng(self.seed+31)
        keep = region.buffer(-.10)
        v = .42
        while v < self.L*.60:                               # the sods were laid in courses: each course's lip hangs over the one below, with earth in the joint
            u = start+g.uniform(0, .5)
            while u < start+R2-.5:
                w_ = g.uniform(.34, .62)
                y = v+.10*math.sin(u*1.1+self.seed)+g.normal(0, .03)
                if g.random() < .74 and keep.contains(shapely.Point(u, y)) and keep.contains(shapely.Point(u+w_, y)):
                    p, q = self.f(u, y), self.f(u+w_, y+g.normal(0, .03))
                    n_ = self.away(p)
                    cliff.card(m, q+n_*.055, p+n_*.055, F.unit(np.array([0, 0, -1.])+n_*.10)*g.uniform(.13, .30), row="fringe", slide=g.uniform(0, 6), bow=.05, col=np.array((1.25, 1.15, .85))*g.uniform(.75, 1.1), N=n_+[0, 0, .5])
                    if g.random() < .30:
                        F.limb(m, [p+n_*.02-[0, 0, .03], (p+q)/2+n_*.035-[0, 0, .05], q+n_*.02-[0, 0, .03]], [.015, .035, .015], CLAY_T(), "all", 5, (.62, .56, .46), tip=False)
                u += w_*g.uniform(.9, 1.3)
            v += g.uniform(.50, .66)
        g = np.random.default_rng(self.seed+21)
        for i in range(creep):                              # roots have crept down over the sods
            u, v = g.uniform(start, start+R2), self.L*g.uniform(.35, .6)
            P = []
            while v > .05 and len(P) < 11:
                if not region.buffer(-.12).contains(shapely.Point(u, v)):
                    break
                q = self.f(u, v)
                P.append(q+self.away(q)*.025)
                u, v = u+g.normal(0, .28), v-g.uniform(.22, .42)
            if len(P) > 3:
                F.limb(m, P, np.linspace(g.uniform(.02, .05), .008, len(P)), W, "beam0", 5, np.array([1., .92, .8])*g.uniform(.8, 1.1), tip=False)
        if stones:                                          # river stones pressed in round the foot
            from den_fit import cliff_stone
            u = start+.3
            while u < start+R2-.3:
                k = g.uniform(.22, .44)
                if all(abs(math.remainder(u/self.R-b, TAU)*self.R) > w/2+.75 for b, w, _ in self.mouths) and g.random() > .10:
                    q = self.f(u, .02)
                    cliff_stone(m, q-[0, 0, .05+.3*k*0]+self.away(q)*[.06, .06, 0], k, int(u*100) % 997)
                u += k*1.75
        if solid:
            self._solid(m)
        return m

    def _broken(self, m, hole):
        """The hole a fallen roof leaves: the turf's thickness, the earth skin beneath, the basket of ribs that held it, and what fell."""
        ring = np.array(hole.exterior.coords)
        A = self.f(ring[:, 0], ring[:, 1])
        B = A-self.away(A)*.42
        g = np.random.default_rng(self.seed+3)
        J = np.array([.42*(1+.5*math.sin(i*1.9)+.3*math.sin(i*.7)) for i in range(len(A))])[:, None]      # torn, not cut: the sod's own depth differs all round
        J[-1] = J[0]
        M = A-self.away(A)*.16+[0, 0, -.03]
        F.loft(m, EARTH, A, M, 3., (.50, .46, .38), 1, away=A.mean(0))
        F.loft(m, EARTH, M, A-self.away(A)*(.16+J), 4., (.72, .66, .58), 1, away=A.mean(0))
        c = A.mean(0)
        for i in range(len(A)-1):                           # turf hangs over the edge, and roots out of the break
            d = F.unit(c-A[i])
            cliff.card(m, A[i]+self.away(A[i])*.05, A[i+1]+self.away(A[i+1])*.05, F.unit(d*.8+[0, 0, -.55])*g.uniform(.30, .60), row="fringe", slide=i*.7, bow=.10, col=(1.35, 1.25, 1.), N=self.away(A[i]))
            if i % 2 == 0:                                  # and stands up along it, so that no line is drawn there
                from den_green import sward as sward_
                e_ = F.unit(A[i]-c)
                sward_(m, [A[i]+e_*g.uniform(.02, .16)-self.away(A[i])*.03 for _ in range(2)], self.seed*7+i, "mixed", (.16, .46), [self.away(A[i])-e_*.3]*2)
            if i % max(1, len(A)//11) == 0:
                import den_rich as R_
                R_.root_mass(R_.more(m), A[i]-self.away(A[i])*.20, d*.8-np.array([0, 0, .4]), g.uniform(.45, .85), self.seed*11+i, 3, 8)
            if i % 3 == 0:
                P = [A[i]-self.away(A[i])*.2]
                for _ in range(4):
                    P.append(P[-1]+d*g.uniform(.03, .16)+[g.normal(0, .04), g.normal(0, .04), -g.uniform(.14, .26)])
                F.limb(m, P, np.linspace(.028, .006, 5), W, "beam0", 5, (1., .9, .78), tip=False)
        R, L = self.R, self.L
        T = F.tiles(box(0, -.2, TAU*R, L).difference(unary_union([shapely.affinity.translate(hole.buffer(-.05), k*TAU*R) for k in (-1, 0, 1)])), np.linspace(0, TAU*R, 19), np.linspace(-.2, L, 7))
        inner = lambda u, v: self.at+(self.f(u, v)-self.at)*np.array([.88, .88, .86])
        F.skin(m, EARTH, T, inner, lambda P, u, v: np.stack([u/4, v/4], -1), lambda P: -self.away(P), lambda P, n: np.clip(np.full(P.shape, .95)*(.6+.4*ease(P[..., 2]-self.at[2], 0, 1.2))[..., None], 0, 1))
        F.disc(m, EARTH, self.at+[0, 0, .05+self.sink], .0, R*.95, 4., 18, (.62, .58, .52), lift=lambda x, y: self.at[2]+self.sink+.05+.35*np.exp(-((x-self.at[0])**2+(y-self.at[1])**2)/(R*R*.2))*(.7+.4*F.noise3(np.stack([x, y, 0*x], -1), 5, 1.3)))
        a0, w = self.ruin
        for i in range(9):                                  # ribs, most still standing, two snapped
            a = a0+(i-4)*w*.36
            n = 10 if i not in (2, 6) else 5
            P = [self.at+(self.f(a*R, v)-self.at)*.93 for v in np.linspace(.05, L*.97, 12)[:n+2]]
            import den_rich as R_
            R_.log(m, P, np.linspace(.075, .050, len(P)), W, "beam0", i, .85, 7, 2)
            for v in (.36, .55, .74):
                j = int(np.clip(v*12, 1, len(P)-2))
                if len(P) > 8:
                    R_.lashing(m, P[j], P[j+1]-P[j], .068, 4, .014)
        for v in np.linspace(L*.22, L*.90, 7):
            P = [self.at+(self.f(a*R, v)-self.at)*.915 for a in np.linspace(a0-w*1.15, a0+w*1.15, 10)]
            for e in (0, .045):
                F.limb(m, np.array(P)+[0, 0, e], .024, W, "beam1", 5, .75-.2*(e > 0), tip=False)
        from den_green import boulder, sward
        lo = self.at+[0, 0, self.sink]
        q = R*.78*np.sqrt(g.random(70))
        t = g.uniform(0, TAU, 70)
        P = np.column_stack([lo[0]+q*np.cos(t), lo[1]+q*np.sin(t), lo[2]+.06+.30*np.exp(-q*q/(R*R*.2))])
        sward(m, P[:34], self.seed+31, "fern", (.35, .8))    # the rain comes in, and it has grown green
        sward(m, P[34:], self.seed+32, "grass", (.2, .5))
        for i in range(22):                                 # sods, clods and dead roof leaves on the heap
            p = P[int(g.integers(70))]
            boulder(m, p, g.uniform(.10, .30), i+self.seed, .6, (.62, .52, .40), .8)
        for i in range(26):
            t, r_ = g.uniform(0, TAU), g.uniform(.1, .8)*R
            p, d = lo+[r_*math.cos(t), r_*math.sin(t), .16+.30*math.exp(-r_*r_/(R*R*.2))], self.dir(g.uniform(0, TAU))
            s_ = np.array([-d[1], d[0], 0])
            k = int(g.integers(4))/4
            X = np.array([[p+d*(y-.5)*.95+s_*x*.27+[0, 0, .10*math.sin(y*3+i)+.05*x*x] for x in (-1, 0, 1)] for y in np.linspace(0, 1, 4)])
            m.grid("LmLeaf", X, np.array([[(k+.125+.12*x, y) for x in (-1, 0, 1)] for y in np.linspace(.01, .98, 4)]), (.80, .70, .58), True)
        for i in range(9):
            p = self.at+[g.uniform(-.5, .5)*R, g.uniform(-.5, .5)*R, .35+self.sink]
            d = F.unit([g.normal(), g.normal(), g.uniform(-.1, .35)])*g.uniform(.5, 1.2)
            craft.member(m, p-d, p+d, .08, .08, W, "beam1", col=.7, seed=i)

    def _solid(self, m):
        lv = np.linspace(0, self.L*.93, 5)
        n = 14
        A = np.linspace(0, TAU, n+1)
        for i in range(n):
            mid = (A[i]+A[i+1])/2
            if any(abs(math.remainder(mid-b, TAU)) < math.asin(min(.9, (w/2+.12)/(self.R+self.snout)))+TAU/n/2 for b, w, h in self.mouths) or (self.ruin and abs(math.remainder(mid-self.ruin[0], TAU)) < self.ruin[1]):
                continue
            for a, b in zip(lv, lv[1:]):
                P = self.f(np.array([A[i], A[i+1], A[i+1], A[i]])*self.R, np.array([a, a, b, b]))
                m.hull(np.r_[P, P*[1, 1, 1]-self.away(P)*.5])
        for b, w, h in self.mouths:                         # the snout's two cheeks and its brow
            p, a, _, _, far = self.face([k[0] for k in self.mouths].index(b))
            s = np.array([-math.sin(b), math.cos(b), 0])
            for k in (-1, 1):
                m.solid(self.at+self.dir(b)*(far-.55)+s*k*(w/2+.42)+[0, 0, self.sink+h/2], (1.3, .62, h), b)
            m.solid(self.at+self.dir(b)*(far-.75)+[0, 0, self.sink+h+.3], (1.0, w+1.2, .5), b)


def leaves(m, h, seed=0, low=.33, size=(.80, .42), lap=.29, tail=True, gone=0., ropes=6, up=None, peak=.30):
    """A roof of big leaves over a dome: one course that winds from its edge to its crown, each leaf over two below, its tip lifted; a cord net to hold it; a tail of reed curled at the top.
    low: where the roof begins, as a share of the way up. gone: the share of leaves the wind has had. peak: how far it rises to its tail, as a share of the dome's radius."""
    g = np.random.default_rng(seed)
    L, w = h.L, size[1]
    v, a = L*low, g.uniform(0, TAU)
    lift = peak*h.R*(0 if gone else 1)                      # the roof sweeps up to its tail, and stands off the turf at its eave
    top = up or (lambda u, v: h.f(u, v)+np.array([0, 0, lift*float(ease(v/L, .40, 1.))**2.0])+h.away(h.f(u, v))*(.13*float(1-ease(v/L, low, low+.22))))
    while v < L-.10:
        r = max(.12, float(np.interp(v, h.v_, h.r_)))
        a += w*.62/r if r > w*.4 else 1.1
        v += lap*(w*.62/r if r > w*.4 else 1.1)/TAU
        if g.random() < gone:
            continue
        k = g.uniform(.82, 1.15)
        ln, ww = size[0]*k*min(1, .5+r), w*k*min(1, .45+r)
        skew = g.normal(0, .10)
        if any(abs(math.remainder(a-b, TAU))*r < q/2+.35 for b, q, _ in h.mouths) and v < L*low+.55:
            continue
        if getattr(h, "hole", None) is not None and any(h.hole.buffer(.12).contains(shapely.Point(((a % TAU)+k*TAU)*h.R, v+dv)) for k in (-1, 0, 1) for dv in (0, -.5)):
            continue
        i = int(g.choice(4, p=(.36, .24, .16, .24)))
        vs = np.array([.10, -.26, -.62, -.96])*ln
        rows = []
        for j, dv in enumerate(vs):                         # stalk, middle, tip
            row = []
            for x in (-.5, -.22, 0, .22, .5):
                vv = np.clip(v+dv, -.2, L-.02)
                rr = max(.10, float(np.interp(vv, h.v_, h.r_)))
                p = top((a+(x*ww+skew*dv)/rr)*h.R, vv)
                n = h.away(p)
                row.append(p+n*(.045+.050*(j == 1)+.085*(j == 2)+(.12+.10*g.random())*(j == 3)+(.055 if x == 0 else .012 if abs(x) < .3 else -.012)+.030*(abs(x) == .5)*(j > 1)*g.random()*2))
            rows.append(row)
        G = np.array(rows)
        UV = np.array([[((i+.5+x*.98)/4, t) for x in (-.5, -.22, 0, .22, .5)] for t in (.985, .68, .34, .02)])
        c = g.uniform(.74, 1.12)*np.array([1., g.uniform(.93, 1.), g.uniform(.86, 1.)])*np.array([.55, .88, 1., 1.10])[:, None, None]*np.array([.86, .96, 1.08, .96, .86])[None, :, None]
        nn = h.away(G)
        q = np.cross(G[1, 2]-G[1, 1], G[2, 1]-G[1, 1]) @ nn[1, 1]
        m.grid(LEAF, G, UV, np.clip(np.broadcast_to(c, G.shape), 0, 1.2), True, back=q < 0)
    if getattr(h, "hole", None) is not None:
        ropes = 0
    for i in range(ropes):                                  # the net: cords from the crown, each with a stone at its end
        b = i*TAU/ropes+.4+g.normal(0, .08)
        if any(abs(math.remainder(b-q[0], TAU))*h.R < q[1]/2+1.2 for q in h.mouths):
            continue
        P = [top((b+.10*math.sin(t*5+i))*h.R, L*(.985-(.985-low+.09)*t))+h.away(top(b*h.R, L*.6))*.13 for t in np.linspace(0, 1, 9)]
        craft.rope(m, P, .016, S, sides=4, tail=False)
    for q in (low+.24, low+.38) if ropes else ():
        P = [top(b*h.R, L*q)+h.away(top(b*h.R, L*q))*.15 for b in np.linspace(0, TAU, 25)]
        craft.rope(m, P, .014, S, sides=4, tail=False)
    if tail:
        curl(m, h.at+[0, 0, h.H-.05+lift], .13+.03*h.R, seed)


def curl(m, at, s=.25, seed=0, turn=None):
    """The fox-folk's finial: a bundle of reed bound like a tail, that rises, bends over and turns in on itself. Nothing crosses it."""
    g = np.random.default_rng(seed+77)
    a = g.uniform(0, TAU) if turn is None else turn
    d = np.array([math.cos(a), math.sin(a), 0])
    P = []
    for t in np.linspace(0, 1, 27):
        q = -math.pi/2+t*5.7
        R = 1.55*(1-.70*t)
        P.append((R*math.cos(q)*.9+.25*t, 1.75+R*math.sin(q) if t > .12 else 1.75-1.55+t*.2))
    X = [np.asarray(at, float)+d*x*s*2.+np.array([0, 0, z*s*2.]) for x, z in P]
    X[0] = np.asarray(at, float)-[0, 0, .15]
    r = s*np.interp(np.linspace(0, 1, 27), [0, .15, .40, .75, 1.], [1.15, .72, .66, .42, .08])
    F.limb(m, X, r, S, "reed", sides=10, col=np.linspace(.8, 1.15, 27)[:, None]*(1.15, .95, .66))
    X_ = np.array(X)
    T_ = F.unit(np.gradient(X_, axis=0))
    side_ = np.array([-d[1], d[0], 0])
    for k in range(7):                                      # stouter reeds wind round it from root to tip
        P_ = []
        for i in range(27):
            q = k*TAU/7+i*.17
            P_.append(X_[i]+(side_*math.cos(q)+F.unit(np.cross(T_[i], side_))*math.sin(q))*r[i]*1.0)
        F.limb(m, P_, np.clip(r*.20, .006, .05), S, "reed", 4, np.array((1.3, .92, .55))*(.7+.45*(k % 3)/2), tip=False)
    for i in (3, 8, 13, 18, 22):
        craft.bind(m, X[i], X[i+1]-X[i-1], r[i]*1.16+.004, 4, S, rope=.013, sides=8, col=(1.3, .62, .30))


class Bank:
    """A ridge of turf along a line, over a passage, round a hill or as a dune: its two ends run into the ground. split: metres of a cleft along its top."""
    def __init__(self, line, wide=4., high=1.5, seed=0, split=0., ends=(1.6, 1.6), dry=.4, mat=None, steep=.75):
        self.r = F.Run([tuple(p[:3]) for p in line], (1., 1.), step=.8, floor=False)
        self.steep = steep                                  # over 1 its flanks run out gently, under it they stand
        self.wide, self.high, self.seed, self.split, self.ends, self.dry = np.asarray(wide, float), high, seed, split, ends, dry

    def section(self, i):
        t = self.r.s[i]
        L = self.r.length
        k = min(ease(t, 0, self.ends[0]) if self.ends[0] else 1., ease(L-t, 0, self.ends[1]) if self.ends[1] else 1.)
        return max(.02, float(k))

    def build(self, m, solid=True, plants=.5, sheet=None):
        r = self.r
        n = 11
        x = np.linspace(-1, 1, n)
        prof = np.cos(x*math.pi/2)**self.steep
        if self.split:
            prof = prof*(1-.85*np.exp(-(x*float(np.mean(self.wide))/2/self.split)**2))
        G = []
        for i in range(r.n+1):
            k = self.section(i)
            w = np.interp(i/r.n, np.linspace(0, 1, self.wide.size), np.atleast_1d(self.wide))/2
            P = r.P[i]+r.S[i]*(x*w*(.55+.45*k))[:, None]+np.array([0, 0, 1.])*(prof*self.high*k-.25*(np.abs(x) > .99))[:, None]
            G.append(P+F.noise3(P, self.seed, 2.4, 3)[:, None]*([.16, .16, .17] if not sheet else [.22, .22, .20]))
        G = np.array(G)
        q = np.arange(G.shape[0]*n).reshape(-1, n)
        t = np.concatenate([np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:]], -1).reshape(-1, 3), np.stack([q[:-1, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 3)])
        N = F.unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)))
        N = np.where(N[..., 2:] < 0, -N, N)
        P, NN = G.reshape(-1, 3)[t], N.reshape(-1, 3)[t]
        flip = np.sum(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])*NN.mean(1), -1) < 0
        P[flip], NN[flip] = P[flip][:, ::-1], NN[flip][:, ::-1]
        k = np.clip(.5+.5*F.noise3(P, self.seed+4, 2.1, 3), 0, 1)[..., None]*self.dry*1.6
        if sheet:
            u = np.repeat(np.asarray(r.s)[:, None], n, 1).reshape(-1)[t]     # level beds along the bank, its height for the picture's upright
            u[flip] = u[flip][:, ::-1]
            m.tris(sheet, P, np.stack([u/3, P[..., 2]/3+.004*P[..., 1]], -1), np.clip(np.full(P.shape, .95)*(1+.1*F.noise3(P, self.seed+8, .8, 2))[..., None], 0, 1), NN)
        else:
            across = np.concatenate([np.zeros((len(G), 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1)
            u, w = np.repeat(np.asarray(r.s)[:, None], n, 1).reshape(-1)[t]*.9, across.reshape(-1)[t]*.9      # by the turf's own length and girth, so that a steep flank is not drawn out
            u[flip], w[flip] = u[flip][:, ::-1], w[flip][:, ::-1]
            cliff.lay(m, "turf", P, u, w+.07*u, np.clip((GREEN*(1-k)+DRY*k*.85)*1.15*(1+.12*F.noise3(P, self.seed+8, .8, 2))[..., None], 0, 1), NN)
        if plants:
            g = np.random.default_rng(self.seed+1)
            c = int(plants*r.length)
            i, j = g.integers(1, len(G)-1, c), g.integers(2, n-2, c)
            tufts(m, G[i, j]-[0, 0, .03], N[i, j], self.seed+2, col=(1.25, 1.2, .95))
        if solid:
            for i in range(0, r.n, 2):
                j = min(i+2, r.n)
                m.hull(np.r_[G[i, [1, 3, 5, 7, 9]], G[j, [1, 3, 5, 7, 9]], G[i, [1, 9]]-[0, 0, .6], G[j, [1, 9]]-[0, 0, .6]])
        return m

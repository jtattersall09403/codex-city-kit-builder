"""The lake people of Blackrose: thin timber houses on tall stilts over the fox-folk's old stone domes. Metres; a house is drawn round its own middle, its floor at `z`, water at 0.

    h = House(9., 6.2, z=3.4, wall=2.3, roof=2.7, door=("s", 2.4), windows=[("s", -1.6), ("n", 0.)])
    h.outside(m); h.legs(m, bed); h.inside(m2)            # one plan, both sides: the openings agree
    half_front(m, line, make, ...)                        # shuts a dome cut in half: plank, reed, mat or skin
"""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon, box

import den_fit as K
import den_form as F
from den_stock import CLOTH, G, PANE, R as S, STONE, W, craft
from lite import cover, wares, works

DOOR = (1.12, 2.14)
WIN = (.86, .80, 1.05)                                      # wide, high, sill
THIN = .10                                                  # a wall's thickness


def lit(m, at, a, w, h, lamp=True):
    """A window of oiled skin on a wooden grid, lit from behind, in a frame. at: the middle of its foot; a: the turn it is seen from."""
    at, s, o = np.asarray(at, float), K.side(a), K.out(a)
    q = [at-s*w/2, at+s*w/2, at+s*w/2+[0, 0, h], at-s*w/2+[0, 0, h]]
    m.quad(PANE, *q, [(0, 0), (.75, 0), (.75, .75), (0, .75)], 1.)
    st = .17                                                # split cane laid across it both ways on the slant, tied where it crosses
    for e in (-1, 1):
        for i in range(-int((w+h)/st)-1, int((w+h)/st)+2):
            P = [(x, x*e*1.15+i*st*1.4+h/2) for x in np.linspace(-w/2, w/2, 25)]
            P = [v for v in P if 0 <= v[1] <= h]
            if len(P) > 2:
                F.limb(m, [at+s*x+[0, 0, z]+o*(.012+.005*(e > 0)) for x, z in (P[0], P[-1])], .0085, G, "beam1", 4, .62, tip=False)
    for x in (-1, 1):
        craft.member(m, at+s*x*(w/2+.03)-[0, 0, .08]+o*.03, at+s*x*(w/2+.03)+[0, 0, h+.08]+o*.03, .09, .10, G, "beam0", up=o, col=.95)
    for z in (0, h):
        craft.member(m, at-s*(w/2+.12)+[0, 0, z]+o*.04, at+s*(w/2+.12)+[0, 0, z]+o*.04, .13, .07, G, "board0", col=.95, seed=int(z*9))


def canoe(m, at, yaw=0., L=4.4, B=.95, D=.44, seed=0, turn=None, col=.95):
    """A river canoe of the lake people: five strakes a side, each lapped on the one below, drawn up to a high stem at both ends, a rail, bent ribs and three thwarts inside. turn: a matrix that heels it, for one hung up or drawn ashore."""
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    c, s_ = math.cos(yaw), math.sin(yaw)
    Rz = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]]) @ (np.eye(3) if turn is None else np.asarray(turn, float))
    put = lambda P: at+np.asarray(P, float) @ Rz.T
    T = np.sin(np.linspace(-1, 1, 17)*math.pi/2)
    keel = lambda t: D*(.03+.62*abs(t)**4.5)
    top = lambda t: D*(1+.75*abs(t)**3.2)
    wide = lambda t: max(.012, B/2*(1-abs(t)**2.3)**.72)
    def at_(t, q, k, off=0.):
        a = q*math.pi/2
        y, z = math.sin(a)**.72*wide(t), keel(t)+(top(t)-keel(t))*(1-math.cos(a))**.82
        n = np.array([0, math.sin(a)*.9+.1, -math.cos(a)*.8])
        return np.array([t*L/2*(1+.05*(z/D)*abs(t)**6), k*y, z])+np.array([0, k*n[1], n[2]])*off
    N = 5
    for k in (-1, 1):
        for i in range(N):
            q0, q1 = max(0, i/N-.03), (i+1)/N
            tone = np.array([1., .95, .86])*g.uniform(.68, 1.08)*col
            for inn in (0, 1):                              # each strake its own board, bent to her: seen from both sides
                off = lambda e: (.026-.016*e if not inn else -.004-.002*e)
                f_ = lambda u, e: put(at_(math.sin((2*u-1)*math.pi/2), q0+(q1-q0)*e, k, off(e)))
                w_ = lambda u, e: (put(at_(math.sin((2*u-1)*math.pi/2), (q0+q1)/2, k, .2))-put(at_(math.sin((2*u-1)*math.pi/2), (q0+q1)/2, k)))*(-1 if inn else 1)
                cover.skin(m, f_, G, f"board{i % 4}", w_, wide=L/14, high=.12, col=tone*(.62 if inn else 1.), along="u", seed=seed+i*3+k)
            e_ = np.array([[put(at_(t, q0, k, d)) for t in T] for d in (.026, .008)])      # the lap's own edge
            w = np.cross(e_[0, 8]-e_[0, 7], e_[1, 7]-e_[0, 7]) @ (put([0, 0, -1.])-put([0, 0, 0]))
            m.grid(G.mat, e_, np.stack(np.broadcast_arrays((T*L/2/G.metres)[None], np.asarray(G.v("beam0", np.array([.1, .2])))[:, None]), -1), .42*np.ones(e_.shape), True, back=bool(w < 0))
        F.limb(m, put([at_(t, 1., k, .006) for t in T]), .026, G, "beam1", 6, 1.05*col, tip=False)
    for e in (-1, 1):                                       # stem and stern, that stand over the rail and turn in
        P = [[e*L/2*x, 0, z] for x, z in ((.62, keel(.62)-.01), (.86, keel(.86)), (.97, D*.75), (1.05, D*1.35), (1.075, D*1.85), (1.03, D*2.05))]
        F.limb(m, put(P), [.030, .034, .036, .034, .030, .018], G, "beam0", 7, .85*col)
    for t in np.linspace(-.66, .66, 8):
        F.limb(m, put([at_(t, q, k, -.022) for k, Q in ((-1, (1., .8, .55, .3, .06)), (1, (.06, .3, .55, .8, 1.))) for q in Q]), .017, G, "beam1", 5, .78*col, tip=False)
    for t in (-.42, .05, .46):
        a, b = put(at_(t, .86, -1, -.01)), put(at_(t, .86, 1, -.01))
        craft.member(m, a, b, .17, .030, G, f"board{int(abs(t)*9) % 4}", up=Rz @ [0, 0, 1.], col=.95*col, seed=seed+int(t*50) % 90)


class House:
    """long runs along x, wide along y. Its roof is a boat's back of skins over hoops; its walls are upright boards, silvered and patched."""
    def __init__(self, long, wide, z, wall=2.3, roof=2.6, door=("s", 0.), windows=(), seed=0, hoops=1.5, over=.55):
        self.X, self.Y, self.z, self.wall, self.roof, self.door, self.windows, self.seed, self.over = long/2, wide/2, z, wall, roof, door, windows, seed, over
        n = max(2, round(long/hoops))
        self.xs = np.linspace(-self.X+.06, self.X-.06, n+1)
        self.sides = dict(s=((-self.X, -self.Y), (self.X, -self.Y), -math.pi/2), n=((self.X, self.Y), (-self.X, self.Y), math.pi/2), e=((self.X, -self.Y), (self.X, self.Y), 0.), w=((-self.X, self.Y), (-self.X, -self.Y), math.pi))

    def arc(self, y, off=0.):
        """The roof's height over the wall's top at y across."""
        t = np.clip(np.abs(y)/(self.Y+off), 0, 1)
        return (self.roof+off)*(1-t**2.3)**.62

    def holes(self, side):
        """[(from, to, foot, top)] of a side, measured along it from its first corner."""
        a, b, _ = self.sides[side]
        L = math.dist(a, b)
        at = lambda x: L/2+(x if side in "se" else -x)
        out = [(at(self.door[1])-DOOR[0]/2, at(self.door[1])+DOOR[0]/2, 0., DOOR[1])] if self.door and self.door[0] == side else []
        return out+[(at(x)-WIN[0]/2, at(x)+WIN[0]/2, WIN[2], WIN[2]+WIN[1]) for k, x in self.windows if k == side]

    def walls(self, m, inner):
        """Upright boards between the openings, each its own width and tone; the two ends go up under the roof."""
        g = np.random.default_rng(self.seed+(3 if inner else 0))
        for k, (a, b, turn) in self.sides.items():
            a, b = np.array(a), np.array(b)
            L = math.dist(a, b)
            u = (b-a)/L
            o = K.out(turn)
            c = (-THIN/2 if inner else THIN/2)
            H, x = self.holes(k), 0.
            while x < L-.02:
                w = min(g.uniform(.17, .30), L-x)
                mid = x+w/2
                y = (np.array([*(a+u*mid), 0]) @ K.side(turn))
                top = self.wall+.06 if k in "sn" else self.wall+self.arc(y)-.03
                cut = [(p, q) for l, r, p, q in H if l-.02 < mid < r+.02]
                spans = [(-.12, top)] if not cut else [s for s in ((-.12, cut[0][0]-.02), (cut[0][1]+.02, top)) if s[1]-s[0] > .06]
                t = (.62 if inner else .92)*g.uniform(.72, 1.12)
                for p, q in spans:
                    if not inner and g.random() < .25 and p < 0:
                        p -= g.uniform(.05, .3)
                    e = np.array([*(a+u*mid), self.z])+o*(c+g.uniform(-.008, .008))
                    craft.member(m, e+[0, 0, p], e+[0, 0, q], w-.012, .035, G, f"board{int(g.integers(4))}", up=o, arris=0., col=(t*1.22, t*1.02, t*.80) if inner else (t, t*.97, t*.92), seed=int(g.integers(999)), ends=(False, not inner))
                x += w
            for z in ((.18, self.wall-.12) if not inner else (self.wall-.10,)):      # rails that the boards are pegged to
                X = [(0., L)]
                for l, r, p, q in H:
                    if p < z < q:
                        X = [s for x0, x1 in X for s in ((x0, l-.04), (r+.04, x1))]
                for x0, x1 in X:
                    if x1-x0 > .2:
                        craft.member(m, np.array([*(a+u*x0), self.z+z])+o*(c+math.copysign(.05, c)), np.array([*(a+u*x1), self.z+z])+o*(c+math.copysign(.05, c)), .06, .12, G, "beam1", col=.9 if not inner else .7, seed=int(z*7))
            for l, r, p, q in H:
                e = np.array([*(a+u*(l+r)/2), self.z+p])
                if p > 0:
                    lit(m, e+o*c*.7, turn if not inner else turn+math.pi, r-l, q-p)
                else:                                       # the door's frame
                    for x in (l-.05, r+.05):
                        f = np.array([*(a+u*x), self.z])+o*c
                        craft.member(m, f-[0, 0, .05], f+[0, 0, q+.06], .13, .17, G, "beam0", up=o, col=.9)
                    f = np.array([*(a+u*(l+r)/2), self.z+q+.09])+o*c
                    s = np.array([*u, 0])
                    craft.member(m, f-s*(DOOR[0]/2+.24), f+s*(DOOR[0]/2+.24), .20, .16, G, "beam1", col=.95)
            if inner:
                for x0, x1, z0, z1 in self._solid(k, L):
                    f = np.array([*(a+u*(x0+x1)/2), self.z+(z0+z1)/2])+o*.05
                    m.solid(f, (x1-x0, .16, z1-z0), math.atan2(u[1], u[0]))
            else:
                for x0, x1, z0, z1 in self._solid(k, L):
                    m.solid(np.array([*(a+u*(x0+x1)/2), self.z+(z0+z1)/2]), (x1-x0, .16, z1-z0), math.atan2(u[1], u[0]))

    def _solid(self, k, L):
        d = [h for h in self.holes(k) if h[2] == 0]
        return [(0, L, -.1, self.wall)] if not d else [(0, d[0][0], -.1, self.wall), (d[0][1], L, -.1, self.wall)]

    def posts(self, m):
        for x in (*self.xs[::2],):
            for y in (-self.Y-.10, self.Y+.10):
                if self.door and self.door[0] == ("s" if y < 0 else "n") and abs(x-self.door[1]) < .85:
                    continue
                F.limb(m, [(x, y, self.z-.3), (x+.01, y, self.z+self.wall*.5), (x, y, self.z+self.wall+.10)], .085, G, "beam0", 7, .95)

    def roofing(self, m, seed=0, gone=0.):
        """Skins of eel over a mat over hoops: each skin over two below, tied through at its corners; the hoops stand out past the ends."""
        z, g = self.z+self.wall, np.random.default_rng(self.seed+9)
        Yo = self.Y+.34
        X = self.X+self.over
        ys = Yo*np.sin(np.linspace(-math.pi/2, math.pi/2, 13))
        P = lambda x, y, up=0.: np.array([x, y, z-.10+self.arc(y, .34)+up+.05*math.sin(x*2.1)*(1-abs(y)/Yo)])
        N = lambda y: F.unit(np.array([0, (self.arc(y-.03, .34)-self.arc(y+.03, .34))/.06, 1.]))
        for a, b in ((-1, 1),):
            Q = np.array([[P(x, y) for x in np.linspace(-X, X, 9)] for y in ys])
            cover.mat_over(m, Q, S, fringe=.12, hem=True, thick=.03, col=.62, out=(0, 0, 1), seed=self.seed)
        s = np.linspace(-1, 1, 200)
        arc = np.array([P(0, Yo*math.sin(t*math.pi/2)) for t in s])
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(arc, axis=0), axis=1))]
        half = run[-1]/2
        yy = lambda d, k: k*abs(float(np.interp(half+d, run, arc[:, 1])))      # d metres down the slope from the crown on the side k
        rows = K.dyes()
        from sheets import cloth
        from den_paint import CLOTHS
        c0 = cloth.cells(CLOTHS)
        for k in (-1, 1):                                   # hides and eel skins of every size, each lapped over the one below, none the colour of its neighbour
            d = half+.05
            course = 0
            while d > .12:
                long = g.uniform(1.15, 1.45)
                top = max(0., d-long)
                x = -X-.12+(.5 if course % 2 else 0.)*g.uniform(.5, 1.)
                x = -X-.12 if course % 2 == 0 else x-.5
                while x < X:
                    w = g.uniform(.95, 1.65)
                    if g.random() >= gone:
                        i, cell = int(g.integers(4)), c0["eel" if g.random() < .45 else "hide"]
                        up = .03+.022*(int(x*7) % 3)+.02*(course % 2)
                        s_, t_ = np.linspace(0, 1, 5), np.linspace(0, 1, 5)
                        rag = g.uniform(-.17, .10, 5)
                        G_ = np.array([[P(np.clip(x+w*q, -X-.14, X+.14), yy(min(top+(d-top)*t+rag[j]*(t == 1.), half-.01), k), 0)+N(yy(min(top+(d-top)*t, half-.01), k))*(up+.05*t+.035*math.sin(q*math.pi)*math.sin(t*math.pi)+.012*g.normal()) for j, q in enumerate(s_)] for t in t_])
                        UV = np.array([[((i+.30+.40*q)/4, 1-cell[1]-(cell[3]-cell[1])*(.20+.58*t)) for q in s_] for t in t_])
                        tone = np.array(((.95, .80, .62), (.72, .70, .52), (1.15, .66, .40), (.62, .58, .52), (.88, .84, .66))[int(g.integers(5))])*g.uniform(.72, 1.12)
                        edge = np.ones((5, 5))
                        edge[[0, -1]], edge[:, [0, -1]] = .72, .78
                        m.grid(CLOTH, G_, UV, edge[..., None]*tone, True, back=k > 0)
                    x += w*.84
                d -= long*.72
                course += 1
            for x_ in np.arange(-X+.35, X, 1.18):           # poles down the slope over every seam, and
                x0 = x_+g.normal(0, .06)
                F.limb(m, [P(x0+.03*math.sin(q*9), yy(half*q, k), 0)+N(yy(half*q, k))*.17 for q in np.linspace(.03, .99, 8)], .030, G, "beam0", 5, g.uniform(.75, 1.))
            for q in np.linspace(.18, .95, 4):              # battens lashed over them against the wind
                F.limb(m, [P(x_, yy(half*q, k), 0)+N(yy(half*q, k))*(.15+.02*math.sin(x_*3)) for x_ in np.linspace(-X-.2, X+.2, 9)], .028, G, "beam1", 5, .92)
        for x in (-X-.02, *self.xs[1:-1:2], X+.02):         # hoops: the two at the ends stand clear and carry the outline
            e = abs(x) > self.X
            Q = [P(x, y, .10 if e else .12) for y in Yo*np.sin(np.linspace(-1, 1, 11)*math.pi/2)]
            Q = [Q[0]-[0, 0, .35], *Q, Q[-1]-[0, 0, .35]]
            F.limb(m, Q, .055 if e else .035, G, "beam0", 7 if e else 5, .95, tip=True)
        F.limb(m, [P(x, 0, .13) for x in np.linspace(-X-.35, X+.35, 7)], .05, G, "beam1", 7, 1.)
        for x in (-X-.02, X+.02):
            craft.bind(m, P(x, 0, .12), (1, 0, 0), .075, 4, S, rope=.012, sides=8)

    def outside(self, m, seed=0, gone=0.):
        self.walls(m, False)
        self.posts(m)
        self.roofing(m, seed, gone)
        self.floor(m)
        return m

    def floor(self, m, hole=None, col=.85, solid=True, over=.0):
        r = box(-self.X-over, -self.Y-over, self.X+over, self.Y+over)
        if hole is not None:
            r = r.difference(box(*hole))
        cover.boards_over(m, r, (0, 1.), self.z, G, w=.24, thick=.05, col=col, over=(0, 0), seed=self.seed, under=True)
        for y in np.linspace(-self.Y+.15, self.Y-.15, 4):
            for x0, x1 in ([(-self.X, self.X)] if hole is None or not hole[1]-.1 < y < hole[3]+.1 else [(-self.X, hole[0]), (hole[2], self.X)]):
                if x1-x0 > .1:
                    craft.member(m, (x0, y, self.z-.14), (x1, y, self.z-.14), .12, .17, G, "beam0", col=.7, seed=int(y*10))
        if solid:
            for p in (shapely.box(-self.X-over, -self.Y-over, self.X+over, self.Y+over),) if hole is None else [box(-self.X, -self.Y, hole[0], self.Y), box(hole[2], -self.Y, self.X, self.Y), box(hole[0], -self.Y, hole[2], hole[1]), box(hole[0], hole[3], hole[2], self.Y)]:
                x0, y0, x1, y1 = p.bounds
                if x1-x0 > .02 and y1-y0 > .02:
                    m.solid(((x0+x1)/2, (y0+y1)/2, self.z-.10), (x1-x0, y1-y0, .2))

    def legs(self, m, bed, at=(0, 0), nx=4, ny=3, skip=None, seed=0):
        """Tall thin stilts from the lake's bed, set a little askew, tied with raking braces. bed(x, y) gives the bed's height."""
        g = np.random.default_rng(self.seed+seed+5)
        X, Y = np.linspace(-self.X+.1, self.X-.1, nx), np.linspace(-self.Y+.1, self.Y-.1, ny)
        foot = {}
        for i, x in enumerate(X):
            for j, y in enumerate(Y):
                if skip and skip(x, y):
                    continue
                f = np.array([x+g.normal(0, .14)+.06*np.sign(x), y+g.normal(0, .14)+.12*np.sign(y), 0])
                f[2] = bed(at[0]+f[0], at[1]+f[1])-.4
                t = np.array([x, y, self.z-.2])
                foot[i, j] = (f, t)
                F.limb(m, [f, f+(t-f)*.35+[g.normal(0, .03), g.normal(0, .03), 0], f+(t-f)*.7, t], [.115, .10, .092, .085], G, "beam0", 7, np.array([[.42, .42, .36], [.55, .56, .46], [.92, .90, .86], [.95, .93, .9]]))
                m.solid((f+t)/2, (.2, .2, float(t[2]-f[2])))
                craft.bind(m, t-[0, 0, .12], (0, 0, 1.), .09, 4, S, rope=.012, sides=7)
                for e in ((1, 0), (-1, 0), (0, 1), (0, -1)):      # knees that spread its head under the floor
                    q = t+np.array([e[0]*.62, e[1]*.62, .06])
                    if abs(q[0]) < self.X+.05 and abs(q[1]) < self.Y+.05 and g.random() < .8:
                        F.limb(m, [t-[0, 0, .72], (t+q)/2-np.array([e[0]*.06, e[1]*.06, .30]), q], [.048, .054, .044], G, "beam1", 6, .88)
        at_ = lambda p, z: p[0]+(p[1]-p[0])*np.clip((z-p[0][2])/(p[1][2]-p[0][2]), 0, 1)
        for (i, j), p in foot.items():
            for q in ((i+1, j), (i, j+1)):
                if q in foot and (i+j+(q[0] > i)) % 2 == 0:
                    r = foot[q]
                    F.limb(m, [at_(p, .45), at_(r, self.z-.55)], .045, G, "beam1", 5, .85)
        return foot

    def inside(self, m, hole=None):
        self.walls(m, True)
        self.floor(m, hole, np.array((.98, .82, .66)))
        z = self.z+self.wall
        ys = self.Y*np.sin(np.linspace(-math.pi/2, math.pi/2, 13))
        Q = np.array([[(x, y, z+self.arc(y)) for x in np.linspace(-self.X, self.X, 7)] for y in ys])
        import den_rich as R_                               # reed laid thick up the slope, held by laths a hand apart, over hoops of whole poles
        from lite import strand
        g = np.random.default_rng(self.seed+31)
        yy = self.Y*np.sin(np.linspace(0, math.pi/2, 12))
        XX = np.linspace(-self.X, self.X, 15)
        for k in (-1, 1):
            P = np.array([[(x, k*y, z+self.arc(y)+.02*math.sin(x*3+y*2)) for x in XX] for y in yy[::-1]])
            N_ = np.array([[F.unit([0, -k*max(.02, (self.arc(max(0, y-.04))-self.arc(min(self.Y, y+.04)))/.08), -1.]) for x in XX] for y in yy[::-1]])
            tone = np.array([[g.uniform(.72, 1.1)*np.array((1.05, .84, .58)) for _ in XX] for _ in yy])
            strand.overhead(m, P, N_, S, tone)
        A_ = np.array([(y, self.arc(y)) for y in self.Y*np.sin(np.linspace(-math.pi/2, math.pi/2, 80))])
        run_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A_, axis=0), axis=1))]
        for d in np.arange(.22, run_[-1]-.1, .37):
            y, q = np.interp(d, run_, A_[:, 0]), np.interp(d, run_, A_[:, 1])
            F.limb(m, [(x, y*.985, z+q-.045+.012*math.sin(x*4+d*7)) for x in np.linspace(-self.X, self.X, 9)], .020+.006*math.sin(d*9), G, "beam1", 5, g.uniform(.7, 1.), tip=False)
        for x in self.xs:
            R_.log(m, [np.array([x+.02*math.sin(y*3+x), y*.97, z+self.arc(y)-.115]) for y in ys], np.full(len(ys), .062), G, "beam0", int(abs(x)*9), .82, 8, 2)
            for y in (0., -self.Y*.62, self.Y*.62):
                R_.lashing(m, [x, y*.97, z+self.arc(y)-.115], (0, 1., -np.sign(y)*.5), .066, 4, .012)
            for y in (-self.Y+.05, self.Y-.05):
                if not (self.door and abs(x-self.door[1]) < .72 and (y < 0) == (self.door[0] == "s")) and not any(abs(x-w) < .52 and (y < 0) == (k == "s") for k, w in self.windows if k in "sn"):
                    craft.member(m, (x, y, self.z), (x, y, z+.05), .11, .11, G, "beam1", col=.8, seed=int(x*7))
        for x in self.xs[1:-1:1]:                           # ties from wall to wall, where things may hang
            R_.log(m, [(x, y, z-.03+.05*math.cos(y/self.Y*1.5)) for y in np.linspace(-self.Y+.05, self.Y-.05, 7)], np.full(7, .070), G, "beam0", int(abs(x)*13)+3, .8, 8, 3)
            for k in (-1, 1):                               # a knee to each end of it, and rope where they meet
                if any(abs(x-w) < .62 and (k < 0) == (q == "s") for q, w in self.windows if q in "sn"):
                    continue
                F.limb(m, [(x, k*(self.Y-.06), z-.78), (x, k*(self.Y-.34), z-.34), (x, k*(self.Y-.82), z-.04)], [.044, .050, .040], G, "beam1", 7, .84)
                R_.lashing(m, [x, k*(self.Y-.62), z-.05], (0, 1., 0), .080, 5, .014)
        for t in (-.62, 0., .62):
            y = self.Y*t
            F.limb(m, [(x, y, z+self.arc(y)-.15) for x in (-self.X, 0, self.X)], .035, G, "beam1", 5, .75)
        return m


def door(w=DOOR[0], h=DOOR[1], seed=0):
    """The lake's door: three wide boards on two ledges, a patch of eel skin nailed over the draught, a rope to pull. Stands at the origin, looks along +x."""
    from lite.mesh import Mesh
    m, g = Mesh(), np.random.default_rng(seed)
    e = np.linspace(-w/2+.02, w/2-.02, 4)
    for i in range(3):
        craft.member(m, (0, (e[i]+e[i+1])/2, .02), (0, (e[i]+e[i+1])/2, h-.02), e[1]-e[0]-.008, .05, G, f"board{i}", up=(1, 0, 0), col=g.uniform(.7, .95), seed=i)
    for z in (.42, h-.42):
        for x in (-.045, .045):
            craft.member(m, (x, -w/2+.06, z), (x, w/2-.06, z), .04, .16, G, "board3", col=.85, seed=int(z*5))
    from sheets import cloth
    from den_paint import CLOTHS
    c = cloth.cells(CLOTHS)["eel"]
    m.grid(CLOTH, [[(.032, y, z) for y in (-.40, 0, .40)] for z in (1.55, 1.1, .66)], [[(.255+.24*q, 1-c[1]-(c[3]-c[1])*(1-t)) for q in (0, .5, 1)] for t in (.98, .5, .02)], .9, True)
    F.limb(m, [(.05+.05*math.sin(t*math.pi), -w/2+.15, 1.02+.26*t) for t in np.linspace(0, 1, 6)], .013, S, "rope", 6)
    m.solid((0, 0, h/2), (.12, w-.04, h-.02))
    return m


def hoop_skin(m, at, a, r=.42, kind="hide", seed=0, tall=1.25):
    """A skin laced in a bent hoop to dry, hung by a cord. at: its middle; a: the way it looks."""
    g = np.random.default_rng(seed)
    at, s, o = np.asarray(at, float), K.side(a), K.out(a)
    up = np.array([0, 0, 1.])
    A = np.linspace(0, math.tau, 17)
    R = np.array([at+s*math.cos(t)*r+up*math.sin(t)*r*tall for t in A])
    F.limb(m, R, .017, W, "beam1", 5, (1.2, 1.05, .85), tip=False)
    from sheets import cloth
    from den_paint import CLOTHS
    c = cloth.cells(CLOTHS)[kind]
    i = int(g.integers(4))
    X, Y = np.linspace(-1, 1, 5), np.linspace(-1, 1, 5)
    tone = np.array((1., .92, .80))*g.uniform(.75, 1.15)
    Q = np.array([[at+s*x*r*.90+up*y*r*tall*.90+o*(.05*(1-x*x)*(1-y*y)*(1+.4*g.normal())+.018*math.cos(x*5+y*3+seed)*max(abs(x), abs(y))) for x in X] for y in Y])
    for k in (1, -1):
        m.grid(CLOTH, Q+o*.004*k, [[((i+.5+.49*x)/4, 1-c[1]-(c[3]-c[1])*(.5-.49*y)) for x in X] for y in Y], tone, True, back=bool((np.cross(Q[0, 1]-Q[0, 0], Q[1, 0]-Q[0, 0]) @ o < 0) == (k > 0)))
    for j in range(16):                                     # its lacing
        t = j*math.tau/16+.2
        d = s*math.cos(t)*r+up*math.sin(t)*r*tall
        F.limb(m, [at+d, at+d*(.62 if j % 2 else .70)+o*.02], .006, S, "rope", 3, 1., tip=False)
    craft.rope(m, [at+up*r*tall, at+up*(r*tall+.22)], .007, S, sides=3, tail=False)


def net(m, q, nu=9, nv=6, sag=.25, seed=0, floats=True):
    """A fishing net hung over four corners (top left, top right, bottom right, bottom left): crossing cords that belly out, cork and gourd along its head."""
    a, b, c, d = (np.asarray(v, float) for v in q)
    n = F.unit(np.cross(b-a, d-a))
    f = lambda u, v: (a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v+n*sag*.35*math.sin(math.pi*u)*math.sin(math.pi*v)-np.array([0, 0, sag])*math.sin(math.pi*u)*(.35+.65*v)
    for i in range(nu+1):
        for e in (-1, 1):                                   # both ways on the slant, as a net hangs
            P = [f(u, v) for v in np.linspace(0, 1, 5) for u in [i/nu+e*v*.45] if -.001 <= u <= 1.001]
            if len(P) > 1:
                F.limb(m, P, .006, S, "rope", 3, (.78, .74, .62), tip=False)
    craft.rope(m, [f(u, 0) for u in np.linspace(0, 1, 7)], .013, S, sides=4, tail=False)
    craft.rope(m, [f(u, 1) for u in np.linspace(0, 1, 7)], .010, S, sides=3, tail=False)
    if floats:
        for u in np.linspace(.08, .92, 6):
            ball(m, f(u, 0)-[0, 0, .05], .055, (1.05, .85, .6) if int(u*10) % 2 else (.8, .5, .35))


def ball(m, at, r, col=1., tall=1.):
    """A cork, a gourd's belly, a float of clay."""
    B = np.linspace(-math.pi/2, math.pi/2, 6)
    m.lathe("LmGoods", at, [(max(.004, r*math.cos(b)), r*tall*math.sin(b)) for b in B], 8, np.interp(np.arange(6), [0, 5], [.75, 1.]))


def gourd(m, at, h=.34, seed=0):
    """A bottle gourd on a cord."""
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    craft.rope(m, [at+[0, 0, .06], at], .006, S, sides=3, tail=False)
    m.lathe("LmGoods", at-[0, 0, h], [(.01, 0), (h*.24, h*.06), (h*.30, h*.22), (h*.22, h*.42), (h*.10, h*.56), (h*.13, h*.70), (h*.07, h*.90), (.012, h)], 10, np.array([.6, .8, .95, 1., .85, 1., .9, .7])*g.uniform(.8, 1.1))


def eel(m, at, h=.85, seed=0):
    """An eel split and hung to smoke."""
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    P = [at+[.03*math.sin(t*7+seed), .02*math.cos(t*5+seed), -h*t] for t in np.linspace(0, 1, 8)]
    F.limb(m, P, np.array([.012, .030, .036, .036, .032, .026, .018, .005]), S, "bark", 6, np.array((.62, .58, .48))*g.uniform(.7, 1.1))


def strung(m, a, b, n=7, seed=0, kinds="ge", sag=.10):
    """A cord across a room or a gallery with things on it to dry: g gourds, e eels, h herbs, s a strip of shells."""
    import den_room
    P = np.array(craft.sag(a, b, sag, 8))
    craft.rope(m, P, .011, S, sides=4, tail=False)
    g = np.random.default_rng(seed)
    for i in range(n):
        t = (i+.5+g.uniform(-.2, .2))/n*8
        p = np.array([np.interp(t, range(len(P)), P[:, k]) for k in range(3)])
        k = kinds[int(g.integers(len(kinds)))]
        if k == "g":
            den_room.hang(m, "HungGourd", p, g.uniform(0, 6))
        elif k == "e":
            den_room.hang(m, "HungEel", p, g.uniform(0, 6))
        elif k == "h":
            den_room.bunch(m, p, .40, seed*9+i)
        else:
            for j in range(6):
                m.lathe("LmShell", p-[0, 0, .07+.085*j], [(.004, -.012), (.045, 0), (.004, .014)], 7, 1.2)
            craft.rope(m, [p, p-[0, 0, .52]], .004, S, sides=3, tail=False)


def board_shelf(m, a, b, z, deep=.32, seed=0):
    """A plank shelf between two points of a wall, on two pegged brackets. a, b: its back edge's ends; it stands out to the left of a to b. Returns (its top's middle, the turn it looks out by, (long, deep, high))."""
    a, b = np.array([*a, z], float), np.array([*b, z], float)
    d = F.unit(b-a)
    n = np.array([-d[1], d[0], 0])
    for e, w_ in ((.27, .52), (.77, .46)):                  # two planks, neither quite straight
        craft.member(m, a+n*deep*e-[0, 0, .028], b+n*deep*(e+.01)-[0, 0, .028-.006*e], deep*w_-.008, .052, G, f"board{(seed+int(e*4)) % 4}", col=.98-.12*e, seed=seed+int(e*9))
    L = float(np.linalg.norm(b-a))
    for t in (.14, .86):
        p = a+d*L*t
        craft.member(m, p+n*.02-[0, 0, .085], p+n*deep*.95-[0, 0, .085], .075, .07, W, "beam1", col=.9)
        craft.member(m, p+n*.03-[0, 0, .42], p+n*.03-[0, 0, .05], .075, .055, W, "beam0", up=n, col=.85)
        F.limb(m, [p+n*.05-[0, 0, .38], p+n*deep*.38-[0, 0, .30], p+n*deep*.74-[0, 0, .17], p+n*deep*.84-[0, 0, .10]], [.030, .034, .032, .024], W, "beam1", 6, .95)
    m.solid((a+b)/2+n*deep/2-[0, 0, .03], (L, deep, .06), math.atan2(d[1], d[0]))
    return (a+b)/2+n*deep/2+[0, 0, .004], math.atan2(n[1], n[0]), (L-.06, deep-.04, .34)


def pipe(m, at, h=1.6, r=.11, seed=0):
    """A crooked chimney of clay pipes stuck one in another, with a hat of bent tin. Returns where the smoke comes out."""
    at = np.asarray(at, float)
    p = at
    for i in range(3):
        q = p+[.05*math.sin(seed+i*2), .05*math.cos(seed+i*3), h/3]
        F.limb(m, [p-[0, 0, .05], p+(q-p)*.12, p+(q-p)*.16, q], [r*1.22, r*1.22, r, r*.97], S, "cane", 9, (.52, .42, .34))
        p = q
    F.limb(m, [p+[0, 0, .10], p+[0, 0, .22]], [r*1.9, .02], G, "beam1", 9, .5)
    for k in range(3):
        F.limb(m, [p+K.out(k*2.1)*r*.9-[0, 0, .05], p+K.out(k*2.1)*r*1.3+[0, 0, .14]], .010, G, "beam1", 4, .6)
    return p+[0, 0, .08]


def rail(m, line, z, posts=1.6, gaps=(), high=.95):
    """A thin rail along a deck's edge, its posts lashed. gaps: (from, to) in metres along it."""
    P = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = max(1, round(s[-1]/posts))
    at = lambda t: np.array([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1]), z])
    T = [t for t in np.linspace(.08, s[-1]-.08, n+1)]
    ok = lambda t: not any(a < t < b for a, b in gaps)
    for t in T:
        if ok(t):
            F.limb(m, [at(t)-[0, 0, .3], at(t)+[0, 0, high]], [.05, .04], G, "beam0", 6, .95)
    for a, b in zip(T, T[1:]):
        if ok((a+b)/2) and ok(a) and ok(b):
            craft.rope(m, craft.sag(at(a)+[0, 0, high*.52], at(b)+[0, 0, high*.52], .05, 4), .012, S, sides=4, tail=False)
            F.limb(m, [at(a)+[0, 0, high-.05], at(b)+[0, 0, high-.05]], .032, G, "beam1", 5, 1.)
            d = at(b)-at(a)
            m.solid((at(a)+at(b))/2+[0, 0, high/2], (float(np.linalg.norm(d)), .08, high), math.atan2(d[1], d[0]))


def deck(m, poly, z, bed=None, at=(0, 0), along=(1, 0), step=2.6, seed=0):
    """A boarded deck over any outline, on thin piles."""
    g = np.random.default_rng(seed)
    r = Polygon(poly).buffer(0)
    cover.boards_over(m, r, along, z, G, w=.26, thick=.055, col=.92, over=(0, .06), seed=seed)
    x0, y0, x1, y1 = r.bounds
    for x in np.arange(x0+.2, x1, step):
        for y in np.arange(y0+.2, y1+.1, max(.9, min(step, y1-y0-.4))):
            if r.contains(shapely.Point(x, y)) and bed:
                b = bed(at[0]+x, at[1]+y)
                if b > z-.2:
                    continue
                F.limb(m, [(x+g.normal(0, .10), y+g.normal(0, .10), b-.3), (x, y, z-.05)], [.095, .08], G, "beam0", 7, np.array([[.45, .46, .38], [.9, .88, .84]]))
    from lite import collide
    collide.slab(m, r, lambda x, y: z+0*x, .3)


def flight(m, a, b, w=1.1, seed=0, rail_=True):
    """An open stair from a (its foot) to b (the edge of the floor above): two strings, a tread each 0.2 of rise."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(2, round((b[2]-a[2])/.21))
    d = F.unit((b-a)*[1, 1, 0])
    s = np.array([-d[1], d[0], 0])
    for k in (-1, 1):
        craft.member(m, a+s*k*w/2-[0, 0, .10], b+s*k*w/2-[0, 0, .10], .07, .22, G, "beam0", col=.9, seed=k+2)
        if rail_:
            F.limb(m, [a+s*k*w/2+[0, 0, .95], b+s*k*w/2+[0, 0, .95]], .032, G, "beam1", 6, 1.)
            for t in (.04, .5, .97):
                p = a+(b-a)*t+s*k*(w/2+.02)
                F.limb(m, [p-[0, 0, .1], p+[0, 0, .97]], .04, G, "beam0", 6, .95)
    run = float(np.linalg.norm((b-a)*[1, 1, 0]))/n
    for i in range(n):
        p = a+(b-a)*(i+.5)/n
        z = a[2]+(b[2]-a[2])*(i+1)/n-(.02 if i == n-1 else 0)
        p[2] = z-.025
        craft.member(m, p-s*w/2, p+s*w/2, run+.05, .045, G, f"board{i % 4}", col=.95, seed=seed+i)
    q = [a-s*w/2, a+s*w/2, b-s*w/2, b+s*w/2]
    m.hull([p-[0, 0, t] for p in q for t in (0., .3)])


def lamp_pole(m, at, bed, h=3.6, seed=0, reach=.7, turn=0.):
    """A lamp far out over the water on one thin pole. Returns where its light is."""
    at = np.asarray(at, float)
    d = K.out(turn)
    P = [np.array([at[0], at[1], bed-.4]), at+[.05, 0, h*.4], at+[0, 0, h], at+d*reach*.6+[0, 0, h+.18], at+d*reach+[0, 0, h+.10]]
    F.limb(m, P, [.10, .085, .065, .04, .03], G, "beam0", 7, np.array([[.45, .46, .38], *[[.95, .92, .88]]*4]))
    return K.lantern(m, P[-1], .46, .16)


def skin_rack(m, at, a, w=2.6, h=2.1, seed=0, kind="eel", foot=0.):
    """A drying rack: two leaning poles a side, a bar, skins pegged over it."""
    at, s, o = np.asarray(at, float), K.side(a), K.out(a)
    for k in (-1, 1):
        for q in (-1, 1):
            F.limb(m, [at+s*k*w/2+o*q*.35-[0, 0, foot], at+s*k*(w/2-.03)-o*q*.05+[0, 0, h+.12]], [.045, .035], G, "beam1", 6, 1.)
    F.limb(m, [at+s*(-w/2-.25)+[0, 0, h], at+[0, 0, h-.03], at+s*(w/2+.25)+[0, 0, h]], .035, G, "beam0", 6, 1.)
    g = np.random.default_rng(seed)
    n = max(2, round(w/.85))
    for i in range(n):
        x = -w/2+(i+.5)*w/n
        p = at+s*x+[0, 0, h+.03]
        L = g.uniform(.95, 1.25)
        m.add(wares.cloth([p-s*.36+o*.04, p+s*.36+o*.04, p+s*.34+o*.12-[0, 0, L], p-s*.34+o*.12-[0, 0, L]], K.dyes(), kind, sag=.03, hem="raw", seed=seed+i))
    m.solid(at+[0, 0, h/2], (w, .5, h), a+math.pi/2)


def stone_door(m, at, a, w, h, sunk=0.):
    """A low round stone doorway: dressed blocks set in an arch, a sill, tails cut in its two foot stones. at: the foot of its middle."""
    at, s, o = np.asarray(at, float), K.side(a), K.out(a)
    A = F.arch(w+.02, h+.01, 12)
    B = F.arch(w+.78, h+.42, 12)
    for i in range(len(A)-1):
        k = [A[i], A[i+1], B[i+1], B[i]]
        g = np.random.default_rng(i+int(w*10))
        d = .30+g.uniform(-.04, .06)
        c = np.mean(k, 0)
        q = [c+(np.array(p)-c)*.965 for p in k]
        f = [at+s*x+[0, 0, z]+o*d for x, z in q]
        r = [at+s*x+[0, 0, z]-o*.25 for x, z in k]
        t = np.array([1., .99, .95])*g.uniform(.72, 1.0)
        uv = lambda P: [(float(p @ s)*.25+i*.21, float(p[2])*.25+i*.13) for p in P]
        nn = np.cross(f[1]-f[0], f[2]-f[0]) @ o
        m.quad(STONE, *(f if nn > 0 else f[::-1]), uv(f if nn > 0 else f[::-1]), t)
        for j in range(4):
            e = [f[j], f[(j+1) % 4], r[(j+1) % 4], r[j]]
            cc = at+s*c[0]+[0, 0, c[1]]
            v = np.cross(e[1]-e[0], e[2]-e[0]) @ (np.mean(e, 0)-cc-o*(np.mean(e, 0)-cc) @ o)
            e = e if v > 0 else e[::-1]
            m.quad(STONE, *e, uv(e), t*.8)
    for k in (-1, 1):
        m.solid(at+s*k*(w/2+.2)+[0, 0, h/2], (.6, .38, h), a)


FRONTS = ("plank", "reed", "mat", "skin")


def half_front(m, at, a, line, make="plank", door=None, windows=(), inner=False, seed=0):
    """What shuts a dome cut in half: a front of planks, reed, mats or skins up to the stone's own round, with its door and its windows. line: Chamber.slice's, foot to foot; at: the middle of the cut's foot, a: the turn it looks out by. door: (across, wide, high)."""
    at, o = np.asarray(at, float), K.out(a)
    s = K.side(a)
    L = np.asarray(line, float)
    X = L[:, 0]
    top = lambda x: float(np.interp(x, L[:, 0], L[:, 1]))
    g = np.random.default_rng(seed)
    c = -.05 if inner else .05
    holes = ([(door[0]-door[1]/2, door[0]+door[1]/2, 0., door[2])] if door else [])+[(x-WIN[0]/2, x+WIN[0]/2, WIN[2], WIN[2]+WIN[1]) for x in windows]
    back = Polygon([(x, z-.35 if z < .02 else z) for x, z in L])      # tar and moss behind the boards: no day between them
    for l, r, p, q in holes:
        back = back.difference(box(l-.03, p-.4 if p == 0 else p-.03, r+.03, q+.03))
    for T in F.tiles(back.buffer(0), np.linspace(X.min(), X.max(), 7), np.linspace(-.4, L[:, 1].max(), 5)):
        q = [at+s*x+[0, 0, z]+o*(c*.3) for x, z in T]
        m.tris(G.mat, [q if np.cross(q[1]-q[0], q[2]-q[0]) @ o*c > 0 else q[::-1]], [[(p @ s/2, .8+.04*p[2]) for p in (q if np.cross(q[1]-q[0], q[2]-q[0]) @ o*c > 0 else q[::-1])]], .10)
    x = X.min()+.04
    if make in ("plank", "skin", "mat") or inner:
        while x < X.max()-.05:
            w = min(g.uniform(.18, .31), X.max()-.03-x)
            mid = x+w/2
            t = min(top(x+.02), top(x+w-.02))+.05
            cut = [(p, q) for l, r, p, q in holes if l-.02 < mid < r+.02]
            for p, q in ([(-.35, t)] if not cut else [(-.35, cut[0][0]-.02), (cut[0][1]+.02, t)]):
                if q-p > .06:
                    e = at+s*mid+o*(c+g.uniform(-.008, .008))
                    k = (.62 if inner else .9)*g.uniform(.72, 1.12)
                    craft.member(m, e+[0, 0, p], e+[0, 0, q], w-.012, .035, G, f"board{int(g.integers(4))}", up=o, arris=0., col=(k, k*.97, k*.92), seed=int(g.integers(999)), ends=(False, False))
            x += w
    else:
        n = max(2, round((X.max()-X.min())/1.1))
        E = np.linspace(X.min()+.05, X.max()-.05, n+1)
        for x0, x1 in zip(E, E[1:]):
            cover.reed_wall(m, (*(at+s*x0+o*c)[:2],), (*(at+s*x1+o*c)[:2],), at[2], max(.2, top(x0)-.03), S, high1=max(.2, top(x1)-.03), seed=seed+int(x0*9))
    if make in ("skin", "mat") and not inner:
        for i, x in enumerate(np.linspace(X.min()+.7, X.max()-.7, 5)):
            h = top(x)-.15
            if any(l-.4 < x < r+.4 for l, r, p, q in holes) or h < .8:
                continue
            q = [at+s*(x+k*.5)+o*(c+.05)+[0, 0, z] for k, z in ((-1, h), (1, h), (1, max(.1, h-1.5)), (-1, max(.1, h-1.5)))]
            if make == "mat":
                cover.mat_over(m, q, S, sag=.02, fringe=.1, seed=i, out=o)
            else:
                m.add(wares.cloth(q, K.dyes(), "hide", sag=.02, hem="raw", seed=i))
    for z in (.45, 2.05):
        w = [x for x in np.linspace(X.min(), X.max(), 80) if top(x) > z+.12]
        spans = [(w[0], w[-1])]
        for l, r, p, q in holes:
            if p < z < q:
                spans = [v for x0, x1 in spans for v in ((x0, min(x1, l-.05)), (max(x0, r+.05), x1)) if v[1]-v[0] > .2]
        for x0, x1 in spans:
            craft.member(m, at+s*x0+o*c*2+[0, 0, z], at+s*x1+o*c*2+[0, 0, z], .07, .13, G, "beam0", col=.85, seed=int(z*9))
    for l, r, p, q in holes:
        e = at+s*(l+r)/2
        if p > 0:
            lit(m, e+o*c*1.5+[0, 0, p], a if not inner else a+math.pi, r-l, q-p)
        else:
            for x in (l-.05, r+.05):
                craft.member(m, at+s*x+o*c*1.4-[0, 0, .05], at+s*x+o*c*1.4+[0, 0, q+.05], .13, .16, G, "beam1", up=o, col=.9)
            craft.member(m, at+s*(l-.25)+o*c*1.4+[0, 0, q+.09], at+s*(r+.25)+o*c*1.4+[0, 0, q+.09], .18, .15, G, "beam0", col=.95)
    d = [h for h in holes if h[2] == 0]
    for x0, x1 in ([(X.min(), X.max())] if not d else [(X.min(), d[0][0]), (d[0][1], X.max())]):
        m.solid(at+s*(x0+x1)/2+[0, 0, 1.2], (.18, x1-x0, 2.5), a)

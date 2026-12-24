"""The thirty-four figures of Teel-Fen, from a post with fingers to the one who kneels.

Every figure looks along +y, stands on the ground at 0 and is rooted in it. Its own left is at -x. A figure is a few plain masses first
(grown.Body), then its head's marks, its hands, the roots it stands on and the strands that run up from the mud into its limbs.
WHO lists them from the far end to the tree: the order in which they were pared.
"""
import math

import numpy as np

import flesh
from hands import hand
from stock import SKIN, STRAND, Body, V, mesh, tube, unit
from grown import spline  # noqa: E402,I001

X, Y, Z = np.eye(3)


class Figure:
    def __init__(self, seed, learnt):
        """learnt: 0 at the first ones, 1 at the last: how well its grower knew the work."""
        self.B, self.M, self.g, self.learnt = Body(seed), mesh.Mesh(), np.random.default_rng(seed), learnt
        self.B.fine = 2.6          # a sheet made for the great things, drawn closer on a body
        self.head_mat = SKIN
        self.mat, self.size, self.rise = STRAND, 1., (.14, .34)
        self.feet, self.late, self.heads = [], [], []
        self.arms, self.legs, self.tails, self.posts = [], [], [], []
        self.reach, self.face_up, self.shoulders, self.two, self.cloth, self.ridge, self.throats = .80, True, True, False, None, None, []

    # --- masses: thinner than the body will be, for the bundles lie over them
    def torso(self, hip, waist, chest, neck, wide=1., flat=.70):
        self.trunk = self.B.limb([hip-(0, 0, .07), hip, waist, chest, chest*.35+neck*.65], V(.098, .150, .116, .160, .064)*wide, .05, up=X, flat=flat, n=9)
        self.hip, self.chest, self.neck = hip, chest, neck
        return self.trunk

    def leg(self, side, knee, foot, hip=None, thick=1., toe=None, k=.05):
        a = (self.hip+(side*.085, 0, -.03)) if hip is None else V(*hip)
        L = self.B.limb([a, a*.5+V(*knee)*.5+(side*.012, .012, 0), knee, V(*knee)*.45+V(*foot)*.55+(0, -.02, .04), V(*foot)+(0, 0, .05), V(*foot)-(0, 0, .16)], V(.078, .070, .042, .042, .034, .060)*thick, k, n=11)
        t = unit(V(*toe)) if toe is not None else unit(V(side*.25, 1, 0))
        self.feet.append((V(*foot), t))
        self.legs.append((L, side, hip is None))
        return L

    def heel(self, L):
        """The turn, on this leg, of what looks backwards."""
        return math.atan2(-L.B[5][1], -L.A[5][1])

    def arm(self, side, elbow, wrist, shoulder=None, thick=1., k=.04):
        a = (self.chest+(side*.165, 0, .075)) if shoulder is None else V(*shoulder)
        e, w = V(*elbow)-a, V(*wrist)-a          # the poses below were drawn with arms a fifth too long
        a = a+(side*(.035 if shoulder is None else .015), 0, 0)
        e, w = a+e*self.reach, a+w*self.reach
        L = self.B.limb([a, a*.6+e*.4, e, e*.55+w*.45, w], V(.058, .050, .035, .034, .023)*thick, k, n=9)
        self.arms.append((L, side))
        return L

    def tail(self, *P, r=.082, root=None):
        a = self.hip+(0, -.03, -.02) if root is None else V(*root)
        L = self.B.limb([a, *[V(*p) for p in P]], V(.92, .86, .74, .56, .12)*r*1.12, .06, up=X, flat=.70, n=11)
        self.tails.append(L)
        return L

    def head(self, at, look, size=1., neck=None, faces=None, **k):
        """An Argonian head of its own, and the neck that goes up into it."""
        k.setdefault("seed", int(self.g.integers(1e6)))
        k.setdefault("crest", 4)
        k.setdefault("sweep", self.g.uniform(.4, 1.7))
        B, late, P, main = flesh.head(at, look, size, **k)
        self.heads.append((B, late, main, faces or round(700+300*self.learnt)))
        if neck is not None:
            L = self.B.limb([V(*neck)-(0, 0, .05), (V(*neck)+P(0, -.05, -.04))/2, P(0, -.045, -.02)], [.058*size, .050*size, .052*size], .04)
            c, w = P(0, -.05, -.015), .062*size
            f = unit(V(*look)*(1, 1, 0))
            r = np.cross(f, Z)

            def throat(a, L=L):          # the bundles of the neck end round the back of the skull and under the jaw
                q = math.radians(a)
                o = f*math.cos(q)+r*math.sin(q)
                return [(V(*neck)+c)/2+o*.050*size, c+o*w*(1-.25*max(0, math.cos(q)))-(0, 0, .02+.03*max(0, math.cos(q)))]
            self.throats.append((throat, 180 if f[1] < 0 else 0))
        return P

    # --- finish
    def make(self, faces=1300, step=0, roots=5, flare=.55, col=1., more=None, wild=None, bundles=1., k=.010, leaves=None, **_):
        B, M, g = self.B, self.M, self.g
        self.roots, self.flare = max(4, round(roots*1.3/max(1, len(self.feet)**.5))), flare
        self.middle = np.mean([f for f, _ in self.feet], 0)
        flesh.muscles(self, k, wild=.55*(1-self.learnt) if wild is None else wild, n=bundles)
        P = np.concatenate([np.concatenate([L.P-L.R[:, None], L.P+L.R[:, None]]) for L in B.limbs]+[np.array([a, b]) for a, b in B.balls])
        lo, hi = P.min(0)-.08, P.max(0)+.08
        lo[2] = -.13
        T, N = B.solid(step if 0 < step < .012 else .0125, faces if 0 < step < .012 else round(faces*1.72), lo=lo, hi=hi, agg=4, keep=lambda c: c[:, 2] > -.115)

        def shade(B, T, N, **k):          # an edge may jump a valley: a face knows its own middle too
            a = B.hollow(T.reshape(-1, 3), N.reshape(-1, 3), **k).reshape(-1, 3)
            c = B.hollow(B.seat(T.mean(1), turns=2), unit(N.mean(1)), **k)[:, None]
            return np.repeat(np.minimum(a, .35*a+.65*c).reshape(-1, 1), 3, 1)*col
        tone = lambda B, T: np.repeat(.80+.42*np.array([L.u0/3 for L in B.roots])[np.stack([L.near(T.mean(1))[0] for L in B.roots]).argmin(0)], 3)[:, None]          # each root its own tint
        on = self.cloth[0](T.mean(1)) < .012 if self.cloth else np.zeros(len(T), bool)
        if on.any():
            M.tris(SKIN, T[on], B.bark(T[on], SKIN, [self.cloth[1]]), shade(B, T[on], N[on]), N[on])
        T, N = T[~on], N[~on]
        M.tris(self.mat, T, B.bark(T, self.mat, B.roots), shade(B, T, N)*tone(B, T), N)
        for H, late, main, n in self.heads:
            T, N = H.solid(.007, n, agg=3)
            M.tris(self.head_mat, T, H.bark(T, self.head_mat, [main]), shade(H, T, N, reach=(.007, .016, .04))*1.06, N)
            for f in late:
                f(M)
        for f in self.late:
            f(M)
        if self.ridge is not None:
            self.plates(self.ridge)
        if more:
            more(self)
        self.collide()
        return M

    def plates(self, L, n=9):
        """Pared plates that stand along the upper edge of a tail."""
        for i in range(n):
            t = .10+.78*i/(n-1)
            j = min(int(t*(len(L.P)-1)), len(L.P)-2)
            p, d = L.P[j]+(L.P[j+1]-L.P[j])*(t*(len(L.P)-1)-j), L.T[j]
            u = unit(Z-d*(Z@d)) if abs(d[2]) < .95 else -Y
            r = float(np.interp(t*(len(L.P)-1), np.arange(len(L.P)), L.R))+.012
            h = .085*(1-.6*t)*self.size*self.g.uniform(.72, 1.25)          # a low keel that rises out of the back of the tail and sweeps to a point behind
            u = unit(u+np.cross(d, u)*self.g.uniform(-.22, .22))
            tube(self.M, [p+u*(r-.03)-d*h*1.3, p+u*(r-.004)-d*h*.4, p+u*(r+h*.38)+d*h*.35, p+u*(r+h*.62)+d*h*1.25], [h*.30, h*.52, h*.36, h*.05], 5, self.mat, self.g.uniform(.8, 1.05), up=u, flat=.62)

    def collide(self, most=7):
        """Its thickest limbs as plain solids, down to the mud."""
        A = np.linspace(0, 2*math.pi, 7)[:-1]
        base = ([self.trunk] if hasattr(self, "trunk") else [])+[a for a, _ in self.arms]+[a for a, *_ in self.legs]+self.posts+[h[2] for h in self.heads]
        L = sorted([q for q in base if q.s[-1] > .2], key=lambda q: -q.s[-1]*q.R.mean())[:most]
        for q in L:
            i = np.unique(np.linspace(0, len(q.P)-1, 4).astype(int))
            for a, b in ((i[0], i[1]), (i[1], i[-1])):       # two lengths, so that a bent one stays bent
                self.M.hull(np.concatenate([q.P[j]+q.R[j]*1.15*(q.A[j]*np.cos(A)[:, None]+q.flat*q.B[j]*np.sin(A)[:, None]) for j in (a, (a+b)//2, b)]))

    def hand(self, L, p, side, d=None, **k):
        """A hand at the end of a limb."""
        w = L.P[-1]
        d = unit(L.P[-1]-L.P[-3]) if d is None else d
        k.setdefault("size", .19)
        k.setdefault("mat", STRAND)
        k.setdefault("sides", 5)
        return hand(self.M, w, d, p, side, seed=int(self.g.integers(1e6)), **k)


def staff(F, at, long):
    """A spear pared from one straight root that stands in the mud and goes up through the fist: shaft and point are one piece."""
    x, y = at[0], at[1]
    tube(F.M, [(x+.03, y+.03, -.15), (x+.01, y+.01, at[2]*.5), at, (x-.02, y-.01, long-.34)], [.021, .019, .020, .016], 6, STRAND, 1.1, tip=False)
    tube(F.M, [(x-.02, y-.01, long-.36), (x-.021, y-.01, long-.30), (x-.023, y-.01, long-.20), (x-.026, y-.01, long)], [.014, .034, .040, .004], 6, STRAND, 1.25, up=X, flat=.30)


def upright(F, H=1., lean=0., sway=0., wide=1., stance=.12, bend=.03, flat=.70, legs=True):
    """The plain standing body: hips, chest and legs. Lengths for a person 1.75 high."""
    z = lambda v: v*H
    hip = V(0, 0, z(.90))
    F.torso(hip, V(sway*.5, lean*.35+.012, z(1.08)), V(sway, lean*.7, z(1.30)), V(sway, lean, z(1.47)), wide*H, flat)
    if legs:
        for s in (-1, 1):
            F.leg(s, (s*stance*.95, bend+.02, z(.48)), (s*stance, -.02, 0), hip=(s*.085*H*wide, 0, z(.87)), thick=H*wide)
    return z


# --- the twelve kinds, worst first. v: which one of its kind
def post(v):
    """1. A post with fingers round the top."""
    F = Figure(100+v, 0.)
    H = (1.70, 2.30, 1.22)[v]          # one stands, one leans high over the walk, one is a stump that gave up early
    a, b = ((.20, -.16), (-.42, .20), (.10, .12))[v]
    w = (1., .92, 1.38)[v]
    L = F.B.limb([(0, 0, -.16), (0, 0, .02), (a*.4, b*.3, H*.35), (a, b*.6, H*.7), ((.7, 1.55, .7)[v]*a, b, H-.18)], np.array([.17, .15, .105, .10, .13])*w, n=10)
    F.feet = [(V(0, 0, 0), Y)]
    F.posts = [L]
    if v == 2:          # and it has forked, with fingers on the fork too
        S = F.B.limb([(a*.4, b*.3, H*.30), (.22, .02, H*.52), (.40, -.04, H*.92)], [.10, .085, .075], .08, n=7)
        F.posts.append(S)
        crown(F, S, 5, (.14, .30), .018)
    crown(F, L, (9, 7, 14)[v], ((.20, .42), (.40, .66), (.10, .24))[v], (.020, .024, .019)[v])
    return F.make(1700, roots=9, flare=.7)


def crown(F, L, n, long, r):
    """Fingers round the top of a post: the roots of the post itself, run on, with knuckles, though their grower had only been told of them."""
    top, d, g = L.P[-1], L.T[-1], F.g
    for i in range(n):
        t = 2*math.pi*(i+g.uniform(-.2, .2))/n
        o = L.A[-1]*math.cos(t)+L.B[-1]*math.sin(t)
        l, q, R = g.uniform(*long), g.uniform(.1, 1.3), float(L.R[-1])
        F.B.sinew([L.point(np.array(.70*L.s[-1]), np.array(t-.3)), L.point(np.array(.92*L.s[-1]), np.array(t), .008), top+o*(R+.012)+d*.05, top+o*(R+l*.35*q)+d*(.05+l*.5), top+o*(R+l*.05*q)+d*(.05+l)],
                  np.array((.026, .038, .037, .034, .036, .028, .034, .025, .022, .026, .012))*r/.02, .008, 16)


def twin(v):
    """2. Two posts grown together, with one foot."""
    F = Figure(120+v, .05)
    H = (1.85, 1.68)[v]
    s = (1, -1)[v]
    A = F.B.limb([(0, 0, -.16), (0, .02, .06), (-.05*s, 0, H*.33), (-.20*s, .02, H*.66), (-.13*s, .05, H-.12)], [.16, .15, .10, .085, .11], .10, n=10)
    C = F.B.limb([(0, 0, 0), (.06*s, 0, .10), (.07*s, .03, H*.34), (.19*s, -.04, H*.60), (.30*s, -.02, H*.82)], [.12, .12, .095, .08, .095], .10, n=9)
    F.B.limb([(0, .06, .06), (.03, .26, .03), (.05, .48, -.04)], [.085, .08, .055], .08)       # the one foot
    F.feet = [(V(0, .05, 0), Y)]

    F.posts = [A, C]
    for i in range(5):       # toes
        x = (i-2)*.045
        F.B.sinew([(.03+x*.2, .16, .06), (.05+x*.8, .34, .045), (.05+x*1.4, .50, .030), (.05+x*1.7, .62, -.03)], (.026, .032, .024, .027, .012), .008, 9)
    crown(F, A, 6, (.16, .28), .023)
    crown(F, C, 5, (.16, .26), .021)
    return F.make(1500, roots=8, flare=.65)


def handpost(v):
    """3. A trunk with hands all the way up."""
    F = Figure(140+v, .12)
    H = (2.05, 1.50, 2.45)[v]
    b = ((.12, .05), (-.10, -.08), (.16, -.10))[v]
    L = F.B.limb([(0, 0, -.16), (0, 0, .04), (b[0]*.8, b[1]*.5, H*.3), (-b[0]*.5, b[1], H*.62), (b[0]*.3, 0, H*.88), (b[0]*.6, 0, H)], [.18, .155, .115, .105, .085, .05], n=12)
    F.feet = [(V(0, 0, 0), Y)]
    n = (9, 8, 10)[v]
    arms = []
    F.posts, F.shoulders = [L], False
    for i in range(n):
        t = (i+.6)/(n+.2)
        s = L.s[-1]*(.16+.80*t)
        a = i*2.4+v
        c = np.array([np.interp(s, L.s, L.P[:, j]) for j in range(3)])
        d = V(math.cos(a), math.sin(a), 0)
        l = F.g.uniform(.20, .46)*(1-.25*t)
        q = F.g.uniform(-.15, .75)
        A = F.B.limb([c, c+d*(l*.55)+(0, 0, .02), c+d*l+(0, 0, q*l)], [.055, .036, .026], .06)
        arms.append((A, d, i))
        F.arms.append((A, 1))

    def more(F):
        for A, d, i in arms:
            hand(F.M, A.P[-1], A.P[-1]-A.P[-2], V(0, 0, 1)*(1 if i % 2 else -1)+d*.2, 1 if i % 3 else -1, n=(3, 5, 4, 6)[i % 4], thumbs=i % 2, size=F.g.uniform(.17, .25), curl=F.g.uniform(0, .3), fan=.5, segs=2, sides=4, mat=F.mat, uneven=.25, seed=i)
    return F.make(1150, roots=7, flare=.75, more=more, bundles=.7)


def headless(v):
    """4. A body with arms and no head."""
    F = Figure(160+v, .25)
    z = upright(F, (1.12, 1.0, 1.2)[v], wide=(1.05, 1.15, .95)[v], stance=.11, lean=(.04, -.05, .02)[v])
    top = F.neck
    F.B.ball(top+(0, 0, -.02), (.20, .17, .12), .07)       # closed over, smooth as a knee
    pose = [((-.46, .02, 1.42), (-.62, .10, 1.78), (.42, .10, 1.30), (.70, .22, 1.22)), ((-.36, .06, 1.02), (-.30, .34, .92), (.36, .06, 1.02), (.30, .34, .94)), ((-.40, -.02, 1.62), (-.22, .02, 1.98), (.40, -.02, 1.62), (.24, .04, 1.99))][v]
    k = (1.12, 1.0, 1.0)[v]
    a = F.arm(-1, V(*pose[0])*(1, 1, k), V(*pose[1])*(1, 1, k), thick=1.1)
    b = F.arm(1, V(*pose[2])*(1, 1, k), V(*pose[3])*(1, 1, k), thick=1.1)
    F.tail((.02, -.30, z(.62)), (.05, -.55, z(.25)), (.02, -.80, -.06))

    def more(F):
        F.hand(a, Y, -1, n=5, thumbs=0, size=.23, segs=2, curl=.15, fan=.5, uneven=.2)
        F.hand(b, Y, 1, n=4, thumbs=2, size=.23, segs=2, curl=.2, fan=.45, uneven=.2)
    if v == 2:
        flesh.kilt(F, .46, 1.05)
    return F.make(1100, .026, strands=6, more=more, thick=.03)


def legshead(v):
    """5. A head on legs."""
    F = Figure(180+v, .32)
    z = (1.05, .90, 1.2)[v]
    c = V(0, .02, z+.30)
    s = (2.6, 2.9, 2.3)[v]
    F.hip, F.chest, F.neck = V(0, 0, z), c, c
    F.shoulders = False
    F.head(c, (0, 1, (.10, -.10, .22)[v]), s, horns=2, horn_len=1., gape=(.02, 0, .035)[v], faces=1500)
    for q in (-1, 1):
        F.leg(q, (q*.22, .09, z*.52), (q*(.16+.04*v), -.03, 0), hip=(q*.13, -.02, z+.12), thick=1.15)
    if v == 1:
        F.leg(1, (.04, -.26, z*.5), (.06, -.34, 0), hip=(0, -.14, z+.10), thick=1.0, toe=(.1, -1, 0))
    return F.make(1350, .026, strands=6, thick=.032, roots=9)


def fivehands(v):
    """6. A man with five hands, all left."""
    F = Figure(200+v, .42)
    z = upright(F, (1.06, 1.12, 1.0)[v], lean=(.03, 0, .05)[v], stance=.13)
    F.head(F.neck+(0, .05, .17), (.0, 1, -.05), 1.05, neck=F.neck, horns=2)
    H = (1.06, 1.12, 1.0)[v]
    sets = [
        [(-1, (-.44, .02, 1.16), (-.62, .22, 1.34), None), (-1, (-.40, .10, 1.0), (-.44, .36, .84), (-.13, .02, 1.20)), (1, (.46, .0, 1.44), (.56, .10, 1.80), None), (1, (.42, .08, 1.12), (.66, .24, 1.08), (.14, .02, 1.22)), (1, (.30, .20, .98), (.20, .46, 1.06), (.10, .06, 1.10))],
        [(-1, (-.40, -.04, 1.58), (-.26, .06, 1.92), None), (-1, (-.44, .06, 1.20), (-.70, .16, 1.30), (-.14, 0, 1.24)), (-1, (-.36, .10, .98), (-.44, .30, .74), (-.12, .02, 1.12)), (1, (.42, .02, 1.18), (.52, .28, 1.30), None), (1, (.36, .06, 1.0), (.42, .16, .68), (.13, .02, 1.16))],
        [(-1, (-.40, .04, 1.10), (-.46, .32, 1.22), None), (1, (.40, .04, 1.10), (.48, .30, 1.26), None), (-1, (-.34, .12, .94), (-.28, .40, .88), (-.12, .03, 1.10)), (1, (.36, .10, .94), (.32, .40, .92), (.12, .03, 1.10)), (1, (.03, -.36, 1.40), (.10, -.52, 1.74), (.02, -.09, 1.30))]][v]
    A = [F.arm(q, V(*e)*(1, 1, H), V(*w)*(1, 1, H), None if s is None else V(*s)*(1, 1, H), .95) for q, e, w, s in sets]
    F.tail((.03, -.32, z(.60)), (.10, -.58, z(.22)), (.16, -.88, -.06))

    def more(F):
        for i, a in enumerate(A):
            F.hand(a, (0, .8, .5) if i % 2 else (.3, .9, .1), -1, n=4, thumbs=1, size=.215, segs=2, curl=.12+.06*i, fan=.38, uneven=.08)
    if v != 1:
        flesh.kilt(F, (.40, 0, .62)[v], 1.)
    return F.make(1060, .024, strands=4, more=more, roots=8)


def backwards(v):
    """7. A man whose knees and elbows bend the wrong way. The first stands beside the road, seen from behind."""
    F = Figure(220+v, .52)
    H = (1.04, 1.10, .98)[v]
    z = upright(F, H, lean=(.05, .0, -.03)[v], legs=False)
    for q in (-1, 1):
        F.leg(q, (q*.13, -.24-.03*v, z(.50)), (q*.13, .07, 0), hip=(q*.09, .01, z(.87)), thick=H)
    F.head(F.neck+(0, .05, .17), ((0, 1, -.12), (.25, 1, .05), (-.3, 1, -.05))[v], 1.02, neck=F.neck, horns=2, crest=3)
    p = [((-.30, .22, 1.16), (-.30, -.10, .96), (.30, .22, 1.16), (.31, -.10, .95)), ((-.34, .26, 1.24), (-.44, .02, 1.42), (.32, .24, 1.12), (.34, -.10, .92)), ((-.34, .24, 1.18), (-.52, .05, 1.02), (.34, .24, 1.18), (.52, .05, 1.04))][v]
    a = F.arm(-1, V(*p[0])*(1, 1, H), V(*p[1])*(1, 1, H))
    b = F.arm(1, V(*p[2])*(1, 1, H), V(*p[3])*(1, 1, H))
    F.tail((0, -.34, z(.62)), (.06, -.62, z(.24)), (.12, -.92, -.06))

    def more(F):
        F.hand(a, (.6, 0, .6), -1, curl=.2, size=.20, segs=2)
        F.hand(b, (-.6, 0, .6), 1, curl=.2, size=.20, segs=2)
    if v == 1:
        flesh.kilt(F, .44, 1.1)
    return F.make(1300, .023, strands=5, more=more, thick=.024, roots=8)


def shared(v):
    """8. Two people sharing one back."""
    F = Figure(240+v, .6)
    H = (1.02, .98)[v]
    z = lambda q: q*H
    hip = V(0, 0, z(.90))
    F.torso(hip, V(0, 0, z(1.08)), V(0, 0, z(1.30)), V(0, 0, z(1.46)), 1.08*H, .95)
    F.two = True
    A = []
    for y in (1, -1):
        for q in (-1, 1):
            F.leg(q, (q*.14, y*.16, z(.48)), (q*.14, y*.17, 0), hip=(q*.09, y*.07, z(.87)), thick=.92*H, toe=(q*.2, y, 0))
        n = V(0, y*.09, z(1.45))
        F.head(n+(0, y*.10, z(.18)), (0, y, (-.08, .12)[(y < 0)]), .98, neck=n, horns=2)
        e = [((-.36, .22, 1.12), (-.24, .50, 1.20)), ((.40, .20, 1.10), (.52, .38, .90))] if (y > 0) != (v == 1) else [((-.40, .16, 1.40), (-.46, .30, 1.74)), ((.38, .18, 1.12), (.34, .42, 1.34))]
        for q, (a, b) in zip((-1, 1), e):
            A.append((F.arm(q, V(a[0], a[1]*y, a[2]*H), V(b[0], b[1]*y, b[2]*H), (q*.17, y*.07, z(1.37)), .92), y, q))

    def more(F):
        for a, y, q in A:
            F.hand(a, (0, y*.3, 1), q*y, curl=.18, size=.19, segs=2, sides=4)
    return F.make(1290, .023, strands=4, more=more, thick=.024, roots=8, flare=.5)


def chestface(v):
    """9. A person with the face on the chest."""
    F = Figure(260+v, .68)
    H = (1.04, .92, 1.16)[v]
    z = upright(F, H, lean=(.10, -.02, -.08)[v], sway=(-.05, .05, .02)[v], stance=(.17, .12, .14)[v], wide=1.12, flat=.80)
    F.B.limb([F.neck-(0, 0, .03), F.neck+(0, .02, .045)], [.07, .045], .06)       # where a head would be there is a smooth end
    F.face_up = False
    F.head(V(0, .10, z(1.235)), (0, 1, -.16), 1.12, horns=0, crest=0)
    p = [((-.42, .04, 1.14), (-.36, .34, 1.04), (.42, .04, 1.14), (.36, .34, 1.04)), ((-.40, .0, 1.08), (-.48, .16, .80), (.44, .02, 1.36), (.40, .20, 1.66)), ((-.42, .02, 1.50), (-.58, .06, 1.84), (.42, .02, 1.12), (.30, .30, .96))][v]
    a = F.arm(-1, V(*p[0])*(1, 1, H), V(*p[1])*(1, 1, H))
    b = F.arm(1, V(*p[2])*(1, 1, H), V(*p[3])*(1, 1, H))
    F.tail((-.02, -.36, z(.62)), (-.08, -.66, z(.24)), (-.16, -.96, -.06))

    def more(F):
        F.hand(a, (.5, .1, .8), -1, curl=.22, size=.195)
        F.hand(b, (-1, .3, 0) if v == 1 else (-.5, .1, .8), 1, curl=.95 if v == 1 else .22, size=.195, d=(.3, 1, 0) if v == 1 else None)
        if v == 1:
            staff(F, b.P[-1]+(-.042, .075, 0), 2.35)
    if v != 1:
        flesh.kilt(F, (.58, 0, .42)[v], 1.05)
    return F.make(1300, .022, strands=4, more=more, thick=.022, roots=8)


def giant(v):
    """10. A person right in all things and half as big again."""
    F = Figure(280+v, .78)
    H = (1.18, 1.34)[v]
    z = upright(F, H, lean=(.30, -.02)[v], stance=(.23, .17)[v], bend=(.13, .04)[v], sway=(0, .05)[v])
    F.head(F.neck+(0, .07, .21), ((0, 1, -.38), (.2, 1, -.3))[v], 1.28, neck=F.neck, horns=2, crest=4, horn_len=1.15)       # it looks down at whoever comes
    p = [((-.36, .30, .92), (-.22, .30, .58), (.36, .30, .92), (.22, .30, .58)), ((-.40, .02, 1.16), (-.10, .20, 1.26), (.44, .10, 1.24), (.66, .38, 1.42))][v]
    a = F.arm(-1, V(*p[0])*H, V(*p[1])*H, thick=H)
    b = F.arm(1, V(*p[2])*H, V(*p[3])*H, thick=H)
    F.tail((.02, -.46, z(.62)), (.12, -.86, z(.22)), (.26, -1.24, -.08), r=.108)

    def more(F):
        F.hand(a, (0, -1, .1) if v else (0, .5, 1), -1, curl=.28, size=.26)
        F.hand(b, (-1, .3, 0) if v else (0, .5, 1), 1, curl=.95 if v else .28, size=.26, d=(.3, 1, 0) if v else None)
        if v:
            staff(F, b.P[-1]+(-.055, .10, 0), 3.05)
    flesh.kilt(F, (.52, .70)[v], 1.25)
    return F.make(1100, .028, strands=5, more=more, thick=.030, roots=9, flare=.8)


def child(v):
    """11. A child with a tail as long as itself, nearly right."""
    F = Figure(300+v, .86)
    H = (.80, .66, .92)[v]          # from 1.1 to 1.45 metres; the line's shortest
    z = upright(F, H, lean=(.03, .26, -.04)[v], stance=(.10, .15, .09)[v], bend=(.03, .16, .03)[v], sway=(.05, 0, -.03)[v], wide=.98)
    F.head(F.neck+(0, .04, .145), ((0, 1, .28), (-.4, 1, .2), (.3, 1, .1))[v], .98, neck=F.neck, jaw=.50, horns=2, horn_len=.6)       # it looks up
    p = [((-.30, .02, 1.12), (-.30, .24, 1.10), (.32, .0, 1.36), (.36, .10, 1.66)), ((-.34, .28, .98), (-.30, .56, .78), (.34, .30, 1.02), (.26, .60, .90)), ((-.32, .02, 1.42), (-.30, .16, 1.72), (.32, .02, 1.42), (.30, .16, 1.72))][v]
    a = F.arm(-1, V(*p[0])*H, V(*p[1])*H, thick=H)
    b = F.arm(1, V(*p[2])*H, V(*p[3])*H, thick=H)
    t = [((.0, -.34, .46), (.16, -.72, .16), (.40, -.98, .10), (.72, -1.02, .30)), ((0, -.32, .40), (-.10, -.66, .12), (-.42, -.88, .06), (-.78, -.74, .18)), ((0, -.36, .55), (-.06, -.78, .42), (-.04, -1.10, .72), (.10, -1.14, 1.12))][v]
    F.tail(*t, r=.072)

    def more(F):
        F.hand(a, (.2, .2, 1), -1, curl=.18, size=.150)
        F.hand(b, (0, 1, .1), 1, curl=.12, size=.150)
    if v == 1:
        flesh.kilt(F, .34, 1.)
    return F.make(1250, .018, strands=4, more=more, thick=.018, roots=8, flare=.42, seat=.32)


def nearly(v):
    """12. A standing man with everything right but the fingers, which are fused."""
    F = Figure(320+v, .95)
    H = (1.10, .94, 1.03)[v]
    z = upright(F, H, lean=(-.03, .20, .05)[v], sway=(.05, -.03, .02)[v], stance=(.125, .19, .13)[v], bend=(.03, .12, .05)[v])
    F.head(F.neck+(0, .065, .145), ((.5, 1, .02), (.35, 1, .05), (0, 1, -.5))[v], 1.0, neck=F.neck, horns=2, crest=5, horn_len=1.)
    p = [((-.34, .0, 1.10), (-.40, .06, .82), (.40, .08, 1.12), (.46, .30, 1.02)), ((-.38, .22, 1.10), (-.46, .56, 1.14), (.38, -.02, 1.12), (.50, -.16, .90)), ((-.30, .16, 1.06), (-.12, .34, 1.28), (.30, .16, 1.04), (.13, .36, 1.22))][v]
    a = F.arm(-1, V(*p[0])*H, V(*p[1])*H)
    b = F.arm(1, V(*p[2])*H, V(*p[3])*H)
    F.tail((.02, -.36, z(.60)), (.10, -.66, z(.22)), (.22, -.98, -.06))

    def more(F):       # it holds them out, and they are mittens
        F.hand(a, (.25, .1, 1), -1, n=4, fused=.50, curl=.10, size=.205)
        F.hand(b, (-.25, .1, 1), 1, n=4, fused=.50, curl=.10, size=.205)
    if v != 2:
        flesh.kilt(F, (.66, .42)[v], 1.05)
    return F.make(1450, .020, strands=4, more=more, thick=.020, roots=8, flare=.45)


KINDS = [(post, 3), (twin, 2), (handpost, 3), (headless, 3), (legshead, 3), (fivehands, 3), (backwards, 3), (shared, 2), (chestface, 3), (giant, 2), (child, 3), (nearly, 3)]
WHO = [(f"Figure{k+1:02}{'abc'[v]}", f, v) for k, (f, n) in enumerate(KINDS) for v in range(n)]          # 33, from the first made to the last but one


def pieces():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as E:
        return dict(zip((n for n, _, _ in WHO), E.map(_one, range(len(WHO)))))


def _one(i):
    return WHO[i][1](WHO[i][2])

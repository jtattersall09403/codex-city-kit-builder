"""The thirty-four figures of Teel-Fen, from a post with fingers to the one who kneels.

Every figure looks along +y, stands on the ground at 0 and is rooted in it. Its own left is at -x. A figure is a few plain masses first
(grown.Body), then its head's marks, its hands, the roots it stands on and the strands that run up from the mud into its limbs.
WHO lists them from the far end to the tree: the order in which they were made.
"""
import math

import numpy as np

from hands import hand
from stock import SKIN, STRAND, Body, V, mesh, tube, unit
from grown import spline  # noqa: E402,I001

X, Y, Z = np.eye(3)


class Figure:
    def __init__(self, seed, learnt):
        """learnt: 0 at the first ones, 1 at the last. It sets how much of the body has closed into skin."""
        self.B, self.M, self.g, self.learnt = Body(seed), mesh.Mesh(), np.random.default_rng(seed), learnt
        self.mat = SKIN if learnt > .55 else STRAND
        self.feet, self.runs, self.late = [], [], []

    # --- masses
    def torso(self, hip, waist, chest, neck, wide=1., flat=.70):
        self.trunk = self.B.limb([hip-(0, 0, .07), hip, waist, chest, chest*.35+neck*.65], V(.105, .150, .122, .172, .085)*wide, .07, up=X, flat=flat, n=9)
        self.hip, self.chest, self.neck = hip, chest, neck
        return self.trunk

    def leg(self, side, knee, foot, hip=None, thick=1., toe=None, k=.06):
        a = (self.hip+(side*.085, 0, -.03)) if hip is None else V(*hip)
        L = self.B.limb([a, a*.5+V(*knee)*.5+(side*.012, .012, 0), knee, V(*knee)*.45+V(*foot)*.55+(0, -.02, .04), V(*foot)+(0, 0, .05), V(*foot)-(0, 0, .16)], V(.098, .088, .056, .056, .042, .070)*thick, k, n=11)
        t = unit(V(*toe)) if toe is not None else unit(V(side*.25, 1, 0))
        self.B.limb([V(*foot)+(0, 0, .045), V(*foot)+t*.13+(0, 0, .022), V(*foot)+t*.24-(0, 0, .03)], V(.045, .042, .030)*thick, .05)
        self.feet.append((V(*foot), t))
        self.runs.append([L, self.trunk] if hasattr(self, "trunk") else [L])
        return L

    def arm(self, side, elbow, wrist, shoulder=None, thick=1., k=.05):
        a = (self.chest+(side*.165, 0, .075)) if shoulder is None else V(*shoulder)
        e, w = V(*elbow), V(*wrist)
        L = self.B.limb([a, a*.6+e*.4, e, e*.55+w*.45, w], V(.068, .058, .042, .043, .029)*thick, k, n=9)
        self.runs.append([L])
        return L

    def tail(self, *P, r=.098, root=None):
        a = self.hip+(0, -.03, -.02) if root is None else V(*root)
        n = 11
        return self.B.limb([a, *[V(*p) for p in P]], V(1., .72, .46, .26, .10)*r, .08, n=n)

    def head(self, at, look, size=1., eyes=True, jaw=1., up=Z, horns=2, crest=0, horn_len=.155, neck=None, gape=0.):
        """A long-jawed Argonian head: at is the middle of the skull."""
        B, s = self.B, size
        at, f = V(*at), unit(V(*look))
        r = unit(np.cross(f, V(*up)))
        u = np.cross(r, f)
        P = lambda x, y, z: at+(r*x+f*y+u*z)*s
        if neck is not None:
            B.limb([V(*neck)-(0, 0, .04), (V(*neck)+P(0, -.05, -.05))/2-f*.015, P(0, -.03, -.03)], [.074, .062*s, .066*s], .06)
        B.ball(at, V(.165, .205, .165)*s, .04, np.stack([r, f, u], 1))
        self.snout = B.limb([P(0, .02, -.005), P(0, .115, -.022), P(0, .215*jaw, -.036)], V(.078, .056, .036)*s, .045, up=r, flat=.72)
        B.limb([P(0, .0, -.060), P(0, .105, -.076-gape*.3), P(0, .185*jaw, -.074-gape)], V(.060, .040, .024)*s, .02, up=r, flat=.62)
        if eyes:
            for q in (-1, 1):
                B.limb([P(q*.030, .135, .030), P(q*.060, .070, .062), P(q*.080, -.015, .050)], V(.018, .026, .020)*s, .03)       # brow
                B.limb([P(q*.045, .085, -.036), P(q*.075, .0, -.030)], V(.018, .030)*s, .035)       # cheek
                B.cut(lambda Q, c=P(q*.078, .070, .022): np.linalg.norm((Q-c)/(1., 1., 1.), axis=1)-.022*s, .012)
                B.ball(P(q*.060, .066, .020), .030*s, .006)
                B.cut(lambda Q, c=P(q*.022, .222*jaw, -.022): np.linalg.norm(Q-c, axis=1)-.0085*s, .008)
        for i in range(horns):
            q = -1 if i % 2 else 1
            z, y, L = (.058, -.045, 1.) if i < 2 else (.02, -.075, .7)
            a = P(q*.050, y, z)
            L = L*horn_len*s
            self.late.append(lambda M, a=a, q=q, L=L: tube(M, spline([a-u*.02*s, a+(u*.45+r*q*.35-f*.55)*L*.45, a+(u*.62+r*q*.5-f*1.15)*L*.85, a+(u*1.0+r*q*.42-f*1.45)*L*1.12], 9), [.027*s, .022*s, .017*s, .012*s, .005*s], 6, STRAND, .92))
        for i in range(crest*3):          # plumes: three to a row, the middle one longest
            t, q = (i//3)/max(crest-1, 1), i % 3-1
            a = P(q*.030, .03-.13*t, .076-.03*t-.012*abs(q))
            l = (.13-.05*abs(t-.4)-.035*abs(q))*s
            self.late.append(lambda M, a=a, l=l, q=q, t=t: tube(M, spline([a-u*.02, a+(u*.7-f*.35)*l*.5+r*q*.012, a+(u*.75-f*1.0)*l+r*q*.03], 5), [.011*s, .012*s, .008*s, .003*s], 4, STRAND, .95-.1*abs(q)))
        return P

    # --- finish
    def make(self, faces=1150, step=.022, roots=9, strands=6, flare=.55, thick=.026, col=1., seat=.42, more=None, mound=True, arms=True):
        B, M, g = self.B, self.M, self.g
        if mound and self.feet:       # its own root: what it stands on
            c = np.mean([f for f, _ in self.feet], 0)
            w = max([np.linalg.norm((f-c)[:2]) for f, _ in self.feet])
            B.ball((c[0], c[1]+.02, -.07), (2*w+seat, 2*w+seat, .24), .09)
            self.middle = c
        lo = np.min([(L.P-L.R[:, None]).min(0) for L in B.limbs]+[a for a, _ in B.balls], 0)-.10          # a head can reach further back than any limb
        hi = np.max([(L.P+L.R[:, None]).max(0) for L in B.limbs]+[b for _, b in B.balls], 0)+.10
        lo[2] = -.17
        B.skin(M, step, round(faces*1.08), self.mat, col, lo=lo, hi=hi, keep=lambda c: c[:, 2] > -.155)
        for f in self.late:
            f(M)
        self.rootlets(roots, flare)
        runs = [r for r in self.runs if r]+([[self.trunk]] if hasattr(self, "trunk") else [])
        self.B.weave(M, runs, gap=thick*(3.4+1.1*self.learnt), r=thick*(.62-.12*self.learnt), twist=2.4-1.2*self.learnt, col=col, over=.40-.12*self.learnt, stray=.55*(1-self.learnt), seed=int(g.integers(1e6)))
        if more:
            more(self)
        self.collide()
        return M

    def collide(self, most=7):
        """Its thickest limbs as plain solids, down to the mud."""
        A = np.linspace(0, 2*math.pi, 7)[:-1]
        L = sorted([q for q in self.B.limbs if q.s[-1] > .28], key=lambda q: -q.s[-1]*q.R.mean())[:most]
        for q in L:
            i = np.unique(np.linspace(0, len(q.P)-1, 4).astype(int))
            for a, b in ((i[0], i[1]), (i[1], i[-1])):       # two lengths, so that a bent one stays bent
                self.M.hull(np.concatenate([q.P[j]+q.R[j]*(q.A[j]*np.cos(A)[:, None]+q.flat*q.B[j]*np.sin(A)[:, None]) for j in (a, (a+b)//2, b)]))

    def rootlets(self, n, flare, thick=1.):
        """Roots that leave the feet, run out over the mud and go down into it."""
        if not self.feet:
            return
        g = self.g
        for i in range(n):
            c, t = self.feet[i % len(self.feet)]
            a = 2*math.pi*(i+g.uniform(-.3, .3))/n
            d = V(math.cos(a), math.sin(a), 0)
            L = flare*g.uniform(.55, 1.25)
            s = V(-d[1], d[0], 0)*g.uniform(-.25, .25)
            r = g.uniform(.022, .040)*thick
            h = g.uniform(.10, .26)*thick
            Q = lambda q: c+d*L*q+s*L*q*q*1.25+V(-d[1], d[0], 0)*.05*math.sin(q*7+i*2)*L
            P = [c+(0, 0, h), c+d*.075+(0, 0, h*.45), Q(.35)+(0, 0, .035), Q(.62)+(0, 0, .012), Q(.88)-(0, 0, .02), Q(1.12)-(0, 0, .16)]
            k = g.uniform(.8, 1.)
            tube(self.M, P, [r*.9, r*1.25, r*1.05, r*.85, r*.65, r*.45], 5, STRAND, k, tip=False, turn=math.pi/4)
            for q, w in ((.30, 1), (.52, -1)):          # it forks as it goes
                e = d*math.cos(.7*w)+V(-d[1], d[0], 0)*math.sin(.7*w)
                a, l = Q(q)+(0, 0, .02), L*g.uniform(.25, .5)
                tube(self.M, [a, a+e*l*.5+(0, 0, .004), a+e*l-(0, 0, .09)], [r*.7, r*.5, r*.3], 4, STRAND, k*.95, tip=False)

    def hand(self, L, p, side, d=None, **k):
        """A hand at the end of a limb."""
        w = L.P[-1]
        d = unit(L.P[-1]-L.P[-3]) if d is None else d
        k.setdefault("size", .19)
        return hand(self.M, w, d, p, side, seed=int(self.g.integers(1e6)), **k)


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
    H = (1.62, 1.95, 1.75)[v]
    a, b = ((.20, -.16), (-.26, .16), (.14, .30))[v]
    L = F.B.limb([(0, 0, -.16), (0, 0, .02), (a*.4, b*.3, H*.35), (a, b*.6, H*.7), (a*.7, b, H-.18)], [.17, .15, .105, .10, .13], n=10)
    F.feet = [(V(0, 0, 0), Y)]
    F.runs = [[L]]*3
    top = L.P[-1]
    F.B.ball(top+(0, 0, .02), (.30, .30, .14), .06)
    n = (9, 13, 11)[v]

    def more(F):
        for i in range(n):
            t = 2*math.pi*i/n+F.g.uniform(-.1, .1)
            d = V(math.cos(t), math.sin(t), 0)
            l = F.g.uniform(.20, .42)
            q = F.g.uniform(.1, 1.5)
            tube(F.M, spline([top+d*.075-(0, 0, .06), top+d*.135+(0, 0, .055), top+d*(.135+l*.35*q)+(0, 0, .055+l*.5), top+d*(.135+l*.10*q)+(0, 0, .055+l)], 9), [.024, .034, .025, .021, .028, .020, .018, .024, .009], 5, F.mat, F.g.uniform(.82, 1.08), round_=1.3)          # knuckles, though it had only been told of them
    return F.make(520, .03, roots=8, strands=6, flare=.7, thick=.036, more=more, seat=.5)


def twin(v):
    """2. Two posts grown together, with one foot."""
    F = Figure(120+v, .05)
    H = (1.85, 1.68)[v]
    s = (1, -1)[v]
    A = F.B.limb([(0, 0, -.16), (0, .02, .06), (-.05*s, 0, H*.33), (-.20*s, .02, H*.66), (-.13*s, .05, H-.12)], [.16, .15, .10, .085, .11], .10, n=10)
    C = F.B.limb([(0, 0, 0), (.06*s, 0, .10), (.07*s, .03, H*.34), (.19*s, -.04, H*.60), (.30*s, -.02, H*.82)], [.12, .12, .095, .08, .095], .10, n=9)
    F.B.limb([(0, .06, .06), (.03, .26, .03), (.05, .48, -.04)], [.085, .08, .055], .08)       # the one foot
    F.feet = [(V(0, .05, 0), Y)]
    F.runs = [[A], [C]]

    def more(F):
        for i in range(5):       # toes
            x = (i-2)*.045
            tube(F.M, [(.05+x*.7, .40, .015), (.05+x*1.3, .52, .022), (.05+x*1.6, .62, -.03)], [.026, .023, .015], 4, F.mat, .95)
        for L, k in ((A, 6), (C, 5)):
            t, d = L.P[-1], unit(L.P[-1]-L.P[-2])
            for i in range(k):
                a = 2*math.pi*i/k+.4
                q = V(math.cos(a), math.sin(a), 0)
                tube(F.M, spline([t+q*.05-d*.04, t+q*.085+d*.09, t+q*.075+d*F.g.uniform(.18, .27)], 8), [.024, .034, .026, .029, .022, .012], 6, F.mat, .95, round_=1.3)
    return F.make(640, .03, roots=8, strands=6, flare=.65, thick=.034, more=more, seat=.5)


def handpost(v):
    """3. A trunk with hands all the way up."""
    F = Figure(140+v, .12)
    H = (2.05, 1.80, 2.25)[v]
    b = ((.12, .05), (-.10, -.08), (.16, -.10))[v]
    L = F.B.limb([(0, 0, -.16), (0, 0, .04), (b[0]*.8, b[1]*.5, H*.3), (-b[0]*.5, b[1], H*.62), (b[0]*.3, 0, H*.88), (b[0]*.6, 0, H)], [.18, .155, .115, .105, .085, .05], n=12)
    F.feet = [(V(0, 0, 0), Y)]
    F.runs = [[L]]
    n = (9, 8, 10)[v]
    arms = []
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

    def more(F):
        for A, d, i in arms:
            hand(F.M, A.P[-1], A.P[-1]-A.P[-2], V(0, 0, 1)*(1 if i % 2 else -1)+d*.2, 1 if i % 3 else -1, n=(3, 5, 4, 6)[i % 4], thumbs=i % 2, size=F.g.uniform(.17, .25), curl=F.g.uniform(0, .3), fan=.5, segs=2, sides=3, mat=F.mat, uneven=.25, seed=i)
    return F.make(660, .03, roots=8, strands=4, flare=.75, thick=.034, more=more, seat=.5)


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
    return F.make(1100, .026, strands=6, more=more, thick=.03)


def legshead(v):
    """5. A head on legs."""
    F = Figure(180+v, .32)
    z = (1.05, .90, 1.2)[v]
    c = V(0, .02, z+.30)
    s = (2.6, 2.9, 2.3)[v]
    F.hip, F.chest, F.neck = V(0, 0, z), c, c
    F.head(c, (0, 1, (.10, -.10, .22)[v]), s, horns=2, horn_len=.17, gape=(.02, 0, .035)[v])
    for q in (-1, 1):
        F.leg(q, (q*.22, .09, z*.52), (q*(.16+.04*v), -.03, 0), hip=(q*.13, -.02, z+.12), thick=1.15)
    F.runs = [r[:1] for r in F.runs]
    if v == 1:
        F.leg(1, (.04, -.26, z*.5), (.06, -.34, 0), hip=(0, -.14, z+.10), thick=1.0, toe=(.1, -1, 0))
        F.runs[-1] = F.runs[-1][:1]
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
    return F.make(1300, .023, strands=5, more=more, thick=.024, roots=8)


def shared(v):
    """8. Two people sharing one back."""
    F = Figure(240+v, .6)
    H = (1.02, .98)[v]
    z = lambda q: q*H
    hip = V(0, 0, z(.90))
    F.torso(hip, V(0, 0, z(1.08)), V(0, 0, z(1.30)), V(0, 0, z(1.46)), 1.08*H, .95)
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
            F.hand(a, (0, y*.3, 1), q*y, curl=.18, size=.19, segs=2, sides=3)
    return F.make(1290, .023, strands=4, more=more, thick=.024, roots=8, flare=.5)


def chestface(v):
    """9. A person with the face on the chest."""
    F = Figure(260+v, .68)
    H = (1.04, .92, 1.16)[v]
    z = upright(F, H, lean=(.10, -.02, -.08)[v], sway=(-.05, .05, .02)[v], stance=(.17, .12, .14)[v], wide=1.12, flat=.80)
    F.B.limb([F.neck-(0, 0, .03), F.neck+(0, .02, .045)], [.07, .045], .06)       # where a head would be there is a smooth end
    F.head(V(0, .10, z(1.235)), (0, 1, -.16), 1.12, horns=0)
    p = [((-.42, .04, 1.14), (-.36, .34, 1.04), (.42, .04, 1.14), (.36, .34, 1.04)), ((-.40, .0, 1.08), (-.48, .16, .80), (.44, .02, 1.36), (.40, .20, 1.66)), ((-.42, .02, 1.50), (-.58, .06, 1.84), (.42, .02, 1.12), (.30, .30, .96))][v]
    a = F.arm(-1, V(*p[0])*(1, 1, H), V(*p[1])*(1, 1, H))
    b = F.arm(1, V(*p[2])*(1, 1, H), V(*p[3])*(1, 1, H))
    F.tail((-.02, -.36, z(.62)), (-.08, -.66, z(.24)), (-.16, -.96, -.06))

    def more(F):
        F.hand(a, (.5, .1, .8), -1, curl=.22, size=.195)
        F.hand(b, (-.5, .1, .8), 1, curl=.22, size=.195)
    return F.make(1300, .022, strands=4, more=more, thick=.022, roots=8)


def giant(v):
    """10. A person right in all things and half as big again."""
    F = Figure(280+v, .78)
    H = (1.18, 1.34)[v]
    z = upright(F, H, lean=(.30, -.02)[v], stance=(.23, .17)[v], bend=(.13, .04)[v], sway=(0, .05)[v])
    F.head(F.neck+(0, .07, .21), ((0, 1, -.38), (.2, 1, -.3))[v], 1.28, neck=F.neck, horns=2, crest=4, horn_len=.17)       # it looks down at whoever comes
    p = [((-.36, .30, .92), (-.22, .30, .58), (.36, .30, .92), (.22, .30, .58)), ((-.40, .02, 1.16), (-.10, .20, 1.26), (.44, .10, 1.24), (.66, .38, 1.42))][v]
    a = F.arm(-1, V(*p[0])*H, V(*p[1])*H, thick=H)
    b = F.arm(1, V(*p[2])*H, V(*p[3])*H, thick=H)
    F.tail((.02, -.46, z(.62)), (.12, -.86, z(.22)), (.26, -1.24, -.08), r=.13)

    def more(F):
        F.hand(a, (0, -1, .1) if v else (0, .5, 1), -1, curl=.28, size=.26)
        F.hand(b, (-.3, .1, 1) if v else (0, .5, 1), 1, curl=.28, size=.26)
    return F.make(1100, .028, strands=5, more=more, thick=.030, roots=9, flare=.8)


def child(v):
    """11. A child with a tail as long as itself, nearly right."""
    F = Figure(300+v, .86)
    H = (.80, .66, .92)[v]          # from 1.1 to 1.45 metres; the line's shortest
    z = upright(F, H, lean=(.03, .26, -.04)[v], stance=(.10, .15, .09)[v], bend=(.03, .16, .03)[v], sway=(.05, 0, -.03)[v], wide=.98)
    F.head(F.neck+(0, .04, .145), ((0, 1, .28), (-.4, 1, .2), (.3, 1, .1))[v], .98, neck=F.neck, jaw=.80, horns=2, horn_len=.09)       # it looks up
    p = [((-.30, .02, 1.12), (-.30, .24, 1.10), (.32, .0, 1.36), (.36, .10, 1.66)), ((-.34, .28, .98), (-.30, .56, .78), (.34, .30, 1.02), (.26, .60, .90)), ((-.32, .02, 1.42), (-.30, .16, 1.72), (.32, .02, 1.42), (.30, .16, 1.72))][v]
    a = F.arm(-1, V(*p[0])*H, V(*p[1])*H, thick=H)
    b = F.arm(1, V(*p[2])*H, V(*p[3])*H, thick=H)
    t = [((.0, -.34, .46), (.16, -.72, .16), (.40, -.98, .10), (.72, -1.02, .30)), ((0, -.32, .40), (-.10, -.66, .12), (-.42, -.88, .06), (-.78, -.74, .18)), ((0, -.36, .55), (-.06, -.78, .42), (-.04, -1.10, .72), (.10, -1.14, 1.12))][v]
    F.tail(*t, r=.088)

    def more(F):
        F.hand(a, (.2, .2, 1), -1, curl=.18, size=.150)
        F.hand(b, (0, 1, .1), 1, curl=.12, size=.150)
    return F.make(1250, .018, strands=4, more=more, thick=.018, roots=8, flare=.42, seat=.32)


def nearly(v):
    """12. A standing man with everything right but the fingers, which are fused."""
    F = Figure(320+v, .95)
    H = (1.10, .94, 1.03)[v]
    z = upright(F, H, lean=(-.03, .20, .05)[v], sway=(.05, -.03, .02)[v], stance=(.125, .19, .13)[v], bend=(.03, .12, .05)[v])
    F.head(F.neck+(0, .05, .172), ((.5, 1, .02), (.35, 1, .05), (0, 1, -.5))[v], 1.0, neck=F.neck, horns=2, crest=5, horn_len=.15)
    p = [((-.34, .0, 1.10), (-.40, .06, .82), (.36, .10, 1.42), (.17, .26, 1.62)), ((-.38, .22, 1.10), (-.46, .56, 1.14), (.38, -.02, 1.12), (.50, -.16, .90)), ((-.30, .16, 1.06), (-.12, .34, 1.28), (.30, .16, 1.04), (.13, .36, 1.22))][v]
    a = F.arm(-1, V(*p[0])*H, V(*p[1])*H)
    b = F.arm(1, V(*p[2])*H, V(*p[3])*H)
    F.tail((.02, -.36, z(.60)), (.10, -.66, z(.22)), (.22, -.98, -.06))

    def more(F):       # it holds them out, and they are mittens
        F.hand(a, (.25, .1, 1), -1, n=4, fused=.50, curl=.10, size=.205)
        F.hand(b, (-.25, .1, 1), 1, n=4, fused=.50, curl=.10, size=.205)
    return F.make(1450, .020, strands=4, more=more, thick=.020, roots=8, flare=.45)


KINDS = [(post, 3), (twin, 2), (handpost, 3), (headless, 3), (legshead, 3), (fivehands, 3), (backwards, 3), (shared, 2), (chestface, 3), (giant, 2), (child, 3), (nearly, 3)]
WHO = [(f"Figure{k+1:02}{'abc'[v]}", f, v) for k, (f, n) in enumerate(KINDS) for v in range(n)]          # 33, from the first made to the last but one


def pieces():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as E:
        return dict(zip((n for n, _, _ in WHO), E.map(_one, range(len(WHO)))))


def _one(i):
    return WHO[i][1](WHO[i][2])

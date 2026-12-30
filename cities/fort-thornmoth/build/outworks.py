"""Before the walls: stakes on the brow, the stubs of a Legion outer wall nobody rebuilt, stones rolled off the roads."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import LineString, Point
from kit import *
from carpentry import trunk, bind
from lite.mesh import Mesh
import bluff, hill

G = lambda x, y: float(hill.height(x, y))
STAKES = [((-213.6, -50.6), (-207.4, -57.0), 1), ((-204.6, -52.6), (-199.4, -56.8), 1), ((-203.0, -42.6), (-198.6, -39.0), -1), ((-277.6, -27.2), (-274.6, -20.4), 1), ((-275.6, -47.4), (-272.6, -53.4), -1), ((-249.6, 7.6), (-243.6, 7.9), 1)]          # from, to, which side the points lean
STUBS = [((-216.8, -52.4), (-211.4, -54.8), (1.75, 1.3, 1.45, .8, .35)), ((-202.4, -48.6), (-198.2, -47.0), (.5, .95, .6, .3)), ((-277.4, -29.6), (-280.6, -25.0), (.5, .95, .45, .2))]


def stakes(m, a, b, out, r):
    """Sharpened river poles set in the turf, their points outward, corded to a rail; some have rotted off short."""
    a, b = np.array(a), np.array(b); L = np.hypot(*(b-a)); u = (b-a)/L; n = np.array([u[1], -u[0]])*out; N = int(L/.52); tops = []
    for i in range(N):
        q = a+u*(i+.5+r.uniform(-.2, .2))*L/N; z = G(*q)
        if r.random() < .10: continue
        l = r.uniform(1.7, 2.3) if r.random() > .18 else r.uniform(.5, .9); d = np.array([*(n*.62+u*r.uniform(-.14, .14)), .80]); d /= np.linalg.norm(d); p = np.array([*q, z]); R = r.uniform(.055, .08); trunk(m, p-d*.35, p+d*(l-.32), R, R*.86, r.uniform(.72, 1.), 5, cap=False, bend=.02); trunk(m, p+d*(l-.33), p+d*l, R*.86, .008, 1.35, 5, cap=False)
        if l > 1.5: tops.append(p+d*1.05)
        if i % 4 == 1: U, V = np.array([*u, 0]), np.array([*n, 0]); m.hull([q+U*x*w+V*y*w for q, w in ((p-d*.1, .22), (p+d*l, .05)) for x in (-1, 1) for y in (-1, 1)])          # it leans and comes to a point as the pole does
    if len(tops) > 3:
        for c, d in ((0, len(tops)//2+1), (len(tops)//2, len(tops)-1)): e = np.array([*(-n*.10), .02]); trunk(m, tops[c]+e-[*(u*.3), 0], tops[d]+e+[*(u*.3), 0], .05, .042, .85)
        for t in tops[::3]: bind(m, t, (*u, 0), .20, 4, .02)


def stub(m, a, b, H, r):
    """A length of old wall, stone by stone down to nothing: faced both sides, its heart of rubble open to the rain."""
    a, b = np.array(a), np.array(b); L = np.hypot(*(b-a)); u = (b-a)/L; n = np.array([u[1], -u[0]]); k = len(H); yaw = math.atan2(u[1], u[0]); w = .95
    for i, h in enumerate(H):
        c = a+u*(i+.5)*L/k; z = min(G(*(c+n*q)) for q in (-.6, .6))-.35; top = G(*c)+h; m.box('bond', (*c, z), (L/k+.01, w, top-z), yaw, np.array([.86, .92, .76])*r.uniform(.9, 1.05), 1., 'bt'); m.solid((*c, (z+top)/2), (L/k, w, top-z), yaw); X = np.linspace(-.5, .5, 4)*L/k; Y = np.array([-.5, -.1, .32, .5])*w
        P = np.array([[[*(c+u*x+n*y), top+(0 if j in (0, 3) else r.uniform(.03, .20))] for x in X] for j, y in enumerate(Y)]); m.grid('rubble', P[::-1], P[::-1][..., :2]/1.9, np.full((4, 4, 3), [.86, .95, .72]))
        for g in range(2):          # facing stones still in their course at the head
            q = c+u*r.uniform(-.35, .35)*L/k+n*(.5 if g else -.5)*(w-.3); t = r.uniform(.14, .3); m.box('ashlar', (*q, top-.03), (r.uniform(.4, .7), .34, t), yaw+r.uniform(-.08, .08), [.85, .92, .74], .9, 'b')
    for _ in range(int(L*1.6)): q = a+u*r.uniform(0, L)+n*r.choice([-1, 1])*r.uniform(.75, 1.7); s = r.uniform(.22, .5); m.box('ashlar', (*q, G(*q)-s*.3), (s*1.4, s, s*.8), r.uniform(0, 3), np.array([.8, .9, .7])*r.uniform(.8, 1.1), .92, 'b')


def milestone(m, x, y, yaw):
    z = G(x, y); m.lathe('rock', (x, y, z-.3), [(.25, 0), (.235, .55), (.25, .60), (.225, 1.2), (.20, 1.32), (.10, 1.40), (.0, 1.41)], 10, [.7, 1.15, 1.35, 1.35, 1.45, 1.4, 1.4]); m.box('ashlar', (x, y, z-.2), (.62, .62, .32), yaw, .8, .9, 'b'); m.solid((x, y, z+.5), (.5, .5, 1.1))


def mark(p, x, y, yaw): p.put('FallenMarker', (x, y, G(x, y)-.10), yaw, .5, 'bluff')


def verge(p, line, seed, gap=1.5):
    """Stones thrown to the side of a way for two hundred years."""
    r = np.random.default_rng(seed); l = LineString(line); k = 0
    for s in np.arange(1., l.length-1, gap):
        for g in (-1, 1):
            if r.random() < .84: continue
            q = np.array(l.interpolate(s+r.uniform(-.5, .5)).coords[0]); t = np.array(l.interpolate(min(s+.6, l.length)).coords[0])-np.array(l.interpolate(max(s-.6, 0)).coords[0]); t /= np.hypot(*t); q = q+np.array([-t[1], t[0]])*g*r.uniform(1.8, 2.5)
            if sh.box(X0-3, Y0-1, X1+4.5, Y1+1).contains(Point(q)) or Point(q).distance(sh.box(-224, -41, -214, -29)) < .5: continue
            z = float(r.uniform(.22, .46)); p.put('Fallen'+('Boulder', 'Heap', 'Slab')[int(r.integers(3))], (*q, G(*q)-.30*z), float(r.uniform(0, 6.3)), round(z, 2), 'bluff'); k += 1
    return k


def build(p):
    m = Mesh(); r = np.random.default_rng(31); [stakes(m, a, b, o, r) for a, b, o in STAKES[:3]]; [stub(m, a, b, H, r) for a, b, H in STUBS[:2]]; mark(p, -206.0, -44.6, .5); w = Mesh(); [stakes(w, a, b, o, r) for a, b, o in STAKES[3:5]]; [stub(w, a, b, H, r) for a, b, H in STUBS[2:]]; mark(p, -281.4, -33.6, .2); n = Mesh(); stakes(n, *STAKES[5][:2], STAKES[5][2], r)
    p.world('OutworksEast', m, 'fort'); p.world('OutworksWest', w, 'fort'); p.world('OutworksNorth', n, 'fort'); verge(p, bluff.TOLL, 5); verge(p, bluff.ROAD, 6)

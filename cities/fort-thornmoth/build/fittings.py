"""What the fort's parts share: floors, gate leaves, the fire bowl, pennants, reed screens, posts. All on the fort's own sheets."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, box
from kit import *
from masons import *
from carpentry import BOARDS, twoface
from lite import craft, collide, hoist, ironwork
from lite.mesh import Mesh, Face


def pave(m, g, z, mat='court', tint=None, cell=3.2, thick=.5, solid=True):
    """A level floor of any outline, in cells small enough to carry its wear."""
    if solid: collide.slab(m, g, lambda x, y: np.full(len(np.atleast_1d(x)), float(z)), thick, 12., .97)
    k = TILE[mat]; x0, y0, x1, y1 = g.bounds; nx, ny = max(1, round((x1-x0)/cell)), max(1, round((y1-y0)/cell)); X, Y = np.linspace(x0, x1, nx+1), np.linspace(y0, y1, ny+1); r = np.random.default_rng(3)
    for i in range(nx):
        for j in range(ny):
            for q in sh.get_parts(g.intersection(box(X[i], Y[j], X[i+1], Y[j+1]))):
                if q.geom_type != 'Polygon' or q.area < .01: continue
                P = np.array(sh.geometry.polygon.orient(q).exterior.coords)[:-1]; V = np.column_stack((P, np.full(len(P), z))); m.poly(mat, V, P/k, .92 if tint is None else tint(V))


def screen(m, a, b, z0, h0, h1=None, frame=True, col=1., post=.055, both=True, lean=0., seed=0, ties=(.12, .55, .9)):
    """A reed hurdle between two river poles."""
    canes(m, a, b, z0, h0, h1, col, seed, both, lean=lean, ties=ties); z = np.broadcast_to(z0, 2); h1 = h0 if h1 is None else h1
    if frame: [trunk(m, (*np.array(c)[:2], q-.2), (*np.array(c)[:2], q+h+.18), post, post*.85, .85) for c, q, h in ((a, z[0], h0), (b, z[1], h1))]


def rail(m, pts, h=.95, every=2.):
    """A guard rail of river poles bound with rope."""
    P = np.array(pts, float)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        n = max(1, round(np.linalg.norm(b-a)/every)); Q = a+(b-a)*np.linspace(0, 1, n+1)[:, None]
        for q in Q[(0 if i == 0 else 1):]: trunk(m, q-[0, 0, .2], q+[0, 0, h+.10], .05, .045, .85); bind(m, q+[0, 0, h], (0, 0, 1), .11, 3, .016)
        for z in (h, h*.52): trunk(m, a+[0, 0, z], b+[0, 0, z], .036, .032, .9, 5, bend=0)


def pole(m, p, h, r=.14, foot=.2, col=.85): trunk(m, (*p[:2], p[2]-foot), (*p[:2], p[2]+h), r, r*.86, col)


def leaf(m, hinge, yaw, w, h, spring=None, side=1, seed=0, thick=.09):
    """One leaf of a great gate, hung at `hinge` (its foot) and reaching w along yaw: upright boards cut to the arch, ledges and a brace behind, three straps on their pins."""
    r = np.random.default_rng(seed); u = np.array([math.cos(yaw), math.sin(yaw), 0]); n = np.array([u[1], -u[0], 0]); H = np.array(hinge, float); N = max(3, round(w/.27)); top = lambda x: h if spring is None else spring+(h-spring)*math.sqrt(max(0, 1-((w-x)/w)**2)); g = math.copysign(1, side)
    for i in range(N):
        a, b = w*i/N, w*(i+1)/N; ta, tb = top(a), top(b); row = BOARDS[int(r.integers(4))]; va, vb = SPAR.v(row, .05), SPAR.v(row, .95); c = r.uniform(.74, 1.02); f = r.uniform(0, 1); P = lambda x, z, d: H+u*x+n*d+[0, 0, z]
        for d in (thick/2, -thick/2): m_ = [P(a+.008, .05, d), P(b-.008, .05, d), P(b-.008, tb, d), P(a+.008, ta, d)]; craft._quad(m, 'spar', m_, [(f, va), (f, vb), (f+tb/2, vb), (f+ta/2, va)], [np.full(3, c*.7)]*2+[np.full(3, c)]*2, [n*math.copysign(1, d)]*4)
        craft._quad(m, 'spar', [P(a, ta, thick/2), P(b, tb, thick/2), P(b, tb, -thick/2), P(a, ta, -thick/2)], [(0, SPAR.v('edge', .1)), (.13, SPAR.v('edge', .1)), (.13, SPAR.v('edge', .9)), (0, SPAR.v('edge', .9))], .7, [np.array([0, 0, 1.])]*4)
    for x, q in ((0, -1), (w, 1)): craft._quad(m, 'spar', [H+u*x+n*d+[0, 0, z] for d, z in ((thick/2, .05), (-thick/2, .05), (-thick/2, top(x)), (thick/2, top(x)))], [(0, SPAR.v('edge', .1)), (0, SPAR.v('edge', .9)), (top(x)/2, SPAR.v('edge', .9)), (top(x)/2, SPAR.v('edge', .1))], .65, [u*q]*4)
    s = spring or h-.25; k = -g*(thick/2+.045)
    for z in (.32, s*.52, s-.12): beam(m, H+u*.05+n*k+[0, 0, z], H+u*(w-.05)+n*k+[0, 0, z], .09, .17, .85)
    beam(m, H+u*.12+n*k+[0, 0, .42], H+u*(w-.12)+n*k+[0, 0, s*.52-.1], .07, .14, .8, ends=False)
    for z in (.32, s*.52, s-.12): ironwork.strap(m, H-u*.02+n*g*thick/2+[0, 0, z], H+u*(w*.82)+n*g*thick/2+[0, 0, z], n*g, .13, .07, IRON, tip=None, thick=.012, rivets=None); m.lathe('metal', tuple(H+n*g*(thick/2+.02)-u*.03+[0, 0, z-.09]), [(.035, 0), (.035, .18)], 6, .7)
    m.solid(H+u*w/2+[0, 0, h/2], (w, .14, h), yaw)


def brazier(tall=.62):
    """The keepers' fire bowl: a Legion corner stone set on end, an iron bowl on three legs hooked over it."""
    m = Mesh(); m.box('ashlar', (0, 0, -.25), (.78, .78, .40), .06, .8, .85, 'b'); m.box('ashlar', (0, 0, .15), (.56, .56, tall-.15), -.05, .95, .95, 'b'); z = tall
    for a in range(3): t = a*math.tau/3+.4; c, s = math.cos(t), math.sin(t); m.beam('metal', (c*.24, s*.24, z-.03), (c*.34, s*.34, z+.36), .045, .045, .7)
    m.lathe('metal', (0, 0, z+.02), [(.10, 0), (.27, .10), (.40, .28), (.43, .40), (.36, .36), (.0, .20)], 9, .75); m.solid((0, 0, .5), (.8, .8, 1.3)); return m


FIRE = .92          # the coals over the bowl's foot, at the tall of .62


def flue():
    """A chimney's head above a roof: rubble as the low walls are, a string, four stubs and a flagstone over them so the rain stays out. It stands on its own middle; the smoke leaves at FLUE."""
    m = Mesh(); m.box('rubble', (0, 0, 0), (.80, .62, 1.72), 0, .92, .95, 'b'); m.box('ashlar', (0, 0, 1.70), (.90, .72, .12), 0, .95, 1., ''); m.box('openings', (0, 0, 1.82), (.50, .34, .02), 0, .3, 1., 'b')
    for x in (-.31, .31):
        for y in (-.22, .22): m.box('rubble', (x, y, 1.82), (.18, .18, .24), 0, .85, .95, 'bt')
    m.box('ashlar', (.01, 0, 2.06), (.94, .76, .10), .02, .9, .96, ''); m.solid((0, 0, 1.08), (.84, .66, 2.16)); return m


def pennant(m, top, w, L, along, seed=0, col=1.):
    """The keepers' colours on Imperial iron: a long tongue of plaited reed, bound at its head with cord and weighted with a bone pin; no sign on it."""
    r = np.random.default_rng(seed); top = np.array(top, float); u = np.array([*along, 0.])[:3]; n = np.array([u[1], -u[0], 0]); T = np.linspace(0, 1, 5); c0 = r.uniform(0, 5); va, vb = REED.v('mat', .03), REED.v('mat', .97)
    P = lambda s, t: top+u*s*w*(.5 if t < .75 else .5*(1-(t-.75)/.25*.85))+n*(.03+.10*math.sin(3.4*t+c0)*t)+[0, 0, -L*t]; C_ = lambda t: np.array([.62, .84, .60])*(1.05-.25*t)*col if t < .7 else np.array([1.15, 1.10, 1.0])*col
    for a, b in zip(T, T[1:]):
        q = [P(-1, b), P(1, b), P(1, a), P(-1, a)]; k = w/2/.44*(vb-va)*(.5 if w < .44 else .5*.44/w*w/.44); vm = (va+vb)/2; half = min(w, .44)/.88*(vb-va); uv = [(b*L/2, vm-half), (b*L/2, vm+half), (a*L/2, vm+half), (a*L/2, vm-half)]; cc = [C_(b), C_(b), C_(a), C_(a)]; twoface(m, q, uv, cc, .8)
    trunk(m, top-u*(w/2+.12), top+u*(w/2+.12), .03, .03, .9, 5); trunk(m, P(0, 1.)+[0, 0, .12], P(0, 1.)-[0, 0, .16], .022, .008, 2.4, 4, cap=False)


def goods(m, lst, base):
    """Wares set down on one level as part of a bigger model: (mesh, x, y, yaw[, lift])."""
    for g, x, y, yaw, *z in lst: m.add(g, (x, y, base+(z[0] if z else 0)), yaw)

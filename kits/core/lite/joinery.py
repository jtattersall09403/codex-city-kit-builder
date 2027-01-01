"""Timber that a hand has worked: hewn beams, worn planks, turned finials and balusters, sawn brackets, mouldings, pegs and wedged tenons.

    W = craft.Stock('CbWood', wood.rows(), wood.METRES, hewn=1.)     # say it once: every craft.member, cover.boards and boards_over in W is hewn from then on
    joinery.finial(m, at, (0, 0, 1), W, 'bud', r=.11, h=.42)         # a knob that ends a post, a ridge, a gable, a bed's leg, a newel: FINIALS, or your own outline
    joinery.balustrade(m, a, b, W, kind='vase')                      # rail, sill, balusters and a newel at each end: BALUSTERS, 'cut' for sawn boards, 'sticks'
    joinery.bracket(m, at, out, W, .55, .60)                         # a sawn bracket under an eave, a shelf, a jetty: BRACKETS
    joinery.moulding(m, path, W, 'cove', .09)                        # run along a beam, a lintel, a shelf's edge, a door's head: MOULDINGS
    joinery.tenon(m, at, out, .10, .16, W)                           # a beam's end come through the post it is wedged in
    joinery.peg(m, at, out, .014, W)

Gideon's turned work (kits/core/worked.py finial and spindle, crown_stock.finial, blackwood's balustrade) brought to the light kit's cost. What makes it read: no edge is ruled, no
face is flat from end to end, each arris is worn by its own amount and is paler than the face, every neck of a turning is dark and every bead catches the light, and a joint shows
what holds it. Everything takes its sizes, so fine dark oak, silver driftwood and tarred ship's timber are one set of calls over three sheets (`wood.Wood`)."""
import math

import numpy as np

from . import craft

unit, Z = craft.unit, np.array([0, 0, 1.])
# an outline is (height, radius): 0 to 1 of the piece's height, and shares of its radius. The first is where it sits.
FINIALS = dict(
    bud=((0, .62), (.05, .78), (.10, .74), (.14, .46), (.20, .40), (.25, .62), (.30, .66), (.34, .52), (.42, .80), (.52, 1.), (.62, .97), (.72, .74), (.84, .38), (.95, .13), (1., .03)),          # Gideon's fired bud
    gourd=((0, .70), (.06, .86), (.12, .62), (.20, .78), (.32, 1.), (.44, .92), (.55, .58), (.62, .46), (.70, .58), (.79, .60), (.88, .42), (.96, .18), (1., .05)),
    egg=((0, .80), (.07, .92), (.13, .58), (.20, .52), (.30, .84), (.46, 1.), (.62, .96), (.78, .74), (.92, .36), (1., .06)),
    spear=((0, .80), (.06, 1.), (.12, .94), (.17, .55), (.24, .48), (.34, .74), (.44, .70), (.66, .40), (.86, .18), (1., .03)),
    stack=((0, .70), (.06, 1.), (.15, 1.), (.20, .55), (.27, .55), (.32, .88), (.42, .88), (.47, .48), (.54, .48), (.59, .74), (.69, .72), (.74, .38), (.82, .42), (.92, .30), (1., .05)),
    knob=((0, .55), (.12, .50), (.24, .74), (.42, .98), (.60, 1.), (.78, .84), (.92, .48), (1., .10)))
BALUSTERS = dict(
    vase=((0, .62), (.05, .62), (.07, .92), (.11, .92), (.14, .50), (.20, .56), (.34, 1.), (.46, .86), (.66, .46), (.80, .40), (.84, .74), (.88, .74), (.90, .55), (1., .55)),
    spindle=((0, .55), (.07, .55), (.10, .98), (.14, 1.), (.18, .56), (.30, .52), (.50, .66), (.70, .52), (.82, .56), (.86, 1.), (.90, .98), (.93, .55), (1., .55)),
    reel=((0, .60), (.10, .60), (.13, .95), (.20, .60), (.30, .60), (.33, 1.), (.40, .58), (.60, .58), (.67, 1.), (.70, .60), (.80, .60), (.87, .95), (.90, .60), (1., .60)))
MOULDINGS = dict(          # (out, up) of a face 1 high, from its foot to its top
    cove=((0, 0), (.22, .02), (.24, .16), (.30, .22), (.36, .42), (.52, .62), (.74, .74), (.78, .80), (.80, 1.), (0, 1.)), bead=((0, 0), (.16, .03), (.18, .22), (.34, .30), (.44, .50), (.34, .70), (.18, .78), (.16, .97), (0, 1.)),
    rail=((-.50, .12), (-.62, .30), (-.58, .62), (-.34, .90), (0, 1.), (.34, .90), (.58, .62), (.62, .30), (.50, .12), (.42, 0), (-.42, 0)))
BRACKETS = dict(          # the sawn edge from the foot on the wall to the nose under what it bears: (out, up), both 0 to 1
    scroll=((.10, 0), (.20, .03), (.25, .11), (.20, .19), (.17, .29), (.24, .43), (.38, .55), (.50, .59), (.56, .55), (.64, .56), (.69, .64), (.76, .76), (.88, .84), (.97, .86), (1., .92)),
    ogee=((.12, 0), (.22, .08), (.24, .24), (.30, .42), (.44, .58), (.62, .66), (.80, .72), (.94, .80), (1., .92)), prow=((.14, 0), (.17, .22), (.27, .46), (.45, .66), (.68, .79), (.86, .80), (1., .88)),
    step=((.14, 0), (.16, .24), (.34, .27), (.36, .50), (.58, .53), (.60, .74), (.88, .77), (1., .90)))


def _rgb(c): return np.broadcast_to(np.asarray(c, float), 3)


def beam(m, a, b, w, h, stock, row, end='end', up=(0, 0, 1), col=1., seed=0, taper=1., ends=(True, True), hewn=1.):
    """A hewn timber where craft.member lays a planed one, with the same arguments: it is bowed a little, its faces swell, and each arris is worn away by its own amount and comes and
    goes. 32 triangles, and 16 more for each further metre."""
    a, b = np.asarray(a, float), np.asarray(b, float); f, r, q = craft.frame(a, b, up); L = np.linalg.norm(b-a); g = craft._chance(seed, a+b*.31); k = max(1, min(6, round(L/1.1))); s = np.r_[0, np.sort((np.arange(1, k)+g.uniform(-.22, .22, k-1))/k), 1]; n = k+1
    S = min(w, h); bow = np.sin(math.pi*s)[:, None]*g.normal(0, 1, 2)*min(.0035*L, .07*S)*hewn; Wd, Hd = (d*(1+(taper-1)*s)*(1+g.normal(0, .022*hewn, n)*(s > 0)*(s < 1)) for d in (w, h)); C = a+(b-a)*s[:, None]+r*bow[:, :1]+q*bow[:, 1:]
    e = (.07+.24*min(hewn, 1.3)*np.clip(g.beta(1.2, 2., (n, 4))+g.uniform(-.10, .32, 4), .0, 1))*S; e = np.minimum(e, .36*S); e[1:-1] = (e[1:-1]*2+e[:-2]+e[2:])/4
    N = [-q, r, q, -r]; corner = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; way = [r, q, -r, -q]; P = np.zeros((n, 8, 3))          # two points a corner: where face i-1 stops and where face i starts
    for c, (x, y) in enumerate(corner):
        p = C+r*(x*Wd/2)[:, None]+q*(y*Hd/2)[:, None]; P[:, 2*c] = p-way[c-1]*e[:, c:c+1]; P[:, 2*c+1] = p+way[c]*e[:, c:c+1]
    for i, on in zip((0, -1), ends): P[i] += f*((P[i]-C[i]) @ r*g.normal(0, .05*hewn)+(P[i]-C[i]) @ q*g.normal(0, .05*hewn))[:, None]*on
    u0, tone, dull = g.random(), _rgb(col), g.uniform(.90, 1.06, (4,)); weak = np.r_[.86, np.ones(n-2), .90]*(1+g.normal(0, .035, n)); M = stock.metres
    for i in range(4):
        j = (i+1) % 4; wide = (w, h)[i % 2]; cols = [P[:, 2*i+1], P[:, 2*j], P[:, 2*j+1]]; lay = 1. if row in stock.whole else min(1., wide/stock.tall(row)); v0 = g.random()*(1-lay); E = float(e.mean())/wide; v = [float(stock.v(row, v0+lay*t)) for t in (min(E, .3), 1-min(E, .3), 1.)]
        G = np.stack(cols, 1); UV = np.stack(np.broadcast_arrays((u0+.37*i+s*L/M)[:, None], np.array(v)[None]), -1); Nn = np.broadcast_to(np.array([N[i], N[i], N[j]]), (n, 3, 3)); K = np.stack([weak*dull[i], weak*dull[i], weak*dull[j]], 1)[..., None]*tone
        K = K*np.array([1., 1+.12*min(hewn, 1.5), 1+.12*min(hewn, 1.5)])[None, :, None]; _sheet(m, stock.mat, G, UV, K, Nn)
    if end not in stock.rows: end = row
    size = stock.tall(end)/M
    for on, i, o in zip(ends, (0, -1), (-f, f)):
        if not on: continue
        R = P[i]; c = R.mean(0); uu = math.floor(g.random()/size)*size; wd, hd = Wd[i], Hd[i]; uv = np.array([(uu+size*(.5+.92*((p-C[i]) @ r)/max(wd, hd)), float(stock.v(end, .5+.92*((p-C[i]) @ q)/max(wd, hd)))) for p in [c, *R]])
        for z in range(8): t = [0, 1+z, 1+(z+1) % 8]; X = np.array([c, *R])[t]; t = t if np.cross(X[1]-X[0], X[2]-X[0]) @ o > 0 else t[::-1]; m.tris(stock.mat, np.array([c, *R])[t], uv[t], np.stack([tone*(1.22 if z_ == 0 else .86) for z_ in t]))
    return f, r, q


def _sheet(m, mat, P, UV, C, N):
    """A grid with its own normals, wound to face along them."""
    r, c = P.shape[:2]; i = np.arange(r*c).reshape(r, c); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); t = q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3); X, n = P.reshape(-1, 3), np.asarray(N).reshape(-1, 3)
    bad = np.einsum('ij,ij->i', np.cross(X[t[:, 1]]-X[t[:, 0]], X[t[:, 2]]-X[t[:, 0]]), n[t].sum(1)) < 0; t[bad] = t[bad][:, ::-1]; m.tris(mat, X[t], UV.reshape(-1, 2)[t], np.broadcast_to(C, P.shape).reshape(-1, 3)[t], n[t])


def plank(m, a, b, wide, thick, stock, up=(0, 0, 1), col=.9, seed=0, hewn=1., under=True, nails=2, row=None, split=.35, bevel=None, crack=False, bays=2.4, tone=None, rub=None):
    """One split board from a to b, the middle of its top between them: its edges wander and are rubbed round, it is cupped, one end may be split, and nails or pegs hold it.
    About 24 triangles, 2 more a nail. bevel: how much of the board's grain its rubbed edge shows, by its true width (1.); None a hair of it, which smears where the edge is broad or near the eye.
    rub: how deep its edge is rubbed away, metres; a deep one leaves a dark bite at each corner where two boards meet end to end. crack: a split end is a thin dark wedge that runs up the grain, not an end pulled out of square. bays: metres between the board's own points, for an edge that wanders and a tone that changes along it; tone(points [n, 3]) -> what its colour is multiplied by there."""
    a, b = np.asarray(a, float), np.asarray(b, float); f, r, q = craft.frame(a, b, up); g = craft._chance(seed, a*1.7+b); L = np.linalg.norm(b-a); k = max(1, round(L/bays)); s = np.linspace(0, 1, k+1); n = k+1; M = stock.metres; row = row or f'board{int(g.integers(4))}'; u0 = g.random()
    edge = [g.normal(0, .020*hewn*wide, n)+sg*wide/2 for sg in (-1, 1)]; worn = min(.36*thick, .015)*min(hewn, 1.4)+.002 if rub is None else float(rub); lift = g.normal(0, .0025*hewn, n); cup = g.choice([-1, 1])*g.uniform(0, .010)*wide*hewn*2; at = lambda i, x, z: a+(b-a)*s[i]+r*x+q*z
    rows = [[at(i, x, z) for i in range(n)] for x, z in ()]; X = [(0, 0, -thick), (0, 0, -worn), (0, worn*1.6, 0), (1, -worn*1.6, 0), (1, 0, -worn), (1, 0, -thick)]; P = np.array([[at(i, edge[c][i]+d, z+(lift[i]+(cup if z == 0 else cup*.6) if z > -thick else 0)) for c, d, z in X] for i in range(n)])
    rifts = []
    if crack and split:
        for i in (0, n-1):
            rifts += [(i, g.uniform(-.36, .36)*wide, min(g.uniform(.10, .42), .4*L), g.uniform(.0025, .0055)) for _ in range(2) if g.random() < split]
    elif split and g.random() < split*hewn: i = g.choice([0, n-1]); d = (b-a)/L*(1 if i == 0 else -1); e = int(g.integers(2)); P[i, 3*e:3*e+3] += d*g.uniform(.015, .06)
    va = [float(stock.v(row, t)) for t in (.06, .94)]; ed = [float(stock.v('edge' if 'edge' in stock.rows else row, t)) for t in (.1, .5)]; c = _rgb(col)*g.uniform(.84, 1.14); uu = (u0+s*L/M)[:, None]; lay = lambda cols, v, N, K: _sheet(m, stock.mat, P[:, cols], np.stack(np.broadcast_arrays(uu, np.array(v)[None]), -1), np.array(K)[None, :, None]*c*(1. if tone is None else np.reshape(tone(P[:, cols].reshape(-1, 3)), (n, len(cols), -1))), np.broadcast_to(np.array(N), (n, len(cols), 3)))
    dv = .004 if bevel is None else float(bevel)*(va[1]-va[0])*worn*1.9/wide; lay([2, 3], va, [q, q], [1., 1.]); lay([0, 1], ed, [-r, -r], [.40, .75]); lay([1, 2], [va[0]+dv, va[0]], [unit(q-r), q], [.58, 1.05]); lay([3, 4], [va[1], va[1]-dv], [q, unit(q+r)], [1.05, .58]); lay([4, 5], ed[::-1], [r, r], [.75, .40])
    e0, e1 = (float(stock.v('end' if 'end' in stock.rows else row, t)) for t in (.34, .62))
    for i, o in ((0, -f), (-1, f)): R = P[i]; _quad = lambda p, v: craft._quad(m, stock.mat, p, [(u0, v[0]), (u0+wide/M, v[0]), (u0+wide/M, v[1]), (u0, v[1])], c*.82, [o]*4); _quad([R[0], R[5], R[4], R[1]], (e0, e1)); _quad([R[1], R[4], R[3], R[2]], (e1, e1+.004))
    if under: craft._quad(m, stock.mat, [P[0, 0], P[-1, 0], P[-1, 5], P[0, 5]], [(u0, va[0]), (u0+L/M, va[0]), (u0+L/M, va[1]), (u0, va[1])], c*.42, [-q]*4)
    for i, x, far, o in rifts:
        t = lambda q_: a+(b-a)*(q_ if i == 0 else 1-q_)+r*0
        zz = lambda q_: np.interp(q_ if i == 0 else 1-q_, s, lift)+cup+.0009
        R = [t(0)+r*(x-o)+q*zz(0), t(0)+r*(x+o)+q*zz(0), t(far*.55/L)+r*(x+o*.9)+q*zz(far*.55/L), t(far/L)+r*(x+o*1.6)+q*zz(far/L), t(far*.5/L)+r*(x-o*.1)+q*zz(far*.5/L)]; R = R if np.cross(R[1]-R[0], R[2]-R[0]) @ q > 0 else R[::-1]
        m.poly(stock.mat, R, [(.5, e0)]*5, np.full(3, .05))
    for i, sg in ((0, 1), (-1, -1)) if nails and L > .5 else ():
        for j in range(nails): x = wide*((j+.5)/nails-.5)*.62 if nails > 1 else 0; p = at(i, x+g.normal(0, .006), .0012+lift[i]+cup)+f*sg*(.055+g.uniform(0, .02)); z = .0062; craft._quad(m, stock.mat, [p-f*z, p+r*z, p+f*z, p-r*z], [(.5, e0)]*4, c*.16, [q]*4)


def turn(m, at, axis, outline, stock, row='beam0', r=.1, h=.4, sides=12, col=1., lobes=0, deep=.10, twist=0., seed=0, cap=True):
    """A turned or carved round piece from `at` along axis. outline: FINIALS' own form. lobes: flutes cut round its swellings, `deep` of its radius, leaning by `twist` turns. The grain
    runs up it, its necks are dark and its beads are rubbed."""
    at = np.asarray(at, float); f, x, y = craft.frame(at, at+np.asarray(axis, float)); O = np.array(outline, float); z, R = O[:, 0]*h, O[:, 1]*r; sides = sides if not lobes else max(sides, 2*lobes); A = np.linspace(0, math.tau, sides+1); g = craft._chance(seed+5, at)
    mean = np.interp(np.arange(len(R))-1, np.arange(len(R)), R)*.5+np.interp(np.arange(len(R))+1, np.arange(len(R)), R)*.5; dip = (R-mean)/r; K = np.clip(1+2.2*dip, .42, 1.22); K[0] *= .8; flute = np.clip(dip*6+.5, 0, 1)*(R/r > .5)
    P = np.array([at+f*zz+(q*(1+fl*deep*(np.cos(lobes*(A+twist*math.tau*zz/h))-1)/2*2 if lobes else q*0+1+.010*np.sin(3*A+zz*9)))[:, None]*(np.cos(A)[:, None]*x+np.sin(A)[:, None]*y) for zz, q, fl in zip(z, R, flute)]) if lobes else np.array([at+f*zz+(q*(1+.012*np.sin(3*A+zz*9)))[:, None]*(np.cos(A)[:, None]*x+np.sin(A)[:, None]*y) for zz, q in zip(z, R)])
    run = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(R)))]; lay = min(1., math.pi*r/stock.tall(row)); half = sides//2; t = g.random()*(1-lay)+lay*np.r_[np.linspace(0, 1, half+1), np.linspace(1, 0, sides-half+1)[1:]]
    C = K[:, None]*(1-.26*flute[:, None]*(1-np.cos(lobes*(A[None]+twist*math.tau*z[:, None]/h)))/2 if lobes else np.ones((1, sides+1))); m.grid(stock.mat, P, np.stack(np.broadcast_arrays((g.random()+run/stock.metres)[:, None], stock.v(row, t)[None]), -1), C[..., None]*_rgb(col), True, flip=bool(np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ (P[0, 0]-at-f*z[0]) < 0))
    if cap and R[0] > .02: q = P[0, :-1][::-1]; m.poly(stock.mat, q, [(.1+.05*math.cos(a), float(stock.v('end' if 'end' in stock.rows else row, .5+.3*math.sin(a)))) for a in A[:-1]], .5*float(np.mean(col)))
    return at+f*h


def finial(m, at, axis, stock, kind='bud', r=.10, h=.40, row='beam0', col=1., sides=12, **k):
    """A turned knob to end a post, a ridge, a gable's point, a newel or a bed's leg. kind: a name of FINIALS or an outline of your own people's. 290 triangles for a bud of 12 sides."""
    return turn(m, at, axis, FINIALS[kind] if isinstance(kind, str) else kind, stock, row, r, h, sides, col, **k)


def moulding(m, path, stock, kind='cove', size=.09, out=None, row='edge', col=1., closed=False, ends=True):
    """A run of moulding along a path, mitred at its corners. out: the way it faces (level), or what is right of the path. kind: a name of MOULDINGS or your own outline.
    Two triangles a fillet a length: 18 for a cove."""
    P = np.asarray(path, float); O = np.array(MOULDINGS[kind] if isinstance(kind, str) else kind, float)*size; n = len(P); D = np.diff(np.vstack([P, P[:1]]) if closed else P, axis=0); T = np.array([unit(d) for d in D]); side = lambda t: unit(np.cross(t, Z)) if out is None else unit(np.asarray(out, float)-t*(np.asarray(out, float) @ t)); R = []
    for i in range(n+(1 if closed else 0)):
        i0, i1 = ((i-1) % len(T), i % len(T)) if closed else (max(0, i-1), min(i, len(T)-1)); o0, o1 = side(T[i0]), side(T[i1]); o = unit(o0+o1); o = o/max(o @ o1, .3); u = unit(np.cross(o1, T[i1])); u = u if u[2] >= -1e-6 else -u; R.append([P[i % n]+o*x+u*y for x, y in O])
    R = np.array(R); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R[:, 0], axis=0), axis=1))]/stock.metres; run = np.r_[0, np.cumsum(np.hypot(*np.diff(O, axis=0).T))]; row = row if row in stock.rows else 'beam0'; lay = min(1., run[-1]/stock.tall(row)); hug = np.array([O[min(j+1, len(O)-1)][0]+O[max(j-1, 0)][0]-2*O[j][0] for j in range(len(O))])/size
    c = np.clip(1-1.1*hug, .5, 1.18)[None, :, None]*_rgb(col); mid = R[0].mean(0); ref = R[0, len(O)//2]-mid
    turned_ = -1 if _area(O) > 0 else 1
    for j in range(len(O)-1):          # each fillet keeps its own face: a moulding is known by its edges
        for i in range(len(R)-1):
            q = [R[i, j], R[i+1, j], R[i+1, j+1], R[i, j+1]]; nn = np.cross(q[1]-q[0], q[3]-q[0]); e = (O[j+1]-O[j])*turned_; o_ = side(T[i % len(T)]); w = o_*-e[1]+_up(o_, T[i % len(T)])*e[0]; q_, k = (q, [0, 1, 2, 3]) if nn @ w > 0 else (q[::-1], [3, 2, 1, 0]); v = [float(stock.v(row, .03+.94*lay*run[z]/max(run[-1], 1e-9))) for z in (j, j, j+1, j+1)]; uv = [(s[i], v[0]), (s[i+1], v[1]), (s[i+1], v[2]), (s[i], v[3])]
            if np.linalg.norm(nn) > 1e-9: m.quad(stock.mat, *q_, [uv[z] for z in k], np.array([c[0, j], c[0, j], c[0, j+1], c[0, j+1]])[k])
    if ends and not closed:
        for i, t in ((0, -T[0]), (-1, T[-1])): q = R[i]; A = np.cross(q[1:-1]-q[0], q[2:]-q[0]).sum(0); q = q if A @ t > 0 else q[::-1]; m.poly(stock.mat, q, [(.2+(p-P[i]) @ unit(np.cross(t, Z)+1e-9)/stock.metres, float(stock.v(row, .5))) for p in q], .8*float(np.mean(col)))


def bracket(m, at, out, stock, reach=.5, drop=.55, thick=.07, kind='scroll', row='board0', col=.95, arris=.007):
    """A bracket sawn from one plank: `at` is the corner where the wall meets what it bears, out the level way it reaches. kind: a name of BRACKETS or an edge of your own. 90 to 120 triangles."""
    at, o = np.asarray(at, float), unit(np.asarray(out, float)*[1, 1, 0]); s = np.cross(o, Z); E = np.array(BRACKETS[kind] if isinstance(kind, str) else kind, float); O = np.array([(0, 0), *E, (1., 1.), (0, 1.)])*[reach, drop]-[0, drop]; n = len(O); e = np.roll(O, -1, 0)-O; L = np.hypot(*e.T); N = np.stack([e[:, 1], -e[:, 0]], 1)/L[:, None]*(1 if _area(O) > 0 else -1); M = unit_(N+np.roll(N, 1, 0)); M = M/np.maximum(np.einsum('ij,ij->i', M, N), .5)[:, None]
    I = O-M*arris*1.3; put = lambda p, d: at+o*p[0]+Z*p[1]+s*d; c = _rgb(col); v = lambda p: (p[1]/stock.metres+.3, float(stock.v(row, min(.97, .03+max(0, p[0])/max(stock.tall(row), reach)*.94))))
    for sg in (-1, 1): q = [put(p, sg*thick/2) for p in I]; w = [v(p) for p in I]; k = 1 if _area(I)*(np.cross(o, Z) @ s)*sg > 0 else -1; m.poly(stock.mat, q[::k], w[::k], c)
    run = np.r_[0, np.cumsum(L)]/stock.metres; e0, e1 = (float(stock.v('edge' if 'edge' in stock.rows else row, t)) for t in (.15, .15+min(.8, thick/stock.tall('edge' if 'edge' in stock.rows else row))))
    for i in range(n-2):          # the top lies under what it bears and the back on the wall
        j = i+1; w = o*N[i][0]+Z*N[i][1]; craft._quad(m, stock.mat, [put(O[i], -thick/2+arris), put(O[j], -thick/2+arris), put(O[j], thick/2-arris), put(O[i], thick/2-arris)], [(run[i], e0), (run[j], e0), (run[j], e1), (run[i], e1)], c*(.70+.30*max(0, N[i] @ [.8, -.2]+.5)), [w]*4)
        for sg in (-1, 1): craft._quad(m, stock.mat, [put(I[i], sg*thick/2), put(I[j], sg*thick/2), put(O[j], sg*(thick/2-arris)), put(O[i], sg*(thick/2-arris))], [(run[i], e0), (run[j], e0), (run[j], e0+.004), (run[i], e0+.004)], c*1.12, [s*sg, s*sg, w, w])


def _up(o, t): u = unit(np.cross(o, t)); return u if u[2] >= -1e-6 else -u
def unit_(v): return v/np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
def _area(P): return .5*float(np.sum(P[:, 0]*np.roll(P[:, 1], -1)-np.roll(P[:, 0], -1)*P[:, 1]))


def peg(m, at, out, r=.013, stock=None, col=.7, proud=.010):
    """The head of an oak peg, cut by hand, standing a little out of what it holds. 15 triangles."""
    craft.turned(m, np.asarray(at, float)-unit(out)*.004, out, [(0, r), (proud*.7, r*.94), (proud+.004, r*.55)], stock, 'end' if 'end' in stock.rows else 'beam0', 5, col)


def tenon(m, at, out, w, h, stock, long=.09, up=Z, col=.95, seed=0, pegs=2):
    """The end of a beam come through its post, w by h, with its two wedges and the pegs that cross it. `at` is on the post's face. About 110 triangles."""
    at, o = np.asarray(at, float), unit(out); f, r, q = craft.frame(at, at+o, up); beam(m, at-o*.03, at+o*long, w, h, stock, 'beam0', up=up, col=col, seed=seed, hewn=.8, ends=(False, True))
    for sg in (-1, 1): craft.member(m, at+o*(long+.008)+r*sg*w*.24-q*h*.46, at+o*(long+.008)+r*sg*w*.24+q*h*.46, .012, .03, stock, 'edge' if 'edge' in stock.rows else 'beam0', up=o, col=.62, seed=seed+2)
    for j in range(pegs): peg(m, at+r*w*(.5+.30)*(-1 if j % 2 else 1)*(1 if pegs > 1 else 0)+q*(h*.1 if j % 2 else -h*.1), o, .013, stock)


def balustrade(m, a, b, stock, kind='vase', high=.95, every=.17, r=.042, newel=.11, top='knob', rail=.11, col=1., seed=0, ends=(True, True), sill=True):
    """A rail from a to b (floor points, level or up a stair): newels with a turned top, a moulded hand rail, a sill, and balusters that stand upright. kind: a name of BALUSTERS, 'cut' for
    boards sawn to an outline, 'sticks' for split poles. 260 to 520 triangles a metre; keep the turned ones for where people stand beside them."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit((b-a)*[1, 1, 0]); L = float(np.hypot(*(b-a)[:2])); g = np.random.default_rng(seed+61); z0, z1 = (.11 if sill else 0.), high-rail*.62; out = np.cross(d, Z)
    for on, p in zip(ends, (a, b)):
        if on: beam(m, p, p+Z*(high+.10), newel, newel, stock, f'beam{int(g.integers(2))}', up=d, col=col, seed=seed+3, hewn=.7, ends=(False, True)); [moulding(m, [p+Z*t+(x*d+y*out)*newel/2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], stock, 'bead', .05, col=col, closed=True) for t in (high+.02,)]; finial(m, p+Z*(high+.085), Z, stock, top, newel*.62, newel*1.7, col=col)
    moulding(m, [a+Z*z1, b+Z*z1], stock, 'rail', rail, row='beam1', col=col, ends=not all(ends))
    if sill: beam(m, a+Z*.085, b+Z*.085, .075, .060, stock, 'beam1', col=col*.9 if np.ndim(col) == 0 else np.asarray(col)*.9, seed=seed+9, hewn=.6, ends=(False, False))
    n = max(1, round(L/every))
    for i in range(n):
        t = (i+.5)/n; p = a+(b-a)*t; c = _rgb(col)*g.uniform(.86, 1.06); low, top_ = p+Z*z0, p+Z*(z1+.01)
        if kind == 'sticks': from .hand import limb; limb(m, [low, (low+top_)/2+d*g.normal(0, .008)+out*g.normal(0, .006), top_], r*.55*np.array([1.05, .95, .9]), stock, 'beam0', 5, c, tip=False); continue
        if kind == 'cut':
            E = np.array([(.62, 0), (.62, .10), (.95, .16), (1., .26), (.78, .36), (.46, .46), (.46, .54), (.78, .64), (1., .74), (.95, .84), (.62, .90), (.62, 1.)]); w = every*.40; h = z1-z0; O = np.array([*E*[w, h], *(E*[-w, h])[::-1]]); th = .022; P = [[low+d*x+Z*y+out*s*th/2 for x, y in O] for s in (-1, 1)]; uv = [(.3*i+y/stock.metres, float(stock.v(f'board{i % 4}', .5+x/stock.tall('board0')))) for x, y in O]
            for s, q in zip((-1, 1), P): A = _area(O)*s; k = 1 if np.cross(d, Z) @ out*A > 0 else -1; m.poly(stock.mat, q[::k], uv[::k], c)
            for j in range(len(O)):
                e = (j+1) % len(O); w2 = (O[e]-O[j]) @ np.array([[0, -1], [1, 0]])
                if abs(O[e][1]-O[j][1]) > 1e-4: craft._quad(m, stock.mat, [P[0][j], P[0][e], P[1][e], P[1][j]], [(uv[j][0], float(stock.v('edge', .2))), (uv[e][0], float(stock.v('edge', .2))), (uv[e][0], float(stock.v('edge', .4))), (uv[j][0], float(stock.v('edge', .4)))], c*.8, [d*(1 if O[j][0]+O[e][0] > 0 else -1)]*4)
            continue
        turn(m, low, Z, BALUSTERS[kind] if isinstance(kind, str) else kind, stock, f'beam{i % 2}', r, z1-z0+.01, 7, c, seed=seed+i, cap=False)

"""Soft and small things with body: woven cloth with folds, a hem and stripes, rolled bedding, lashings that go round and across, lumps, embers, feathers, leaves, fish and skulls.

    weave.cloth(m, P, col, bands=weave.stripes('rose', n))       # over a grid of points P[i, j]; the stripes run along j and change along i
    weave.roll(m, (0, 0, 0), .5, .09)                            # bedding rolled up, its spiral at both ends
    weave.lash(m, at, axis, r, 4)                                # rope wound round and then across a joint
`hang.py` and `gear.py` are written with it. The weave is the reed sheet's own (`cane` a plain cloth, `mat` a figured one), laid finer by `fine`: the dyed sheet has no thread in it when seen from near."""
import contextlib

from stock import *  # noqa: F403
from stock import BEAST, CLAY, REED, WOOD, Mesh, V, Z, beasts, chance, craft, math, np, unit
from lite import cover

run = cover.run
NEAR = [True]          # False while a scene out of doors is built: things there are seen from a few metres and share one view's triangles


@contextlib.contextmanager
def seen(near):
    """Build what is inside for an eye at arm's length (near), or for one a few metres off."""
    was, NEAR[0] = NEAR[0], near
    try:
        yield
    finally:
        NEAR[0] = was

EMBER = craft.Stock("SrGlass", dict(all=(.20, .235)), 1., "glass")          # a spot of the glass with no slat in it
POTTERY = craft.Stock(CLAY, dict(all=(.05, .30)), 4., "stone")

# (metres, tint) of the stripes of each cloth, over and over: the names are those of the dyed sheet
DYE = dict(rose=((.075, (.98, .43, .30)), (.018, (1., .86, .52)), (.045, (.92, .30, .24)), (.030, (1., .66, .30)), (.018, (.50, .20, .18)), (.030, (1., .66, .30))),
           indigo=((.090, (.36, .52, .68)), (.018, (.95, .92, .82)), (.030, (.26, .36, .52)), (.018, (.95, .92, .82))),
           sail=((.300, (1., .94, .82)), (.022, (.52, .40, .32)), (.030, (1., .94, .82)), (.022, (.52, .40, .32))),
           blood=((.110, (.62, .22, .17)), (.022, (.92, .70, .42)), (.040, (.34, .20, .17)), (.022, (.92, .70, .42))),
           sack=((9., (.80, .68, .54)),))
PLAIN = dict(rose=(.98, .50, .38), indigo=(.40, .56, .70), sail=(1., .95, .84), blood=(.66, .26, .20), sack=(.80, .68, .54))


def stripes(name, s):
    """A colour for each cell between the lengths s along a cloth."""
    S = DYE[name]
    e = np.cumsum([w for w, _ in S])
    return [S[int(np.searchsorted(e, ((a+b)/2) % e[-1]))][1] for a, b in zip(s, s[1:])]


def cloth(m, P, col=1., row="cane", fine=1.8, thick=.012, bands=None, stock=None, **k):
    """`cover.woven` in this kit's reed sheet; a hide (stock BEAST) is `beasts.skin` on both its faces with a bound edge."""
    if stock is BEAST or getattr(stock, "mat", "") == "SrPelt":
        P, c = np.asarray(P, float), np.asarray(col, float)*(1. if k.get("tone") is None else np.asarray(k["tone"], float))
        o = np.asarray(k.get("out", (0, 0, 1)), float)
        beasts.skin(m, P+o*thick/2, stock, row, out=o, tone=c)
        if k.get("under", .62) is not None:
            beasts.skin(m, P-o*thick/2, stock, row, out=-o, tone=np.asarray(c)*k.get("under", .62))
        hem = k.get("hem", True)
        for q in "lrtb" if hem is True else hem or "":
            craft.rope(m, list(dict(l=P[:, 0], r=P[:, -1], t=P[0], b=P[-1])[q]), thick*.62, REED, "braid", sides=4, tail=False, col=np.clip(np.asarray(col, float)*.9, 0, 1))
        return
    return cover.woven(m, P, stock or REED, row, col, fine, thick, bands, **k)


def tube(m, P, stock, row, out, tone=1., up=1.):
    """`beasts.skin` over a grid whose last column is its first again (a body, a bag, a skull): its light runs on over the join, where the skin alone would show a seam."""
    P = np.asarray(P, float)
    wrap = lambda A: np.concatenate([A[:, -2:-1], A, A[:, 1:2]], 1)
    k = P.shape[1]+2
    tone = wrap(np.broadcast_to(np.asarray(tone, float), P.shape)) if np.ndim(tone) else tone
    beasts.skin(m, wrap(P), stock, row, skip=lambda i, j: j in (0, k-2), out=out, tone=tone, up=up)


def disc(m, edge, stock, row, tone=1., n=9, up=1., out=(0, 0, 1)):
    """A round face with its grain straight across it, not drawn to a point: edge(a, q) is the place at the angle a, q of the way from the middle to the rim; tone: a colour, or a function of the same two."""
    G, C = [], []
    for x in np.linspace(-1, 1, n):
        for y in np.linspace(-1, 1, n):
            u, v = x*math.sqrt(1-y*y/2), y*math.sqrt(1-x*x/2)
            a, q = math.atan2(v, u), math.hypot(u, v)
            G.append(edge(a, q))
            C.append(np.asarray(tone(a, q) if callable(tone) else tone, float)*np.ones(3))
    beasts.skin(m, np.array(G).reshape(n, n, 3), stock, row, out=out, tone=np.array(C).reshape(n, n, 3), up=up)


def creases(R, w, d, n=7, high=.024, wide=.040):
    """What lies on a bed is never flat: a height over (x, y) made of n crossing folds."""
    F = [(R.uniform(-w/2, w/2), R.uniform(-d/2, d/2), R.uniform(0, 3.14), R.uniform(.12, .32), R.uniform(.5, 1.)*high, R.uniform(.8, 1.5)*wide, R.uniform(0, 6.3)) for _ in range(n)]

    def at(x, y):
        z = 0.
        for cx, cy, a, L, h, b, p in F:
            e, q = (x-cx)*math.cos(a)+(y-cy)*math.sin(a), -(x-cx)*math.sin(a)+(y-cy)*math.cos(a)
            z += h*math.exp(-((q+.05*math.sin(5*e+p))/b)**2-(e/L)**2)
        return z
    return at


def bolster(m, at, w=.55, r=.11, axis=(0, 1, 0), col=(.20, .18, .16), end=(.52, .42, .30), turns=3.2, seed=0, stock=None, row="wool", flat=.84):
    """A thick blanket rolled for a pillow: soft, a little pressed by its own weight, its two ends pale and wound, each turn a groove that runs in to the middle. It rests on `at` less r*flat.
    About 1,000 triangles near by."""
    from stock import YARN
    stock = stock or YARN
    R = chance(("bolster", seed))
    f, x, y = craft.frame(np.zeros(3), np.asarray(axis, float))
    if abs(x[2]) > abs(y[2]):
        x, y = y, x
    y = y*(1 if y[2] >= 0 else -1)
    at, f = np.asarray(at, float), unit(axis)
    n, k = (28, 7) if NEAR[0] else (12, 3)
    A = np.linspace(0, 2*math.pi, n+1)
    p = [R.uniform(0, 6.3) for _ in range(4)]
    shape = lambda s, a: 1+.030*math.sin(2*a+5*s+p[0])+.018*math.sin(3*a-9*s+p[1])-.05*(abs(2*s)**6)
    spot = lambda s, a, q: at+f*(s*w+.012*math.sin(a+p[2])*abs(2*s)**4)+x*math.cos(a)*q*1.05+y*math.sin(a)*q*(flat if math.sin(a) > 0 else flat*.96)
    S = np.linspace(-.5, .5, 6 if NEAR[0] else 3)
    P = np.array([[spot(s, a, r*shape(s, a)) for a in A] for s in S])
    lap = np.array([[1-.55*math.exp(-((math.atan2(math.sin(a-2.3), math.cos(a-2.3)))/.10)**2) for a in A] for s in S])          # where its outer edge lies
    tube(m, P, stock, row, lambda q: q-at-f*((q-at) @ f), np.clip(lap[..., None]*np.asarray(col, float), 0, 1))
    T = np.linspace(0, 1, k+1)
    for e in (-1, 1):
        wind = lambda t, a: (t*turns-a/(2*math.pi)) % 1
        groove = lambda t, a: math.exp(-(min(wind(t, a), 1-wind(t, a))/.20)**2)*(t > .04)
        F = np.array([[spot(e*.5, a, r*shape(e*.5, a)*t)+f*e*(.016*(1-t*t)*(t < 1)-.007*groove(t, a)*(t < 1)) for a in A] for t in T])
        c = np.array([[(1-.62*groove(t, a))*(.95-.25*(t > .97))+.05*math.sin(5*a+9*t) for a in A] for t in T])
        uv = np.array([[(.4+.5*r*t*math.cos(a)/stock.metres*2, float(stock.v(row, .5+.30*t*math.sin(a)))) for a in A] for t in T])
        m.grid(stock.mat, F, uv, np.clip(c[..., None]*np.asarray(end, float), 0, 1), True, flip=bool(np.cross(F[2, 1]-F[2, 0], F[3, 0]-F[2, 0]) @ f*e < 0))


def roll(m, at, w=.5, r=.09, col=1., name="sack", axis=(0, 1, 0), turns=2.4, ties=2, seed=0, stock=None, row="cane", fine=1.8):
    """Bedding rolled up, w long along `axis` about its middle `at`, its spiral to be seen at both ends."""
    R = chance(("roll", seed))
    f, x, y = craft.frame(np.zeros(3), np.asarray(axis, float))
    stock = stock or REED
    at, f = np.asarray(at, float), unit(axis)
    tint = np.asarray(col, float)*np.array(PLAIN.get(name, (1., 1., 1.)))
    p = R.uniform(0, 6.3)
    k, fine_ = ((26, 20) if r > .055 else (23, 18)) if NEAR[0] else (11, 6)          # what is looked at close is round
    A = np.linspace(0, 2*math.pi, k)
    a0 = -.9
    S = np.array([-.5, -.33, -.27, -.21, .21, .27, .33, .5]) if NEAR[0] else np.linspace(-.5, .5, 5)          # a line of it at each tie, and one on either side: it is drawn in there
    t = r/turns*.92
    lump = lambda s, a: 1+.012*math.sin(3*a+p)+.03*math.sin(9*s+2*a+p)-.13*sum(math.exp(-((s-q)/.045)**2) for q in ((-.27, .27) if ties else ()))
    ring = lambda s, a, q: at+f*(s*w+.012*math.sin(4*a+p)*(abs(s) > .45))+(x*math.cos(a+a0)+y*math.sin(a+a0)*.90)*q
    G = np.array([[ring(s, a, (r-t*(1-a/(2*math.pi)))*lump(s, a)) for a in A] for s in S])
    if stock is REED:
        cloth(m, G.transpose(1, 0, 2), tint, row, fine, 0., hem=False, under=None, out=G[len(S)//2, k//2]-at, stock=stock)
    else:          # a skin that closes on itself faces away from its own middle at every point
        tube(m, G, stock, row, lambda p: p-at-f*((p-at) @ f), tint*np.ones(3))
    B = np.linspace(-2*math.pi*(turns-1), 2*math.pi, int(fine_*turns)+1)
    rad = lambda a: max(.006, r-t*(1-a/(2*math.pi)))
    v = float(stock.v(row, .5))
    for e in (-1, 1):
        s = e*.5
        O = np.array([ring(s, a, rad(a)*lump(s, a if a > 0 else 0)) for a in B])
        tele = np.array([(.030*(1-rad(a)/r)+.006*math.sin(2.3*a+p))*r/.1*(a < 0) for a in B])[:, None]*f*e*(stock is not REED)          # each turn stands out past the one round it
        I = np.array([ring(s, a, max(.003, rad(a)-t*.72)*lump(s, a if a > 0 else 0)) for a in B])-f*e*.010+tele
        O = O+tele
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]*fine/stock.metres
        G2 = np.array([I, (I+O)/2+f*e*.006, O])
        uv = np.stack(np.broadcast_arrays(L[None], np.array([v-.012, v, v+.012])[:, None]), -1)
        c = np.array([.50, 1., .95])[:, None, None]*tint*np.ones((3, len(B), 3))
        m.grid(stock.mat, G2, uv, np.clip(c, 0, 1), True, flip=bool(np.cross(G2[0, 1]-G2[0, 0], G2[1, 0]-G2[0, 0]) @ f*e < 0))
        D = [ring(s, a, r*.94)-f*e*.022 for a in A[:-1]]
        m.poly(stock.mat, D if np.cross(D[1]-D[0], D[2]-D[1]) @ f*e > 0 else D[::-1], [(.1, v)]*len(D), tint*.16)
    for q in ((-.27, .27) if ties else ()):
        for d in (0,):          # drawn down into it: it lies on the skin at every point round
            cord = .0082 if r > .055 else .0048
            craft.rope(m, [ring(q, a, (r-t*(1-a/(2*math.pi)))*lump(q, a)+cord*.55)+f*d for a in A], cord, REED, sides=3, tail=False, col=.62)
        craft.rope(m, [ring(q, 2.2, r*lump(q, 2.2)+.004), ring(q, 2.35, r*1.10)+f*.02, ring(q, 2.0, r*1.02)+f*.05], .0055 if r > .055 else .004, REED, sides=3, tail=False, col=.62)


def lash(m, at, axis, r, n=4, rope=.011, across=2, turn=0., col=1., per=8, sides=4):
    """Rope wound n times round a joint, then slantwise across it both ways, its end tucked."""
    if not NEAR[0]:
        n, per, sides, across = min(n, 3), 5, 3, 0
    at = np.asarray(at, float)
    f, x, y = craft.frame(at, at+np.asarray(axis, float))
    f = unit(axis)
    c = lambda a, z, q: at+f*z+(x*math.cos(a+turn)+y*math.sin(a+turn))*q
    h = rope*1.95
    craft.rope(m, [c(2*math.pi*i/per, (i/per-n/2)*h, r+rope*.7) for i in range(n*per+1)], rope, REED, sides=sides, tail=False, col=col)
    for s in (-1, 1) if across else ():
        craft.rope(m, [c(2*math.pi*i/per, s*(n*h*.62)*math.cos(2*math.pi*i/per)+(i/per-across/2)*rope*1.2, r+rope*(2.1 if s > 0 else 1.8)) for i in range(int(across*per/2)*2+1)], rope*.92, REED, sides=sides, tail=False, col=np.asarray(col)*.92)


def lump(m, p, r, stock=None, row="all", col=1., seed=0, sides=11, rings=7, flat=.8, rough=.13, cut=0):
    """A river stone, a coal, a nut: rounded, no two alike. r: a radius, or one for each way. cut: how many flats have been knocked off it, for a stone that was never in a river long."""
    stock = stock or POTTERY
    if not NEAR[0]:
        sides, rings = min(sides, 7), min(rings, 5)
    R = chance(("lump", seed, sides))
    r = np.broadcast_to(np.asarray(r, float), 3)*(1, 1, flat)
    q = [R.uniform(0, 6.3) for _ in range(5)]
    A, B = np.linspace(0, 2*math.pi, sides+1), np.linspace(0, math.pi, rings)
    F = [(unit(V(R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .8))), R.uniform(.66, .90)) for _ in range(cut)]

    def f(a, b):
        k = 1+rough*(math.sin(2*a+q[0])*math.sin(b)+.7*math.cos(3*b+q[1])*math.sin(a+q[2])*math.sin(b)+.4*math.sin(3*a+q[3])*math.sin(b)**2)
        d = V(math.sin(b)*math.cos(a), math.sin(b)*math.sin(a), -math.cos(b))
        return min([k]+[h/(d @ n) for n, h in F if d @ n > h*.8])
    a0 = R.uniform(0, 6.3)
    G = np.array([[np.asarray(p, float)+V(math.sin(b)*math.cos(a+a0), math.sin(b)*math.sin(a+a0), -math.cos(b))*r*f(a, b) for a in A] for b in B])
    k = max(r)*2.4/stock.metres
    u0 = R.random()
    uv = np.array([[(u0+k*a/2, float(stock.v(row, .1+.8*abs((a/math.pi+.2) % 2-1)*min(1., r[0]*3/stock.tall(row))))) for a in A] for b in B])
    uv[..., 0] += k*(B/math.pi)[:, None]
    c = (.62+.38*np.clip((1-np.cos(B))/1.3, 0, 1))[:, None, None]*np.asarray(col, float)*np.ones((rings, sides+1, 3))
    m.grid(stock.mat, G, uv, np.clip(c, 0, 1), True)


def rock(m, p, r, stock, row="all", col=1., seed=0, cut=6, n=5, rough=.10):
    """A field stone: six faces of a cube blown up to a ball and knocked flat here and there, so that its grain lies on it as it does on a wall and nowhere runs to a point. r: a radius, or one for each way."""
    R = chance(("rock", seed))
    n = n if NEAR[0] else 3
    r = np.broadcast_to(np.asarray(r, float), 3)
    F = [(unit(V(R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .8))), R.uniform(.70, .92)) for _ in range(cut)]
    q = [R.uniform(0, 6.3) for _ in range(4)]
    turn = R.uniform(0, 6.3)
    T = np.linspace(-1, 1, n)
    col = np.asarray(col, float)*np.ones(3)

    def at(d):
        d = unit(d)
        k = 1+rough*(math.sin(2.3*d[0]*2+q[0])*math.cos(2.1*d[1]*2+q[1])+.6*math.sin(3.7*d[2]+q[2]))
        k = min([k]+[h/(d @ f) for f, h in F if d @ f > h*.8])
        w = d*k*r
        return np.asarray(p, float)+V(w[0]*math.cos(turn)-w[1]*math.sin(turn), w[0]*math.sin(turn)+w[1]*math.cos(turn), w[2])
    e = .02
    for ax in range(3):
        for s in (-1, 1):
            u, v = np.eye(3)[(ax+1) % 3], np.eye(3)[(ax+2) % 3]
            o = np.eye(3)[ax]*s
            if s < 0:
                u, v = v, u
            D = [[o+u*math.tan(a*math.pi/4)+v*math.tan(b*math.pi/4) for b in T] for a in T]
            G = np.array([[at(d) for d in row_] for row_ in D])
            N_ = np.array([[unit(np.cross(at(d+u*e)-at(d-u*e), at(d+v*e)-at(d-v*e))) for d in row_] for row_ in D])
            t = min(1., 1.6*max(r)/stock.tall(row))
            uv = np.array([[(R0+a*max(r)*.8/stock.metres, float(stock.v(row, .5+.45*t*b))) for b in T] for R0 in ((.28+.55*R.random() if stock.mat == "SrWhite" else R.random()),) for a in T])
            c = np.clip(.72+.28*(G[..., 2]-p[2])/r[2], .4, 1)[..., None]*col
            for i in range(n-1):
                for j in range(n-1):
                    I = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
                    for tri in ((0, 1, 2), (0, 2, 3)):
                        K = [I[x] for x in tri]
                        m.tris(stock.mat, [G[x] for x in K], [uv[x] for x in K], np.array([c[x] for x in K]), np.array([N_[x] for x in K]))


HEAT = (.1955, .2030)          # up the glass sheet from a dark slat to the lit lead over it: a coal's heat is where on this it lies, 0 to 1


def coal(m, p, r, hot=.6, seed=0, ash=.3):
    """A piece of broken charcoal: flat breaks, sharp edges, fire in its foot that dies out up its sides, ash on some of its tops. hot: how far up it glows."""
    from stock import DARK
    R = chance(("coal", seed))
    n = R.choice((4, 5, 5, 6)) if NEAR[0] else 4
    a0, w = R.uniform(0, 6.3), R.uniform(.62, 1.)
    tilt = V(R.uniform(-.35, .35), R.uniform(-.35, .35), 1.)
    A = [a0+(i+R.uniform(-.28, .28))*2*math.pi/n for i in range(n)]
    ring = lambda q, z, j: [np.asarray(p, float)+V(r*q*math.cos(a)*R.uniform(1-j, 1+j), r*w*q*math.sin(a)*R.uniform(1-j, 1+j), 0)+Z*(z*r+r*(tilt[0]*math.cos(a)+tilt[1]*math.sin(a))*(z > 0)) for a in A]
    lo, mid, hi = ring(.92, -.7, .05), ring(1.04, -.62+.9*hot, .12), ring(.72, .55, .16)
    tone = np.array([.105, .09, .085])*R.uniform(.6, 1.5)
    grey = np.array([.42, .40, .38])*R.uniform(.6, 1.) if R.random() < ash else tone*1.25
    u = R.random()
    for i in range(n):
        k = (i+1) % n
        m.quad("SrGlass", lo[i], lo[k], mid[k], mid[i], [(u, HEAT[1]), (u+.03, HEAT[1]), (u+.03, HEAT[0]), (u, HEAT[0]+R.uniform(0, .004))], np.array([.20, .035, .012]))
        m.quad(DARK.mat, mid[i], mid[k], hi[k], hi[i], None, tone*R.uniform(.7, 1.25))
    m.poly(DARK.mat, hi, None, grey)


def embers(m, w, d, z, seed=0, logs=0, stock=None, lit=True, at=(0., 0.), low=False):
    """A bed of live coals under ash, w by d across, its foot at z, with `logs` burnt through laid into it: lite/hearth.py, drawn out to the tray it lies in."""
    from stock import ASHES, COAL
    from lite import hearth
    f, k = Mesh(), min(w, d)
    stk = ASHES if low else COAL
    hearth.fire(f, (0, 0, 0), k/2/1.14, stk, stock or WOOD, logs=logs if NEAR[0] else min(logs, 3), seed=seed, lit=lit)
    if low:          # a fire that has sunk, in a dark hut: its own light falls on it from a hand away, and ash as pale as ash reads as snow
        lo, hi = sorted(float(stk.v("coals", q)) for q in (0, 1))
        for rows in f.parts.values():
            rows[:] = [(P, uv, np.asarray(c, float)*np.where((np.asarray(uv)[..., 1:] >= lo) & (np.asarray(uv)[..., 1:] <= hi), np.array([.40, .165, .065]), .22), N) for P, uv, c, N in rows]
    m.add(f, (*at, z), 0., (w/k, d/k, 1.), **(dict(tint=.34) if low else {}))


def billet(m, a, b, r, seed=0, col=(1., .84, .62), stock=None):
    """A stick of split firewood from a to b: two raw faces and a round of bark, the rings at its ends. r: how thick."""
    stock = stock or WOOD
    R = chance(("billet", seed))
    a, b = np.asarray(a, float), np.asarray(b, float)
    f, x, y = craft.frame(a, b)
    t0, op = R.uniform(0, 6.3), R.uniform(1.5, 2.5)
    B = np.linspace(-op/2, op/2, 5)
    sec = [V(-.42*r, R.uniform(-.1, .1)*r, 0)]+[V(r*math.cos(t)*.95-.1*r, r*math.sin(t), 0) for t in B]
    S = [0., .33, .67, 1.]
    wob = [1.]+[R.uniform(.9, 1.06) for _ in S[2:]]+[R.uniform(.82, 1.)]
    at = lambda s, k, q: a+(b-a)*s+(x*math.cos(t0)+y*math.sin(t0))*q[0]*k+(y*math.cos(t0)-x*math.sin(t0))*q[1]*k
    L = np.linalg.norm(b-a)
    u0 = R.random()
    P = np.array([[at(s, k, q) for q in sec] for s, k in zip(S, wob)])
    cen = (a+b)/2
    col = np.asarray(col, float)
    for idx, c, lo, hi in ((range(1, 6), col*.42, .05, .45), ((5, 0), col, .5, .8), ((0, 1), col*.95, .55, .9)):
        G = P[:, list(idx)]
        v = stock.v("beam0", np.linspace(lo, hi, G.shape[1]))
        o = G.mean((0, 1))-cen
        o -= unit(b-a)*(o @ unit(b-a))
        m.grid(stock.mat, G, np.stack(np.broadcast_arrays((u0+np.array(S)*L/stock.metres)[:, None], np.asarray(v)[None]), -1), np.clip(c*R.uniform(.85, 1.1), 0, 1), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ o < 0))
    for s, w_ in ((0, -1), (-1, 1)):
        q = list(P[s])
        if np.cross(q[2]-q[1], q[0]-q[1]) @ (b-a)*w_ < 0:
            q = q[::-1]
        e = unit(b-a)
        m.poly(stock.mat, q, [(.3+((k-P[s][0]) @ x)/stock.metres, float(stock.v("end", .3))+((k-P[s][0]) @ y)/stock.metres) for k in q], np.clip(col*1.05, 0, 1))


def knot(m, p, r, stock=None, seed=0, col=1.):
    """A knot in a cord, a stopper or a wall knot: three turns that go over each other."""
    R = chance(("knot", seed))
    a0 = R.uniform(0, 6.3)
    P = [np.asarray(p, float)+V(math.cos(t+a0)*(1+.35*math.cos(1.5*t)), math.sin(t+a0)*(1+.35*math.cos(1.5*t)), .75*math.sin(1.5*t))*r*.72 for t in np.linspace(0, 4*math.pi, 13)]
    craft.rope(m, P, r*.50, stock or REED, sides=4, tail=False, col=col)


def feather(m, p, way, L, wide, col=(.3, .3, .34), row="black", bend=.2, turn=0., seed=0, bars=0, seg=8):
    """A flight feather from its quill at p: a curved shaft, two vanes that fall away from it, their barbs swept to the tip and parted here and there."""
    seg = seg if NEAR[0] else seg//2
    R = chance(("feather", seed))
    d = unit(way)
    f, x, y = craft.frame(np.zeros(3), d)
    s0, n0 = x*math.cos(turn)+y*math.sin(turn), y*math.cos(turn)-x*math.sin(turn)
    c = lambda t: np.asarray(p, float)+d*L*t+n0*L*bend*t*t+s0*L*.06*math.sin(3*t+seed)
    T = np.linspace(.14, 1., seg+1)
    prof = np.interp(T, [.14, .22, .45, .75, .92, 1.], [.25, .8, 1., .86, .45, .05])
    col = np.asarray(col, float)
    for sd in (-1, 1):
        E, S, C = [], [], []
        for i, t in enumerate(T):
            q = wide*(.42 if sd < 0 else .58)*prof[i]*(1-(R.random() < .3)*R.uniform(.15, .45)*(0 < i < seg))
            S.append(c(t))
            E.append(c(min(1.04, t+.09+R.uniform(-.015, .02)))+s0*sd*q-n0*q*.30)
            C.append(col*(1-.45*(bars and i % 2))*(1-.3*(t > .85)))
        V_ = np.array([S, E])          # across the vane first, so the grain of the row runs as its barbs do
        K = np.array([[q*.7 for q in C], C])
        for side in (1, -1):
            beasts.skin(m, V_+n0*side*.0015, BEAST, row, out=n0*side, tone=K*(1 if side > 0 else .8))
    craft.rope(m, [c(t) for t in (0, .3, .62, .97)], max(.0018, wide*.045), BEAST, "bone", sides=3, tail=False, col=.8 if col.mean() > .4 else .55)


def sprig(m, p, L, col, seed=0, stems=6, pairs=7, leaf=.040, spread=.42):
    """A bunch of a herb hung head down from p: stalks that part from their tie, with pairs of cupped leaves, larger to the head."""
    R = chance(("sprig", seed))
    col = np.asarray(col, float)
    for k in range(stems):
        a, q = k*2.4+R.uniform(-.4, .4), spread*R.uniform(.25, 1.)
        l = L*R.uniform(.78, 1.08)
        o = V(math.cos(a), math.sin(a), 0)
        c = lambda t: np.asarray(p, float)+o*(.008+l*q*t*t*.75)-Z*l*t
        craft.rope(m, [c(t) for t in (0, .35, .7, 1.)], .0032, REED, "bark", sides=3, tail=False, col=np.clip(col*.75, 0, 1))
        tone = R.uniform(.7, 1.1)
        for i in range(pairs):
            t = .30+.70*(i+.5)/pairs
            for s in (-1, 1):
                b = a+i*1.9+s*1.57+R.uniform(-.4, .4)
                e = unit(V(math.cos(b), math.sin(b), R.uniform(-1.3, -.3)))
                w = unit(np.cross(e, V(0, 0, 1)))
                n = np.cross(w, e)
                g = leaf*(.65+.6*t)*R.uniform(.75, 1.2)
                r0 = c(t)
                P = [r0, r0+e*g*.5+w*g*.26+n*g*.10, r0+e*g*1.05-n*g*.12, r0+e*g*.5-w*g*.26+n*g*.10]
                mid = r0+e*g*.52-n*g*.03
                u0, v0 = R.random(), float(REED.v("bark", R.uniform(.2, .8)))
                U = [(u0, v0), (u0+g*.25, v0+.008), (u0+g*.5, v0), (u0+g*.25, v0-.008), (u0+g*.26, v0)]
                k_ = np.clip(col*tone*R.uniform(.8, 1.15), 0, 1)
                for x, y in ((0, 1), (1, 2), (2, 3), (3, 0)):
                    T = [P[x], P[y], mid]
                    m.tris(REED.mat, T, [U[x], U[y], U[4]], k_*(1. if x in (0, 1) else .82))


def fish(m, p, L, turn=0., col=(.72, .76, .78), back=(.30, .34, .36), deep=.24, seed=0, sides=8, split=False):
    """A whole fish hung by its tail at p: a round body with a dark back and a pale belly, its gill, eye, mouth and fins. A smoked one keeps the bands of the eel row."""
    R = chance(("fish", seed))
    d = V(math.cos(turn), math.sin(turn), 0)          # to its back
    o = np.cross(Z, d)
    S = np.array([.12, .18, .30, .48, .68, .80, .90, .985])
    H = np.interp(S, [.12, .17, .26, .52, .70, .80, .93, .985], [.30, .26, .52, 1., .97, .90, .55, .20])*L*deep/2
    W = np.interp(S, [.12, .17, .26, .52, .70, .80, .93, .985], [.10, .16, .30, .62, .68, .72, .46, .16])*L*deep/2
    c = lambda s: np.asarray(p, float)-Z*L*s+o*L*.05*math.sin(3.2*s+seed)
    A = np.linspace(0, 2*math.pi, sides+1)
    G = np.array([[c(s)+d*h*math.cos(a)+o*w*math.sin(a) for a in A] for s, h, w in zip(S, H, W)])
    col, back = np.asarray(col, float), np.asarray(back, float)
    C = np.array([[(back+(col-back)*min(1., max(0., .75-.95*math.cos(a))))*(.52 if s == .80 else .82 if s > .8 else 1.) for a in A] for s in S])
    if split:          # opened and smoked: the cut down its belly
        C[2:5, [sides//2]] = (.46, .16, .10)
    mid = c(.5)
    tube(m, G, BEAST, "bone", lambda q: (q-mid)*(1, 1, 0), np.clip(C, 0, 1))
    tip = c(1.)
    for i in range(sides):          # the mouth, a little open
        q = [G[-1, i], G[-1, i+1], tip+Z*L*.004]
        q = q if np.cross(q[1]-q[0], q[2]-q[0]) @ -Z > 0 else [q[1], q[0], q[2]]
        m.tris(REED.mat, q, [(.1, float(REED.v("bark", .5)))]*3, back*.45)
    fin = lambda P, k: beasts.cutout(m, P, [.1+.8*i/(len(P)-1) for i in range(len(P))], BEAST, "eel", np.clip(k*np.array([1., .95, .9]), 0, 1), .004)
    for s in (-1, 1):          # the forked tail, dried apart
        fin([c(.135)-d*.004*s, c(.02)+d*s*L*.105+o*.006, c(-.02)+d*s*L*.125, c(.045)+d*s*L*.030], .75)
    fin([c(.34)+d*np.interp(.34, S, H)*.9, c(.33)+d*L*deep*.62, c(.44)+d*L*deep*.80, c(.60)+d*np.interp(.60, S, H)*.95], .8)
    fin([c(.30)-d*np.interp(.30, S, H)*.9, c(.27)-d*L*deep*.55, c(.40)-d*np.interp(.40, S, H)*.95], .8)
    for s in (-1, 1):
        q = c(.76)+o*s*np.interp(.76, S, W)*.95-d*L*deep*.10
        fin([q, q+Z*L*.13+o*s*L*.035-d*L*.02, q+Z*L*.10+o*s*L*.04-d*L*.055], .85)
        craft.turned(m, c(.905)+d*L*deep*.10+o*s*np.interp(.905, S, W)*.90, o*s, [(0, L*.017), (L*.006, L*.014), (L*.010, L*.004)], BEAST, "black", sides=5, col=.45)


def skull(m, p, r, turn=0., col=1.02, beak=1.):
    """A bird's skull hung by its crown at p, its beak down: a round case, hollow sockets, a hooked bill. r: half its width."""
    d = V(math.cos(turn), math.sin(turn), 0)          # the way it looks
    o = np.cross(Z, d)
    S = np.linspace(0, 1, 13 if NEAR[0] else 8)
    L = r*(2.4+1.7*beak)
    W = np.interp(S, [0, .06, .18, .34, .48, .58, .70, .88, 1.], [.10, .62, .98, 1., .70, .42, .30, .17, .03])*r
    D = np.interp(S, [0, .06, .18, .34, .48, .58, .70, .88, 1.], [.10, .66, 1.10, 1.12, .80, .52, .40, .22, .03])*r
    A = np.linspace(0, 2*math.pi, 17 if NEAR[0] else 11)
    G, C = np.zeros((len(S), len(A), 3)), np.ones((len(S), len(A), 3))*np.asarray(col, float)
    for i, s in enumerate(S):
        for j, a in enumerate(A):
            e = math.exp(-((s-.40)/.085)**2-((abs(math.atan2(math.sin(a), math.cos(a)))-1.02)/.36)**2)          # the sockets, either side of its front
            n = math.exp(-((s-.66)/.05)**2-((abs(math.atan2(math.sin(a), math.cos(a)))-.75)/.3)**2)
            k = 1-.62*e+.10*math.exp(-((s-.27)/.05)**2-((abs(math.atan2(math.sin(a), math.cos(a)))-1.0)/.5)**2)-.10*math.exp(-(a-math.pi)**2/.03)*(s < .4)
            G[i, j] = np.asarray(p, float)-Z*L*s+d*(D[i]*k*math.cos(a)-r*.55*max(0, s-.62)**2*4)+o*W[i]*k*math.sin(a)
            C[i, j] *= (1-.95*min(1, 1.35*e))*(1-.8*n)*(1 if s < .5 else .80)*(.86+.14*math.sin(7*a+19*s)*math.sin(13*s+3*a))
    tube(m, G, BEAST, "bone", lambda q: q-(np.asarray(p, float)-Z*L*.3), C)


def ink(m, P, w, stock, row, col, off):
    """A painted stroke along points P, w wide (one width, or one for each point), lifted by `off` from what it is painted on: its edge stays sharp however near one stands."""
    P = np.asarray(P, float)
    w = np.broadcast_to(np.asarray(w, float), len(P))
    off = np.asarray(off, float)
    n = unit(off)
    T = np.gradient(P, axis=0)
    B = np.cross(n, T)
    B /= np.maximum(np.linalg.norm(B, axis=1), 1e-9)[:, None]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/stock.metres
    G = np.stack([P-B*w[:, None]/2, P+B*w[:, None]/2], 1)+off
    v = [float(stock.v(row, q)) for q in (.3, .3+min(.5, float(w.max())/stock.tall(row)))]
    uv = np.stack(np.broadcast_arrays(L[:, None], np.array(v)[None]), -1)
    m.grid(stock.mat, G, uv, np.clip(np.asarray(col, float)*np.ones((len(P), 2, 3)), 0, 1), False, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ n < 0))

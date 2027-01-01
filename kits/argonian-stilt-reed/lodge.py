"""What fills a river people's house and is looked at closely: nets that are knotted, mud that was trodden in, a cooking range, a pilot's chart, rope made up as rope is.

    lodge.nethammock(2.6, .8)                    # a net bed on two posts, spread by bars, a sack flung in it. Its sleeper lies at .52, as on gear.hammock
    lodge.netframe(1.4, 1.35)                    # a net on a frame that leans on a wall, half mended
    lodge.mud(1.4, 2.6)                          # a floor's mud: it runs out between the boards, not to an edge
    lodge.range_(.85, .58, .70, 3.1)             # brick, iron hob, fire door and ash door
    lodge.chart(.95, .67)                        # on the wall y = 0
    lodge.hanks(1.2, 7)                          # a rail of lines and bridles, no two alike
Each stands on z = 0, or hangs with its back at y = 0 and looks to -y."""
import fittings
import hang
import mason
import weave
from stock import *  # noqa: F403
from stock import CLAY, DARK, IRON, REED, RIVER, WOOD, YARN, Mesh, V, Z, chance, cover, craft, math, np, unit, works

MUD = "SrMud"
SOOT = np.array([.34, .30, .28])


def netted(m, S, a, b, r=.0045, col=(.74, .64, .46), seed=0, slack=.10, knots=True, lost=0.):
    """A knotted net over a face S(u, v), a by b lozenges: every knot a little off its place and every cord between two a little slack, so that no line runs straight through it.
    lost: the share of its cords that are torn. 12 triangles a knot with its four half cords, 20 with the knots to be seen."""
    g = np.random.default_rng([17, abs(int(seed))])
    N = {}
    for i in range(2*a+1):
        for j in range(2*b+1):
            if (i+j) % 2 == 0:
                e = slack/(1+(i in (0, 2*a) or j in (0, 2*b))*4)
                N[i, j] = np.asarray(S(float(np.clip((i+g.normal(0, e))/(2*a), 0, 1)), float(np.clip((j+g.normal(0, e))/(2*b), 0, 1))), float)
    col = np.asarray(col, float)
    for (i, j), p in N.items():
        for d in (1, -1):
            q = N.get((i+1, j+d))
            if q is not None and g.random() >= lost:
                craft.rope(m, [p, q], r, REED, sides=3, tail=False, col=col*g.uniform(.62, 1.05))
        if knots and 0 < i < 2*a and 0 < j < 2*b:
            k = r*2.1
            o = [p+V(*c)*k for c in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))]
            c = col*g.uniform(.8, 1.15)
            v = float(REED.v("bark", .4))
            for s in (1, -1):
                for x, y in zip(o, o[1:]+o[:1]):
                    T = [x, y, p+Z*k*s] if s > 0 else [y, x, p+Z*k*s]
                    m.tris(REED.mat, T, [(0, v), (.01, v), (.005, v+.01)], c, [unit(t-p) for t in T])
    return N


def nethammock(l=2.6, w=.80, who=RIVER, seed=0, cloth="sack", posts=True):
    """A net bed along x: posts with a deep binding, a fan of cords from each to a bar that spreads the net, the net bellied, and a sack flung over it."""
    m = Mesh()
    R = chance(("nethammock", seed))
    top, xb = 1.42, l*.33
    zb = .52+.62*(2*.33)**2+.06
    if posts:
        for s in (-1, 1):
            works.pole(m, (s*l/2, 0, -.05), (s*l/2+.02*s, 0, 1.78), .062, who.wood, seed=s+seed, sides=8)
            craft.coils(m, (s*l/2, 0, top), .062, 5, REED, .022, 8, 1., s)
            works.pole(m, (s*l/2, -.45, .04), (s*l/2, .45, .04), .05, who.wood, sides=6)
            m.solid((s*l/2, 0, .85), (.14, .14, 1.7))

    def S(u, v):
        x, y = 2*u-1, 2*v-1
        k = 1-.16*(1-x*x)
        return V(x*xb, y*w*.5*k, .46+(zb-.46)*abs(x)**2.1+.17*(1-.45*abs(x))*abs(y)**2.2+.010*math.sin(7*x+3*y))
    N = netted(m, S, 11, 5, .0052, seed=seed)
    for v in (0, 1):
        craft.rope(m, [S(u, v) for u in np.linspace(0, 1, 11)], .009, REED, sides=4, tail=False, col=.85)
    for s, u in ((-1, 0), (1, 1)):
        e = [S(u, 0), S(u, 1)]
        bar = (e[0]+e[1])/2
        works.pole(m, V(bar[0], -w*.5-.05, bar[2]+.005), V(bar[0], w*.5+.05, bar[2]+.005), .017, who.wood, seed=3+s, sides=7, col=np.array([1., .78, .58]), taper=1.)
        ring = V(s*(l/2-.075), 0, top-.03)
        for k in range(9):          # the fan
            y = (k/8-.5)*w*.96
            p = V(bar[0], y, bar[2])
            craft.rope(m, [p-V(s*.03, 0, .006), p+V(s*.012, 0, .018), (p+ring)/2+V(0, 0, -.018+R.uniform(-.008, .008)), ring+V(0, y*.05, 0)], .0052, REED, sides=3, tail=False, col=R.uniform(.72, 1.))
        craft.rope(m, [ring-V(s*.02, 0, .03), ring+V(0, .016, 0), ring+V(s*.05, .06, .04), V(s*(l/2+.07), 0, top+.03), ring+V(s*.05, -.06, .04), ring+V(0, -.016, 0), ring-V(s*.02, 0, .03)], .012, REED, sides=5, tail=False, col=.9)
        craft.bind(m, ring-V(s*.03, 0, .012), unit(ring-bar), .017, 4, REED, .007, sides=7, col=.9)
    if cloth:          # thrown in: it lies in the belly, in ridges, and a corner comes over the side
        heap = weave.creases(R, .9, .7, 10, .050, .040)
        p_, q_ = R.uniform(0, 6), R.uniform(0, 6)
        G = []
        for a in np.linspace(-1, 1, 23):
            row = []
            for b in np.linspace(-1, 1, 21):
                x = a*.44*(1+.10*math.sin(3*b+p_))+.03*math.sin(4*b+q_)
                y = -.16+b*.44*(1+.10*math.sin(2.6*a+q_))+.05*a
                over = max(0., -y-w*.40)
                u, v = .5+x/(2*xb), .5+max(y, -w*.44)/(w*.84)
                s = S(float(np.clip(u, 0, 1)), float(np.clip(v, 0, 1)))
                out = .030*math.sin(11*a+p_)+.022*math.sin(19*a+q_)
                row.append(V(x, s[1]-(.035+.10*over+out*min(1, over*6) if over else 0), s[2]+.014+heap(x, y)*(.6 if over else 1.)-over*.92+.010*math.sin(9*x+6*y+p_)))
            G.append(row)
        weave.cloth(m, np.array(G), np.array([.60, .50, .37]), "cane", 2.4, .007, None, out=(0, 0, 1))
    m.solid((0, 0, .45), (l*.62, w*.8, .14))
    return m


def netframe(w=1.4, h=1.35, seed=0, lean=.30):
    """A net being mended: a frame of poles leaned on the wall behind it, the net laced to its head and sides with a cord, sagging, torn low down, its end heaped at the foot."""
    m = Mesh()
    P = lambda x, z: V(x, -.06-lean*(1-z/h), z)
    for s in (-1, 1):
        works.pole(m, P(s*w/2, 0), P(s*w/2*.95, h+.14), .027, WOOD, sides=7, seed=seed+s, col=np.array([1., .84, .62]))
    for z, e in ((.13, .06), (h, .09)):
        works.pole(m, P(-w/2-e, z), P(w/2+e, z+.01), .024, WOOD, sides=7, seed=seed+int(z*9), col=np.array([1., .84, .62]))
    for s in (-1, 1):
        for z in (.13, h):
            craft.wrap(m, P(s*w/2, z)+V(0, -.004, 0), unit(V(s, 0, 1)), .066, .066, 3, REED, .009, up=(0, -1, 0), col=.9, seed=seed+s)
    b = w/2-.085
    S = lambda u, v: P((2*u-1)*b*(1-.16*math.sin(math.pi*v)), h-.05-(h-.34)*v-.17*(1-(2*u-1)**2)*v)+V(0, .05*math.sin(math.pi*u)*math.sin(math.pi*v)+.014*math.sin(9*u+5*v), 0)
    netted(m, S, 10, 9, .0048, (.60, .50, .36), seed, .16, True, .035)
    for s in (0, 1):          # laced to the frame
        Q = []
        for k in range(15):
            v = k/14
            Q.append(S(s, v) if k % 2 else P((2*s-1)*(w/2+.020), S(s, v)[2])+V(0, -.020, 0))
        craft.rope(m, Q, .0045, REED, sides=3, tail=False, col=.85)
    Q = []
    for k in range(21):
        u = k/20
        Q.append(S(u, 0) if k % 2 else P((2*u-1)*b, h+.03)+V(0, -.018, 0))
    craft.rope(m, Q, .0045, REED, sides=3, tail=False, col=.85)
    return m


def mud(w=1.4, d=2.6, seed=0, high=.030, wet=(-.3, 0.), step=.055, feet=9, mats=()):
    """River mud on a boarded floor at z = 0: a height field that goes under the boards where it ends, so its edge is as ragged as its surface; lumps in it, feet, the drag of something hauled out,
    black where it is wet and grey-brown where it has dried. mats: (x, y, w, d, turn) of what was laid in it: it is pressed level there and stands up along their edges.
    step: of its net. About 2 (w d)/step^2 triangles at most."""
    m = Mesh()
    g = np.random.default_rng([23, abs(int(seed))])
    nx, ny = max(6, round(w*1.1/step)), max(6, round(d*1.1/step))
    x, y = np.linspace(-.55*w, .55*w, nx+1), np.linspace(-.55*d, .55*d, ny+1)
    X, Y = np.meshgrid(x, y, indexing="ij")
    X[1:-1, 1:-1] += g.uniform(-.28, .28, X[1:-1, 1:-1].shape)*step
    Y[1:-1, 1:-1] += g.uniform(-.28, .28, Y[1:-1, 1:-1].shape)*step

    def waves(lo, hi, k):
        t = np.zeros_like(X)
        for _ in range(k):
            a, f, p = g.uniform(0, 6.3), g.uniform(lo, hi), g.uniform(0, 6.3)
            t += np.sin((X*math.cos(a)+Y*math.sin(a))*f+p)
        return t/math.sqrt(k)
    far = (np.abs(2*X/w)**2.4+np.abs(2*Y/d)**2.4)**(1/2.4)
    edge = 1-far+.20*waves(3, 8, 5)+.12*waves(10, 26, 7)
    body = np.clip(edge/.42, -1, 1)
    H = high*(np.where(body > 0, np.abs(body)**.7, body*.8)*(.62+.22*waves(5, 14, 5)))+.0050*waves(28, 70, 9)*(body > -.1)-.004
    ridge = np.zeros_like(X)
    for _ in range(feet):          # a heel, a ball and the mud that stood up round them
        q, a, t = math.sqrt(g.random())*.72, g.uniform(0, 6.3), g.uniform(0, 6.3)
        for f, r in ((0, .050), (.13, .064)):
            e = np.hypot(X-(q*w/2*math.cos(a)+f*math.cos(t)), Y-(q*d/2*math.sin(a)+f*math.sin(t)))/r
            ridge += -1.0*np.exp(-e**4)+.55*np.exp(-((e-1.35)/.30)**2)
    for _ in range(3):          # dragged
        a, c = g.normal(0, .35), g.uniform(-.3, .3)*w
        e = ((X-c)*math.cos(a)-(Y)*math.sin(a)*.4)/.045
        ridge += (-.6*np.exp(-e**2)+.35*np.exp(-((np.abs(e)-1.5)/.5)**2))*(np.abs(Y) < d*.36)
    H += high*.55*ridge*np.clip(body*2, 0, 1)
    under = np.zeros_like(X, bool)
    lap = np.zeros_like(X)
    for mx, my, mw, md, mt in mats:
        u, v = (X-mx)*math.cos(mt)+(Y-my)*math.sin(mt), -(X-mx)*math.sin(mt)+(Y-my)*math.cos(mt)
        o = np.maximum(np.abs(u)-mw/2, np.abs(v)-md/2)
        under |= o < -.02
        lap = np.maximum(lap, np.exp(-((o-.015)/.045)**2))
    H = np.where(under, np.minimum(H, .004), H+.010*lap*(body > 0))
    damp = np.exp(-(((X-wet[0]*w/2)/(w*.42))**2+((Y-wet[1]*d/2)/(d*.38))**2))
    tone = np.clip(1.02-.52*damp-.26*np.clip(-ridge, 0, 1)+.16*np.clip(ridge, 0, 1)+.10*waves(4, 12, 4)-.40*np.clip(.5-H/high, 0, 1)*(body > 0), .22, 1.3)
    C = tone[..., None]*np.array([1., .95, .88])
    P = np.stack([X, Y, H], -1)
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    UV = np.stack([X/4+.13*seed, Y/4], -1)
    i, j = np.nonzero(np.maximum.reduce([H[:-1, :-1], H[1:, :-1], H[1:, 1:], H[:-1, 1:]]) > .0005)
    A, B, D, E = (i, j), (i+1, j), (i+1, j+1), (i, j+1)
    take = lambda F: np.stack([F[q] for t in ((A, B, D), (A, D, E)) for q in t], 1).reshape(-1, 3, F.shape[-1])
    m.tris(MUD, take(P), take(UV), take(C), take(N))
    for k in range(int(9*w*d)):          # clods thrown off it
        a, q = g.uniform(0, 6.3), g.uniform(.80, 1.25)
        r = g.uniform(.007, .022)
        px, py = q*w/2*math.cos(a), q*d/2*math.sin(a)
        craft.turned(m, V(px, py, -.002), V(g.normal(0, .2), g.normal(0, .2), 1), [(0, r), (r*.5, r*.8), (r*.75, r*.1)], craft.Stock(MUD, dict(all=(.1, .9)), 4., "stone"), "all", sides=5, col=g.uniform(.5, .95), cap=False)
    return m


def chart(w=.95, h=None, up=1.55, seed=0):
    """A pilot's chart on old skin, pinned to a wall: its corners have let go and curl. The sheet is sheets/chart.py."""
    m = Mesh()
    h = h or w*.70
    U, T = np.linspace(0, 1, 15), np.linspace(0, 1, 11)
    curl = lambda u, t: .085*max(0, 1-math.hypot((1-u)*w, (1-t)*h)/.22)**1.6+.05*max(0, 1-math.hypot(u*w, t*h)/.20)**1.6
    G = np.array([[V((u-.5)*w, -.020-.008*math.sin(7*u+4*t+seed)-.007*math.sin(13*t+3*u)-curl(u, t), up+(.5-t)*h) for u in U] for t in T])
    uv = np.array([[(u, 1-.70*t) for u in U] for t in T])
    c = np.array([[1.-.35*min(1., curl(u, t)/.05) for u in U] for t in T])[..., None]*np.ones(3)
    f = bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[1] > 0)
    m.grid("SrChart", G, uv, c, True, flip=f)
    m.grid("SrChart", G+V(0, .004, 0), uv, c*.45, True, back=not f, flip=f)
    for u, t in ((.045, .06), (.95, .05), (.06, .93), (.5, .035), (.55, .955)):
        craft.turned(m, V((u-.5)*w, -.018, up+(.5-t)*h), (0, -1, 0), [(0, .012), (.018, .014), (.024, .003)], craft.Stock(WOOD.mat, WOOD.rows, 2., "stone"), "end", sides=7, col=(.55, .40, .28))
    return m


def hanks(w=1.2, n=7, seed=0, long=(.34, .62), up=0., sinkers=0):
    """A rail of pegs, and on them what a river house has most of: lines made up in hanks, tarred and bare, thick and thin, close enough to touch. sinkers: how many carry a lead."""
    m = Mesh()
    R = chance(("hanks", seed))
    craft.member(m, (-w/2, -.018, up), (w/2, -.018, up), .085, .032, WOOD, "board1", up=(0, -1, 0), col=.72)
    for i in range(n):
        x = -w/2+w*(i+.5)/n
        craft.turned(m, V(x, -.02, up), (0, -1, .22), [(0, .012), (.095, .010), (.10, .003)], WOOD, "beam0", sides=6, col=.8)
        L, t = R.uniform(*long), R.choice((.0055, .0075, .0075, .010))
        c = np.array(R.choice(((.95, .80, .56), (.72, .58, .40), (.46, .36, .28), (.86, .66, .44))))*R.uniform(.8, 1.05)
        hang.loop(m, V(x, -.040, up+.006), L, min(w/n*.46, .075), 5 if t < .008 else 4, t, c, seed*11+i, True, R.uniform(.05, .16))
        if i < sinkers:
            q = V(x+R.uniform(-.02, .02), -.085, up-L-R.uniform(.08, .16))
            craft.rope(m, [V(x, -.085, up-L*.8), q], .0035, REED, sides=3, tail=False)
            craft.turned(m, q+Z*.012, -Z, [(0, .005), (.014, .012), (.060, .021), (.082, .018), (.090, .003)], IRON, "plate", sides=9, col=(.50, .54, .60))
    return m


def blanket(l=2.4, w=1.4, part=.78, over=.42, seed=0, bands=((.62, .24, .15), (.80, .52, .24), (.70, .33, .18), (.52, .17, .13), (.84, .62, .32)), col=1.):
    """A bed's blanket woven in broad bands across it, no two of a width, down to the rail on both its sides: the bed under it is not seen. The top of the bed is z = 0, its head at +x."""
    from lite import drape
    m = Mesh()
    R = chance(("banded", seed))
    S, s, k = [], 0., 0
    while s < l*part-.03:
        a = R.choice((.035, .05, .09, .13, .17))
        c = np.array(bands[k % len(bands)])*col*R.uniform(.88, 1.1)
        S.append((s, min(s+a, l*part), tuple(c)))
        s, k = s+a, k+R.choice((1, 2, 3))
    drape.blanket(m, (0, 0, .006), l, w, YARN, np.array(bands[0])*col, part, over, 0., seed, True, "wool", S, both=True)
    return m


def rug(w=1.9, l=1.25, seed=0, ground=(.88, .44, .29), figure=(.40, .60, .52), cell=.042):
    """A flat-woven rug: a warm ground, a band in the second colour inside each long edge, a row of stepped lozenges down the middle, worn paler where it is trodden, a fringe at both ends. Every run
    of one colour is one face, so the figure is as sharp as the weave and costs a few hundred triangles."""
    m = Mesh()
    R = chance(("rug", seed))
    nx, ny = round(w/cell), round(l/cell)
    dx, dy = w/nx, l/ny
    each = nx/5
    va, vb = float(YARN.v("wool", .06)), float(YARN.v("wool", .94))
    for j in range(ny):
        e = min(j, ny-1-j)
        row = []
        for i in range(nx):
            a, b = abs((i+.5) % each-each/2), abs(j+.5-ny/2)
            k = 1 if e in (3, 4) or 1.2 < a*1.0+b*1.3 < 4.6 and ny*.5-abs(b) > 6 else 2 if e == 6 or a+b*1.3 <= 1.2 else 0
            row.append(k)
        y, i, tone = -l/2+j*dy, 0, R.uniform(.90, 1.08)
        while i < nx:
            n = i
            while n < nx and row[n] == row[i] and n-i < 9:
                n += 1
            c = np.array((ground, figure, (.70, .30, .20))[row[i]])*tone*R.uniform(.95, 1.05)*(1+.10*math.exp(-((j/ny-.5)/.3)**2))
            q = [V(-w/2+i*dx, y, .014), V(-w/2+n*dx, y, .014), V(-w/2+n*dx, y+dy, .014), V(-w/2+i*dx, y+dy, .014)]
            f = [(-w/2+i*dx)/YARN.metres+.13*(j % 7), (-w/2+n*dx)/YARN.metres+.13*(j % 7)]
            g = va+(vb-va)*((j*.31) % .7)
            h = g+(vb-va)*.3
            m.quad(YARN.mat, *q, [(f[0], g), (f[1], g), (f[1], h), (f[0], h)], c)
            i = n
    for s in (-1, 1):
        craft.rope(m, [V(-w/2, s*l/2, .010), V(0, s*(l/2+.004), .010), V(w/2, s*l/2, .010)], .009, REED, "bark", sides=4, tail=False, col=np.array(ground)*.8)
        for k in range(round(l/.030)):
            y = -l/2+.015+.030*k
            craft.rope(m, [V(s*(w/2-.01), y, .013), V(s*(w/2+.03), y+R.uniform(-.006, .006), .010), V(s*(w/2+R.uniform(.055, .08)), y+R.uniform(-.018, .018), .005)], .0035, REED, "bark", sides=3, tail=False, col=(.92, .74, .56))
    return m


def _plate(m, a, b, z0, z1, y, col, thick=.012, rivets=True):
    """An iron plate on a face that looks to -y, its edge turned, rivets at its corners."""
    craft.member(m, V((a+b)/2, y, z0), V((a+b)/2, y, z1), b-a, thick, IRON, "plate", arris=.003, up=(0, -1, 0), col=col)
    if rivets:
        for x in (a+.014, b-.014):
            for z in (z0+.014, z1-.014):
                fittings.rivet(m, V(x, y-thick/2, z), V(0, -1, 0), .0065)


def range_(w=.85, d=.58, h=.70, pipe_=3.1, bend=(0, -.15), seed=0, kind="burner"):
    """A cook's range: old bricks laid on three sides, an iron front with a fire door over an ash door, each on two hinges with its latch, a thick hob with two ringed lids, a low brick back, and the
    pipe out of it. What burns is seen through the slots of the fire door. `fires` as fittings.stove gives them."""
    m = Mesh()
    R = chance(("range", seed))
    y0, black = -d/2, np.array([.40, .37, .36])
    brick = [np.array(c) for c in ((.54, .40, .35), (.43, .34, .31), (.62, .46, .38), (.34, .28, .27), (.50, .41, .36), (.27, .24, .24))]
    m.box("SrBrick", (0, .01, 0), (w-.03, d-.03, h-.01), col=.55, skip="b")
    fw = .46          # the iron front, between two piers
    iron = lambda s, z: not (abs(s-w/2) < fw/2+.01 and .08 < z < h-.05)
    sooty = lambda P: np.clip(1-.55*np.exp(-((np.abs(P[:, 0])-fw/2)/.10)**2)*(P[:, 2] > .25)-.25*(P[:, 2] < .09)-.28*(P[:, 2] > h-.12), .25, 1)[:, None]*np.ones(3)
    mason.laid(m, (-w/2, y0), (w/2, y0), 0, h, iron, .072, .20, .022, .012, sooty, seed, bed=False, tones=brick, rough=.6)
    for a, b, s in (((-w/2, d/2), (-w/2, y0), 1), ((w/2, y0), (w/2, d/2), 2)):
        mason.laid(m, a, b, 0, h, None, .072, .20, .022, .012, .92, seed+s, bed=False, tones=brick, rough=.6)
    f = y0-.010
    _plate(m, -fw/2, fw/2, .09, h-.05, f, black*.72, .016)
    # the fire door, with the fire behind its slots
    a, b, z0, z1 = -.165, .125, .335, .565
    _plate(m, a, b, z0, z1, f-.016, black*1.05, .016)
    for k in range(5):
        x = a+.060+k*.043
        q = [V(x-.008, f-.0252, z0+.085), V(x+.008, f-.0252, z0+.085), V(x+.008, f-.0252, z1-.060), V(x-.008, f-.0252, z1-.060)]
        m.quad("SrEmber", *q, [(.1+.07*k, .75), (.13+.07*k, .75), (.13+.07*k, .88), (.1+.07*k, .88)], 1.)
        craft.rope(m, [q[0]-V(.002, 0, 0), q[3]-V(.002, 0, 0)], .0035, IRON, "bar", sides=3, tail=False, col=black)
    _plate(m, a+.02, b-.02, .125, .265, f-.014, black*.95, .014)          # and the ash door
    for za, zb, l in ((z0+.045, z1-.045, a), (.155, .235, a+.02)):
        for z in (za, zb):
            craft.turned(m, V(l-.014, f-.020, z-.022), Z, [(0, .010), (.044, .010)], IRON, "bar", 7, .8)
            craft.member(m, V(l-.014, f-.027, z), V(l+.10, f-.027, z), .024, .006, IRON, "strap", arris=0, up=(0, -1, 0), col=black*1.3)
            for t in (.03, .08):
                fittings.rivet(m, V(l+t, f-.031, z), V(0, -1, 0), .006)
    for x, z in ((b-.030, (z0+z1)/2), (b-.050, .195)):          # a latch to each, of bent bar
        craft.rope(m, [V(x-.045, f-.026, z), V(x-.02, f-.046, z+.004), V(x+.035, f-.046, z+.002), V(x+.055, f-.026, z-.012)], .0065, IRON, "bar", sides=5, tail=False, col=.9)
        craft.turned(m, V(x-.045, f-.022, z), (0, -1, 0), [(0, .014), (.008, .012), (.012, .002)], IRON, "bar", 7, .9)
    # the hob: one slab past the brick on three sides, lids with their rings let into it
    craft.member(m, V(-w/2-.030, -.020, h+.014), V(w/2+.030, -.020, h+.014), d+.050, .034, IRON, "plate", arris=.006, up=Z, col=black*.85)
    for x, y, r in ((-w*.22, -.045, .130), (w*.10, -.060, .095)):
        z = h+.031
        craft.turned(m, V(x, y, z), Z, [(0, r+.022), (.006, r+.020), (.007, r+.006), (.001, r+.003), (.001, r), (.007, r-.003), (.008, r*.58), (.002, r*.56), (.002, r*.54), (.009, r*.52), (.010, .022), (.011, .002)], IRON, "plate", 20, black*1.05)
        craft.member(m, V(x-.036, y, z+.014), V(x+.036, y, z+.014), .010, .008, IRON, "bar", arris=0, col=.9)
    for x in np.linspace(-w*.40, w*.40, 5):
        fittings.rivet(m, V(x, y0-.046, h+.014), V(0, -1, 0), .007)
    craft.rope(m, [V(-w*.42, y0-.030, h-.045), V(-w*.42, y0-.085, h-.045), V(w*.42, y0-.085, h-.045), V(w*.42, y0-.030, h-.045)], .009, IRON, "bar", sides=6, tail=False, col=.8)          # a rail for cloths
    # a back of three courses, and the pipe
    t0, t1 = h+.030, h+.030+.072*3
    m.box("SrBrick", (0, d/2-.055, t0), (w-.02, .085, t1-t0-.006), col=.30)
    mason.laid(m, (-w/2, d/2-.100), (w/2, d/2-.100), t0, t1, None, .072, .20, .016, .012, .62, seed+5, bed=False, tones=brick, rough=.6)
    for k in range(4):
        x = -w/2+w*(k+.5)/4
        craft.member(m, V(x-w/8+.008, d/2-.055, t1+.022), V(x+w/8-.008, d/2-.055, t1+.022), .135, .048, mason.CLAYS, "all", arris=.008, up=Z, col=brick[k % 4]*.62)
    p = V(w*.30, d*.06, h+.030)
    fittings.collar(m, p, .090, Z, .06, col=black*1.2)
    top = pipe_
    P = [p, p+Z*.80, V(p[0]+bend[0], p[1]+bend[1], max(p[2]+1.0, top-.45)), V(p[0]+bend[0], p[1]+bend[1], top)]
    fittings.pipe(m, P, .085, sides=12, seed=seed, col=fittings.RUST*.62)
    for z in (.02, .42, .78):          # bands where its lengths meet
        craft.turned(m, p+Z*(z-.018), Z, [(0, .088), (.002, .094), (.034, .094), (.036, .088)], IRON, "strap", sides=12, col=black*1.3, cap=False)
    q = p+Z*.30
    craft.rope(m, [q+V(0, -.085, 0), q+V(0, -.14, 0), q+V(0, -.15, .05)], .007, IRON, "bar", sides=5, tail=False)
    # what has fallen before it, on a slab
    slab = mason.STONE
    for k in range(3):
        x = -w*.33+w*.33*k
        craft.member(m, V(x-w*.155, y0-.17, .016), V(x+w*.155, y0-.17, .016), .30, .034, slab, "all", arris=.008, up=Z, col=np.array([.44, .41, .38])*R.uniform(.8, 1.05))
    for k in range(14):
        x, y, r = R.uniform(-.24, .24), y0-.05-.22*R.random()**2, R.uniform(.006, .017)
        weave.coal(m, V(x, y, .034+r*.4), r, .0, seed*9+k, .7)
    m.solid((0, 0, h/2), (w, d, h))
    m.fires = [dict(kind=kind, at=[-.02, y0+.10, .42], width=.26, light=True, fixture="the range's fire door", light_at=[0, y0-.25, .48])]
    return m


def kindling(l=.42, n=26, seed=0):
    """Sticks for lighting: split, snapped, thrown down by the stove, bark and chips among them."""
    m = Mesh()
    R = chance(("kindling", seed))
    for k in range(n):
        a = R.gauss(0, .45)
        L, r = l*R.uniform(.35, 1.), R.uniform(.004, .011)
        c = V(R.gauss(0, l*.20), R.gauss(0, l*.15), r+.016*(k % 4)*R.random())
        e = V(math.cos(a), math.sin(a), R.uniform(-.03, .05))*L/2
        t = np.array([1., .84, .62])*R.uniform(.5, 1.05)
        craft.rope(m, [c-e, c+V(*(R.uniform(-.014, .014) for _ in range(2)), .006), c+e], r, WOOD, "beam0", sides=4, tail=False, col=t)
    return m


def splitlogs(w=.44, long=.40, rows=3, seed=0):
    """Wood split for a stove and stacked, no two of a girth: quarters with their bark out and their pale heart in, rounds between, one slid off the heap."""
    m = Mesh()
    R = chance(("splitlogs", seed))
    z = 0.
    for j in range(rows):
        x = -w/2+.03*j
        top = 0
        while x < w/2-.03*j-.05:
            r = R.uniform(.040, .070)
            c = V(x+r, R.uniform(-.03, .03), z+r*.86)
            a, b = c-V(0, long/2*R.uniform(.85, 1.1), 0), c+V(R.uniform(-.02, .02), long/2*R.uniform(.85, 1.1), R.uniform(-.008, .008))
            n = R.choice((3, 3, 4, 0))
            t = R.uniform(0, 6.3)
            A = np.sort(t+np.array([0, 2.1, 4.2] if n == 3 else [0, 1.5, 3., 4.6] if n == 4 else np.linspace(0, 5.6, 7)))
            A = np.r_[A, A[0]+math.tau]
            bark = R.randrange(len(A)-1)
            rr = np.array([R.uniform(.80, 1.12) for _ in A]); rr[-1] = rr[0]
            tone = R.uniform(.72, 1.05)
            E = [[q+V(math.cos(s), 0, math.sin(s))*r*k for s, k in zip(A, rr)] for q in (a, b)]
            for i in range(len(A)-1):
                col = np.array([.46, .38, .30] if n == 0 or i == bark else [1.12, .84, .56])*tone
                v0 = float(WOOD.v("beam0" if n == 0 or i == bark else "board2", .1+.2*(i % 4)))
                Q = [E[0][i], E[0][i+1], E[1][i+1], E[1][i]]
                uv = [(0, v0), (0, v0+.03), (long/2, v0+.03), (long/2, v0)]
                if np.cross(Q[1]-Q[0], Q[2]-Q[0]) @ ((Q[0]+Q[1])/2-a) < 0:
                    Q, uv = Q[::-1], uv[::-1]
                m.quad(WOOD.mat, *Q, uv, col)
            for q, e, s in ((a, E[0], -1), (b, E[1], 1)):
                pts = e[:-1]
                if np.cross(pts[1]-pts[0], pts[2]-pts[1])[1]*s < 0:
                    pts = pts[::-1]
                lo, hi = WOOD.rows["end"]
                m.poly(WOOD.mat, pts, [(.07+(p-q)[0]/2, 1-(lo+hi)/2+(p-q)[2]/2) for p in pts], np.array([1.15, .88, .60])*tone)
            x += 2*r*.93
            top = max(top, 2*r)
        z += top*.80
    m.solid((0, 0, z/2), (w, long, z))
    return m


def mossnest(r=.37, h=.24, seed=0):
    """hang.nest with moss heaped in it over its rim, in locks, and its shells big enough to be seen from the door."""
    m = Mesh()
    R = chance(("mossnest", seed))
    k = 13
    H = lambda t: r*(.74+.26*math.sin(1.45*t))
    ring = np.linspace(0, math.tau, 25)
    for i in range(k):
        t = (i+.5)/k
        craft.rope(m, [V(math.cos(a), math.sin(a), 0)*(H(t)+.003*math.sin(9*a+i*2.4))+Z*h*t for a in ring], h/k*.58, REED, "rope", sides=4, tail=False, col=(.94 if i % 4 else .58)*R.uniform(.92, 1.05))
    craft.rope(m, [V(math.cos(a), math.sin(a), 0)*(H(1)-.008)+Z*(h+.010) for a in ring], .024, REED, "rope", sides=6, tail=False, col=.95)
    for s in (0, math.pi):
        craft.rope(m, [V(math.cos(s+b), math.sin(s+b), 0)*(r+.01)+Z*(h+.012+.085*math.cos(b/.34*1.57)) for b in np.linspace(-.34, .34, 7)], .015, REED, "rope", sides=6, tail=False, col=.9)
    g = np.random.default_rng([29, abs(int(seed))])
    p = g.uniform(0, 6, 4)
    F = lambda x, y: h*(.70+.34*(math.hypot(x, y)/r)**2.5)+.020*math.sin(13*x+p[0])*math.cos(11*y+p[1])+.012*math.sin(29*x+p[2])*math.sin(27*y+p[3])
    A, Q = np.linspace(0, math.tau, 27), np.linspace(0, .97, 8)
    G = np.array([[V(q*r*math.cos(a), q*r*math.sin(a), F(q*r*math.cos(a), q*r*math.sin(a))) for a in A] for q in Q])
    m.grid(REED.mat, G, np.stack([G[..., 0]*.6, float(np.mean([REED.v("bark", .1), REED.v("bark", .9)]))+G[..., 1]*.06], -1), np.array([.17, .18, .08])*np.ones(3), True, flip=True)
    v = [float(REED.v("bark", t)) for t in (.3, .5)]
    for i in range(560):          # threads of it, arched, each lying over others
        a, q = g.uniform(0, 6.3), r*.97*math.sqrt(g.random())
        x, y = q*math.cos(a), q*math.sin(a)
        b, L, w = g.uniform(0, 6.3), g.uniform(.035, .095), g.uniform(.0016, .0036)
        e, s = V(math.cos(b), math.sin(b), 0), V(-math.sin(b), math.cos(b), 0)*w
        o = V(x, y, F(x, y))
        mid, end = o+e*L*.5+Z*g.uniform(.008, .030), o+e*L
        end[2] = F(*(end[:2]*min(1, .96*r/max(np.hypot(*end[:2]), 1e-6))))+g.uniform(-.004, .012)
        c = np.array([(.50, .52, .20), (.36, .40, .16), (.66, .60, .30), (.28, .32, .13), (.56, .42, .22)][int(g.integers(5))])*g.uniform(.65, 1.25)
        m.tris(REED.mat, [o-s, o+s, mid+s, o-s, mid+s, mid-s, mid-s, mid+s, end], [(0, v[0]), (0, v[1]), (.03, v[1]), (0, v[0]), (.03, v[1]), (.03, v[0]), (.03, v[0]), (.03, v[1]), (.06, v[0])], np.array([c*.55]*2+[c]+[c*.55]+[c]*2+[c]*2+[c*1.15]), np.array([Z]*9))
    L = 11          # shells on their cord along its front
    for i in range(L):
        a = -2.55+i*.205
        z = h*.62-.040*math.sin(i/(L-1)*math.pi)
        o = V(math.cos(a), math.sin(a), .1)
        hang.scallop(m, V(math.cos(a), math.sin(a), 0)*(r+.020)+Z*(z-.022), o, R.uniform(.024, .031), R.uniform(.92, 1.1), 5, R.uniform(-.25, .25)+math.pi)
    craft.rope(m, [V(math.cos(a), math.sin(a), 0)*(r+.016)+Z*(h*.62-.040*math.sin(max(0, min(1, (a+2.55)/2.05))*math.pi)+.010) for a in np.linspace(-2.75, -.30, 13)], .0045, REED, sides=3, tail=False)
    m.solid((0, 0, h/2), (r*1.8, r*1.8, h))
    return m

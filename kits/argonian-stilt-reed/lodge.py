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
import riverside
import weave
from lite import drape, netting
from stock import *  # noqa: F403
from stock import BEAST, CLAY, COAL, DARK, IRON, REED, RIVER, WOOD, YARN, Mesh, V, Z, chance, cover, craft, math, np, unit, works

MUD = "SrMud"
NET = netting.stock("SrNet")
SOOTED = craft.Stock(CLAY, dict(all=(.05, .45)), 4., "stone")
BROWN = np.array([.58, .52, .44])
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
    """A net bed along x: posts with a deep binding, a fan of cords from each to a bar that spreads the net, the net bellied, and a sack flung over it. cloth: coarse, a fringed blanket of thick yarn in place of it."""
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
    N = netted(m, S, 11, 5, .0070, (.84, .74, .56), seed=seed)
    for v in (0, 1):
        craft.rope(m, [S(u, v) for u in np.linspace(0, 1, 11)], .012, REED, sides=5, tail=False, col=.85)
    for s, u in ((-1, 0), (1, 1)):
        e = [S(u, 0), S(u, 1)]
        bar = (e[0]+e[1])/2
        works.pole(m, V(bar[0], -w*.5-.05, bar[2]+.005), V(bar[0], w*.5+.05, bar[2]+.005), .017, who.wood, seed=3+s, sides=7, col=np.array([1., .78, .58]), taper=1.)
        ring = V(s*(l/2-.075), 0, top-.03)
        for k in range(9):          # the fan
            y = (k/8-.5)*w*.96
            p = V(bar[0], y, bar[2])
            craft.rope(m, [p-V(s*.03, 0, .006), p+V(s*.012, 0, .018), (p+ring)/2+V(0, 0, -.018+R.uniform(-.008, .008)), ring+V(0, y*.05, 0)], .0068, REED, sides=3, tail=False, col=R.uniform(.72, 1.))
        craft.rope(m, [ring-V(s*.02, 0, .03), ring+V(0, .016, 0), ring+V(s*.05, .06, .04), V(s*(l/2+.07), 0, top+.03), ring+V(s*.05, -.06, .04), ring+V(0, -.016, 0), ring-V(s*.02, 0, .03)], .012, REED, sides=5, tail=False, col=.9)
        craft.bind(m, ring-V(s*.03, 0, .012), unit(ring-bar), .017, 4, REED, .007, sides=7, col=.9)
    if cloth == "coarse":          # a blanket of thick coarse yarn, folded double and thrown in, one end of it out over the near side with its fringe
        def face(x, y):
            y0 = -w*.5*.84
            q = S(.5+x/(2*xb), .5+max(y, y0)/(w*.84))
            e = max(0., y0-y)
            return V(x, q[1]-.030*min(1, e/.04)-.012*math.sin(9*x)*min(1, e*6), q[2]+.034+.026*(1+math.sin(15*x+8*y+2*math.sin(5*y+1)))*(1-.5*min(1, e/.1))-e*.96)
        for k, (size, at_, turn, c) in enumerate((((1.0, .78), (-.04, -.13), .10, (.42, .36, .29)), ((.60, .46), (.12, -.05), .34, (.37, .31, .25)))):
            drape.throw(m, lambda x, y: face(x+at_[0], y+at_[1])+Z*(.014*k), YARN, size, c, turn, "sacking", seed+3*k, .014, [(.06, .11, np.array(c)*.45), (.15, .18, np.array(c)*.5), (.84, .90, np.array(c)*.45)], .016, .085, (22, 15) if not k else (14, 11))
    elif cloth:          # thrown in: sacking that has slumped into the belly in thick folds, with one end of it hung out over the near side
        heap = weave.creases(R, 1.0, .6, 17, .085, .050)
        p_, q_ = R.uniform(0, 6), R.uniform(0, 6)
        y0 = -w*.5*.84
        G = []
        for a in np.linspace(-1, 1, 23):
            row = []
            far = .20+.05*math.sin(3*a+p_)+.012*math.sin(8*a)
            tongue = .22*math.exp(-((a+.22)/.58)**4)*(1+.16*math.sin(7*a+q_))
            near = abs(y0)-.05+.03*math.sin(6*a+q_) if tongue < .03 else abs(y0)+tongue
            for b in np.linspace(0, 1, 18):
                s_ = far-(far+near)*b
                x = a*.52*(1+.12*math.sin(5*b+p_))+.02*math.sin(9*b+q_)
                over = max(0., y0-s_)
                y = max(s_, y0)
                s = S(.5+x/(2*xb), .5+y/(w*.84))
                fold = heap(x, y)+.016*(1+math.sin(15*a+4*b+p_))*(.4+.6*b)
                turn = min(1, over/.05)
                row.append(V(x+.05*over*math.sin(5*a), s[1]-turn*(.026+.018*math.sin(13*a+p_)), s[2]+.050+fold*(1-.45*turn)+.014*math.sin(math.pi*min(1, over/.05))-max(0, over-.03)))
            G.append(row)
        weave.cloth(m, np.array(G), np.array([.50, .40, .29]), "cane", 1.5, .016, None, out=(0, 0, 1), under=None)
    m.solid((0, 0, .45), (l*.62, w*.8, .14))
    return m


def netframe(w=1.4, h=1.35, seed=0, lean=.30, twine=.0042, mesh=.090, col=(.44, .37, .28)):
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
    hang_ = lambda u: .07*abs(math.sin(3*math.pi*u))+.16*math.sin(math.pi*u)          # held at four places along its head, and slack between them
    S = lambda u, v: P((2*u-1)*b*(1-.20*math.sin(math.pi*v)), h-.04-hang_(u)*(1-.5*v)-(h-.46)*v**.92-.14*math.sin(math.pi*u)*v)+V(0, -.03+.09*math.sin(math.pi*u)*math.sin(math.pi*v)+.022*math.sin(11*u+5*v), 0)
    o = unit(V(0, -h, -lean))
    q = netting.slung(Mesh(), [P(-b, h-.03)-V(0, .03, 0), P(-b*.30, h-.05)-V(0, .035, 0), P(b*.38, h-.04)-V(0, .035, 0), P(b, h-.03)-V(0, .03, 0)], NET, h-.30, slack=1.35, seed=seed, wall=(P(0, h)-V(0, .03, 0), o), cell=.095, two=False)
    f = np.linspace(0, 1, len(q))[:, None]**1.3          # its sides made fast to the poles all the way down, its foot let hang
    for s in (0, -1):
        side = np.array([P((1 if s else -1)*b*(1-.10*abs(math.sin(2.5*math.pi*t))-.10*t), h-.03-(h-.24)*t) for t in np.linspace(0, 1, len(q))])-V(0, .03, 0)
        k = np.linspace(1, 0, q.shape[1]) if s == 0 else np.linspace(0, 1, q.shape[1])
        q = q+(side-q[:, s])[:, None]*(k**1.6)[None, :, None]
    a_, b_ = (round((n-1)*.095/mesh)+1 for n in q.shape[:2])          # its twine itself: across a room a sheet of it thins out to specks
    i_, j_ = np.linspace(0, q.shape[0]-1, a_), np.linspace(0, q.shape[1]-1, b_)
    f_ = np.stack([[np.interp(j_, np.arange(q.shape[1]), r) for r in q[..., k]] for k in range(3)], -1)
    f_ = np.stack([np.stack([np.interp(i_, np.arange(q.shape[0]), c) for c in f_[..., k].T], -1) for k in range(3)], -1)
    netting.cords(m, f_, REED, twine, col, False)
    for e in (q[0], q[-1]):
        craft.rope(m, list(e[::2])+[e[-1]], .007, REED, sides=4, tail=False, col=.8)
    S = lambda u, v: q[int(round(v*(len(q)-1))), int(round(u*(q.shape[1]-1)))]
    for s in (0, 1):          # laced to the frame
        Q = []
        for k in range(15):
            v = k/14
            Q.append(S(s, v) if k % 2 else P((2*s-1)*(w/2+.020), S(s, v)[2])+V(0, -.020, 0))
        craft.rope(m, Q, .0045, REED, sides=3, tail=False, col=.85)
    Q = []
    for k in range(21):
        u = k/20
        Q.append(S(u, 0) if k % 2 else P((2*u-1)*b, h+.03 if k % 4 == 0 else h-.02-hang_(u)*.5)+V(0, -.018, 0))
    craft.rope(m, Q, .0045, REED, sides=3, tail=False, col=.85)
    return m


def mud(w=1.4, d=2.6, seed=0, high=.018, wet=(-.3, 0.), step=.050, feet=9, mats=(), away=4, crumbs=620):
    """River mud on a boarded floor at z = 0: a height field that goes under the boards where it ends, so its edge is as ragged as its surface; lumps in it, feet, the drag of something hauled out,
    black where it is wet and grey-brown where it has dried. mats: (x, y, w, d, turn) of what was laid in it: it is pressed level there and stands up along their edges.
    away: how many prints of a clawed foot go off it over the boards. crumbs: what has dried and flaked at its edge, so that it thins out to nothing and has no rim.
    step: of its net. About 2 (w d)/step^2 triangles at most."""
    m = Mesh()
    g = np.random.default_rng([23, abs(int(seed))])
    nx, ny = max(6, round(w*1.1/step)), max(6, round(d*1.1/step))
    x, y = np.linspace(-.55*w, .55*w, nx+1), np.linspace(-.55*d, .55*d, ny+1)
    X, Y = np.meshgrid(x, y, indexing="ij")

    def waves(lo, hi, k):
        t = np.zeros_like(X)
        for _ in range(k):
            a, f, p = g.uniform(0, 6.3), g.uniform(lo, hi), g.uniform(0, 6.3)
            t += np.sin((X*math.cos(a)+Y*math.sin(a))*f+p)
        return t/math.sqrt(k)
    far = (np.abs(2*X/w)**2.4+np.abs(2*Y/d)**2.4)**(1/2.4)
    edge = 1-far+.20*waves(3, 8, 5)+.12*waves(10, 26, 7)
    body = np.clip(edge/.75, -1, 1)
    H = high*(np.where(body > 0, np.abs(body)**.7, body*.8)*(.62+.22*waves(5, 14, 5)))+.0030*waves(20, 46, 9)*(body > -.1)-.0035
    H = np.where(edge > .10, np.maximum(H, .0085+.004*np.clip((edge-.10)/.3, 0, 1)), H)          # closed but for its edge: where boards show through they cut it into tiles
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
    tone = np.clip(1.02-.52*damp-.26*np.clip(-ridge, 0, 1)+.16*np.clip(ridge, 0, 1)+.10*waves(4, 12, 4)-.40*np.clip(.5-H/high, 0, 1)*(edge > .45), .22, 1.3)
    C = (tone*(1+1.1*np.clip(1-edge/.45, 0, 1)**1.3))[..., None]*(BROWN*(1-.5*np.clip(1-edge/.45, 0, 1)[..., None])+.5*np.clip(1-edge/.45, 0, 1)[..., None]*np.array([.50, .50, .50]))          # dry and pale where it is a film, near the boards' own tone, so that it has no outline
    P = np.stack([X, Y, H], -1)
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    UV = np.stack([X/4+.13*seed, Y/4], -1)
    i, j = np.nonzero(np.maximum.reduce([H[:-1, :-1], H[1:, :-1], H[1:, 1:], H[:-1, 1:]]) > .0005)
    A, B, D, E = (i, j), (i+1, j), (i+1, j+1), (i, j+1)
    take = lambda F: np.stack([F[q] for t in ((A, B, D), (A, D, E)) for q in t], 1).reshape(-1, 3, F.shape[-1])
    m.tris(MUD, take(P), take(UV), take(C), take(N))
    lie = lambda x_, y_: float(edge[int(np.clip(round((x_/w+.55)/1.1*nx), 0, nx)), int(np.clip(round((y_/d+.55)/1.1*ny), 0, ny))])

    def fleck(p, r, k, n=5, tall=.0016):          # a dried scab of it, flat on the board
        a = np.sort(g.uniform(0, 6.283, n))
        q = np.array([V(p[0]+r*math.cos(b)*g.uniform(.6, 1.2), p[1]+r*math.sin(b)*g.uniform(.6, 1.2), tall) for b in a])
        u0 = g.uniform(0, 1, 2)
        for i_ in range(1, n-1):
            T_ = q[[0, i_, i_+1]]
            m.tris(MUD, T_, T_[:, :2]/4+u0, BROWN*k, np.array([Z]*3))
    for _ in range(crumbs*4):
        x_, y_ = g.uniform(-.68, .68)*w, g.uniform(-.68, .68)*d
        e_ = lie(x_, y_) if abs(x_) < .55*w and abs(y_) < .55*d else -.5
        if e_ > .05 or g.random() > math.exp(-abs(e_-.02)/.11):
            continue
        crumbs -= 1
        fleck((x_, y_), g.uniform(.005, .030)*math.exp(e_*1.2), g.uniform(.45, .85), int(g.integers(3, 6)))
        if crumbs <= 0:
            break
    for i_ in range(away):          # it went off over the boards on someone's feet
        a = (-.6, .5, 2.6, 3.7)[i_ % 4]+g.normal(0, .2)
        p = np.array([math.cos(a)*w*(.50+.12*(i_//4)), math.sin(a)*d*(.48+.10*(i_//4))])
        t_ = a+g.normal(0, .25)
        f_ = lambda u_, v_: (p[0]+u_*math.cos(t_)-v_*math.sin(t_), p[1]+u_*math.sin(t_)+v_*math.cos(t_))
        for u_, v_, r_ in ((0, 0, .040), (.11, .01, .050), (.10, -.03, .034), (.19, .045, .019), (.205, .005, .020), (.19, -.038, .018), (.235, .050, .010), (.252, .005, .010), (.232, -.045, .009)):
            fleck(f_(u_, v_), r_, g.uniform(.40, .62), 8)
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
    curl = lambda u, t: .13*max(0, 1-math.hypot((1-u)*w, (1-t)*h)/.26)**1.6+.08*max(0, 1-math.hypot(u*w, t*h)/.22)**1.6+.022*max(0, 1-min(u*w, (1-u)*w, t*h, (1-t)*h)/.045)
    G = np.array([[V((u-.5)*w, -.020-.008*math.sin(7*u+4*t+seed)-.007*math.sin(13*t+3*u)-curl(u, t), up+(.5-t)*h) for u in U] for t in T])
    uv = np.array([[(u, 1-.70*t) for u in U] for t in T])
    c = np.array([[1.-.35*min(1., curl(u, t)/.05) for u in U] for t in T])[..., None]*np.ones(3)
    f = bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[1] > 0)
    m.grid("SrChart", G, uv, c, True, flip=f)
    m.grid("SrChart", G+V(0, .004, 0), uv, c*.45, True, back=not f, flip=f)
    edge = [*[(u, 0.) for u in U], *[(1., t) for t in T[1:]], *[(u, 1.) for u in U[::-1][1:]], *[(0., t) for t in T[::-1][1:]]]          # its rim: thick old skin, rolled on itself by the damp
    i_ = lambda u, t: G[int(round(t*(len(T)-1))), int(round(u*(len(U)-1)))]
    R = chance(("chart", seed))
    P = [i_(u, t)+V((.5-u)*.012, -.004-.006*R.random(), (t-.5)*.012) for u, t in edge]
    for a, b in ((0, 14), (14, 24), (24, 38), (38, 48)):
        for q0, q1, r in ((a, (a+b)//2+1, R.uniform(.012, .016)), ((a+b)//2, b, R.uniform(.010, .018))):
            craft.rope(m, P[q0:q1+1], r, BEAST, "scraped", sides=6, tail=False, col=np.array([.62, .54, .44])*R.uniform(.85, 1.1))
    for u, t in ((.045, .06), (.95, .05), (.06, .93), (.5, .035), (.55, .955)):
        craft.turned(m, V((u-.5)*w, -.018, up+(.5-t)*h), (0, -1, 0), [(0, .012), (.018, .014), (.024, .003)], craft.Stock(WOOD.mat, WOOD.rows, 2., "stone"), "end", sides=7, col=(.55, .40, .28))
    return m


def hanks(w=1.2, n=7, seed=0, long=(.34, .62), up=0., sinkers=0, thick=1., segments=12):
    """A rail of pegs, and on them what a river house has most of: lines made up in hanks, tarred and bare, thick and thin, close enough to touch. sinkers: how many carry a lead."""
    m = Mesh()
    R = chance(("hanks", seed))
    craft.member(m, (-w/2, -.018, up), (w/2, -.018, up), .085, .032, WOOD, "board1", up=(0, -1, 0), col=.72)
    for i in range(n):
        x = -w/2+w*(i+.5)/n
        craft.turned(m, V(x, -.02, up), (0, -1, .22), [(0, .012), (.095, .010), (.10, .003)], WOOD, "beam0", sides=6, col=.8)
        L, t = R.uniform(*long), R.choice((.0032, .0042, .0042, .0055, .0075))*thick
        c = np.array(R.choice(((.95, .80, .56), (.72, .58, .40), (.46, .36, .28), (.86, .66, .44))))*R.uniform(.8, 1.05)
        if thick != 1:          # stout lines are new ones, pale
            c = np.array([1.05, 1., .88])*(.72+.28*(i % 3)/2)
        hang.loop(m, V(x, -.040, up+.006), L, min(w/n*.46, .075), 5 if t < .008 else 4, t, c, seed*11+i, True, R.uniform(.05, .22), segments)
        if i < sinkers:
            q = V(x+R.uniform(-.02, .02), -.085, up-L-R.uniform(.08, .16))
            craft.rope(m, [V(x, -.085, up-L*.8), q], .0035, REED, sides=3, tail=False)
            craft.turned(m, q+Z*.012, -Z, [(0, .005*thick), (.014*thick, .012*thick), (.060*thick, .021*thick), (.082*thick, .018*thick), (.090*thick, .003)], IRON, "plate", sides=9, col=(.50, .54, .60))
    return m


def blanket(l=2.4, w=1.4, part=.78, over=.42, seed=0, bands=((.66, .25, .15), (.82, .55, .24), (.74, .36, .18), (.50, .17, .13), (.88, .66, .34)), col=1., fold=.20, posts=None, rumple=1.):
    """A bed's blanket woven in many narrow bands across it, no two of a width, down to the rail on both its sides and turned back on itself at the head, where its own rolled edge shows and nothing
    else. posts=(how far from the foot, how far in from the sides) lets the foot of it down between the bed's two foot posts, which it would otherwise grow through. The top of the bed is z = 0, its head at
    +x. rumple: how deep it is creased, 1 for a bed made.
    About 2,300 triangles."""
    m = Mesh()
    R = chance(("banded", seed))
    x0, x1 = -l/2, -l/2+l*part
    cut, tone, k = [x0], [], 0
    while cut[-1] < x1-.02:
        cut.append(min(x1, cut[-1]+R.choice((.018, .025, .035, .05, .05, .07, .10))))
        tone.append(np.array(bands[k % len(bands)])*col*R.uniform(.86, 1.10))
        k += R.choice((1, 1, 2, 3))
    heap = weave.creases(R, l*.8, w*.8, 9 if rumple <= 1 else 16, .020*rumple, .07)
    p_ = [R.uniform(0, 6.3) for _ in range(4)]
    ys = [(-w/2, over), (-w/2, over*.78), (-w/2, over*.55), (-w/2, over*.30), (-w/2, .07), (-w/2, .012)]+[(y, 0.) for y in np.linspace(-w/2+.035, w/2-.035, 9)]+[(w/2, .012), (w/2, .07), (w/2, over*.4), (w/2, over)]
    va, vb = float(YARN.v("wool", .06)), float(YARN.v("wool", .94))
    xp = x0+posts[0] if posts else x0
    between = [(y, 0.) for y in np.linspace(-w/2+posts[1], w/2-posts[1], 8)] if posts else ys[4:-3]
    if posts:
        i = next(i for i, c in enumerate(cut) if c > xp)
        cut.insert(i, xp)
        tone.insert(i, tone[i-1])

    ys_ = ys

    def at(x, y, f, up):
        if not f:
            return V(x, y, .012+up+max(0, heap(x, y))+.045*math.exp(-(y/(.26*w))**2)*(.6+.4*math.sin(2.2*x+1)))
        s = 1 if y > 0 else -1
        t = min(1, f/over)
        wave = (.030*math.sin(11*x+p_[0])+.016*math.sin(23*x+p_[1]))*t**.8
        return V(x+.012*t*math.sin(9*x+p_[2]), s*(w/2+.012+up*.8+.020*t+wave), .006+up*.4-f*(1+.07*math.sin(5*x+p_[3])+.03*math.sin(13*x+p_[0])))

    def sheet(xa, xb, c, up):
        ys = between if posts and xb < xp+1e-6 else ys_
        run = np.r_[0, np.cumsum([math.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(ys, ys[1:])])]+(posts[1]+over if ys is between else 0)
        G = np.array([[at(x, y, f, up) for y, f in ys] for x in (xa, xb)])
        q = np.array([[((xa if r == 0 else xb)/YARN.metres+.1, va+(vb-va)*(abs((s/.52) % 2-1))) for s in run] for r in (0, 1)])
        lit = np.array([[(.60 if f > over*.9 else .78+.16*math.cos(11*x+p_[0]) if f > .02 else 1.) for y, f in ys] for x in (xa, xb)])[..., None]*c
        N = []
        for x in (xa, xb):
            e = 6e-3
            row = []
            for i, (y, f) in enumerate(ys):
                a, b = ys[max(0, i-1)], ys[min(len(ys)-1, i+1)]
                row.append(unit(np.cross(at(x+e, y, f, up)-at(x-e, y, f, up), at(x, *b, up)-at(x, *a, up))))
            N.append(row)
        N = np.array(N)
        for i in range(len(ys)-1):
            for T in (((0, i), (1, i), (1, i+1)), ((0, i), (1, i+1), (0, i+1))):
                m.tris(YARN.mat, np.array([G[a] for a in T]), np.array([q[a] for a in T]), np.array([lit[a] for a in T]), np.array([N[a] for a in T]))
    for a, b, c in zip(cut, cut[1:], tone):
        n = max(1, round((b-a)/.055))
        for i in range(n):
            sheet(a+(b-a)*i/n, a+(b-a)*(i+1)/n, c, 0.)
    back = [(a, b, c) for a, b, c in zip(cut, cut[1:], tone) if b > x1-fold]          # turned back: the same bands again, over themselves
    for a, b, c in back:
        a = max(a, x1-fold)
        sheet(a, b, c*.92, .020)
    for x, r, c, u_ in ((x1, .016, tone[-1]*.95, .010), (x1-fold, .009, back[0][2]*.80, .016)):          # the bend at the head, and the hem that lies on the blanket
        craft.rope(m, [at(x, y, f*1.0, u_) for y, f in ys], r, YARN, "wool", sides=6, tail=False, col=c)
    for s in (0, -1):          # a hem along both its long feet, and the threads that have come out of it
        P = [at(x, *ys[s], 0.) for x in np.linspace(xp, x1, 41)]
        if posts:          # round the post, and in to the foot
            P = [at(x0, *between[s], 0.), at(xp, *between[s], 0.)]+[at(xp, *e, 0.) for e in (ys_[6:1:-1] if s == 0 else ys_[14:18])]+P
        craft.rope(m, P, .007, YARN, "wool", sides=4, tail=False, col=np.array(bands[0])*.80*col)
        for q in P[-41:] if s == 0 else ():
            craft.rope(m, [q, q-Z*R.uniform(.012, .035)+V(R.uniform(-.01, .01), 0, 0)], .0022, YARN, "wool", sides=3, tail=False, col=np.array(bands[1])*.9)
    E = [at(x0, y, f, 0.) for y, f in between]          # and down over the foot of the bed
    G = np.array([E, [q+V(-.030, 0, -.05) for q in E], [q+V(-.034, 0, -.20) for q in E]])
    m.grid(YARN.mat, G, np.array([[((i*.1)/YARN.metres, va+(vb-va)*.1*(j % 9)) for j in range(len(E))] for i in range(3)]), tone[0]*.85, True, flip=bool(np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[0] > 0))
    return m


def rug(w=1.9, l=1.25, seed=0, ground=(.88, .44, .29), figure=(.40, .60, .52), cell=.042):
    """A flat-woven rug: a warm ground in thick ribs, a band in the second colour inside each long edge, a row of stepped lozenges down the middle, worn paler where it is trodden, its corners a little
    up off the floor, a fringe of its warp at both ends and threads out of its long sides. About 4,000 triangles."""
    m = Mesh()
    R = chance(("rug", seed))
    nx, ny = round(w/cell), round(l/cell)
    dx, dy = w/nx, l/ny
    each = nx/5
    va, vb = float(YARN.v("wool", .06)), float(YARN.v("wool", .94))
    p_ = R.uniform(0, 6)
    lie = lambda x, y: .007+.004*(1+math.sin(3.1*x+p_)*math.sin(4.3*y+1))+.030*max(0, abs(2*x/w)-.72)*max(0, abs(2*y/l)-.66)*14*(.5+.5*math.sin(2*x+3*y+p_))
    side = lambda x: .010*math.sin(5*x+p_)
    for j in range(ny):
        e = min(j, ny-1-j)
        row = []
        for i in range(nx):
            a, b = abs((i+.5) % each-each/2), abs(j+.5-ny/2)
            row.append(1 if e in (3, 4) or 1.2 < a*1.0+b*1.3 < 4.6 and ny*.5-abs(b) > 6 else 2 if e == 6 or a+b*1.3 <= 1.2 else 0)
        for h_ in (0, 1):          # two ribs to a cell
            y0, y1 = -l/2+(j+h_*.5)*dy, -l/2+(j+h_*.5+.5)*dy
            i, tone = 0, R.uniform(.84, 1.10)
            while i < nx:
                n = i
                while n < nx and row[n] == row[i] and n-i < 7:
                    n += 1
                c = np.array((ground, figure, (.70, .30, .20))[row[i]])*tone*R.uniform(.95, 1.05)*(1+.10*math.exp(-((j/ny-.5)/.3)**2))
                xa, xb = -w/2+i*dx, -w/2+n*dx
                P = np.array([[V(x, y+side(x), lie(x, y)+z) for x in (xa, xb)] for y, z in ((y0, 0), ((y0+y1)/2, .008), (y1, 0))])
                f, g = .13*(j % 7)+.37*h_, va+(vb-va)*((j*.31+h_*.17) % .8)
                m.grid(YARN.mat, P, np.array([[(xa/YARN.metres+f, v), (xb/YARN.metres+f, v)] for v in (g, g+(vb-va)*.1, g+(vb-va)*.2)]), np.array([.62, 1.08, .62])[:, None, None]*np.ones((3, 2, 3))*c, True)
                i = n
    for s in (-1, 1):
        craft.rope(m, [V(x, s*l/2+side(x), lie(x, s*l/2)) for x in np.linspace(-w/2, w/2, 9)], .009, YARN, "wool", sides=4, tail=False, col=np.array(ground)*.72)
        for k in range(round(l/.024)):          # the warp, in twists
            y = -l/2+.012+.024*k
            a, L = R.uniform(-.35, .35), R.uniform(.07, .125)
            z = lie(s*w/2, y)
            craft.rope(m, [V(s*(w/2-.01), y, z+.004), V(s*(w/2+L*.5), y+a*L*.35, z*.6+.003), V(s*(w/2+L), y+a*L, .004)], .0052, YARN, "wool", sides=3, tail=False, col=np.array((.90, .62, .42))*R.uniform(.65, 1.05))
        for k in range(round(w/.05)):
            x = -w/2+.05*(k+R.random())
            craft.rope(m, [V(x, s*(l/2-.004)+side(x), lie(x, s*l/2)), V(x+R.uniform(-.02, .02), s*(l/2+R.uniform(.012, .035))+side(x), .004)], .0026, YARN, "wool", sides=3, tail=False, col=np.array(ground)*R.uniform(.6, 1.))
    return m


def canemat(w=1.4, l=.85, seed=0, cane=.0098, col=(1., .92, .74), curl=.05, lost=.008):
    """A floor mat of split canes laid side by side across it (along y), held by twists of cord: every cane its own thickness, tone and length, so that both its long edges are ragged; some lost,
    some broken short, one corner and one end curled up. z = 0 is the floor. 8 triangles a cane and 4 for its ends."""
    m = Mesh()
    R = chance(("canemat", seed))
    p_, q_ = R.uniform(0, 6), R.uniform(0, 6)
    top = lambda x, y: .004+.003*(1+math.sin(4*x+p_)*math.sin(5*y+q_))+curl*(max(0, (2*x/w-.70)/.30)**2*(.55+.45*math.sin(3*y+p_))+1.2*max(0, -2*x/w-.5)**2*max(0, 2*y/l-.4)**2*4)
    n = round(w/cane)
    v = [float(REED.v("bark", k)) for k in (.05, .5, .95)]
    for i in range(n):
        if R.random() < lost:
            continue
        x, r = -w/2+(i+.5)*w/n+.010*math.sin(p_), cane*R.uniform(.47, .62)
        a, b = -l/2-R.uniform(-.014, .050), l/2+R.uniform(-.014, .050)
        if R.random() < .05:
            a += R.uniform(.05, .3)*l
        t = np.array(col)*R.uniform(.52, 1.12)*np.array([1, R.uniform(.93, 1.02), R.uniform(.82, 1.)])
        bow = R.uniform(-.006, .006)
        Y = (a, a*.5+b*.5+R.uniform(-.1, .1), b)
        G = np.array([[V(x+bow*(1-(2*y/l)**2)+e*r, y, top(x, y)+h*r) for e, h in ((-1, .0), (0, 1.15), (1, .0))] for y in Y])
        f = R.random()
        m.grid(REED.mat, G, np.array([[(f+y/REED.metres, k) for k in v] for y in Y]), np.array([.38, 1.1, .38])[None, :, None]*np.ones((3, 3, 3))*t, True, flip=True)
        for y, s in ((a, 0), (b, 2)):          # its cut end
            T = G[s] if s else G[s][::-1]
            m.tris(REED.mat, T, [(0, v[1])]*3, t*.55)
    c_ = max(5, round(l/.105))
    for y in ((i+.5)/c_*l-l/2 for i in range(c_)):          # the weft that holds them: over and under, two strands
        for s in (0, 1):
            craft.rope(m, [V(x, y+.004*(1 if k % 2 else -1)*(1 if s else -1), top(x, y)+(.011 if (k+s) % 2 else .004)) for k, x in enumerate(np.linspace(-w/2, w/2, 2*round(w/.11)+1))], .0042, REED, sides=3, tail=False, col=(.80, .66, .44))
    for k in range(round(l/.03)):          # and its two ends, unravelled
        for s in (-1, 1):
            if R.random() < .55:
                y = -l/2+.03*(k+R.random())
                e = R.uniform(-.5, .5)
                L = R.uniform(.03, .09)
                craft.rope(m, [V(s*(w/2-.01), y, top(s*w/2, y)+.004), V(s*(w/2+L), y+e*L, top(s*w/2, y)*.8+.003)], .0026, REED, "bark", sides=3, tail=False, col=np.array(col)*R.uniform(.5, 1.))
    return m


def netwall(w=.9, h=1.0, seed=0, top=1.95, twine=0., mesh=.085, col=(.92, .78, .56)):
    """A net slung on pegs against a wall: floats along its head rope, its meshes drawn long by their own weight, its foot in folds. gear.netwall with its knots seen."""
    m = Mesh()
    R = chance(("netwall", seed))
    head = lambda u: V((u-.5)*w, -.10, top-.05*abs(math.sin(2*math.pi*u)))
    if twine:          # its twine itself, in lozenges a hand can go through: what is seen from across a room
        P = netting.slung(Mesh(), [head(0), head(.5), head(1)], NET, h*.95, REED, slack=1.22, seed=seed, wall=(V(0, -.045, 0), V(0, -1, 0)), cell=mesh, dense=1.5)
        netting.cords(m, P, REED, twine, col, True)
        craft.rope(m, [p-V(0, .004, 0) for p in P[0]], .009, REED, sides=5, tail=False, col=.95)
        craft.rope(m, list(P[-1]), .006, REED, sides=4, tail=False, col=.8)
    else:
        netting.slung(m, [head(0), head(.5), head(1)], NET, h*.95, REED, slack=1.35, col=(.86, .76, .58), seed=seed, wall=(V(0, -.035, 0), V(0, -1, 0)), cell=.075, dense=1.5)
    for k in range(3):
        craft.turned(m, head(k/2)+V(0, .10, .0), (0, -1, .2), [(0, .016), (.13, .014), (.135, .003)], WOOD, "beam0", sides=7, col=.75)
    for k in range(5):
        riverside.cork(m, head((k+.5)/5)+V(-.030, -.012, -.004), V(1, R.uniform(-.2, .2), 0), .060, .030, R.uniform(.7, 1.), k)
    return m


def _plate(m, a, b, z0, z1, y, col, thick=.012, rivets=True, sheet=(IRON, "plate")):
    """An iron plate on a face that looks to -y, its edge turned, rivets at its corners."""
    craft.member(m, V((a+b)/2, y, z0), V((a+b)/2, y, z1), b-a, thick, *sheet, arris=.003, up=(0, -1, 0), col=col)
    if rivets:
        for x in (a+.014, b-.014):
            for z in (z0+.014, z1-.014):
                fittings.rivet(m, V(x, y-thick/2, z), V(0, -1, 0), .0065)


def parted(make, mats):
    """One thing in two models, where it is over what one may cost: (all of it but those sheets, those sheets alone). make(): the whole of it."""
    def rest():
        m = make()
        for k in mats:
            m.parts.pop(k, None)
        return m

    def own():
        m, o = make(), Mesh()
        o.parts = {k: v for k, v in m.parts.items() if k in mats}
        return o
    return rest, own


def range_(w=.85, d=.58, h=.70, pipe_=3.1, bend=(0, -.15), seed=0, kind="burner"):
    """A cook's range: old bricks laid on three sides, an iron front with a fire door over an ash door, each on two hinges with its latch, a thick hob with two ringed lids, a low brick back, and the
    pipe out of it. What burns is seen through the slots of the fire door. `fires` as fittings.stove gives them."""
    m = Mesh()
    R = chance(("range", seed))
    y0, black = -d/2, np.array([.20, .235, .275])          # blacked iron: the sheet's own rust is brown, and this takes it out
    brick = [np.array(c) for c in ((.56, .46, .46), (.44, .40, .42), (.66, .54, .52), (.34, .33, .36), (.58, .53, .52), (.24, .24, .27), (.50, .39, .38))]          # old, each its own, and greyed by lime and smoke
    brick = [c*np.array([.88, .76, .72]) for c in brick]
    m.box("SrClay", (0, 0, 0), (w+.004, d+.004, h-.01), col=(.56, .70, .88), skip="b")          # the gritty lime they are laid in, raked back
    fw = .46          # the iron front, between two piers
    iron = lambda s, z: not (abs(s-w/2) < fw/2+.01 and .08 < z < h-.05)
    sooty = lambda P: np.clip(1-.55*np.exp(-((np.abs(P[:, 0])-fw/2)/.10)**2)*(P[:, 2] > .25)-.25*(P[:, 2] < .09)-.28*(P[:, 2] > h-.12), .25, 1)[:, None]*np.ones(3)
    mason.laid(m, (-w/2, y0), (w/2, y0), 0, h, iron, .076, .218, .012, .016, sooty, seed, bed=False, tones=brick, rough=.45, worn=1.)
    for a, b, s in (((-w/2, d/2), (-w/2, y0), 1), ((w/2, y0), (w/2, d/2), 2)):
        mason.laid(m, a, b, 0, h, None, .076, .218, .012, .016, .92, seed+s, bed=False, tones=brick, rough=.45, worn=1.)
    f = y0-.012
    dull = (SOOTED, "all")          # blacked iron has no shine: the sheet that the pipe wears
    grey = np.array([.085, .125, .175])
    _plate(m, -fw/2, fw/2, .09, h-.05, f, grey*.75, .020, sheet=dull)
    for q in ((-fw/2, .09, fw/2, .09), (-fw/2, h-.05, fw/2, h-.05), (-fw/2, .09, -fw/2, h-.05), (fw/2, .09, fw/2, h-.05)):          # its frame
        craft.member(m, V(q[0], f-.014, q[1]), V(q[2], f-.014, q[3]), .030, .014, *dull, arris=.003, up=(0, -1, 0), col=grey*1.25)
    # the fire door, with the fire behind its slots
    a, b, z0, z1 = -.165, .125, .335, .565
    _plate(m, a, b, z0, z1, f-.024, grey*1.15, .026, sheet=dull)
    for q in ((a, z0, b, z0), (a, z1, b, z1), (a, z0, a, z1), (b, z0, b, z1)):          # a raised rim round the door
        craft.member(m, V(q[0], f-.040, q[1]), V(q[2], f-.040, q[3]), .018, .010, *dull, arris=.002, up=(0, -1, 0), col=grey*1.7)
    for k in range(5):
        x = a+.060+k*.043
        q = [V(x-.006, f-.0382, z0+.105), V(x+.006, f-.0382, z0+.105), V(x+.006, f-.0382, z1-.065), V(x-.006, f-.0382, z1-.065)]
        m.quad("SrEmber", *q, [(.1+.07*k, .75), (.13+.07*k, .75), (.13+.07*k, .88), (.1+.07*k, .88)], 1.)
        craft.rope(m, [q[0]-V(.002, 0, 0), q[3]-V(.002, 0, 0)], .0035, IRON, "bar", sides=3, tail=False, col=black)
    _plate(m, a+.02, b-.02, .125, .265, f-.020, grey*1.1, .022, sheet=dull)          # and the ash door
    for za, zb, l in ((z0+.045, z1-.045, a), (.155, .235, a+.02)):
        for z in (za, zb):
            craft.turned(m, V(l-.014, f-.032, z-.026), Z, [(0, .014), (.052, .014)], IRON, "bar", 8, black*3.2)
            craft.member(m, V(l-.014, f-.044, z), V(l+.17, f-.044, z), .032, .010, IRON, "strap", arris=.002, up=(0, -1, 0), col=black*3.)
            for t in (.03, .09, .15):
                fittings.rivet(m, V(l+t, f-.050, z), V(0, -1, 0), .006)
    for x, z in ((b-.030, (z0+z1)/2), (b-.050, .195)):          # a latch to each, of bent bar
        craft.rope(m, [V(x-.045, f-.044, z), V(x-.02, f-.064, z+.004), V(x+.035, f-.064, z+.002), V(x+.055, f-.040, z-.012)], .0085, IRON, "bar", sides=6, tail=False, col=black*3.)
        craft.turned(m, V(x-.045, f-.036, z), (0, -1, 0), [(0, .020), (.008, .018), (.012, .002)], IRON, "bar", 8, black*2.6)
    # the hob: one slab past the brick on three sides, lids with their rings let into it
    craft.member(m, V(-w/2-.030, -.020, h+.014), V(w/2+.030, -.020, h+.014), d+.050, .034, *dull, arris=.006, up=Z, col=grey*.95)
    for x, y, r in ((-w*.22, -.045, .130), (w*.10, -.060, .095)):
        z = h+.031
        craft.turned(m, V(x, y, z), Z, [(0, r+.022), (.006, r+.020), (.007, r+.006), (.001, r+.003), (.001, r), (.007, r-.003), (.008, r*.58), (.002, r*.56), (.002, r*.54), (.009, r*.52), (.010, .022), (.011, .002)], IRON, "plate", 20, black*1.05)
        craft.member(m, V(x-.036, y, z+.014), V(x+.036, y, z+.014), .010, .008, IRON, "bar", arris=0, col=.9)
    for x in np.linspace(-w*.40, w*.40, 5):
        fittings.rivet(m, V(x, y0-.046, h+.014), V(0, -1, 0), .007)
    craft.rope(m, [V(-w*.42, y0-.030, h-.045), V(-w*.42, y0-.085, h-.045), V(w*.42, y0-.085, h-.045), V(w*.42, y0-.030, h-.045)], .009, IRON, "bar", sides=6, tail=False, col=.8)          # a rail for cloths
    # a back of three courses, and the pipe
    t0, t1 = h+.030, h+.030+.072*3
    m.box("SrClay", (0, d/2-.055, t0), (w+.004, .096, t1-t0-.006), col=(.50, .62, .78))
    mason.laid(m, (-w/2, d/2-.100), (w/2, d/2-.100), t0, t1, None, .072, .218, .012, .016, lambda P: np.clip(.50+1.6*np.abs(P[:, 0]-w*.1), .4, .95)[:, None]*np.ones(3), seed+5, bed=False, tones=brick, rough=.45, worn=1.)
    for k in range(4):
        x = -w/2+w*(k+.5)/4
        craft.member(m, V(x-w/8+.008, d/2-.055, t1+.022), V(x+w/8-.008, d/2-.055, t1+.022), .135, .048, mason.CLAYS, "all", arris=.008, up=Z, col=brick[k % 4]*.62)
    p = V(w*.30, d*.06, h+.030)
    fittings.collar(m, p, .090, Z, .06, col=black*.8)
    top = pipe_
    P = [p, p+Z*.80, V(p[0]+bend[0], p[1]+bend[1], max(p[2]+1.0, top-.45)), V(p[0]+bend[0], p[1]+bend[1], top)]
    fittings.pipe(m, P, .085, sides=12, seed=seed, col=(.050, .078, .112), sheet=(SOOTED, "all"))          # its black skin is soot, and has no shine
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
    """Sticks for lighting, dropped by the stove: split laths with pale faces, thin crooked twigs with their bark, lying every way over one another."""
    m = Mesh()
    R = chance(("kindling", seed))
    for k in range(n):
        a = R.gauss(.2, .8) if k % 4 else R.uniform(0, 3.1)
        L, r = l*R.uniform(.35, .95), R.choice((.005, .006, .008))
        c = V(R.gauss(0, l*.22), R.gauss(0, l*.16), r+.010*(k*5//n)+.004)
        e = V(math.cos(a), math.sin(a), R.uniform(-.05, .07))*L/2
        e[2] = np.clip(e[2], -(c[2]-r), c[2])
        if k % 3 == 0:
            weave.billet(m, c-e, c+e, r*2.1, seed*50+k, np.array([1.25, .96, .66])*R.uniform(.7, 1.))
            continue
        o = V(-math.sin(a), math.cos(a), 0)
        t = np.array([.78, .60, .44])*R.uniform(.5, 1.15)
        P = [c-e, c-e*.35+o*R.gauss(0, .014), c+e*.3+o*R.gauss(0, .014), c+e+o*R.gauss(0, .010)]
        craft.rope(m, P, r, WOOD, "beam0", sides=5, tail=False, col=t)
        if R.random() < .5:
            craft.rope(m, [P[2], P[2]+e*.28+o*R.choice((-1, 1))*.030], r*.6, WOOD, "beam0", sides=4, tail=False, col=t)
    return m


def splitlogs(w=.44, long=.40, rows=3, seed=0):
    """Wood split for a stove and stacked along y: billets with a round of bark and two raw pale faces, no two of a girth, their ends not quite even, two slid off the heap. 60 triangles a log."""
    m = Mesh()
    R = chance(("splitlogs", seed))
    z = 0.
    for j in range(rows):
        x, top = -w/2+.045*j, 0.
        while x < w/2-.045*j-.05:
            r = R.uniform(.050, .074)
            c, y = V(x+r*.92, 0, z+r*.80), R.uniform(-.035, .035)
            h = long/2*R.uniform(.88, 1.08)
            weave.billet(m, c+V(R.gauss(0, .006), y-h, 0), c+V(R.gauss(0, .006), y+h, R.gauss(0, .004)), r, seed*31+j*9+int(x*90), np.array([1.55, 1.22, .86])*R.uniform(.78, 1.05))
            x, top = x+r*1.78, max(top, r*1.50)
        z += top*.92
    for k, (x, y, a) in enumerate(((-w*.72, .02, .35), (-w*.66, -.16, 1.1))):
        d = V(math.sin(a), math.cos(a), 0)*long*.45
        weave.billet(m, V(x, y, .045)-d, V(x, y, .045)+d, .055, seed+70+k, (1.5, 1.18, .84))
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
    F = lambda x, y: h*(.93+.13*(math.hypot(x, y)/r)**3)+.034*math.sin(17*x+p[0])*math.cos(15*y+p[1])+.018*math.sin(41*x+p[2])*math.sin(36*y+p[3])          # up to its rim: lower, it is a dark hole
    A, Q = np.linspace(0, math.tau, 27), np.linspace(0, .97, 8)
    G = np.array([[V(q*r*math.cos(a), q*r*math.sin(a), F(q*r*math.cos(a), q*r*math.sin(a))) for a in A] for q in Q])
    m.grid(REED.mat, G, np.stack([G[..., 0]*.6, float(np.mean([REED.v("bark", .1), REED.v("bark", .9)]))+G[..., 1]*.06], -1), np.clip(.34+(G[..., 2:]-h*.90)/.07, .10, 1.)*np.array([.50, .62, .22]), True, flip=True)
    v = [float(REED.v("bark", t)) for t in (.3, .5)]
    for i in range(690):          # threads of it, arched, each lying over others
        a, q = g.uniform(0, 6.3), r*.97*math.sqrt(g.random())
        x, y = q*math.cos(a), q*math.sin(a)
        b, L, w = g.uniform(0, 6.3), g.uniform(.030, .085), g.uniform(.0022, .0048)
        e, s = V(math.cos(b), math.sin(b), 0), V(-math.sin(b), math.cos(b), 0)*w
        o = V(x, y, F(x, y))
        mid, end = o+e*L*.5+Z*g.uniform(.008, .030), o+e*L
        end[2] = F(*(end[:2]*min(1, .96*r/max(np.hypot(*end[:2]), 1e-6))))+g.uniform(-.004, .012)
        c = np.array([(.50, .52, .20), (.36, .40, .16), (.66, .60, .30), (.28, .32, .13), (.56, .42, .22)][int(g.integers(5))])*np.array([1., 1.12, .9])*g.uniform(.9, 1.7)*float(np.clip(.55+(o[2]-h*.92)/.055, .22, 1.25))          # dark in its hollows
        m.tris(REED.mat, [o-s, mid+s, o+s, o-s, mid-s, mid+s, mid-s, end, mid+s], [(0, v[0]), (.03, v[1]), (0, v[1]), (0, v[0]), (.03, v[0]), (.03, v[1]), (.03, v[0]), (.06, v[0]), (.03, v[1])], np.array([c*.6, c, c*.6, c*.6, c, c, c, c*1.15, c]), np.array([Z]*9))
    L = 8          # shells, each on its own short cord from the line round its front
    line = lambda a: V(math.cos(a), math.sin(a), 0)*(r+.014)+Z*(h*.80-.030*abs(math.sin((a+2.6)*2.4)))
    for i in range(L):
        a = -2.60+i*.30+R.uniform(-.03, .03)
        o, z = V(math.cos(a), math.sin(a), .1), line(a)[2]-R.uniform(.030, .062)
        p_ = V(math.cos(a), math.sin(a), 0)*(r+.024)+Z*z
        craft.rope(m, [line(a), p_-Z*.006], .0032, REED, sides=3, tail=False, col=.8)
        hang.scallop(m, p_-Z*.030, o, R.uniform(.026, .036), R.uniform(.85, 1.2), 4, R.uniform(-.3, .3)+math.pi)
    craft.rope(m, [line(a) for a in np.linspace(-2.80, -.30, 15)], .0052, REED, sides=4, tail=False)
    m.solid((0, 0, h/2), (r*1.8, r*1.8, h))
    return m

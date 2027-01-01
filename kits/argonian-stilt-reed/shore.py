"""What lies where water meets ground: pads on the still water, snags, rushes that lean and break, the line the last flood left, weed round a pile, a net thrown down, a slip of rungs.

    shore.pads(1.6, 14)                 # lily pads on z = 0, a flower or two
    shore.snag(3.2)                     # a drowned tree: bark, forks, broken ends
    shore.rushes(.5, 1.5)               # a clump, each stem its own
    shore.wrack([(x, y, z), ...], 2.)   # stones, mud, sticks and dead leaves along a bank
Metres; z = 0 is the water or the ground."""
import fittings
import handworn
import mire  # noqa: F401  (adds SrMire)
import stock
import weave
from stock import *  # noqa: F403
from stock import REED, WOOD, IRON, Mesh, V, Z, craft, math, np, unit, works
from lite import grown

def flat(m, T, c):
    """Triangles in one colour over LEAF, mapped from above."""
    T = np.asarray(T, float).reshape(-1, 3, 3)
    m.tris(LEAF, T, np.stack([T[..., 0]/18+.3, (T[..., 1]+T[..., 2])/18+.3], -1), np.minimum(np.asarray(c)*2.6, 1))


ROOT = craft.Stock("SrWood", dict(WOOD.rows, bark=WOOD.rows["beam1"]), WOOD.metres, hewn=.8)          # a root's skin, by the name grown.py asks for
MOSS = craft.Stock("SrRiver", dict(all=(.05, .30)), 4., "stone")
LEAF = "SrRiver"          # a plain skin, no joint and no pattern on it, that a leaf's own colour is laid over
GREEN = 2.4*np.array([(.20, .30, .07), (.27, .36, .09), (.15, .24, .07), (.36, .36, .10), (.33, .22, .09)])


def pads(w=1.6, n=14, seed=0, r=.15, flowers=1):
    """Lily pads on still water: round with a notch, ribbed from the notch, a few turned up at an edge or yellow, young ones between. 44 triangles a pad."""
    m = Mesh()
    g = np.random.default_rng([81, seed])
    C = []
    for i in range(n*14):
        a, q = g.uniform(0, math.tau), g.random()**.6*w/2
        k = r*g.choice([.45, .7, 1., 1.25], p=(.2, .25, .35, .2))*g.uniform(.9, 1.1)
        p = V(q*math.cos(a), q*math.sin(a)*.72, 0)
        if all(np.hypot(*(p-o)[:2]) > .86*(k+e) for o, e in C):
            C.append((p, k))
        if len(C) == n:
            break
    for i, (p, k) in enumerate(C):
        t0, tilt, ph = g.uniform(0, math.tau), g.uniform(0, math.tau), g.uniform(0, 6)
        up = .32 if g.random() < .18 else .05
        A = np.linspace(.13, math.tau-.13, 23)
        c = GREEN[g.choice(5, p=(.34, .28, .22, .10, .06))]*g.uniform(.8, 1.2)
        ring = lambda e: np.array([p+V(k*e*math.cos(a+t0), k*e*math.sin(a+t0), .006+.002*i % .008+up*k*max(0., math.cos(a+t0-tilt))**3*e**3+.004*math.sin(5*a+ph)*e) for a in A])
        mid = p+V(.02*k, 0, .006)
        R1, R2 = ring(.55), ring(1.)
        rib = np.where(np.arange(23) % 2, 1., .70)[:, None]
        uv = lambda P: np.stack([P[:, 0]/18+.3, P[:, 1]/18+.3], -1)
        m.tris(LEAF, [[mid, R1[j], R1[j+1]] for j in range(22)], [uv(np.array([mid, R1[j], R1[j+1]])) for j in range(22)], c*1.1)
        G = np.stack([R2, R1])
        m.grid(LEAF, G, np.stack([uv(R2), uv(R1)]), np.stack([c*rib*.85, c*rib*1.05]), True)
    for i in range(min(flowers, len(C))):
        p = C[i*3 % len(C)][0]+V(.10, .07, .02)
        for ring_, tilt, s in ((8, .5, .075), (6, 1.1, .055)):
            for k in range(ring_):
                a = math.tau*k/ring_+ring_
                e, f = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
                b = p+e*s*math.cos(tilt)+Z*s*math.sin(tilt)
                q = (p+b)/2
                for o in (1, -1):
                    flat(m, [[p, q-f*.016*o, b], [p, b, q+f*.016*o]], (.95, .86, .84))
    return m


def _bough(m, P, r0, r1, seed, col, sides=10, stuff=WOOD):
    grown.root(m, P, r0, r1, stuff, "beam0", None, col, seed=seed, sides=sides, tip=False)


def snag(l=3.0, r=.13, seed=0, col=(.52, .44, .36)):
    """A tree the flood brought down and left half in the water: a trunk that bends and thickens at its foot, boughs broken off short, twigs on the last of them, its break splintered pale."""
    m = Mesh()
    g = np.random.default_rng([82, seed])
    c = np.asarray(col, float)
    P = [V(0, 0, .02)]
    d = 0.
    for k in range(6):
        d += g.uniform(-.20, .20)
        P.append(P[-1]+V(math.cos(d), math.sin(d), g.uniform(-.03, .05))*l/6)
    _bough(m, P, r*1.35, r*.48, seed, c, 12)
    for p, f, q in ((P[0], unit(P[0]-P[1]), r*1.3), (P[-1], unit(P[-1]-P[-2]), r*.48)):          # broken, not sawn
        x = unit(np.cross(f, Z))
        y = np.cross(f, x)
        n = 9
        E = [p+(x*math.cos(a)+y*math.sin(a))*q*.96 for a in np.linspace(0, math.tau, n+1)]
        T = [p+(x*math.cos(a)+y*math.sin(a))*q*.45+f*q*g.uniform(.1, 1.5) for a in np.linspace(0, math.tau, n)]
        for j in range(n):
            m.tris(WOOD.mat, [[E[j], E[j+1], T[j]], [E[j+1], T[(j+1) % n], T[j]], [T[j], T[(j+1) % n], p]], np.zeros((9, 2))+g.random((9, 2))*.03+.3, np.array([1., .80, .56])*g.uniform(.4, .8))
    for k in range(7):
        i = 1+k % 5
        b = P[i]+(P[i+1]-P[i])*g.random()
        a = d*.5+g.choice([-1, 1])*g.uniform(.5, 1.3)
        L = l*g.uniform(.14, .42)
        e = V(math.cos(a), math.sin(a), g.uniform(.05, .75))
        Q = [b, b+e*L*.35+Z*.02, b+e*L*.7+V(g.uniform(-.06, .06), g.uniform(-.06, .06), .03), b+e*L+V(0, 0, g.uniform(-.06, .10))]
        t = r*g.uniform(.24, .44)
        _bough(m, Q, t, t*.35, seed*31+k, c*g.uniform(.75, 1.15), 7)
        for j in range(3):
            s = Q[2]+(Q[3]-Q[2])*g.random()
            w = e*.6+V(*g.uniform(-.8, .8, 2), g.uniform(-.1, .5))
            craft.rope(m, [s, s+w*L*.22, s+w*L*.40+Z*.02], t*.20, WOOD, "beam1", sides=4, tail=False, col=c*.8)
    for k in range(5):          # weed that caught on it
        b = P[1]+(P[5]-P[1])*g.random()
        craft.rope(m, [b+Z*r*.6, b+V(g.uniform(-.1, .1), g.uniform(-.1, .1), .02), b+V(*g.uniform(-.22, .22, 2), -.03)], .007, REED, "bark", sides=3, tail=False, col=(.34, .42, .16))
    return m


def rushes(r=.45, high=1.5, n=46, seed=0, dead=.22):
    """A clump of rushes, no two alike: each a tapering stem with its own lean, thickness and place to bend, fanned out from a tight foot; one in six snapped, brown heads on a few, dead ones among them.
    18 triangles a stem."""
    m = Mesh()
    g = np.random.default_rng([83, seed])
    F = g.normal(0, r*.42, (max(2, n//11), 2))*(1, .8)          # they grow in tufts
    for i in range(n):
        e = F[g.integers(len(F))]
        p = V(*(e+g.normal(0, .045, 2)), -.22)
        h = high*g.triangular(.22, .55, 1.12)
        out = math.atan2(p[1]-e[1], p[0]-e[0])+g.normal(0, .7)
        d, t = V(math.cos(out), math.sin(out), 0), abs(g.normal(0, .17))
        bend, late = abs(g.normal(.12, .34))*(1+.5*h/high), g.uniform(1.2, 4.)
        k = np.array([0, g.uniform(.34, .48), g.uniform(.66, .82), 1.])
        snap = g.random() < .16
        P, L = [p], h+.22
        for a, b in zip(k, k[1:]):
            q = t+bend*((a+b)/2)**late*2
            if snap and a == k[2]:
                q = g.uniform(1.7, 2.7)
            P.append(P[-1]+(d*math.sin(q)+Z*math.cos(q))*L*(b-a))
        P = np.array(P)
        w = g.choice([.0030, .0046, .0068], p=(.4, .4, .2))*g.uniform(.85, 1.15)
        green = np.array((.25, .33, .09))*(1-(x := g.random()**2))+np.array((.46, .42, .15))*x
        c = (np.array((.46, .33, .17)) if g.random() < dead else green)*g.uniform(.60, 1.2)
        s = V(-d[1], d[0], 0)
        A = g.uniform(0, 6)+np.arange(4)*math.tau/3
        R = w*np.array([1.15, 1., .72, .12])
        G = P[:, None]+R[:, None, None]*(np.cos(A)[None, :, None]*d+np.sin(A)[None, :, None]*s)
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/REED.metres+g.random()
        v = np.asarray(REED.v("bark", np.array([.3, .5, .7, .3])))
        m.grid(REED.mat, G, np.stack(np.broadcast_arrays(u[:, None], v[None]), -1), (np.array([.45, .85, 1.05, 1.2])[:, None, None]*c*np.ones((4, 4, 1))).clip(0, 1), True, flip=True)
        if not snap and h > .8*high and g.random() < .30:
            f = unit(P[3]-P[2])
            craft.turned(m, P[3]-f*.16, f, [(0, .004), (.012, .011), (.11, .012), (.13, .004)], WOOD, "beam0", sides=6, col=(.30, .18, .10))
    return m


def drift(l=2.4, r=.045, seed=0, col=(.84, .74, .60), forks=4):
    """A limb the river stripped and left: round, crooked, the bark off it and the wood gone pale, thinning through every fork to twigs, its butt torn. It lies on z = 0 and some of it stands out."""
    m = Mesh()
    g = np.random.default_rng([85, seed])
    c = np.asarray(col, float)

    def limb(p, a, rise, L, q, deep):
        n = 6 if deep == 2 else 4 if deep else 3
        P, d, e = [np.asarray(p, float)], a, rise
        for i in range(n):
            d += g.normal(0, .26)
            e = np.clip(e+g.normal(0, .16)-.05, -.30, .9)
            o = P[-1]+V(math.cos(d)*math.cos(e), math.sin(d)*math.cos(e), math.sin(e))*L/n*g.uniform(.8, 1.2)
            o[2] = max(o[2], .25*q)
            P.append(o)
        grown.root(m, P, q, max(q*.28, .0022), WOOD, "beam0", None, c*g.uniform(.78, 1.12), seed=seed*17+int(g.integers(999)), sides=(4, 6, 8)[deep], tip=True)
        if deep:
            for k in range(forks if deep == 2 else 2):
                i = 1+int((k+g.random())*(n-1)/(forks if deep == 2 else 2))
                i = min(i, n-1)
                limb(P[i]-unit(P[i+1]-P[i])*q*.3, d*.3+a*.7+g.choice([-1, 1])*g.uniform(.45, 1.15), g.uniform(-.05, .75), L*g.uniform(.26, .52)*(1-.08*i), q*g.uniform(.38, .60), deep-1)
        return P
    P = limb((-l*.45, 0, r*.6), 0., .06, l, r, 2)
    f = unit(P[0]-P[1])          # the torn butt: splinters, each its own length
    x = unit(np.cross(f, Z))
    y = np.cross(f, x)
    for k in range(8):
        a = k*math.tau/8
        o = (x*math.cos(a)+y*math.sin(a))*r
        b = (x*math.cos(a+.8)+y*math.sin(a+.8))*r
        t = P[0]+(o+b)*.34+f*r*g.uniform(.5, 2.4)
        for T in ([P[0]+o*.95-f*.01, P[0]+b*.95-f*.01, t], [P[0]+b*.3, P[0]+o*.3, t]):
            m.tris(WOOD.mat, T, [(.3, .8), (.3, .81), (.34, .805)], np.array([1., .80, .56])*g.uniform(.6, 1.0))
    return m


def wrack(line, w=1.4, seed=0, stones=34, sticks=40, leaves=60, ground=None):
    """What the last high water left along a bank, over points (x, y): stones sunk in the mud and wet on their lower side, sticks that lie along the line, dead leaves, clods. ground(x, y): where the bank is."""
    m = Mesh()
    g = np.random.default_rng([84, seed])
    P = np.array([p[:2] for p in line], float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    gz = ground or (lambda x, y: 0.)

    def spot(s, o):
        q = np.array([np.interp(s, L, P[:, k]) for k in (0, 1)])
        e = np.array([np.interp(min(s+.3, L[-1]), L, P[:, k])-np.interp(max(s-.3, 0), L, P[:, k]) for k in (0, 1)])
        e /= np.hypot(*e)+1e-9
        q = q+np.array([-e[1], e[0]])*o
        return V(*q, float(gz(*q))), math.atan2(e[1], e[0])
    for i in range(stones):
        s = (g.choice(6)+.5)/6*L[-1]+g.normal(0, L[-1]*.05) if i % 3 else g.uniform(0, L[-1])          # they lie in drifts
        r = g.choice([.025, .045, .08, .13], p=(.36, .34, .22, .08))*g.uniform(.8, 1.25)
        p, _ = spot(s, g.normal(0, w*.30))
        handworn.stone(m, p+Z*r*.12, r, np.array([.52, .46, .39])*g.uniform(.45, 1.1), seed*99+i, .62)
    for i in range(sticks):
        p, a = spot(g.uniform(0, L[-1]), g.normal(0, w*.24))
        a += g.normal(0, .5)
        l, t = g.choice([.14, .28, .55, 1.0], p=(.35, .3, .25, .1))*g.uniform(.8, 1.3), g.uniform(.004, .012)
        e = V(math.cos(a), math.sin(a), 0)
        b = V(-e[1], e[0], 0)*g.uniform(-.12, .12)*l
        q = lambda k, h: V(*(p+e*l*k+b*(1-abs(2*k)))[:2], float(gz(*(p+e*l*k)[:2]))+t*.7+h)
        craft.rope(m, [q(-.5, 0), q(-.1, .004), q(.5, g.uniform(0, .05))], t*(1.9 if l > .6 else 1.), WOOD, "beam0", sides=4, tail=False, col=np.array([.62, .50, .38])*g.uniform(.5, 1.2))
    for i in range(leaves):
        p, _ = spot(g.uniform(0, L[-1]), g.normal(0, w*.42))
        a, s = g.uniform(0, math.tau), g.uniform(.022, .05)
        e, f = V(math.cos(a), math.sin(a), g.uniform(-.1, .3)), V(-math.sin(a), math.cos(a), g.uniform(-.2, .2))
        c = np.array([(.40, .22, .09), (.30, .17, .08), (.48, .34, .13), (.20, .13, .07)])[g.integers(4)]*g.uniform(.7, 1.2)
        o = p+Z*.010
        flat(m, [[o-e*s, o-f*s*.42+Z*.006, o+e*s], [o-e*s, o+e*s, o+f*s*.42+Z*.006]], c)
    return m


def tideweed(r=.15, h=.34, seed=0, n=42):
    """Weed and shell round a pile between wind and water: ragged strings of it that hang and cling, thick at the tide's edge and thin above, white shells among them. z = 0 is the water."""
    m = Mesh()
    g = np.random.default_rng([85, seed])
    for i in range(n):
        a = math.tau*i/n+g.uniform(-.1, .1)
        e, f = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        z = h*g.random()**1.6*g.uniform(.5, 1.)
        l, b = g.uniform(.10, .26), g.uniform(.008, .020)
        k = r+g.uniform(.002, .014)
        P = [e*k+Z*z, e*(k+.012)+Z*(z-l*.5)+f*g.uniform(-.015, .015), e*(k+.004)+Z*(z-l)+f*g.uniform(-.03, .03)]
        c = np.array([(.20, .25, .08), (.28, .32, .11), (.15, .17, .07)])[g.integers(3)]*g.uniform(.6, 1.2)
        flat(m, [[P[0]-f*b*.6, P[1]-f*b, P[1]+f*b], [P[0]-f*b*.6, P[1]+f*b, P[0]+f*b*.6], [P[1]-f*b, P[2], P[1]+f*b]], c)
        if i % 5 == 0:
            q = e*(r+.004)+Z*g.uniform(-.02, h*.6)+f*g.uniform(-.02, .02)
            weave.lump(m, q, .014, col=np.array([.66, .62, .54])*g.uniform(.6, 1.), seed=i, sides=6, rings=4)
    return m


def archweed(half=1.3, rise=1.2, n=90, seed=0, tall=.34, long=.42):
    """What hangs from an arch of wet stone, whose crown is `rise` over z = 0 and which looks to -y: moss in cushions on its ring and strings of it that hang free over the opening. Flat on a wall at y = 0."""
    m = Mesh()
    g = np.random.default_rng([88, seed])
    for i in range(n):
        a = g.uniform(.10, math.pi-.10)
        k = g.uniform(-.03, tall)
        p = V(-(half+k)*math.cos(a), -.11, (rise+k)*math.sin(a))
        c = np.array([(.16, .21, .06), (.24, .29, .09), (.11, .14, .05), (.30, .31, .13)])[g.integers(4)]*g.uniform(.6, 1.15)
        if i % 3 == 0:
            r = g.uniform(.035, .10)
            weave.lump(m, p+V(0, .01, 0), r, MOSS, col=np.minimum(c*3.0*(1.1, .92, .5), 1), seed=i+seed*100, sides=7, rings=5, rough=.3)
        for _ in range(3):
            q = p+V(g.normal(0, .05), -g.uniform(.01, .05), g.normal(0, .03))
            L, b = long*g.random()**1.5+.06, g.uniform(.006, .014)
            s_ = g.normal(0, .03)
            P = [q, q+V(s_*.5, -.012, -L*.55), q+V(s_, .0, -L)]
            x = V(b, 0, 0)
            flat(m, [[P[0]-x*.7, P[1]-x, P[1]+x], [P[0]-x*.7, P[1]+x, P[0]+x*.7], [P[1]-x, P[2], P[1]+x]], c*g.uniform(.6, .95)*(1.1, .92, .5))
    return m


def wallroots(w=3.4, n=22, long=1., seed=0, face=lambda x: 0.):
    """Root hair and a few thick roots that come out of a wall at z = 0 and go down its face, which looks to -y. face(x): how far the wall stands out there, in metres; they start inside it, so none hangs in the air."""
    m = Mesh()
    g = np.random.default_rng([87, seed])
    for i in range(n*2):
        thick = i % 7 == 0
        x, L = g.uniform(-w/2, w/2), long*g.uniform(.3, 1.2)*(1.1 if thick else 1.)
        r = g.uniform(.016, .028) if thick else g.uniform(.005, .010)
        y, k = -face(x), max(4, round(L/.16))
        t = np.linspace(0, 1, k)
        a, b = g.uniform(0, 6.3, 2)
        P = [V(x, y+.07, .05), V(x, y-r*.6, .02)]+[V(x+.07*q*math.sin(5*q+a)*(2 if thick else 1), y-r*.7-.03*abs(math.sin(4*q+b))*q, -L*q) for q in t[1:]]
        grown.root(m, P, r, r*.25, WOOD, "beam0", None, np.array([.95, .73, .53])*g.uniform(.6, 1.), seed=seed*99+i)
    return m


def netpile(w=1.6, d=1.1, h=.5, seed=0, layers=3, corks=11, col=(.50, .47, .41)):
    """A seine thrown down in folds: layers of fine net one over another, each fallen its own way over a dark heart, its edge trailing out, its cork line wound over it."""
    m = Mesh()
    g = np.random.default_rng([86, seed])
    c = np.asarray(col, float)
    for k in range(layers+1):
        f = fittings.heap_of(w, d, h*(1-.05*k), seed*7+k, 9.+2*k, .05)
        A, T = np.linspace(0, math.tau, 45), np.array([.01, .22, .42, .60, .76, .90, 1.04, 1.2+.10*k])
        fold = lambda a, t: 1+.07*math.sin(7*a+k*2.+3*t)+.09*math.sin(3*a+k)
        swell = lambda a, t: .17*h*(1-abs(2*min(t, 1)-1)**3)*(math.sin(9*a+5.5*t+k*1.7)+.7*math.sin(4*a-7*t+k))          # folds as thick as an arm
        G = np.array([[V(t*w/2*math.cos(a)*fold(a, t), t*d/2*math.sin(a)*fold(a, t), 0) for a in A] for t in T])
        for row in G:
            for p in row:
                p[2] = max(f(*p[:2])[0], 0)+.012+.014*(layers-k)
        for i, t in enumerate(T):
            for j, a in enumerate(A):
                G[i, j, 2] = max(.010+.01*(layers-k), G[i, j, 2]+swell(a, t))
        G[:, -1] = G[:, 0]
        if k == layers:          # the heart of it: dark
            G[..., 2] = np.maximum(G[..., 2]-.05, .004)
            m.grid(LEAF, G[:7]*(.93, .93, 1.), G[:7, :, :2]/4, c*.12, True)
            continue
        s = np.stack([G[..., 0]*1.5+.21*k, G[..., 1]*1.5+G[..., 2]*.8+.37*k], -1)
        lie = np.array([[max(f(*p[:2])[0], 0) for p in row] for row in G])
        crest = np.clip(.80+5.5*(G[..., 2]-lie-.03)/max(h, .01)*.45, .22, 1.35)[..., None]*(1-.10*k)
        m.grid("SrNet", G, s, np.clip(c*crest*1.3, 0, 1), True)
    f = fittings.heap_of(w, d, h, seed*7, 9., .05)
    P = []
    for a in np.linspace(0, 4.3*math.pi, 52):
        q = .98-.055*a+.07*math.sin(2.7*a+seed)
        x, y = q*w/2*math.cos(a), q*d/2*math.sin(a)
        P.append(V(x, y, max(f(x, y)[0], 0)+.07))
    craft.rope(m, P, .012, REED, sides=5, tail=False, col=(.80, .66, .46))
    for k in range(corks):
        i = 2+int((k+.5)*47/corks)
        t = unit(P[i+1]-P[i-1])
        craft.turned(m, P[i]-t*.04+Z*.014, t, [(0, .018), (.012, .034), (.07, .034), (.082, .018)], handworn.CORK, "all", 8, np.array([1., .72, .46])*g.uniform(.6, 1.))
    m.solid((0, 0, h*.3), (w*.7, d*.7, h*.6))
    return m


def rungs(l=8., w=2.1, rise=1.6, seed=0, every=.52):
    """A slip as haulers make one: two whole trees laid up the bank, bark worn off their backs by keels, round rungs let into them a stride apart and lashed, one cracked, stakes against the slide. Climbs along x."""
    m = Mesh()
    g = np.random.default_rng([87, seed])
    k_ = rise/l
    H = lambda x: k_*x
    c = np.array([.82, .70, .56])
    for s in (-1, 1):
        P = [V(x, s*w/2+.05*math.sin(1.3*x+s), H(x)) for x in np.linspace(-.5, l+.4, 9)]
        _bough(m, P, .135, .115, seed*3+s+1, c*(.95 if s > 0 else .80), 12)
        for x in (P[0], P[-1]):
            craft.turned(m, x+V(-.006 if x is P[0] else .006, 0, 0), V(-1 if x is P[0] else 1, 0, 0), [(0, .128), (.004, .10)], WOOD, "end", sides=11, col=(.90, .72, .50))
    n = round(l/every)
    for i in range(n):
        x = (i+.5)*l/n+g.uniform(-.04, .04)
        a, b = V(x, -w/2-g.uniform(.12, .30), H(x)+.085), V(x+g.uniform(-.06, .06), w/2+g.uniform(.12, .30), H(x)+.085)
        if i == n//3:          # cracked through by a keel
            mid = (a+b)/2+V(.05, .1, -.09)
            _bough(m, [a, (a+mid)/2, mid], .055, .050, i, c*.9, 8)
            _bough(m, [b, (b+mid)/2+Z*.01, mid+V(.05, .03, .06)], .055, .050, i+50, c*.95, 8)
        else:
            _bough(m, [a, (a+b)/2+Z*g.uniform(-.015, .01), b], g.uniform(.050, .064), g.uniform(.046, .058), i+seed*40, c*g.uniform(.62, 1.1), 9)
        for s in (-1, 1):
            craft.wrap(m, V(x, s*w/2, H(x)+.04), unit(V(.7*s, .7, 0)), .25, .25, 2, REED, .016, up=Z, col=.72, seed=i*2+s)
    for x in np.linspace(.8, l-.6, 4):
        for s in (-1, 1):
            works.pole(m, V(x, s*(w/2+.22), H(x)-.8), V(x+.03, s*(w/2+.20), H(x)+g.uniform(.20, .46)), .055, WOOD, seed=int(x*7)+s, sides=8, col=.7)
    # The haulers stand on two continuous strips over the cross logs.
    # The centre is open for the keel.
    for s in (-1,1):
        y = s*(w/2-.27)
        craft.member(m, (0,y,.125), (l,y,H(l)+.125), .55,.085,WOOD,"board1",seed=seed+s)
        m.hull([V(x, y+dy, H(x)+z) for x in (0, l) for dy in (-.27,.27) for z in (-.14, .165)])
    return m


def campfire(r=.55, seed=0):
    """A fire on the ground where it has burned all season: river stones in a ring, ash, broken charcoal alight, burnt-through sticks that lean together, what is left to burn beside it."""
    m = Mesh()
    g = np.random.default_rng([88, seed])
    n = 11
    for i in range(n):
        a = math.tau*i/n+g.uniform(-.12, .12)
        handworn.stone(m, V(r*math.cos(a), r*math.sin(a), .05), g.uniform(.10, .15), np.array([.40, .36, .33])*g.uniform(.5, 1.1), seed*20+i, .8)
    handworn.coalbed(m, r*1.5, r*1.5, .07, seed, 80, .8)
    for i in range(8):
        a = math.tau*i/8+g.uniform(-.25, .25)
        o = V(math.cos(a), math.sin(a), 0)
        P = [o*r*g.uniform(.75, 1.15)+Z*.08, o*r*.42+Z*.22, o*-.03+Z*g.uniform(.34, .50)]
        t = g.uniform(.022, .038)
        grown.root(m, P, t*1.1, t*.6, stock.CHAR, "beam0", None, np.array([.9, .85, .8]), seed=i, sides=7, tip=False)
    for i in range(5):          # the next of it
        a = .6+g.uniform(-.12, .12)
        q = V(r*1.75+.09*(i % 3), -.35, .05+.075*(i//3))
        weave.billet(m, q-V(math.cos(a), math.sin(a), 0)*.28, q+V(math.cos(a), math.sin(a), 0)*.28, .045, seed*9+i)
    m.solid((0, 0, .12), (r*2, r*2, .3))
    m.fires = [dict(kind="cook", at=[0, 0, .12], width=r*1.1, light=True, fixture="the campfire", light_at=[0, 0, .9])]
    return m

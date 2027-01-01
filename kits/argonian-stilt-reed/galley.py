"""What hangs, burns and lies in a hauler's galley, each with a body of its own, for eyes at a step: a bag of knotted net with its load showing through, onions plaited by twos, dried meat and lean fish, a
chimney breast of chipped brick in gritty mortar, logs, a runner woven rib by rib.

    galley.netload(.2, .6)                                        # diamonds of twine pulled over what is in them, z = 0 its hook
    galley.bulbs(m, p); galley.biltong(m, p); galley.lean(m, p)   # food on its string, top at p
    galley.slung(a, b); galley.seine()                            # a net between two masts, a net let go on the ground
    galley.brickwork(m, at, u, v, 1.3, .4)                        # a face of brick seen from u x v
    galley.log(m, a, b, .07)                                      # a round or a half with bark and rings
    galley.runner(1.8, .75)                                       # a floor mat
All metres. hang.line takes bulb, biltong and lean by name: a player harvests them as the kit's onion and fish."""
import hang
import handworn
import mason
import trove
import weave
from lite import drape  # noqa: F401
from sheets import hung as dried
from stock import *  # noqa: F403
from stock import REED, WOOD, Mesh, V, Z, chance, craft, math, mesh, np, unit

HIDE = handworn.SKINNED          # its row of horn: what has grown in layers, as an onion and dried meat have
ONION = (np.array([1.02, .62, .34]), np.array([.72, .26, .24]))


# ------------------------------------------------------------------------------------------------- nets
def netload(r=.2, h=.6, seed=0, full=.55, neck=.16, n=14, rows=14, stuff=7, big=.085, spread=None, twine=.0031, col=(.98, .86, .62), knots=1):
    """A bag of net with its load: gourds, onions and floats lie as they fell, the diamonds of the net are drawn tight over each and hang slack between, its mouth gathered in a cord. spread: half the width its
    mouth is held open along x, from two cords. n, rows: diamonds round and down. knots: 1 at every crossing, 2 at every second row. 6 triangles a cord, 8 a knot."""
    m = Mesh()
    g = np.random.default_rng([111, abs(int(seed))])
    col = np.asarray(col, float)
    top = 0. if spread else -neck
    balls = []
    for k in range(stuff):          # each comes to rest in the lowest place it finds
        q = big*g.uniform(.62, 1.05)
        best = None
        for _ in range(60):
            a, d = g.uniform(0, math.tau), (r*.96-q)*math.sqrt(g.random())
            x, y = d*math.cos(a), d*math.sin(a)*.9
            z = top-h+q+.9*(d/r)**2*r*.5
            for X, Y, H, Q in balls:
                e = (x-X)**2+(y-Y)**2
                if e < (q+Q)**2*.94:
                    z = max(z, H+math.sqrt((q+Q)**2*.94-e))
            if best is None or z < best[2]:
                best = (x, y, z, q)
        if best[2]+q < top-h*(1-full)+.05:
            balls.append(best)
    T = np.linspace(0, 1, rows+1)**.86
    zs = top-h*T
    A = np.array([[(j+.5*(i % 2))*math.tau/n for j in range(n)] for i in range(rows+1)])
    pear = np.interp(T, [0, .05, .2, .45, .70, .86, .95, 1.], [.10, .12, .34, .66, .86, .74, .46, .10])*r
    B = np.zeros(A.shape)
    for X, Y, H, Q in balls:
        q = np.sqrt(np.clip((Q+.004)**2-(zs-H)**2, 0, None))[:, None]
        along, off = X*np.cos(A)+Y*np.sin(A), np.abs(Y*np.cos(A)-X*np.sin(A))
        B = np.maximum(B, np.where(off < q, along+np.sqrt(np.clip(q*q-off*off, 0, None)), 0))
    rad = np.maximum(B, pear[:, None]*(.90+.07*np.sin(3*A+g.uniform(0, 6))+.05*np.sin(5*A+g.uniform(0, 6))))
    for _ in range(4):          # drawn tight from crossing to crossing, never into what it holds
        up = np.vstack([rad[:1], rad[:-1]])
        dn = np.vstack([rad[1:], rad[-1:]])
        rad = np.maximum(np.maximum(B, (np.roll(rad, 1, 1)+np.roll(rad, -1, 1)+up+dn)/4), .35*rad)
    rad[0], rad[-1] = pear[0], r*.07
    P = np.stack([rad*np.cos(A), rad*np.sin(A)*.94, np.broadcast_to(zs[:, None], A.shape)], -1)
    P[1:-1] += g.normal(0, .0035, P[1:-1].shape)
    if spread:
        f = np.clip(1-T/.66, 0, 1)[:, None]**1.25
        c = np.cos(A)
        P[..., 0] = P[..., 0]*(1-f)+spread*np.sign(c)*np.abs(c)**.75*f
        P[..., 1] = P[..., 1]*(1-f)+.10*np.sin(A)*f*(1-.4*f)
        P[..., 2] -= .17*(1-np.abs(c)**1.4)*f*(1-T[:, None])          # it dips between its two cords
    for s in (0, 1):          # one strand of each lay from the mouth to the foot
        for j in range(n):
            q, k = [], j
            for i in range(rows+1):
                q.append(P[i, k % n])
                k += (i % 2) if s else (i % 2)-1
            craft.rope(m, q, twine, REED, sides=3, tail=False, col=col*g.uniform(.72, 1.08))
    for i in range(1, rows):
        if i % knots:
            continue
        for j in range(n):
            o = unit(P[i, j]*(1, 1, 0)+V(1e-6, 0, 0))
            craft.turned(m, P[i, j]-o*twine*1.2, o, [(twine*.2, twine*2.3), (twine*3.0, twine*.8)], REED, "rope", 4, col*.80, False)
    for k, (x, y, z, q) in enumerate(balls):
        f = unit(g.normal(0, 1, 3)+V(0, 0, .6))
        kind = (k+seed) % 4
        if kind == 2:          # a net float of cork with its hole
            craft.turned(m, V(x, y, z)-f*q*.72, f, [(0, q*.30), (q*.05, q*.66), (q*.5, q*.82), (q*.95, q*.80), (q*1.38, q*.58), (q*1.42, q*.26), (q*1.2, .004)], handworn.CORK, "all", 10, np.array([.78, .58, .38])*g.uniform(.7, 1.))
        elif kind == 1:
            bulb(m, V(x, y, z)-f*q*1.05, f, q*.98, ONION[k % 2]*g.uniform(.85, 1.05), seed*9+k)
        else:          # a gourd, ribbed, with its stalk
            A_ = np.linspace(0, math.tau, 13)
            _, e1, e2 = craft.frame(V(0, 0, 0), f)
            th = np.linspace(.06, math.pi-.03, 8)
            G = np.array([[V(x, y, z)+(f*math.cos(t)*.92+(e1*math.cos(a)+e2*math.sin(a))*math.sin(t)*(1-.07*(j % 2)))*q for j, a in enumerate(A_)] for t in th])
            tone = (np.array([1.10, .62, .26]), np.array([.66, .70, .34]))[kind // 3]*g.uniform(.8, 1.1)
            m.grid(HIDE.mat, G, np.stack(np.broadcast_arrays((th*q)[:, None]+g.random(), HIDE.v("horn", np.abs((A_/math.tau*4) % 2-1)*.8+.1)[None]), -1), tone*np.where(np.arange(13) % 2, .62, 1.05)[None, :, None]*np.ones((8, 1, 1)), True, flip=_in(G))
            craft.rope(m, [V(x, y, z)+f*q*.86, V(x, y, z)+f*q*1.16+e1*q*.12], q*.10, REED, sides=5, tail=False, col=(.52, .42, .28))
    cord = dict(sides=5, tail=False, col=.95)
    if spread:
        for s in (-1, 1):
            e = V(s*spread, 0, 0)
            craft.rope(m, [e+Z*.06, e-Z*.03], .0095, REED, **cord)
            weave.lash(m, e-Z*.012, Z, .017, 3, .006, 0, per=7, sides=4)
        for s in (-1, 1):          # its head rope, one lip on each side
            craft.rope(m, [V(spread*math.cos(a), s*.064*math.sin(a), -.17*(1-abs(math.cos(a))**1.4)) for a in np.linspace(0, math.pi, 9)], .0075, REED, **cord)
    else:
        craft.rope(m, [V(0, 0, 0), V(.005, 0, -neck*.5), V(0, 0, -neck-.01)], .0085, REED, **cord)
        weave.lash(m, V(0, 0, -neck-.012), Z, r*.125, 4, .0075, 0, per=8, sides=4)
        for a in (0., 2.1, 4.2):          # the ends of the drawn cord and a tuft of net over it
            craft.rope(m, [V(0, 0, -neck), V(.03*math.cos(a), .03*math.sin(a), -neck+.032), V(.055*math.cos(a), .055*math.sin(a), -neck+.006)], .0042, REED, sides=4, tail=False, col=.8)
    weave.lash(m, V(0, 0, zs[-1]+.010), Z, r*.08, 2, .006, 0, per=7, sides=4)
    return m


def slung(a, b, deep=1.9, sag=.75, seed=0, cell=.29, twine=.0085, col=(.80, .70, .54)):
    """A seine slung between two masts to dry, its meshes big enough to see the sky through: made fast at both ends, its head rope dipping with corks on it, its foot hanging lower in a belly."""
    m = Mesh()
    g = np.random.default_rng([121, abs(int(seed))])
    a, b, col = V(*a), V(*b), np.asarray(col, float)
    L = np.linalg.norm(b-a)
    n = craft.unit(np.cross(b-a, Z))
    N, K = 2*round(L/cell/2), 2*round(deep/cell/2*1.15)
    ph = g.uniform(0, 6.3, 4)
    def at(s, t):
        dip = math.sin(math.pi*s)
        belly = (sag+.18*math.sin(5*s+ph[0])*dip)*dip+deep*t*dip**.62*(1+.12*math.sin(9*s+ph[1]))
        return a+(b-a)*s-Z*(belly+.04)+n*(.34*math.sin(math.pi*t)*dip+.09*math.sin(11*s+3*t+ph[2])*t*dip)
    P = np.array([[at(j/N, i/K) for j in range(N+1)] for i in range(K+1)])
    P[1:-1, 1:-1] += g.normal(0, .014, P[1:-1, 1:-1].shape)
    for sg in (1, -1):
        for j0 in range(-K, N+K+1, 2):
            q = [P[i, j0+sg*i] for i in range(K+1) if 0 <= j0+sg*i <= N]
            if len(q) > 1:
                craft.rope(m, q, twine, REED, sides=3, tail=False, col=col*g.uniform(.72, 1.05))
    craft.rope(m, [at(s, 0)+Z*.012 for s in np.linspace(0, 1, 17)], .021, REED, sides=5, tail=False, col=col)
    craft.rope(m, [at(s, 1) for s in np.linspace(0, 1, 17)], .015, REED, sides=4, tail=False, col=col*.8)
    for i in range(round(L*1.7)):
        s = (i+.5)/round(L*1.7)
        f = craft.unit(at(s+.01, 0)-at(s-.01, 0))
        craft.turned(m, at(s, 0)+Z*.012-f*.06, f, [(0, .028), (.018, .058), (.10, .058), (.12, .028)], handworn.CORK, "all", 7, np.array([.95, .70, .46])*g.uniform(.6, 1.))
    for e, f in ((a, b-a), (b, a-b)):
        weave.lash(m, e-Z*.04+craft.unit(f)*.03, craft.unit(f), .05, 5, .016, 0, per=8, sides=4)
    return m


def seine(w=2., d=1.5, h=.62, seed=0, col=(.84, .74, .58), strands=20):
    """A wet net where it was let go: a body of its own folds, its meshes lying over them in real twine, the cork line wound on top and trailing off. 2,200 triangles."""
    m = Mesh()
    g = np.random.default_rng([122, abs(int(seed))])
    p, col = g.uniform(0, 6.3, 6), np.asarray(col, float)
    def at(a, q, up=0.):          # a round the heap, q from its top to its foot
        out = (1+.16*math.sin(2*a+p[0])+.10*math.sin(5*a+p[1]))*(.10+.90*q**.9)
        fold = .17*math.sin(7*a+3.2*q+p[2])*math.sin(math.pi*min(1, q*1.1))+.06*math.sin(12*a-5*q+p[3])*q*(1.1-q)*2
        z = h*((1-q**1.7)*(1+.16*math.sin(3*a+p[4])*q)+fold)
        return V(w/2*out*math.cos(a), d/2*out*math.sin(a), max(.006, z)+up)
    Q = np.array([0., .22, .46, .70, .88, 1.])
    A = np.linspace(0, math.tau, 25)
    G = np.array([[at(a, q) for a in A] for q in Q])
    deep = np.array([[.30+.9*max(0, G[i, j, 2]-h*(1-q**1.7))/h for j in range(25)] for i, q in enumerate(Q)])
    m.grid("SrSeine", G, np.stack([G[..., 0]*1.4+.2, G[..., 1]*1.4+G[..., 2]], -1), np.clip(deep, .2, .8)[..., None]*col*.55, True, flip=_up(G))
    m.grid(REED.mat, G-Z*.012, np.stack([np.broadcast_to(A[None]/math.tau*3, G.shape[:2]), np.asarray(REED.v("bark", np.broadcast_to((Q*.8+.1)[:, None], G.shape[:2])))], -1), np.clip(deep, .2, .8)[..., None]*col*.34, True, flip=_up(G))
    n, K = strands, 5
    for s in (1, -1):
        for j in range(n):
            craft.rope(m, [at((j+s*i*.5)*math.tau/n, .10+.90*i/K, .010+.004*g.random()) for i in range(K+1)], .0075, REED, sides=3, tail=False, col=col*g.uniform(.66, 1.08))
    way = [at(.9+6.9*t, .16+.52*t+.10*math.sin(9*t+p[5]), .034) for t in np.linspace(0, 1, 17)]
    way += [way[-1]*(1+.22*k, 1+.22*k, 0)+Z*.03 for k in (1, 2, 3)]
    craft.rope(m, way, .014, REED, sides=3, tail=False, col=col)
    for i in range(2, len(way)-1, 2):
        f = craft.unit(way[i+1]-way[i])
        craft.turned(m, way[i]-f*.05, f, [(0, .034), (.022, .052), (.085, .046), (.10, .022)], handworn.CORK, "all", 6, np.array([.95, .70, .46])*g.uniform(.6, 1.05))
    m.solid((0, 0, h*.4), (w*.75, d*.75, h*.8))
    return m


def _up(G):
    """Whether a heap's grid needs turning to look up."""
    return bool(np.cross(G[3, 1]-G[3, 0], G[4, 0]-G[3, 0])[2] < 0)


def _in(G):
    """Whether a grid round an axis needs turning to look outward."""
    i, j = G.shape[0]//2, G.shape[1]//3
    return bool(np.cross(G[i, j+1]-G[i, j], G[i+1, j]-G[i, j]) @ (G[i, j]-G.mean((0, 1))) < 0)


# ------------------------------------------------------------------------------------------------- food on its string
def bulb(m, neck, f, r, col, seed=0):
    """One onion, its neck at `neck`, growing the way of f: round, its skin in fine ribs from neck to root, the root a tuft. 190 triangles."""
    g = np.random.default_rng([113, abs(int(seed))])
    neck, f = np.asarray(neck, float), unit(f)
    _, x, y = craft.frame(neck, neck+f)
    prof = np.array([(-.10, .10), (.16, .12), (.34, .30), (.56, .68), (.90, .95), (1.25, 1.), (1.62, .86), (1.90, .52), (2.03, .16), (2.05, .01)])*r
    A = np.linspace(0, math.tau, 13)
    p = g.uniform(0, 6.3, 2)
    G = np.array([[neck+f*z+(x*math.cos(a)+y*math.sin(a))*q*(1+.025*math.sin(3*a+p[0])+.018*(k % 2)) for k, a in enumerate(A)] for z, q in prof])
    run = np.r_[0, np.hypot(*np.diff(prof, axis=0).T).cumsum()]
    v = HIDE.v("horn", np.abs((A/math.tau*4) % 2-1)*.6+.2)
    shade = np.array([.55, .62, .80, .95, 1.05, 1.08, 1., .90, .62, .5])[:, None]*(1+.05*np.sin(5*A+p[1])-.34*(np.arange(13) % 2)-.12*(np.arange(13) % 4 == 0))[None]
    m.grid(HIDE.mat, G, np.stack(np.broadcast_arrays((run*.8+g.random())[:, None], v[None]), -1), np.asarray(col)*shade[..., None], True, flip=_in(G))
    for k in range(4):
        w = x*g.normal(0, .5)+y*g.normal(0, .5)
        craft.rope(m, [neck+f*2.0*r, neck+f*2.0*r+(f*.6+w)*r*g.uniform(.25, .5)], r*.035, REED, sides=3, tail=False, col=(.95, .80, .60))


def bulbs(m, p, rows=5, r=.040, seed=0, col=None):
    """Onions plaited by twos down a string, every neck drawn in to it, the next pair in the gap of the last. Returns its length."""
    g = np.random.default_rng([114, abs(int(seed))])
    p = V(*p)
    col = ONION[seed % 2] if col is None else np.asarray(col)
    step, turn = r*1.66, g.uniform(0, 3)
    L = .09+rows*step
    for k in range(3):          # the plait
        craft.rope(m, [p+V(.006*math.cos(k*2.1+t*19), .006*math.sin(k*2.1+t*19), -L*t) for t in np.linspace(0, 1, 9)], .0048, REED, sides=4, tail=False, col=.92)
    for i in range(rows):
        for s in (0, 1):
            a = turn+.34*(i % 2)+s*math.pi+g.uniform(-.16, .16)
            e = V(math.cos(a), math.sin(a), 0)
            q = r*g.uniform(.90, 1.10)*(1-.05*i*(i > 2))
            n = p-Z*(.07+i*step+s*step*.42)+e*.004
            bulb(m, n, e*.94-Z*.34, q, col*g.uniform(.82, 1.08)*np.array([1, g.uniform(.93, 1.05), g.uniform(.9, 1.1)]), seed*31+i*2+s)
            craft.rope(m, [n+e*.014, n+Z*.022-e*.006, n+Z*.045+e*.010*g.choice((-1, 1))], .0036, REED, sides=3, tail=False, col=(.95, .76, .48))
    for s in (-1, 1):          # dry tops left above the knot
        craft.rope(m, [p-Z*.05, p-Z*.02+V(.018*s, .008, 0), p-Z*.035+V(.045*s, .012*s, 0)], .0034, REED, sides=3, tail=False, col=(.9, .74, .46))
    weave.lash(m, p-Z*.052, Z, .0115, 4, .0042, 0, per=7, sides=3)
    return L


def biltong(m, p, n=3, L=.34, seed=0):
    """Meat cut along the grain and dried: dark ropy strips curled as they shrank, a rim of fat down one side of each, a pale hard cut at the foot. 110 triangles a strip."""
    g = np.random.default_rng([115, abs(int(seed))])
    p = V(*p)
    for k in range(n):
        l, w, a = L*g.uniform(.72, 1.08), g.uniform(.028, .042), k*math.tau/n+g.uniform(-.5, .5)
        q = g.uniform(0, 6.3, 3)
        T, S = np.linspace(0, 1, 9), np.linspace(-1, 1, 6)
        def at(t, s, side):
            tw = a+.9*math.sin(1.9*t+q[0])*t
            e, o = V(math.cos(tw), math.sin(tw), 0), V(-math.sin(tw), math.cos(tw), 0)
            half = w*np.interp(t, [0, .08, .3, .7, .93, 1.], [.16, .34, .84, 1., .88, .80])*(1+.10*math.sin(9*t+q[1]))
            thick = .0105*math.sqrt(max(.05, 1-s*s*.9))*(.6+.6*t)
            curl = .020*s*s*math.sin(3*t+q[2])+.010*math.sin(11*t+4*s+q[1])
            lean = V(math.cos(a), math.sin(a), 0)*(.012+.055*t)
            return p-Z*(.02+l*t)+lean+e*s*half+o*(curl+side*thick)
        fat = np.array([1.2, 1.05, .78])
        lean_ = np.array([.46, .17, .11])*g.uniform(.75, 1.15)
        C = np.array([[fat*g.uniform(.8, 1.) if s > .9 else lean_*1.35 if s > .5 else lean_*(.45+.75*g.random()) for s in S] for t in T])
        v = HIDE.v("horn", np.linspace(.1, .9, 6))
        uv = np.stack(np.broadcast_arrays((T*l*.9+g.random())[:, None], np.asarray(v)[None]), -1)
        for side in (1, -1):
            G = np.array([[at(t, s, side) for s in S] for t in T])
            n_ = np.cross(G[4, 3]-G[4, 2], G[5, 2]-G[4, 2]) @ (G[4, 2]-at(T[4], S[2], -side))
            m.grid(HIDE.mat, G, uv, C, True, flip=bool(n_ < 0))
        end = [at(1., s, 1) for s in S]+[at(1., s, -1) for s in S[::-1]]
        if mesh.normal([end[0], end[3], end[8]]) @ -Z < 0:
            end = end[::-1]
        c = sum(end)/len(end)
        for i in range(len(end)):
            m.tris(WOOD.mat, [c-Z*.003, end[i], end[(i+1) % len(end)]], [(.3+.05*i, float(WOOD.v("end", .4)))]*3, np.array([.98, .48, .34]), [-Z]*3)
    craft.rope(m, [p, p-Z*.05], .005, REED, sides=4, tail=False)
    weave.lash(m, p-Z*.045, Z, .017, 5, .0045, 0, per=7, sides=3)


def lean(m, p, seed=0, L=.34, n=2):
    """Two river fish by their tails on one cord, thin and dry, dark on the back and dull silver under."""
    g = np.random.default_rng([116, abs(int(seed))])
    p = V(*p)
    for k in range(n):
        a = seed*1.3+k*2.0+g.uniform(-.2, .2)
        o = V(math.cos(a+1.2), math.sin(a+1.2), 0)*.030
        l = L*g.uniform(.84, 1.05)
        q = p-Z*(.055+.07*k)+o
        dried.fish(m, "SrHung", q, l, a, (seed+k) % 2 if seed % 3 == 2 else 0, np.array([.74, .72, .68])*g.uniform(.8, 1.05), dried.Hung.slim, 9, .92, 0., 1.1, .80)
        craft.rope(m, [p, p-Z*.03+o*.5, q-Z*l*.10], .0042, REED, sides=4, tail=False)
        weave.lash(m, q-Z*l*.125, Z, l*.026, 3, .0042, 0, per=6, sides=3)


trove.DRY.update(bulb=(lambda m, q, R, s: bulbs(m, q+Z*.01, R.choice((4, 5)), .040*s, R.randrange(40)*2+1),), onionpale=(lambda m, q, R, s: bulbs(m, q+Z*.01, 5, .041*s, R.randrange(40)*2),),
                 biltong=(lambda m, q, R, s: biltong(m, q, 3, .36*s, R.randrange(99)),), lean=(lambda m, q, R, s: lean(m, q, R.randrange(99), .36*s),))
hang.HARVEST.update(bulb=2, onionpale=2, biltong=2, lean=2)
hang.AS.update(bulb="onion", onionpale="onion", biltong="fish", lean="fish")


# ------------------------------------------------------------------------------------------------- the hearth's brick, kerb and wood
def brickwork(m, at, u, v, L, H, keep=None, col=1., seed=0, out=(.007, .021), course=.079, gap=.013, long=.225, chipped=.45, fine=True):
    """Old bricks on a face from `at`, L along u and H along v, seen from u x v: a bed of gritty mortar, and on it every brick by itself, its outline broken, its face leaning its own way, a corner or an edge
    gone from near half of them, no two of one fire. fine: its arris is broken by itself. keep(s, t): which are there; col: a colour or a function of points. 50 triangles a brick, 30 when not fine."""
    at, u, v = V(*at), unit(u), unit(v)
    n = np.cross(u, v)
    R = chance(("brickwork", seed, round(L, 2), round(H, 2)))
    C = handworn.cells()
    shade = lambda P, c: np.clip((np.asarray(col(np.asarray(P)), float) if callable(col) else np.broadcast_to(np.asarray(col, float), (len(P), 3)))*c, 0, 1.2)
    k = max(1, round(H/course))
    h = H/k
    nx, ny = max(2, round(L/.055)), max(2, round(H/.04))          # the mortar: struck by eye, never flat
    S, T = np.linspace(0, L, nx+1), np.linspace(0, H, ny+1)
    D = np.array([[R.uniform(-.005, .004)*(0 < a < nx and 0 < b < ny) for a in range(nx+1)] for b in range(ny+1)])
    G = np.array([[at+u*s+v*t+n*D[b, a] for a, s in enumerate(S)] for b, t in enumerate(T)])
    cm = shade(G.reshape(-1, 3), 1.).reshape(G.shape)*np.array([.74, .64, .52])*np.array([[R.uniform(.62, 1.05) for _ in S] for _ in T])[..., None]
    uv = np.stack(np.meshgrid(S, T), -1)/mason.STONE.metres
    u0, v0, s_ = mason.calm(chance(("bed", seed)), .24, .24)
    uv = np.array([u0, v0])+np.abs((uv*mason.STONE.metres/.24) % 2-1)*.24/mason.STONE.metres*s_
    if keep is None:
        m.grid("SrWhite", G, uv, cm, True, flip=False)
    else:
        for b in range(ny):
            for a in range(nx):
                if keep((S[a]+S[a+1])/2, (T[b]+T[b+1])/2):
                    i = [(b, a), (b, a+1), (b+1, a+1), (b+1, a)]
                    m.quad("SrWhite", *[G[q] for q in i], [uv[q] for q in i], np.array([cm[q] for q in i]), [n]*4)
    for j in range(k):
        s = -(long*.52 if j % 2 else 0)-R.uniform(0, .02)
        while s < L-1e-6:
            w = long*R.uniform(.88, 1.12)
            if R.random() < .12:
                w *= .55          # a header or a half bat
            a, b = max(0., s), min(L, s+w)
            s += w
            if b-a < .035 or keep and not keep((a+b)/2, (j+.5)*h):
                continue
            x0, x1 = a+(gap/2 if a > 0 else 0), b-(gap/2 if b < L else 0)
            y0, y1 = j*h+gap/2+R.uniform(-.0015, .002), (j+1)*h-gap/2+R.uniform(-.002, .0015)
            e = .007
            ring = [(x0+e, y0), ((x0+x1)/2+R.uniform(-.03, .03), y0), (x1-e, y0), (x1, y0+e), (x1, y1-e), (x1-e, y1), ((x0+x1)/2+R.uniform(-.03, .03), y1), (x0+e, y1), (x0, y1-e), (x0, y0+e)]
            ring = np.array(ring)+np.array([[R.uniform(-.0022, .0022), R.uniform(-.0022, .0022)] for _ in ring])*np.array([[a > 0 and b < L, 1]])
            mid = np.array([(x0+x1)/2, (y0+y1)/2])
            low = np.zeros(10)
            if R.random() < chipped:          # what frost and pots have knocked off
                q = R.choice(((9, 0), (2, 3), (4, 5), (7, 8), (1,), (6,)))
                for i in q:
                    ring[i] += (mid-ring[i])*np.array([R.uniform(.05, .22), R.uniform(.22, .55)])*(1 if len(q) > 1 else .7)
                    low[i] = R.uniform(.004, .010)
            d, t1, t2 = R.uniform(*out), R.uniform(-.018, .018), R.uniform(-.05, .05)
            deep = lambda q, lo=0.: d+(q[0]-mid[0])*t1+(q[1]-mid[1])*t2-lo
            put = lambda q, z: at+u*q[0]+v*q[1]+n*z
            inner = mid+(ring-mid)*np.array([1-.008/max(.03, (x1-x0)/2), 1-.007/((y1-y0)/2)])
            c = C[R.randrange(len(C))]
            fx, fy = R.choice((-1, 1)), R.choice((-1, 1))
            T_ = lambda q: (c[0]+(c[1]-c[0])*(.5+fx*.40*(q[0]-mid[0])/max(.05, w/2)), 1-(c[3]-(c[3]-c[2])*(.5+fy*.36*(q[1]-mid[1])/(h/2))))
            fire = R.random()
            tone = (np.array([.40, .33, .34]) if fire < .14 else np.array([1.12, .98, .80]) if fire < .26 else np.array([.86, .80, .76]))*R.uniform(.78, 1.16)
            lime = R.random() < .22
            f0 = [put(q, deep(q, l)) for q, l in zip(inner, low)]
            f1 = [put(q, deep(q, l)-.0055) for q, l in zip(ring, low)]
            f2 = [put(mid+(q-mid)*np.array([1.01, 1.03]), -.003) for q in ring]
            cen = put(mid, deep(mid)+R.uniform(-.0015, .003))
            crust = [np.array([1.25, 1.2, 1.1])*np.array([1., 1.18, 1.3]) if lime and R.random() < .35 else np.ones(3)*R.uniform(.80, 1.06) for _ in ring]
            for i in range(10):
                l = (i+1) % 10
                o = [unit((ring[z]-mid)[0]*u+(ring[z]-mid)[1]*v*2.2) for z in (i, l)]
                m.tris("SrHearth", [cen, f0[i], f0[l]], [T_(mid), T_(inner[i]), T_(inner[l])], shade([cen, f0[i], f0[l]], np.array([tone, tone*crust[i], tone*crust[l]])), [n, unit(n+o[0]*.25), unit(n+o[1]*.25)])
                if fine:
                    m.quad("SrHearth", f1[i], f1[l], f0[l], f0[i], [T_(ring[i]), T_(ring[l]), T_(inner[l]), T_(inner[i])], shade([f1[i], f1[l], f0[l], f0[i]], np.array([tone*.80, tone*.80, tone*crust[l], tone*crust[i]])), [unit(n+o[0]), unit(n+o[1]), unit(n+o[1]*.4), unit(n+o[0]*.4)])
                m.quad("SrHearth", f2[i], f2[l], (f1 if fine else f0)[l], (f1 if fine else f0)[i], [T_(ring[i]), T_(ring[l]), T_(ring[l]), T_(ring[i])], shade([f2[i], f2[l], f1[l], f1[i]], np.array([tone*.30, tone*.30, tone*.75, tone*.75])), [o[0], o[1], o[1], o[0]])


def log(m, a, b, r, seed=0, half=False, turn=0., col=1.):
    """A billet with its bark on and its rings at both ends; half: split down its heart, the raw face turned `turn` from up. 40 triangles."""
    g = np.random.default_rng([117, abs(int(seed))])
    a, b = V(*a), V(*b)
    f = unit(b-a)
    x = unit(np.cross(f, Z))
    y = np.cross(x, f)
    k = 7 if half else 11
    A = (np.linspace(math.pi, math.tau, k+1) if half else np.linspace(0, math.tau, k+1))+turn
    Q = r*(1+g.uniform(-.09, .09, k+1))
    Q[-1] = Q[0] if not half else Q[-1]
    L = np.linalg.norm(b-a)
    S = np.array([0, .5, 1.])
    G = np.array([[a+f*s*L+(x*math.cos(t)+y*math.sin(t))*q*(1+.04*math.sin(4*t+5*s)) for t, q in zip(A, Q)] for s in S])
    v = DARK.v("beam0", np.abs(np.linspace(0, 2, k+1) % 2-1)*.9+.05)
    u0 = g.random()
    m.grid(DARK.mat, G, np.stack(np.broadcast_arrays((u0+S*L/2)[:, None], np.asarray(v)[None]), -1), np.array([1.05, .86, .70])*col*g.uniform(.75, 1.1), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, k//2]-a) < 0))
    pale = np.array([1.32, 1.02, .66])*col*g.uniform(.82, 1.05)
    for i, way in ((0, -f), (2, f)):
        c = (G[i, 0]+G[i, -1])/2 if half else a+f*S[i]*L
        h = WOOD.tall("end")
        uv = lambda q: (.3+((q-a) @ x)/2, float(WOOD.v("end", np.clip(.5+((q-a) @ y)/h, .03, .97))))
        for j in range(k):
            t = [c, G[i, j], G[i, j+1]]
            if mesh.normal(t) @ way < 0:
                t = t[::-1]
            m.tris(WOOD.mat, t, [uv(q) for q in t], np.array([pale if q is c else pale*.80 for q in t]), [way]*3)
    if half:
        q = [G[0, 0], G[0, -1], G[2, -1], G[2, 0]]
        uv = [(u0, float(WOOD.v("beam1", .1))), (u0, float(WOOD.v("beam1", .8))), (u0+L/2, float(WOOD.v("beam1", .8))), (u0+L/2, float(WOOD.v("beam1", .1)))]
        if mesh.normal(q) @ (q[0]-G[0, k//2]) < 0:
            q, uv = q[::-1], uv[::-1]
        m.quad(WOOD.mat, *q, uv, pale*.92)


# ------------------------------------------------------------------------------------------------- the floor
def runner(w=1.5, l=.8, seed=0, col=(.92, .70, .42), rib=.034, step=.078):
    """A mat of thick cord, over one and under one: every rib across stands in knuckles, the next rib's in its gaps; dark between them, its ends frayed to loose strands. w along x. 4 triangles a knuckle."""
    m = Mesh()
    g = np.random.default_rng([118, abs(int(seed))])
    col = np.asarray(col, float)
    n, k = round(w/rib), round(l/step)
    m.quad(REED.mat, V(-w/2, -l/2, .004), V(w/2, -l/2, .004), V(w/2, l/2, .004), V(-w/2, l/2, .004), [(0, .5), (.1, .5), (.1, .52), (0, .52)], .16)
    edge = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 9), g.uniform(-.012, .012, 9))
    v0, v1 = (float(REED.v("cane", q)) for q in (.2, .5))
    for i in range(n):
        x = -w/2+(i+.5)*rib
        Y = np.linspace(-l/2+edge[i], l/2+edge[n-1-i], 2*k+1)
        up = np.array([(1. if (j//2+i) % 2 else .45) if j % 2 else .30 for j in range(2*k+1)])
        worn = 1-.30*math.exp(-((x-.1*w)/(.25*w))**2)*np.exp(-(Y/(.3*l))**2)
        H = .006+.0125*up*(.9+.2*g.random())
        half = rib*(.40+.20*up)
        G = np.array([[V(x-half[j], y, .004), V(x-half[j]*.15, y, H[j]), V(x+half[j], y, .004)] for j, y in enumerate(Y)])
        tone = col*g.uniform(.84, 1.08)
        C = np.array([[tone*.30*q, tone*(.22+.95*u_)*q, tone*.30*q] for u_, q in zip(up, worn)])
        uv = np.array([[((y+l)/1.1+.13*i, v) for v in (v0, (v0+v1)/2, v1)] for y in Y])
        m.grid(REED.mat, G, uv, C, True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[2] < 0))
    for s in (-1, 1):          # the long sides bound, the ends left loose
        craft.rope(m, [V(t*w/2, s*(l/2+.004)+g.uniform(-.004, .004), .010) for t in np.linspace(-1, 1, 13)], .0095, REED, sides=5, tail=False, col=col*.9)
        for i in range(round(l/.017)):
            y = -l/2+(i+.5)*.017
            e = V(s, g.normal(0, .35), 0)
            q = V(s*(w/2-.01), y, .012)
            craft.rope(m, [q, q+e*.022-Z*.005, q+e*g.uniform(.035, .075)+V(0, g.normal(0, .010), -.008)], .0024, REED, sides=3, tail=False, col=col*g.uniform(.8, 1.25))
    return m

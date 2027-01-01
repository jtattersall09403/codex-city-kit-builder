"""The soft, the pitted and the lit: what a flat card or a clean box cannot show.

    trove.hidelamp(.46, .175, .42)           # one round of oiled hide in a pegged frame of six posts, hung at z = 0
    trove.mattress(1.96, .88, .19)           # striped tick over reed: it swallows a held pallet that lies inside it
    trove.throw(1.1, .84, .30)               # a blanket kicked down a bed, over its edge at -y
    trove.lining(1.2, 4.1, .72)              # boards round a stair hole, wet to a line, weed on them
    PITTED                                   # a stock of old limestone for mason.dressed / stones (stock=)

Sheets: SrAmber (a round of hide with a lamp behind it), SrPitted (a metre of worn limestone), SrTick (half a metre of striped ticking)."""
import numpy as np

import stock
import weave
from stock import BEAST, IRON, REED, WOOD, YARN, Mesh, V, Z, chance, craft, math, unit
from lite import joinery  # noqa: E402
from sheets import field, hide  # noqa: E402

lin = lambda c: (np.asarray(c, 'f4')/255)**2.2
sm = lambda a, lo, hi: field.ease(a, lo, hi)
mix = field.mix


# ------------------------------------------------------------------------------------------------------------- sheets
def amber(n=1024):
    """One round of scraped hide for a lantern, u once round it: clouds of thick and thin, three laced seams, smoke at its top and foot, and the lamp low behind it."""
    nz = lambda s, lo, hi, be=1.5: field.noise(s, lo, hi, be, shape=(n, n))
    y, x = (np.mgrid[0:n, 0:n]+.5)/n
    c, h, thick, v = hide._skin(hide.Hide(base=(168, 116, 62), dark=(80, 44, 22), veins=0., smoke=.25, seed=61), n, (n, n))
    cloud = sm(nz(5, 1, 7)+.45*nz(6, 6, 26), -1.3, 1.7)
    fine = nz(7, 30, 160, .8)
    s = np.abs((x*3+.5+.012*nz(8, 1, 6)) % 1-.5)/3          # how far from a seam
    seam, edge = np.exp(-(s/.0035)**2), np.exp(-s/.020)
    thong = (np.abs((y*17) % 1-.5) < .16)*(s < .012)
    end = np.exp(-y/.055)+np.exp(-(1-y)/.045)
    crease = np.exp(-(nz(9, 2, 9, 1.8)/.028)**2)*sm(nz(10, 1, 6), .2, 1.4)
    dark = np.clip(.55*edge+.55*end+.22*crease, 0, .9)
    lamp = np.exp(-((y-.60)/.34)**2)*.78+.22
    t = np.clip(lamp*(.50+.55*cloud+.05*fine)*(1-.85*dark)*(1-.8*seam), 0, 1)
    t = np.where(thong, t*.35, t)
    glow = np.stack([t*1.0, t**1.6*.50, t**2.7*.13], -1)
    c = mix(c, lin((70, 42, 24)), dark)
    return c.clip(0, 1).astype('f4'), (h*.6+.0016*edge-.002*seam+.003*thong+.0012*crease).astype('f4'), np.full((n, n), .22, 'f4'), 1., None, glow.clip(0, 1).astype('f4')


def pitted(n=1024):
    """A metre of soft limestone that has stood in wet air: eaten into pits and hollows, grey crust on what stands proud, rust and lichen in patches."""
    nz = lambda s, lo, hi, be=1.5: field.noise(s, lo, hi, be, shape=(n, n))
    big, mid, fine = nz(31, 1, 6), nz(32, 5, 30), nz(33, 40, 300, .6)
    many = sm(nz(34, 2, 9), -.9, 1.2)                         # the rock is sounder in some places
    deep = sm(nz(35, 9, 42, .9), .95, 2.0)*many
    small = sm(nz(36, 40, 130, .5), 1.15, 2.1)*(.35+.65*many)
    pin = sm(nz(37, 120, 400, .2), 1.9, 2.8)
    vein = np.exp(-(nz(38, 2, 14, 1.5)/.022)**2)*sm(nz(39, 1, 6), .0, 1.2)
    h = .006*big+.0035*mid+.0007*fine-.0130*deep-.0055*small-.0016*pin-.0060*vein
    c = mix(np.broadcast_to(lin((158, 150, 132)), (n, n, 3)), lin((186, 178, 160)), sm(mid+.5*fine, -1., 1.6))
    c = mix(c, lin((126, 116, 98)), .65*sm(big+.3*mid, .2, 1.8))
    c = mix(c, lin((150, 118, 76)), .45*sm(nz(40, 2, 10), .8, 2.1))
    c = mix(c, lin((112, 120, 84)), .50*sm(nz(41, 3, 24)+.4*fine, 1.2, 2.2))
    c = c*(1+.12*fine)[..., None]
    c = mix(c, lin((54, 46, 36)), np.clip(.46*deep+.34*small+.25*pin+.28*vein, 0, .55))
    return *field.develop(c.clip(0, 1), h.astype('f4'), np.full((n, n), .16, 'f4'), 1., 'plaster', 1.), 1.


def tick(n=512):
    """Half a metre of coarse ticking: thread over thread, a wide brown stripe between two thin ones, washed out and stained with sleep."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n
    nz = lambda s, lo, hi, be=1.5: field.noise(s, lo, hi, be, shape=(n, n))
    w = (x*4) % 1
    band = (np.abs(w-.5) < .15)*1.+(np.abs(np.abs(w-.5)-.235) < .022)*1.
    k = 84
    a, b = np.sin(math.pi*x*k)**2, np.sin(math.pi*y*k)**2
    over = (np.floor(x*k)+np.floor(y*k)) % 2
    thread = np.where(over > 0, a, b)
    c = mix(np.broadcast_to(lin((190, 172, 136)), (n, n, 3)), lin((112, 66, 52)), band*(.80+.14*nz(51, 20, 200, .5)).clip(.3, 1))
    c = mix(c, lin((134, 106, 70)), .55*sm(nz(52, 1, 7), .3, 1.9))
    c = c*(.50+.58*thread)[..., None]*(1+.10*nz(53, 30, 220, .5))[..., None]
    return c.clip(0, 1).astype('f4'), (.0010*thread+.0004*nz(54, 4, 20)).astype('f4'), np.full((n, n), .08, 'f4'), .5


for k_, f_, m_, s_, l_ in (("SrAmber", amber, 1., 1024, dict(gloss=20, spec=.15, glow=.9)), ("SrPitted", pitted, 1., 1024, dict(gloss=18, spec=.14)), ("SrTick", tick, .5, 512, dict(gloss=10, spec=.06, solid="cloth"))):
    stock.PAINT[k_], stock.SIZE[k_], stock.LOOKS[k_] = (f_, m_), s_, l_
    stock.mesh.TILE[k_] = m_
PITTED = craft.Stock("SrPitted", dict(all=(0., 1.)), 1., "stone")
TICK = craft.Stock("SrTick", dict(all=(0., 1.)), .5, "cloth")


def _faced(m, mat, G, U, C, out, both=0.):
    """A grid whose face looks `out` (a vector at its middle), its other face at `both` of its tone."""
    G = np.asarray(G, float)
    i, j = G.shape[0]//2, G.shape[1]//2
    f = bool(np.cross(G[i, j]-G[i, j-1], G[i, j]-G[i-1, j]) @ np.asarray(out, float) < 0)
    C = np.broadcast_to(np.asarray(C, float), G.shape)
    m.grid(mat, G, U, C, True, flip=f)
    if both:
        m.grid(mat, G, U, C*both, True, flip=not f)


def _run(G):
    """Metres along both ways of a grid, as a cloth is laid out flat."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0))]
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]
    return np.meshgrid(s, t)


# ------------------------------------------------------------------------------------------------------------- a lamp
def hidelamp(high=.44, r=.17, drop=.5, seed=0):
    """A hall's lantern: one round of oiled hide, drawn in a little between its hoops, behind six squared posts pegged through a thick foot and a low roof of black oak; on a chain from a ring at z = 0.
    2,600 triangles. Its `fires` are set."""
    import finery
    m = Mesh()
    R = chance(("trove lamp", seed))
    top, n = -drop, 6
    foot = top-.17-high
    oak = np.array([.95, .74, .60])
    craft.turned(m, (0, 0, .004), -Z, [(0, .03), (.004, .055), (.014, .052), (.020, .02)], IRON, "plate", 10, .7)
    finery.ring(m, (0, 0, -.036), .030, .007, .8)
    craft.chain(m, [V(0, 0, -.062), V(0, 0, top+.055)], IRON, "bar", link=.072, bar=.009, col=.85)
    finery.ring(m, (0, 0, top+.032), .036, .007, .8)
    craft.turned(m, (0, 0, top+.006), -Z, [(0, .008), (.006, .022), (.024, .030), (.030, .030)], IRON, "plate", 8, .6)
    K = [V(math.cos(k*math.tau/n+.26), math.sin(k*math.tau/n+.26), 0) for k in range(n)]
    for k in range(n):
        a, b = K[k], K[(k+1) % n]
        for z, q, h, w, c in ((foot-.012, r+.050, .046, .075, .62), (foot+high+.018, r+.052, .046, .072, .70), (foot+.046, r+.018, .020, .030, .80), (foot+high-.022, r+.018, .020, .030, .80)):
            craft.member(m, a*q+Z*(z+h/2), b*q+Z*(z+h/2), w, h, WOOD, "beam1", arris=.007, col=c*oak, seed=seed+k)
        p = a*(r+.030)
        craft.member(m, p+Z*(foot-.03), p+Z*(foot+high+.085), .040, .040, WOOD, "beam0", arris=.007, up=a, col=oak*R.uniform(.72, .92), seed=seed+k+9)
        for z in (foot+.012, foot+high+.040):          # pegs through the joints, a little proud
            o = unit(a+V(-a[1], a[0], 0)*.0)
            craft.turned(m, a*(r+.080)+Z*z, o, [(-.02, .010), (.012, .0095), (.018, .006), (.019, .001)], WOOD, "beam0", 6, oak*1.25)
        P = [a*(r+.105)+Z*(foot+high+.060), b*(r+.105)+Z*(foot+high+.060), b*.034+Z*(top-.014), a*.034+Z*(top-.014)]          # its roof: six boards, and a batten over each joint
        u = unit(b-a)
        q = np.array([[(p_ @ u)/2+.3, math.hypot(*p_[:2])/2*.5] for p_ in P])
        v0, v1 = (float(WOOD.v("beam1", t)) for t in (.1, .9))
        m.quad("SrOak", *P, [(x, v0+(v1-v0)*min(1, y/.08)) for x, y in q], oak*R.uniform(.6, .8))
        m.quad("SrOak", *[p_-Z*.016 for p_ in P[::-1]], [(x, v0+(v1-v0)*min(1, y/.08)) for x, y in q[::-1]], oak*.25)
        m.quad("SrOak", P[1], P[0], P[0]-Z*.016, P[1]-Z*.016, [(0, v0), (.1, v0), (.1, v0+.008), (0, v0+.008)], oak*.7)
        craft.member(m, a*(r+.112)+Z*(foot+high+.060), a*.030+Z*(top-.008), .026, .014, WOOD, "beam1", arris=.004, up=a*.4+Z, col=oak*.62, seed=seed+k+20)
        m.tris("SrOak", np.array([b*(r+.05)+Z*(foot-.006), a*(r+.05)+Z*(foot-.006), V(0, 0, foot-.006)]), np.array([(.1, v0), (.2, v0), (.15, v1)]), oak*.20)
    X, Y = np.meshgrid(np.linspace(0, 1, 25), np.linspace(0, 1, 7))
    A = X*math.tau+.26
    rr = (r-.002)*(1-.045*np.sin(math.pi*Y)+.012*np.sin(3*A)*np.sin(math.pi*Y))
    G = np.stack([rr*np.cos(A), rr*np.sin(A), foot+.036+(high-.030)*Y], -1)
    n_ = G*np.array([1, 1, 0])
    f = bool(np.cross(G[3, 1]-G[3, 0], G[4, 0]-G[3, 0]) @ n_[3, 0] < 0)
    m.grid("SrAmber", G, np.stack([X, Y], -1), np.array([1., .97, .92]), True, flip=f)
    finery.dark(m)
    m.fires = [dict(kind="lantern", at=[0, 0, foot+high*.45], light=True, fixture="built in")]
    return m


# ------------------------------------------------------------------------------------------------------------- a bed
def mattress(l=1.96, w=.88, h=.19, seed=0, col=1.):
    """Ticking stuffed with reed, its head at +x and its foot on z = 0: full sides, a hollow where people lie, creases that run out of it, buttons of cord, a corded edge. 1,500 triangles."""
    m = Mesh()
    R = chance(("mattress", seed))
    s = lambda n: np.sin(np.linspace(-1, 1, n)*math.pi/2)*.55+np.linspace(-1, 1, n)*.45
    u, v = np.meshgrid(s(27), s(19))
    e = lambda a, n: np.sqrt(np.clip(1-np.abs(a)**n, 0, 1))
    body = e(u, 26)*e(v, 12)
    X, Y = u*l/2, v*w/2
    lie = np.exp(-((X+.05)/(l*.34))**2-((Y-.03)/(w*.27))**2)
    z = h*body-.030*lie*body
    for _ in range(11):          # creases, out from the hollow
        cx, cy, a = R.uniform(-l*.40, l*.40), R.choice((-1, 1))*R.uniform(.14, .40)*w, R.uniform(-.6, .6)+math.pi/2
        p, q = (X-cx)*math.cos(a)+(Y-cy)*math.sin(a), -(X-cx)*math.sin(a)+(Y-cy)*math.cos(a)
        z = z-.014*np.exp(-(q/.030)**2-(p/.16)**2)*body+.007*np.exp(-((q-.05)/.035)**2-(p/.16)**2)*body
    G = np.stack([X+.008*np.sin(Y*9+seed), Y+.010*np.sin(X*5+seed)*np.abs(v)**3, z], -1)
    a, b = _run(G)
    C = np.clip(.72+.34*body**2-.20*lie*0-np.clip((.6-body), 0, 1)*.35, .3, 1.1)
    _faced(m, TICK.mat, G, np.stack([b/.5, a/.5], -1), C[..., None]*np.ones(3)*col, Z)
    edge = lambda k: [V(x*l/2*.985, y*w/2*.985, h*k) for x, y in [(math.copysign(abs(math.cos(t))**.16, math.cos(t)), math.copysign(abs(math.sin(t))**.16, math.sin(t))) for t in np.linspace(0, math.tau, 41)]]
    craft.rope(m, edge(.66), .0075, REED, "braid", sides=5, tail=False, col=np.array([.86, .72, .56])*col)
    return m


def throw(l=1.1, w=.84, drop=.30, seed=0, row="indigo", col=1., lie=0., thick=.016):
    """A woollen blanket that somebody kicked off: it lies over the top of a bed (z = 0, across y) in heaped soft folds, and its near half slides over the edge at y = -w/2 and hangs, its hem not level. 1,800 triangles."""
    m = Mesh()
    R = chance(("throw", seed))
    p = [R.uniform(0, 6.28) for _ in range(6)]
    nx, ny = 30, 20
    s = np.linspace(0, 1, nx)
    far, Lw = w*.42, w*.92
    L = Lw+drop
    T = np.linspace(0, 1, ny)
    G, C = [], []
    for t in T:
        q = t*L                      # how far over the cloth, from its far edge
        row_, c_ = [], []
        for a in s:
            x0 = (a-.5)*l
            k = (1-abs(2*a-1)**6)
            f = (math.sin(a*15+p[0]+2.2*math.sin(q*3+p[1])+1.3*math.sin(a*6+p[5]))*.5+.5)*(.55+.45*math.sin(a*5+q*4+p[4]))
            g = math.sin(a*31+p[2]+2.1*math.sin(q*4.4+p[3]))*.5+.5
            hi = (.050*max(0., f)**1.4+.022*g)*(.35+.65*k)
            d = drop*(1+.16*math.sin(a*7+p[4])+.07*math.sin(a*17+p[5]))
            squeeze = x0*(1-.10*math.sin(q*3.2+p[1]))
            if q < Lw:
                y, z = far-q+.02*math.sin(a*9+p[3]), hi+.004
                over = max(0., 1-(Lw-q)/.07)
                z -= .018*over**2
            else:
                h_ = (q-Lw)/drop*d
                y, z = -w/2-.012-hi*.85-.020*math.sin(min(1., h_/.05)*math.pi/2), -h_-.006
            row_.append(V(squeeze, y, z))
            c_.append(.52+.62*(.7*f+.3*g))
        G.append(row_)
        C.append(c_)
    G, C = np.array(G), np.array(C)
    weave.cloth(m, G, np.asarray(col, float)*np.ones(3), "wool", 1.6, thick, [np.asarray(c, float)*np.asarray(col, float) for c in _bands(row, T*L)], YARN, hem=False, under=.6, out=(0, 0, 1), tone=C[..., None])
    for e in (G[-1], G[:, 0], G[:, -1]):
        craft.rope(m, list(e), thick*.55, REED, "braid", sides=4, tail=False, col=np.array(weave.PLAIN[row])*.8*np.asarray(col, float))
    return m


def _bands(row, s):
    return weave.stripes(row, s)


# ------------------------------------------------------------------------------------------------------------- a hole in a floor
def lining(w=1.2, l=4.1, deep=.72, tide=.34, sides="nesw", seed=0, W=WOOD):
    """What keeps a stair hole from fraying: upright boards round its four sides under the floor (z = 0, the hole's middle at the origin), a worn kerb on top, black and green below `tide`, a pale line of salt, and soft weed that
    hangs from the line. 3,500 triangles."""
    m = Mesh()
    R = chance(("lining", seed))
    for s, a, b in (("n", V(w/2, l/2, 0), V(-w/2, l/2, 0)), ("e", V(w/2, -l/2, 0), V(w/2, l/2, 0)), ("s", V(-w/2, -l/2, 0), V(w/2, -l/2, 0)), ("w", V(-w/2, l/2, 0), V(-w/2, -l/2, 0))):
        if s not in sides:
            continue
        t, L = unit(b-a), math.dist(a, b)
        o = V(-t[1], t[0], 0)          # into the hole
        n = max(2, round(L/.17))
        for k in range(n):
            x0, x1 = L*k/n+.003, L*(k+1)/n-.003
            d, c, q = deep*R.uniform(.94, 1.04), R.uniform(.62, .92), R.uniform(.0, .012)
            zs = [-.01, -tide*.55, -tide+.03, -tide-.02, -tide-.10, -d]
            col = np.array([[.95, .86, .74], [.82, .74, .62], [1.25, 1.2, 1.02], [.42, .48, .32], [.34, .42, .28], [.26, .32, .24]])*c
            X = np.array([x0, x0+.006, x1-.006, x1])
            G = np.array([[a+t*x+o*(q+(.018 if 0 < i < 3 else .008))+Z*z for i, x in enumerate(X)] for z in zs])
            v0, v1 = (float(W.v("beam1" if k % 2 else "beam0", e)) for e in (.04, .96))
            U = np.array([[(z/2+k*.37, v0+(v1-v0)*(x-x0)/(x1-x0)) for x in X] for z in zs])
            _faced(m, W.mat, G, U, np.repeat(col[:, None], 4, 1), o)
            if R.random() < .75:
                frond(m, a+t*R.uniform(x0, x1)+o*(q+.022)-Z*(tide+R.uniform(-.02, .05)), o*.35-Z+t*R.uniform(-.25, .25), R.uniform(.14, .34), R.uniform(.016, .030), o, R, np.array([.30, .46, .16])*R.uniform(.7, 1.3))
        craft.member(m, a-t*.03+Z*.012, b+t*.03+Z*.012, .085, .045, W, "beam1", arris=.012, col=(.86, .78, .66), seed=seed+ord(s))
    return m


def frond(m, p, way, l, w, out, R, col=(.35, .45, .2), n=6, fall=0.):
    """One blade of soft weed with a bend and a ruffled edge, rooted at p: a strip of two cells across, both faces. fall: how fast it turns down as it goes."""
    way, out = unit(way), unit(out)
    x = unit(np.cross(way, out))
    a, b = R.uniform(0, 6.28), R.uniform(.5, 1.)
    P, P0 = [], V(*p)
    d = way
    for i in range(n+1):
        t = i/n
        hw = w*(.45+1.1*t-1.45*t*t*t)*.5+.0015
        cup = hw*.55
        ruff = .32*hw*math.sin(5*t*2.4+a)
        P.append([P0-x*hw+out*(cup+ruff), P0, P0+x*hw+out*(cup-ruff)])
        d = unit(d+(out*math.sin(3.6*t+a)*.34*b+x*math.sin(2.9*t+a*1.7)*.30*b)*.8-Z*fall)
        P0 = P0+d*l/n
    G = np.array(P)
    T = np.linspace(0, 1, n+1)[:, None]
    U = np.stack([np.broadcast_to(T*l/4+.2, (n+1, 3)), np.broadcast_to(np.array([float(WOOD.v("beam0", e)) for e in (.3, .4, .5)]), (n+1, 3))], -1)
    C = np.asarray(col, float)*(np.array([1.15, .62, 1.15])[None, :, None])*(.65+.6*T[..., None])
    for f in (False, True):
        m.grid(WOOD.mat, G, U, C, True, flip=f)


def weedbed(r=1.4, tall=(.5, 1.5), n=70, seed=0, col=(.24, .36, .15)):
    """Weed that stands up from a bed in clumps, each blade broad and soft, bent the one way the water goes. 4,500 triangles."""
    m = Mesh()
    R = chance(("weedbed", seed))
    while n > 0:
        x, y, k = R.gauss(0, r*.5), R.gauss(0, r*.4), R.randrange(4, 9)
        for _ in range(k):
            o = unit(V(R.gauss(0, 1), R.gauss(0, 1), 0))
            frond(m, (x+R.gauss(0, .06), y+R.gauss(0, .06), -.05), Z+o*.16+V(.12, .05, 0), R.uniform(*tall), R.uniform(.035, .075), o, R, np.array(col)*R.uniform(.6, 1.35)*np.array([R.uniform(.9, 1.3), 1, 1]), 8)
        n -= k
    return m


def moss(a, b, out, n=34, seed=0, long=(.16, .55), col=(.34, .48, .18), wide=(.018, .042), seg=6):
    """Soft weed over the edge of a stone from a to b: fronds that lie back on its top, turn over the edge and hang with a bend, in tufts of three to six. 4,000 triangles."""
    m = Mesh()
    R = chance(("moss", seed))
    a, b, o = V(*a), V(*b), unit(out)
    while n > 0:
        p, k = a+(b-a)*R.random(), R.randrange(3, 7)
        for _ in range(k):
            q = p+unit(b-a)*R.gauss(0, .07)
            frond(m, q-o*.05+Z*.012, o*1.1+Z*.1+unit(b-a)*R.uniform(-.4, .4), R.uniform(*long), R.uniform(*wide), o+Z*.8, R, np.array(col)*R.uniform(.6, 1.35), seg, fall=.34*6/seg)
        n -= k
    return m


# ------------------------------------------------------------------------------------------------------------- nets
def floats(w=2.6, d=1.7, sag=.6, seed=0, balls=((.40, .42, .12), (.66, .60, .10)), cell=.11):
    """A net slung under a roof by its corners at z = 0 with glass floats lying in its belly, each sunk where it pulls the twine down. balls: (u, v, how big). 3,500 triangles."""
    import finery
    import hang
    m = Mesh()
    R = chance(("floats", seed))
    nt, k = finery.netting, 1+1.5*(sag/max(min(w, d), .3))**2          # netting.hammock by its four corners bellies to half its width: this one is tied at the middle of each side as well
    n, r_ = round(w*k/cell)//2*2, round(d*k/cell)//2*2
    u, v = np.meshgrid(np.linspace(-.5, .5, n+1), np.linspace(-.5, .5, r_+1))
    P = np.stack([u*w, v*d, -.3*sag*np.cos(math.pi*u)*np.cos(math.pi*v)], -1)+np.array([[[R.gauss(0, .006) for _ in range(3)] for _ in range(n+1)] for _ in range(r_+1)])
    pin = np.zeros(P.shape[:2], bool)
    for i, j in ((0, 0), (0, n//2), (0, n), (r_//2, 0), (r_//2, n), (r_, 0), (r_, n//2), (r_, n)):
        pin[i, j] = True
        P[i, j] = V(u[i, j]*w, v[i, j]*d, R.uniform(-.05, .05))
        craft.rope(m, [P[i, j], P[i, j]+Z*.14], .008, REED, sides=4, tail=False)
    P = nt.settle(P, (d*k/r_, w*k/n), pin)
    for u_, v_, r in balls:
        P[..., 2] -= r*.9*np.exp(-(((u+.5-u_)*w)**2+((v+.5-v_)*d)**2)/(r*1.5)**2)*~pin
    nt.lay(m, P, finery.TWINE, 1., 1.2, False, (w*k, d*k))
    for q in (P[0], P[-1], P[:, 0], P[:, -1]):
        craft.rope(m, list(q[::2]), .007, REED, sides=4, tail=False)
    for u, v, r in balls:
        q = P[round(v*(P.shape[0]-1)), round(u*(P.shape[1]-1))]
        hang.glassball(m, q+Z*r*.92, r, R.choice([(.40, .95, .70), (.45, .80, .95), (.55, .95, .62)]), True)
    return m


# ------------------------------------------------------------------------------------------------------------- what hangs to dry
def poppies(m, q, R, s=1.):
    """Dry poppy heads on their stalks, tied at the neck, heads down and apart."""
    for k in range(9):
        a, L = k*2.4, R.uniform(.24, .40)*s
        o = V(math.cos(a), math.sin(a), 0)*R.uniform(.03, .11)*s
        e = q+o-Z*L
        craft.rope(m, [q+o*.05+Z*.05, q+o*.25-Z*L*.45, e], .0032, REED, sides=3, tail=False, col=(.80, .76, .48))
        r = R.uniform(.017, .026)*s
        craft.turned(m, e+Z*.004, unit(o*.3-Z), [(0, .004), (r*.3, r*.62), (r*1.0, r), (r*1.7, r*.80), (r*2.05, r*.42), (r*2.1, r*.72), (r*2.3, r*.70), (r*2.32, .001)], BEAST, "bone", 7, np.array([.70, .60, .40])*R.uniform(.75, 1.1))
    weave.lash(m, q-Z*.02, Z, .014*s, 4, .0045, 0, per=7, sides=3)


def rushes(m, q, R, s=1.):
    """A sheaf of flowering rush: long thin stalks that flare from the tie, each ending in a brown club."""
    for k in range(13):
        a, L = k*2.4+R.uniform(-.3, .3), R.uniform(.34, .54)*s
        o = V(math.cos(a), math.sin(a), 0)*R.uniform(.02, .15)*s
        e = q+o-Z*L
        craft.rope(m, [q-o*.25+Z*.09, q, q+o*.35-Z*L*.5, e], .0030, REED, sides=3, tail=False, col=(.86, .80, .46))
        if k % 3:
            craft.turned(m, e+Z*.085*s, unit(o*.5-Z), [(0, .002), (.006, .0075*s), (.070*s, .0085*s), (.078*s, .002), (.10*s, .001)], REED, "braid", 6, np.array([.52, .34, .20])*R.uniform(.8, 1.2))
    weave.lash(m, q, Z, .018*s, 5, .005, 0, per=7, sides=3)


def garlic(m, q, R, s=1.):
    """A plait of garlic: pale bulbs up both sides of a braid of their own leaves."""
    craft.rope(m, [q+Z*.02, q-Z*.20*s, q-Z*.44*s], .011, REED, "braid", sides=5, tail=False, col=(.92, .84, .62))
    for k in range(11):
        a, r = k*2.2, R.uniform(.022, .030)*s
        o = V(math.cos(a), math.sin(a), 0)*.010*s
        craft.turned(m, q+o-Z*(.05+.033*k)*s, unit(o/(.010*s)-Z*.9), [(0, r*.18), (r*.4, r*.35), (r*.9, r*.92), (r*1.5, r), (r*1.9, r*.6), (r*2.02, .002)], BEAST, "bone", 8, np.array([.66, .48, .36])*R.uniform(.55, 1.05))


DRY = dict(poppy=(poppies,), rush=(rushes,), garlic=(garlic,))          # hang.HARVEST counts their shapes, hang.AS names the item each is


# ------------------------------------------------------------------------------------------------------------- a dealer's room
def gilding(n=1024):
    """A quarter of a metre of carved and gilded moulding, laid out flat. Upper half, across the run from the sight to the back: pearls, a hollow of leaves, a torus of laid leaf bound with ribbon, a plain back. Lower half: plain leaf-gold.
    The gold is worn to its red ground where it stands proud and holds dirt where it is deep."""
    nz = lambda s, lo, hi, be=1.5: field.noise(s, lo, hi, be, shape=(n, n))
    v, u = (np.mgrid[0:n, 0:n]+.5)/n          # v down: 0 is the top of the sheet
    t = 1-v*2                                 # over the upper half: 1 at the top, 0 at its foot
    h, dark = np.zeros((n, n)), np.zeros((n, n))
    inside = lambda a, b: sm(t, a, a+.012)*(1-sm(t, b-.012, b))
    k = (u*20) % 1-.5                          # pearls
    q = np.hypot(k*.0125, (t-.085)*.125)/.0060
    w = inside(.02, .15)
    h += w*.0042*np.sqrt(np.clip(1-q*q, 0, 1))
    dark += w*np.clip(q-.55, 0, 1)
    x = (u*8) % 1-.5                           # leaves standing in the hollow, each with its rib and lobes, a dart between
    y = np.clip((t-.26)/.34, 0, 1)
    half = .47*np.sqrt(np.clip(1-((y-.36)/.66)**2, 0, 1))*(1+.13*np.cos(y*math.pi*2*3.5))
    e = np.abs(x)/np.maximum(half, 1e-3)
    w = inside(.25, .62)
    body = np.sqrt(np.clip(1-e**2.2, 0, 1))
    rib = np.exp(-(x/.035)**2)
    vein = np.cos((y*3.5+np.abs(x)*1.9)*math.pi*2)*np.clip(1-e, 0, 1)
    h += w*(.0038*body-.0016*rib*(y < .9)+.0007*vein*body)
    dark += w*(np.clip(e-.72, 0, .5)*1.9+.55*rib*(y < .9)+.25*np.clip(-vein, 0, 1)*body)
    d_ = np.abs((u*8) % 1-np.round((u*8) % 1))
    h += w*.0024*np.clip(1-d_/.07, 0, 1)*sm(y, .45, .7)
    y = (t-.78)/.12                            # a torus of leaves laid along it, a ribbon round it
    z = (u*10+.42*np.abs(y)) % 1
    w = inside(.66, .91)
    lap = z*np.clip(1.15-np.abs(y)**3, 0, 1)
    h += w*(.0030*lap-.0012*np.exp(-(y/.10)**2))
    dark += w*(.9*np.exp(-(z/.13)**2)+.45*np.exp(-(y/.09)**2)+.5*np.clip(np.abs(y)-.85, 0, .5))
    r = (u*2+.10*y) % 1
    rib = w*np.exp(-((r-.5)/.045)**6)
    h, dark = h*(1-rib)+rib*(.0040+.0006*np.cos(r*math.pi*2*40)), dark*(1-rib)+rib*.05
    dark += .8*sum(np.exp(-((t-a)/.010)**2) for a in (.155, .245, .63, .655, .915))*(v < .5)
    h, dark = np.where(v < .5, h, 0), np.where(v < .5, dark, .05)
    proud = np.clip((h-field.blur(h, 9))/.0012, 0, 1)
    wear = sm(nz(11, 3, 26)+.5*nz(12, 30, 160, .8), .35, 1.5)
    c = mix(np.broadcast_to(lin((196, 144, 58)), (n, n, 3)), lin((224, 180, 92)), sm(nz(13, 2, 16), -.8, 1.4))
    c = mix(c, lin((134, 58, 34)), np.clip(wear*(.30+.75*proud), 0, .85))          # bole
    c = mix(c, lin((96, 72, 48)), .5*sm(nz(14, 20, 120, .9), 1.5, 2.3))
    c = mix(c, lin((38, 24, 12)), np.clip(dark*.95, 0, .93))
    c = c*(1+.10*nz(15, 60, 300, .5))[..., None]
    gleam = np.clip(.62-.5*wear-.5*dark, .06, .7)
    return c.clip(0, 1).astype('f4'), (h+.00025*nz(16, 30, 200, .8)).astype('f4'), gleam.astype('f4'), .25


GILT = craft.Stock("SrGilt", dict(mould=(0., .5), plain=(.52, .98)), .25, "wood")
stock.PAINT["SrGilt"], stock.SIZE["SrGilt"], stock.LOOKS["SrGilt"] = (gilding, .25), 1024, dict(gloss=70, spec=.9, solid="wood")
stock.mesh.TILE["SrGilt"] = .25


def straw(m, w, d, z, swell=.07, seed=0, n=250, col=(1., .84, .50)):
    """Packing straw in a box of w by d: a dark bed, then whole stalks crossed over each other with the dark between them, bent, a few standing out over the edge. 12 triangles a stalk."""
    R = chance(("straw", seed))
    u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 7))
    bump = lambda x, y: z+swell*max(0., 1-abs(2*x/w)**2.6)*max(0., 1-abs(2*y/d)**2.6)+.012*math.sin(17*x+seed)*math.sin(19*y)
    G = np.array([[(x, y, bump(x, y)-.022) for x in np.linspace(-w/2, w/2, 9)] for y in np.linspace(-d/2, d/2, 7)])
    _faced(m, "SrFine", G, _fine("straw", .2+.6*u, .2+.6*v), (.62, .48, .28), Z)
    for k in range(n):
        q = k/n
        x, y, a, L = R.uniform(-.47, .47)*w, R.uniform(-.47, .47)*d, R.uniform(0, math.tau), R.uniform(.10, .26)
        e = V(math.cos(a), math.sin(a), 0)*L/2
        out = q > .86
        lift = -.016+.034*q
        P = [V(x, y, 0)+e*t for t in (-1, 0, 1)]
        for i, p in enumerate(P):
            if not out:
                p[0], p[1] = np.clip(p[0], -w*.49, w*.49), np.clip(p[1], -d*.49, d*.49)
            p[2] = bump(np.clip(p[0], -w/2, w/2), np.clip(p[1], -d/2, d/2))+lift+R.uniform(-.006, .010)+(.045*R.random() if out and i == 2 else 0)
        craft.rope(m, P, R.uniform(.0017, .0029), REED, "cane", sides=3, tail=False, col=np.array(col)*(.95+.60*q)*R.uniform(.8, 1.15))


def _fine(cell, a, b):
    import finery
    return finery.uv(cell, a, b)


def case(w=1.30, d=.36, h=1.66, n=5, seed=0, W=WOOD, col=.80):
    """A dealer's open bookcase against a wall at y = 0: two boarded sides, a shelf to each level with a moulded edge, a plaited back in a frame, a plinth and a cornice whose top is a shelf as well.
    Its levels are levels(h, n), the last one the top of its cornice; empty: what stands there is laid by goods rows."""
    import house
    m = Mesh()
    Ls = levels(h, n)
    R = chance(("case", seed))
    for s in (-1, 1):
        for k, (y0, y1) in enumerate(((-.004, -d*.52), (-d*.52-.003, -d+.012))):
            joinery.plank(m, V(s*(w/2-.016), (y0+y1)/2, .0), V(s*(w/2-.016), (y0+y1)/2, h-.03), abs(y1-y0), .030, W, up=(s, 0, 0), col=col*R.uniform(.86, 1.02), seed=seed+k+5*s, nails=0, split=0)
        joinery.beam(m, V(s*(w/2-.020), -d+.004, 0), V(s*(w/2-.020), -d+.004, h-.03), .054, .026, W, "beam1", up=(0, -1, 0), col=col*1.08, seed=seed+40+s, hewn=.3)          # a stile on its edge
    house.facing(m, (-w/2+.03, -.012), (w/2-.03, -.012), .10, h-.14, "mat", stock.COAST, seed=seed)
    for i, z in enumerate(Ls[:-1]):
        for k in range(2):
            joinery.plank(m, V(-w/2+.03, -d*(.25+.48*k)-.012, z-.014), V(w/2-.03, -d*(.25+.48*k)-.012, z-.014), d*.48-.006, .028, W, col=col*R.uniform(.9, 1.12), seed=seed+i*2+k+60, nails=0, split=0)
        joinery.moulding(m, [V(-w/2+.045, -d+.014, z-.026), V(w/2-.045, -d+.014, z-.026)], W, "cove", .024, (0, -1, 0), "beam1", col*1.1)
    top = Ls[-1]
    joinery.plank(m, V(-w/2-.03, -d/2-.010, top-.014), V(w/2+.03, -d/2-.010, top-.014), d+.05, .028, W, col=col*1.05, seed=seed+90, nails=0, split=0)
    path = [V(-w/2, -.01, top-.070), V(-w/2, -d, top-.070), V(w/2, -d, top-.070), V(w/2, -.01, top-.070)]
    joinery.moulding(m, path, W, "cove", .050, None, "beam1", col*1.1)
    joinery.beam(m, V(-w/2+.02, -d+.012, .055), V(w/2-.02, -d+.012, .055), .110, .026, W, "beam0", up=(0, -1, 0), col=col, seed=seed+91, hewn=.4)
    m.solid((0, -d/2, h/2), (w, d, h))
    return m


def levels(h=1.66, n=5):
    """The top of each shelf of case(), from the lowest up, the last its own top."""
    return [.135+(h-.135)*i/(n-1) for i in range(n)]


def tray(w=.36, d=.26, seed=0, W=WOOD, col=.62):
    """A dealer's sorting tray: a board, four low rims mitred and rounded, two bars across, a cloth in its foot. Coins and stones are laid in it by goods rows, .016 over its foot."""
    m = Mesh()
    joinery.plank(m, V(-w/2+.01, 0, .006), V(w/2-.01, 0, .006), d-.02, .012, W, col=col*.8, seed=seed, nails=0, split=0)
    for s in (-1, 1):
        joinery.beam(m, V(-w/2, s*(d/2-.008), .020), V(w/2, s*(d/2-.008), .020), .016, .040, W, "beam1", col=col*1.1, seed=seed+s, hewn=.3)
        joinery.beam(m, V(s*(w/2-.008), -d/2+.016, .020), V(s*(w/2-.008), d/2-.016, .020), .016, .038, W, "beam1", col=col*1.05, seed=seed+s+5, hewn=.3)
    u, v = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 5))
    G = np.stack([(u-.5)*(w-.03), (v-.5)*(d-.03), .0145+.0015*np.sin(9*u)*np.sin(7*v)], -1)
    _faced(m, "SrFine", G, _fine("velvet", .2+.5*u, .38+.24*v), (.9, .8, .75), Z)
    return m

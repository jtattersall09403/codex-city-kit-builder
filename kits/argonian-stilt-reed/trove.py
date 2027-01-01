"""The soft, the pitted and the lit: what a flat card or a clean box cannot show.

    trove.hidelamp(.46, .175, .42)           # one round of oiled hide in a pegged frame of six posts, hung at z = 0
    trove.mattress(1.96, .88, .19)           # striped tick over reed: it swallows a held pallet that lies inside it
    trove.throw(1.1, .84, .30)               # a blanket kicked down a bed, over its edge at -y
    trove.lining(1.2, 4.1, .72)              # boards round a stair hole, wet to a line, weed on them
    trove.netheap(1.0, .8, .34)              # a net dropped: cloths in folds and the thick gathers between them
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
    c, h, thick, v = hide._skin(hide.Hide(base=(190, 146, 92), dark=(92, 54, 30), veins=0., smoke=.25, seed=61), n, (n, n))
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
    glow = np.stack([t*1.0, t**1.45*.56, t**2.3*.20], -1)
    c = mix(c, lin((70, 42, 24)), dark)
    return c.clip(0, 1).astype('f4'), (h*.6+.0016*edge-.002*seam+.003*thong+.0012*crease).astype('f4'), np.full((n, n), .22, 'f4'), 1., None, glow.clip(0, 1).astype('f4')


def pitted(n=1024):
    """A metre of soft limestone that has stood in wet air: eaten into pits and hollows, grey crust on what stands proud, rust and lichen in patches."""
    nz = lambda s, lo, hi, be=1.5: field.noise(s, lo, hi, be, shape=(n, n))
    big, mid, fine = nz(31, 1, 6), nz(32, 5, 30), nz(33, 40, 300, .6)
    many = sm(nz(34, 2, 9), -.9, 1.2)                         # the rock is sounder in some places
    deep = sm(nz(35, 9, 42, .9), .75, 1.7)*many
    small = sm(nz(36, 40, 130, .5), 1.15, 2.1)*(.35+.65*many)
    pin = sm(nz(37, 120, 400, .2), 1.9, 2.8)
    vein = np.exp(-(nz(38, 2, 14, 1.5)/.022)**2)*sm(nz(39, 1, 6), .0, 1.2)
    h = .006*big+.0035*mid+.0007*fine-.0130*deep-.0055*small-.0016*pin-.0060*vein
    c = mix(np.broadcast_to(lin((168, 156, 130)), (n, n, 3)), lin((196, 184, 158)), sm(mid+.5*fine, -1., 1.6))
    c = mix(c, lin((126, 116, 98)), .65*sm(big+.3*mid, .2, 1.8))
    c = mix(c, lin((150, 118, 76)), .45*sm(nz(40, 2, 10), .8, 2.1))
    c = mix(c, lin((112, 120, 84)), .50*sm(nz(41, 3, 24)+.4*fine, 1.2, 2.2))
    c = c*(1+.12*fine)[..., None]
    c = mix(c, lin((54, 46, 36)), np.clip(.80*deep+.62*small+.45*pin+.55*vein, 0, .88))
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


def moss(a, b, out, n=34, seed=0, long=(.16, .55), col=(.34, .48, .18)):
    """Soft weed over the edge of a stone from a to b: fronds that lie back on its top, turn over the edge and hang with a bend, in tufts of three to six. 4,000 triangles."""
    m = Mesh()
    R = chance(("moss", seed))
    a, b, o = V(*a), V(*b), unit(out)
    while n > 0:
        p, k = a+(b-a)*R.random(), R.randrange(3, 7)
        for _ in range(k):
            q = p+unit(b-a)*R.gauss(0, .07)
            frond(m, q-o*.05+Z*.012, o*1.1+Z*.1+unit(b-a)*R.uniform(-.4, .4), R.uniform(*long), R.uniform(.018, .042), o+Z*.8, R, np.array(col)*R.uniform(.6, 1.35), 6, fall=.34)
        n -= k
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
        craft.turned(m, q+o-Z*(.05+.033*k)*s, unit(o/(.010*s)-Z*.9), [(0, r*.18), (r*.4, r*.35), (r*.9, r*.92), (r*1.5, r), (r*1.9, r*.6), (r*2.02, .002)], BEAST, "bone", 8, np.array([.80, .68, .54])*R.uniform(.7, 1.05))


DRY = dict(poppy=(poppies,), rush=(rushes,), garlic=(garlic,))          # hang.HARVEST counts their shapes, hang.AS names the item each is


# ------------------------------------------------------------------------------------------------------------- nets
def bunched(m, P, r=.035, col=1., seed=0, dense=.8):
    """Net gathered in the hand and let go: a thick soft roll of it along a path, puckered lengthwise, no two hands of it as thick."""
    import finery
    P = np.asarray(P, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(5, round(s[-1]/.055))
    T = np.linspace(0, s[-1], n)
    Q = np.stack([np.interp(T, s, P[:, i]) for i in range(3)], 1)
    D = np.gradient(Q, axis=0)
    D /= np.linalg.norm(D, axis=1)[:, None]
    X = np.cross(D, Z)
    X /= np.maximum(np.linalg.norm(X, axis=1), 1e-6)[:, None]
    Y = np.cross(X, D)
    A = np.linspace(0, math.tau, 10)
    R_ = r*(1+.22*np.sin(T*23+seed)+.16*np.sin(T*41+2*seed))*np.clip(np.minimum(T, s[-1]-T)/.06+.35, .35, 1)
    k = 1+.26*np.sin(4*A[None]+T[:, None]*6+seed)
    G = Q[:, None]+(R_[:, None]*k)[..., None]*(np.cos(A)[None, :, None]*X[:, None]+.72*np.sin(A)[None, :, None]*Y[:, None])
    C = (.50+.60*(k-.74)/.52)*(.62+.40*np.sin(A)[None])
    f = finery._up
    o = G[n//2, 2]-Q[n//2]
    a, b = _run(G)
    fl = bool(np.cross(G[n//2, 3]-G[n//2, 2], G[n//2+1, 2]-G[n//2, 2]) @ o < 0)
    m.grid(finery.NET, G, np.stack([(a+b)*2*dense*.7, (b-a)*2*dense*.7], -1), C.clip(.2, 1.2)[..., None]*np.ones(3)*col, True, flip=fl)


def netheap(w=1.0, d=.8, h=.34, seed=0, corks=7, col=1., dense=.72):
    """A wet net where it was let fall. Its heap is one cloth in folds that lean and double over, a dark one close under it; thick gathers of it lie across and run out on the boards; the head rope with its corks is over all.
    5,500 triangles."""
    import finery
    m = Mesh()
    R = chance(("netheap", seed))
    p = [R.uniform(0, 6.28) for _ in range(8)]
    n = 41
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))
    # square to round, so that no row of it closes to a point
    a, b = u*np.sqrt(1-v*v/2), v*np.sqrt(1-u*u/2)
    rr = np.hypot(a, b)
    an = np.arctan2(b, a)
    out = 1+.13*np.sin(2*an+p[0])+.10*np.sin(3*an+p[1])+.06*np.sin(7*an+p[2])
    X, Y = a*out*w/2, b*out*d/2
    def high(X, Y, r_):
        wx, wy = X+.06*np.sin(Y*9+p[3]), Y+.05*np.sin(X*8+p[4])
        f = 1-np.abs(np.sin(wx*13+5*wy+p[5]+1.2*np.sin(wy*7)))          # sharp-backed folds, broad between
        g = 1-np.abs(np.sin(wy*17-6*wx+p[6]))
        hump = np.clip(1-r_**1.7, 0, 1)
        two = .75+.25*np.sin(X*7+p[7])*np.cos(Y*6+p[1])
        return .006+h*hump*two*(.62+.34*f**1.4)+.055*f**1.6*np.clip(1.12-r_, 0, 1)+.030*g**2*np.clip(1.1-r_, 0, 1), f, g
    H, f, g = high(X, Y, rr)
    lean = .030*np.sin(wob := X*13+5*Y+p[5])
    under = np.stack([X*.95, Y*.95, np.maximum(H-.018, .003)], -1)
    a_, b_ = _run(under[::2, ::2])
    m.grid(finery.NET, under[::2, ::2], np.stack([a_*2*2.6, b_*2*2.6], -1), .30*col*np.ones(3), True, flip=finery._up(under))
    top = np.stack([X+lean*(rr < .95), Y+.6*lean*(rr < .95), H], -1)
    tone = np.clip(.42+.55*f**1.2+.24*g**2+.25*(H/h-.4), .25, 1.2)
    a_, b_ = _run(top)
    m.grid(finery.NET, top, np.stack([(a_+b_)*2*dense*.7, (b_-a_)*2*dense*.7], -1), tone[..., None]*np.ones(3)*col, True, flip=finery._up(top))
    at = lambda x, y: float(high(np.array(x), np.array(y), np.array(math.hypot(x/(w/2), y/(d/2))))[0])
    for k in range(4):          # the gathers
        t0, L = R.uniform(0, 6.28), R.uniform(.55, .85)
        q = [V(w*.5*(.15+.95*t)*math.cos(t0+L*2.2*t+k*1.6), d*.5*(.15+.95*t)*math.sin(t0+L*2.2*t+k*1.6), 0) for t in np.linspace(0, 1, 12)]
        bunched(m, [V(x[0], x[1], at(x[0], x[1])+.018) for x in q], R.uniform(.026, .040), col*R.uniform(.8, 1.05), seed+k, dense)
    P = []
    for i, b0 in enumerate(np.linspace(.6, .6+3.1*math.pi, 52)):          # the head rope
        r0 = .24+.72*i/51+.08*math.sin(2.3*b0+seed)
        x, y = w/2*r0*math.cos(b0), d/2*r0*math.sin(b0)
        P.append(V(x, y, at(x, y)+.016+.02*abs(math.sin(i*.7))))
    craft.rope(m, P, .0095, REED, sides=5, tail=False, col=(.70, .58, .42))
    for k in range(corks):
        i = 2+int((k+.5)*47/corks)
        finery.cork(m, P[i]+Z*.012, P[i+1]-P[i-1], .023, .060, R.uniform(.55, .9))
    m.solid((0, 0, h*.3), (w*.7, d*.7, h*.6))
    return m

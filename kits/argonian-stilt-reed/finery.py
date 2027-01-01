"""What is woven, knotted or strewn so finely that only a painted sheet can show it: a carpet knot by knot, worn velvet, figured curtains, a net of twine, a web, and the litter and stains of a store.

    finery.carpet(1.35, 1.95)                     # lies on z = 0, its length along y: medallion, vine borders, fringe
    finery.bench(1.25, .42, .46)                  # a low seat in a jointed frame, worn red velvet on it
    finery.curtain(.9, 1.15, 'teal')              # on its rod along x at z = 0, its rings, its hem
    finery.net(m, grid)                           # twine with its knots over any grid of points: soft where cords are stiff
    finery.netpile(1.2, .9, .22)                  # a net dropped in folds, its head rope and corks
    finery.patch(m, at, out, .5, 'damp')          # lime, damp, grit, straw: laid on a face
    finery.web(m, at, u, v, .4)

Sheets: SrFine (one picture, cut out), SrNet (half a metre of net, repeats), SrOak (old dark oak, the rows of SrWood: `dark(mesh)` puts it in SrWood's place)."""
import numpy as np

import stock
from stock import IRON, REED, WOOD, Mesh, V, Z, chance, craft, math, unit  # noqa: F401
from lite import joinery  # noqa: E402
from sheets import field, wood  # noqa: E402

FINE, NET = "SrFine", "SrNet"
N = 2048
CELL = dict(carpet=(0, 0, 1024, 1536), velvet=(1024, 0, 512, 512), web=(1536, 0, 512, 512), lime=(1024, 512, 512, 512), damp=(1536, 512, 512, 512), grit=(1024, 1024, 512, 256), glass=(1024, 1280, 512, 256), straw=(1536, 1024, 512, 512),
            teal=(0, 1536, 1024, 512), coral=(1024, 1536, 1024, 512))


def uv(cell, a, b):
    """Where (a, b) of a cell lies, a to the right and b up, both 0 to 1."""
    x, y, w, h = CELL[cell]
    return np.stack(np.broadcast_arrays((x+3+(w-6)*np.asarray(a, float))/N, 1-(y+h-3-(h-6)*np.asarray(b, float))/N), -1)


lin = lambda c: (np.asarray(c, 'f4')/255)**2.2
sm = lambda a, lo, hi: field.ease(a, lo, hi)


def _knots(nx=256, ny=384):
    """The colour of each knot of a carpet: 0 madder, 1 cream, 2 indigo, 3 gold, 4 rust, 5 dark, 6 green."""
    y, x = np.mgrid[0:ny, 0:nx].astype('f4')
    x, y = x-(nx-1)/2, y-(ny-1)/2
    ex, ey = nx/2-np.abs(x), ny/2-np.abs(y)
    e = np.minimum(ex, ey)
    K = np.zeros((ny, nx), 'i4')
    ax, ay = np.abs(x), np.abs(y)

    def flower(u, v, r, a, b, c):          # eight petals in squares, as a knotter sets them
        m, d = np.maximum(np.abs(u), np.abs(v)), np.abs(u)+np.abs(v)
        q = np.full(u.shape, -1)
        q[d < r*1.45] = a
        q[(m < r*.72) & (np.minimum(np.abs(u), np.abs(v)) < r*.34) | (np.abs(np.abs(u)-np.abs(v)) < .8) & (m < r*.8)] = b
        q[d < r*.55] = c
        return q
    lay = lambda q: np.copyto(K, q, where=q >= 0)
    # the field: small flowers in rows that break joint, thin vines between
    px = 22
    row = np.floor((y+1000*px)/px)
    u, v = (x+(row % 2)*px/2+500*px) % px-px/2, (y+1000*px) % px-px/2
    K[np.abs(np.abs(u)+np.abs(v)-px*.5) < .8] = 5
    f = flower(u, v, 5.2, 5, 1, 3)
    g = flower(u, v, 5.2, 2, 3, 1)
    lay(np.where((row+np.floor((x+500*px+(row % 2)*px/2)/px)) % 2 > 0, f, g))
    # the medallion: a stepped lozenge with hooks, one in another, and its pendants
    s = 4
    dx, dy = np.floor(ax/s)*s, np.floor(ay/s)*s
    d = dx*1.45+dy
    for lim, c in ((132, 5), (128, 3), (124, 2), (108, 5), (105, 1), (100, 4), (70, 5), (67, 3), (63, 1), (44, 5), (41, 2), (22, 3), (18, 0)):
        K[d < lim] = c
    hook = (np.floor((ax-ay*.5+400)/6) % 2 == 0)
    K[(d >= 108) & (d < 124) & hook & (np.floor(ay/3) % 2 == 0)] = 3
    K[(d >= 70) & (d < 100)] = np.where(np.abs((ay-ax+300) % 15-7.5) < 2.2, 1, 4)[(d >= 70) & (d < 100)]
    for k in range(8):
        a = k*math.pi/4
        lay(flower(x-34*math.cos(a), y-54*math.sin(a), 5.5, 5, 3, 0))
    lay(flower(x, y, 11, 5, 1, 0))
    # corners cut off by a stepped line
    fx, fy = nx/2-46, ny/2-46
    c = (fx-dx)*1.15+(fy-dy)*.85
    K[c < 66] = 5
    K[c < 63] = 1
    K[c < 59] = 2
    inn = c < 59
    w = flower((ax-fx+12+200*18) % 18-9, (ay-fy+12+200*18) % 18-9, 4.6, 3, 1, 4)
    K[inn & (w >= 0)] = w[inn & (w >= 0)]
    # borders, from the field out: guard, vine with rosettes, guard, barber's pole, selvedge
    along = np.where(ex < ey, y, x)
    wide = np.where(ex < ey, ny/2, nx/2)
    K[e < 48] = 5
    K[e < 46] = 1
    z = e < 44
    K[z] = np.where((np.floor((along+e+600)/4) % 2 == 0), 3, 4)[z]
    K[e < 39] = 5
    z = e < 37
    K[z] = 2
    p = 24.
    n = np.maximum(1, np.round(2*wide/p))
    pp = 2*wide/n
    a = (along+wide) % pp-pp/2
    o = np.where(np.floor((along+wide)/pp) % 2 > 0, 1, -1)
    mid = e-26
    vine = np.abs(mid-6.5*np.sin((along+wide)/pp*math.pi*2)) < 1.1
    K[z & vine] = 3
    b = (along+wide+pp/2) % pp-pp/2
    for q in (flower(a, mid, 7.5, 5, 0, 1), flower(b, mid-o*3, 4.2, 4, 1, 3)):
        K[z & (q >= 0)] = q[z & (q >= 0)]
    K[e < 15] = 5
    K[e < 13] = 1
    z = e < 11
    K[z] = np.where(np.abs((along+600) % 8-4)+np.abs(e-7.5) < 3.4, 4, 2)[z]
    K[e < 4] = 5
    return K


def _carpet():
    w, h = CELL["carpet"][2:]
    fr = 36                                       # what each end's fringe takes
    K = _knots()
    r2 = np.random.default_rng(4)
    dye = lin([(122, 44, 34), (196, 168, 124), (44, 54, 70), (168, 116, 58), (150, 78, 48), (40, 27, 24), (70, 82, 58)])
    C = dye[K]*(1+.16*r2.standard_normal(K.shape)[..., None].clip(-2, 2))
    C *= 1+.13*np.interp(np.arange(384), np.arange(0, 400, 9), r2.standard_normal(45))[:, None, None]          # each dye lot a little off the last
    hh = h-2*fr
    yi, xi = (np.arange(hh)*384//hh), np.arange(w)*256//w
    C = C[yi][:, xi]
    a, b = (np.arange(hh)/hh*384) % 1, (np.arange(w)/w*256) % 1
    bead = np.sin(math.pi*a)[:, None]**.6*(.55+.45*np.abs(np.sin(math.pi*b))[None]**.6)
    nz = lambda s, lo, hi, be=1.5: field.noise(s, lo, hi, be, shape=(2048, 2048))[:hh, :w]
    wear = sm(nz(41, 1, 7)+.5*nz(42, 9, 60), .15, 1.9)[..., None]
    C = C*(1-wear*.38)+lin((150, 120, 84))*wear*.34
    dirt = sm(nz(43, 2, 12)+.4*nz(44, 30, 200), .3, 2.)[..., None]
    C = C*(1-.5*dirt)*(.55+.45*bead[..., None])
    H = .0016*bead*(1-.5*wear[..., 0])+.0009*nz(45, 30, 300, .8)
    out, hi, al = np.zeros((h, w, 3), 'f4'), np.zeros((h, w), 'f4'), np.zeros((h, w), 'f4')
    out[fr:h-fr], hi[fr:h-fr], al[fr:h-fr] = C, H, 1
    X = np.arange(w)
    for e in (0, 1):                              # fringe: knotted threads that lean on each other
        for k in range(w//8):
            x0, lean, L = k*8+4, r2.normal(0, 2.6), fr*r2.uniform(.55, 1.)
            for j in range(fr):
                if j > L:
                    break
                x = x0+lean*(j/fr)**1.4
                hw = 2.5 if j < 4 else 2.1 if j % 3 else 1.7
                i = slice(max(0, int(x-hw)), min(w, int(x+hw+1)))
                yy = fr-1-j if e == 0 else h-fr+j
                out[yy, i], al[yy, i], hi[yy, i] = lin((176, 150, 108))*r2.uniform(.5, .9), 1, .0015
    return out, hi, al


def _motif(S):
    """Scrolls and flowers of a printed cloth over S pixels square (a repeat that closes): 1 in the pattern."""
    y, x = np.mgrid[0:S, 0:S]/S
    M = np.zeros((S, S), bool)
    for cx, cy, k in ((.25, .25, 1), (.75, .75, -1), (.25, 1.25, 1), (1.25, .25, 1), (-.25, .75, -1), (.75, -.25, -1)):
        u, v = (x-cx)*k, y-cy
        r, t = np.hypot(u, v*.9), np.arctan2(v, u)
        M |= np.abs(r-(.20+.020*np.cos(6*t))) < .0115                         # ogee round each flower
        M |= (r < .060*(.62+.38*np.abs(np.cos(3*t)))) & (r > .018)
        M |= np.abs(np.hypot(u, v)-.110-.012*np.cos(12*t)) < .0095
        for a in range(6):
            b = a*math.pi/3+.4
            p, q = u*math.cos(b)+v*math.sin(b)-.155, -u*math.sin(b)+v*math.cos(b)
            M |= (p/.034)**2+(q/.016)**2 < 1
        sp = np.abs(((np.log(np.maximum(np.hypot(u+.245, v), 1e-3)/.02)*1.0-np.arctan2(v, u+.245)) % (2*math.pi))-math.pi)
        M |= (sp < .55) & (np.hypot(u+.245, v) < .075)
        M |= (sp < .55) & (np.hypot(u, v+.245) < .06)
    return M.astype('f4')


def _curtain(kind):
    w, h = CELL[kind][2:]
    base, gold = ((84, 126, 112), (190, 142, 88)) if kind == "teal" else ((206, 124, 92), (132, 52, 40))
    S = 168
    M = np.tile(_motif(S), (h//S+1, w//S+1))[:h, :w]
    nz = lambda s, lo, hi, be=1.4: field.noise(s, lo, hi, be, shape=(1024, 1024))[:h, :w]
    k = 3 if kind == "teal" else 9
    M = M*sm(nz(50+k, 20, 200, .8), -1.9, -.3)*(1-.55*sm(nz(51+k, 2, 9), .2, 1.6))                # worn off where it is handled
    C = lin(base)*(1-M[..., None]*.8)+lin(gold)*M[..., None]*.8
    y, x = np.mgrid[0:h, 0:w]
    edge = np.minimum(np.abs(y-h*.64), np.abs(y-h*.21))
    rich = (y > h*.64) | (y < h*.21)                             # head and foot, a second course of the figure between the first, on a deeper ground
    M2 = np.roll(M, S//2, 1)
    C = np.where(rich[..., None], (C*.80)*(1-M2[..., None]*.75)+lin(gold)*M2[..., None]*.75, C)
    C = np.where(((edge < 3) | (np.abs(edge-9) < 1.5))[..., None], lin(gold)*.85, C)
    hem = y > h*.90
    band = (y > h*.84) & (y < h*.87) | (y > h*.885) & (y < h*.895)
    C = np.where(hem[..., None], lin(base)*.72, C)
    C = np.where(band[..., None], lin(gold)*.9, C)
    weave = .5+.5*np.sin(x*math.pi*2/3+np.pi*(y//2 % 2))*.6+.2*np.sin(y*math.pi)
    C = C*(.80+.20*weave+.10*nz(52+k, 60, 300, .5))[..., None]*(1-.30*sm(nz(53+k, 1, 6), .2, 1.9))[..., None]
    C = C*(1-.35*sm(y/h, .8, 1.))[..., None]
    a = np.ones((h, w), 'f4')
    edge = h-7-5*np.abs(nz(54+k, 20, 200, .8)[0])
    a[y > edge[None]] = 0
    return C, .0006*weave+.0008*M+.0004*nz(55+k, 20, 200, .8), a


def _velvet():
    s = 512
    nz = lambda q, lo, hi, be=1.5: field.noise(q, lo, hi, be, shape=(s, s))
    nap = sm(nz(61, 1, 8)+.55*nz(62, 9, 50), -1.1, 1.3)
    bald = sm(nz(63, 2, 14)+.5*nz(64, 30, 128, .9), 1.0, 2.2)
    C = lin((96, 26, 26))*(1-.45*nap[..., None])+lin((126, 38, 34))*.45*nap[..., None]
    C = C*(1-bald[..., None]*.30)+lin((118, 66, 52))*bald[..., None]*.30
    y, x = (np.mgrid[0:s, 0:s]+.5)/s
    C *= (1+.20*nz(65, 90, 250, .3)+.10*np.sin((y*190+1.5*nz(68, 2, 9))*math.pi*2))[..., None]          # the nap's ribs
    dip = np.zeros((s, s), 'f4')
    for k in range(6):          # tufted: a button drawn down, its creases running to the next
        for v, o in ((.415, 0.), (.585, .5)):
            a, b = x-(k+.25+o)/6, y-v
            q, t = np.hypot(a, b), np.arctan2(b, a)
            dip += np.exp(-(q/.022)**2)*1.2+np.exp(-(q/.085)**2)*.9*(.35+.65*np.abs(np.cos(2*t+.3))**7)
            C[q < .0085] = lin((66, 18, 18))
    seam = np.minimum(np.abs(y-.345), np.abs(y-.655))
    C *= (1-.62*dip.clip(0, 1.1)/1.1)[..., None]*(1-.6*np.exp(-(seam/.004)**2))[..., None]
    C *= (1+.35*np.exp(-((seam-.014)/.008)**2)*(np.sin(x*math.pi*2*64) > .2))[..., None]          # stitches beside the welt
    return C, .0006*nz(62, 9, 50)+.0005*nz(67, 50, 250, .6)-.007*dip.clip(0, 1.2)-.002*np.exp(-(seam/.004)**2), np.ones((s, s), 'f4')


def _line(D, p, q, w):
    """Distance field D of a thread from p to q, w pixels thick at p to q."""
    s = D.shape[0]
    lo, hi = np.floor(np.minimum(p, q)-4).astype(int).clip(0, s), np.ceil(np.maximum(p, q)+5).astype(int).clip(0, s)
    y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]
    d = np.subtract(q, p)
    t = np.clip(((x-p[0])*d[0]+(y-p[1])*d[1])/max(d @ d, 1e-6), 0, 1)
    r = np.hypot(x-p[0]-t*d[0], y-p[1]-t*d[1])
    D[lo[1]:hi[1], lo[0]:hi[0]] = np.maximum(D[lo[1]:hi[1], lo[0]:hi[0]], np.clip(w/2+.6-r, 0, 1))


def _web():
    """A quarter of a web from the corner at its foot on the left: threads that sag, rounds that are torn here and there, dust on them."""
    s, r = 512, np.random.default_rng(8)
    D = np.zeros((s, s), 'f4')
    A = np.linspace(.02, math.pi/2-.02, 9)+np.r_[0, r.normal(0, .05, 7), 0]
    L = s*np.r_[.98, r.uniform(.72, .97, 7), .98]
    P = lambda i, t: np.array([L[i]*t*math.cos(A[i]), s-1-L[i]*t*math.sin(A[i])])
    for i in range(9):
        _line(D, P(i, 0), P(i, 1), 2.1)
    for t in np.linspace(.12, .96, 17)**1.05:
        for i in range(8):
            if r.random() < .16+.2*(t > .7):
                continue
            a, b = P(i, t*r.uniform(.98, 1.02)), P(i+1, t*r.uniform(.98, 1.02))
            m = (a+b)/2*.985+np.array([0, s-1])*.015
            _line(D, a, m, 1.5)
            _line(D, m, b, 1.5)
    for _ in range(26):                           # torn threads that hang, and dust
        i, t = r.integers(9), r.uniform(.2, .95)
        a = P(i, t)
        _line(D, a, a+[r.normal(0, 8), r.uniform(8, 46)], 1.3)
        y, x = np.mgrid[0:s, 0:s]
        D = np.maximum(D, np.clip(r.uniform(1.2, 2.6)+.5-np.hypot(x-a[0], y-a[1]), 0, 1))
    return np.broadcast_to(lin((150, 144, 130)), (s, s, 3)), .0004*D, D


def _stain(kind):
    s = 512
    nz = lambda q, lo, hi, be=1.5: field.noise(q, lo, hi, be, shape=(s, s))
    y, x = (np.mgrid[0:s, 0:s]+.5)/s*2-1
    r = np.hypot(x, y)
    if kind == "lime":                            # a wash that lifts in scales: thick middle, eaten edge
        f = .62-r+.20*nz(71, 2, 12)+.10*nz(72, 14, 90, 1.)
        a = sm(f, .0, .035)
        C = lin((176, 158, 130))*(1+.14*nz(73, 20, 200, .9)-.22*sm(nz(74, 2, 9), .1, 1.6))[..., None]
        crack = np.abs(nz(75, 5, 26, 1.2)) < .045
        C = np.where(crack[..., None], C*.35, C)
        return C*(.6+.4*sm(f, 0, .10))[..., None], .004*sm(f, 0, .07)+.0008*nz(76, 20, 200, .9)-.002*crack, a
    if kind == "damp":                            # moss and slime in clumps, thinning upwards
        f = .60-np.hypot(x*.8, y*1.)+.30*nz(81, 3, 20)+.34*nz(82, 20, 140, .7)
        a = sm(f, .10, .16)
        t = sm(nz(83, 6, 60, .9), -1.2, 1.4)[..., None]
        C = lin((38, 46, 22))*(1-t)+lin((92, 104, 46))*t
        return C*(1+.35*nz(84, 60, 250, .4))[..., None].clip(.3, 2), .003*sm(f, .1, .5)+.002*nz(82, 20, 140, .7), a
    g = np.random.default_rng(9)
    D, C, H = np.zeros((s, s), 'f4'), np.zeros((s, s, 3), 'f4'), np.zeros((s, s), 'f4')
    if kind == "grit":                            # a band of it, as it gathers along a joint of boards: dust the boards' own colour, a few dark crumbs
        q = 2*np.abs(y+.10*nz(90, 1, 5))
        sand = nz(91, 60, 250, .2)*.55+.8*nz(92, 3, 20)+.5*nz(93, 20, 60)-2.3*q-.7*np.abs(x)**3 > -.62
        D[sand], C[sand], H[sand] = 1, lin((74, 58, 42)), .0006
        C[sand] *= g.uniform(.62, 1.12, (int(sand.sum()), 1))
        for _ in range(420):
            a, b = g.uniform(-.96, .96), g.normal(0, .17)
            e, k = g.uniform(1., 2.7), (x-a)*s/2
            k = (k*k+((y-b)*s/2*g.uniform(1., 1.7))**2) < e*e
            D[k], C[k], H[k] = 1, lin([(86, 64, 44), (62, 48, 36), (44, 34, 26), (98, 80, 58)][g.integers(4)])*g.uniform(.6, 1.1), .0016
        return C[::2], H[::2], D[::2]
    if kind == "glass":                           # old thin glass is seen by what is on it: soot creeping in from the leads, a bent light down it, scratches
        edge = np.minimum(1-np.abs(x), 1-np.abs(y))
        grain = nz(95, 50, 250, .2)
        D[(.34-edge*1.9+.10*nz(94, 2, 12)+.16*grain) > .12] = 1
        C[D > 0] = lin((58, 40, 22))
        gl = np.abs(x-.38+.10*np.sin(y*3+.4)+.03*nz(96, 1, 6)) < .050*(1-.5*y)
        gl |= np.abs(x+.52+.06*y) < .018
        gl &= (np.abs(y) < .86) & (grain > -.9)
        D[gl], C[gl] = 1, lin((224, 196, 140))*.72
        return C[::2], H[::2], D[::2]
    for _ in range(900):                          # straw, stalk on stalk
        p = (g.normal(0, .33, 2).clip(-.9, .9)+1)*s/2
        t, L = g.uniform(0, 3.15), g.uniform(24, 92)
        q = p+[L*math.cos(t), L*math.sin(t)]
        k = np.zeros((s, s), 'f4')
        _line(k, p, q, g.uniform(2.2, 4.4))
        z = k > .5
        D[z], C[z], H[z] = 1, lin((178, 146, 84))*g.uniform(.35, 1.05)*np.array([1, g.uniform(.9, 1.02), g.uniform(.7, 1.)]), g.uniform(.001, .004)
    return C, H, D


def paint():
    c, h, a = np.zeros((N, N, 3), 'f4'), np.zeros((N, N), 'f4'), np.ones((N, N), 'f4')
    for k, (x, y, w, t) in CELL.items():
        q = _carpet() if k == "carpet" else _velvet() if k == "velvet" else _web() if k == "web" else _curtain(k) if k in ("teal", "coral") else _stain(k)
        for A, B in zip((c, h, a), q):
            A[y:y+t, x:x+w] = B
    return c.clip(0, 1), h, np.full((N, N), .12, 'f4'), 2., a


def netsheet(n=1024, m=14):
    """Half a metre of net: m meshes across, each twine laid of two strands, a knot where two meet, no mesh quite its neighbour's shape."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n
    w = [field.noise(s, 2, 7, 1.4, shape=(n, n))*.10+field.noise(s+9, 10, 30, 1.2, shape=(n, n))*.03 for s in (3, 5)]
    p, q = (x+y)*m+w[0], (x-y)*m+w[1]
    a, b = np.abs((p+.5) % 1-.5), np.abs((q+.5) % 1-.5)
    t = .062
    knot = np.hypot(a, b)
    lay = np.minimum(a, b)
    run = np.where(a < b, q, p)
    cut = np.maximum(np.clip((t-lay)/.015+.5, 0, 1), np.clip((.155-knot)/.03+.5, 0, 1))
    h = np.sqrt(np.clip(1-np.minimum(lay/t, knot/.155)**2, 0, 1))
    twist = .5+.5*np.sin(run*math.pi*2*7+lay/t*2.)
    c = lin((134, 112, 80))*(.30+.55*h+.25*twist*h)[..., None]*(1+.25*field.noise(12, 2, 10, 1.2, shape=(n, n)))[..., None]
    return c.clip(0, 1).astype('f4'), (.0022*h+.0006*twist*h).astype('f4'), np.full((n, n), .1, 'f4'), .5, cut.astype('f4')


def floatsheet(n=512):
    """A blown float laid out round and up, its net apart: thin bright green at the rim's foot where the light gathers, dark through the middle, swirls and seeds in the glass, the room's two lights on its shoulder. Tint it."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n                   # x once round, y from crown to foot
    k = lambda s, lo, hi, be=1.3: .5*(field.noise(s, lo, hi, be, shape=(n, n)))
    th = (1-y)*math.pi
    L = .20+.50*sm(y, .45, .97)+.16*sm(-y, -.16, -.02)     # light from above comes out of the foot
    sw = np.abs(np.sin((x*2+y*1.6+.5*k(71, 1, 5))*math.pi*2+2.2*k(72, 1, 7)))
    L = L*(.74+.42*sw**3)+.05*k(73, 3, 20)
    C = np.stack([L*.60, L*1.0, L*.86], -1)
    C += (sm(y, .70, 1.)*.20)[..., None]*lin((214, 236, 170))
    g = np.random.default_rng(6)
    for _ in range(150):                               # seeds: bubbles drawn long by the blowing
        a, b, r = g.uniform(.03, .97), g.uniform(.12, .9), g.uniform(.0025, .007)
        d = np.hypot((x-a)*math.sin(b*math.pi)*2, (y-b)*.55)/r
        C += (np.exp(-(d-1)**2*5)*.16-np.exp(-d*d*2)*.05)[..., None]
    for a in (.12, .46, .80):                          # a light's own shape, bent over the shoulder
        u, v = (x-a)*np.sin(th)*2, y-.25-.10*((x-a)*6)**2
        q = sm(-np.abs(u), -.105, -.075)*sm(-np.abs(v), -.062, -.045)*(np.abs(u) > .008)
        C = C*(1-.75*q[..., None])+lin((232, 240, 222))*.75*q[..., None]
        C += (np.exp(-((u+.04)/.05)**2-((y-.78)/.03)**2)*.22)[..., None]
    return C.clip(0, 1).astype('f4'), (.0004*k(74, 2, 12)).astype('f4'), np.full((n, n), .5, 'f4'), 1.


def twillsheet(n=1024):
    """A metre of wall matting plaited of broad split cane, over three and under three, its slant turning back every six: each splint rounded, split along its grain, its own tone."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n
    a, b = x*24, y*24
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    f_ = np.where((i//6) % 2 == 0, i % 6, 5-i % 6)
    over = (f_+j) % 6 < 3
    fa, fb = a % 1, b % 1
    g = np.random.default_rng(31)
    T = g.normal(0, .17, (2, 24, 24))
    lo = np.where(over, (i+f_+j) % 3, (j+f_) % 3)
    tone = np.where(over, T[0][j % 24, (i//3) % 24], T[1][i % 24, (j//3) % 24])
    across, along = np.where(over, fb, fa), np.where(over, a, b)
    # how near the end of its float a splint is: it dives there under the next
    k = np.where(over, (f_+j) % 6, (f_+j) % 6-3)+np.where(over, np.where((i//6) % 2 == 0, fa, 1-fa), fb)
    dive = np.clip(np.minimum(k, 3-k)/.55, 0, 1)**.6
    round_ = np.sqrt(np.clip(1-(2*across-1)**2, 0, 1))
    nz = lambda q, lo_, hi, be=1.: field.noise(q, lo_, hi, be, shape=(n, n))
    hair = np.sin((across*9+.6*nz(33, 2, 14))*math.pi*2)*.5+.5
    h = round_**.7*(.45+.55*dive)
    C = lin((152, 116, 74))*(1+tone+.10*nz(35, 20, 200, .4)-.16*hair)[..., None]
    C = C*(.20+.80*h)[..., None]
    split = (np.abs(across-.5-.12*nz(36, 1, 6)) < .035) & (nz(37, 2, 8) > .7)
    C = np.where(split[..., None], C*.35, C)
    C = C*(1-.34*sm(nz(38, 1, 5), .3, 1.8))[..., None]+lin((70, 46, 26))*.10
    return C.clip(0, 1).astype('f4'), (.0052*h+.0005*hair-.002*split).astype('f4'), np.full((n, n), .14, 'f4'), 1.


OAK = wood.Wood(base=(86, 62, 42), grey=.10, smoke=.16, wear=.42, checks=.95, knots=3.2, rings=150, tool="planed", joints=False, seed=23)
for k_, f_, s_, l_ in ((FINE, paint, N, dict(gloss=12, spec=.08, solid="cloth", cutout=True, two=True)), (NET, netsheet, 1024, dict(gloss=12, spec=.10, solid="cloth", cutout=True, two=True)),
                       ("SrOak", lambda: wood.timber(OAK, 2048), 2048, dict(gloss=28, spec=.26, solid="wood")), ("SrFloat", floatsheet, 512, dict(gloss=90, spec=.9)), ("SrTwill", twillsheet, 1024, dict(gloss=18, spec=.16, solid="wood"))):
    stock.PAINT[k_], stock.SIZE[k_], stock.LOOKS[k_] = (f_, {NET: .5, "SrFloat": 1., "SrTwill": 1.}.get(k_, 2.)), s_, l_
stock.mesh.TILE.update({FINE: 2., NET: .5, "SrOak": 2., "SrFloat": 1., "SrTwill": 1.})
TWILL = "SrTwill"


def dark(m, col=1.):
    """SrWood's timber in old dark oak instead: the same rows, so only the sheet changes."""
    for P, U, C, Q in m.parts.pop("SrWood", []):
        m.parts.setdefault("SrOak", []).append((P, U, np.clip(np.asarray(C)*col, 0, 1.2), Q))
    return m


# ------------------------------------------------------------------------------------------------------------ models
def _up(G): return bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[2] < 0)


def carpet(w=1.35, l=1.95, seed=0, col=1.):
    """A knotted carpet on z = 0, its length along y: ripples where it has been walked up, one corner turned a little, fringe at both ends. 1,000 triangles."""
    m = Mesh()
    p = chance(("fine carpet", seed)).uniform(0, 6)
    u, v = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 33))
    x, y = (u-.5)*w, (v-.5)*l
    e = np.minimum(np.minimum(u, 1-u)*w, np.minimum(v, 1-v)*l)
    z = .006+.006*sm(e, 0, .05)+.008*np.maximum(0, np.sin(3.4*y+1.2*x+p))**4*sm(e, 0, .2)+.045*np.exp(-((w/2-x)**2+(l/2+y)**2)/.16**2)
    G = np.stack([x+.012*np.sin(2*y+p), y, z], -1)
    c = np.ones(G.shape)*col*(1-.10*np.sin(3.4*y+1.2*x+p)[..., None])
    m.grid(FINE, G, uv("carpet", u, v), c, True, flip=_up(G))
    return m


def roll(l=1.3, r=.09, seed=0):
    """The same carpet rolled up, its back out at the lap, along z from 0, tied twice; its turns show at the ends."""
    m = Mesh()
    A = np.linspace(0, math.tau, 17)
    S = np.linspace(0, l, 9)
    G = np.array([[V(r*(1+.05*t/math.tau)*math.cos(t), r*(1+.05*t/math.tau)*math.sin(t), z) for t in A] for z in S])
    a = .02+.96*S[:, None]/l
    U = uv("carpet", np.broadcast_to(a, (9, 17)), np.broadcast_to(.05+.38*A[None]/math.tau+.3*(seed % 2), (9, 17)))
    m.grid(FINE, G, U, np.full(G.shape, .95), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ V(1, .2, 0) < 0))
    T = np.linspace(1.2, math.tau*4, 42)
    for z, s in ((0, -1), (l, 1)):
        q = [V(r*.99*math.cos(t), r*.99*math.sin(t), z-s*.012) for t in A[:-1]][::s]
        m.poly(FINE, q, uv("carpet", .5+np.array([k[0] for k in q])*.05, .5+np.array([k[1] for k in q])*.05), .16)
        for t0, t1 in zip(T, T[1:]):
            o = r/T[-1]
            P = [V(o*t*math.cos(t), o*t*math.sin(t), z+s*.002) for t in (t0, t1)]+[V((o*t-.010)*math.cos(t), (o*t-.010)*math.sin(t), z+s*.002) for t in (t1, t0)]
            P = P if (np.cross(P[1]-P[0], P[2]-P[0])[2] > 0) == (s > 0) else P[::-1]
            m.quad(FINE, *P, uv("carpet", [.1, .14, .14, .1], [.1, .1, .11, .11]), .85)
    for z in (l*.22, l*.76):
        craft.bind(m, (0, 0, z), Z, r*1.05, 2, REED, .008, sides=12)
    return m


def leant(l=1.4, r=.09, tip=.10, seed=0):
    """A rolled carpet on its end, leaning back on a wall that is behind it at +y."""
    f, m = roll(l, r, seed), Mesh()
    c, s = math.cos(tip), math.sin(tip)
    M = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    for g, L in f.parts.items():
        for P, U, C, Q in L:
            m.tris(g, np.asarray(P) @ M+V(0, 0, .01+r*s), U, C, None if Q is None else np.asarray(Q) @ M)
    m.solid((0, l*s/2, l/2), (2*r, 2*r+l*s, l))
    return m


def cushion(m, at, w, d, h=.10, col=1., yaw=0., seed=0):
    """A stuffed velvet pad, full and worn, piped at its seam, its foot at `at`."""
    U, T = np.meshgrid(np.sin(np.linspace(-1, 1, 15)*math.pi/2), np.sin(np.linspace(-1, 1, 9)*math.pi/2))
    f = (np.maximum(0, 1-np.abs(U)**9)*np.maximum(0, 1-np.abs(T)**4))**.45
    p = chance(("velvet", seed)).uniform(0, 6)
    zz = h*(.34+f*(.62+.05*np.sin(5*U+p)*np.sin(3*T+p*.7)+.03*np.sin(11*U+2*T+p)))
    c, s = math.cos(yaw), math.sin(yaw)
    put = lambda x, y, z: np.stack(np.broadcast_arrays(at[0]+x*c-y*s, at[1]+x*s+y*c, at[2]+z), -1)
    G = put(U*w/2, T*d/2, zz)
    k = max(w, d)
    m.grid(FINE, G, uv("velvet", .5+U*w/2/k*.98, .5+T*d/2/k*.98), np.clip((.62+.42*f), 0, 1.05)[..., None]*np.ones(3)*col, True, flip=_up(G))
    ring = lambda A: np.concatenate([A[0], A[1:, -1], A[-1, :-1][::-1], A[1:-1, 0][::-1], A[:1, 0]])
    x, y = ring(U)*w/2, ring(T)*d/2
    S = np.stack([put(x*.985, y*.97, 0*x), put(x, y, 0*x+h*.34)])
    a = (np.arange(len(x)) % 12)/12
    m.grid(FINE, S, np.stack([uv("velvet", a, 0*a+.1), uv("velvet", a, 0*a+.3)]), np.array([.35, .8])[:, None, None]*np.ones(S.shape)*col, True, flip=bool(np.cross(S[0, 1]-S[0, 0], S[1, 0]-S[0, 0]) @ (S[0, 0]-np.asarray(at, float)) < 0))
    craft.rope(m, list(S[1]), .006, REED, sides=4, tail=False, col=(.55, .26, .20))


def bench(l=1.25, d=.42, h=.46, seed=0, W=WOOD):
    """A low seat: square legs a little splayed with turned feet, rails tenoned into them, a stretcher, and a worn velvet pad between its raised ends."""
    m = Mesh()
    top = h-.09
    for x in (-1, 1):
        for y in (-1, 1):
            p = V(x*(l/2-.035), y*(d/2-.035), 0)
            H = h+.035          # square where the rails go in, turned between
            joinery.beam(m, p+V(x*.004, y*.003, H*.60), p+Z*H, .060, .060, W, "beam0", up=(1, 0, 0), col=.78, seed=seed+x+3*y, hewn=.5)
            joinery.beam(m, p+V(x*.012, y*.008, H*.20), p+V(x*.009, y*.006, H*.345), .056, .056, W, "beam1", up=(1, 0, 0), col=.74, seed=seed+x+3*y+7, hewn=.5)
            craft.turned(m, p+V(x*.018, y*.012, 0), V(-x*.018, -y*.012, H*.61), [(0, .020), (.012, .028), (.035, .031), (.055, .020), (.062, .027), (.072, .027), (.080, .019), (H*.21, .024), (H*.34, .024), (H*.36, .030), (H*.38, .018), (H*.43, .026), (H*.48, .032), (H*.53, .026), (H*.57, .018), (H*.59, .030), (H*.61, .030)], W, "beam1", 10, .84)
        joinery.beam(m, V(x*(l/2-.035), -d/2+.05, top-.035), V(x*(l/2-.035), d/2-.05, top-.035), .040, .085, W, "beam1", col=.72, seed=seed+9+x, hewn=.7, ends=(False, False))
        joinery.beam(m, V(x*(l/2-.030), -d/2-.02, h+.040), V(x*(l/2-.030), d/2+.02, h+.040), .070, .040, W, "beam1", col=.86, seed=seed+19+x, hewn=.9)
        joinery.beam(m, V(x*(l/2-.030), -d/2+.05, .13), V(x*(l/2-.030), d/2-.05, .13), .034, .040, W, "beam1", col=.70, seed=seed+29+x, hewn=.7, ends=(False, False))
    for y in (-1, 1):
        joinery.beam(m, V(-l/2+.05, y*(d/2-.030), top-.035), V(l/2-.05, y*(d/2-.030), top-.035), .036, .085, W, "beam0", col=.78, seed=seed+5+y, hewn=.7, ends=(False, False))
        for x in (-1, 1):
            joinery.peg(m, V(x*(l/2-.035), y*(d/2-.004), top-.03), (0, y, 0), .008, W)
    joinery.beam(m, V(-l/2+.03, 0, .13), V(l/2-.03, 0, .13), .036, .044, W, "beam1", col=.70, seed=seed+40, hewn=.7)
    joinery.plank(m, V(-l/2+.04, 0, top+.008), V(l/2-.04, 0, top+.008), d-.07, .02, W, col=.5, seed=seed, nails=0, split=0)
    cushion(m, V(0, 0, top+.008), l-.135, d-.045, .115, .55, seed=seed)
    m.solid((0, 0, h/2), (l, d, h))
    return m


def curtain(w=.9, h=1.15, kind="teal", drawn=.5, seed=0, rod=True, col=1., face=-1):
    """A figured curtain on its rod along x at z = 0, drawn to -x over `drawn` of it, folds that open downwards, a hem."""
    m = Mesh()
    R = chance(("finery curtain", seed))
    run, folds = w*drawn, max(3, round(w*drawn*9))
    n = folds*6
    u, t = np.meshgrid(np.linspace(0, 1, n+1), np.array([0, .03, .10, .28, .5, .72, .9, .97, 1.]))
    p = R.uniform(0, 6)
    ph = (u+.055*np.sin(u*7+p)+.030*np.sin(u*17+2*p))*folds*math.tau+.9*np.sin(u*5+p)+.5*t*np.sin(u*9+p)          # one fold wide, the next pinched
    dd = (.013+.030*t**.7)*(1+.55*np.sin(u*11+p*1.7)*np.sin(u*4+p))
    x = -w/2+run*u*(1-.05*t)+.02*t*np.sin(3*u+p)+.3*dd*np.cos(ph)
    y = dd*(np.sin(ph)+.22*np.sin(2*ph+p))+.025*t*np.sin(3*u+p)
    z = -.03-h*t-.012*t*np.sin(ph*.5+p)
    G = np.stack([x, y, z], -1)
    a = .01+.98*np.clip(u*min(1., run*2.0), 0, 1)
    U = uv(kind, a, 1-.995*t)
    C = np.clip(.78+.26*np.sin(ph)*-np.sign(face)*-1, .42, 1.05)[..., None]*np.ones(3)*col
    m.grid(FINE, G, U, C, True, flip=bool(np.cross(G[4, 3]-G[4, 2], G[5, 2]-G[4, 2]) @ V(0, face, 0) < 0))
    for r_, q_, c_ in ((-1, .0075, (.95, .78, .48)), (-3, .0045, (.80, .62, .36))):          # a corded hem, and a couched line above it, knots of its warp below
        craft.rope(m, [g+V(0, face*.004, 0) for g in G[r_][::2]], q_, REED, "braid", sides=4, tail=False, col=c_)
    for g in G[-1][1::3]:
        craft.rope(m, [g, g-Z*.022+V(.003, 0, 0), g-Z*R.uniform(.040, .055)], .0042, REED, "braid", sides=3, tail=False, col=(.86, .70, .44))
    if rod:
        craft.member(m, V(-w/2-.05, 0, .0), V(w/2+.05, 0, .0), .022, .022, WOOD, "beam1", arris=.008, col=.7)
    for k in range(folds+1):
        q = V(-w/2+run*k/folds, 0, 0)
        craft.rope(m, [q+V(0, .017*math.cos(a), .017*math.sin(a)) for a in np.linspace(0, math.tau, 9)], .0035, IRON, "bar", sides=4, tail=False)
        craft.rope(m, [q-Z*.017, q-Z*.040], .0035, IRON, "bar", sides=3, tail=False)
    return m


def net(m, G, col=1., turn=0., dense=1., back=True):
    """Knotted twine over a grid of points, (rows, columns, 3). A cloth of it hangs and heaps as cloth does; lay two for a net that has fallen on itself."""
    G = np.asarray(G, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0))]
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]
    a, b = np.meshgrid(s*2*dense, t*2*dense)
    k = np.broadcast_to(np.asarray(col, float), G.shape) if np.ndim(col) in (0, 1) else col
    m.grid(NET, G, np.stack([a*math.cos(turn)-b*math.sin(turn), a*math.sin(turn)+b*math.cos(turn)], -1), k, True, flip=_up(G))


def cork(m, p, along, r=.02, l=.055, col=1.):
    craft.turned(m, V(*p)-unit(along)*l/2, along, [(0, r*.6), (l*.15, r), (l*.85, r), (l, r*.6)], WOOD, "beam0", 8, np.array([.95, .70, .46])*col)


def netpile(w=1.2, d=.9, h=.20, seed=0, corks=8, col=1., layers=3, steep=0.):
    """A net dropped in a heap: cloths of it gathered to a crown and fallen round it in folds that run down and widen, the inner one so close it is dark, the head rope with its corks wound over. 3,000 triangles."""
    m = Mesh()
    R = chance(("netpile", seed))
    n = 48
    A, T = np.linspace(0, math.tau, n+1), np.array([0, .10, .22, .35, .48, .61, .74, .86, .95, 1.])
    a, t = np.meshgrid(A, T)
    G = None
    for k in range(layers):
        p, q = R.uniform(0, 6), R.uniform(0, 6)
        sc, hi = .74+.26*k/max(1, layers-1), h*(.80+.20*k/max(1, layers-1))
        f1, f2 = 7+2*k, 13+3*k
        fold = .5+.5*np.sin(f1*a+p+1.3*np.sin(2*a+q)+1.2*t)
        fine = .5+.5*np.sin(f2*a+q-2.*t)
        ridge = (.62*fold**.8+.38*fine)          # 1 on a fold's back
        edge = 1+.16*np.sin(2*a+p)+.10*np.sin(5*a+q)
        rr = sc*t**.92*edge*(.80+.30*ridge*ease01(t, .15, .7))
        cx, cy = R.uniform(-.10, .10)*w*(1-t), R.uniform(-.12, .12)*d*(1-t)
        fall = (1-t)**(.85+.5*steep)*(1+.28*np.sin(3*a+q)*t*(1-t)*4)
        z = .008+.005*k+hi*fall*(.72+.34*ridge)+.055*ridge*np.sin(math.pi*np.clip(t, 0, 1))**.7+.020*ridge*(t > .9)
        G = np.stack([rr*w/2*np.cos(a)+cx, rr*d/2*np.sin(a)+cy, z], -1)
        shade = (.34+.72*ridge)*(.55+.45*(k+1)/layers)
        net(m, G, shade[..., None]*np.ones(3)*col*(.55 if k == 0 else 1.), turn=R.uniform(0, 3), dense=3.0 if k == 0 else 1.5)
    P = []
    for i, b in enumerate(np.linspace(.6, .6+4.4*math.pi, 64)):          # the head rope follows the folds down from the crown
        r = .30+.62*i/63+.07*math.sin(2.3*b+seed)
        j, u = np.searchsorted(T, r), (b/math.tau*n) % n
        j = min(max(1, j), len(T)-1)
        f, g = (r-T[j-1])/(T[j]-T[j-1]), u-int(u)
        P.append(((G[j-1, int(u)]*(1-g)+G[j-1, int(u)+1]*g)*(1-f)+(G[j, int(u)]*(1-g)+G[j, int(u)+1]*g)*f)+Z*.009)
    craft.rope(m, P, .0075, REED, sides=5, tail=False, col=(.62, .52, .38))
    for k in range(corks):
        i = 2+int((k+.5)*59/corks)
        cork(m, P[i]+Z*.008, P[i+1]-P[i-1], .019, .052, R.uniform(.5, .85))
    m.solid((0, 0, h*.3), (w*.7, d*.7, h*.6))
    return m


def ease01(a, lo, hi):
    t = np.clip((a-lo)/(hi-lo), 0, 1)
    return t*t*(3-2*t)


def shroud(m, H, xs, ys, drop=0., lip=None, col=1., dense=1.55, seed=0, layers=2, step=.047):
    """A net thrown over things: it lies on them as cloth does, up over each, down into the gaps as far as its own weight takes it, puckered where it has slack. H(x, y): the height of what is under it, for arrays; xs, ys
    its ends; drop: how far it falls over the edge at y = lip (towards -y), in folds of different widths."""
    from scipy.ndimage import gaussian_filter, grey_closing
    R = chance(("shroud", seed))
    for k in range(layers):
        e = .05*k
        X, Y = np.meshgrid(np.linspace(xs[0]+e+R.uniform(-.02, .02), xs[1]-e, round((xs[1]-xs[0])/step)), np.linspace(ys[0], ys[1]-e, round((ys[1]-ys[0])/step)))
        q, s = R.uniform(0, 6), R.uniform(0, 6)
        X = X+.022*np.sin(Y*13+q)+.012*np.sin(X*21+Y*9+s)
        Y = Y+.020*np.sin(X*11+s)*(Y > ys[0]+.05)
        B = np.asarray(H(X, Y), float)
        Zc = gaussian_filter(np.maximum(grey_closing(B, 4), B), .7)
        pucker = np.maximum(0, np.sin(X*34+6*np.sin(Y*7+q)+s))**3*.018*(.4+.6*np.sin(Y*9+X*4+q)**2)
        Zc = np.maximum(Zc, B)+.004+.004*k+pucker
        slack = gaussian_filter(Zc, 2)
        C = np.clip(.62+(Zc-slack)*26+pucker*14, .34, 1.15)
        G = np.stack([X, Y, Zc], -1)
        if drop:          # its foot: rows that turn over the edge and hang
            n = 9
            u = np.linspace(1, 0, n)[:, None]
            x = X[0][None]
            long = drop*(.74+.26*np.sin(x*5+q)*np.sin(x*2.1+s))*(1-.18*k)
            w = np.sin(x*23+2.2*np.sin(x*6+s)+q)*.7+np.sin(x*41+s)*.3
            y0 = lip-.010-.006*k-(.022+.020*w)*u**.7-.012*u
            F = np.stack([np.broadcast_to(x+.018*np.sin(u*5+x*9), (n, X.shape[1])), y0, np.maximum(.012, (Zc[0][None]-.008)-long*u)], -1)
            c = np.clip(.66-.40*w*u**.5, .3, 1.1)
            G, C = np.concatenate([F, G]), np.concatenate([c, C])
        net(m, G, C[..., None]*np.ones(3)*col, turn=.5+R.uniform(-.3, .3), dense=dense)
    return m


def twill(m, a, b, z0, high, out, wood=WOOD, col=1., seed=0, foot=True):
    """A wall lined with plaited matting between its uprights, seen from `out`: widths sewn edge to edge, each hung a little off the next, a lath over every seam, one along the middle, one at the head."""
    a, b, o = V(*a[:2], 0), V(*b[:2], 0), unit(V(*out[:2], 0))
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    R = chance(("twill", seed, round(L, 2), round(z0, 2)))
    n = max(1, round(L/1.45))
    for i in range(n):
        p, q = a+u*L*i/n, a+u*L*(i+1)/n
        s, t, c = R.randrange(24)/24., R.randrange(24)/24., np.array(col)*R.uniform(.86, 1.08)
        nx, nz = max(2, round(L/n/.7)), max(2, round(high/.8))
        X, Y = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, nz+1))
        bow = .012*np.sin(math.pi*X)*np.sin(Y*5+i+seed)
        G = p+(q-p)*X[..., None]+Z*(z0+high*Y)[..., None]+o*(bow+.006)[..., None]
        U = np.stack([s+X*L/n, t+Y*high], -1)
        C = (np.clip(.80+.25*np.minimum(Y*high/.35, 1)*1., .7, 1.05)*np.clip(1.04-.22*np.maximum(0, Y-.72)/.28, .8, 1.04))[..., None]*np.ones(3)*c
        m.grid(TWILL, G, U, C, True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ o < 0))
    for i in range(1, n):
        p = a+u*L*i/n+o*.018
        craft.member(m, p+Z*z0, p+Z*(z0+high), .050, .022, wood, "beam1", arris=.006, up=o, col=R.uniform(.72, .90), seed=seed+i, ends=(False, False))
        for z in np.arange(z0+.34, z0+high-.1, 1.24):
            craft.bind(m, p+Z*z, Z, .026, 2, REED, .010, sides=4, col=.8)
    if high > 1.2:
        for t in (.40, .985):
            e = o*.014+Z*(z0+high*t)
            craft.member(m, a+e, b+e, .018, .036, wood, "beam0", arris=.004, col=.82, seed=seed+9, ends=(False, False))


def ring(m, at, r, t, col=.8, n=14):
    """A forged ring hanging in the plane of x and z about `at`."""
    craft.rope(m, [V(at[0]+r*math.cos(a), at[1], at[2]+r*math.sin(a)) for a in np.linspace(0, math.tau, n+1)], t, IRON, "bar", sides=6, tail=False, col=col)


def cage(high=.52, r=.165, drop=.5, seed=0, bars=12, rings=4):
    """A ship's lantern in an iron cage, on a chain from a ring driven in at z = 0: riveted hoops and upright bars, thin sooty glass behind them, three candles on its pan and their flames. 2,600 triangles. Its `fires` are set."""
    from stock import BEAST
    m = Mesh()
    top = -drop
    foot = top-.10-high
    I = lambda p, ax, prof, sides=16, col=1., row="plate", cap=True: craft.turned(m, p, ax, prof, IRON, row, sides, col, cap)
    I((0, 0, .004), -Z, [(0, .03), (.004, .062), (.016, .058), (.022, .02)], 12, .7)
    ring(m, (0, 0, -.036), .032, .0075, .8)
    craft.chain(m, [V(0, 0, -.065), V(0, 0, top+.055)], IRON, "bar", link=.075, bar=.0095, col=.85)
    ring(m, (0, 0, top+.034), .038, .0075, .8)
    I((0, 0, top+.004), -Z, [(0, .010), (.006, .022), (.022, .026), (.032, .055), (.056, .11), (.078, r+.012), (.082, r+.022), (.100, r+.022), (.100, r-.004)], 24, .62)
    for k in range(3):          # three straps from its crown to the top hoop
        a = k*math.tau/3+.3
        craft.rope(m, [V(0, 0, top+.004), V(.06*math.cos(a), .06*math.sin(a), top-.022), V((r+.02)*math.cos(a), (r+.02)*math.sin(a), top-.080)], .007, IRON, "bar", sides=5, tail=False, col=.75)
    for z, t, h in [(foot+high*(i/(rings+1)), .006, .020) for i in range(1, rings+1)]:
        I((0, 0, z-h/2), Z, [(0, r-.001), (0, r+t), (h, r+t), (h, r-.001)], 24, .78, cap=False)
    for k in range(bars):
        a = k*math.tau/bars
        c, s_ = math.cos(a), math.sin(a)
        p = V((r+.007)*c, (r+.007)*s_, 0)
        craft.member(m, p+Z*(foot+.01), p+Z*(foot+high), .012, .008, IRON, "bar", arris=.002, up=(c, s_, 0), col=.72, seed=seed+k)
        for i in range(1, rings+1):          # a rivet at each crossing
            if (i+k) % 2:
                I(p*1.03+Z*(foot+high*i/(rings+1)), V(c, s_, 0), [(0, .0062), (.004, .0045), (.006, .0005)], 5, .95, "worn")
    I((0, 0, foot-.030), Z, [(0, r*.45), (.006, r+.006), (.012, r+.024), (.036, r+.024), (.040, r+.006), (.036, r*.2), (.034, .001)], 24, .55)
    for k in range(6):
        a, b = k*math.tau/6, (k+1)*math.tau/6
        A, B = V(math.cos(a), math.sin(a), 0)*(r-.010), V(math.cos(b), math.sin(b), 0)*(r-.010)
        m.quad(FINE, A+Z*(foot+.006), B+Z*(foot+.006), B+Z*(foot+high-.002), A+Z*(foot+high-.002), uv("glass", [0, 1, 1, 0], [0, 0, 1, 1]) if k % 2 else uv("glass", [1, 0, 0, 1], [0, 0, 1, 1]), .9)
    m.fires = []
    for k, (x, y, q) in enumerate(((.050, -.022, .21), (-.045, -.035, .15), (-.004, .055, .25))):
        q *= high/.52
        craft.turned(m, (x, y, foot+.004), Z, [(0, .030), (.010, .026), (q*.55, .024), (q-.012, .025), (q, .020), (q-.006, .002)], BEAST, "bone", 10, (1., .80, .52))
        m.fires.append(dict(kind="candle", at=[x, y, foot+q+.002], light=False, why="the lantern's own light stands for its three candles", fixture="built in"))
    m.fires.append(dict(kind="lantern", at=[0, 0, foot+high*.5], light=True, fixture="built in"))
    return m


def over(m, line, w, hang=.30, col=1., seed=0):
    """A net thrown over a top: line a list of (x, z) the cloth follows across it, w its length along y; ripples, a loose edge."""
    R = chance(("net over", seed))
    p = R.uniform(0, 6)
    Y = np.linspace(-w/2, w/2, max(7, round(w/.07)))
    L = np.array(line, float)
    n = len(L)
    k = np.linspace(-1, 1, n)
    G = np.array([[V(x+.014*math.sin(13*y+p+i)*(1 if abs(a) > .5 else .3), y*(1+.03*math.sin(7*a+p)), z+(.016*abs(math.sin(9*y+p+2*a)))-(.05*math.sin(6*y+p) if i in (0, n-1) else 0)) for y in Y] for i, (a, (x, z)) in enumerate(zip(k, L))])
    net(m, G, col=col)
    return G


def patch(m, at, out, size, kind="damp", up=Z, col=1., turn=0., off=.004):
    """A stain or litter laid on a face: `at` its middle, `size` (wide, high) or one number."""
    w, h = (size, size) if np.ndim(size) == 0 else size
    o = unit(out)
    x = unit(np.cross(up, o)) if abs(o @ unit(up)) < .99 else V(1, 0, 0)
    y = np.cross(o, x)
    x, y = x*math.cos(turn)+y*math.sin(turn), y*math.cos(turn)-x*math.sin(turn)
    p = V(*at)+o*off
    m.quad(FINE, p-x*w/2-y*h/2, p+x*w/2-y*h/2, p+x*w/2+y*h/2, p-x*w/2+y*h/2, uv(kind, [0, 1, 1, 0], [0, 0, 1, 1]), col)


def web(m, at, u, v, r=.36, seed=0):
    """A spider's web across a corner, from `at` along u and v, sagging out of its plane."""
    at, u, v = V(*at), unit(u), unit(v)
    n = np.cross(u, v)
    a, b = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 5))
    G = at+r*(a[..., None]*u+b[..., None]*v)+n*(.10*r*np.sin(math.pi*a)*np.sin(math.pi*b)*np.hypot(a, b))[..., None]
    m.grid(FINE, G, uv("web", a, b), .9, True)


def hook(m, at, drop=.11, r=.006, turn=0., col=.9):
    """A forged hook: a driven staple, an eye, and a swan neck drawn out to a point and turned up."""
    p = V(*at)
    x = V(math.cos(turn), math.sin(turn), 0)
    craft.turned(m, p+Z*.002, -Z, [(0, r*3.0), (.005, r*3.4), (.010, r*2.0)], IRON, "plate", 8, col)
    e = p-Z*.026
    craft.rope(m, [e+(x*math.cos(a)+Z*math.sin(a))*r*2.5 for a in np.linspace(0, math.tau, 10)], r*.75, IRON, "bar", sides=5, tail=False, col=col)
    s = drop-.03
    H = [e-Z*r*2.2, e-Z*s*.35, e-Z*s*.62]+[e-Z*(s*.62+s*.30)+x*s*.26+(x*math.cos(a)+Z*math.sin(a))*np.array([1, 1, 1.])*s*.26 for a in np.linspace(math.pi*.92, math.pi*2.12, 7)]
    for i, (a, b) in enumerate(zip(H, H[1:])):
        k = r*(1.05-.55*max(0, i-5)/4)
        craft.rope(m, [a, b], k, IRON, "bar", sides=6, tail=False, col=col)
    craft.turned(m, H[-1]-(H[-1]-H[-2])*.2, H[-1]-H[-2]+x*.3*np.linalg.norm(H[-1]-H[-2]), [(0, r*.7), (.012, r*.5), (.016, .0008)], IRON, "bar", 6, col)
    return H[7]


def scales(m=None, high=.44, wide=.36, tip=.05, col=(1.2, .90, .46), stout=1.):
    """A merchant's brass scales on z = 0: turned foot and stem, a beam with a pointer, two dished pans on three chains each, one lower than the other."""
    m = m or Mesh()
    C, c, B = IRON, np.array(col), stout
    craft.turned(m, (0, 0, 0), Z, [(0, .070), (.008, .074), (.016, .070), (.022, .052), (.034, .040), (.040, .020), (.060, .014), (.075, .020), (.085, .024), (.095, .018), (.110, .011), (high*.55, .010), (high*.58, .016), (high*.62, .018), (high*.66, .012), (high*.90, .009), (high*.93, .016), (high*.96, .017), (high, .010), (high+.02, .006), (high+.032, .010), (high+.045, .002)], C, "worn", 14, c) if B == 1 else craft.turned(m, (0, 0, 0), Z, [(z, q*B) for z, q in [(0, .070), (.008, .074), (.016, .070), (.022, .052), (.034, .040), (.040, .020), (.060, .014), (.075, .020), (.085, .024), (.095, .018), (.110, .011), (high*.55, .010), (high*.58, .016), (high*.62, .018), (high*.66, .012), (high*.90, .009), (high*.93, .016), (high*.96, .017), (high, .010), (high+.02, .006), (high+.032, .010), (high+.045, .002)]], C, "worn", 14, c)
    b = V(0, 0, high*.945)
    for s in (-1, 1):
        q = [b+V(s*wide*t*.5, 0, -s*tip*t+.018*math.sin(math.pi*t)) for t in (0, .25, .5, .75, .94, 1.)]
        for i, (a, e) in enumerate(zip(q, q[1:])):
            craft.rope(m, [a, e], (.0075-.0009*i)*B, C, "worn", sides=6, tail=False, col=c)
        craft.turned(m, q[-1]-Z*.007, Z, [(0, .002), (.004, .009), (.012, .009), (.017, .002)], C, "worn", 8, c)
        p, w = q[-1]-Z*.006, high*.50
        craft.turned(m, p-Z*w, Z, [(z*B, q*B) for z, q in ((0, .018), (.002, .034), (.010, .054), (.021, .064), (.024, .065), (.020, .060), (.010, .046), (.005, .020), (.005, .001))], C, "worn", 16, c)
        for k in range(3):
            a = k*math.tau/3+.5
            craft.rope(m, [p, p+V(.062*B*math.cos(a), .062*B*math.sin(a), -w+.022*B)], .0019*B, C, "bar", sides=4, tail=False, col=c*.85)
    craft.turned(m, b+V(0, -.014, 0), (0, 1, 0), [(0, .004), (.003, .014), (.025, .014), (.028, .004)], C, "worn", 10, c*.9)
    return m


def strings(w=1.6, n=5, seed=0, W=WOOD, z=0.):
    """What a diver brings up, strung and hung to dry: a forged hook for each string along x under a beam at z = 0, ribbed scallops, a cone, a pierced stone, a tuft of weed at its end."""
    import hang
    m = Mesh()
    R = chance(("strings", seed))
    for i in range(n):
        p = V((i+.5+R.uniform(-.15, .15))/n*w-w/2, 0, z)
        h = hook(m, p, R.uniform(.10, .13), .0055, R.uniform(-.5, .5), .8)
        q, a = h-Z*.004, R.uniform(0, 6.3)
        L = R.uniform(.26, .42)
        craft.rope(m, [q, q+V(.004, 0, -L*.5), q-Z*L], .0038, REED, sides=4, tail=False, col=(.72, .62, .46))
        k, z_ = 0, .05
        while z_ < L-.01:
            r, e = R.uniform(.021, .034)*(1+.3*k), a+R.uniform(-.7, .7)+math.pi*(k % 2)*.35
            o = V(math.cos(e), math.sin(e), 0)
            kind = (i+k) % 4
            if kind == 1:
                craft.turned(m, q-Z*(z_-r*.6), V(.2*o[0], .2*o[1], -1), [(0, .002), (r*.5, r*.42), (r*.8, r*.40), (r*1.2, r*.66), (r*1.5, r*.62), (r*1.9, r*.78), (r*2.3, r*.45), (r*2.6, .003)], stock.BEAST, "bone", 9, np.array([.92, .74, .58])*R.uniform(.8, 1.1))
            else:
                for s in range(3):          # three to a knot, lapped round the cord, none the colour of the next
                    w_ = e+s*2.1+R.uniform(-.3, .3)
                    hang.scallop(m, q-Z*(z_+.012*(s-1))+V(math.cos(w_), math.sin(w_), 0)*(.006+r*.22), V(math.cos(w_), math.sin(w_), R.uniform(-.35, .25)), r*R.uniform(.72, 1.), np.array([(1., .86, .74), (.96, .62, .46), (.78, .70, .66), (1., .74, .52)][R.randrange(4)])*R.uniform(.62, 1.05), 6, R.uniform(-.5, .5))
            z_ += r*R.uniform(2.0, 2.6)
            k += 1
        for j in range(5):
            b = a+j*1.26
            craft.rope(m, [q-Z*L, q-Z*(L+.03)+V(math.cos(b), math.sin(b), 0)*.010, q-Z*(L+R.uniform(.05, .09))+V(math.cos(b), math.sin(b), 0)*.016], .0022, REED, sides=3, tail=False, col=(.66, .56, .40))
    return m


def leaf(m, at, along, out, l, w, S=IRON, col=1., row="worn"):
    """A carved leaf lying on a face: its midrib cut, its sides rising and falling away. 16 triangles."""
    a, n = unit(along), unit(out)
    b = np.cross(n, a)
    T = np.array([0, .2, .5, .8, 1.])
    W_ = np.array([.25, .85, 1., .55, .03])*w/2
    H = np.array([.35, 1., .9, .6, .1])*l*.16
    G = np.array([[V(*at)+a*l*t+b*x*q+n*(hh*(.55 if x == 0 else 1. if abs(x) < 1 else .0)) for x in (-1, -.5, 0, .5, 1)] for t, q, hh in zip(T, W_, H)])
    u, v = np.meshgrid(np.linspace(0, .06, 5), T*.1)
    up = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ n
    m.grid(S.mat, G, np.stack([u, np.full_like(v, float(S.v(row, .5)))+v*.02], -1), np.array([.55, 1.1, .6, 1.1, .55])[None, :, None]*np.ones((5, 1, 3))*col, True, flip=bool(up < 0))


def gilt(w, h, col=(.95, .66, .26), seed=0):
    """A picture frame with no picture, standing on y = 0's floor and leaning on nothing: a carved moulding mitred at its corners, a bead within, a shell on each corner. Lies in the plane y = 0, its foot z = 0."""
    import hang
    import mason
    f = Mesh()
    c = np.array(col)
    S, t = IRON, .078
    path = [V(x*(w/2-t/2), y*(h/2-t/2), 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = ((-.5, 0), (-.5, .16), (-.46, .20), (-.40, .16), (-.38, .12), (-.30, .12), (-.20, .17), (-.08, .28), (.02, .42), (.06, .44), (.08, .52), (.14, .60), (.24, .64), (.34, .60), (.40, .52), (.42, .40), (.46, .38), (.5, .30), (.5, 0))          # a bead at the sight, a flat, a hollow that rises, a quirk, a round back
    for a, b, k in ((0, 5, .78), (4, 10, 1.), (9, 19, 1.12)):
        joinery.moulding(f, path, S, tuple((-x, y) for x, y in o[a:b])[::-1], t, row="worn", col=c*k, closed=True)
    for q in range(4):          # leaves cut at each corner, and one in the middle of each side
        a, b = path[q], path[(q+1) % 4]
        o_ = unit(V(a[0]/abs(a[0]), a[1]/abs(a[1]), 0))
        for e in (-.62, 0, .62):
            d_ = -o_*math.cos(e)+np.cross(Z, o_)*math.sin(e)
            leaf(f, a+o_*.012+Z*.026, d_, Z, .060 if e == 0 else .052, .022, S, c*1.15)
        u = unit(b-a)
        for s_ in (-1, 1):
            leaf(f, (a+b)/2+Z*.030, u*s_, Z, .055, .020, S, c*1.15)
    m = Mesh()
    for g, Ls in f.parts.items():
        for P, U, C, Q in Ls:
            M = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])
            tint = C
            m.tris(g, np.asarray(P) @ M+V(0, 0, h/2), U, tint, None if Q is None else np.asarray(Q) @ M)
    return m


def jug(m, at, axis=Z, h=.40, r=.13, col=(.80, .50, .36), ears=2, sides=20, seed=0):
    """A two-eared jug of the old town: full shoulders, a collar, a rolled lip, strap ears pinched on, a slip worn off its belly. 800 triangles."""
    import mason
    S, c, at = mason.STONE, np.array(col), V(*at)
    f, x, y = craft.frame(at, at+unit(axis))
    craft.turned(m, at, axis, [(0, r*.40), (h*.015, r*.50), (h*.05, r*.48), (h*.09, r*.58), (h*.20, r*.80), (h*.34, r*.96), (h*.47, r), (h*.58, r*.95), (h*.67, r*.78), (h*.735, r*.52), (h*.775, r*.40), (h*.80, r*.42), (h*.82, r*.37), (h*.91, r*.38), (h*.945, r*.50), (h*.975, r*.54), (h, r*.49), (h*.985, r*.40), (h*.90, r*.30)], S, "all", sides, c)
    for z, q, k in ((.60, .925, .62), (.625, .875, .70), (.44, 1.0, .74)):
        craft.turned(m, at+f*h*z, axis, [(0, r*q), (.0015, r*q+.0025), (.004, r*q+.0025), (.0055, r*q)], S, "all", sides, c*k, False)
    for s in (-1, 1)[:ears]:
        P = [at+f*h*a+x*s*r*b for a, b in ((.88, .36), (.915, .60), (.905, .84), (.83, 1.02), (.73, 1.05), (.65, .95), (.60, .90))]
        craft.bent(m, P, r*.26, r*.11, S, "all", up=x*s, arris=.003, col=c*.94)


def crate(w=.66, d=.46, h=.30, seed=0, jars=1, W=WOOD):
    """An open crate of slats nailed to corner posts, straw heaped in it and hanging over its edge, and a two-eared jug of the old town lying in the straw."""
    m = Mesh()
    R = chance(("finery crate", seed))
    n = 3
    for s in (-1, 1):
        for k in range(n):
            z, hh = h*(k+.5)/n, h/n-.010
            joinery.plank(m, V(-w/2, s*d/2, z), V(w/2, s*d/2, z), hh, .020, W, up=(0, s, 0), col=R.uniform(.62, .90), seed=seed+k+10*s, nails=2, split=.5)
            joinery.plank(m, V(s*w/2, -d/2+.02, z), V(s*w/2, d/2-.02, z), hh, .020, W, up=(s, 0, 0), col=R.uniform(.60, .86), seed=seed+k+20*s, nails=2, split=.3)
        for t in (-1, 1):
            joinery.beam(m, V(s*(w/2-.045), t*(d/2-.042), .005), V(s*(w/2-.045), t*(d/2-.042), h+.012), .045, .045, W, "beam1", col=.7, seed=seed+s+3*t, hewn=.7)
            joinery.plank(m, V(s*(w/2+.020), t*(d/2-.05), 0), V(s*(w/2+.020), t*(d/2-.05), h), .060, .016, W, up=(s, 0, 0), col=.78, seed=seed+s+5*t, nails=2, split=0)
    u, v = np.meshgrid(np.linspace(0, 1, 11), np.linspace(0, 1, 9))
    bump = lambda x, y: h-.050+.115*(1-abs(2*x-1)**2.4)*(1-abs(2*y-1)**2.4)+.014*np.sin(13*x+seed)*np.sin(11*y)
    G = np.stack([(u-.5)*(w-.03), (v-.5)*(d-.03), bump(u, v)], -1)
    m.grid(FINE, G-Z*.016, uv("straw", .36+.28*u, .36+.28*v), (.36, .30, .20), True, flip=_up(G))
    m.grid(FINE, G, uv("straw", .20+.6*u, .20+.6*v), .95, True, flip=_up(G))
    for k in range(3):
        a = R.uniform(0, 3)
        q = G-Z*.0+Z*(.008*k+.006)
        m.grid(FINE, q, uv("straw", .5+(u-.5)*math.cos(a)*.8-(v-.5)*math.sin(a)*.6, .5+(u-.5)*math.sin(a)*.8+(v-.5)*math.cos(a)*.6), R.uniform(.7, 1.05), True, flip=_up(G))
    for k in range(26):          # wads of it, standing and lying across each other
        a, t, x, y = R.uniform(0, 6.3), R.uniform(.05, .35), R.uniform(-.40, .40)*w, R.uniform(-.38, .38)*d
        L = R.uniform(.11, .19)
        c0 = V(x, y, bump(x/w+.5, y/d+.5)-.012)
        e, f = V(math.cos(a)*math.cos(t), math.sin(a)*math.cos(t), math.sin(t))*L, V(-math.sin(a), math.cos(a), 0)*L*R.uniform(.6, .9)
        b = R.uniform(.25, .5)
        q = [c0-f/2, c0+f/2, c0+f/2*1.2+e, c0-f/2*1.2+e]
        m.quad(FINE, *q, uv("straw", [b, b+.35, b+.35, b], [b, b, b+.38, b+.38]), R.uniform(.62, 1.05))
    for k in range(70):
        x, y, a, L = R.uniform(-.48, .48)*w, R.uniform(-.48, .48)*d, R.uniform(0, 6.3), R.uniform(.08, .20)
        p = V(x, y, bump(x/w+.5, y/d+.5)+.01)
        q = p+V(L*math.cos(a), L*math.sin(a), R.uniform(-.03, .09))
        craft.rope(m, [p, (p+q)/2+Z*.02, q], .0019, REED, "cane", sides=3, tail=False, col=np.array([1., .84, .50])*R.uniform(.55, 1.))
    for j in range(jars):
        jug(m, V(-w*.20+.30*j, -d*.04, h+.045), (.90, .18, .42) if j % 2 == 0 else (-.3, .2, 1.), .37, .135, (.84, .50, .34) if j % 2 == 0 else (.62, .60, .48))
    m.solid((0, 0, h/2), (w, d, h))
    return m


def catch(l=1.9, d=.50, h=.56, seed=0, n=34, W=WOOD):
    """A plank bench with the morning's catch on it: mussels and clams wet and dark under a fine net that hangs over its edge to the boards, and a coil of line. Its front at -y."""
    import fittings
    import hang
    m = Mesh()
    R = chance(("finery catch", seed))
    for k in range(3):
        joinery.plank(m, V(-l/2+R.uniform(0, .02), (k-1)*d/3, h), V(l/2-R.uniform(0, .02), (k-1)*d/3, h), d/3-.006, .045, W, col=R.uniform(.72, .92), seed=seed+k, nails=2, hewn=1.2)
    for x in (-1, 1):
        for y in (-1, 1):
            joinery.beam(m, V(x*(l/2-.12), y*(d/2-.02), 0), V(x*(l/2-.19), y*(d/2-.085), h-.04), .075, .060, W, "beam0", up=(1, 0, 0), col=.72, seed=seed+x+3*y)
        joinery.beam(m, V(x*(l/2-.19), -d/2+.03, h-.075), V(x*(l/2-.19), d/2-.03, h-.075), .07, .065, W, "beam1", col=.66, seed=seed+x+8)
        joinery.beam(m, V(x*(l/2-.15), -d/2+.06, .17), V(x*(l/2-.15), d/2-.06, .17), .05, .05, W, "beam1", col=.62, seed=seed+x+18)
    joinery.beam(m, V(-l/2+.13, 0, .17), V(l/2-.13, 0, .17), .05, .05, W, "beam0", col=.62, seed=seed+28)
    a0, a1, hh = .02, l/2-.13, .085
    g = lambda x, y: hh*max(0., 1-abs((x-(a0+a1)/2)/((a1-a0)*.5))**2.4-abs(y/(d*.46))**2.4)**.7
    q = []
    for _ in range(4000):
        x, y = R.uniform(a0, a1), R.uniform(-d*.43, d*.43)
        if g(x, y) > .004 and all(math.hypot(x-a, y-b) > .058 for a, b in q):
            q.append((x, y))
        if len(q) >= n:
            break
    for k, (x, y) in enumerate(q):
        c = (fittings.WET[k % len(fittings.WET)]*R.uniform(.8, 1.5)) if k % 9 else np.array([.62, .50, .40])
        fittings.shell(m, (x, y, h+.004+max(0, g(x, y)-.022)), R.uniform(.084, .118), R.uniform(0, 6.3), R.uniform(-.9, .9), 2 if k % 9 else 0, c, R.randrange(99))
    Q = np.array([(x, y, h+.012+max(0, g(x, y)-.022), .060) for x, y in q])

    def under(x, y):
        z = np.where(y > -d/2, h+.004, h-.02)
        for cx, cy, cz, rr in Q:
            z = np.maximum(z, np.where((x-cx)**2+(y-cy)**2 < rr*rr, cz+.030*np.sqrt(np.clip(1-((x-cx)**2+(y-cy)**2)/rr**2, 0, 1)), 0))
        return z
    shroud(m, under, (a0-.10, l/2+.01), (-d/2-.004, d/2-.01), .36, -d/2, .95, seed=seed)
    m.add(hang.coil(.20, 5, .017, seed+3), V(-l*.28, 0, h))
    m.solid((0, 0, h/2), (l, d, h))
    return m


def beamhoist(l=2.6, drop=.9, seed=0, W=WOOD, straps=.8):
    """A squared beam in forged stirrups with a block, a chain and a hook under it: the beam along x at z = 0. Each stirrup is one bar bent round the beam, its feet turned out and bolted."""
    import fittings
    m = Mesh()
    joinery.beam(m, V(-l/2, 0, 0), V(l/2, 0, 0), .21, .23, W, "beam0", col=.82, seed=seed, hewn=1.)
    c = np.array([.62, .52, .44])
    w, h = .115, .125
    n = max(2, round(l/straps))
    for x in [v if abs(v) > .17 else .24 for v in (-l/2+(i+.5)*l/n for i in range(n))]+[0.]:
        b = .075 if x else .095
        P = [V(x, -w, h), V(x, -w, -h), V(x, w, -h), V(x, w, h)]
        for a, e, up in zip(P, P[1:]+P[:1], ((0, -1, 0), (0, 0, -1), (0, 1, 0), Z)):
            t = unit(e-a)
            craft.member(m, a-t*.006, e+t*.006, b, .014, IRON, "strap", arris=.004, up=up, col=c)
        for s in (-1, 1):
            for z in (-.06, .06):
                craft.turned(m, V(x, s*(w+.006), z), (0, s, 0), [(0, .019), (.006, .019), (.012, .013), (.020, .011), (.022, .002)], IRON, "worn", 6, c*1.1)
    for s in (-1, 1):
        craft.member(m, V(0, s*.062, -h+.01), V(0, s*.056, -.40), .10, .030, W, "board1", arris=.010, up=(0, 1, 0), col=.66)
        craft.member(m, V(0, s*.079, -h+.02), V(0, s*.073, -.41), .038, .010, IRON, "strap", arris=.002, up=(0, 1, 0), col=c)
    craft.turned(m, V(0, -.036, -.29), (0, 1, 0), [(0, .104), (.010, .106), (.022, .078), (.050, .078), (.062, .106), (.072, .104)], IRON, "plate", 18, c*.9)
    craft.turned(m, V(0, -.100, -.29), (0, 1, 0), [(0, .010), (.004, .024), (.196, .024), (.200, .010)], IRON, "worn", 8, c)
    craft.chain(m, [V(.082, 0, -.29), V(.082, 0, -.29-drop)], IRON, "bar", .078, .013, col=c)
    craft.chain(m, [V(-.082, 0, -.29), V(-.082, 0, -.29-drop*.55), V(-.10, .02, -.29-drop*.72)], IRON, "bar", .078, .011, col=c*.9)
    P = V(.082, 0, -.31-drop)
    craft.turned(m, P-Z*.075, Z, [(0, .018), (.014, .032), (.046, .032), (.060, .016), (.085, .012)], IRON, "worn", 9, c)
    H = [P-Z*.07, P-Z*.11, *[P+V(.075*math.cos(a), 0, -.205+.080*math.sin(a)) for a in np.linspace(.42*math.pi, -1.12*math.pi, 13)]]
    for i, (a, b) in enumerate(zip(H, H[1:])):
        craft.rope(m, [a, b], .019-.008*max(0, i-9)/4, IRON, "bar", sides=8, tail=False, col=c*1.05)
    craft.turned(m, H[-1], H[-1]-H[-2]+V(-.01, 0, .02), [(0, .012), (.02, .009), (.045, .001)], IRON, "bar", 7, c*1.05)
    return m


def hidelamp(high=.44, r=.17, drop=.5, seed=0, wood=WOOD):
    """A hall's lantern: six posts between a flat foot and a low roof, scraped hide stretched in them with the flame behind it, hung on a chain from a ring at z = 0. 1,500 triangles. Its `fires` are set."""
    m = Mesh()
    top, n = -drop, 6
    foot = top-.15-high
    craft.turned(m, (0, 0, .004), -Z, [(0, .03), (.004, .055), (.014, .052), (.020, .02)], IRON, "plate", 10, .7)
    ring(m, (0, 0, -.036), .030, .007, .8)
    craft.chain(m, [V(0, 0, -.062), V(0, 0, top+.055)], IRON, "bar", link=.072, bar=.009, col=.85)
    ring(m, (0, 0, top+.032), .036, .007, .8)
    craft.turned(m, (0, 0, top+.002), -Z, [(0, .008), (.006, .020), (.018, .022)], IRON, "plate", 8, .7)
    K = [V(math.cos(k*math.tau/n+.26), math.sin(k*math.tau/n+.26), 0) for k in range(n)]
    for k in range(n):
        a, b = K[k], K[(k+1) % n]
        o = unit(a+b)
        for z, q, h, w, c in ((foot, r+.045, .026, .05, .30), (foot+high+.026, r+.055, .026, .05, .62), (foot+.028, r+.004, .022, .022, .8), (foot+high-.002, r+.004, .022, .022, .8)):
            craft.member(m, a*q+Z*(z+h/2), b*q+Z*(z+h/2), w, h, wood, "beam1", arris=.004, col=c*np.array([1., .72, .55]), seed=seed+k)
        craft.member(m, a*(r+.010)+Z*(foot+.01), a*(r+.010)+Z*(foot+high+.03), .026, .026, wood, "beam0", arris=.005, up=a, col=np.array([1., .72, .55])*.66, seed=seed+k+9)
        craft.turned(m, a*(r+.026)+Z*(foot+high*.5), a, [(0, .008), (.004, .008), (.006, .001)], IRON, "worn", 6, .9)
        P = [a*(r+.058)+Z*(foot+high+.050), b*(r+.058)+Z*(foot+high+.050), b*.030+Z*(top-.016), a*.030+Z*(top-.016)]          # its roof, of sheet iron
        u = lambda p: ((p @ unit(b-a))/IRON.metres+.3, float(IRON.v("plate", .15+.7*min(1, math.hypot(p[0], p[1])/(r+.06)))))
        m.quad(IRON.mat, *P, [u(p) for p in P], .8)
        X, Y = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 6))          # the hide, drawn in between its thongs
        G = (a*(1-X[..., None])+b*X[..., None])*(r-.002)+Z*(foot+.03+(high-.02)*Y)[..., None]-o*(.016*np.sin(math.pi*X)*np.sin(math.pi*Y))[..., None]
        i, j = k % 3, k//3
        U = np.stack([(i+.10+.80*X)/3, (j+.10+.80*Y)/2], -1)
        C = (.62+.55*np.exp(-((X-.5)/.45)**2-((Y-.36)/.42)**2))[..., None]*np.array([1., .86, .66])
        m.grid("SrLit", G, U, C, True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ o < 0))
        q = [a*(r+.02)+Z*(foot+.002), b*(r+.02)+Z*(foot+.002)]
        m.tris(WOOD.mat, np.array([q[1], q[0], V(0, 0, foot+.002)]), np.array([(.1, .5), (.2, .5), (.15, .52)])*1., .16)
    m.fires = [dict(kind="lantern", at=[0, 0, foot+high*.45], light=True, fixture="built in")]
    return m


def bandpost(high=5.4, r=.19, foot=0., seed=0, tide=None, wood=WOOD):
    """A post of the coast that marks a corner: no two lengths of it alike - bare split trunk, a long wrap of rope, cut lozenges, notched rings, one collar of white shell - and a head like a shut bud, scaled, on a
    white band. z = 0 its foot; above `foot` it is dressed. 5,000 triangles."""
    import hang
    import weave
    m = Mesh()
    R = chance(("bandpost", seed))
    w = lambda z: r*(1-.16*z/high)
    body = high-.62
    grey = np.array([.86, .82, .76])
    zs = np.linspace(0, body, max(4, round(body/.5)))
    craft.turned(m, (0, 0, 0), Z, [(z, w(z)*(.90+.02*math.sin(z*3+seed))) for z in zs], wood, "beam0", 12, grey*(.62 if tide else .8))
    z = max(foot, .05)
    kinds = ["wrap", "rings", "cut", "bare", "shell", "wrap", "cut", "rings", "bare", "wrap", "shell", "cut"]
    k = seed % 3
    while z < body-.12:
        kind, h = kinds[k % len(kinds)], R.uniform(.22, .34)
        h = {"wrap": R.uniform(.30, .62), "bare": R.uniform(.30, .60), "rings": R.uniform(.20, .30), "cut": R.uniform(.34, .48), "shell": .16}[kind]
        h = min(h, body-z)
        if kind == "wrap":
            weave.lash(m, (0, 0, z+h/2), Z, w(z)*.93, max(3, round(h/.030)), .030, 0, per=12, sides=5, col=np.array([.92, .76, .54])*R.uniform(.72, 1.))
        elif kind == "rings":
            n = max(2, round(h/.075))
            for i in range(n):
                zz = z+h*i/n
                craft.turned(m, (0, 0, zz), Z, [(0, w(z)*.9), (.010, w(z)*1.06), (h/n-.022, w(z)*1.09), (h/n-.008, w(z)*.9)], wood, "beam1", 12, grey*R.uniform(.62, .95), False)
        elif kind == "cut":
            craft.turned(m, (0, 0, z), Z, [(0, w(z)*.9), (.02, w(z)*1.02), (h-.02, w(z)*1.02), (h, w(z)*.9)], wood, "beam0", 12, grey*.50, False)
            n = 7
            for j in range(2):
                for i in range(n):
                    a = (i+.5*j)*math.tau/n
                    o, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
                    c, p, q = o*w(z)*1.0+Z*(z+h*(.27+.46*j)), t*w(z)*.40, Z*h*.235
                    e = o*w(z)*.16
                    for A, B in ((-q, p), (p, q), (q, -p), (-p, -q)):
                        m.tris(wood.mat, np.array([c+A, c+B, c+e]), np.array([[(c+A)[2]/2, float(wood.v("beam1", .3))], [(c+B)[2]/2, float(wood.v("beam1", .5))], [c[2]/2, float(wood.v("beam1", .7))]]), grey*(1.15 if j else .95))
        elif kind == "shell":
            craft.turned(m, (0, 0, z), Z, [(0, w(z)*.9), (.012, w(z)*1.10), (h-.012, w(z)*1.10), (h, w(z)*.9)], stock.BEAST, "bone", 12, np.array([1., .95, .84]), False)
            for i in range(9):
                a = i*math.tau/9
                o = V(math.cos(a), math.sin(a), 0)
                hang.scallop(m, o*w(z)*1.11+Z*(z+h*.5), o, .052, .95, 5, 0)
        z += h+.006
        k += 1
    b = w(body)
    craft.turned(m, (0, 0, body-.01), Z, [(0, b*.9), (.01, b*1.22), (.05, b*1.26), (.06, b*1.05), (.07, b*1.12), (.20, b*1.30), (.34, b*1.22), (.46, b*.88), (.56, b*.42), (.61, .004)], wood, "beam0", 12, grey*.55)
    craft.turned(m, (0, 0, body+.055), Z, [(0, b*1.1), (.006, b*1.30), (.050, b*1.32), (.056, b*1.1)], stock.BEAST, "bone", 12, np.array([1., .95, .84]), False)
    for j in range(4):          # the scales of the bud, each row lapped over the one above
        z, q = body+.13+.105*j, np.interp(.13+.105*j, [.07, .20, .34, .46, .56], [b*1.12, b*1.30, b*1.22, b*.88, b*.42])
        n = 9-j
        for i in range(n):
            a = (i+.5*(j % 2))*math.tau/n
            o = V(math.cos(a), math.sin(a), .25-.25*j)
            leaf(m, V(math.cos(a), math.sin(a), 0)*(q*.97)+Z*(z-.03), unit(Z-V(math.cos(a), math.sin(a), 0)*(.10+.22*j)), o, .150, .105, wood, grey*R.uniform(.70, 1.0), "beam1")
    m.solid((0, 0, high/2), (r*2, r*2, high))
    return m


def armlamp(high=2.5, arm=.55, seed=0, wood=WOOD):
    """A post with a forged arm and a caged lantern on it: z = 0 the deck, the arm towards +x. Its `fires` are set."""
    from lite import works
    m = Mesh()
    works.pole(m, (0, 0, -.05), (0, 0, high), .060, wood, sides=9, seed=seed)
    z = high-.16
    craft.rope(m, [V(-.03, 0, z), V(arm*.5, 0, z+.03), V(arm, 0, z), V(arm+.05, 0, z+.02), V(arm+.05, 0, z+.06), V(arm+.015, 0, z+.06)], .013, IRON, "bar", sides=6, tail=False, col=.8)
    craft.rope(m, [V(.05, 0, z-.40), V(.16, 0, z-.34), V(arm*.62, 0, z-.14), V(arm*.74, 0, z+.005)], .010, IRON, "bar", sides=6, tail=False, col=.8)
    for q in (z, z-.38):
        craft.turned(m, (0, 0, q-.03), Z, [(0, .058), (.004, .068), (.056, .068), (.060, .058)], IRON, "plate", 10, .75)
    c = cage(.36, .125, .14, seed, 8, 2)
    at = V(arm*.93, 0, z-.012)
    m.add(c, at)
    m.fires = [{**f, "at": [float(v) for v in at+np.array(f["at"])]} for f in c.fires]
    return m

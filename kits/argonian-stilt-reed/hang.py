"""What hangs, leans, covers and is painted on: the layer over the furniture that says whose room it is. All of it is fixed; loose things a player takes are held ones, by id.

    hang.line(1.6, 'fish', 9, seed=3)           # a pole or a cord along x at z = 0, hung with things: fish, herb, teeth, skull, feather, onion, float, shell, joint, glove, gourd
    hang.blanket(2.0, .9, 'rose')               # over a bed whose top is z = 0
    hang.coat('scraped', AMBER)                 # on a peg; the wall is y = 0, z over the floor
Ceiling things hang down from z = 0. Wall things have their back at y = 0 and look to -y. Floor things stand on z = 0. Sizes in metres."""
from stock import *  # noqa: F403
from stock import BEAST, CLAY, COPPER, DARK, DYES, GOODS, IRON, PLASTER, REED, WHITE, WOOD, Mesh, V, Z, beasts, chance, cover, craft, math, mesh, np, unit, wares, works

AMBER, TAR, CHALK = np.array([.98, .60, .22]), np.array([.30, .27, .25]), np.array([1.5, 1.45, 1.35])
STONE = craft.Stock(WHITE, dict(all=(.01, .115)), 4., "stone")
POT = craft.Stock(CLAY, dict(all=(.05, .30)), 4., "stone")
GLOW = craft.Stock("SrGlass", dict(all=(.02, .98)), 1., "glass")


HARVEST = dict(fish=3, herb=3, onion=2, gourd=2)          # what is hung to be eaten or brewed, and how many shapes each has


def bunch(kind, k=0):
    """One hung fish, bunch of herbs, string of onions or gourd, its zero at the hook."""
    m = Mesh()
    _one(m, kind, V(0, 0, 0), chance(("bunch", kind, k)))
    return m


def _one(m, kind, p, R, s=1.):
    """One thing on its cord, its top at p."""
    drop = R.uniform(.03, .12)
    q = p-Z*drop
    if kind != "teeth":
        craft.rope(m, [p, q], .006, REED, sides=3, tail=False)
    a = R.uniform(0, 6.28)
    d = V(math.cos(a), math.sin(a), 0)
    if kind == "fish":          # split and smoked, hung by the tail
        L, w = R.uniform(.30, .44)*s, R.uniform(.060, .085)*s
        c = np.array([.66, .47, .33])*R.uniform(.62, 1.1)
        o = np.cross(d, Z)
        S = np.array([0, .05, .12, .19, .30, .45, .60, .74, .82, .90, .96, 1.])
        prof = np.array([.92, .62, .20, .17, .48, .82, 1., .96, .84, .78, .52, .16])
        T = np.linspace(-1, 1, 5)
        G = np.array([[q-Z*L*(u-(.05*(1-abs(t)) if u < .02 else 0))+d*w*k*t+o*(.020*(1-t*t)*(k > .3)+.010*math.sin(5*u)) for t in T] for u, k in zip(S, prof)])
        tone = np.array([[c*(.55 if abs(t) > .9 else 1.)*(.42 if .78 < u < .84 else .60 if u > .84 or u < .1 else .62+.38*abs(math.sin(9*u))) for t in T] for u in S])
        for f in (1, -1):
            beasts.skin(m, G, BEAST, "eel" if f > 0 else "scraped", out=o*f, tone=tone*(1. if f > 0 else np.array([.85, .55, .45])))
        for sd in (-1, 1):          # fins, dried stiff
            for u, r in ((.70, .55), (.42, .34)):
                p0 = q-Z*L*u+d*w*sd*.80
                beasts.cutout(m, [p0, p0+d*sd*w*r+Z*L*.085, p0+d*sd*w*r*.8+Z*L*.02, p0-Z*L*.055], [.2, .8, .6, .3], BEAST, "eel", c*.6, .003)
        for f in (1, -1):          # the eye
            craft.turned(m, q-Z*L*.91+d*w*.30+o*f*.018, o*f, [(0, .008*s), (.004, .006*s)], DARK, "beam0", sides=6, col=.1)
    elif kind == "herb":
        L = R.uniform(.28, .44)*s
        c = np.array(R.choice([(.62, .80, .46), (.80, .86, .52), (.92, .72, .48), (.70, .62, .70)]))*R.uniform(.7, 1.)
        for k in range(4):          # stalks tied by their ends, their leaf ends loose
            b = a+k*math.pi/4
            e = V(math.cos(b), math.sin(b), 0)*.075*s
            for f in (1, -1):
                cover.fringe(m, q-e*f-Z*.04, q+e*f-Z*.04, -Z, L*R.uniform(.85, 1.15), np.cross(e, Z)*f, REED, c*1.35)
        craft.turned(m, q+Z*.03, -Z, [(0, .012), (.03, .030*s), (.10, .034*s), (.12, .02)], REED, "bark", sides=6, col=c*.8)
        craft.bind(m, q-Z*.05, Z, .036*s, 3, REED, .009, sides=6)
    elif kind == "teeth":
        L = R.uniform(.05, .11)*s
        beasts.bone(m, [p, p-Z*L*.5+d*.012, p-Z*L], [.014*s, .011*s, .002], BEAST, "bone", 4, step=.05, col=R.uniform(.8, 1.15))
    elif kind == "skull":
        r = R.uniform(.045, .065)*s
        craft.turned(m, q, -Z, [(0, r*.5), (r*.5, r*1.0), (r*1.2, r*.95), (r*1.9, r*.55), (r*2.5, r*.35)], BEAST, "bone", sides=7, col=1.05)
        for k in (-1, 1):
            craft.turned(m, q-Z*r*.9+np.cross(d, Z)*k*r*.45+d*r*.72, d, [(0, r*.28), (.006, r*.26)], DARK, "beam0", sides=5, col=.25)
    elif kind == "feather":
        for k in range(4):
            L = R.uniform(.28, .5)*s
            b = a+k*1.5
            e = V(math.cos(b), math.sin(b), 0)
            o = np.cross(e, Z)
            c = np.array(R.choice([(.34, .34, .40), (.26, .28, .34), (.30, .36, .36), (.95, .88, .74)]))
            P = [q, q-Z*L*.35+o*.035+e*.03, q-Z*L*.8+o*.028+e*.06, q-Z*L+e*.08, q-Z*L*.8-o*.022+e*.06, q-Z*L*.35-o*.030+e*.03]
            beasts.cutout(m, P, [.5, .9, .9, .5, .1, .1], BEAST, "black" if c[0] < .4 else "horn", c*2.2 if c[0] < .4 else c, .006)
    elif kind in ("onion", "gourd", "float"):
        n = 5 if kind == "onion" else 1
        for k in range(n):
            r = (R.uniform(.030, .042) if kind == "onion" else R.uniform(.07, .10) if kind == "gourd" else .055)*s
            c = {"onion": np.array([1.15, .80, .52]), "gourd": np.array([.95, .80, .52]), "float": np.array([1., .86, .66])}[kind]*R.uniform(.8, 1.1)
            o = q-Z*k*.062*s+V(math.cos(k*2.2), math.sin(k*2.2), 0)*.022*(n > 1)
            craft.turned(m, o, -Z, [(0, r*.25), (r*.5, r*.55 if kind == "gourd" else r*.85), (r*1.3, r), (r*2.1, r*.6), (r*2.3, .004)], GOODS if kind != "float" else WOOD, "ware0" if kind != "float" else "beam0", sides=7, col=c)
    elif kind == "shell":
        for k in range(3):
            r = R.uniform(.03, .05)*s
            craft.turned(m, q-Z*k*.10, d, [(0, r), (r*.35, r*.8), (r*.55, r*.2)], BEAST, "shell", sides=7, col=R.uniform(.85, 1.15))
        craft.rope(m, [q, q-Z*.26], .005, REED, sides=3, tail=False)
    elif kind == "joint":
        beasts.bone(m, [q, q-Z*R.uniform(.14, .30)*s], [.018*s, .016*s], BEAST, "bone", 5, knob=(1.5, 1.5), seed=R.randrange(9))
    elif kind == "glove":
        glove(m, q, R.uniform(.24, .30)*s, AMBER*R.uniform(.55, 1.), d)


def line(w=1.6, what="fish", n=8, seed=0, pole=True, sag=.0, who=None, s=1.):
    """A pole or a cord along x, w long, hung with n things of one kind, or of several in turn when `what` is a list."""
    m = Mesh()
    R = chance(("line", str(what), seed))
    K = [what] if isinstance(what, str) else list(what)
    at = lambda t: V((t-.5)*w, 0, -4*sag*t*(1-t))
    if pole:
        works.pole(m, at(0), at(1), .020, who.wood if who else WOOD, sides=5, seed=seed)
    else:
        craft.rope(m, [at(t) for t in np.linspace(0, 1, 7)], .009, REED, sides=4, tail=False)
    m.hung = []          # food and herbs are items of their own, which a player harvests: Site.put hangs them
    for i in range(n):
        t = (i+.5+R.uniform(-.22, .22))/n
        if K[i % len(K)] in HARVEST:
            m.hung.append((K[i % len(K)], at(t)-Z*.01, R.uniform(0, 6.28), i))
        else:
            _one(m, K[i % len(K)], at(t)-Z*.01, R, s)
    return m


def cords(high, w=0., drop=.1):
    """Two cords by which a line hangs from the roof: from z = 0 of the line up to `high` over it."""
    m = Mesh()
    for s in (-1, 1) if w else (0,):
        craft.rope(m, [V(s*w/2, 0, -drop*0), V(s*w/2, 0, high)], .008, REED, sides=3, tail=False)
    return m


def glove(m, p, L, col, d=V(1, 0, 0)):
    """A glove of dipped rubber, hung by its cuff at p."""
    beasts.bone(m, [p, p-Z*L*.45, p-Z*L*.62], [L*.17, L*.15, L*.17], BEAST, "scraped", 9, flat=.42, col=col, up=d)
    craft.bind(m, p-Z*L*.12, Z, L*.165, 2, REED, .006, sides=8, col=.5)
    for k in (-1, 1):
        craft.rope(m, [p-Z*L*.14+d*k*L*.10, p-Z*L*.36+d*k*L*.09, p-Z*L*.58+d*k*L*.12], .004, REED, sides=3, tail=False, col=.4)
    g_ = chance(("glove", round(float(p[0]), 2), round(float(L), 3)))
    n_, bend = np.cross(d, Z), g_.uniform(-.10, .16)
    for k in (-1.2, -.4, .4, 1.2):
        tip = p-Z*L*(1.02-.10*abs(k)-.05*(k > 1))+d*k*L*(.15+g_.uniform(0, .05))
        beasts.bone(m, [p-Z*L*.58+d*k*L*.12, (p-Z*L*.80+d*k*L*.145)-n_*L*bend*.5, tip-n_*L*bend*(1+g_.uniform(-.3, .5))], [L*.050, L*.046, L*.032], BEAST, "scraped", 6, knob=(None, .9), col=col)
    beasts.bone(m, [p-Z*L*.40+d*L*.15, p-Z*L*.66+d*L*.32], [L*.056, L*.040], BEAST, "scraped", 6, knob=(None, .9), col=col)


def coat(row="scraped", col=(1, 1, 1), L=1.05, w=.46, seed=0):
    """A long coat of hide or rubber on a peg, its peg at z = 0, its back to the wall."""
    m = Mesh()
    R = chance(("coat", seed))
    S, A = np.linspace(0, 1, 9), np.linspace(0, math.pi, 21)
    half = np.interp(S, [0, .10, .2, .5, 1], [.16, .42, .46, .44, .58])*w
    G = np.array([[V(-h*math.cos(a), -.02-(.05+.05*u)*math.sin(a)-.026*math.sin(9*a+2*u+seed)*(.3+u), -.02-L*u) for a in A] for u, h in zip(S, half)])
    for f, k in ((1, 1.), (-1, .4)):
        fold_ = np.array([[(.62+.38*math.sin(9*a+2*u+seed)**2)*(1-.55*math.exp(-((a-math.pi/2)/.07)**2)*(u > .12))*(1-.35*max(0, u-.8)/.2) for a in A] for u in S])
        beasts.skin(m, G, BEAST, row, out=(0, -f, 0), tone=np.asarray(col, float)*k*fold_[..., None])
    for s in (-1, 1):
        beasts.bone(m, [V(s*w*.40, -.05, -.10), V(s*w*.56, -.06, -.34), V(s*w*.52, -.09, -.62+R.uniform(-.04, .04))], [.065, .06, .068], BEAST, row, 6, col=np.asarray(col)*.92)
    craft.turned(m, (0, .0, .0), (0, -1, .15), [(0, .014), (.12, .012)], WOOD, "beam0", sides=5)
    return m


def sheet(col=AMBER, L=1.2, w=.5, seed=0):
    """A sheet of raw rubber pinned by its head to a lath, its foot curled, z = 0 the lath."""
    m = Mesh()
    S, A = np.linspace(0, 1, 12), np.linspace(-1, 1, 19)
    P = np.array([[V(a*w/2*(1-.16*u**.7+.05*math.sin(5*u+seed)), -.075-(.012+.050*u)*math.sin(5.2*a+1.5*u+seed)-.10*max(0, u-.8)**1.5*5, -L*u*(1+.03*math.sin(3*a+seed))) for a in A] for u in S])
    tone = np.array([[(.56+.44*(.5-.5*math.sin(5.2*a+1.5*u+seed)))*(1-.25*u) for a in A] for u in S])
    for f, k in ((1, 1.), (-1, .5)):
        beasts.skin(m, P, BEAST, "scraped", out=(0, -f, 0), tone=np.asarray(col, float)*k*tone[..., None])
    for line_ in (P[:, 0], P[:, -1], P[-1]):          # its rolled edge
        craft.rope(m, list(line_), .009, BEAST, "scraped", sides=4, tail=False, col=np.asarray(col, float)*.7)
    craft.member(m, (-w/2-.06, -.05, .01), (w/2+.06, -.05, .01), .05, .05, WOOD, "beam0", col=.8)
    for x in (-w*.4, 0, w*.4):
        craft.bind(m, (x, -.05, .01), (1, 0, 0), .030, 3, REED, .007, sides=6)
    return m


def boots(col=(1, 1, 1), row="horn", seed=0, h=.36):
    m = Mesh()
    for s in (-1, 1):
        x, t = s*.09, .18*s+.1*seed
        d = V(math.sin(t), -math.cos(t), 0)
        beasts.bone(m, [V(x, 0, h), V(x, 0, h*.5), V(x, 0, .09)], [.070, .055, .058], BEAST, row, 7, col=col)
        beasts.bone(m, [V(x, 0, .055)-d*.05, V(x, 0, .055)+d*.10, V(x, 0, .04)+d*.21], [.052, .050, .030], BEAST, row, 6, col=np.asarray(col)*.9)
    return m


def _face(u, v, kind):
    """Height and white paint of a carved face at u, v in -1..1 (v up)."""
    n = math.exp(-(u/.16)**2)*max(0, min(1, 1.1-abs(v+.08)*1.9))
    brow = math.exp(-((v-.34-.16*abs(u))/.11)**2)*(abs(u) < .75)
    eye = math.exp(-(((abs(u)-.36)/.17)**2+((v-.12-.1*abs(u))/.10)**2))
    mouth = math.exp(-((v+.52+.12*u*u)/.09)**2)*(abs(u) < .55)
    cheek = math.exp(-(((abs(u)-.48)/.2)**2+((v+.2)/.24)**2))
    h = .55*n+.42*brow-.55*eye-.40*mouth+.20*cheek
    paint = (brow > .35)+(n > .55)+(cheek > .55 and kind != "plain")+(abs(abs(u)-.72) < .10 and v < .2)+(mouth > .25 and int((u+1)*9) % 2 == 0)
    return h, min(1, paint), eye


def mask(w=.34, h=.52, kind="beast", row="black", seed=0, up=0.):
    """A carved and painted face, its middle at z = `up`: worn, warned with, hung on a post. Horned when it is a beast's."""
    m = Mesh()
    X, Y = np.linspace(-1, 1, 19), np.linspace(-1, 1, 23)
    G, C = np.zeros((23, 19, 3)), np.zeros((23, 19, 3))
    for j, v in enumerate(Y):
        k = np.interp(v, [-1, -.75, -.2, .5, .85, 1], [.18, .52, .86, 1, .80, .45])
        for i, u in enumerate(X):
            z, p, e = _face(u, v, kind)
            G[j, i] = V(u*k*w/2, -.02-.07*(1-u*u)**.5-.045*z, up+v*h/2)
            C[j, i] = (CHALK*.95 if p else np.ones(3)*.55)*(1-.75*min(1, e*1.3))
    beasts.skin(m, G, BEAST, "bone", out=(0, -1, 0), tone=C)
    if kind == "beast":
        for s in (-1, 1):
            beasts.bone(m, [V(s*w*.34, -.05, up+h*.40), V(s*w*.62, -.06, up+h*.58), V(s*w*.60, -.08, up+h*.86)], [.030, .022, .003], BEAST, row, 6)
        for k in range(-2, 3):
            beasts.bone(m, [V(k*w*.09, -.085, up-h*.29), V(k*w*.09, -.10, up-h*.36)], [.010, .002], BEAST, "bone", 4, col=1.2)
    return m


def shield(r=.36, row="scraped", face=True, seed=0, split=False, col=(.72, .52, .40), up=0.):
    """A round shield on a wall, its middle at z = `up`: hide on a hoop with a face painted on it, or a beaten one, split."""
    m = Mesh()
    N, K = 52, 19
    A, Q = np.linspace(0, 2*math.pi, N+1), np.linspace(0, 1, K+1)
    G, C = np.zeros((K+1, N+1, 3)), np.zeros((K+1, N+1, 3))
    for i, q in enumerate(Q):
        for j, a in enumerate(A):
            u, v = q*math.cos(a), q*math.sin(a)
            _, p, e = _face(u*(1.15+.25*((seed*5) % 3-1)), v*1.15+.08*(seed % 3-1), "plain" if seed % 2 else "beast")
            G[i, j] = V(u*r, -.03-.07*(1-q*q), up+v*r)
            C[i, j] = np.array([.98, .95, .86]) if face and p else np.array([.05, .04, .04]) if face and e > .45 else np.asarray(col)*(np.array([.40, .26, .18]) if face else 1.)*(1-.35*(q > .92))
    if split:
        G[..., 0] += np.where(np.cos(A)[None] > 0, .045, -.02)
        G[..., 2] += np.where(np.cos(A)[None] > 0, -.05, 0)
    for f, k in ((1, 1.),) if face else ((1, 1.), (-1, .3)):
        beasts.skin(m, G, BEAST, "bone" if face else row, out=(0, -f, 0), tone=C*k)
    if split:
        return m
    craft.rope(m, [V(r*math.cos(a), -.03, up+r*math.sin(a)) for a in np.linspace(0, 2*math.pi, 25)], .024, WOOD, "beam0", sides=6, tail=False, col=.7)
    craft.rope(m, [V(r*(1.03 if k % 2 else .88)*math.cos(k*math.pi/18), -.045, up+r*(1.03 if k % 2 else .88)*math.sin(k*math.pi/18)) for k in range(37)], .005, REED, sides=3, tail=False, col=.6)
    return m


def drum(r=.27, h=.55, seed=0):
    """A hide drum laced over a hollow stump."""
    m = Mesh()
    craft.turned(m, (0, 0, 0), Z, [(0, r*.92), (h*.5, r*.84), (h, r)], DARK, "beam0", sides=12, col=1.2)
    craft.turned(m, (0, 0, h), Z, [(-.10, r*1.05), (0, r*1.06), (.012, r*.92), (.004, .01)], BEAST, "scraped", sides=12, col=1.1)
    for k in range(12):
        a, b = k*math.pi/6, (k+.5)*math.pi/6
        for z0, z1, p, q in ((h-.09, .14, a, b), (.14, h-.09, b, a+math.pi/6)):
            craft.rope(m, [V(1.07*r*math.cos(p), 1.07*r*math.sin(p), z0), V(.98*r*math.cos(q), .98*r*math.sin(q), z1)], .007, REED, sides=3, tail=False)
    craft.bind(m, (0, 0, .13), Z, r*.92, 2, REED, .013, sides=12)
    m.solid((0, 0, h/2), (r*2, r*2, h))
    return m


# ------------------------------------------------------------------------------------------------------------------- cloth
def _drape(m, G, stock, row, col, two=True):
    """A cloth over a grid of points, its pattern running with it."""
    G = np.asarray(G, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, G.shape[1]//2], axis=0), axis=1))]
    v = np.linspace(.04, .96 if stock is not DYES else .56, G.shape[1])          # a dyed row ends in its own cut hem: that is for what hangs by its head
    uv = np.stack(np.broadcast_arrays((s/stock.metres)[:, None], np.asarray(stock.v(row, v))[None]), -1)
    c = np.ones(G.shape)*np.asarray(col, float)
    m.grid(stock.mat, G, uv, c, True)
    if two:
        m.grid(stock.mat, G, uv, c*.55, True, flip=True)


def blanket(l=2.0, w=.9, row="rose", part=.62, over=.24, col=1., seed=0, thick=.045, stock=None):
    """A blanket over a bed along x whose top is z = 0, head at +x: it covers `part` of the length, hangs over the side at -y and is thrown back at the top."""
    m = Mesh()
    R = chance(("blanket", seed))
    p = R.uniform(0, 6)
    X = np.linspace(-l/2-.03, -l/2+l*part, 12)
    T = np.array([-over, -.12, -.03, 0, .10, .3, .5, .7, .9, .97, 1.0])
    G = []
    for i, x in enumerate(X):
        row_ = []
        for t in T:
            y = -w/2-.035+min(max(t, 0), 1)*(w+.05)
            z = thick+.022*math.sin(5*x+p+3*t)*(t > .05)+.014*math.sin(11*x+7*t+p)
            if t < 0:
                y -= .025+.03*abs(math.sin(6*x+p))*(-t/over)
                z = thick+t*(1+.12*math.sin(4*x+p))
            z += .05*math.exp(-((x-X[-1]+.05)/.07)**2)
            row_.append(V(x+.05*math.sin(3*t+p)*(i == 11), y, z))
        G.append(row_)
    _drape(m, np.array(G)[:, ::-1], stock or DYES, row, col)
    return m


def fold(w=.5, d=.36, h=.10, row="indigo", col=1., n=3, seed=0):
    """A blanket or cloths folded in a stack."""
    m = Mesh()
    R = chance(("fold", seed))
    e = h/n
    for k in range(n):
        A = np.linspace(-math.pi/2, math.pi/2, 5)
        a, z = R.uniform(-.06, .06), k*e
        prof = [(-d/2+.02, z+.004), *[(d/2-.03+e/2*math.cos(t), z+e/2+e/2*math.sin(t)) for t in A], (-d/2+.02, z+e-.002)]
        G = np.array([[V(x*math.cos(a)-y*math.sin(a), -(x*math.sin(a)+y*math.cos(a)), zz) for x in np.linspace(-w/2, w/2, 4)] for y, zz in prof])
        _drape(m, G[::-1], DYES, row, np.asarray(col)*R.uniform(.8, 1.05))
    return m


def cushion(w=.5, d=.4, h=.13, row="rose", col=1., stock=None):
    m = Mesh()
    S = np.linspace(-1, 1, 7)
    f = lambda u, v: (1-abs(u)**3)**.5*(1-abs(v)**3)**.5
    for k in (1, -.6):
        G = np.array([[V(u*w/2, v*d/2, h*.45+k*h*.5*f(u, v)) for u in S] for v in S])
        _drape(m, G if k > 0 else G[::-1], stock or DYES, row, np.asarray(col)*(1 if k > 0 else .6), two=False)
    return m


def curtain(w=.9, h=1.2, row="rose", drawn=.55, col=1., seed=0, rail=True):
    """A curtain on a cord along x at z = 0, gathered to -x: it covers `drawn` of the width."""
    m = Mesh()
    R = chance(("curtain", seed))
    n = 46
    X = np.linspace(0, 1, n)
    G = np.array([[V(-w/2+u*w*drawn*(1+.05*t), -.060*math.sin(u*n*.95+R.uniform(-.1, .1))*(.5+.5*t), -.03-(h-.03)*t*(1+.012*math.sin(8*u))) for u in X] for t in np.linspace(0, 1, 6)])
    _drape(m, G, DYES, row, np.asarray(col, float)*(.66+.34*np.sin(X*n*.95))[None, :, None]*np.ones(3))
    if rail:
        works.pole(m, (-w/2-.05, 0, 0), (w/2+.05, 0, 0), .014, WOOD, sides=5)
    return m


def hanging(w=.7, h=1.1, row="indigo", col=1., seed=0, stock=None, fringe=True):
    """A woven hanging on its stick against a wall, z = 0 the stick."""
    m = Mesh()
    n = 9
    G = np.array([[V((u-.5)*w, -.025-.012*math.sin(6*u+seed)-.02*t, -h*t) for u in np.linspace(0, 1, n)] for t in np.linspace(0, 1, 5)])
    if stock is None:          # its pattern runs across it, and its foot is the row's own cut hem
        uv = np.array([[((u-.5)*w/4+.5+seed*.13, float(DYES.v(row, .05+.94*t))) for u in np.linspace(0, 1, n)] for t in np.linspace(0, 1, 5)])
        c = np.ones(G.shape)*np.asarray(col, float)
        m.grid(DYES.mat, G, uv, c, True)
        m.grid(DYES.mat, G, uv, c*.55, True, flip=True)
    else:
        _drape(m, G, stock, row, col)
    works.pole(m, (-w/2-.06, -.02, .012), (w/2+.06, -.02, .012), .018, WOOD, sides=6)
    craft.rope(m, [V(-w/2, -.02, .02), V(0, -.01, .20), V(w/2, -.02, .02)], .007, REED, sides=3, tail=False)
    if fringe and stock is not None:
        for k in range(14):
            x = (k+.5)/14-.5
            craft.rope(m, [V(x*w, -.045, -h), V(x*w+.01, -.045, -h-.10)], .006, REED, sides=3, tail=False, col=.8)
    return m


def garment(w=.4, h=.5, row="sail", col=1., seed=0):
    """A shirt or a rag over a line at z = 0."""
    m = Mesh()
    R = chance(("rag", seed))
    p = R.uniform(0, 6)
    for s in (-1, 1):
        G = np.array([[V((u-.5)*w*(1+.1*t)+.02*math.sin(4*t+p), s*(.012+.03*t+.015*math.sin(9*u+p)), .008-h*t*(1 if s < 0 else .82)-.03*t*math.sin(5*u+p)) for u in np.linspace(0, 1, 7)] for t in (0, .3, .65, 1)])
        _drape(m, G if s < 0 else G[::-1], DYES, row, col)
    return m


def washing(w=1.6, n=4, seed=0):
    m = Mesh()
    R = chance(("wash", seed))
    craft.rope(m, [V((t-.5)*w, 0, -.25*t*(1-t)) for t in np.linspace(0, 1, 7)], .008, REED, sides=4, tail=False)
    for k in range(n):
        t = (k+.5)/n
        m.add(garment(R.uniform(.26, .42), R.uniform(.35, .6), R.choice(["sail", "rose", "indigo", "sail"]), R.uniform(.8, 1.1), seed+k), V((t-.5)*w, 0, -.25*t*(1-t)))
    return m


# ------------------------------------------------------------------------------------------------- for walls, shelves and floors
def shelf(w=1.2, seed=0, who=None, things=("jar", "bowl", "gourd", "stack"), z=0., d=.24):
    """A plank on two cord-and-peg brackets with pots of the house on it: fixed, for looks. Loose goods go on held shelves."""
    m = Mesh()
    R = chance(("shelf", seed))
    wd = who.wood if who else WOOD
    craft.member(m, (-w/2, -d/2, z), (w/2, -d/2, z), d, .035, wd, "board1", col=1.05, seed=seed)
    for s in (-1, 1):
        craft.member(m, (s*w*.40, -.01, z-.20), (s*w*.40, -d*.85, z-.02), .035, .045, wd, "beam0", col=.8)
        craft.member(m, (s*w*.40, -.02, z-.24), (s*w*.40, -.02, z+.02), .045, .035, wd, "beam0", up=(1, 0, 0), col=.8)
    x = -w/2+.10
    while things and x < w/2-.08:
        k = R.choice(things)
        r = R.uniform(.05, .085)
        m.add(pot(k, r, seed+int(x*99)), V(x+r, -d*.5+R.uniform(-.02, .02), z+.018))
        x += 2*r+R.uniform(.02, .12)
    return m


def pot(kind="jar", r=.08, seed=0, fill=None, col=1.):
    """A pot of the house: jar, bowl, gourd, stack (bowls in each other), cup, dish. fill: a colour that lies in it."""
    m = Mesh()
    R = chance(("pot", kind, seed))
    c = np.asarray(col)*R.uniform(.8, 1.1)
    row = R.choice(["ware0", "ware0", "ware1"])
    if kind == "jar":
        h = r*R.uniform(2., 3.)
        craft.turned(m, (0, 0, 0), Z, [(0, r*.55), (h*.35, r), (h*.62, r*.92), (h*.85, r*.48), (h*.94, r*.50), (h, r*.62), (h-.004, r*.40), (h*.8, r*.3)], GOODS, row, sides=10, col=c)
    elif kind == "gourd":
        craft.turned(m, (0, 0, 0), Z, [(0, r*.5), (r*.8, r), (r*1.7, r*.7), (r*2.3, r*.35), (r*3.0, r*.22), (r*3.05, .004)], GOODS, "sack", sides=9, col=c*np.array([1.1, .95, .6]))
    elif kind in ("bowl", "dish", "stack", "cup"):
        h = r*dict(bowl=.75, dish=.35, stack=.7, cup=1.7)[kind]
        for k in range(3 if kind == "stack" else 1):
            z = k*h*.38
            craft.turned(m, (0, 0, z), Z, [(0, r*.45), (h*.4, r*.82), (h, r), (h+.006, r*.95), (h*.5, r*.74), (h*.22, .003)], GOODS, row, sides=10, col=c*(1-.1*k))
        if fill is not None:
            craft.turned(m, (0, 0, h*.60), Z, [(0, r*.80), (.004, .002)], GOODS, "heap", sides=10, col=np.asarray(fill))
    return m


def spears(n=5, w=1.2, high=1.9, row="bone", seed=0, lean=.10):
    """Long spears standing in a rail along x, their backs to the wall. Made fast: the ones to take are held things."""
    m = Mesh()
    R = chance(("spears", seed))
    for i in range(n):
        x = ((i+.5)/n-.5)*w+R.uniform(-.03, .03)
        h = high*R.uniform(.86, 1.08)
        a, b = V(x, -.16, .12), V(x+R.uniform(-.05, .05), -.16+lean, h)
        works.pole(m, a, b, .016, DARK if row == "black" else WOOD, sides=5, seed=i)
        d = unit(b-a)
        beasts.bone(m, [b-d*.05, b+d*.10, b+d*.32], [.020, .032, .002], BEAST, row, 4, flat=.4, col=1.1)
        craft.bind(m, b-d*.02, d, .018, 4, REED, .008, sides=5)
        if R.random() < .5:
            _one(m, "feather", b-d*.10, R, .5)
    return m


def blade(m, p, q, w=.045, grip=.16, col=1.):
    """A sword from its pommel p to its point q."""
    p, q = V(*p), V(*q)
    d = unit(q-p)
    works.pole(m, p, p+d*grip, .014, DARK, sides=5)
    o = unit(np.cross(d, (0, 1., 0)))
    craft.member(m, p+d*grip-o*.09, p+d*grip+o*.09, .022, .026, IRON, "bar", arris=0)
    L = np.linalg.norm(q-p)
    a, b = p+d*grip, p+d*(L-.10)
    n = V(0, 1., 0)*.006
    for s in (-1, 1):
        P = [a-o*w/2, a+o*w/2, b+o*w*.42, q, b-o*w*.42]
        P = [x+n*s for x in P]
        m.poly(IRON.mat, P if s < 0 else P[::-1], [(0, .02), (0, .10), (1., .10), (1.2, .06), (1., .02)] if s < 0 else [(0, .02), (0, .10), (1., .10), (1.2, .06), (1., .02)][::-1], 1.25*np.asarray(col))


def helm(m, p, r=.13, col=1., crest=False):
    """A beaten soldier's helmet hung by its strap at p."""
    q = V(*p)-Z*.10
    craft.rope(m, [p, q], .006, REED, sides=3, tail=False)
    craft.turned(m, q, -Z, [(0, .01), (r*.35, r*.75), (r*.9, r), (r*1.5, r*1.02), (r*1.55, r*1.18), (r*1.6, r*.9), (r*.9, r*.8)], IRON, "plate", sides=10, col=col)
    for s in (-1, 1):
        craft.member(m, q-Z*r*1.5+V(s*r*.85, 0, 0), q-Z*r*2.3+V(s*r*.7, 0, 0), .012, r*.6, IRON, "strap", arris=0, col=col)
    if crest:
        beasts.bone(m, [q+V(-r, 0, -r*.4), q+V(0, 0, r*.35), q+V(r, 0, -r*.4)], [.02, .03, .02], DYES, "blood", 4)


def captured(w=1.6, seed=0):
    """What was taken from the beaten, hung in a row from a pole along x at z = 0: helmets, a split shield, swords, teeth."""
    m = Mesh()
    works.pole(m, (-w/2, 0, 0), (w/2, 0, 0), .035, DARK, sides=7)
    helm(m, V(-w*.40, -.02, 0), .125, .8, True)
    helm(m, V(w*.12, -.02, 0), .13, 1.)
    m.add(shield(.27, "scraped", False, seed, True, (.46, .22, .16), up=-.55), V(-w*.13, .0, 0))
    craft.rope(m, [V(-w*.13, -.05, 0), V(-w*.13, -.06, -.30)], .007, REED, sides=3, tail=False)
    blade(m, V(w*.28, -.03, -.12), V(w*.29, -.03, -1.0))
    blade(m, V(w*.38, -.03, -.18), V(w*.36, -.03, -.92), .055)
    for x, z in ((w*.28, -.12), (w*.38, -.18)):
        craft.rope(m, [V(x, -.02, 0), V(x, -.03, z)], .006, REED, sides=3, tail=False)
    m.add(line(w*.5, "teeth", 14, seed, False, .16), V(-w*.1, -.05, -.02))
    return m


def roots(w=1.4, n=9, long=.7, seed=0):
    """Root ends come through a roof at z = 0."""
    m = Mesh()
    R = chance(("roots", seed))
    for i in range(n):
        p = V(R.uniform(-w/2, w/2), R.uniform(-w/3, w/3), .12)
        L, a, b = long*R.uniform(.45, 1.15), R.uniform(0, 6.3), R.uniform(0, 6.3)
        P = [p+V(.10*t*math.cos(a)+.028*math.sin(7*t+b)*t, .10*t*math.sin(a)+.028*math.sin(9*t+a)*t, -L*t) for t in np.linspace(0, 1, 8)]
        r = R.uniform(.007, .015)
        c = np.array([.95, .70, .50])*R.uniform(.5, 1.)
        beasts.bone(m, P, [r*2.6, r*1.5, r*1.1, r*.9, r*.7, r*.5, r*.3, .002], WOOD, "beam0", 5, step=.12, col=c)
        if R.random() < .6:          # a rootlet off it
            q = P[3]
            d = V(math.cos(b), math.sin(b), 0)
            beasts.bone(m, [q, q+d*.05-Z*.06, q+d*.06-Z*L*.30], [r*.5, r*.4, .001], WOOD, "beam0", 4, step=.12, col=c)
    return m


def scorch(r=.7, n=7, seed=0, up=False):
    """The mark of lightning burnt into clay round a post's foot: black forks that run out over a floor at z = 0 (or on a ceiling: up)."""
    m = Mesh()
    R = chance(("scorch", seed))
    z = -.004 if up else .006

    def fork(p, a, L, w):
        while L > .06:
            q = p+V(math.cos(a), math.sin(a), 0)*min(L, R.uniform(.09, .16))
            o = V(-math.sin(a), math.cos(a), 0)*w
            P = [p-o+Z*z, q-o*.7+Z*z, q+o*.7+Z*z, p+o+Z*z]
            m.poly(DARK.mat, P[::-1] if up else P, [(0, .1), (.1, .1), (.1, .15), (0, .15)], .22)
            if R.random() < .35 and w > .006:
                fork(q, a+R.choice([-1, 1])*R.uniform(.5, 1.), L*.5, w*.6)
            p, a, L, w = q, a+R.uniform(-.5, .5), L-.12, w*.78
    for k in range(n):
        a = 2*math.pi*k/n+R.uniform(-.3, .3)
        fork(V(math.cos(a), math.sin(a), 0)*.22, a, r*R.uniform(.5, 1.1), .024)
    return m


def moulds(w=1.1, n=4, high=1.25, seed=0):
    """A rack with wooden hands and feet on it, dipped in sap and hung to dry; its back at y = 0."""
    m = Mesh()
    R = chance(("moulds", seed))
    for x in (-w/2, w/2):
        works.pole(m, (x, -.12, 0), (x, -.12, high+.1), .035, DARK, sides=6)
        works.pole(m, (x, -.32, .04), (x, .02, .04), .035, DARK, sides=6)
    for z in (high, high-.52):
        works.pole(m, (-w/2-.05, -.12, z), (w/2+.05, -.12, z), .022, DARK, sides=5)
    for i in range(n):
        x = ((i+.5)/n-.5)*w*.9
        glove(m, V(x+R.uniform(-.02, .02), -.12, high-.03), R.uniform(.25, .35), (AMBER if R.random() < .65 else TAR*1.8)*R.uniform(.55, 1.1), unit(V(1, R.uniform(-.5, .5), 0)))
        glove(m, V(x+.05*(-1)**i, -.12, high-.55), .29, (AMBER if i % 2 else TAR*1.6)*R.uniform(.6, 1.), V(-1 if i % 2 else 1, 0, 0))
    m.solid((0, -.12, high/2), (w, .12, high))
    return m


def slabs(w=.5, d=.36, n=5, seed=0, col=AMBER):
    """Sheets of raw rubber in a stack."""
    m = Mesh()
    R = chance(("slabs", seed))
    for k in range(n):
        a = R.uniform(-.2, .2)
        craft.member(m, V(-w/2*math.cos(a), -w/2*math.sin(a), .025+k*.05), V(w/2*math.cos(a), w/2*math.sin(a), .025+k*.05), d*R.uniform(.8, 1), .042, BEAST, "horn", arris=.012, col=np.asarray(col)*R.uniform(.45, .9))
    return m


def bale(w=.8, d=.5, h=.45, seed=0):
    """A bale in sacking, corded."""
    m = Mesh()
    R = chance(("bale", seed))
    S = np.linspace(-1, 1, 5)
    f = lambda u, v: 1-.10*(abs(u)**4+abs(v)**4)
    c = R.uniform(.8, 1.05)
    v_ = lambda t: float(GOODS.v("sack", np.clip(t, .03, .97)))
    for ax, s in ((0, -1), (0, 1), (1, -1), (1, 1), (2, 1)):
        G = np.zeros((5, 5, 3))
        for i, a in enumerate(S):
            for j, b in enumerate(S):
                k = 1.06*f(a, b)
                p = {0: (s*k, a, b), 1: (a, s*k, b), 2: (a, b, s*k)}[ax]
                G[i, j] = V(p[0]*w/2, p[1]*d/2, h/2+p[2]*h/2)
        uv = np.array([[(a*.2+.3+seed*.1, v_((b+1)/2)) for b in S] for a in S])
        n = np.cross(G[1, 0]-G[0, 0], G[0, 1]-G[0, 0])[ax]*s
        m.grid(GOODS.mat, G, uv, np.ones(G.shape)*c*(1 if ax == 2 else .85), True, flip=n < 0)
    for x in (-w*.24, w*.24):
        craft.rope(m, [V(x, -d*.54, .0), V(x, -d*.55, h*.5), V(x, -d*.50, h*1.02), V(x, 0, h*1.05), V(x, d*.50, h*1.02), V(x, d*.55, h*.5), V(x, d*.54, 0)], .012, REED, sides=4, tail=False)
    craft.rope(m, [V(-w*.54, -.0, 0), V(-w*.55, 0, h*.5), V(-w*.5, 0, h*1.03), V(0, 0, h*1.055), V(w*.5, 0, h*1.03), V(w*.55, 0, h*.5), V(w*.54, 0, 0)], .012, REED, sides=4, tail=False)
    m.solid((0, 0, h/2), (w, d, h))
    return m


def hoist(l=2.2, drop=1.0, seed=0):
    """A beam with a sheave, a chain and a hook: the beam along x at z = 0."""
    m = Mesh()
    craft.member(m, (-l/2, 0, 0), (l/2, 0, 0), .16, .20, WOOD, "beam0", arris=.015, col=.85)
    craft.hoop(m, (0, 0, 0), (1, 0, 0), .19, .23, .06, IRON, "strap")
    craft.turned(m, (-.03, 0, -.22), (1, 0, 0), [(0, .09), (.02, .07), (.04, .07), (.06, .09)], IRON, "plate", sides=12, col=.8)
    craft.chain(m, [V(0, .08, -.22), V(0, .08, -.22-drop)], IRON, "bar", .07, .012, col=.8)
    P = V(0, .08, -.24-drop)
    craft.rope(m, [P, P-Z*.10, P+V(.03, 0, -.17), P+V(.09, 0, -.18), P+V(.12, 0, -.12)], .016, IRON, "bar", sides=6, tail=False)
    return m


def niche(w=.62, h=1.05, up=1.05, seed=0, empty=False):
    """A white stone niche out of a drowned villa, built against a wall with its back at y = 0, its sill at z = up: an old vase on it."""
    m = Mesh()
    d = .20
    m.box("SrRose", (0, -.012, up), (w, .02, h), col=(.30, .24, .20))
    for s in (-1, 1):
        craft.member(m, (s*(w/2+.05), -d/2, up-.02), (s*(w/2+.05), -d/2, up+h*.62), .13, d, STONE, "all", up=(0, 1, 0), arris=.008, col=1.15)
        craft.member(m, (s*(w/2+.06), -d/2-.01, up+h*.62), (s*(w/2+.06), -d/2-.01, up+h*.62+.07), .19, d+.04, STONE, "all", up=(0, 1, 0), arris=.006, col=1.2)
    craft.member(m, (-w/2-.20, -d/2-.03, up-.05), (w/2+.20, -d/2-.03, up-.05), d+.10, .11, STONE, "all", arris=.012, col=1.2)
    A = np.linspace(0, math.pi, 8)
    z0 = up+h*.62+.07
    for i, (a, b) in enumerate(zip(A, A[1:])):
        p, q = (V((w/2+.05)*math.cos(t), -d/2, z0+(w/2+.05)*math.sin(t)) for t in (a+.02, b-.02))
        craft.member(m, p, q, d+(.03 if i == 3 else 0), .15, STONE, "all", up=(0, 0, 1) if i in (2, 3, 4) else (1, 0, 0), arris=.008, col=1.05+.12*(i % 2), seed=i)
    if not empty:
        m.add(pot("jar", .15, seed+4), (0, -.11, up+.01))
    return m


def tally(w=.7, h=.95, up=1.45, seed=0):
    """A black board with chalk strokes in fives."""
    m = Mesh()
    R = chance(("tally", seed))
    craft.member(m, (0, -.03, up-h/2), (0, -.03, up+h/2), w, .03, DARK, "board0", up=(0, -1, 0), arris=0, col=.45)
    for s in (-1, 1):
        craft.member(m, (s*w/2, -.035, up-h/2-.03), (s*w/2, -.035, up+h/2+.03), .05, .05, WOOD, "beam0", up=(0, -1, 0))
        craft.member(m, (-w/2-.03, -.035, up+s*h/2), (w/2+.03, -.035, up+s*h/2), .05, .05, WOOD, "beam0", up=(0, -1, 0))
    for r in range(5):
        for c in range(3):
            if R.random() < .8:
                x, z = -w*.36+c*w*.27, up+h*.36-r*h*.17
                for k in range(5):
                    a, b = (V(x+k*.025, -.052, z-.05), V(x+k*.027, -.052, z+.05)) if k < 4 else (V(x-.02, -.053, z-.035), V(x+.10, -.053, z+.03))
                    o = V(.004, 0, 0) if k < 4 else V(0, 0, .004)
                    m.poly(WHITE, [a-o, a+o, b+o, b-o] if k < 4 else [a-o, b-o, b+o, a+o], None, 1.5)
    return m


def chart(w=.95, h=.7, up=1.6, seed=0):
    """Soundings drawn on a scraped hide pinned to a wall: a coast, depths, a compass of shells."""
    m = Mesh()
    R = chance(("chart", seed))
    S = lambda u, t: V((u-.5)*w*(1-.06*math.sin(math.pi*t)), -.02-.012*math.sin(5*u+3*t), up+(t-.5)*h*(1-.08*math.sin(math.pi*u)))
    beasts.hide(m, S, BEAST, "scraped", out=(0, -1, 0), col=1.35, seed=seed, back=.5, wide=.5)

    def ink(P, t=.004):
        for a, b in zip(P, P[1:]):
            o = unit(np.cross(b-a, (0, 1., 0)))*t
            q = [x+V(0, -.034, 0) for x in (a-o, b-o, b+o, a+o)]
            if np.cross(q[1]-q[0], q[2]-q[0])[1] > 0:
                q = q[::-1]
            m.poly(DARK.mat, q, None, .35)
    for k in range(4):
        y = -.30+k*.19
        ink([S(.08+.84*i/14, .5+y+.06*math.sin(i*.9+k*2)+R.uniform(-.02, .02)) for i in range(15)], .007 if k == 1 else .004)
    for k in range(16):
        c = S(R.uniform(.1, .9), R.uniform(.12, .88))
        ink([c, c+V(.018, 0, .008), c+V(.03, 0, -.01)], .0025)
    for s in (0, 1):
        for t in (0.04, .96):
            craft.turned(m, S(.03+.94*s, t)+V(0, .0, 0), (0, -1, 0), [(0, .012), (.02, .016), (.024, .003)], COPPER, "bar", sides=6)
    return m


def frieze(m, a, b, z, h=.26, out=.012, cols=((.42, .58, .40), (1.05, .82, .46)), mat=PLASTER, n=None):
    """A painted band of stepped frets along a wall from a to b, the room on its left as inside() faces: two lines and between them the step and its answer."""
    a, b = V(*a[:2], z), V(*b[:2], z)
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    o = np.cross(Z, u)*out
    uv = lambda p: (float((p-a) @ u)/4+.1, float(p[2])/4)

    def rect(s0, s1, h0, h1, c):
        P = [a+u*s0+Z*h0+o, a+u*s0+Z*h1+o, a+u*s1+Z*h1+o, a+u*s1+Z*h0+o]
        P = P if np.cross(P[1]-P[0], P[2]-P[0]) @ o > 0 else P[::-1]
        m.poly(mat, P, [uv(p) for p in P], np.asarray(c))
    rect(0, L, 0, h*.10, cols[0])
    rect(0, L, h*.90, h, cols[0])
    k = n or max(1, round(L/(h*1.3)))
    w = L/k
    for i in range(k):
        s = i*w
        for j, (x0, x1, y0, y1) in enumerate(((.04, .84, .20, .32), (.04, .16, .20, .80), (.04, .66, .68, .80), (.54, .66, .44, .80), (.30, .66, .44, .56))):
            rect(s+w*x0, s+w*x1, h*y0, h*y1, cols[0])
        rect(s+w*.78, s+w*.92, h*.44, h*.80, cols[1])


def mosaic(w=1.4, l=2.2, seed=0):
    """A slab of Imperial floor brought up and let into the boards: a border, a lozenge, some stones gone."""
    m = Mesh()
    R = chance(("mosaic", seed))
    nx, ny = round(w/.135), round(l/.135)
    m.poly(WHITE, [(-w/2, -l/2, .008), (w/2, -l/2, .008), (w/2, l/2, .008), (-w/2, l/2, .008)], None, .35)
    for a, b in (((-w/2, -l/2), (w/2, -l/2)), ((w/2, -l/2), (w/2, l/2)), ((w/2, l/2), (-w/2, l/2)), ((-w/2, l/2), (-w/2, -l/2))):          # its own bed of stone shows at the edge, broken where it was sawn out
        for k in range(5):
            p, q = (V(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, .008) for t in ((k+.03)/5, (k+.94+.05*R.random())/5))
            craft.member(m, p, q, .10*R.uniform(.7, 1.2), .045, STONE, "all", arris=.012, col=R.uniform(.45, .62))
    pal = dict(a=(.42, .70, .64), b=(1., .92, .74), c=(.86, .36, .24), d=(.26, .28, .30))
    FLAT = ((2.72, 1.55), (3.74, 2.41), (1.67, .89), (.69, 1.39), (1.12, 1.36), (.18, 1.55), (3.27, .69), (1.36, 2.72))          # spots of the white stone with no joint in them, metres
    for i in range(nx):
        for j in range(ny):
            if R.random() < .06:
                continue
            u, v = (i+.5)/nx*2-1, (j+.5)/ny*2-1
            e = min(i, nx-1-i, j, ny-1-j)
            q = abs(u)+abs(((v*2.) % 2)-1)
            k = "d" if e == 0 else "b" if e == 1 else "c" if .38 < q < .72 else "a" if q <= .38 else "b" if (i+j) % 3 else "a"
            x, y, s = -w/2+(i+.5)*w/nx, -l/2+(j+.5)*l/ny, .058
            P = [(x+dx*s*R.uniform(.88, 1.06), y+dy*s*R.uniform(.88, 1.06), .014) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            c = V(*R.choice(FLAT), 0)/4
            m.poly(WHITE, P, [(c[0]+dx*.012, c[1]+dy*.012) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], np.clip(np.array(pal[k])*R.uniform(.72, 1.1), 0, 1))
    return m


def statue(h=1.75, seed=0, coat_=False):
    """A robed figure in white stone from the drowned streets, weed at its foot; used for coats and hats."""
    m = Mesh()
    g = chance(("statue", seed))
    p = g.uniform(0, 6)
    H = np.array([0, .04, .06, .30, .50, .60, .72, .80, .84, .87])*h
    X = np.array([.27, .27, .20, .17, .175, .135, .18, .195, .10, .045])*h/1.6
    Y = np.array([.23, .23, .16, .135, .14, .11, .125, .11, .065, .045])*h/1.6
    A = np.linspace(0, 2*math.pi, 29)
    G = np.array([[V(x*math.cos(a)*(1+f*.10*math.sin(9*a+z*2+p)), y*math.sin(a)*(1+f*.10*math.sin(9*a+z*2+p)), z) for a in A] for z, x, y, f in zip(H, X, Y, (0, 0, 1, 1, .9, .8, .5, .2, 0, 0))])
    uv = np.stack([np.broadcast_to(A[None]/12, G.shape[:2]), G[..., 2]/12+.02], -1)
    c = np.clip(np.interp(G[..., 2], [0, .25*h, .5*h], [.55, .85, 1.05]), 0, 1.1)[..., None]*np.stack([np.interp(G[..., 2], [0, .35*h], [.72, 1]), np.ones(G.shape[:2]), np.interp(G[..., 2], [0, .35*h], [.70, 1])], -1)
    c = c*(1-.35*np.maximum(0, -np.sin(9*A+p))[None, :, None])
    m.grid(WHITE, G, uv, c, True)
    k_ = h/1.6
    m.add(head(), (0, 0, .86*h-.20*k_), .3*math.sin(p), k_*.92, tint=.95)
    for s, cut in ((-1, .30), (1, .52)):          # one arm broken at the shoulder, one at the wrist, held across
        P = [V(s*.19*h/1.6, 0, .79*h), V(s*.24*h/1.6, -.03, .66*h), V(s*.12*h/1.6, -.17*h/1.6, .60*h)][:2 if cut < .4 else 3]
        beasts.bone(m, P, [.055*h/1.6, .048*h/1.6, .035*h/1.6][:len(P)], STONE, "all", 8)
    for k in range(5):          # the fold over the shoulder
        t = k/4
        beasts.bone(m, [V(-.17*h/1.6+.05*t, -.06-.02*t, .80*h-.02*t), V(0, -.15*h/1.6, (.68-.03*t)*h), V(.16*h/1.6, -.09, (.55-.035*t)*h)], [.016, .020, .012], STONE, "all", 5, col=.95)
    m.solid((0, 0, h*.43), (.40, .34, h*.86))
    return m


def locker(l=1.6, d=.5, h=.45, seed=0, row="rose", back=True, who=None):
    """A ship's locker to sit on, with two doors and flat cushions; back to +y."""
    m = Mesh()
    wd = who.wood if who else DARK
    cover.boards(m, (-l/2, -d/2), (1, 0), (0, 1), l, d, h, wd, wide=.25, thick=.05, seed=seed, col=1.2)
    n = max(2, round(l/.7))
    for i in range(n):
        x = -l/2+(i+.5)*l/n
        craft.member(m, (x, -d/2+.03, .05), (x, -d/2+.03, h-.05), l/n-.05, .035, wd, works.BOARDS[i % len(works.BOARDS)], up=(0, -1, 0), arris=.006, col=1.1, seed=i)
        craft.member(m, (x-l/n*.32, -d/2+.0, h*.52), (x+l/n*.32, -d/2+.0, h*.52), .02, .06, wd, "beam1", col=.8)
        craft.rope(m, [V(x-.04, -d/2-.015, h*.70), V(x, -d/2-.05, h*.62), V(x+.04, -d/2-.015, h*.70)], .009, REED, sides=4, tail=False)
        m.add(cushion(l/n-.10, d-.08, .10, row, .85+.1*(i % 2)), V(x, 0, h))
    m.solid((0, 0, h/2), (l, d, h))
    return m


def stove(w=1.0, d=.62, h=.72, pipe=2.4, bend=(0., .0), seed=0, brick="SrBrick"):
    """A brick stove with an iron plate and a fire door at -y, its pipe going up to z = pipe and off by `bend`. `fires`: the coals behind the door."""
    m = Mesh()
    m.box(brick, (0, 0, 0), (w, d, h), col=.82)
    m.box(WHITE, (0, 0, h), (w+.08, d+.08, .05), col=.62)
    m.box("SrMetal", (0, -.02, h+.05), (w*.7, d*.8, .02), col=.7)
    m.box("SrDark", (0, -d/2-.004, .16), (.34, .02, .26), col=.12)
    for k in range(9):          # the fire behind its door
        x, z = -.13+.13*(k % 3), .10+.055*(k//3)
        craft.turned(m, (x, -d/2-.012, z), (0, -1, 0), [(0, .055), (.012, .04), (.02, .01)], craft.Stock("SrGlass", dict(all=(.20, .235)), 1., "glass"), "all", sides=6, col=np.array([1., .30, .06])*(1-.25*(k//3)))
    for k in range(4):
        craft.member(m, (-.15+.10*k, -d/2-.045, .12), (-.15+.10*k, -d/2-.045, .42), .016, .016, IRON, "bar", arris=0, col=.45)
    for k in range(7):          # its wood, at its side
        works.pole(m, (w/2+.12+.11*(k % 4), -d/2+.05, .055+.10*(k//4)), (w/2+.12+.11*(k % 4), d/2-.08, .055+.10*(k//4)), .052, WOOD, seed=k, sides=6)
    for s in (-1, 1):
        craft.member(m, (s*.20, -d/2-.02, .12), (s*.20, -d/2-.02, .46), .05, .04, IRON, "strap", arris=0)
    craft.member(m, (-.22, -d/2-.02, .45), (.22, -d/2-.02, .45), .05, .04, IRON, "strap", arris=0)
    P = [V(w*.30, d*.10, h+.04), V(w*.30, d*.10, h+.9), V(w*.30+bend[0], d*.10+bend[1], pipe-.3), V(w*.30+bend[0], d*.10+bend[1], pipe)]
    for a, b in zip(P, P[1:]):
        craft.turned(m, a, b-a, [(0, .085), (.02, .092), (.05, .085), (np.linalg.norm(b-a), .085)], BEAST, "black", sides=12, col=np.array([.34, .25, .21]), cap=False)
        L_ = np.linalg.norm(b-a)
        for s in np.arange(.35, L_-.2, .42):          # riveted collars
            craft.turned(m, a+(b-a)/L_*s, b-a, [(0, .086), (.004, .095), (.045, .095), (.05, .086)], IRON, 'plate', sides=10, col=.30, cap=False)
    for q in P[1:-1]:          # an elbow at each bend
        craft.turned(m, q-Z*.09, Z, [(0, .03), (.03, .082), (.09, .10), (.15, .082), (.18, .03)], BEAST, "black", sides=12, col=np.array([.28, .20, .17]))
    m.solid((0, 0, h/2), (w, d, h))
    m.fires = [dict(kind="coals", at=[0, -d/2-.03, .14], width=.20, light=True, fixture="the stove's fire door", light_at=[0, -d/2-.30, .45])]
    return m


def kettle(r=.13):
    m = Mesh()
    craft.turned(m, (0, 0, 0), Z, [(0, r*.8), (r*.5, r), (r*1.1, r*.85), (r*1.35, r*.4), (r*1.5, r*.12), (r*1.62, .003)], IRON, "plate", sides=11, col=.55)
    craft.rope(m, [V(r*.8, 0, r*1.0), V(r*.7, 0, r*2.0), V(-r*.7, 0, r*2.0), V(-r*.8, 0, r*1.0)], .009, IRON, "bar", sides=4, tail=False, col=.6)
    craft.rope(m, [V(r*.9, 0, r*.6), V(r*1.5, 0, r*1.0), V(r*1.7, 0, r*1.35)], .018, IRON, "bar", sides=5, tail=False, col=.6)
    return m


def cauldron(r=.24, drop=.45):
    """A cooking pot of clay on a chain from z = 0, over a hearth's bar."""
    m = Mesh()
    craft.chain(m, [V(0, 0, 0), V(0, 0, -drop*.45)], IRON, "bar", .05, .009, col=.7)
    z = -drop-r*1.2
    craft.rope(m, [V(-r*.95, 0, z+r*1.1), V(-r*.4, 0, -drop*.5), V(r*.4, 0, -drop*.5), V(r*.95, 0, z+r*1.1)], .009, IRON, "bar", sides=4, tail=False)
    craft.turned(m, (0, 0, z), Z, [(0, r*.4), (r*.4, r*.92), (r*.8, r), (r*1.15, r*.86), (r*1.25, r*.95), (r*1.2, r*.78), (r*.9, r*.8)], IRON, "plate", sides=12, col=.5)
    craft.turned(m, (0, 0, z+r*.95), Z, [(0, r*.80), (.004, .003)], GOODS, "heap", sides=12, col=(.95, .62, .34))
    return m


def glassball(m, p, r=.11, col=(.40, .95, .70)):
    """A net-maker's float of green glass in its cords."""
    craft.turned(m, V(*p)-Z*r*2, Z, [(0, .004), (r*.4, r*.75), (r, r), (r*1.6, r*.75), (r*2, .004)], GLOW, "all", sides=9, col=np.asarray(col)*.8)
    for k in range(4):
        a = k*math.pi/4
        craft.rope(m, [V(*p)+V(r*1.03*math.sin(t)*math.cos(a), r*1.03*math.sin(t)*math.sin(a), -r+r*1.03*math.cos(t)) for t in np.linspace(0, 2*math.pi, 11)], .005, REED, sides=3, tail=False)


def netdrape(w=2.4, d=1.6, sag=.5, seed=0, balls=3):
    """A net hung under a roof by its corners at z = 0, its belly down, with floats of green glass."""
    import water
    m = Mesh()
    m.add(water.net([(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0)], sag=sag, cell=.24, r=.006, seed=seed))
    R = chance(("drape", seed))
    for k in range(balls):
        p = V(R.uniform(-.4, .4)*w, R.uniform(-.4, .4)*d, -.02)
        q = p-Z*R.uniform(.15, .45)
        craft.rope(m, [p, q], .006, REED, sides=3, tail=False)
        glassball(m, q, R.uniform(.08, .13), R.choice([(.40, .95, .70), (.45, .80, .95), (.8, .95, .5)]))
    return m


def oars(n=2, l=2.4, seed=0):
    """Oars and a gaff leaned on a wall, their feet at y = -.35."""
    m = Mesh()
    for i in range(n):
        a, b = V((i-.5)*.22, -.38, .03), V((i-.5)*.16+.04, -.05, l)
        works.pole(m, a, b, .022, WOOD, sides=6, seed=i)
        d = unit(b-a)
        craft.member(m, b-d*.55, b, .15, .022, WOOD, "board1", up=(0, -1, .2), arris=0, col=1.1)
    return m


def bust():
    """The head and shoulders of somebody of the drowned town, in white stone, z = 0 its foot."""
    m = Mesh()
    st = craft.Stock(WHITE, dict(all=(.02, .11)), 4., "stone")
    c = np.array([.86, .88, .80])
    craft.turned(m, (0, 0, 0), Z, [(0, .11), (.03, .115), (.05, .07), (.09, .06)], st, "all", sides=12, col=c)
    beasts.bone(m, [V(-.15, 0, .13), V(-.07, -.01, .185), V(.07, -.01, .185), V(.15, 0, .13)], [.05, .085, .085, .05], st, "all", 10, col=c)
    m.add(head())
    return m


def head():
    """A head of white stone on its neck, z = 0 the foot of the bust it belongs to."""
    m = Mesh()
    st = craft.Stock(WHITE, dict(all=(.02, .11)), 4., "stone")
    c = np.array([.86, .88, .80])
    beasts.bone(m, [V(0, 0, .16), V(0, -.005, .30)], [.055, .046], st, "all", 10, col=c*.95)
    X, Y = np.linspace(0, 2*math.pi, 49), np.linspace(0, 1, 31)
    G, C = np.zeros((31, 49, 3)), np.ones((31, 49, 3))
    for j, v in enumerate(Y):
        r = .086*math.sin(math.pi*min(1, .10+.86*v))**.55*(1 if v > .35 else .80+.57*v)
        for i, a in enumerate(X):
            f = max(0., -math.sin(a))**6
            u = math.cos(a)*1.2
            nose = .044*math.exp(-(u/.16)**2-((v-.42)/.10)**2)*(math.sin(a) < 0)
            eye = -.030*math.exp(-((abs(u)-.38)/.17)**2-((v-.55)/.05)**2)*(math.sin(a) < 0)
            brow = .020*math.exp(-((v-.63)/.04)**2)*f
            mouth = -.018*math.exp(-(u/.30)**2-((v-.25)/.025)**2)*(math.sin(a) < 0)
            curl = .020*abs(math.sin(7*a)*math.sin(19*v))*(v > .70 or math.sin(a) > .1)
            q = r+nose+eye+brow+mouth+curl
            G[j, i] = V(q*math.cos(a)*.92, q*math.sin(a)*1.08, .30+.24*v)
            C[j, i] = c*np.clip(1+22*min(0, eye+mouth)+3*brow-(.35*(1-abs(math.sin(7*a)*math.sin(19*v))) if v > .70 or math.sin(a) > .1 else 0), .18, 1.1)
    beasts.skin(m, G, st, "all", out=lambda p: p-V(0, 0, .42), tone=C)
    return m


def netbag(r=.17, h=.5, full=.6, seed=0):
    """A bag of net on its cord, z = 0 the knot it hangs by, floats and a sounding stone in it."""
    m = Mesh()
    R = chance(("netbag", seed))
    prof = lambda t: r*(.12+.88*math.sin(math.pi*min(1, t*.92+.06))**.7)*(.75+.45*t)
    n, k = 11, 7
    for s in (-1, 1):
        for i in range(n):
            craft.rope(m, [V(prof(t)*math.cos(i*2*math.pi/n+s*t*1.5), prof(t)*math.sin(i*2*math.pi/n+s*t*1.5), -.10-h*t) for t in np.linspace(0, 1, k)], .006, REED, sides=3, tail=False, col=.8)
    craft.rope(m, [V(0, 0, 0), V(0, 0, -.12)], .010, REED, sides=4, tail=False)
    craft.bind(m, (0, 0, -.10), Z, .03, 4, REED, .010, sides=6)
    for i in range(int(12*full)):
        a, q = R.uniform(0, 6.3), r*.62*R.random()**.5
        craft.turned(m, V(q*math.cos(a), q*math.sin(a), -.08-h+.09*(i//4)+R.uniform(0, .03)), Z, [(0, .02), (.03, .05), (.07, .05), (.10, .02)], WOOD, "beam0", sides=7, col=np.array([1., .84, .62])*R.uniform(.7, 1.1))
    return m


def gaffs(n=3, w=.7, l=2.0, seed=0):
    """Hooked poles and eel rakes leaned in a rack on a wall: tools of the boats, tied in by their necks."""
    m = Mesh()
    R = chance(("gaffs", seed))
    for i in range(n):
        x, L = ((i+.5)/n-.5)*w, l*R.uniform(.84, 1.)
        a, b = V(x+.03, -.22, .10), V(x, -.13, L)
        works.pole(m, a, b, .024, WOOD, sides=7, seed=i, taper=.9)
        d = unit(b-a)
        craft.bind(m, b-d*.05, d, .019, 5, REED, .008, sides=6)
        if i % 2 == 0:
            craft.rope(m, [b-d*.08, b+d*.10, b+d*.20+V(.04, -.02, 0), b+d*.18+V(.12, -.03, 0), b+d*.06+V(.14, -.03, 0), b+d*.10+V(.10, -.03, 0)], .017, IRON, "bar", sides=5, tail=False, col=.7)
        else:
            craft.member(m, b+d*.02-V(.09, 0, 0), b+d*.02+V(.09, 0, 0), .03, .03, WOOD, "beam1", arris=0)
            for k in range(5):
                q = b+d*.03+V(-.08+.04*k, 0, 0)
                craft.rope(m, [q, q+d*.12, q+d*.21+V(0, -.04, 0)], .011, IRON, "bar", sides=4, tail=False, col=.8)
        craft.rope(m, [V(x-.03, -.02, L*.80), V(x, -.17, L*.80), V(x+.03, -.02, L*.80)], .007, REED, sides=3, tail=False)
    return m


def tools(w=.9, seed=0, kinds=("mallet", "tongs", "saw", "adze", "awl")):
    """A lath on a wall with a craft's own tools hung on its pegs."""
    m = Mesh()
    craft.member(m, (-w/2, -.02, 0), (w/2, -.02, 0), .035, .09, WOOD, "board1", up=(0, 0, 1), col=.8)
    for i, k in enumerate(kinds):
        x = ((i+.5)/len(kinds)-.5)*w
        works.pole(m, (x, -.02, .0), (x, -.10, .02), .009, WOOD, sides=5)
        p = V(x, -.075, -.02)
        if k == "mallet":
            works.pole(m, p, p-Z*.30, .013, WOOD, sides=6)
            craft.member(m, p-Z*.30-V(.07, 0, 0), p-Z*.30+V(.07, 0, 0), .075, .075, WOOD, "beam0", arris=.01, col=.9)
        elif k == "tongs":
            for s in (-1, 1):
                craft.rope(m, [p+V(s*.030, 0, 0), p+V(s*.022, 0, -.20), p+V(-s*.012, 0, -.28), p+V(-s*.035, 0, -.34), p+V(-s*.008, 0, -.41)], .008, IRON, "bar", sides=5, tail=False, col=.6)
        elif k == "saw":
            works.pole(m, p, p-Z*.10, .016, WOOD, sides=6)
            craft.member(m, p-Z*.10, p-Z*.44, .06, .006, IRON, "strap", up=(1, 0, 0), arris=0, col=.8)
        elif k == "adze":
            works.pole(m, p-Z*.02, p-Z*.42, .014, WOOD, sides=6)
            craft.member(m, p-Z*.05-V(.02, 0, 0), p-Z*.09+V(.12, 0, 0), .055, .018, IRON, "strap", arris=0, col=.75)
        else:
            craft.turned(m, p-Z*.02, -Z, [(0, .016), (.09, .020), (.11, .008), (.24, .001)], BEAST, "bone", sides=6)
    return m


def coil(r=.26, n=5, t=.022, seed=0, col=1.):
    """Rope laid down in a coil."""
    m = Mesh()
    A = np.linspace(0, 2*math.pi*n, 13*n)
    craft.rope(m, [V((r-.012*(i % 7)/7)*math.cos(a), (r-.01)*math.sin(a), t+t*1.7*a/(2*math.pi)*.8) for i, a in enumerate(A)], t, REED, sides=5, tail=False, col=col)
    return m


def hung_coil(r=.18, n=4, t=.012, col=1., seed=0):
    """A line coiled and hung on a peg at z = 0, on a wall."""
    m = Mesh()
    A = np.linspace(0, 2*math.pi*n, 12*n)
    craft.rope(m, [V(r*.8*math.sin(a)*(1+.05*math.sin(a/3)), -.04-.012*(a/(2*math.pi)), -r*1.05+r*1.15*math.cos(a)) for a in A], t, REED, sides=4, tail=False, col=col)
    craft.turned(m, (0, 0, 0), (0, -1, .2), [(0, .014), (.13, .012)], WOOD, "beam0", sides=5)
    return m


def frame_net(w=1.3, h=1.35, seed=0):
    """A net being mended on a frame that leans on the wall behind it (y = 0), its lower half still open."""
    import water
    m = Mesh()
    P = lambda x, z: V(x, -.34+.26*z/h, z)
    for x in (-w/2, w/2):
        works.pole(m, P(x, 0), P(x, h+.1), .028, WOOD, sides=6)
    for z in (.10, h):
        works.pole(m, P(-w/2-.06, z), P(w/2+.06, z), .024, WOOD, sides=6)
    m.add(water.net([P(-w/2, h), P(w/2, h), P(w/2*.8, .28), P(-w/2, .16)], sag=.05, cell=.13, r=.005, seed=seed, floats=False))
    return m


def handprints(m, P, n=5, seed=0, col=(.34, .13, .09)):
    """Hands pressed in blood on a surface P(u, v) -> (point, outward), u and v in 0..1."""
    R = chance(("hands", seed))
    for _ in range(n):
        c, o = P(R.random(), R.random())
        t = unit(np.cross(o, Z))
        b = np.cross(t, o)*-1
        b = b if b[2] > 0 else -b
        a = R.uniform(-.5, .5)
        t, b = t*math.cos(a)+b*math.sin(a), b*math.cos(a)-t*math.sin(a)
        for x, y, w, h in ((0, 0, .045, .05), (-.036, .07, .010, .045), (-.012, .085, .010, .05), (.012, .082, .010, .05), (.036, .062, .010, .04), (.06, .01, .012, .035)):
            q = [c+o*.028+t*(x+sx*w)+b*(y+sy*h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            if np.cross(q[1]-q[0], q[2]-q[0]) @ o < 0:
                q = q[::-1]
            m.poly(CLAY, q, None, np.asarray(col)*R.uniform(.55, 1.))


def game(seed=0):
    """A game of bone men left on its mat."""
    m = Mesh()
    R = chance(("game", seed))
    cover.mat_over(m, [(-.42, -.32, .012), (.42, -.32, .012), (.42, .32, .012), (-.42, .32, .012)], REED, fringe=.05, col=.75, seed=seed, out=(0, 0, 1))
    for k in range(17):
        x, y = -.32+.16*(k % 5)+R.uniform(-.02, .02), -.24+.15*(k//5)+R.uniform(-.02, .02)
        beasts.bone(m, [V(x, y, .02), V(x, y, .07+.03*(k % 3 == 0))], [.018, .012], BEAST, "bone" if k % 2 else "black", 5, knob=(1.2, 1.4))
    return m


def sparks(r=.24, high=1.9, n=4, seed=0):
    """Blue fire that creeps up a post of lightning bone: thin glowing forks about it."""
    m = Mesh()
    R = chance(("sparks", seed))
    for k in range(n):
        a, z = R.uniform(0, 6.28), R.uniform(.1, high*.7)
        P = []
        for i in range(7):
            P.append(V((r+R.uniform(0, .035))*math.cos(a), (r+R.uniform(0, .035))*math.sin(a), z))
            a += R.uniform(-.5, .6)
            z += R.uniform(.04, .13)
        craft.rope(m, P, .0045, GLOW, "all", sides=3, tail=False, col=np.array([.55, .85, 1.5]))
    return m

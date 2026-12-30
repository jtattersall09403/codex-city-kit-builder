"""What hangs, leans, covers and is painted on: the layer over the furniture that says whose room it is. All of it is fixed; loose things a player takes are held ones, by id.

    hang.line(1.6, 'fish', 9, seed=3)           # a pole or a cord along x at z = 0, hung with things: fish, herb, teeth, skull, feather, onion, float, shell, joint, glove, gourd
    hang.blanket(2.0, .9, 'rose')               # over a bed whose top is z = 0
    hang.coat('scraped', AMBER)                 # on a peg; the wall is y = 0, z over the floor
Ceiling things hang down from z = 0. Wall things have their back at y = 0 and look to -y. Floor things stand on z = 0. Sizes in metres."""
import fit
import sculpt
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
    """A bale in sacking, sewn at its ends and corded so that it bulges between the cords."""
    m = Mesh()
    R = chance(("bale", seed))
    n = 7
    S = np.linspace(-1, 1, n)
    q = [R.uniform(0, 6) for _ in range(3)]
    c = np.array([1., .96, .88])*R.uniform(.8, 1.)
    v_ = lambda t: float(GOODS.v("sack", np.clip(t, .03, .97)))

    def skin(p):
        p = V(*p)
        k = 1.05-.045*(abs(p[0])**4*abs(p[1])**4+abs(p[2])**4*abs(p[0])**4+abs(p[1])**4*abs(p[2])**4)
        tight = math.exp(-((abs(p[0])-.48)/.11)**2)*.075
        k += .022*math.sin(4.1*p[0]+q[0]+2*p[2])*math.sin(3.3*p[1]+q[1])-tight
        return V(p[0]*w/2*(1.03), p[1]*d/2*k, h/2+p[2]*h/2*k)
    for ax, s in ((0, -1), (0, 1), (1, -1), (1, 1), (2, 1)):
        G = np.array([[skin({0: (s, a, b), 1: (a, s, b), 2: (a, b, s)}[ax]) for b in S] for a in S])
        uv = np.array([[(a*.2+.3+seed*.1, v_((b+1)/2)) for b in S] for a in S])
        n_ = np.cross(G[1, 0]-G[0, 0], G[0, 1]-G[0, 0])[ax]*s
        T = np.array([[1-.38*math.exp(-((abs(a)-.48)/.10)**2) if ax else 1-.25*(abs(b) > .9 or abs(a) > .9) for b in S] for a in S])[..., None]
        m.grid(GOODS.mat, G, uv, T*c*(1 if ax == 2 else .86), True, flip=n_ > 0)
    for x in (-w*.25, w*.25):
        craft.rope(m, [V(x, -d*.535, .0), V(x, -d*.53, h*.5), V(x, -d*.515, h*.95), V(x, -d*.44, h*1.03), V(x, 0, h*1.035), V(x, d*.44, h*1.03), V(x, d*.515, h*.95), V(x, d*.53, h*.5), V(x, d*.535, 0)], .013, REED, sides=5, tail=False)
    craft.rope(m, [V(-w*.54, -.0, 0), V(-w*.535, 0, h*.5), V(-w*.51, 0, h*1.0), V(-w*.25, 0, h*1.02), V(0, 0, h*1.05), V(w*.25, 0, h*1.02), V(w*.51, 0, h*1.0), V(w*.535, 0, h*.5), V(w*.54, 0, 0)], .013, REED, sides=5, tail=False)
    for s in (-1, 1):          # the ears it is lifted by
        for t in (-1, 1):
            craft.turned(m, V(s*w*.49, t*d*.42, h*.93), V(s*.8, t*.5, .55), [(0, .035), (.03, .018), (.045, .024), (.085, .045), (.088, .01)], GOODS, "sack", sides=6, col=c*.8)
    m.solid((0, 0, h/2), (w, d, h))
    return m


def hoist(l=2.2, drop=1.0, seed=0):
    """A strapped beam with a sheave, a chain and a hook: the beam along x at z = 0."""
    return fit.hoist(l, drop, seed)


def niche(w=.62, h=1.05, up=1.05, seed=0, empty=False):
    """A stone niche out of a drowned villa, a hollow of brick in cut stone, built against a wall with its back at y = 0, its sill at z = up: an old vase on it."""
    m = fit.niche(w, h, up, seed=seed)
    if not empty:
        m.add(pot("jar", .15, seed+4), (0, -.13, up+.01))
    return m


def tally(w=.7, h=.95, up=1.45, seed=0):
    """A tarred board of three planks in a frame, counted on in chalk by many hands: fives, old counts rubbed out, a heading, patches of lime."""
    m = Mesh()
    R = chance(("tally", seed))
    for k in range(3):
        x = (k-1)*w/3
        craft.member(m, (x, -.03+.004*(k % 2), up-h/2), (x, -.03+.004*(k % 2), up+h/2), w/3-.006, .03, DARK, works.BOARDS[k], up=(0, -1, 0), arris=.004, col=R.uniform(.38, .5), seed=seed+k)
    for s in (-1, 1):
        craft.member(m, (s*w/2, -.035, up-h/2-.03), (s*w/2, -.035, up+h/2+.03), .055, .06, WOOD, "beam0", up=(0, -1, 0), arris=.008, seed=seed+s)
        craft.member(m, (-w/2-.05, -.040, up+s*h/2), (w/2+.05, -.040, up+s*h/2), .055, .06, WOOD, "beam0", up=(0, -1, 0), arris=.008, seed=seed+s+3)
        for t in (-1, 1):
            craft.pin(m, (s*w/2, -.02, up+t*h/2), (s*w/2, -.076, up+t*h/2), .010, fit.IRON, "worn", heads=(False, True))

    def chalk(a, b, t=.004, k=1.):
        a, b = V(a[0], -.052, a[1]), V(b[0], -.052, b[1])
        o = unit(np.cross(b-a, (0, 1., 0)))*t
        q = [a-o, a+o*R.uniform(.5, 1), b+o, b-o*R.uniform(.5, 1)]
        q = q if np.cross(q[1]-q[0], q[2]-q[0])[1] < 0 else q[::-1]
        m.quad(WHITE, *q, [(R.random(), .95)]*4, k)
    z = up+h*.40
    for k in range(7):          # whose count it is, in a script of hooks
        x = -w*.36+k*w*.095
        chalk((x, z-.02), (x+R.uniform(-.01, .02), z+.025), .003)
        chalk((x, z+R.choice((-.018, .0, .022))), (x+.032, z+R.uniform(-.02, .02)), .003)
    chalk((-w*.40, z-.045), (w*.38, z-.040), .0025)
    for r in range(6):
        z -= h*R.uniform(.105, .135)
        x = -w*.40+R.uniform(0, .02)
        s, lean, old = R.uniform(.026, .042), R.uniform(-.012, .012), R.random() < .3
        n = R.randint(8, 24)
        for k in range(n):
            if x > w*.38 or z < up-h*.44:
                break
            if k % 5 == 4:
                chalk((x-.092, z-s*.6), (x-.004, z+s*.7), .0035, .45 if old else .95)
                x += .022
            else:
                chalk((x, z-s+R.uniform(-.006, .006)), (x+lean+R.uniform(-.004, .004), z+s+R.uniform(-.006, .006)), R.uniform(.0025, .0042), .42 if old else R.uniform(.8, 1.))
                x += R.uniform(.018, .026)
    for k in range(5):          # where a sleeve went over it
        x, y, a = R.uniform(-w*.3, w*.3), up+R.uniform(-h*.4, h*.3), R.uniform(-.4, .4)
        P = [V(x+.09*math.cos(t+a)*R.uniform(.7, 1.2), -.0502, y+.035*math.sin(t)*R.uniform(.7, 1.2)) for t in np.linspace(0, math.tau, 10)[:-1]]
        m.poly(DARK.mat, P if np.cross(P[1]-P[0], P[2]-P[0])[1] < 0 else P[::-1], None, (.70, .68, .64))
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


def frieze(m, a, b, z, h=.26, out=.012, cols=((.42, .58, .40), (1.05, .82, .46)), mat=PLASTER, n=None, ground=None, wall=None, piece=.11):
    """A painted band of stepped frets along a wall from a to b, the room on its left as inside() faces: two lines and between them the step and its answer.
    ground: the colour of a lime wash under it, laid on the whole stone's sheet so that the band stands clear of the wall; then it is worn, gapped and flaked as old paint is.
    wall: (P, UV) triangles of the wall that is there: the paint then lies in that wall's own plaster, with its cracks and hollows, and is lost where the plaster is; piece: how finely it follows them."""
    a, b = V(*a[:2], z), V(*b[:2], z)
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    o = np.cross(Z, u)
    R = chance(("frieze", tuple(np.round(a, 2)), round(L, 2)))
    uv = lambda p: (float((p-a) @ u)/4+.1, float(p[2])/4) if ground is None else (float((p-a) @ u)/4+.1, 1-(.016+float(p[2]-z+.03)/4))
    mat = WHITE if ground is not None and wall is None else mat

    if wall is not None:
        W, WU = np.asarray(wall[0], float), np.asarray(wall[1], float)
        F = np.cross(W[:, 1]-W[:, 0], W[:, 2]-W[:, 0])
        F /= np.maximum(np.linalg.norm(F, axis=1), 1e-12)[:, None]
        D = (W-a) @ o
        q = (F @ o > .9) & (np.abs(D).max(1) < .16)
        W, WU, D = W[q], WU[q], D[q].mean(1)
        W2 = np.stack([(W-a) @ u, W[..., 2]-z], -1)
        T_ = np.linalg.inv(np.concatenate([W2, np.ones((*W2.shape[:2], 1))], -1).transpose(0, 2, 1))          # to its shares of the three corners

    def rect(s0, s1, h0, h1, c, up=0.):
        if wall is not None:
            k = max(1, math.ceil((s1-s0)/piece))
            for i in range(k):
                p, q = s0+(s1-s0)*i/k, s0+(s1-s0)*(i+1)/k
                b_ = T_ @ V((p+q)/2, (h0+h1)/2, 1)
                on = np.nonzero(b_.min(1) > -1e-6)[0]
                if not len(on):
                    continue
                j = on[D[on].argmax()]
                Q = np.array([(p, h0), (q, h0), (q, h1), (p, h1)])
                g = np.column_stack([Q, np.ones(4)]) @ T_[j].T
                P = g @ W[j]+o*(.0022+up)
                m.quad(mat, *(P if np.cross(P[1]-P[0], P[2]-P[0]) @ o > 0 else P[::-1]), (g @ WU[j])[::1 if np.cross(P[1]-P[0], P[2]-P[0]) @ o > 0 else -1], np.asarray(c), [o]*4)
            return
        P = [a+u*s0+Z*h0+o*(out+up), a+u*s0+Z*h1+o*(out+up), a+u*s1+Z*h1+o*(out+up), a+u*s1+Z*h0+o*(out+up)]
        P = P if np.cross(P[1]-P[0], P[2]-P[0]) @ o > 0 else P[::-1]
        m.poly(mat, P, [uv(p) for p in P], np.asarray(c))
    up = 0.
    if ground is not None:          # the wash, its edges broken where plaster has come away
        up = .004 if wall is None else .0018
        S = np.r_[0, np.cumsum([R.uniform(.05, .11) for _ in range(int(L/.05))])]
        S = np.r_[S[S < L-.04], L]
        E = [(R.uniform(-.012, .006)-.03*(R.random() < .10), h+R.uniform(-.006, .012)+.03*(R.random() < .06)) for _ in S]
        for (s, (p, q)), (t, (p1, q1)) in zip(zip(S, E), zip(S[1:], E[1:])):
            P = [a+u*s+Z*p+o*out, a+u*t+Z*p1+o*out, a+u*t+Z*q1+o*out, a+u*s+Z*q+o*out]
            k = np.asarray(ground)*R.uniform(.86, 1.)
            if wall is not None:
                rect(s, t, max(p, p1), min(q, q1), k)
                continue
            P = P if np.cross(P[1]-P[0], P[2]-P[0]) @ o > 0 else P[::-1]
            m.poly(mat, P, [uv(x) for x in P], k)
    worn = ground is not None

    def stroke(s0, s1, h0, h1, c):
        """One stroke of the brush: whole, or with a piece gone out of it."""
        c = np.asarray(c)*(R.uniform(.82, 1.) if worn else 1.)
        if worn and R.random() < .13:
            t = R.uniform(.25, .75)
            e = R.uniform(.05, .16)
            for p, q in ((0, t-e), (t+e, 1)):
                if q > p:
                    if s1-s0 > h1-h0:
                        rect(s0+(s1-s0)*p, s0+(s1-s0)*q, h0, h1, c, up)
                    else:
                        rect(s0, s1, h0+(h1-h0)*p, h0+(h1-h0)*q, c, up)
        else:
            rect(s0, s1, h0, h1, c, up)
    for h0, h1 in ((0, .10), (.90, 1.)):
        q = max(1, round(L/.6)) if worn else 1
        for i in range(q):
            stroke(L*i/q, L*(i+1)/q, h*h0, h*h1, cols[0])
    k = n or max(1, round(L/(h*1.3)))
    w = L/k
    for i in range(k):
        s = i*w
        for x0, x1, y0, y1 in ((.04, .84, .20, .32), (.04, .16, .20, .80), (.04, .66, .68, .80), (.54, .66, .44, .80), (.30, .66, .44, .56)):
            if worn and R.random() < .03:
                continue
            stroke(s+w*x0, s+w*x1, h*y0, h*y1, cols[0])
        stroke(s+w*.78, s+w*.92, h*.44, h*.80, cols[1])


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


def statue(h=1.75, seed=0, coat_=False, fine=.62, tide=None):
    """A robed figure in white stone from the drowned streets, weed at its foot; used for coats and hats. fine: how closely it is cut, 1 for one a step away. tide: how far up it is green."""
    m = Mesh()
    sculpt.figure(m, h, seed, fine, tide=.10*h if tide is None else tide)
    m.solid((0, 0, h*.43), (.40, .34, h*.86))
    return m


def locker(l=1.6, d=.5, h=.45, seed=0, row="rose", back=True, who=None):
    """A ship's locker to sit on, panelled doors with iron hinges and rope pulls, stuffed cushions buttoned down on it and, if back, more to lean on; back to +y."""
    m = Mesh()
    wd = who.wood if who else DARK
    dye = dict(rose=(.60, .30, .25), blood=(.46, .13, .11), indigo=(.26, .34, .42), sail=(.80, .72, .56)).get(row, (.60, .30, .25))
    cover.boards(m, (-l/2, -d/2), (1, 0), (0, 1), l, d, h, wd, wide=.25, thick=.05, seed=seed, col=1.)
    craft.member(m, (-l/2-.01, -d/2-.012, h-.03), (l/2+.01, -d/2-.012, h-.03), .05, .075, wd, "beam0", arris=.012, col=.9)
    craft.member(m, (-l/2, -d/2+.03, .05), (l/2, -d/2+.03, .05), .05, .10, wd, "beam1", arris=.008, col=.7)
    n = max(2, round(l/.7))
    for s in (-1, 1):
        craft.member(m, (s*(l/2-.02), 0, 0), (s*(l/2-.02), 0, h-.05), d-.02, .04, wd, "board1", up=(1, 0, 0), arris=.004, col=.85)
    for i in range(n+1):
        x = -l/2+i*l/n
        craft.member(m, (min(max(x, -l/2+.03), l/2-.03), -d/2+.012, .0), (min(max(x, -l/2+.03), l/2-.03), -d/2+.012, h-.06), .065, .055, wd, "beam0", up=(0, -1, 0), arris=.010, col=.95, seed=i)
    for i in range(n):
        x = -l/2+(i+.5)*l/n
        e = l/n-.075
        for k in (-1, 1):
            craft.member(m, (x+k*e/4, -d/2+.035, .10), (x+k*e/4, -d/2+.035, h-.07), e/2-.006, .03, wd, works.BOARDS[(i*2+k) % len(works.BOARDS)], up=(0, -1, 0), arris=.005, col=1., seed=i*2+k)
        for z in (.14, h-.12):
            craft.member(m, (x-e*.48, -d/2+.012, z), (x-e*.02, -d/2+.012, z), .010, .035, IRON, "strap", up=(0, 0, 1), arris=0, col=fit.RUST)
        craft.rope(m, [V(x+e*.30, -d/2+.01, h*.62), V(x+e*.34, -d/2-.035, h*.52), V(x+e*.38, -d/2+.01, h*.62)], .009, REED, sides=5, tail=False)
        c = np.array(dye)*(.92+.12*(i % 2))
        m.add(fit.pad(l/n-.03, d-.03, .13, c, (3, 2), seed+i), V(x, 0, h))
        if back:
            b = fit.pad(l/n-.05, .34, .10, c*.95, (3, 2), seed+i+7)
            for k, L in b.parts.items():          # stood on edge against the wall
                b.parts[k] = [(np.stack([P[..., 0], d/2-P[..., 2], h+.115+.17+P[..., 1]], -1), U, C, np.stack([N_[..., 0], -N_[..., 2], N_[..., 1]], -1)) for P, U, C, N_ in L]
            m.add(b, V(x, 0, 0))
    m.solid((0, 0, h/2), (l, d, h))
    return m


def stove(w=1.0, d=.62, h=.72, pipe=2.4, bend=(0., .0), seed=0, brick="SrBrick"):
    """A brick stove with an iron plate and a fire mouth at -y, its pipe going up to z = pipe and off by `bend`. `fires`: the coals. fit.stove says how it is laid."""
    return fit.stove(w, d, h, pipe, bend, seed, brick)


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


def bust(fine=1.):
    """The head and shoulders of somebody of the drowned town, in white stone, z = 0 its foot. About .66 high."""
    return sculpt.bust(Mesh(), fine=fine)


def head(fine=.8):
    """A head of white stone on its neck, z = 0 the foot of the bust it belongs to."""
    return sculpt.head(Mesh(), (0, 0, .30), fine=fine)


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

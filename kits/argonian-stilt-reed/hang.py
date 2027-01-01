"""What hangs, leans, covers and is painted on: the layer over the furniture that says whose room it is. All of it is fixed; loose things a player takes are held ones, by id.

    hang.line(1.6, 'fish', 9, seed=3)           # a pole or a cord along x at z = 0, hung with things: fish, herb, teeth, skull, feather, onion, float, shell, joint, glove, gourd
    hang.blanket(2.0, .9, 'rose')               # over a bed whose top is z = 0
    hang.coat('scraped', AMBER)                 # on a peg; the wall is y = 0, z over the floor
Ceiling things hang down from z = 0. Wall things have their back at y = 0 and look to -y. Floor things stand on z = 0. Sizes in metres."""
import weave
import pelt
import fittings
import sculpt
from sheets import hung as dried
from stock import *  # noqa: F403
from lite import drape, grown  # noqa: E402
from stock import BEAST, CLAY, COPPER, DARK, DYES, GOODS, IRON, PLASTER, REED, WHITE, WOOD, YARN, Mesh, V, Z, beasts, chance, cover, craft, math, mesh, np, unit, wares, works

AMBER, TAR, CHALK = np.array([.98, .60, .22]), np.array([.30, .27, .25]), np.array([1.5, 1.45, 1.35])
STONE = craft.Stock(WHITE, dict(all=(.01, .115)), 4., "stone")
POT = craft.Stock(CLAY, dict(all=(.05, .30)), 4., "stone")
GLOW = craft.Stock("SrGlass", dict(all=(.02, .98)), 1., "glass")
SPARK = craft.Stock("SrDay", dict(all=(.93, .97)), 2., "glass")          # the bright sky at the head of its sheet: tint it blue for lightning
Y_ = V(0, 1, 0)
DRY = np.array([1., .80, .74])          # over a bunch of herbs: days under the roof take the green out of them
CHARGE = craft.Stock("SrDay", dict(all=(.06, .18)), 2., "glass")          # the bright of the sky: what a struck bone gives
CLOTHS = ("rose", "indigo", "sail", "blood", "sack")          # what a cloth can be called: weave.DYE


HARVEST = dict(fish=5, herb=5, onion=2, gourd=2, poppy=2, rush=2, garlic=2)          # what is hung to be eaten or brewed, and how many shapes each has
AS = dict(poppy="herb", rush="herb", garlic="onion")          # the item that a shape of trove.DRY is harvested as


def bunch(kind, k=0):
    """One hung fish, bunch of herbs, string of onions or gourd, its zero at the hook."""
    m = Mesh()
    with weave.seen(True):          # one model serves the rooms and the street
        k = k % HARVEST["herb"] if kind == "herb" else k
        if kind == "herb" and k > 2:          # a long trailing bunch, and a short full one in seed
            p, L = V(0, 0, 0), (.66, .25)[k-3]
            craft.rope(m, [p, p-Z*.06], .006, REED, sides=3, tail=False)
            dried.bunch(m, "SrHung", p-Z*.03, L, 40+k, (2, 3)[k-3], (.9, 1.25)[k-3])
            dried.bunch(m, "SrHung", p-Z*.03, L*.72, 50+k, (1, 2)[k-3], .9, 2)
            weave.lash(m, p-Z*.095, Z, (.015, .021)[k-3], 4, .0045, 0, per=7, sides=3)
            return m
        _one(m, kind, V(0, 0, 0), chance(("bunch", kind, k)), k=k)
    return m


CATCH = ((0, .36, (1., 1., 1.)), (1, .33, (1.20, .90, .74)), (1, .38, (.86, .74, .66)), (0, .29, (.72, .78, .82)), (1, .35, (1.05, .72, .60)))          # a string is never one fish many times: which, how long, over its colour


def _one(m, kind, p, R, s=1., k=None):
    """One thing on its cord, its top at p."""
    drop = R.uniform(.03, .12)
    q = p-Z*drop
    if kind in AS:
        import trove
        craft.rope(m, [p, q], .006, REED, sides=3, tail=False)
        return trove.DRY[kind][0](m, q, R, s)
    if kind != "teeth":
        craft.rope(m, [p, q], .006, REED, sides=3, tail=False)
    a = R.uniform(0, 6.28)
    d = V(math.cos(a), math.sin(a), 0)
    if kind == "fish":          # some fresh and silver, some brown from the smoke, some split and held open
        w, L, c = CATCH[(R.randrange(5) if k is None else k) % 5]
        L = L*R.uniform(.95, 1.05)*s
        if w == 2:
            dried.split(m, "SrHung", q+Z*.02, L*1.05, a)
        else:
            dried.fish(m, "SrHung", q+Z*.02, L*1.1, a, w, np.array(c), dried.Hung.slim, 9, .66, .34, 1.25, .66)
        weave.lash(m, q-Z*L*.13, Z, L*.022, 2, .0045, 0, per=6, sides=3)
    elif kind == "herb":
        L = R.uniform(.36, .52)*s
        dry = DRY*np.array([1., .70, .46]) if k == 2 else DRY          # one in three has hung since last year
        dried.bunch(m, "SrHung", q+Z*.03, L, R.randrange(99), R.choice((0, 0, 1, 0, 2, 3)), dry)
        if R.random() < .5:          # two tied as one
            dried.bunch(m, "SrHung", q+Z*.03, L*.8, R.randrange(99), 0, .9*dry, 2)
        weave.lash(m, q-Z*.035, Z, .015*s, 3, .0045, 0, per=7, sides=3)
    elif kind == "teeth":
        L = R.uniform(.05, .11)*s
        beasts.bone(m, [p+Z*.004, p-Z*L*.45+d*L*.13, p-Z*L-d*L*.10], [L*.15, L*.13, .0015], BEAST, "bone", 6 if weave.NEAR[0] else 4, step=L*(.24 if weave.NEAR[0] else .5), col=R.uniform(.78, 1.05), seed=R.randrange(99))
        if weave.NEAR[0]:
            craft.bind(m, p-Z*L*.05, Z, L*.14, 1, REED, .004, sides=6)
    elif kind == "skull":
        if weave.NEAR[0]:          # it looks into the room
            pelt.skullet(m, q, R.uniform(.040, .050)*s, -math.pi/2+R.uniform(-.7, .7), R.randrange(99), R.uniform(.86, 1.))
        else:
            weave.skull(m, q, R.uniform(.045, .062)*s, a, R.uniform(.88, 1.04), R.uniform(.6, 1.3))
    elif kind in ("feather", "crow"):          # crow: black ones only
        light = R.random() < .35 and kind == "feather"
        for k in range(((9 if kind == "crow" else 6) if s < 1.3 else 4) if weave.NEAR[0] else 3):          # a bunch, spread by its tie
            b = a+k*2.4
            e = V(math.cos(b), math.sin(b), 0)
            L = R.uniform(.26, .46)*min(s, 1.5)
            weave.feather(m, q-Z*.005*k+e*.006, unit(e*R.uniform(.10, .34)-Z), L, L*(R.uniform(.20, .27) if kind == "crow" else R.uniform(.15, .20)), (.86, .80, .68) if light else np.array([.95, .98, 1.])*R.uniform(.7, 1.), "horn" if light else "black", R.uniform(-.12, .20), b+R.uniform(-.7, .7), R.randrange(99), k % 2 if light else 0)
        weave.lash(m, q-Z*.02, Z, .012*s, 4, .004, 0, per=7, sides=3)
    elif kind == "onion":
        import handworn
        handworn.onions(m, q+Z*.01, R.randrange(9, 12), .037*s, R.randrange(99)+100*(k or 0), ((.94, .66, .42), (.66, .36, .36))[(R.randrange(2) if k is None else k) % 2])
    elif kind in ("onion", "gourd", "float"):
        n = 5 if kind == "onion" else 1
        for k in range(n):
            r = (R.uniform(.030, .042) if kind == "onion" else R.uniform(.07, .10) if kind == "gourd" else .055)*s
            c = {"onion": np.array([.92, .62, .36]), "gourd": np.array([.95, .80, .52]), "float": np.array([1., .86, .66])}[kind]*R.uniform(.8, 1.1)
            o = q-Z*k*.062*s+V(math.cos(k*2.2), math.sin(k*2.2), 0)*.022*(n > 1)
            if kind == "onion":
                craft.turned(m, o, -Z, [(-r*.9, r*.10), (0, r*.18), (r*.5, r*.74), (r*1.15, r), (r*1.8, r*.62), (r*2.05, .004)], GOODS, "sack", sides=9, col=c)
            elif kind == "gourd":
                craft.turned(m, o, -Z, [(-.01, r*.16), (r*.5, r*.22), (r*1.0, r*.42), (r*1.5, r*.50), (r*2.0, r*.80), (r*2.6, r), (r*3.2, r*.86), (r*3.55, r*.40), (r*3.6, .004)], GOODS, "sack", sides=12, col=c*np.array([1., .80, .50])*np.ones(3))
                weave.lash(m, o-Z*r*1.4, Z, r*.50, 2, .004, 0, per=8, sides=3)
            else:
                craft.turned(m, o, -Z, [(0, r*.25), (r*.5, r*.85), (r*1.3, r), (r*2.1, r*.6), (r*2.3, .004)], WOOD, "beam0", sides=9, col=c)
    elif kind == "shell":
        for k in range(3):          # whole shells, ribbed, turned each its own way
            r = R.uniform(.026, .038)*s
            o = V(math.cos(a+k*1.9), math.sin(a+k*1.9), .15)
            scallop(m, q-Z*(.02+k*.095)+o*.006, o, r, R.uniform(.72, 1.05), 5 if weave.NEAR[0] else 3, R.uniform(-.4, .4)+math.pi)
        craft.rope(m, [q, q-Z*.26], .005, REED, sides=3, tail=False)
    elif kind == "joint":
        beasts.bone(m, (lambda h_: [q, q-Z*h_*.5+d*.010*s, q-Z*h_])(R.uniform(.14, .30)*s), [.017*s, .0095*s, .015*s], BEAST, "bone", 8 if weave.NEAR[0] else 5, knob=(1.85, 1.75), step=.05 if weave.NEAR[0] else .3, col=np.array([.92, .84, .68])*R.uniform(.8, 1.05), seed=R.randrange(9))
    elif kind == "pouch":
        r = R.uniform(.060, .085)*s
        m.add(pouch(r, r*R.uniform(2.3, 3.0), R.randrange(99), np.array([.95, .86, .78])*R.uniform(.62, 1.05)), q, -math.pi/2+R.uniform(-.6, .6))
    elif kind == "roll":          # bedding or a hide rolled and slung by two cords
        L = R.uniform(.26, .34)*s
        r = R.uniform(.050, .066)*s
        weave.roll(m, q-Z*(.07+r), L, r, R.uniform(.8, 1.), R.choice(["sack", "sail", "blood"]), V(1, .25*math.sin(a), 0), 2.2, 0, R.randrange(99))
        for k in (-1, 1):
            c = q-Z*(.07+r)+unit(V(1, .25*math.sin(a), 0))*k*L*.27
            craft.rope(m, [q, c+Z*r*1.05, c+V(0, -r*1.02, 0), c-Z*r*1.05, c+V(0, r*1.02, 0), c+Z*r*1.05], .006, REED, sides=4, tail=False)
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


def pouch(r=.07, h=.19, seed=0, col=(.84, .76, .68)):
    """A soft bag of tanned skin hung by its drawn neck at z = 0: gathered under its cord into a frill, heavy and slack at its foot, sewn down one side."""
    m = Mesh()
    R = chance(("pouch", seed))
    p, p2 = R.uniform(0, 6), R.uniform(0, 6)
    near = weave.NEAR[0]
    A = np.linspace(0, 2*math.pi, 41 if near else 17)
    S = np.array([0, .03, .08, .13, .17, .20, .24, .31, .42, .56, .70, .82, .91, .97, 1.] if near else [0, .04, .13, .20, .27, .40, .58, .76, .90, .98, 1.])
    r_ = np.interp(S, [0, .04, .13, .20, .27, .40, .58, .76, .90, .97, 1.], [.50, .54, .36, .20, .34, .62, .90, 1., .84, .48, .0])*r
    ruck = np.interp(S, [0, .1, .2, .3, .45, .65, .85, 1.], [.34, .30, .24, .20, .13, .07, .05, .0])
    k = 9
    fold_ = lambda a, t: .6*math.sin(k*a+p+.5*math.sin(3*a))+.4*math.sin((k+5)*a+p2)
    G = np.array([[V(math.cos(a), .80*math.sin(a), 0)*q*(1+c*fold_(a, t)+.07*math.sin(2*a+p+3*t)+.05*math.sin(3*a+p2-5*t)*(t > .3))+V(.12*r*math.sin(4*t+p), 0, -h*t+(.10*r*math.sin(3*a+p) if t < .1 else 0)-.10*r*math.sin(2*a+p2)*(t > .9)*(t < 1)) for a in A] for t, q, c in zip(S, r_, ruck)])
    c = np.array([[(1-.55*(.5-.5*fold_(a, t))*min(1, q*5))*(.55 if .14 < t < .25 else 1.)*(1.02-.30*t)*(1-.16*max(0, math.sin(13*a+2*math.sin(3*a+6*t)+p))**3)*(1+.10*math.sin(3*a+7*t+p2)) for a in A] for t, q in zip(S, ruck)])
    weave.tube(m, G, pelt.PELT, "tan", lambda q: q-V(0, 0, -h*.7), np.clip(c, .1, 1)[..., None]*np.asarray(col, float))
    weave.lash(m, V(.12*r*math.sin(.8+p), 0, -h*.20), Z, r*.22, 4, .0042, 0, per=8, sides=3)
    if near:          # the seam down its side, where it is seen
        j = round(len(A)*.72)
        line_ = G[5:-2, j]
        pelt.seam(m, line_, line_, unit(line_.mean(0)*(1, 1, 0)), .0026*max(1., r/.07), .018*max(1., r/.07), .008*max(1., r/.07), (.75, .62, .45), seed)
    craft.rope(m, [V(r*.2, 0, -h*.20), V(r*.62, -r*.45, -h*.32), V(r*.80, -r*.62, -h*.52)], .0036, REED, sides=3, tail=False)
    craft.rope(m, [V(-r*.1, 0, -h*.20), V(r*.30, -r*.72, -h*.36), V(r*.36, -r*.84, -h*.60)], .0036, REED, sides=3, tail=False)
    return m


def nest(r=.37, h=.24, seed=0):
    """A great round basket of coiled reed, two ears on its rim, lined with moss, shells strung round it, and half of an egg in it."""
    m = Mesh()
    R = chance(("nest", seed))
    n, k = 36, 14
    A = np.linspace(0, 2*math.pi, n+1)
    H = lambda t: r*(.74+.26*math.sin(1.45*t))
    for i in range(k):          # coil on coil, sewn over: each stands out from the next
        t = (i+.5)/k
        craft.rope(m, [V(math.cos(a), math.sin(a), 0)*H(t)+Z*h*t for a in A[::2]], h/k*.56, REED, "rope", sides=4, tail=False, col=(.98 if i % 4 else .70))
    craft.rope(m, [V(math.cos(a), math.sin(a), 0)*(H(1)-.008)+Z*(h+.010) for a in A], .024, REED, "rope", sides=7, tail=False, col=.95)
    for s in (0, math.pi):
        craft.rope(m, [V(math.cos(s+b), math.sin(s+b), 0)*(r+.01)+Z*(h+.012+.085*math.cos(b/.34*1.57)) for b in np.linspace(-.34, .34, 7)], .015, REED, "rope", sides=6, tail=False, col=.9)
    Q = np.linspace(0, 1, 9)
    G = np.array([[V(math.cos(a), math.sin(a), 0)*r*.95*q+Z*(h*.62+.16*h*q*q+.007*math.sin(7*a+9*q+seed)*(q < .97)+.005*math.sin(15*a+31*q)*(q > .1)) for a in A] for q in Q])
    m.grid(GOODS.mat, G, np.stack([G[..., 0]*.5+.3, float(GOODS.v("sack", .5))+G[..., 1]*.12], -1), np.clip((.62+24*(G[..., 2]-h*.62-.16*h*Q[:, None]**2))[..., None], .35, 1.)*np.array([.44, .46, .22]), True, flip=True)
    for i in range(230):          # moss in threads, dry stalks in it
        a, q = R.uniform(0, 6.3), r*.90*math.sqrt(R.random())
        o = V(q*math.cos(a), q*math.sin(a), h*(.62+.16*(q/r)**2))
        c = np.array(R.choice([(.50, .56, .26), (.60, .62, .30), (.40, .44, .22), (.80, .66, .38), (.62, .50, .30)]))*R.uniform(.7, 1.1)
        for _ in range(2):
            b = R.uniform(0, 6.3)
            e, w = V(math.cos(b), math.sin(b), R.uniform(.10, .55))*R.uniform(.05, .12), V(-math.sin(b), math.cos(b), 0)*R.uniform(.0022, .0045)
            v = float(GOODS.v("sack", R.uniform(.1, .8)))
            m.tris(GOODS.mat, [o-w, o+w, o+e], [(.2, v), (.2, v+.01), (.24, v+.005)], np.clip(c*1.3, 0, 1), np.array([Z, Z, Z]))
    for i in range(16):          # shells on a cord along its front
        a = -2.7+i*.15
        z = h*.60-.035*math.sin((i % 8)/7*math.pi)
        scallop(m, V(math.cos(a), math.sin(a), 0)*(r+.012)+Z*z, V(math.cos(a), math.sin(a), 0), .026*R.uniform(.8, 1.2), R.uniform(.8, 1.), 5)
    craft.rope(m, [V(math.cos(a), math.sin(a), 0)*(r+.010)+Z*(h*.62-.035*math.sin(((a+2.7)/.15 % 8)/7*math.pi)+.02) for a in np.arange(-2.75, -.36, .15)], .005, REED, sides=3, tail=False)
    A2, S2 = np.linspace(0, 2*math.pi, 19), np.linspace(.12, 1.95, 8)
    G = np.array([[V(.06, .02, h*.74)+(.070*V(math.sin(b)*math.cos(a), math.sin(b)*math.sin(a), 0)-Z*.095*math.cos(b)+Z*(.016*abs(math.sin(4.5*a)) if j == 7 else 0)) for a in A2] for j, b in enumerate(S2)])
    for f, k_ in ((1, 1.), (-1, .55)):          # half the egg, broken
        beasts.skin(m, G if f > 0 else V(.06, .02, h*.74)+(G-V(.06, .02, h*.74))*.94, BEAST, "bone", out=lambda q: (q-V(.06, .02, h*.80))*f, tone=np.array([.95, .96, .88])*k_)
    m.solid((0, 0, h/2), (r*1.8, r*1.8, h))
    return m


def scallop(m, p, out, r=.05, col=1., ribs=7, turn=0., up=Z):
    """A shell let into a wall or strung on a cord, its hinge down: ribbed, domed, its rim scalloped. The point p is under its middle."""
    o = unit(out)
    x = unit(np.cross(up, o))
    y = np.cross(o, x)
    x, y = x*math.cos(turn)+y*math.sin(turn), y*math.cos(turn)-x*math.sin(turn)
    B = np.linspace(-1.12, 1.12, ribs*2+1)
    Q = (.10, .45, .80, 1.)
    G = np.array([[np.asarray(p, float)-y*r*.8+(x*math.sin(b)+y*math.cos(b))*r*1.75*q*(1+(.05 if j % 2 else -.03)*q)+o*r*(.55*math.sin(math.pi*min(1, q*.93+.02))**.8*(1-.25*b*b)+(.07 if j % 2 else -.05)*q) for j, b in enumerate(B)] for q in Q])
    t = np.array([[c*(1. if j % 2 else .62) for j in range(len(B))] for c in (.62, .92, .98, .84)])
    beasts.skin(m, G, BEAST, "bone", out=o, tone=t[..., None]*np.array([1., .92, .84])*col)


def cords(high, w=0., drop=.1):
    """Two cords by which a line hangs from the roof: from z = 0 of the line up to `high` over it."""
    m = Mesh()
    for s in (-1, 1) if w else (0,):
        craft.rope(m, [V(s*w/2, 0, -drop*0), V(s*w/2, 0, high)], .008, REED, sides=3, tail=False)
    return m


def pegs(w=.8, back=.16, r=.013):
    """Two pegs that carry a pole along x at z = 0, w apart, let into a wall at y = back: each rises a little to its end, the pole tied down on it."""
    m = Mesh()
    for s in (-1, 1):
        craft.turned(m, V(s*w/2, back+.03, -.052), V(0, -(back+.03)-.06, .030), [(0, r*1.5), (.04, r*1.2), (back+.06, r), (back+.085, r*1.25), (back+.098, r*.4)], WOOD, "beam0", sides=7, col=.8)
        craft.bind(m, (s*w/2, 0, -.018), (1, 0, 0), .030, 3, REED, .006, sides=6, col=.8)
    return m


def glove(m, p, L, col, d=V(1, 0, 0)):
    """A glove of dipped hide hung by its cuff at p: a wide gauntlet with a rolled lip, a seam at the wrist, and slack fingers that grow out of one palm."""
    if not weave.NEAR[0]:
        beasts.bone(m, [p, p-Z*L*.45, p-Z*L*.62], [L*.17, L*.15, L*.17], BEAST, "scraped", 8, flat=.42, col=col, up=d, step=L*.3)
        for k in (-1, 0, 1):
            beasts.bone(m, [p-Z*L*.58+d*k*L*.12, p-Z*L*(1.0-.06*abs(k))+d*k*L*.18], [L*.055, L*.030], BEAST, "scraped", 5, col=col)
        return
    g_ = chance(("glove", round(float(p[0]), 2), round(float(L), 3)))
    d = unit(np.asarray(d, float))
    n_ = np.cross(d, Z)
    hand = -1 if g_.random() < .5 else 1
    limb = [((0, 0, -.44), (.0, 0, -.60), .115, .140)]
    splay = g_.uniform(-.15, .55)          # no two were dried on one hand
    for k, (x, far) in enumerate(((-.125, .91), (-.045, 1.0), (.040, .97), (.120, .86))):
        b, x = g_.uniform(-.16, .26), x*(1+splay)
        limb += [((x*.80, 0, -.58), (x*1.12, b*.4, -.58-(far-.58)*.52), .050, .047), ((x*1.12, b*.4, -.58-(far-.58)*.52), (x*1.25+g_.uniform(-.02, .02), b, -far), .047, .034)]
    limb += [((hand*.09, 0, -.46), (hand*.20, .03, -.58), .058, .048), ((hand*.20, .03, -.58), (hand*.235, .06, -.70), .048, .034)]
    ph = g_.uniform(0, 6)

    def space(P):
        from lite.hollow import any_of
        q = P/L*np.array([1., 1.55, 1.])
        z = q[..., 2]
        w = np.interp(-z, [0, .03, .06, .22, .40, .46], [.205, .215, .195, .175, .125, .125])*(1+.05*np.sin(3*np.arctan2(q[..., 1], q[..., 0])+ph+z*9))
        cuff = np.maximum(np.hypot(q[..., 0], q[..., 1])-w, np.maximum(z, -.50-z))
        cuff = np.maximum(cuff, -np.maximum(np.hypot(q[..., 0], q[..., 1])-w+.030, -.16-z))
        return any_of(cuff, beasts.capsules(q, limb, .030), soft=.05)*L*.72
    M = np.stack([d, n_, Z], 1)
    beasts.carved(m, space, np.array([-.32, -.24, -1.08])*L, np.array([.32, .24, .02])*L, L*.030, 620, pelt.PELT, "tan", (0, 0, 1), np.clip(np.asarray(col, float), 0, 1), at=(np.asarray(p, float), M), deep=L*.06, dark=.7, sharp=.3, seed=int(L*999), size=.7)
    for z, r in ((-.085, .200), (-.42, .128)):          # sewn round its lip and at the wrist
        craft.bind(m, p+Z*L*z, Z, L*r*.80, 1, REED, L*.014, sides=10, col=.55)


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
    """A skin of raw rubber or dipped hide hung to cure by pegs along its head, z = 0 the lath: it falls in deep slack folds from the pegs, its foot uneven and curled, darker where it ran and pooled."""
    m = Mesh()
    near = weave.NEAR[0]
    R = chance(("sheet", seed))
    p = [R.uniform(0, 6) for _ in range(6)]
    S, A = np.linspace(0, 1, 26 if near else 12), np.linspace(-1, 1, 31 if near else 15)
    k = 2.5+R.uniform(0, 1)
    wave = lambda a, u: math.sin(k*a*1.6+1.1*u+p[0])+.55*math.sin(k*3.1*a-1.7*u+p[1])*(.3+.7*u)
    peg = lambda a: abs(math.sin(a*1.5*math.pi+math.pi/2))          # it is held at four places and slack between them
    foot = lambda a: 1+.050*math.sin(2.3*a+p[2])+.012*math.sin(7*a+p[3])
    P = np.array([[V(a*w/2*(1-.20*u**.7+.05*math.sin(5*u+p[4])), -.085-(.012+.115*min(1, u*2.2))*(1+wave(a, u))*.46-.06*max(0, u-.84)**1.5*6*(.6+.4*math.sin(2.5*a+p[5])), -L*u*foot(a)-.030*(1-u)**6*(1-peg(a))) for a in A] for u in S])
    run_ = lambda a, u: max(0, math.sin(9*a+p[1]+.6*math.sin(3*u+p[2])))**6*min(1, 2.2*u)
    tone = np.array([[np.clip((.24+.76*np.clip(.5+.40*wave(a, u), 0, 1))*(1-.28*u)*(1-.30*run_(a, u))*(1-.35*max(0, abs(a)-.86)/.14)*(1+.14*math.sin(3.3*a+5*u+p[3])*math.sin(7*u-2*a+p[5])), .12, 1) for a in A] for u in S])
    col = np.asarray(col, float)
    row = "tan" if col.max() > .5 else "dark"
    c = np.clip(col*(1.1 if row == "tan" else 2.4), 0, 1)
    for f, q in ((1, 1.), (-1, .5)):
        beasts.skin(m, P, pelt.PELT, row, out=(0, -f, 0), tone=c*q*tone[..., None])
    for line_ in (P[:, 0], P[:, -1], P[-1]):          # its rolled edge
        craft.rope(m, list(line_[::2]), .0075, pelt.PELT, row, sides=4, tail=False, col=c*.60)
    craft.member(m, (-w/2-.06, -.05, .01), (w/2+.06, -.05, .01), .05, .05, WOOD, "beam0", col=.6)
    for x in np.linspace(-.96, .96, 4):          # pegs through it
        beasts.fang(m, V(x*w/2*.97, -.125, -.030), V(0, 1, .25), .10, .009, BEAST, "bone", sides=6, rings=4, seed=int(x*9))
        craft.bind(m, (x*w/2*.97, -.05, .01), (1, 0, 0), .030, 2, REED, .006, sides=6)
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
    """Height, white paint and hollow of a carved face at u, v in -1..1 (v up)."""
    a = abs(u)
    e2 = lambda x: math.exp(-x*x)
    n = e2(u/(.10+.10*max(0, .35-v)))*max(0, min(1, 1.1-abs(v+.08)*1.9))
    brow = e2((v-.36-.20*a+.10*(a > .55)*(a-.55)*4)/.075)*(a < .82)*(a > .05)
    eye = e2((a-.38)/.17)*e2((v-.17-.16*(a-.38))/.085)
    lid = e2((a-.38)/.24)*e2((v-.17-.16*(a-.38))/.15)
    mouth = e2((v+.56+.10*u*u)/.075)*(a < .58)
    lips = e2((v+.56+.10*u*u)/.15)*(a < .66)
    cheek = e2((a-.52)/.2)*e2((v+.20)/.22)
    cut = .0 if v < .46 or a > .7 else max(0, math.cos(18*(v-.35*a)))**4          # chevrons cut into the forehead
    side = 0. if not -.5 < v < .02 or a < .60 else max(0, math.cos(20*(v+.5*a)))**4
    h = .60*n+.46*brow+.16*lid-.80*eye+.22*lips-.60*mouth+.30*cheek-.20*cut-.18*side
    paint = (brow > .40)+(n > .50)+(cheek > .60 and kind != "plain")+(lips > .45 and mouth < .5)+(abs(a-.80) < .07 and v < .3)
    return h, min(1, paint), max(eye, mouth*.8, cut*.75, side*.75)


def mask(w=.34, h=.52, kind="beast", row="black", seed=0, up=0.):
    """A carved and painted face, its middle at z = `up`: worn, warned with, hung on a post. Horned when it is a beast's."""
    m = Mesh()
    nx, ny = (43, 51) if weave.NEAR[0] else (13, 17)
    X, Y = np.linspace(-1, 1, nx), np.linspace(-1, 1, ny)
    G, C = np.zeros((ny, nx, 3)), np.zeros((ny, nx, 3))
    for j, v in enumerate(Y):
        k = np.interp(v, [-1, -.88, -.62, -.2, .5, .85, 1], [.20, .42, .60, .88, 1, .82, .50])
        for i, u in enumerate(X):
            z, p, e = _face(u, v, kind)
            G[j, i] = V(u*k*w/2, -.015-.10*(1-abs(u)**2.4)**.6-(.165 if kind != "stone" else .215)*z-(.010*max(0, math.cos(26*math.hypot(abs(u)-.52, (v+.20)*1.25)))**3 if kind == "stone" and math.hypot(abs(u)-.52, (v+.20)*1.25) < .30 else 0)+.0025*math.sin(31*u+9*v)*math.sin(4*v), up+v*h/2)
            if kind in ("beast", "stone"):          # limed white, its cuts left dark (or one stone, polished where it stands out)
                ring = max(0, math.cos(26*math.hypot(abs(u)-.52, (v+.20)*1.25)))**5*(math.hypot(abs(u)-.52, (v+.20)*1.25) < .30)
                C[j, i] = np.array([.98, .96, .88])*(1-.95*min(1, max(e*1.6, .9*ring)))*(.62+.38*min(1, max(0, z+.06)*2.2))*(.90+.10*math.sin(23*v+6*u)*math.sin(17*u-5*v))
            else:
                C[j, i] = (np.array([1., .98, .90]) if p else np.array([.62, .50, .38]))*(1-.86*min(1, e*1.3))
    beasts.skin(m, G, BEAST, "bone", out=(0, -1, 0), tone=C)
    rim = [G[j, 0] for j in range(0, ny, 3)]+[G[-1, i] for i in range(3, nx, 4)]+[G[j, -1] for j in range(ny-1, -1, -3)]+[G[0, i] for i in range(nx-4, -1, -4)]
    craft.rope(m, rim, .010, DARK, "beam0", sides=5, tail=False, col=.8)
    if kind == "beast":
        for s in (-1, 1):
            beasts.bone(m, [V(s*w*.34, -.05, up+h*.40), V(s*w*.62, -.06, up+h*.58), V(s*w*.60, -.08, up+h*.86)], [.032, .024, .003], BEAST, row, 8, step=.06)
        for k in range(-2, 3):
            beasts.bone(m, [V(k*w*.09, -.095, up-h*.25), V(k*w*.09, -.115, up-h*.30), V(k*w*.09, -.11, up-h*.35)], [.011, .009, .002], BEAST, "bone", 6, step=.02, col=1.)
    return m


def shield(r=.36, row="scraped", face=True, seed=0, split=False, col=(.72, .52, .40), up=0.):
    """A round shield on a wall, its middle at z = `up`: hide on a hoop with a face painted on it, or a beaten one, split."""
    m = Mesh()
    N, K = 32, 6
    A, Q = np.linspace(0, 2*math.pi, N+1), np.linspace(0, 1, K+1)
    H = lambda x, z: V(x*r, -.03-.07*(1-min(1., x*x+z*z)), up+z*r)
    G, C = np.zeros((K+1, N+1, 3)), np.zeros((K+1, N+1, 3))
    base = np.asarray(col, float)*(np.array([.66, .44, .32]) if face else 1.)
    for i, q in enumerate(Q):
        for j, a in enumerate(A):
            G[i, j] = H(q*math.cos(a), q*math.sin(a))
            C[i, j] = base*(1-.42*(q > .9)-.10*math.sin(3*a+seed+4*q)-.08*math.sin(7*a+9*q))
    if split:
        G[..., 0] += np.where(np.cos(A)[None] > 0, .045, -.02)
        G[..., 2] += np.where(np.cos(A)[None] > 0, -.05, 0)
    for f, k in ((1, 1.),) if face else ((1, 1.), (-1, .3)):
        beasts.skin(m, G, BEAST, "scraped" if face else row, out=(0, -f, 0), tone=np.clip(C*k, 0, 1))
    if split:
        return m
    if face:
        R = chance(("shield", seed))
        W, B = np.array([.97, .94, .85]), np.array([.10, .07, .06])

        def stroke(P, w, c=W, both=True, off=.0045):
            for s in (-1, 1) if both else (1,):
                L = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(P, float), axis=0).T))]
                t = np.linspace(0, L[-1], max(4, int(L[-1]/.07)))
                x, z = (np.interp(t, L, [p[i] for p in P]) for i in (0, 1))
                if len(P) > 2:          # a hand draws no corner
                    for _ in range(2):
                        x[1:-1], z[1:-1] = (x[:-2]+2*x[1:-1]+x[2:])/4, (z[:-2]+2*z[1:-1]+z[2:])/4
                g = w*r*(np.sin(np.linspace(.35, 2.8, len(t)))**.6)*np.array([R.uniform(.85, 1.12) for _ in t])
                n = unit(V(x.mean()*s*.14, -1, z.mean()*.14))
                weave.ink(m, [H(s*a, b) for a, b in zip(x, z)], g, *((STONE, "all") if c is W else (DARK, "beam0")), c, n*off)
        k = seed % 3
        stroke([(.10, .30), (.26, .44), (.52, .46), (.70, .30)], .10)                                       # brows
        stroke([(.18, .16), (.36, .26), (.56, .14), (.36, .06), (.18, .16)], .055)                         # eyes, and what looks out of them
        stroke([(.30, .155), (.43, .155)], .10, B)
        stroke([(.05, .36), (.06, .05), (.15, -.16), (.03, -.20)], .06)                                      # nose
        if k == 0:
            stroke([(.0, -.36), (.26, -.38), (.44, -.52)], .075)
            stroke([(.0, -.58), (.20, -.58), (.44, -.52)], .06)
            for x in (.07, .20, .32):
                stroke([(x, -.39), (x, -.56)], .045)
        elif k == 1:
            stroke([(.0, -.34), (.22, -.40), (.40, -.60)], .10)
            for z in (-.05, -.17, -.29):
                stroke([(.40, z), (.72, z+.08)], .05)
        else:
            stroke([(.0, -.40), (.16, -.34), (.34, -.40), (.16, -.50), (.0, -.48)], .06)
            stroke([(.60, .04), (.52, -.20), (.60, -.44)], .07)
        stroke([(.0, .52), (.0, .84)], .07, both=False)
        stroke([(.12, .60), (.20, .80)], .05)
        for i in range(12):          # hide nails round it
            a = i*math.pi/6+.2
            craft.turned(m, H(.86*math.cos(a), .86*math.sin(a))+V(0, .003, 0), (0, -1, 0), [(0, .009), (.006, .007), (.009, .002)], BEAST, "bone", sides=6, col=.7)
    craft.rope(m, [V(r*math.cos(a), -.03, up+r*math.sin(a)) for a in np.linspace(0, 2*math.pi, 33)], .024, WOOD, "beam0", sides=7, tail=False, col=.6)
    craft.rope(m, [V(r*(1.06 if k % 2 else .90)*math.cos(k*math.pi/18), -.052 if k % 2 else -.050, up+r*(1.06 if k % 2 else .90)*math.sin(k*math.pi/18)) for k in range(37)], .006, REED, sides=3, tail=False, col=.75)
    return m


def drum(r=.27, h=.55, seed=0):
    """A hide drum laced over a hollow stump, its bark still on and its roots spread under it."""
    m = Mesh()
    n = 96
    A = np.linspace(0, 2*math.pi, n+1)
    S = np.array([0, .04, .09, .15, .23, .32, .42, .53, .65, .78, .90, 1.])
    q_ = chance(("stump", seed))
    ph = [q_.uniform(0, 6.3) for _ in range(6)]
    root_ = [(k*2*math.pi/5+q_.uniform(-.3, .3), q_.uniform(.18, .36), q_.uniform(.24, .36)) for k in range(5)]
    dist = lambda a, b: abs(math.atan2(math.sin(a-b), math.cos(a-b)))

    def bark_(a, t):          # long plates with deep furrows between, that fork and close again as they climb
        x = 11*a+1.3*math.sin(3*a+ph[0])+.9*math.sin(5*t+2*a+ph[1])
        plate = min(1, abs(math.sin(x))**.7*1.25)
        cross = .5+.5*math.sin(23*t+4*math.sin(x)+7*math.sin(2*a+ph[2]))
        return plate*(1-.38*(cross > .86))
    B = np.array([[bark_(a, t) for a in A] for t in S])
    B[:, -1] = B[:, 0]
    flare = np.array([[sum(L*math.exp(-(dist(a, b)/wd)**2) for b, L, wd in root_)*max(0, 1-t/.30)**2.2 for a in A] for t in S])
    R_ = r*(np.interp(S, [0, .15, .5, 1], [1.10, .98, .90, .96])[:, None]*(1+.05*np.sin(2*A+ph[3])+.03*np.sin(5*A+ph[4]))[None]+flare+.085*(B-.6))
    G = np.stack([R_*np.cos(A)[None], R_*np.sin(A)[None], np.broadcast_to((h*S)[:, None], R_.shape)], -1)
    v = np.asarray(WOOD.v("board0", .05+.9*np.abs((np.arange(n+1)/n*6) % 2-1)))
    moss = np.clip(1-S*3.2, 0, 1)[:, None]*.6
    c = (.10+.90*B**2)[..., None]*np.array([.29, .215, .16])*(1-moss[..., None]*np.array([.35, .12, .45]))*np.interp(S, [0, .08], [.55, 1.])[:, None, None]
    m.grid(WOOD.mat, G, np.stack(np.broadcast_arrays((S*h/WOOD.metres)[:, None], v[None]), -1), np.clip(c, 0, 1), True)
    n = 48
    A = np.linspace(0, 2*math.pi, n+1)
    P = [(-.115, 1.05), (-.10, 1.085), (-.02, 1.07), (.004, 1.045), (.012, .98), (.006, .5), (.004, .0)]
    G = np.array([[V(math.cos(a)*r*q, math.sin(a)*r*q, h+z-(.030*(.5+.5*math.sin(12*a+math.pi/2)) if z < -.09 else 0)) for a in A] for z, q in P])
    beasts.skin(m, G, BEAST, "scraped", out=lambda p: p-V(0, 0, h-.2), tone=np.array([.45, .62, .75, .85, .95, .80, .72])[:, None, None]*np.array([.86, .88, .84])*np.array([[1+.16*math.sin(3*a+9*i)*math.sin(5*a-4*i) for a in A] for i in range(len(P))])[..., None])
    for k in range(12):
        a, b = k*math.pi/6, (k+.5)*math.pi/6
        for z0, z1, p, q in ((h-.09, h*.56, a, b), (h*.56, h-.09, b, a+math.pi/6)):
            craft.rope(m, [V(1.09*r*math.cos(p), 1.09*r*math.sin(p), z0), V(1.0*r*math.cos((p+q)/2), 1.0*r*math.sin((p+q)/2), (z0+z1)/2), V(1.02*r*math.cos(q), 1.02*r*math.sin(q), z1)], .007, REED, sides=4, tail=False)
    for z, q in ((h-.095, 1.085), (h*.55, 1.02)):
        craft.rope(m, [V(r*q*math.cos(a), r*q*math.sin(a), z) for a in A], .012, REED, sides=5, tail=False)
    a, b = V(-r*.72, -r*.30, h+.034), V(r*.62, r*.34, h+.036)          # its beater, left lying on it
    works.pole(m, a, b, .012, WOOD, sides=7, col=.8)
    weave.lump(m, b, .036, BEAST, "scraped", (.72, .52, .38), seed, 10, 7, .9, .05)
    weave.lash(m, b-unit(b-a)*.040, b-a, .016, 3, .005, 0, per=7, sides=3)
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


def _stripes(row, long, col=1.):
    """The bands of a cloth of weave.DYE from its foot: its whole figure near the foot, again below the sleeper's chin, and a pair between."""
    fig, out = weave.DYE[row], []
    for at in (.10, max(.5, long*.62)):
        s = at
        for w, c in fig[1:]:
            out.append((s, s+w, tuple(np.clip(np.asarray(c)*col, 0, 1.1))))
            s += w
    return [q for q in out if q[1] < long-.05]


def blanket(l=2.0, w=.9, row="rose", part=.62, over=.24, col=1., seed=0, far=0., plain=False, slept=True):
    """A blanket over a bed along x whose top is z = 0, head at +x (drape.blanket): it covers `part` of the length, falls in folds over the side at -y (with `far`, over both), and is turned back at its head.
    row: a cloth of weave.DYE. plain: one colour, no stripes."""
    m = Mesh()
    c = np.clip(np.asarray(col, float)*np.array(weave.PLAIN[row]), 0, 1.1)
    drape.blanket(m, (0, 0, .006), l, w, YARN, c, part, max(over, far) if far else over, 0., seed, slept, "wool", None if plain else _stripes(row, l*part, np.asarray(col, float)), both=bool(far))
    return m


def fold(w=.5, d=.36, h=.10, row="indigo", col=1., n=3, seed=0, soft=1.):
    """A blanket folded up, or cloths in a stack: n thicknesses, each doubled, with its round fold to -y and its edges at the back and the sides. Each ply is soft: it lies over the one under it, sinks between, creases, and its corners hang."""
    m = Mesh()
    R = chance(("fold", seed))
    e = h/n
    near = weave.NEAR[0]
    X = np.linspace(-.5, .5, 19 if near else 12)
    for k in range(n):
        a, dx, dy = R.uniform(-.06, .06), R.uniform(-.014, .014), R.uniform(-.016, .010)
        p = [R.uniform(0, 6.3) for _ in range(6)]
        T = np.linspace(-math.pi/2, math.pi/2, 9 if near else 5)
        back = np.linspace(.5, -.44, 9 if near else 4)
        prof = [(y, .03) for y in back[::2]]+[(-.46-.62*e/d*math.cos(t), .5+.47*math.sin(t)) for t in T]+[(y, 1.) for y in back[::-1]]
        crease = [(R.uniform(-.4, .4), R.uniform(-.5, .5), R.uniform(0, 3.14), R.uniform(.03, .06), R.uniform(.3, .75)) for _ in range(4)]
        G = []
        for y, q in prof:
            row_ = []
            for x in X:
                top = max(0., q-.5)*2
                z = .22*e*math.sin(4*x+p[0]+2*y)*top+.14*e*math.sin(9*x-5*y+p[1])*(.3+top)
                for cx, cy, ca, cw, ch in crease:
                    o = (x-cx)*math.cos(ca)*w+(y-cy)*math.sin(ca)*d
                    z += ch*soft*.45*e*math.exp(-(o/cw)**2)*top
                side = max(0., abs(x)*2-.72)/.28
                z -= (.55*e*side**2+.42*e*max(0., (y-.30)/.20)**2)*top*(1+.35*math.sin(5*y+p[2])) + .35*e*side**2*(1-top)*(k > 0)
                xx, yy = x*w*(1-.03*q*(k % 2)+.02*math.sin(5*y+p[3])), y*d+.016*math.sin(4*x+p[4])*(1 if q > .2 else .4)+.006*math.sin(13*x+p[5])
                row_.append(V(dx+xx*math.cos(a)-yy*math.sin(a), dy+xx*math.sin(a)+yy*math.cos(a), max(.003, k*e+q*e*.97+z)))
            G.append(row_)
        G = np.array(G)
        c = np.clip(np.asarray(col, float)*R.uniform(.82, 1.05), 0, 1)*np.array(weave.PLAIN[row])
        weave.cloth(m, G, c, "cane", 2.3, max(.006, .13*e), None, hem="lr", out=(0, -1, 0), under=.4)
        for s in (0, -1):          # the thickness seen at its sides: the folded edges pressed together
            E = G[:, s]
            c_ = E.mean(0)
            for i in range(len(E)-1):
                q = [E[i], E[i+1], c_]
                q = q if np.cross(q[1]-q[0], q[2]-q[0]) @ V(-1 if s == 0 else 1, 0, 0) > 0 else [q[1], q[0], q[2]]
                m.tris(REED.mat, q, [(.1, float(REED.v("cane", .5)))]*3, c*.25)
    return m


def cushion(w=.5, d=.4, h=.13, row="rose", col=1., stock=None, seed=0, full=.42):
    """A stuffed cushion, a pillow or a mattress: full in the middle, its corners drawn out, a corded seam round it and dents where it has been lain on.
    full: .42 thins to its edges as a pillow does; .15 keeps its height to them, a mattress."""
    m = Mesh()
    R = chance(("cushion", seed, round(w, 2)))
    p = R.uniform(0, 6)
    nx, ny = max(9, min(21, round(w/.055)))|1, max(9, min(15, round(d/.055)))|1
    U, W = np.sin(np.linspace(-1, 1, nx)*math.pi/2), np.sin(np.linspace(-1, 1, ny)*math.pi/2)
    f = lambda u, v: ((1-abs(u)**(2+w*3))*(1-abs(v)**(2+d*3)))**full if max(abs(u), abs(v)) < 1 else 0.
    dent = weave.creases(R, w, d, 5, .13*h, .05)
    pull = lambda u, v: 1-.05*(1-abs(v)**3)*(abs(u) > .9)-.05*(1-abs(u)**3)*(abs(v) > .9)
    name = row if row in weave.PLAIN else "sail"
    c = np.clip(col, 0, 1)*np.array(weave.PLAIN[name] if stock is None else (1., 1., 1.))
    seam = None
    for k in (1, -1):
        G = np.array([[V(u*w/2*pull(u, v), v*d/2*pull(u, v), h*.42+(k*h*(.58 if k > 0 else .42)-dent(u*w/2, v*d/2)*(k > 0)+.012*h/.13*math.sin(8*u+9*v+p)*(k > 0))*f(u, v)) for v in W] for u in U])
        if stock is None:
            weave.cloth(m, G, c*(1 if k > 0 else .55), "cane", 2.2, 0., None, hem=False, under=None, out=(0, 0, k))
        else:
            _drape(m, G if k < 0 else G[::-1], stock, row, c*(1 if k > 0 else .6), two=False)
        seam = [*G[:, 0], *G[-1, 1:], *G[-2::-1, -1], *G[0, -2::-1]]
    craft.rope(m, seam[::2]+[seam[0]], .006, REED, "braid", sides=4, tail=False, col=c*.8)
    return m


def curtain(w=.9, h=1.2, row="rose", drawn=.55, col=1., seed=0, rail=True, figured=True, trim=None):
    """A curtain on a rod along x at z = 0, gathered to -x: it covers `drawn` of the width, in folds that open to its foot (drape.curtain). trim: the colour of its last hand."""
    m = Mesh()
    c = np.clip(np.asarray(col, float)*np.array(weave.PLAIN.get(row, (1., 1., 1.))), 0, 1.1)
    drape.curtain(m, (-w/2, 0, -.02), (-w/2+w*drawn, 0, -.02), h-.03, YARN, c, folds=8., deep=.045, seed=seed, rings=REED, out=(0, -1, 0), band=trim)
    if rail:
        works.pole(m, (-w/2-.05, 0, 0), (w/2+.05, 0, 0), .014, WOOD, sides=7)
    return m


def hanging(w=.7, h=1.1, row="indigo", col=1., seed=0, stock=None, fringe=True):
    """A woven hanging on its stick against a wall, z = 0 the stick: a figured field between plain borders and stripes, its foot knotted into tassels."""
    m = Mesh()
    p = seed*1.7
    nx = max(9, round(w/.075))|1
    T = [0, .03, .06, .10, .14, .18, *np.linspace(.26, .74, 6), .82, .86, .90, .94, .97, 1.]
    sway = lambda u, t: -.020-.022*t-(.004+.016*t)*(math.sin(2*math.pi*u*w/.34+p+.8*t)+.4*math.sin(2*math.pi*u*w/.19+2*p))
    G = np.array([[V((u-.5)*w*(1-.02*math.sin(math.pi*t)), sway(u, t), -h*t*(1+.010*math.sin(5*u+p))) for u in np.linspace(0, 1, nx)] for t in T])
    c = np.clip(col, 0, 1)
    if stock is not None or row not in CLOTHS:
        _drape(m, G, stock or DYES, row, col)
    else:
        a, b = np.array(weave.PLAIN[row]), np.array(dict(rose=(1., .88, .62), indigo=(.96, .92, .80), sail=(.50, .38, .30), blood=(.95, .72, .42), sack=(.5, .4, .3))[row])
        I = [i for i, t in enumerate(T) if .18 <= t <= .82]
        fig = np.array(dict(rose=(1., .62, .52), indigo=(.42, .62, .76), sail=(1., .96, .86), blood=(.80, .34, .28), sack=(.9, .8, .7))[row])
        weave.cloth(m, G[I], c*fig, "mat", 2.6, .008, None, hem="lr", out=(0, -1, 0))
        for J in (range(0, I[0]+1), range(I[-1], len(T))):
            J = list(J)
            weave.cloth(m, G[J], c, "cane", 1.9, .008, [b if i % 2 else a for i in range(len(J)-1)], hem="lr"+("b" if J[-1] == len(T)-1 else ""), out=(0, -1, 0))
    works.pole(m, (-w/2-.06, -.02, .012), (w/2+.06, -.02, .012), .018, WOOD, sides=7)
    for i in range(0, nx, 2):          # sewn to it
        craft.bind(m, G[0, i]*(1, 0, 0)+V(0, -.02, .012), (1, 0, 0), .017, 1, REED, .006, sides=6)
    craft.rope(m, [V(-w/2, -.02, .02), V(0, -.01, .20), V(w/2, -.02, .02)], .007, REED, sides=4, tail=False)
    if fringe:
        n = round(w/.055)
        for k in range(n):
            u = (k+.5)/n
            a = V((u-.5)*w, sway(u, 1.), -h+.004)
            craft.turned(m, a, V(.10*math.sin(9*k+p), .05*math.sin(5*k), -1), [(0, .004), (.012, .009), (.022, .005), (.095, .0125)], REED, "bark", sides=4, col=c*np.array(weave.PLAIN.get(row, (1., 1., 1.)))*(.8+.2*(k % 2)), cap=False)
    return m


def garment(w=.4, h=.5, row="sail", col=1., seed=0, across=13):
    """A shirt or a rag over a line at z = 0."""
    m = Mesh()
    R = chance(("rag", seed))
    p = R.uniform(0, 6)
    T = (-1., -.7, -.35, -.08, 0, .07, .3, .58, .82)
    G = np.array([[V((u-.5)*w*(1+.1*abs(t))+.02*math.sin(4*t+p), -np.sign(t)*(.008+.022*abs(t))-.020*abs(t)**.6*math.sin(2*math.pi*u*w/.17+p+t), .010-h*abs(t)-.03*abs(t)*math.sin(5*u+p)) for u in np.linspace(0, 1, across)] for t in T])
    weave.cloth(m, G, np.clip(col, 0, 1)*np.array(weave.PLAIN[row if row in weave.PLAIN else "sail"]), "cane", 2.4, .006, None, hem="tb" if across > 9 else "t", out=(0, 0, 1))
    return m


def washing(w=1.6, n=4, seed=0):
    m = Mesh()
    R = chance(("wash", seed))
    craft.rope(m, [V((t-.5)*w, 0, -.25*t*(1-t)) for t in np.linspace(0, 1, 7)], .008, REED, sides=4, tail=False)
    for k in range(n):
        t = (k+.5)/n
        m.add(garment(R.uniform(.26, .42), R.uniform(.35, .6), R.choice(["sail", "rose", "indigo", "sail"]), R.uniform(.8, 1.1), seed+k, 9), V((t-.5)*w, 0, -.25*t*(1-t)))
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
    P = [V(R.uniform(-w/2, w/2), R.uniform(-w/3, w/3), .12) for _ in range(n)]
    grown.hang(m, P, WOOD, long, .009, seed, "beam0", (.95, .74, .54), each=2)
    for k, p in enumerate(P[::3]):          # and the thick ones they come from
        a, b, L = R.uniform(0, 6.3), R.uniform(0, 6.3), long*R.uniform(.7, 1.2)
        grown.root(m, [p+V(.14*t*math.cos(a)+.05*math.sin(5*t+b)*t, .14*t*math.sin(a)+.05*math.sin(6*t+a)*t, -L*t) for t in np.linspace(0, 1, 7)], R.uniform(.018, .030), .004, WOOD, "beam0", None, np.array([.95, .72, .52])*R.uniform(.6, 1.), seed=seed*9+k)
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
        fork(V(math.cos(a), math.sin(a), 0)*.30, a, r*R.uniform(.5, 1.1)*.8, .010)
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
    return fittings.hoist(l, drop, seed)


def niche(w=.62, h=1.05, up=1.05, seed=0, empty=False):
    """A stone niche out of a drowned villa, a hollow of brick in cut stone, built against a wall with its back at y = 0, its sill at z = up: an old vase on it."""
    m = fittings.niche(w, h, up, seed=seed)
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
            craft.pin(m, (s*w/2, -.02, up+t*h/2), (s*w/2, -.076, up+t*h/2), .010, fittings.IRON, "worn", heads=(False, True))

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
    """Soundings drawn on a scraped hide pinned to a wall: coasts and isles with their bays, courses that cross from a rose, depths."""
    m = Mesh()
    R = chance(("chart", seed))
    S = lambda u, t: V((u-.5)*w*(1-.06*math.sin(math.pi*t)), -.02-.012*math.sin(5*u+3*t), up+(t-.5)*h*(1-.08*math.sin(math.pi*u)))
    beasts.hide(m, S, BEAST, "scraped", out=(0, -1, 0), col=1.35, seed=seed, back=.5, wide=.5)
    INK, RED = (.20, .13, .09), (.52, .17, .11)

    def ink(P, t=.004, col=INK, lift=.0):
        for a, b in zip(P, P[1:]):
            o = unit(np.cross(b-a, (0, 1., 0)))*t/2
            q = [x+V(0, -.030-lift, 0) for x in (a-o, b-o, b+o, a+o)]
            if np.cross(q[1]-q[0], q[2]-q[0])[1] > 0:
                q = q[::-1]
            m.poly(DARK.mat, q, None, np.array(col))
    ok = lambda u, t: .07 < u < .93 and .09 < t < .91
    rose = (.66, .30)
    for k in range(16):          # courses
        a = k*math.pi/8
        far = max(q for q in np.linspace(.05, 1.2, 60) if ok(rose[0]+q*math.cos(a)*h/w, rose[1]+q*math.sin(a)))
        ink([S(rose[0]+q*math.cos(a)*h/w, rose[1]+q*math.sin(a)) for q in np.linspace(.05, far, 4)], .0012, (.42, .30, .21))
    for k in range(8):          # the rose
        a, L = k*math.pi/4, .075 if k % 2 == 0 else .045
        c, f, g = S(*rose), V(math.cos(a), 0, math.sin(a))*L*h, V(-math.sin(a), 0, math.cos(a))*.010
        for s in (-1, 1):
            q = [c+V(0, -.0315, 0), c+f*.28+g*s+V(0, -.0315, 0), c+f+V(0, -.0315, 0)]
            m.tris(DARK.mat, q if np.cross(q[1]-q[0], q[2]-q[0])[1] < 0 else [q[1], q[0], q[2]], [(.1, .1)]*3, np.array(RED if s > 0 else INK))

    def coast(P, shut=False):          # a line broken into bays, again and again
        P = [np.array(p, float) for p in P]
        for r in (.42, .36, .30, .26):
            Q = [P[0]]
            for a, b in zip(P, P[1:]):
                d = b-a
                Q += [(a+b)/2+np.array([-d[1], d[0]])*R.uniform(-r, r), b]
            P = Q
        P = [p for p in P if ok(*p)]
        ink([S(*p) for p in P], .0060)
        ink([S(p[0]+.008, p[1]-.012) for p in P[::2]], .0014, (.40, .28, .20))
    coast([(.08, .60), (.24, .74), (.36, .58), (.52, .80), (.70, .66), (.92, .78)])
    coast([(.08, .20), (.20, .34), (.30, .22), (.36, .10)])
    for x, y, r in ((.44, .46, .060), (.55, .53, .035), (.27, .47, .040), (.82, .50, .050), (.48, .24, .030)):
        coast([(x+r*math.cos(a), y+r*1.3*math.sin(a)) for a in np.linspace(0, 2*math.pi, 5)])
    for k in range(34):          # depths, in small strokes
        u, t = R.uniform(.10, .90), R.uniform(.12, .62)
        c = S(u, t)
        ink([c, c+V(.007, 0, .010)], .0018)
        ink([c+V(.010, 0, .010), c+V(.012, 0, 0)], .0018)
    for a, b in (((.08, .10), (.92, .10)), ((.92, .10), (.92, .90)), ((.92, .90), (.08, .90)), ((.08, .90), (.08, .10))):
        ink([S(a[0]+(b[0]-a[0])*q, a[1]+(b[1]-a[1])*q) for q in np.linspace(0, 1, 9)], .0022)
    for s in (0, 1):
        for t in (0.04, .96):
            craft.turned(m, S(.03+.94*s, t)+V(0, .0, 0), (0, -1, 0), [(0, .012), (.02, .016), (.024, .003)], COPPER, "bar", sides=8)
    return m


def frieze(m, a, b, z, h=.26, out=.012, cols=((.42, .58, .40), (1.05, .82, .46)), mat=PLASTER, n=None, ground=None, wall=None, piece=.11, key=None, gaps=.13):
    """A painted band of stepped frets along a wall from a to b, the room on its left as inside() faces: two lines and between them the step and its answer.
    ground: the colour of a lime wash under it, laid on the whole stone's sheet so that the band stands clear of the wall; then it is worn, gapped and flaked as old paint is.
    key: your own unit of the band, rectangles (x0, x1, y0, y1, which of cols) in shares of it, 1.3 heights long; gaps: how often a stroke has a piece out.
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
        if worn and R.random() < gaps:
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
        if key is not None:
            for x0, x1, y0, y1, c in key:
                stroke(s+w*x0, s+w*x1, h*y0, h*y1, cols[c])
            continue
        for x0, x1, y0, y1 in ((.04, .84, .20, .32), (.04, .16, .20, .80), (.04, .66, .68, .80), (.54, .66, .44, .80), (.30, .66, .44, .56)):
            if worn and R.random() < .03:
                continue
            stroke(s+w*x0, s+w*x1, h*y0, h*y1, cols[0])
        stroke(s+w*.78, s+w*.92, h*.44, h*.80, cols[1])


def mosaic(w=1.4, l=2.2, seed=0):
    """A slab of Imperial floor brought up and let into the boards: split stones fitted to each other in their bed, a border, lozenges, some gone."""
    import shapely
    from scipy.spatial import Voronoi
    m = Mesh()
    R = chance(("mosaic", seed))
    m.poly(WHITE, [(-w/2, -l/2, .008), (w/2, -l/2, .008), (w/2, l/2, .008), (-w/2, l/2, .008)], None, .30)
    for a, b in (((-w/2, -l/2), (w/2, -l/2)), ((w/2, -l/2), (w/2, l/2)), ((w/2, l/2), (-w/2, l/2)), ((-w/2, l/2), (-w/2, -l/2))):          # its own bed of stone shows at the edge, broken where it was sawn out
        for k in range(5):
            p, q = (V(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, .008) for t in ((k+.03)/5, (k+.94+.05*R.random())/5))
            craft.member(m, p, q, .10*R.uniform(.7, 1.2), .045, STONE, "all", arris=.012, col=R.uniform(.45, .62))
    pal = dict(a=(.42, .70, .64), b=(1., .92, .74), c=(.86, .42, .28), d=(.34, .37, .40), e=(.92, .70, .46))
    FLAT = ((2.72, 1.55), (3.74, 2.41), (1.67, .89), (.69, 1.39), (1.12, 1.36), (.18, 1.55), (3.27, .69), (1.36, 2.72))          # spots of the white stone with no joint in them, metres
    s, edge = .092, .115
    nx, ny = round((w-2*edge)/s), round((l-2*edge)/s)
    P = [(-w/2+edge+(i+.5+.5*(j % 2)-.25+R.uniform(-.34, .34))*(w-2*edge)/nx, -l/2+edge+(j+.5+R.uniform(-.34, .34))*(l-2*edge)/ny) for i in range(nx) for j in range(ny)]
    box = shapely.box(-w/2+edge, -l/2+edge, w/2-edge, l/2-edge)
    far = [(x*9, y*9) for x, y in ((-w, -l), (w, -l), (w, l), (-w, l), (0, l), (0, -l), (w, 0), (-w, 0))]
    vo = Voronoi(np.array(P+far))
    stones = []
    for i in range(len(P)):
        q = shapely.Polygon(vo.vertices[vo.regions[vo.point_region[i]]]).intersection(box)
        x, y = P[i]
        u, v = x/(w/2-edge), y/(l/2-edge)
        z = abs(u)+abs(((v*2.) % 2)-1)
        stones.append((q, "c" if .52 < z < .86 else "a" if z <= .52 else "b" if R.random() < .7 else "e"))
    for x0, y0, x1, y1, n, along in ((-w/2+.05, -l/2+.05, w/2-.05, -l/2+edge, w/.105, 0), (-w/2+.05, l/2-edge, w/2-.05, l/2-.05, w/.105, 0), (-w/2+.05, -l/2+edge, -w/2+edge, l/2-edge, l/.105, 1), (w/2-edge, -l/2+edge, w/2-.05, l/2-edge, l/.105, 1)):
        n = round(n)
        cut = [0, *[(k+R.uniform(-.22, .22))/n for k in range(1, n)], 1]
        for k, (a, b) in enumerate(zip(cut, cut[1:])):          # a row of squared stones round it
            stones.append((shapely.box(x0+(x1-x0)*a, y0, x0+(x1-x0)*b, y1) if not along else shapely.box(x0, y0+(y1-y0)*a, x1, y0+(y1-y0)*b), "d" if k % 3 else "a"))
    for q, k in stones:
        if R.random() < .035 or q.is_empty or q.geom_type != "Polygon":
            continue
        lo, hi = (q.buffer(-d).simplify(.004) for d in (.0035, .011))
        if hi.is_empty or hi.geom_type != "Polygon" or lo.geom_type != "Polygon":
            continue
        A = np.array(shapely.geometry.polygon.orient(hi).exterior.coords)[:-1]
        c, g, up = V(*R.choice(FLAT), 0)/4, A.mean(0), .021+R.uniform(-.003, .003)
        tilt = (R.uniform(-.05, .05), R.uniform(-.05, .05))
        T = [V(x, y, up+(x-g[0])*tilt[0]+(y-g[1])*tilt[1]) for x, y in A]
        B = [V(*(g+(t-g)*(1+.0085/max(np.linalg.norm(t-g), .012))), .009) for t in A]
        tone = np.clip(np.array(pal[k])*R.uniform(.66, 1.05), 0, 1)
        uv = lambda p: (c[0]+(p[0]-g[0])/4, c[1]+(p[1]-g[1])/4)
        n_ = unit(V(-tilt[0], -tilt[1], 1))
        for i in range(1, len(T)-1):
            m.tris(WHITE, [T[0], T[i], T[i+1]], [uv(T[0]), uv(T[i]), uv(T[i+1])], tone)
        for i in range(len(T)):          # its worn arris: the light runs over it
            j = (i+1) % len(T)
            o = [unit(V(*(T[e][:2]-g), 0)*8+Z*.4) for e in (i, j)]
            m.quad(WHITE, B[i], B[j], T[j], T[i], [uv(B[i]), uv(B[j]), uv(T[j]), uv(T[i])], np.array([tone*.6, tone*.6, tone, tone]), [o[0], o[1], n_, n_])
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
            craft.member(m, (x-e*.48, -d/2+.012, z), (x-e*.02, -d/2+.012, z), .010, .035, IRON, "strap", up=(0, 0, 1), arris=0, col=fittings.RUST)
        craft.rope(m, [V(x+e*.30, -d/2+.01, h*.62), V(x+e*.34, -d/2-.035, h*.52), V(x+e*.38, -d/2+.01, h*.62)], .009, REED, sides=5, tail=False)
        c = np.array(dye)*(.92+.12*(i % 2))
        m.add(fittings.pad(l/n-.03, d-.03, .13, c, (3, 2), seed+i), V(x, 0, h))
        if back:
            b = fittings.pad(l/n-.05, .34, .10, c*.95, (3, 2), seed+i+7)
            for k, L in b.parts.items():          # stood on edge against the wall
                b.parts[k] = [(np.stack([P[..., 0], d/2-P[..., 2], h+.115+.17+P[..., 1]], -1), U, C, np.stack([N_[..., 0], -N_[..., 2], N_[..., 1]], -1)) for P, U, C, N_ in L]
            m.add(b, V(x, 0, 0))
    m.solid((0, 0, h/2), (l, d, h))
    return m


def stove(w=1.0, d=.62, h=.72, pipe=2.4, bend=(0., .0), seed=0, brick="SrBrick"):
    """A brick stove with an iron plate and a fire mouth at -y, its pipe going up to z = pipe and off by `bend`. `fires`: the coals. fittings.stove says how it is laid."""
    return fittings.stove(w, d, h, pipe, bend, seed, brick)


def kettle(r=.13):
    """A squat iron kettle with its lid, spout and bail."""
    m = Mesh()
    craft.turned(m, (0, 0, 0), Z, [(0, r*.78), (r*.10, r*.88), (r*.35, r*.99), (r*.62, r*1.0), (r*.88, r*.90), (r*1.06, r*.70), (r*1.14, r*.52), (r*1.16, r*.54), (r*1.20, r*.53), (r*1.28, r*.36), (r*1.33, r*.12), (r*1.37, r*.07), (r*1.44, r*.11), (r*1.50, r*.10), (r*1.53, .003)], IRON, "plate", sides=28, col=.55)
    for s in (-1, 1):
        craft.turned(m, (s*r*.80, 0, r*.98), (s*.35, 0, 1), [(0, r*.10), (r*.16, r*.09), (r*.20, .003)], IRON, "bar", sides=8, col=.6)
    craft.rope(m, [V(r*.84*math.cos(a), 0, r*1.02+r*1.0*math.sin(a)**.85) for a in np.linspace(.0, math.pi, 13)], .008, IRON, "bar", sides=6, tail=False, col=.6)
    P = [V(0, -r*.86, r*.45), V(0, -r*1.18, r*.62), V(0, -r*1.42, r*.98), V(0, -r*1.60, r*1.22)]
    beasts.bone(m, P, [r*.21, r*.16, r*.10, r*.085], IRON, "plate", 10, step=r*.18, col=.55)
    return m


def cauldron(r=.24, drop=.45):
    """An iron cooking pot on a chain from z = 0, over a hearth's bar: round-bellied, a flared rim, two ears, three stub feet."""
    m = Mesh()
    craft.chain(m, [V(0, 0, 0), V(0, 0, -drop*.45)], IRON, "bar", .05, .009, col=.7)
    z = -drop-r*1.2
    craft.rope(m, [V(r*.98*math.cos(a), 0, z+r*1.14+(drop*.70)*math.sin(a)**.8) for a in np.linspace(0, math.pi, 13)], .009, IRON, "bar", sides=6, tail=False)
    craft.turned(m, (0, 0, z), Z, [(0, r*.30), (r*.10, r*.62), (r*.30, r*.88), (r*.55, r*.99), (r*.72, r*1.0), (r*.75, r*1.03), (r*.79, r*1.0), (r*.98, r*.92), (r*1.10, r*.88), (r*1.18, r*.96), (r*1.23, r*1.02), (r*1.26, r*1.0), (r*1.20, r*.86), (r*1.05, r*.80), (r*.9, r*.8)], IRON, "plate", sides=30, col=.5)
    for s in (-1, 1):
        craft.rope(m, [V(s*r*(.90+.16*math.sin(b)), r*.10*math.cos(b), z+r*(1.12+.06*math.sin(b))) for b in np.linspace(0, math.pi, 5)], .010, IRON, "bar", sides=5, tail=False)
    for i in range(3):
        a = i*2.094+.5
        craft.turned(m, (r*.55*math.cos(a), r*.55*math.sin(a), z+r*.12), (.25*math.cos(a), .25*math.sin(a), -1), [(0, r*.10), (r*.26, r*.07), (r*.28, .003)], IRON, "bar", sides=7, col=.5)
    craft.turned(m, (0, 0, z+r*.95), Z, [(0, r*.80), (.004, .003)], GOODS, "heap", sides=18, col=(.95, .62, .34))
    return m


def glassball(m, p, r=.11, col=(.40, .95, .70), near=True):
    """A net-maker's float of green glass in its knotted cords: dark through its body, light where its rim is thin. near=False: one hung high or outdoors."""
    p = V(*p)
    c = p-Z*r
    A, B = np.linspace(0, 2*math.pi, 17 if near else 10), np.linspace(0, math.pi, 10 if near else 7)
    G = np.array([[c+r*V(math.sin(b)*math.cos(a), math.sin(b)*math.sin(a), -math.cos(b)) for a in A] for b in B])
    import finery  # noqa: F401  (its sheet SrFloat: blown glass laid out round and up)
    uv = np.stack(np.broadcast_arrays(A[None]/(2*math.pi)+r*7 % 1, np.clip(B/math.pi, .004, .996)[:, None]), -1)
    m.grid("SrFloat", G, uv, np.broadcast_to(.40+.60*np.asarray(col, float), G.shape), True)
    q, n = r*(1.045 if near else 1.09), 6 if near else 3
    for i in range(n):          # the net it lies in: diamonds that close at both ends
        for s in (-1, 1):
            craft.rope(m, [c+q*V(math.sin(b)*math.cos(i*2*math.pi/n+s*.52*(b-1.57)), math.sin(b)*math.sin(i*2*math.pi/n+s*.52*(b-1.57)), math.cos(b)) for b in np.linspace(.05, 3.09, 9 if near else 6)], .0042, REED, sides=3, tail=False, col=.9)
    craft.rope(m, [c+q*V(math.cos(a), math.sin(a), 0) for a in A], .006, REED, sides=3, tail=False)
    if near:
        weave.lash(m, p+Z*.012, Z, .010, 4, .005, 0, per=7, sides=3)


def netdrape(w=2.4, d=1.6, sag=.5, seed=0, balls=3, cell=.24):
    """A net hung under a roof by its corners at z = 0, its belly down, with floats of green glass."""
    import water
    m = Mesh()
    m.add(water.net([(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0)], sag=sag, cell=cell, r=.006 if cell > .2 else .0048, seed=seed))
    R = chance(("drape", seed))
    for k in range(balls):
        p = V(R.uniform(-.4, .4)*w, R.uniform(-.4, .4)*d, -.02)
        u_, v_ = p[0]/w+.5, p[1]/d+.5
        p[2] = -sag*(4*u_*(1-u_)*.5+4*v_*(1-v_)*.5+4*u_*(1-u_)*v_*(1-v_)*.4)          # tied to the net where the net hangs, by a twine through two of its meshes
        for e in (V(cell*.75, 0, 0), V(0, cell*.75, 0)):
            craft.rope(m, [p-e+Z*.02, p, p+e+Z*.02], .006, REED, sides=3, tail=False)
        q = p-Z*R.uniform(.15, .45)
        craft.rope(m, [p, q], .006, REED, sides=3, tail=False)
        glassball(m, q, R.uniform(.08, .13), R.choice([(.40, .95, .70), (.45, .80, .95), (.8, .95, .5)]), w*d < 6)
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
    for z, y in ((l*.74, -.112), (.22, -.176)):          # the rack: a bar on two blocks, top and foot
        craft.member(m, (-w/2-.04, y, z), (w/2+.04, y, z), .05, .05, WOOD, "beam1", arris=.006, col=.8, seed=seed)
        for s in (-1, 1):
            craft.member(m, (s*(w/2-.02), 0, z), (s*(w/2-.02), y, z), .05, .045, WOOD, "beam1", arris=.004, col=.7)
    for i in range(n):
        x, L = ((i+.5)/n-.5)*w, l*R.uniform(.84, 1.)
        a, b = V(x+.03, -.22, .10), V(x, -.13, L)
        works.pole(m, a, b, .023, DARK if i % 3 == 1 else WOOD, sides=9, seed=i+seed, taper=.82, col=(.62, .95, .50, .56, .70)[i % 5]*np.array([1., .84, .66]))
        d = unit(b-a)
        craft.bind(m, b-d*.05, d, .019, 5, REED, .008, sides=6)
        if i in (1, 2, 3) and n > 3:          # a fish lance: a leaf of iron with a ridge down it, on a long neck
            x_, LL = unit(np.cross(d, V(0, 1, 0))), .27
            y_ = np.cross(d, x_)
            for f in (-1, 1):
                P = np.array([[b+d*(.01+LL*t)+x_*k*w_+y_*f*.010*(1-abs(k))*(w_ > .002) for k in (-1, -.5, 0, .5, 1)] for t, w_ in ((0, .011), (.16, .012), (.30, .030), (.42, .036), (.60, .028), (.80, .016), (1., .001))])
                fl = bool(np.cross(P[2, 1]-P[2, 2], P[3, 2]-P[2, 2]) @ y_*f > 0)
                m.grid(IRON.mat, P, np.array([[(t*.5+.1*i, float(IRON.v("strap", .1+.2*k))) for k in range(5)] for t in np.linspace(0, 1, 7)]), np.array([.62, .58, .54])*np.ones((7, 5, 3))*np.array([.8, 1, .9, 1, .8])[None, :, None], True, flip=fl)
        elif i % 2 == 0:
            craft.rope(m, [b-d*.08, b+d*.10, b+d*.20+V(.04, -.02, 0), b+d*.18+V(.12, -.03, 0), b+d*.06+V(.14, -.03, 0), b+d*.10+V(.10, -.03, 0)], .017, IRON, "bar", sides=5, tail=False, col=.7)
        else:
            craft.member(m, b+d*.02-V(.09, 0, 0), b+d*.02+V(.09, 0, 0), .03, .03, WOOD, "beam1", arris=0)
            for k in range(5):
                q = b+d*.03+V(-.08+.04*k, 0, 0)
                craft.rope(m, [q, q+d*.12, q+d*.21+V(0, -.04, 0)], .011, IRON, "bar", sides=4, tail=False, col=.8)
        craft.rope(m, [V(x-.03, -.02, L*.80), V(x, -.17, L*.80), V(x+.03, -.02, L*.80)], .007, REED, sides=3, tail=False)
    return m


def tools(w=.9, seed=0, kinds=("mallet", "tongs", "saw", "adze", "awl"), tied=False):
    """A lath on a wall with a craft's own tools hung on its pegs."""
    m = Mesh()
    craft.member(m, (-w/2, -.02, 0), (w/2, -.02, 0), .035, .09, WOOD, "board1", up=(0, 0, 1), col=.8)
    for i, k in enumerate(kinds):
        x = ((i+.5)/len(kinds)-.5)*w
        works.pole(m, (x, -.02, .0), (x, -.10, .02), .009, WOOD, sides=5)
        p = V(x, -.075, -.02)
        if tied:
            for dx in ((-.03,.03) if k=="tongs" else (0.,)):
                grip = p+V(dx,0,-.043)
                craft.rope(m,[grip-V(.012,0,0),V(x-.012,-.071,.013),V(x,-.072,.028),
                              V(x+.012,-.073,.013),grip+V(.012,0,0)],.0055,REED,sides=5)
                craft.turns(m,grip,Z,.036,.035,3,.0045,REED)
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
    """Rope laid down in a coil, each turn a little off the last, its end thrown over it."""
    m = Mesh()
    R = chance(("coil", seed))
    p, k = R.uniform(0, 6), 13
    P = []
    for i in range(k*n+1):
        a = 2*math.pi*i/k
        lay, lap = i/k, int(i/k) % 2
        P.append(V((r-.9*t*lap+.010*math.sin(2.3*a+p))*math.cos(a), (r-.9*t*lap+.010*math.cos(1.7*a+p))*math.sin(a), t+t*1.45*lay+.004*math.sin(3.1*a+p)))
    e = P[-1]
    P += [e*(.55, .55, 1)+V(0, 0, t*1.1), e*(.05, .1, 1)+V(.02, .03, -t*.2), V(-.35*e[0], -.4*e[1]-.05, t*1.2)]
    craft.rope(m, P, t, REED, sides=5, tail=False, col=col)
    weave.lash(m, P[-1], P[-2]-P[-1], t, 3, t*.28, 0, per=7, sides=3)
    return m


def loop(m, at, long=.5, r=.10, n=6, t=.012, col=1., seed=0, tie=True, tail=.25, segments=12):
    """Line made up for a peg at `at`: turns of their own length and width, each hung over the peg and lying on the last, a few round their neck, an end that hangs. Nothing in it is a ring."""
    R = chance(("loop", seed))
    at, P = V(*at), []
    p, k = R.uniform(0, 6), segments
    L = [long*R.uniform(.86, 1.10) for _ in range(n+1)]
    W = [r*R.uniform(.72, 1.15) for _ in range(n+1)]
    D = [R.uniform(-.018, .018) for _ in range(n+1)]
    for i in range(k*n+1):
        a, q = math.tau*i/k, i/k
        l, b, e = (np.interp(q, np.arange(n+1), z) for z in (L, W, D))
        s, c = math.sin(a), (1-math.cos(a))/2
        P.append(at+V(b*s*(.55+.60*c)+e*c+.004*math.sin(5*a+p), -.012-.040*q/n-.012*abs(s)-.006*math.sin(3*a+p), -l*c+t*.9*(1-c)))
    craft.rope(m, P, t, REED, sides=5 if t > .008 else 4, tail=False, col=col)
    if tie:
        q = at-Z*long*.30+V(0, -.034, 0)
        weave.lash(m, q, Z, r*.44, 4, t*.85, 0, per=10, sides=4, col=np.asarray(col)*.92)
    if tail:
        x = R.uniform(-.03, .03)
        craft.rope(m, [at+V(r*.2, -.05, -long*.28), at+V(r*.35+x, -.055, -long*.7), at+V(r*.25-x, -.045, -long-tail)], t*.95, REED, sides=4, col=np.asarray(col)*.95)


def hung_coil(r=.18, n=4, t=.012, col=1., seed=0):
    """A line made up and hung on a peg at z = 0, on a wall (`loop`)."""
    m = Mesh()
    loop(m, V(0, -.050, .010), r*2.3, r*.58, n, t, col, seed, True, r*1.1)
    craft.turned(m, (0, 0, 0), (0, -1, .2), [(0, .014), (.13, .012), (.135, .003)], WOOD, "beam0", sides=7)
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
    """A game of bone men left on its board: a scraped board ruled in squares, knuckle bones standing on it, those that were taken lying by it."""
    m = Mesh()
    R = chance(("game", seed))
    w, d = .56, .46
    craft.member(m, (-w/2, 0, .017), (w/2, 0, .017), d, .026, WOOD, works.BOARDS[1], arris=0, col=np.array([.62, .48, .34]))
    for k in range(7):
        x, y = -w/2+.03+k*(w-.06)/6, -d/2+.03+k*(d-.06)/6
        weave.ink(m, [V(x, -d/2+.03, .030), V(x, 0, .030), V(x, d/2-.03, .030)], .0055, DARK, "beam0", (.12, .08, .06), (0, 0, .0016))
        weave.ink(m, [V(-w/2+.03, y, .030), V(0, y, .030), V(w/2-.03, y, .030)], .0055, DARK, "beam0", (.12, .08, .06), (0, 0, .0016))

    def man(p, way, L, dark):
        f = unit(way)
        kind = R.randrange(3)
        if kind and f[2] > .5:          # a man with a head, or a low one, turned
            c = (np.array([.60, .47, .33]) if dark else np.array([.90, .80, .62]))*R.uniform(.85, 1.)
            H = L*(1.15 if kind == 1 else .70)
            craft.turned(m, p-Z*.008, f, [(0, L*.25), (H*.12, L*.27), (H*.24, L*.15), (H*.55, L*.12), (H*.64, L*.18), (H*.72, L*.10), (H*.86, L*.17), (H*.97, L*.10), (H, .001)], BEAST, "bone", sides=8, col=c)
            return
        c = np.array([.66, .54, .40]) if dark else np.array([.96, .88, .72])*R.uniform(.85, 1.)
        beasts.bone(m, [p, p+f*L*.5, p+f*L], [L*.17, L*.12, L*.16], BEAST, "bone", 8, knob=(1.75, 1.65), step=L*.22, col=c, seed=R.randrange(99))
    S = [(i, j) for i in range(6) for j in range(6) if (j < 2 or j > 3)]
    R.shuffle(S)
    for n, (i, j) in enumerate(S[:15]):
        man(V(-w/2+.03+(i+.5)*(w-.06)/6+R.uniform(-.01, .01), -d/2+.03+(j+.5)*(d-.06)/6+R.uniform(-.01, .01), .038), V(R.uniform(-.08, .08), R.uniform(-.08, .08), 1), R.uniform(.058, .076), j > 3)
    for n in range(4):
        a = R.uniform(0, 6.3)
        man(V(R.choice((-1, 1))*(w/2+R.uniform(.05, .12)), R.uniform(-.2, .2), .014), V(math.cos(a), math.sin(a), .02), .070, n % 2)
    return m


def thrown(w=.95, d=.70, h=.11, row="sack", col=1., seed=0):
    """A cloth flung down in a heap on a bed whose top is z = 0: long soft ridges that run in from its edge and meet, deep hollows between them, an edge that rolls and lies as it fell."""
    m = Mesh()
    R = chance(("thrown", seed))
    near = weave.NEAR[0]
    p = [R.uniform(0, 6.3) for _ in range(6)]
    mid = (R.uniform(-.18, .18), R.uniform(-.18, .18))
    ridge = [(a0+R.uniform(-.25, .25), R.uniform(.55, 1.), R.uniform(.05, .085), R.uniform(-.9, .9), R.uniform(0, .25)) for a0 in np.linspace(0, 6.28, 10)[:-1]]

    def z_(u, v):
        x, y = (u-mid[0])*w/2, (v-mid[1])*d/2
        r, a = math.hypot(x, y)/(min(w, d)/2), math.atan2(y, x)
        q = 0.
        for a0, tall, wide, bend, r0 in ridge:
            t = a-a0-bend*r*.5
            off = abs(math.atan2(math.sin(t), math.cos(t)))*max(r, .06)*min(w, d)/2
            q = max(q, tall*math.exp(-(off/wide)**2*1.6)*min(1, max(0, (r-r0)*3+.55))*max(.16, 1-.55*r))
        return h*q+.18*h*math.sin(9*u+p[0]+3*v)*math.sin(7*v+p[1])*(1-.5*max(abs(u), abs(v)))
    U, V_ = np.linspace(-1, 1, 37 if near else 21), np.linspace(-1, 1, 31 if near else 17)
    G = []
    for u in U:
        row_ = []
        for v in V_:
            b = max(abs(u), abs(v))
            x = u*w/2*(1-.20*(1-abs(v))*abs(u)+.10*math.sin(3.1*v+p[2])*abs(u)+.012*math.sin(11*v+p[3])*u*u)
            y = v*d/2*(1-.18*(1-abs(u))*abs(v)+.12*math.sin(2.7*u+p[4])*abs(v)+.012*math.sin(12*u+p[5])*v*v)
            k = 1-.12*abs(u*v)**2*4          # its corners are never square
            row_.append(V(x*k, y*k, .012+max(0, z_(u, v))*(1-.35*b**6)+.010*max(0, b-.90)*10*(.5+.5*math.sin(9*(u-v)+p[0]))))
        G.append(row_)
    G = np.array(G)
    weave.cloth(m, G, np.clip(col, 0, 1)*np.array(weave.PLAIN[row]), "cane", 3.4, .010, None, out=(0, 0, 1))
    return m


def benchwork(l=.62, d=.50, seed=0):
    """What lies on the top of whoever cuts and stitches hide, z = 0 the top: hides rolled and tied, a brush, bone awls and scrapers, a cord half wound, offcuts and scales by the handful. Tools of the bench, worn to it."""
    m = Mesh()
    R = chance(("bench", seed))
    n = weave.NEAR[0]
    for k, (x, y, r, L) in enumerate(((-.16, .36, .044, .70), (.22, .20, .034, .50), (-.10, .33, .036, .52))):
        z = r if k < 2 else .110
        a = R.uniform(-.28, .28)*(k != 2)
        weave.roll(m, V(x*l, y*d, z), L*l*.9, r, np.clip(np.array([(.95, .80, .62), (.80, .68, .55), (1., .92, .78), (.9, .8, .7), (1., .84, .66)][k]), 0, 1), "", V(1, a, 0), 2.6, 2 if n else 0, seed+k, stock=pelt.PELT, row="dark" if k else "tan", fine=1.)
    a = V(-.44*l, -.36*d, .030)          # a brush of split reed
    works.pole(m, a+V(.20, .05, 0), a+V(.44, .11, 0), .011, DARK, sides=7)
    beasts.bone(m, [a, a+V(.10, .025, 0), a+V(.21, .053, 0)], [.034, .030, .020], REED, "bark", 10, step=.03, col=(.80, .60, .36))
    weave.lash(m, a+V(.17, .043, 0), (1, .25, 0), .026, 4, .005, 0, per=9, sides=3)
    heap = [(R.uniform(-.30, .36), R.uniform(-.30, .10)) for _ in range(4)]          # worked in four places, and everything lies thickest there
    at = lambda s: (lambda q: V((q[0]+R.gauss(0, s))*l, min(.24, max(-.44, q[1]+R.gauss(0, s)))*d, 0))(R.choice(heap))
    for k in range(22 if n else 7):          # awls, needles, scrapers, splinters of bone
        p, t, L = at(.13), R.uniform(0, 6.3), R.choice((.05, .07, .10, .13, .17))
        e = V(math.cos(t), math.sin(t), 0)
        r = L*R.uniform(.045, .085)
        beasts.bone(m, [p+Z*(r+.003)-e*L/2, p+Z*(r+.005)+V(-e[1], e[0], 0)*L*R.uniform(-.08, .08), p+Z*.006+e*L/2], [r, r*.8, .0012], BEAST, "bone" if k % 5 else "horn", 6, knob=(1.4 if k % 3 == 0 else None, None), step=L/4, col=np.array([1., .92, .78])*R.uniform(.55, .95), seed=k)
    for k in range(66 if n else 14):          # offcuts and scales
        p, r, t = at(.12), R.uniform(.007, .021), R.uniform(0, 6)
        q = R.choice((5, 6))
        tilt = R.uniform(-.25, .25)
        P = [p+V(r*R.uniform(.7, 1.1)*math.cos(t+i*2*math.pi/q), r*R.uniform(.5, 1.)*math.sin(t+i*2*math.pi/q), .006+.0004*(k % 9)+r*tilt*math.sin(t+i*2*math.pi/q)) for i in range(q)]
        scale = k % 3 == 0
        beasts.cutout(m, P, [.5+.3*math.sin(i) for i in range(q)], BEAST if scale else pelt.PELT, "bone" if scale else ("tan" if k % 2 else "dark"), np.clip(np.array([.92, .88, .78] if scale else [1., .9, .8])*R.uniform(.45, 1.), 0, 1), .0025, seed=k)
    c = V(.34*l, -.16*d, .008)          # a hank of sinew
    for k in range(4):
        craft.rope(m, [c+V((.040+.004*k)*math.cos(b), (.030+.003*k)*math.sin(b), .005*k+.003*math.sin(3*b+k)) for b in np.linspace(0, 6.1, 8)]+([c+V(.09, -.05, -.002), c+V(.15, -.02, -.002)] if k == 3 else []), .0034, REED, sides=3, tail=False, col=(.86, .72, .52))
    return m


def pegrail(w=.7, n=3, seed=0, sinkers=True):
    """A board of pegs on a wall, its pegs at z = 0, with lines made up on them and the leads that take them down."""
    m = Mesh()
    R = chance(("pegrail", seed))
    craft.member(m, (-w/2, -.018, 0), (w/2, -.018, 0), .10, .030, WOOD, "board1", up=(0, -1, 0), col=.75)
    for i in range(n):
        x = -w/2+w*(i+.5)/n
        r = R.uniform(.075, .105)
        m.add(hung_coil(r, 4+i % 2, R.uniform(.006, .009), np.array([.86, .72, .50])*R.uniform(.75, 1.05), seed+i), V(x, -.02, .0))
        if sinkers:
            q = V(x+.035, -.045, -r*2.5)
            craft.rope(m, [V(x+.02, -.05, -r*1.2), q], .004, REED, sides=4, tail=False)
            craft.turned(m, q, -Z, [(0, .006), (.012, .013), (.060, .021), (.080, .019), (.088, .003)], IRON, "plate", sides=9, col=(.62, .66, .72))
    return m


def sailboat(l=.46, seed=0, col=(.30, .62, .50)):
    """A child's boat built as a real one is, its keel along x at z = 0: five strakes lapped a side, a pale rubbing strake, a stem and a stern post, thwarts, a rudder, a mast with its shrouds and a yard with the sail furled on it. 1,500 triangles."""
    m = Mesh()
    N = 15
    S = np.linspace(-1, 1, N)
    B = lambda s: l*.165*(1-abs(s)**2.5)+.0015
    keel = lambda s: l*.014+l*.085*abs(s)**3.2
    sheer = lambda s: l*.185+l*.10*s*s
    def at(s, t, out=0.):          # t from the keel to the sheer
        a = t*1.45
        return V(s*l/2*(1+.07*t), (B(s)+out)*math.sin(a)/math.sin(1.45), keel(s)+(sheer(s)-keel(s))*(1-math.cos(a))/(1-math.cos(1.45)))
    c = np.asarray(col, float)
    for f in (-1, 1):
        for k in range(5):
            t0, t1 = k/5, (k+1)/5+.02
            own = np.array([1.05, .82, .96, .76, 1.])[k]
            G = np.array([[at(s, t0, .0034), at(s, (t0+t1)/2, .0026), at(s, t1, .0006)] for s in S])*(1, f, 1)
            C = np.array([.42, 1.1, .95])[None, :, None]*c*own*np.ones((N, 3, 3))
            if k == 4:
                C = np.array([.5, 1., 1.])[None, :, None]*np.array([.95, .40, .22])*np.ones((N, 3, 3))
            v = WOOD.v("beam0", np.linspace(.1+.16*k, .22+.16*k, 3))
            m.grid(WOOD.mat, G, np.stack(np.broadcast_arrays((S*l/2)[:, None], np.asarray(v)[None]), -1), C, True, flip=f < 0)
        I = np.array([[at(s, t, -.004)+Z*.003 for t in (0, .35, .7, 1.)] for s in S])*(1, f, 1)
        m.grid(WOOD.mat, I, np.stack(np.broadcast_arrays((S*l/2)[:, None], np.asarray(WOOD.v("beam1", np.linspace(.1, .9, 4)))[None]), -1), np.array([.5, .7, .9, 1.])[None, :, None]*np.array([.92, .66, .42])*np.ones((N, 4, 3)), True, flip=f > 0)
        craft.rope(m, [at(s, 1., .002)*(1, f, 1) for s in S], l*.013, WOOD, "beam0", sides=6, tail=False, col=(1.25, .96, .62))
    for e in (-1, 1):          # stem and stern
        craft.rope(m, [V(e*l*.40, 0, keel(.8)*.9), V(e*l*.49, 0, keel(1)), V(e*l*.535, 0, sheer(1)*.75), V(e*l*.55, 0, sheer(1)*1.14)], l*.016, WOOD, "beam0", sides=6, tail=False, col=(1.1, .84, .54))
    craft.rope(m, [V(-l*.42, 0, keel(.84)-.002), V(0, 0, l*.006), V(l*.42, 0, keel(.84)-.002)], l*.012, WOOD, "beam0", sides=5, tail=False, col=.7)
    craft.member(m, (-l*.56, 0, l*.05), (-l*.57, 0, l*.27), l*.016, l*.075, WOOD, "board1", arris=0, up=(1, 0, 0), col=(.95, .72, .46))
    craft.rope(m, [V(-l*.565, 0, l*.285), V(-l*.40, .012*l, l*.33)], l*.010, WOOD, "beam0", sides=5, tail=False, col=(1.1, .84, .54))
    for x in (-.24, .0, .24):
        craft.member(m, (x*l, -B(x*2)*.93, l*.150), (x*l, B(x*2)*.93, l*.150), l*.070, l*.016, WOOD, "board1", arris=0, col=(1.1, .84, .56))
    h = l*.98
    works.pole(m, (.07*l, 0, l*.03), (.06*l, 0, h), l*.0155, WOOD, sides=7, taper=.6, col=np.array([1.15, .9, .6]))
    craft.turned(m, V(.06*l, 0, h), Z, [(0, l*.016), (l*.02, l*.018), (l*.035, l*.002)], WOOD, "end", sides=6, col=(.95, .4, .22))
    yard = [V(-.26*l, -.05*l, h*.70), V(.06*l, -.02*l, h*.80), V(.36*l, .02*l, h*.88)]
    craft.rope(m, yard, l*.011, WOOD, "beam0", sides=6, tail=False, col=(1.1, .84, .54))
    F = [yard[0]*(1-t)+yard[2]*t-Z*l*(.030+.018*math.sin(math.pi*t)) for t in np.linspace(.04, .96, 9)]
    for a, b, r in zip(F, F[1:], (.020, .027, .031, .028, .032, .029, .025, .018)):          # the sail, rolled and tied
        craft.rope(m, [a, (a+b)/2, b], l*r, YARN, "sacking", sides=7, tail=False, col=(1.15, .98, .72))
    for t in (.16, .39, .62, .84):
        craft.coils(m, yard[0]*(1-t)+yard[2]*t-Z*l*.02, l*.036, 2, REED, .0022, 6, .8, t)
    for p in (V(-.50*l, 0, l*.27), V(.53*l, 0, l*.28), V(-.06*l, B(-.12), l*.19), V(-.06*l, -B(-.12), l*.19), V(.18*l, B(.36), l*.20), V(.18*l, -B(.36), l*.20)):
        craft.rope(m, [p, V(.06*l, 0, h*.93)], .0021, REED, sides=3, tail=False, col=.9)
    # A toy the player can pick up. The flat keel keeps it upright at rest.
    m.hull([V(x*l,y*l,z*l) for x,w,z in ((-.34,.049,0),(.34,.049,0),(-.52,.02,.21),
                                         (0,.166,.18),(.52,.02,.21)) for y in (-w,w)])
    m.solid((.06*l,0,.57*l),(.034*l,.034*l,.83*l))
    return m


def modelboat(l=.34, seed=0, col=(.36, .66, .52)):
    """A child's boat, its keel along x at z = 0: planked, painted, pointed at both ends, a thwart and a mast in it."""
    m = Mesh()
    S, A = np.linspace(-1, 1, 15), np.linspace(-1, 1, 11)
    B = lambda s: l*.15*(1-abs(s)**2.6)
    G = np.array([[V(s*l/2*(1+.05*abs(a)), B(s)*math.sin(a*1.45), l*.008+l*.055*abs(s)**3+(l*.17+l*.09*s*s)*(1-math.cos(a*1.45))) for a in A] for s in S])
    v = WOOD.v("beam0", np.linspace(.05, .95, 11))
    uv = np.stack(np.broadcast_arrays((S*l/2)[:, None], np.asarray(v)[None]), -1)
    tone = np.array([1. if abs(a) < .85 else 2.2 for a in A])[None, :, None]*np.asarray(col, float)
    m.grid(WOOD.mat, G, uv, np.clip(tone*np.ones(G.shape), 0, 1), True, flip=True)
    m.grid(WOOD.mat, G*(1, .93, 1)+V(0, 0, .004), uv, np.array([.80, .56, .36])*np.ones(3), True)
    for e in (0, -1):
        craft.rope(m, list(G[:, e]), .004, WOOD, "beam0", sides=5, tail=False, col=(.92, .74, .50))
    for x in (-.18, .16):
        craft.member(m, (x*l, -l*.12, l*.13), (x*l, l*.12, l*.13), l*.07, .006, WOOD, "board1", arris=0)
    works.pole(m, (.10*l, 0, l*.03), (.10*l, 0, l*.52), .004, WOOD, sides=6)
    craft.rope(m, [V(-.42*l, 0, l*.26), V(.10*l, 0, l*.50), V(.46*l, 0, l*.28)], .0018, REED, sides=3, tail=False)
    return m


def knots(L=.45, n=3, seed=0):
    """Knotted cords on a peg at z = 0: what a naheesh counts storms on, with teeth and small bones tied in."""
    m = Mesh()
    R = chance(("knots", seed))
    craft.turned(m, (0, 0, 0), (0, -1, .15), [(0, .012), (.07, .010), (.075, .003)], WOOD, "beam0", sides=7)
    for k in range(n):
        x, l = (k-(n-1)/2)*.040, L*R.uniform(.65, 1.05)
        P = [V(x*.3, -.05, 0)]+[V(x*(1+.5*t)+.010*math.sin(7*t+k), -.035-.010*math.sin(5*t+k), -l*t) for t in np.linspace(.12, 1, 7)]
        craft.rope(m, P, .0055, REED, sides=4, tail=False, col=.95)
        for t in np.arange(.22, .98, .17):
            weave.knot(m, V(*[np.interp(t, np.linspace(.12, 1, 7), [q[i] for q in P[1:]]) for i in range(3)]), .013, REED, seed+k)
        for t in (.40, .72, 1.)[k % 2:]:
            q = V(*[np.interp(t, np.linspace(.12, 1, 7), [q[i] for q in P[1:]]) for i in range(3)])
            e = V(R.choice((-1, 1))*.7, -.2, -.7)
            beasts.bone(m, [q, q+e*.035, q+e*.062], [.007, .006, .001 if k % 2 else .006], BEAST, "bone", 6, knob=(1.2, None if k % 2 else 1.4), step=.012, col=.95)
    return m


def patch(w=.34, h=.30, col=(.8, .56, .38), row="tan", seed=0):
    """A mend on a wall of hide, its middle at z = 0 and the wall at y = 0: a piece of old leather laid over the hole, cut by eye, its edge drawn in at every stitch, puckered between them."""
    m = Mesh()
    k = 2*math.pi
    row = row if row in pelt.ROWS else "tan"
    n = round(2*(w+h)/.060)
    R = chance(("patch", seed))
    q_ = [R.uniform(0, 6) for _ in range(5)]

    def edge(a, q):
        b = 1/max(abs(math.cos(a)), abs(math.sin(a)))**.72*(1+.07*math.sin(3*a+q_[0])+.05*math.sin(5*a+q_[1]))
        b *= 1-.030*q**6*(.5+.5*math.cos(n*a))
        x, z = w/2*b*q*math.cos(a), h/2*b*q*math.sin(a)
        bump = .006*math.sin(13*x/w+q_[2]+3*z/h)*math.sin(9*z/h+q_[3])+.005*math.cos(n*a)*q**4
        return V(x, -.016-bump*(1-q**12)+.013*max(0, q-.86)/.14, z)
    weave.disc(m, edge, pelt.PELT, row, lambda a, q: np.clip(np.asarray(col, float)*(1-.55*max(0, q-.80)/.20)*(.84+.16*math.sin(5*a+6*q+q_[4])+.10*math.cos(n*a)*q**3), 0, 1), 15, out=(0, -1, 0))
    for i in range(n):          # each a short bar of sinew over the edge, a little askew
        a = k*(i+.5)/n
        j = R.uniform(-.5, .9)*.06
        p0, p1 = edge(a-j, .87), edge(a+j, 1.0)
        out_ = unit(p1*(1, 0, 1))
        craft.rope(m, [p0+V(0, .004, 0), p0+(p1-p0)*.5+V(0, -.010, 0), p1+out_*.020+V(0, .008, 0)], .0048, REED, sides=4, tail=False, col=np.array([.66, .54, .38])*R.uniform(.7, 1.1))
    return m


def paintedpot(r=.17, h=.38, seed=0):
    """A water jar of red clay painted with white rings and a wave: one of the house's own, too big to carry."""
    m = Mesh()
    pr = [(0, r*.50), (h*.04, r*.58), (h*.20, r*.86), (h*.38, r*1.0), (h*.52, r*1.01), (h*.68, r*.90), (h*.80, r*.70), (h*.86, r*.62), (h*.92, r*.63), (h*.97, r*.72), (h, r*.74), (h*.99, r*.62), (h*.85, r*.54)]
    craft.turned(m, (0, 0, 0), Z, pr, GOODS, "sack", sides=26, col=(.78, .40, .24), cap=False)
    craft.turned(m, (0, 0, h*.84), Z, [(0, r*.55), (.002, .002)], DARK, "beam0", sides=12, col=.10)
    R_ = lambda z: np.interp(z/h, [q[0]/h for q in pr[:11]], [q[1] for q in pr[:11]])
    A = np.linspace(0, 2*math.pi, 49)

    def ring(z, w, wave=0., k=9):
        for a, b in zip(A, A[1:]):
            P = [V(math.cos(q), math.sin(q), 0)*R_(z+wave*math.sin(k*q))+Z*(z+wave*math.sin(k*q)) for q in (a, b)]
            c = (a+b)/2
            weave.ink(m, P, w*(1+.18*math.sin(5*c+seed)), STONE, "all", np.array([.88, .82, .68])*(.86+.14*math.sin(7*c+z*40)), V(math.cos(c), math.sin(c), 0)*.0035)
    ring(h*.72, .007)
    ring(h*.67, .004)
    ring(h*.55, .008, .020)
    ring(h*.42, .005)
    ring(h*.38, .008)
    m.solid((0, 0, h/2), (r*2, r*2, h))
    return m


def sparkjar(r=.12, h=.26, seed=0):
    """A jar of thick dull glass with splinters of struck bone in it: dark glass, and the forks of blue light that creep about inside it and stand out of its mouth."""
    m = Mesh()
    R = chance(("sparkjar", seed))
    pr = [(0, r*.62), (h*.05, r*.80), (h*.22, r*1.0), (h*.50, r*.98), (h*.70, r*.78), (h*.80, r*.60), (h*.90, r*.60), (h*.97, r*.70), (h, r*.68), (h*.96, r*.56), (h*.80, r*.50)]
    n = 26
    A = np.linspace(0, 2*math.pi, n+1)
    zs = np.array([0, .03, .08, .16, .26, .38, .50, .60, .70, .76, .80, .86, .90, .94, .97, 1., .97, .80])*h
    rs = np.r_[np.interp(zs[:16], [q[0] for q in pr[:9]], [q[1] for q in pr[:9]]), r*.56, r*.50]
    G = np.array([[V(math.cos(a), math.sin(a), 0)*q*(1+.012*math.sin(3*a+z*40)+.008*math.sin(7*a-z*60))+Z*z for a in A] for z, q in zip(zs, rs)])
    glow = np.exp(-((zs/h-.30)/.22)**2)          # the light stands in its belly; its shoulder and its foot are only glass
    tone = (.10+.50*glow)[:, None]*(1+.35*np.sin(3*A+seed+zs[:, None]*25)*np.sin(5*A-zs[:, None]*40))
    tone[13:16] += .30
    c = tone[..., None]*np.array([.40, .74, .88])
    m.grid(STONE.mat, G, np.stack(np.broadcast_arrays(.1+r*A[None]/4, (.02+.05*zs/h)[:, None]), -1), np.clip(c, .02, 1), True)
    R_ = lambda z: np.interp(z/h, [q[0]/h for q in pr[:9]], [q[1] for q in pr[:9]])

    def fork(a, z, n_, t, way=1):
        P = []
        for i in range(n_):
            P.append(V(math.cos(a), math.sin(a), 0)*(R_(z)+.0015)+Z*z)
            a, z = a+R.uniform(-.42, .42), min(h*.78, max(h*.06, z+way*h*R.uniform(.05, .11)))
        craft.rope(m, P, t, CHARGE, "all", sides=3, tail=False, col=np.array([.42, .74, 1.]))
        return P
    for k in range(8):          # through the glass: each creeps up and splits
        a, z = k*.785+R.uniform(-.2, .2), h*R.uniform(.10, .22)
        fork(a, z, 6, .0024)
        fork(a+.12, z+h*.16, 3, .0015)
        fork(a-.20, z+h*.22, 3, .0013, -1)
    for k in range(7):          # and out of its mouth
        a = k*2.4
        e = V(math.cos(a), math.sin(a), 0)
        f = V(-e[1], e[0], 0)*r*R.uniform(-.2, .2)
        beasts.bone(m, [e*r*.2+Z*h*.7, e*r*.42+f*.5+Z*h*1.05, e*r*R.uniform(.5, .8)+f+Z*h*R.uniform(1.2, 1.42)], [.007, .006, .001], BEAST, "bone", 6, step=.03, col=(.50, .62, .72))
        craft.rope(m, [e*r*.48+Z*h*1.02, e*r*.56+V(.004, .003, h*1.14), e*r*.66+Z*h*1.26], .0022, CHARGE, "all", sides=3, tail=False, col=np.array([.42, .74, 1.]))
    craft.bind(m, (0, 0, h*.85), Z, r*.60, 3, REED, .006, sides=12, col=.7)
    m.solid((0, 0, h/2), (r*2, r*2, h))
    return m


def woodstack(w=.42, long=.40, rows=3, seed=0):
    """Split firewood stacked along y against a wall at the back, its ends to be seen from -y, and kindling before it."""
    m = Mesh()
    R = chance(("woodstack", seed))
    z = 0.
    for j in range(rows):
        n = max(1, round(w/.115)-j)
        r = 0
        for i in range(n):
            r = R.uniform(.046, .060)
            x = (i-(n-1)/2)*.112+R.uniform(-.008, .008)
            t, q = R.uniform(-.05, .05), R.uniform(-.03, .03)
            weave.billet(m, V(x-t*long/2, -long/2+q, z+.050), V(x+t*long/2, long/2+q, z+.050+R.uniform(-.006, .006)), r, seed*9+j*7+i)
        z += .088
    for i in range(11):
        a, L = R.uniform(-1.2, 1.2), R.uniform(.12, .26)
        p = V(R.uniform(-w*.6, w*.5), -long/2-R.uniform(.08, .24), .010+.008*(i % 3))
        e = V(math.cos(a), math.sin(a)*.6, 0)*L/2
        works.pole(m, p-e, p+e+Z*.004, R.uniform(.005, .009), WOOD, sides=5, seed=i, col=R.uniform(.6, .95))
    m.solid((0, 0, z/2), (w, long, z))
    return m


def fireirons(h=.62, seed=0, stout=1., col=1.):
    """A shovel and tongs that hang from a hook at z = 0, their backs to a wall at y = 0. stout: how much thicker its bars are, and its blade deeper."""
    m = Mesh()
    craft.rope(m, [V(-.09, -.01, 0), V(.09, -.01, 0)], .010*stout, IRON, "bar", sides=8 if stout > 1 else 6, tail=False, col=.6*col)
    for s in (-1, 1):
        craft.rope(m, [V(s*.05, -.01, 0), V(s*.05, -.045, -.004), V(s*.05, -.045, .022)], .008*stout, IRON, "bar", sides=8 if stout > 1 else 5, tail=False, col=.6*col)
    x = -.05
    craft.rope(m, [V(x+.018*math.sin(a), -.036, -.004+.022*math.cos(a)) for a in np.linspace(0, 2*math.pi, 9)], .006*stout, IRON, "bar", sides=8 if stout > 1 else 5, tail=False, col=.6*col)
    craft.rope(m, [V(x, -.036, -.026), V(x, -.034, -h*.5), V(x, -.040, -h*.76)], .0092*stout, IRON, "bar", sides=8 if stout > 1 else 6, tail=False, col=.62*col)
    U, T = np.linspace(-1, 1, 7), np.linspace(0, 1, 5)
    G = np.array([[V(x+u*(.040+.016*t)*stout*(1 if t < .9 else .94), -.034-.026*(2*stout-1)*(1-abs(u)**2.2)*(1-.4*t), -h*.74-.17*h/.62*t-.010*(1-u*u)*(t > .9)) for u in U] for t in T])
    for f in (1, -1):
        m.grid(IRON.mat, G+V(0, -.002*f, 0), np.stack([G[..., 0], np.asarray(IRON.v("plate", .5))+G[..., 2]*.1], -1), (1.1 if f > 0 else .45)*(1+.5*(col-1)), True, flip=f > 0)
    for s in (-1, 1):          # the tongs
        craft.rope(m, [V(.05+.004*s, -.036, .004), V(.05+s*.020, -.036, -h*.12), V(.05+s*.024, -.036, -h*.62), V(.05+s*.010, -.036, -h*.86), V(.05+s*.014, -.036, -h*.90)], .0080*stout, IRON, "bar", sides=8 if stout > 1 else 6, tail=False, col=.62*col)
    return m


def openbox(w=.80, d=.42, h=.32, seed=0, rows=(("indigo", .62), ("sack", .55))):
    """A box of old boards without its lid, folded cloth in it. Its back to +y."""
    m = Mesh()
    for k in range(2):
        z = h*(k+.5)/2
        for a, b in (((-w/2, -d/2), (w/2, -d/2)), ((w/2, d/2), (-w/2, d/2)), ((-w/2, d/2), (-w/2, -d/2)), ((w/2, -d/2), (w/2, d/2))):
            craft.member(m, (*a, z), (*b, z), h/2-.006, .024, WOOD, "board%d" % ((k*2+seed) % 4), arris=.004, up=(b[1]-a[1], a[0]-b[0], 0), col=.62+.12*k, seed=seed+k)
    for x in (-1, 1):
        for y in (-1, 1):
            craft.member(m, (x*(w/2-.02), y*(d/2-.02), 0), (x*(w/2-.02), y*(d/2-.02), h+.012), .045, .045, WOOD, "beam1", col=.6, seed=x+2*y)
    m.box("SrDark", (0, 0, .01), (w-.04, d-.04, .05), col=.2)
    n = len(rows)
    for i, (row, c) in enumerate(rows):
        m.add(fold((w-.12)/n, d-.10, h*.55, row, c, 3, seed+i), V((i-(n-1)/2)*(w-.09)/n, 0, h*.32), (-1)**i*.04)
    m.solid((0, 0, h/2), (w, d, h))
    return m


def globes(n=2, r=.15, drop=.35, seed=0, gap=.5):
    """Net-makers' floats of green and blue glass on their cords along x, z = 0 where the cords are tied."""
    m = Mesh()
    R = chance(("globes", seed))
    for k in range(n):
        p = V((k-(n-1)/2)*gap, R.uniform(-.06, .06), 0)
        q = p-Z*drop*R.uniform(.7, 1.3)
        craft.rope(m, [p, q], .007, REED, sides=4, tail=False)
        glassball(m, q, r*R.uniform(.86, 1.1), [(.40, .95, .70), (.45, .85, .95), (.55, .95, .60)][(k+seed) % 3])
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
        craft.rope(m, P, .0030, SPARK, "all", sides=3, tail=False, col=np.array([.26, .56, 1.]))
    return m


def scatter(l=.60, d=.45, n=130, seed=0):
    """Small work left where it fell on a bench, its top at z = 0: scales in drifts, chips of bone, beads, snips of thong, parings that curl."""
    m = Mesh()
    R = chance(("scatter", seed))
    heap = [(R.uniform(-.36, .36)*l, R.uniform(-.34, .34)*d, R.uniform(.035, .085)) for _ in range(6)]
    for k in range(n):
        x, y, s = R.choice(heap)
        p = V(min(.49*l, max(-.49*l, x+R.gauss(0, s))), min(.49*d, max(-.49*d, y+R.gauss(0, s*.8))), 0)
        r, t = R.uniform(.006, .017), R.uniform(0, 6.3)
        u, w = V(math.cos(t), math.sin(t), 0), V(-math.sin(t), math.cos(t), 0)
        kind = k % 10
        if kind < 6:          # a scale: a curved leaf with a keel
            c = np.array(R.choice([(.62, .58, .48), (.34, .32, .28), (.72, .66, .52), (.30, .24, .18)]))*R.uniform(.7, 1.2)
            z = R.uniform(.002, .012)
            q = [p-u*r+Z*.002, p-w*r*.6+Z*(z*.5+.002), p+u*r*1.1+Z*.003, p+w*r*.6+Z*(z*.5+.002)]
            top = p+Z*(z+.004)
            for i in range(4):
                m.tris(BEAST.mat, [q[i], q[(i+1) % 4], top], [(.1, float(BEAST.v("bone", .3))), (.11, float(BEAST.v("bone", .35))), (.105, float(BEAST.v("bone", .4)))], np.clip(c*(1.15 if i % 2 else .8), 0, 1))
        elif kind < 8:
            beasts.bone(m, [p-u*r*1.6+Z*.005, p+u*r*1.8+Z*.004], [.0042, .0022], BEAST, "bone", 5, knob=(1.5, None), step=.02, col=np.array([1., .92, .78])*R.uniform(.55, .95), seed=k)
        else:
            craft.rope(m, [p+u*r*1.6*math.sin(b)+w*(b-1.5)*r*.8+Z*(.004+.004*math.sin(2*b)) for b in np.linspace(0, 3.4, 6)], .0026, pelt.PELT, "tan" if kind == 8 else "dark", sides=3, tail=False, col=(.9, .76, .6))
    return m


def broken(m, at, r=.25, seed=0):
    """A round shield that an axe went through, hung up in its two halves: stained boards in an iron rim, a cross of iron bands, a boss cut in two. Its middle is `at`, it faces -y."""
    at = np.asarray(at, float)
    R = chance(("broken", seed))
    n = 24
    Zs = np.sin(np.linspace(-math.pi/2, math.pi/2, n+1))*.998
    jag = np.interp(Zs, np.linspace(-1, 1, 12), [R.uniform(-.09, .09) for _ in range(12)])+.05*np.sin(Zs*2)
    gap = np.interp(Zs, [-1, -.5, 0, 1], [.05, .085, .035, .15])
    face = lambda x, z, up=0.: at+V(x*r, -.045*(1-min(1., x*x+z*z))-up, z*r)
    for s in (-1, 1):
        tilt = lambda p, s=s: p+V(s*.006, 0, -.012*(s > 0))
        inner = jag+s*gap/2
        outer = s*np.sqrt(np.maximum(0, 1-Zs**2))
        keep = np.abs(outer) > .0
        T = np.linspace(0, 1, 9)
        X = inner[:, None]*(1-T)[None]+np.where(s*outer > s*inner, outer, inner)[:, None]*T[None]
        P = np.array([[tilt(face(x, z)) for x in row_] for row_, z in zip(X, Zs)])
        plank = np.abs(((X+.03)*3.2) % 1-.5)*2          # boards on end, dark between
        c = (.72+.16*np.sin(np.floor((X+.03)*3.2)*2.7))*(1-.75*np.exp(-((1-plank)/.10)**2))*(1-.35*T[None]**4)
        c[:, 0] *= .55
        uv = np.stack([Zs[:, None]*r/WOOD.metres*np.ones_like(X)+.3, np.asarray(WOOD.v("board0", np.clip(.5+X*.46, .03, .97)))], -1)
        fl = bool(np.cross(P[n//2, 5]-P[n//2, 4], P[n//2+1, 4]-P[n//2, 4])[1] > 0)
        m.grid(WOOD.mat, P, uv, np.clip(c[..., None]*np.array([.44, .27, .20]), 0, 1), True, flip=fl)
        m.grid(WOOD.mat, P+V(0, .014, 0), uv, np.clip(c[..., None]*.20, 0, 1), True, flip=not fl)

        def band(pts, wide, up, tone=.50):          # a strip of iron laid on it along points of the face
            pts = np.asarray(pts, float)
            d = np.gradient(pts, axis=0)
            d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
            o = np.c_[-d[:, 1], d[:, 0]]*wide/2
            B_ = np.array([[tilt(face(*(p+o_*k), u)) for k, u in ((-1, 0), (-.8, up), (.8, up), (1, 0))] for p, o_ in zip(pts, o)])
            run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]*r/IRON.metres
            v = np.asarray(IRON.v("strap", np.array([.05, .2, .8, .95])))
            f_ = bool(np.cross(B_[1, 1]-B_[1, 2], B_[2, 1]-B_[1, 1])[1] < 0)
            worn = np.array([R.uniform(.75, 1.15) for _ in pts])
            m.grid(IRON.mat, B_, np.stack(np.broadcast_arrays(run[:, None]+.1, v[None]), -1), np.clip(tone*worn[:, None, None]*np.ones((1, 4, 3)), 0, 1), True, flip=f_)
        a0, a1 = math.atan2(Zs[1], inner[1]), math.atan2(Zs[-2], inner[-2])
        arc = np.linspace(a0, a1, 18) if s > 0 else np.linspace(a1, a0+2*math.pi, 18)
        band([(.955*math.cos(a), .955*math.sin(a)) for a in arc], .11, .010)
        x0 = jag[n//2]+s*.05
        band([(x, .0) for x in np.linspace(x0, s*.90, 5)], .12, .008, .44)
        if s < 0:
            band([(min(-.07, float(np.interp(z, Zs, inner))-.065), z) for z in np.linspace(.25, .90, 6)], .11, .008, .44)
        else:
            band([(max(.07, float(np.interp(z, Zs, inner))+.065), z) for z in np.linspace(-.90, -.25, 6)], .11, .008, .44)
        q = np.linspace(0, 1, 6)
        A = np.linspace(math.pi/2, 3*math.pi/2, 13) if s < 0 else np.linspace(-math.pi/2, math.pi/2, 13)
        D = np.array([[tilt(face(jag[n//2]*.5+s*.018+.27*k*math.cos(a), .27*k*math.sin(a), .004+.050*math.sqrt(max(0, 1-(k/.80)**2)) if k < .80 else .006*(k < .95))) for a in A] for k in q])
        v = np.asarray(IRON.v("plate", .2+.25*q))
        f_ = bool(np.cross(D[3, 6]-D[3, 7], D[4, 6]-D[3, 6])[1] < 0)
        m.grid(IRON.mat, D, np.stack(np.broadcast_arrays((A*.05)[None]+.2, v[:, None]), -1), np.clip(np.array([.60, .60, .58, .52, .36, .50])[:, None, None]*np.ones((1, 13, 3)), 0, 1), True, flip=f_)


def helmet(m, p, r=.10, col=.6):
    """A beaten soldier's helmet hung by its crown at p, looking at -y: a raised bowl with a ridge over it and a band, a nose guard, holes for the eyes, two cheek plates that hang open. It is riveted shut on its cord: a trophy, not a thing to wear."""
    p = np.asarray(p, float)
    n = 28
    A = np.linspace(0, 2*math.pi, n+1)
    prof = [(0, .02), (.05, .34), (.16, .62), (.34, .86), (.60, 1.0), (.86, 1.04), (.88, 1.10), (1.0, 1.10), (1.02, 1.04), (1.42, 1.02)]
    G, C = [], []
    for z, q in prof:
        g, c = [], []
        for a in A:
            front = math.atan2(math.sin(a+math.pi/2), math.cos(a+math.pi/2))
            zz = z-(.42*max(0, 1-abs(front)/1.15)**.5*.9 if z > 1.1 and abs(front) < 1.15 else 0)          # open at the face
            k = q*(1+.05*math.exp(-(front/.10)**2)*(z < .88)+.012*math.sin(5*a+9*z))
            g.append(p+V(r*.90*k*math.cos(a), r*1.06*k*math.sin(a), -r*zz*1.15))
            c.append((.62 if .86 < z < 1.01 else 1.-.25*z)*(.85+.15*math.sin(4*a+5*z)*math.sin(7*a-3*z)))
        G.append(g)
        C.append(c)
    G, C = np.array(G), np.array(C)[..., None]*np.array([1., .97, .90])*col
    for f, k in ((1, 1.), (-1, .22)):
        beasts.skin(m, G*(1, 1, 1), IRON, "plate", out=lambda v, f=f: f*(v-p+V(0, 0, r*.6)), tone=np.clip(C*k, 0, 1))
    craft.member(m, p+V(0, -r*1.10, -r*.95), p+V(0, -r*1.13, -r*1.72), .020, .006, IRON, "strap", up=(0, -1, 0), arris=0, col=col)
    for s in (-1, 1):          # a brow over each eye, and the cheek plates
        craft.rope(m, [p+V(s*r*.10, -r*1.14, -r*1.18), p+V(s*r*.48, -r*1.02, -r*1.10), p+V(s*r*.84, -r*.60, -r*1.18)], .0055, IRON, "bar", sides=5, tail=False, col=col*1.2)
        P = np.array([[p+V(s*r*(.96-.05*j-.20*u), -r*(.42+.14*j-.0*u)*(1-.10*u), -r*(1.40+.95*u+.10*j*(1-u))) for j in range(4)] for u in (0, .35, .7, 1.)])
        for f in (1, -1):
            beasts.skin(m, P, IRON, "plate", out=(s*f, -.4*f, 0), tone=col*(1. if f > 0 else .3))
        for k in range(5):
            weave.lump(m, p+V(r*1.0*math.cos(-math.pi/2+s*(k*.3+.1)), r*1.17*math.sin(-math.pi/2+s*(k*.3+.1)), -r*1.08), .0042, IRON, "bar", (col*1.3,)*3, k, 5, 4, .7, .0)

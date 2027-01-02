"""What makes a woven house somebody's: bedding thrown back, a rail of gear, a catch hung to dry, nets in swags, masks, a raft half painted, waste shell in a heap,
loose reed underfoot. All of it is fast to the house; what a player takes lies beside it as goods. Pieces that hang have their top at z = 0, the rest stand on it.

    m.add(L.blanket(P, 1.9, .84, .36, "teal"), at, yaw)        # over a berth of the same length, breadth and height
    m.add(L.pegs(P, 1.8, ("coil", "bag", "teeth")), at, yaw)   # along x, against a wall behind +y
    L.line(m, P, a, b, "fish")                                  # from a to b, sagging
    L.swag(m, P, a, b)                                          # a net with its floats, hung in two points
    L.litter(m, P, n, where, seed)                              # loose reed; where(g) gives a point
"""
import math
from pathlib import Path

import numpy as np

from fittings import _pole, _tie, creel
from lite import basketry, beasts, cover, craft, drape, netting, sculpt, wares, works
from lite.mesh import Mesh

unit, TAU = craft.unit, math.tau
Z = np.array([0, 0, 1.])
from things import CANE, hang  # noqa: E402

CLOTHS = dict(teal=(.17, .34, 1.15), red=(.62, .20, .20), ochre=(.95, .60, .30), bark=(.52, .48, .56))      # dyes over one plain cloth: indigo, madder, bark, and undyed


MADE = str(Path(__file__).resolve().parent/"made")


def V(*q): return np.array(q, float)


def spin(a): return V(math.cos(a), math.sin(a), 0)


def _cell(name):
    """A cell of sheets/soft.py as a map (across 0..1, down 0..1) to the sheet's own u, v."""
    from sheets.soft import CELLS
    u0, v0, u1, v1 = CELLS[name]
    return lambda a, b: (u0+(u1-u0)*(.004+.992*a), 1-(v0+(v1-v0)*(.002+.996*b)))


DYES = dict(red=((.30, .085, .06), (.52, .38, .20)), teal=((.075, .125, .165), (.42, .34, .22)), ochre=((.46, .28, .10), (.22, .08, .06)), bark=((.34, .26, .19), (.66, .54, .38)))          # a blanket's wool and its stripes, over the pale weave


def blanket(P, l=1.9, w=.84, h=.36, row="teal", seed=0, long=.58, over=.30, tone=None):
    """A wool blanket as its sleeper left it: shoved into ridges that run slantwise over the berth, bunched at its head, one corner trailing, its fringe hanging down the front.
    The berth's head is at -x, its front at -y. 1,700 triangles."""
    m, g = Mesh(), np.random.default_rng(seed+19)
    dye, band = (np.asarray(c)*(1. if tone is None else .72) for c in DYES[row])
    over = min(over, h-.06)                                  # it hangs, and never lies on the floor
    L_, run, top = l*(long+.05), w-.08+over, h+.056
    n, k = 38, 20                                           # along the berth from its head end, and from the wall to the fringe
    stripes = ((.10, .15), (.18, .20), (.24, .29), (.52, .535), (.56, .60), (.625, .64), (.90, .915), (.94, .98))
    A, B = np.linspace(0, 1, n+1), np.linspace(0, 1, k+1)
    X, S_ = np.meshgrid(A*L_, B*run)
    H = np.zeros_like(X)
    for i in range(13):                                     # each ridge starts, runs and dies; the tight ones are at its head
        a = g.normal(.95, .42)*(1 if g.random() < .7 else -1)
        f = g.random()**1.7
        px, py, r_, wide = f*L_, g.uniform(.1, .95)*run, g.uniform(.22, .60), g.uniform(.030, .060)
        t, d = (X-px)*math.cos(a)+(S_-py)*math.sin(a), -(X-px)*math.sin(a)+(S_-py)*math.cos(a)
        d = d+.05*np.sin(t*7+i)
        H += g.uniform(.030, .066)*(1.15-.6*f)*np.exp(-(t/r_)**4)*np.where(d > 0, np.exp(-(d/wide)**2), np.exp(-(d/(wide*2.1))**2))
    H += .020*np.exp(-((X/L_)/.10)**2)*(1+np.sin(S_*19+seed))+.006*np.sin(X*11+S_*7+seed)
    H = np.minimum(H, .105)
    edge = .15*np.sin(S_/run*2.6+g.uniform(0, 6))+.05*np.sin(S_/run*8+g.uniform(0, 6))
    x = l/2-.03-L_+X+edge*(1-X/L_)**1.5+.035*np.sin(S_*9+seed)*(X/L_)**3
    bend = w-.08
    over_ = np.maximum(S_-bend, 0)
    y = np.where(S_ < bend, w/2-.05-S_, -w/2+.03-.055*(1-np.exp(-over_/.03))-.35*H*np.minimum(1, over_/.06)-.020*np.sin(x*13+seed)*np.minimum(1, over_/.12))
    z = np.where(S_ < bend, top+H, top+H*np.exp(-over_/.05)-np.maximum(0, over_-.012)*(1+.10*np.sin(x*4+seed)))
    G = np.stack([x, y, z], -1)
    tint = np.broadcast_to(dye, (n+1, 3)).copy()
    for a, b in stripes:
        tint[(A*L_ > L_-b) & (A*L_ < L_-a)] = band
    worn = 1+.14*np.sin(X*5+1.3*np.sin(S_*6+seed))*np.sin(S_*8+seed)
    drape._paint(m, G, P.weave, "wool", np.clip(tint[None]*worn[..., None], 0, 1), Z, np.where(S_ < bend, 1., .84))
    drape._fray(m, G[-1], -Z, P.weave, dye*.95, g, .06, out=V(0, -1, 0))
    # its head end turned back on itself by a hand and a half: the paler underside, a thick rolled fold, the fringe lying on the wool
    s_ = np.array([0, .25, .55, .85, 1.])*.24/L_*n
    U_ = np.array([[[np.interp(min(q, n), np.arange(n+1), G[i, :, c]) for c in range(3)] for q in s_*(1+.18*math.sin(i*.9+seed))] for i in range(k+1)])
    up_ = np.cross(np.gradient(U_, axis=1), np.gradient(U_, axis=0))
    up_ = up_/np.maximum(np.linalg.norm(up_, axis=-1, keepdims=True), 1e-9)
    up_ = up_*np.where(up_[..., 2:] + .35*-up_[..., 1:2] < 0, -1, 1)
    U_ = U_+up_*(np.array([.022, .034, .026, .018, .012])[None, :, None]+.006*np.sin(np.arange(k+1)*1.7+seed)[:, None, None])
    U_[:, 0] = G[:, 0]+(U_[:, 0]-G[:, 0])*.4-(G[:, 1]-G[:, 0])*.4
    drape._paint(m, U_, P.weave, "wool", np.clip(np.broadcast_to(dye*.45+np.asarray(band)*.55, U_.shape)*(1+.12*np.sin(np.arange(k+1)*.8)[:, None, None]), 0, 1), Z, np.array([.55, 1., 1.05, 1., .9]))
    e_ = U_[:, -1]-U_[:, -2]
    drape._fray(m, U_[:, -1], e_/np.linalg.norm(e_, axis=1)[:, None], P.weave, dye*.9, g, .05, out=Z)
    return m


def skin_outline(w, l, seed=0):
    """The outline of a beast's hide laid flat, neck at +y: four legs, a tail."""
    g = np.random.default_rng(seed)
    half = [(0, .50), (.10, .50), (.16, .40), (.34, .44), (.44, .38), (.40, .30), (.30, .24), (.31, .02), (.34, -.20), (.47, -.34), (.42, -.42), (.27, -.36), (.12, -.42), (.05, -.54)]
    q = [(x, y) for x, y in half]+[(-x, y) for x, y in half[::-1][:-1]]
    return [((x*w*1.05+g.uniform(-.012, .012)), y*l+g.uniform(-.015, .015)) for x, y in q]


def pelt(m, P, at, w=.8, l=1.1, tone=(.42, .28, .18), seed=0, way=None, fur=True, shaggy=False):
    """A skin with its hair on, on any surface: at(x, y) the point under it, way(x, y) the way it looks. Neck at +y. Pegged out on a wall, thrown on a bed: its rim curls up
    a little and is never quite flat. 140 triangles. fur: False for one that is scraped and bare."""
    way = way or (lambda x, y: Z)
    if shaggy or fur and P.pelt:                             # long hair (drape.fur); shaggy: with a body to its edge, for what lies where one sleeps or sits
        t = np.asarray(tone, float)
        drape.fur(m, lambda x, y: at(y, x), P.pelt, (l, w*.95), col=tuple(t*.19), rim=tuple(t*.38+V(.17, .145, .11)), seed=seed, long=.085 if shaggy else .065, n=26, lift=.008, near=True, legs=.30, loft=.042, out=None if shaggy else np.asarray(way(0., 0.), float))
        return m
    at_ = _cell("skin")
    t = np.asarray(tone, float)
    t = t/t.max()*(.40+.46*t.max())*V(.80, 1.0, 1.24)       # a tone over a brown skin
    A, B = np.linspace(0, 1, 8), np.linspace(0, 1, 11)
    w, l = w*1.22, l*1.10                                    # the sheet's cell holds a margin round the skin
    curl = lambda a, b: .004+.030*max(0, abs(2*a-1)-.45)**1.5*(1+math.sin(b*19+seed))+.012*max(0, abs(2*b-1)-.7)
    P_ = np.array([[np.asarray(at((a-.5)*w, (.5-b)*l), float) for a in A] for b in B])
    N = np.array([[unit(np.asarray(way((a-.5)*w, (.5-b)*l), float)) for a in A] for b in B])
    H = np.array([[curl(a, b) for a in A] for b in B])[..., None]
    UV = np.array([[at_(a, b) for a in A] for b in B])
    C = np.array([[t*(.80+.20*math.sin(a*7+seed)*math.sin(b*9+2*seed)+.10*math.sin(a*17+b*13+seed))*(1. if fur else 1.25) for a in A] for b in B])
    G = P_+N*(H+.010)
    face = np.cross(G[5, 4]-G[5, 3], G[6, 3]-G[5, 3]) @ N[5, 3] > 0
    m.grid(P.soft, G, UV, C, True, flip=not face)
    return m


def on_wall(m, P, T, a, z, w=.8, l=1.1, tone=(.46, .32, .20), seed=0, off=-.10):
    """A hide pegged to the wall of a round house (woven.Turn) at the angle a, its middle z high."""
    at = lambda x, y: T.at(a-x/T.radius(z+y), T.height(z+y), off)
    way_ = lambda x, y: -T.out(a-x/T.radius(z), T.height(z+y))
    pelt(m, P, at, w, l, tone, seed, way_)
    for x, y in ((-w*.50, l*.28), (w*.50, l*.28), (-w*.50, -l*.40), (w*.50, -l*.40), (0, l*.50)):          # a peg of bone at each corner of it
        p, o = np.asarray(at(x, y), float), way_(x, y)
        works.pole(m, p-o*max(.10,abs(off)+.03), p+o*.07, .013, P.wood, sides=5, seed=seed, col=.8)
    for x, y in ((0, l*.49), (w*.42, l*.38), (-w*.42, l*.38), (w*.42, -l*.38), (-w*.42, -l*.38)):
        p, n = at(x, y), -T.out(a, T.height(z))
        works.pole(m, p, p+n*.05, .011, P.wood, sides=5)
    return m


def wall(T, a, z, off=.13):
    """Where a piece with its back to +y stands or hangs on the inside of a round wall (woven.Turn): a point, and its turn."""
    return T.at(a, T.height(z), -off), a-TAU/4


def across(m, P, T, a0, a1, z, what, seed=0, off=.30, **k):
    """A line from the wall at the angle a0 to the wall at a1."""
    return line(m, P, T.at(a0, T.height(z), -off), T.at(a1, T.height(z), -off), what, seed, **dict(dict(on=off+.12), **k))


def drum(P, r=.20, h=.36, seed=0):
    """A seat for one: a stub of bound reed with a mat sewn on it."""
    m = Mesh()
    cover.bundle(m, [V(0, 0, 0), V(0, 0, h-.03)], r, P.fibre, tie=.15, sides=16, seed=seed, col=P.age(.2), rope=.012)
    q = [spin(a)*r*.98+Z*h for a in np.linspace(0, TAU, 17)[:-1]]
    m.poly(P.fibre.mat, q, [(.3+e[0]/2, P.fibre.v("mat", .5+e[1]*.9)) for e in q], P.age(.1)*.9)
    cover.bundle(m, [spin(a)*r*.98+Z*(h-.02) for a in np.linspace(0, TAU, 17)], .028, P.fibre, tie=.2, sides=5, rope=.006, col=P.age(.1))
    m.solid((0, 0, h/2), (r*1.8, r*1.8, h))
    return m


def strands(P, n=6, wide=.8, seed=0):
    """Strings of river pearl hung in loops from a row of pegs, each bead by itself, no two strings of one length. Its pegs are z = 0. 40 triangles a hand of string."""
    m, g = Mesh(), np.random.default_rng(seed)
    craft.member(m, V(-wide/2-.06, .02, 0), V(wide/2+.06, .02, 0), .035, .06, P.wood, "board1", arris=.006, col=.6)
    for i in range(n):
        x, l, w, r = (i/(n-1)-.5)*wide, g.uniform(.20, .46), g.uniform(.035, .06), g.uniform(.0075, .011)
        _pole(m, P, (x, .02, 0), (x, -.07, .012), .009, i, sides=5)
        k = int((2*l+w*3)/(r*2.05))
        tint = (V(.95, .92, .86), V(.92, .80, .78), V(.72, .88, .86), V(.84, .82, .92))[i % 4]
        for j in range(k):
            t = TAU*j/k
            p = V(x+w*math.sin(t), -.055-.006*math.cos(t), -l/2+l/2*math.cos(t))
            m.lathe(P.skin.mat, p-Z*r, [(.0008, 0), (r*.95, r*.7), (r*.8, r*1.5), (.0008, r*2)], n=4, col=tint*g.uniform(.7, 1.1))
    return m


def pearled(m, P, T, z0=.98, z1=1.26, seed=0, off=-.05, n=150, clay=True):
    """A band of clay round a room with pieces of pearl shell pressed into it."""
    g = np.random.default_rng(seed)
    A = np.linspace(0, TAU, 49)
    G = np.array([[T.at(a, T.height(z), off-d-.008*math.sin(9*a+3*z)) for a in A] for z, d in ((z0-.03, 0), (z0, .035), ((z0+z1)/2, .045), (z1, .035), (z1+.03, 0))])
    c = np.array([[V(.24, .175, .13)*k*(.85+.2*math.sin(5*a)) for a in A] for k in (.4, .9, 1.05, .95, .5)])
    if clay: m.grid(P.earth, G, np.array([[(a*T.r/3, i*.05) for a in A] for i in range(5)]), c, True, flip=True)
    from things import valve
    for i in range(n):                                        # whole valves bedded in it, belly out, their rims in the clay
        a, z, r = TAU*(i+g.uniform(0, .7))/n, g.uniform(z0+.07, z1-.05), g.uniform(.044, .078)
        o = -T.out(a, T.height(z))
        valve(m, P, T.at(a, T.height(z), off-.040)-Z*r*.8, o, Z+V(*g.normal(0, .5, 3)), r, seed*7+i, (V(.80, 1.0, .98), V(1., .84, .86), V(1., .95, .80), V(.80, .84, 1.))[i % 4]*g.uniform(.60, 1.0))
    return m


# ------------------------------------------------------------------------------------------------ on pegs and lines
def _coil(m, P, at, r=.17, seed=0, n=4):
    g = np.random.default_rng(seed)
    for i in range(n):
        k, d = r*g.uniform(.86, 1.10), g.uniform(-.02, .02)
        craft.rope(m, [at+V(k*math.sin(a)*.72+d, -.035-.016*i+.01*math.sin(3*a), -k*1.25+k*1.25*math.cos(a)) for a in np.linspace(0, TAU, 21)], .011, P.fibre, sides=5, col=g.uniform(.7, 1.), tail=False)
    craft.bind(m, at+V(0, -.035-.008*(n-1), 0), V(1, 0, 0), .013+.008*(n-1), 4, P.fibre, .008, 9)


def _bag(m, P, at, seed=0, tone=(.40, .27, .17)):
    """A satchel of one hide: gathered under its mouth, full at the foot, its flap drawn down by a strap over a toggle of bone. 330 triangles."""
    g = np.random.default_rng(seed)
    s, t, q = g.uniform(.9, 1.15), np.asarray(tone, float)*g.uniform(.85, 1.2), g.uniform(0, TAU, 3)
    for x in (-.115, .115):
        craft.rope(m, [at+V(0, -.02, 0), at+V(x*s*.9, -.05, -.18*s), at+V(x*s, -.085, -.33*s)], .010, P.fibre, sides=4, tail=False)
    A = np.linspace(0, TAU, 17)
    prof = [(.02, .30, -.672, 0), (.085, .62, -.660, .3), (.136, .80, -.615, .5), (.160, .86, -.53, .6), (.150, .70, -.43, .9), (.128, .52, -.35, 1.2), (.122, .42, -.30, 1.3), (.132, .46, -.27, 1.)]
    fold = lambda a, k, z: 1+k*(.045*math.sin(7*a+q[0]+z*6)+.035*math.sin(11*a+q[1]))
    G = np.array([[at+V(math.copysign(abs(math.cos(a))**.95, math.cos(a))*r*s*fold(a, k, z), -.095+math.sin(a)*r*d*s*fold(a, k, z), z*s-.012*math.cos(2*a)*(z < -.5)) for a in A] for r, d, z, k in prof])
    C = np.array([[t*e*(.80+.30*(fold(a, 1, z)-1)/.08)*(.86+.14*math.sin(3*a+q[2])) for a in A] for (r, d, z, k), e in zip(prof, (.35, .55, .85, 1., .95, .72, .48, .6))])
    m.grid(P.skin.mat, G, np.array([[(.1*seed % 1+a/TAU*.5, P.skin.v("hide", .15+.04*i)) for a in A] for i in range(len(prof))]), C, True, flip=bool(np.cross(G[3, 1]-G[3, 0], G[4, 0]-G[3, 0]) @ (G[3, 0]-G[3, 8]) < 0))
    U, T = np.linspace(-1, 1, 9), np.linspace(0, 1, 7)          # the flap: over the mouth from behind, its foot cut round
    F = np.array([[at+V(u*.138*s*(1-.10*v*abs(u)), -.095+s*(.055-.19*min(1, v*2.2)+.03*u*u*min(1, v*2)-.012*math.sin(v*5)), s*(-.262+.018*math.sin(math.pi*min(1, v*2.2))-.235*max(0, v-.35)/.65*(1-.30*u**4))) for u in U] for v in T])
    D = np.array([[t*(1.18-.45*(v > .97)-.30*abs(u)**6-.25*math.exp(-((v-.2)/.12)**2))*(.94+.10*math.sin(u*5+q[0])) for u in U] for v in T])
    f = bool(np.cross(F[5, 5]-F[5, 4], F[6, 4]-F[5, 4]) @ V(0, -1, 0) < 0)
    uv = np.array([[(.5+u*.07, P.skin.v("hide", .55+.14*v)) for u in U] for v in T])
    m.grid(P.skin.mat, F, uv, D, True, flip=f)
    m.grid(P.skin.mat, F+V(0, .006, -.004), uv, D*.35, True, flip=not f)
    for u in np.linspace(-.86, .86, 9):                       # its hem is whipped with cord
        p = at+V(u*.130*s, -.095-.118*s, s*(-.262-.235*(1-.30*u**4)+.016))
        craft.rope(m, [p+V(.004, -.004, .010), p+V(-.004, -.006, -.014)], .0035, P.fibre, sides=3, tail=False)
    k = at+V(0, -.095-.150*s, -.50*s)
    craft.rope(m, [at+V(0, -.095-.135*s, -.40*s), k+V(0, -.004, 0), k-Z*.05+V(.006, .006, 0)], .007, P.fibre, sides=4, tail=False)
    beasts.bone(m, [k+V(-.030, -.010, .006), k+V(0, -.012, 0), k+V(.030, -.010, -.006)], np.array([.008, .0065, .008]), P.bone, sides=5, seed=seed, col=np.array((.95, .88, .74)))


def _teeth(m, P, at, seed=0, n=7, w=.20):
    X = [at+V(w*(t-.5)*1.6*(1-.2*abs(2*t-1)), -.03, -.26*math.sin(math.pi*t)**.7) for t in np.linspace(0, 1, 9)]
    craft.rope(m, X, .006, P.fibre, sides=3, tail=False)
    craft.rope(m, [X[0], at+V(0, -.012, .012), X[-1]], .006, P.fibre, sides=3, tail=False)          # over its peg
    for t in np.linspace(.14, .86, n):
        p = at+V(w*(t-.5)*1.6*(1-.2*abs(2*t-1)), -.035, -.26*math.sin(math.pi*t)**.7)
        k = .075*(1-.4*abs(2*t-1))
        cover.bundle(m, [p, p-Z*k*.6+V(0, -.01, 0), p-Z*k*1.5], [.013, .010, .001], P.skin, tie=2, sides=5, row="bone", col=(1., .95, .82), rope=0, pinch=1., seed=seed)


def _gourd(m, P, at, seed=0):
    """A flask grown in a sling: no two bellies alike, ribbed a little, dark at its neck, stopped with a plug, in a net of cord."""
    g = np.random.default_rng(seed*7+3)
    craft.rope(m, [at, at+V(.012, -.06, -.07), at+V(0, -.09, -.17)], .007, P.fibre, sides=4, tail=False)
    s, lean, q = g.uniform(.95, 1.35), g.uniform(-.03, .03, 2), g.uniform(0, TAU)
    prof = [(.02, .34, .30), (.030, .338, .42), (.027, .30, .55), (.030, .25, .74), (.052, .205, .88), (.088, .145, 1.), (.104, .090, 1.02), (.094, .040, .84), (.060, .008, .62), (.01, 0, .5)]
    A, c = np.linspace(0, TAU, 15), at+V(0, -.10, -.165-.34*s)
    G = np.array([[c+V(math.cos(a)*r*s*(1+.035*math.cos(5*a+q))+lean[0]*(z/.34)**2, math.sin(a)*r*s*(1+.035*math.cos(5*a+q))+lean[1]*(z/.34)**2, z*s) for a in A] for r, z, _ in prof])
    t = V(.50, .29, .13)*g.uniform(.72, 1.12)
    C = np.array([[t*k*(.90+.13*math.cos(5*a+q)+.07*math.sin(2*a+z*30)) for a in A] for _, z, k in prof])
    m.grid(P.earth, G, np.array([[(a/TAU*.5, z*1.4) for a in A] for _, z, _ in prof]), C, True, flip=bool(np.cross(G[5, 1]-G[5, 0], G[6, 0]-G[5, 0]) @ (G[5, 0]-c-Z*.1) < 0))
    for z, r in ((.235, .040), (.075, .1055)):
        craft.rope(m, [c+V(math.cos(a)*r*s*1.03+lean[0]*(z/.34)**2, math.sin(a)*r*s*1.03+lean[1]*(z/.34)**2, z*s) for a in np.linspace(0, TAU, 13)], .0045, P.fibre, sides=3, tail=False)
    for a in np.arange(5)*TAU/5+q:
        craft.rope(m, [c+V(math.cos(a)*r*s*1.05+lean[0]*(z/.34)**2, math.sin(a)*r*s*1.05+lean[1]*(z/.34)**2, z*s) for r, z in ((.040, .235), (.090, .145), (.1055, .075))], .0035, P.fibre, sides=3, tail=False)


def _strip(m, P, at, seed=0, row="red"):
    g = np.random.default_rng(seed)
    w, h = g.uniform(.30, .42), g.uniform(.55, .85)
    F = lambda s, y: np.array([[at+V((u-.5)*w*(.55+.45*t), y-.03-.03*math.sin(u*9+seed)*(1-.3*t), -h*t+.03*math.sin(u*5+seed)*t) for u in np.linspace(0, 1, 6)] for t in np.linspace(0, 1, 5)])
    UV = np.array([[(u*w/P.fibre.metres, P.fibre.v("cane", .06+.88*abs((t*h/P.fibre.tall("cane")) % 2-1))) for u in np.linspace(0, 1, 6)] for t in np.linspace(0, 1, 5)])
    c = np.asarray(CLOTHS[row])
    for y, k in ((0, .5), (-.008, 1.)):
        G = F(0, y)
        C = np.array([[c*k*(.75+.35*math.sin(u*9+seed+1)) for u in np.linspace(0, 1, 6)] for _ in range(5)])
        want = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[1] > 0
        m.grid(P.fibre.mat, G, UV, C, True, flip=bool(want) if y < 0 else not want)


def pegs(P, l=1.8, what=("coil", "bag", "teeth"), seed=0):
    """A rail of split pole with pegs in it, and what hangs there. Along x at z = 0, the wall behind it at +y."""
    m = Mesh()
    craft.member(m, (-l/2, .02, 0), (l/2, .02, 0), .035, .085, P.wood, "board1", arris=.008, seed=seed, col=.8)
    for x in (-l*.40, l*.40):                                # its two arms run back into the wall behind it
        works.pole(m, (x, .0, .0), (x, .44, .03), .016, P.wood, sides=5, seed=seed)
    n = len(what)
    for i, k in enumerate(what):
        x = -l/2+l*(i+.5)/n
        works.pole(m, (x, .02, -.01), (x, -.11, .035), .013, P.wood, sides=5, seed=i)
        at = V(x, -.055, .012)
        if k == "coil": _coil(m, P, at, .15+.03*(i % 2), seed+i)
        elif k == "bag": _bag(m, P, at, seed+i)
        elif k == "teeth": _teeth(m, P, at, seed+i)
        elif k == "gourd": _gourd(m, P, at, seed+i)
        elif k == "net": m.add(_small_net(P, seed+i), at)
        elif k in CLOTHS: _strip(m, P, at, seed+i, k)
        elif k == "shell":
            from fittings import strings
            q = strings(P, 3, .55, .22, seed+i, "shell")
            m.add(q, at-Z*.02)
        elif k == "creel": m.add(creel(P, .5, .15, seed+i), at-Z*.62+V(0, -.10, 0))
    return m


def _small_net(P, seed=0):
    """A casting net hung from its peg by the middle of its head, gathered, its corks among the folds."""
    m = Mesh()
    netting.slung(m, [V(-.13, -.05, -.02), V(0, -.07, 0), V(.13, -.05, -.02)], P.net, .86, P.fibre, slack=2.3, seed=seed, corks=P.wood, cell=.075, wall=(V(0, 0, 0), V(0, -1, 0)))
    return m


def loose_end(m, p, way):
    """Remembers where a cord of a room ends and which way it runs, so that `tether` can carry it on to what is there."""
    m.__dict__.setdefault("ends", []).append((np.asarray(p, float), unit(np.asarray(way, float))))


def tether(m, P, far=2.6):
    """Every loose end of a finished room run on, a little upward, until it meets a wall, a rib or a beam, and made fast there on a peg. What an end already touches is no matter: its knot is hidden in it."""
    E = m.__dict__.pop("ends", [])
    if not E:
        return m
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    S = EmbreeScene()
    def stands(mat, t):                                      # what may be tied to: walls, ribs, posts and poles, never another cord or what hangs on it
        e = np.ptp(t.reshape(-1, 3), axis=0)
        return e.max() > .9 and (mat == P.wood.mat or e[2] > .9)
    TriangleMesh(S, np.concatenate([q[0] for k, rows in m.parts.items() for q in rows if len(q[0]) and stands(k, np.asarray(q[0]))]).astype("f4"))
    for p, d in E:
        d = np.asarray(d, float)
        best = None
        for tilt in ((0., .25, .6, 1.2, 3.) if d[2] < .9 else (0.,)):          # the nearest hold, level first, else higher up
            for turn in (0., .35, -.35, .8, -.8, 1.57, -1.57) if d[2] < .9 else (0.,):
                e = unit(V(d[0]*math.cos(turn)-d[1]*math.sin(turn), d[0]*math.sin(turn)+d[1]*math.cos(turn), d[2]+tilt))
                t = float(S.run((p+e*.06)[None].astype("f4"), e[None].astype("f4"), query="DISTANCE")[0])+.06
                if t < (far if d[2] < .9 else 12.) and (best is None or t*(1+.25*tilt+.2*abs(turn)) < best[0]):
                    best = (t*(1+.25*tilt+.2*abs(turn)), t, e)
        if best is None:
            continue
        q = p+best[2]*(best[1]+.02)
        craft.rope(m, [p-best[2]*.01, p+(q-p)*.5-Z*.012*(best[2][2] < .9), q], .010, P.fibre, sides=4, tail=False)
        craft.bind(m, q-best[2]*.05, best[2], .016, 3, P.fibre, .009, sides=5)
    return m


def line(m, P, a, b, what="fish", seed=0, gap=.17, drop=None, on=.0):
    """A cord from a to b with a catch, herbs or both on it; 'leaves' hangs written or painted sheets, 'cloth' washing, 'bell' little bells of clay.
    on: metres the cord runs on past each end, straight out, into the wall it is tied to; 0 ends it in a knot."""
    a, b, g = np.asarray(a, float), np.asarray(b, float), np.random.default_rng(seed)
    L = np.linalg.norm(b-a)
    X = craft.sag(a, b, drop if drop is not None else .05*L, 9)
    craft.rope(m, X, .009, P.fibre, sides=3, tail=False)
    for p, q in ((X[0], X[1]), (X[-1], X[-2])):
        o = unit((np.asarray(p, float)-q)*[1, 1, 0])
        loose_end(m, np.asarray(p, float)+(o*on+Z*.16*on if on else 0), o)
        if on:
            craft.rope(m, [p, np.asarray(p)+o*on+Z*.16*on], .010, P.fibre, sides=3, tail=False)
        else:
            craft.bind(m, p, o, .022, 3, P.fibre, .009)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    at = lambda t: V(*[np.interp(t*s[-1], s, np.asarray(X)[:, k]) for k in range(3)])
    yaw = math.atan2(b[1]-a[1], b[0]-a[0])
    d, t = (.10, .08) if what != "cloth" else (.9, .9/L)
    i = 0
    while t*L < L-d:
        p = at(t)
        k = what if what != "both" else ("fish", "herb")[(i//2) % 2]
        if g.random() < .9:
            if k == "fish":
                hang(m, ("HungFish0", "HungFish3", "HungFish0", "HungFish3", "HungFish0")[i % 5], p, yaw+TAU/4+g.uniform(-.4, .4))
            elif k == "herb": hang(m, f"HungHerb{(1, 2, 3)[(seed+i) % 3]}", p, g.uniform(0, TAU))
            elif k == "leaves": _leaf(m, P, p, yaw, seed+i)
            elif k == "cloth":
                w_ = g.uniform(.17, .24)/L                      # washing, thrown over the cord and pulled straight by a wet hand
                wool, band = DYES[("teal", "red", "bark", "ochre")[(seed+i) % 4]]
                drape.over(m, at(max(0, t-w_)), at(min(1, t+w_)), g.uniform(.42, .66), P.weave, col=np.asarray(wool)*g.uniform(.85, 1.15), seed=seed+i, r=.010, uneven=.5, folds=4., stripes=[(.30, .34, band), (.37, .39, band)], fringe=.05)
            elif k == "bell":
                h = .15*g.uniform(.8, 1.2)
                craft.rope(m, [p, p-Z*.09], .005, P.fibre, sides=3, tail=False)
                q = p-Z*(.09+h)
                m.lathe(P.earth, q, [(h*.52, 0), (h*.46, h*.22), (h*.36, h*.62), (h*.20, h*.95), (.004, h)], n=8, col=(1., .84, .72))
                m.lathe(P.earth, q, [(.004, h*.8), (h*.40, h*.1), (h*.52, 0)], n=8, col=.25)
        t += dict(fish=gap, herb=gap*1.6, leaves=.42, cloth=.66, bell=.36)[k]*g.uniform(.85, 1.2)/L
        i += 1
    return m


def _leaf(m, P, p, yaw, seed):
    """A small skin drying on a cord, written on, or painted if the people paint; its edge is its sheet's (sheets/vellum.py). 130 triangles."""
    from sheets import vellum
    g = np.random.default_rng(seed)
    i = 3+(seed//2) % 3 if P.paints and seed % 2 == 0 else seed % 3
    w, f, x, y = g.uniform(.34, .42), g.uniform(0, TAU, 4), spin(yaw), spin(yaw+TAU/4)
    h, (u0, v0, u1, v1) = w*g.uniform(1.15, 1.3), vellum.cell(i)
    way = -1 if i > 2 and g.random() < .5 else 1
    U, T = np.linspace(0, 1, 7), np.linspace(0, 1, 7)
    bow = lambda u, t: .030*math.sin(t*3.2+f[0])+.022*math.sin(u*6.5+f[1])*(.35+.65*t)+.055*max(0, t-.62)**1.3*math.sin(3*u+f[2])+.045*(abs(2*u-1)**2.5)*(t-.15)*math.sin(f[3])
    G = np.array([[p+x*((u-.5)*w)-Z*(h*(t-.075)+.012*math.sin(math.pi*(u-.16)/.68)*(1-t)**4*(1 if .16 < u < .84 else 0))+y*bow(u, t) for u in U] for t in T])
    UV = np.array([[(u0+(u1-u0)*(u if way > 0 else 1-u), 1-(v0+(v1-v0)*t)) for u in U] for t in T])
    S_ = np.array([[(.78+4.2*(bow(u+.02, t)-bow(u-.02, t))) for u in U] for t in T]).clip(.5, 1.05)[..., None]*V(1, .97, .90)*g.uniform(.86, 1.)
    face = bool(np.cross(G[3, 4]-G[3, 3], G[4, 3]-G[3, 3]) @ y > 0)
    m.grid(P.vellum, G, UV, S_, True, flip=not face)
    m.grid(P.vellum, G-y*.014, UV, S_*.80, True, flip=face)          # its back, far enough behind that the two never fight for one depth
    for u in (.16, .84):                                      # split pegs
        q = p+x*(u-.5)*w
        works.pole(m, q+Z*.035, q-Z*.045, .010, P.wood, sides=4)


def swag(m, P, a, b, drop=.55, wide=.7, seed=0, floats=True, on=.0):
    """A net hung by its head over two pegs a and b, let go and settled (lite/netting.py), its corks along its head. on: how far its cords run on to what is behind it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    o = unit(((a+b)/2)*[1, 1, 0]+[1e-9, 0, 0])
    if on:
        for p in (a, b):
            craft.rope(m, [p, p+o*on+Z*.18*on], .012, P.fibre, sides=4, tail=False)
    f = unit(b-a)
    for p, d in ((a, -f), (b, f)):
        loose_end(m, p+(o*on+Z*.18*on if on else 0), o if on else d)
    n = max(1, round(np.linalg.norm(b-a)/.9))
    netting.slung(m, [a+(b-a)*i/n for i in range(n+1)], P.net, drop+.25*wide, P.fibre, slack=1.35, col=.70, seed=seed, corks=P.wood if floats else None, cell=.10 if drop < .8 else .13)
    return m


# ------------------------------------------------------------------------------------------------ makers' things
def mask(P, seed=0, h=.56):
    """A carved face for a dancer: long snout or round, brow and crest, painted in planes. It looks along -y, its back on y = 0, its middle on 0."""
    if P.faces:                                             # the carved ones (carve.py faces)
        m = Mesh()
        q, n, uv = sculpt._figure(MADE, "faces", f"face{seed % 6}")
        m.tris(P.faces, q*(h/.58), uv, np.ones(q.shape), n)
        return m
    m, g = Mesh(), np.random.default_rng(seed)
    w = h*(.62+.10*(seed % 3))
    snout, brow = (.32, .14, .22)[seed % 3], .06
    n, k = 24, 30
    U, T = np.linspace(-1, 1, n+1), np.linspace(-1, 1, k+1)
    C = P.paints[:-1] if P.paints else ((.7, .3, .2), (.9, .8, .6), (.3, .4, .4), (.2, .2, .3), (.8, .6, .3))
    a, b, c = (np.asarray(C[(seed*2+i) % len(C)]) for i in (0, 1, 3))
    G, D = [], []
    for t in T:
        half = w/2*(1-abs(t)**2.6)**.45*(1-.22*max(0, -t)) if abs(t) < 1 else .004
        r, d = [], []
        for u in U:
            z = .085*(1-u*u)**.6
            z += brow*math.exp(-((t-.34)/.09)**2)*math.exp(-((abs(u)-.42)/.30)**2)
            z += snout*h*math.exp(-((t+.18)/.26)**2)*math.exp(-(u/.30)**2)
            eye = math.exp(-((t-.16)/.10)**4)*math.exp(-((abs(u)-.46)/.17)**4)
            jaws = math.exp(-((t+.57)/.09)**4)*math.exp(-(u/.52)**6)
            z += .030*math.exp(-((t+.57)/.17)**4)*math.exp(-(u/.66)**6)+.022*math.exp(-((t-.16)/.17)**4)*math.exp(-((abs(u)-.46)/.28)**4)          # lips and lids
            z -= .062*max(eye, jaws)
            r.append(V(u*half, -max(z, .004), t*h/2))
            q = a if abs(u) > .62 or t > .55 else b if t > -.25 else c
            q = b if abs(abs(u)-.75) < .10 and abs(t) < .4 else q
            d.append(np.asarray(q)*V(.44, .40, .35)*(1-.93*max(eye, jaws))*(.45+.62*min(1, z/.12))*g.uniform(.90, 1.06))
        G.append(r), D.append(d)
    G = np.array(G)
    if P.painted:                                             # its paint, its cuts and its teeth are on the sheet; the light in its hollows is ours
        from sheets import painted
        x0, y0, x1, y1 = painted.face(seed)
        uv = np.array([[(x0+(x1-x0)*(u+1)/2, y1-(y1-y0)*(t+1)/2) for u in U] for t in T])
        lit = np.array([[(.50+.55*min(1, -G[j, i, 1]/.09))*(1-.35*(-G[j, i, 1] < .03)) for i in range(n+1)] for j in range(k+1)])
        D = np.repeat(lit[..., None], 3, 2)
    else:
        uv = np.array([[(u*w/2, P.skin.v("hide", .5+.4*t)) for u in U] for t in T])
    m.grid(P.painted or P.skin.mat, G, uv, np.array(D), True, flip=np.cross(G[3, 4]-G[3, 3], G[4, 3]-G[3, 3])[1] > 0)
    for i in range(5):                                        # a crest of quills
        x = (i-2)*.17*w
        cover.bundle(m, [V(x, -.03, h*.42), V(x*1.5, -.04, h*.60), V(x*2.1, -.01, h*(.80-.05*abs(i-2)))], [.016, .013, .002], P.skin, tie=3, sides=5, row="horn" if seed % 2 else "bone", col=1., rope=0, pinch=1.)
    return m


def trestle(P, l=2.9, h=.66, seed=0):
    """A rider's raft on two trestles, half its paint on, drips under it. The pots of colour are goods, laid on it."""
    from paint import blade
    m = Mesh()
    b = blade(P, l, .82, seed)
    keep = Mesh()
    for mat, rows in b.parts.items():                         # the end nobody has painted yet
        for p, uv, c, n in rows:
            ok = np.ones(len(p), bool) if mat != (P.boards or P.skin).mat else p[:, :, 0].mean(1) > -l*.06
            if ok.any():
                keep._put(mat, p[ok], uv[ok], c[ok], n[ok])
    m.add(keep, (0, 0, h))
    for x in (-l*.30, l*.27):
        craft.member(m, (x, -.44, h-.055), (x, .44, h-.055), .09, .09, P.wood, "beam0", arris=.01, seed=seed, col=.8)
        for y in (-.34, .34):
            for s in (-1, 1):
                _pole(m, P, (x+s*.26, y*1.22, 0), (x+s*.02, y, h-.06), .030, seed+int(x*7))
    g = np.random.default_rng(seed)
    C = P.paints[:-1] or ((.6, .3, .2),)
    for i in range(16):                                       # drips
        p = V(g.uniform(-l*.45, l*.3), g.normal(0, .35), .022)
        r = g.uniform(.012, .06)
        e = [p+spin(a)*r*g.uniform(.6, 1.2) for a in np.linspace(0, TAU, 7)[:-1]]
        m.poly(P.skin.mat, e, [(.1+q[0]*.2, P.skin.v("hide", .5+.2*math.sin(q[1]))) for q in e], np.asarray(C[i % len(C)])*.9)
    m.solid((0, 0, h/2+.05), (l*.9, .78, h+.1))
    return m


def spatter(m, P, at, spread=.5, n=20, z=.022, seed=0):
    """Paint dropped on a floor and walked about."""
    g = np.random.default_rng(seed)
    C = P.paints[:-1] or ((.6, .3, .2),)
    for i in range(n):
        p, r = V(*(np.asarray(at, float)+g.normal(0, spread, 2)), z), g.uniform(.05, 1)**2*.030+.003
        k, d = g.uniform(.6, 1.7), g.uniform(0, TAU)          # drops, most of them small, some drawn out where a foot slid
        e = [p+(spin(d)*math.cos(a)*k+spin(d+TAU/4)*math.sin(a))*r*g.uniform(.8, 1.12) for a in np.linspace(0, TAU, 11)[:-1]]
        m.poly(P.skin.mat, e, [(.1+q[0]*.2, P.skin.v("hide", .5+.2*math.sin(q[1]))) for q in e], np.asarray(C[i % len(C)])*g.uniform(.45, .75))


def scrolls(P, r=.17, h=.34, n=9, seed=0):
    """A basket of rolled sheets."""
    m, g = Mesh(), np.random.default_rng(seed)
    for s, k in ((1, .85), (-1, .3)):
        cover.skin(m, lambda u, t: spin(u*TAU)*(r*(.80+.20*t))*(1 if s > 0 else .95)+Z*h*t, P.fibre, "cane", lambda u, t: spin(u*TAU)*s, wide=.14, high=.18, col=P.age(.2)*k, seed=seed)
    cover.bundle(m, [spin(a)*r+Z*h for a in np.linspace(0, TAU, 13)], .020, P.fibre, tie=.3, sides=5, rope=.007, col=P.age(.1))
    for i in range(n):
        a, d = i*2.4, r*.62*math.sqrt((i+.5)/n)
        p, q = spin(a)*d+Z*.05, spin(a)*(d+.09)+Z*g.uniform(h+.14, h+.32)
        R, f = g.uniform(.019, .030), unit(q-p)               # a sheet wound on itself: its last edge stands off, its end shows the turns, a cord round it
        x = unit(np.cross(f, V(.3, .9, .1)))
        y = np.cross(f, x)
        turn, c = np.linspace(0, TAU*1.06, 15), V(.80, .66, .45)*g.uniform(.72, 1.05)
        ring = lambda o, e, k=1.: [o+(x*math.cos(t)+y*math.sin(t))*R*k*(1+.16*max(0, t/TAU-.55)/.5) for t in turn]
        G = np.array([ring(p, 0), ring((p+q)/2, 0, .97), ring(q, 0)])
        m.grid(P.skin.mat, G, np.array([[(.13*i+t*R/2, P.skin.v("hide", .2+.25*e)) for t in turn] for e in (0, .5, 1)]), np.array([[c*(.80+.16*math.cos(t*2+i))*w for t in turn] for w in (.5, .9, 1.05)]), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-p) < 0))
        E = np.array([ring(q-f*.0, 0), ring(q-f*.012, 0, .15)])
        m.grid(P.skin.mat, E, np.array([[(.1+t*.004, P.skin.v("hide", .2+.02*e)) for t in turn] for e in (0, 1)]), np.array([[c*w]*len(turn) for w in (.55, .12)]), True, flip=bool(np.cross(E[0, 1]-E[0, 0], E[1, 0]-E[0, 0]) @ f < 0))
        craft.rope(m, [q+f*.001+(x*math.cos(t)+y*math.sin(t))*R*.93*t/(3*TAU) for t in np.linspace(1., 3*TAU, 26)], .0018, P.fibre, "bark", sides=3, col=V(.9, .78, .56), tail=False)
        craft.bind(m, (p+2*q)/3, f, R*1.06, 2, P.fibre, .005, sides=8, col=V(.8, .35, .25) if i % 2 else .8)
    m.solid((0, 0, h/2), (2*r, 2*r, h))
    return m


def shell_heap(P, r=.55, h=.24, n=22, seed=0):
    """Waste shell, thrown in one place: whole valves and broken ones, pale side and pearl side."""
    m, g = Mesh(), np.random.default_rng(seed)
    st = P.skin
    m.lathe(P.earth, (0, 0, -.01), [(r*.9, 0), (r*.72, h*.40), (r*.36, h*.78), (.01, h*.9)], n=11, col=(.55, .50, .44))
    for i in range(n):
        q = math.sqrt(g.random())
        a, k = g.uniform(0, TAU), g.uniform(.085, .145)          # valves as large as plates, bedded in lime and clay
        p = spin(a)*r*q*1.12+Z*(h*max(0, 1-q*1.0)*.95+.018)
        n_ = unit(spin(a)*g.uniform(.1, .9)*q+Z+V(*g.uniform(-.35, .35, 3)))
        x = unit(np.cross(n_, spin(g.uniform(0, TAU))+Z*.1))
        y = np.cross(n_, x)
        from things import valve
        valve(m, P, p-y*k*.6, n_*(1 if i % 3 else -1), y, k*.62, seed*50+i, V(.70, .63, .54)*g.uniform(.5, 1.05) if i % 4 else V(.80, .92, .94))
    m.solid((0, 0, h*.4), (r*1.5, r*1.5, h*.8))
    return m


def rope_ladder(P, h=2.2, w=.36, seed=0):
    """Rungs on two ropes, from z = 0 down."""
    m = Mesh()
    for x in (-w/2, w/2):
        craft.rope(m, [V(x+.012*math.sin(z*5+x), .012*math.sin(z*4), -z) for z in np.linspace(-.12, h, 12)], .016, P.fibre, sides=5)
    for i, z in enumerate(np.arange(.22, h, .30)):
        _pole(m, P, (-w/2-.05, 0, -z), (w/2+.05, 0, -z+.012*(-1)**i), .021, seed+i)
        for x in (-w/2, w/2):
            craft.bind(m, V(x, 0, -z), Z, .024, 3, P.fibre, .009, sides=5)
    return m


def filled(P, what, r, h, seed=0, form="bowl", ears=False, **k):
    """A basket (lite/basketry.py) with a heap of goods in it."""
    m = Mesh()
    top = basketry.basket(m, (0, 0, 0), P.fibre, r=r, h=h, form=form, ears=ears, col=P.age(.2+.1*(seed % 5)), seed=seed, **k)
    return m.add(wares.heap(P.goods, what, r*.86, h*.28, seed=seed), (0, 0, top-h*.20))


def clams(P, depth=1.2, n=3, seed=0):
    """Baskets of clams on one rope, under water: its top at z = 0."""
    m = Mesh()
    craft.rope(m, [V(0, 0, .16), V(.03, .02, -depth*.5), V(0, 0, -depth)], .024, P.fibre, sides=5, col=1.1)
    craft.wrap(m, V(0, 0, .16), V(0, 1, 0), .09, .09, 4, P.fibre, .016)
    for i in range(n):
        z = -depth*(i+1)/n
        q = filled(P, "shell", .17, .17, seed+i, rows=5, stakes=7, worn=0)          # seen through water
        m.add(q, (0, 0, z), i*1.3, tint=.10)
        for a in np.arange(3)*TAU/3:
            craft.rope(m, [V(0, 0, z+.42), spin(a)*.16+Z*(z+.17)], .013, P.fibre, sides=3, col=1.0, tail=False)
    return m


def rag(m, P, surface, out, seed=0, tone=.6, off=.012, n=9, deep=1., frays=True):
    """A torn piece of sacking over anything: a floor, a wall, the edge of a bed. surface(a, b) for 0 to 1 both ways; wrinkled, its corners pulled, all four edges frayed. 260 triangles."""
    g = np.random.default_rng(seed)
    q = g.uniform(0, TAU, 6)
    U = np.linspace(0, 1, n+1)
    bite = lambda t, k: .055*abs(math.sin(t*7+q[k]))**3+.030*math.sin(t*17+q[k])+(0 if frays else .05*abs(math.sin(t*11+2*q[k]))**5)
    P_, N_ = [], []
    for b in U:
        r, o = [], []
        for a in U:
            x, y = a+(.5-a)*2*bite(b, 0)*abs(2*a-1)**3, b+(.5-b)*2*bite(a, 1)*abs(2*b-1)**3
            w = unit(np.asarray(out(a, b), float))
            r.append(np.asarray(surface(x, y), float)+w*(off+deep*.016*max(0, math.sin(a*9+4*b+q[2]))**3+deep*.012*max(0, math.sin(b*11-5*a+q[3]))**3))
            o.append(w)
        P_.append(r), N_.append(o)
    G, N = np.array(P_), np.array(N_)
    col = V(.80, .68, .50)*tone
    drape._lay(m, G, P.weave, "sacking", col, N.mean((0, 1)), deep=1.2, shade=.78+.22*np.sin(np.add.outer(U*5+q[4], U*7)))
    for e, d in ((G[0], G[0]-G[1]), (G[-1], G[-1]-G[-2]), (G[:, 0], G[:, 0]-G[:, 1]), (G[:, -1], G[:, -1]-G[:, -2])):
        d = d/np.linalg.norm(d, axis=1)[:, None]
        if frays: drape._fray(m, e, d, P.weave, col*.9, g, .07, out=N[0, 0])
        else:                                                # on a floor one looks down on its edge: its own threads, let out a finger long
            from woven import fringe
            fringe(m, P, e+V(0, 0, .004), lambda p, e=e, d=d: d[int(np.argmin(np.linalg.norm(e-p, axis=1)))], g.uniform(.05, .10), abs(int(seed+e[0][0]*50)), col*1.3, every=.017)
    return m


def floor_rag(m, P, at, yaw, w, d, z=.016, seed=0, tone=.6):
    x, y, c = spin(yaw)*w, spin(yaw+TAU/4)*d, V(*at, z)
    return rag(m, P, lambda a, b: c+x*(a-.5)+y*(b-.5), lambda a, b: Z, seed, tone, 0., n=9, deep=.35, frays=False)


def litter(m, P, n, where, seed=0, tone=.55, thick=(.005, .009), long=(.12, .36), size=.85, held=None, z=None):
    """Loose reed underfoot. It lies as it fell, a handful at a time and nearly one way, broken short and trodden into the floor, with a few stems by themselves; never a cross of straight sticks.
    where(g): (x, y), or None to leave it out. z(x, y): the ground's height, out of doors. held(x, y): is there floor there? 4 triangles a stem."""
    g = np.random.default_rng(seed)
    v0, n = float(P.fibre.v("reed", CANE)), round(n*1.5)
    left = n
    for _ in range(n):
        if left <= 0: break
        c = where(g)
        if c is None: continue
        k, a0, wide = (int(g.integers(9, 24)), g.uniform(0, TAU), g.uniform(.05, .13)) if g.random() < .42 else (int(g.integers(2, 6)), g.uniform(0, TAU), .07)          # or a few whole reeds let fall together
        k = min(k, left)
        old = g.uniform(.05, .7)
        for i in range(k):
            left -= 1
            a = a0+g.normal(0, .26)
            d, s_ = spin(a), spin(a+TAU/4)
            q = np.asarray(c, float)+(d*g.normal(0, .09)+s_*g.normal(0, wide))[:2]
            l, r = (g.uniform(.05, .26), g.uniform(.0016, .0036)) if k > 6 else (g.uniform(.22, .78), g.uniform(.0028, .0052))
            if held is not None and not (held(*q) and held(q[0]+d[0]*l/2, q[1]+d[1]*l/2) and held(q[0]-d[0]*l/2, q[1]-d[1]*l/2)): continue
            bow, t = g.normal(0, .10 if k > 6 else .05)*l, P.age(np.clip(old+g.normal(0, .12), 0, 1))*tone*g.uniform(1.0, 2.3)
            e0 = .007+.012*g.random()*(k > 6)
            X = [V(*q, e0+.004*math.sin(3*e+i))+d*l*(e-.5)+s_*bow*4*e*(1-e) for e in (0, .5, 1)]
            if z: X = [x+Z*z(x[0], x[1]) for x in X]
            G = np.array([[x-s_*r, x+s_*r+Z*r*.6] for x in X])
            m.grid(P.fibre.mat, G, np.array([[(e*l/2, v0-.0012), (e*l/2, v0+.0012)] for e in (0, .5, 1)]), np.array([[t*.75, t]]*3), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[2] < 0))
    return m


def scraped(P, w=.62, h=.86, seed=0, tone=(.60, .42, .28)):
    """A small hide half scraped, laced in a square of poles that leans on the wall behind +y."""
    m = Mesh()
    S = lambda x, z: V(x, -.20+.17*z/h, z)
    for x in (-w/2, w/2):
        _pole(m, P, S(x, 0), S(x, h+.08), .020, seed+int(x*9))
    for z in (.10, h):
        _pole(m, P, S(-w/2-.05, z), S(w/2+.05, z), .018, seed+int(z*9))
        for x in (-w/2, w/2):
            _tie(m, P, S(x, z), Z, .06, .06, 3, .007)
    at = lambda x, y: S(x*.98, h/2+.05+y*.92)+V(0, .012*math.sin(x*9), 0)
    if P.pelt:
        t = np.asarray(tone, float)
        drape.fur(m, lambda x, y: at(y, x), P.pelt, (h*.80, w*.82), col=tuple(t*.20), rim=tuple(t*.45+V(.22, .19, .145)), seed=seed, long=.030, n=26, lift=.006, loft=.016, legs=.34, out=V(0, -1, .1))
    else: pelt(m, P, lambda x, y: at(x, y)-V(0, .006, 0), w*.92, h*.86, tone, seed, lambda x, y: V(0, -1, .1), fur=False)
    for x, y in ((-w*.42, h*.33), (w*.42, h*.33), (-w*.42, -h*.31), (w*.42, -h*.31), (0, h*.40), (0, -h*.42)):
        p = at(x, y)
        e = S(math.copysign(w/2, x), p[2]) if abs(x) > .05 else S(x, h if y > 0 else .10)
        for k_ in (-.03, .03):                              # laced to the poles
            craft.rope(m, [p+V(0, -.02, k_), e+V(0, -.02, k_*1.6)], .009, P.fibre, sides=4, tail=False)
    for t_ in (-.26, -.15, -.04, .07, .18, .27):
        for s_ in (-1, 1):
            p = at(s_*w*.33, h*t_)
            craft.rope(m, [p+V(0, -.02, 0), S(s_*w/2, p[2]+.03)+V(0, -.02, 0)], .009, P.fibre, sides=4, tail=False)
    m.solid((0, -.10, h/2), (w, .24, h))
    return m


def cluster(P, seed=0, n=4, what=("jar", "basket", "sack", "jar", "low jar", "bundle")):
    """Stores as people really leave them: big at the back, small before it, one lid askew, one tied down with rope. Fast to the house, back to +y, 0.5 m to a piece."""
    m, g = Mesh(), np.random.default_rng(seed)
    R = [(-.26, .05), (.25, .02), (-.02, -.27), (.50, -.20), (-.52, -.18), (.74, .06)]
    for i in range(n):
        k = what[(i+seed) % len(what)]
        x, y = R[i][0]+g.uniform(-.03, .03), R[i][1]+g.uniform(-.03, .03)
        big = i < 2
        h, r = (g.uniform(.56, .74), g.uniform(.19, .23)) if big else (g.uniform(.40, .52), g.uniform(.165, .20))
        if "jar" in k:
            q = wares.jar(P.goods, f"ware{(i+seed) % 2}", h*(.88 if "low" in k else 1), r*(1.15 if "low" in k else 1), lid=P.wood if g.random() < .6 else None, seed=seed+i)
            if big:
                for z in (.62, .68):
                    craft.rope(q, [spin(a)*r*.92+Z*h*z for a in np.linspace(0, TAU, 13)], .010, P.fibre, sides=4, tail=False)
        elif k == "basket":
            q = filled(P, ("shell", "rice", "roots")[(seed+i) % 3], r*1.05, h*.66, seed+i, form=("pannier", "tub", "bowl")[i % 3], ears=bool(i % 2))
        elif k == "sack":
            q = Mesh()
            top = drape.sack(q, (0, 0, 0), P.weave, h=h*.85, r=r, col=(.84, .74, .60), slump=.25, seed=seed+i, open_=True)
            q.add(wares.heap(P.goods, ("rice", "roots")[(seed+i) % 2], r*.84, .07, seed=seed+i), (0, 0, top-.05))
        else:
            q = Mesh()
            cover.bundle(q, [V(0, 0, 0), V(.02, .01, h*.6), V(.05, .06, h*1.25)], r*.55, P.fibre, tie=.3, sides=8, col=P.age(.3), brush=(False, True), seed=i)
        m.add(q, (x, y, 0), float(g.uniform(0, 6)), tint=float(g.uniform(.62, .90)))
        m.solid((x, y, h*.4), (r*1.7, r*1.7, h*.8))
    return m


def rolls(P, n=3, l=1.3, r=.10, seed=0, row="hide"):
    """Hides or mats rolled, tied twice and laid together on the floor, along x."""
    m, g = Mesh(), np.random.default_rng(seed)
    for i in range(n):
        y, z = ((-r*1.02, r), (r*1.02, r), (0, r*2.72), (r*3.1, r))[i % 4]
        k = l*g.uniform(.86, 1.05)
        st = P.skin if row == "hide" else P.fibre
        c = V(.44, .28, .16)*g.uniform(.6, 1.15) if row == "hide" else P.age(.15)*g.uniform(.7, 1.)
        cover.bundle(m, [V(-k/2, y, z), V(0, y, z), V(k/2, y, z)], r, st, tie=k/2.2, sides=14, row=row, col=c, rope=0, pinch=.94, seed=seed+i)
        for x in (-k*.28, k*.28):
            craft.bind(m, V(x, y, z), V(1, 0, 0), r*.98, 3, P.fibre, .010)
        for s in (-1, 1):                                    # the turns of it, at either end
            t = np.linspace(.5, 4*TAU, 58)
            q = [V(s*(k/2+r*.36), y+r*.94*a/(4*TAU)*math.cos(a), z+r*.94*a/(4*TAU)*math.sin(a)) for a in t]
            craft.rope(m, q, .0075, P.fibre, "bark", sides=3, col=.55 if row != "hide" else V(.40, .25, .15), tail=False)
    m.solid((0, 0, r*1.3), (l, r*4, r*2.6))
    return m


def smoker(P, seed=0):
    """Split fish on two sticks over a small clay pot of embers. The smoke is a row of kind smoke at z = .30."""
    m, g = Mesh(), np.random.default_rng(seed)
    m.lathe(P.earth, (0, 0, 0), [(.11, 0), (.17, .10), (.16, .20), (.18, .24), (.14, .23), (.12, .12), (.0, .12)], n=11, col=np.array([.9, .8, .7, .75, .4, .15, .10])[:, None]*V(1., .74, .58))
    from lite import hearth
    hearth.fire(m, (0, 0, .13), .094, P.ember, P.wood, logs=0, seed=seed)          # it glows still
    for i in range(2):
        _pole(m, P, spin(i*1.6)*.10+Z*.12, spin(i*1.6+2)*.06+Z*.18, .018, i, sides=5, col=.12)
    for x in (-.42, .42):
        for s in (-1, 1):
            _pole(m, P, (x, s*.20, 0), (x, -s*.03, .86), .017, int(x*9)+s)
        _tie(m, P, V(x, 0, .76), V(1, 0, 0), .05, .05, 3, .007)
    for y in (-.05, .06):
        _pole(m, P, (-.50, y, .74), (.50, y, .74), .013, 5)
        for x in np.arange(-.33, .35, .22):
            hang(m, ("HungFish0", "HungFish1", "HungMeat2", "HungFish3")[round((x+.33)/.22+(y > 0)) % 4], V(x+y*.4, y, .735), g.uniform(-.3, .3))
    m.solid((0, 0, .4), (.95, .40, .8))
    return m

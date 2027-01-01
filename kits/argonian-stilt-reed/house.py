"""Houses: one description, made twice, as the building outside and as the room inside, so that every door, window, post and hatch agrees.

    h = House(COAST, square(4.8, 7.2), openings=[Door(0, 2.4), Win(1, 2.0), Win(1, 5.0)], roof='flare')
    outside(h)      # a Mesh, its floor at z = 0, for the place
    inside(h)       # a Mesh, the same metres, for the room's own cell
    h.doors(), h.windows()        # where they are, as (x, y, z, turn): a thing there looks out along the turn's -y

Walls: reed, mat, wattle, plank, plaster, scraped, scale, croc, eel, shell, brick, clay (stock.People.wall, or `wall=` for this one house).
Roofs: flare (shallow eaves, steep crown), back (a low round back down over the wall), cone (a point), tent (skins to a smoke hole), flat.
"""
from dataclasses import dataclass, field as _f

import shapely
from shapely.geometry import Polygon

from stock import *  # noqa: F403
from stock import BEAST, chart, CHAR, CHECKED, DARK, GLASS, HOURS, IRON, PLASTER, REED, RIVER, SEAR, WATTLE, WOOD, Mesh, V, Z, beasts, chance, cover, craft, dataclass, math, mesh, np, parts, unit, works
import frame

SKINS = ("scraped", "scale", "croc", "eel", "shell")
FLAT = dict(lime="SrLime", plaster=PLASTER, brick="SrBrick", clay="SrClay", white="SrWhite")


@dataclass(frozen=True)
class Door:
    edge: int
    at: float
    floor: int = 0
    wide: float = 1.1
    high: float = 2.05
    name: str = "door"


@dataclass(frozen=True)
class Win:
    edge: int
    at: float
    floor: int = 0
    wide: float = .9
    high: float = .8
    sill: float = 1.0
    prop: bool = True


def square(w, l):
    return ((-w/2, -l/2), (w/2, -l/2), (w/2, l/2), (-w/2, l/2))


def round_(across, n=12, start=None):
    a0 = -math.pi/2-math.pi/n if start is None else start
    return tuple((across/2*math.cos(a0+2*math.pi*i/n), across/2*math.sin(a0+2*math.pi*i/n)) for i in range(n))


def back(w, l, cut=1.2):
    """A long plan with its corners taken off: the round-backed house."""
    x, y = w/2, l/2
    return ((-x+cut, -y), (x-cut, -y), (x, -y+cut), (x, y-cut), (x-cut, y), (-x+cut, y), (-x, y-cut), (-x, -y+cut))


@dataclass
class House:
    who: object
    plan: tuple
    openings: list = _f(default_factory=list)
    high: float = 2.4
    floors: int = 1
    roof: str = "flare"
    over: float = .8
    pitch: float = 1.
    wall: str = None
    wash: tuple = None
    hatch: tuple = None               # (x0, y0, x1, y1) through the lowest floor
    up: tuple = None                  # the same through the floors above it
    smoke: bool = False
    seed: int = 0
    boards: str = "x"
    ground: bool = False              # its lowest wall stands in the wet
    tread: object = None              # the wood of its floors within, where feet have kept it paler than the frame
    sky: str = "day"                  # what its windows show from within: a strip of SrDay, day or dusk
    fine_eaves: bool = False
    coat: float = 1.                  # how thick its thatch is: each course stands so much prouder of the one under it
    drawn: bool = False               # its blinds hang to the sill
    lining: str = None                # what its walls are faced with inside, when that is not what stands outside: "twill"
    gables: tuple = ()                # edges whose wall goes up to the roof: a round-backed house's two ends, where its doors are
    recessed: bool = False            # open outer lights with a deep timber reveal
    continuous: bool = False         # lay plaster across the full storey, cutting out all openings together

    @property
    def stuff(self):
        return self.wall or self.who.wall

    def edge(self, i):
        p = np.asarray(self.plan, float)
        return p[i % len(p)], p[(i+1) % len(p)]

    def _spot(self, o, h):
        a, b = self.edge(o.edge)
        u = unit(b-a)
        p = a+u*o.at
        return (*p, o.floor*self.high+h, math.atan2(u[1], u[0]))

    def doors(self):
        return [(o, self._spot(o, 0.)) for o in self.openings if isinstance(o, Door)]

    def windows(self):
        return [(o, self._spot(o, o.sill)) for o in self.openings if isinstance(o, Win)]


# ---------------------------------------------------------------------------------------------------------------- walls
def planks(m, a, b, z0, high, stock, seed=0, col=.95, ragged=.03, wide=.24):
    """Upright boards from a to b, each its own width, tone and height."""
    R = chance(("planks", seed, tuple(np.round(a, 2))))
    a, b = V(*a[:2], 0), V(*b[:2], 0)
    L = np.linalg.norm(b-a)
    n = max(1, round(L/wide))
    c = np.r_[0, np.sort([(i+R.uniform(-.18, .18))/n for i in range(1, n)]), 1.]*L
    u = unit(b-a)
    o = np.cross(u, Z)
    for s, e in zip(c, c[1:]):
        p = a+u*(s+e)/2+o*R.uniform(-.008, .008)
        craft.member(m, p+Z*(z0-R.uniform(0, ragged)), p+Z*(z0+high+R.uniform(-ragged, ragged)), e-s-R.uniform(.004, .018), .034, stock, R.choice(works.BOARDS), arris=0, up=o, col=np.clip(np.asarray(col)*R.uniform(.72, 1.12), 0, 1.2), seed=R.randrange(999), ends=(False, ragged > .05))


def wicker(m, a, b, z0, high, col=1., seed=0):
    """A wall of broad splints over and under, a hand long and two fingers deep (the lower band of sheets/chart.py), in pieces sewn edge to edge, each a tone of its own, both faces."""
    a, b = np.asarray(a, float)[:2], np.asarray(b, float)[:2]
    L, R = np.hypot(*(b-a)), chance(("wicker", seed, round(z0, 2), round(np.hypot(*(b-a)), 2)))
    n, k, u = max(1, round(L/1.3)), max(1, math.ceil(high/chart.BAND-.05)), (b-a)/L
    run = [R.random() for _ in range(k)]
    for i in range(n):
        c = np.asarray(col, float)*R.uniform(.95, 1.03)
        for j in range(k):
            f = run[j]+L/n*i          # its picture runs on from piece to piece: cut, its stains end in straight edges
            lo, hi = z0+chart.BAND*j, z0+min(high, chart.BAND*(j+1))
            P = [V(*(a+u*L*s), z) for s, z in ((i/n, lo), (min(1, (i+1)/n+.003), lo), (min(1, (i+1)/n+.003), hi), (i/n, hi))]
            v0, v1 = 1-chart.LOW+.0005, 1-chart.LOW+(hi-lo)
            q = [(f, v0), (f+L/n, v0), (f+L/n, v1), (f, v1)]
            m.quad("SrChart", *P, q, c)
            m.quad("SrChart", *[p+V(-u[1], u[0], 0)*.012 for p in P[::-1]], q[::-1], c*.72)          # a splint's thickness behind: in one plane the two faces show through each other in squares


def plait(m, a, b, z0, high, col=1., seed=0, big=2.3):
    """A wall of broad splints, over and under: the sheet's plain weave drawn `big` times its size, in pieces sewn edge to edge, each a tone of its own, both faces."""
    a, b = np.asarray(a, float)[:2], np.asarray(b, float)[:2]
    L, R = np.hypot(*(b-a)), chance(("plait", seed, round(z0, 2), round(np.hypot(*(b-a)), 2)))
    u = (b-a)/L
    tall = REED.tall("cane")*big*.94
    n, k = max(1, round(L/1.1)), max(1, math.ceil(high/tall-.15))
    for i in range(n):
        f, c = R.random(), np.asarray(col, float)*R.uniform(.84, 1.08)
        for j in range(k):
            P = [V(*(a+u*L*s), z0+high*t) for s, t in ((i/n, j/k), ((i+1)/n, j/k), ((i+1)/n, (j+1)/k), (i/n, (j+1)/k))]
            v0 = .03
            v1 = v0+.94*min(1., high/k/tall)
            va, vb = (float(REED.v("cane", v0)), float(REED.v("cane", v1)))[::-1 if j % 2 else 1]
            q = [(f, va), (f+L/n/REED.metres/big, va), (f+L/n/REED.metres/big, vb), (f, vb)]
            m.quad(REED.mat, *P, q, c)
            m.quad(REED.mat, *[p+V(-u[1], u[0], 0)*.012 for p in P[::-1]], q[::-1], c*.72)          # a splint's thickness behind: in one plane the two faces show through each other in squares


def _sewn(m, seed):
    """The seams of a hide wall as they are seen from within: short stitches of cord over each, on the inner side."""
    import pelt
    return lambda A, B, N: pelt.seam(m, A-N*.022, B-N*.022, -N, .0074, .068, .037, np.array([.50, .40, .30]), seed+round(float(A[0, 2])*50), plain=True)


def facing(m, a, b, z0, high, wall, who, wash=(1, 1, 1), inside=False, seed=0, ragged=.0, back_=True, foot=True, crest=True):
    """One plain stretch of wall, a to b with the outside on the right hand."""
    seed = abs(int(seed))
    a, b = np.asarray(a, float)[:2], np.asarray(b, float)[:2]
    L = np.hypot(*(b-a))
    if L < .04 or high < .04:
        return
    u = (b-a)/L
    o = V(u[1], -u[0], 0)
    wash = np.asarray(wash, float)
    if wall == "reed":
        cover.reed_wall(m, a, b, z0, high, REED, col=np.asarray(who.tint)*wash, seed=seed, ragged=ragged, ties=(.10, .52, .92) if high > 1.2 else (.5,))
    elif wall == "twill":
        import finery
        finery.twill(m, a, b, z0, high, -o if inside else o, who.wood, np.asarray(who.tint)*wash, seed)
    elif wall == "mat":
        cover.mat(m, a, b, z0, high, REED, col=np.asarray(who.tint)*wash, seed=seed)
    elif wall == "wattle":
        weave(m, a, b, z0, high, np.asarray(who.tint)*wash, seed, close=inside)
        n = max(1, round(L/(.62 if inside else .8)))
        for i in range(n+1):          # the uprights it is tied to, on the side you see
            p = V(*(a+u*np.clip(L*i/n, .02, L-.02)), z0)
            side = -o if inside else o
            r_ = .032 if inside else .038
            if inside:
                works.pole(m, p+side*.026-Z*.02, p+side*.026+Z*high, r_, who.wood, seed=i+seed+7, sides=5, col=.80, caps=(False, False))
                if high > 1.2 and 0 < i < n:
                    for t in (.24, .70):
                        craft.bind(m, p+side*.026+Z*(high*t+.05*math.sin(i*2.3+seed)), Z, r_, 2, REED, .012, sides=5, col=.85)
            else:
                works.pole(m, p+side*.034-Z*.05, p+side*.034+Z*(high+.02), r_, who.wood, seed=i+seed, sides=5, col=.85, caps=(False, False))
        R_ = chance(("withy", seed, round(L, 2), inside))
        for k in range(round(L*high*(1.1 if inside else .5))):          # an end that sprang out of the weave
            s_, z_ = R_.uniform(.05, .95)*L, z0+R_.uniform(.04, .96)*high
            l_, d_ = R_.uniform(.25, .7)*(1 if R_.random() < .5 else -1), (-o if inside else o)
            e_ = min(max(s_+l_, .02), L-.02)
            craft.rope(m, [V(*(a+u*s_), z_)+d_*.008, V(*(a+u*(s_+e_)/2), z_+.004)+d_*.020, V(*(a+u*e_), z_+R_.uniform(-.02, .02))+d_*R_.uniform(.012, .034)], R_.uniform(.006, .009), REED, "bark", sides=3, tail=False, col=np.asarray(who.tint)*wash*R_.uniform(.55, .95))
        for t in ((.5,) if not inside else ()) if high > 1 else ():          # a pair of withies that ties the uprights together
            for d_ in (-.014, .014):
                craft.rope(m, [V(*(a+u*L*q), z0+high*t+d_+.006*math.sin(i*2.1))+o*(.060+.014*(i % 2)) for i, q in enumerate(np.linspace(0, 1, max(3, 2*n+1)))], .015, REED, "bark", sides=4, tail=False, col=.8)
    elif wall == "matband":          # plain cane with two woven bands along it, each between two withies
        for z1, z2, r_ in ((0., .86, "cane"), (.86, .98, "mat"), (.98, 1.24, "cane"), (1.24, 1.60, "mat"), (1.60, 1.86, "cane"), (1.86, 1.98, "mat"), (1.98, 9., "cane")):
            lo, hi = max(z0, z1), min(z0+high, z2)
            if hi-lo > .02:
                if r_ == "cane":
                    wicker(m, a, b, lo, hi-lo, np.asarray(who.tint)*wash, seed)
                else:
                    cover.mat(m, a, b, lo, hi-lo, REED, col=np.asarray(who.tint)*wash*.95, seed=seed, row=r_)
                if z2 < 9 and hi == z2:
                    for d in (o*.03, -o*.03):
                        works.pole(m, V(*(a), hi)+d, V(*(b), hi)+d, .013, who.wood, sides=4, col=.8, caps=(False, False), taper=1.)
    elif wall == "charred":          # burnt props side by side, and reed between them where there were not enough
        n = max(1, round(L/.56))
        R_ = chance(("char", seed, round(L, 2)))
        if inside:          # no light comes between two boards
            q_ = [V(*a, z0)+o*.06, V(*b, z0)+o*.06, V(*b, z0+high)+o*.06, V(*a, z0+high)+o*.06]
            m.quad(DARK.mat, *(q_ if mesh.normal(q_) @ o < 0 else q_[::-1]), [(0, .1), (L/2, .1), (L/2, .12), (0, .12)], .10)
        for k in range(n):
            p, q = a+u*L*k/n, a+u*L*(k+1)/n
            if (k+seed) % 2 or n == 1 or high < .9 or (k*3+seed) % 7 == 0:
                nb = max(1, round(np.hypot(*(q-p))/.21))
                for b_ in range(nb):          # props split and set side by side, some burnt to coal, some only smoked, each proud of the next or behind it
                    c_ = p+(q-p)*(b_+.5)/nb
                    top_ = high+.05 if inside else high-R_.uniform(0, .05)          # seen from the room they run up behind the wall plate
                    burnt_ = R_.random() < .5
                    out_ = V(*o[:2], 0)*(R_.uniform(-.018, .018)*(1. if foot else .2)+(.022 if inside else 0))
                    w_ = np.hypot(*(q-p))/nb
                    craft.member(m, V(*c_, z0)+out_, V(*(c_+(q-p)/nb*R_.uniform(-.05, .05)), z0+top_)+out_, w_*R_.uniform(.90, 1.0), R_.uniform(.085, .115), (CHECKED if inside else CHAR if R_.random() < .85 else SEAR) if burnt_ else DARK, R_.choice(works.BOARDS), up=(*o[:2], 0), arris=.018, col=R_.uniform(.8, 1.) if burnt_ else np.array([1.5, 1.22, .98])*R_.uniform(.72, 1.15), seed=seed+k*7+b_, ends=(False, high-top_ > .02))
            else:
                if inside:          # lined with stitched cane: it is looked at from two steps away
                    import handworn
                    handworn.lining(m, p, q, z0, z0+high, o, col=np.asarray(who.tint)*wash*(.96, .97, 1.02), seed=seed*9+k, sprung=0)
                else:
                    cover.withy(m, p, q, z0, z0+high, WATTLE, col=np.asarray(who.tint)*wash*(1.12, .98, .84), seed=seed+k, true=True)
                for z_ in (.10, .5, .92):          # the lath that holds it, tied at both ends
                    d_ = o*(-.022 if inside else .022)
                    works.pole(m, V(*(p-u*.03), z0+high*z_)+d_, V(*(q+u*.03), z0+high*z_)+d_, .014, who.wood, sides=5, col=.9, seed=seed+k, taper=1., caps=(False, False))
    elif wall == "plank":
        planks(m, a, b, z0, high, who.wood, seed, col=wash, ragged=ragged or .02)
    elif wall in SKINS:
        bow = .03
        S = lambda s, t: V(*(a+u*L*s), z0+high*t)+o*bow*4*s*(1-s)*math.sin(math.pi*min(max(t, 0), 1))
        beasts.hide(m, S, BEAST, wall, out=o, col=wash, seed=seed, back=.62, **(dict(sewn=_sewn(m, seed), fine=2, wide=.25) if inside else {}))
        if inside and high > 1. and L < np.hypot(*(b-a))+1 and L < 1.15:          # where it meets the piece over and under a window, the two are sewn together
            import pelt
            for s in (.012, .988):
                E = np.array([S(s, t)-o*.020 for t in np.linspace(.02, .98, 9)])
                pelt.seam(m, E-V(*u, 0)*.004, E+V(*u, 0)*.004, -o, .0068, .075, .036, np.array([.50, .40, .30]), seed+int(s*9), plain=True)
    else:
        mat = FLAT[wall]
        A, B = V(*a, z0), V(*b, z0)
        for side in ((1,) if not inside else (-1,)) if not back_ else (1, -1):
            p, q = (A, B) if side > 0 else (B, A)
            d = o*(.07 if side > 0 else -.07)
            f = mesh.Face(p+d, q+d, p+d+Z*high, q+d+Z*high)
            f.u0 = (seed*1.37) % 4
            if mat in (PLASTER,"SrLime"):
                parts.walled(m, f, mat, tint=lambda P: np.ones((len(P), 3))*wash, lay=parts.Lay(f, mat, ground=foot, crest=crest))
            else:
                parts.walled(m, f, mat, tint=lambda P: np.ones((len(P), 3))*wash)


def weave(m, a, b, z0, high, col=1., seed=0, close=False, both=True, foot=None):
    """The kit's own withies from a to b (cover.withy)."""
    cover.withy(m, a, b, z0, z0+high, WATTLE, col=col, seed=seed, close=close, both=both, foot=foot, true=True)


def wall(m, h, i, z0, high, inside=False, floor=0, low=0.):
    """One side of a house between its corner posts, its openings framed."""
    a, b = h.edge(i)
    L = np.hypot(*(b-a))
    u = (b-a)/L
    who, wash = h.who, h.wash or h.who.wash
    P = lambda s: a+u*s
    O = sorted([o for o in h.openings if o.edge % len(h.plan) == i and o.floor == floor], key=lambda o: o.at)
    kw = dict(wall=h.lining if inside and h.lining else h.stuff, who=who, wash=wash, inside=inside)
    if h.continuous and kw["wall"] in ("lime","plaster"):
        mat = FLAT[kw["wall"]]
        holes = []
        for o in O:
            s,e = o.at-o.wide/2,o.at+o.wide/2
            y = low+(0 if isinstance(o, Door) else o.sill)
            holes.append([(s,y),(e,y),(e,y+o.high),(s,y+o.high)])
            frame_(m,h,V(*P(o.at),z0+y-low),u,o,inside)
        # Work in the direction of each face. The back has its own origin.
        for sign in (1,-1):
            p,q = (a,b) if sign==1 else (b,a)
            v = V(u[1],-u[0],0)*sign*.07
            x,y = V(*p,z0-low)+v,V(*q,z0-low)+v
            f = mesh.Face(x,y,x+Z*(high+low),y+Z*(high+low))
            f.u0 = ((h.seed+7*i+31*floor)*1.37)%4 + (0 if inside else (h.seed%5)*.81+floor*.66)
            cuts = holes if sign==1 else [[(L-j,k) for j,k in hole] for hole in holes]
            parts.walled(m,f,mat,cuts,tint=lambda P:np.ones((len(P),3))*wash,
                         lay=parts.Lay(f,mat,ground=floor==0,crest=floor==h.floors-1))
    else:
        at = 0.
        for k, o in enumerate(O):
            s, e = o.at-o.wide/2, o.at+o.wide/2
            y0 = 0. if isinstance(o, Door) else o.sill
            facing(m, P(at), P(s), z0-low, high+low, seed=h.seed+i*7+k, **kw)
            facing(m, P(s), P(e), z0+y0+o.high, high-y0-o.high, seed=h.seed+i*7+k+40, foot=False, **kw)
            if y0:
                facing(m, P(s), P(e), z0-low, y0+low, seed=h.seed+i*7+k+80, crest=False, **kw)
            frame_(m, h, V(*P(o.at), z0+y0), u, o, inside)
            at = e
        facing(m, P(at), P(L), z0-low, high+low, seed=h.seed+i*7+9, **kw)
    n = V(u[1], -u[0], 0)
    if not O or not any(isinstance(o, Door) for o in O):
        m.solid((*(a+b)/2, z0+high/2), (L, .16, high), math.atan2(u[1], u[0]))
    else:
        at = 0.
        for o in [o for o in O if isinstance(o, Door)]:
            s, e = o.at-o.wide/2, o.at+o.wide/2
            for p, q, lo, hi in ((at, s, 0, high), (s, e, o.high, high)):
                if q-p > .03 and hi-lo > .03:
                    m.solid((*P((p+q)/2), z0+(lo+hi)/2), (q-p, .16, hi-lo), math.atan2(u[1], u[0]))
            at = e
        if L-at > .03:
            m.solid((*P((at+L)/2), z0+high/2), (L-at, .16, high), math.atan2(u[1], u[0]))
    return n


PANE = np.array([.80, .66, .46])          # light through a reed blind, seen from outside
def blind(m, p, u, n, w, t, foot, wood, R):
    """A blind of split reed before a window, seen from the room: rolled part up on its head, sewn with cords, its last lath hanging `foot` over the sill, the cords' ends weighted."""
    k, z = 0, foot
    step = .0195
    d = -n*.045
    sway = R.uniform(-.012, .012)
    N = int((t-.05-foot)/step)
    worn = [R.uniform(0, 6.3) for _ in range(3)]
    for k in range(N):
        z = foot+(k+.5)*step
        tilt = sway*(1-k/N)
        r = .0092*R.uniform(.82, 1.1)
        c = np.array(R.choice(((1., .88, .66), (.94, .86, .70), (.80, .76, .68), (1.04, .84, .56))))*R.uniform(.50, 1.02)*(.90+.14*math.sin(.35*k+worn[0]))
        if R.random() < .06:          # one is gone, or has slipped
            tilt += R.choice((-1, 1))*R.uniform(.004, .012)
        a, b = p-u*(w/2-.03-R.uniform(0, .012))+d+Z*(z-tilt), p+u*(w/2-.03-R.uniform(0, .012))+d+Z*(z+tilt)
        f = R.random()
        q = [(Z*.95-n*.3)*r, -n*r*1.15, (-Z*.95-n*.3)*r]
        v = [float(REED.v("bark", y)) for y in (.05, .5, .95)]
        for i in (0, 1):
            craft._quad(m, REED.mat, [a+q[i], b+q[i], b+q[i+1], a+q[i+1]], [(f, v[i]), (f+w/2, v[i]), (f+w/2, v[i+1]), (f, v[i+1])], c, [unit(q[i]), unit(q[i]), unit(q[i+1]), unit(q[i+1])])
    c, r0, k = p+d*1.35+Z*(t-.052), .044, 9          # what is rolled up on its head: splints side by side round a roll, its end let into a groove
    o, half = np.cross(u, Z), w/2-.02
    A = np.linspace(0, math.tau, 2*k+1)
    ring = [c+(o*math.cos(a)+Z*math.sin(a))*r0*(1.06 if j % 2 else .90) for j, a in enumerate(A)]
    f = R.random()
    G = np.array([[q+u*x for q in ring] for x in (-half, half)])
    vs = np.array([float(REED.v("bark", .95 if j % 4 == 1 else .5 if j % 2 else .05)) for j in range(2*k+1)])
    tone = np.array([1. if j % 2 else .34 for j in range(2*k+1)])*np.array([R.uniform(.72, 1.) if j % 2 else 1. for j in range(2*k+1)])
    m.grid(REED.mat, G, np.array([[(f, v) for v in vs], [(f+w/REED.metres, v) for v in vs]]), np.broadcast_to(tone[None, :, None]*np.array([1., .90, .72]), (2, 2*k+1, 3)), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-c) < 0))
    for s in (-1, 1):
        craft.turned(m, c+u*s*half, u*s, [(0, r0*.95), (.001, r0*.5), (-.004, r0*.3), (-.004, .001)], REED, "bark", sides=11, col=(.62, .55, .42))
    for x in ((-w*.34, 0, w*.34) if w > .7 else (-w*.28, w*.28)):          # looped up on cord, and the loop's end tied down
        for j, sl in ((-1, .010), (1, -.006)):          # two turns of cord, each askew: round, or from below they read as tabs
            craft.rope(m, [c+u*(x+j*.006+sl*math.cos(a))+(o*math.cos(a)+Z*math.sin(a))*(r0+.007) for a in np.linspace(0, math.tau, 11)], .0050, REED, sides=3, tail=False, col=.72)
        craft.rope(m, [c+u*x+o*(r0+.008), c+u*(x+.012)+o*(r0+.014)-Z*.05, c+u*(x+.004)+o*(r0+.006)-Z*.10], .0042, REED, sides=3, tail=False, col=.7)
    q0, rf = p+d*1.25+Z*(foot-.014), .030          # its foot: the last splints rolled round a rod, tied in, a loop of cord at each tie to lift it by
    ring = [(o*math.cos(a)+Z*math.sin(a))*rf*(1.07 if j % 2 else .90) for j, a in enumerate(A)]
    G = np.array([[q0+u*x+Z*sway*2*x/w+q for q in ring] for x in (-half-.015, 0, half+.015)])
    m.grid(REED.mat, G, np.array([[(f+.3+x, v) for v in vs] for x in (0, w/2/REED.metres, w/REED.metres)]), np.broadcast_to(np.roll(tone, 3)[None, :, None]*np.array([.98, .84, .62]), (3, 2*k+1, 3)), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-q0) < 0))
    for s in (-1, 1):
        e_ = q0+u*s*(half+.015)+Z*sway*s
        craft.turned(m, e_, u*s, [(0, rf*.95), (.001, rf*.6), (-.004, rf*.5), (-.004, .001)], REED, "bark", sides=11, col=(.50, .43, .32))
        works.pole(m, e_-u*s*.02, e_+u*s*.035, .010, wood, sides=6, col=1., taper=1.)
    X = (-w*.36, -w*.12, w*.12, w*.36) if w > .7 else (-w*.30, w*.30)
    for i, x in enumerate(X):
        for j, sl in ((0, .008),):          # a turn round the rolled foot
            craft.rope(m, [q0+Z*sway*2*x/w+u*(x+j*.006+sl*math.cos(a))+(o*math.cos(a)+Z*math.sin(a))*(rf+.006) for a in np.linspace(0, math.tau, 9)], .0052, REED, sides=3, tail=False, col=.70)
        if i % 3:
            craft.rope(m, [q0+u*(x+.022*math.sin(a))-n*(rf+.006)-Z*(.030-.030*math.cos(a)) for a in np.linspace(0, math.tau, 7)], .0036, REED, sides=3, tail=False, col=.75)
        end = foot-.046 if i % 3 else foot-min(foot-.03, R.uniform(.13, .20))
        craft.rope(m, [p+u*x+d*1.32+Z*(t-.02), p+u*x+d*1.32+Z*foot, p+u*x+d*1.2+Z*end], .0038, REED, sides=3, tail=False, col=.55)
        if not i % 3:
            craft.turned(m, p+u*x+d*1.2+Z*(end+.012), -Z, [(0, .006), (.012, .015), (.040, .013), (.052, .004)], BEAST, "scraped", sides=6, col=(.80, .42, .22))


def slats(m, p, u, n, w, t, R):
    """A shutter of split burnt lath on three ropes, for a window of the mine people."""
    step = .066
    for k in range(int(t/step)):
        z, a_ = (k+.5)*step, R.uniform(-.008, .008)
        craft.member(m, p-u*(w/2-.02)-n*.045+Z*(z-a_), p+u*(w/2-.02)-n*.045+Z*(z+a_), .016, step*R.uniform(.62, .86), CHAR if R.random() < .15 else DARK, R.choice(works.BOARDS), up=unit(Z-n*.35), arris=.004, col=R.uniform(.9, 1.3)*np.array([1., .86, .72]), seed=R.randrange(999), ends=(False, False))
    for x in (-w*.34, 0, w*.34):
        craft.rope(m, [p+u*x-n*(.062+.010*(i % 2))+Z*z for i, z in enumerate(np.linspace(t-.01, .01, 9))], .010, REED, sides=5, tail=False, col=.7)


def frame_(m, h, p, u, o, inside):
    """The frame of a door or a window at p (the middle of its foot), and a window's pane and shutter."""
    u = V(*u, 0)
    n = V(u[1], -u[0], 0)
    burnt = h.stuff == "charred"
    w, t, wood = o.wide, o.high, h.who.wood
    thick = .20 if h.stuff in FLAT else .14
    R = chance((h.seed, o.edge, o.at, o.floor))
    for s in (-1, 1):
        craft.member(m, p+u*s*(w/2+.03)-Z*(.06 if isinstance(o, Win) else .02), p+u*s*(w/2+.03)+Z*(t+.05), .09, thick, wood, "beam0", up=n, col=.95, seed=R.randrange(99), ends=(False, True))
    craft.member(m, p-u*(w/2+.17)+Z*(t+.05), p+u*(w/2+.17)+Z*(t+.05), thick+.04, .10, wood, "beam1", col=.92, seed=R.randrange(99))
    if isinstance(o, Win):
        deep = .012 if inside else 0
        craft.member(m, p-u*(w/2+.15)-Z*.04-n*deep, p+u*(w/2+.15)-Z*.04-n*deep, thick+.10+2*deep, .075, wood, "beam1", col=.98, seed=R.randrange(99))
        q = [p+u*x+Z*y for x, y in ((-w/2, 0), (w/2, 0), (w/2, t), (-w/2, t))]
        U = R.random()
        uv = [(U, 0), (U+w, 0), (U+w, t), (U, t)]
        if h.recessed and not inside:
            import lake
            lake.reveal(m,p,u,n,w,t,o.edge==0 and w>2,h.seed+int(o.at*10))
            if h.floors==1 and o.edge==0 and w>2:
                for j in range(6):
                    z=t*(j+.5)/6
                    craft.member(m,p-n*.57-u*(w/2)+Z*z,p-n*.57+u*(w/2)+Z*z,
                                 .047,t/6+.002,wood,"board1",seed=j,col=.31)
            else:
                q = [v-n*.57 for v in q]
        if inside or not (h.recessed and h.floors==1 and o.edge==0 and w>2):
            m.quad("SrGlass", *q, uv, PANE if not h.recessed or inside else PANE*.17)
            if not inside:
                m.quad("SrGlass", *q[::-1], uv[::-1], PANE)
        if inside:          # seen from the room: the day, a hand behind, and before it a blind that is never quite down
            back = [x+n*.05 for x in q]
            k = HOURS.index(h.sky)
            y0, y1 = 1-(k+.97)/len(HOURS), 1-(k+.03)/len(HOURS)
            day = [(U, y0), (U+w/2, y0), (U+w/2, y1), (U, y1)]
            m.quad("SrDay", *back[::-1], day[::-1], 1.)
            if burnt:
                slats(m, p, u, n, w, t, R)
            else:
                blind(m, p, u, n, w, t, .012 if h.drawn else t*(.20+.26*((o.at*7+o.edge*3) % 1)), wood, R)
        if not inside and o.prop:          # a mat on a frame, propped out from its head
            A = p+Z*(t+.10)+n*(thick/2+.03)
            d = unit(n*.80-Z*.62)
            g = [A-u*(w/2+.08), A+u*(w/2+.08), A+u*(w/2+.06)+d*(t*.95), A-u*(w/2+.06)+d*(t*.95)]
            cover.mat_over(m, g, REED, fringe=.07, col=.95, seed=R.randrange(99), out=(n[0], n[1], 1.))
            for s in (-1, 1):
                works.pole(m, p+u*s*(w/2-.05)+n*(thick/2)+Z*.02, A+u*s*(w/2-.05)+d*(t*.86)-Z*.02, .018, wood, seed=3, sides=5, col=.9)


def leaf(who, w=1.1, high=2.05, kind="reed", seed=0):
    """A door's leaf, its foot's middle at 0, looking to -y. kind: reed, plank, hide or odd (boards from somewhere else)."""
    m = Mesh()
    w, high = w-.03, high-.03
    if kind in ("plank", "odd"):
        R = chance((kind, seed))
        planks(m, (-w/2, 0), (w/2, 0), .02, high-.03, who.wood, seed, ragged=.03 if kind == "odd" else .004, col=1.)
        for y in (.32, high-.38):
            for s in (-1, 1):
                tilt = R.uniform(-.05, .05) if kind == "odd" else 0
                craft.member(m, (-w/2+.03, s*.036, y-tilt), (w/2-.03, s*.036, y+tilt), .038, .13, who.wood, "beam1", up=(0, 0, 1), col=.9, seed=int(y*9))
        for s in (-1, 1):
            craft.member(m, (-w/2+.07, s*.035, .40), (w/2-.07, s*.035, high-.45), .034, .11, who.wood, "beam0", up=(0, 0, 1), col=.85, seed=5)
    elif kind == "hide":
        S = lambda u, t: V(-w/2+w*u, -.03*math.sin(math.pi*u)-.05*(1-t)*math.sin(5*u), .04+(high-.04)*t)
        beasts.hide(m, S, BEAST, who.wall if who.wall in SKINS else "scraped", out=(0, -1, 0), back=.7, seed=seed, wide=.22)
        works.pole(m, (-w/2, 0, high-.02), (w/2, 0, high-.02), .028, who.wood, sides=6)
        works.pole(m, (-w/2+.05, -.02, .06), (w/2-.05, -.02, .06), .024, who.wood, sides=6)
    else:
        cover.reed_wall(m, (-w/2, 0), (w/2, 0), .02, high-.04, REED, col=np.asarray(who.tint)*.95, seed=seed, ragged=.0)
        for x in (-w/2+.03, w/2-.03):
            works.pole(m, (x, -.02, 0), (x, -.02, high), .034, who.wood, seed=int(x*9), sides=6)
        for y in (.10, high*.52, high-.10):
            for s in (-1, 1):
                works.pole(m, (-w/2, s*.045, y), (w/2, s*.045, y), .022, who.wood, seed=int(y*9)+s, sides=5)
            for x in (-w/2+.03, w/2-.03):
                craft.turns(m, (x, 0, y), Z, .13, .13, 3, .010, REED)
    q = V(w/2-.13, 0, 1.02)
    for s in (-1, 1):
        craft.rope(m, [q+V(0, s*.05, .06), q+V(.02, s*.10, -.02), q+V(0, s*.05, -.10)], .013, REED, sides=5)
    m.solid((0, 0, high/2), (w, .10, high))
    return m


# ---------------------------------------------------------------------------------------------------------------- roofs
def section(kind, reach, pitch):
    """Height over the eave at a distance in from it."""
    D = max(reach, .1)
    if kind == "back":
        return lambda d: D*pitch*.95*(1-(1-min(max(d/D, 0), 1))**2.1)
    if kind == "flare":
        return lambda d: D*pitch*(.52*min(max(d/D, 0), 1)+.62*min(max(d/D, 0), 1)**2.2)
    return lambda d: d*pitch


def fine_eaves(m, start):
    """Repeat each tuft across a wide lip instead of stretching its straw."""
    parts = m.parts[REED.mat]
    low, high = sorted(REED.v("fringe", t) for t in (0.,1.))
    for j in range(start,len(parts)):
        P,UV,C,N = parts[j]
        if len(P)!=2 or UV[...,1].min()<low or UV[...,1].max()>high:
            continue
        if abs(UV[0,0,0]-UV[0,1,0])>1e-6:
            continue
        width = np.linalg.norm(P[0,0]-P[0,1])
        if width<.31:
            continue
        # Both ends of a bent tuft share their cut. Keep the sheet cell
        # and split along the two edges that run across the straw.
        def half(a):
            p,q,r,s=a[0,0],a[0,1],a[0,2],a[1,2]
            b,c=(p+q)/2,(r+s)/2
            return np.array([[p,b,c],[p,c,s],[b,q,r],[b,r,c]])
        parts[j] = half(P),np.tile(UV,(2,1,1)),half(C),half(N)


def roof(m, h, z, inside=False, seed=0):
    """The roof over a plan whose walls end at z. Returns the height of its ridge."""
    p, who, R = np.asarray(h.plan, float), h.who, chance((h.seed, "roof"))
    if h.roof in ("tile", "striped"):
        import lake
        return lake.tiles(m, h, z, inside)
    tint_ = np.asarray(who.tint, float)
    c = p.mean(0)
    if h.roof == "flat":
        return z
    if h.roof == "tent":          # skins from the wall's head to a ring at the top, their poles standing out of it
        r = np.hypot(*(p-c).T).max()
        top, n = z+r*.95*h.pitch, len(p)
        hole = .34
        k = 1.12 if not inside else 1.02
        for i in range(n):
            a, b = p[i], p[(i+1) % n]
            S = lambda u, t, a=a, b=b: V(*(c+((a-c)*(1-u)+(b-c)*u)*(k+(hole/r-k)*t)), z-.20*(not inside)+(top-z+.20*(not inside))*t-.10*math.sin(math.pi*t)-.08*math.sin(math.pi*u)*(1-t))
            beasts.hide(m, S, BEAST, h.stuff if h.stuff in SKINS else "scraped", out=lambda u, t, a=a, b=b: V(*((a+b)/2-c), 1.2), seed=seed+i, back=.6, col=np.asarray(h.wash)*(.86, .84, .80) if inside and h.wash else who.wash, **(dict(sewn=_sewn(m, seed+i), fine=2, wide=.3) if inside else dict(wide=.6)))
            q = V(*(c+(a-c)*1.02), z-.12)
            e = V(*c, top)+(V(*c, top)-q)*(R.uniform(.12, .30) if not inside else .02)
            works.pole(m, q-Z*(.03 if not inside else .10), e-Z*(.02 if not inside else .16), .045, who.wood, seed=i, sides=6)
        craft.bind(m, (*c, top+.02), Z, .30, 4, REED, .03, sides=8)
        if not inside:
            # Stay within the drooping skin along the overhang.
            m.hull([V(*(c+(q-c)*1.025), z-.1) for q in p]+[V(*c, top)])
        return top
    over = h.over if not inside else .18
    G = tuple(h.gables)
    D0 = parts.reach(parts.inset(p, [-(.55 if i in G else h.over) for i in range(len(p))]), G)
    f0 = section(h.roof, D0, h.pitch)
    base = z-f0(h.over)+.03
    sec = (lambda d: f0(d)) if not inside else (lambda d: f0(d+h.over-over))
    tone = lambda q: 1.-.34*float(np.clip((q[2]-(base+f0(D0)*.80))/(f0(D0)*.25+.01), 0, 1))*h.smoke
    laths = max(2, round(np.hypot(D0-h.over, f0(D0)-f0(h.over))/.66))          # rows of withy between wall and ridge
    lines = [k/laths for k in range(1, laths)]

    big_ = np.ptp(p[:, 0])*np.ptp(p[:, 1]) > 45
    wide_ = np.ptp(p[:, 0])*np.ptp(p[:, 1]) > 62          # a hall: its roof is farther off, and there is more of it
    soot = np.array([.50, .48, .46])*(.62 if h.stuff == "charred" else 1.)          # what years of smoke leave on straw

    def lining(m, S, normal):
        if h.stuff == "charred":          # boarded over, and the smoke of the fire on it
            g_ = np.array([[S(u, d)+normal(u, d)*.006 for u in np.linspace(0, 1, 5)] for d in np.linspace(0, .999, 9)])          # black behind the butts, where the day came through
            f_ = np.cross(g_[4, 3]-g_[4, 2], g_[5, 2]-g_[4, 2]) @ -normal(.5, .5) > 0
            m.grid(PLASTER, g_, np.stack(np.broadcast_arrays(np.linspace(0, 2, 5)[None], np.linspace(0, 1, 9)[:, None]), -1), np.full((9, 5, 3), .02), False, flip=not f_)
            cover.sarking(m, S, normal, DARK, (0., .999), board=.085, col=np.array([.92, .80, .68]), seed=h.seed+int(abs(S(.5, .2)[0]*7+S(.5, .2)[1]*13)))
            return
        cuts, s_ = [0., *[(over+t*(D0-h.over))/(D0-h.over+over) for t in lines], .999], h.seed+int(abs(S(.5, .2)[0]*7+S(.5, .2)[1]*13))
        big = np.ptp(p[:, 0])*np.ptp(p[:, 1]) > 45          # a bigger roof is farther off: broader locks, fewer
        cover.combed(m, S, normal, WATTLE, cuts, **(dict(wide=.95, pitch=.50, long=.68, slack=.03, across=1) if wide_ else dict(wide=.62, pitch=.45, long=.62, across=1, slack=.22) if big else dict(wide=.36, pitch=.27, slack=.6)), bays=True, **STRAW, root=.34, feet=(.90, .60), coat=.62, col=tint_*soot*(np.array([1.05, .96, .88]) if h.stuff == "wattle" else np.array([1.3, 1.16, 1.04])), seed=s_, tint=tone)
    first = len(m.parts.get(REED.mat,()))
    peak = cover.thatch_roof(m, p, base, sec, REED if not inside else of(REED, coat=False), over=over, gables=G, gable_over=.55 if not inside else .02, thick=.15*h.coat, cap=not inside, cap_r=.17, col=tint_, seed=h.seed, course=.72, sheaf=.6, tint=tone, wood=None, under=lining if inside else True)          # from a room only its lining is seen
    top = peaks(p, h.over, f0, base) if not G else [(V(c[0], y, base+f0(_side(h, np.array([c[0], y])))), None) for y in (p[:, 1].min()+.1, p[:, 1].max()-.1)]
    if h.fine_eaves and not inside:
        fine_eaves(m,first)
    if G:
        gable(m, h, z, base, f0, inside)
    if not inside:
        for q, r_ in top:
            crown(m, q+Z*.42*(h.coat-1), who, h.seed, len(top) == 1, 1+.5*(h.coat-1))
        m.hull([V(*(c+(q-c)*1.02), z) for q in p]+[q for q, _ in top])
        o = parts.inset(p, [-(.55 if i in G else h.over+.12) for i in range(len(p))])          # the eaves, which a deck above may be stepped off onto
        for i in range(len(p)):
            j = (i+1) % len(p)
            if i not in G and len(o) == len(p):
                m.hull([V(*q, base+dz) for q in (o[i], o[j]) for dz in (-.02, .10)]+[V(*q, z+dz) for q in (p[i], p[j]) for dz in (-.05, .10)])
    else:          # rafters to the crown, laths behind them, and a lashing wherever two cross
        burnt = h.stuff == "charred"
        wood = DARK if burnt else who.wood
        K = [q-Z*.17 for q, _ in top]
        n = len(p)
        r0 = .066 if burnt else .058
        dark_ = .76
        for i in range(n):
            a, b = p[i], p[(i+1) % n]
            L = np.hypot(*(b-a))
            if i in G:
                continue
            fan = []
            for s in [*(np.linspace(0, 1, max(1, round(L/(.72 if burnt else .95)))+1))]:
                q = V(*(a+(b-a)*s), z)
                k = min(K, key=lambda k: np.hypot(*(k-q)[:2]))
                if 0 < s < 1 and len(K) > 1 and abs(np.dot(unit((K[1]-K[0])[:2]), unit(b-a))) > .7:          # a common rafter meets the ridge square
                    d = unit(K[1]-K[0])
                    k = K[0]+d*np.clip((q-K[0]) @ d, 0, np.linalg.norm(K[1]-K[0]))
                path = [q+(k-q)*t for t in (0, *lines, 1)]
                for w in path[1:-1]:
                    dd = np.hypot(*(w-q)[:2])/max(np.hypot(*(k-q)[:2]), 1e-6)
                    w[2] = base+f0(h.over+dd*(D0-h.over))-.165
                path[0] = q+V(*(unit((a+b)/2-c)*.12), -.13) if burnt else q-Z*.06          # a burnt room's rafters are let into the plate
                fan.append(path)
                if s < 1:
                    r_ = r0*(1.12 if not s else R.uniform(.86, 1.04))
                    coal_ = burnt and (i*7+int(s*9)) % 4 == 1          # one in four went deep
                    if burnt:          # it follows the boards' own bend down to the plate, or they would swallow its foot
                        low = [q+(k-q)*(lines[0]*e_) for e_ in (.12, .40, .70)]
                        for w in low:
                            dd = np.hypot(*(w-q)[:2])/max(np.hypot(*(k-q)[:2]), 1e-6)
                            w[2] = base+f0(h.over+dd*(D0-h.over))-.14
                        path = [path[0], *low, *path[1:]]
                    limb(m, path, r_, CHECKED if coal_ else wood, 8 if burnt else 6 if wide_ else 7, 1. if coal_ else np.array([1.25, 1.06, .88]) if burnt else dark_, i*7+int(s*9))
            inward = unit(V(*(c-(a+b)/2), 0)*.6-Z)
            if burnt:          # the plate the rafters' feet are let into, proud of the wall: no foot ends in the air
                n_ = V(*unit(c-(a+b)/2), 0)*.07
                craft.member(m, V(*a, z-.19)+n_, V(*b, z-.19)+n_, .16, .19, DARK, f"beam{i % 2}", up=Z, arris=.02, col=np.array([1.25, 1.06, .88]), seed=i+31)
            for t in range(1, len(lines)+1):
                line = [f[t]+inward*(r0+.030)*(1 if burnt else -1) for f in fan]          # boarded, the pole runs under the rafters; thatched, the thatch lies on it
                line[0], line[-1] = line[0]-V(*(unit(b-a)*.05), 0), line[-1]+V(*(unit(b-a)*.05), 0)
                if np.linalg.norm(line[-1]-line[0]) < .25:
                    continue
                limb(m, line, R.uniform(.034, .041)*(1.15 if burnt else 1.), WOOD if burnt else who.wood, 5 if wide_ else 6, np.array([.62, .53, .44]) if burnt else dark_*.95, i*5+t)
                for e, f in enumerate(fan[:-1]):
                    if np.linalg.norm(line[min(e+1, len(line)-1)]-line[max(e-1, 0)]) > .30 and not (wide_ and t > 1 and (e+t) % 2):          # high in a hall only every other tie is made: the rest nobody can make out
                        if burnt:
                            cross(m, line[e], V(*(b-a), 0), f[t+1]-f[t-1], inward, .040, REED, seed=e+t, fine="near" if t == 1 else True, back=r0+.02)
                        else:
                            cross(m, f[t], f[t+1]-f[t-1], V(*(b-a), 0), inward, r0*(1.12 if not e else 1.), REED, seed=e+t, fine=None if wide_ or (big_ and t > 1) else "near" if t == 1 and e % 2 and not big_ else t <= 1)
        for q in K:
            craft.bind(m, q-Z*.02, Z if len(K) == 1 else K[1]-K[0], r0*2.1, 5, REED, .016, sides=9, col=.85)
        if len(K) > 1:
            works.pole(m, K[0]-unit(K[1]-K[0])*.2, K[1]+unit(K[1]-K[0])*.2, .085, wood, sides=9, col=dark_)
    return peak


def cross(m, at, a, b, see, r, stock, seed=0, rope=.0105, col=.9, fine=True, back=.038):
    """Two poles that cross, tied: `craft.crossing`, turn by turn round the one and behind the other. at: the middle of the pole in front, which runs along a; the one along b lies behind it. see:
    the side that is seen. r, back: their radii. fine: "near" five turns, 160 triangles; True four, 130; False three, 96; None one each way, 64."""
    see = unit(see)
    craft.crossing(m, np.asarray(at, float)-see*(r-.004), a, b, see, r, back, stock, {"near": (3, 2), True: (2, 2), None: (1, 1)}.get(fine, (2, 1)), rope*1.25, col, seed)


def lash(m, at, r, turns, rope=.03, col=.9, seed=0, steps=12, wander=.5, d=None):
    """A rope wound round an upright trunk: one line, round and round, each turn a little off the last and pressed into it, its two ends tucked under. r: the trunk's radius, or a function of the way
    round. at: the middle of the binding. About 6 triangles a step at three sides seen."""
    g = np.random.default_rng([41, abs(int(seed))])
    on = r if callable(r) else (lambda a: r)
    n = round(turns*steps)
    f = g.uniform(0, 6.3, 3)
    P = []
    for i in range(n+1):
        a = math.tau*i/steps
        z = (i/n-.5)*turns*rope*1.84+wander*rope*(.5*math.sin(a+f[0])+.3*math.sin(.37*a+f[1]))
        P.append(np.asarray(at, float)+V(math.cos(a), math.sin(a), 0)*(on(a)/math.cos(math.pi/steps)+rope*(.62+.22*math.sin(2.3*a+f[2])))+Z*z)
    a = math.tau*n/steps
    P.append(P[-1]+V(-math.sin(a), math.cos(a), 0)*rope*3-Z*rope*4+V(math.cos(a), math.sin(a), 0)*rope*.6)
    craft.rope(m, P, rope, REED, sides=6, tail=False, col=col)


def limb(m, path, r, stock, sides=7, col=.8, seed=0):
    """A bare pole that bends along a path, its bark and its knots in the picture: 2 triangles a side a step, no ends."""
    g = np.random.default_rng([abs(int(seed)), len(path)])
    P = np.array(path, float)
    if 2 < len(P) < 7 and max(1-unit(b-a) @ unit(c-b) for a, b, c in zip(P, P[1:], P[2:])) > .004:          # a pole bends, it has no corners: two steps between its points, on a curve through them
        Q = np.r_[[2*P[0]-P[1]], P, [2*P[-1]-P[-2]]]
        P = np.array([w for i in range(1, len(Q)-2) for w in (Q[i], (-Q[i-1]+9*Q[i]+9*Q[i+1]-Q[i+2])/16)]+[P[-1]])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    P[1:-1] += g.uniform(-.14, .14, P[1:-1].shape)*r
    T = np.gradient(P, axis=0)
    A = np.linspace(0, math.tau, sides+1)
    x = unit(np.cross(T[0], Z if abs(unit(T[0])[2]) < .95 else V(1, 0, 0)))
    G = []
    for q, t, k in zip(P, T, g.uniform(.90, 1.08, len(P))):
        x = unit(x-unit(t)*(x @ unit(t)))
        y = np.cross(unit(t), x)
        G.append(q+(np.cos(A)[:, None]*x+np.sin(A)[:, None]*y)*r*k)
    half = (sides+1)//2
    i = np.arange(sides+1)
    v = stock.v(stock.pole[int(g.integers(97)) % len(stock.pole)] if stock.pole else f"beam{int(g.integers(2))}", .06+.88*np.where(i <= half, i/half, (sides-i)/(sides-half)))
    m.grid(stock.mat, np.array(G), np.stack(np.broadcast_arrays((g.random()+L/stock.metres)[:, None], v[None]), -1), col*g.uniform(.86, 1.08), True)


def under(h, x, y):
    """How high the underside of a house's roof is over a spot of its floor, less the poles: what hangs is tied here."""
    z = h.floors*h.high
    G = tuple(h.gables)
    p = np.asarray(h.plan, float)
    if h.roof in ("tile", "striped"):
        import lake
        return lake.tile_height(h, x, y)-.13
    if h.roof == "flat":
        return z-.2
    if h.roof == "tent":
        c = p.mean(0)
        r = np.hypot(*(p-c).T).max()
        return z+r*.95*h.pitch*(1-min(1, math.dist((x, y), c)/r))-.22
    D0 = parts.reach(parts.inset(p, [-(.55 if i in G else h.over) for i in range(len(p))]), G)
    f0 = section(h.roof, D0, h.pitch)
    return z-f0(h.over)+.03+f0(_side(h, np.array([x, y])))-.20


def free(h, i, floor=0, z0=1., z1=1.5, ends=.14):
    """The stretches of a wall with no door or window between two heights: [(a, b)] as points, as inside() runs them."""
    a, b = h.edge(i)
    L = np.hypot(*(b-a))
    u = (b-a)/L
    busy = sorted((o.at-o.wide/2-.16, o.at+o.wide/2+.16) for o in h.openings if o.edge % len(h.plan) == i % len(h.plan) and o.floor == floor and (0 if isinstance(o, Door) else o.sill)-.10 < z1 and (0 if isinstance(o, Door) else o.sill)+o.high+.12 > z0)
    out, at = [], ends
    for s, e in [*busy, (L-ends, L)]:
        if s-at > .12:
            out.append((a+u*at, a+u*s))
        at = max(at, e)
    return out


def _side(h, q):
    """How far a point is in from the nearest eave that is no gable."""
    p = np.asarray(h.plan, float)
    out = parts.inset(p, [-h.over]*len(p))
    return min(abs(np.cross(np.r_[unit(out[(i+1) % len(p)]-out[i]), 0], np.r_[q-out[i], 0])[2]) for i in range(len(p)) if i not in h.gables)


def gable(m, h, z, base, f0, inside):
    """The wall under a gable, as high at each step as the roof over it."""
    p = np.asarray(h.plan, float)
    under = lambda q: base+f0(_side(h, q))
    for i in h.gables:
        a, b = h.edge(i)
        L = np.hypot(*(b-a))
        n = max(2, 2*round(L/.7))
        for k in range(n):
            s, e = a+(b-a)*k/n, a+(b-a)*(k+1)/n
            t = min(under(s), under(e))-z+.06
            if t > .05:
                facing(m, s, e, z, t+.05, h.stuff, h.who, h.wash or h.who.wash, inside, h.seed+k, foot=False)


def peaks(p, over, f, base):
    """The ends of a roof's ridge, or its one point: [(point, along)]."""
    out = parts.inset(p, [-over]*len(p))
    g = Polygon(out)
    D = parts.reach(out)
    top = g.buffer(-(D-.02), join_style=2)
    if top.is_empty or max(top.bounds[2]-top.bounds[0], top.bounds[3]-top.bounds[1]) < .6:
        c = p.mean(0)
        return [(V(*c, base+f(D)), None)]
    r = np.array(top.minimum_rotated_rectangle.exterior.coords)[:4]
    a, b = ((r[0]+r[1])/2, (r[2]+r[3])/2) if np.hypot(*(r[1]-r[0])) < np.hypot(*(r[2]-r[1])) else ((r[1]+r[2])/2, (r[3]+r[0])/2)
    return [(V(*a, base+f(D)), b-a), (V(*b, base+f(D)), a-b)]


def crown(m, at, who, seed=0, full=True, hood=1.):
    """What a people sets at a ridge's end or a cone's point. Never boards that cross. full: the one point of a roof; a ridge has two, and each costs a third of it. hood: how wide its skirt is, over a thick coat."""
    R = chance(("crown", seed, round(at[0], 1)))
    at = at+Z*.16
    if who.trim == "spike":
        for k in range(3):
            a = k*2.1+R.random()
            beasts.bone(m, [at-Z*.4, at+V(math.cos(a)*.10, math.sin(a)*.10, .35), at+V(math.cos(a)*.42, math.sin(a)*.42, R.uniform(.9, 1.4))], [.07, .055, .006], BEAST, "black", sides=6)
    elif who.trim == "shell":
        craft.turned(m, at-Z*.20, Z, [(0, .34), (.10, .36), (.26, .22), (.32, .10), (.50, .055), (.62, .12), (.72, .05), (.78, .01)], BEAST, "shell", sides=9)
    else:          # reed drawn together over the peak like a hood, bound twice round a knob, and out of its top a few horns of split cane
        s = np.asarray(who.tint)*.95
        craft.turned(m, at-Z*.62, Z, [(-.10*(hood > 1), .50*hood), (.03, .455*hood), (.10, .415*hood), (.28, .27*hood), (.44, .165), (.56, .122), (.64, .112), (.70, .125), (.77, .168), (.85, .172), (.93, .125), (.99, .088), (1.06, .082), (1.12, .088)], REED, "cane", sides=12 if full else 6, col=s, cap=False)
        for k in range(18 if full else 0):          # the hood's hem, uneven
            a = k*math.tau/18+R.uniform(-.06, .06)
            e = V(math.cos(a), math.sin(a), 0)
            craft.rope(m, [at-Z*.50+e*.395*hood, at-Z*.62+e*.462*hood, at-Z*(.62+.1*(hood > 1)+R.uniform(.04, .12))+e*R.uniform(.50, .54)*hood], .016, REED, "cane", sides=3, tail=False, col=s*R.uniform(.55, .95))
        if full and hood > 1:          # the straw it is drawn together from, laid down over it: bare, it is a turned bell
            for k in range(54):
                a, d = k*2.399+R.uniform(-.1, .1), R.uniform(-.04, .04)
                E = [V(math.cos(a+d*q), math.sin(a+d*q), 0) for q in (0, 1, 2, 3)]
                top_ = R.choice((-.02, -.10, -.22))
                prof = lambda z: float(np.interp(z, (-.72, -.59, -.52, -.34, -.18, -.06, .02), (.50*hood, .455*hood, .415*hood, .27*hood, .165, .122, .112)))
                zs = [top_+(-.70-R.uniform(0, .10)-top_)*q/3 for q in range(4)]
                craft.rope(m, [at+Z*z_+e*(prof(z_)+R.uniform(.006, .020)) for z_, e in zip(zs, E)], R.uniform(.009, .017), REED, "cane", sides=3, tail=False, col=s*np.array([1., .95, .82])*R.uniform(.50, 1.05))
        for z, r_, n_, q_ in ((.01, .112, 5, .019), (.40, .082, 4, .016)):
            craft.coils(m, at+Z*z, r_, n_, REED, q_, sides=9, col=.95, seed=seed+n_) if full else craft.wrap(m, at+Z*(z+.03), Z, 2*r_+.03, 2*r_+.03, 1, REED, .030, up=(1, 0, 0))
        for k in range(6 if full else 3):
            a = k*math.tau/(6 if full else 3)+R.uniform(-.15, .15)
            e = V(math.cos(a), math.sin(a), 0)*(1 if k else .15)
            L = R.uniform(.20, .30)*(1 if k else 1.35)
            beasts.bone(m, [at+Z*.44+e*.030, at+Z*(.44+L*.55)+e*.075, at+Z*(.44+L)+e*(.10+L*.42)], [.034, .027, .004], who.wood, "beam0", sides=5 if full else 3)
        if who.trim == "copper":
            craft.turned(m, at+Z*.205, Z, [(0, .168), (.004, .178), (.040, .178), (.044, .168)], COPPER, "strap", sides=8, cap=False)
            for k in range(3):          # its chimes lie in under the knob
                a = k*2.1+R.random()
                frame.tube(m, at+V(.165*math.cos(a), .165*math.sin(a), .20), R.uniform(.12, .22), R, .011)


def smokecap(who, s=1., seed=0):
    """A little roof on four legs over the hole in a ridge. z = 0 is the ridge."""
    m = Mesh()
    for x in (-.4*s, .4*s):
        for y in (-.32*s, .32*s):
            works.pole(m, (x, y, -.55), (x, y, .34), .034, who.wood, sides=5)
    h = House(who, square(1.0*s, .9*s), roof="cone", over=.28, pitch=.8, seed=seed)
    roof(m, h, .36)
    return m


# ---------------------------------------------------------------------------------------------------------------- the whole
def posts(m, h, z0, z1, inside, seed=0):
    """The house's own frame: a post at each corner and along long walls, a sill and a wall plate."""
    p = np.asarray(h.plan, float)
    n = len(p)
    c = p.mean(0)
    wood = DARK if h.stuff == "charred" else h.who.wood
    for i in range(n):
        a, b = p[i], p[(i+1) % n]
        L = np.hypot(*(b-a))
        u = (b-a)/L
        o = np.array([u[1], -u[0]])
        busy = [(q.at-q.wide/2-.12, q.at+q.wide/2+.12) for q in h.openings if q.edge % n == i and abs(q.floor*h.high-z0) < .1]
        k = 0 if n > 6 or h.stuff in SKINS else max(0, round(L/2.4)-1)
        for s in [0., *[L*(j+1)/(k+1) for j in range(k)]]:
            if s and any(x-.05 < s < y+.05 for x, y in busy):
                continue
            q = V(*(a+u*s-(o*.02 if s else 0)+(unit(c-a)*.03 if not s else 0)), 0)
            works.pole(m, q+Z*(z0-.12), q+Z*(z1+.02), .095 if not s else .075, wood, seed=i*9+int(s*5), sides=8, col=.92, taper=.95, caps=(False, False))
            if not s:
                for t in (z0+.28, z1-.30):
                    craft.coils(m, q+Z*t, .095, 3, REED, .021, 8, 1., i) if n < 7 and inside and L < 6 and h.who.trim != "spike" else craft.bind(m, q+Z*t, Z, .095, 3 if h.who.trim == "spike" and inside else 4, REED, .015, sides=5 if h.who.trim == "spike" and inside else 7)
                if h.who.trim == "spike" and h.who.dark and not (inside and h.wash):          # rings of white paint, in threes
                    for t, r_ in ((z0+.60, .034), (z0+.67, .018), (z0+.72, .010), (z1-.62, .034), (z1-.69, .018), (z1-.74, .010)):
                        craft.turned(m, q+Z*(t-r_), Z, [(0, .101), (2*r_, .101)], BEAST, "bone", sides=8, col=1.25, cap=False)
        d = o*.02
        for z, r in ((z0+.02, .075), (z1-.02, .070)):
            if z < z0+.1 and any(isinstance(q, Door) for q in h.openings if q.edge % n == i and abs(q.floor*h.high-z0) < .1):
                D = sorted(q for q in busy)
                at = 0.
                for x, y in [*D, (L+.1, 0)]:
                    if x-at > .3:
                        works.pole(m, V(*(a+u*at+d), z), V(*(a+u*min(x, L)+d), z), r, wood, seed=i, sides=7, col=.82, taper=1.)
                    at = y
                    if y == 0:
                        break
            else:
                works.pole(m, V(*(a-u*.10+d), z), V(*(b+u*.10+d), z), r, wood, seed=i, sides=7, col=.82, taper=1.)


def outside(h, floor=True):
    """The building, its lowest floor's top at z = 0. It stands on piles or a deck of the place's own."""
    m = Mesh()
    top = h.floors*h.high
    for f in range(h.floors):
        z = f*h.high
        for i in range(len(h.plan)):
            wall(m, h, i, z, h.high, floor=f, low=.06 if f == 0 else 0)
        posts(m, h, z, z+h.high, False)
        if f:          # the ends of the joists, and a belt of rope
            p = np.asarray(h.plan, float)
            for a, b in zip(p, np.roll(p, -1, 0)):
                u = unit(b-a)
                o = np.array([u[1], -u[0]])
                works.pole(m, V(*(a-u*.2+o*.09), z), V(*(b+u*.2+o*.09), z), .07, h.who.wood, seed=f, sides=7, col=.9)
    if floor:          # the floor's edge and its joists, seen from the boats
        g = Polygon(h.plan)
        cut = g.buffer(.10, join_style=2)
        if h.hatch:
            cut = cut-shapely.box(*h.hatch)
        cover.boards_over(m, cut, (1, 0) if h.boards == "x" else (0, 1), -.005, h.who.wood, .26, .05, .85, (0, .05), seed=h.seed)
        x0, y0, x1, y1 = g.bounds
        for s in np.arange(x0+.15, x1, 1.15) if h.boards == "x" else np.arange(y0+.15, y1, 1.15):
            line = shapely.LineString([(s, y0-1), (s, y1+1)] if h.boards == "x" else [(x0-1, s), (x1+1, s)]) & cut
            for q in shapely.get_parts(line):
                if q.length > .4:
                    works.pole(m, (*q.coords[0], -.15), (*q.coords[-1], -.15), .085, h.who.wood, seed=int(s*9), sides=6, col=.7)
        for c in shapely.get_parts(shapely.constrained_delaunay_triangles(cut)):
            m.hull([(*q, z) for q in np.array(c.exterior.coords)[:-1] for z in (-.16, 0)])
    roof(m, h, top)
    return m


STRAW = {}


def straw(h, n=10., near=None):
    """The single straws that have worked loose from the thatch over a room, n a square metre: a model of its own, set where `inside(h)` stands. near(point): False where no eye comes close."""
    m = Mesh()
    STRAW.update(straws=n, loose=m, near=near)
    try:
        inside(h, floor=False)
    finally:
        STRAW.clear()
    return m


def inside(h, floor=True):
    """The same house from within: floors, walls, frame and the underside of its roof."""
    m = Mesh()
    g = Polygon(h.plan)
    top = h.floors*h.high
    for f in range(h.floors):
        z = f*h.high
        hole = h.hatch if f == 0 else h.up
        q = g.buffer(.06, join_style=2)
        if hole:
            q = q-shapely.box(*hole)
        if f or floor:
            cover.boards_over(m, q, (1, 0) if h.boards == "x" else (0, 1), z, DARK if h.wall == "charred" else h.tread or h.who.wood, .24, .05, 1.25 if h.wall == "charred" else .92, (0, .02), seed=h.seed+f)
            for c in shapely.get_parts(shapely.constrained_delaunay_triangles(q)):
                m.hull([(*k, z+d) for k in np.array(c.exterior.coords)[:-1] for d in (-.16, 0)])
        if hole:
            c = shapely.box(*hole)
            c = np.array(c.exterior.coords)
            for a, b in zip(c, c[1:]):
                craft.member(m, (*a, z-.10), (*b, z-.10), .08, .20, h.who.wood, "beam1", col=.9, seed=4)
        if f:          # the joists of the floor over your head
            x0, y0, x1, y1 = g.bounds
            for s in np.arange(x0+.5, x1-.2, 1.1) if h.boards == "x" else np.arange(y0+.5, y1-.2, 1.1):
                for k in shapely.get_parts(shapely.LineString([(s, y0-1), (s, y1+1)] if h.boards == "x" else [(x0-1, s), (x1+1, s)]) & q):
                    if k.length > .4:
                        works.pole(m, (*k.coords[0], z-.13), (*k.coords[-1], z-.13), .08, h.who.wood, seed=int(s*9), sides=7, col=.75)
        for i in range(len(h.plan)):
            wall(m, h, i, z, h.high+(.14 if f == h.floors-1 and h.roof != "flat" else 0), inside=True, floor=f)
        posts(m, h, z, z+h.high, True)
    roof(m, h, top, inside=True)
    if h.wall == "charred":          # everything of wood here has been through a fire, and the smoke still hangs under the roof
        top_ = top+.2
        for k, f in (("SrDark", np.array([.66, .46, .34])), ("SrWood", np.array([.24, .22, .22]))):
            if k in m.parts:
                m.parts[k] = [(P, U, C*f, N) for P, U, C, N in m.parts[k]]
        for k, lost in (("SrReed", .62), ("SrWattle", .50), ("SrBlind", .30)):
            if k in m.parts:
                m.parts[k] = [(P, U, C*np.clip(.98-lost*P[..., 2:3]/top_, .16, 1.), N) for P, U, C, N in m.parts[k]]
    return m


def ribs(h, edges, step=.118, r=.0095, lo=.10, hi=.12, seed=0, stitch=.34):
    """Round withies on a wattle house's walls as they are seen from within, for a room whose walls stand near the eye: each goes before one upright of `facing` and behind the next, has its own shade,
    thickness and length, and ends tucked in behind one, short of the posts. A model of its own, set where the house stands. edges: which walls. stitch: every so far a pair of thin withies goes up through them, one before a rod where the other is behind it, as a hurdle is sewn. 12 triangles between two uprights, about 200 a square metre."""
    m = Mesh()
    g = np.random.default_rng([37, abs(int(seed))])
    tint = np.asarray(h.who.tint, float)*np.asarray(h.wash or h.who.wash, float)

    def piece(a, b, z0, high):
        L = np.hypot(*(b-a))
        if L < .25 or high < .2:
            return
        u = (b-a)/L
        n = max(1, round(L/.62))
        side = V(-u[1], u[0], 0)
        z, i = z0+step*g.uniform(.3, .9), 0
        for s in np.arange(stitch*g.uniform(.4, .6), L-.12, stitch) if stitch else ():
            s, k_ = s+g.uniform(-.03, .03), max(3, round(high/.16))
            for w in (0, 1):
                Q = [V(*(a+u*(s+(w-.5)*.011+(.002 if (q+w) % 2 else -.002)+.004*math.sin(1.1*q+s))), z0+high*q/k_)+side*(.080 if (q+w) % 2 else .070) for q in range(k_+1)]
                craft.rope(m, Q, .0056, REED, "bark", sides=3, tail=False, col=tint*np.array([.80, .72, .60])*g.uniform(.5, .72))
        while z < z0+high-.03:
            j = -int(g.integers(0, 3))
            while j < n:
                k = int(g.integers(4, 9) if stitch else g.integers(2, 6))
                j0, j1 = max(0, j), min(n, j+k)
                if j1 > j0 and g.random() < (.985 if stitch else .93):
                    q_, lean, P = r*g.uniform(.66, 1.35), g.normal(0, .0025 if stitch else .006), []
                    for q in np.arange(2*j0, 2*j1+1)/2:
                        on = q == int(q)
                        out = (.060+q_*.7 if (int(q)+i) % 2 == 0 else .010) if on else .036
                        P.append(V(*(a+u*min(max(L*q/n, .11), L-.11)), z+lean*(q-j0)+.006*math.sin(2.3*q+i))+side*out)
                    for e in (0, -1):          # each end tucked in behind its upright: one that stands out reads as a loose rod
                        P[e] = P[e]-side*.022
                    craft.rope(m, P, q_, REED, "bark", sides=3, tail=False, col=tint*np.array(((.98, .93, .82), (.98, .88, .72), (.84, .82, .78), (.90, .80, .66)))[g.integers(4)]*g.uniform(.50, .98))
                j += k
            z += step*g.uniform(.66, 1.4)
            i += 1
    for i in edges:
        a, b = h.edge(i)
        L = np.hypot(*(b-a))
        u = (b-a)/L
        at = 0.
        for o in sorted([o for o in h.openings if o.edge % len(h.plan) == i % len(h.plan) and o.floor == 0], key=lambda o: o.at):
            s, e = o.at-o.wide/2, o.at+o.wide/2
            y0 = 0. if isinstance(o, Door) else o.sill
            piece(a+u*at, a+u*s, lo, h.high-lo-hi)
            if y0:
                piece(a+u*s, a+u*e, lo, y0-lo-.10)
            at = e
        piece(a+u*at, b, lo, h.high-lo-hi)
    return m


def shelter(w=4.8, l=4.8, high=2.3, who=RIVER, kind="cone", seed=0, pitch=.8, posts_=True):
    """A roof on posts with no walls, for mending under, over a market or a lamp: no door, and none wanted. z = 0 is the deck."""
    m = Mesh()
    h = House(who, square(w, l), roof=kind, over=.75, pitch=pitch, seed=seed)
    n = lambda a: max(1, round(a/2.6))
    for x in np.linspace(-w/2, w/2, n(w)+1):
        for y in np.linspace(-l/2, l/2, n(l)+1):
            if abs(abs(x)-w/2) < .01 or abs(abs(y)-l/2) < .01:
                works.pole(m, (x, y, -.3), (x, y, high+.05), .09, who.wood, seed=int(x*3+y*7), sides=8)
                m.solid((x, y, high/2), (.2, .2, high))
                for s in ((-np.sign(x), 0), (0, -np.sign(y))):
                    if any(s):
                        works.pole(m, (x, y, high-.75), (x+s[0]*.7, y+s[1]*.7, high-.02), .045, who.wood, sides=5, col=.85, caps=(False, False))
    for a, b in zip(h.plan, h.plan[1:]+h.plan[:1]):
        u = unit(np.subtract(b, a))
        works.pole(m, (*(a-u*.2), high), (*(b+u*.2), high), .085, who.wood, sides=7, taper=1.)
    roof(m, h, high+.04)
    return m

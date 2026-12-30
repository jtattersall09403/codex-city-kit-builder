"""The fixed things and furniture of the Velothi, made because nobody holds them. Each says what was tried.

    lamp(kind)  star, cage, bracket, post      tried: the held dunmer and paper lanterns: hide and paper over sticks, the Dunmer's own of today; these are cast, and burn red
    altar  bench  slab  bowl  rack  grille  cage  tablet  gallows      tried: the held altars and racks: Nordic wood and iron, or Dwemer
    planks  strider  silk  banner  bier  hide_rack  vat                tried: none held
"""
from vs_stock import *  # noqa: F401,F403
from vs_stock import WALL, TRIM, METAL, LAMP, SILK, SHELL, HIDE, CLOTH, ASH, BRZ, FE, WOOD, DARK, ROPE, DYES, CUT, Face, Mesh, block, craft, curve, egg, math, mesh, np, parts, rand, row, strip, sweep, tube, unit, wares
import vs_tower as T

STONE = craft.Stock(TRIM, dict(a=CUT["plain"], names=CUT["names"], rib=CUT["rib"], web=CUT["web"], end=CUT["plain"]), 2., "stone")
Z = T.Z_


def _glass(m, c, r, h, n=6, waist=.72):
    """Six panes of red glass between bronze ribs, wide at the shoulder."""
    A = np.arange(n+1)*math.tau/n
    lv = [(r*waist*.6, 0), (r, h*.42), (r*.9, h*.72), (r*.5, h)]
    c = np.asarray(c, float)
    G = np.array([[c+[q*math.cos(a), q*math.sin(a), z] for a in A] for q, z in lv])
    m.grid(LAMP, G, np.stack(np.broadcast_arrays((A/math.tau*n*r)[None]*1.1, np.array([z for _, z in lv])[:, None]), -1), 1., False)
    for a in A[:-1]:
        for (q0, z0), (q1, z1) in zip(lv, lv[1:]):
            craft.member(m, c+[q0*math.cos(a)*1.02, q0*math.sin(a)*1.02, z0], c+[q1*math.cos(a)*1.02, q1*math.sin(a)*1.02, z1], .022, .022, BRZ, "bar", arris=0., up=(math.cos(a), math.sin(a), 0))
    craft.turned(m, c+[0, 0, h-.01], Z, [(0, r*.62), (.04, r*.66), (.07, r*.4), (.14, r*.22), (.20, r*.10)], BRZ, "plate", n)
    craft.turned(m, c+[0, 0, -.10], Z, [(0, .012), (.05, r*.22), (.11, r*.55), (.13, r*.50)], BRZ, "plate", n)


def lamp(kind="cage", drop=1.2):
    """cage: hangs at z = 0 by its chain, `drop` long. star: eight bronze points round the glass. bracket: from a wall at y = 0, out to -y, its hook at z = 0. post: stands at z = 0, 3.1 high."""
    m = Mesh()
    if kind in ("cage", "star"):
        craft.chain(m, [(0, 0, 0), (0, 0, -drop+.42)], BRZ, "bar", link=.11, bar=.010) if drop < 1.6 else tube(m, METAL, [(0, 0, 0), (0, 0, -drop+.42)], .012, 5)
        c = np.array([0, 0, -drop-.02])
        _glass(m, c, .17, .40)
        if kind == "star":
            o = c+[0, 0, .18]
            for i in range(8):
                a = i*math.tau/8
                e = np.array([math.cos(a), math.sin(a), 0.])
                s = np.array([-e[1], e[0], 0.])
                L = .62 if i % 2 == 0 else .42
                P = [o+e*.16+s*.075, o+e*L, o+e*.16-s*.075]
                for q in (1, -1):
                    X = [p+Z*q*.012*(k != 1) for k, p in enumerate(P)]
                    m.tris(METAL, X if q < 0 else X[::-1], [(.1, .6), (.6, .65), (.1, .7)], 1.)
                craft.member(m, o+e*.15, o+e*L*.98, .018, .05, BRZ, "bar", arris=0.)
    elif kind == "bracket":
        P = curve([(0, .02, -.62), (0, -.24, -.50), (0, -.50, -.16), (0, -.66, .02), (0, -.78, -.04)], 3)
        for a, b in zip(P, P[1:]):
            craft.member(m, a, b, .035, .05, BRZ, "bar", arris=0.)
        craft.member(m, (0, -.012, -.84), (0, -.012, -.30), .16, .03, BRZ, "plate", arris=.004, up=(0, -1, 0))
        craft.chain(m, [(0, -.76, -.05), (0, -.76, -.26)], BRZ, "bar", link=.09, bar=.009)
        _glass(m, (0, -.76, -.78), .17, .40)
    else:
        block(m, (0, 0, -.25), (.56, .56, .60), rand("post"), solid=False)
        craft.turned(m, (0, 0, .33), Z, [(0, .15), (.06, .16), (.12, .09), (.9, .062), (.96, .09), (1.02, .062), (2.3, .048), (2.36, .08), (2.42, .05)], BRZ, "bar", 8)
        P = curve([(0, 0, 2.70), (0, -.12, 3.02), (0, -.40, 3.14), (0, -.62, 3.02), (0, -.66, 2.90)], 3)
        for a, b in zip(P, P[1:]):
            craft.member(m, a, b, .04, .05, BRZ, "bar", arris=0.)
        _glass(m, (0, -.66, 2.32), .20, .46)
        m.solid((0, 0, 1.4), (.24, .24, 2.8))
    return m


LIGHT = dict(cage=lambda d: (0, 0, -d+.18), star=lambda d: (0, 0, -d+.18), bracket=lambda d: (0, -.76, -.60), post=lambda d: (0, -.66, 2.55))


def altar(w=2.2, mark="web"):
    """The ancestors' table: two steps of stone, a carved face, a back with the household's mark, a hollow for a bowl. Its back at y = 0, faces -y; its top .98 high and .72 deep."""
    m, R = Mesh(), rand("altar")
    block(m, (0, -.62, 0), (w+.5, 1.24, .14), R)
    craft.member(m, (-w/2, -.44, .50), (w/2, -.44, .50), .76, .74, STONE, "a", arris=.03, col=.9)
    P = [(-w/2+.06, -.826, .20), (w/2-.06, -.826, .20), (w/2-.06, -.826, .78), (-w/2+.06, -.826, .78)]
    m.quad(TRIM, *P, [(0, row(mark, 1)), (w/2*.7, row(mark, 1)), (w/2*.7, row(mark)), (0, row(mark))], 1.15)
    craft.member(m, (-w/2-.08, -.46, .92), (w/2+.08, -.46, .92), .92, .12, STONE, "a", arris=.025, col=1.1)
    f = Face((-w/2, -.06, .98), (w/2, -.06, .98), (-w/2, -.06, 2.2), (w/2, -.06, 2.2))
    o = egg(w/2, 0, w*.96, 1.15, foot=.98)
    F, B = f.at(o[:, 0], o[:, 1], 0), f.at(o[:, 0], o[:, 1], -.14)
    m.poly(TRIM, F, np.stack([o[:, 0]/2*.55, row(mark, 1)+(row(mark)-row(mark, 1))*np.clip(o[:, 1]/1.17, 0, 1)], 1), 1.05)
    for i in range(1, len(o)):
        j = (i+1) % len(o)
        m.quad(TRIM, F[i], B[i], B[j], F[j], [(0, .1), (.07, .1), (.07, .15), (0, .15)], 1.1)
    m.poly(TRIM, B[::-1], None, .6)
    m.solid((0, -.46, .49), (w+.1, .9, .98))
    m.solid((0, .01, 1.5), (w*.9, .16, 1.1))
    return m


def bench(L=1.9):
    """A stone seat worn hollow, .44 high; sat on from -y."""
    m = Mesh()
    X = np.linspace(-L/2, L/2, 9)
    z = .44-.028*np.cos(X/L*math.pi)**2
    G = np.array([[(x, y, q-(.012 if k in (0, 3) else 0)) for k, y in enumerate((-.23, -.20, .20, .23))] for x, q in zip(X, z)])
    m.grid(TRIM, G, np.stack([G[..., 0]/2, row("plain", .5)+G[..., 1]*.5], -1), 1.1, True)
    T.assert_out(m, TRIM, (0, 0, 1))
    for y, s in ((-.23, -1), (.23, 1)):
        P = np.array([[(x, y, .29), (x, y, q-.012)] for x, q in zip(X, z)])
        m.grid(TRIM, P, np.stack(np.broadcast_arrays((X/2)[:, None], np.array([row("rib", 1), row("rib")])[None]), -1), .95, False)
        T.assert_out(m, TRIM, (0, s, 0))
    for x in (-L/2, L/2):
        P = [(x, -.23, .29), (x, .23, .29), (x, .23, .43), (x, -.23, .43)]
        m.quad(TRIM, *P, [(0, row("plain", .8)), (.23, row("plain", .8)), (.23, row("plain", .4)), (0, row("plain", .4))], .95)
        T.assert_out(m, TRIM, (x, 0, 0))
    m.quad(TRIM, (-L/2, .23, .29), (L/2, .23, .29), (L/2, -.23, .29), (-L/2, -.23, .29), [(0, .1), (1, .1), (1, .13), (0, .13)], .4)
    for x in (-L*.34, L*.34):
        craft.member(m, (x, -.17, .145), (x, .17, .145), .26, .30, STONE, "a", arris=.03, col=.8)
    m.solid((0, 0, .21), (L, .46, .42))
    return m


def slab(L=2.4, w=1.05, h=.86, mark="ship"):
    """The stone table: for the washing of the dead, and for whatever is laid on it since. Its top h high."""
    m = Mesh()
    craft.member(m, (-L/2, 0, h-.08), (L/2, 0, h-.08), w, .16, STONE, "a", arris=.03, col=1.1)
    for x in (-L*.30, L*.30):
        craft.member(m, (x, -w*.36, h/2-.08), (x, w*.36, h/2-.08), .36, h-.16, STONE, "a", arris=.05, col=.82)
        for s in (-1, 1):
            P = [(x+s*.182, q*w*.30*s*-1., z) for q, z in ((1, .12), (-1, .12), (-1, h-.26), (1, h-.26))]
            m.quad(TRIM, *P, [(0, row(mark, 1)), (w*.3, row(mark, 1)), (w*.3, row(mark)), (0, row(mark))], 1.)
            T.assert_out(m, TRIM, (s, 0, 0))
        m.solid((x, 0, h/2-.08), (.36, w*.72, h-.16))
    m.solid((0, 0, h-.08), (L, w, .16))
    return m


def bowl(r=.62, h=.95):
    """A bronze fire bowl on a stone foot. The fire's bed is at h-.14."""
    m = Mesh()
    craft.turned(m, (0, 0, 0), Z, [(0, r*.72), (.12, r*.74), (.18, r*.50), (h*.40, r*.32), (h*.56, r*.36)], STONE, "a", 8)
    k = [(h*.54, r*.34), (h*.66, r*.66), (h*.84, r*.95), (h-.03, r*1.02), (h, r*.98), (h-.05, r*.88), (h-.17, r*.70)]
    craft.turned(m, (0, 0, 0), Z, k, BRZ, "plate", 12, cap=False)
    m.poly(ASH, [(r*.71*math.cos(a), r*.71*math.sin(a), h-.16) for a in np.arange(12)*math.tau/12], None, .16)
    for i in range(3):
        a = i*math.tau/3+.4
        P = curve([(r*.5*math.cos(a), r*.5*math.sin(a), h*.42), (r*1.0*math.cos(a), r*1.0*math.sin(a), h*.62), (r*1.12*math.cos(a), r*1.12*math.sin(a), h+.02), (r*.98*math.cos(a), r*.98*math.sin(a), h+.20)], 3)
        for p, q in zip(P, P[1:]):
            craft.member(m, p, q, .05, .05, BRZ, "bar", arris=0., up=(math.cos(a), math.sin(a), .1))
    m.solid((0, 0, h*.5), (r*1.4, r*1.4, h))
    return m


def rack(w=1.9, h=1.9):
    """For arms: two bronze uprights on feet, two rails with hooks at 1.45 and .55, a boarded foot. Blades .9 to 1.5 long stand or hang on it; its back at y = .22."""
    m = Mesh()
    for x in (-w/2, w/2):
        P = curve([(x, -.26, .02), (x, .02, .16), (x, .12, .7), (x, .14, h-.2), (x, .04, h)], 3)
        for a, b in zip(P, P[1:]):
            craft.member(m, a, b, .055, .055, BRZ, "strap", arris=0., up=(0, -1, .1))
        craft.member(m, (x, -.30, .035), (x, .26, .035), .09, .06, BRZ, "strap", arris=0.)
    for z, y in ((1.45, .10), (.55, .08)):
        craft.member(m, (-w/2, y, z), (w/2, y, z), .06, .10, DARK, "beam0", arris=.01)
        for x in np.linspace(-w/2+.2, w/2-.2, 6):
            for a, b in (((x, y-.03, z), (x, y-.13, z-.01)), ((x, y-.13, z-.01), (x, y-.15, z+.06))):
                craft.member(m, a, b, .016, .016, BRZ, "bar", arris=0., up=(1, 0, 0))
    craft.member(m, (-w/2, -.04, .16), (w/2, -.04, .16), .34, .035, DARK, "board0", arris=.006)
    m.solid((0, .1, h/2), (w, .14, h))
    m.solid((0, -.04, .16), (w, .34, .05))
    return m


def stand(h=1.72):
    """An armour stand: a bronze stem with shoulders, on a stone foot. A cuirass is .7 wide, a helm sits at 1.62."""
    m = Mesh()
    craft.turned(m, (0, 0, 0), Z, [(0, .27), (.09, .28), (.15, .14)], STONE, "a", 8)
    craft.turned(m, (0, 0, .14), Z, [(0, .05), (.5, .032), (.56, .055), (.62, .032), (h-.30, .030), (h-.24, .07), (h-.10, .085), (h-.02, .03)], BRZ, "bar", 8)
    P = curve([(-.27, 0, h-.36), (-.16, 0, h-.27), (0, 0, h-.24), (.16, 0, h-.27), (.27, 0, h-.36)], 2)
    for a, b in zip(P, P[1:]):
        craft.member(m, a, b, .07, .05, BRZ, "strap", arris=0.)
    m.solid((0, 0, h/2), (.4, .3, h))
    return m


def grille(w=2.2, h=3.4, gate=True):
    """Bronze bars that fill an egg-headed way w by h; gate: a leaf in it, shut with a chain. Stands across x at y = 0."""
    m = Mesh()
    o = egg(0, 0, w, h)
    for x in np.arange(-w/2+.16, w/2-.1, .19):
        u = abs(x)/(w/2)
        t = .52*h+.48*h*math.sqrt(max(0, 1-u*u))
        b = 0. if u < .78 else .52*h*(math.asin(min(1, (u-.78)/.22))*2/math.pi)
        craft.member(m, (x, 0, b), (x, 0, t), .032, .032, BRZ, "bar", arris=0., up=(0, 1, 0))
    for z in (.18, 1.25, 2.3):
        k = .5*w*(.78+.22*math.sin(min(1, z/(.52*h))*math.pi/2)) if z < .52*h else w/2*math.sqrt(1-((z-.52*h)/(.48*h))**2)
        craft.member(m, (-k, 0, z), (k, 0, z), .10, .045, BRZ, "strap", arris=0., up=(0, 0, 1))
    if gate:
        craft.chain(m, craft.sag((.10, -.05, 1.35), (.34, -.05, 1.32), .16, 5), FE, "bar", link=.08, bar=.009)
        craft.turned(m, (.16, -.05, 1.14), (0, -1, 0), [(0, .07), (.05, .07), (.06, .05)], FE, "plate", 8)
    m.solid((0, 0, h/2), (w*.92, .10, h))
    return m


def cage(w=1.15, h=1.7, drop=2.5, open_=True):
    """An iron cage on a chain from z = 0: its floor at -drop-h."""
    m = Mesh()
    craft.chain(m, [(0, 0, 0), (0, 0, -drop+.1)], FE, "bar", link=.13, bar=.013)
    z1, z0 = -drop, -drop-h
    n = 10
    for i in range(n):
        a = i*math.tau/n
        if open_ and i in (0, 1):
            continue
        P = [(0, 0, z1), (w*.30*math.cos(a), w*.30*math.sin(a), z1-.10), (w/2*math.cos(a), w/2*math.sin(a), z1-.45), (w/2*math.cos(a), w/2*math.sin(a), z0)]
        for p, q in zip(P, P[1:]):
            craft.member(m, p, q, .026, .026, FE, "bar", arris=0., up=(math.cos(a), math.sin(a), .1))
    for z in (z1-.46, z0+h*.42, z0+.03):
        R_ = [np.array([w/2*math.cos(a), w/2*math.sin(a), z]) for a in np.arange(n+1)*math.tau/n]
        for p, q in zip(R_, R_[1:]):
            craft.member(m, p, q, .02, .05, FE, "strap", arris=0.)
    m.poly(METAL, [(w/2*math.cos(a), w/2*math.sin(a), z0+.04) for a in np.arange(n)*math.tau/n], None, .5)
    m.poly(METAL, [(w/2*math.cos(a), w/2*math.sin(a), z0+.01) for a in np.arange(n)[::-1]*math.tau/n], None, .4)
    m.solid((0, 0, (z0+z1)/2-.2), (w*.8, w*.8, h-.4))
    return m


def tablet(w=.8, h=1.25, lean=.10, seed=0):
    """A name stone that stands by itself: the writing to -y."""
    m = Mesh()
    f = Face((-w/2, 0, -.2), (w/2, 0, -.2), (-w/2, lean, h), (w/2, lean, h))
    o = egg(w/2, .0, w, h+.18, foot=.96)
    F, B = f.at(o[:, 0], o[:, 1]), f.at(o[:, 0], o[:, 1], -.15)
    R = rand(f"tab{seed}")
    m.poly(TRIM, F, np.stack([o[:, 0]/2+R.random(), row("plain", .95-.9*0)+0*o[:, 0]-o[:, 1]*-.10], 1), 1.)
    m.poly(TRIM, B[::-1], None, .7)
    for i in range(len(o)):
        j = (i+1) % len(o)
        m.quad(TRIM, F[i], B[i], B[j], F[j], [(0, .1), (.07, .1), (.07, .15), (0, .15)], 1.05)
    for k in range(3):
        y = .34+k*.29
        if y+.26 > h*.92:
            break
        P = [f.at(w/2+x, q, .012) for x, q in ((-w*.36, y), (w*.36, y), (w*.36, y+.24), (-w*.36, y+.24))]
        u = R.random()
        m.quad(TRIM, *P, [(u, row("names", 1)), (u+w*.36, row("names", 1)), (u+w*.36, row("names")), (u, row("names"))], 1.2)
    m.solid((0, .08, h/2-.1), (w*.95, .22, h+.2))
    return m


def gallows(h=5.2, reach=2.4):
    """A tall frame with a stone pulley: two legs, an arm over the pit, a rope with a hook. It stands at the origin; the hook hangs at y = -reach."""
    m = Mesh()
    P0, P1 = np.array([-.9, .4, 0]), np.array([.9, .4, 0])
    top = np.array([0, .15, h])
    for p in (P0, P1):
        craft.member(m, p+[0, 0, -.4], top+[np.sign(p[0])*.16, 0, 0], .30, .34, DARK, "beam0", arris=.02, up=(0, 1, 0))
        craft.hoop(m, p+(top-p)*.06, top-p, .30, .34, .16, BRZ, "strap", up=(0, 1, 0))
        block(m, tuple(p+[0, 0, -.3]), (.7, .7, .45), rand("gal"))
    craft.member(m, (0, 1.9, h-1.7), (0, -reach-.35, h+.42), .26, .34, DARK, "beam1", arris=.02)
    craft.member(m, (0, 2.6, -.3), (0, 1.75, h-1.55), .24, .28, DARK, "beam0", arris=.02, up=(0, 1, 0))
    craft.member(m, (-.62, .30, 1.9), (.62, .30, 1.9), .20, .24, DARK, "beam1", arris=.02)
    for z in (h-.32,):
        craft.hoop(m, (0, .15, h-.05), (0, -1, .52), .28, .38, .20, BRZ, "strap")
    w = np.array([0, -reach, h+.02])
    craft.turned(m, w+[-.10, 0, 0], (1, 0, 0), [(0, .34), (.05, .36), (.09, .29), (.11, .29), (.15, .36), (.20, .34)], STONE, "a", 14)
    craft.pin(m, w-[.22, 0, 0], w+[.22, 0, 0], .05, BRZ, "plate")
    for s in (-1, 1):
        craft.member(m, w+[s*.17, 0, -.05], w+[s*.17, .12, .42], .05, .12, BRZ, "strap", arris=0., up=(1, 0, 0))
    craft.rope(m, [w+[0, -.31, 0], w+[0, -.31, -1.2], w+[0, -.31, -2.6]], .022, ROPE)
    q = craft.smooth_path([w+[0, .1, .30], (0, .9, h-1.9), (0, .34, 2.0)], .4)
    craft.rope(m, q, .022, ROPE)
    craft.turned(m, (-.42, .30, 2.02), (1, 0, 0), [(0, .13), (.05, .13), (.06, .09), (.78, .09), (.79, .13), (.84, .13)], DARK, "beam0", 10)
    H = curve([w+[0, -.31, -2.6], w+[0, -.31, -2.85], w+[0, -.20, -3.02], w+[0, -.12, -2.88]], 3)
    for a, b in zip(H, H[1:]):
        craft.member(m, a, b, .035, .035, BRZ, "bar", arris=0., up=(1, 0, 0))
    e = w+[0, -.02, .46]                                    # Mephala's beast sits over the wheel, cast in bronze
    craft.turned(m, e+[0, .02, 0], (0, 1, .25), [(0, .02), (.06, .10), (.16, .13), (.26, .09), (.30, .05), (.36, .08), (.42, .05), (.45, .01)], BRZ, "plate", 8)
    for s in (-1, 1):
        for k in range(4):
            a = -.7+k*.46
            K = [e+[s*.05, .12+.05*k, .05], e+[s*.34, .18+math.sin(a)*.34, .24], e+[s*.50, .18+math.sin(a)*.52, -.10]]
            for p, r in zip(K, K[1:]):
                craft.member(m, p, r, .026, .026, BRZ, "bar", arris=0., up=(0, .3, 1))
    m.hull([p+np.array([x, y, 0]) for p in (P0, P1, top) for x in (-.14, .14) for y in (-.14, .14)])
    return m


def planks(L=6., w=1.0, sag=.10, seed=0, rope=True, rise=0.):
    """Grey planks from (0, 0, 0) to (L, 0, rise), dipping a little, two bearers under them, a rope to hold on one side."""
    m, R = Mesh(), rand(f"planks{L}{seed}")
    z = lambda x: rise*x/L-sag*(1-((x/L-.5)*2)**2)
    n = 4
    for i in range(n):
        y = -w/2+(i+.5)*w/n
        x = -.25+R.uniform(-.1, .1)
        while x < L-.2:
            e = min(L+.25+R.uniform(-.1, .1), x+R.uniform(2.2, 3.4))
            e = L+.25 if L-e < .8 else e
            craft.member(m, (x, y, z(x)+.04), (e-.02, y, z(e)+.04), w/n-.02, .05, WOOD, f"board{R.randrange(4)}", arris=.006, col=R.uniform(.7, 1.05), seed=R.randrange(99))
            x = e
    for y in (-w*.32, w*.32):
        P = [np.array([x, y, z(x)-.07]) for x in np.linspace(-.3, L+.3, 5)]
        for a, b in zip(P, P[1:]):
            craft.member(m, a, b, .14, .16, WOOD, "beam0", arris=.012, col=.7, ends=(a is P[0], b is P[-1]))
    for x in np.linspace(.8, L-.8, max(2, round(L/1.6))):
        craft.member(m, (x, -w/2, z(x)-.0), (x, w/2, z(x)-.0), .12, .04, WOOD, "board1", arris=0., col=.65)
    if rope:
        y = w/2-.04
        for x in (.1, L-.1):
            craft.member(m, (x, y, z(x)), (x, y, z(x)+1.05), .07, .07, WOOD, "beam1", arris=.006)
        craft.rope(m, craft.sag((.1, y, z(.1)+.98), (L-.1, y, z(L-.1)+.98), .22, 10), .018, ROPE)
    k = max(1, round(L/2.5))
    for a, b in zip(np.linspace(0, L, k+1), np.linspace(0, L, k+1)[1:]):
        m.hull([(x, y, z(x)+d) for x in (a, b) for y in (-w/2, w/2) for d in (.06, -.10)])
    return m


def strider(L=3.4, w=1.7, h=1.35, drop=2.6, seats=True):
    """A riding hollow cut from a silt strider's shell, hung by three chains from z = 0. Benches inside. Its lip at -drop."""
    m = Mesh()
    U = np.linspace(0, 1, 11)
    V = np.linspace(0, math.pi, 11)
    def at(u, v, k=1.):
        a = math.sin(math.pi*(.10+.86*u))**.55
        x = (u-.5)*L
        lip = .16*math.cos(u*math.pi*2)
        return (x, -math.cos(v)*w/2*a*k, -drop+lip-(math.sin(v)**.8)*h*a*(1-.12*u)*k)
    G = np.array([[at(u, v) for v in V] for u in U])
    I = np.array([[at(u, v, .95) for v in V] for u in U])
    uv = np.stack(np.broadcast_arrays((V*w/2/2)[None], (U*L/2)[:, None]), -1)
    m.grid(SHELL, G, uv, 1., True)
    T.assert_out(m, SHELL, (0, 0, -1))
    m.grid(SHELL, I, uv*1.3, .62, True)
    T.assert_out(m, SHELL, (0, 0, 1))
    for j in (0, -1):
        for a, b, p, q in zip(G[:, j], G[1:, j], I[:, j], I[1:, j]):
            m.quad(SHELL, a, b, q, p, [(0, .1), (.2, .1), (.2, .14), (0, .14)], 1.4)
            T.assert_out(m, SHELL, (0, 0, 1))
    for i in (0, -1):
        m.poly(SHELL, G[i], None, .9)
        m.poly(SHELL, G[i][::-1], None, .7)
    rim = [G[i, 0] for i in range(11)], [G[i, -1] for i in range(11)]
    for r in rim:
        for a, b in zip(r[1:-1], r[2:-1]):
            craft.member(m, a, b, .05, .05, BRZ, "strap", arris=0.)
    if seats:
        for x in (-.75, .55):
            craft.member(m, (x, -w*.40, -drop-.50), (x, w*.40, -drop-.50), .34, .045, DARK, "board0", arris=.008)
    for x, y in ((-L*.36, -w*.36), (-L*.36, w*.36), (L*.34, -w*.38), (L*.34, w*.38)):
        a = np.array([x, y, -drop+.02])
        craft.chain(m, [a, (x*.35, 0, -.35)], BRZ, "bar", link=.16, bar=.014) if False else tube(m, METAL, [a, (x*.35, 0, -.35)], .014, 5)
    for x in (-L*.126, L*.119):
        tube(m, METAL, [(x, 0, -.35), (x, 0, 0)], .018, 5)
    craft.member(m, (-L*.2, 0, -.35), (L*.2, 0, -.35), .07, .07, BRZ, "strap", arris=0.)
    m.hull([at(u, v) for u in (.1, .5, .9) for v in (.0, math.pi*.25, math.pi*.5, math.pi*.75, math.pi)])
    return m


def silk(outline, sag=.5, row_="thin", seed=0, n=6, up=0.):
    """Old silk between four corners (top left, top right, bottom right, bottom left): it bellies and hangs. row_: thick hides what is behind it, thin is torn."""
    m, R = Mesh(), rand(f"silk{seed}")
    tl, tr, br, bl = (np.asarray(p, float) for p in outline)
    S, T_ = np.linspace(0, 1, n+1), np.linspace(0, 1, n+1)
    k = R.uniform(0, 6)
    P = np.array([[(tl*(1-s)+tr*s)*(1-t)+(bl*(1-s)+br*s)*t for s in S] for t in T_])
    b = np.sin(math.pi*S)[None]*np.sin(math.pi*np.clip(T_*.9+.05, 0, 1))[:, None]
    n_ = unit(np.cross(tr-tl, bl-tl))
    P = P+n_*(b*sag*(1+.3*np.sin(S*7+k)[None]))[..., None]+np.array([0, 0, -1.])*(np.sin(math.pi*S)[None]*(1-T_)[:, None]*sag*.5)[..., None]+np.array([0, 0, up])*b[..., None]
    L = np.linalg.norm(tr-tl)/3
    v0, v1 = (1., .5) if row_ == "thick" else (.5, .0)
    u = R.random()
    uv = np.stack(np.broadcast_arrays(u+S[None]*max(.3, L), (v0+(v1-v0)*T_)[:, None]), -1)
    m.grid(SILK, P, uv, R.uniform(.8, 1.05), True)
    return m


def banner(w=1.0, h=2.6, cloth="red", pole=True):
    """The household's own silk, hung from a bronze pole at z = 0 on a wall at y = 0. No faction's mark: a plain woven border."""
    m = Mesh()
    a, b = DYES.rows[cloth]
    X, Zs = np.linspace(-w/2, w/2, 7), np.linspace(0, -h, 8)
    P = np.array([[(x, -.10-.035*math.sin(x*9+z*.6)*(-z/h+.15), z) for x in X] for z in Zs])
    uv = np.stack(np.broadcast_arrays((X-X[0])[None]/4*(1. if cloth != "red" else .25/w*1.), (1-(a+.004+(b-a-.006)*np.linspace(0, 1, 8)))[:, None]), -1)
    if cloth == "red":
        uv[..., 0] = (X[None]-X[0])/w*.25
    m.grid(CLOTH, P, uv, np.linspace(.8, 1.05, 8)[:, None, None]*np.ones((8, 7, 3)), True)
    if pole:
        craft.member(m, (-w/2-.14, -.10, .02), (w/2+.14, -.10, .02), .045, .045, BRZ, "bar", arris=0.)
        for x in (-w/2-.05, w/2+.05):
            craft.member(m, (x, .02, .02), (x, -.13, .02), .04, .06, BRZ, "strap", arris=0.)
    return m


def hide_rack(w=2.6, h=2.3, hides=2, seed=0):
    """A frame of bent poles with netch hides laced in it to dry. The light comes through them."""
    m, R = Mesh(), rand(f"hrack{seed}")
    for x in (-w/2, w/2):
        for s in (-1, 1):
            craft.member(m, (x+R.uniform(-.05, .05), s*.62, -.2), (x, -s*.05, h+.12), .085, .085, WOOD, "beam0", arris=.012, up=(0, 1, 0))
        craft.lashing(m, (x, 0, h-.03), (1, 0, 0), .16, .16, 3, .014, ROPE)
    for z in (h, .35):
        craft.member(m, (-w/2-.15, (.0 if z == h else -.5), z), (w/2+.15, (.0 if z == h else -.5), z), .075, .075, WOOD, "beam1", arris=.012)
    for i in range(hides):
        c = -w/2+(i+.5)*w/hides
        k = w/hides*.42
        A = np.linspace(0, math.tau, 15)[:-1]
        q = 1+.10*np.sin(A*5+i)+.06*np.sin(A*9+i*3)
        o = np.stack([c+k*np.cos(A)*q, np.clip(.5+.46*np.sin(A)*q, .04, .96)], 1)
        P = np.array([(x, -.5*(1-t), .35+(h-.35)*t) for x, t in o])
        for s in (1, -1):
            m.poly(HIDE, P[::s]+[0, -.006*s, 0], o[::s]*[.4, .6], .95)
        for j in range(0, 14, 2):
            e = o[j]-[c, .5]
            g = o[j]+e*np.array([.22, .16])
            g = np.array([np.clip(g[0], c-w/hides/2, c+w/hides/2), np.clip(g[1], 0, 1)])
            tube(m, FIBRE_, [P[j], (g[0], -.5*(1-g[1]), .35+(h-.35)*g[1])], .006, 4)
    m.solid((0, -.2, h/2), (w, .5, h))
    return m


from vs_stock import FIBRE as FIBRE_  # noqa: E402


def vat(r=.72, h=.92, full=.8):
    """A cooper's vat for netch jelly: staves, bronze hoops; the jelly stands in it, dull violet-blue and not water."""
    m = Mesh()
    n = 14
    A = np.arange(n+1)*math.tau/n
    for (q0, z0), (q1, z1), out in (((r, 0), (r*1.10, h), 1), ((r*1.02, h), (r*.94, h*full), -1)):
        G = np.array([[(q*math.cos(a), q*math.sin(a), z) for a in A] for q, z in ((q0, z0), (q1, z1))])
        v = [WOOD.v("board0", t) if hasattr(WOOD, "v") else t for t in (.05, .95)]
        uv = np.stack(np.broadcast_arrays(np.array([z0, z1])[:, None]/2, np.array([v[i % 2] for i in range(n+1)])[None]), -1)
        m.grid(WOOD.mat, G, uv, .8 if out > 0 else .5, False)
        T.assert_out(m, WOOD.mat, (0, 0, 0)) if False else None
    G = np.array([[(q*math.cos(a), q*math.sin(a), h) for a in A] for q in (r*1.10, r*1.02)])
    m.grid(WOOD.mat, G, np.stack(np.broadcast_arrays((A*r/2)[None], np.array([.05, .09])[:, None]), -1), 1.05, False)
    T.assert_out(m, WOOD.mat, (0, 0, 1))
    for z in (.16, h*.72):
        q = r*(1+.10*z/h)+.008
        for a, b in zip(A, A[1:]):
            craft.member(m, (q*math.cos(a), q*math.sin(a), z), (q*math.cos(b), q*math.sin(b), z), .012, .055, BRZ, "strap", arris=0.)
    zf = h*full
    P = [(r*.99*math.cos(a), r*.99*math.sin(a), zf) for a in A[:-1]]
    C = np.array([(.52, .62, .80)]*len(P))
    m.poly(LAMP, P, np.full((len(P), 2), .03), (.10, .30, .55)) if False else m.poly(SHELL, P, None, (.30, .55, 1.0))
    m.solid((0, 0, h/2), (r*1.9, r*1.9, h))
    return m


def hatch(w=1.1):
    """A bronze trap in a stone frame, shut, lying at z = 0."""
    m = Mesh()
    for a, b, L in ((0, w/2+.09, w+.36), (0, -w/2-.09, w+.36)):
        craft.member(m, (-L/2, b, .04), (L/2, b, .04), .18, .20, STONE, "a", arris=.02, col=1.05)
        craft.member(m, (b, -w/2, .04), (b, w/2, .04), .18, .20, STONE, "a", arris=.02, col=1.05)
    v0, v1 = 1-.02, 1-.24
    for z, s in ((.09, 1), (.02, -1)):
        P = [(-w/2, -w/2, z), (w/2, -w/2, z), (w/2, w/2, z), (-w/2, w/2, z)]
        uv = [(0, v1), (w*.6, v1), (w*.6, v0), (0, v0)]
        m.quad(METAL, *P[::s], uv[::s], .8)
    for t in np.linspace(-w*.36, w*.36, 4):
        craft.member(m, (t, -w/2, .10), (t, w/2, .10), .07, .03, BRZ, "strap", arris=0.)
    craft.member(m, (-w/2, 0, .115), (w/2, 0, .115), .09, .03, BRZ, "strap", arris=0.)
    m.solid((0, 0, .02), (w+.36, w+.36, .2))
    return m


def ladder(h=4., w=.62):
    """Bronze-shod uprights and rungs worn bright: it leans to y = 0 at its head, from y = -.7 at its foot."""
    m = Mesh()
    for x in (-w/2, w/2):
        craft.member(m, (x, -.70, 0), (x, -.04, h), .085, .07, WOOD, "beam0", arris=.01, up=(0, -1, .1))
    n = round(h/.30)
    for i in range(1, n):
        t = i/n
        craft.member(m, (-w/2-.05, -.70+.66*t, h*t), (w/2+.05, -.70+.66*t, h*t), .05, .05, WOOD, "beam1", arris=.006)
    m.hull([(x, y+d, z) for x in (-w/2, w/2) for y, z in ((-.70, 0), (-.04, h)) for d in (0, .08)])
    return m

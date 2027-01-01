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


def lamp(kind="cage", drop=1.2, upright=False):
    """cage: hangs at z = 0 by its chain, `drop` long. star: eight bronze points round the glass. bracket: from a wall at y = 0, out to -y, its hook at z = 0. post: stands at z = 0, 3.1 high."""
    m = Mesh()
    if kind in ("cage", "star"):
        craft.chain(m, [(0, 0, 0), (0, 0, -drop+.42)], BRZ, "bar", link=.11, bar=.010) if kind=="cage" or drop < 3.2 else tube(m, METAL, [(0, 0, 0), (0, 0, -drop+.42)], .012, 5)
        c = np.array([0, 0, -drop-.02])
        _glass(m, c, .17, .40)
        if kind=="cage":
            # The leading crosses diagonally between two uprights on each
            # plane. Keep the central belt level where the pane changes slope.
            P,U,C,N = m.parts[LAMP][-1]
            m.parts[LAMP][-1] = (P, U*2.7, C*[.86,.31,.25], N)
            levels = [(.17*.72*.6,0), (.17,.168), (.153,.288), (.085,.40)]
            def corner(i,level):
                r,z = levels[level]
                a = i*math.pi/3
                return c+[(r+.004)*math.cos(a),(r+.004)*math.sin(a),z]
            for i in range(6):
                for j in (0,1,2):
                    a,b = (i,i+1) if (i+j)%2 else (i+1,i)
                    craft.member(m,corner(a,j),corner(b,j+1),.010,.009,BRZ,"bar",arris=0.)
                for j in (1,2):
                    craft.member(m,corner(i,j),corner(i+1,j),.016,.021,BRZ,"strap",arris=0.)
            craft.turned(m,c,Z,[(.377,.092),(.394,.122),(.409,.12),(.423,.091),
                         (.446,.094),(.46,.076),(.493,.052)],BRZ,"plate",12,1.13)
            craft.turned(m,c,-Z,[(.004,.086),(.025,.089),(.047,.054),(.084,.034),
                         (.10,.045),(.128,.019),(.158,.005)],BRZ,"plate",10,1.09)
        if kind == "star" and upright:
            # Two pierced bronze faces enclose the panes, gathered at
            # each star point. The fire stays visible through the centre.
            o=c+[0,0,.18]
            a=np.linspace(0,math.tau,33)
            for side in (-1,1):
                y=.12*side
                tube(m,METAL,o+np.stack([.181*np.cos(a),a*0+y,.181*np.sin(a)],1),.018,6,1.41)
                for i in range(8):
                    b=i*math.pi/4
                    e=np.array([math.cos(b),0.,math.sin(b)])
                    s=np.array([-e[2],0.,e[0]])
                    tip=o+e*(.51 if i%2==0 else .412)
                    base=o+e*.167+[0,y,0]
                    tube(m,METAL,[base-.071*s,tip,base+.071*s],.019,6,1.48)
                    tube(m,METAL,[base,tip*.71+base*.29],.012,5,1.18)
                    craft.turned(m,base,[0,side,0],[(0,.024),(.026,.014)],BRZ,"plate",6)
        elif kind == "star":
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
    # Three vessels across the sheet. Centre one above the offering.
    u = .5+(o[:, 0]/w-.5)/3 if mark == "ship" else o[:, 0]/2*.55
    m.poly(TRIM, F, np.stack([u, row(mark, 1)+(row(mark)-row(mark, 1))*np.clip(o[:, 1]/1.17, 0, 1)], 1), 1.05)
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


def bowl(r=.62, h=.95, *, rolled=False):
    """A bronze fire bowl on a stone foot. The fire's bed is at h-.14."""
    m = Mesh()
    craft.turned(m, (0, 0, 0), Z, [(0, r*.72), (.12, r*.74), (.18, r*.50), (h*.40, r*.32), (h*.56, r*.36)], STONE, "a", 8)
    k = [(h*.54, r*.34), (h*.66, r*.66), (h*.84, r*.95), (h-.03, r*1.02), (h, r*.98), (h-.05, r*.88), (h-.17, r*.70)]
    craft.turned(m, (0, 0, 0), Z, k, BRZ, "plate", 12, cap=False)
    m.poly(ASH, [(r*.71*math.cos(a), r*.71*math.sin(a), h-.16) for a in np.arange(12)*math.tau/12], None, .16)
    # Chased rims and upright ribs hold the bowl in its foot.
    for z,rad in ((.52,.39),(.72,.81),(.94,1.0)):
        craft.turned(m,(0,0,h*z),Z,[(-.021,r*rad),(-.011,r*(rad+.044)),
                     (.008,r*(rad+.044)),(.023,r*rad)],BRZ,"strap",24,cap=False)
    for a in np.arange(12)*math.tau/12:
        n=np.array([math.cos(a),math.sin(a),0.])
        tube(m,METAL,[n*r*b+[0,0,h*z] for z,b in
             ((.51,.33),(.66,.67),(.85,.946),(.94,.985))],.022,6,1.26)
        craft.turned(m,n*.824*r+[0,0,h*.768],n,
                     [(-.024,.046),(.013,.047),(.044,.02)],BRZ,"plate",8)
    for i in range(3):
        a = i*math.tau/3+.4
        P = curve([(r*.5*math.cos(a), r*.5*math.sin(a), h*.42), (r*1.0*math.cos(a), r*1.0*math.sin(a), h*.62), (r*1.12*math.cos(a), r*1.12*math.sin(a), h+.02), (r*.98*math.cos(a), r*.98*math.sin(a), h+.20)], 3)
        if rolled:
            tube(m,METAL,P,.033,9,1.24)
            craft.turned(m,P[-1],unit(P[-1]-P[-2]),[(0,.039),(.021,.052),(.049,.041),(.068,.01)],BRZ,"plate",9)
            continue
        for p, q in zip(P, P[1:]):
            craft.member(m, p, q, .05, .05, BRZ, "bar", arris=0., up=(math.cos(a), math.sin(a), .1))
    m.solid((0, 0, h*.5), (r*1.4, r*1.4, h))
    return m


def rack(w=1.9, h=1.9, reins=()):
    """For arms: two bronze uprights on feet, two rails with hooks at 1.45 and .55, a boarded foot. Blades .9 to 1.5 long stand or hang on it; its back at y = .22."""
    from vs_stock import FE
    m = Mesh()
    for x in (-w/2, w/2):
        P = curve([(x, -.26, .02), (x, .02, .16), (x, .12, .7), (x, .14, h-.2), (x, .04, h)], 3)
        for a, b in zip(P, P[1:]):
            craft.member(m, a, b, .055, .055, BRZ, "strap", arris=0., up=(0, -1, .1))
        for z in (.55,1.45):
            craft.hoop(m,(x,.126,z),Z,.082,.09,.138,BRZ,"plate",col=1.26)
        craft.turned(m,(x,.04,h),Z,[(0,.044),(.03,.062),(.08,.038),(.125,.008)],BRZ,"plate",8)
        craft.member(m, (x, -.30, .035), (x, .26, .035), .09, .06, BRZ, "strap", arris=0.)
    for z, y in ((1.45, .10), (.55, .08)):
        craft.member(m, (-w/2, y, z), (w/2, y, z), .06, .10, DARK, "beam0", arris=.01)
        for x in np.linspace(-w/2+.2, w/2-.2, 6):
            for a, b in (((x, y-.03, z), (x, y-.183, z-.013)), ((x, y-.183, z-.013), (x, y-.201, z+.103))):
                craft.member(m, a, b, .027, .026, FE, "bar", arris=.003, up=(1, 0, 0), col=1.86)
            # A chased backplate under the load and a knob to retain the strap.
            craft.turned(m,(x,y-.025,z),(0,-1,0),[(0,.048),(.011,.048),(.018,.035),
                         (.023,.034),(.028,.016)],BRZ,"plate",9,1.73)
            craft.turned(m,(x,y-.043,z),(0,-1,0),[(0,.038),(.006,.04),(.009,.031)],
                         FE,"strap",7,2.05,cap=False)
            craft.turned(m,(x,y-.201,z+.098),Z,[(0,.012),(.013,.033),(.033,.006)],
                         BRZ,"plate",7,2.21)
    # Buckled loops double over the hook and hang clear of the goods below.
    for i in reins:
        x = np.linspace(-w/2+.2, w/2-.2, 6)[i]
        bottom = .68+.07*(i % 3)
        path = [(x, -.01, 1.48), (x+.045, -.018, 1.39), (x+.098, -.03, bottom+.12),
                (x, -.03, bottom), (x-.098, -.03, bottom+.12), (x-.045, -.018, 1.39)]
        points = curve([path[-1], *path, *path[:2]], 4)
        craft.bent(m,points[4:-4],.061,.033,WOOD,"board0",arris=.006,
                   up=(0,1,0),col=(1.26,1.05,.82),seed=i)
        # Studs driven through each corner. The rolled edges project
        # through the frame, catching the light from above the aisle.
        for z in (bottom+.12,bottom+.216):
            craft.turned(m,(x+.036,-.072,z),(1,0,0),[(0,.017),(.012,.023),
                         (.022,.019),(.081,.018),(.099,.024),(.113,.016)],FE,"strap",8,2.08)
            # The tongue polishes one side of each roller. The underside
            # and the two ends retain their original patina.
            p,uv,c,n=m.parts[FE.mat][-1]
            wear=np.clip((p[...,0]-x-.04)*16,0,1)*np.clip(-n[...,1],0,1)
            c*=.64+wear[...,None]*[.72,.63,.38]
        # A through tongue, two cheeks and a bright roller around the strap.
        for z in (bottom+.12,bottom+.216):
            craft.member(m,(x+.032,-.061,z),(x+.149,-.061,z),.032,.025,BRZ,"plate",arris=.004,col=1.3)
        for dx in (.042,.14,.09):
            craft.member(m,(x+dx,-.061,bottom+.12),(x+dx,-.061,bottom+.217),
                         .021,.026,BRZ,"bar",arris=0.,col=1.22)
        for z in (.3,.39):
            craft.pin(m,(x+.078,-.026,bottom+z),(x+.078,-.051,bottom+z),.011,
                      BRZ,"plate",heads=(False,True),col=1.30)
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


def cage(w=1.15, h=1.7, drop=2.5, open_=True, *, forged=False):
    """An iron cage on a chain from z = 0: its floor at -drop-h."""
    m = Mesh()
    if forged:
        count=round((drop-.1)/.153)
        pitch=(drop-.1)/count
        angle=np.linspace(0.,math.tau,17)
        for j in range(count):
            side=np.eye(3)[j%2]
            path=(.106*np.cos(angle)-(j+.5)*pitch)[:,None]*Z+.059*np.sin(angle)[:,None]*side
            tube(m,METAL,path,.021,5,(1.32,.94,.62))
    else:
        craft.chain(m, [(0, 0, 0), (0, 0, -drop+.1)], FE, "bar", link=.20, bar=.033, col=1.24)
    z1, z0 = -drop, -drop-h
    n = 10
    for i in range(n):
        a = i*math.tau/n
        if open_ and i in (0, 1):
            continue
        P = [(0, 0, z1), (w*.30*math.cos(a), w*.30*math.sin(a), z1-.10), (w/2*math.cos(a), w/2*math.sin(a), z1-.45), (w/2*math.cos(a), w/2*math.sin(a), z0)]
        if forged:  # The curved ribs are forged into the collar assembly.
            P=P[-2:]
        for p, q in zip(P, P[1:]):
            craft.member(m, p, q, .044, .044, FE, "bar", arris=0., up=(math.cos(a), math.sin(a), .1))
    for z in (z1-.46, z0+h*.42, z0+.03):
        R_ = [np.array([w/2*math.cos(a), w/2*math.sin(a), z]) for a in np.arange(n+1)*math.tau/n]
        for i,(p, q) in enumerate(zip(R_, R_[1:])):
            if forged and i in (9,0,1) and z==z0+h*.42:
                continue
            craft.member(m, p, q, .046, .083, FE, "strap", arris=.006)
            normal = unit(p-[0, 0, z])
            craft.pin(m, p-.028*normal, p+.035*normal, .019, BRZ, "plate", heads=(False, True))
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
    """From (0, 0, 0) to (L, 0, rise). Butt joints meet over bolted crosspieces."""
    m, R = Mesh(), rand(f"planks{L}{seed}")
    z = lambda x: rise*x/L-sag*(1-((x/L-.5)*2)**2)
    count = max(1, math.ceil(L/3.1))
    X = np.linspace(0, L, count+1)
    for i in range(1, count):
        X[i] += R.uniform(-.15, .15)
    n = max(3, round(w/.28))
    for x, e in zip(X, X[1:]):
        for i in range(n):
            y = -w/2+(i+.5)*w/n
            a = x-R.uniform(.16, .25) if x == 0 else x+.006
            b = e+R.uniform(.16, .25) if e == L else e-.006
            craft.member(m, (a, y, z(a)+.04), (b, y, z(b)+.04), w/n-.012, .05, WOOD,
                         f"board{R.randrange(4)}", arris=.005, col=R.uniform(.72, 1.08), seed=R.randrange(99))
        m.hull([(t, y, z(t)+d) for t in (x, e) for y in (-w/2, w/2) for d in (.064, -.10)])
    for y in (-w*.32, w*.32):
        craft.bent(m, [(x, y, z(x)-.135) for x in [-.24, *X, L+.24]], .16, .18, WOOD, "beam0", col=.78)
    for x in X:
        craft.member(m, (x, -w/2, z(x)-.016), (x, w/2, z(x)-.016), .18, .07, WOOD, "beam1", col=.8)
        # A narrow bronze fishplate traps the two ends against the crosspiece.
        up = (-rise/L-4*sag*(2*x/L-1)/L, 0, 1.)
        craft.member(m, (x, -w/2+.03, z(x)+.069), (x, w/2-.03, z(x)+.069), .105, .015, BRZ, "strap", up=up, arris=.002)
        for y in (-w*.32, w*.32):
            craft.pin(m, (x,y,z(x)-.225), (x,y,z(x)+.076), .014, BRZ, "plate", sides=5)
    if rope:
        for sign in (-1, 1):
            y = sign*(w/2-.055)
            top = []
            for x in X:
                craft.member(m, (x, y, z(x)-.055), (x, y, z(x)+1.12), .092, .092, WOOD, "beam1", arris=.006)
                craft.hoop(m, (x, y, z(x)+.115), Z, .092, .092, .083, BRZ, "strap")
                top.append((x, y, z(x)+1.))
                craft.turns(m, top[-1], Z, .092, .092, 4, .015, ROPE)
            for a, b in zip(top, top[1:]):
                craft.rope(m, craft.sag(a, b, R.uniform(.075,.125), 7), .021, ROPE, sides=5, tail=False)
    return m


def strider(L=3.4, w=1.7, h=1.35, drop=2.6, seats=True, seed=0):
    """A riding hollow under a bronze yoke. Four stays meet the two belly bands at the lip."""
    m, R = Mesh(), rand(f"shell{L}:{seed}")
    U = np.linspace(0, 1, 11)
    V = np.linspace(0, math.pi, 13)
    arch, tip = R.uniform(.12, .19), R.uniform(.08, .15)
    def at(u, v, k=1.):
        a = math.sin(math.pi*(.13+(.87-tip)*u))**.51
        lip = arch*math.cos(u*math.pi*2)+.12*u**4
        return ((u-.5)*L, -math.cos(v)*w/2*a*k, -drop+lip-(math.sin(v)**.8)*h*a*(1-.12*u)*k)
    G = np.array([[at(u, v) for v in V] for u in U])
    I = np.array([[at(u, v, .95) for v in V] for u in U])
    # Measure growth along each meridian and across the section. The bands
    # wrap over the rounded ends without collapsing onto a single texel.
    def lengths(grid, axis):
        return np.cumsum(np.linalg.norm(np.diff(grid, axis=axis, prepend=np.take(grid, [0], axis=axis)), axis=-1), axis=axis)
    phase = R.random()
    for grid, shade, sign in ((G, R.uniform(.86, 1.14), -1), (I, .68, 1)):
        arc = lengths(grid, 1)
        uv = np.stack((arc-arc[:, -1:]/2, lengths(grid, 0)), -1)/mesh.TILE[SHELL] + phase
        m.grid(SHELL, grid, uv, shade, True)
        T.assert_out(m, SHELL, (0, 0, sign))
    for j in (0, -1):
        craft.bent(m, (G[:, j]+I[:, j])/2, .066, .054, BRZ, "strap", arris=.006)
    for i in (0, -1):
        # A bronze shoe caps the sawn chitin. Rivets follow the end plate.
        edge = G[i].copy()
        edge[:, 0] += -.012 if i == 0 else .012
        craft.bent(m, edge, .062, .046, BRZ, "strap", up=(1, 0, 0), arris=.005)
        for k in range(1, len(edge), 2):
            p = edge[k]
            craft.pin(m, p, p+[(-.047 if i == 0 else .047),0,0], .024, BRZ, "plate", heads=(False,True))
        # The cut end is a single two-sided plate, mapped in its own plane.
        end = G[i] if i == -1 else G[i][::-1]
        m.poly(SHELL, end, end[:, 1:]/mesh.TILE[SHELL]+phase, .86)
        craft.member(m, G[i,0], G[i,-1], .06, .06, BRZ, "bar", arris=.004)
    for i in (2, 8):
        # Align the band to the actual shell section, including its rivets.
        band = np.array([at(U[i], v, 1.01) for v in V])
        craft.bent(m, band, .095, .047, BRZ, "strap", up=(0, -1, 0), arris=.005)
        x = G[i,0,0]
        joint = (x*.42, 0., -.35)
        for j, side in ((0, -1), (-1, 1)):
            p = band[j]
            craft.member(m, p, joint, .033, .033, BRZ, "bar", arris=0.)
            craft.pin(m, p, p+[0,side*.034,0], .021, BRZ, "plate", heads=(False,True))
        craft.hoop(m, joint, (1,0,0), .09, .09, .112, BRZ, "strap")
        craft.member(m, joint, (joint[0], 0, 0.), .044, .044, BRZ, "bar", arris=0.)
        craft.turned(m, (joint[0], 0, 0.), -Z, [(0,.112),(.04,.105),(.075,.045)], BRZ, "plate", 8)
    craft.member(m, (-L*.18, 0, -.35), (L*.18, 0, -.35), .09, .09, BRZ, "strap", arris=.004)
    if seats:
        for i in (3, 7):
            # A pair of footholds slung from either end of each bench.
            for side in (-1, 1):
                a = G[i, 0 if side < 0 else -1]
                b = a+[0, side*.115, -.73]
                craft.member(m, a, b, .074, .031, DARK, "board0", arris=.004)
                craft.pin(m, a, a+[0, side*.068, 0], .038, BRZ, "plate", heads=(False,True))
                stirrup = [b+[u, 0, z] for u,z in [(0,0),(-.125,-.134),(-.125,-.24),(.125,-.24),(.125,-.134),(0,0)]]
                craft.bent(m, stirrup, .034, .052, BRZ, "strap", up=(0,1,0), arris=.004)
                craft.member(m, stirrup[2], stirrup[3], .105, .04, BRZ, "plate", arris=.005)
            p = I[i,2].copy()
            p[1]*=.86
            craft.member(m,p,p*[1,-1,1],.31,.054,DARK,"board0",arris=.008)
            for side in (-1, 1):
                a = (p[0],side*abs(p[1])*.89,p[2]-.053)
                craft.member(m, a, (p[0], side*abs(p[1])*1.14, a[2]), .22, .06, BRZ, "strap", arris=.008)
    if seats and L<2.2:
        # The short pack saddle has doubled girths; the heavier passenger
        # shells keep their single webbing and exposed rivets.
        for i in (3,7):
            for j,side in ((0,-1),(-1,1)):
                a=G[i,j]
                out=np.array([0,side,0])
                belt=a+out*.10-Z*.235
                craft.bent(m,[a+out*.026,a+out*.092-Z*.126,belt,
                             a+out*.139-Z*.431,a+out*.118-Z*.58],
                           .124,.034,DARK,"board2",up=out,taper=.72,col=1.39)
                for height in (-.074,.074):
                    b=belt+Z*height+out*.029
                    craft.member(m,b-[.095,0,0],b+[.095,0,0],.034,.03,BRZ,"plate",arris=.006,col=1.34)
                for dx in (-.078,.078):
                    b=belt+[dx,0,0]+out*.03
                    craft.member(m,b-Z*.081,b+Z*.081,.035,.034,BRZ,"bar",arris=.005)
                craft.member(m,belt-Z*.079+out*.035,belt+Z*.021+out*.042,.02,.022,BRZ,"bar",arris=0.)
                craft.pin(m,belt-Z*.15,belt-Z*.15+out*.068,.014,BRZ,"plate",heads=(False,True))
        # The scalloped skirt folds over the front rim between the two
        # girths. Stitching follows the grain down to the pointed hem.
        u,t = np.meshgrid(np.linspace(-1.,1.,21),np.linspace(0,1,13))
        height = np.interp(u*.13+.5,U,G[:,0,2])
        radius = np.interp(u*.13+.5,U,-G[:,0,1])
        depth = .353+.118*np.cos(3*u)+.039*np.cos(11*u)
        x = .294*u*(1-.125*t*t)
        y = -radius-.057+.204*t*t+.021*np.sin(14*u+3*t)*t
        z = height+.046-depth*t
        edge = np.stack((x,y,z),2)
        uv = np.stack((.125+.048*u,DYES.v("hide",.26+t*.40)),2)
        m.grid(CLOTH,edge,uv,[.98,.68,.52],True,flip=True)
        turn = edge[0]+[0,.101,-.009]
        m.grid(CLOTH,np.stack([turn,edge[0]]),np.stack([uv[0]+[0,.014],uv[0]]),[.94,.68,.49],True,flip=True)
        for path in (edge[-1],edge[0]):
            tube(m,METAL,path,.012,5,1.31)
        # Raised scallops above the hem, with doubled whip stitching.
        for k in (8,10):
            tube(m,DARK.mat,edge[k]-[0,.007,0],.011,5,.81)
        for k in range(0,20,2):
            tube(m,ROPE.mat,[edge[8,k],edge[10,k+1]-[0,.016,0],edge[8,k+2]],.006,4,1.31)
        for k in (5,10,15):
            loop=edge[[3,5,7,5,3],[k,k-2,k,k+2,k]]-[0,.009,0]
            tube(m,METAL,loop,.009,5,1.21)
        for k in (3,10,17):
            p=edge[2,k]
            craft.pin(m,p+[0,.066,0],p-[0,.012,0],.016,BRZ,"plate",heads=(False,True),sides=7)
        # Flutes radiate from the top edge of the end plate. The ribs
        # broaden where they meet the caps on the sawn shell.
        for i,side in ((0,-1),(-1,1)):
            axial=np.array([side,0,0])
            root=(G[i,0]+G[i,-1])*.5-Z*.013
            for k in range(1,12):
                edge=G[i,k]
                p=root+(edge-root)*np.array([.10,.49,.82,1])[:,None]
                p=p+axial*np.array([.016,.032,.026,.011])[:,None]
                tube(m,METAL,p,[.009,.021,.026,.008],6,1.42)
            craft.turned(m,root,axial,[(0,.087),(.03,.092),(.046,.073),
                         (.049,.056),(.075,.045),(.083,.018)],BRZ,"plate",12,col=1.31)
    m.hull([at(u, v) for u in (.0, .5, 1.) for v in (.0, math.pi*.25, math.pi*.5, math.pi*.75, math.pi)])
    return m


def silk(outline, sag=.5, row_="thin", seed=0, n=6, up=0., *, burnt=False, cords=True, bound=False, gathered=False):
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
    # A hard line carries the dust on the top edge. Threads pull out
    # below it, most of all where the belly gathers water.
    u, v = np.meshgrid(S, T_)
    pull = np.sin(math.pi*u)
    P[..., 2] -= pull*(sag*(.45+.32*np.cos(5*u+k))+.21*v**3*np.array([R.random() for _ in S]))
    P += (.048*np.sin(36*u+k+v)*pull*v)[..., None]*n_
    if bound:
        # Strain at broken crossing threads draws the hem into scallops.
        # Keep the four anchor points and the load line where they were.
        P[..., 2] -= (.19+.24*np.cos(18*u+k)**2)*pull*v**3
    rim = np.hypot((u-.61)*.94, (v-.54)*.72)+.019*np.sin(u*42+v*27)
    tone = (.94+.15*np.cos(u*13+k+v)+.14*pull+.21*(1-v)**3)
    if burnt:
        tone *= np.clip((rim-.16)*12, .12, 1.)
    if gathered:
        # Spokes bunch at the anchors and the heavier hem pulls the
        # crossings down. Keep the charred opening clear of new threads.
        P+=n_*(.118*np.sin(26*u+v*5+k)*np.sin(math.pi*v)*pull)[...,None]
        tone*=1.43+.31*np.cos(26*u+5*v+k)
        for edge in (P[0],P[-1]):
            tube(m,ASH,edge,.024,5,(1.63,1.47,1.22))
        if not burnt:
            for start in (0,n):
                for end in range(1,n,3):
                    a=P[0,start]
                    b=P[-1,end]
                    t=np.linspace(0.,1.,9)[:,None]
                    path=(1-t)*a+t*b-Z*.24*np.sin(t*math.pi)
                    tube(m,ASH,path,.013,4,(1.65,1.48,1.29))
        for edge in (P[:,0],P[:,-1]):
            craft.bind(m,edge[0],unit(edge[1]-edge[0]),.069,4,ROPE,rope=.017,sides=6)
    m.grid(SILK, P, uv, tone, True)
    if burnt:
        # Same diagonal as grid. Cut the hole through the sheet itself.
        keep = np.stack([rim[:-1,:-1]+rim[:-1,1:]+rim[1:,1:],
                         rim[:-1,:-1]+rim[1:,1:]+rim[1:,:-1]], -1).ravel() > .51
        m.parts[SILK][-1] = tuple(q[keep] for q in m.parts[SILK][-1])
    if cords:
        for amount, radius in ((0., .016), (.16, .009), (-.29, .007)):
            line = P[0].copy()
            line[:,2] += amount*np.sin(math.pi*S)*sag
            tube(m, TRIM, line, radius, sides=4, col=1.45)
    if bound:
        # Carry the cutout on a real thread around all three free sides.
        # Diagonal stays between top and hem hold the isolated tatters.
        for edge in (P[:,0], P[:,-1], P[-1]):
            tube(m, TRIM, edge, .014, sides=4, col=1.6)
        for j in range(1,n,max(2,n//4)):
            line = P[:,j]
            if not burnt or j < .35*n or j > .88*n:
                tube(m, TRIM, line, .008, sides=3, col=1.38)
            end = line[-1]
            d = .11+.24*R.random()
            if end[2] > 2.:
                tube(m, TRIM, np.array([end, end+[.035,0,-d*.61], end+[.025,.028,-d]]),
                     .009, sides=3, col=1.5)
    return m


def banner(w=1.0, h=2.6, cloth="red", pole=True, *, torn=False, frayed=False, gather=False):
    """The household's own silk, hung from a bronze pole at z = 0 on a wall at y = 0. No faction's mark: a plain woven border."""
    m = Mesh()
    if torn:
        # Two tails with separate pulled threads. Cut the hem in geometry,
        # keeping the woven border straight and clear of the atlas cutout.
        ends = np.array([.76, .87, .79, .96, 1., .84, .88, .72, .49,
                         .68, .81, .88, .74, .94, .85, .90, .73])
        # Short broken yarns at the ends of the warp.
        u = np.linspace(0, 1, 97 if frayed else len(ends))[None]
        ends = np.interp(u, np.linspace(0, 1, len(ends)), ends)
        if frayed:
            ends -= .025*(.5+.5*np.sin(u*287))**3
        t = np.minimum(np.linspace(0, 1, 15)[:, None], ends*np.linspace(.86, 1, 15)[:, None])
        drop = t*h
        fold = np.sin(19*u+2.1*t) + .35*np.sin(32*u-3*t)
        x = w*((u-.5)*(1+.15*t)+.11*t*np.sin(t*5))
        y = -.18-.08*drop-min(.075, .075*w)*fold*np.minimum(1, 4*t)
        if gather and h<w:
            # Closely spaced nails hold the short valance flat at the lip.
            # Let the warps separate for the last handspan below the band.
            along = np.linspace(0,1,15)[:,None]
            t = along*(.92+.035*np.sin(u*15)+.024*np.sin(3*u))
            t = t+.06*np.maximum(0,along-.9)*10*np.cos(151*u)**4
            drop = h*t
            x = w*(u-.5)*(.99+.035*t)
            fold = np.sin(31*u+.39*t)+.64*np.sin(57*u-1.5*t)
            y = -.18-.094*t-.022*fold*(.32+t)
            for a in (-.42,-.21,0,.21,.42):
                craft.turned(m,(a*w,-.159,-.033),(0,-1,0),
                             [(0,.022),(.046,.026),(.06,.011)],BRZ,"plate",7)
            for j in range(0,x.shape[1],2):
                p=np.array([x[-1,j],y[-1,j],-drop[-1,j]])
                tube(m,CLOTH,[p,p+[.008,-.007,-.032],p+[.002,-.008,-.057+.014*np.sin(j)]],
                     [.005,.007,.003],4,(1.24,.46,.26))
        elif gather:
            x*=.2+.88*np.minimum(t*2,1)
            y-=.126*fold*(.45+.55*t)
            drop+=.21*np.abs(2*u-1)*(1-t)
        a, b = DYES.rows["red"]
        uv = np.stack(np.broadcast_arrays(u*.25, 1-a-(b-a)*(.025+.505*t)), -1)
        dye = (1+.12*fold[..., None])*np.array([1.22, .55, .55])
        m.grid(CLOTH, np.stack((x, y, -drop), -1), uv, dye, True, flip=True)
        if pole:
            end = w/2+.13
            craft.member(m, (-end, -.18, .02), (end, -.18, .02), .06, .06, BRZ, "bar", arris=0.)
            for side in (-1, 1):
                x = side*(w/2+.055)
                craft.member(m, (x, .36, .02), (x, -.19, .02), .055, .075, BRZ, "strap", arris=0.)
                craft.turned(m, (side*(end-.015), -.18, .02), (side, 0, 0),
                             [(0, .045), (.03, .08), (.09, .055), (.18, .01)], BRZ, "plate", 8)
        return m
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


def hide_rack(w=2.6, h=2.3, hides=2, seed=0, *, empty=False, wet=False, curing=False):
    """A frame of bent poles with netch hides laced in it to dry. Raw skins still have their thick backing."""
    m, R = Mesh(), rand(f"hrack{seed}")
    # The wash frame uses thick, tarred rope. Keep it opaque all the
    # way to the timber. The cut fibre sheet breaks narrow sloping ties.
    raw=wet and not curing
    cord=ASH if wet else FIBRE_
    for x in (-w/2, w/2):
        for s in (-1, 1):
            craft.member(m, (x+R.uniform(-.05, .05), s*.62, -.2), (x, -s*.05, h+.12), .085, .085, WOOD, "beam0", arris=.012, up=(0, 1, 0))
        craft.lashing(m, (x, 0, h-.03), (1, 0, 0), .16, .16, 3, .014, ROPE)
    for z in (h, .35):
        craft.member(m, (-w/2-.15, (.0 if z == h else -.5), z), (w/2+.15, (.0 if z == h else -.5), z), .075, .075, WOOD, "beam1", arris=.012)
    # Match the slope between the top and bottom rails. Give each hide
    # two side strings under tension so all eyelets have an anchor.
    for x in np.linspace(-w/2,w/2,hides+1):
        tube(m,cord,[(x,-.5,.35),(x,0,h)],.019,6)
    if empty:
        # Two unlaced cords slung from the head rail, still knotted at the ends.
        for x0, x1, sag in ((-.48, .13, .55), (-.16, .46, .36)):
            path = [(w*(x0+(x1-x0)*u), -.05*math.sin(math.pi*u), h-4*sag*h*u*(1-u))
                    for u in np.linspace(0., 1., 17)]
            tube(m, cord, path, .018, 6)
            for x in (x0, x1):
                craft.lashing(m, (w*x, 0, h), (1, 0, 0), .084, .084, 3, .011, ROPE)
    for i in range(0 if empty else hides):
        half = w/(2*hides)
        c = -w/2+(2*i+1)*half
        rng = rand(f"skin:{seed}:{i}")
        count = (11+seed%4) if curing else 8+(seed+i)%3
        n = 8*count
        phase = rng.uniform(0., math.tau)
        a = np.linspace(0., math.tau, n, endpoint=False)+phase
        a += np.array([rng.uniform(-.25, .25) for _ in a])*math.tau/n
        # Long neck and haunches about an uneven waist. At each eighth
        # sample the thong draws out a tongue, with a crease running inward.
        waist = rng.uniform(.14, .32)
        size = .77-waist*np.cos(a)**6+.10*np.sin(3*a+phase)+.06*np.cos(5*a-phase)
        r = np.minimum(.92, size + np.array([rng.uniform(-.085,.065) for _ in a]))
        r[::8] = np.minimum(.94, size[::8]+.185)
        r[4::8] -= np.array([rng.uniform(.04,.18) for j in range(count)])
        dx, dt = half*np.cos(a), .5*np.sin(a)
        def on_rail(q):
            t = .5+dt*q
            return np.stack([c+dx*q, -.5*(1-t), .35+(h-.35)*t], -1)
        centre = np.array([c,-.25,.35+(h-.35)*.5])
        normal = unit(np.array([0.,.35-h,.5]))
        scales=(1.,.89,.78,.65,.51,.36,.21,.086) if wet else (1.,.78,.45)
        if curing:
            scales=np.linspace(1.,.042,21)
            r=.55*r+.225*np.roll(r,1)+.225*np.roll(r,-1)
        ring = np.array([on_rail(q*r) for q in scales])
        uv = ring[...,::2]*.75
        fold = .033*np.cos(count*(a-phase))+.025*np.sin(3*a)
        if wet:
            # The washing rack carries the heavy raw skins. The pinched
            # folds are deepest one hand in from each stretched lace.
            fold+=.041*np.cos(count*(a-phase)+.28)+.067*np.sin((3+i)*a+phase)
            ring[1,:,1]+=.063*np.cos(a*5.11+phase)
            ring[2,:,1]+=.046*np.sin(a*3.47+phase)
            u=np.asarray(scales)[:,None]
            ring[...,2]-=.153*(1-u*u)*(.96+.29*u*np.cos(2*a))
            centre[2]-=.153
            pleat=np.sin(5*a+phase+3*u)+.29*np.cos(13*a-3*u)
            curve=(.04*(1-u)+fold*u**3+.103*pleat*u*(1-u))
            if raw:
                x=ring[...,0]-c
                z=ring[...,2]-centre[2]
                ridge=np.sin(21*x+1.27*np.cos(z*4+phase))+.31*np.sin(42*x+5*z)
                # Deep vertical flutes die out at the tied edge. The
                # untanned belly hangs well below the short side thongs.
                curve=.115*(1-u*u)+fold*u**4+.092*ridge*(1-u**3)
            if curing:
                # Gravity carries folds down from the upper thongs. A broad
                # slack belly between the pinches keeps the centre smooth.
                x=ring[...,0]-c
                z=ring[...,2]-centre[2]
                wave=np.sin(x*24+2*np.cos(4*z+phase))+.32*np.cos(49*x-7*z)
                # A scalloped fan of tension folds radiates from each eye.
                offset=(np.arange(n)+4)%8-4
                crease=np.cos(offset*1.68+1.4*(1-u))*u**4
                curve=.086*(1-u*u)+fold*u**6+.063*wave*(1-u**3)+.042*crease
                ring[...,0]+=.049*(1-u)*np.cos(z*5+phase)
                centre[0]+=.049*np.cos(phase)
            ring+=curve[...,None]*normal
        else:
            ring += np.stack([fold, fold*.7+.025, fold*.22+.04])[...,None]*normal
        front, back = (ring+s*.018*normal for s in (1,-1))
        tint = np.array([1.,rng.uniform(.43,.72),rng.uniform(.14,.34)])
        idx = np.arange(n+1)%n
        for face, s, colour in ((front,1,tint),(back,-1,tint*.8)):
            colours=colour*np.interp(scales,[.45,.78,1],[1.,.92,.54])[:,None,None]*np.ones_like(face)
            if wet:
                from vs_stock import noise2
                speck=noise2(x*11,z*9,seed)+.42*noise2(x*29,z*34,seed+1)
                colours*=np.clip(.94+.44*speck,.39,1.37)[...,None]
            m.grid(ASH,face[:,idx],uv[:,idx],colours[:,idx],True,back=s<0)
            p = face[-1,idx[::s]]
            mid = np.broadcast_to(face[-1].mean(0) if wet else centre+(.04+s*.018)*normal,p[:-1].shape)
            tri = np.stack([mid,p[:-1],p[1:]],1)
            m.tris(ASH,tri,tri[...,::2]*.75,colour)
        rim = np.stack([back[0,idx],front[0,idx]])
        length = np.r_[0., np.cumsum(np.linalg.norm(np.diff(rim[0],axis=0),axis=1))]
        m.grid(ASH,rim,np.stack(np.broadcast_arrays(length[None],np.array([[0.],[.036]])),-1),tint*.29,False)
        # Each lace doubles through a raised rawhide eye near the torn tip.
        anchors = on_rail(1/np.maximum(abs(dx)/half,2*abs(dt)))
        for j in range(0,n,8):
            eye = .56*ring[0,j]+.44*ring[1,j]
            tangent = unit(anchors[j]-centre)
            side = np.cross(normal,tangent)
            loop = [eye+.018*normal+(.042 if wet else .029)*(math.cos(b)*side+math.sin(b)*tangent)
                    for b in np.linspace(0.,math.tau,9)]
            tube(m,ASH,loop,.015 if wet else .009,5,(.36,.13,.04))
            tube(m,cord,[anchors[j],eye+.037*normal,eye-.037*normal,anchors[j]],.018 if wet else .011,5)
            if wet:
                end=anchors[j]
                path=[end,end+.031*normal+.038*side,eye+.053*normal+.022*side,
                      eye-.048*normal+.013*side,end-.037*normal,end]
                tube(m,cord,path,.012,5,(1.27,.87,.48))
                # Turn twice about the head or foot rail, or the side stay.
                horizontal=min(abs(end[2]-h),abs(end[2]-.35))<1e-5
                axis=np.array([1.,0.,0.]) if horizontal else unit([0.,.5,h-.35])
                bight=np.cross(normal,axis)
                angle=np.linspace(0.,4*math.pi,25)[:,None]
                reach=.057 if horizontal else .029
                path=end+reach*(np.cos(angle)*normal+np.sin(angle)*bight)+axis*.004*(angle-2*math.pi)
                tube(m,cord,path,.014,6,(1.37,.93,.53))
                if raw:
                    # Turn the tail back through a bight under the rail.
                    knot=end+.066*normal
                    tube(m,cord,[end,knot+.061*side,knot+.117*tangent,
                                 knot-.051*side,knot,knot+.016*side-.14*Z],
                         .019,5,(1.55,1.21,.84))
    m.solid((0.,-.50,.35),(w+.30,.075,.075))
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
        if out > 0:
            # Each stave is sawn from a different length of plank.
            for i in range(n):
                board=G[:,i:i+2]
                offset=(i*.371+r*.57)%1
                v=np.array([WOOD.v(f"board{i%4}",k) for k in (.09,.91)])
                cut=np.stack(np.broadcast_arrays(offset+board[...,2]*.61,v),2)
                tone=.71+.14*math.cos(17*i+h)
                m.grid(WOOD.mat,board,cut,tone,False)
        else:
            # A continuous soaked band follows the inside of each stave.
            front = .66+.06*np.sin(3*A+full*9)+.07*np.cos(5*A)
            f = np.array([np.zeros_like(A),front-.06,front,front+.13,np.ones_like(A)])[...,None]
            tint = np.array([.75,.61,.35,.21,.16])[:,None,None]*np.ones_like(f)
            m.grid(WOOD.mat, G[0]+f*(G[1]-G[0]), uv[0]+f*(uv[1]-uv[0]),
                   np.repeat(tint,3,2), False)
    G = np.array([[(q*math.cos(a), q*math.sin(a), h) for a in A] for q in (r*1.10, r*1.02)])
    m.grid(WOOD.mat, G, np.stack(np.broadcast_arrays((A*r/2)[None], np.array([.05, .09])[:, None]), -1), 1.05, False)
    T.assert_out(m, WOOD.mat, (0, 0, 1))
    for z in (.16, h*.72):
        q = r*(1+.10*z/h)+.008
        for a, b in zip(A, A[1:]):
            craft.member(m, (q*math.cos(a), q*math.sin(a), z), (q*math.cos(b), q*math.sin(b), z), .012, .055, BRZ, "strap", arris=0.)
    zf = h*full
    # Sample the staves themselves at the meniscus. Fade ripples across
    # a single continuous sheet, with a different centre at each fill level.
    side = np.c_[np.cos(A), np.sin(A)]
    rim = (side[:-1,None]+np.arange(4)[None,:,None]/4*np.diff(side,axis=0)[:,None]).reshape(-1,2)
    # Equal-area annuli avoid a dense patch of slivers in the centre.
    # The smallest triangle joins the first and second rings.
    inner_area = (r*.946)**2*math.sin(math.tau/n)/8*(math.sqrt(2)-1)
    rings = min(24, max(2, int(inner_area/.00066)))
    t = np.sqrt(np.arange(rings,0,-1)/rings)[:,None]
    xy = r*.946*t[...,None]*np.vstack([rim,rim[0]])
    x,y = xy.transpose(2,0,1)/r
    d = np.hypot(x-.31*np.sin(15*full),y+.24*np.cos(9*full))
    wave = (.47*np.sin(22*d+2*y)+.28*np.cos(17*y-7*x)+.25*np.cos(12*x+13*y))
    wave *= (1-t**5)*np.minimum(1,t*4)
    z = zf+.014*wave+.021*t**22
    G = np.dstack([xy,z])
    uv = xy*.11
    rgb = np.array([.21,.43,.84]) if full > .8 else np.array([.24,.58,.52])
    C = np.clip(rgb+(wave*.095+t**19*(.44+.10*np.cos(x*16+y*11)))[...,None],.04,1.)
    m.grid(ASH,G,uv,C)
    centre = np.broadcast_to([0.,0.,zf], G[-1,:-1].shape)
    end = np.stack([centre,G[-1,:-1],G[-1,1:]],1)
    m.tris(ASH,end,end[...,:2]*.11,
           np.stack([np.broadcast_to(rgb,centre.shape),C[-1,:-1],C[-1,1:]],1))
    # Pockets of froth hug the stave ends. Sample the exact triangular
    # surface under each small cap so the lees stay in contact.
    rng=np.random.default_rng(round(1000*full))
    for _ in range(21 if r>.72 else 6):
        i=rng.integers(0,4 if rng.random()<.86 else rings-1)
        j=rng.integers(len(rim))
        a,b,c=G[i,j],G[i+1,j],G[i,j+1]
        for k in range(rng.integers(2,6)):
            u,v=rng.dirichlet([1.,1.,2.])[:2]
            base=a+u*(b-a)+v*(c-a)
            rad=rng.uniform(.006,.025)
            angle=np.arange(9)*math.pi/4
            circle=np.c_[np.cos(angle),np.sin(angle),angle*0]
            cap=base+rad*(circle[None]*np.array([1.,.91,.59,.07])[:,None,None]+
                          Z*np.array([-.55,.11,.44,.56])[:,None,None])
            colour=np.array([.54,.89,.79,1.19])[:,None,None]*[.98,1.,.72]
            m.grid(SHELL,cap,cap[...,:2]*.11,np.broadcast_to(colour,cap.shape),False)
    # A foot reaches the liquid between the staves. An enclosing box
    # would give a half-empty vat an invisible lid.
    m.hull([(q*math.cos(a),q*math.sin(a),z) for a in A[:-1]
            for q,z in ((r,0.),(r*(1+.1*full),zf))])
    for a,b in zip(A,A[1:]):
        m.hull([(q*math.cos(t),q*math.sin(t),z) for t in (a,b)
                for q,z in ((r*.94,zf),(r*(1+.1*full),zf),(r*1.02,h),(r*1.10,h))])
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


def reed_leaf(sign):
    """One of the two open shutters of the reed gate, pivot at the jamb."""
    m=Mesh()
    w=1.52
    def head(t):
        return 2.06+1.39*math.sqrt(1-(.96-.96*t)**2)
    for i in range(11):
        t=(i+.5)/11
        x=w*sign*t
        craft.member(m,(x,0,.09),(x,0,head(t)),.128,.11,WOOD,
                     "board"+str(i%2),arris=.008,up=(0,1,0),col=.66+.17*math.sin(4*i))
    for t in (0.,1.):
        p=(t*w*sign,0,.04)
        craft.member(m,p,(p[0],0,head(t)+.17),.17,.19,BRZ,"strap",arris=.012,up=(0,1,0))
    t=np.linspace(0.,1.,17)
    tube(m,METAL,[(sign*w*v,0,head(v)) for v in t],.111,8)
    for z in (.22,1.,2.24):
        for side in (-1,1):
            y=.073*side
            craft.member(m,(0,y,z),(sign*w,y,z),.13,.047,BRZ,"strap",arris=.01)
            for u in (.09,.48,.91):
                craft.turned(m,(sign*w*u,y,z),(0,side,0),[(0,.062),(.044,.052),(.062,.026)],BRZ,"plate",7)
        craft.turned(m,(0,0,z-.139),Z,[(0,.144),(.044,.158),(.22,.158),(.26,.144)],BRZ,"plate",9)
    for y in (-.092,.092):
        centre=np.array([sign*w*.5,y,1.61])
        for j in range(8):
            a=math.pi*j/4
            d=np.array([math.cos(a),0,math.sin(a)])
            tube(m,METAL,[centre,centre+.59*d],.023,5)
        for r in (.22,.43):
            tube(m,METAL,[centre+r*np.array([math.cos(a),0,math.sin(a)])
                          for a in np.linspace(0,math.tau,9)],.022,5)
    m.solid((sign*w*.5,0,1.49),(w,.19,2.92))
    return m

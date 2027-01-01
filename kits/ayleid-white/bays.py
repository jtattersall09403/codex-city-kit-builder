"""White stone by the bay. One bay is 3 m wide, one storey 4.5 m high, and everything rises by 1.5 m: any bay meets any other.

A wall bay stands with the middle of its room face on the origin, the room on its +y side and half a metre of stone behind it. A pier stands on the line between two
bays. A floor or a ceiling bay lies about the middle of its cell. halls.py sets them out from a plan; nobody needs to place them by hand.
The people's own shape is the bone: an arch that leans in from its foot like two tusks, with a drop hanging from its crown; and the column that is thinner at its foot
than at its head, since everything they built goes down.
"""
import math

import numpy as np

from stock import BANDS, BRONZE, COVER, DARK, PAVE, SILT, TRIM, WELK, WHITE, slab, unit
from lite import cliff, craft, parts
from lite.mesh import TILE, Face, Mesh

B, H, UP, T = 3., 4.5, 1.5, .5


def toward(m, mat, P, eye, col=1.):
    """A triangle or a four sided face turned to whoever looks from `eye`."""
    P = np.array(P, float)
    n = np.cross(P[1]-P[0], P[2]-P[0])
    if n @ (np.asarray(eye, float)-P[0]) < 0:
        P = P[::-1]
        n = -n
    if len(P) == 3:
        m.tris(mat, P, mesh_uv(P, mat, n), col)
    else:
        m.quad(mat, *P, mesh_uv(P, mat, n), col)


def mesh_uv(P, mat, n):
    k, i = TILE[mat], int(np.argmax(np.abs(n)))
    return np.asarray(P)[:, [(1, 2), (0, 2), (0, 1)][i]]/k


def rng(name):
    return np.random.default_rng(sum((i+1)*ord(c) for i, c in enumerate(str(name))))


def band(k):
    return BANDS[k][:2]


def bone(w, t, n=9, s=0., h=0.):
    """The bone arch as an opening outline, counter-clockwise from its lower left: w wide at the foot, t high."""
    u = np.sin(np.linspace(0, math.pi/2, n+1))
    x = w/2*(1-u**3.)**.62*(1-.10*np.sin(u*math.pi)**2)
    side = [(s+a, h+t*b) for a, b in zip(x, u)]
    return np.array([(s-w/2, h)]+side+[(2*s-a, b) for a, b in side[-2:0:-1]])


def face(w=B, z0=0., z1=H, y=0.):
    return Face((w/2, y, z0), (-w/2, y, z0), (w/2, y, z1), (-w/2, y, z1))


def tone(P):
    """Damp climbs from the floor."""
    z = P[:, 2]
    return np.interp(z, [0, .5, 1.6], [.66, .86, 1.])[:, None]*np.array((1., 1.01, 1.0))


def run(m, sec, x0, x1, z, row, y=0., gaps=(), col=1., sheet=TRIM):
    """A moulded course along the wall: sec [(out, up)] from its foot to its head, the row laid across the whole of it."""
    sec = np.asarray(sec, float)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(sec, axis=0).T))]
    v = row[0]+(row[1]-row[0])*L/L[-1]
    x = [x0]
    for a, b in sorted(gaps):
        x += [a, b]
    x += [x1]
    k = TILE[sheet]
    for a, b in zip(x[::2], x[1::2]):
        if b-a < .02:
            continue
        for i in range(len(sec)-1):
            q = [(b, y+sec[i, 0], z+sec[i, 1]), (a, y+sec[i, 0], z+sec[i, 1]), (a, y+sec[i+1, 0], z+sec[i+1, 1]), (b, y+sec[i+1, 0], z+sec[i+1, 1])]
            down = sec[i+1, 0]-sec[i, 0] > .04
            m.quad(sheet, *q, [(-b/k, v[i]), (-a/k, v[i]), (-a/k, v[i+1]), (-b/k, v[i+1])], col*(.74 if down else 1.))
        for e, s in ((a, -1), (b, 1)):                      # the ends show where a door breaks the course
            if abs(abs(e)-B/2) > .01:
                P = [(e, y+o, z+u) for o, u in sec]+[(e, y, z+sec[-1, 1]), (e, y, z+sec[0, 1])]
                m.poly(sheet, P if s < 0 else P[::-1], [(.1+p[1]/k, row[0]+.02+.5*(row[1]-row[0])*(p[2]-z)/max(sec[-1, 1], .01)) for p in (P if s < 0 else P[::-1])], .8*col)


PLINTH = [(.12, 0), (.12, .36), (.05, .46), (0, .50)]
CORNICE = [(0, 0), (.05, .02), (.07, .12), (.22, .26), (.24, .40)]


def dress(m, y=0., gap=None, z1=H, frieze="script", back=False):
    """Plinth, frieze and cornice on one face of a bay. gap: half the width of an opening at the floor."""
    g = [(-gap, gap)] if gap else []
    a = Mesh()
    run(a, PLINTH, -B/2, B/2, 0, band("mould"), gaps=g, col=.86)
    run(a, [(.03, 0), (.03, .42)], -B/2, B/2, z1-.86, band(frieze))
    run(a, CORNICE, -B/2, B/2, z1-.42, band("mould"))
    m.add(a, (0, y, 0), math.pi if back else 0.)


def bronze_drop(m, f, z, s=1.):
    """The drop at an arch's crown: a white tear with a bronze cap."""
    c = f.at(f.L/2, z, -.02)
    spun(m, c+(0, 0, -.30*s), [(.012, 0, "plain"), (.075*s, .12*s, "plain"), (.05*s, .24*s, "plain"), (.02*s, .32*s, "plain")], 7)


def spun(m, c, prof, n=12, a0=0., a1=math.tau, col=1., sides=None, twist=0.):
    """A turned thing: [(radius, height, band)]; each length between two stations is laid on the band named by its upper one."""
    c = np.asarray(c, float)
    A = np.linspace(a0, a1, n+1)
    k = TILE[TRIM]
    i = 0
    while i < len(prof)-1:
        j = i+1
        while j < len(prof)-1 and prof[j+1][2] == prof[i+1][2]:
            j += 1
        p = prof[i:j+1]
        r, z = np.array([q[0] for q in p]), np.array([q[1] for q in p])
        L = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
        b = p[1][2]
        P = np.stack([c[0]+r[:, None]*np.cos(A), c[1]+r[:, None]*np.sin(A), np.broadcast_to(c[2]+z[:, None], (len(r), n+1))], -1)
        if b in BANDS:
            v0, v1 = band(b)
            v = v0+(v1-v0)*L/max(L[-1], 1e-6)
            w = max(1, round((a1-a0)*r.max()/.5))*.125
            m.grid(TRIM, P, np.stack(np.broadcast_arrays(np.linspace(0, w, n+1)[None], v[:, None]), -1), col, True)
        else:
            m.grid(b, P, np.stack(np.broadcast_arrays((A*r.max()/TILE[b])[None], (L/TILE[b])[:, None]), -1), col, True)
        i = j


def shaft(h=H, r=.27, head=True, foot=True):
    """A flaring cup, with a braided collar at the height of the wall's carved course."""
    p = [(r*1.55, 0, "plain"), (r*1.55, .20, "plain"), (r*1.18, .34, "mould"), (r*.86, .46, "mould")] if foot else [(r*.86, 0, "flutes")]
    top = h-(.75 if head else 0.)
    base = p[-1][1]
    if top > 1.75:
        for z, lip, row in ((1.32, 0, "flutes"), (1.36, .044, "mould"),
                            (1.53, .047, "knots"), (1.58, 0, "mould")):
            p.append((r*(.86+.42*(z-base)/(top-base))+lip, z, row))
    if top > H+.20:
        # The tall nave shafts break into drums at the storey joint. The
        # narrow script collar restarts the flutes without an exposed UV seam.
        for z, lip, row in ((H-.16, 0, "flutes"), (H-.13, .032, "mould"),
                            (H-.02, .032, "script"), (H, 0, "mould")):
            p.append((r*(.86+.42*(z-base)/(top-base))+lip, z, row))
    p.append((r*1.28, top, "flutes"))
    if head:
        p += [(r*1.42, top+.06, "mould"), (r*1.34, top+.12, "mould"), (r*1.62, top+.34, "wells"), (r*2.15, top+.60, "wells"), (r*2.2, h, "plain")]
    return p


def capital(m, h, r, n, a0=0., a1=math.tau, seed=0):
    """Carve one veined petal across each face of the cup. Its edges die into the stone.

    The rim bears on the next course at the same height as the uncut capital.
    Measure from the chord of each face so even the quarter pier has seated edges.
    """
    da = (a1-a0)/n
    radial = math.cos(da/2)*r
    tangent = math.sin(da/2)*r
    g = rng(f"petals{h}{seed}")
    for i in range(n):
        mid = a0+(i+.5)*da
        # Angled lower edge, broad shoulders, worn point just under the lip.
        # The slightly off-centre ridge catches light coming along the colonnade.
        lean = g.uniform(-.10, .10)
        cut = g.uniform(.0, .035)
        z = [.12, .34, .502, .60-cut]
        radius = np.interp(z, [.12, .34, .60], [1.34, 1.62, 2.15])
        G = []
        for j, (height, width, depth) in enumerate(zip(z, (0., .94, .81, 0.), (0., .29, .23, 0.))):
            side = np.array([-width, 0., width]) + lean*(height-.10)
            out = (radius[j]-.026 + np.array([0., depth, 0.]))*radial
            across = side*radius[j]*tangent
            G.append(np.column_stack((out, across, np.full(3, h-.75+height))))
        P = np.asarray(G)
        U = .125*(i % 8)+.0625+P[..., 1]/TILE[TRIM]
        V = .012+(P[..., 2]-(h-.75+.10))*.193
        c, s = math.cos(mid), math.sin(mid)
        P = P @ np.array([[c,s,0],[-s,c,0],[0,0,1]])
        # Cast the two faces separately for a sharp arris along the vein.
        for edge in (slice(0,2), slice(1,3)):
            tone = np.broadcast_to([.66, 1., .69], U.shape)[:, edge]
            m.grid(TRIM, P[:, edge], np.stack([U[:, edge], V[:, edge]], -1), tone)


def pier(arc="half", h=H):
    """Between two bays: a half column; `in` a quarter for an inner corner, `out` three quarters round an outer one. The room is on +y."""
    m = Mesh()
    a0, a1, n = dict(half=(0, math.pi, 7), **{"in": (0, math.pi/2, 4), "out": (-math.pi/2, math.pi, 9)})[arc]
    spun(m, (0, 0, 0), shaft(h), n, a0, a1)
    capital(m, h, .27, n, a0, a1)
    m.solid((0, 0, h/2), (.62, .62, h))
    return m


def pier_up(arc="half", h=UP):
    m = Mesh()
    a0, a1, n = dict(half=(0, math.pi, 7), **{"in": (0, math.pi/2, 4), "out": (-math.pi/2, math.pi, 9)})[arc]
    spun(m, (0, 0, 0), [(.42, 0, "plain"), (.30, .10, "plain"), (.30, h-.22, "flutes"), (.42, h, "mould")], n, a0, a1)
    return m


def _interlace(m):
    """Twin marble cords crossing above a recessed bed at shaft collar height."""
    run(m,[(0,0),(.027,.02),(.027,.235),(0,.255)],-B/2,B/2,1.32,band("plain"),col=.37)
    for z in (1.32,1.53):
        run(m,[(0,0),(.043,.009),(.058,.021),(.047,.036),(0,.05)],
            -B/2,B/2,z,band("mould"))
    x=np.linspace(-B/2,B/2,145)[:,None]
    a=x*math.tau*3
    v=np.array([-.023,-.013,.008,.021])
    for hand in (-1,1):
        # The lower course dips into the ground at each crossing.
        depth=.035+hand*.018*np.cos(a)+np.array([-.024,.009,.012,-.024])
        z=1.445+hand*.059*np.sin(a)+v
        p=np.stack(np.broadcast_arrays(x,depth,z),2)
        uv=np.stack(np.broadcast_arrays(x*1.27,z),2)/4
        col=(1.14+hand*.21*np.cos(a)) * np.array([.47,.94,1.12,.72])
        m.grid(WHITE,p,uv,col)


def wall(kind="plain", seed=0, *, segments=9, carved=False, recess=False):
    """One bay of wall: plain, arch (blind), niche, grate, broken, door, wide. door and wide are open and finished on both faces."""
    m, g = Mesh(), rng(f"{kind}{seed}")
    f = face()
    s = B/2
    if kind in ("door", "wide"):
        w, t = (1.62, 2.95) if kind == "door" else (2.42, 3.55)
        o = bone(w, t, n=segments, s=s)
        for y, back in ((0., False), (-T, True)):
            q = f if not back else Face((-B/2, y, 0), (B/2, y, 0), (-B/2, y, H), (B/2, y, H))
            parts.panel(m, q, WHITE, [o], tint=tone)
            parts.band(m, q, o, .20 if kind == "door" else .16, .05, TRIM, band("plain"))
            dress(m, y, w/2+.2, back=back)
            bronze_drop(m, q, t)
        P = o[np.r_[1:len(o), 0]]                            # the way through: from the right foot round to the left
        k = TILE[WHITE]
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        G = np.stack([f.at(P[:, 0], P[:, 1]), f.at(P[:, 0], P[:, 1], -T)], 1)
        m.grid(WHITE, G, np.stack(np.broadcast_arrays((L/k)[:, None], np.array([0, T/k])[None]), -1), .80, True, back=True)
        for q in (-1, 1):
            m.solid((q*(w/4+B/4), -T/2, H/2), (B/2-w/2, T, H))
        m.solid((0, -T/2, (t+H)/2), (w, T, H-t))
        return m
    if kind == "broken":
        # A shear crack cuts across the beds. Pull the ends of the
        # fracture in towards one another at its head and foot.
        sides = [[], []]
        wear = rng(f"wall split {seed}")
        for q, half in enumerate((.55, 1., .95, .72, .35)):
            w = half*g.uniform(.85,1.2)
            c = s+g.uniform(-.18,.18)
            for side,sign in zip(sides,(-1,1)):
                for j in range(2):
                    z = .57+(2*q+j)*.28+wear.uniform(-.082,.082)
                    width = w*wear.uniform(.76,1.07)
                    if (q,j) in ((0,0),(4,1)):
                        width *= .42
                    side.append((c+sign*width,z))
        o = np.array(sides[1]+sides[0][::-1])
        parts.panel(m, f, WHITE, [o], tint=tone)
        lip = f.at(*o.T)
        bed = lip-[0.,.43,0.]
        bed[:,0] *= wear.uniform(.81,.99,len(o))
        bed[:,2] = 1.8+(bed[:,2]-1.8)*.89
        for j in range(len(o)):
            i = j-1
            # Run up the right edge first. Its inner face looks to +x.
            for tri in ((lip[i],lip[j],bed[j]),(lip[i],bed[j],bed[i])):
                p = np.array(tri)
                normal = np.cross(p[1]-p[0],p[2]-p[0])
                m.tris(WHITE,p,mesh_uv(p,WHITE,normal),wear.uniform(.57,.78))
        if recess:
            # Keep the same stream for the fallen blocks. The old backing
            # uses one draw for displacement and another for tone per point.
            g.random(2*9*9)
            _earth(m, bed, seed)
        else:
            X, Y = np.linspace(-1.35, 1.35, 9), np.linspace(.4, 3.3, 9)
            E = np.array([[(x, -.36+.20*math.exp(-((x/.8)**2+((z-1.2)/.9)**2))+g.uniform(-.05, .05), z) for x in X] for z in Y])
            k = TILE[COVER]
            m.grid(COVER, E, np.stack([E[..., 0]/k+.3, .565+.17*(E[..., 2]-.4)/2.9], -1), g.uniform(.5, .75, (9, 9, 1))*np.array((1., .86, .7)), True)
            if m.parts[COVER][-1][3][..., 1].mean() < 0:
                x = m.parts[COVER].pop()
                m._put(COVER, *[u[:, ::-1] for u in x[:3]], -x[3][:, ::-1])
        # Keep the rubble stream independent of the number of roots.
        g.random(5*(2+6*2+1))
        for i, reach in enumerate((1.59,1.12,1.83)):
            x = (i-1)*.41+wear.uniform(-.12,.12)
            top = np.array([x,-.92 if recess else -.43,2.06+wear.uniform(-.15,.15)])
            _feeder(m,wear,top,[wear.uniform(-.27,.27),1.08 if recess else .59,-reach],
                    [1.,0.,0.],i!=1)
        for i in range(6):
            block(m, (g.uniform(-1.1, 1.1), g.uniform(.18, .75), 0), g, g.uniform(.22, .46))
        dress(m, 0, None)
    elif kind in ("raw", "begun"):                           # rock not yet faced: begun has its plinth and first courses laid
        n, z0 = 9, 0. if kind == "raw" else 1.55
        X, Y = np.linspace(-B/2, B/2, n), np.linspace(z0, H, 11)
        edge = lambda x: 1-abs(x/(B/2))**6
        E = np.array([[(x, .02+edge(x)*(.05+.13*math.sin(x*2.1+seed*2+z)*math.sin(z*1.7+seed)+g.uniform(-.05, .09)), z) for x in X[::-1]] for z in Y])
        m.grid(DARK, E, np.stack([E[..., 0]/3.2+seed*.3, E[..., 2]/3.2], -1), 1.35*np.interp(E[..., 2], [0, 2], [.6, 1.]).clip(0, .75), True)
        if kind == "begun":
            parts.panel(m, f, WHITE, [], h1=1.55-.02, tint=tone)
            slab(m, WHITE, -B/2, -.3, B/2, .10, 1.5, 1.58, .02)
            for q in range(3):
                x = -1.2+q*1.05
                slab(m, WHITE, x, -.24, x+g.uniform(.7, .95), .09, 1.58, 1.58+g.uniform(.3, .46), .02, g.uniform(.9, 1.))
            run(m, PLINTH, -B/2, B/2, 0, band("mould"), col=.86)
    elif kind == "arch":
        o = bone(2.05, 3.0, s=s, h=.50)
        parts.panel(m, f, WHITE, [o], tint=tone)
        parts.opening(m, f, o, .20, WHITE, back=False, col=.78, inner=.6)
        m.poly(WHITE, f.at(o[:, 0], o[:, 1], -.20), None, .82)
        parts.band(m, f, o, .15, .045, TRIM, band("plain"))
        inner = bone(1.35, 2.2, s=s, h=.50)                  # a second bone within it, raised
        parts.band(m, Face(*(p+np.array((0, -.20, 0)) for p in (f.bl, f.br, f.tl, f.tr))), inner, .10, .05, TRIM, band("plain"))
        bronze_drop(m, f, 3.5, .9)
        dress(m)
    elif kind == "niche":
        o = bone(1.25, 1.75, s=s, h=.92)
        parts.panel(m, f, WHITE, [o], tint=tone)
        parts.opening(m, f, o, .42, WHITE, back=False, col=.8, inner=.5)
        m.poly(TRIM, f.at(o[:, 0], o[:, 1], -.42), [(p[0]/4, .76+(p[1]-.92)*.13) for p in o], .8)
        parts.band(m, f, o, .13, .05, TRIM, band("plain"))
        slab(m, TRIM, -.78, -.02, .78, .10, .80, .92, .015, row=band("plain"))
        dress(m)
        m.solid((0, -T+.03, H/2), (B, .06, H))
        for q in (-1, 1):
            m.solid((q*(B/4+.3125), -.25, H/2), (B/2-.625, .5, H))
        m.solid((0, -.20, .46), (1.25, .60, .92))
        m.solid((0, -.25, (2.67+H)/2), (1.25, .5, H-2.67))
        return m
    elif kind == "grate":
        o = bone(1.7, 2.9, s=s, h=.50)
        parts.panel(m, f, WHITE, [o], tint=tone)
        parts.opening(m, f, o, .40, WHITE, back=False, col=.7, inner=.2)
        m.poly(DARK, f.at(o[:, 0], o[:, 1], -.40), None, .10)
        parts.band(m, f, o, .16, .06, TRIM, band("plain"))
        grating(m, 1.7, 2.9, (0, -.12, .50), seed)
        dress(m)
    else:
        parts.panel(m, f, WHITE, [], tint=tone)
        if carved:
            _interlace(m)
        else:
            run(m, [(.0, 0), (.035, .02), (.035, .48), (.0, .5)], -B/2, B/2, 1.30, band(("knots", "script", "wells")[seed % 3]))
        dress(m, frieze="knots" if seed % 2 else "script")
    m.solid((0, -T/2, H/2), (B, T, H))
    return m


def grating(m, w, t, at, seed=0, torn=False):
    """Bronze bars that grow like reeds to fill a bone: uprights, two cross bars, a ring at each crossing."""
    at = np.asarray(at, float)
    o = bone(w-.04, t-.02)
    n = max(4, round(w/.24))
    top = lambda x: float(np.interp(abs(x), o[1:len(o)//2+1][::-1, 0], o[1:len(o)//2+1][::-1, 1]))
    g = rng(f"grate{seed}")
    for i in range(n):
        x = -w/2+(i+.5)*w/n
        h = top(x)
        if torn and abs(x) < w*.28:
            h *= g.uniform(.15, .4)
            craft.bent(m, [at+(x, 0, 0), at+(x+.02, .06, h*.6), at+(x+g.uniform(-.1, .1), .22, h)], .032, .032, BRONZE, "bar", arris=0.)
            continue
        craft.member(m, at+(x, 0, 0), at+(x, 0, h), .034, .034, BRONZE, "bar", arris=0., ends=(False, False), up=(0, 1, 0))
    for z in (t*.24, t*.56):
        x = float(np.interp(z, o[1:len(o)//2+1, 1], o[1:len(o)//2+1, 0]))
        for a, b in (((-x, -w*.3), (w*.3, x)) if torn else ((-x, x),)):
            craft.member(m, at+(a, .012, z), at+(b, .012, z), .05, .022, BRONZE, "strap", arris=0., ends=(False, False), up=(0, 0, 1))


def _feeder(m, g, top, fall, across, fork):
    """A hanging root leaving its bed, then curling under its own weight."""
    t = np.linspace(0.,1.,12)[:,None]
    phase = g.uniform(0.,math.tau)
    sway = np.sin(8*t+phase)-math.sin(phase)
    path = top+t*fall+sway*across*.076
    path[:,:2] += (t-t*t)*np.array(fall[:2])*1.02
    radius = g.uniform(.048,.073)*(1.-.98*t[:,0])**1.13
    cliff.tube(m_cover(m),path,radius,3,1.13)
    if fork:
        k = g.integers(4,8)
        u = np.linspace(0.,1.,6)[:,None]
        side = np.array(across)*g.choice([-.19,.19])
        twig = path[k]+side*np.sin(u*2.35)-u*[0.,0.,g.uniform(.33,.58)]
        cliff.tube(m_cover(m),twig,radius[k]*.54*(1.-.95*u[:,0]),3,1.1)


def root(m, P, r=.06, col=.8, sides=5):
    """A root along points, thinning, in the shared sheet's bark."""
    P = np.asarray(P, float)
    if len(P) > 1:
        from lite import grown
        from sheets.cliff import ROWS, COVER as width
        bark=craft.Stock(COVER, {"bark":ROWS["bark"]},width,"bark")
        grown.root(m,P,r,.15*r,bark,col=col,sides=sides,
                   seed=round(abs(P[0].sum())*100),moss=.19)


class m_cover:
    """cliff.py lays its bark on a sheet called `cover`; ours has the kit's name."""
    def __init__(self, m):
        self.m = m

    def __getattr__(self, k):
        f = getattr(self.m, k)
        if k in ("tris", "quad", "grid", "poly", "_put"):
            return lambda mat, *a, **q: f(COVER if mat == "cover" else mat, *a, **q)
        return f


def block(m, at, g, s=.4, mat=WHITE, col=.9, solid=False, *, bed=None, fracture=None):
    """A fallen dressed block, its corners knocked off, lying as it fell."""
    w, d, h = s*g.uniform(.8, 1.5), s*g.uniform(.6, 1.), s*g.uniform(.5, .9)
    X = np.array([(i, j, k) for k in (-.5, .5) for i, j in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))])*(w, d, h)*g.uniform(.86, 1.06, (8, 3))
    a, b = g.uniform(0, math.tau), g.uniform(-.35, .35)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    X = X @ Rx.T @ Rz.T
    X = X+np.asarray(at, float)-(0, 0, X[:, 2].min()+s*.10)
    if bed is not None:
        # Keep the tumbled crown and footprint, extending the foot into its bed.
        X[:4, 2] = np.minimum(X[:4, 2], bed-.04*s)
    if solid:
        m.hull(X)
    if fracture is not None:
        # Consume the six original face tints so the next block and its
        # collision land exactly as before, regardless of the fracture.
        _spall(m, X, mat, col*g.uniform(.85, 1.06, 6).mean(), fracture)
        return
    for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        P = X[list(q)]
        n = unit(np.cross(P[1]-P[0], P[2]-P[0]))
        c = P.mean(0)
        I = P*.90+c*.10+n*.018
        m.quad(mat, *I, None, col*g.uniform(.85, 1.06))
        for i in range(4):
            j = (i+1) % 4
            m.quad(mat, P[i], P[j], I[j], I[i], None, col*.95)


def _spall(m, corners, mat, col, g):
    """Split a quarry offcut along its shoulders, keeping a buried foot."""
    from scipy.spatial import ConvexHull
    foot, head = corners[:4], corners[4:]
    shoulder = foot + (head-foot)*g.uniform(.32, .94, (4, 1))
    # A single heavy blow takes one corner down to the shoulder.
    head = head + (head.mean(0)-head)*g.uniform(.08, .48, (4, 1))
    head[g.integers(4)] = shoulder.mean(0)
    points = []
    for ring in (foot, shoulder, head):
        cuts = g.uniform(.045, .42, (4, 1))
        for step in (-1, 1):
            points.extend(ring + (np.roll(ring, step, axis=0)-ring)*cuts)
    hull = ConvexHull(points)
    faces = hull.points[hull.simplices]
    normals = hull.equations[:, :3]
    inside = (np.cross(faces[:, 1]-faces[:, 0], faces[:, 2]-faces[:, 0])*normals).sum(1) < 0
    faces[inside] = faces[inside, ::-1]
    axes = (abs(normals).argmax(1)[:, None] + [1, 2]) % 3
    uv = np.take_along_axis(faces, axes[:, None, :], axis=2)/TILE[mat]
    height = np.clip(faces[..., 2]/corners[:, 2].max(), 0., 1.)
    m.tris(mat, faces, uv, col*(.61+.39*height[..., None])*np.ones_like(faces))


def strip(kind="mid", both=False):
    """1.5 m of wall over a storey: mid, top (with the cornice under a ceiling)."""
    m = Mesh()
    for back in ((False, True) if both else (False,)):
        a = Mesh()
        parts.panel(a, face(B, 0, UP), WHITE, [])
        if kind == "top":
            run(a, [(.03, 0), (.03, .44)], -B/2, B/2, .62, band("wells"))
            run(a, CORNICE, -B/2, B/2, UP-.42, band("mould"))
        m.add(a, (0, -T if back else 0, 0), math.pi if back else 0.)
    if both:
        m.quad(WHITE, (-B/2, -T, 0), (B/2, -T, 0), (B/2, 0, 0), (-B/2, 0, 0), None, .55)
    m.solid((0, -T/2, UP/2), (B, T, UP))
    return m


def ledge(h=UP):
    """The face of a floor that stands 1.5 m over its neighbour: the room below is on +y."""
    m = Mesh()
    parts.panel(m, face(B, 0, h), WHITE, [], tint=tone)
    run(m, PLINTH, -B/2, B/2, 0, band("mould"), col=.86)
    run(m, [(0, 0), (.05, .03), (.09, .16), (.09, .24), (.06, .26), (0., .26), (-.03, .251)], -B/2, B/2, h-.26, band("plain"))
    m.solid((0, -T/2, h/2), (B, T, h))
    return m


def floor(kind="slab", seed=0):
    """A floor bay: slab, crack, drain (a bronze grate over a channel), glow (a ring of crystal set in the floor)."""
    m, g = Mesh(), rng(f"floor{kind}{seed}")
    k = TILE[PAVE]
    o = g.uniform(0, 1, 2)
    s = B/2
    if kind == "crack":
        cut = [(-s, g.uniform(-.8, .8)), (g.uniform(-.7, -.2), g.uniform(-.5, .5)), (g.uniform(.2, .8), g.uniform(-.6, .6)), (s, g.uniform(-.8, .8))]
        A, C = [(-s, -s), (s, -s)]+cut[::-1], [(s, s), (-s, s)]+cut
        for P, z in ((A, 0.), (C, -.045)):
            m.poly(PAVE, [(*p, z) for p in P], [(p[0]/k+o[0], p[1]/k+o[1]) for p in P], [.9 if q[1] in (s, -s) else .55 for q in P])
        for a, b in zip(cut, cut[1:]):
            m.quad(PAVE, (*b, -.05), (*a, -.05), (*a, 0), (*b, 0), None, .35)
        for i in range(3):
            block(m, (g.uniform(-1.2, 1.2), g.uniform(-1.2, 1.2), 0), g, g.uniform(.10, .22))
    elif kind == "glow":
        n = 16
        A = np.linspace(0, math.tau, n+1)
        c, q = np.cos(A), np.sin(A)
        for r0, r1, z0, z1, mat, col in ((.52, .60, .03, .0, TRIM, 1.), (.40, .52, .012, .03, WELK, 1.), (.0001, .40, .035, .012, TRIM, .9)):
            m.grid(mat, np.stack([np.stack([r1*c, r1*q, 0*c+z1], -1), np.stack([r0*c, r0*q, 0*c+z0], -1)]), np.stack([np.stack([A*r1/2 % 9, 0*A+.05], -1), np.stack([A*r1/2 % 9, 0*A+.02+(r1-r0)*.2], -1)]), col, True)
        sq = [(-s, -s), (s, -s), (s, s), (-s, s)]
        ring = [(.60*math.cos(a), .60*math.sin(a), 0.) for a in A[:-1]]
        P = [(*p, 0.) for p in sq]
        m.poly(PAVE, P, [(p[0]/k+o[0], p[1]/k+o[1]) for p in P+ring], .92, [ring])
    else:
        n = 2
        X = np.linspace(-s, s, n+1)
        P = np.array([[(x, y, 0.) for x in X] for y in X])
        m.grid(PAVE, P, P[..., :2]/k+o, g.uniform(.80, 1., (n+1, n+1)), False)
        if kind == "drain":
            for i in range(9):
                craft.member(m, (-.36+i*.09, -.36, .012), (-.36+i*.09, .36, .012), .03, .03, BRONZE, "bar", arris=0.)
            m.quad(DARK, (-.42, -.38, .004), (.42, -.38, .004), (.42, .38, .004), (-.42, .38, .004), None, .06)
            for q in (-1, 1):
                craft.member(m, (q*.44, -.42, .014), (q*.44, .42, .014), .07, .03, BRONZE, "strap", arris=0.)
                craft.member(m, (-.44, q*.40, .014), (.44, q*.40, .014), .07, .03, BRONZE, "strap", arris=0.)
    m.solid((0, 0, -.25), (B, B, .5))
    return m


def ceiling(kind="coffer", seed=0, *, frame=(0., 0., 0.)):
    """A ceiling bay, its under face at z = 0: coffer (a well turned upside down), plain, broken (to the earth, with roots), open (a way for the day)."""
    m, g = Mesh(), rng(f"ceil{kind}{seed}")
    s, k = B/2, TILE[TRIM]
    if kind in ("broken", "open"):
        R = [(1.15*math.cos(a)*g.uniform(.75, 1.15), 1.15*math.sin(a)*g.uniform(.75, 1.15)) for a in np.linspace(0, -math.tau, 13)[:-1]]
        if kind == "broken":
            # Split the long edges at unequal distances, exposing a ragged
            # lip while the square ceiling joints remain on the grid.
            fractured = []
            for a,b in zip(R,R[1:]+R[:1]):
                d = g.uniform(.23,.77)
                mid = (1-d)*np.array(a)+d*np.array(b)
                # A chip must move the edge even when it falls midway
                # along a flat slab. Keep spurs inside the bay boundary.
                depth = g.uniform(-.13,.05)
                fractured.extend([a,mid*(1.+depth+math.copysign(.08,depth))])
            R = fractured
        P = [(-s, s, 0), (s, s, 0), (s, -s, 0), (-s, -s, 0)]
        m.poly(WHITE, P, None, .85, [[(*r, 0) for r in R]])
        n = len(R)
        lv = [(1., 0., WHITE, .8), (1.02, .28, SILT, .6), (.86, 1.1, SILT, .42), (.8, 2.6, SILT, .30)]
        for (a, z0, mat, c0), (b, z1, _, c1) in zip(lv, lv[1:]):
            for i in range(n):
                j = (i+1) % n
                m.quad(mat, (R[i][0]*a, R[i][1]*a, z0), (R[j][0]*a, R[j][1]*a, z0), (R[j][0]*b, R[j][1]*b, z1), (R[i][0]*b, R[i][1]*b, z1), None, [c0, c0, c1, c1])
        if kind == "broken":
            m.poly(SILT, [(r[0]*.8, r[1]*.8, 2.6) for r in R], None, .2)
            angle = g.uniform(0.,math.tau)
            for i, reach in enumerate((1.67,.94,1.31)):
                angle += g.uniform(1.35,2.64)
                x,y = math.cos(angle),math.sin(angle)
                _feeder(m,g,[1.35*x,1.35*y,.45],[-.71*x,-.71*y,-reach],
                        [-y,x,0.],i!=1)
            return m
        for i in range(6):
            a = g.uniform(0, math.tau)
            p = [np.array((math.cos(a)*.95, math.sin(a)*.95, 1.3))]
            for q in range(6):
                p.append(p[-1]+(g.uniform(-.14, .14)-.05*math.cos(a), g.uniform(-.14, .14)-.05*math.sin(a), -g.uniform(.25, .52)))
            root(m, p, g.uniform(.03, .07), .7)
        return m
    if kind == "raw":
        n = 7
        X = np.linspace(-s, s, n)
        E = np.array([[(x, y, -(1-max(abs(x), abs(y))/s)**.5*g.uniform(.05, .32)) for y in X] for x in X])
        u, v, turn = frame
        c, t = math.cos(turn), math.sin(turn)
        uv = (E[..., :2] @ [[c, t], [-t, c]] + [u, v])/TILE[DARK]
        m.grid(DARK, E, uv, .62)
        # Adjacent bays have independent relief. Meet with a common normal.
        points, _, _, normals = m.parts[DARK][-1]
        normals[(abs(points[..., :2]) == s).any(axis=-1)] = (0., 0., -1.)
    m.quad(TRIM, (-s, s, 0), (s, s, 0), (s, -s, 0), (-s, -s, 0), [(0, .01), (.75, .01), (.75, .12), (0, .12)], .8) if kind == "plain" else None
    if kind == "coffer":
        lv = [(s, 0.), (1.22, 0.), (1.22, .16), (.84, .16), (.84, .32), (.46, .32), (.46, .46), (.0, .46)]
        q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for i, ((a, z0), (b, z1)) in enumerate(zip(lv, lv[1:])):
            flat = z0 == z1
            v0, v1 = band("plain") if flat else band("knots" if i == 1 else "mould")
            for e in range(4):
                p, r = q[e], q[(e+1) % 4]
                P = [(r[0]*a, r[1]*a, z0), (p[0]*a, p[1]*a, z0), (p[0]*b, p[1]*b, z1), (r[0]*b, r[1]*b, z1)]
                if b == 0:
                    m.tris(TRIM, P[:3], [(0, v0), (a*2/k, v0), (a/k, v1)], .5)
                else:
                    m.quad(TRIM, *P, [(0, v0), (2*a/k, v0), ((a+b)/k, v1), ((a-b)/k, v1)], (.9, .72, .75, .6, .62, .48, .5)[i])
    m.solid((0, 0, .25), (B, B, .5))
    return m


def stair(rise=UP, *, worn=False):
    """A stair that fills a bay and rises 1.5 m towards +y in ten steps, a raised kerb down each side."""
    m = Mesh()
    n = 10
    h, d = rise/n, B/n
    k = TILE[PAVE]
    for i in range(n):
        y, z = -B/2+i*d, i*h
        if worn:
            slab(m,WHITE,-1.5,y+.039,1.5,y+d,z-.02,z+h-.039,.003,.51)
            for j,(left,right) in enumerate(((-1.5,-.24+.17*(i%4)),(-.24+.17*(i%4),1.5))):
                g=rng(f"footfall-{i}-{j}")
                x=np.linspace(left+.001,right-.001,10)[None,:]
                chip=g.uniform(0,.012,x.shape)
                chip[0,1+i%8]+=.026
                y0=np.array([.012,-.009,-.014,.016,d+.023])[:,None]
                z0=np.array([-.01,h-.051,h-.025,h,h])[:,None]
                Y=y+y0+chip*np.array([0,.14,.55,.85,0])[:,None]
                Z=z+z0-chip*np.array([0,.35,.67,.33,0])[:,None]-.006*np.exp(-(x/.57)**2)
                points=np.stack(np.broadcast_arrays(x,Y,Z),2)
                uv=np.stack(np.broadcast_arrays(x,y0+z0),2)/4+g.random(2)
                tint=np.array([.41,.67,.9,1.28,.68])[:,None]-chip*6
                m.grid(PAVE,points,uv+g.random(2),tint)
            continue
        m.quad(TRIM, (-B/2, y, z), (B/2, y, z), (B/2, y, z+h), (-B/2, y, z+h), [(0, .02), (.75, .02), (.75, .055), (0, .055)], .74)
        m.quad(PAVE, (-B/2, y, z+h), (B/2, y, z+h), (B/2, y+d, z+h), (-B/2, y+d, z+h), [(i*.31, y/k), (i*.31+.75, y/k), (i*.31+.75, (y+d)/k), (i*.31, (y+d)/k)], [1., 1., .8, .8])
    for i in range(0, n, 2):
        m.solid((0, -B/2+(i+1)*d, (i+1)*h/2+h/4-.25), (B, 2*d, (i+1.5)*h+.5))
    for q in (-1, 1):
        x0, x1 = sorted((q*B/2, q*(B/2-.26)))
        for a in (0,):
            P = [(-B/2-.02, 0), (B/2, rise), (B/2, rise+.34), (-B/2+.25, .46), (-B/2-.02, .46)]
            m.poly(WHITE, [(x0 if q > 0 else x1, y, z) for y, z in (P[::-1] if q > 0 else P)], None, .85)
        if worn:
            # Four separate, slightly dished coping stones over the ramp.
            for i in range(4):
                y=np.linspace(-1.25+i*.6875+.002,-1.25+(i+1)*.6875-.002,7)[:,None]
                z=.46+(y+1.25)*(rise-.12)/2.75
                X=x0+np.array([0,-.016,-.012,.015,.19,.235,.263,.26])
                bite=.013*np.sin(y*11+q)**8
                Z=z+np.array([-.037,.005,.034,.056,.056,.051,.012,-.038])-bite
                points=np.stack(np.broadcast_arrays(X,y,Z),2)
                uv=np.stack(np.broadcast_arrays(X,1.12*y),2)/4
                m.grid(WHITE,points,uv,.96-bite*13+np.zeros_like(X))
                for end in (0,-1):
                    edge=points[end,::1 if end==0 else -1]
                    m.poly(WHITE,edge[::-1],col=.62)
        m.quad(TRIM, (x0, -B/2+.25, .46), (x1, -B/2+.25, .46), (x1, B/2, rise+.34), (x0, B/2, rise+.34), [(0, .01), (0, .11), (.8, .11), (.8, .01)], 1.)
        m.quad(TRIM, (x0, -B/2-.02, .46), (x1, -B/2-.02, .46), (x1, -B/2+.25, .46), (x0, -B/2+.25, .46), [(0, .01), (.06, .01), (.06, .08), (0, .08)], 1.)
        m.quad(TRIM, (x0, -B/2-.02, 0), (x1, -B/2-.02, 0), (x1, -B/2-.02, .46), (x0, -B/2-.02, .46), [(0, .01), (.06, .01), (.06, .11), (0, .11)], .85)
    return m


def _earth(m, bed, seed):
    """Broken limestone ledges taper back into wet, undercut soil."""
    g = rng(f"earth {seed}")
    centre = np.array((.12,-1.16,1.79))
    rings = [bed]
    for depth,width in ((-.52,1.04),(-.73,.77),(-.81,.9),(-.98,.52),(-1.13,.26)):
        ring = centre+(bed-centre)*g.uniform(width*.77,width*1.18,(len(bed),1))
        ring[:,1] = depth+g.uniform(-.042,.042,len(bed))
        rings.append(ring)
    rings.append(np.tile(centre,(len(bed),1)))
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(len(bed)):
            mat = WHITE if i<2 else SILT
            col = (.79,.68,.97,.68,.44,.23)[i]*g.uniform(.67,1.19)
            for tri in ((a[j-1],a[j],b[j]),(a[j-1],b[j],b[j-1])):
                if np.array_equal(tri[1],tri[2]):
                    continue
                p = np.array(tri)
                normal = np.cross(p[1]-p[0],p[2]-p[0])
                m.tris(mat,p,mesh_uv(p,mat,normal),col)

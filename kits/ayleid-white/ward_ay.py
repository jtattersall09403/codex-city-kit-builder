"""Open shafts and the two signs above them, a split crown and an inward ward.

Metres. The arch faces +Y. A stake leans towards +Y from the centre of its
soil contact. The coping fits each wall of a twelve-bay ring, about +X.
"""
import math

import numpy as np

import bays
import works_ay as works
from lite import craft
from lite.mesh import Mesh, TILE
from stock import COVER, DARK, F, PAVE, SILT, TRIM, W, WHITE, jag, unit


def lip(landing=False, outside=10.1):
    """Level annular paving. Extend one bay inwards over the end of a spiral."""
    m = Mesh()
    half = math.pi/12
    ap = works.SIDES_OF[12]
    inner = ap-1.82 if landing else ap-.17
    # The opening follows the straight chords of the wall. Three joints
    # divide each cap, while the outer rim follows the curve of the mound.
    def point(x, angle, z=0.):
        return (x, x*math.tan(angle), z)

    angles = np.linspace(-half, half, 5)
    edges = [inner, ap+.45, ap+.54]
    for a, b in zip(angles, angles[1:]):
        for i, x in enumerate(edges):
            ya, yb = (edges[i+1],)*2 if i<2 else (outside*math.cos(a), outside*math.cos(b))
            pts = np.array([point(x, a), point(ya, a), point(yb, b), point(x, b)])
            if i == 2:
                # Turf has reclaimed the outer paving. Fold the row at
                # every metre, right up to the exposed cap stones.
                stations = np.linspace(0., 1., 5)
                p = np.stack([(1.-t)*pts[[3,0]]+t*pts[[2,1]] for t in stations])
                uv = np.stack([p[...,1]/4, np.broadcast_to(
                    np.array([.756,.994,.756,.994,.756])[:,None], p.shape[:2])], -1)
                m.grid(COVER, p, uv, .79)
            elif i == 1:
                m.quad(TRIM, *pts, [(0., .004), (0., .028), (.22, .028), (.22, .004)], .62)
            else:
                m.quad(PAVE, *pts, pts[:, :2]/TILE[PAVE], 1. if i == 0 else .82)
        for x, y, d, mat in ((inner, inner, -.34, TRIM), (ya, yb, -.48, WHITE)):
            pts = [point(x, a), point(y, b), point(y, b, d), point(x, a, d)]
            if mat == WHITE:
                pts.reverse()
            m.quad(mat, *pts, [(0., .24), (.19, .24), (.19, .14), (0., .14)], .88)
        ground = np.array([point(inner, a), point(ya, a), point(yb, b), point(inner, b)])
        m.hull(np.vstack((ground, ground-(0., 0., .34))))
        if landing:
            m.quad(WHITE, *(ground[::-1]-(0., 0., .34)), col=.65)
    if landing:
        for a in (-half, half):
            p = [point(inner, a), point(ap, a), point(ap, a, -.34), point(inner, a, -.34)]
            m.quad(WHITE, *(p if a > 0 else p[::-1]), col=.78)
    return m


def _calyx(m, x):
    """Two courses of leaves breaking out from a low round base."""
    bays.spun(m, (x, 0, -.48), [(.91, 0, "plain"), (.91, .62, "plain"),
                                  (.87, .69, "mould"), (.72, .78, "mould")], 20)
    m.solid((x, 0, .11), (1.61, 1.61, 1.05))
    for tier in range(2):
        for i in range(10):
            a = (i+.5*tier)*math.tau/10
            d = np.array([math.cos(a), math.sin(a), 0.])
            t = np.array([-d[1], d[0], 0.])
            # Tuck the shoulders and point back into the next leaf.
            scale = 1. if tier else .61
            p = []
            for z, w, r, crown in ((0., .09, .64, .81), (.30, .25, .69, .93),
                                    (.62, .27, .65, .90), (.80, .18, .68, .90),
                                    (1., .0, .65, .65)):
                radii = np.array([r, crown-.048, crown, crown-.048, r])-.066*tier
                radial = (x, 0., .20+z*scale) + radii[:, None]*d
                p.append(radial+np.array([-1., -.72, 0., .72, 1.])[:, None]*w*t)
            grid = np.asarray(p)
            row = (grid[..., 2]-.2)*.11+.006
            along = ((grid-(x, 0, 0)) @ t)/4+.15*i
            tint = np.broadcast_to([.51, 1., .83, .98, .51], row.shape)
            for j in range(4):
                pair = slice(j, j+2)
                m.grid(TRIM, grid[:, pair], np.stack([along, row], -1)[:, pair], tint[:, pair])


def split_arch(span=5.52, height=9.25, seed=4):
    """Two eroded tips over the path, with a hollow flute inside each cheek.

    Span is measured between the stems. Height is the upper broken joint.
    Darkened stations are real, recessed joints between the six courses.
    """
    m, g = Mesh(), bays.rng(f"split{seed}")
    for sign in (-1, 1):
        x = sign*span/2
        _calyx(m, x)
        # centre height, width at centre, outer radius, inside projection
        stations = np.array([
            (.0, 1., .78, .0), (.13, .995, .72, .0), (.27, .995, .67, .0),
            (.43, .98, .64, .0), (.58, .948, .61, .01),
            (.63, .925, .60, .07), (.658, .91, .60, .23), (.68, .894, .59, .46),
            (.705, .865, .59, .46), (.79, .771, .56, .27), (.865, .645, .51, .13),
            (.935, .464, .45, .04), (.98, .288, .38, .0),
            (1. if sign > 0 else .991, .167 if sign>0 else .198, .32, .0)])
        centres = np.column_stack([stations[:,1]*x, np.zeros(len(stations)), stations[:,0]*height])
        # Side grooves meet a pair of longer flutes along the inner arris.
        angle = np.linspace(0, math.tau, 25)
        radii = np.array([1., 1., 1., 1., 1., 1., .96, .84, .97, .80, .98, .9, 1.,
                          .9, .98, .80, .97, .84, .96, 1., 1., 1., 1., 1., 1.])
        tangents = unit(np.gradient(centres, axis=0))
        hoop, light = [], []
        for i, (centre, t, (_, _, r, beak)) in enumerate(zip(centres, tangents, stations)):
            across = np.array([sign*t[2], 0., -sign*t[0]])
            off = radii*np.cos(angle)*r - beak*np.clip(-np.cos(angle), 0., 1.)**2
            ring = off[:, None]*across + (radii*np.sin(angle)*r)[:, None]*(0., sign, 0.)
            if i in (2, 3, 4, 9, 11):
                for j, (shrink, tone) in enumerate(((1., .93), (.96, .34), (1., .87))):
                    hoop.append(centre+(j-1)*.032*t+ring*shrink)
                    light.append(tone)
            else:
                hoop.append(centre+ring)
                light.append(.66 if i == 0 else 1.)
            if i:
                m.hull(np.vstack([prev[::4], hoop[-1][::4]]))
            prev = hoop[-1]
        p = np.array(hoop)
        length = np.r_[0., np.cumsum(np.linalg.norm(np.diff(p.mean(1), axis=0), axis=1))]
        uv = np.stack(np.broadcast_arrays(angle[None, :]*.16, length[:, None]/TILE[WHITE]), -1)
        m.grid(WHITE, p, uv, np.outer(light, np.minimum(radii**2, 1.)))
        jag(m, WHITE, p[-1, :-1], tangents[-1], g, .35)
    return m


def ward(h=2., carved=True, seed=0):
    """A wooden point with a hooked lid on each cheek, bound below the face."""
    m, g = Mesh(), bays.rng(f"ward{seed}")
    axis = np.array([g.uniform(-.07, .07), g.uniform(.14, .30), 1.])
    neck = axis*(h-.61)
    craft.member(m, -.54*axis, neck+.07*axis, .198, .18, W, "beam0",
                 arris=.026, taper=.86, up=(0., 1., 0.), ends=(False, False), col=.74)
    # Carve the blade out of the same timber. Its neck overlaps the shaft.
    rows = [(-.052, .09, .085), (.17, .145, .105), (.33, .142, .097),
            (.49, .073, .064), (.61, .008, .01)]
    path = np.array([neck+z*axis+(0., z*z*.24, 0.) for z, _, _ in rows])
    points = np.array([c+np.array([[-w,0.,0.], [0.,-d,0.], [w,0.,0.],
                                    [0.,d,0.], [-w,0.,0.]]) for c, (_, w, d) in zip(path, rows)])
    u = np.linalg.norm(path-neck, axis=1)/W.metres
    for j in range(4):
        uv = np.stack(np.broadcast_arrays(u[:, None], W.v("beam1", [.1, .88])), -1)
        m.grid(W.mat, points[:, j:j+2], uv, .77)
    m.poly(W.mat, points[-1, :-1], col=.8)
    if carved:
        for s in (-1., 1.):
            # Eye in the sloping face on either side of the nose.
            a = neck+.265*axis+(s*.071, .070, 0.)
            across = np.array([s, -.72, 0.])
            outline = np.array([u*across+(v+.58*u)*axis for u, v in
                                ((-.069, .0), (-.024, -.061), (.031, -.048),
                                 (.066, .014), (.024, .064), (-.028, .056))])
            if s > 0:
                outline = outline[::-1]
            rings = [a+scale*outline+(0., y, 0.) for scale, y in
                     ((1., -.014), (.79, .023), (.37, .025), (.26, .017))]
            for i, (lo, hi) in enumerate(zip(rings, rings[1:])):
                row = "edge" if i == 1 else "beam1"
                grid = np.stack([lo, hi])[:, [0,1,2,3,4,5,0]]
                uv = np.stack([grid[..., 2]/2., W.v(row, .5+(grid[...,0]-a[0])*4)], -1)
                m.grid(W.mat, grid, uv, (.45, 1.1, .37)[i], False)
            m.poly(W.mat, rings[-1], [(p[2]/2, W.v("beam1", .5+(p[0]-a[0])*4)) for p in rings[-1]], .28)
    craft.turns(m, neck, axis, .19, .18, 4, .018, F, up=(0., 1., 0.))
    for s in (-1, 1):
        end = neck+(s*.088, .086, 0.)
        craft.rope(m, [end, end+(s*.044, .032, -.10),
                       end+(s*.096, .019, -.39-.09*s)], .013, F, sides=4)
    m.hull(np.vstack([p+np.array([[-.11,-.1,0.], [.11,-.1,0.], [.11,.10,0.], [-.11,.10,0.]])
                      for p in (-axis*.25, path[-1])]))
    return m

def fan(x0, y0, x1, y1, high, seed=1, flood=False):
    """Silt with wet green edges. 'high' includes the local ground height."""
    m = works.silt(x0, y0, x1, y1, high, seed, -9, step=.245 if flood else .7)
    for p, _, c, _ in m.parts[SILT]:
        x, y = p[..., 0], p[..., 1]
        r = np.hypot((x-(x0+x1)/2)/(x1-x0), (y-(y0+y1)/2)/(y1-y0))
        wet = np.clip((r-.15)*5.+.19*np.sin(2*x+y), 0., 1.)[...,None]
        c *= (1.-wet)*(.94,.83,.72)+wet*(.36,.41,.22)
        if flood:
            # Flood deposits sort by height, with small fragments left on
            # the exposed ridges. Sample the actual triangles for each foot.
            z = p[...,2]+.055*np.sin(4*x+1.4*y)
            c *= np.interp(z,[.55,.67,.71,.85,1.,1.08,1.10,1.37,1.41,1.8],
                           [.55,1.52,.86,1.35,1.2,1.64,.90,1.25,1.59,1.12])[...,None]
            g = bays.rng("wash"+str(seed))
            for tri in p:
                point = tri.mean(0)
                if point[2] < .56 or g.random() > .067:
                    continue
                size = g.uniform(.055,.21)
                bays.block(m,point-(0,0,size*.18),g,size,
                           DARK if g.random()<.77 else WHITE,g.uniform(.42,.93))
    return m


def chips(seed=0):
    """Worn fragments at the waterline, set into the soil."""
    m, g = Mesh(), bays.rng(f"chip{seed}")
    for i in range(4):
        a = i*math.tau/4+seed
        r = .16*i
        bays.block(m, (r*math.cos(a), r*math.sin(a), -.046), g,
                   .39-.065*i, DARK if i or seed % 2 else WHITE, .76, solid=i == 0)
    return m

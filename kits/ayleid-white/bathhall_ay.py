"""Drowned stonework. The ledge and stair have zero at the top and face +Y."""
import math
import numpy as np

import bays
import works_ay as W
from lite import craft, parts
from lite.mesh import Face, Mesh
from stock import BRONZE, SILVER, SILT, TRIM, WHITE, PAVE, WELK, slab, sweep

def sluice_bay(opening=.1, rise=3.2):
    """The displaced door hangs at the high water mark. Silt has packed its sill."""
    m = bays.wall("plain", 1)
    m.add(W.sluice(opening), (0, .32, rise))
    m.add(W.silt(-2.5, 0, 2.5, 2.4, lambda x, y: (rise+.48)*math.exp(-((x/1.68)**2+(y/1.15)**2)), 5), (0, .01, 0))
    return m


def throat(width=2.46, height=5.74):
    """The tall mouth catches light over water. The second bay drops underwater."""
    m, t = Mesh(), bays.T
    f = bays.face(z1=6.)
    o = bays.bone(width, height, n=15, s=1.5)
    parts.panel(m, f, WHITE, [o], tint=bays.tone)
    parts.band(m, f, o, .18, .095, TRIM, bays.band("knots"))
    q = Face((-1.5, -t, 0), (1.5, -t, 0), (-1.5, -t, 6), (1.5, -t, 6))
    parts.panel(m, q, WHITE, [o], tint=bays.tone)
    P = np.roll(o, -1, axis=0)
    for a, b in zip(P, P[1:]):
        A, B = f.at(*a), f.at(*b)
        bays.toward(m, TRIM, (A, B, B-(0, t, 0), A-(0, t, 0)), (0, 0, 2))
    for sign in (-1, 1):
        m.solid((sign*(.75+width/4), -t/2, 3.), (1.5-width/2, t, 6.))
    m.solid((0, -t/2, (height+6)/2), (width, t, 6-height))
    return m


def flight(width=2.4, n=8, rise=.15, depth=.25):
    """A projecting stone flight on a deep ashlar foundation."""
    m = Mesh()
    for i in range(n):
        top = -(i+1)*rise
        slab(m, PAVE, -width/2, i*depth, width/2, (i+1)*depth, top-rise, top, .012, .82)
        slab(m, TRIM, -width/2, i*depth, width/2, (i+1)*depth, -4.5, top-rise, .008, .64, row=bays.band('flutes'))
        m.solid((0, (i+.5)*depth, (top-4.5)/2), (width, depth, top+4.5))
    return m


def scallops(seed=0, span=3., water=-.35):
    """Lily cusps between the rolled edge and a double fringe of dried mud."""
    m, g = Mesh(), bays.rng("scales"+str(seed))
    n = round(span/.375)
    for j in range(n):
        centre = span*((j+.5)/n-.5)
        for sign in (-1, 1):
            path = [(centre+sign*x*span/n, .093, z) for x, z in ((.49, water-.06), (.44, -.23), (.29, -.15), (0, -.074))]
            sweep(m, TRIM, path, [(.028, 0), (.021, .018), (0, .043), (-.018, .017), (-.027, 0)], up=(0, 1, 0), row=bays.band("mould"))
    for h, d in ((water+.07, .095), (water+.17, .045)):
        a = np.linspace(-span/2, span/2, 53)
        z = h+g.uniform(-d*.52, d*.42, len(a))
        G = np.stack([np.stack((a, a*0+y, z+v), 1) for y, v in ((.055, d*.25), (.116, d*.15), (.143, -d*.38), (.08, -d))])
        m.grid(SILT, G, np.stack((G[..., 0]/2, G[..., 2]*1.8), -1), .69, True)
    for _ in range(17):
        bays.block(m, (g.uniform(-span/2, span/2), .132, water+g.uniform(.03, .11)), g, g.uniform(.03, .086), SILT, .9)
    return m


def grille(seed=0, broken=True):
    """A broken wheel of bronze in a well, with a sunlit cap and trailing roots."""
    m = bays.ceiling("open", seed)
    for i in range(10):
        a = i*math.tau/10
        for sign in (-1, 1):
            P = []
            for r, b in ((.12, 0), (.32, .15), (.68, .31), (1., .25), (1.44, 0)):
                t = a+sign*b
                P.append((r*math.cos(t), r*math.sin(t), .03))
            if broken and i in (3, 4, 5):
                P = [(*P[2][:2], -.32), *P[3:]]
            craft.bent(m, P, .052, .067, BRONZE, "bar", arris=.006)
    m.add(W.drape(8, seed, (.65, 2.45), .74), (0, -.96, .08))
    m.poly(WELK, [(1.4*math.cos(a), 1.4*math.sin(a), 2.25) for a in np.linspace(0, -math.tau, 17)[:-1]], None, .6)
    return m


def oil_jar(scale=1.):
    """Wide silvered bowls nested in carved marble petals, all one fitted vessel."""
    m = Mesh()
    prof = [(.18, 0), (.255, .06), (.355, .29), (.36, .49), (.29, .65), (.22, .72), (.25, .75), (.25, .8), (.21, .8), (.19, .69), (.24, .62), (.29, .48), (.25, .25), (.001, .12)]
    m.lathe(SILVER.mat, (0, 0, 0), [(r*scale, z*scale) for r, z in prof], 20, 1.)
    # The silver plate occupies a single row. Preserve the warm edge at its lip.
    for _, uv, _, _ in m.parts[SILVER.mat]:
        uv[..., 1] = SILVER.v('plate', uv[..., 1]/uv[..., 1].max())
    bays.spun(m, (0, 0, 0), [(r*scale, z*scale, k) for r, z, k in ((.22, 0, "plain"), (.24, .055, "mould"), (.23, .09, "plain"), (.35, .24, "wells"), (.362, .34, "wells"))], 20)
    for i in range(10):
        a = math.tau*i/10
        p = [np.array((r*math.cos(a), r*math.sin(a), z))*scale for r, z in ((.23, .08), (.36, .23), (.382, .34), (.37, .46), (.346, .55))]
        sweep(m, TRIM, p, np.array([(.092, 0), (.04, .026), (0, .045), (-.04, .026), (-.092, 0)])*scale, up=(math.cos(a), math.sin(a), 0), row=bays.band('plain'), scale=[.35, .92, 1, .6, .04])
    m.solid((0, 0, .4*scale), (.64*scale, .64*scale, .8*scale))
    return m


def rest(w=1.6):
    m = W.bench(w)
    slab(m, TRIM, -w/2, -.30, w/2, -.20, .39, .86, .03, row=bays.band('wells'))
    for side in (-1, 1):
        x = side*(w/2-.07)
        slab(m, TRIM, x-.07, -.2, x+.07, .2, .42, .68, .024, row=bays.band('knots'))
        sweep(m, TRIM, [(side*r*w, -.25, h) for r, h in ((.47, .65), (.49, .88), (.34, .93), (.16, 1.06), (0, 1.08))], [(-.045, -.066), (.045, -.066), (.066, .066), (-.066, .066)], up=(0, 1, 0), row=bays.band("mould"))
    m.solid((0, -.25, .64), (w, .1, .46))
    return m


def cup(live=True):
    m = Mesh()
    bays.spun(m, (0, 0, 0), [(.21, 0, 'plain'), (.2, .07, 'mould'), (.114, .11, 'plain'), (.12, .18, 'flutes'), (.23, .245, 'wells'), (.27, .345, 'wells'), (.23, .34, 'plain'), (.08, .23, 'plain')], 16)
    if live:
        W.crystal(m, (0, 0, .24), .64, .135, (.39, .06))
        W.crystal(m, (-.09, .06, .25), .33, .075, (-.25, .2))
    m.solid((0, 0, .17), (.36, .36, .34))
    return m


EYE_PROJECTION = .097
EYE_DROP = .117
EYE_RADIUS = .045


def hook(eye=True, seed=1, projection=.34):
    """Wall fitting includes the bronze loop. Adjustable projection, 6 mm section for the 40 × 40 × 10 mm ring (Skyrim.esm 0877AB). The loose ring is recorded separately."""
    m = Mesh()
    craft.bent(m, [(0, -.03, 0), (0, .185, 0), (0, .30, -.076), (0, .397, -.066), (0, .435, .02)], .046, .044, BRONZE, "bar", up=(1, 0, 0), arris=.006)
    craft.bent(m, [(.084*math.cos(a), .02, .084*math.sin(a)) for a in np.linspace(0, math.tau, 15)], .028, .028, BRONZE, "bar", up=(0, 1, 0), arris=.004)
    m.add(W.drape(8, seed, (.47, 1.01), .052), (0, .235, .02))
    for rows in m.parts.values():
        for p,_,_,normals in rows:
            p[...,1]*=projection/.34
            normals[...,1]*=.34/projection
            normals/=np.maximum(1e-9,np.linalg.norm(normals,axis=-1,keepdims=True))
    if eye:
        # Keep the wire round and turn it through the hanging ring.
        craft.bent(m, [(0., projection+EYE_RADIUS*math.cos(a), -EYE_DROP+EYE_RADIUS*math.sin(a))
                       for a in np.linspace(0, math.tau, 25)], .006, .006, SILVER, "bar", up=(1, 0, 0), arris=.002)
    return m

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
    """Eight bronze lilies within a stepped marble throat, daylight beyond."""
    import roots_ay as roots
    m, g = Mesh(), bays.rng(f"wheel {seed}")
    def polar(a,r,z):
        return (r*math.cos(a),r*math.sin(a),z)
    def circle(r,z):
        return [polar(a,r,z) for a in np.linspace(0,math.tau,49)]
    m.poly(WHITE,[(-1.5,1.5,0),(1.5,1.5,0),(1.5,-1.5,0),(-1.5,-1.5,0)],
           None,.85,[circle(1.42,0)[:-1]])
    # Follow the underside inwards then turn up into the well.
    for r,z,s,h,key in [(1.47,0,1.43,-.09,"mould"),(1.43,-.09,1.31,-.09,"knots"),
                         (1.31,-.09,1.25,-.035,"mould"),(1.25,-.035,1.25,.13,"flutes"),
                         (1.25,.13,1.32,.22,"mould"),(1.32,.22,1.32,.46,"wells")]:
        P=np.array([circle(r,z),circle(s,h)])
        uv=np.stack(np.meshgrid(np.linspace(0,5,49),bays.band(key)),2)
        m.grid(TRIM,P,uv,.81,True)
    m.grid(WHITE,np.array([circle(1.32,.46),circle(1.47,2.32)]),
           np.stack(np.meshgrid(np.linspace(0,2,49),[0,.46]),2),.82,True)
    m.poly(WELK,circle(1.48,2.31)[-2::-1],None,.64)
    for r,d in ((1.21,.085),(.92,.036),(.215,.072),(.136,.031)):
        craft.bent(m,circle(r,-.048),d,.063,BRONZE,"bar",arris=.005)
    for i in range(8):
        a=math.tau*i/8
        for sign in (-1,1):
            P=[polar(a+sign*t,r,-.044) for r,t in
               ((.21,0),(.41,.23),(.62,.287),(.78,.249),(.91,.156),(1.21,0))]
            if broken and i==3:
                P=[(*P[2][:2],-.29),(*P[3][:2],-.12),*P[4:]]
            craft.bent(m,P,.046,.056,BRONZE,"bar",arris=.005)
        craft.bent(m,[polar(a,r,z) for r,z in ((1.31,-.04),(1.,-.07),(.78,-.12),(.63,-.15))],
                   .056,.06,BRONZE,"bar",arris=.006,taper=.32)
    for i in (1,2,3,8,9,13,17):
        a=math.tau*i/18
        d=roots.direction(a)
        at=1.27*d+[0,0,.09]
        roots._canopy(bays.m_cover(m),g,at,.33)
        roots._ivy(m,g,at,-d,.26,g.uniform(.56,2.06))
    return m


def ledge_lily():
    """The pool order meets a square abacus below the coffers."""
    import bath_ay
    m=bath_ay.lily(8.02,.28,lean=0.,waterline=4.15,seed=31)
    slab(m,TRIM,-.61,-.61,.61,.61,8.79,9.,.034,row=bays.band("knots"))
    return m


def oil_jar(scale=1.):
    """Wide silvered bowls nested in carved marble petals, all one fitted vessel."""
    m = Mesh()
    import court_ay
    # Hammered silver swells behind the petals, with a rolled lip.
    prof = [(.18,0,.5),(.255,.06,.62),(.33,.23,.78),(.355,.29,.88),
            (.36,.39,.93),(.349,.48,.86),(.325,.55,.81),(.287,.61,.84),
            (.237,.662,.91),(.19,.69,.73),(.19,.717,.58),(.232,.728,.91),
            (.243,.745,1.),(.23,.758,.78),(.253,.78,.94),(.25,.8,1.),
            (.205,.8,.8),(.19,.765,.66),(.17,.69,.45),(.24,.62,.41),
            (.29,.48,.48),(.25,.25,.38),(.001,.12,.32)]
    court_ay._silver(m,(0,0,0),[(r*scale,z*scale,c) for r,z,c in prof],36)
    court_ay._cuff(m,(0,0,.696*scale),.208*scale,32)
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
    if not eye:
        m.add(W.drape(8, seed, (.47, 1.01), .052), (0, .235, .02))
    for rows in m.parts.values():
        for p,_,_,normals in rows:
            p[...,1]*=projection/.34
            normals[...,1]*=.34/projection
            normals/=np.maximum(1e-9,np.linalg.norm(normals,axis=-1,keepdims=True))
    if eye:
        m.add(W.drape(8, seed, (.47, 1.01), .052), (-.32, .09, .01))
        craft.bent(m, [(0, .047, 0), (-.32, .047, 0), (-.32, .134, .036)], .036, .036, BRONZE, "bar", arris=.004)
        # Keep the wire round and turn it through the hanging ring.
        craft.bent(m, [(0., projection+EYE_RADIUS*math.cos(a), -EYE_DROP+EYE_RADIUS*math.sin(a))
                       for a in np.linspace(0, math.tau, 25)], .006, .006, SILVER, "bar", up=(1, 0, 0), arris=.002)
    return m


def lily_wall():
    """A recessed stem flanked by two folded leaves beneath the blind arch."""
    m=bays.wall("arch")
    for side in (-1,1):
        for x,z,w,h in ((.0,1.,.24,1.61),(.075,1.1,.56,.94),(.09,.84,.66,.63)):
            t=np.linspace(0,1,17)
            run=x+w*np.sin(t*math.pi)*.63
            if x:
                run+=w*t*.82
            P=np.stack([side*run,np.full_like(t,-.186),z+t*h],1)
            sweep(m,TRIM,P,[(-.092,0),(-.067,.025),(-.056,.042),
                            (-.043,.011),(0,.079),(.043,.011),(.056,.042),(.067,.025),(.092,0)][::-1],
                  up=(0,1,0),row=bays.band("mould"),scale=.12+.88*np.sin(t*math.pi)**.65)
        spine=[(side*x,-.184,z) for x,z in ((.22,.53),(.13,.77),(.046,1.),(.0,1.84))]
        sweep(m,TRIM,spine,[(-.055,0),(-.03,.055),(0,.07),(.03,.055),(.055,0)][::-1],
              up=(0,1,0),row=bays.band("flutes"),scale=[1.,.91,.75,.08])
    return m

"""The enclosed feeding well. Floor datum zero, level arrival on the south."""
import math
import numpy as np

import vs_made as made
import vs_tower as tower
from vs_stock import (curve, Mesh, WALL, FLOOR, TRIM, METAL, LAMP, BRZ, FE, WOOD, DARK, Z,
                      Face, damp, egg, craft, faced, parts, rand, row, strip, tube, unit)

STEP = math.tau/16
NICHES = (2, 5, 7, 9, 11, 13, 15)


def ray(i):
    return np.array([math.sin(i*STEP), -math.cos(i*STEP), 0.])


def sill(i, depth):
    return max(depth+.88 if i == 15 else depth*(13.5-i)/13+1.06, depth-.93)


def _ring(m, c, normal, r=.133):
    t = np.cross(normal, Z)
    boss = c+Z*r
    # A rolled bronze rim around a recessed keeper and a folded eye.
    tube(m,METAL,[boss+.008*normal+.113*(math.cos(a)*t+math.sin(a)*Z)
                  for a in np.linspace(0,math.tau,21)],.014,6,(1.34,1.08,.82))
    tube(m,METAL,[boss+.053*normal+.059*(math.cos(a)*normal+math.sin(a)*Z)
                  for a in np.linspace(0,math.tau,17)],.018,6)
    craft.turned(m, boss-normal*.078, normal,
                 [(0, .126), (.076, .131), (.095, .105), (.107, .066), (.136, .053)], BRZ, "plate", 12)
    for r in (.076,.126):
        tube(m,METAL,[boss+.017*normal+r*(math.cos(a)*t+math.sin(a)*Z)
                      for a in np.linspace(0,math.tau,21)],.008,5,(1.46,1.18,.72))
    for side in (-1, 1):
        craft.turned(m, boss+side*.094*t, normal,
                     [(0, .021), (.028, .023), (.042, .014)], FE, "bar", 6)
    tube(m, METAL, [c+.061*normal+r*(t*math.cos(a)+Z*math.sin(a))
                    for a in np.linspace(0, math.tau, 29)], .033, 7)


class _Course(Face):
    """Carry one length of ashlar round the shaft, including the last joint."""
    def __init__(self, a, b, crown, index):
        super().__init__(a, b, a+crown*Z, b+crown*Z)
        # Inside faces run clockwise, opposite the station numbers.
        self.repeats = round(16*self.L/4)/16
        self.start = -index*self.repeats

    def uv(self, s, h, mat):
        uv = super().uv(s, h, mat)
        uv[..., 0] = self.start + self.repeats*s/self.L
        return uv


def _votive(m, f, h):
    """Mephala in bronze against a single carved web, between the lamp bays."""
    centre = f.L/2
    at = lambda x, z, d: f.at(centre+x, h+z, d)
    craft.turned(m, at(0, 0, -.02), f.out, [(0,.71),(.09,.71),(.13,.65)],
                 BRZ, "plate", 12)
    a = np.linspace(0, math.tau, 12, endpoint=False)
    u, v = np.cos(a), np.sin(a)
    points = at(.62*u, .62*v, .114)
    m.poly(TRIM, points, np.stack([.1+.098*u, row("web", .5-.48*v)], 1), 1.23)
    for side in (-1, 1):
        for j, dz in enumerate((-.44, -.16, .16, .44)):
            knee=at((.32 if j in (0,3) else .43)*side,dz*.83+.085,.179)
            leg=curve([at(.058*side,dz*.29,.162),at(side*.21,dz*.56,.197),
                       knee,at((.35 if j in (0,3) else .55)*side,dz,.118)],4)
            tube(m,METAL,leg,np.linspace(.031,.012,len(leg)),6)
            craft.turned(m,knee-.036*f.out,f.out,[(0,.032),(.04,.048),(.067,.019)],BRZ,"plate",8)
    for r in (.608,.695):
        t=np.linspace(0,math.tau,41)
        tube(m,METAL,at(r*np.cos(t),r*np.sin(t),.114),.014,6,(1.6,1.26,.89))
    for z, r in ((.12,.155), (-.103,.087)):
        craft.turned(m, at(0,z,.103), f.out, [(0,r),(.082,r),(.145,r*.43)],
                     BRZ, "plate", 8, col=1.3)


def _landing(m, a, b):
    """Return the coping across the landing and carry its load into the wall."""
    v = unit(b-a)
    m.quad(WALL, a-.52*Z, b-.52*Z, b, a)
    for z, w, h, band in ((.11,.29,.26,"rib"), (.34,.28,.24,"names"), (.54,.36,.17,"web")):
        craft.member(m, a+.22*v+z*Z, b+z*Z, w, h, made.STONE, band, arris=.018)
    m.solid((a+b)/2+.29*Z, (.29, math.dist(a,b), .62), -.5*STEP)
    # Two stepped corbels beneath the level portion only. The landing
    # extends half a facet each side of the entry.
    for station in (-.32,.25):
        axis = ray(station)
        end = np.linalg.norm(a[:2])
        wall = np.linalg.norm(b[:2])
        for j, (reach, w) in enumerate(((.83,.51),(.62,.46),(.41,.42),(.22,.38))):
            z = (a[2]-.645-j*.28)*Z
            craft.member(m, wall*axis+z, (wall-reach*(wall-end))*axis+z, w, .30,
                         made.STONE, "rib" if not j else "a", arris=.027, seed=j)
    craft.member(m, a-.45*Z, b-.45*Z, .13, .17, made.STONE, "rib", arris=.015)


def _ramp(m, r, depth, width, R):
    """The paving, soffit and parapet share radial joints and collision stations."""
    inner = r-width
    chips = np.random.default_rng(6317)
    # Subdivide each facet in four, extending the outside into the wall.
    steps = np.linspace(-.5, 13.5, 57)
    height = depth*np.minimum(1., (13.5-steps)/13)
    axis = np.array([ray(i) for i in steps])
    top = Z*height[:, None]
    inner_edge = top+inner*axis
    outer_edge = top+(r/math.cos(STEP/2)+.02)*axis
    floor = np.stack([inner_edge, outer_edge], axis=1)
    run = steps*STEP*(r-width/2)
    uv = np.stack(np.broadcast_arrays(run[:, None], [0, width]), -1)/4
    m.grid(FLOOR, floor, uv, .95)
    m.grid(WALL, floor-.52*Z, uv, .57, back=True)
    m.grid(FLOOR, np.stack([inner_edge-.52*Z, inner_edge], 1),
           np.stack(np.broadcast_arrays(run[:, None], [0, .52]), -1)/4, .82)
    for j, (a, b) in enumerate(zip(floor, floor[1:])):
        # Each convex hull has the same four bearing points as its paving.
        ends = np.vstack([a, b])
        m.hull(np.vstack([ends, ends-.52*Z]))
        # A broad parapet of battered masonry with a narrower, worn cap.
        for k, (lo, hi, front, back, material) in enumerate((
                (-.055, .48, .008, .31, WALL), (.455, .63, -.058, .371, FLOOR))):
            u = axis[j:j+2]
            foot = inner_edge[j:j+2]
            arris = R.uniform(.015,.047) if k else .026
            sec = [(front, lo), (back, lo), (back, hi-arris), (back-arris, hi),
                   (front+arris, hi), (front, hi-arris)]
            G = np.stack([foot+u*x+Z*z for x, z in sec], 1)
            if k:
                # Let the mortar bed show in the recess between worn caps.
                bed=G.mean(axis=1)
                for a,b in ((0,1),(1,2),(2,3),(3,4),(4,5),(5,0)):
                    stripbed=G[:,[a,b]]*.86+bed[:,None]*.14
                    m.quad(WALL,stripbed[0,0],stripbed[1,0],stripbed[1,1],stripbed[0,1],None,.45)
                G[:, 2:6] += (G[::-1, 2:6]-G[:, 2:6])*chips.uniform(.008,.022,(2,4,1))
                G[:, 3:5] -= Z*chips.uniform(.002,.017,(2,2,1))
                # Fit worn shoulders along the cap, with an occasional
                # deeper scallop from a chain sliding over the edge.
                t=np.linspace(0.,1.,8)[:,None,None]
                cap=G[0]+t*(G[1]-G[0])
                chip=chips.uniform(.002,.024,(8,2,1))
                chip[chips.integers(1,7),j%2]+=.023
                cap[:,3:5]-=chip*Z
                cap[:,2:4]-=u[0]*chip[:,:1]
                cap[:,4:6]+=u[1]*chip[:,1:]
                m.poly(material,cap[0],None,.56)
                m.poly(material,cap[-1,::-1],None,.56)
            for q in range(6):
                nxt = (q+1)%6
                v = math.dist(sec[q], sec[nxt])
                if k:
                    # The worn coping is floor stone. Carry one metre scale
                    # across all six faces, including the narrow bevels.
                    u0,u1=steps[j:j+2]*STEP*inner/1.21
                    seam=sum(math.dist(sec[i],sec[i+1]) for i in range(q))
                    v0,v1=.14+seam/1.21,.14+(seam+v)/1.21
                    uv=np.stack(np.broadcast_arrays(np.linspace(u0,u1,8)[:,None],[v0,v1]),2)
                    m.grid(material,cap[:,[q,nxt]],uv,R.uniform(.78,1.01),back=True)
                    continue
                else:
                    u0, u1 = steps[j:j+2]*STEP*inner/4
                    v0, v1 = sec[q][1]/4, sec[nxt][1]/4
                    if v0 == v1:
                        v1 += v/4
                m.quad(material, G[0, q], G[1, q], G[1, nxt], G[0, nxt],
                       [(u0,v0),(u1,v0),(u1,v1),(u0,v1)], R.uniform(.79, 1.01))
            if j == 0 and not k:
                m.poly(material, G[0], None, .72)
            if j == len(floor)-2 and not k:
                m.poly(material, G[1, ::-1], None, .72)
        if j in (4,13,21,35):
            from vs_scarp import _tangle
            _tangle(m,chips,foot.mean(0)-.052*unit(u.sum(0))+.608*Z,
                    -unit(u.sum(0)),chips.uniform(.51,.98),chips.uniform(.47,.68))
        rail = np.vstack([foot, foot+.32*u])
        m.hull(np.vstack([rail, rail+.63*Z]))
    _landing(m, *floor[0])


def tether():
    """Double-sided bronze saddle. Place on the inner edge of the ramp."""
    m=Mesh()
    c,v=np.zeros(3),ray(0)
    # Bend the strap round the stone on a radiused former. The two
    # rolled edges follow the same bend as the punched centre plate.
    path=curve([-.094*v+.391*Z,-.098*v+.536*Z,-.084*v+.602*Z,
                -.049*v+.632*Z,.038*v+.637*Z,.299*v+.638*Z,
                .369*v+.626*Z,.397*v+.584*Z,.401*v+.503*Z,.399*v+.398*Z],4)
    across=np.array([1.,0.,0.])
    normal=unit(np.cross(np.gradient(path,axis=0),across))
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    outline=[(-.066,-.011),(.066,-.011),(.066,.014),(.052,.017),(-.052,.017),(-.066,.014)]
    skin=np.stack([path+x*across+y*normal for x,y in outline],1)
    for i in range(6):
        uv=np.stack(np.broadcast_arrays(arc[:,None]/BRZ.metres,BRZ.v("strap",[.13,.87])[None]),2)
        m.grid(METAL,skin[:,[i,(i+1)%6]],uv,.96)
    m.poly(METAL,skin[0],None,.71)
    m.poly(METAL,skin[-1,::-1],None,.71)
    for side in (-1,1):
        tube(m,METAL,path+across*side*.066,.013,7,(1.34,1.14,.81))
    for d,off in ((v,.4),(-v,-.096)):
        shoe=c+off*v
        craft.turned(m,shoe+.423*Z-.084*d,d,[(0,.062),(.084,.077),(.097,.064),
                     (.107,.042)],BRZ,"plate",16)
        craft.turned(m,shoe+.533*Z-.123*d,d,[(0,.022),(.134,.026),
                     (.142,.041),(.153,.04),(.161,.026)],FE,"bar",12)
        craft.turned(m,shoe+.533*Z+.013*d,d,[(0,.053),(.006,.056),(.013,.049)],
                     BRZ,"plate",16)
        for side in (-1,1):
            pin=shoe+.587*Z+.032*side*across
            craft.turned(m,pin-.055*d,d,[(0,.013),(.059,.017),(.071,.009)],BRZ,"plate",8)
    _ring(m,c+.34*v+.29*Z,v)
    _ring(m,c+.28*Z,-v)
    return m


def well(r=6.15, depth=6.6, width=2.25, seed=0):
    from vs_wall import paving
    if r < 5.7 or not 1.95 <= width <= r-3.5 or not 5.5 <= depth <= 7.5:
        raise ValueError("allow a full door, ramp and breathing room beneath the hoist")
    R = rand(("well", seed))
    corners = np.array([ray(i+.5)*r/math.cos(STEP/2) for i in range(16)])
    m = paving(corners[:, :2], seed=seed, kerb=False, gone=0, cell=1.6)
    # Inlaid paving. A slight battered rise rims the older bed, leaving
    # mortar in the joints and a clear contact patch for each object.
    rng=np.random.default_rng(91)
    for xi in range(-5,5):
        for yi in range(-5,5):
            centre=np.array([xi+.5,yi+.5])*1.06
            if np.linalg.norm(centre)>5.34:
                continue
            ring=[]
            for side in range(4):
                v=ray(side*4)[:2]
                e=ray(side*4+4)[:2]
                for distance in (-.473,-.29,.12,.47):
                    ring.append(centre+v*rng.uniform(.502,.527)+distance*e)
            stone=np.array(ring)
            top=np.c_[stone+.026*(centre-stone),rng.uniform(.001,.003,len(stone))]
            base=np.c_[stone,np.full(len(stone),-.006)]
            m.poly(FLOOR,top,top[:,:2]/2.36,rng.uniform(.68,1.11))
            wrap=np.stack([base,top])[:,np.r_[0:16,0]]
            m.grid(FLOOR,wrap,wrap[...,:2]/2.36,.49,False)
    # A low, salt-eaten foot course. Shorter remnants survive at the
    # bottom of the flight, leaving the entry and the last step clear.
    import vs_wall
    for i in range(2,13):
        for side in (-1,1):
            station=ray(i+side*.25)
            h=R.uniform(.13,.32)
            vs_wall._spalled(m,station*6.14+Z*(h*.5-.02), (1.19,.27,h),
                             (i+side*.25)*STEP,0.,R.uniform(.49,.8),seed+i*3+side)
    crown = depth+3.85
    for i, a in enumerate(corners):
        b = corners[i-1]
        f = _Course(a, b, crown, i)
        holes = []
        if i in NICHES or not i:
            low = sill(i, depth) if i else depth
            w, h = (1.64, 2.16) if i else tower.DOOR
            o = egg(f.L/2, low, w, h, foot=.72 if i else .78, n=5 if i else 4)
            holes.append(o)
            parts.opening(m, f, o, .86 if i else .43, WALL, backmat=WALL,
                          rect=lambda uv: uv*[w/4,h/4]+i*.1, col=.78, inner=.44 if i else .12)
            tower.surround(m, f, o, .20, .094, "web" if not i or i in (7, 9) else "names", notch=not i)
        faced(m, f, WALL, holes=holes, cuts=(.65, 2.9, 5.4, 8.2), tint=damp(0., 1.5))
        if i in (6, 8, 10):
            _votive(m, f, depth+.13)
        # Set the collision behind the full depth of each reveal.
        if holes:
            for side in (-1, 1):
                m.solid(f.at(f.L/2+side*(w+f.L)/4, crown/2, -.2),
                        ((f.L-w)/2+.02, .4, crown), f.yaw())
            m.solid(f.at(f.L/2, low/2, -.18), (w, .36, low), f.yaw())
            m.solid(f.at(f.L/2, (crown+low+h)/2, -.18), (w, .36, crown-low-h), f.yaw())
            m.solid(f.at(f.L/2, low+h/2, -.94 if i else -.53), (w, .2, h), f.yaw())
        else:
            m.solid(f.at(f.L/2, crown/2, -.17), (f.L+.12, .34, crown), f.yaw())
        # The 23 cm stone plinth projects into the walk all around the foot.
        m.solid(f.at(f.L/2, .235, .028), (f.L, .136, .23), f.yaw())
        # Corbelled masonry closes the top around a light well.
        for j, (q, t) in enumerate(((1., .84), (.84, .68), (.68, .58))):
            z = crown+j*.21
            m.quad(FLOOR, a*q+z*Z, b*q+z*Z, b*t+z*Z, a*t+z*Z, None, .72)
            m.quad(WALL, a*t+z*Z, b*t+z*Z, b*t+(z+.21)*Z, a*t+(z+.21)*Z)
    for low, k in ((.12, "rib"), (crown-.32, "web")):
        parts.ringstrip(m, corners[::-1,:2], low, low+.23, .096, TRIM, strip(k), back=.04)
    m.poly(FLOOR, corners[::-1]*.58+(crown+.63)*Z, None, (.75, .90, 1.))
    _ramp(m, r, depth, width, R)
    return m


def hoist(r, y, stations):
    """Timber head beam crosses the mouth. Chain plumb lines meet the near rims."""
    m = Mesh()
    span = math.sqrt(r*r-y*y)+.29
    for dz, w, h in ((.61,.42,.34), (.84,.53,.18)):
        # A single dressed heart timber. Wrap the two bearing seats rather
        # than leaving the fork tips bearing directly on the grain.
        craft.member(m, (-span,y,dz), (span,y,dz), w, h, DARK,
                     "beam0" if dz<.7 else "beam1", arris=.032, col=1.36)
    for x in stations:
        centre = np.array([x+.37,y,0.])
        axis = np.array([0.,1.,0.])
        for dx in (-.52,.52,1.28):
            seat=centre+[dx,0.,.643]
            for sign in (-1,1):
                d=axis*sign
                edge=seat+.213*d
                craft.member(m,edge-.21*Z,edge+.12*Z,.141,.043,BRZ,"strap",up=d,arris=.008)
                for dz in (-.11,.055):
                    craft.turned(m,edge+dz*Z,d,[(0,.027),(.031,.032),(.053,.02)],FE,"bar",8)
            craft.member(m,seat-.21*Z-.232*axis,seat-.21*Z+.232*axis,.138,.041,
                         BRZ,"plate",arris=.008)
        for side in (-1,1):
            p = centre+side*.23*axis
            craft.member(m, p-.085*Z, p+.87*Z, .19, .083, BRZ, "plate", up=axis, arris=.013)
        craft.turned(m, centre-.15*axis, axis, [(0,.38), (.04,.42), (.09,.415), (.12,.35),
                     (.18,.35), (.21,.415), (.26,.42), (.30,.38)], made.STONE, "a", 18)
        craft.turned(m, centre-.32*axis, axis, [(0,.081), (.055,.12), (.09,.082), (.54,.082),
                     (.57,.12), (.64,.081)], BRZ, "plate", 10)
        craft.turned(m, (x,y,-.075), Z, [(0,.049),(.17,.043)], FE, "bar", 7)
    return m


def captive(drop, h, open_):
    m = made.cage(1.09, h, drop, True, forged=True)
    # The shared chain finishes above the ribs. Link its last eye through
    # the crown ferrule with a forged shackle.
    craft.turned(m, (0,0,-drop-.052), Z, [(0,.125),(.07,.118),(.12,.054),(.23,.036)], FE, "bar", 8)
    tube(m, METAL, [(.10*math.cos(a), 0., -drop+.092+.10*math.sin(a))
                    for a in np.linspace(0, math.tau, 13)], .022, 6)
    return m


def bearing():
    """Two cheek plates carry the stone sheave, with a peened central pin."""
    m=Mesh()
    axis=np.array([0.,1.,0.])
    for sign in (-1,1):
        d=axis*sign
        for r in (.13,.24,.34,.391):
            tube(m,METAL,[.159*d+r*np.array([math.cos(a),0.,math.sin(a)])
                          for a in np.linspace(0.,math.tau,41)],.021,6,(1.52,1.04,.63))
        for j in range(8):
            a=j*math.pi/4
            v=np.array([math.cos(a),0.,math.sin(a)])
            craft.turned(m,.149*d+.29*v,d,[(0,.032),(.024,.037),(.048,.02)],BRZ,"plate",7)
        for side in (-1,1):
            craft.member(m,.236*d+.15*Z,.236*d+[.52*side,0,.63],.068,.079,BRZ,"strap",arris=.009)
        for h in (.23,.42,.62,.79):
            craft.turned(m,.265*d+h*Z,d,[(0,.036),(.037,.047),(.058,.026)],FE,"bar",6)
    return m


def brackets(index):
    """Corbel pairs under the ramp with a projecting nosing and two hanging rings."""
    import vs_wall
    m=Mesh()
    for i in range(4):
        j=index*4+i
        c=ray(j)
        h=6.6*min(1.,(13.5-j)/13)
        if h<1.27 or j in (8,10):  # Clear the altar back and the first keeper’s urn.
            continue
        # One stone rising from the bracket to the underside of the
        # walk. Its head bears on the soffit, its tail inside the wall.
        craft.member(m,c*5.98+(h-.81)*Z,c*4.08+(h-.57)*Z,
                     .45,.27,made.STONE,"a",arris=.043,col=.86)
        craft.member(m,c*5.34+(h-1.)*Z,c*4.51+(h-.616)*Z,
                     .29,.187,made.STONE,"rib",arris=.034,col=.76)
        # Carry a pair of dark drip moulds round the bearing end.
        edge=np.cross(c,Z)
        for side in (-1,1):
            tip=c*4.23+(h-.64)*Z+edge*.195*side
            craft.member(m,tip,tip+c*.65-.09*Z,.091,.145,made.STONE,"rib",arris=.024)
            vs_wall._spalled(m,tip+.075*c-.11*Z,(.25,.61,.22),j*STEP,.01*side,.84,202+j+side)
            vs_wall._spalled(m,c*6.06+(h-1.32)*Z+side*.49*edge,
                             (.49,.44,.53),j*STEP,.09*side,.57,185+j*5+side)
        rng=np.random.default_rng(87+j*33)
        for k in range(4):
            extent=.94+.31*k+rng.uniform(-.17,.12)
            vs_wall._spalled(m,c*(5.74-.16*k)+(h-1.35+.195*k)*Z,
                             (.51+.082*k,extent,.265),j*STEP,rng.uniform(-.036,.02),
                             rng.uniform(.56,.83)+.081*k,88+j*7+k)
        # A curved drip mould turns down to a boss at the tail. The head
        # is set into the outermost chipped stone rather than cut flush.
        path=curve([c*4.18+(h-.68)*Z,c*4.43+(h-.907)*Z,c*4.83+(h-1.01)*Z,
                    c*5.07+(h-1.29)*Z,c*5.37+(h-1.42)*Z],4)
        for side in (-1,1):
            offset=side*edge*.175
            tube(m,FLOOR,path+offset,.093,8,.81)
            craft.turned(m,path[-1]+offset+.091*Z,-Z,[(0,.108),(.094,.129),
                         (.116,.101),(.161,.061),(.184,.024)],made.STONE,"rib",10)
        _ring(m,c*3.89+Z*(h-.31),-c,.157)
    return m


def well_lip(i):
    """The wet ledge under one keeper recess. Local -Y faces the pit."""
    import vs_wall
    m=Mesh()
    for j in range(3):
        vs_wall._spalled(m,((j-1)*.676,0,-.217),(.67,.54,.211),0.,0.,.94,77*i+j)
    for side in (-1,1):
        x=.62*side
        for j in range(3):
            vs_wall._spalled(m,(x,.087-.031*j,-.695+.157*j),
                             (.31+.061*j,.31+.076*j,.192),0.,0.,.84,8*i+j)
        _ring(m,np.array([x,-.152,-.454]),np.array([0.,-1.,0.]),.107)
    return m


def gossamer(corners,sag,seed):
    """A free web across the well mouth. Each cross thread lands on a radial."""
    # Thin dust caught on the upper part of the span. A fan of
    # trailing threads follows gravity to the far side of the well.
    rng=np.random.default_rng(seed)
    a,b,c,d=np.asarray(corners,float)
    m=Mesh()
    # A sheet of folded silk drawn tight at four points. The narrow
    # waist keeps the wheel clear, with open air between separate spans.
    u,v=np.meshgrid(np.linspace(0,1,37),np.linspace(0,1,21))
    x=u[...,None]
    y=v[...,None]
    left=a+y*(d-a)
    right=b+y*(c-b)
    mid=(a+b+c+d)*.25
    P=(1-x)*left+x*right
    arch=np.sin(math.pi*u)
    fold=np.sin(math.pi*v)
    P+=(mid-P)*(.49*(arch*(1-fold)+fold*(1-arch)))[...,None]
    pleat=np.sin(33*u+4*v+seed)+.43*np.sin(70*u-5*v)
    P-=Z*(sag*(.75*arch+.57*fold+.21*pleat*fold*arch))[...,None]
    uv=np.stack([u*.94+.1*seed+.04*np.sin(v*9)*arch,.476-v*.44],2)
    uv[...,0]+=u*.82
    m.grid(made.SILK,P,uv,.69+.17*pleat)
    t=np.linspace(0,1,21)[:,None]
    for rim in (P[0],P[-1],P[:,0],P[:,-1]):
        tube(m,made.ASH,rim,.005,4,(1.49,1.47,1.43))
        for corner in (0,-1):
            start=rim[corner]
            for strand in range(4):
                end=rim[rng.integers(3,len(rim)-3)]
                line=start+t*(end-start)-Z*np.sin(math.pi*t)*rng.uniform(.08,.51)
                tube(m,made.ASH,line,rng.uniform(.002,.005),3,(1.63,1.55,1.43))
    for j in rng.choice(np.arange(3,34),4,replace=False):
        tube(m,made.ASH,P[:,j],.003,3,(1.51,1.47,1.38))
    return m


def tread(section):
    """Worn trapezoidal stones seated in the sloping bed, split across its width."""
    m=Mesh()
    rng=np.random.default_rng(520+section)
    steps=np.linspace(-.5,13.5,57)
    for j in range(14*section,14*(section+1)):
        a,b=steps[j:j+2]
        level=6.6*np.minimum(1.,(13.5-steps[j:j+2])/13)
        split=rng.uniform(4.87,5.46)
        for r0,r1 in ((4.234,split),(split,6.16)):
            loop=[]
            for i,r in ((0,r0),(0,r1),(1,r1),(1,r0)):
                v=(a,b)[i]
                loop.append(r*ray(v)+Z*level[i])
            outline=np.array(loop)
            centre=outline.mean(0)
            # A separate chip on each shoulder, with a continuous grout bed.
            edge=[]
            for i in range(4):
                prev,cur,nxt=outline[i-1],outline[i],outline[(i+1)%4]
                edge.extend([cur+unit(neighbour-cur)*rng.uniform(.012,.062)
                             for neighbour in (prev,nxt)])
            edge=np.array(edge)
            rim=edge+.023*(centre-edge)
            top=edge+.078*(centre-edge)+Z*rng.uniform(.009,.021,(8,1))
            tiers=np.stack([rim-.026*Z,rim+.005*Z,top])[:,np.r_[0:8,0]]
            col=rng.uniform(.68,1.03)
            m.grid(FLOOR,tiers,tiers[...,:2]/2.8,col*.67,False)
            m.poly(FLOOR,top,top[:,:2]/2.8,col)
    return m


def collars(drop,h,opened):
    """Forge separate collars on each bar where it joins the shoulder and floor."""
    m=Mesh()
    for i in range(10):
        if i<2:
            continue
        a=i*math.tau/10
        d=np.array([math.cos(a),math.sin(a),0.])
        for dz in (.46,h-.03):
            p=.545*d-(drop+dz)*Z
            craft.turned(m,p-.088*Z,Z,[(0,.041),(.024,.05),(.036,.041),
                         (.14,.041),(.152,.05),(.176,.041)],BRZ,"plate",7)
            craft.turned(m,p+.034*d,d,[(0,.025),(.031,.029),(.044,.016)],BRZ,"plate",7)
        t=np.linspace(0,math.pi/2,17)[:,None]
        bend=.545*np.sin(t)*d-(drop+.45*(1-np.cos(t)))*Z
        tube(m,METAL,bend,.03,7)
        k=8
        f=unit(bend[k+1]-bend[k-1])
        craft.turned(m,bend[k]-.044*f,f,[(0,.038),(.012,.048),(.025,.039),
                     (.059,.039),(.073,.048),(.088,.035)],BRZ,"plate",9)
    # A continuous hoop locks the ten swaged ribs under their collars.
    for dz,r in ((.14,.397),(.39,.54),(.41,.54),(.494,.548),(.513,.547)):
        tube(m,METAL,[r*ray(i)-(drop+dz)*Z for i in np.linspace(0,16,49)],.017,6)
    for dz in (h-.121,h-.015,h+.018):
        tube(m,METAL,[.548*ray(i)-(drop+dz)*Z for i in np.linspace(0,16,41)],.028,6)
    for i in range(20):
        d=ray(i*.8)
        for dz in (.425,.475,h-.093):
            craft.turned(m,.52*d-(drop+dz)*Z,d,[(0,.02),(.044,.029),(.067,.018)],BRZ,"plate",8,col=1.63)
        craft.turned(m,.522*d-(drop+h-.06)*Z,d,[(0,.023),(.043,.031),(.065,.014)],BRZ,"plate",7)
    return m


def windlass():
    """Return from the high wheel to a ratcheted drum at the end of its beam."""
    m=Mesh()
    x=np.array([1.,0.,0.])
    y=np.array([0.,1.,0.])
    t=np.linspace(math.pi,0.,12)
    path=[.37*(math.cos(a)*x+math.sin(a)*Z) for a in t]
    # Pay the chain around the barrel to a steel dog on the far cheek.
    centre=.609*x-.84*Z
    path.append(.37*x-.38*Z)
    for a in np.linspace(0,math.tau*1.25,36):
        path.append(centre-.239*(math.cos(a)*x+math.sin(a)*Z)+.02*a*y)
    # Short links wrap the wheel in two alternating planes. Sample
    # by arc length so the pitch stays fixed across the turn.
    P=np.array(path)
    S=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    n=round(S[-1]/.139)
    at=lambda d:np.array([np.interp(d,S,v) for v in P.T])
    a=np.linspace(0.,math.tau,21)[:,None]
    for j in range(n):
        d=(j+.5)*S[-1]/n
        f=unit(at(d+.035)-at(d-.035))
        e=unit(np.cross(f,y))
        if j%2:
            e=np.cross(f,e)
        tube(m,METAL,at(d)+.097*np.cos(a)*f+.052*np.sin(a)*e,.021,6,(1.09,.86,.72))
    craft.turned(m,path[-1]-.057*y,y,[(0,.042),(.027,.055),(.114,.043)],FE,"bar",9)
    for side in (-1,1):
        p=centre+side*.27*y
        craft.member(m,p-.09*Z,p+1.65*Z-side*.083*y,.09,.099,BRZ,"strap",arris=.008)
        craft.member(m,p+.31*Z,p+1.48*Z+.68*x-side*.12*y,.08,.09,BRZ,"strap",arris=.008)
    craft.turned(m,centre-.24*y,y,[(0,.236),(.043,.243),(.071,.185),(.401,.185),
                 (.443,.243),(.48,.236)],BRZ,"plate",16)
    craft.turned(m,centre-.43*y,y,[(0,.061),(.083,.069),(.77,.069),(.82,.096)],FE,"bar",10)
    for side in (-1,1):
        axis=side*y
        drum=centre+.236*axis
        for r in (.104,.219,.246):
            tube(m,METAL,[drum+r*(math.cos(a)*x+math.sin(a)*Z)
                          for a in np.linspace(0,math.tau,29)],.013,6,(1.63,1.33,.81))
        craft.turned(m,drum-.013*axis,axis,[(0,.13),(.022,.123),(.029,.108),
                     (.036,.094),(.044,.097),(.066,.079)],BRZ,"plate",16)
        for a in np.arange(10)*math.tau/10:
            spoke=math.cos(a)*x+math.sin(a)*Z
            craft.turned(m,drum+.172*spoke,axis,[(0,.02),(.023,.026),(.037,.014)],
                         BRZ,"plate",7,col=1.55)
    crank=centre-.385*y
    craft.member(m,crank,crank+.37*x-.12*Z,.078,.064,BRZ,"strap",arris=.008)
    craft.turned(m,crank+.37*x-.12*Z,-y,[(0,.041),(.06,.051),(.211,.053),(.23,.068)],WOOD,"beam1",9)
    for j in range(14):
        a=j*math.tau/14
        d=x*math.cos(a)+Z*math.sin(a)
        craft.member(m,centre+.189*y+.222*d,centre+.189*y+.277*d,.065,.072,FE,"bar",arris=.006)
    return m


def wicket(drop,h,opened):
    """Two bay-wide door stiles on pin hinges, with a captive sliding bolt."""
    m=Mesh()
    point=lambda i:.556*ray(4+1.6*i)
    hinge=point(-1)
    reach=point(2)-hinge
    span=np.linalg.norm(reach)
    across=unit(reach)
    if opened:
        across=across*.61+np.cross(across,Z)*.793
    end=hinge+span*across
    normal=np.cross(across,Z)
    floor=-drop-h+.095
    top=-drop-.528
    for i in range(5):
        p=hinge+across*span*i/4
        craft.member(m,p+floor*Z,p+top*Z,.054,.057,BRZ,"bar",arris=.007)
    for z in (floor,top,(top+floor)/2):
        craft.member(m,hinge+z*Z,end+z*Z,.057,.085,BRZ,"strap",arris=.01)
        craft.turned(m,hinge+(z-.068)*Z,Z,[(0,.055),(.03,.072),(.116,.068),(.136,.051)],FE,"plate",10)
        for t in (.24,.51,.76):
            p=hinge+across*span*t+z*Z
            craft.turned(m,p+.025*normal,normal,[(0,.023),(.03,.029),(.045,.017)],FE,"plate",7)
    centre=end+Z*(top+floor)/2+normal*.065
    craft.member(m,centre-.267*across,centre+.115*across,.066,.061,FE,"bar",arris=.009)
    craft.turned(m,centre-.12*across,normal,[(0,.034),(.074,.038),(.1,.055)],BRZ,"plate",9)
    _ring(m,centre-.13*across-.108*Z,normal,.092)
    return m

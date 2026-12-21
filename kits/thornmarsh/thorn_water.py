"""Thornmarsh sea and field stock. All dimensions in metres.

Dry quay x<0, z=0, open water x>0, z=-1.5. Keep a dredged channel to
the east. Mooring coordinates are local, transformed by the site once.
Ships and their doors stay separate to preserve the existing pairing code.
"""
from functools import partial
import hashlib
from math import cos, sin, pi, tau
from pathlib import Path
from random import Random

import numpy as np

WATER = -1.5
# name, rig, boarding line north, distance between inner deck & hull axis
BERTHS = (('Saltrice Queen', 'coaster', 12., 6.002),
          ('Thorn packet', 'lighter', -12., 3.943))
# Local scene marks for the quest designer. Only the physical supports and
# fittings are built here. AI, package and quest references belong to the game.
QUAY_MARKS = {
    'Ervyn Cardruhn': (-2.5, 14.3), 'guard_a': (-1., 15.3),
    'guard_b': (-1., 10.2), 'Neeja': (-2.5, 9.3),
    'boatman': (-2.5, -9.6), 'fence': (-1.4, -25.6),
    'tanning_rack': (-1.1, -20.4),
}


def _quay(f):
    from tidal import tide, riser
    from footway import flag
    r = Random(f.key)
    # 4.8 m pitch. The wet arris, inland exit and both gang approaches
    # have no raised curb. A dark bed shows between individual flags.
    f.box('splash', 0, 0, -2.25, 4.8, 4.8, 4.35)
    # A lapped mortar bed bridges the shutter joint. At both boarding
    # axes the route runs exactly along that joint for the whole width.
    # The tongue bears 35 mm past the right face, 25 mm below the flags.
    f.box('basalt', .05, 0, -.070, 4.77, 4.798, .090)
    f.box('wet', -.045, 0, -.122, 4.802, 4.798, .082)
    f.hit(0, 0, -2.2, 4.8, 4.8, 4.4)
    for i in range(6):
        riser(f, 'wet', (i - 2.5)*.8, -2.18, .016, .794, .44, .32, r, field=True)
    for j, n in enumerate((5, 6, 5, 5, 6, 5)):
        stops = [-2.4] + [i*4.8/n-2.4+r.uniform(-.093,.093) for i in range(1,n)] + [2.4]
        for lo, hi in zip(stops, stops[1:]):
            with f.at((lo+hi)/2, -1.96+(j+.5)*4.36/6, r.uniform(.008, .018)):
                flag(f, 'worn' if j > 1 else 'wet', hi-lo-.006, 4.36/6-.006,
                     track=.7 if j in (2,4) else .3, depth=.102, field=True)
    tide(f, 0, -2.4, WATER, 4.8, r)


def _shoreway(f):
    """Three 160 mm drops then the long loading apron at vessel freeboard."""
    from estuary import plank, binding
    # Tongue under the nosing seats against the wall face.
    f.box('oak',0,.006,-.239,3.08,.105,.055)
    for i in range(3):
        level = -.16*(i+1)
        plank(f, .18+i*.36, 3.12, .36, level, lap=i<2)
        f.hit(0, .18+i*.36, level-.065, 3.12, .36, .13)
    for i in range(11):
        y = 1.08 + (i+.5)*2.92/11
        plank(f, y, 3.12, 2.92/11, -.48, lap=i<10)
    f.hit(0, 2.54, -.551, 3.12, 2.92, .142)
    for sign in (-1, 1):
        x = sign*1.27
        f.beam('drift', (x, 0, -.34), (x, 1.08, -.726), .22, .24, .013)
        f.box('drift', x, 2.54, -.726, .22, 2.92, .24, .012)
        for y in (1.24, 3.64):
            f.turn('drift', x, y, [(-8,.166),(-.85,.15),(-.70,.14)], 10)
            binding(f,x,y,-.98,.156)


def _resized(f, source, scale):
    """Bake a measured span into stock, keeping box axes orthonormal."""
    with f.at(axes=np.diag(scale)):
        source(f)
    for box in f.hulls:
        axes = np.reshape(box[6:], (3,3))
        lengths = np.linalg.norm(axes,axis=0)
        matrix = axes/lengths
        if not np.allclose(matrix.T @ matrix, np.eye(3), atol=1.e-7):
            raise ValueError('Rescaling would shear the collision hull')
        box[3:6] = (np.asarray(box[3:6])*lengths).tolist()
        box[6:] = matrix.ravel().tolist()


class _TurnBudget:
    """Give the existing windlass a finer distant radial envelope.

    Fabric halves the requested turn count in its distant cut. Spend 24
    sides on the stone foot and 18 on the narrower shaft and straps. This
    leaves all sockets, hulls, profile stations and handspikes unchanged.
    """
    def __init__(self, fabric):
        self.stock = fabric

    def __getattr__(self, key):
        return getattr(self.stock, key)

    def turn(self, m, x, y, profile, n=12, a=0, **kw):
        return self.stock.turn(m, x, y, profile,
                               max(n, 48 if m == 'patina' else 36), a, **kw)


def _capstan(f):
    from fittings import windlass
    windlass(_TurnBudget(f) if f.lod else f)
    # Rope takes up the taper before the six outer turns. Give the
    # distant winding a beaded profile even after individual bindings go.
    rings = [(.449,.339)]
    if f.lod:
        for i in range(6):
            z = .451 + .043*i
            rings.extend([(z,.354),(z+.022,.366)])
    rings.extend([(.711,.353),(.712,.317)])
    f.turn('cord',0,0,rings,32)


def harbour(lib, put):
    """Two independent loading piers. +Y in each boat frame points inland."""
    import boats, streets, tidal, waterside
    # Turn the handles clear of the quay path and the packet approach.
    lib['ThornCapstan'] = _capstan
    put('ThornCapstan',-1.04,-15.76,0,pi/4)
    stock = {'Leaf': partial(streets.leaf,detailed=True), 'Walk': tidal.walk}
    boats.register_parts(stock)
    lib.update(ThornQuay=_quay, ThornShoreway=_shoreway, Walk=tidal.walk)
    for i in range(-6, 7):
        put('ThornQuay', -2.4, 4.8*i, 0, pi/2)
    # The last 4 m beam ends at the west edge of the longitudinal walk.
    for name, rig, y, spacing in BERTHS:
        put('ThornShoreway',0,y,0,-pi/2)
        for i in range(3):
            put('Walk',6.+4*i,y,WATER+1.02,-pi/2)

        def emit(key, u=0., v=0., h=0., a=0., sx=1., sy=1., sz=1.):
            if key.startswith('Painter_'):
                lib[key] = waterside.fitted(key)
            elif (sx,sy,sz) == (1.,1.,1.):
                lib[key] = stock[key]
            else:
                source = stock[key]
                key = 'Thorn' + key
                lib[key] = partial(_resized, source=source, scale=(sx,sy,sz))
            # Piles and rope leads stay on the pier. Giving them the
            # vessel's identity would expand the hull's tested bounds.
            host = 'Thorn wharf' if key == 'Walk' or key.startswith('Painter_') else name
            put(key, 17.6+spacing-v, y+u, WATER+h, pi/2+a, section=host)

        waterside.moor(emit, rig)


def ship_rooms(root, output=None):
    """Bake the two holds and chartroom with their matching door ordinals."""
    from boats import hatch
    from streets import leaf
    import hold
    import roomkit as rk
    root = Path(root)
    plans = rk.read(root/'plans/holds.json')
    source = rk.read(root/'atlas/city.json')
    meta = rk.read(root/'materials/index.json')
    lib = dict(Hatch=hatch, Leaf=partial(leaf,detailed=True))
    hold.register(lib,plans)
    jobs = {}
    for name, spec in plans.items():
        key = rk.valid(spec['shell'])
        directory = (Path(output) if output is not None else root/'atlas/rooms')/key
        record = dict(spec, name=name, operator='hold', **rk.exterior(source,spec))
        layout = [[key,0,0,0,0,name,1,1,1],
                  [spec['door'],*spec['transform'],name,1,1,1]]
        city, counts = rk.bake(directory,lib,layout,meta)
        rk.seat(directory,city,record)
        sockets = city['pieces'][key]['sockets']
        for role, coord in [('arrival','arrival'), ('exit' if spec['door']=='Hatch' else 'entry','transform')]:
            rk.check(any(tag == role and np.allclose(value,record[coord],rtol=0,atol=.0001)
                         for tag,*value in sockets), key, role, 'socket mismatch')
        record.update(triangles=counts, lights=rk.lights('hold',city),
                      boxes=sum(len(city['pieces'][row[0]]['hulls']) for row in layout),
                      enclosure=rk.enclosure(directory,record,city))
        digest = hashlib.sha256()
        for file in ('city.json','city0.bin','city1.bin'):
            digest.update((directory/'atlas'/file).read_bytes())
        record['revision'] = digest.hexdigest()
        rk.write(directory/'room.json',record)
        rk.write(directory/'atlas/views.json',record['views'])
        jobs[name] = record
    return jobs


def _bank(f, length):
    """Raised rice bund with a narrow crest above the drain. Beam axis X."""
    r = Random(f.key)
    # A shallow step onto the crest, seated in the existing grade.
    sections = []
    n = round(length / (2 if f.lod else .5))
    for i in range(n+1):
        x = length * (i/n - .5)
        off = .038*sin(.98*x) if 0<i<n else 0.
        high = .224 + r.uniform(-.011,.011)
        sections.append([(x,u+off,z) for u,z in
                         ((-.55,-.067),(.55,-.067),(.411,.128),(.33,high),(-.313,high),(-.423,.14))])
    f.loft('earth',sections)
    f.hit(0,0,.083,length,.836,.258)


def _penstock(f):
    """Split sluice boards slide between two pegged cheeks across the wet cut."""
    from estuary import binding
    for s in (-1,1):
        u = s*.49
        f.box('drift', u, 0, .38, .136,.202,1.04,.015,True)
        f.box('oak',u,-.14,.32,.168,.061,.824,.009)
        binding(f,u,0,.59,.119,3)
        f.beam('iron',(u,-.2,.82),(u,.14,.82),.038,rounds=7)
    f.box('oak',0,0,.838,1.28,.16,.145,.016)
    for i in range(3):
        f.box('drift',0,-.129,.166+.139*i,.895,.057,.134,.006,True)
    f.box('cedar',0,-.16,.626,.083,.052,.64,.005)
    f.box('oak',0,-.158,.954,.334,.099,.072,.006)
    f.socket('sluice',0,-.129,.17)


def _rice(f):
    """One field cut of planted saltrice. Harvestable records replace six reserved clumps."""
    import leafcards
    cards = leafcards.selected(f)
    r = Random(f.key)
    for i in range(9):
        for j in range(7):
            x = (i-4)*.55 + r.uniform(-.084,.084)
            y = (j-3)*.55 + r.uniform(-.079,.079)
            h = r.uniform(.59,.96)
            alpha = r.uniform(0,tau)
            # Thin alternating leaves at distance, keeping every stool rooted.
            for k in range(0,6,3 if f.lod else 1):
                a = alpha + k*2.4
                with f.at(x,y,0,a):
                    top = h*(.78+.11*sin(k))
                    reach = .19+.074*cos(k)
                    if cards:
                        leafcards.lance(f,top,reach,.055,.041,.17,weathered=k==2)
                    else:
                        # Both sides remain visible in the ordinary opaque material set.
                        tip = (reach,.032,top*.81)
                        left,right = (.07,-.046,.54*top),(.07,.046,.54*top)
                        f.sheet('moss' if k==2 else 'leaf', [(0,0,0),left,tip,right])
            if not f.lod and (i+j)%2:
                # A bowed straw-coloured seed panicle and the culm that supports it.
                with f.at(x,y,0,alpha):
                    f.sheet('rush', [(-.011,0,0),(.011,0,0),(.084,0,h),(.062,0,h)])
                    f.sheet('straw', [(.064,0,h),(.16,0,h+.023),(.265,0,h-.118),(.143,0,h-.036)])


def paddy(lib, put):
    """24 × 16 m field. Shallow water datum +55 mm, 0.9 m western feeder."""
    lib.update(ThornBund=partial(_bank,length=22.8), ThornCrossBank=partial(_bank,length=13.8),
               ThornSluice=_penstock, ThornSaltrice=_rice, ThornDitch=_ditch)
    put('ThornDitch',0,0)
    for s in (-1,1):
        put('ThornBund',0,7.44*s)
        put('ThornCrossBank',s*11.41,0,0,pi/2)
    put('ThornCrossBank',-9.43,0,0,pi/2)
    put('ThornSluice',-10.42,-5.03)
    for i in range(4):
        for j in range(3):
            put('ThornSaltrice',1.02+(i-1.5)*4.93,(j-1)*4.14,.031,pi*((i+j)%2))


def _ditch(f):
    # Flat catchment on an existing ground plane. Keep the culm bases submerged.
    f.box('wet',0,0,-.018,22.34,14.37,.145)
    f.hit(0,0,.008,22.34,14.37,.091)
    f.socket('harvest',1.02,-6.38,.055)
    f.socket('feeder',-10.42,0,.055)
    for s in (-1,1):
        f.box('splash',-10.42+s*.456,0,-.002,.098,14.02,.206,.014)


def _branch(f, centres, radii, seed, bulk=False):
    """Run tapered fluted living wood through a list of local centres."""
    n = (12 if f.lod else 24) if bulk else (5 if f.lod else 9)
    rings = []
    points = np.array(centres)
    # Transport the section around bends without swapping frame axes.
    axis = np.array([1.,0.,0.])
    for i,(p,r) in enumerate(zip(points,radii)):
        tangent = points[min(len(points)-1,i+1)] - points[max(0,i-1)]
        tangent /= np.linalg.norm(tangent)
        lateral = np.cross(tangent,axis)
        if np.linalg.norm(lateral) < .05:
            lateral = np.cross(tangent,[0.,1.,0.])
        lateral /= np.linalg.norm(lateral)
        axis = np.cross(lateral,tangent)
        ring = []
        for j in range(n):
            a = tau*j/n
            scale = r*(1+.12*cos(5*a+.27*i+seed)+.045*sin(9*a+seed))
            ring.append(p + scale*(cos(a)*axis+sin(a)*lateral))
        rings.append(ring)
    f.loft('drift',rings)


def _hist(f):
    """Standing proxy for the held KotM Hist, independent of the worship approach."""
    import leafcards
    r = Random(f.key)
    _branch(f, [(0,0,-.37),(.12,0,.6),(.33,.03,2.7),(.04,.18,4.51),
                (-.46,0,5.7),(-.72,.04,7.3),(-.9,0,9.3)],
            [2.7,2.14,1.36,1.27,1.34,.92,.34],1.,True)
    f.hit(0,0,3.32,2.36,2.49,6.98)
    f.socket('hist',0,0,0)
    f.socket('worship',0,-4.37,0)
    # Keep the southern worship approach free of projecting buttress roots.
    for i in range(10):
        a = -1.01+i*.57
        reach = r.uniform(3.78,5.49)
        with f.at(a=a):
            _branch(f,[(.74,0,3.04),(1.38,0,1.28),(2.42,.15,.6),
                       (.75*reach,.27,.38),(reach,-.053,-.17)],
                    [.546,.78,.47,.305,.14],a)
            f.hit_beam((1.,0,1.53),(2.38,.154,.38),.93)
            f.hit_beam((2.38,.154,.38),(reach,-.053,-.13),.49)
    # Crown tapers in towards the top. Each branch and drooping shoot shares
    # real points. Optional masked leaves use the same supports as solid blades.
    cards = leafcards.selected(f)
    for i in range(16):
        h = 5.14 + .247*i
        reach = (5.96-i*.197)*r.uniform(.88,1.07)
        with f.at(a=i*2.4):
            end = np.array([reach,.1,h+2.55])
            root = np.array([0.,0.,h])
            # Attach to the bending trunk centreline in this rotating frame.
            root[0] = -.118*(h-2.12)*cos(i*2.4)
            root[1] = .118*(h-2.12)*sin(i*2.4)
            _branch(f,[root,(reach*.35,-.22,h+1.51),(reach*.69,.22,h+1.47),end],
                    [.467,.327,.187,.086],i)
            for j in range(7):
                angle = j*2.38+i
                delta = np.array([cos(angle),sin(angle),r.uniform(-.51,.74)])
                tip = end + delta*r.uniform(1.17,1.84)
                _branch(f,[end,end+.49*delta+[0,0,.25],tip],[.091,.065,.018],j)
                for k in range(0,9,2 if f.lod else 1):
                    a = k*2.4 + j
                    blade = tip + [cos(a),sin(a),.68*sin(k*1.2)-.25]
                    if cards:
                        leafcards.sprig(f,tip,blade,1.14,(0,-1,.48),tile=1,trim=True)
                    else:
                        centre = .5*(tip+blade)+[0,0,.187]
                        offset = np.array([-.38*sin(a),.38*cos(a),.11])
                        f.sheet('leaf' if (i+k)%3 else 'moss',
                                [tip,centre+offset,blade,centre-offset])
                if j==2:
                    stop = tip-[.17,.08,3.36]
                    _branch(f,[tip,tip+[.165,0,-1.68],stop],[.062,.05,.026],i)


def hist(lib, put):
    lib['ThornHist'] = _hist
    put('ThornHist',0,0)

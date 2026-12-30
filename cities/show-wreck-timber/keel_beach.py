"""Scene 1, the keel beach: a boat family's house under a turned lugger, a cask that is a shop, an open boat shed, and nets slung over it all from the masts of wrecks."""
from place import *
from wt_fit import *
import wt_fit as W

K = KIN; KD = of(KIN, glass=GD)          # KD: the same people, the day behind their panes
RAIL = .55; DX = 2.4          # how high the turned rail stands over the sand, and where the door is


def house_hull():
    L = LUGGER(); t = float(L.top(0))+RAIL; lights = [skylight(L, K, x, q, s, w, h) for x, q, s, w, h in ((-3.4, .62, -1, .9, .55), (5.4, .64, 1, .8, .5), (-1., .66, 1, .8, .5), (5.2, .64, -1, .8, .5))]; return L, t, lights


def house():
    """The outside, standing on the sand at z = 0, her bow to +x, the door in the side that looks to -y."""
    L, t, lights = house_hull(); H = [porch_hole(L, DX, RAIL), *(q[1] for q in lights)]; m = shell(L, K, H, rudder=False, seed=2, patches=10); [m.add(q[0]) for q in lights]; s, _, rows = stern(L, K, lights=range(3), rows=((.30, .55), (.80, .68)), lamp=0, name=None, crown=False); m.add(s)
    def low(g): x, q_, s_ = g.uniform(-7.5, 7.), g.uniform(.03, .34)*g.random()**.5, g.choice((-1, 1)); z_ = float(L.z(x, q_)); return L.skin(x, z_, s_, .012), L.normal(x, z_, s_)
    barnacles(m, low, 4, 900, (.010, .028), .09)          # what was under water is over the family's heads now
    pose(m, math.pi, at=(0, 0, t)); hull.solids(q := Mesh(), L, whole=True, rail=False); pose(q, math.pi, at=(0, 0, t)); m.hulls += q.hulls
    x = float(L.rake(-L.H, t-3.1)); nameboard(m, 5, (x-.12, 1.28, 3.02), (0, -1, 0), Z, (-1, 0, 0), 1.75); m.add(plinth(L, K, RAIL, gaps=((-1, DX-.72, DX+.72),))); p, at = porch(L, K, DX, RAIL, hood=1.0); m.add(p); m.add(flue(K, 1.0), (-.6, 1.3, t-.45)); return m, at, t


def house_inside():
    """The room, in the same metres as the outside: floor at .12, the loft slung at 2.62 from the bow to amidships."""
    L, t, lights = house_hull(); m = Mesh(); H = [Hole(1, DX-.62, DX+.62, t-2.32, t+9), *(q[1] for q in lights)]; m.add(inside(L, K, -L.H+.05, 7.9, 0, float(L.top(0))+.02, H, st=O, seed=3, solid=False)); [m.add(pane(p := Mesh(), KD, q[2]-L.normal(*xz, s)*.14, (1, 0, 0), v_of(L, *xz, s), -L.normal(*xz, s), w, h) or p) for q, xz, s, w, h in ((lights[0], (-3.4, float(L.z(-3.4, .62))), -1, .9, .55), (lights[1], (5.4, float(L.z(5.4, .64))), 1, .8, .5), (lights[2], (-1., float(L.z(-1., .66))), 1, .8, .5), (lights[3], (5.2, float(L.z(5.2, .64))), -1, .8, .5))]
    hull.solids(m, L, -L.H, 7.9, whole=False, holes=H[:1], rail=False, inn=.26, upto=float(L.top(0))); w0, h0 = [], []
    _, _, rows = stern(L, K, lights=range(3), rows=((.30, .55), (.80, .68)), lamp=0, name=None, crown=False); hull.face(m, L, O, -L.H+.12, .1, float(L.top(0)), 1, [(y-w/2, y+w/2, z-h/2, z+h/2) for y, z, w, h in rows], both=False, upright=False, rim=.18, col=.68)
    for y, z, w, h in rows: pane(m, KD, (float(L.rake(-L.H, z))+.10, y, z), (0, 1, 0), Z, (1, 0, 0), w, h)
    hull.face(m, L, O, 7.8, .1, float(L.top(0)), -1, both=False, rim=.16, col=.68); hull.beams(m, L, K.trim, .32, np.arange(-6, 8, 2.4), .18, .22, knees=False) if 0 else None; timber(m, (-8.2, 0, .12), (7.7, 0, .12), .34, .30, K.trim, seed=3); craft.member(m, (-8.2, 0, .30), (7.7, 0, .30), .20, .12, K.trim, 'beam1', arris=.012); pose(m, math.pi, at=(0, 0, t))
    A = hull.outline(L, -L.H+.1, 7.8, float(L.top(0))-.1, .10); cover.boards_over(m, A, (1, 0), .12, O, .27, .05, .95, (0, .004), seed=5, under=False); hull.dark(m, O, A, .12); hull.slab(m, A, .12)
    door = box(DX-.62, -9, DX+.62, -1.5); E = hull.outline(L, -L.H+.1, 7.8, float(L.top(0))-.1, .13); m.add(curb(K, E, .10, RAIL+.10)) if 0 else m.add(gapped(K, E, door))
    y = max(abs(float(L.half(DX, t-z)))for z in (.2, 1, 2.05))+.30          # the doorway's own depth
    for e in (-1, 1): x = DX+e*.64; [plank(m, (x, -y, z), (x, -2.75, z), .05, .29, O, seed=int(z*9)) for z in np.arange(.27, 2.3, .295)]; m.solid((x, -(y+2.8)/2, 1.1), (.08, y-2.7, 2.2))
    plank(m, (DX-.66, -(y+2.75)/2, 2.24), (DX+.66, -(y+2.75)/2, 2.24), y-2.6, .05, O, seed=2); plank(m, (DX-.62, -(y+3.0)/2, .10), (DX+.62, -(y+3.0)/2, .10), y-2.9, .06, O, seed=3); m.solid((DX, -(y+2.6)/2, .05), (1.3, y-2.5, .14)); m.solid((DX, -(y+2.8)/2, 2.32), (1.4, y-2.7, .12)); f = Mesh(); frame(m, K, (DX, -y, .12), 0., h=2.0)
    LZ = 2.62; B = hull.outline(L, 3.2, 7.7, t-LZ, .16); C = B; cover.boards_over(m, C, (0, 1), LZ, O, .26, .05, .95, (0, .004), seed=8); hull.dark(m, O, C, LZ); hull.slab(m, C, LZ)
    for x in (3.24, 5.4, 7.5): w = float(L.half(x, t-LZ))-.1; timber(m, (x, -w, LZ-.15), (x, w, LZ-.15), .17, .20, K.trim, seed=2)
    for s in (-1, 1): m.add(post(K, LZ-.24+.0, .19), (3.24, s*1.75, .12-.12+.0)); craft.rope(m, craft.sag((3.24, s*2.9, LZ+.85), (3.24, s*.72, LZ+.85), .10, 6), .02, K.fibre, sides=5); works.pole(m, (3.24, s*.72, LZ-.1), (3.24, s*.72, LZ+.98), .05, K.trim)
    return m, L, t, y


def gapped(P, E, door):
    """The curb, open where the door comes in."""
    m = Mesh(); C = np.array(E.simplify(.02).exterior.coords)
    for a, b in zip(C, C[1:]):
        from shapely.geometry import LineString
        for q in getattr(LineString([a, b]).difference(door), 'geoms', [LineString([a, b]).difference(door)]):
            if q.is_empty or q.length < .06: continue
            u, v = np.array(q.coords)[[0, -1]]
            for k in range(2): plank(m, (*u, .22+k*.24), (*v, .22+k*.24), .05, .25, O, seed=k+int(abs(u[0])*3), col=.8)
            c = (u+v)/2; m.solid((*c, .35), (q.length, .10, .5), math.atan2(*(v-u)[::-1]))
    return m


def v_of(L, x, z, s): n = L.normal(x, z, s); v = craft.unit(np.cross(n, (1, 0, 0))); return v if v[2] > 0 else -v


def scene():
    S = Scene(0, 'keel-beach'); S.pads += [(0, 9, 10, 1.05, 6), (17.5, 9.5, 5, 1.15, 5), (-20, 8, 7, .95, 6)]
    m, at, t = house(); HX, HY, HZ = 0., 9., S.z(0, 9)-.02; S.put('KeelHouse', m, (HX, HY, HZ), what="the largest hull, keel up: a boat family's house", big=True); S.put('Leaf', leaf(K), (HX+DX-.55+99, 0, 0), sig='DOOR'); S.rows.pop(); S.door('keel-beach/house', 'Leaf', (HX+at[0]-.55, HY+at[1], HZ+.02), 0., 'KeelHouse', "the house's door, cut in her side"); S.fire('house-flue', 'smoke', (HX-.6, HY+1.3, HZ+t+.75), fixture=PRE+'KeelHouse')
    CX, CY, CY_ = 17.5, 9.5, -2.0; cz = S.z(CX, CY)-.05; m = cask(K, 6.6, 2.35, 36); nameboard(m, 3, (3.36, 0, 3.62), (0, 1, 0), Z, (1, 0, 0), 1.7); bung(m, (-3.10, -.55, 1.67), (-1, 0, 0), G); [m.hull([(x+a, s_*(1.15+b), z_) for a in (-.2, .2) for b, z_ in ((0, -.2), (.75, -.2), (.75, .1), (.45, .42))]) or [cut_board(m, K.trim, [(x+e, s_*1.05, -.15), (x+e, s_*1.95, -.15), (x+e, s_*1.95, .10), (x+e, s_*1.50, .52), (x+e, s_*1.25, .30)], (1, 0, 0), .16, 'beam0', .8) for e in (0,)] for x in (-1.9, 1.9) for s_ in (-1, 1)]; S.put('CaskShop', m, (CX, CY, cz), CY_, 'a cask as large as a house, a shop in it'); f = np.array([math.cos(CY_), math.sin(CY_)]); q = np.array([-f[1], f[0]]); d = np.array([CX, CY])+f*3.2-q*.55; S.door('keel-beach/cask', 'Leaf', (*d, cz+.31), CY_+math.pi/2, 'CaskShop', "the shop's door in the head of the cask"); st = steps(K, .30, 1.3); S.put('CaskStep', st, (*(np.array([CX, CY])+f*4.0), cz), CY_+math.pi, 'a step up to the shop')
    l, fr = wares.lantern('cage', 'bracket', FE, GL, F); S.put('BracketLamp', l, (*(np.array([CX, CY])+f*3.3+q*1.05), cz+2.35), CY_+math.pi/2); S.lit(fr, S.rows[-1]['at'], S.rows[-1]['yaw'], 'cask-lamp'); py = HY+at[1]; S.put('BracketLamp', None, (HX+DX-.93, py+.02, HZ+2.0)); S.lit(fr, S.rows[-1]['at'], 0., 'house-lamp')
    m = hung(K, SMACK(), 2.15, wide=3.0, seed=4, high=.5); S.put('BoatShed', m, (-20, 8, S.z(-20, 8)), .12, 'a worn-out smack slung keel up for a boat shed', big=True); b = works.boat(4.6, 1.35, .52, S_salt(), 'lapped', F, oars=False); S.put('BoatOnStocks', b, (-20, 8, S.z(-20, 8)+.62), .12, 'a boat being mended'); S.put('Stocks', stocks(), (-20, 8, S.z(-20, 8)), .12, 'the stocks under it')
    M = [(-10., 1.2, 8.2, (.10, -.06)), (5.6, .3, 9.4, (-.05, -.10)), (12.4, 3.6, 7.4, (.05, .05)), (-11.5, 16.5, 9.6, (.06, .08)), (9.5, 18.5, 8.8, (-.08, .05))]; heads = []
    for i, (x, y, h, ln) in enumerate(M): m = pose(mast(K, h, .20, -1.4, seed=i), ln[1]*-1, 0, 0); m = pose(m, 0, -ln[0], 0); S.put(f'NetMast{i+1}', m, (x, y), what='a mast from a wreck, leaning, that holds the nets'); heads.append(np.array([x+ln[0]*h, y+ln[1]*h, S.z(x, y)+h-.35]))
    N_ = Mesh(); a, b, c, d, e = heads; N_.add(netting(K, [d, e, b, a], 1.5, seed=2, nx=12, ny=8)); N_.add(netting(K, [e, e*.35+c*.65+Z*.2, c, b], .9, seed=5, nx=8, ny=6)); 
    for p, q in ((a, b), (b, c), (a, d), (d, e), (e, c), (c, b)): craft.rope(N_, craft.sag(p, q, .35, 9), .022, F, sides=5)
    for p, g in ((a, (-16, -2)), (d, (-17, 20)), (e, (14, 23)), (c, (17, 1.5)), (b, (6.5, -5.5))): craft.rope(N_, [p, np.array([*g, S.z(*g)-.1])], .022, F, sides=5); works.pole(N_, (*g, S.z(*g)-.4), (g[0], g[1], S.z(*g)+.35), .06, K.trim)
    S.put('NetTent', N_, (0, 0, 0), what='nets hung to dry over the houses like one great tent', big=True)
    j = [(3., 0.4, .95), (3., -4., .9), (3.6, -13., .9), (3.2, -24., .9)]; S.put('Jetty', walk(K, j, 1.9, 0, foot=-4.5, water=0., every=3., rope=True, gaps=((-1, 0, 1.5), (1, 0, 1.5), (1, 15, 19), (-1, 15, 19)), seed=3), (0, 0, 0), what='a jetty of old masts', big=True); st = steps(K, .5, 1.7); 
    S.put('Skiff', works.boat(5.4, 1.5, .58, S_salt(), 'lapped', F), (5.7, -14.5, 0), 1.45, "a family's boat, afloat"); S.put('SkiffTurned', turned_boat(), (9.2, 1.0, S.z(9.2, 1.)), .5, 'a punt turned over on trestles'); S.put('Bollard', bollard(K, .95, .15), (4.75, -11.5, .9-.95+.95), 0); S.rows[-1]['at'][2] = .55
    S.put('Capstan', capstan(K, rope=(-1.5, -7.2, .1)), (-6.3, 3.4), .2, 'the capstan that brought every hull up'); S.put('Slip', slip(K, 13, 3.0), (-13.5, -7.6, -.25), 1.45, 'worn logs down to the water', big=False); S.rows[-1]['yaw'] = 1.5; S.rows[-1]['at'] = np.array([-14.5, -8.5, -.2])
    MODELS['Slip'] = (pose(slip(K, 13, 3.0), 0, math.atan(.085)), dict(big=False, sig='STAT', kind=None)); S.put('Heron', heron_post(), (.9, -1.3), -1.4, 'a heron from the bow of the first boat'); S.put('NetHeap', heap_net(K), (-3.3, 4.2), .4); S.put('NetHeap', None, (11.3, 6.2), 2.4); S.put('Coil', cable_coil(K, .55, 3, 2), (-7.6, 1.2)); S.put('Anchor', anchor(K, .8), (-2.6, -1.6), 2.2)
    A = Mesh(); [works.pole(A, (x, y_, -.5), (x, y_, 2.15), .06, K.trim, seed=int(x*3+9)) for x in (-2.4, 0.) for y_ in (-1.0,)]; A.add(wares.cloth([(-2.6, 1.15, 2.75), (.2, 1.15, 2.75), (.25, -1.1, 2.18), (-2.65, -1.1, 2.18)], D, 'blue', sag=.16, hem='swag', tie=F)); [A.solid((x, -1., 1.), (.12, .12, 2.2)) for x in (-2.4, 0.)]; A.add(locker(K, 1.6, .42, .44), (-1.3, .55, 0)); A.add(garland(K, (-2.4, -1.02, 2.0), (0, -1.02, 2.0), .22, 8)); S.put('DoorAwning', A, (HX-.9, HY-4.65, S.z(HX-1.5, HY-4.6)), what='a sail for shade beside the door, a bench under it')
    G_ = Mesh(); G_.add(garland(K, b-Z*3.2, np.array([HX+7., HY-3.0, HZ+3.6]), .7, 12, 2)); G_.add(garland(K, c-Z*2.4, np.array([15.6, 6.6, cz+4.2]), .5, 8, 3)); S.put('Garlands', G_, (0, 0, 0), what='corks and shells strung from the masts to the houses')
    m = Mesh(); m.add(netting(K, [(-1.9, 1.0, 1.5), (1.9, 1.0, 1.6), (1.9, -1.0, .75), (-1.9, -1.0, .7)], .14, seed=9, nx=8, ny=4)); [works.pole(m, (x, y_, -.4), (x, y_, z_), .05, K.trim, seed=2) for x in (-1.9, 1.9) for y_, z_ in ((1., 1.65), (-1., .85))]; S.put('MendingNet', m, (-7.6, 5.0), .5, 'a net stretched for mending')
    S.put('BeachWalk', walk(K, [(2.4, 4.35, S.z(2.4, 4.35)+.10), (2.9, .4, 1.0)], 1.5, 0, foot=-.5, rope=False, seed=8), (0, 0, 0), what='planks from the jetty to the door')
    R = S.space('KeelYard', 'The beach before the house', 'the boat family', 'where the catch is cleaned, dried and argued over', (-11.5, -.5, 11.5, 5.6), (3., .2, 0.)); ly = R.out[2]; R.spot('bench', 'top', (HX-2.2, HY-4.31-ly, S.z(HX-1.5, HY-4.6)+.44-R.out[3]), 0, (1.5, .4, .5), True); R.goods('bench-goods', 'tools', 'oyster meat|shell|iron dagger|bowl', 'oysters half opened', on='bench')
    for i, (k, x, y, a, why, r) in enumerate((('fish frame', -9.4, -1.4, .3, 'bream and eel, two days dry', 'store'), ('net basket', -2.0, 1.5, 0, 'corks', 'store'), ('fish basket', 5.4, -.3, .3, "this morning's", 'store'), ('fish basket', 5.6, .8, 1.3, "yesterday's", 'store'), ('stool', -4.4, 2.3, -math.pi/2, 'whoever mends the net', 'seat'), ('short street bench', 9.8, 1.6, -math.pi/2, 'the trader sits outside his cask', 'seat'), ('stack of crates', 10.6, .3, .2, 'what came ashore this week', 'store'), ('rope and net on a post', -.2, -1.9, 0, 'a line for whoever needs one', 'store'), ('tall jar', 1.1, 1.8, 0, 'water at the door', 'store'), ('net basket', -3.3, -1.6, 0, 'the anchor line', 'store'), ('murk jar', 9.0, 2.2, 0, 'lamp oil', 'store'))): R.set(f'y{i}', k, x, y, a, why, r)
    R.fill('A', [('stack of small casks', 'fish oil'), ('fish basket', 'bream'), ('crate', 'not yet opened'), ('stack of crates', 'what the tide gave'), ('small wide basket', 'crabs'), ('net basket', 'floats and twine'), ('small crate', 'odds from a wreck'), ('small crate', 'a spare line'), ('murk jar', 'lamp oil'), ('wide basket', 'washing'), ('deep basket', 'reed'), ('tall jar', 'water')], [(3., 0., 1.6), (2.4, -2, 1.2), (2.4, 2.4, 1.4), (-2.2, 1.4, 1.1)])
    S.wracked(np.arange(-24, 24.1, 2.), stuff=.95); [S.plant(f'foot-{i}', k_, x, y, h_) for i, (k_, x, y, h_) in enumerate((('fern', -6.8, 5.6, .8), ('shrub', -9.4, 9.2, 1.2), ('fern', 9.3, 7.2, .9), ('leafy', 8.9, 10.8, 1.1), ('fern', -4.0, 13.4, .9), ('leafy', 1.0, 13.6, 1.3), ('fern', 5.6, 13.2, .8), ('fern', 15.1, 7.2, .8), ('shrub', 20.9, 11.4, 1.3), ('fern', -17.0, 10.6, .8), ('fern', -23.0, 6.6, .9)))]; [S.put('BeachKeg' , keg(K, .82, .31) if not i else None, (x, y), a) for i, (x, y, a) in enumerate(((5.9, 4.7, .2), (6.6, 4.9, 1.3), (-12.9, 3.6, .7)))]; S.put('Limb', branch(3), (-6.5, -4.6, S.z(-6.5, -4.6)), .5, 'a limb the sea brought'); S.put('Limb', None, (10.5, -3.2, S.z(10.5, -3.2)), 2.6)
    S.put('CrabPot', crabpot(K), (-10.9, 5.6), .4, 'a crab pot'); [S.put('CrabPot', None, (x, y), a) for x, y, a in ((-11.8, 4.7, 1.2), (12.2, .6, 2.9), (13.1, 1.1, .8))]; S.put('BeachPlanks', stack_planks(K, 2.6, 9, 3, 2), (-9.6, 7.2), 1.9, 'plank off a wreck, kept dry on bearers'); S.put('WashTub', tub(K), (-4.9, 4.4), 0, 'a wash tub'); S.put('Horse', sawhorse(K), (-9.0, 4.6), .7); ow = float(house_hull()[0].half(5.2, 2.6)); S.put('Oars', oars(K, 5, 3.0, .30), (HX+5.0, HY-ow-.12, S.z(HX+5., HY-ow)), 0, 'oars leaned on the hull'); S.put('Oars', None, (HX-1.2, HY+ow+.16, S.z(HX-1.2, HY+ow)), math.pi, 'oars at the back'); S.put('CrabPot', None, (HX+2.6, HY+ow+1.0), 2.0); S.put('CrabPot', None, (HX+3.5, HY+ow+.9), .4); S.put('NetHeap', None, (HX-4.4, HY+ow+1.1), 1.2)
    S.wood(5, (-42, 21, 42, 42), 30, keep=((0, 9, 11), (17, 9, 5), (-20, 8, 7), (-16, 24, 6), (-10, 19, 7)))
    for i, (k, x, y, h) in enumerate((('tallpalm', -28, 24, 11), ('tallpalm', -5, 27, 13), ('tallpalm', 21, 25, 10), ('palm', -13, 21, 2.2), ('palm', 14, 21, 2.4), ('leafy', 6, 24, 1.6), ('leafy', -22, 19, 1.4), ('fern', 24, 14, 1.0), ('tallpalm', 32, 18, 12), ('shrub', 27, 21, 1.7), ('shrub', -31, 15, 1.9), ('fern', -9, 23, 1.1), ('banana', 13.5, 27, 5.5))): S.plant(f'plant-{i}', k, x, y, h)
    return S


def S_salt(): return SALTW
def rib_of(L, t, x, h, s):
    """The face of a rib of the turned house, in the room's metres."""
    p, n = rib_at(L, x, t-h, -s); return arr(p[0], -p[1], t-p[2])
def stocks():
    m = Mesh(); [timber(m, (x, -1.1, .3), (x, 1.1, .3), .22, .5, K.trim, seed=2) for x in (-1.4, 0, 1.4)]; [m.solid((x, 0, .3), (.25, 2.2, .6)) for x in (-1.4, 0, 1.4)]; return m
def turned_boat():
    b = works.boat(3.6, 1.25, .5, SALTW, 'smooth', None, oars=False); m = pose(b, math.pi, at=(0, 0, .95)); [timber(m, (x, -.8, .30), (x, .8, .30), .12, .6, K.trim, seed=1) for x in (-.9, .9)]; m.solid((0, 0, .5), (2.6, 1.1, 1.0)); return m
def bung(m, at, n, glass):
    """A cask's bung-hole, glazed for a window: a turned ring and a round pane."""
    at, n = np.asarray(at, float), np.asarray(n, float); craft.turned(m, at-n*.03, n, [(0, .23), (.05, .235), (.075, .20), (.05, .165)], K.trim, 'beam1', 14, cap=False); A = np.arange(14)*math.tau/14; u, v = np.cross(Z, n), Z; Q = [at+n*.012+(u*math.cos(a)+v*math.sin(a))*.175 for a in A]; m.poly(glass.mat, Q, [(.5+.35*math.cos(a), .5+.35*math.sin(a)) for a in A])
def heron_post():
    m = Mesh(); timber(m, (0, 0, -1), (0, 0, 1.5), .34, .34, K.trim, seed=3, arris=.02); m.add(figurehead(K), (0, 0, 1.75)); craft.lashing(m, (0, 0, 1.35), Z, .34, .34, 6, .022, F); m.solid((0, 0, .7), (.4, .4, 1.7)); cv = cords(K, .9, 7); m.add(cv, (0, -.17, 1.15)); return m


def rooms():
    m, L, t, y = house_inside(); R = Room('KeelHouse', 'keel-beach', 'Under the keel', "a boat family's one room under a turned hull, her table and bench still bolted to what is now the ceiling, a sleeping loft in her bow", 'the boat family', 'home', 'Argonians')
    R.put('KeelHouseIn', m, big=True, kind='room'); R.door('keel-beach/house/in', 'Leaf', (DX-.55, -y, .14), 0., 'keel-beach/house', 'out to the beach', inn=1.95, floor=.12); z = .12; g = lambda x, h: float(L.half(x, t-h))-.32
    R.put('Stove', stove(K, t-.9), (-.6, g(-.6, 1.)-.02, z)); R.fire('stove', 'cook', (-.6, g(-.6, 1.)-.36, z+.42), width=.55, light_at=r3((-.6, g(-.6, 1.)-1.0, z+.6))); R.spot('stove', 'hearth', (-.6, g(-.6, 1.)-.35, z), 0., (1.25, .95, 1.2), True)
    R.put('Bunk', bunk(K, over=1.45), (-4.6, g(-4.6, 1.4)-.05, z)); R.put('Bunk1', bunk(K, seed=3), (-6.9, g(-6.9, 1.)-.1, z), .05); R.spot('bunk-1', 'berth', (-4.6, g(-4.6, 1.4)-.5, z), 0, (2.05, .9, 1.9), True); R.spot('bunk-2', 'berth', (-6.9, g(-6.9, 1.)-.55, z), 0, (2.05, .9, 1.), True)
    ct = ceiling_table(K); [ct.add(pose(locker(K, 1.4, .40, .42), math.pi), (0, s*.95+(.40 if s < 0 else 0)*0, 0)) for s in (-1, 1)]; R.put('CeilingTable', ct, (.4, 0, t-.36)); lm, lf = wares.lantern('cage', 'rope', FE, GL, F, s=1.3, drop=.55); R.put('HungLamp', lm, (.4, 0, t-.98)); R.lit(lf, (.4, 0, t-.98), id='middle-lamp'); R.put('HungLamp', None, (-5.4, 0, t-.45)); R.lit(lf, (-5.4, 0, t-.45), id='after-lamp'); R.put('LoftLamp', wares.lantern('box', 'rope', FE, GL, F, drop=.4)[0], (5.6, .4, t-.45)); R.lit(wares.lantern('box', 'rope', FE, GL, F, drop=.4)[1], (5.6, .4, t-.45), id='loft-lamp')
    back = lambda x, h: float(L.half(x, t-z-h))-.12; ribs = lambda x, h, s: rib_of(L, t, x, z+h, s)
    for name, x0, x1, hs, words in (('Shelf', -2.4, 0., (.55, .98, 1.42, 1.86), ('crock|ewer|bowl|crock|glazed pot', 'salt|bread|cheese|bottle|crock', 'clothes|basket|ruins linen pile|clothes', 'shell|candle|glazed bowl|bottle|crock')), ('AftShelf', -7.2, -6., (.95, 1.36, 1.76), ('nail|hammer|saw|hinge', 'doll turtle|shell|flute|book', 'crock|bottle|basket'))):
        sh, tops = sideshelf(K, back, x0, x1, hs, -1, .30, z, seed=len(name)); R.put(name, sh)
        for i, ((x, y_, h, a, size), w_) in enumerate(zip(tops, words)): R.spot(f'{name}-{i}', 'top', (x, y_, h), a, size, True); R.goods(f'{name}-g{i}', 'household', w_, 'what a family keeps, each kind on its own board', on=f'{name}-{i}', amount='full')
    cu = curtain(K, (-3.55, g(-4.6, 1.4)-1.08, z+2.0), (-5.75, g(-4.6, 1.4)-1.08, z+2.0), 1.72, 'blue', .52, 3, up=.42); R.put('BunkCurtain', cu); pg = pegs(K, 2.3, ('net', 'coil', 'floats', 'net', 'floats', 'lead'), 1.80, 2); R.put('Pegs2', pegs(K, 1.05, ('coil', 'floats', 'net'), 1.72, 6), (-1.8, min(back(-2.4, 1.7), back(-1.2, 1.7))-.17, z)); R.put('Pegs', pg, (2.4, min(back(1.2, 1.8), back(3.6, 1.8))-.17, z)); R.put('Locker', locker(K), (-4.3, -g(-4.3, .4)-.02, z), math.pi); R.spot('locker', 'top', (-4.3, -g(-4.3, .4)+.21, z+.46), math.pi, (1.35, .42, .5), True);
    R.put('LoftLadder', ladder(K, 2.5, lean=.34), (2.35, .0, z), -math.pi/2); a_, b_ = ribs(4.8, 3.75, 1), ribs(7.2, 3.6, 1); R.put('Hammock', hammock(K, a_, b_, .55, .8)); R.put('Cords', cords(K, 1.3, 9), (.95, g(.95, 1.9)+.10, z+1.95)); R.put('RoofNet', netting(K, [(-1.3, .8, 0), (1.3, .8, 0), (1.3, -.8, 0), (-1.3, -.8, 0)], .35, seed=4), (-3.0, 0, t-.55))
    [R.larder(f'Larder{i}', K, ribs(x_, 2.72, 1), ribs(x_, 2.72, -1), w_, i) for i, (x_, w_) in enumerate(((-4.8, 'leaf|fish|garlic|flower|fish|leaf|garlic'), (-1.2, 'fish|leaf|fish|garlic|flower|leaf|fish')))]
    R.books('b1', ['Skyrim.esm:0F68A8', 'King of the Murkmire.esp:198C1B'], 'AftShelf-1', 'the two books of the house: one read aloud at a naming, one for the weather')
    R.zone('A', (-8.2, -3., z), (3.1, 3., 2.5)); R.zone('C', (3.1, -2.6, z), (7.6, 2.6, 2.3), 2.3); R.zone('B', (3.3, -2.2, 2.62), (7.5, 2.2, 4.4), 1.8)
    R.floor = z; R.lay('table', 'woven table', -3.2, -.36, 0, 'where the whole house eats, works and mends', 'table', must=True)
    for i, (x, yy, a) in enumerate(((-3.75, .71, 0), (-2.35, .71, 0), (-3.6, -1.43, math.pi), (-2.0, -1.43, math.pi))): R.lay(f'seat-{i}', 'stool', x, yy, a, 'one of the family has it', 'seat')
    R.lay('rib', "boat's rib on trestles", 4.9, 1.6, 0, 'a rib that he is shaping for the boat outside'); R.lay('barrel', 'store barrel', 1.25, 2.2, 0, 'rain water and salt fish', 'container', contents='food', lock=0); R.lay('crates', 'stack of crates', 7.1, -.35, -math.pi/2, 'what the sea gave this month'); R.lay('chest', 'saxhleel log chest', 4.5, -1.9, math.pi, "the family's money, a cup from a wreck, two knives; the key is on her neck", 'container', contents='household', lock=2, serves=['food'])
    for i, (k, x, yy, why) in enumerate((('net basket', .55, 2.35, 'corks and lead'), ('murk jar', -1.75, 2.45, 'lamp oil'), ('murk jar', -1.75, 2.1, 'pitch'), ('short firewood', .45, 1.75, 'driftwood for the stove'), ('fish basket', 5.5, -1.45, 'dried fish, a week of it'), ('tied sack', -7.6, -1.55, 'meal'), ('small crate', -5.3, -2.35, "the boy's own finds"), ('tall jar', 1.0, -2.3, 'water to drink'), ('lidded basket', -7.6, 1.0, 'yarn and floats'), ('deep basket', 7.0, 1.0, 'reed for traps'), ('unfinished basket', 3.7, .9, 'an eel trap begun'))): R.lay(f's{i}', k, x, yy, .2*i, why, slack=.0)
    for i, (k, x, yy, f_, why) in enumerate((('wind chimes', 2.7, -1.4, 2.2, 'they sound when the door opens'),)): R.it(f'o{i}', k, 'dressing', why, over='zone:A', where=[round((x+8.2)/11.3, 3), round((yy+3.)/6., 3)], foot=f_)
    R.lay('pallet', 'sleeping pallet', 5.3, .55, math.pi/2, "the eldest daughter's, under the loft", 'bed', who='the eldest daughter', serves=['sleep']); R.lay('loftbasket', 'lidded basket', 6.2, 0, 0, 'winter clothes', z=2.62); R.lay('loftsack', 'tied sack', 5.5, .3, .4, 'spare sail', z=2.62); R.it('rug', 'rush rug', 'dressing', 'to wipe off the sand', middle='zone:C', faces='n'); R.lay('mat-1', 'rush rug', 1.1, -.9, math.pi/2, 'plaited on the beach', 'dressing'); R.lay('mat-3', 'rush rug', -.7, -1.95, 0, 'plaited on the beach', 'dressing'); R.lay('mat-2', 'rush rug', -5.6, .0, 0, 'plaited on the beach', 'dressing'); R.goods('stove-top', 'kitchen', 'kettle|pot', 'water always hot', on='stovetop'); R.spot('stovetop', 'top', (-.62, g(-.6, 1.)-.30, z+.87), 0, (.62, .40, .5), True); R.lay('box2', 'small crate', -7.75, .1, 0, 'clothes for the wet')
    R.goods('supper', 'kitchen', 'bowl|bread|oyster meat|crab|ladle', 'supper half eaten: oysters, a crab, bread', on='table'); R.goods('locker-goods', 'tools', 'nail|hammer|saw|chisel', 'he was mending the lid', on='locker', amount='few')
    R.free('open', 'zone:A', 'the way from the door to the stove and the bunks'); R.free('wn', 'zone:A', 'her own ribs, the bunks and the stove stand along it', 'n'); R.free('ws', 'zone:A', 'the lights and the shelf', 's'); R.free('ww', 'zone:A', 'her stern lights', 'w'); R.free('cn', 'zone:C', 'her bow draws in', 'n'); R.free('cs', 'zone:C', 'her bow draws in', 's'); R.free('ce', 'zone:C', 'the bulkhead of the fore peak', 'e'); [R.free('b'+w, 'zone:B', 'under the round of her bow', w) for w in 'nesw']
    for i, (x, h, s) in enumerate(((-3.4, 2.1, -1), (5.4, 2.1, 1), (-1., 2.2, 1))): R.day(f'side-{i}', (x, s*2.5, 2.1), 3.6, .5)
    R.fill('A', [('stack of small casks', 'fish oil'), ('deep basket', 'nets to mend'), ('short firewood', 'driftwood, split'), ('tied sack', 'rice'), ('wide jar', 'pickled eel'), ('lidded basket', 'winter wool'), ('small crate', 'shell buttons'), ('murk jar', 'vinegar'), ('small crate', 'odds from a wreck'), ('net basket', 'floats and twine'), ('murk jar', 'lamp oil')], [(-3., -2., 1.3), (-3., 1.4, 1.3), (-1.4, .6, 1.), (-3.6, -1.5, 1.1), (-2., -1.4, 1.1), (-4.6, -.6, .8), (-1.2, -.5, .8)]);
    R.day('stern', (-7.4, 0, 1.9), 5.5, .8); R.people = [dict(who='the mother of the house', at='table', side='front', does='guts fish')]; R.gives = dict(gives=[dict(kind='service', what='fish soup that restores stamina, a hammock for the night'), dict(kind='treasure', what='the log chest')], use='home', open='by day'); R.serves = ['sleep', 'food']
    R.views = {'from the door': [[1.2, -2.0, 1.75], [-5.5, 1.2, 1.6], 17], 'to the loft': [[-7.4, -1.6, 1.8], [4., .5, 2.3], 17], 'in the loft': [[3.7, -1.2, 4.2], [7., .8, 3.0], 16]}
    C = Room('CaskShop', 'keel-beach', 'The cask shop', 'a shop in one great cask, everything on shelves bent to its staves', 'the trader', 'shop', 'Argonians'); l, r = 6.6, 2.35; c = r-.25; m = Mesh(); m.add(cask(K, l, r, 44, only_in=True)); from shapely.geometry import box as sb
    w = math.sqrt((r-.12)**2-(c-.30)**2)-.02; cover.boards_over(m, sb(-l/2+.2, -w, l/2-.2, w), (1, 0), .30, O, .25, .05, .95, (0, .003), seed=2, under=False); hull.dark(m, O, sb(-l/2+.2, -w, l/2-.2, w), .30); m.solid((0, 0, .22), (l, 2*w+.3, .16))
    for i in range(12):
        a0, a1 = [-.62+(math.pi+1.24)*v/12 for v in (i, i+1)]
        for x0, x1 in ((-l/2, 0), (0, l/2)): m.hull([(x, q*math.cos(a), c+q*math.sin(a)) for x in (x0, x1) for a in (a0, a1) for q in (r*.94, r*1.1)])
    for s in (-1, 1):
        x = s*(l/2-.2); q = r*.87
        import shapely
        disc = Point(0, c).buffer(q, 12); disc = disc.difference(sb(-DOOR[0]/2, .3, DOOR[0]/2, .3+DOOR[1])) if s > 0 else disc
        hull.boarded(m, disc & sb(-9, .1, 9, 9), lambda s_, h_, o_, x=x, s=s: np.column_stack((np.full(len(s_), x-s*o_), s_, h_)), O, .3, seed=4+s, lift=.0)
        [m.solid((x+s*.05, y, z_), (.1, w_, h_)) for y, z_, w_, h_ in (((0, 2., 4.4, 4.4),) if s < 0 else ((-1.4, 2., 1.6, 4.), (1.4, 2., 1.6, 4.), (0, 3.4, 1.3, 2.)))]
    m.shade(lambda P_, N_: np.where((P_[:, 2] > .33)[:, None], 1-np.clip((1.75+.12*np.sin(P_[:, 0]*3)-P_[:, 2])/.25, 0, 1)[:, None]*np.array([.38, .56, .60]), 1.)); frame(m, K, (l/2-.18, 0, .30), math.pi/2); C.put('CaskIn', m, kind='room', big=True); C.door('keel-beach/cask/in', 'Leaf', (l/2-.12, -.55, .32), math.pi/2, 'keel-beach/cask', 'out to the beach', inn=1.3, floor=.30)
    C.put('CaskCounter', keg_counter(K, 1.25, .50, 1.0, name=6), (-.75, .88, .30), math.pi/2); C.spot('counter', 'top', (-.50, .88, 1.31), math.pi/2, (1.15, .44, .6), True)
    bk = lambda x, h: math.sqrt((r*(1-.13*(2*x/l)**2)-.10)**2-(h+.30-c)**2)
    stock = (('bottle|ale|bog brew|crock', 'drink'), ('torch|hinge|hammer|candle|lantern', "ship's iron, and light"), ('oyster meat|salt|shell|crab dumpling', 'salt, shellfish, dumplings'), ('clothes|ruins linen pile|leather|boot', 'cloth and leather off three wrecks'), ('old velothi ingot|gem garnet|beaker|ewer|horn', 'what divers bring him'), ('crock|glazed pot|basket|bottle', 'pickles, oil and honey'), ('bucket|basket|crock', 'for the house'), ('book|certificate|shell|candle', 'odds'))
    n = 0
    for i, (x0, x1, s) in enumerate(((-2.35, -1.15, 1), (1.05, 2.55, 1), (.15, 1.65, -1))):
        sh, tops = sideshelf(K, bk, x0, x1, (.74, 1.20, 1.64), s, .36, .30, seed=i); C.put(f'CaskShelf{i}', sh)
        for x, y, h, a, size in tops[:3]: w_, why = stock[n % len(stock)]; C.spot(f'shelf-{n}', 'top', (x, y, h), a, size, True); C.goods(f's{n}', 'for sale', w_, why, on=f'shelf-{n}', amount='full'); n += 1
    m = Mesh()
    for x in (-1.0, .02, 2.72):          # the hoops go through to the inside, riveted
        q_ = r*(1-.13*(2*x/l)**2)-.115; A = np.linspace(-.97, math.pi+.97, 29); craft.bent(m, [(x, q_*math.cos(a), c+q_*math.sin(a)) for a in A], .13, .028, FE, 'plate', up=(1, 0, 0), arris=.006); [craft.pin(m, (x+e, q_*math.cos(a), c+q_*math.sin(a)), (x+e, (q_-.03)*math.cos(a), c+(q_-.03)*math.sin(a)), .016, FE, 'worn', 6, (False, True)) for a in A[1::2] for e in (-.035, .035)]
    bung(m, (-l/2+.265, -.55, 1.62), (1, 0, 0), GD); C.put('CaskHoops', m); C.day('bung', (-2.7, -.55, 1.62), 3., .5)
    C.put('CaskStand', shelf(K, 1.15, .30, (.42, .82, 1.22, 1.62), z0=0., back=True, seed=3), (-2.08, -.62, .30), math.pi/2)
    for i, (h_, w_, y_) in enumerate(((.42, 'crock|basket|glazed pot|crock', 'oil and pickles'), (.82, 'lantern|candle|torch|lantern', 'light, off nine wrecks'), (1.22, 'bottle|ale|shell|beaker|horn|bottle', 'drink, and what to drink it from'), (1.62, 'old velothi ingot|shell|glazed bowl|book|coin', 'the dear things, out of reach'))): C.spot(f'stand-{i}', 'top', (-1.93, -.62, .30+h_), math.pi/2, (1.05, .27, .34), True); C.goods(f'st{i}', 'for sale', w_, y_, on=f'stand-{i}', amount='full')
    m = Mesh(); [m.add(pegs(K, 1.1, w_, .0, i), (x, s*(bk(x, 2.05)-.10), 2.35), 0 if s > 0 else math.pi) for i, (x, s, w_) in enumerate(((-.45, 1, ('coil', 'net', 'lead')), (-.75, -1, ('floats', 'floats', 'net')), (2.3, -1, ('coil', 'net', 'lead'))))]; [m.add(wares.lantern(b_, 'rope', FE, GL, F, s=.8, drop=.22+.10*(i % 2))[0], (-1.35+.30*i, .98-.02*i, 2.93)) for i, b_ in enumerate(('box', 'box', 'box'))]; works.pole(m, (-1.55, 1.0, 2.95), (-.25, .90, 2.95), .028, K.trim, sides=6); [craft.rope(m, [(x_, .95, 2.95), (x_, .95, c+math.sqrt((r*(1-.13*(2*x_/l)**2)-.09)**2-.95**2))], .012, F, sides=4) for x_ in (-1.45, -.35)]; m.boxes = m.boxes[:0]; nameboard(m, 2, (-l/2+.27, .55, 2.75), (0, 1, 0), Z, (1, 0, 0), 1.3); C.put('CaskPegs', m)
    C.larder('CaskLarder', K, (-1.0, -.72, c+math.sqrt((r*.985-.14)**2-.72**2)), (.02, -.72, c+math.sqrt((r-.14)**2-.72**2)), 'garlic|fish|flower|fish', 3); C.books('cb', ['Skyrim.esm:0E7EF0', 'King of the Murkmire.esp:332E47', 'Skyrim.esm:0F692B'], 'stand-3', 'three books that came ashore dry', 'for sale')
    C.zone('A', (-3., -1.5, .30), (3., 1.5, 2.8)); lm, lf = wares.lantern('cage', 'rope', FE, GL, F, s=1.2, drop=.75); C.put('CaskLamp', lm, (.7, 0, c+r-.14)); C.lit(lf, (.7, 0, c+r-.14), id='lamp'); C.put('CaskLamp', None, (-2.2, -.3, c+r-.14)); C.lit(lf, (-2.2, -.3, c+r-.14), id='back-lamp')
    C.put('CaskBed', berth(K, 1.95, .84, .42, seed=1), (-3.06, 0, .30), math.pi/2); C.spot('bed', 'berth', (-2.62, 0, .30), math.pi/2, (1.95, .84, .9), True); C.spot('stool', 'seat', (-1.45, .62, .30), -math.pi/2, (.5, .5, .5)); C.spot('jars', 'store', (.30, 1.12, .30), 0, (.35, .35, .5)); C.spot('sack', 'store', (2.3, 1.0, .30), 0, (.6, .5, .7)); C.spot('casks', 'store', (1.15, -1.08, .30), math.pi, (1.15, .4, .75)); C.spot('box', 'chest', (1.2, .95, .30), 0, (.8, .55, .55))
    C.it('stool', 'stool', 'seat', 'at the counter', fills='stool'); C.it('jar', 'murk jar', 'store', 'lamp oil', fills='jars'); C.it('sack', 'tied sack', 'store', 'salt', fills='sack'); C.it('casks', 'stack of small casks', 'store', 'what came ashore full', fills='casks'); C.things[-1]; C.it('box', 'small chest', 'container', 'the takings, under his own eye', fills='box', contents='stock', lock=3)
    C.goods('counter-goods', 'for sale', 'lantern|shell|bottle|glazed bowl|coin|certificate|beaker|gem garnet', 'a lamp off a wreck, pearls in a shell, a paper of what is owed', on='counter', amount='full')
    C.lay('mat', 'rush rug', 1.35, 0, math.pi/2, 'for sandy feet', 'dressing', z=.30)
    C.free('open', 'zone:A', 'the customer stands here'); [C.free('w'+w, 'zone:A', 'the staves, the shelves on them and the two heads', w) for w in 'nesw']; C.people = [dict(who='the trader', at='counter', side='back', does='sells')]; C.gives = dict(gives=[dict(kind='shop', what='lamps, tools, salt, pearls and what divers bring')], use='shop', open='by day'); C.serves = []; C.views = {'from the door': [[2.2, -.35, 1.95], [-2.6, .35, 1.35], 15], 'from the bed': [[-2.7, .2, 1.95], [2.5, .1, 1.2], 15]}

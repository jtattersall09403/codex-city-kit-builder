"""Scene 2, the freebooters' berth: a great ship that never left, shored upright at the water's edge, her side opened for a hall, a captain in her stern and a fence below him."""
from place import *
from wt_fit import *
from shapely.geometry import box as sb
P = FREE; PD = of(P, glass=GD); PORTS = (-13.2, -9.6, -6.0, 3.6, 6.0, 8.4); PQ = .565          # her square ports: where they are cut, inside and out
KEEL, FLOOR, CABIN, X0, X1, BK = .15, 1.3, 3.8, -15.35, 10.6, -7.2          # her keel over the sea; the hall's floor and the cabin's over her keel; the ends of the hall; the break under her poop
CUT = (-3.2, 1.5, FLOOR-.05, 4.15); WALL = 3.72; DOORX = .35          # the opened side, from and to, foot and head; the new wall in it; where its door is
ROWS_ = ((.41, .62), (.815, .98)); LIGHTS = range(4)


def lines(): return SHIP()


def opened(L, m, inn=False):
    """The wall of planks set into her opened side: a door and two lights, cheeks back to her skin. inn: as the hall sees it."""
    x0, x1, z0, z1 = CUT; H = [(DOORX-DOOR[0]/2, DOORX+DOOR[0]/2, z0, FLOOR+DOOR[1]), (-2.75, -1.85, FLOOR+.95, FLOOR+1.85), (-1.45, -.55, FLOOR+.95, FLOOR+1.85)]; st = O if inn else P.hull; y = -WALL; g = np.random.default_rng(6); import shapely; A = sb(x0, z0, x1, z1); B = A.difference(shapely.unary_union([sb(a, c, b, d) for a, b, c, d in H])); sgn = 1 if inn else -1
    hull.boarded(m, B, lambda s_, h_, o_: np.column_stack((s_, np.full(len(s_), y+sgn*o_), h_)), st, .26, seed=6)
    e_ = np.array(B.convex_hull.exterior.coords)[:-1]; m.poly(st.mat, np.column_stack((e_[:, 0], np.full(len(e_), y), e_[:, 1])), np.tile([.1, float(st.v('edge', .5))], (len(e_), 1)), .16) if 0 else None
    for a, b, c, d in H[1:]: pane(m, P, ((a+b)/2, y+sgn*.05, (c+d)/2), (1, 0, 0), Z, (0, sgn, 0), b-a, d-c)
    frame(m, P, (DOORX, y, FLOOR), 0., sill=not inn)
    if not inn:
        for e in (x0+.03, x1-.03):
            for i in range(7): a, b = z0+(z1-z0)*i/7, z0+(z1-z0)*(i+1)/7; d = float(L.half(e, (a+b)/2)); plank(m, (e, -d+.02, (a+b)/2), (e, y, (a+b)/2), .06, b-a, P.hull, seed=i)
        for i in range(3): d = 4.5; w = (d-WALL)/3; plank(m, (x0, -WALL-(i+.5)*w, z1+.0), (x1, -WALL-(i+.5)*w, z1+.0), w, .05, P.hull, seed=i); plank(m, (x0, -WALL-(i+.5)*w, FLOOR-.04), (x1, -WALL-(i+.5)*w, FLOOR-.04), w, .05, P.deck, seed=i+4)
        for e in (x0-.05, x1+.05): craft.bent(m, [L.skin(e, z, -1, .06) for z in np.linspace(z0-.3, z1+.3, 6)], .22, .16, P.trim, 'beam0', up=(1, 0, 0), arris=.014)
        craft.bent(m, [L.skin(x, z1+.12, -1, .07) for x in np.linspace(x0-.4, x1+.4, 6)], .15, .24, P.trim, 'beam0', up=Z, arris=.014)
    for a, b, lo, hi in ((x0, DOORX-DOOR[0]/2, z0, z1), (DOORX+DOOR[0]/2, x1, z0, z1), (DOORX-DOOR[0]/2, DOORX+DOOR[0]/2, FLOOR+DOOR[1], z1)): m.solid(((a+b)/2, y, (lo+hi)/2), (b-a, .14, hi-lo))
    m.solid(((x0+x1)/2, -(4.5+WALL)/2, FLOOR-.08), (x1-x0, 4.6-WALL, .16)); return m


def ship():
    """Her outside, in her own metres with the keel at z = 0: {key: Mesh}, and what burns on her."""
    L = lines(); way = Hole(-1, 8.75, 10.05, L.D-.02, 12); H = [Hole(-1, *CUT), way]; out, F_ = {}, []; k = dict(strake=.36, step=2.4)
    pt = [(x, q, *port(L, P, x, PQ, q, lid=62-9*(i % 3))) for i, x in enumerate(PORTS) for q in (-1, 1)]; H += [q[3] for q in pt]
    a = shell(L, P, H, x0=-L.H, x1=0., rudder=True, helm=.30, seed=3, patches=3, **k); s, f, _ = stern(L, P, LIGHTS, ROWS_, lamp=0, name=None, crown=False, gallery=True); a.add(s); F_ += f; out['ShipAft'] = a; b = shell(L, P, H, x0=0., x1=L.H, seed=5, patches=2, **k); out['ShipFore'] = b
    for x, q, pm, _, _ in pt: (a if x < 0 else b).add(pm)
    for x, q in ((-12.2, -1), (-7.6, -1), (7.2, -1), (-10.6, 1), (5.2, 1)): (a if x < 0 else b).add(fender(P, .8, .15), L.skin(x, float(L.z(x, .84)), q, .19))
    low = lambda g, x0, x1: (lambda x, z, q: (L.skin(x, z, q, .012), L.normal(x, z, q)))(g.uniform(x0, x1), .15+1.15*g.random()**1.6, g.choice((-1, 1))); barnacles(a, lambda g: low(g, -14, 0), 3, 900); barnacles(b, lambda g: low(g, 0, 13), 5, 700); gw = np.random.default_rng(8)
    for m_, x0, x1 in ((a, -14.5, 0), (b, 0, 13)): weedy(m_, [L.skin(x, gw.uniform(.85, 1.35), q, .03) for x in np.arange(x0, x1, .55) for q in (-1, 1) if gw.random() > .25 and not (q < 0 and CUT[0]-.4 < x < CUT[1]+.4)], 29+int(x0), (.35, .95))          # her green skirt at the water's edge
    chan = {(k_, q): channel(a if k_ == 'mizzen' else b, L, P, xs, q, .85) for k_, xs in (('main', (.9, 1.8, 2.7)), ('mizzen', (-12.4, -11.6, -10.8))) for q in (-1, 1)}
    for m, x0, x1 in ((a, -L.H, 0.), (b, 0., L.H)): hull.solids(m, L, x0, x1, whole=False, holes=H, inn=.35, upto=L.D); [m.hull([L.skin(x, float(L.deck(x))+h, q, o) for x in (u, v) for h in (-.05, L.rail) for o in (0, -.16)]) for q in (-1, 1) for u, v in zip(np.arange(x0, x1-.1, 2.6), np.minimum(np.arange(x0, x1-.1, 2.6)+2.6, x1)) if not (q < 0 and v > way.x0 and u < way.x1)]
    opened(L, a); d = Mesh(); hatch_ = sb(3.9, -.75, 5.4, .75); hull.deck(d, L, P.deck, L.D, -L.H, L.H-.4, [hatch_], wide=.30, under=False, seed=2); d.add(hatch(P, 1.5, 1.5, 'grate'), (4.65, 0, L.D)); out['ShipDeck'] = d
    U, c = castle(L, P, -L.H, BK, 1.55); hull.deck(c, U, P.deck, 8.15, -L.H, BK, wide=.30, seed=4, under=False); hull.face(c, L, P.hull, BK, L.D, 8.1, 1, both=False, rim=.14); ps, f, _ = poop(U, L); c.add(ps); F_ += f; c.add(ladder(P, 2.15, .7, .5), (BK+1.15, 1.9, L.D), math.pi/2); [timber(c, (BK+.05, y0, 9.05), (BK+.05, y1, 9.05), .10, .10, P.trim) for y0, y1 in ((-4., 1.4), (2.4, 4.))]; [craft.turned(c, (BK+.05, y, 8.15), Z, [(0, .04), (.1, .055), (.4, .03), (.8, .05), (.9, .035)], P.trim, 'beam1', 6) for y in np.r_[np.arange(-3.9, 1.5, .45), 2.45, 2.9, 3.4, 3.9]]
    lk = locker(P, 1.6, .45, .45); c.add(lk, (-13.6, 3.2, 8.15)); wheel(c, (-9.4, 0, 8.15)); out['Poop'] = c
    U2, c = castle(L, P, 10.6, L.H, .9, stern_too=False, seed=2); hull.deck(c, U2, P.deck, 7.35, 10.6, L.H-.3, wide=.30, seed=7, under=False); hull.face(c, L, P.hull, 10.6, L.D, 7.35, -1, both=False, rim=.14); c.add(steps(P, 1.35, 1.2, .26), (8.95, 2.1, L.D)); fh = figurehead(P, s=1.25); e = float(L.rake(L.H, 8.0)); c.add(fh, (e+.05, 0, 7.75)); craft.member(c, (e-3.2, 0, 7.9), (e+5.6, 0, 10.6), .34, .34, P.trim, 'beam0', arris=.05, taper=.55); out['Forecastle'] = c
    r = Mesh(); r.add(mast(P, 15.5, .34, -.3), (3., 0, L.D)); r.add(nest(P, .95, 1.0), (3., 0, L.D+11.2)); r.add(yard(P, 11, 8.6, .28, seed=2), (3., 0, L.D)); r.add(mast(P, 11., .27, -.3), (-10.4, 0, 8.15)); r.add(yard(P, 7.5, 6.9, .2, sail='torn', drop=3.4, seed=5), (-10.4, 0, 8.15)); r.add(mast(P, 4.2, .28, -.3, stump=True), (12.3, 0, 7.35))
    for q in (-1, 1): r.add(shrouds(P, (3., q*.2, L.D+10.6), chan['main', q])); r.add(shrouds(P, (-10.4, q*.15, 8.15+8.), chan['mizzen', q]))
    top = (3., 0, L.D+15.3)
    for a_, b_ in ((top, (e+5.3, 0, 10.45)), (top, (-10.4, 0, 8.15+10.6)), ((-10.4, 0, 18.6), (-15.6, 0, 9.4)), ((3, 0, 16.2), (12.3, 0, 11.2))): craft.rope(r, craft.sag(a_, b_, .25, 7), .022, F, sides=4, tail=False)
    line = craft.sag((-7.0, -1.4, 10.2), (2.8, -.3, 10.4), .5, 12); craft.rope(r, line, .012, F, sides=3, tail=False)
    for i, (k_, w, h, row) in enumerate(((1, .9, 1.0, 'canvas'), (3, 1.3, .9, 'red'), (5, .7, 1.1, 'canvas'), (7, 1.5, 1.2, 'tarred'), (9, .8, .8, 'canvas'))): r.add(drop(P, line[k_]-arr(w/2, 0, .03), line[k_]+arr(w/2, 0, -.03), h, row, seed=i, tied=False, lean=.05))
    lm, lf = sternlamp(P, .9); r.add(lm, (3., 0, L.D+15.5)); F_ += [dict(q, at=(np.array(q['at'])+[3., 0, L.D+15.5]).tolist()) for q in lf]; out['Rig'] = r; r.hulls = [h for h in r.hulls if h[:, 2].min() < 12]; return out, F_, L, U


def poop(U, L):
    """The high head of her stern over the cabin lights: her name, carved panels, the crown and three lanterns."""
    m = Mesh(); x = -L.H; lo, hi = float(L.D)*.815+.98/2+.42, float(U.top(x)); hull.face(m, U, P.hull, x, 7.15, hi, -1, both=False, upright=False, rim=.18, solid=False, off=.02); f = lambda y, z, o=0.: arr(float(L.rake(x, z))-o, y, z); W = float(U.half(x, hi)); s, fi, _ = crown_of(U, hi, W, f, m); nameboard(m, 0, f(0, 6.35, .16), (0, -1, 0), Z, (-1, 0, 0), 2.9)
    gd = Mesh()
    for y in np.linspace(-W+.5, W-.5, 5): fan(gd, P, f(y, 7.55, .06), (-1, 0, 0), .36); craft.turned(gd if 0 else m, f(y, 7.95, .08), Z, [(0, .05), (.1, .08), (.2, .05), (.55, .06), (.62, .09), (.72, .05)], P.trim, 'beam1', 8)
    for z in (7.3, 8.75): craft.member(m, f(-W, z, .07), f(W, z, .07), .15, .16, P.trim, 'beam0', arris=.014)
    gd.shade(lambda P_, N_: np.ones((len(P_), 3))*np.array([1.75, .62, .40])); m.add(gd); return m, fi, None


def crown_of(U, t, W, f, m):
    y = np.linspace(-1, 1, 17); up = lambda q: t+1.0*(1-np.abs(q)**2.4)+.12*np.cos(q*3*math.pi)*(1-np.abs(q)); pts = [f(-W, t-.05, .05), f(W, t-.05, .05), *[f(q*W, float(up(q)), .05) for q in y[::-1]]]; from_ = Polygon([(-W, t-.05), (W, t-.05), *[(q*W, float(up(q))) for q in y[::-1]]]); [hull.boarded(m, from_, lambda s_, h_, o_, w=w: np.array([f(a, h, .05+o_ if w > 0 else -.07-o_) for a, h in zip(s_, h_)]), P.trim, .3, False, .85, 5, lift=0.) for w in (1, -1)]
    craft.bent(m, [f(q*W, float(up(q))+.03, .0) for q in y], .24, .15, P.trim, 'beam0', up=(1, 0, 0), arris=.02); gd = Mesh(); fan(gd, P, f(0, t+.35, .08), (-1, 0, 0), .5); [scroll(gd, P, f(q*W*v, t+h, .09), q, z_) for q in (-1, 1) for v, h, z_ in ((.30, .42, .30), (.55, .28, .24), (.76, .12, .17))]; gd.shade(lambda P_, N_: np.ones((len(P_), 3))*np.array([1.75, .62, .40])); m.add(gd); fi = []
    for q in (-.82, 0, .82): a = f(q*W, float(up(q)), -.02); l, g = sternlamp(P, 1.05); m.add(l, a); fi += [dict(r, at=(np.array(r['at'])+a).tolist()) for r in g]
    return m, fi, None


def scroll(m, P, c, q, r):
    """A carved scroll on her stern, turned outward to q."""
    A = np.linspace(0, 4.6, 14); craft.bent(m, [c+arr(-.02, q*r*(1-.17*a)*math.cos(a), r*(1-.17*a)*math.sin(a)) for a in A], .07, .06, P.trim, 'edge', up=(1, 0, 0), arris=.014, taper=.5); craft.turned(m, c-arr(.0, 0, 0), (-1, 0, 0), [(0, r*.22), (.05, r*.20), (.07, .02)], P.trim, 'edge', 7)


def wheel(m, at):
    """Her wheel on its two stands."""
    w = Mesh(); A = np.linspace(0, math.tau, 17); craft.rope(w, [(0, .62*math.cos(a), 1.12+.62*math.sin(a)) for a in A], .045, P.trim, 'beam1', 6, tail=False)
    for a in np.arange(8)*math.pi/4: craft.member(w, (0, 0, 1.12), (0, .86*math.cos(a), 1.12+.86*math.sin(a)), .045, .045, P.trim, 'beam1', arris=.008, up=(1, 0, 0))
    craft.turned(w, (-.12, 0, 1.12), (1, 0, 0), [(0, .05), (.02, .11), (.22, .11), (.26, .04)], BR, 'worn', 9); [timber(w, (x, 0, 0), (x, 0, 1.2), .16, .24, P.trim, seed=2) for x in (.25, .85)]; craft.turned(w, (.1, 0, 1.12), (1, 0, 0), [(0, .06), (.8, .06)], P.trim, 'beam0', 8); w.solid((.4, 0, .7), (.9, .5, 1.4)); m.add(w, at)


def scene():
    S = Scene(1, 'freebooters-berth', shore=-3., slope=.06); S.pads += [(0, 0, 9, .1, 7), (-12, 0, 6, .0, 7), (12, 0, 6, .1, 6), (6, 19, 9, 1.35, 7)]; Sh, F_, L, U = ship()
    for k, m in Sh.items(): S.put(k, m, (0, 0, KEEL), 0, {'ShipAft': 'the after half of the great ship, her side opened for the hall', 'ShipFore': 'the fore half of her', 'ShipDeck': 'her main deck', 'Poop': "the poop over the captain's cabin", 'Forecastle': 'her forecastle and the veiled woman', 'Rig': 'her masts, yards, washing and masthead lamp'}[k], big=True)
    S.lit(F_, (0, 0, KEEL), id='ship-lamp'); S.put('Shores', cradle(L, P, (-11.5, -6.5, 4.2, 9.5), 0, sides=(-1, 1), foot=-1.2), (0, 0, KEEL), what='the shores that hold her upright')
    fz = KEEL+FLOOR; S.put('HallLeaf', leaf(P), (99, 0, 0), sig='DOOR'); S.rows.pop(); S.door('berth/hall', 'HallLeaf', (DOORX-.55, -WALL-.02, fz+.02), 0., 'ShipHall', "the hall's door in the ship's side")
    way = [(-24, 13.5, S.z(-24, 13.5)+.12), (-19.5, 2, fz), (-19.0, -6.6, fz), (13.6, -6.6, fz), (19, -2, fz), (21, 11, S.z(21, 11)+.12)]; S.put('Walk1', walk(P, way[:4], 2.4, 0, foot=lambda x, y: min(S.z(x, y), 0)-.8, gaps=((1, 26, 31.4), (1, 38.6, 41), (-1, 33, 35)), seed=3, water=0.), (0, 0, 0), what='the plank street along her side', big=True); S.put('Walk2', walk(P, way[3:], 2.4, 0, foot=lambda x, y: min(S.z(x, y), 0)-.8, seed=6, water=0.), (0, 0, 0), what='the plank street round her bow', big=True)
    a = Mesh(); hull.slab(a, sb(CUT[0], -5.45, CUT[1], -4.3), fz); cover.boards_over(a, sb(CUT[0]-.1, -5.42, CUT[1]+.1, -4.25), (1, 0), fz-.005, P.deck, .27, .055); [timber(a, (x, -5.5, fz-.15), (x, -4.2, fz-.15), .14, .18, P.trim) for x in (-3., -.8, 1.3)]; a.add(wares.cloth([(-3.6, -4.3, fz+3.5), (1.9, -4.3, fz+3.5), (2.0, -6.9, fz+2.62), (-3.7, -6.9, fz+2.62)], D, 'red', sag=.16, hem='swag', tie=F)); [works.pole(a, (x, -7.75, fz-.3), (x, -6.95, fz+2.7), .075, P.trim, seed=int(x+9)) for x in (-3.6, 1.9)]; nameboard(a, 4, (DOORX, -4.75, fz+3.18), (1, 0, 0), Z, (0, -1, 0), 2.3); [craft.rope(a, [(DOORX+q, -4.72, fz+3.3), (DOORX+q, -4.45, fz+3.75)], .012, F, sides=4) for q in (-.9, .9)]; S.put('HallPorch', a, (0, 0, 0), what="the sail and the threshold before the hall's door")
    lb, fb = wares.lantern('cage', 'bracket', FE, G, F, s=1.2); S.put('BerthBracket', lb, (-.5, -WALL-.03, fz+2.0)); S.lit(fb, S.rows[-1]['at'], id='door-lamp'); lp, fp = wares.lantern('cage', 'post', FE, G, F, P.trim, s=1.2, high=2.6)
    for i, (x, y, t) in enumerate(((-17.6, -7.9, .6), (6.2, -8.0, 1.57), (15.0, -6.7, 2.2), (-20.8, 5, 0), (20.6, 4.5, 3.1))): S.put('PostLamp', lp if not i else None, (x, y, fz-.02 if i < 3 else S.z(x, y)), t); S.lit(fp, S.rows[-1]['at'], t, f'post-{i}')
    st = steps(P, L.D-FLOOR, 1.25, .29); S.put('ShipStair', st, (2.05, -5.55+.0, fz), 0, 'the stair up to her deck'); top = 2.05+math.ceil((L.D-FLOOR)/.2)*.29; w = walk(P, [(top-.05, -5.55, KEEL+L.D), (top+1.25, -5.55, KEEL+L.D)], 1.3, 0, foot=-1., sides=(-1,), seed=4); w.add(walk(P, [(top+.62, -4.95, KEEL+L.D), (top+.62, -3.2, KEEL+L.D)], 1.15, 0, foot=KEEL+L.D-.3, rope=False)); 
    for s_ in (-1, 1): craft.rope(w, craft.sag((2.2, -5.55+s_*.66, fz+1.0), (top, -5.55+s_*.66, KEEL+L.D+1.), .12, 8), .02, F, sides=5); [works.pole(w, (x, -5.55+s_*.66, fz-.6+(x-2.05)/.29*.2*0), (x, -5.55+s_*.66, fz+(x-2.05)/.29*.2+1.05), .06, P.trim, seed=int(x)) for x in (2.2, 5.2, 8.4)]
    S.put('StairHead', w, (0, 0, 0), what='the landing at the head of the stair')
    rx, ry = 6., 19.; rz = 1.9; pl = Mesh(); A = sb(-5.6, -3.2, 5.6, 3.2); cover.boards_over(pl, A, (0, 1), 0, P.deck, .28, .06, seed=5); hull.dark(pl, P.deck, A, 0); hull.slab(pl, A, 0); [timber(pl, (-5.6, y, -.17), (5.6, y, -.17), .18, .22, P.trim, seed=2) for y in (-2.8, 0, 2.8)]; [works.pole(pl, (x, y, -1.8), (x, y, -.06), .14, P.trim, seed=int(x*2+y)) for x in (-5.2, -1.8, 1.8, 5.2) for y in (-2.8, 2.8)]; pl.add(ribhouse(P, 9.6, 5.3, 3.35, seed=4, bare=((-1, 3), (-1, 4), (-1, 5))), (0, 0, 0)); pl.add(counter(P, 2.6, name=1), (-2.4, 1.75, 0)); pl.add(steps(P, .62, 2.2), (0, -3.95, -.62), math.pi/2); lh, fh = wares.lantern('cage', 'rope', FE, G, F, s=1.25, drop=.5); [pl.add(lh, (x, 0, 3.25)) for x in (-2.4, 1.2)]
    S.put('RibHouse', pl, (rx, ry, rz), -.12, 'a stripped hull roofed with sails, where crews drink in the open', big=True); [S.lit(fh, np.array([rx, ry, rz])+spin(-.12) @ [x, 0, 3.25], id=f'rib-{i}') for i, x in enumerate((-2.4, 1.2))]
    S.put('Berthed', works.boat(6.2, 1.8, .7, TARW, 'smooth', F), (-9, -10.2, 0), .1, 'a crew boat alongside'); S.put('Berthed', None, (6.5, -10.0, 0), 3.0); S.put('BerthBollard', bollard(P), (-13.5, -8.15, fz)); [S.put('BerthBollard', None, (x, -8.15, fz)) for x in (-4.6, 3.6, 11.8)]
    c = Mesh(); craft.chain(c, craft.sag((-13.5, -8.15, fz+.5), (-4.6, -8.15, fz+.5), 1.0, 14), FE, 'bar', .20, .022); craft.chain(c, craft.sag((3.6, -8.15, fz+.5), (11.8, -8.15, fz+.5), .9, 14), FE, 'bar', .20, .022); e = (float(L.rake(L.H, 5.))-.3, -.7, KEEL+5.3); craft.rope(c, craft.sag(e, (24.4, -7.0, S.z(24.4, -7)+.6), .5, 12), .06, F, sides=6); S.put('Chains', c, (0, 0, 0), what='mooring chain, and her cable still down to her anchor'); S.put('BerthAnchor', anchor(P, 1.25), (26.4, -8.4, S.z(26.4, -8.4)-.2), 2.5)
    S.put('BerthCoil', cable_coil(P), (12.6, -5.7, fz)); S.put('BerthCoil', None, (-1.4, 14.8, S.z(-1.4, 14.8))); m = heron = Mesh(); timber(m, (0, 0, -.8), (0, 0, 1.2), .36, .36, P.trim, arris=.02); m.add(figurehead(P, 'veil'), (.25, 0, 1.75)); m.add(cords(P, 1.0, 8), (0, -.18, 1.05)); m.solid((0, 0, .8), (.5, .5, 2.2)); S.put('QuayWoman', m, (-15.2, 9.6), 2.4, 'a figurehead on the quay for the ships that sailed to Thras')
    R = S.space('RibYard', 'The rib house', 'the crews in port', 'a roof of old sails over two tables, open on the side that looks at the ship', (.2, 14.2, 11.8, 23.), (6.2, 14.6, 0.), 'inn'); hz = 1.9-R.out[3]+.005; q = lambda x, y: (x*math.cos(-.12)-y*math.sin(-.12), x*math.sin(-.12)+y*math.cos(-.12)+.4)
    R.set('table-1', 'round table', *q(.6, .4), 0, 'dice', 'table', z=hz); R.set('table-2', 'round table', *q(3.4, .3), 0, 'an argument about a chart', 'table', z=hz)
    for i, (x, y, a) in enumerate(((.6, 1.45, math.pi), (.6, -.65, 0), (3.4, 1.35, math.pi), (3.4, -.75, 0), (-2.6, .35, 0))): R.set(f's{i}', 'stool', *q(x, y), a-.12, "a deck-hand's", 'seat', z=hz)
    for i, (k, x, y, a, why) in enumerate((('stack of small casks', -4.6, 1.2, math.pi/2, 'rice-wine'), ('narrow barrel stand', -4.6, -.3, math.pi/2, 'rum'), ('stack of crates', 5.0, 1.4, -math.pi/2, 'bottles'))): R.set(f'g{i}', k, *q(x, y), a-.12, why, z=hz)
    R.goods('t1', 'kitchen', 'bottle|ale|coin', 'dice money and what it buys', on='table-1'); R.goods('t2', 'papers', 'chart|bottle|candle', 'a chart, held down with a bottle', on='table-2')
    R.zones[0]['hi'][2] = 3.4
    S.wood(7, (-42, 27, 42, 46), 34); S.wood(8, (-46, 12, -30, 27), 8); S.wood(9, (30, 14, 46, 27), 7); S.wracked(np.arange(-28, -20, 2.), .25, 5); S.put('BerthPots', crabpot(P), (-22.4, -4.6, KEEL+FLOOR) if 0 else (9.4, -5.6, KEEL+FLOOR), .3, 'crab pots'); S.put('BerthPots', None, (10.2, -5.5, KEEL+FLOOR), 1.7); S.put('BerthKeg', keg(P, .8, .3), (-15.6, -5.7, KEEL+FLOOR), 0); S.put('BerthKeg', None, (-14.9, -5.6, KEEL+FLOOR), 1.); S.put('BerthOars', oars(P, 4, 3.), (-8.3, -4.75, KEEL+FLOOR), 0, 'oars against her side')
    for i, (k, x, y, h) in enumerate((('tallpalm', -14, 24, 12), ('tree', 20, 27, 9), ('tallpalm', 27, 19, 14), ('banana', -4, 27, 6), ('palm', -23, 19, 2.4), ('leafy', 14.5, 16, 1.8), ('shrub', -9, 17, 1.6), ('fern', -1, 12.4, 1.0), ('tree', -29, 24, 10), ('fern', 14, 12, 1.1), ('leafy', -17, 19, 1.5), ('tallpalm', 9, 31, 13))): S.plant(f'plant-{i}', k, x, y, h)
    return S


def inlight(m, P, L, x, z, s, w=.62, h=.52):
    """A port or a side light as the room sees it: a pane set deep, its frame on the lining."""
    n = L.normal(x, z, s); v = craft.unit(np.cross(n, (1, 0, 0))); v = v if v[2] > 0 else -v; pane(m, P, L.skin(x, z, s, -.105), (1, 0, 0), v, -n, w, h)


def rooms():
    L = lines(); m = Mesh(); pt = [(x, q, *port(L, PD, x, PQ, q)[1:]) for x in PORTS for q in (-1, 1)]; H = [Hole(-1, *CUT), *(q[2] for q in pt)]; TOP = L.D-.06; m.add(inside(L, P, X0, X1, FLOOR-.25, TOP, H, st=O, strake=.33, step=2.4, seed=2, solid=False)); hull.solids(m, L, X0, X1, whole=False, holes=H, rail=False, inn=.35, upto=TOP, low=FLOOR); opened(L, m, True)
    for x, q, _, c_ in pt: inlight(m, PD, L, x, float(L.z(x, PQ)), q)
    for e in (CUT[0]+.05, CUT[1]-.05): [plank(m, (e, -WALL+.05, z), (e, -float(L.half(e, z))+.02, z), .06, .335, O, seed=int(z*9)) for z in np.arange(FLOOR-.1, 4.3, .335)]
    plank(m, (CUT[0], -4.0, 4.12), (CUT[1], -4.0, 4.12), .75, .06, O, seed=3)
    fl = hull.deck(m, L, O, FLOOR, X0, X1, off=.10, wide=.31, seed=3, under=False); hull.ceiling(m, L, O, TOP, X0, X1, [sb(3.9, -.75, 5.4, .75)], wide=.31, seed=5); hull.ceiling(m, L, O, CABIN-.07, X0, BK+1.7, wide=.31, seed=8, solid=False) if 0 else None
    hull.beams(m, L, P.trim, TOP-.02, [x for x in np.arange(-14.4, 10.5, 2.4)], .24, .28, holes=[Hole(1, 3.9, 5.4, 0, 9)]); hull.deck(m, L, O, CABIN, X0, BK, off=.10, wide=.30, seed=6); bal = hull.outline(L, BK-.05, BK+1.7, CABIN, .10).difference(sb(BK+1.2, 1.75, 9, 3.05)); cover.boards_over(m, bal, (0, 1), CABIN, O, .3, .06); hull.dark(m, O, bal, CABIN); hull.slab(m, bal, CABIN); hull.beams(m, L, P.trim, CABIN-.08, [-14.2, -12, -9.6, BK, BK+1.6], .22, .24)
    hull.face(m, L, O, X1, FLOOR-.2, TOP, -1, both=False, rim=.18); _, _, rows = stern(L, P, LIGHTS, ROWS_, lamp=0, name=None, crown=False); hull.face(m, L, O, X0-.03, FLOOR-.2, TOP, 1, [(y-w/2, y+w/2, z-h/2, z+h/2) for y, z, w, h in rows], both=False, upright=False, rim=.18); [pane(m, PD, (float(L.rake(X0, z))+.0, y, z), (0, 1, 0), Z, (1, 0, 0), w, h) for y, z, w, h in rows]
    hull.face(m, L, O, BK, CABIN, TOP, 1, [(-2.55, -1.40, CABIN, CABIN+1.98), (.1, 1.2, CABIN+.85, CABIN+1.6)], rim=.16, seed=3); frame(m, P, (BK, -1.975, CABIN), math.pi/2, h=1.95, w=1.12, deep=.2, sill=False); pane(m, P, (BK+.05, .65, CABIN+1.22), (0, 1, 0), Z, (1, 0, 0), 1.1, .75)
    for a, b in ((-3.35, -.65), (.65, 3.35)): bb = bars(P, b-a, CABIN-FLOOR-.32); m.add(bb, (BK+.05, a, FLOOR), math.pi/2)
    for y in (-.70, .70): m.add(post(P, CABIN-FLOOR-.2, .24), (BK+.05, y, FLOOR))
    y0 = np.arange(-3.6, 1.7, .5); [craft.turned(m, (BK+1.62, y, CABIN), Z, [(0, .04), (.1, .05), (.4, .03), (.78, .05), (.88, .035)], P.trim, 'beam1', 6) for y in y0]; timber(m, (BK+1.62, -3.7, CABIN+.92), (BK+1.62, 1.72, CABIN+.92), .10, .10, P.trim); m.solid((BK+1.62, -1., CABIN+.5), (.1, 5.4, 1.)); timber(m, (BK+1.2, 1.72, CABIN+.92), (BK+1.62, 1.72, CABIN+.92), .09, .09, P.trim); m.solid((BK+1.41, 1.72, CABIN+.5), (.42, .1, 1.))
    st = steps(P, CABIN-FLOOR, 1.3, .30); m.add(st, (BK+1.2+math.ceil((CABIN-FLOOR)/.2)*.30, 2.40, FLOOR), math.pi); m.add(mast(P, TOP-FLOOR+.3, .36, 0, top=False), (3., 0, FLOOR)); [m.add(post(P, TOP-FLOOR-.3, .28), (x, 0, FLOOR)) for x in (-5.0, 8.2)]
    m.shade(lambda P_, N_: np.where(((P_[:, 0] < BK-.02) & (P_[:, 2] > CABIN+.03) & (P_[:, 2] < CABIN+1.02) & (np.abs(P_[:, 1]) > 1.9))[:, None], np.array([.50, .95, .92]), 1.)); main_, rest = split(m, [-7.0, 1.8]); R = Room('ShipHall', 'freebooters-berth', 'The hall in the ship', "a freebooters' hall in a ship's hold: drink and berths forward, a fence behind bars under the poop, the captain of the port above him", 'the captain of the port', 'inn', 'freebooters of every people'); R.floor = z = FLOOR
    for i, q in enumerate([main_, *rest]): R.put(f'Hall{i+1}', q, big=True, kind='hall')
    R.door('berth/hall/in', 'HallLeaf', (DOORX-.55, -WALL, z+.02), 0., 'berth/hall', 'out to the plank street', inn=1.4, floor=z); g = lambda x, h: float(L.half(x, z+h))-.36
    back = lambda x, h: float(L.half(x, z+h))-.12; R.put('Bar', keg_counter(P, 3.4, .66, 1.02, name=0), (5.2, 2.35, z)); R.spot('bar', 'top', (5.2, 2.0, z+1.02), 0, (3.2, .6, .7), True); R.shelves('BackShelf', P, back, 3.6, 6.0, (.62, 1.04, 1.46, 1.90), 1, z, (('crock|glazed pot|bucket|crock', 'what the kitchen wants'), ('greef|ale|bog brew|ale', 'what the house pours'), ('bottle|wedl cyrodilic brandy|food wine alto|bottle', 'what the ship-masters drink'), ('horn|skull|bottle|beaker', 'what crews paid with')), 'for sale'); R.put('HallStove', stove(P, TOP-FLOOR-.35), (.6, g(.6, .8), z)); R.spot('stove', 'hearth', (.6, g(.6, .8)-.4, z), 0, (1.25, .95, 1.2), True); R.fire('stove', 'cook', (.6, g(.6, .8)-.34, z+.42), width=.55, light_at=r3((.6, g(.6, .8)-1.0, z+.6)))
    for i, x in enumerate((4.3, 6.6, 8.9)): R.put('Berth', bunk(P, 2.05, .88, over=1.50, seed=i) if not i else None, (x, -g(x, 1.4)-.04, z), math.pi+(.05*i-.0 if i else 0)*-1); R.spot(f'berth-{i}', 'berth', (x, -g(x, 1.4)+.4, z), math.pi, (2.05, .9, 1.95), True)
    for i, (x, y, a) in enumerate(((6.9, .6, .5), (8.6, .4, -.3))): R.put('SeaHammock', hammock(P, (-1.08, 0, 0), (1.08, 0, 0), .5, .8) if not i else None, (6.0+2.4*i, .5-1.1*i, TOP-.24), 0)
    R.put('CableIn', cable_coil(P, .95, 4, 5, .065), (9.4, 1.5, z)); c = Mesh(); craft.rope(c, craft.smooth_path([(9.4, .9, z+.5), (9.9, .5, z+1.9), (X1-.08, .1, 4.9)], .3), .065, F, sides=6); c.add(irons(P, .1, 0) if 0 else Mesh()); R.put('CableUp', c); R.put('HallCords', cords(P, 1.8, 13, 3), (X1-.12, -.2, z+3.3), -math.pi/2); R.put('HallWoman', figurehead(P, 'veil', .85), (X1-.55, -1.35, z+.75), math.pi) if 0 else None
    lm, lf = wares.lantern('cage', 'rope', FE, G, F, s=1.6, drop=.95)
    for i, (x, y) in enumerate(((-1.2, -.4), (3.4, -2.0), (6.2, .4), (-5.0, .2))): R.put('HallLamp', lm if not i else None, (x, y, TOP-.3)); R.lit(lf, (x, y, TOP-.3), id=f'lamp-{i}')
    lc, lg = wares.lantern('box', 'rope', FE, G, F, s=1.2, drop=.35)
    for i, (x, y, h) in enumerate(((-11., 0, TOP-.3), (-9.4, .2, CABIN-.33), (-13., -.2, CABIN-.33))): R.put('CabinLamp', lc if not i else None, (x, y, h)); R.lit(lg, (x, y, h), id=f'cabin-lamp-{i}')
    C = CABIN; R.put('CaptainTable', chart_table(P, 2.0, 1.0), (-11.3, -.1, C), math.pi/2); R.spot('charts', 'top', (-11.3, -.1, C+.86), math.pi/2, (1.9, .9, .6), True); R.put('SternSeat', locker(P, 3.4, .50, .46), (-14.72, 0, C), math.pi/2+math.pi); R.spot('sternseat', 'top', (-14.45, 0, C+.46), -math.pi/2, (3.2, .42, .5), True); h = lambda x, q: float(L.half(x, C+q))-.36
    R.put('CaptainBunk', bunk(P, 2.05, 1.05, .56, seed=9), (-12.9, h(-12.9, .8)-.05, C)); R.spot('cbunk', 'berth', (-12.9, h(-12.9, .8)-.55, C), 0, (2.05, 1.05, 1.1), True); cb = lambda x, q: float(L.half(x, C+q))-.12; R.shelves('CabinShelf', P, cb, -10.8, -8.4, (.92, 1.30), 1, C, (('book|book|certificate|book|chart', 'logs of ships that are not here'), ('horn|shell|skull|bottle|ewer', 'taken, given, won')), gap=.34); R.put('CabinRack', armrack(P, 1.5, 5), (-10.0, -h(-10., 1.2)-.02, C), math.pi); R.spot('crack', 'top', (-10.0, -h(-10., 1.2)+.13, C+.74), math.pi, (1.4, .2, .9), True)
    R.put('FenceCounter', counter(P, 1.9, .56, name=7), (-8.35, -1.75, z), math.pi/2); R.spot('fence', 'top', (-8.07, -1.75, z+1.02), math.pi/2, (1.8, .5, .6), True)
    for i, (x0, x1, s_) in enumerate(((-10.8, -8.4, 1), (-14.4, -12.0, 1), (-14.4, -12.0, -1))): R.shelves(f'FenceShelf{i}', P, back, x0, x1, (.50, .92, 1.34), s_, z, ((('moon sugar|resin|crock|moon sugar', 'contraband under honest things'), ('horn|boot|kettle|ewer', 'honest things'), ('dish|glazed bowl|candle|beaker', 'off a table that had a crest')), (('clothes|boot|clothes|hat', 'off three ships'), ('ewer|dish|lantern|kettle', 'brass and pewter'), ('axe|iron dagger|hammer', 'edges')), (('ingot iron|torch|ingot iron|leather', 'the plain trade'), ('lockpick|hinge|nail|chisel', 'small iron'), ('drum|lute|flute|book', 'what sailors pawn')))[i], 'for sale', gap=.34, seed=i)
    R.zone('A', (-5.4, -3.5, z), (10.4, 3.5, TOP-.3), 4.3); R.zone('F', (-15., -2.9, z), (BK, 2.9, C-.35), 2.1); R.zone('B', (-15., -3.7, C), (BK, 3.7, TOP-.3), 1.9)
    for i, (x, y) in enumerate(((-3.0, -.2), (1.05, .05))): R.lay(f'board-{i}', ('long table', 'narrow table')[i], x, y, -i*math.pi/2, 'crews eat here by ship, and move when the ship-masters come', 'table')
    n = 0
    for x, y, a in ((-3.7, .84, math.pi), (-2.2, .84, math.pi), (-3.7, -1.26, 0), (-2.3, -1.26, 0), (.42, .55, -math.pi/2), (.42, -.55, -math.pi/2), (1.68, -.2, math.pi/2), (-1.05, .1, math.pi/2)): R.lay(f'seat-{n}', 'stool', x, y, a, "a deck-hand's", 'seat'); n += 1
    for x in (4.2, 5.4, 6.6): R.lay(f'seat-{n}', 'high stool', x, 1.25, 0, 'at the bar', 'seat'); n += 1
    for i, (k, x, y, a, q, why) in enumerate((('narrow barrel stand', 8.0, 1.9, 0, z, 'rum'), ('narrow barrel stand', -1.2, 2.85, 0, z, 'greef from Morrowind'), ('stack of small casks', 2.6, 2.55, 0, z, 'rice-wine'), ('stack of crates', -4.3, -2.95, math.pi, z, "a master's private stock"), ('rope coil', 8.2, -1.0, 0, z, 'a spare warp'), ('tied sack', 9.6, -.6, .4, z, 'rice'), ('tied sack', 9.5, .1, 1.4, z, 'rice'), ('murk jar', -.55, 2.6, 0, z, 'sap'), ('short firewood', 1.55, 2.65, 0, z, 'broken casks for the stove'), ('net basket', 9.8, -1.3, 0, z, 'floats'), ('deep basket', 9.4, -2.1, 0, z, 'washing'), ('lidded basket', 3.0, 1.6, .4, z, 'bread'),
        ('stack of crates', -10.9, -2.35, math.pi, z, 'sold on, not yet fetched'), ('stack of small casks', -14.3, .1, math.pi/2, z, 'untaxed wine'), ('tied sack', -9.2, 1.9, .5, z, 'moon sugar under rice'), ('crate', -9.4, 1.3, .1, z, 'sap in wax'), ('lidded basket', -9.8, .8, 0, z, 'other people\'s silver'), ('rope coil', -13.0, .6, 0, z, 'cut from a prize'))): R.lay(f'g{i}', k, x, y, a, why, z=q, slack=0.)
    R.lay('fencechest', 'household chest', -12.4, 0, math.pi/2, "the fence's float; he wears the key", 'container', contents='stock', lock=4); R.lay('fencestool', 'stool', -9.05, -1.75, -math.pi/2, 'the fence', 'seat'); R.lay('capchair', 'armchair', -12.35, -.1, -math.pi/2, "the captain's, looking down the cabin at the door", 'seat', z=C); R.lay('guest', 'stool', -10.3, -.1, math.pi/2, 'whoever is asked to sit', 'seat', z=C); R.lay('capchest', 'fine chest', -8.4, 2.3, 0, 'mooring fees, and a letter of marque nobody has dated', 'container', z=C, contents='household', lock=4); R.lay('scrolls', 'scroll chest', -14.0, -2.4, math.pi/2, 'charts of the lake', z=C); R.lay('caprug', 'woven rug', -9.3, -.3, math.pi/2, 'from a prize', 'dressing', z=C)
    [R.it(f'o{i}', k, 'dressing', why, over='zone:A', where=[round((x+5.4)/15.8, 3), round((y+3.5)/7, 3)], foot=2.3) for i, (k, x, y, why) in enumerate((('hanging fish', 6.9, 2.4, 'smoked eel'), ('hanging basket', -1.9, -2.2, 'onions'), ('wind chimes', .4, -2.6, 'they sound when the door opens')))]
    R.goods('bar-goods', 'kitchen', 'ale|bottle|dish|bread|food wine alto', 'cups half drunk, bread', on='bar', amount='full'); R.goods('t0', 'kitchen', 'murkmire stew|bread|bowl|bottle', 'fish stew, and a wager in coins', on='board-0'); R.goods('t1', 'kitchen', 'coin|bottle|ale|cheese', 'a game stopped by a quarrel', on='board-1'); R.goods('chart-goods', 'papers', 'chart|ink|pen|candle|coin', 'the lake, drawn six times, no two alike', on='charts', amount='full'); R.goods('crack-goods', 'tools', 'iron dagger|blade|axe', 'blades given up at the door', on='crack'); R.goods('seat-goods', 'household', 'cushion|lute|certificate', 'a lute with two strings', on='sternseat', amount='few'); R.goods('fence-goods', 'for sale', 'gem garnet|coin|lockpick|ingot silver', 'what came in this morning', on='fence')
    b = Mesh(); [nameboard(b, i, (BK+.12, y, zz), (0, 1, 0), Z, (1, 0, 0), w) for i, y, zz, w in ((1, 2.3, CABIN+1.35, 1.7), (2, -.55, CABIN+1.86, 1.4), (5, 2.35, CABIN+.95, 1.5))]; [nameboard(b, i, (x, -WALL+.06, FLOOR+zz), (-1, 0, 0), Z, (0, 1, 0), w) for i, x, zz, w in ((3, -1.65, 2.25, 1.9), (6, .35, 2.52, 1.6))]; [nameboard(b, i, (X1-.10, y, z+zz), (0, -1, 0), Z, (-1, 0, 0), w) for i, y, zz, w in ((7, 1.6, 2.7, 1.8), (2, 2.0, 2.25, 1.5), (4, -2.0, 2.6, 1.8))]; R.put('PrizeNames', b)
    b = Mesh(); [b.add(curtain(P, (-14.42, y0, C+1.86), (-14.42, y1, C+1.86), 1.2, 'red', 0, int(y0*3+9))) for y0, y1 in ((-2.95, -2.30), (2.30, 2.95))]; b.add(curtain(P, (-13.95, h(-12.9, .8)-1.22, C+1.9), (-11.85, h(-12.9, .8)-1.22, C+1.9), 1.78, 'red', .45, 4, up=.10)); panels(b, L, P, -14.4, BK, C+.10, C+.82); b.add(garland(P, (-14.3, -2.9, TOP-.35), (-14.3, 2.9, TOP-.35), .25, 12, 6)); b.add(cords(P, .9, 7, 4), (-8.6, -float(L.half(-8.6, C+1.6))+.38, C+1.75), math.pi); b.hulls = []; [R.put(f'CabinCloths{i}', q_) for i, q_ in enumerate((lambda a, c: [a, *c])(*split(b, [-11.5])))]
    b = Mesh(); [b.add(wares.cloth([(x0, 2.6, TOP-.36), (x1, 2.6, TOP-.36), (x1, -2.6, TOP-.36), (x0, -2.6, TOP-.36)], D, row, sag=.75, hem='roll', tie=F, seed=i)) for i, (x0, x1, row) in enumerate(((-4.6, -2.7, 'red'), (.3, 2.1, 'tarred'), (6.0, 8.0, 'red')))]; [b.add(curtain(P, (x-1.0, -g(x, 1.4)+1.02, z+2.25), (x+1.0, -g(x, 1.4)+1.02, z+2.25), 1.85, row, op, i+2, up=.5)) for i, (x, row, op) in enumerate(((4.3, 'red', .55), (6.6, 'red', .30), (8.9, 'canvas', .62)))]; b.add(pegs(P, 2.2, ('coat', 'coil', 'bag', 'coat', 'lead'), .0, 3), (-3.6, back(-3.6, 1.9)-.17, z+1.9)); b.add(pegs(P, 2.2, ('net', 'floats', 'coil', 'net'), .0, 5), (-1.0, back(-1.0, 1.9)-.17, z+1.9)); b.add(grating(P, 1.5, 1.2), (-.6, -1.9, z)); b.add(cushion(P, .55, .42), (-14.45, -1.1, C+.46), 1.5); b.add(cushion(P, .55, .42, row='tarred'), (-14.45, 1.2, C+.46), 1.7); b.add(garland(P, (-5.3, -2.9, TOP-.5), (.2, -3.4, TOP-.7), .6, 11, 4)); b.add(garland(P, (3.4, 3.2, TOP-.5), (9.4, 2.8, TOP-.5), .6, 11, 5)); b.hulls = []; [R.put(f'HallCloths{i}', q_) for i, q_ in enumerate((lambda a, c: [a, *c])(*split(b, [-1.4, 3.2, 6.6])))]
    R.lay('hall-mat', 'rush rug', 2.0, -2.35, 0, 'to wipe feet on, and nobody does', 'dressing'); R.lay('bar-mat', 'rush rug', 7.6, -.9, math.pi/2, 'before the berths', 'dressing')
    R.fill('A', [('tied sack', 'meal'), ('rope coil', 'a spare line'), ('crate', 'not yet opened'), ('wide jar', 'pickled fish'), ('lidded basket', 'clothes'), ('deep basket', 'reed'), ('small crate', 'odds from a wreck'), ('tall jar', 'water')], [(-.6, 1.6, 1.7), (-3., 2.2, 1.0), (-2.3, 2.4, 1.2), (1.1, .45, 1.9), (-3., .1, 2.1)])
    R.fill('B', [('scroll chest', 'letters of marque'), ('small crate', 'glasses, packed'), ('lidded basket', 'linen'), ('stack of small casks', 'his own wine')], [(BK-.7, -1.97, 1.3)])
    R.fill('F', [('crate', 'a clock that does not go'), ('tied sack', 'cloves'), ('wide jar', 'sap')], [(BK-.6, 0, 1.4), (-9.3, -1.5, 1.), (-12.4, -.9, 1.)])
    R.free('mid', 'zone:A', 'room to stand, dance and fight'); [R.free(f'w{q}{w}', f'zone:{q}', "her ribs, and what is built along them", w) for q in 'AFB' for w in 'nesw']
    R.day('grate', (4.65, 0, 5.4), 5.5, .9); R.day('side', (-1.6, -3.0, 2.8), 4., .6); R.day('stern', (-14.0, 0, C+1.1), 5., .9); R.day('stern-low', (-14., 0, z+1.2), 3.6, .4)
    R.people = [dict(who='the hall-keeper', at='bar', side='back', does='pours'), dict(who='the fence', at='fence', side='back', does='buys and sells'), dict(who='the captain of the port', at='charts', side='back', does='takes mooring fees')]; R.gives = dict(gives=[dict(kind='shop', what='the bar: fish stew, rice-wine and greef'), dict(kind='shop', what='the fence: contraband, sap; he buys stolen goods'), dict(kind='bed', what='a berth for the night'), dict(kind='treasure', what="the captain's chest")], use='inn', open='day and night'); R.serves = []
    for i, (x, w, k_, it_, why) in enumerate(() if 1 else ((-3.2, 2.4, 'stores', 'crock|jar' if 0 else 'crock|basket|bucket', 'stores for whoever sails next'), )): R.goods(f'run-{i}', k_, it_, why, wide=w, against='n', in_='zone:A', along=.17)
    R.views = {}


def split(m, cuts):
    """One long room as lengths, so that no model is drawn whole for a corner of it. Triangles go by their middles, solids by theirs."""
    E = [-99, *cuts, 99]; out = [Mesh() for _ in E[1:]]
    for k, rows in m.parts.items():
        for P_, U_, C_, N_ in rows:
            i = np.digitize(P_[..., 0].mean(1), cuts)
            for j in range(len(out)):
                w = i == j
                if w.any(): out[j]._put(k, P_[w], U_[w], C_[w], N_[w])
    for b in m.boxes: out[int(np.digitize(b[0], cuts))].boxes.append(b)
    for h in m.hulls: out[int(np.digitize(np.mean(h[:, 0]), cuts))].hulls.append(h)
    return out[0], out[1:]

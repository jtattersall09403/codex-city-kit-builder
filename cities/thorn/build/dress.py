"""Dress every open space of Thorn from ../dress.json. Each set is offered to the free ground found on the drawn triangles: a wall at its back,
level paving under it, nothing in its volume, and a way left past it. Doors, stairs, channels, stall fronts and every named spot stay clear.

Our own wares (wares.py) become one mesh a half cell, all on one sheet. The game's own things are written as rows for its outdoor code.
"""
import json, math, time
from collections import Counter
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import shape, Point, Polygon, LineString
import plan, uses, wares as W, streets
from plan import district, rnd
from lite import faces
from lite.mesh import Mesh

BOOK = json.loads((Path(__file__).resolve().parents[1]/'dress.json').read_text()); [BOOK['spaces'].pop(k, None) for k in plan.AWAY_SPACES]
CARTS = {'FortRoad', 'Coldbrine', 'WaterGate', 'GrainBend', 'Market', 'WeighYard', 'SaltCourt', 'TollArch', 'Arrival', 'ShipQuay', 'Bridge', 'WagonRest'}


# The game's own pieces that stand on the ground: only their size is known here (kits/core/furnish/table.json), so the ground is kept for them.
HELD = {k: [v['size'][0], v['size'][1]+.16, v['size'][2]] for k, v in json.loads((Path(__file__).resolve().parents[3]/'kits/core/furnish/table.json').read_text())['pieces'].items() if k in ('bench', 'back bench', 'small table', 'store barrel', 'tall jar', 'wide basket', 'deep basket', 'firewood', 'fish frame', 'hide frame', 'leaf tray', 'grindstone', 'fish basket', 'net basket')}
HELD['small table'] = [HELD['small table'][0], HELD['small table'][1]+.55, HELD['small table'][2]]          # with its stool before it


def hash_(k): import zlib; return zlib.crc32(k.encode())
def pick(r, a): return a[int(r.integers(len(a)))]


def group(name, r):
    """One set: (its things as (mesh, along, out from the wall, turn), how wide, how deep, how high). A thing's own front looks away from the wall."""
    s = lambda: int(r.integers(999)); f = lambda a, b: float(r.uniform(a, b)); T = []; w = 0.
    def row(ms, gap=.06, y=None):
        nonlocal w
        for m in ms: lo, hi = m.bounds(); T.append((m, w-lo[0], (y if y is not None else hi[1]+f(.02, .07)), f(-.12, .12))); w += hi[0]-lo[0]+gap
    if name in HELD: w, d, h = HELD[name]; return [], w+.04, d+.04, h
    if name == 'jars':
        n = int(r.integers(2, 4)); k_ = int(r.integers(5)); row([_jar(r) for _ in range(n)]); T = [(m, x, y+(f(.16, .34) if i % 2 else 0), f(-3, 3)) for i, (m, x, y, a) in enumerate(T)]          # a group stands as it was set down, never in a line
        if k_ == 0: row([W.nest(s())])
        elif k_ == 1: T.append((W.fallen(pick(r, ['sea', 'earth']), f(.56, .7), f(.19, .23), s()), w*.5, .98, f(-.7, .7)))
        elif k_ == 2: row([W.pail(s())])
        elif k_ == 3: row([W.crate(.56, .44, .38, None, s())])
    elif name == 'pots': row([W.jar('sea', .95, .30, s()), W.jar('earth', .78, .26, s(), True), W.jar('earth', .9, .28, s())]); T += [(W.jar(k, h, h*.35, s()), x, .82, 0) for k, h, x in (('sea', .70, .45), ('earth', .66, 1.1))]
    elif name == 'produce': row([W.crate(.7, .5, .42, None, s()), W.basket(None, .30, .42, True, s()), W.sack('rice', .52, .25, s())])
    elif name == 'sacks': row([W.sack(None, f(.56, .7), f(.22, .26), s()), W.sack(pick(r, ['rice', 'rice', 'saffron']), .5, .25, s()), W.sack(None, .6, .24, s())]); r.random() < .6 and T.append((W.laid(s()), w*.45, .74, f(-.3, .3)))
    elif name == 'sackpile': row([W.pile(3, s())]); T[0] = (T[0][0], .62, .42, math.pi/2+f(-.05, .05)); w = 1.3; row([W.sack('rice', .52, .25, s())])
    elif name == 'spices': row([W.sack(k, f(.48, .54), .24, s()) for k in ('saffron', 'madder', 'indigo')])
    elif name == 'shelf': row([W.steps([], 1.5, 3, s())]); T[0] = (T[0][0], T[0][1], .48, 0); row([W.jar('sea', .85, .28, s())])
    elif name == 'clothrack': row([W.rack('cloth', s(), f(1.8, 2.4), 1.8)], y=.42)
    elif name == 'rugs': row([W.rug(1.9, 1.0)], y=.55)
    elif name == 'bales': row([W.bale(s()), W.bale(s())]); T.append((_up(W.bale(s()), .44), .7, .36, f(-.2, .2)))
    elif name == 'crates': row([W.crate(fill=None, seed=s()), W.crate(.8, .56, .44, None, s())]); T.append((_up(W.crate(.58, .46, .38, None, s()), .48), .36, .31, f(-.2, .2)))
    elif name == 'casks': n = int(r.integers(2, 4)); row([W.barrel(f(.78, .92), f(.26, .30), s(), pick(r, [None, None, None, 'salt'])) for _ in range(n)]); r.random() < .5 and T.append((W.coil(.22), w*.5, .8, 0))
    elif name == 'cargo': row([W.crate(.8, .56, .5, None, s()), W.bale(s()), W.barrel(.86, .29, s())]); T += [(_up(W.crate(.6, .46, .4, None, s()), .52), .42, .33, f(-.2, .2)), (W.coil(.24), .5, .90, 0), (W.sack(None, .6, .24, s()), 1.2, .88, 0)]
    elif name == 'onejar':          # one thing by a door: often a jar, as often something else a household keeps there
        k_ = int(r.integers(9)); row([_jar(r)] if k_ < 2 else [_jar(r), W.pail(s())] if k_ == 2 else [W.nest(s())] if k_ == 3 else [W.rolls(s())] if k_ == 4 else [W.faggot(s())] if k_ == 5 else [W.tiles(s())] if k_ == 6 else [W.broom(s()), W.pail(s())] if k_ == 7 else [W.fallen('earth', .7, .23, s())])
    elif name == 'coil': row([W.coil(f(.24, .32))]); r.random() < .6 and row([W.coil(.2)])
    elif name == 'nets': row([W.netting(s())]); r.random() < .7 and row([W.basket(None, .25, .34, True, s())])
    elif name == 'salt': row([W.crate(fill='salt', seed=s()), W.barrel(.8, .28, s(), 'salt'), W.sack('salt', .5, .25, s())])
    elif name == 'coal': row([W.basket('coal', .32, .4, True, s()), W.barrel(.8, .29, s())])
    elif name == 'dye': k = pick(r, ['indigo', 'madder', 'saffron']); row([W.barrel(.62, .34, s(), k), W.rack('cloth', s(), 1.8, 1.8)]); T[1] = (*T[1][:2], .42, 0.); w += .0
    elif name == 'wash': row([W.rack('cloth', s(), 2.1, 1.75)], y=.42); row([W.basket(None, .27, .3, True, s()), W.barrel(.6, .30, s())])
    elif name == 'bowls': row([W.jar('earth', .72, .25, s(), True), W.jar('sea', .66, .23, s())])
    elif name == 'petalstray': row([W.jar('sea', .74, .25, s()), W.jar('earth', .66, .23, s(), True)])
    elif name == 'matwork': row([W.rug(1.5, .9)], y=.5); T.append((W.basket(None, .27, .34, True, s()), .3, .4, 0)); row([W.basket(None, .3, .42, True, s()), W.basket(None, .24, .3, True, s())])
    elif name == 'mill': row([W.millstone(), W.sack(None, .62, .24, s())])
    elif name in ('irontimber', 'quaytimber'): L = 2.0 if name == 'irontimber' else 2.9; row([W.timber(L, 5 if L < 2.5 else 9, s())])
    elif name == 'stoneblocks': row([_stones(s())])
    elif name == 'handcart': row([W.cart(pick(r, [('sack',), ('jar', 'sack'), ('sack', 'sack')]), s())]); m = T[0][0]; T[0] = (m, 1.35, .72, math.pi/2+f(-.06, .06)); w = 2.7
    elif name == 'jarcart': row([W.cart(('jar',), s())]); T[0] = (T[0][0], 1.35, .72, math.pi/2); w = 2.7
    else: raise KeyError(name)
    lo = np.min([_box(t)[0] for t in T], 0); hi = np.max([_box(t)[1] for t in T], 0); return [(m, x-lo[0], y-lo[1], a) for m, x, y, a in T], float(hi[0]-lo[0]), float(hi[1]-lo[1]), float(hi[2])


def _jar(r):
    """No two of a street's jars are alike: tall, squat or shouldered, glazed blue, painted red, or left in the bare clay."""
    h = float(r.uniform(.52, 1.10)); fat = float(r.uniform(.27, .43)); m = W.jar(('sea', 'sea', 'earth', 'earth')[int(r.integers(4))], h, min(h*fat, .34), int(r.integers(999)), r.random() < .4, float(r.uniform(.44, .66))); dye = ((1, 1, 1), (1, 1, 1), (.72, .80, .70), (1.12, .98, .80), (.66, .60, .56), (.86, 1.02, 1.08))[int(r.integers(6))]; m.parts['wares'] = [(P, U, C*np.array(dye), N) for P, U, C, N in m.parts['wares']]; return m


def _up(m, z): return Mesh().add(m, (0, 0, z))


def _stones(seed):
    """Dressed blocks from up the coast, on bearers, waiting for a buyer."""
    m = Mesh(); r = np.random.default_rng(seed); [W.slab(m, (x, 0, 0), (.1, .8, .08), 0, 'boards', .6) for x in (-.5, .5)]
    for i, (x, y, z) in enumerate(((-.42, -.02, .08), (.40, .02, .08), (-.02, .0, .47))): W.block(m, (x+r.uniform(-.03, .03), y, z), (.76, r.uniform(.58, .7), .38), r.uniform(-.05, .05), r.uniform(.85, 1.05), seed*7+i)
    m.solid((0, 0, .42), (1.6, .7, .84)); return m


def _box(t):
    m, x, y, a = t; lo, hi = m.bounds(); c, s = math.cos(a), math.sin(a); q = np.array([(u*c-v*s, -(u*s+v*c)) for u in (lo[0], hi[0]) for v in (lo[1], hi[1])]); return np.array([*(q.min(0)+[x, y]), lo[2]]), np.array([*(q.max(0)+[x, y]), hi[2]])


def stock(trade, r):
    """What a stall shows, in the stall's own frame: counter at y -1.1 and .81 high, seller behind it, shelf at the back, strings over the counter. Counter and shelf are bare: what lies on them is the game's own, so a player can take it."""
    m = Mesh(); s = lambda: int(r.integers(999)); C = .812; g = 1 if r.random() < .5 else -1; on = lambda q, x, y=-1.1, a=0., k=1.: m.add(q, (g*x, y, C), a, k); at = lambda q, x, y, a=0.: m.add(q, (g*x, y, 0), a)
    back = Mesh()          # what stands at the seller's back, solid by its own shape
    if trade == 'cloth': back.add(W.rack('cloth', s(), 1.9, 1.9), (-.6, .95, 0))
    elif trade == 'rope': [back.add(W.coil(q), (x, .9, 0)) for x, q in ((-1.3, .3), (-.68, .26), (-.05, .3))]; m.add(W.netting(s()), (1.35, -.3, 0))
    elif trade == 'stone': back.add(_stones(s()), (-.5, .8, 0))
    else: back.add(W.steps([], 1.9, 3, s()), (-.62, .86, 0))
    [at(q, x, y, a) for q, x, y, a in ((W.sack('rice', .5, .23, s()) if trade not in ('cloth', 'pots', 'relics', 'stone') else W.jar('sea', .8, .27, s()), 1.45, -.45, 0), (W.crate(.6, .46, .4, None, s()), -1.42, -.42, 1.5))]
    if trade in ('cloth', 'rope', 'stone'): lo, hi = (np.array(v) for v in Mesh.bounds(back)); m.hulls, m.boxes = [], []; m.solid((*(lo+hi)[:2]/2, hi[2]/2), (*(hi-lo)[:2], hi[2])); hs = m.boxes; m.add(back); m.hulls, m.boxes = [], hs[:1]
    else: m.hulls, m.boxes = [], []; m.add(back)
    [m.solid((g*x, -.45, h/2), (.5, .5, h)) for x, h in ((-1.42, .42), (1.45, .5 if trade not in ('cloth', 'pots', 'relics', 'stone') else .8))]; return m, g


class Ground:
    """The place as drawn, asked by rays."""
    def __init__(self, p, height):
        import scene; T, who = faces.world(p.pieces, p.refs, ()); self.mat = np.array([k.rstrip('-') for _, k in who]+['land']*len(scene.landmesh().merged()['land'][0])); T = np.concatenate([T, scene.landmesh().merged()['land'][0]]); self.solid(p); self.S = faces._scene(T); self.N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); self.N /= np.linalg.norm(self.N, axis=1)[:, None]+1e-9

    def solid(self, p):
        """What stops a body, as outlines with a foot and a top: it can stand wider than what is drawn."""
        A, Z = [], []
        for n, at, yaw, sc, _ in p.refs:
            if n.startswith('Pave') or n not in p.pieces: continue
            m = p.pieces[n]; k = np.broadcast_to(sc, 3); c, s = math.cos(yaw), math.sin(yaw); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
            for b in m.boxes:
                o = R @ (np.array(b[:3])*k)+at; e = np.array(b[3:6])*k/2; a = yaw+b[6]; u, v = np.array([math.cos(a), math.sin(a)])*e[0], np.array([-math.sin(a), math.cos(a)])*e[1]; A.append(Polygon([o[:2]-u-v, o[:2]+u-v, o[:2]+u+v, o[:2]-u+v])); Z.append((o[2]-e[2], o[2]+e[2]))
            for h in m.hulls: P = (np.asarray(h, float).reshape(-1, 3)*k) @ R.T+at; A.append(sh.MultiPoint(P[:, :2]).convex_hull); Z.append((P[:, 2].min(), P[:, 2].max()))
        self.solids = sh.STRtree(A); self.z = np.array(Z).reshape(-1, 2)

    def stopped(self, box, z, hi): i = self.solids.query(box, 'intersects'); return bool(((self.z[i, 0] < z+hi) & (self.z[i, 1] > z+.03)).any())

    def far(self, O, D, most=50.): O = np.asarray(O, 'f4').reshape(-1, 3).copy(); return np.minimum(self.S.run(O, np.broadcast_to(np.asarray(D, 'f4'), O.shape).copy(), query='DISTANCE'), most)
    def hit(self, O, D): O = np.asarray(O, 'f4').reshape(-1, 3).copy(); D = np.broadcast_to(np.asarray(D, 'f4'), O.shape).copy(); h = self.S.run(O, D); return h, np.where(h >= 0, self.S.run(O, D, query='DISTANCE'), 99.)


OPEN = {'field-hist': 1.2, 'FieldShelter': .3, 'QuestBerth': .3, 'SaltriceQueenDeck': .5, 'ShipQuay': .6, 'StoneQuay': .6, 'Arrival': .6, 'FortJetty': .3, 'PublicBerth': .3, 'Bridge': .3, 'GrainYard': .5, 'EastWalk': .4}          # how far in from its edge
SQUARE = {'NineCourt', 'ForgePass', 'Market', 'SaltCourt', 'WeighYard', 'GrainYard', 'ShipQuay', 'StoneQuay', 'Hearing', 'Cistern', 'FortYard'}; MATS = {'rugs', 'produce', 'sacks', 'bales', 'pots', 'spices', 'clothrack', 'crates', 'cargo', 'casks', 'sackpile', 'salt', 'handcart', 'stoneblocks', 'quaytimber', 'bench'}          # what sellers and porters set down away from a wall
WALLED = ('plaster', 'rubble', 'ashlar', 'wood', 'weave', 'worn')          # walls a peg can be driven into
RICH = {'Market', 'SaltCourt', 'Coldbrine', 'Cistern', 'GableRow', 'CourtEast', 'CourtWest', 'TempleWalk', 'StepsWest', 'StepsEast', 'BlueArcade', 'TollArch', 'Petitioners', 'BarrackWalk', 'Votive', 'PalaceReturn'}; ROUGH = {'HideYard', 'PuntLane', 'LowerPass', 'DockLane', 'DockSteps', 'ReedEnd', 'RushWalk', 'DryingLane', 'MillAlley', 'OldMill', 'ShipQuay', 'GrainYard', 'LowerRim', 'WeighYard', 'SaltSteps', 'GrainBend', 'Arrival'}; BARE = {'Hearing', 'ClaimsStair', 'ShrineCourt', 'NineCourt', 'FortYard', 'FortRoad', 'FortToll', 'FortJetty', 'FieldShelter', 'SaltriceQueenDeck', 'Bridge', 'field-hist'}          # carpets where cloth is sold and owned; rope, trays and ladders where people work; nothing on the great houses' and the temple's own fronts


def walls(g, k, C, r, lay, all_):
    """Hang something on the blank stretches of a street's walls: nothing over a door, a window, a break in the lime or another hanging."""
    if k in BARE: return 0
    kinds = ['carpet', 'carpet', 'drying', 'ropes', 'trays'] if k in RICH else ['ropes', 'trays', 'ladder', 'drying', 'ladder'] if k in ROUGH else ['drying', 'ladder', 'ropes', 'trays', 'carpet']; kinds = ['strands', 'ropes', 'strands', 'ladder', 'ropes'] if k == 'RopeLane' else ['hides', 'ropes', 'hides', 'drying', 'hides'] if k == 'HideYard' else kinds; done = []; most = max(2, min(7, round(len({(round(P[0]/2), round(P[1]/2)) for P, _ in C})/6)))
    for P, N in C:
        if len(done) >= most: break
        if any(np.hypot(*(P[:2]-q[:2])) < 4.2 for q in all_): continue
        kind = kinds[len(done) % len(kinds)]; s = int(r.integers(99)); w, h, base = dict(carpet=(1.25, 2.0, 1.15), ropes=(1.1, 1.0, 1.25), drying=(1.6, .75, 1.75), trays=(1.25, 1.4, 1.1), ladder=(.6, 3.4, 0.), strands=(3.2, .72, 1.2), hides=(1.5, 1.2, 1.15))[kind]; u = np.array([-N[1], N[0]]); X, Z = np.meshgrid(np.linspace(-w/2-.34, w/2+.34, 9), np.linspace(max(base-.1, .25), base+h+.1, max(7, round(h/.11)))); O = np.column_stack((P[:2]+u*X.ravel()[:, None]+N*1.3, P[2]+Z.ravel())); t, d = g.hit(O, (-N[0], -N[1], 0))
        if (t < 0).any() or not np.isin(g.mat[t], WALLED).all() or (g.mat[t] == 'worn').mean() > .15: continue
        f = np.polyfit(Z.ravel(), d, 1)          # a battered wall leans away: what hangs on it leans with it
        if np.abs(np.polyval(f, Z.ravel())-d).max() > .05 or not -.02 < f[0] < .35: continue
        m = dict(carpet=lambda: W.carpet(1.05+.05*(s % 5), 1.7+.06*(s % 5), s % 5), ropes=lambda: W.ropes(s), drying=lambda: W.drying(s), trays=lambda: W.trays(s), ladder=lambda: W.ladder(3.1+.1*(s % 4), s), strands=lambda: W.strands(s), hides=lambda: W.hides(s))[kind]()
        for n_, rows in m.parts.items(): m.parts[n_] = [(Q+np.stack([0*Q[..., 0], f[0]*Q[..., 2], 0*Q[..., 0]], -1), U, C_, N_) for Q, U, C_, N_ in rows]
        at = P[:2]+N*(1.3-np.polyval(f, base))
        if kind == 'ladder':          # it stands: both feet on one level, found under the feet and not under the walker
            F = np.array([[*(at+N*.42+u*x), P[2]+.6] for x in (-.25, .25)]); z = F[:, 2]-g.far(F, (0, 0, -1), 5.)
            if np.ptp(z) > .04 or abs(z[0]-P[2]) > .5: continue
            P = np.array([*P[:2], z.min()])
        lay(k, m, (*at, P[2]+base), math.atan2(N[1], N[0])+math.pi/2); done.append(P); all_.append(P)
    return len(done)


LOOSE = {'jars', 'pots', 'produce', 'sacks', 'petalstray', 'bowls', 'traywork', 'coal', 'casks', 'coil', 'nets', 'salt'}          # sets of single things, each standing on its own bit of a sloping street


def small(r):
    """One thing small enough for a tread: a pot, a pail, a basket."""
    k = int(r.integers(6)); s = int(r.integers(999)); h = float(r.uniform(.34, .52))
    return W.jar(('sea', 'earth')[k % 2], h, min(h*.36, .17), s, r.random() < .4) if k < 3 else W.pail(s) if k == 3 else W.basket(None, .16, .22, False, s) if k == 4 else W.jar('earth', .30, .14, s)


def treads(g, C, r, lay, k, most, clear, taken, way=.95):
    """On a stair a household sets its pots down one to a tread, along the wall, two or three together. Free places first: a whole foot of level stone, a wall at its back, room to pass."""
    got = []; seen = []
    for P, N in C:
        if len(got) >= most: break
        if any(math.dist(P[:2], q) < 2.6 for q in seen): continue
        u = np.array([-N[1], N[0]]); run = 0; seen.append(P[:2])
        for a in (0., .42, .84, 1.26):          # along the wall, tread by tread
            if run >= 3 or len(got) >= most: break
            m = small(r); lo, hi = m.bounds(); R = max(hi[0]-lo[0], hi[1]-lo[1])/2; e = np.array([*(P[:2]+u*a+N*1.2), P[2]]); back = g.far(np.array([[*e[:2], P[2]+h] for h in (.45, .8)]), (-N[0], -N[1], 0), 3.)
            if back.max()-back.min() > .12 or not .9 < back.min() < 1.6: continue
            c = e[:2]-N*(back.min()-R-.03); A = np.arange(8)*math.pi/4; B = np.r_[[c], c+R*np.stack([np.cos(A), np.sin(A)], 1), c+.6*R*np.stack([np.cos(A), np.sin(A)], 1)]; fl = P[2]+.9-g.far(np.column_stack((B, np.full(len(B), P[2]+.9))), (0, 0, -1), 3.); foot = Point(c).buffer(R+.03)
            if np.ptp(fl) > .015 or abs(fl[0]-P[2]) > .9 or clear.intersects(foot) or any(foot.intersects(q) for q in taken): continue
            if g.far(np.array([[*(c+N*(R+.02)), fl[0]+h] for h in (.35, 1.2)]), (N[0], N[1], 0), way+.3).min() < way: continue
            lay(k, m, (*c, float(fl[0])-.003), float(r.uniform(0, 6.28))); got.append(c); taken.append(foot); run += 1
    return len(got)


def slim(T):
    """The same set for a narrow lane: only what stands in its first row, and no more than two of them."""
    q = [t for t in T if _box(t)[0][1] < .3][:2]
    if not q or (len(q) == len(T)): return None, 0, 0, 0
    lo = np.min([_box(t)[0] for t in q], 0); hi = np.max([_box(t)[1] for t in q], 0); return [(m, x-lo[0], y-lo[1], a) for m, x, y, a in q], float(hi[0]-lo[0]), float(hi[1]-lo[1]), float(hi[2])


def find(g, spots, name, w, dp, hi, poly, clear, near, here, way, free):
    """The best free place for a set among these feet of walls: (how far from its like, centre, along, out, sampled feet, their heights, outline)."""
    best = None; tries = 0; room = poly.buffer(.35); sh.prepare(room); tol = .018 if name in HELD else .34 if name in LOOSE else .09 if w < 2 else .14
    for P, N in spots:
        if tries > 60 or (best and best[0] > 5): break
        u = np.array([-N[1], N[0]]); c = np.array([P[0], P[1]]); box = Polygon([c+u*a+N*b for a, b in ((-w/2-.05, 0), (w/2+.05, 0), (w/2+.05, dp+.1), (-w/2-.05, dp+.1))])
        if not room.contains(box) or clear.intersects(box) or (near.size and sh.distance(near, box).min() < .22): continue
        tries += 1; S = np.linspace(-w/2, w/2, max(3, int(w/.35)+1)); zz = P[2]
        if not free:
            O = np.array([[*(c+u*a+N*1.6), zz+h] for h in ((.14, .42, .7, .95) if name in HELD else (.14, .42)) for a in S]); back = 1.6-g.far(O, (-N[0], -N[1], 0), 3.).min()
            if back > .24 or back < -.1: continue
            c = c+N*(max(back, 0)+.03)
        X, Y = np.meshgrid(*((np.linspace(-w/2-.04, w/2+.04, max(6, int(w/.12))), np.linspace(-.02, dp+.04, max(6, int(dp/.12)))) if name in HELD else (S, np.linspace(.05, dp, max(3, int(dp/.2)+1))))); B = np.column_stack((c+X.ravel()[:, None]*u+Y.ravel()[:, None]*N, np.full(X.size, zz))); fl = zz+.5-g.far(B+[0, 0, .5], (0, 0, -1), 3.)
        if np.ptp(fl) > tol or abs(np.median(fl)-zz) > .25: continue
        if name in HELD and abs(np.median(fl)-fl.max()) > .02: continue
        if (g.far(np.column_stack((B[:, :2], fl+.06)), (0, 0, 1), hi+.1) < hi+.04).any(): continue
        if name in HELD and g.swing.intersects(Polygon([c+u*a+N*b for a, b in ((-w/2-.1, 0), (w/2+.1, 0), (w/2+.1, dp+1.), (-w/2-.1, dp+1.))])): continue          # whoever uses it stands clear of a door's leaf
        if name in HELD and g.stopped(Polygon([c+u*a+N*b for a, b in ((-w/2, 0), (w/2, 0), (w/2, dp+.5), (-w/2, dp+.5))]), float(np.median(fl)), hi): continue
        E = np.array([[*(c+u*a+N*(dp+.02)), zz+h] for h in (.35, 1.2) for a in S]); f = LineString([c+N*dp, c+N*(dp+way)]).buffer(w/2, cap_style='flat')
        if g.far(E, (N[0], N[1], 0), way+.2).min() < way or (near.size and sh.intersects(near, f).any()): continue
        far = min([np.hypot(*(np.array(q[:2])-c))*(1 if q[2] == name else 1.7) for q in here], default=6.)
        if best is None or far > best[0]: best = (far, c, u, N, B, fl, Polygon([c+u*a+N*b for a, b in ((-w/2, 0), (w/2, 0), (w/2, dp), (-w/2, dp))]))
    return best


def parted(items, most=5600):
    """Goods that stand together, cut into halves by where they stand until no part is over the limit for one model."""
    if sum(q[0].count for q in items) <= most or len(items) < 2: return [items]
    at = np.array([q[1][:2] for q in items], float); items = [items[i] for i in np.argsort(at[:, int(np.ptp(at, 0).argmax())], kind='stable')]; run = np.cumsum([q[0].count for q in items]); n = math.ceil(run[-1]/most); k = int(np.clip(np.searchsorted(run, run[-1]*(n//2)/n), 1, len(items)-1)); return parted(items[:k], most)+parted(items[k:], most)


def place(p, height, only=None):
    p.lamps = [(r[0], r[1], r[4], r[3]) for r in p.refs if 'Lamp' in r[0] or r[0] == 'FireBowl']; t0 = time.time(); g = Ground(p, height); d = district(); world = lambda q: list(map(float, q)); area = {}; out = []; count = Counter(); short = Counter(); lvl = lambda x, y: float(plan.street_level(x, y))
    for q in uses.grounds(world, height): area[q['id']] = (Polygon([v[:2] for v in q['outline']]).buffer(0), q['ground']/70)
    for k, s in d['spaces'].items(): area[k] = (shape(s['footprint']), None)
    g.swing = sh.union_all([Point(x[1][:2]).buffer(1.5) for x in p.refs if '|' in x[4]])          # and, below, each way in from the next street
    kept = [Point(-35.1, -54.4).buffer(6.2)]                                                     # what stays clear, as shapes: first the ritual pool, whose solid floor lies a hand under its water and is no paving
    for n, at, yaw, sc, own in p.refs:
        q = np.array(at[:2]); f = np.array([math.sin(yaw), -math.cos(yaw)])
        if '|' in own: kept.append(LineString([q, q+f*1.5]).buffer(.75, cap_style='flat'))
        elif n.startswith('Stall'): kept.append(LineString([q-f*2., q+f*3.]).buffer(2., cap_style='flat'))
        elif n.startswith(('FireBowl', 'LampPost', 'Well', 'Gangplank', 'FerryBench', 'Bench')): kept.append(Point(q).buffer(1.1))
    kept += [Point(v['metres'][:2]).buffer(.75 if v['kind'] != 'thing' else 1.1) for v in uses.spots(p, height, world, lambda a: a)]
    import scene
    kept += [LineString(q).buffer(.6) for q in scene.RILL if len(q) > 1]; F = uses.front(uses.CARD[1])[:2]; kept.append(Point(uses.CARD[0][:2]+F*4.2).buffer(2.7)); taken = []
    import draft; A_ = np.array(draft.ANCHOR)[:2]; lanes = {k_: sh.union_all([LineString([(np.array(v[:2])-A_)/70 for v in w['line']]).buffer(min(w['wide'], 3. if k_ in CARTS else 1.2)/2, cap_style='flat') for w in s.get('ways', [])] or [Polygon()]) for s in draft.spaces(p, plan.city()) for k_ in (s['id'],)}          # the ways people and carts take: nothing stands in one
    for s in uses.grounds(world, height):          # the mouth of a jetty or a gangway belongs to two spaces: 2 m of quay before it stay clear, whoever dresses the quay
        for w in s['ways']:
            q, e = np.array(w['line'][0][:2]), np.array(w['line'][1][:2]); kept.append(LineString([q-(e-q)/np.hypot(*(e-q))*2.5, q+(e-q)/np.hypot(*(e-q))*1.5]).buffer(.9, cap_style='flat'))
    g.swing = sh.union_all([g.swing]+[Point((np.array(w['line'][0][:2])-A_)/70).buffer(1.9) for s in draft.spaces(p, plan.city()) for w in s.get('ways', [])]); sh.prepare(g.swing)
    meshes = {}; hung_ = 0; pegs = []; trod = Counter()
    def lay(k, m, at, yaw): c = tuple(np.floor(np.array(at[:2])/29.257).astype(int)); meshes.setdefault(c, []).append((m, at, yaw))
    for k, row in BOOK['spaces'].items():
        if k not in area or (only and k not in only): continue
        r = rnd('dress', k); poly, flat = area[k]; poly = poly if poly.geom_type == 'Polygon' else max(sh.get_parts(poly), key=lambda q: q.area); stalls = [x for x in p.refs if x[0].startswith('Stall') and poly.buffer(1.).contains(Point(x[1][:2]))]; trades = row.get('stalls') or ['general']
        for i, x in enumerate(stalls):
            card = np.hypot(*(np.array(x[1][:2])-uses.CARD[0][:2])) < .5; food = np.hypot(*(np.array(x[1][:2])-uses.FOOD[0][:2])) < .5; tr = 'general' if card else 'cook' if food else trades[i % len(trades)]
            m, g_ = stock(tr, r); lay(k, m, x[1], x[2]); lo, hi = -1.5, 1.5; c_, s_ = math.cos(x[2]), math.sin(x[2]); q_ = np.array([g_*(lo+hi)/2, -1.1]); free = [float(x[1][0]+c_*q_[0]-s_*q_[1]), float(x[1][1]+s_*q_[0]+c_*q_[1]), float(x[1][2]+.812), float(x[2]), hi-lo, .7]; out.append(dict(space=k, id=f'{k}.stall{i+1}', set='stall:'+tr, holder='Ervyn Cardruhn' if card else 'the cook' if food else row['holder'], **({} if tr in ('cloth', 'rope', 'stone') else dict(tiers=[[float(x[1][0]+c_*-.62-s_*v), float(x[1][1]+s_*-.62+c_*v), float(x[1][2]+z_), float(x[2]), 1.8, .26] for v, z_ in ((.86, .49), (1.16, .73))])), at=x[1], yaw=x[2], size=[3.6, 3.0], free=free, goods=dict(BOOK['loose'][tr], on='counter', owner='Ervyn Cardruhn' if card else row['holder']))); count['stall'] += 1
        # every spot of wall in the space: from open ground, look round for something that stands upright
        x0, y0, x1, y1 = poly.bounds; n = int(np.clip(poly.area*3, 80, 1800)); Q = r.uniform((x0, y0), (x1, y1), (n*3, 2)); Q = Q[sh.contains_xy(poly, *Q.T)][:n]; z = np.array([lvl(*q) if flat is None else flat for q in Q]); z0 = z; z = z+1.5-g.far(np.column_stack((Q, z+1.5)), (0, 0, -1), 4.); real = np.abs(z-z0) < .45; Q, z = Q[real], z[real]; A = r.uniform(0, math.tau, len(Q)); C = []
        for turn_ in range(6):
            a = A+turn_*math.pi/3; D = np.stack([np.cos(a), np.sin(a), 0*a], 1); h, dist = g.hit(np.column_stack((Q, z+.3)), D); ok = (h >= 0) & (dist < 9); N = g.N[np.maximum(h, 0)]; N = np.where(((N*D).sum(1) > 0)[:, None], -N, N); ok &= np.abs(N[:, 2]) < .35; P = np.column_stack((Q, z))+D*dist[:, None]; C += [(P[i], N[i, :2]/np.hypot(*N[i, :2])) for i in np.nonzero(ok)[0]]
        C = [C[i] for i in r.permutation(len(C))]; way = 2.6 if k in CARTS else 1.25; edge = []; here = []; clear = sh.union_all([q for q in kept if q.distance(poly) < 3]+[lanes.get(k, Polygon())]); sh.prepare(clear)
        ring = poly.exterior; step = np.arange(0, ring.length, .5)                                      # where no wall serves: along the edge of the open ground, facing in
        if k in OPEN:
            e0 = sh.get_coordinates(sh.line_interpolate_point(ring, step)); e1 = sh.get_coordinates(sh.line_interpolate_point(ring, (step+.2) % ring.length)); s_ = 1 if ring.is_ccw else -1; v = (e1-e0)/(np.hypot(*(e1-e0).T)[:, None]+1e-9); nn = np.stack([-v[:, 1], v[:, 0]], 1)*s_; ee = e0+nn*OPEN[k]; zz = np.array([lvl(*q) if flat is None else flat for q in ee]); z0 = zz; zz = zz+1.5-g.far(np.column_stack((ee, zz+1.5)), (0, 0, -1), 4.); edge = [(np.array([*ee[i], zz[i]]), nn[i]) for i in r.permutation(len(ee)) if abs(zz[i]-z0[i]) < .45]
        hung_ += walls(g, k, C, np.random.default_rng(hash_(k)), lay, pegs)
        i = r.permutation(len(Q))[:400] if k in SQUARE else []; c0 = np.array(poly.centroid.coords[0]); mid = [(np.array([*Q[j], z[j]]), (c0-Q[j])/(np.hypot(*(c0-Q[j]))+1e-9)) for j in i]          # out on the square, facing its middle
        want = [w for q in row['built'] for w in [q.split('*')[0]]*int(q.split('*')[1])]; want += [w for q in row.get('pieces', []) for w in [q.split('*')[0]]*int(q.split('*')[1])]; want.sort(key=lambda w: {'handcart': 0, 'quaytimber': 0, 'stoneblocks': 0, 'jarcart': 0, 'clothrack': 1, 'fish frame': 0, 'wash': 1, 'dye': 1, 'hide frame': 0, 'shelf': 1, 'cargo': 2, 'bench': 0, 'back bench': 0, 'small table': 1, 'store barrel': 1}.get(w, 3))
        for j, name in enumerate(want):
            T, w, dp, hi = group(name, r); best = None; near = np.array([q for q in taken if q.distance(poly) < 5], object)
            for go, spots_ in enumerate((C, edge, mid if name in MATS else [], C)):                                                   # whole against a wall; whole at an open edge; out on the square; its front row only, against a wall
                if go == 3:
                    T, w, dp, hi = slim(T)
                    if T is None: break
                best = find(g, spots_, name, w, dp, hi, poly, clear, near, here, 1.25 if go == 2 else way, go in (1, 2))
                if best: break
            if best is None: short[f'{k}:{name}'] += 1; continue
            _, c, u, N, B, fl, box = best; yaw = math.atan2(N[1], N[0])+math.pi/2; here.append((*c, name)); taken.append(box); count[name] += 1
            for m, x, y, a in T:
                q = c+u*(x-w/2)*1.+N*y; i = int(np.argmin(np.hypot(*(B[:, :2]-q).T))); lay(k, m, (*q, float(fl[i])-.004), yaw+a)
            t_ = {'crates': (1.2, .33, .465, .7, .46), 'rugs': (.98, .5, .02, 1.5, .8), 'shelf': (.75, .16, .25, 1.4, .27), 'cargo': (1.22, .29, .445, .5, .4)}.get(name); free = None
            if t_ and (len(T) > 1 or name in ('rugs', 'shelf')): q = c+u*(t_[0]-w/2)+N*t_[1]; free = [*map(float, q), float(np.median(fl))+t_[2], float(yaw), t_[3], t_[4]]
            out.append(dict(space=k, id=f'{k}.{name}{j+1}', set=name, **({'free': free} if free else {}), **({'piece': name} if name in HELD else {}), holder=row['holder'], at=[*map(float, c+N*dp/2), float(np.median(fl))], yaw=yaw, size=[round(w, 2), round(dp, 2)]))
        lost = sum(v for q, v in short.items() if q.startswith(k+':'))
        if lost > 1 and k not in BARE: trod[k] = treads(g, C, np.random.default_rng(hash_(k)+7), lay, k, min(9, lost+2), clear, taken)
    print('on treads', dict(trod))
    for x in [x for x in p.refs if x[0] == 'PlantPot']: p.refs.remove(x); lay('', Mesh().add(p.pieces['PlantPot'], (0, 0, 0), 0., x[3]), x[1], x[2])          # the pots lie in the patch of goods round them
    print('hung on walls', hung_)
    size = {c: sum(q[0].count for q in v) for c, v in meshes.items()}
    for c in sorted(meshes, key=size.get):          # a patch with next to nothing on it joins its neighbour: one draw and one model fewer
        near = [q for q in meshes if q != c and max(abs(q[0]-c[0]), abs(q[1]-c[1])) == 1]
        if size[c] < 1600 and near: n = min(near, key=lambda q: (abs(q[0]-c[0])+abs(q[1]-c[1]), size[q])); meshes[n] += meshes.pop(c); size[n] += size[c]
    made = 0
    for c, v in meshes.items():
        for i, part in enumerate(parted(v)): m = Mesh(); [m.add(*q) for q in part]; made += 1; p.world(f'Dress_{c[0]}_{c[1]}'.replace('-', 'm')+(chr(96+i) if i else ''), m, 'dressing')
    p.dressing = out; print('dressed', len(out), 'sets', sum(q[0].count for v in meshes.values() for q in v), 'triangles in', made, 'pieces;', 'no room for', sum(short.values()), dict(short), round(time.time()-t0, 1), 's'); return out


if __name__ == '__main__':
    import scene, sys; p = scene.assemble(shaded=False, dressed=False); import pickle; place(p, scene.height, sys.argv[1:])

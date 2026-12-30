"""Tsonac on the grid. One unit U is 128 game units (1.83 m); every wall, street and stair stands on halves or
quarters of it. Heights step by risers of 16 game units (0.229 m); a storey is 256 game units (3.66 m).

East is +x, north is +y, the sleeping Hist is the origin, 0 is the water. Everything below is data; ts_build raises it.
"""
from pathlib import Path
import numpy as np
from shapely import box, unary_union

HERE = Path(__file__).resolve().parent
U = 128 / 70
RISE = 16 / 70
STOREY = 256 / 70
Q = 1.6                       # raft quay
M = Q + 16 * RISE             # market and quay house
S = M + 8 * RISE              # Hist square, pyramid, dream quarter
A = S + 12 * RISE             # first hill terrace: masons, smith, quarry
B = A + 12 * RISE             # second: roof walk, cooks, hunters
C = B + 12 * RISE             # the Tselan gate
MID = Q + 8 * RISE            # stair landings
WORK = Q + 3 * RISE           # carvers' pavilion
LEVELS = dict(Q=Q, M=M, S=S, A=A, B=B, C=C)
WALL = STOREY + .50           # floor to roof slab of one storey

# -- streets: name -> [(x0, y0, x1, y1, height)] ------------------------------------------------------------------
FLATS = dict(
    HistSquare=[(-11, -10, 6.5, 6.5, S), (-11, -11, -7, -10, S), (0, -11, 6.5, -10, S), (6.5, -7, 8, 6.5, S), (-11, -14, -7, -11, S), (-8, -15.5, -7, -14, S), (8, -2, 9, 3.5, S), (-11, 6.5, -8, 7, S)],
    CouncilWalk=[(-29, 4, -11, 7, S)],
    PetitionCourt=[(-23, 7, -20, 11.5, S)],
    TempleBack=[(-29, -16.5, -8, -14, S), (-29, -14, -27, 4, S)],
    DreamCourt=[(-8, -18, 3.5, -15.5, S)],
    WestWay=[(-14, 9.25, -11.5, 14.5, A), (-15, 16.75, -11.5, 21, B), (-14.5, 23.25, -11, 26, C)],
    Fountain=[(-20.5, 12, -14, 15.5, A)],
    MasonsLane=[(-1, 8.75, 1, 15.75, A)],
    BreakersCourt=[(-11.5, 11.5, -1, 14, A)],
    HearthCourt=[(1, 11.5, 14, 14, A)],
    RoofWalk=[(-11.5, 18, 14, 20.5, B), (11.5, 20.5, 14, 23.5, B)],
    CartPass=[(16.25, 11.5, 29.5, 16, S)],
    QuayStairNorth=[(17, 8.75, 19, 9.25, Q + 12 * RISE)],
    WaterStair=[(8, 3.5, 9, 5.5, S), (10.5, 3.5, 16, 5.5, M), (17.5, 3.5, 18.5, 5.5, MID)],
    QuayTerrace=[(16, -2, 17, 3.5, M)],
    MarketNorth=[(9.5, -7, 17, -2, M)],
    Market=[(13, -18, 17.5, -7, M), (5, -18, 13, -15.5, M), (6.5, -15.5, 13, -15, M)],
    BankWalk=[(17.5, -16, 27.5, -14, M), (25.5, -12.5, 27.5, -11.5, MID)],
    ThornCauseway=[(12, -24, 15.5, -18, M)],
    Quay=[(17, -3.5, 28, 3.5, Q), (20, -8, 28, -3.5, Q), (24, -10, 28, -8, Q), (24, -14, 25.5, -10, Q)],
    Cargo=[(20, 3.5, 28, 6, Q), (17, 5.5, 20, 6.5, Q), (26.5, 6, 28, 11.5, Q), (26, 6, 26.5, 6.5, Q), (26, 11, 26.5, 11.5, Q)],
)
# stairs: (street, x0, y0, x1, y1, uphill, foot, head)
STAIRS = [
    ('WestWay', -14, 7, -11.5, 9.25, 'N', S, A), ('WestWay', -14, 14.5, -11.5, 16.75, 'N', A, B), ('WestWay', -14, 21, -11.5, 23.25, 'N', B, C),
    ('MasonsLane', -1, 6.5, 1, 8.75, 'N', S, A), ('MasonsLane', -1, 15.75, 1, 18, 'N', A, B),
    ('CartPass', 14, 11.5, 16.25, 14, 'W', S, A),
    ('QuayStairNorth', 17, 9.25, 19, 11.5, 'N', Q + 12 * RISE, S), ('QuayStairNorth', 17, 6.5, 19, 8.75, 'N', Q, Q + 12 * RISE),
    ('WaterStair', 9, 3.5, 10.5, 5.5, 'W', M, S), ('WaterStair', 16, 3.5, 17.5, 5.5, 'W', MID, M), ('WaterStair', 18.5, 3.5, 20, 5.5, 'W', Q, MID),
    ('MarketStair', 8, -7, 9.5, -2, 'W', M, S), ('LandingStair', 17, -7, 20, -4.25, 'W', Q, M),
    ('PupilPass', 3.5, -18, 5, -16, 'W', M, S),
    ('BankWalk', 25.5, -14, 27.5, -12.5, 'S', MID, M), ('BankWalk', 25.5, -11.5, 27.5, -10, 'S', Q, MID),
    ('Cargo', 20, 6, 26, 6.5, 'N', Q, WORK), ('Cargo', 26, 6.5, 26.5, 11, 'W', Q, WORK),
]
RING = (20.7 * U, .1 * U, 2.55 * U)           # rootworm landing
QUAY_EDGE = 28 * U
GATES = dict(Tselan=dict(at=(-12.75, 25.2), z=C, clear=3.3, h=5.4, w=1.5), Thorn=dict(at=(13.75, -23.1), z=M, clear=4.6, h=5.2, w=1.5))

# -- buildings ----------------------------------------------------------------------------------------------------
# sides S E N W; each is a dict:
#   k  wall | porch (square piers) | arcade (arched) | open (no wall behind) | blank
#   d  depth in U; door=[places along the side in U from its left end seen from outside]; shop=True counters behind
#   win  number of windows, or None for as many as fit;  arch  number of lit arched openings in a plain wall
#   awn  list of (from, to, green?) in U
BUILD = {}


def b(name, rect, floor, title, use, who, district, enter=True, storeys=1, up=(), roof=None, flue=None, frieze=None, paint=None, hearth=(), **sides):
    BUILD[name] = dict(rect=rect, floor=floor, title=title, use=use, who=who, district=district, enter=enter, storeys=storeys, up=list(up),
                       roof=roof or floor + WALL + (.15 if frieze else 0), flue=flue, frieze=frieze, paint=paint or ('frieze' if frieze or enter and sum(map(ord, name)) % 5 < 2 else 'panels'), hearth=hearth, sides={k: sides.get(k, dict(k='wall')) for k in 'SENW'})


def porch(d=1.25, **k): return dict(k='porch', d=d, **k)
def arcade(d=1.25, **k): return dict(k='arcade', d=d, **k)
def opened(d=1.75, **k): return dict(k='open', d=d, **k)
def wall(**k): return dict(k='wall', **k)


UP = STOREY - .55             # a set-back storey: roof slab to roof slab
b('TreeMindersHall', (-7, -15.5, 0, -10), S, "Tree-Minders' Hall", 'Teaching hall, spell trader and home', 'Akeeta-Sul and the pupil', 'dream',
  N=porch(1.5, door=[2.6]), E=porch(1.25), S=wall(door=[5.4], awn=[(1, 3.2, 1)]), W=wall(arch=2), up=[(-6.5, -15.2, -3, -12.8, UP)], roof=S + WALL + .4, frieze=1.0)
b('ListeningRoom', (1, -15.5, 6, -11), S, 'Listening Room', 'Students and dream visitors', "The tree-minder's students", 'dream',
  N=arcade(1.), S=wall(door=[1.3]), E=wall(win=1), W=wall(win=2))
b('DreamLodgings', (-20, -21, -12.5, -16.5), S, 'Dream Lodgings', 'Sleeping gallery for visiting families', 'Visitors to the Hist', 'dream',
  N=porch(1., door=[3.75]), E=arcade(1.))
b('CarversHomes', (-29, -21, -21, -16.5), S, "Carvers' Homes", 'Two carver households', "Carvers' kin", 'dream',
  N=wall(door=[2., 6.], awn=[(3.1, 4.9, 0)]), W=wall(arch=2), up=[(-28.4, -20.6, -24.6, -18.6, UP), (-24.6, -20.6, -22, -19.2, UP - 1.2)])
b('MarketHomes', (-7, -22.5, 1.5, -18), S, 'Market Homes', "Stall keepers' homes round a light well", 'Two stall-keeper households', 'dream',
  N=arcade(1., door=[2.1, 6.4]), E=wall(arch=1, awn=[(1.2, 3.4, 1)]), S=wall(arch=3), up=[(-3.4, -22.1, 1.1, -20., UP - .6)])
b('ElderWest', (-29, 7, -23, 11.5), S, "Elder's House", 'Elder household and yard', 'Elder household A', 'council',
  E=wall(door=[1.6]), S=arcade(1.), W=wall(arch=2))
b('ElderEast', (-20, 7, -14.5, 11.5), S, "Elder's House", 'Elder household and petition threshold', 'Elder household B', 'council',
  W=wall(door=[2.9], awn=[(1.7, 4., 0)]), S=porch(1.), E=wall(win=1), up=[(-19.4, 9.4, -16.2, 11.1, UP)])
b('HighWatch', (-20.5, 16.5, -15, 21.5), B, 'High Watch', 'Watch shelter and shared cistern', "The elders' watch", 'council',
  E=wall(door=[2.]), S=arcade(1.), W=wall(arch=2), N=wall(win=2), up=[(-20.2, 18., -16.8, 21.2, STOREY + 1.6)])
b('MasonWest', (-8, 6.5, -1, 11.5), S, "Mason's House", 'Mason household; workbench fronts on the square, a room bridging the lane', 'Mason family A', 'masons', storeys=2,
  S=arcade(1.25, shop=True), E=wall(door=[1.0], win=0), W=wall(arch=2), up=[(-6, 8., -1, 11.2, UP)])
b('Forge', (1, 6.5, 8.5, 11.5), S, "Gam-Meesh's Forge", 'Open forge, trade counter and smithing teacher', 'Gam-Meesh, the mason-smith', 'masons', enter=False,
  S=opened(3.), E=opened(1.75), W=wall(win=0), up=[(1.4, 9.8, 3.7, 11.2, UP - 1.)], flue=(5., 10.2), hearth=[(5., 9.5, 'S')], frieze=1.05, roof=S + WALL + .45)
b('QuarryHouse', (-10.5, 14, -2.5, 18), A, "Quarrymen's House", "The quarry crew's lodge on the splitting yard", 'The Kaochalit quarry crew', 'masons',
  S=porch(1.25, door=[4.], awn=[(.3, 3., 0)]), E=arcade(1.), W=wall(arch=1))
b('MasonEast', (2, 14, 7, 18), A, "Mason's House", "The rival mason's household", 'Mason family B', 'masons',
  S=wall(door=[1.4], arch=1), W=wall(win=2), E=wall(win=1), up=[(2.3, 16., 6.7, 17.7, UP - .9)])
b('GamMeeshHouse', (8, 14, 13, 18), A, "Gam-Meesh's House", "The smith's home", "Gam-Meesh's household", 'masons', storeys=2,
  S=porch(1., door=[2.5]), E=porch(1.), up=[(8.3, 15.4, 11.6, 17.7, UP)])
b('QuarryBunks', (-10.5, 20.5, -4, 25), B, 'Quarry Bunks', "Second sleeping wing and porters' stair", 'Quarry porters', 'hill',
  S=arcade(1., door=[3.25]), W=wall(arch=1), N=wall(arch=3), up=[(-10.2, 21.9, -5.4, 24.7, UP), (-9.8, 22.8, -7.4, 24.5, UP * 1.75)])
b('CookRow', (-3, 20.5, 4, 24.5), B, 'Cook Row', 'Shared kitchens and roof ovens', 'Three households', 'hill',
  S=porch(1.25, door=[3.5]), N=wall(arch=3), flue=(.5, 23.6))
b('HuntersHouse', (5, 20.5, 11, 25.5), B, "Hunters' House", 'Hunters and hide preparation', 'The hunters', 'hill',
  S=wall(door=[1.5], arch=1, awn=[(2.6, 5.4, 1)]), E=porch(1.), N=wall(arch=2), up=[(5.3, 23.4, 9.4, 25.2, UP - .8)])
b('CartStore', (16, 16, 20.5, 20), S, 'Cart Store', 'Caravan tools and tack', 'The caravan owners', 'quay',
  S=porch(1., door=[2.2], awn=[(.3, 2.2, 1)]), W=wall(win=1), E=wall(win=1))
b('SmokeHouse', (21.5, 16, 26.5, 20.5), S, 'Smokehouse', 'Hides, drying racks and smoke lofts', 'The hunters', 'quay', roof=S + WALL + 1.7,
  S=wall(door=[1.4], awn=[(2.3, 4.6, 0)]), E=wall(win=1), flue=(24, 19))
b('Wheelwright', (27.5, 16, 32, 20), S, 'Wheelwright', 'Axle bench and wheel shop', 'The wheelwright', 'quay',
  S=porch(1.25, door=[3.4], awn=[(.3, 2.4, 0)]), E=porch(1.))
b('RaftStore', (29.5, 10.5, 33, 15), S, 'Raft Store', 'Pole and rope loft', 'The raft-master', 'quay', storeys=2,
  W=wall(door=[2.2]), S=arcade(1.), E=arcade(1.), up=[(30.2, 12.4, 32.7, 14.7, UP)])
b('CarversYard', (19.5, 6.5, 26, 11), WORK, "Carvers' Yard", 'Open cutting and amulet pavilion with its hearth; lockable stock bay', 'The carver family', 'quay',
  S=opened(1.25), E=opened(4.1, door=[2.]), roof=WORK + WALL + .75, frieze=1.1, flue=(23, 10.5), hearth=[(23, 10.95, 'N')])
b('CaravanHouse', (10, 5.5, 16.5, 9), M, 'Caravan House', "Owners' house, ledger and guards' families", 'The caravan owners', 'quay', storeys=2,
  S=wall(door=[2.0], arch=1), E=porch(1.25), W=wall(win=1), up=[(10.3, 5.9, 14.6, 8.7, UP)])
b('QuayHouse', (9, -2, 16, 3.5), M, 'Quay House', 'Lodging house: food, a room, the hearth', 'The innkeeper; Thorn buyers lodge here', 'quay', storeys=2,
  S=porch(1.25, door=[2.2]), E=arcade(1.25), N=wall(win=2), W=wall(win=0), up=[(9.4, -.4, 13.6, 3.1, UP)])
b('LowerMarket', (6.5, -15, 13, -7), M, 'Lower Market', 'Stone arcade: cloth, fruit, tools, stone goods', 'Stall keepers', 'market', enter=False,
  E=opened(4.2), S=opened(1.75), N=opened(1.75), W=wall(win=0), roof=M + WALL + .5, frieze=1.05)
b('FruitReturn', (4.5, -23, 11.5, -18), M, 'Fruit Arcade', 'Loading arcade and fruit store round the market bend', 'The fruit seller', 'market',
  N=arcade(1.25, door=[2.]), E=arcade(1.), S=porch(1.))
b('LowWatch', (15.5, -24, 19, -20.5), M, 'Low Watch', 'Stone watch shelter and communal cistern', "The elders' watch", 'market',
  W=wall(door=[1.75]), S=wall(arch=1), up=[(16.3, -23.7, 19.2, -20.8, UP + .5)])
b('ApothecaryStores', (18.5, -20, 24, -16), M, 'Resin Stores', 'Potter and resin workrooms', "The sap-seller's household", 'market',
  N=porch(1., door=[3.6], awn=[(.3, 2.6, 1)]), E=arcade(1.))
b('SapSeller', (18, -14, 24, -8), Q, 'The Sap-Seller', 'Apothecary, home and alchemy lab', 'The sap-seller', 'market',
  E=porch(1.25, shop=True, awn=[(.4, 5.6, 0)]), N=wall(door=[2.2], arch=1), S=wall(win=0))

LINKS = {   # rooms bridging a lane, resting on the roofs of two hosts: rect, underside, top
    'MasonsLane': dict(rect=(-1, 6.6, 1, 8.5), z0=S + WALL + .35, z1=S + WALL + UP + .02, hosts=('MasonWest', 'Forge')),
    'WaterStair': dict(rect=(11., 3.1, 13.6, 5.9), z0=M + WALL, z1=M + WALL + UP - .3, hosts=('QuayHouse', 'CaravanHouse')),
}
# planting beds take the height given here; the rest take the lowest street beside them
BEDS = [(8, 5.5, 10, 6.5, S), (16.5, 5.5, 17, 6.5, M), (3.5, -16, 5, -15.5, S), (5, -15.5, 6.5, -15, M), (-20.5, 11.5, -14, 12, S), (11.5, -23, 12, -20.5, M), (11, 20.5, 11.5, 23.5, B),
        (-11.5, 7, -8, 11.5, S), (8.5, 6.5, 10, 11.5, S), (8.5, 9, 17, 11.5, S), (16.5, 6.5, 17, 9, M), (-21, -21, -20, -16.5, S), (20.5, 20, 21.5, 20.5, S), (-11.5, 14, -10.5, 18, A), (13, 14, 16, 18, A), (16, 14, 16.25, 16, A), (16.5, 9, 17, 11.5, S),
        (13, 14, 14, 18, A), (-20.5, 15.5, -14, 16.75, A), (-14.5, 7, -14, 12, S), (17, -4.25, 20, -3.5, Q), (17.5, -14, 18, -7, Q), (17.5, -8, 20, -7, Q),
        (1.5, -23, 4.5, -18, M), (-12.5, -21, -7, -16.5, S), (15.5, -20.5, 18.5, -16, M), (24, -20, 27.5, -16, M), (0, -15.5, 1, -11, S), (6, -15, 6.5, -11, S),
        (11.5, -20.5, 12, -18, M), (-23, 11.5, -20.5, 15.5, S), (-29, 11.5, -23, 14, S), (20.5, 16, 21.5, 20, S), (26.5, 16, 27.5, 20, S), (19, 6.5, 19.5, 11.5, M),
        (19.5, 11, 26, 11.5, M), (28, 8, 29.5, 11.5, Q + 1), (-4, 20.5, -3, 24.5, B), (4, 20.5, 5, 25, B), (-2.5, 14, -1, 18, A), (1, 14, 2, 18, A), (7, 14, 8, 18, A)]

PYR = dict(y=-5 * U, x0=-27 * U)


def m2(r):
    return tuple(v * U for v in r[:4])


# -- one height map answers every "what is next to me" -------------------------------------------------------------
STEP = .25
X0, Y0, X1, Y1 = -34, -30, 38, 31


class Raster:
    """Quarter-unit cells: what stands there and how high its top is."""
    OUT, STREET, STAIR, BED, HOUSE = range(5)

    def __init__(self):
        n, k = round((X1 - X0) / STEP), round((Y1 - Y0) / STEP)
        self.kind = np.zeros((k, n), 'i1')
        self.z = np.full((k, n), np.nan)
        self.who = np.full((k, n), '', object)
        self.cx = (X0 + (np.arange(n) + .5) * STEP)
        self.cy = (Y0 + (np.arange(k) + .5) * STEP)
        for x0, y0, x1, y1, z in BEDS:
            self.put((x0, y0, x1, y1), self.BED, z, 'bed')
        for k_, rs in FLATS.items():
            for r in rs:
                self.put(r, self.STREET, r[4], k_)
        for s in STAIRS:
            self.stair(*s)
        p = (-27, PYR['y'] / U - 9, -11.2, PYR['y'] / U + 9)
        self.put(p, self.HOUSE, S + 3.6, 'Xanmeer')
        for k_, v in BUILD.items():
            self.put(v['rect'], self.HOUSE, v['roof'], k_)

    def box(self, r):
        f = lambda v, o: round((v - o) / STEP)
        return slice(max(0, f(r[1], Y0)), f(r[3], Y0)), slice(max(0, f(r[0], X0)), f(r[2], X0))

    def put(self, r, kind, z, who):
        s = self.box(r)
        old = self.who[s][(self.kind[s] != 0) & (self.kind[s] != self.BED)]
        clash = set(old) - {who}
        if clash and kind != self.BED:
            print('overlap', who, clash)
        self.kind[s], self.z[s], self.who[s] = kind, z, who

    def stair(self, who, x0, y0, x1, y1, up, a, b_):
        s = self.box((x0, y0, x1, y1))
        gx, gy = np.meshgrid(self.cx[s[1]], self.cy[s[0]])
        t = {'N': (gy - y0) / (y1 - y0), 'S': (y1 - gy) / (y1 - y0), 'E': (gx - x0) / (x1 - x0), 'W': (x1 - gx) / (x1 - x0)}[up]
        self.put((x0, y0, x1, y1), self.STAIR, a + (b_ - a) * t, who)

    def at(self, x, y):
        """Metres in; (kind, height, name)."""
        i, j = int((y / U - Y0) / STEP), int((x / U - X0) / STEP)
        if not (0 <= i < self.kind.shape[0] and 0 <= j < self.kind.shape[1]):
            return 0, None, ''
        k = int(self.kind[i, j])
        return k, (float(self.z[i, j]) if k else None), self.who[i, j]


RASTER = Raster()


def outline():
    r = [box(*m2(q)) for rs in FLATS.values() for q in rs] + [box(*m2(s[1:5])) for s in STAIRS] + [box(*m2(v['rect'])) for v in BUILD.values()] + [box(*m2(q)) for q in BEDS]
    r.append(box(-27 * U, PYR['y'] - 9 * U, -11 * U, PYR['y'] + 9 * U))
    return unary_union(r)


OUTLINE = outline()

if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    f, ax = plt.subplots(figsize=(13, 11))
    col = {Q: '#9fc6d8', M: '#cfe3c0', S: '#efe6c0', A: '#ecc890', B: '#e0a070', C: '#c87860'}
    for x0, y0, x1, y1, z in BEDS: ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='#6d9a55'))
    for k, rs in FLATS.items():
        for x0, y0, x1, y1, z in rs: ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col.get(z, '#ddd')))
    for s in STAIRS: ax.add_patch(Rectangle(s[1:3], s[3] - s[1], s[4] - s[2], fc='#bbb', hatch='---' if s[5] in 'NS' else '|||', ec='#777'))
    for k, v in BUILD.items():
        x0, y0, x1, y1 = v['rect']; ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='#8a5a48', ec='k')); ax.text((x0 + x1) / 2, (y0 + y1) / 2, k, color='w', ha='center', va='center', fontsize=6)
    ax.add_patch(Rectangle((-27, -14), 16, 18, fc='#a03c2c', ec='k')); ax.add_patch(plt.Circle((0, 0), 3.4, fc='#356b35')); ax.add_patch(plt.Circle((RING[0] / U, RING[1] / U), 2.55, fc='#7a4c38'))
    ax.set_xlim(-31, 35); ax.set_ylim(-26, 28); ax.set_aspect('equal'); f.savefig(HERE.parents[2] / 'work/ts/plan.png', dpi=100, bbox_inches='tight')
    k = RASTER.kind; print({n: round((k == i).sum() * (STEP * U) ** 2) for i, n in enumerate(('out', 'street', 'stair', 'bed', 'house'))}, 'm2')

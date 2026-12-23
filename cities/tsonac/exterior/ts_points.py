"""Spots the city's stories, services and law need outdoors, each found on ground that is really free.

A row names a target; the spot is the nearest place a player can stand with that much room round them, so none ever
lies in a wall or a post. `rows(city, walked, world)` is called by the export and writes points.json.
"""
from math import atan2, pi
import numpy as np
from scipy.ndimage import distance_transform_edt
import ts_build as B
import ts_plan as T
from ts_walk import STEP

R = T.RING
#    id, need, what, target (grid units), height, what it faces (grid units), clear radius (m), who
POINTS = [
    ('hist-blessing', 'hist-ring', 'a visitor kneels here and touches the ring', (4.2, -2.9), T.S, (0, 0), .5, 'visitor'),
    ('hist-tree-minder', 'hist-ring', 'the tree-minder stands beside the ring', (3.7, -4.2), T.S, (4.6, -3.4), .5, 'the tree-minder'),
    ('raft-wait', 'raft-boarding', 'the raft-master waits here day and night; the seat and lamp are beside them', (26.2, -4.6), T.Q, (24, -4.6), .6, 'the raft-master'),
    ('raft-board', 'raft-boarding', 'a passenger steps down to the raft here', (27.0, -5.8), T.Q, (30, -5.6), .4, 'visitor'),
    ('raft-arrive', 'raft-boarding', 'a passenger arrives here', (25.4, -5.8), T.Q, (18, -4), .6, 'visitor'),
    ('root-caller', 'root-landing', 'whoever calls the worm waits here at every hour', (R[0] / T.U + 2.9, 1.6), T.Q, (R[0] / T.U, R[1] / T.U), .6, 'the caller'),
    ('root-arrive', 'root-landing', 'a passenger arrives here, on firm paving', (24.6, -2.6), T.Q, (18, -3), .6, 'visitor'),
    ('forge-forge', 'forge', 'standing at the fire', (4.9, 8.3), T.S, (5.0, 9.4), .35, 'smith'),
    ('forge-anvil', 'forge', 'standing at the anvil', (3.2, 8.2), T.S, (3.2, 9.0), .35, 'smith'),
    ('forge-grindstone', 'forge', 'standing at the grindstone', (7.3, 7.4), T.S, (7.9, 7.4), .35, 'smith'),
    ('forge-armour', 'forge', 'standing at the armour workbench', (2.0, 7.9), T.S, (1.4, 8.6), .35, 'smith'),
    ('forge-customer', 'forge', 'a customer at the counter', (7.4, 5.9), T.S, (7.4, 7.5), .5, 'visitor'),
    ('tanning-rack', 'tanning', 'working the rack by the Hunters\' House', (12.0, 22.1), T.B, (12.9, 22.1), .5, 'the hunters'),
    ('labour-work', 'owing-work', 'breaking stone to work a debt off', (-5.0, 12.9), T.A, (-5.0, 12.3), .5, 'the debtor'),
    ('labour-bed', 'owing-work', 'getting up from the bedroll', (-3.4, 13.05), T.A, (-3.4, 11.7), .4, 'the debtor'),
    ('labour-free', 'owing-work', 'let go here when the debt is paid', (0, 14.9), T.A, (0, 9), .6, 'visitor'),
    ('guard-thorn', 'thorn-gate', 'the guard on the Thorn gate, day and night', (14.7, -20.6), T.M, (13.75, -24), .5, 'the watch'),
    ('guard-west', 'west-gate', 'the guard on the Tselan gate, day and night', (-13.6, 24.6), T.C, (-12.75, 28), .5, 'the watch'),
    ('stone-raft', 'stone-landing', 'where the crane sets a block down', (27.2, 7.4), T.Q, (30, 5), .5, 'the carvers'),
    ('wash-water', 'water-wash', 'drawing water at the fountain', (-17.2, 13.9), T.A, (-17.2, 15), .5, 'anyone'),
    ('wash-cloth', 'water-wash', 'cloth is washed from the water stair', (27.2, 1.8), T.Q, (30, 1.8), .4, 'anyone'),
]
#          stall by its keeper's grid spot: what it sells, need
STALLS = [((16.8, -15.2), 'cloth', 'market'), ((16.8, -12.9), 'tools', 'market'), ((16.8, -10.6), 'cooked food at midday', 'market'), ((11.2, -2.6), 'fruit and roots', None),
          ((14.3, -2.6), 'fish', None), ((7.6, -17.5), 'baskets and rope', None), ((10.2, -17.5), 'pots', None), ((5.6, 12.0), 'blades and nails', None)]
PITCH = ('quay-cart', (21.7, -5.9), (4., 3.), 'kept empty until a carter sets up here; a customer has room on the long side')

BUILDINGS = dict(Xanmeer=['council-hall', 'old-foundations'], TreeMindersHall=['tree-minders-hall'], QuayHouse=['inn'], Forge=['forge'], LowerMarket=['general-trade', 'market'], FruitReturn=['market'], SapSeller=['apothecary'],
                 HuntersHouse=['tanning'], SmokeHouse=['tanning'], RaftStore=['raft-boarding'], LowWatch=['thorn-gate', 'watch-beds'], HighWatch=['west-gate', 'watch-beds'], CarversYard=['stone-landing'], ElderEast=['stolen-goods'],
                 CaravanHouse=['caravan'], CartStore=['caravan'], MarketHomes=['caravan'], MasonWest=['rival-masons'], MasonEast=['rival-masons'], ListeningRoom=['dream-visitors'], DreamLodgings=['dream-visitors'])
SPACES = dict(HistSquare=['hist-ring', 'evening-seats'], HearthCourt=['forge'], CartPass=['tanning'], Market=['market'], MarketNorth=['market'], Quay=['raft-boarding', 'root-landing', 'quay-cart', 'water-wash'], QuayTerrace=['root-landing'],
              ThornCauseway=['thorn-gate'], WestWay=['west-gate'], Cargo=['stone-landing'], BreakersCourt=['owing-work'], MasonsLane=['owing-work'], Fountain=['water-wash'], DreamCourt=['dream-visitors', 'evening-seats'], RoofWalk=['tanning'])


def rows(c, walked, world):
    """(rows, faults). Each spot moved to the nearest free ground; a fault if that is over 1.6 m away."""
    _, L, seen = walked
    X, Y = -56 + np.arange(L.shape[2]) * STEP, -48 + np.arange(L.shape[1]) * STEP
    out, bad, cache = [], [], {}
    def free(z):
        if z not in cache:
            ok = (seen & (np.abs(L - z) < .3)).any(0)
            cache[z] = distance_transform_edt(np.pad(ok, 1))[1:-1, 1:-1] * STEP
        return cache[z]
    gx, gy = np.meshgrid(X, Y)
    for ident, need, what, at, z, to, room, who in POINTS:
        x, y = at[0] * T.U, at[1] * T.U
        d = np.where(free(z) >= room, np.hypot(gx - x, gy - y), 99)
        j, i = np.unravel_index(d.argmin(), d.shape)
        if d[j, i] > 1.6:
            bad.append((ident, round(float(d[j, i]), 2))); continue
        p = (float(X[i]), float(Y[j]), z)
        out.append(dict(id=ident, serves=[need], what=what, who=who, at=world(p), turn=round(-(atan2(to[1] * T.U - p[1], to[0] * T.U - p[0]) - pi / 2), 4), room=round(float(free(z)[j, i]), 2)))
    keepers = [r for r in c.reserve if r['kind'] == 'stall keeper']
    for at, sells, need in STALLS:
        r = min(keepers, key=lambda r: np.hypot(r['pos'][0] - at[0] * T.U, r['pos'][1] - at[1] * T.U))
        f = np.array((-np.sin(r['yaw']), np.cos(r['yaw']), 0)) * -1
        o = np.array(r['pos'])
        out.append(dict(id='stall-' + sells.split()[0], serves=[need] if need else [], what=f'a stall that sells {sells}', who='a stall keeper', at=world(o), turn=round(-(atan2(f[1], f[0]) - pi / 2), 4), customer=world(o + f * 1.9)))
    ident, at, (w, d), what = PITCH
    x, y = at[0] * T.U, at[1] * T.U
    m = (abs(gx - x) <= w / 2) & (abs(gy - y) <= d / 2)
    if not (free(T.Q)[m] > 0).all():
        bad.append((ident, 'not clear', round(float((free(T.Q)[m] > 0).mean()), 2)))
    out.append(dict(id=ident, serves=['quay-cart'], what=what, who=None, at=world((x, y, T.Q)), turn=0, size=[w, d]))
    x, y, r = T.RING
    out.append(dict(id='root-ring', serves=['root-landing'], what='open mud where the rootworm rises; not a sap pool', who='the rootworm', at=world((x, y, T.Q - .22)), turn=0, radius=round(r - .6, 2)))
    return out, bad


if __name__ == '__main__':
    from ts_walk import walk
    c = B.city()
    got, bad = rows(c, walk(c), lambda p: [round(float(v), 2) for v in p])
    for g in got:
        print(g['id'], [round(g['at'][0] / T.U, 1), round(g['at'][1] / T.U, 1)], g.get('room'), g['turn'])
    print('faults', bad)

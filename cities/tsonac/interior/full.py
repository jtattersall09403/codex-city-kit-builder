"""python cities/tsonac/interior/full.py [Room...]   How full each room is beside Skyrim's middle room of its kind (docs/rooms-for-furnishing.md, "How full a room is").

Floor covered: the share of the floor inside the walls that something stands on, built counters and ledges with it. Walls used: the share of the wall's foot with a thing on it or
within 0.45 m before it. The same two readings as skyrim-argonia's tools/places/placing/fullness.py, taken from the furniture check's own room.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
import shapely

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / 'kits/core'), str(ROOT / 'tools')]
from furnish import check as C                          # noqa: E402
import handover                                         # noqa: E402

D = ROOT / 'cities/tsonac/draft/rooms'
KIND = dict(ApothecaryStores='store or works', CaravanHouse='store or works', CartStore='store or works', CarversYard='store or works', CookRow='store or works', RaftStore='store or works', SmokeHouse='store or works', Wheelwright='store or works',
            DreamLodgings='inn', QuayHouse='inn', FruitReturn='general store', SapSeller='apothecary', HighWatch='guard room', LowWatch='guard room', QuarryBunks='bunkhouse', QuarryHouse='guard room',
            ListeningRoom='temple', Xanmeer='temple', TreeMindersHall='hall')
CELL, NEAR = .1, .45


def read(name):
    d = D / name
    record, furnish = (json.loads((d / f).read_text()) for f in ('room.json', 'furnish.json'))
    room = C.check(record, furnish, C.read_solids(d / 'solids.json'), drawn=np.load(d / 'shell.npy') if (d / 'shell.npy').exists() else None)[1]
    W, out = room.world, []
    zones = record.get('zones') or []
    for z in C.storeys(room):
        here = [q for q in zones if abs(q['lo'][2] - z) <= 1.]
        floor = cover = run = used = 0
        lo, hi = np.min([q['lo'][:2] for q in here], 0) - .6, np.max([q['hi'][:2] for q in here], 0) + .6
        n = np.ceil((hi - lo) / CELL).astype(int)
        g = np.stack(np.meshgrid(*(np.arange(k) for k in n), indexing='ij'), -1).reshape(-1, 2) * CELL + lo + CELL / 2
        within = np.zeros(len(g), bool)
        level = np.full(len(g), float(z))
        for q in here:
            k = (g > np.array(q['lo'][:2]) - .05).all(1) & (g < np.array(q['hi'][:2]) + .05).all(1)
            within |= k
            level[k] = q['lo'][2]
        at = lambda h: W.inside(np.column_stack((g, level + h)))
        wall = at(1.75) | at(1.45)
        built = (at(.3) | at(.6) | at(.85)) & ~wall
        down = W.cast(np.column_stack((g, level + .25)), [0, 0, -1])
        inside = within & ~wall & (built | (down < .5))
        low, near = np.zeros(len(g), bool), np.zeros(len(g), bool)
        P = shapely.points(g)
        for t in room.things.values():
            if t.piece['kind'] == 'rug' or t.piece['kind'] == 'over':
                continue
            for a, b, outs in t.layers():
                k = np.zeros(len(g), bool)
                for o in outs:
                    if len(o) > 2:
                        k |= shapely.contains(shapely.make_valid(shapely.Polygon(o)), P)
                near |= k & (a < level + 2.2) & (b > level + .02)
                low |= k & (a < level + 1.) & (b > level + .02) & (t.piece['kind'] != 'hung')
        on = (built | low) & inside
        foot = inside.reshape(n) & ndi.binary_dilation((wall & ndi.binary_dilation(within.reshape(n), iterations=6).ravel()).reshape(n))
        by = ndi.distance_transform_edt(~((built | near) & (within | wall)).reshape(n)) * CELL < NEAR
        out.append((round(float(z), 1), inside.sum() * CELL ** 2, on.sum() / max(1, inside.sum()), (foot & by).sum() / max(1, foot.sum())))
    return out


def main(argv):
    pct = lambda s: [float(v.strip('(%)')) / 100 for v in s.split()]
    for name in argv or sorted(p.name for p in D.iterdir() if (p / 'furnish.json').exists()):
        r = read(name)
        a = sum(q[1] for q in r)
        f, w = (sum(q[1] * q[i] for q in r) / a for i in (2, 3))
        kind = KIND.get(name, 'home')
        (fm, fl), (wm, wl) = pct(handover.KIND[kind][1]), pct(handover.KIND[kind][2])
        print(f"{name:17} {kind:15} {a:5.0f} m2  floor {f:4.0%} of {fm:.0%} ({fl:.0%})  walls {w:4.0%} of {wm:.0%} ({wl:.0%})  {'BARE' if f < fl or w < wl else 'under' if f < fm * .9 or w < wm * .9 else 'ok':5}", ' '.join(f'{q[0]}:{q[1]:.0f}m2 {q[2]:.0%}/{q[3]:.0%}' for q in r) if len(r) > 1 else '')


if __name__ == '__main__':
    main(sys.argv[1:])

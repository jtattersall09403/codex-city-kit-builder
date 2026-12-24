"""How full each interior is, beside Skyrim's rooms of its kind (docs/rooms-for-furnishing.md, "How full a room is").

    python full.py                every interior: floor covered and walls used, with the middle and the barest tenth of its kind (kept in full.json)
    python full.py Canal05 ...    those, room by room

Floor covered: the share of the floor, stairwells left out, under what stands on it (furniture, stores, built hearths, counters and altars; no rug, no hung thing, no loose goods).
Walls used: the share of the wall, doorways left out, with one of those things within a forearm of it. Skyrim's figures were counted on the other side with
their own code, so the two are near and not the same to the point.
"""
import json
import sys
from pathlib import Path
import numpy as np
from shapely import prepare as prep, union_all
from shapely.geometry import Point, Polygon, box
from shapely.affinity import rotate, translate
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; ROOMS = HERE.parent/'rooms'; sys.path[:0] = [str(HERE), str(ROOT/'kits/core')]
from furnish import check as C
from furnish import put as U

# kind: (floor covered, barest tenth, walls used, barest tenth)
MIDDLE = {'general store': (.20, .16, .62, .46), 'apothecary': (.23, .18, .60, .45), 'books and learning': (.12, .03, .43, .16), 'smith': (.21, .18, .64, .44), 'inn': (.25, .14, .61, .38), 'home': (.28, .19, .73, .55), 'rich house': (.21, .12, .54, .44), 'temple': (.16, .09, .55, .35), 'guard room': (.23, .17, .65, .53), 'hall': (.19, .09, .57, .29), 'store or works': (.24, .17, .59, .33), 'bunkhouse': (.24, .21, .66, .49)}
# what each interior is now (USES.md); every other one is a home
IS = {'general store': 'Canal08 Canal08Return1 Canal13 Canal17Stilt Canal19 Canal25 Canal26 ConclaveOne HideStore MerchantHall StoneMarket Votives MothArms Canal24Return1 Canal02Return1 Canal04Return1.1', 'apothecary': 'Canal10 ResinShop', 'books and learning': 'Canal02 Canal22 Canal22.1 Riana Riana.1 TollClerkReturn1', 'smith': 'WestForge',
      'inn': 'DockTavern TearFactors Canal14 NineReturn1', 'rich house': 'Canal04.1 Canal12 Canal12.1 Canal11 Cardruhn Cardruhn.1 Canal06 Vicecanons.1', 'temple': 'SaintRoris Nine', 'guard room': 'OldKeep MothBond MothCaptain Vicecanons', 'hall': 'ThornPalace TollClerk', 'store or works': 'Canal01 Canal03 Canal03Return1 Canal04 Canal04Return1 Canal13.1 Canal19.1 Canal20 Canal26.1 Canal28 GuildGranary Ulvarys SaltriceQueen ResinShopReturn1 Canal25Return2', 'bunkhouse': 'OldKeepReturn1 OldKeepReturn1.1 MothBarracks Canal01Return1 NineReturn1.1 Canal27 Canal27.1'}
KIND = {k: n for n, v in IS.items() for k in v.split()}
def kind(k): return KIND.get(k, 'home')


def built(rec):
    """The plans of what the building itself brought that takes floor: [(room, plan, foot)]."""
    out = []
    for q in rec['reserves']:
        w, d, h = q['extent']; x, y, z, a = q['position']
        if q.get('built') and q['role'] not in ('light', 'household niche', 'ancestor niche') and h > .3: out.append((q['room'], translate(rotate(box(-w/2, -d/2, w/2, d/2), a, (0, 0), True), x, y), z))
        elif q['role'] == 'watch bunk': out.append((q['room'], translate(rotate(box(-w/2, -d/2, w/2, d/2), a, (0, 0), True), x, y), z))
    return out


def ground(r, world):
    """The floor of a room that is there to stand on: neither the hole of a stairwell nor what lies under a flight."""
    g = Polygon(r['outline']).buffer(0); x0, y0, x1, y1 = g.bounds; X, Y = np.meshgrid(np.arange(x0+.05, x1, .1), np.arange(y0+.05, y1, .1)); q = np.column_stack((X.ravel(), Y.ravel())); q = q[[g.buffer(-.1).contains(Point(p)) for p in q]]; z = r['floor']
    at = lambda h: world.inside(np.column_stack((q, np.full(len(q), z+h)))); hole = ~(at(-.04) | at(-.1)); gone = union_all([box(x-.0505, y-.0505, x+.0505, y+.0505) for x, y in q[hole]]).buffer(-.12).buffer(.12) if hole.any() else Polygon()          # a joint between two boards is no hole
    return g.difference(gone)


def walls(rec, world):
    """{room: [(point, a hand's breadth in front of it, how much wall it stands for)]}, doorways, ways through and what stands over a stairwell left out."""
    out = {}
    for r in rec['rooms']:
        O = np.array(r['outline'], float); z = r['floor']; L_ = []; G = ground(r, world).buffer(.02); prep(G); s = 1 if Polygon(O).exterior.is_ccw else -1
        for a, b in zip(O, np.roll(O, -1, 0)):
            L = np.hypot(*(b-a)); n = max(1, round(L/.1)); d = (b-a)/max(L, 1e-9); o = np.array([d[1], -d[0]])*s
            for i in range(n):
                p = a+(b-a)*(i+.5)/n; q = p+o*.06
                if world.inside(np.array([[*(p+o*e), z+h] for h in (.5, 1.1) for e in (.03, .08, .15)])).any() and G.contains(Point(p-o*.3)): L_.append((Point(p-o*.12), L/n))
        out[r['id']] = L_
    return out


def rooms(rec, world, stands, W=None):
    """{room: (floor, covered, wall, used)} in metres, from the plans that stand: [(plan, foot)]."""
    out = {}; B = built(rec); W = W or walls(rec, world)
    for r in rec['rooms']:
        g = ground(r, world); z = r['floor']; here = [p for p, f in stands if abs(f-z) < .7 and p.intersects(g)]+[p for n, p, f in B if n == r['id']]; u = union_all(here) if here else Polygon(); near = u.buffer(.22); prep(near)
        out[r['id'].split('.', 1)[1]] = (g.area, u.intersection(g).area, sum(l for _, l in W[r['id']]), sum(l for p, l in W[r['id']] if near.intersects(p)))
    return out


def plans(rec, f, world, P=None):
    room = U.Room(rec, world, P or C.table()['pieces']); out = []
    for r in f['things']:
        if 'pose' not in r or 'piece' not in r: continue
        p = room.pieces[r['piece']] if hasattr(room, 'pieces') else C.table()['pieces'][r['piece']]
        if p['kind'] in ('rug', 'hung', 'over', 'small') or 'on' in (r.get('put') or {}): continue
        t = C.Laid(U.Thing(r, p, r['pose'])); out.append((t.plan, t.lo))
    return out


def of(k):
    rec, f = json.loads((ROOMS/f'{k}.json').read_text()), json.loads((ROOMS/f'furnish/{k}.json').read_text()); w = U.Boxes(C.read_solids(ROOMS/f'solids/{k}.json')); return k, rooms(rec, w, plans(rec, f, w))
def share(R): a, c, w, u = np.sum(list(R.values()), 0); return c/a, u/max(w, .1)


if __name__ == '__main__':
    from multiprocessing import Pool
    ks = sys.argv[1:] or sorted(p.stem for p in ROOMS.glob('*.json'))
    with Pool(4) as p: got = p.map(of, ks, chunksize=1)
    for k, R in sorted(got, key=lambda g: share(g[1])[0]/MIDDLE[kind(g[0])][0]):
        a, b = share(R); m = MIDDLE[kind(k)]; print(f"{k:18s} {kind(k):18s} floor {a:4.0%} of {m[0]:.0%} ({m[1]:.0%})  walls {b:4.0%} of {m[2]:.0%} ({m[3]:.0%})  {'bare' if a < m[1] or b < m[3] else 'under' if a < m[0]-.005 or b < m[2]-.005 else 'middle'}")
        if sys.argv[1:]: [print(f'   {n:6s} {v[0]:5.1f} m2, {v[1]/v[0]:4.0%}; {v[2]:5.1f} m of wall, {v[3]/max(v[2], .1):4.0%}') for n, v in R.items()]
    if not sys.argv[1:]: (HERE/'full.json').write_text('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps([round(float(v), 3) for v in share(R)])}' for k, R in got)+'\n}\n')          # the work log reads this
    S = [(share(R), MIDDLE[kind(k)]) for k, R in got]; print(sum(a >= m[0]-.005 for (a, b), m in S), 'at the middle on floor,', sum(b >= m[2]-.005 for (a, b), m in S), 'on walls,', sum(a < m[1] or b < m[3] for (a, b), m in S), 'under the barest tenth, of', len(S))

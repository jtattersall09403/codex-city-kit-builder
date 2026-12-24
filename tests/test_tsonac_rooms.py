import json, sys, unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'kits/core'), str(ROOT / 'cities/tsonac')]
RECORD = json.loads((ROOT / 'cities/tsonac/rooms/fitted-to.json').read_text())
DRAFT = ROOT / 'cities/tsonac/draft/rooms'


def judge(name):
    from interior.rooms import ROOMS
    from roomcell.facing import behind
    from roomcell.prove import lights, prove, standards
    r = ROOMS[name]()
    return name, prove(r) + standards(r)[0], lights(r)[1], sorted(d['id'] for d in r.doors), max(sum(map(len, p.tri.values())) for p in r.pieces.values()), {' '.join(k): round(v['area'], 3) for k, v in behind(r).items()}


def cuts(name):
    """Hung things whose measured box goes into another thing: a cloth through the table below it, a shelf before the boards behind it."""
    import numpy as np
    from interior import export, furnish, needs, rooms
    r = rooms.build(name)
    rec = export.record(name, r, [], {})
    needs.mark(name, rec)
    out, B = [], []
    for t in furnish.furnish(name, r, rec)[2].things.values():
        if t.piece.get('size') and 'rug' not in str(t.row.get('piece')):
            (x, y, z), a = t.piece['size'], t.pose[3]
            c, s = abs(np.cos(a)), abs(np.sin(a))
            h = np.array([(x * c + y * s) / 2, (x * s + y * c) / 2, 0])
            at = np.array(t.pose[:3], 'f8')
            B.append((t, at - h, at + h + (0, 0, z)))
    for i, (t, lo, hi) in enumerate(B):
        for u, lo2, hi2 in B[i + 1:]:
            o = np.minimum(hi, hi2) - np.maximum(lo, lo2)
            if 'hung' in (t.piece['kind'], u.piece['kind']) and (o > .02).all() and o[2] > .10:
                out.append(f'{t.id} goes into {u.id}: {np.round(o, 2).tolist()}')
    return name, out


SHELL = 'Wall', 'Light', 'Party', 'Niche', 'Screen'          # what a piece may lean on: the furnishing check has these already


def bites(name):
    """Furniture that stands in one of our own fittings: a barrel in an oven, a shelf before the boards on the wall behind it."""
    import numpy as np
    from interior import export, furnish, needs, rooms
    r = rooms.build(name)
    rec = export.record(name, r, [], {})
    needs.mark(name, rec)
    made, out = [], []
    for key, x, y, z, a in r.items:
        if key.split('-')[0] not in SHELL:
            T = np.concatenate([np.array([t[0] for t in q]) for q in r.pieces[key].tri.values()])
            c, s = np.cos(a), np.sin(a)
            made.append((key, np.concatenate([T.reshape(-1, 3), T.mean(1), (T + T[:, [1, 2, 0]]).reshape(-1, 3) / 2]) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + (x, y, z)))
    for t in furnish.furnish(name, r, rec)[2].things.values():
        if not t.piece.get('size'):
            continue
        (x, y, z), c, s = t.piece['size'], abs(np.cos(t.pose[3])), abs(np.sin(t.pose[3]))
        h, at = np.array([(x * c + y * s) / 2, (x * s + y * c) / 2, 0]), np.array(t.pose[:3], 'f8')
        lo, hi = at - h, at + h + (0, 0, z)
        for key, V in made:
            o = np.minimum(hi, V.max(0)) - np.maximum(lo, V.min(0))
            lamp = key.startswith('Sconce')             # a small plain bracket: it has no point inside the board it goes through
            thin = key.split('-')[0] in ('Templates', 'Knots', 'Hangboards', 'Cords')
            if (o > (.012 if thin else .04)).all() and (lamp or ((V > lo + .02) & (V < hi - .02)).all(1).sum() > 10):
                out.append(f'{t.id} goes into {key}: {np.round(o, 2).tolist()}')
    return name, out


class Rooms(unittest.TestCase):
    def test_no_furniture_stands_in_a_fitting(self):
        from interior.rooms import ROOMS
        with ProcessPoolExecutor(4) as ex:
            self.assertEqual({}, {n: b for n, b in ex.map(bites, ROOMS) if b})

    @classmethod
    def setUpClass(cls):
        from interior.rooms import ROOMS
        b = RECORD['buildings']
        cls.buildings = b if isinstance(b, dict) else {x['id']: x for x in b}
        with ProcessPoolExecutor(4) as ex:
            cls.got = list(ex.map(judge, ROOMS))

    def test_a_room_behind_every_door(self):
        want = {k: sorted(d['id'] for d in v['doors']) for k, v in self.buildings.items() if v['doors'] and v.get('player_can_enter', True)}
        self.assertEqual(want, {n: d for n, _, _, d, *_ in self.got})

    def test_walked_lit_and_fit_to_furnish(self):
        self.assertEqual({}, {n: f for n, f, *_ in self.got if f})
        self.assertLessEqual(max(m for _, _, m, *_ in self.got), 5)

    def test_no_piece_over_the_budget(self):
        self.assertLessEqual(max(t for *_, t, _ in self.got), 6000)

    def test_every_face_is_turned_to_the_player(self):
        """In the game a face met from behind is a hole. A sheet's other side is drawn by interior/backs.py, a real hole is mended in its maker."""
        self.assertEqual({}, {n: b for n, *_, b in self.got if sum(b.values()) > .25})      # rims met edge on, from a few of thousands of eyes, are left

    def test_nothing_hung_goes_into_another_thing(self):
        from interior.rooms import ROOMS
        with ProcessPoolExecutor(4) as ex:
            self.assertEqual({}, {n: b for n, b in ex.map(cuts, ROOMS) if b})

    def test_the_record_is_this_build(self):
        c = json.loads((DRAFT / 'counts.json').read_text())
        self.assertEqual({n for n, *_ in self.got}, set(c['perRoom']))
        for n, q in c['perRoom'].items():
            self.assertLessEqual(q['triangles'], 190000, n)
            self.assertLessEqual(q['draws'], 1085, n)
            self.assertEqual([], json.loads((DRAFT / n / 'room.json').read_text())['faults'], n)

    def test_a_leaf_covers_its_opening(self):
        """The leaf is modelled from its hinge: hung there, its middle is the middle of the opening, and a pair meets in the middle."""
        from math import cos, sin
        for n in {n for n, *_ in self.got}:
            rec = json.loads((DRAFT / n / 'room.json').read_text())
            for d in rec['doors']:
                hung = [q for q in rec['refs'] if q['type'] == 'DOOR' and q['slot'] == d['slot']]
                self.assertEqual(len(hung), d['leaves'], n)
                wide = 1.20 if d['leaves'] == 1 else next(q['clear_width'] for q in self.buildings[n]['doors'] if q['id'] == d['slot']) / 2
                for i, q in enumerate(hung):
                    x, y = q['position'][0] / 70 + cos(-q['yaw']) * wide / 2, q['position'][1] / 70 + sin(-q['yaw']) * wide / 2
                    off = ((x - d['position'][0]) ** 2 + (y - d['position'][1]) ** 2) ** .5
                    self.assertAlmostEqual(off, 0 if d['leaves'] == 1 else wide / 2, delta=.01, msg=n)
                    if i == 0:                             # its outer face looks away from the room
                        a = -q['yaw']
                        self.assertGreater(sin(a) * (d['position'][0] - d['arrival'][0]) - cos(a) * (d['position'][1] - d['arrival'][1]), .9, n)

    def test_every_building_gives_the_player_something(self):
        from interior.gives import DAY, ALL, HOMES, ROWS
        self.assertEqual({n for n, *_ in self.got}, set(ROWS))
        self.assertFalse([n for n, r in ROWS.items() if not r['gives']])
        self.assertLessEqual(len(HOMES) / len(ROWS), .22)
        self.assertGreaterEqual(sum(r['open'] in (DAY, ALL) for r in ROWS.values()) / len(ROWS), .6)
        for n in ROWS:
            self.assertEqual(ROWS[n], json.loads((DRAFT / n / 'room.json').read_text())['gives'])

    def test_furnished(self):
        """What the rooms' own code furnishes stands without a fault, and the files in draft are the ones it gives now."""
        from interior import export, furnish, needs
        from interior.rooms import ROOMS
        for n in furnish.ROOMS:
            r = ROOMS[n]()
            rec = export.record(n, r, [], {})
            needs.mark(n, rec)
            f, faults, _, _ = furnish.furnish(n, r, rec)
            self.assertEqual(faults, [], n)
            self.assertEqual(json.loads((export.DRAFT / n / 'furnish.json').read_text())['things'], json.loads(json.dumps(f['things'])), n)


if __name__ == '__main__':
    unittest.main()

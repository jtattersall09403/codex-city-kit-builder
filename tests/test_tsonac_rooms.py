import json, sys, unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'kits/core'), str(ROOT / 'cities/tsonac')]
RECORD = json.loads((ROOT / 'cities/tsonac/rooms/fitted-to.json').read_text())
DRAFT = ROOT / 'cities/tsonac/draft/rooms'


def judge(name):
    from interior.rooms import ROOMS
    from roomcell.facing import turned
    from roomcell.prove import lights, prove, standards
    r = ROOMS[name]()
    return name, prove(r) + standards(r)[0], lights(r)[1], sorted(d['id'] for d in r.doors), max(sum(map(len, p.tri.values())) for p in r.pieces.values()), sum(turned(r).values())


class Rooms(unittest.TestCase):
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
        self.assertLessEqual(max(m for _, _, m, *_ in self.got), 4)

    def test_no_piece_over_the_budget(self):
        self.assertLessEqual(max(t for *_, t, _ in self.got), 6000)

    def test_every_face_is_turned_to_the_player(self):
        self.assertEqual({}, {n: b for n, *_, b in self.got if b > .005})

    def test_the_record_is_this_build(self):
        c = json.loads((DRAFT / 'counts.json').read_text())
        self.assertEqual({n for n, *_ in self.got}, set(c['perRoom']))
        for n, q in c['perRoom'].items():
            self.assertLessEqual(q['triangles'], 190000, n)
            self.assertLessEqual(q['draws'], 1085, n)
            self.assertEqual([], json.loads((DRAFT / n / 'room.json').read_text())['faults'], n)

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

"""The committed rooms of Thorn agree with the buildings outside: a room behind every door, each door once, inside the budgets, walked in its own collision. Needs no game file."""
import json, sys, unittest
from collections import Counter
from pathlib import Path

S = Path(__file__).resolve().parents[1]/'cities/thorn'
read = lambda n: json.loads((S/n).read_text())
B = read('buildings.json')['buildings']; ROOMS = {p.stem: json.loads(p.read_text()) for p in (S/'rooms').glob('*.json')}; COST = read('interior/budgets.json')
PLACED = [json.loads(v) for v in (S/'draft/rooms/placements.jsonl').read_text().splitlines()]


class ThornInterior(unittest.TestCase):
    def test_every_outside_door_opens_on_one_room(self):
        want = Counter(d['id'] for b in B if b['player_can_enter'] for l in b['lots'] for d in l['doors']); have = Counter(d['outside'] for d in read('draft/rooms/doors.json')); self.assertEqual(want, have)

    def test_records_match_the_build(self):
        self.assertEqual(set(ROOMS), set(COST['cells'])); self.assertEqual(set(ROOMS), {p['section'] for p in PLACED}); self.assertEqual({d['room'] for d in read('draft/rooms/doors.json')}, set(ROOMS))
        self.assertEqual(Counter(p['type'] for p in PLACED)['DOOR'], COST['totals']['doors'])

    def test_budgets(self):
        self.assertEqual(COST['totals']['over'], [])
        for k, c in COST['cells'].items(): self.assertTrue(c['triangles'] < 190874 and c['draws'] < 1085 and c['lights'] <= 44 and c['reach'] <= 6 and c['heaviest'][0] <= 6000 and c['things'] < 1486, k)

    def test_needs_named_in_rooms_exist(self):
        ids = {n['id'] for n in read('programme.json')['needs']}
        def served(x):
            if isinstance(x, dict): return [i for k, v in x.items() for i in (v if k == 'serves' and isinstance(v, list) else served(v))]
            return [i for v in x for i in served(v)] if isinstance(x, list) else []
        self.assertTrue(set(served(list(ROOMS.values()))) <= ids)

    def test_every_room_can_be_walked(self):
        sys.path.insert(0, str(S/'interior')); import walk
        self.assertEqual([(k, lost, f) for k, _, lost, f in walk.main() if lost or f], [])


if __name__ == '__main__': unittest.main()

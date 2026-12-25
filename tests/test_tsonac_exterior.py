"""The built city and its committed draft agree, and both sit inside the budgets."""
import json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'cities/tsonac/exterior'), str(ROOT / 'kits/core'), str(ROOT / 'kits/arnesian')]
D = ROOT / 'cities/tsonac/draft'
read = lambda n: json.loads((D / n).read_text())


class Draft(unittest.TestCase):
    def test_every_reference_has_a_base_and_its_own_id(self):
        bases = read('bases.json')
        refs = [json.loads(l) for f in (D / 'refs').glob('*.jsonl') for l in f.read_text().splitlines()]
        self.assertEqual(len({r['id'] for r in refs}), len(refs))
        for r in refs:
            self.assertIn(r['base'].split(':')[1], bases)
            self.assertEqual(r['cell'], [int(r['x'] // 4096), int(r['y'] // 4096)])
        self.assertEqual(len(refs), read('counts.json')['references'] + 1)      # and the Hist's stand-in, which has no model
        self.assertEqual([k for k in bases if k.endswith('Hist')], ['ARGTsoHist'])

    def test_door_slots_match_the_buildings_list(self):
        want = {d['id'] for b in json.loads((ROOT / 'cities/tsonac/buildings.json').read_text())['buildings'] for d in b['doors']}
        got = [d['slot'] for d in read('interactions.json')]
        self.assertEqual(sorted(got), sorted(want))

    def test_budgets(self):
        c = read('counts.json')
        self.assertLess(c['heaviestSquare']['triangles'], 700000)
        self.assertLess(c['heaviestSquare']['draws'], 2000)
        self.assertLessEqual(c['lamps']['lights'], 29)
        self.assertLessEqual(c['lamps']['mostAtOneSpot'], 6)
        for k, v in c['pieces'].items():
            self.assertLessEqual(v['shapes'], 11, k)      # lantern glass is a material of its own since 23 December; docs/skyrim-asset-methods.md allows 15
            self.assertLess(v['triangles'], 15000, k)
            if v['triangles'] > 300 and v['area']:
                self.assertLess(v['triangles'] / v['area'], 45, k)
        for k, b in read('bases.json').items():
            self.assertLess(max(b['obnd'][3] - b['obnd'][0], b['obnd'][4] - b['obnd'][1]), (27 if 'Xanmeer' in k else 23) * 70, k)

    def test_every_model_costs_what_skyrims_own_do(self):
        """docs/cost.md, measured on Skyrim's models: single things by the piece. Streets, docks and landmarks are priced in the built city below."""
        for k, v in read('counts.json')['pieces'].items():
            if k.startswith(('ARGTsoYard', 'ARGTsoRock')):
                self.assertLessEqual(v['triangles'], 1500, k)

    def test_every_space_can_be_walked_and_a_market_has_its_pitches(self):
        for s in read('spaces.json')['spaces']:
            self.assertTrue(s['ways_in'], s['id'])
            if s['id'] in ('market', 'quay'):
                self.assertGreaterEqual(len(s['pitches']), 4)


    def test_every_space_is_dressed_without_a_fault_and_from_this_city(self):
        import ts_dress
        self.assertEqual(ts_dress.stale([s['id'] for s in read('spaces.json')['spaces']]), [], 'run ts_dress.py: these spaces were laid from an older city, list or table')
        refs = {r['what'] for f in (D / 'refs').glob('*.jsonl') for r in map(json.loads, f.read_text().splitlines())}
        for s in read('spaces.json')['spaces']:
            f = json.loads((D / 'outdoors' / s['id'] / 'furnish.json').read_text())
            self.assertEqual(f['faults'], 0, s['id'])
            self.assertTrue(f['things'] or f['left_free'], s['id'])
            for i in f['in_refs']:
                self.assertIn(f"yard/{s['id']}/{i}", refs)
            for q in json.loads((D / 'outdoors' / s['id'] / 'room.json').read_text())['people']:
                self.assertTrue(q['at'].startswith(('counter-', 'built bench')) or q['at'] in {r['id'] for r in f['things']}, q)


class Cost(unittest.TestCase):
    def test_a_house_is_drawn_in_few_pieces(self):
        """docs/cost.md: nine sheets a model. The two houses with hides hung on them and the temple have ten."""
        c = json.loads((D / 'cost.json').read_text())
        self.assertEqual({}, {k: len(v['sheets']) for k, v in c.items() if len(v['sheets']) > (10 if k in ('ARGTsoQuayHouse', 'ARGTsoFruitReturn') or 'Xanmeer' in k else 9)})


class Built(unittest.TestCase):
    def test_faces_and_thresholds(self):
        import ts_build as B, ts_check
        c = B.city()
        self.assertEqual(ts_check.winding(c), {})
        self.assertEqual(ts_check.doors(c), [])
        self.assertEqual(ts_check.smeared(c), {})
        self.assertEqual(ts_check.rocks(c), [])
        import ts_rocks
        for k, m in ts_rocks.shapes().items():          # the scatter's fixed sizes still fit the shapes
            self.assertLess(abs(m.reach - ts_rocks.REACH[k]), .15, k)
        n, worst = ts_check.through(c)          # nobody in a street looks through the back of a face, which the game does not draw
        self.assertLess(n, 10, worst[:5]); self.assertLess(worst[0][0] if worst else 0, 1., worst[:5])       # thousandths of the view all round
        self.assertEqual(ts_check.shut(c), {})
        self.assertEqual({}, {k: (n, lim) for k, n, lim, *_ in ts_check.cost(c) if n > lim and not k.startswith('Street_')})        # docs/cost.md
        self.assertEqual({}, {t: v for t, v in ts_check.tiles(c).items() if v[0] > max(v[1], 100)})
        self.assertLess(c.buried, 50)            # a stone that is drawn but not solid shows up as eyes inside it
        self.assertGreater(len(c.rocks), 100)
        n = sum(len(m.arrays()) for m in c.mesh.values())
        self.assertLess(n, 600)


if __name__ == '__main__':
    unittest.main()

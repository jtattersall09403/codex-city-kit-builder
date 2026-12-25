"""The committed Thorn hand-over agrees with itself: doors, ids, spaces, land and limits. Needs no game file."""
import json, math, unittest
from collections import Counter
from pathlib import Path
import numpy as np

S = Path(__file__).resolve().parents[1]/'cities/thorn'; D = S/'draft'
rows = lambda n: [json.loads(v) for v in (D/n).read_text().splitlines()]
read = lambda n: json.loads((D/n).read_text())


class ThornDraft(unittest.TestCase):
    def test_ids_and_models(self):
        bases = read('bases.json'); all_ = rows('refs.jsonl'); self.assertEqual(len({r['id'] for r in all_}), len(all_)); self.assertTrue({r['key'] for r in all_} <= set(bases))
        self.assertLess(len(bases), 350); self.assertTrue(all(b['model'].endswith(k+'.nif') for k, b in bases.items()))

    def test_every_door_once(self):
        b = json.loads((S/'buildings.json').read_text())['buildings']; b = b.values() if isinstance(b, dict) else b
        want = Counter(d['id'] for q in b for l in q['lots'] for d in l['doors']); have = Counter(d['slot'] for d in read('interactions.json') if d['kind'] == 'entry'); self.assertEqual(want, have)

    def test_land(self):
        g = np.load(D/'land.npz'); z, w = g['z'], g['weight']; self.assertTrue((z % 8 == 0).all()); self.assertLessEqual(max(np.abs(np.diff(z, axis=a)).max() for a in (0, 1)), 127*8)
        self.assertEqual(max(w[0].max(), w[-1].max(), w[:, 0].max(), w[:, -1].max()), 0); self.assertGreater(g['y'][0], g['y'][-1]); self.assertTrue(np.allclose(np.diff(g['x']), 128, atol=.05))

    def test_spaces(self):
        s = read('spaces.json')['spaces']; self.assertEqual(len(s), 58)          # the fort's three are its own session's
        for q in s: self.assertTrue(q['use'] and q['for'] and len(q['outline']) > 2 and q['views'], q['id'])

    def test_needs_are_met(self):
        ids = {n['id'] for n in json.loads((S/'programme.json').read_text())['needs']}; spots = read('spots.json'); self.assertEqual(len({q['id'] for q in spots}), len(spots)); self.assertTrue({q['need'] for q in spots} <= ids)
        b = json.loads((S/'buildings.json').read_text())['buildings']; met = {i for q in b+read('spaces.json')['spaces'] for i in q['serves']} | {q['need'] for q in spots}; self.assertTrue(met <= ids); self.assertEqual(ids-met, {'homes', 'gates', 'nine', 'fort-jetty', 'fort-toll', 'fort-services', 'fort-cells'} & (ids-met))

    def test_lights_and_counts(self):
        n = read('counts.json'); self.assertEqual(n['lights'], sum(l['light'] for l in read('fires.json'))); self.assertGreaterEqual(n['occluders'], 40); self.assertLess(n['far_share'], .2); self.assertEqual(n['placements'], sum(not r.get('stand_in') for r in rows('refs.jsonl')))


if __name__ == '__main__': unittest.main()

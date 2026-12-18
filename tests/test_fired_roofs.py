"""Detached roof finish trials with an actual sloping terrace and chimney opening."""
from pathlib import Path
import sys
import unittest
from hashlib import sha256
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for d in ('kits/core', 'kits/blackwood', 'kits/materials', 'targets/skyrim-argonia', 'review'):
    sys.path.append(str(ROOT/d))
import compose, roofing, settlement
from fabric import Fabric


class DistantRoofTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        trial = dict(site=[
            dict(id='Rib', recipe='market-row', pose=[0,0,0,0], parameters=dict(
                plots=[dict(name='Shop', width=3, chimney=True),
                       dict(name='Office', width=4, chimney=False)],
                knots=[[0,3.5],[6.3,3.94],[22.4,4.27]])),
            dict(id='Hall', recipe='council', pose=[0,28,0,13], parameters=dict(temple=True))])
        cls.layout = compose.compile_plan(trial)
        cls.original = settlement.registry(cls.layout)
        cls.keys = roofing.fired_roof_keys(cls.layout)
        cls.selected = roofing.fired_distant(cls.original, cls.keys)

    def shape(self, key, lib, profile='game', lod=1):
        f = Fabric(key, lod, profile=profile)
        lib[key](f)
        self.assertFalse(hasattr(f,'distant_ceramic'))
        return f

    def test_cuts_and_materials(self):
        self.assertEqual(len(self.keys), 4)
        self.assertTrue({'MarketWalk','Hip3x3'} <= self.keys)
        for key in self.keys:
            with self.subTest(key=key):
                base = self.shape(key, self.original)
                other = self.shape(key, self.selected)
                self.assertNotIn('clay',other.faces)
                self.assertEqual(set(other.faces), (set(base.faces)-{'clay'}) | {'fired'})
                self.assertEqual(base.sockets, other.sockets)
                self.assertEqual(base.hulls, other.hulls)
                self.assertGreater(len(other.faces['fired']), len(base.faces['clay']))
                for p, q, _ in other.faces['fired']:
                    # Metric projection on a local plane. The stock profile
                    # introduces relief and rounds positions later.
                    self.assertTrue(np.isfinite(p).all())
                    self.assertLess(np.max(np.abs(np.linalg.norm(np.diff(p,axis=0),axis=1)-
                                                   np.linalg.norm(np.diff(q,axis=0),axis=1))), 1.e-7)
        with self.assertRaises(ValueError):
            roofing.fired_distant(self.original, ['Leaf'])

    def test_near_and_source_unchanged(self):
        def digest(f):
            result = sha256()
            for key, values in sorted(f.faces.items()):
                result.update(key.encode())
                for p,q,s in values:
                    for v in (p,q,s):
                        result.update(np.asarray(v,'<f8').tobytes())
            return result.hexdigest()
        for profile, lod in [('game',0), ('source',1), ('source',0)]:
            key = 'MarketWalk'
            self.assertEqual(digest(self.shape(key,self.original,profile,lod)),
                             digest(self.shape(key,self.selected,profile,lod)))


if __name__ == '__main__':
    unittest.main()

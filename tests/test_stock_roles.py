"""Construction evidence distinguishes deployments, trial counts and physical roles."""
import functools
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/folder))

import stock_roles


class Roles(unittest.TestCase):
    def test_related_and_distinct(self):
        import settlement,compose
        lib=settlement.registry([])
        lib.update(compose.variants([["RubStone"],["RubPost"]],lib))
        family=lambda k:stock_roles.builder(lib[k])
        self.assertEqual(family('DucalGate'),family('DucalReturn'))
        self.assertEqual(family('Coaster'),family('Lighter'))
        self.assertEqual(family('EaveRipple'),family('EaveSpate'))
        self.assertNotEqual(family('RubPost'),family('RubStone'))
        self.assertNotEqual(family('Gable'),family('Hip3x3'))
        self.assertNotEqual(family('Thatch'),family('Saxhleel'))
        self.assertEqual(stock_roles.builder(functools.partial(lib['Stair'])),family('Stair'))

    def test_counts(self):
        with tempfile.TemporaryDirectory() as work:
            path=Path(work)/'refit.json'
            trials=[dict(recipe='customs',args={},placements=2,orientations=4),
                    dict(recipe='shelter',args={},placements=2,orientations=4)]
            path.write_text(json.dumps(dict(trials=trials)))
            data,_,_=stock_roles.roster(path)
            self.assertEqual(data['placements'],4)
            self.assertEqual(data['singleBuilderKeys'],['Dado','Strongbox','Thatch','Trestle'])
            trials[1]['placements']=3
            path.write_text(json.dumps(dict(trials=trials)))
            with self.assertRaisesRegex(ValueError,'stale trial'):
                stock_roles.roster(path)

    def test_reject_noncallable(self):
        with self.assertRaises(TypeError):
            stock_roles.builder(None)


if __name__=='__main__':
    unittest.main()

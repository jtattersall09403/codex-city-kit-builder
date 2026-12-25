"""Optional interior washes retain the existing 3.6 m chart and plaster response."""
from pathlib import Path
import json, os, sys, unittest
from unittest.mock import patch
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for source in ('kits/core','kits/materials'):
    sys.path.append(str(ROOT/source))
from fabric import Fabric
import finish, relief, soiling, solids

PAIRS = [('plaster','dreslime'), ('ochre','dresochre')]


class InteriorWash(unittest.TestCase):
    def test_optional_responses(self):
        manifest = ROOT/'cities/gideon/kit.json'
        recipes = json.loads(manifest.read_text()).get('materialRecipes',[]) if manifest.exists() else []
        for old,new in PAIRS:
            self.assertNotIn(new, recipes)
            self.assertNotIn(new, finish.refreshed_fields())
            self.assertIn(new, solids.OPAQUE)
            self.assertEqual(finish.profiles[new], finish.profiles[old])
            self.assertEqual(soiling.MATERIALS[new], soiling.MATERIALS[old])
            self.assertEqual(relief.lookup[new], relief.lookup[old])

    @patch.dict(os.environ, KEEP_BURIED='1', MASTER='', SURFACE_DETAIL='assembly')
    def test_wall_chart(self):
        meta = json.loads((ROOT/'kits/materials/scales.json').read_text())
        for old,new in PAIRS:
            self.assertEqual(meta[new][:2], [3.6,38])
            for profile in ('source','game'):
                for level in (0,1):
                    def sample(key):
                        stock = Fabric('WashTest',level,profile=profile)
                        with stock.at(1.07,-.47,.44,.32):
                            stock.box(key,0,0,.61,1.18,.21,1.22,.006)
                        return stock.pack(meta)[key]
                    np.testing.assert_array_equal(sample(old), sample(new))


if __name__=='__main__':
    unittest.main()

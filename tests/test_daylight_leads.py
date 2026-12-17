"""A game lead and the glazing beneath it belong to a single opening."""
from pathlib import Path
import sys, unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood'):
    sys.path.append(str(ROOT/path))
from daylight import components, plates, lead_strip
from fabric import Fabric
from quarries import pane

class QuarrySurvey(unittest.TestCase):
    def test_leads_preserve_near_and_far_window_count(self):
        for profile in ('game','source'):
            for lod in (0,1):
                with self.subTest(profile=profile,lod=lod):
                    f=Fabric('TwoWindows',lod,profile=profile)
                    for sign in (-1,1):
                        with f.at(sign*.82,0,0,.73*sign):
                            pane(f,0,.0,1.73,1.16,.045,1.44,visible=sign,shift=(.395,.501))
                    xyz=f.pack({'quarry':[1.62],'iron':[1.]})['quarry'][:,:3]
                    strips=[v for v in components(xyz) if lead_strip(v)]
                    self.assertEqual(bool(strips),profile=='game' and lod==0)
                    rows=plates({'TwoWindows':{'quarry':xyz}})['TwoWindows']
                    self.assertEqual(len(rows),2)
                    np.testing.assert_allclose([r['center'] for r in rows],
                                               [[-.82,0,1.73],[.82,0,1.73]],atol=.002)

    def test_preserve_distinct_neighbouring_glass(self):
        # Two close windows must remain distinct candidates for the daylight check.
        f=Fabric('Pair',profile='game')
        for x in (-.25,.25):
            pane(f,x,0,1.71,.35,.034,.63)
        xyz=f.pack({'quarry':[1.62],'iron':[1.]})['quarry'][:,:3]
        rows=plates({'Pair':{'quarry':xyz}})['Pair']
        self.assertEqual(len(rows),2)
        self.assertTrue(all(r['extent'][0]>.34 for r in rows))

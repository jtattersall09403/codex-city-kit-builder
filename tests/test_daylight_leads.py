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

    def test_detached_face_sheet_is_one_opening(self):
        # A screen box turned to both cheeks of a cabin keeps one candidate each,
        # even where its outer face is a separate sheet a hair off the solid.
        solid=np.array([[x,y,z] for x in (0,.047) for y in (0,1.514) for z in (0,.546)],float)
        box=solid[[0,1,3,0,3,2,4,5,7,4,7,6,0,1,5,0,5,4,2,3,7,2,7,6,0,2,6,0,6,4,1,3,7,1,7,5]]
        sheet=np.array([[.0471,.001,.001],[.0471,1.513,.001],[.0471,1.513,.545],[.0471,.001,.001],[.0471,1.513,.545],[.0471,.001,.545]])
        far=box+[0,1.775,0]
        rows=plates({'Cheek':{'quarry':np.concatenate([box,sheet+[.0007,0,0],far])}})['Cheek']
        self.assertEqual(len(rows),2)
        self.assertTrue(all(r['extent'][0]>.046 for r in rows))

class Decisions(unittest.TestCase):
    def test_reviewed_instruction_stays_with_its_opening(self):
        from daylight import decide
        def rooms():
            return {'Lodge':{'openings':[dict(id='L/roof/0/0,0,5813',state='paired',position=[0,0,5.813]),
                dict(id='L/roof/1/0,0,5812',state='review-screen',position=[0,0,5.8124]),dict(id='L/well/2/1,2,3',state='review-well',position=[.001,.002,.003])]}}
        note=dict(decision='diffuse',light='one cool fill',basis='crown cap present',at=[0,0,5.813])
        result=rooms();totals=decide(result,{'L/roof/1':note})
        self.assertEqual(totals,dict(decided={'diffuse':1},undecided=1))
        self.assertEqual(result['Lodge']['openings'][1]['decision'],{k:note[k] for k in ('decision','light','basis')})
        self.assertEqual(result['Lodge']['openings'][1]['state'],'review-screen')
        # A paired window, an unknown or moved opening and a loose note are all stale.
        for bad in ({'L/roof/0':note},{'L/roof/9':note},{'L/roof/1':dict(note,at=[0,.03,5.813])},
                    {'L/roof/1':dict(note,decision='glow')},{'L/roof/1':dict(decision='diffuse')}):
            with self.assertRaises(ValueError):decide(rooms(),bad)

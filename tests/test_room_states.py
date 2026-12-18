"""Interaction probes remain separate from original navigation evidence."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/blackwood','kits/materials','cities/gideon','review','src'):
    sys.path.append(str(ROOT/sub))
from copy import deepcopy
import homestead

class TestFit(unittest.TestCase):
    def spec(self):
        return dict(walls=[['WDW','SS','SWW','SS'],['WWW','SS','SWW','SS']],
            style=['ochre','brick'],trade='scribe',paving='flags',rank=2,
            functions=['scribe seat','writing idle'],flue=[-3.1872,.511])
    def test_measurement(self):
        h=self.spec()
        before=homestead.House('Cross',h).room()
        h['occupancyFit']={'checks':{'work':[-2.11,-1.769,.019]},
                            'places':{'scribe seat':[-3.134,-1.784,.021,3.14]}}
        after=homestead.House('Cross',h).room()
        for k in ('arrival','transform','parts','routes'):self.assertEqual(before[k],after[k])
        self.assertEqual(after['checks']['work'],h['occupancyFit']['checks']['work'])
        self.assertEqual([s['extent'] for s in before['reserves']],[s['extent'] for s in after['reserves']])
    def test_unmeasured(self):
        for bad in [{'checks':{'foot0':[0,.4,0]}},{'places':{'absent':[0,.4,0,0]}},
                    {'places':{'scribe seat':[100,.4,0,0]}},{'checks':{'work':[0,.4,float('nan')]}}]:
            with self.assertRaises(ValueError):homestead.House('Cross',{**self.spec(),'occupancyFit':bad})
    def test_thin_work_view(self):
        # Unseen one-bay plan, glazed on the street beside the eye.
        h=homestead.House('Cross',{**self.spec(),'walls':[['DWWW','S','SSWS','S']]})
        eye,aim,_=h.views['Work']
        self.assertEqual(eye[1],0)
        self.assertGreater(h.W-eye[0],.6)
        self.assertLess(abs(aim[1]),h.D-.3)
    def test_conditional(self):
        try:from room_occupancy import claims,scenario
        except ImportError:self.skipTest('Missing roomcheck dependencies')
        room=dict(shell='Arena',arrival=[0,-2.,0.,0.],checks={'owner':[1.,1.,0.]},
            objects={'seat':[1.,1.,0.,1.,1.,1.8],'cell gate':[0,0,0,2.,.2,2.1]},
            reserves=[dict(role='foe marker',position=[-1.,1.,0.,0.],extent=[.92,.92,1.84])])
        old=deepcopy(room);city={'layout':[]}
        baseline=claims(room,city)
        self.assertEqual(len(baseline['solids']),24)
        self.assertTrue(baseline['conflicts'])
        extra=scenario(room,city,{'seats':{'owner':[1.,-.1,0.]},'open':['cell gate'],
            'secondary':{'origin':'arrival','markers':['reserves/0/foe marker']}})
        self.assertEqual(room,old)
        self.assertEqual(len(extra['solids']),12)
        self.assertFalse(extra['conflicts'])
        self.assertIn('reserves/0/foe marker',extra['secondary']['markers'])
        for invalid in ({'open':['seat']},{'scale':2},{'seats':{'owner':[9,0,0]}},{'open':['gate']}):
            with self.assertRaises(ValueError):scenario(room,city,invalid)
if __name__=='__main__':unittest.main()

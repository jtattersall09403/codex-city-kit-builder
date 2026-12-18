"""No installed site, map bake or world geometry required. Needs grain.cpp and Embree."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys,unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for sub in ('review','kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/sub))

import stock_trial as trial


def panel(f):
    f.box('wicker',0,0,1.2,2.4,.18,2.4,hit=True)
    f.socket('bearing',0,0,1.2)

def shallow(f):
    f.box('wicker',0,0,1.2,2.4,.08,2.4,hit=True)

def hidden(f):
    f.box('wicker',0,0,1.2,4.,1.4,3.2)

def layout(angle=0):
    return [['Panel',3,4,2,angle,'House',.97,1.2,1],
            ['Screen',3,4,2,angle,'Adjacent',1,1,1]]


class LocalTrial(unittest.TestCase):
    def setUp(self):
        td=TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.path=Path(td.name)
        (self.path/'index.json').write_text(json.dumps({'wicker':[1.2]}))
        self.lib={'Panel':panel,'Screen':hidden,'Stub':shallow}

    def run_trial(self,rows,name='first',**opts):
        return trial.trial(rows,self.lib,'Panel',self.path,self.path/name,
                           views=8,width=64,pixels=0,**opts)

    def test_fully_occluded(self):
        report=self.run_trial(layout(.329),include=['Adjacent'])
        for level in report['levels']:
            a=level['results'][0]
            s=a['samples']
            self.assertEqual(s['isolatedFront'],s['occluded'])
            self.assertEqual(a['visibleTriangles'],0)
            self.assertGreater(a['occludedOnlyTriangles'],0)
            self.assertIn('no contextual front evidence',a['alerts'])

    def test_alternative_drops_socket_and_moves_face(self):
        report=self.run_trial(layout(),budget=4,replace='Stub')
        self.assertEqual(len(report['levels']),2)
        for level in report['levels']:
            diff=level['substitution']
            self.assertFalse(diff['collisionEqual'])
            self.assertEqual(diff['lostSockets'],[['bearing',0.,0.,1.2,0.]])
            self.assertGreater(diff['depthSamples']['shifted'],0)
            a,b=level['results']
            self.assertIn('triangle budget exceeded',a['alerts'])
            self.assertGreater(a['samples']['lossToEmpty'],0)
            self.assertEqual(a['samples']['lossToEmpty'],a['samples']['front'])
            self.assertNotEqual(a['geometry'],b['geometry'])
            self.assertEqual(sum(p['triangles']for p in a['families']),a['triangles'])
            self.assertEqual(sum(a[k+'Triangles']for k in ('visible','occludedOnly','unresolved')),a['triangles'])
        with self.assertRaises(FileExistsError):self.run_trial(layout())

    def test_coincident_and_rotated(self):
        rows=layout(.858)
        rows[1]=rows[0].copy()
        report=self.run_trial(rows,use=2)
        a=report['levels'][0]['results'][0]['samples']
        self.assertGreater(a['contact'],0)
        self.assertEqual(a['front'],0)
        self.assertEqual(report['ordinal'],1)
        with self.assertRaises(ValueError):self.run_trial(rows,name='second',host='Outer')

    def test_only_collision_changes(self):
        def variant(f):
            panel(f)
            f.hit(0,0,0,1,.28,.1)
        report=self.run_trial(layout(),replace=('Panel',variant))
        for level in report['levels']:
            diff=level['substitution']
            self.assertTrue(diff['meshEqual'])
            self.assertTrue(diff['ownerEqual'])
            self.assertFalse(diff['collisionEqual'])
            self.assertEqual(diff['lostSockets'],[])
            for k in ('shifted','lost','gained'):self.assertEqual(diff['depthSamples'][k],0)

    def test_half_and_badging(self):
        v=np.zeros((3,8))
        v[:,6:]=[[1.,1.],[1.000013,1.],[1.,2.]]
        self.assertEqual(trial.channel({'wicker':(v,[0])})['wicker']['halfCollapse'],1)

if __name__=='__main__':unittest.main()

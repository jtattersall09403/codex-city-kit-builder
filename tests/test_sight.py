"""Small deterministic Embree scenes for replacement inspection stations."""
from contextlib import chdir
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'kits/core'),str(ROOT/'review')]
try:
    import sight
except ModuleNotFoundError as error:
    if error.name!='embreex':raise
    sight=None
finally:
    del sys.path[:2]


def box(x,y,z):
    vertices=np.array([[-x,-y,0],[x,-y,0],[x,y,0],[-x,y,0],
                       [-x,-y,z],[x,-y,z],[x,y,z],[-x,y,z]])
    faces=[]
    for a,b,c,d in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        faces.extend([a,b,c,a,c,d])
    packed=np.zeros((len(faces),8),dtype='<f4')
    packed[:,:3]=vertices[faces]
    return packed


@unittest.skipUnless(sight,'Install embreex for camera tests')
class Sightlines(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(chdir(folder.name))
        Path('atlas').mkdir()
        self.pose=[[0,-2,1.654],[0,0,1.45],31]
        self.grid=sight.field(40)

    def scene(self,*items):
        layout=[]
        pieces={}
        with Path('atlas/city0.bin').open('wb') as output:
            for name,origin,mesh in items:
                layout.append([name,*origin,0,name,1,1,1])
                pieces[name]={'0':[['mat',output.tell(),len(mesh)]]}
                output.write(mesh.tobytes())
        Path('atlas/city.json').write_text(json.dumps(dict(layout=layout,pieces=pieces)))
        return sight.District()

    def test_tower_eye_outside_and_repeatable(self):
        d=self.scene(('Tower',[0,0,0],box(4,4,12)))
        _,prior=d.test([self.pose],[0],self.grid)
        self.assertIn('reverse faces',sight.concern(prior[0],[0]))
        def choose():
            return sight.fallback(d,self.pose,[0],'Edge',dict(kind='Tower'),self.grid,{})
        chosen,metrics=choose()
        self.assertEqual(chosen,choose()[0])
        self.assertEqual(chosen[0][2],self.pose[0][2])
        self.assertGreater(max(abs(v) for v in chosen[0][:2]),4)
        self.assertFalse(sight.concern(metrics,[0]))
        self.assertGreater(metrics[1],.2)

    def test_occluder_cannot_stand_in_for_the_target(self):
        d=self.scene(('Token',[0,0,1],box(.12,.12,.2)),('Mass',[0,0,0],box(4,4,8)))
        for role in ('Block','Edge'):
            self.assertIsNone(sight.fallback(d,self.pose,[0],role,dict(kind='Token'),self.grid,{}))

    def test_zone_restricts_shared_paving_and_preserves_low_foot_eye(self):
        d=self.scene(('Paving',[0,0,-.1],box(10,10,.1)))
        item=dict(label='Ground Small court',kind='open space',point=[0,0,0])
        geom=dict(type='Polygon',coordinates=[[[.6,-2],[2,-2],[2,2],[.6,2],[.6,-2]]])
        zones={'Small court':dict(geometry=geom)}
        pose=[[.78,-1.12,.46],[0,0,0],38]
        chosen,metrics=sight.fallback(d,pose,[0],'Foot',item,self.grid,zones)
        self.assertEqual(chosen[0][2],.46)
        self.assertGreater(chosen[1][0],.6)
        self.assertLess(chosen[1][0],2)
        self.assertFalse(sight.concern(metrics,[0]))
        self.assertIsNone(sight.fallback(d,pose,[0],'Foot',item,self.grid,{}))

    def test_fallback_keeps_close_eye_level_and_named_threshold(self):
        d=self.scene(('Fixture',[0,0,0],box(.5,.4,5)))
        for role in ('Edge','Return','Front'):
            chosen,metrics=sight.fallback(d,self.pose,[0],role,dict(kind='Fixture'),self.grid,{})
            self.assertEqual(chosen[0][2],self.pose[0][2])
            self.assertFalse(sight.concern(metrics,[0]))
        self.assertIsNone(sight.fallback(d,self.pose,[],'ThresholdTenement22',dict(kind='view'),self.grid,{}))

    def test_measured_arrival_and_floor_limit(self):
        d=self.scene(('Paving',[0,0,-.1],box(10,10,.1)))
        zone=dict(geometry=dict(type='Polygon',coordinates=[[[5,5],[6,5],[6,6],[5,6],[5,5]]]))
        point=np.array([0.,0.,0.])
        surface=dict(arrival=point.tolist(),low=-.02,high=.02)
        pts=sight.paving(d,[0],point,zone,surface)
        self.assertEqual(len(pts),1)
        np.testing.assert_allclose(pts[0],point,atol=1e-6)
        surface.update(low=.4,high=.7)
        self.assertEqual(len(sight.paving(d,[0],point,zone,surface)),0)

    def test_deck_inspection_above_actual_open_water(self):
        d=self.scene(('Abutment',[0,0,0],box(1.2,1.2,2.4)),
                     ('Deck',[0,0,2.4],box(3.1,3.1,.2)),
                     ('Water',[0,0,-.06],box(10,10,.06)))
        pose=[[0,-2,4.254],[0,0,4.05],31]
        station,metrics=sight.fallback(d,pose,[0],'Edge',dict(kind='Abutment'),self.grid,{})
        self.assertAlmostEqual(station[0][2],1.654,places=5)
        self.assertGreater(max(abs(v) for v in station[0][:2]),3.1)
        self.assertFalse(sight.concern(metrics,[0]))
        d.names[2]=('Stone','Block')
        self.assertIsNone(sight.fallback(d,pose,[0],'Edge',dict(kind='Abutment'),self.grid,{}))

    def test_established_pose_and_locked_camera_do_not_drift(self):
        self.scene(('Wall',[0,0,0],box(6,.4,6)))
        Path('Review').mkdir()
        Path('survey').mkdir()
        poses={'Wall-Edge':self.pose,'ThresholdTenement22':[[0,0,1.65],[0,1,1.65],25]}
        reg={'Wall':dict(placements=[0],views=['Wall-Edge'],kind='Wall'),
             'Scene-ThresholdTenement22':dict(placements=[],views=['ThresholdTenement22'],kind='view')}
        Path('Review/register.json').write_text(json.dumps(reg))
        Path('survey/checks.json').write_text(json.dumps(poses))
        Path('survey/spaces.json').write_text('{"zones":[]}')
        modules=dict(dependencies=SimpleNamespace(sample=lambda *_:None),
                     scrutiny=SimpleNamespace(build_hash=lambda:None))
        with patch.dict(sys.modules,modules):
            sight.run()
        result=json.loads(Path('survey/checks.json').read_text())
        self.assertEqual(poses,result)
        log=json.loads(Path('Review/sight.json').read_text())
        self.assertFalse(log['Wall-Edge']['concerns'])
        self.assertIn('reverse faces',log['ThresholdTenement22']['concerns'])

    def test_named_sign_must_be_the_first_hit(self):
        d=self.scene(('MarkShears',[0,0,0],box(4,.1,4)))
        def select():
            return sight.fallback(d,self.pose,[],'ReverseShears',dict(kind='view'),self.grid,{})
        self.assertIsNotNone(select())
        d.names[0]=('Other','West')
        self.assertIsNone(select())

    def test_original_concern_cutoffs(self):
        self.assertEqual(sight.concern([.015,0,.14,.28],[1]),[])
        self.assertEqual(sight.concern([.014,0,.141,.281],[1]),
                         ['near occlusion','reverse faces','little visible subject'])
        self.assertEqual(sight.concern([.149,0,0,0],[]),['little geometry'])

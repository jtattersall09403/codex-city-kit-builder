"""Deterministic image-space checks using a tiny triangle fixture."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import sys
import unittest
import numpy as np

for p in ('review','tools','kits/core'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/p))
import material_hits as hits


class MaterialHits(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        (self.root/'finish.py').write_text("assign('oak',.7)\nassign('iron',.4)\n")
        self.atlas=self.root/'atlas'
        self.atlas.mkdir()
        self.pose=[[0,-4,0],[0,0,0],-8]

    def model(self,rows):
        pieces={}
        packed=[]
        for i,(key,mat) in enumerate([('Board','oak'), ('Other','iron'), ('Side','oak')]):
            points=[]
            for x,z in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
                v=[x,0,z,0,-1,0,x,z] if key!='Side' else [0,x,z,1,0,0,x,z]
                points.append(v)
            packed+=points
            pieces[key]={str(k):[[mat,i*6*32,6]] for k in [0,1]}
        for i in [0,1]:
            np.array(packed,'<f4').tofile(self.atlas/f'city{i}.bin')
        d=dict(pieces=pieces,layout=[[*r,'part',*s] for r,s in rows])
        (self.atlas/'city.json').write_text(json.dumps(d))
        self.registry=hits.review.inventory(self.atlas,self.root,source=self.root)

    def report(self,level=0):
        cam=dict(view='Sample',level=level,pose=self.pose,aspect=4/3,size=[16,12])
        return hits.analyse(self.atlas,self.registry,cam)

    def test_moved_scaled_quarter_turn(self):
        self.model([(('Side',.5,0,-.5,np.pi/2),(1,2,.5))])
        for lens in [-8,18]:
            self.pose[2]=lens
            for level in [0,1]:
                report=self.report(level)
                self.assertEqual(report['background'],176)
                row,=report['hits']
                self.assertEqual(row['pixels'],16)
                self.assertEqual(row['bounds'],[5,6,13,8])
                self.assertEqual(row['level'],('near','far')[level])
                self.assertEqual(row['scale'],(1,2,.5))

    def test_occlusion_and_near_plane(self):
        self.model([(('Board',0,0,0,0),(1,1,1)),
                    (('Other',0,1,0,0),(1,1,1)),
                    (('Other',0,-3.99,0,0),(1,1,1))])
        for lens in [-8,18]:
            self.pose[2]=lens
            with patch.object(hits,'CHUNK',1),patch.object(hits,'TILE',13):
                report=self.report()
            row,=report['hits']
            self.assertEqual(row['material'],'oak')
            self.assertEqual(row['pixels'],16)
            self.assertEqual(row['placements'][0]['ordinal'],0)
            self.assertEqual(report['detailRasterSHA256'],self.report()['detailRasterSHA256'])

    def test_disjoint_placements_witness(self):
        left,right=[(('Board',x,0,0,0),(1,1,1)) for x in (-2,2)]
        self.model([left,right])
        d=self.report()
        row,=d['hits']
        self.assertEqual(row['pixels'],32)
        self.assertEqual(row['bounds'],[2,4,14,8])
        self.assertEqual([p['pixels'] for p in row['placements']],[16,16])
        self.assertNotIn(row['witness'][0],range(6,10))
        self.model([right,left])
        self.assertEqual(d['detailRasterSHA256'],self.report()['detailRasterSHA256'])

    def test_stale_or_absent_detail_rejected(self):
        self.model([(('Board',0,0,0,0),(1,1,1))])
        with patch.dict(self.registry,details=[]),self.assertRaisesRegex(ValueError,'absent'):
            self.report()
        with open(self.atlas/'city0.bin','r+b') as f:
            f.seek(24)
            f.write(np.array([.25],'<f4').tobytes())
        with self.assertRaisesRegex(ValueError,'geometry or UVs'):
            self.report()


if __name__=='__main__':
    unittest.main()

"""Verify geometry, surface and capture identities independently."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import numpy as np

root=Path(__file__).resolve().parents[1]
for path in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia'):
    sys.path.insert(0,str(root/path))
from stock_evidence import check_job,lenses
from stock_gallery import observe,pose
import finish,stock_lens

class Gallery(unittest.TestCase):
    def test_map_override_pigment_and_edited_still(self):
        with TemporaryDirectory() as td:
            base=Path(td)
            maps=base/'overlay'
            maps.mkdir()
            for file in ['cedar.png','cedar_n.png']:
                (maps/file).write_bytes(file.encode())
            jpg=base/'view0001.jpg'
            jpg.write_bytes(b'image')
            record=base/'view0001.json'
            hashes=[hashlib.sha256((maps/f).read_bytes()).hexdigest() for f in ['cedar.png','cedar_n.png']]
            d=dict(zone='room',key='rack',lod=0,geometry='trial',materials={'redcedar':hashes},
                   pigments={'redcedar':stock_lens.stain_digest('redcedar')},
                   imageSHA256=hashlib.sha256(jpg.read_bytes()).hexdigest())
            record.write_text(json.dumps(d))
            def status(overlay):
                return lenses(base,[],overlay,[base])[1][0]['status']
            self.assertEqual(status(None),'maps changed')
            self.assertEqual(status(maps),'unmatched')
            with patch.dict(finish.STAINS['redcedar'],deep=[10,11,12]):
                self.assertEqual(status(maps),'pigment changed')
            jpg.write_bytes(b'changed')
            self.assertEqual(status(maps),'image changed')
            with self.assertRaises(ValueError):
                lenses(base,[],maps,[maps])

    def test_reframe_front_faces_only(self):
        def capture(*args,**kwargs):
            total={43:4000,65:230,90:2550}[args[5]]
            return None,dict(exposed=[dict(family='id',pixels=total,reversePixels=4000 if total==4000 else 0)])
        with patch('stock_gallery.pose',return_value=(np.array([1.,0,0]),np.zeros(3))), patch('stock_lens.snapshot',capture):
            hits,_,report=observe({},[],None,dict(family='id',witness=True),320,1)
        self.assertEqual(hits,2550)
        self.assertEqual([a['pixels'] for a in report['attempts']],[0,230,2550])

    def test_pose_rejects_another_face(self):
        p=np.float32([[-1,0,-1,0,-1,0,0,0],[1,0,-1,0,-1,0,1,0],[0,0,1,0,-1,0,.5,1]])
        packed={'iron':(p,np.array([0]))}
        target=dict(witness=['facet',12,'iron',0,0,[0,0,-1],[0,-.149,-1]])
        eye,aim=pose(packed,target)
        self.assertGreater(np.linalg.norm(eye-aim),.7)
        target['witness'][5]=[1,0,0]
        with self.assertRaises(ValueError):pose(packed,target)
    def test_scale_and_ownership(self):
        a=dict(scale=[1,1,1],sha='a',scope=dict(Exterior=2),stats=[[1,1,0,1,0,0,0]])
        b=dict(scale=[1,1,1],sha='a',copies=2,measure=[[0,0,1,1]])
        def check(**overrides):
            return list(check_job('trial',dict(families=[['a']],variants=[a]),
                dict(profile='game',cards=True,families=['a'],variants=[dict(b,**overrides)]),dict(profile='game',leafcards=True)))
        self.assertEqual(len(check()),1)
        for bad in [dict(copies=1),dict(scale=[1,1,1.1]),dict(measure=[]),dict(measure=[[1,0,1,1]])]:
            with self.assertRaises(ValueError):check(**bad)
if __name__=='__main__':unittest.main()

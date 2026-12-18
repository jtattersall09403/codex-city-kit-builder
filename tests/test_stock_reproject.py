"""Replay isolated cameras without a site or registry."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
from stock_reproject import index_notes,replay
from stock_sight import Carrier


def sample(mask=None,reverse=False):
    def vertices(z,w):
        v=np.zeros((3,8),dtype='f')
        v[:,:3]=[[-w,-w,z],[w,-w,z],[0,w,z]]
        return v
    marked='leafcards' if mask is not None else 'wall'
    packed={marked:(vertices(.5,.05),np.array([0])),
            'post':(vertices(0,2)[::-1 if reverse else 1],np.array([1]))}
    alpha=None if mask is None else np.full((2,2,1),mask,np.uint8)
    return Carrier(packed,2,alpha)


class Reproject(unittest.TestCase):
    def setUp(self):
        self.delta=dict(before=dict(sha256='A'),after=dict(sha256='B'),
            variants=dict(changed=[['exterior','Panel',0,[1,1,2],7,5]]),
            changes=[dict(before=7,after=5,old=['m','o','old'],new=['M','O','new'])])
        self.note=dict(index=7,zone='exterior',piece='Panel',lod=0,family='goal',geometry='old',
                       status='local',camera=dict(eye=[0,0,1],aim=[0,0,0]))
        self.follow=dict(source={'game.db':'A'},rows=[self.note])
        self.row=dict(variantIndex=5,piece='Panel',zone='exterior',lod=0,
                      geometry='new',mesh='M',owners='O',scale=[1,1,2])

    def apply(self,scene,row=None,ids=('screen','goal')):
        lookup,bad=index_notes(self.follow,self.delta,'B')
        self.assertEqual(bad,[])
        result,=replay(scene,row or self.row,ids,lookup[5])
        json.dumps(result,allow_nan=False)
        return result

    def test_off_centre_front_and_reverse(self):
        for reverse in (False,True):
            r=self.apply(sample(reverse=reverse))
            self.assertEqual(r['status'],'reverse' if reverse else 'front')
            self.assertEqual(r['first']['family'],'screen')
            self.assertEqual(r['first']['pixel'],[48,36])
            self.assertEqual(97*73,sum(r[k] for k in ('front','reverse','otherFront','otherReverse','empty')))
            self.assertEqual(bool(r['targetSample']),not reverse)
            self.assertEqual(r['before'],7)
            self.assertEqual(r['index'],5)

    def test_cutouts(self):
        clear=self.apply(sample(0))
        self.assertEqual(clear['front'],97*73)
        self.assertEqual(clear['first']['family'],'goal')
        self.note['family']='screen'
        self.assertEqual(self.apply(sample(0))['status'],'miss')
        solid=self.apply(sample(255))
        self.assertTrue(solid['first']['masked'])
        self.assertGreater(solid['front'],0)
        self.assertEqual(solid['maskedFront'],solid['front'])

    def test_reject_ordinal_reuse(self):
        scene=sample()
        for bad in (dict(lod=1),dict(zone='room'),dict(variantIndex=7),dict(piece='Door'),
                    dict(scale=[1,2,1]),dict(geometry='old'),dict(owners='o')):
            r=self.apply(scene,dict(self.row,**bad))
            self.assertEqual(r['status'],'rejected')
            self.assertNotIn('front',r)
        self.assertEqual(self.apply(scene,ids=('screen','new'))['status'],'rejected')

    def test_source_errors_and_removed(self):
        with self.assertRaises(ValueError):
            index_notes(self.follow,self.delta,'C')
        for change in (dict(geometry='wrong'),dict(piece='Door'),dict(camera=None),dict(index=9)):
            follow=dict(self.follow,rows=[dict(self.note,**change)])
            todo,bad=index_notes(follow,self.delta,'B')
            self.assertFalse(todo)
            self.assertEqual(bad[0]['status'],'rejected')
        self.delta['variants']=dict(removed=[['exterior','Panel',0,[1,1,2],7,None]])
        self.assertEqual(index_notes(self.follow,self.delta,'B')[1][0]['reason'],'removed piece or scale')

    def test_unchanged_and_moved_positions(self):
        row=self.delta['variants']['changed'][0]
        self.delta['variants']=dict(reusable=[row])
        self.assertIn(5,index_notes(self.follow,self.delta,'B')[0])
        row[-1]=7
        self.assertFalse(index_notes(self.follow,self.delta,'B')[0])
        self.assertIn(7,index_notes(self.follow,self.delta,'B',changed_only=False)[0])
        self.note['status']='room'
        self.assertFalse(index_notes(self.follow,self.delta,'B',changed_only=False)[0])


if __name__=='__main__':
    unittest.main()

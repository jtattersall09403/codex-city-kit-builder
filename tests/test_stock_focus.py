"""Local probes complement the external first-hit sweep."""
import unittest
from collections import Counter
from types import SimpleNamespace
import numpy as np
import sys
from pathlib import Path
for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-se'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
import stock_focus as focus

def layer(z,k,reverse=False):
    a=np.array([[-1,-1,z,0,0,1,0,0],[1,-1,z,0,0,1,1,0],[1,1,z,0,0,1,1,1],
                [-1,1,z,0,0,1,0,1]],dtype='f')
    v=a[[0,1,2,2,3,0]]
    return (v[::-1].copy() if reverse else v),np.array([k,k],dtype='i')

class Focus(unittest.TestCase):
    def test_many_different_sizes(self):
        lengths=np.arange(1,190)
        scene=SimpleNamespace(owners=np.repeat(np.arange(len(lengths)),lengths))
        rng=np.random.default_rng(51)
        scores=rng.random(len(scene.owners))
        rng.shuffle(scene.owners)
        for cap in (8,16,32,64,128):
            owners,ix,sizes=focus.targets(scene,scores,cap)
            self.assertEqual(len(set(ix)),len(ix))
            np.testing.assert_array_equal(sizes,lengths)
            np.testing.assert_array_equal(np.bincount(scene.owners[ix]),np.minimum(cap,lengths))
            maxima=np.zeros(len(lengths))
            np.maximum.at(maxima,scene.owners,scores)
            np.testing.assert_array_equal(scores[ix[np.r_[True,np.diff(scene.owners[ix])!=0]]],maxima)

    def test_occluded_and_opposite_faces(self):
        rows=focus.sample({'oak':layer(0,0),'iron':layer(.03,2,True)},['a','b','c'],[[2],[0],[2]],16,8,None)
        self.assertEqual([r[0] for r in rows],['a','c'])
        for r in rows:
            self.assertEqual(r[3],0)
            self.assertEqual(r[13],192)
            self.assertEqual(r[8],0)

    def test_mask(self):
        packed={'oak':layer(0,0),'leafcards':layer(.04,1)}
        for val in (0,255):
            rows=focus.sample(packed,['a','b'],[[2],[2]],16,8,np.full((16,16,1),val,dtype='u1'))
            self.assertEqual(rows[bool(val)][8],192)
            self.assertEqual(rows[not val][8],0)
            self.assertEqual(rows[bool(val)][3],2)
            total=Counter()
            focus.counts(total,dict(probes=rows),dict(width=16,height=12,cap=8))
            self.assertEqual(total['masked'],int(bool(val)))
            rows[0][9]+=1
            with self.assertRaisesRegex(ValueError,'bad counts'):
                focus.counts(total,dict(probes=rows),dict(width=16,height=12,cap=8))

    def test_ownership(self):
        with self.assertRaisesRegex(ValueError,'ownership'):
            focus.sample({'oak':layer(0,0)},['a'],[[1]],16,8,None)
        self.assertEqual(focus.sample({},['a'],[[0]],16,8,None),[])

    def test_incentres_hidden_by_a_thin_binding(self):
        # Two narrow vertical battens cover both triangle incentres but
        # cannot cover the entire board. A ray at the centroid is also hidden.
        wood=layer(0.,0)
        slats=[]
        for x in [-.4,.4]:
            v,_=layer(.03,1)
            v[:,0]=v[:,0]*.095+x
            slats.append(v)
        frame={'oak':wood,'iron':(np.vstack(slats),np.full(4,1,dtype='i'))}
        row=focus.sample(frame,['a','b'],[[2],[4]],25,8,None)[0]
        self.assertEqual(row[3],2)
        self.assertGreater(row[10],0)
        self.assertEqual(row[8]+row[9]+sum(row[12:]),25*19)

"""A cheaper game hip keeps closed eaves, rolled highlights and the same attachments."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for name in ('kits/core', 'kits/materials', 'kits/blackwood', 'targets/skyrim-argonia'):
    sys.path.append(str(ROOT/name))
from fabric import Fabric
import roofing


@patch.dict(os.environ, KEEP_BURIED='1')
class CompactHips(unittest.TestCase):
    @staticmethod
    def roll(seed, compact, *, starter=False, crest=False, stop=False, lod=0, profile='game'):
        f=Fabric(seed,lod,profile=profile)
        lib={'Hip2x1':lambda f:roofing._roll(f,0,0,.395,0,.184 if crest else .081,'fired',
                                             starter=starter,crest=crest,terminal=stop)}
        if compact:lib=roofing.compact_hips(lib,['Hip2x1'])
        lib['Hip2x1'](f)
        assert not hasattr(f,'compact_hip')
        return f.pack({'fired':[1.283]})['fired'],f.r.getstate()

    def test_cost_cap_edges_and_normals(self):
        for seed in ('ClippedRidge','Market','Stone','Eave'):
            for starter,crest,limit in ((True,False,84),(False,False,16),(False,True,64)):
                args=dict(starter=starter,crest=crest)
                old,first=self.roll(seed,False,**args)
                a,last=self.roll(seed,True,**args)
                self.assertEqual(first,last)
                self.assertLess(len(a),len(old))
                self.assertLessEqual(len(a)//3,limit)
                np.testing.assert_allclose(np.linalg.norm(a[:,3:6],axis=1),1,atol=.0001)
                v=a[:,:3].reshape(-1,3,3)
                n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
                front=(v[:,:,1].max(axis=1)<.08) & (np.ptp(v[:,:,2],axis=1)>.00001)
                self.assertTrue(front.any() and np.all(n[front,1]<0))
                if starter or crest:
                    tris=np.unique(a[:,:3],axis=0,return_inverse=True)[1].reshape(-1,3)
                    edges=np.stack([tris,np.roll(tris,-1,axis=1)],axis=-1).reshape(-1,2)
                    self.assertEqual(len(np.unique(edges,axis=0)),len(edges))
                    self.assertEqual(set(map(tuple,edges)),set(map(tuple,edges[:,::-1])))
                else:
                    # Paired corners share a highlight across all four outer chords.
                    corners=a.reshape(-1,3,8)[v[:,:,1].max(axis=1)>.15].reshape(-1,8)
                    self.assertEqual(len(np.unique(corners[:,:6],axis=0)),10)

    def test_scope(self):
        for args in (dict(profile='source'),dict(lod=1),dict(crest=True,starter=True),
                     dict(crest=True,stop=True)):
            before,_=self.roll('Eave',False,**args)
            after,_=self.roll('Eave',True,**args)
            np.testing.assert_array_equal(before,after)
        with self.assertRaises(ValueError):
            roofing.compact_hips({'Leaf':None},['Leaf'])
        with self.assertRaises(ValueError):
            roofing.compact_hips({},['Hip2x3'])


if __name__=='__main__':unittest.main()

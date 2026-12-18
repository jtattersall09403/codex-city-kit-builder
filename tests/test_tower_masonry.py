"""The tower newel and engaged spurs share one closed masonry profile."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np
for folder in ('kits/core','kits/blackwood','cities/gideon','kits/materials'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/folder))
from fabric import Fabric
from tower_masonry import pier
from uvpack import pack_uv

@patch.dict(os.environ,{'KEEP_BURIED':'1'})
class TowerMasonry(unittest.TestCase):
    def test_closed_profiles(self):
        for core,args,landing in ((True,(0,0,8.7,2.112,2.112,18.29,.013),1.28),
                                  (False,(-3.093,-3.276,8.6016,.742,.769,17.5372,.015),0.)):
            for profile,lod in (('game',0),('game',1),('source',0)):
                with self.subTest(core=core,profile=profile,lod=lod):
                    f=Fabric('KeepWard',lod,profile=profile)
                    control=Fabric('KeepWard',lod,profile=profile)
                    with f.at(a=np.pi/2):
                        pier(f,*args,core=core,landing=landing)
                    with control.at(a=np.pi/2):
                        control.box('oldstone',*args,hit=core)
                    self.assertEqual(f.hulls,control.hulls)
                    self.assertEqual(f.r.getstate(),control.r.getstate())
                    self.assertEqual(set(f.faces),{'oldstone'})
                    v=f.pack({'oldstone':[4.]})['oldstone'].reshape(-1,3,8)
                    p=v[:,:,:3].astype(float)
                    dz=np.ptp(p[:,:,2],axis=1)
                    self.assertLess(float(dz.max()),1.8 if lod else (.36 if core else 1.03))
                    _,idx=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
                    idx=idx.reshape(-1,3)
                    edges=np.stack((idx,np.roll(idx,1,axis=1)),axis=2).reshape(-1,2)
                    pairs,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
                    self.assertTrue((counts==2).all())
                    self.assertEqual(len(np.unique(edges,axis=0)),2*len(pairs))
                    uv=v[:,:,6:].copy()
                    uv[:,:,1]=1-uv[:,:,1]
                    pack_uv(uv,'oldstone')
                    if profile=='game':
                        self.assertLessEqual(len(v),110 if lod else (2500 if core else 480))
                        diff=p[:,1:]-p[:,:1]
                        R=np.linalg.qr(diff.transpose(0,2,1),mode='r').transpose(0,2,1)
                        tex=uv.astype('f2').astype(float)*4
                        s=np.linalg.svd(np.linalg.solve(R,tex[:,1:]-tex[:,:1]),compute_uv=False)
                        self.assertGreater(float(s.min()),.65)
                        self.assertLess(float(s.max()),1/.65)

    def test_bearings(self):
        from embreex.mesh_construction import TriangleMesh
        from embreex.rtcore_scene import EmbreeScene
        import breach
        f=Fabric('KeepWard',profile='game')
        breach.watch(f)
        mesh=f.pack({m:[4.] for m in f.faces})
        # Probe through the middle of each tread’s single freestone cap. The uppermost
        # tread bears on the cap above the end of the newel.
        t=np.arange(111).repeat(16)
        a=(t//8+1)*np.pi/2
        x=(t%8-4)*.264+np.tile(np.linspace(.012,.251,16),111)
        p=np.column_stack((x*np.cos(a),x*np.sin(a),.16*(t+1)-.038)).astype('f')
        v=np.column_stack((np.sin(a),-np.cos(a),a*0)).astype('f')
        def first(material):
            scene=EmbreeScene()
            obj=TriangleMesh(scene,np.ascontiguousarray(mesh[material][:,:3].reshape(-1,3,3)))
            hit=scene.run(p,v,output=1)
            self.assertTrue((hit['geomID']>=0).all())
            return hit['tfar']
        depth=first('oldstone')-first('freestone')
        self.assertGreater(float(depth.min()),.002)
        self.assertLess(float(depth.max()),.020)

if __name__=='__main__':
    unittest.main()

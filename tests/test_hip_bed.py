"""Test the game hip eave separately from the overlapping cover tiles."""
import os,sys
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','targets/skyrim-se'):
    sys.path.insert(0,str(ROOT/path))
from fabric import Fabric
import roofing
from uvpack import pack_uv


class HipBed(unittest.TestCase):
    def test_original_beds(self):
        with patch.object(roofing,'_weatherbed',side_effect=AssertionError),patch.object(roofing,'tiles'):
            for profile,lod,top in [('source',0,0),('game',1,0),('game',0,3.2)]:
                cap=Fabric('Bed',lod,profile=profile)
                roofing.sheet(cap,3.2,2.4,top=top)
                self.assertTrue(cap.faces['clay' if lod else 'smoked'])

    def test_watertight_returns_and_mitres(self):
        for width,depth in [(11,3),(8,3),(5,3),(3,3),(3,2),(2,2),(2,1)]:
            w,d=width*3.2+1.04,depth*3.2+1.04
            ridge=(width-depth)*3.2+1.22
            for span,run,top in [(w,d/2,ridge),(d,(w-ridge)/2,0)]:
                with self.subTest(span=span,top=top):
                    slope=np.hypot(run,1.46*depth)
                    f=Fabric('HipBed',profile='game')
                    with patch.object(roofing,'tiles'):
                        roofing.sheet(f,span,slope,top=top,bed=0.,thickness=.142)
                    # Both raw solids must remain closed after relief. Only
                    # the deliberately buried overlap may lose faces in pack.
                    with patch.dict(os.environ,{'KEEP_BURIED':'1'}):
                        solid=f.pack({'smoked':[2.]})['smoked'].reshape(-1,3,8)
                    rows=f.pack({'smoked':[2.]})['smoked'].reshape(-1,3,8)
                    self.assertTrue(np.isfinite(rows).all())
                    p=rows[:,:,:3].astype(float)
                    _,ids=np.unique(solid[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
                    ids=ids.reshape(-1,3)
                    a,b=ids.ravel(),np.roll(ids,-1,axis=1).ravel()
                    stride=a.max()+1
                    self.assertEqual(len(a),len(np.unique(a*stride+b)))
                    np.testing.assert_array_equal(np.sort(a*stride+b),np.sort(b*stride+a))
                    # Compare all removed triangles against the mortise.
                    kept={tuple(q.ravel()) for q in p}
                    missing=[q[:,:3]for q in solid if tuple(q[:,:3].ravel()) not in kept]
                    for q in missing:
                        self.assertGreater(np.min(q[:,1]),.78)
                        self.assertLess(np.max(q[:,1]),.85)
                    uv=rows[:,:,6:].copy()
                    scale=np.linalg.svd(np.linalg.solve(np.diff(uv,axis=1),
                                           np.diff(p,axis=1)),compute_uv=False)
                    self.assertLess(np.percentile(scale[:,0]/scale[:,1],95),1.14)
                    uv[:,:,1]=1-uv[:,:,1]
                    self.assertGreater(pack_uv(uv,'soffit'),0)
                    # Cover the overlap from both directions. Include the
                    # taper up to 23 mm from each edge after relief.
                    y=np.repeat(np.linspace(.75,.88,27),101)
                    edge=(span+(top-span)*y/slope)*.5-.023
                    x=edge*np.tile(np.linspace(-1,1,101),27)
                    scene=EmbreeScene()
                    mesh=TriangleMesh(scene,np.ascontiguousarray(p,'f'))
                    heights=[]
                    for side in (-1,1):
                        eyes=np.column_stack((x,y,np.full(len(x),side))).astype('f')
                        hits=scene.run(eyes,np.tile(np.array([0,0,-side],'f'),(len(x),1)),output=1)
                        self.assertTrue(np.all(hits['geomID']>=0))
                        heights.append(side*(1-hits['tfar']))
                    self.assertGreater(np.min(heights[1]-heights[0]),.10)

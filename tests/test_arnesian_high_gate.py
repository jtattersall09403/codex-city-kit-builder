"""Test independently from the fitted SSE trial and rendered material maps."""
import json
from pathlib import Path
import sys
import unittest

from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','kits/arnesian','review'):
    sys.path.append(str(ROOT/path))
import high_gate
from clearance import triangles
from fabric import Fabric

META=json.loads((ROOT/'kits/materials/scales.json').read_text())
FITS=[high_gate.Fit(),high_gate.Fit(4.62,4,.342,.156,2.51)]


def assemble(fit,lod):
    f=Fabric('WatchTest',lod=lod,profile='game')
    with f.at(3,-2,1,np.pi/2):
        with f.at(0,0,fit.bed):
            high_gate.head(f,fit)
        for side in (-1,1):
            with f.at(side*fit.centre,0,0):
                high_gate.shoulder(f,fit,side)
        high_gate.walk(f,fit)
    parts=f.pack(META)
    packed=np.concatenate(list(parts.values()))
    if not np.isfinite(packed).all():
        raise ValueError('Non-finite gate vertices')
    # Undo the quarter turn for the analytical collision tests.
    vertices=packed[:,:3]-[3,-2,1]
    mesh=np.stack([vertices[:,1],-vertices[:,0],vertices[:,2]],1)
    return f,mesh.reshape(-1,3,3)


class WatchGate(unittest.TestCase):
    def test_size_limits(self):
        for params in [dict(going=.32),dict(span=5.4),dict(rise=np.nan),dict(shoulder=np.inf),
                       dict(rises=3),dict(rises=5.),dict(rises=7)]:
            with self.assertRaises(ValueError):
                high_gate.Fit(**params)
        f=Fabric('NotBuilt')
        with self.assertRaises(ValueError):
            high_gate.shoulder(f,FITS[0],0)
        self.assertFalse(f.hulls or f.sockets or f.faces)

    def test_tread_continuity(self):
        for fit in FITS:
            spans=list(fit.treads())
            self.assertEqual(len(spans),fit.rises+1)
            self.assertAlmostEqual(spans[-1][1]-spans[-1][0],1.64)
            for (a,b,z),(c,d,h) in zip(spans,spans[1:]):
                self.assertAlmostEqual(b,c)
                self.assertAlmostEqual(z-h,fit.rise)
                self.assertGreaterEqual(b-a,fit.going-1e-8)

    def test_both_sizes_at_quarter_turn(self):
        for fit in FITS:
            for lod in (0,1):
                f,mesh=assemble(fit,lod)
                self.assertLess(len(mesh),(18200,4350)[lod])
                def positions(tag):
                    return np.array([s[1:4] for s in f.sockets if s[0]==tag])
                np.testing.assert_allclose(positions('beam_seat'),positions('bearing'))
                np.testing.assert_allclose(positions('pier'),[[3,-2+s*fit.centre,1] for s in (-1,1)])
                np.testing.assert_allclose(positions('downhill'),[[3-fit.toe-1.64,-2,1-fit.rise*fit.rises]])
                if lod:
                    self.assertEqual(first.hulls,f.hulls)
                    self.assertEqual(first.sockets,f.sockets)
                first=f
                scene=EmbreeScene()
                hold=TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
                floor=[]
                for a,b,z in fit.treads():
                    centre=np.array([0,(a+b)/2,z+1.183])
                    half=np.array([.9,(b-a)/2-.019,1.167])
                    self.assertFalse(triangles(mesh-centre,half).any())
                    self.assertTrue(triangles(mesh-centre+[0,0,.048],half).any())
                    floor.extend([[x,(a+b)/2,1.] for x in (-.68,0,.68)])
                direction=np.tile(np.array([0,0,-1],'f'),(len(floor),1))
                hits=scene.run(np.array(floor,'f'),direction,output=1)
                self.assertTrue((hits['geomID']>=0).all())
                heights=1-hits['tfar'].reshape(-1,3)
                np.testing.assert_allclose(-np.diff(heights,axis=0),fit.rise,atol=.022)


if __name__=='__main__':
    unittest.main()

"""Recesses are intentional. A sightline through a walking surface is not."""
from pathlib import Path
import json,sys,unittest
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/sub))
import paved_field,landmarks
from fabric import Fabric,frame

class CourtSupport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=ROOT/'kits/materials/scales.json'
        cls.meta=json.loads((p if p.exists() else Path('materials/index.json')).read_bytes())

    def height(self,tri,xy,level):
        scene=EmbreeScene()
        mesh=TriangleMesh(scene,np.ascontiguousarray(tri,dtype='f'))
        o=np.column_stack((xy,np.full(len(xy),level+.08)))
        h=scene.run(o.astype('f'),np.tile([0,0,-1],(len(o),1)).astype('f'),output=1)
        self.assertFalse((h['geomID']<0).any())
        return .08-h['tfar']

    def test_open_joints(self):
        for lod in (0,1):
            f=Fabric('Pronaos',lod,profile='game')
            landmarks.fronton(f)
            t=np.concatenate(list(f.pack(self.meta).values()))[:,:3].reshape(-1,3,3)
            for i in range(8):
                x=np.linspace(-4.95,4.95,19801)
                xy=np.column_stack((x,np.full(len(x),-3.185+.35*i)))
                self.assertLess(np.abs(self.height(t,xy,1.396*(i+1)/8)).max(),.032)

    def test_cut_bands(self):
        rows=[]
        paved_field.place(lambda *args:rows.append(args),9.692,
                           [[1.76,'basalt',.743,.54],[4.64,'ivory',.787,.7]])
        for lod in (0,1):
            pieces=[]
            for k,x,y,z,a in rows:
                f=Fabric(k,lod,profile='game')
                paved_field.fitted(k)(f)
                self.assertEqual(len(f.hulls),1)
                p=np.concatenate(list(f.pack(self.meta).values()))[:,:3]
                pieces.append(p.reshape(-1,3,3)@frame(a).T+[x,y,z])
            tri=np.concatenate(pieces)
            off=np.arange(-.007,.0071,.0007)
            for x,y in [(np.arange(-4.78,4.78,.003),1.76+off),(off,np.arange(.06,6.34,.003))]:
                xy=np.stack(np.meshgrid(x,y),axis=-1).reshape(-1,2)
                self.assertLess(np.abs(self.height(tri,xy,0)).max(),.07)

    def test_portico_bearing(self):
        # Independent upward and downward first hits, before buried caps
        # disappear. Keep 30 mm off the perimeter to clear the bevel.
        import os
        from unittest.mock import patch
        for lod in (0,1):
            f=Fabric('Pronaos',lod,profile='game')
            landmarks.fronton(f)
            with patch.dict(os.environ,KEEP_BURIED='1'):
                packed=f.pack(self.meta)
            stone=lambda key: packed[key][:,:3].reshape(-1,3,3)
            u,v=np.mgrid[-34:35,-34:35].reshape(2,-1)*.01
            xy=np.vstack([np.column_stack((u+x,v))
                          for x in (-4.595,-2.917,-1.239,1.239,2.917,4.595)])

            def surface(tri,level,sign):
                flipped=tri.copy()
                flipped[:,:,2]*=sign
                return sign*self.height(flipped,xy,level*sign)+level

            top=surface(stone('flags'),1.396,1)
            bottom=surface(stone('freestone'),1.396,-1)
            self.assertGreater(float((top-bottom).min()),.0005)
            self.assertLess(float((top-bottom).max()),.012)
            deck=surface(stone('freestone'),7.216,-1)
            cap=surface(stone('ivory'),7.216,1)
            self.assertGreater(float((cap-deck).min()),.04)
            self.assertLess(float((cap-deck).max()),.075)

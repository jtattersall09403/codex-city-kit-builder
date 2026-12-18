"""A shared seam must remain closed after independently weathering each wing."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

ROOT=Path(__file__).resolve().parents[1]
for area in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/area))
import arena_blocks
from fabric import Fabric

class PairedDeck(unittest.TestCase):
    @patch.dict(os.environ, KEEP_BURIED='0')
    def test_splayed_butt_joint(self):
        rear=np.array([[17.357283763671198,-12.153700931001254],
                       [16.26505864471671,-4.358209332513894]])
        meta=json.loads((ROOT/'kits/materials/scales.json').read_text())
        lib={}
        placed=[]
        arena_blocks.link(lambda k,x,y:placed.append((k,np.array([x,y,0.]))),
                          6,2,rear,lib)
        self.assertEqual(len(placed),2)
        origin=placed[0][1]
        p=placed[1][1]-origin+[0,0,5.136]
        q=np.r_[rear.mean(0),3.159]-origin
        normal=np.cross(q-p,[0,0,1])
        normal/=np.linalg.norm(normal)
        t,d=np.meshgrid(np.linspace(0,1,601),np.linspace(-.005,.005,41))
        seat=p+(q-p)*t.reshape(-1,1)+d.reshape(-1,1)*normal
        for lod in (0,1):
            parts=[]
            for k,offset in placed:
                roof=Fabric(k,lod,profile='game')
                lib[k](roof)
                for v in roof.pack(meta).values():
                    parts.append(v[:,:3]+(offset-origin))
            scene=EmbreeScene()
            tris=np.concatenate(parts).astype('f').reshape(-1,3,3)
            obj=TriangleMesh(scene,tris)
            for sign in (1,-1):
                origins=(seat+[0,0,.6*sign]).astype('f')
                rays=np.tile(np.array([0,0,-sign],'f'),(len(origins),1))
                hit=scene.run(origins,rays,output=1)
                self.assertTrue((hit['geomID']>=0).all(),(lod,sign))
                self.assertLess(hit['tfar'].max(),.90)

if __name__=='__main__':unittest.main()

"""The surviving tower has a continuous stair from the court to the lookout."""
import json
import sys
import unittest
from itertools import product
from pathlib import Path

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

ROOT = Path(__file__).resolve().parents[1]
for path in ('kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon', 'review'):
    sys.path.insert(0, str(ROOT/path))

from fabric import Fabric, frame
import breach
import castle
import headroom


class Lookout(unittest.TestCase):
    def test_court_to_parapet(self):
        # Include the actual adjoining curtain. A previous bay overlapped
        # the fourth flight even though the stand-alone stair was clear.
        lib, layout = {}, []
        castle.build(lambda *row: layout.append(row), lib)
        [(x, y)] = [row[1:3] for row in layout if row[0]=='KeepWard']
        meta = json.loads((ROOT/'kits/materials/scales.json').read_text())
        cube = np.array(list(product([-.5,.5], repeat=3)))
        faces = [tri for a,b,c,d in ((0,2,6,4),(1,5,7,3),(2,3,7,6),
                                     (0,4,5,1),(0,1,3,2),(4,6,7,5))
                 for tri in ((a,b,c),(c,d,a))]
        render, collision = [], []
        for key,u,v,*pose in layout:
            if key not in lib or max(abs(u-x),abs(v-y))>7.4:
                continue
            h,a = (pose+[0,0])[:2]
            part = Fabric(key)
            lib[key](part)
            offset = np.array([u-x,v-y,h])
            for data in part.pack(meta,detail='site').values():
                render.append(data[:,:3].reshape(-1,3,3)@frame(a).T+offset)
            for hull in part.hulls:
                pts = (cube*hull[3:6])@np.reshape(hull[6:],(3,3)).T+hull[:3]
                collision.append(pts[faces]@frame(a).T+offset)
        route = np.array(list(breach.ascent()))
        self.assertEqual(len(route), 45)
        self.assertAlmostEqual(route[-1,2],17.92)
        feet = np.vstack([np.linspace(p,q,49) for p,q in zip(route[1:],route[2:])])
        for label,parts in [('visual',render),('collision',collision)]:
            tris = np.concatenate(parts)
            lo,hi = tris.min(1),tris.max(1)
            for i,(p,q) in enumerate(zip(route,route[1:])):
                bound = [headroom.RADIUS,headroom.RADIUS,2.1]
                use = ((lo<=np.maximum(p,q)+bound)&(hi>=np.minimum(p,q)-bound)).all(1)
                hit = headroom.test(tris[use],p,q,top=2.1)
                self.assertIsNone(hit, f'{label} stair segment {i} obstruction {hit}')
            scene = EmbreeScene()
            mesh = TriangleMesh(scene,np.ascontiguousarray(tris,dtype='f'))
            rays = np.tile([0,0,-1],(len(feet),1)).astype('f')
            hit = scene.run((feet+[0,0,.52]).astype('f'),rays,output=1)
            self.assertTrue(np.all(hit['geomID']>=0),label)
            self.assertLess(float(abs(hit['tfar']-.52).max()),.2,label)


if __name__ == '__main__':
    unittest.main()

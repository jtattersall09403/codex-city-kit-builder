"""A neighbouring red object must not count toward a hidden red mark."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

import mark_trial


class MarkTest(unittest.TestCase):
    def test_projection(self):
        x = np.array([True,False,True])
        y = np.array([True,True,False])
        self.assertEqual(mark_trial.compare(x,y),dict(near=2,far=2,both=1,overlap=.33333))
        with self.assertRaises(ValueError):
            mark_trial.compare(x,~np.ones_like(x))

    def test_hidden(self):
        with tempfile.TemporaryDirectory() as t:
            atlas = Path(t)
            buf = np.zeros((3,8),'f')
            buf[:,:3] = [[-1,0,-1],[1,0,-1],[0,0,1]]
            path = atlas/'city0.bin'
            buf.tofile(path)
            target = ['Red',0,0,0,0,'Captain',1,1,1]
            neighbour = ['Red',0,-.5,0,0,'Stall',1,1,1]
            model = dict(pieces={'Red':{'0':[['madder',0,3]]}},layout=[target])
            cam = [[0,-3,0],[0,0,0],35]
            def inspect():
                (atlas/'city.json').write_text(json.dumps(model))
                return mark_trial.mask(atlas,0,cam,80,'madder')
            pixels,lost = inspect()
            self.assertGreater(pixels.sum(),400)
            self.assertEqual(lost,0)
            model['layout'].append(neighbour)
            with self.assertRaises(ValueError):
                inspect()
            model['layout'].pop()
            buf[::-1].tofile(path)
            with self.assertRaises(ValueError):
                inspect()


    def test_cover(self):
        from fabric import Fabric
        from grainwall import sale
        for level in (0,1):
            f = Fabric('GrainSale',level,profile='game')
            sale(f)
            self.assertIn(['attendant',0.,1.12,0.,0.],f.sockets)
            data = f.pack(json.loads((ROOT/'kits/materials/scales.json').read_bytes()))
            self.assertLessEqual(sum(map(len,data.values()))//3,(3597,1136)[level])
            stats = measure({m:b[:,:3].reshape(-1,3,3) for m,b in data.items()})
            print(level,stats)
            self.assertEqual(stats[0],0)
            self.assertGreater(min(stats[1:]),.001)


def measure(meshes):
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    def probe(q,mats,z,sign):
        s = EmbreeScene()
        mesh = TriangleMesh(s,np.concatenate([meshes[m] for m in mats]).astype('f'))
        xyz = np.column_stack((q,np.full(len(q),z)))
        h = s.run(xyz.astype('f'),np.tile(np.array([0,0,sign],'f'),(len(q),1)),output=1)
        return z+h['tfar']*sign
    cloth = ['madder','wicker']
    frame = ['oak','drift','endgrain']
    q = np.mgrid[-1.381:1.381:.005,-.837:.82:.005].reshape(2,-1).T
    roof = probe(q,cloth,3.,-1)
    wood = probe(q,frame,3.,-1)
    stats = [int(sum(roof<2.)),float((roof-wood).min())]
    for y in [-.83,.814]:
        q = np.array([[x,y] for x in np.arange(-1.38,1.38,.02)])
        wood = probe(q,frame,3.,-1)
        roof = probe(q,cloth,1.9,1)
        stats.append(float((wood-roof).min()))
        # Both roller ends have to bear on the two side rails. Avoid
        # the oak knee, which terminates well inboard of this station.
        # The rafter has a bevelled, oblique end. Search across the
        # roller footprint for the bearing at every transverse station.
        centre = -.84 if y<0 else .82
        ends = np.array([[x+dx,centre+dy] for x in (-1.22,1.22)
                         for dx in np.linspace(-.02,.02,9)
                         for dy in np.linspace(-.054,.054,109)])
        seats = probe(ends,['drift'],3.,-1)
        roller = probe(ends,['oak'],1.9,1)
        contact = (seats-roller).reshape(-1,109)
        stats.append(float(contact.max(1).min()))
        runs = np.zeros(len(contact),int)
        best = runs.copy()
        for hit in contact.T>.001:
            runs = np.where(hit,runs+1,0)
            best = np.maximum(best,runs)
        stats.append(float((best.min()-1)*.001))
    return stats


if __name__=='__main__':
    unittest.main()

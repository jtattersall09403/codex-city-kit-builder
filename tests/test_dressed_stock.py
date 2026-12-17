"""Stringcourse datums, continuous stock and automatic selection."""
from pathlib import Path
import json
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
from fabric import Fabric
from dressed_stock import course, eligible

META = json.loads((ROOT/'kits/materials/scales.json').read_text())


class DressedStock(unittest.TestCase):
    def test_selection(self):
        self.assertTrue(eligible('ivory', 1.78, .40, .082))
        self.assertTrue(eligible('freestone', .381, 3.2, .144))
        for m, size in [('brick', (3.2,.38,.144)), ('oak', (3.2,.38,.144)),
                        ('freestone', (.218,.263,3.285)), ('patina', (.70,.70,.09))]:
            self.assertFalse(eligible(m, *size))
        f = Fabric('Grille', 1)
        self.assertFalse(course(f, 'ivory', 0,0,0,1.78,.4,.082,.009,(0,0)))
        self.assertFalse(f.faces)

    def test_dressed_ledge(self):
        # Check the exact shape of the capped window stock in both plan axes.
        for w,d in [(1.78,.4),(.4,1.78)]:
            f = Fabric('Grille')
            g = Fabric('Grille')
            shifts = (g.r.random(), g.r.random())
            f.box('ivory', 0,0,0,w,d,.082,.009,True)
            self.assertTrue(course(g, 'ivory', 0,0,0,w,d,.082,.009,shifts))
            self.assertEqual(g.r.getstate(), f.r.getstate())
            self.assertEqual(len(f.hulls), 1)
            self.assertEqual(f.hulls[0][3:6], [w,d,.082])
            self.assertEqual(len(g.faces['ivory']), len(f.faces['ivory']))
            xyz = np.vstack([p for p,uv,s in f.faces['ivory']])
            np.testing.assert_allclose(np.max(abs(xyz),axis=0),[w/2,d/2,.041])
            front = xyz[:,int(w>d)]
            lip = xyz[(front<-.19)&(xyz[:,2]>.006)]
            self.assertGreater(np.ptp(lip[:,2]), .006)
            self.assertGreater(len(np.unique(lip[:,int(w<d)])),40)
            rows = f.pack(META)['ivory']
            self.assertTrue(np.isfinite(rows).all())
            p = rows[:,:3].reshape(-1,3,3).astype(float)
            normal = np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            self.assertGreater(np.sum(normal*p[:,0]), 0)
            self.assertGreater(np.linalg.norm(normal,axis=1).min(),1e-10)
            # Check opposite half-edges including the seam and the end fans.
            ids = np.unique(rows[:,:3],axis=0,return_inverse=True)[1].reshape(-1,3)
            a = ids.astype('i8').ravel()
            b = np.roll(ids,-1,axis=1).astype('i8').ravel()
            stride = a.max()+1
            np.testing.assert_array_equal(np.sort(a*stride+b),np.sort(b*stride+a))
            self.assertEqual(len(np.unique(a*stride+b)),len(a))

    def test_socket_pads(self):
        f = Fabric('SignWall')
        course(f,'freestone',0,0,0,3.2,.381,.144,.016,(.15,.32))
        v = np.vstack([p for p,uv,s in f.faces['freestone']])
        seat = v[(abs(abs(v[:,0])-1.187)<.123)&(v[:,1]<0)&(abs(v[:,2])<.037)]
        self.assertGreater(len(seat), 8)
        np.testing.assert_allclose(seat[:,1],-.381/2)


if __name__=='__main__':
    unittest.main()

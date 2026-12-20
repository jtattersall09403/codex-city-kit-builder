"""Run independently, using the same Fabric.pack as a staged roomkit bake."""
from itertools import product
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for family in ('core', 'materials', 'blackwood', 'thornmarsh'):
    sys.path.insert(0, str(ROOT / 'kits' / family))

import house
from fabric import Fabric, frame


def plot(style, w=3, d=2, n=1):
    lib, layout = {}, []
    house.assemble(lib, lambda *args: layout.append(args), style, w, d, n)
    return lib, layout


class Shells(unittest.TestCase):
    def test_every_front_return_and_leaf(self):
        for style,w,d,n in product(house.STYLES,(3,5),(2,3),(1,2)):
            with self.subTest(style=style,w=w,d=d,n=n):
                lib, layout = plot(style,w,d,n)
                self.assertEqual(set(lib), {r[0] for r in layout})
                leaf, = [row for row in layout if row[0]=='Leaf']
                self.assertEqual(leaf[1:], (0,-d*1.6+.103,0,0))
                apertures = {}
                for key,x,y,z,yaw in layout:
                    if not key.endswith(('Light','Entry')):
                        continue
                    j = round(yaw*2/np.pi)
                    side = (w,d)[j%2]
                    u,v,h = np.array([x,y,z]) @ frame(yaw)
                    i = u/3.2+(side-1)*.5
                    self.assertAlmostEqual(v,-1.6*(d,w)[j%2])
                    self.assertAlmostEqual(i, round(i))
                    self.assertTrue(0<=round(i)<side)
                    self.assertIn(h, (0.,3.4))
                    name = (j,round(i),h)
                    self.assertNotIn(name, apertures)
                    apertures[name] = key.endswith('Entry')
                self.assertEqual(len(apertures),2*(w+d)*n)
                self.assertEqual([s for s,is_door in apertures.items() if is_door],[(0,w//2,0.)])

    def test_reject_invalid_stock(self):
        for args in [('unknown',3,2,1),('reed',4,3,1),('palace',3,0,1),
                     ('temple',3,2,3),('dres',3,2,True)]:
            with self.assertRaises(ValueError):
                plot(*args)

    def test_covered_walk_collision(self):
        # Both cuts and both porch variants must preserve the complete
        # approach, including the local point that blocked Riana.
        for style,key in [('dres','TmWalk'),('palace','TmPorch')]:
            lib,_=plot(style)
            for lod in (0,1):
                f=Fabric(key,lod,profile='game')
                lib[key](f)
                clear=[]
                for hull in f.hulls:
                    centre=np.array(hull[:3])
                    extent=abs(np.array(hull[6:]).reshape(3,3)) @ np.array(hull[3:6])*.5
                    if abs(centre[0])-extent[0]<32/70:
                        clear.append(centre[2]-extent[2])
                self.assertTrue(clear)
                self.assertGreater(min(clear),2.45)

    def test_warehouse_rear(self):
        for w,d in ((3,2),(5,3)):
            lib,layout=plot('dres',w,d,2)
            before=layout.copy()
            house.warehouse(lib,lambda *r:layout.append(r),w,d,2)
            self.assertEqual(before,layout[:-4])
            self.assertEqual([k for k,*_ in layout[-4:]],
                             ['TmDrying','TmHood','TmGrille','TmGrille'])
            self.assertEqual(sum(1 for row in layout if row[0]=='Leaf'),1)
            for k,x,y,z,a in layout[-4:]:
                f=Fabric(k,0,profile='game')
                lib[k](f)
                for h in f.hulls:
                    centre=frame(a)@h[:3]+[x,y,z]
                    extent=abs(frame(a)@np.array(h[6:]).reshape(3,3))@np.array(h[3:6])*.5
                    self.assertLessEqual(centre[1]+extent[1],d*1.6+2.30)
                    self.assertLess(abs(centre[0])+extent[0],w*1.6+.96)
                    self.assertGreater(centre[1]-extent[1],-d*1.6)
                    if k=='TmHood':
                        self.assertGreater(centre[2]-extent[2],.813+128/70)
                if k=='TmDrying':
                    steps=sorted([h for h in f.hulls if h[3]==.38],key=lambda h:h[0])
                    self.assertEqual(len(steps),5)
                    np.testing.assert_allclose([h[2]+h[5]/2 for h in steps],
                                               np.arange(1,6)*.813/5)
        with self.assertRaises(ValueError):
            house.warehouse({},lambda *r:None,3,2,1)

    def test_game_cuts(self):
        """Generate every used prototype once in each cut, including rotated ends."""
        scales = json.loads((ROOT/'kits/materials/scales.json').read_text())
        catalog = {}
        for style,w,d in product(house.STYLES,(3,5),(2,3)):
            catalog.update(plot(style,w,d)[0])
        house.warehouse(catalog,lambda *r:None,3,2,2)
        for key,make in catalog.items():
            sizes = []
            for cut in (0,1):
                with self.subTest(key=key,cut=cut):
                    f = Fabric(key,cut,profile='game')
                    make(f)
                    self.assertTrue(f.hulls)
                    for hull in f.hulls:
                        self.assertGreater(min(hull[3:6]),0)
                        self.assertAlmostEqual(np.linalg.det(np.array(hull[6:]).reshape(3,3)),1)
                    if key.endswith('Entry'):
                        socket, = [r for r in f.sockets if r[0]=='load']
                        np.testing.assert_allclose(socket[1:], [0,.103,0,0])
                    if key.endswith('Light'):
                        self.assertEqual(sum(r[0]=='light' for r in f.sockets),1)
                    parts = f.pack(scales)
                    self.assertTrue(parts)
                    for mat,buf in parts.items():
                        self.assertEqual(buf.shape[1],8,mat)
                        self.assertEqual(len(buf)%3,0,mat)
                        self.assertTrue(np.isfinite(buf).all(), mat)
                    sizes.append(sum(len(buf)//3 for buf in parts.values()))
            self.assertGreater(sizes[0],sizes[1],key)


if __name__ == '__main__':
    unittest.main()

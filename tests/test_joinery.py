"""Game wood must retain the physical interfaces and close across material cuts."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import os

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in ('kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon'):
    sys.path.insert(0, str(ROOT / folder))

from fabric import Fabric
import homestead

META = {name: [repeat] for name,repeat in (
    ('oak',.91), ('cedar',.91), ('drift',1.93), ('endgrain',.368))}


class GameWood(unittest.TestCase):
    def closed(self, f):
        with patch.dict(os.environ,KEEP_BURIED='1'):
            mesh=f.pack(META)
        v=np.concatenate(list(mesh.values()))
        self.assertTrue(np.isfinite(v).all())
        for array in (v[:,:3],v[:,6:]):
            a,b,c=array.reshape(-1,3,array.shape[1]).transpose(1,0,2)
            e=b-a
            g=c-a
            self.assertTrue((np.linalg.norm(np.cross(e,g),axis=-1)>1.e-11).all()
                            if e.shape[1]==3 else (np.abs(e[:,0]*g[:,1]-e[:,1]*g[:,0])>1.e-12).all())
        # Merge only at the 0.01 millimetre inspection resolution.
        p=np.round(v[:,:3]*1.e5).astype('i')
        k=np.unique(p,axis=0,return_inverse=True)[1].reshape(-1,3)
        edges=np.stack((k,np.roll(k,1,axis=1)),axis=-1).reshape(-1,2)
        self.assertTrue((edges[:,0]!=edges[:,1]).all())
        pairs,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        self.assertTrue((n==2).all())
        self.assertEqual(len(np.unique(edges,axis=0)),len(edges))
        return mesh

    def test_worktop_lips_and_interfaces(self):
        def slab(profile,lod):
            f=Fabric('Stock',lod)
            f.profile=profile
            with f.at(1.1,-.81,.3,.61):
                f.box('oak',0,0,.992,2.796,.692,.123,.013,True)
            return f
        source=slab('source',0)
        lean=slab('game',0)
        far=slab('game',1)
        self.assertEqual(source.hulls,lean.hulls)
        self.assertEqual(lean.hulls,far.hulls)
        self.assertEqual(source.r.getstate(),lean.r.getstate())
        for f,budget in ((lean,700),(far,52)):
            mesh=self.closed(f)
            self.assertEqual(set(mesh),{'oak','endgrain'})
            self.assertLessEqual(sum(len(v)//3 for v in mesh.values()),budget)

    def test_game_board_keeps_its_ends_and_little_else(self):
        # Distances along the stock in metres. The game's board is as long as the
        # full one; its shoulders are millimetres and belong to the normal map.
        def stations(profile):
            f=Fabric('Contact')
            f.profile=profile
            f.box('oak',0,0,.992,2.796,.692,.123,.013)
            return sorted({round(x,6) for p,_,_ in f.faces['oak'] for x in p[:,0]})
        master=stations('source')
        game=stations('game')
        self.assertEqual((master[0],master[-1]),(game[0],game[-1]))
        self.assertLessEqual(len(game),4)
        self.assertGreater(len(master),4*len(game))
        self.assertGreater(game[1]-game[0],.005)

    def test_gallery_knee(self):
        import carpenter
        for lod,budget in ((0,440),(1,52)):
            f=Fabric('GalleryBay',lod)
            f.profile='game'
            carpenter.knee(f,1.293)
            mesh=self.closed(f)
            self.assertLessEqual(sum(len(v)//3 for v in mesh.values()),budget)
            # The deep heel houses in the upright and shares the joist
            # bearing at either level. A single diagonal fails this test.
            p=mesh['oak'][:,:3]
            heel=p[p[:,1]>-.21]
            self.assertGreater(float(np.ptp(heel[:,2])),.80)
            self.assertGreater(np.sum(p[:,2]>-.19),12)

    def test_mixed_source_stock(self):
        for rotation in (0.,.67):
            f=Fabric("MixedJoinery",profile="source")
            for i,wood in enumerate(("drift","oak","cedar")):
                with f.at(0,i,0,rotation):
                    f.box(wood,0,0,.992,2.796,.692,.123,.013)
            self.closed(f)
        import carpenter
        for key,method in (("GalleryBay",carpenter.knee),("GalleryBay",carpenter.newel)):
            f=Fabric(key,profile="source")
            if method==carpenter.knee:method(f,1.293)
            else:method(f,1.354,-1.831)
            self.closed(f)

    def test_stock_axes(self):
        r=np.random.default_rng(43)
        for index in range(45):
            f=Fabric('Cut'+str(index),int(index%5==0))
            f.profile='game'
            wood=('oak','cedar','drift')[index%3]
            width=r.choice([.145,.209,.351,.417,.69,1.112])
            size=np.roll([r.uniform(1.94,3.5),width,r.uniform(.036,min(.418*width,.169))],index%3)
            with f.at(*r.uniform(-3,3,3),r.uniform(-3,3)):
                f.box(wood,0,0,0,*size,.013,True)
            self.assertEqual(set(self.closed(f)),{wood,'endgrain'})
        for lod in (0,1):
            f=Fabric('Floor',lod)
            f.profile='game'
            f.box('cedar',0,0,-.031,2.796,.227,.062,.005,True)
            self.closed(f)

    def test_axial_origin_survives_transition(self):
        shifts=[]
        for lod in (0,1):
            piece=Fabric('PileSister',lod)
            piece.profile='game'
            piece.box('oak',0,-.166,-.533,.198,.138,2.173,.014)
            shifts.append(set(tuple(s) for p,q,s in piece.faces['endgrain']))
            seen=0
            for p,uv,s in piece.faces['oak']:
                if abs(p[:,2].max()-p[:,2].min())<.45:continue
                if p[:,1].max()>-.21 or np.ptp(p[:,0])<.08:continue
                seen+=1
                np.testing.assert_allclose(uv[:,0],p[:,0],atol=1.e-6)
                np.testing.assert_allclose(uv[:,1],p[:,2]+.533+2.173/2,atol=1.e-6)
            self.assertTrue(seen)
        self.assertEqual(shifts[0],shifts[1])

    def test_housed_knee(self):
        # Use the actual uninterrupted Home21 sweep, without trimming buried
        # faces in the adjacent upright, bolts, mitres and binding joist.
        for lod in (0,1):
            host=Fabric('Home21',lod)
            piece=Fabric('Home21',lod)
            host.profile=piece.profile='game'
            loft=host.loft
            def capture(material,rings,*args,**kw):
                if material=='oak' and len(rings)>4 and len(rings[0])==4:
                    piece.loft(material,rings,*args,**kw)
                else:
                    loft(material,rings,*args,**kw)
            with patch.object(host,'loft',capture):
                homestead.knee(host,1)
            mesh=self.closed(piece)
            self.assertEqual(sum(len(v)//3 for v in mesh.values()),108)


if __name__=='__main__':
    unittest.main()

"""Broad turned stock must support the full perimeter of its toppings."""
from pathlib import Path
from math import cos,pi
import json,sys,unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/path))
import game_stock
from fabric import Fabric
from civic import compass
from chapel import rose
from sanctuary import mosaic
from tribunal import rosette

class Disc(unittest.TestCase):
    def test_arcs(self):
        for radius in (.053,.208,.311,.661,.99,1.44,1.664,4.762):
            with self.subTest(radius=radius):
                n=game_stock.stations(radius)
                self.assertEqual(n%4,0)
                self.assertLessEqual(n,80)
                self.assertLessEqual(radius*(1-cos(pi/n)),.003 if radius<1 else .0045)

    def test_shoulders(self):
        profile=[(.339,.222),(.39,.228),(2.331,.208),(2.42,.221)]
        rings=game_stock.section('basalt',profile)
        self.assertEqual(rings[0],profile[0])
        self.assertEqual(rings[-1],profile[-1])
        self.assertEqual(game_stock.section('basalt',[(0,.6),(.1,.6),(.2,.6)]),[(0,.6),(.2,.6)])
        bead=[(2.473,.242),(2.511,.226),(2.602,.283)]
        self.assertEqual(len(game_stock.section('freestone',bead)),4)

    def test_mosaic_bearing(self):
        meta=ROOT/'kits/materials/scales.json'
        if not meta.exists():meta=Path('materials/index.json')
        scales=json.loads(meta.read_text())
        discs=[('Compass',compass,4.746,256),('Petal',rose,1.640,96),
               ('Tribunal',rosette,1.405,64),
               ('Sanctuary',lambda f:mosaic(f,2.264),2.331,256)]
        for key,op,radius,n in discs:
            for lod in (0,1):
                with self.subTest(key=key,lod=lod):
                    f=Fabric(key,lod,profile='game')
                    op(f)
                    count=n//2 if lod and key=='Sanctuary' else n
                    self.bearing(f.pack(scales,detail='assembly'),radius,count)

    def bearing(self,mesh,radius,count):
        # The outer ivory tesserae have two outer corners apiece.

        tips=np.unique(mesh['ivory'][:,:2],axis=0)
        tips=tips[np.linalg.norm(tips,axis=1)>radius-.009]
        self.assertEqual(len(tips),count)
        top=mesh['basalt'][:,:3].reshape(-1,3,3)
        # Ignore basalt inlay and downward or vertical skirt triangles.
        top=top[np.max(np.linalg.norm(top[:,:,:2],axis=2),axis=1)>radius+.003]
        a,b,c=top.transpose(1,0,2).astype(float)
        n=np.cross(b-a,c-a)
        top=top[n[:,2]>.9*np.linalg.norm(n,axis=1)]
        a,b,c=top[:,:,:2].astype(float).transpose(1,0,2)
        def side(p,q):
            u=q-p
            v=tips[:,None]-p[None,:]
            return (u[:,0]*v[:,:,1]-u[:,1]*v[:,:,0])>=-1e-8
        hit=(side(a,b)&side(b,c)&side(c,a)).any(axis=1)
        self.assertEqual(int(hit.sum()),count)

if __name__=='__main__':unittest.main()

"""Survey both boarding shoe timbers and the paired masthead leads."""
import json, os, sys, unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
ROOT=Path(__file__).resolve().parents[1]
for p in ('kits/core','kits/blackwood','kits/materials','review'):
    if (ROOT/p).is_dir():sys.path.insert(0,str(ROOT/p))
import boarding, portcraft
from fabric import Fabric
SCALE=ROOT/'kits/materials/scales.json'
META=json.loads((SCALE if SCALE.exists() else Path('materials/index.json')).read_text())

def packed(key,lod,profile):
    f=Fabric(key,lod,profile=profile)
    if key=='Wherry':portcraft.ferry(f,False)
    else:boarding.shoe(f,raft=key=='RaftShoe')
    return f.pack(META)

def surface(v,xy,down=True):
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,np.ascontiguousarray(v[:,:3].reshape(-1,3,3)))
    z=1 if down else -1
    hit=scene.run(np.c_[xy,np.full(len(xy),z)].astype('f'),
                  np.tile([0.,0.,-z],(len(xy),1)).astype('f'),output=1)
    return np.where(hit['geomID']>=0,z*(1-hit['tfar']),np.nan)

class RailStock(unittest.TestCase):
    def test_bearing_and_cover(self):
        pins=np.array([(s*.496,(j+.5)*.187-.17) for s in (-1,1) for j in range(4)])
        samples=np.vstack([pins+[x,y]for x in (-.04,0,.04)for y in np.arange(-.082,.083,.004)])
        # Need the hidden underside at each pin, before same-shell burial.
        with patch.dict(os.environ,KEEP_BURIED='1'):
            for key in ('BoatShoe','RaftShoe'):
                for lod in (0,1):
                    for profile in ('game','source'):
                        with self.subTest(key=key,lod=lod,profile=profile):
                            g=packed(key,lod,profile)
                            cover=surface(g['drift'],samples)-surface(g['oak'],samples)
                            self.assertGreater(np.nanmin(cover),.006)
                            bearing=surface(g['oak'],pins)-surface(g['drift'],pins,False)
                            self.assertGreater(bearing.min(),.005)
                            if not lod:
                                proud=surface(g['iron'],pins)-surface(g['drift'],pins)
                                self.assertGreater(proud.min(),.002)
                                self.assertLess(proud.max(),.014)

    def test_masthead(self):
        # Whipping must wrap the back of the mast, clear of either stay.
        for profile in ('game','source'):
            g=packed('Wherry',0,profile)
            q=g['cord'][:,:3]-[-.309*7.144,0,4.44]
            back=q[(q[:,0]<-.052)&(abs(q[:,2])<.09)]
            self.assertGreater(len(back),20)
            self.assertGreater(np.ptp(back[:,2]),.10)
            self.assertLess(np.hypot(back[:,0],back[:,1]).max(),.09)

if __name__=='__main__':unittest.main()

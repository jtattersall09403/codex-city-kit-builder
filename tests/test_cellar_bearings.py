"""Watch cellar piers stay closed from foot to groin at another height and spread."""
import copy,json,sys,unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon','review'):
    sys.path.insert(0,str(ROOT/path))
from fabric import Fabric
import southcellar
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

class CellarBearings(unittest.TestCase):
    def test_closed_shaft_and_head(self):
        meta=json.loads((ROOT/'kits/materials/scales.json').read_text())
        A=southcellar.A
        for h,rise,batter in ((2.332,1.032,.076),(2.61,.84,.041),(2.18,1.2,0.)):
            for lod in (0,1):
                with self.subTest(h=h,batter=batter,lod=lod):
                    f=Fabric('Bay',lod,profile='game')
                    southcellar.vault(f,h,rise,batter=batter)
                    tri=np.vstack([d[:,:3] for d in f.pack(meta).values()]).reshape(-1,3,3)
                    scene=EmbreeScene();TriangleMesh(scene,np.ascontiguousarray(tri,dtype='f'))
                    def cast(o,d):
                        o=np.ascontiguousarray(o,dtype='f')
                        hit=scene.run(o,np.ascontiguousarray(np.broadcast_to(d,o.shape),dtype='f'),output=1)
                        return np.where(hit['geomID']>=0,hit['tfar'],np.inf)
                    for x in (-2.394,2.394):
                        for y in (-2.172,2.172):
                            sx,sy=(-1 if x>0 else 1),(-1 if y>0 else 1)
                            crown=h+rise*(1-(2.172/A)**2)**.5
                            # Sight lines from both aisles through the pier axis, plinth to groin.
                            z=np.arange(.43,crown-.02,.002)
                            for d,o in (((0,-sy,0),np.column_stack([np.full(len(z),x),np.full(len(z),y+sy*.7),z])),
                                        ((-sx,0,0),np.column_stack([np.full(len(z),x+sx*.7),np.full(len(z),y),z]))):
                                t=cast(o,d)
                                self.assertLess(t.max(),.7+.15)
                                # No bed lets the eye past the recessed core.
                                self.assertLess(t[z<h-.2].max(),.7-.305+.045+batter)

    def test_reject(self):
        f=Fabric('Bad')
        with self.assertRaises(ValueError):southcellar.pier(f,0,0,batter=.09)
        with self.assertRaises(ValueError):southcellar.pier(f,0,0,1.5)

if __name__=='__main__':unittest.main()

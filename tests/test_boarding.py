"""Real packed boat, tread and landing assemblies. No installed district required."""
import itertools, json, sys, unittest
from functools import lru_cache
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','cities/gideon','review'):
    if (ROOT/path).exists():
        sys.path.insert(0,str(ROOT/path))
import boats, estuary, marshboats, portcraft, tidal, waterside, roomcheck
from fabric import Fabric, frame

scale=ROOT/'kits/materials/scales.json'
meta=json.loads((scale if scale.exists() else Path('materials/index.json')).read_text())
lib={'Turn':estuary.landingpad,'Walk':tidal.walk}
marshboats.register_parts(lib)
boats.register_parts(lib)

@lru_cache(None)
def stock(k,lod):
    f=Fabric(k,max(lod,0),profile='game')
    (waterside.fitted(k) if k.startswith('Painter_') else lib[k])(f)
    if lod>=0:
        return np.vstack([v[:,:3] for v in f.pack(meta).values()]).reshape(-1,3,3)
    cube=np.array(list(itertools.product([-.5,.5],repeat=3)))
    faces=np.array([[a,b,c] for a,b,c,d in [(0,2,6,4),(1,5,7,3),(2,3,7,6),
                   (0,4,5,1),(0,1,3,2),(4,6,7,5)] for a,b,c in [(a,b,c),(c,d,a)]])
    if not f.hulls:
        return np.empty((0,3,3))
    return np.concatenate([(cube*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[faces] for h in f.hulls])

def scene(k,slip,lod):
    pts=[]
    def place(key,x=0,y=0,z=0,a=0,u=1,v=1,w=1):
        pts.append((key,(stock(key,lod)*[u,v,w])@frame(a).T+[x,y,z]))
    if slip:
        waterside.reedberth(place,k)
        r=7.236 if k=='Canoe' else 7.342
        ramp=[[0,r-v,2.622-z] for v,z in ((0,0),(1.41,0),(5.1,2.16),(6.13,2.16))]
        board=[ramp[-1],[0,r-6.78,.39],[0,0,.155 if k=='TailRaft' else .13]]
    else:
        *_,r=portcraft.landing(place,k,host=True)
        x=-.34 if k in ('Ferry','Wherry') else 0
        ramp=[[0,-1.35,1.02],[0,-.026,1.02],[0,.832,.468],[0,1.48,.468]]
        board=[[x,1.48,.468],[x,2.12,.46],[x,2.49,.423],[x,r,.155 if k=='TailRaft' else .13]]
    return pts,{'step':ramp,'aboard':board}

class Boarding(unittest.TestCase):
    def test_raft_tails(self):
        depth=max(-stock("TailRaft",lod)[:,:,2].min() for lod in (0,1))
        margin=portcraft.CRAFT["TailRaft"][2]-depth
        self.assertGreaterEqual(margin,0.)
        self.assertLess(margin,.01)

    def test_loaded_route(self):
        for k in portcraft.CRAFT:
            for slip in ((False,True) if k in ('Canoe','TailRaft') else (False,)):
                for lod in (-1,0,1):
                    with self.subTest(craft=k,slip=slip,lod=lod):
                        parts,lines=scene(k,slip,lod)
                        self.assertEqual(sum(name.startswith('Painter_') for name,_ in parts),2)
                        self.assertEqual(sum(name.endswith('Shoe') for name,_ in parts),1)
                        self.assertEqual(sum(name=='Walk' for name,_ in parts),0 if slip else 2)
                        tri=np.concatenate([v for _,v in parts]).astype('f')
                        checks=roomcheck.direct(tri,lines)
                        for v in checks.values():
                            self.assertTrue(v['clear'] and v['supported'],v)
                        if lod==-1:
                            bare=np.concatenate([v for tag,v in parts if not tag.endswith('Shoe')]).astype('f')
                            # The soles of the ferry and the wherry carry a passenger by themselves; every other craft leans on its shoe.
                            self.assertEqual(bool(roomcheck.direct(bare,lines)['aboard']['supported']),k in ('Ferry','Wherry'))

    def test_ship_bridges(self):
        for k,lift,pitch,n in [('Gangway',.379,.197,14),('BoardStrip',-.109,.195,8)]:
            for lod in (0,1):
                with self.subTest(key=k,lod=lod):
                    # Every centre seam has an actual tongue even in the distant mesh.
                    lines={str(i):[[0.,i*pitch,lift*(1-i/n)+(.109 if lift<0 else 0)]] for i in range(1,n)}
                    for v in roomcheck.direct(stock(k,lod),lines).values():
                        self.assertTrue(v['supported'],v)

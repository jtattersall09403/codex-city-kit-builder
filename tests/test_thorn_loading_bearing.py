"""Wall, hoist and board seats on both packed D2 loading cuts."""
from pathlib import Path
import json
import sys
import unittest

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

ROOT=Path(__file__).resolve().parents[1]
for family in ('core','materials','blackwood','thornmarsh'):
    sys.path.insert(0,str(ROOT/'kits'/family))

import house
from fabric import Fabric

SCALES=json.loads((ROOT/'kits/materials/scales.json').read_text())


def pack(lib,key,lod):
    f=Fabric(key,lod,profile='game')
    lib[key](f)
    return {k:b[:,:3].reshape(-1,3,3) for k,b in f.pack(SCALES).items()}, f


def face(parts,points,direction):
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,np.concatenate(parts).astype('f'))
    rays=np.tile(direction,(len(points),1)).astype('f')
    h=scene.run(np.asarray(points,'f'),rays,output=1)
    if (h['geomID']<0).any():
        raise AssertionError(('open',points[h['geomID']<0][:3]))
    axis=np.argmax(np.abs(direction))
    return points[:,axis]+h['tfar']*direction[axis]


class Loading(unittest.TestCase):
    def test_straps(self):
        lib={}
        house.assemble(lib,lambda *args:None,'dres',5,3,2)
        house.warehouse(lib,lambda *args:None,5,3,2)
        house.assemble(lib,lambda *args:None,'temple',3,2,2)
        # Five by five transverse sections through each metal seat. Start
        # inside the neighbouring bay so a second fitting cannot hide a miss.
        for level in (0,1):
            def seat(key,metal,centres):
                data,_=pack(lib,key,level)
                xyz=np.array([(x,y+dy,z+dz) for x,y,z in centres
                              for dy in np.linspace(-.016,.016,5)
                              for dz in np.linspace(-.016,.016,5)])
                spans=[]
                for material in (metal,'oak'):
                    left=face([data[material]],xyz-[.21,0,0],[1,0,0])
                    right=face([data[material]],xyz+[.21,0,0],[-1,0,0])
                    spans.append((left,right))
                width=np.minimum(spans[0][1],spans[1][1])-np.maximum(spans[0][0],spans[1][0])
                self.assertGreater(width.min(),.09)
                print(level,key,len(xyz),'minimum transverse mm',round(width.min()*1000,2))
            for key in ('TmWalk','TmPorch'):
                seat(key,'bronze',[(x,-1.721,2.303) for x in (-1.281,1.281)])
            seat('TmHood','iron',[(x,-.263,z) for x in (-1.394,1.394)
                                  for z in (2.739,3.061)]+[(0,-2.104,3.518)])
            seat('TmDrying','iron',[(x,y,.642) for x in (-2.156,0.,2.156)
                                    for y in (-.365,-1.721)])

    def test_load(self):
        for w,d in ((3,2),(5,3)):
            lib={}; rows=[]
            put=lambda *r: rows.append(r)
            house.assemble(lib,put,'dres',w,d,2)
            house.warehouse(lib,put,w,d,2)
            for k in ('TmDrying','TmHood','TmDresLight'):
                self.assertTrue(any(name==k and np.allclose(pose,[0,1.6*d,0,np.pi]) for name,*pose in rows))
        for level in (0,1):
            h,f=pack(lib,'TmHood',level)
            deck,_=pack(lib,'TmDrying',level)
            wall,_=pack(lib,'TmDresLight',level)
            wood=[h[k] for k in ('oak','endgrain')]
            # Exclude the raised verge beyond the front edge of this strip.
            x,y=np.meshgrid(np.arange(-1.68,1.68,.01),np.arange(-2.003,-.02,.01))
            pts=np.column_stack([x.ravel(),y.ravel(),np.full(x.size,4.7)])
            top=face([h['smoked']],pts,[0,0,-1])
            scene=EmbreeScene()
            mesh=TriangleMesh(scene,np.concatenate(wood).astype('f'))
            hits=scene.run(pts.astype('f'),np.tile([0,0,-1],(len(pts),1)).astype('f'),output=1)
            valid=hits['geomID']>=0
            cover=(top-4.7+hits['tfar'])[valid]
            self.assertGreater(cover.min(),.005)
            pts=np.array([(s*x,y,4.6) for s in (-1,1) for x in (1.34,1.394,1.448)
                          for y in np.linspace(-1.95,-.05,191)])
            rail=face(wood,pts,[0,0,-1])
            pts[:,2]=2.1
            seat=rail-face([h['smoked']],pts,[0,0,1])
            self.assertGreater(seat.min(),.02)
            # Overlap the two posts, the upper hoist beam and the ledger
            # against the actual rear wall, independently of the roof plate.
            def overlap(member,xz):
                pts=np.array([(x,.6,z) for x,z in xz])
                end=face(member,pts,[0,-1,0])
                pts[:,1]=-1.
                return end-face([v+[0,0,z] for v in wall.values() for z in (0,house.RISE)],pts,[0,1,0])
            posts=overlap(wood,[(x,z) for x in (-1.394,1.394)
                               for z in np.linspace(2.1,3.1,41)]+[(0,3.565)])
            self.assertGreater(posts.min(),.03)
            ledger=overlap([deck['oak']],[(x,.52) for x in np.linspace(-1.45,1.45,31)])
            self.assertGreater(ledger.min(),.003)
            # Deck planks on all three joists.
            pts=np.array([(x,-.124-.172*i,1.) for x in (-2.156,0.,2.156) for i in range(11)])
            joist=face([deck['oak']],pts,[0,0,-1])
            pts[:,2]=.02
            board=joist-face([deck['cedar']],pts,[0,0,1])
            self.assertGreater(board.min(),.002)
            self.assertEqual(f.sockets,[['hook',0.,-2.144,3.181,0.]])
            print(level,'hood triangles',sum(map(len,h.values())),
                  'cover, seat, posts, ledger and board minima mm',
                  np.round([a.min()*1000 for a in (cover,seat,posts,ledger,board)],2))


if __name__=='__main__':
    unittest.main()

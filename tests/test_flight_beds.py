"""Two opposed mitres with swapped shallow and steep flights. No site data."""
import json,sys,unittest
from pathlib import Path
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','review','targets/skyrim-se','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/folder))
import assembly_walk,processional
from compose import Group
from fabric import frame

def field(x,y,u,v):
    a,b=np.meshgrid(u,v)
    return a.reshape(-1,1)*x+b.reshape(-1,1)*y

class FlightBeds(unittest.TestCase):
    def test_seams(self):
        path=ROOT/'kits/materials/scales.json'
        meta=json.loads((path if path.is_file() else Path('materials/index.json')).read_bytes())
        up=np.array([0,0,1.])
        for sign in (-1,1):
            yaw=np.radians([sign*76,sign*114.5])
            a,b=[frame(t)[:,1] for t in yaw]
            # Deliberately cut the approaches and the step runs near both limits.
            (l,n,d,h),(r,m,e,k)=[(1.205,10,.303,.121),(2.395,5,.459,.161)][::sign]
            p=n*h*up
            axis=[-(l+n*d)*a,p-l*a,p,p+r*b,p+(r+m*e)*b+m*k*up]
            rows=[]
            processional.from_plan(Group(rows),axis,ivy=False)
            rows=[row for row in rows if row[0].startswith(
                ('ProcessionTread','ProcessionBond','ProcessionSeat','ProcessionHinge'))]
            for lod in (1,0):
                for name,parts in assembly_walk.pack(rows,processional.variants,meta,lod).items():
                    tri=np.concatenate([v for key,v in parts])
                    scene=EmbreeScene()
                    mesh=TriangleMesh(scene,np.ascontiguousarray(tri,dtype='f'))
                    def cast(o,d,limit):
                        depth=scene.run(o.astype('f'),np.tile(d,(len(o),1)).astype('f'),output=1)['tfar']
                        self.assertLess(float(depth.max()),limit,(sign,lod,name,o[depth.argmax()]))
                    for angle,start,count,rise in zip(yaw,(0,3),(n,m),(h,k)):
                        x,y,z=frame(angle).T
                        width=np.linspace(-1.87,1.87,1871)
                        plan=.31*z+field(x,y,width,[-.034,-.011,0,.011,.034])
                        face=-.12*y+field(x,z,width,[.047,rise-.010,rise+.006])
                        for j,q in enumerate(np.linspace(*axis[start:start+2],count+1)):
                            cast(q+plan,-z,.385)
                            if j<count and name=='visual':
                                cast(q+face,y,.16)
                    # Interpolate actual landing end sections. A rectangle in
                    # the bisector frame can extend beyond the outside cheek.
                    u=np.linspace(-1.94,1.94,389)[:,None]
                    ends=[axis[j]+u*frame(t)[:,0] for j,t in zip((1,3),yaw)]
                    cast(np.linspace(*ends,81).reshape(-1,3)+.31*up,-up,.38)

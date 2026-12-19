"""Head lanterns join a skew parapet on the opposite hand to Gideon. No site data."""
import sys,unittest
from pathlib import Path
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood'):
    sys.path.append(str(ROOT/folder))
import processional
from fabric import Fabric,frame

class StairReturns(unittest.TestCase):
    def test_closed_runs(self):
        # The flight bears 21 degrees west of north, so its right cheek enters the platform.
        b=np.radians(21);u=np.array([-np.sin(b),np.cos(b),0]);right=np.array([np.cos(b),np.sin(b),0])
        head=np.array([40.,12.,6.4])
        # Only the upper flight is passed: its foot, then its head.
        flight=(head-u*7.6-[0,0,3.2],head)
        edge=lambda x:(x,11.2+.04*(x-40))
        ends={-1:(edge(25.),edge(36.4)),1:(edge(55.),edge(44.9))}
        section=(('splash',.5,.5,-5.,-2.),('oldstone',.3,.6,-2.2,-.03),('patina',.8,.55,-.18,.054))
        lib={};rows=[]
        processional.returns(lib,lambda *row:rows.append(row),flight,ends,section,1.4)
        # A seven-station build layout names the same pair as its UPPER flight.
        again=[];layout=[None]*4+[*flight,head+u*3]
        processional.returns({},lambda *row:again.append(row),layout[processional.UPPER],ends,section,1.4)
        self.assertEqual(rows,again)
        self.assertEqual(len(rows),2)
        tris=[]
        for key,x,y,z,a in rows:
            f=Fabric(key);lib[key](f)
            for faces in f.faces.values():
                for p,*_ in faces:
                    p=p@frame(a).T+[x,y,z]
                    tris.extend([p[0],p[i],p[i+1]] for i in range(1,len(p)-1))
        scene=EmbreeScene();TriangleMesh(scene,np.ascontiguousarray(tris,dtype='f'))
        def drop(xy):
            o=np.column_stack([xy,np.full(len(xy),20.)]).astype('f')
            return 20-scene.run(o,np.tile([0,0,-1.],(len(o),1)).astype('f'),output=1)['tfar']
        for sign,(far,near) in ends.items():
            lamp=(head+sign*processional.CENTRE*right)[:2]
            # Follow the rail line to the cheek line, then the cheek to the lantern.
            E=np.array(near);e=(E-far)/np.linalg.norm(E-np.array(far))
            cross=lambda a,b:a[0]*b[1]-a[1]*b[0]
            t=cross(lamp-E,u[:2])/cross(e,u[:2])
            self.assertGreater(t,.3)
            corner=E+t*e
            path=np.concatenate([np.linspace(E+e*.01,corner,200),np.linspace(corner,lamp+(corner-lamp)*.01,200)])
            top=drop(path)-head[2]
            self.assertGreater(float(top.min()),.92,sign)
            self.assertLess(float(top.max()),1.048,sign)
            # The bay runs 0.1 m into the cheek thickness. Cut at the outer face it left a slit.
            o=np.array([[*(corner-e*.05/abs(e@right[:2])),head[2]-9]],'f')
            self.assertAlmostEqual(float(scene.run(o,np.array([[0,0,1.]],'f'),output=1)['tfar'][0]),4.,2,sign)
            self.assertGreater(float((top>1.04).mean()),.95,sign)
            # The blind bay leaves the parapet end with its full walk slab.
            low=drop(np.linspace(E+e*.05,E+(corner-E)*.35,60)-[0,.7])-head[2]
            self.assertGreater(float(low.min()),-.2,sign)
        # Only the cheek inside the platform takes the paved margin.
        inside=head[:2]+processional.CENTRE*right[:2]+right[:2]*.9-u[:2]*.5
        outside=head[:2]-processional.CENTRE*right[:2]-right[:2]*.9-u[:2]*1.2
        self.assertAlmostEqual(float(drop(inside[None])[0]-head[2]),.012,2)
        self.assertLess(float(drop(outside[None])[0]),head[2]-.1)

class WallWalk(unittest.TestCase):
    def test_named_bays_only(self):
        # Three bays on a bearing no Gideon run uses. Only the middle bay, 3.2 to 6.4 m along the run, is flagged.
        import terrace_parts
        placed=[];trace=[(0,0,0,0,1)]
        terrace_parts.parapet(lambda k,*a:placed.append((k,*a)),[(3.,4.,7.),(3.+9.6*.6,4.+9.6*.8,7.)],(),ivy=False,trace=trace,walk=[(3.2,6.4)])
        walks=[p for p in placed if p[0]=='TerraceWalk']
        self.assertEqual(len(walks),1)
        np.testing.assert_allclose(walks[0][1:4],trace[2][:3])
        f=Fabric('TerraceWalkTrial');terrace_parts.walk(f)
        v=np.concatenate([q[0] for m in f.faces for q in f.faces[m]])
        # It begins under the 0.553 m wall slab and stays below the 0.1 m pavement.
        self.assertLess(float(v[:,1].min()),.553);self.assertGreater(float(v[:,1].max()),2.)
        self.assertAlmostEqual(float(v[:,2].max()),.085,3)

    def test_flags_follow_the_plan_not_the_trace(self):
        # Unseen: a bent run after a preceding run of any length. Its flagged bays stay put.
        import terrace_parts
        run=[(0.,0.,5.),(0.,12.,5.),(9.,24.,5.)]
        def flagged(before):
            placed=[];trace=[]
            A=lambda k,*a:placed.append((k,*a))
            terrace_parts.parapet(A,[(-20.,0.,5.),(-20.,before,5.)],(),ivy=False,trace=trace)
            terrace_parts.parapet(A,run,(),ivy=False,trace=trace,walk=[(10.,18.)])
            return [tuple(np.round(p[1:3],6)) for p in placed if p[0]=='TerraceWalk']
        short,long=flagged(4.),flagged(31.)
        self.assertEqual(short,long)
        # Bays centred at 10.5 m on the first chord and 13.5 and 16.5 m on the bent one.
        self.assertEqual(len(short),3)
        # A solid run with walk=True flags its one blind bay.
        placed=[];lib={}
        terrace_parts.parapet(lambda k,*a:placed.append((k,*a)),[(0.,0.,5.),(4.,3.,5.)],(),ivy=False,trace=[],solid=True,lib=lib,walk=True)
        self.assertEqual(sum(p[0]=='TerraceWalk' for p in placed),1)

if __name__=='__main__':unittest.main()

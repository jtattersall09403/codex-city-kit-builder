"""Radial ownership across independently composed stalls."""
import sys,unittest,math
from pathlib import Path
for p in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/p))
import rings,arena_parts

def run(i,*jobs,shared=()):
    return dict(start=i,uses=jobs,shared=shared)

def partitions(runs):
    rows=[]
    arena_parts.court(lambda *a:rows.append(a),runs)
    result={}
    for key,*pose in rows:
        if key not in ('RimParty','RimHighParty','RimGateParty'):continue
        x,y,z,a,scale=pose
        j=round(a*18/math.pi+.5)%36
        assert j not in result,(j,key,result.get(j))
        result[j]=(key,round(x,7),round(y,7),round(z,7),scale)
    return result

class Radials(unittest.TestCase):
    def test_adjacency_and_gate_priority(self):
        seq=['bench','shop','gate','trough','cellar','bench']
        expected=partitions([run(7,*seq),run(27,'gate')])
        self.assertEqual([expected[i][0] for i in range(8,13)],
            ['RimHighParty','RimGateParty','RimGateParty','RimHighParty','RimHighParty'])
        for i in range(1,len(seq)):
            for left,right in [((),()),((1,),()),((),(-1,))]:
                rows=[run(7,*seq[:i],shared=left),run(7+i,*seq[i:],shared=right),run(27,'gate')]
                self.assertEqual(partitions(rows),expected)
                self.assertEqual(partitions(rows[::-1]),expected)
    def test_closed_circuit_and_wrap(self):
        jobs=['bench']*36
        jobs[0]='shop'
        jobs[9]=jobs[27]='gate'
        expected=partitions([run(0,*jobs)])
        self.assertEqual(len(expected),36)
        self.assertEqual(expected[0][0],'RimHighParty')
        self.assertEqual(partitions([run(i,j) for i,j in enumerate(jobs)]),expected)
        self.assertEqual(partitions([run(35,*([jobs[-1]]+jobs[:7])),run(7,*jobs[7:-1])]),expected)
    def test_external_ownership_and_overlap(self):
        gates=[run(9,'gate'),run(27,'gate')]
        self.assertNotIn(1,partitions(gates+[run(0,'bench',shared=(1,)),run(1,'shop',shared=(-1,))]))
        with self.assertRaises(ValueError):partitions(gates+[run(35,'bench','shop'),run(0,'shop')])
    def test_unjoined_compatibility(self):
        runs=[run(24,'cellar','bench','forge','gate','draper','trough'),
              run(4,'shop','bench',shared=(1,)),run(8,'bench','gate',shared=(-1,))]
        def build(rows):
            output=[]
            for r in rows:rings.stalls(lambda *a:output.append(a),**r)
            return output
        self.assertEqual(build(rings.scheduled(runs)),build(runs))

if __name__=='__main__':unittest.main()

class Screens(unittest.TestCase):
    def test_slot_screen(self):
        import numpy as np
        from fabric import Fabric
        for reach in (15.9,17.43):
            f=Fabric('s',0);rings.screen(f,reach)
            p=np.concatenate([np.asarray(q) for rows in f.faces.values() for q,*_ in rows])
            self.assertAlmostEqual(-p[:,1].min(),reach+.25,2)
            self.assertLess(-p[:,1].max(),13.61)
            self.assertLess(abs(p[:,0]+1.147).max(),.24)
            x,y,z,w,d,h=f.hulls[0][:6]
            self.assertAlmostEqual(w,reach+.25-13.6,6)
            self.assertGreater(z+h/2,2.8)
            self.assertGreater(sum(len(q) for q,*_ in f.faces['iron']),40)
        lib={};rows=[]
        rings.screens(lambda *a:rows.append(a),lib,[[14,15.9],[20,17.43]],used={3,4})
        self.assertEqual([round(r[4]*18/math.pi) for r in rows],[14,20])
        self.assertEqual(sorted(lib),['RimScreen15900','RimScreen17430'])
        for bad in ([[9,16]],[[28,16]],[[4,16]],[[5,16]]):
            with self.assertRaises(ValueError):rings.screens(lambda *a:0,{},bad,used={3,4})
        for reach in (15.1,18.0):
            with self.assertRaises(ValueError):rings.screen(Fabric('s',0),reach)

class Seating(unittest.TestCase):
    def test_spectator_stair(self):
        import numpy as np,landmarks
        from fabric import Fabric
        f=Fabric('Arena',0);landmarks.arena(f)
        H=[(np.array(h[:6]),np.array(h[6:]).reshape(3,3)) for h in f.hulls]
        def top(p):
            return max([b[2]+b[5]/2 for b,R in H if (abs(R[:2,:2].T@(p-b[:2]))<=b[3:5]/2).all()],default=-9)
        for i in (10,28):
            a=math.tau*i/36;ux=np.array([math.cos(a),math.sin(a)]);ur=np.array([math.sin(a),-math.cos(a)])
            edge=lambda r:1.105-.1735*r
            walk=[top(ux*(edge(8.64)-s)+ur*8.64) for s in (1.2,.48,.16)]
            walk+=[top(ux*(edge(r)+.6)+ur*r) for r in np.arange(8.3,12.88,.04)]
            rises=np.diff(walk)
            self.assertAlmostEqual(walk[0],.021,2)
            self.assertAlmostEqual(walk[-1],.4775+5*.37,3)
            self.assertTrue((rises>=0).all())
            self.assertLess(rises.max(),.19)
            # Every tread on the flight is at least 0.3 m deep.
            runs=np.diff(np.flatnonzero(np.r_[rises[2:]>0,True]))
            self.assertGreaterEqual(runs.min()*.04,.3)
        # The opposite flanks keep their full benches and kerbs.
        self.assertEqual(sum(1 for b,R in H if abs(b[5]-.185)<1e-6 and abs(b[3]-.85)<1e-6),10)

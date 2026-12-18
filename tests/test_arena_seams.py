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

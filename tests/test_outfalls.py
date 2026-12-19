"""Outfall sockets find their drains on an unseen arrangement. No site data."""
import math,sys,unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for part in ('kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(ROOT/part))
import arcades,outfalls
from fabric import Fabric

class Outfalls(unittest.TestCase):
    def setUp(self):
        # A falling tie turned 2.2 rad and lifted to 4.1 m, with a slot drain already beside its first shoe.
        self.lib={};keys=[]
        key=arcades.bridge(keys.append,[[[0,0],[0,2.7]],[[4.3,-.2],[4.6,2.6]]],'fall',self.lib)
        self.rows=[[key,12.,-7.,4.1,2.2,'Rope walk',1,1,1]]
        f=Fabric(key);self.lib[key](f)
        local=[s for s in f.sockets if s[0]=='outfall']
        found=outfalls.sockets(self.rows,{key:f.sockets})
        self.assertEqual(len(found),len(local))
        self.assertEqual(len(found),2)
        # Rotation keeps the shoe distances.
        np.testing.assert_allclose(math.dist(*[o['position'] for o in found]),math.dist(local[0][1:4],local[1][1:4]))
        self.found=found
        x,y,_=found[0]['position']
        self.rows.append(['DrainShell',x+.6,y,4.1,0,'Rope walk',1,1,1])

    def test_drain_each_outfall_once(self):
        new=outfalls.drain(self.lib,self.rows)
        self.assertEqual(len(new),1)
        self.assertIn('DrainSlot',self.lib)
        np.testing.assert_allclose(new[0][1:3],self.found[1]['position'][:2])
        self.assertEqual(new[0][3],4.1)
        # Run again: every outfall now has a drain.
        self.assertEqual(outfalls.drain(self.lib,self.rows),[])
        verdicts=[r['verdict'] for r in outfalls.audit(self.found,self.rows)]
        self.assertEqual(verdicts,['drain','drain'])

    def test_drain_on_sampled_ground(self):
        # The sampler searches below each shoe mouth; where it finds nothing the drain keeps the datum.
        seen=[]
        def ground(x,y,z):
            seen.append(float(z[0]));return np.array([3.9 if x[0]<self.found[1]['position'][0]+.1 else np.nan])
        rows=self.rows[:1]
        new=outfalls.drain(self.lib,rows,ground)
        self.assertEqual(len(new),2)
        np.testing.assert_allclose(seen,[o['position'][2] for o in self.found])
        self.assertEqual(sorted(r[3] for r in new),sorted([3.9 if o['position'][0]<self.found[1]['position'][0]+.1 else 4.1 for o in self.found]))

    def test_audit_open_ground_and_paving(self):
        x0=self.found[1]['position'][0]
        top=lambda x,y,z:'Land' if abs(x-x0)<1e-6 else 'Paving'
        rows=[r for r in self.rows]
        verdicts=[r['verdict'] for r in outfalls.audit(self.found,rows,top)]
        self.assertEqual(verdicts,['drain','open ground'])
        far=[[k,x+5,y,z,a,*rest] if k=='DrainShell' else [k,x,y,z,a,*rest] for k,x,y,z,a,*rest in rows]
        result=outfalls.audit(self.found,far,top)
        self.assertEqual(result[0]['verdict'],'open');self.assertEqual(result[0]['surface'],'Paving')
        self.assertGreater(result[0]['nearest']['distance'],1.5)

if __name__=='__main__':unittest.main()

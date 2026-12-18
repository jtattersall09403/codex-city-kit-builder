"""Site-independent contract for continuous terrace housing. PYTHONPATH=src."""
import sys
from pathlib import Path
for name in ("kits/core","kits/materials","kits/blackwood","cities/gideon","targets/skyrim-argonia"):
    sys.path.append(str(Path(__file__).resolve().parents[1]/name))
"""Rear paving calibration is local, never a move of the enclosing house."""
import unittest
import numpy as np
from fabric import Fabric
from terraceband import Bay,GRADE
from terrace_row import row,cells
from compose import Group

class Grade(unittest.TestCase):
    params=dict(plots=[dict(name='a',width=3),dict(name='b',width=3,chimney=False)],
                knots=[[0,3.8],[19.2,3.8]],pitch=.311,wall=8.689,gallery=True)
    def at_grade(self,**kw):
        placements=[]
        bays=row(Group(placements,'Street'),**self.params,**kw)
        return placements,bays
    def test_compatibility(self):
        a,b=self.at_grade()
        rows,c=self.at_grade(datum=GRADE)
        self.assertEqual(a,rows)
        self.assertEqual(b,c)
        self.assertEqual([q.key for q in b],['BackCourt5f56b458428e','BackCourt5ce6a60e0586'])
        for q in b:
            self.assertNotIn('datum',q.schedule)
            self.assertEqual(Bay(**q.schedule),q)
    def test_sockets(self):
        refs,old=self.at_grade()
        for z in (-.55,-.072,-.035,-.03):
            with self.subTest(z=z):
                rows,bays=self.at_grade(datum=z)
                self.assertEqual(len(refs),len(rows))
                for p,q in zip(refs,rows):self.assertEqual(p[1:],q[1:])
                for a,b in zip(old,bays):
                    self.assertEqual(Bay(**b.schedule),b)
                    self.assertNotEqual(a.key,b.key)
                    f=Fabric(b.key,1,profile='game');b.build(f)
                    drain,=[p[1:4]for p in f.sockets if p[0]=='drain']
                    np.testing.assert_allclose(drain,[b.outlet-.18,b.y(b.outlet)-1.112,z],atol=1e-7)
                rooms=cells('Street',{'a':'ink curing','b':'copy drying'},**self.params,datum=z)
                for h in rooms.values():self.assertAlmostEqual(h.gallery[2],3.4)
    def test_grade_limits(self):
        for z in (-.551,-.029,True,None,float('inf'),float('nan'),'-.072'):
            with self.subTest(z=z),self.assertRaises(ValueError):self.at_grade(datum=z)
if __name__=='__main__':unittest.main()

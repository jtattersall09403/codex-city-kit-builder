"""Ivy keeps its places, gets one companion each, and neighbours never match."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials'):sys.path.append(str(ROOT/folder))
import ivygrowth
from fabric import Fabric


class Growth(unittest.TestCase):
    def scene(self):
        rows=[['Ivy',3.2*i,-2.,3.,0.,'wall',.8,.8,1.2] for i in range(12)]+[['Leaf',0,0,0,0,'wall',1,1,1]];lib={}
        before=[list(r) for r in rows]
        n=ivygrowth.install(lib,lambda *r:rows.append(list(r)),rows)
        return lib,before,rows,n

    def test_places(self):
        lib,before,rows,n=self.scene()
        self.assertEqual(rows[:len(before)],before)
        new=rows[len(before):];self.assertEqual((n,len(new)),(12,12))
        self.assertTrue(all(r[0] in lib and r[1:4]==b[1:4] for r,b in zip(new,before)))
        self.assertTrue(all(a[0]!=b[0] for a,b in zip(new,new[1:])))

    def test_size(self):
        for k in ivygrowth.FORMS:
            f=Fabric(k);f.profile='game';ivygrowth.growth(f,k)
            n=sum(len(p[0])-2 for m in f.faces.values() for p in m);self.assertGreater(n,300,k);self.assertLess(n,2600,k)


if __name__=='__main__':unittest.main()

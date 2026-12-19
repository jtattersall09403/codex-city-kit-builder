"""The smithy fire wall keeps each barred store a real pocket to the fire skin, at any width and count."""
import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for module in ('kits/core','kits/materials','kits/blackwood'):
    sys.path.insert(0,str(ROOT/module))
import smithy

class Boxes:
    def __init__(self):self.rows=[]
    def box(self,m,x,y,z,w,d,h,*rest,**k):self.rows.append((m,x,y,z,w,d,h))
    def beam(self,m,a,b,*rest):self.rows.append((m,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,abs(a[0]-b[0]),abs(a[1]-b[1]),abs(a[2]-b[2])))
    def first(self,x,z,y0):
        """First box met by a ray from (x, y0, z) toward +y."""
        hits=[(y-d/2,m,y) for m,bx,y,bz,w,d,h in self.rows if abs(x-bx)<w/2 and abs(z-bz)<h/2 and y+d/2>y0]
        return min(hits) if hits else None

class FireWall(unittest.TestCase):
    def test_pockets_reach_the_skin(self):
        for W,D,n in ((3.2,4.8,2),(4.8,3.2,3),(6.4,6.4,4)):
            f=Boxes();smithy.firewall(f,W,D,n)
            face=D-.4
            for i in range(n):
                x=1.338*(i-.5*n)+.669
                for dx in (-smithy.POCKET/2+.05,0,smithy.POCKET/2-.05):
                    for z in (.6,1.2,2.0):
                        _,m,y=f.first(x+dx,z,face-.5)
                        # Only the smoked lining or the skin itself closes a pocket.
                        self.assertIn(m,('smoked','plaster'),(W,n,i,dx,z))
                        self.assertGreater(y,D-.2,(W,n,i,dx,z))
                # The head steps down from 2.21 m on the axis to 2.15 and 2.04 m toward the jambs, inside the arch ring.
                for dx,z,open_ in ((0,2.18,True),(.36,2.18,False),(.36,2.1,True),(.52,2.1,False),(0,2.3,False)):
                    self.assertEqual(f.first(x+dx,z,face-.5)[2]>D-.2,open_,(W,n,i,dx,z))
                self.assertLess(f.first(x+smithy.POCKET/2+.05,1.2,face-.5)[2],D-.2)

    def test_hook_rail_spacing(self):
        for x0,x1 in ((0,.9),(-1.2,1.3),(2,4.6)):
            f=Boxes();smithy.hook_rail(f,x0,x1,1.)
            hooks=sorted(x for m,x,y,z,w,d,h in f.rows if m=='iron' and abs(d-.05)<1e-9)
            self.assertGreaterEqual(len(hooks),3)
            self.assertAlmostEqual(hooks[0],x0+.1);self.assertAlmostEqual(hooks[-1],x1-.1)
            gaps=[b-a for a,b in zip(hooks,hooks[1:])]
            self.assertLessEqual(max(gaps),.42+1e-9)
            self.assertLess(max(gaps)-min(gaps),1e-9)

if __name__=='__main__':unittest.main()

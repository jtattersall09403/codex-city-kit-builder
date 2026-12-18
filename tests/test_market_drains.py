"""The rain edge seats on a column, with its grate wholly inside a bay."""
import sys, unittest
from pathlib import Path
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-argonia'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/path))
import numpy as np
from fabric import Fabric
import market_walk,market_floor

class Drainage(unittest.TestCase):
    def test_returns(self):
        for n,stations in [(2,[0,2]),(4,[0,4]),(6,[0,3,6]),(8,[0,3,6,8])]:
            rows=[]
            market_walk.street(lambda *r:rows.append(r),n,drainage=True)
            drains=[r for r in rows if r[0].startswith('MarketOutfall')]
            self.assertEqual([round(r[1]/3.2)for r in drains],stations)
            self.assertEqual(drains[-1][0],'MarketOutfallR')
            self.assertEqual(sum(r[0]=='MarketRill'for r in rows),n)
            for key,x,y,z in drains:
                towards=-1 if key=='MarketOutfallR' else 1
                gx=x+towards*market_floor.SEAT
                self.assertGreater(min(gx,n*3.2-gx),.265+32/70)
                self.assertAlmostEqual(y+.287,-2.966)
                self.assertAlmostEqual(z,market_floor.BED)

    def test_hardware(self):
        lib={}
        market_walk.register(lib)
        for lod in (0,1):
            for name in ('MarketOutfall','MarketOutfallR'):
                f=Fabric(name,lod,profile='game')
                lib[name](f)
                markers={k:p for k,*p in f.sockets}
                self.assertEqual(sum(k=='clamp' for k,*p in f.sockets),3)
                x,y,z=markers['foot'][:3]
                u,v,h=markers['shoe'][:3]
                self.assertLess(abs(u-x)+.076,.30)
                self.assertLess(abs(v-y)+.076,.115)
                self.assertGreater(h-z,.025)
                self.assertEqual(len(f.faces),3)
                # Full width, rendered coverage of the foot and no overhead
                # obstruction at the player's capsule above the climb limit.
                for faces in f.faces.values():
                    for poly,_,_ in faces:
                        if poly[:,2].max()<z+32/70 or poly[:,2].min()>z+128/70:continue
                        self.assertGreater(abs(x)-abs(poly[:,0]).max(),32/70)
                top=max(poly[:,2].max() for poly,_,_ in f.faces['bronze'])
                self.assertGreater(top+market_floor.BED,6.097-.129+.02)
                for cx,cy,cz in (p[1:4]for p in f.sockets if p[0]=='clamp'):
                    pad=np.concatenate([p for p,_,_ in f.faces['bronze'] if
                        abs(p[:,2].mean()-cz)<.10 and p[:,1].min()>.45])
                    self.assertLess(pad[:,1].min(),cy)
                    self.assertGreater(pad[:,1].max(),cy+.01)
                self.assertEqual(len(f.hulls),1)
                self.assertGreater(abs(f.hulls[0][0]-x)-f.hulls[0][3]/2,32/70)
                self.assertLess(sum(len(p)-2 for m in f.faces.values()for p,_,_ in m),4500 if not lod else 800)

if __name__=='__main__':unittest.main()

"""A portico belongs to the same coordinated shop and gallery run."""
import sys,unittest
from pathlib import Path
for name in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-argonia'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/name))
import compose,market_walk,settlement
class Market(unittest.TestCase):
    def test_run(self):
        for widths in ([3,3],[4,3,4]):
            rows=[]
            n=sum(widths)
            ps=[dict(name=str(i),width=w) for i,w in enumerate(widths)]
            k=[[0,3.8],[n*3.2,3.8]]
            a=compose.Group(rows,'Test')
            for bad in [[widths[0]//2],[widths[0]+1],[-1],[n],[0,0]]:
                with self.assertRaises(ValueError):
                    market_walk.row(a,ps,k,stalls=bad)
                self.assertFalse(rows)
            compose.recipes['market-row'](a,ps,k,stalls=[0,n-1],datum=-.035,drainage=True)
            lib=settlement.registry(rows)
            self.assertFalse({r[0] for r in rows}-set(lib))
            for key,count in [("MarketWalk",n),("MarketRill",n),('MarketStall',2),('MarketR',1),('Colonnade',n)]:
                self.assertEqual(sum(r[0]==key for r in rows),count)

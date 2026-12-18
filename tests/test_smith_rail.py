"""The armour reserve and rail must leave a passable turn into the till aisle."""
import unittest,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for module in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/module))
import smithy
from fabric import Fabric
class SmithRail(unittest.TestCase):
    def test_bench_approach(self):
        for width,depth in ((3,2),(4,2),(3,3),(5,4)):
            door=width//2
            spec=dict(widthBays=width,depthBays=depth,doorBay=door,share=1.34,niches=3,
                      flue=[-width*1.6+1.6125,3.711-depth*1.6],
                      front='W'*door+'D'+'W'*(width-door-1),back='S'*width,
                      left='S'+'W'*(depth-1),right='S'+'W'*(depth-1))
            room=Fabric('SmithyShop',1,profile='game')
            smithy.build(room,spec)
            counter,= [h for h in room.hulls if np.allclose(h[3:6],[2.808,.62,1.052])]
            y=counter[1]
            stock=Fabric('SmithyShop',1,profile='game')
            smithy.shop(stock)
            # Counter local X runs opposite to room Y. Include its end cap.
            end=y-min(pt[0]for g in stock.faces.values() for face,_,_ in g for pt in face)
            reserved=smithy.places(spec)
            armour,size,work=reserved['Armour']
            edge=armour[1]-size[1]/2
            self.assertGreaterEqual(edge-end,1.19)
            self.assertGreater(min(work[1]-end,edge-work[1]),32/70)
            sales=reserved['Sales'][0]
            self.assertAlmostEqual(sales[1],y-.748)
            self.assertAlmostEqual(sales[0],counter[0])
            points={k:p[:3] for k,*p in room.sockets}
            self.assertAlmostEqual(points['station-Customer'][1],y)
            self.assertLess(abs(points['station-Wicket'][1]-y),.52)
            self.assertGreater(points['station-Wicket'][0]-counter[0]-.31,32/70)
            if depth>2:self.assertAlmostEqual(y,2.7-depth*1.6)

if __name__=='__main__':unittest.main()

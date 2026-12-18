"""Plan-level study on arrangements the Gideon survey never held."""
from pathlib import Path
import sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'review'))
import macro

class Plan(unittest.TestCase):
    def test_non_square_pixels_keep_each_axis(self):
        plan=dict(pixels=[1000,500],metres=[400,300],origin=[250,100])
        self.assertEqual(macro.loc(plan,[750,350]),(200.,-150.))
        plan.update(wall=[[0,0],[9,0],[9,9],[0,9]],gates={'2':'Mill gate','0':'Ford gate'})
        self.assertEqual(macro.solved(plan,{'Mill gate':(9,5,2.6)}),[[0,0],[9,0],[9.,5.],[0,9]])
        self.assertEqual(plan['wall'][2],[9,9])
        row,gone=macro.residuals({'Mill':(3,4),'Ford':(1,1)},{'Mill':(0,0,9)})
        self.assertEqual(row['miss'],5.)
        self.assertTrue(gone['missing'])

    def test_trace_reports_the_farthest_drift(self):
        built=[(x,0) for x in np.arange(0,20.5,.5)]
        r=macro.trace([(0,0),(20,0),(20,6)],built)
        self.assertLess(r['mean'],2.)
        self.assertAlmostEqual(r['max'],6.,places=2)

    def test_a_row_of_equal_ridges_is_one_band(self):
        # eleven houses on an east-west row, three of them a storey taller and scattered
        tall={2,6,9}
        roofs=[(f'H{i}',-25+5*i,30+.1*i,2.,13.4 if i in tall else 10.)for i in range(11)]
        r=macro.bands(roofs,centre=(0,0))
        self.assertEqual((r['bands'],r['modalShare']),(2,round(8/11,3)))
        self.assertEqual(r['longestRun'],3)
        even=macro.bands([(n,x,y,b,10.) for n,x,y,b,_ in roofs])
        self.assertEqual((even['bands'],even['longestRun'],even['neighbourSame']),(1,11,1.))
        with self.assertRaises(ValueError):macro.bands([])

    def test_silhouette_follows_the_bearing(self):
        # a tower east of a long low shed. Along the north axis both show, along the east axis the shed hides in line
        boxes=[(-30,-4,10,4,6.),(20,-3,26,3,21.)]
        ns=macro.skyline(boxes,0);ew=macro.skyline(boxes,270)
        self.assertEqual((ns['top'],ns['width']),(21.,46.))
        self.assertEqual(ns['longestLevel'],40.)
        self.assertEqual((ew['width'],ew['median']),(8.,21.))
        self.assertEqual(ns['peaks'],1)

    def test_frontage_is_measured_on_each_hand(self):
        # travelling north with buildings on the west only: that is the left hand
        r=macro.frontage([(-10,0,-2,20)],[(0,0),(0,20)],near=2,far=10)
        self.assertEqual((r['left'],r['right']),(1.,0.))
        back=macro.frontage([(-10,0,-2,20)],[(0,20),(0,0)],near=2,far=10)
        self.assertEqual((back['left'],back['right']),(0.,1.))

    def test_one_approach_or_two(self):
        one={'lane':[(-100,0),(-10,0)],'yard':[(-10,0),(0,5)],'bypass':[(-100,80),(100,80)]}
        r=macro.approaches(one,(0,0),40)
        self.assertTrue(r['single'])
        self.assertEqual(r['groups'],[['lane','yard']])
        two=dict(one,postern=[(0,90),(0,10)])
        r=macro.approaches(two,(0,0),40)
        self.assertFalse(r['single'])
        self.assertEqual(len(r['crossings']),2)
        # a way that passes straight through counts twice
        self.assertEqual(len(macro.approaches({'through':[(-90,5),(90,5)]},(0,0),40)['crossings']),2)

    def test_shore_counts_both_kinds_of_disagreement(self):
        h=np.full((40,40),-1.);h[:,:24]=1.   # built land reaches 12 m east at two samples a metre
        r=macro.shore([[(0,0),(10,0),(10,-20),(0,-20)]],h,0.,0.)
        self.assertEqual((r['dryOnPaintedWater'],r['wetOnPaintedLand']),(30.,0.))
        self.assertAlmostEqual(r['shoreMax'],2.,delta=.6)

if __name__=='__main__':unittest.main()

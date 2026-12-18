"""Service fittings under a lean-to keep a walk past them."""
from pathlib import Path
import sys,os,json,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/blackwood','cities/gideon'):sys.path.append(str(ROOT/sub))
import terrace

class TestService(unittest.TestCase):
    # Unseen roof: 4.1 m front, skewed backing, rotated house.
    def run_fit(self,depths,fit):
        rec=dict(house='Cross',front=4.1,depths=depths,origin=[3.,-2.,5.],yaw=.7,fit=fit)
        out=[];here=os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(d+'/survey');Path(d+'/survey/backing.json').write_text(json.dumps([rec]))
            os.chdir(d)
            try:terrace.service(lambda x,y,a,g,z:lambda k,*p:out.append((k,*p)))
            finally:os.chdir(here)
        return out
    def test_fits(self):
        out=self.run_fit([5.,4.2],[['CisternCut',1.2],['RimRack',2.6],['CatchLong',3.]])
        self.assertEqual([k for k,*_ in out],['CisternCut','RimRack','CatchLong'])
        rack=out[1];self.assertLess(rack[2],4.6)
    def test_refused(self):
        for depths,fit in [([2.6,2.6],[['CisternCut',1.5]]),([3.5,3.5],[['RimRack',2.]]),
                           ([5.,5.],[['CisternCut',.5]]),([5.,5.],[['Bench',2.]])]:
            with self.assertRaises(ValueError):self.run_fit(depths,fit)

if __name__=='__main__':unittest.main()

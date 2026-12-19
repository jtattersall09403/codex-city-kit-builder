"""Relief carried with a site moved by a project registration. No Gideon data."""
import ast
import unittest
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates

ROOT=Path(__file__).resolve().parents[1]

def load():
    # land.py reads the survey when imported, so compile only the operator.
    tree=ast.parse((ROOT/'cities/gideon/land.py').read_text())
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='transplant')
    space={'np':np,'map_coordinates':map_coordinates}
    exec(compile(ast.Module([node],[]),'land.py','exec'),space)
    return space['transplant']

class TestTransplant(unittest.TestCase):
    def setUp(self):
        # An unseen 100 m square at half-metre steps: a mound at (30,-40) on a tilted plain.
        self.origin=(0.,0.)
        y,x=np.mgrid[0:-100:201j,0:100:201j]
        self.x,self.y=x,y
        self.z=.02*x+np.clip(6-.3*np.hypot(x-30,y+40),0,None)
    def test_no_shift_is_identity(self):
        out=load()(self.z,self.x,self.y,(30,-40),(0.,0.),origin=self.origin)
        self.assertIs(out,self.z)
    def test_moved_site_keeps_its_relief_and_far_ground(self):
        shift=(17.5,-12.)
        centre=(30+shift[0],-40+shift[1])
        out=load()(self.z,self.x,self.y,centre,shift,origin=self.origin,radius=12.,feather=6.)
        at=lambda f,u,v:f[int(round(-v*2)),int(round(u*2))]
        # The mound summit and a point on its flank sit at the surveyed heights in the new place.
        for du,dv in [(0,0),(4,-3),(-6,2)]:
            self.assertAlmostEqual(at(out,centre[0]+du,centre[1]+dv),at(self.z,30+du,-40+dv),places=5)
        # Ground beyond radius plus feather is untouched.
        far=np.hypot(self.x-centre[0],self.y-centre[1])>18.01
        self.assertTrue(np.array_equal(out[far],self.z[far]))
        # The feather stays between the two fields.
        ring=(np.hypot(self.x-centre[0],self.y-centre[1])>12.5)&~far
        src=.02*(self.x-shift[0])+np.clip(6-.3*np.hypot(self.x-shift[0]-30,self.y-shift[1]+40),0,None)
        lo=np.minimum(self.z,src)-1e-6;hi=np.maximum(self.z,src)+1e-6
        self.assertTrue(np.any(np.abs(out[ring]-self.z[ring])>.01))
        self.assertTrue(np.all(out[ring]>=lo[ring]) and np.all(out[ring]<=hi[ring]))

if __name__=='__main__':unittest.main()

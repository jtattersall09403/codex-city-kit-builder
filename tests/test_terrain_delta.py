"""Registration and difference of a city landform against a downstream heightmap."""
from pathlib import Path
import sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import terrain_delta as t

class Register(unittest.TestCase):
    def world(self):
        # 40 x 50 samples, origin at the north-west corner, a plane rising 70 units a sample eastward and
        # 35 units a sample northward: one metre and half a metre of height per 128 units
        r,c=np.mgrid[0:40,0:50]
        return (70.*c-35.*r).astype('f'),(-6400.,9600.)

    def test_world_point_lands_on_its_own_sample(self):
        w,origin=self.world();anchor=(-6400.+128*20,9600.-128*10)
        self.assertAlmostEqual(float(t.register(w,origin,anchor,0.,0.)),(70*20-35*10)/70,places=5)
        # 128 units east is one sample: one metre higher on this plane. North is up the rows.
        self.assertAlmostEqual(float(t.register(w,origin,anchor,128/70,0.)),16.,places=4)
        self.assertAlmostEqual(float(t.register(w,origin,anchor,0.,128/70)),15.5,places=4)
        self.assertAlmostEqual(float(t.register(w,origin,anchor,0.,0.,water=140.)),13.,places=5)
        with self.assertRaises(ValueError):t.register(w,origin,anchor,-60.,0.)

    def test_grid_sits_on_land_samples_row_zero_north(self):
        anchor=(-1000.3,517.9);x,y=t.grid(anchor,-20.,15.,30.)
        wx=anchor[0]+70*x;wy=anchor[1]+70*y
        self.assertTrue(np.allclose(wx/128,np.round(wx/128)) and np.allclose(wy/128,np.round(wy/128)))
        self.assertGreater(y[0,0],y[-1,0]);self.assertLess(x[0,0],x[0,-1])
        self.assertTrue(x.min()>=-20 and x.max()<=10 and y.max()<=15+128/70 and y.min()>=-15-128/70)

    def test_cut_fill_and_water_are_kept_apart(self):
        a=(128/70)**2
        city=np.array([[2.,2.,-1.],[2.,5.,-1.]]);world=np.array([[2.2,-1.,1.],[0.,9.,-3.]])
        r=t.compare(city,world)
        self.assertEqual(r['share'],round(5/6,3))
        self.assertAlmostEqual(r['fill'],round((3+2+2)*a),delta=1)
        self.assertAlmostEqual(r['cut'],round((.2+2+4)*a),delta=1)
        self.assertAlmostEqual(r['cityDryWorldWet'],2*a,delta=.1)
        self.assertAlmostEqual(r['cityWetWorldDry'],a,delta=.1)
        self.assertEqual((r['max'],r['median']),(4.,2.))
        only=t.compare(city,world,[[1,0,0],[0,0,0]])
        self.assertEqual((only['share'],only['fill'],only['cut']),(0.,0.,1.))
        with self.assertRaises(ValueError):t.compare(city,world,np.zeros((2,3)))

    def test_regions_follow_a_skewed_way(self):
        x,y=np.meshgrid(np.arange(-20,21.),np.arange(20,-21.,-1))
        m=t.corridor(x,y,[(-10,-10),(10,10)],2.)
        self.assertTrue(m[20,20] and m[10,30] and not m[30,30] and not m[5,36])
        ring=t.inside(x,y,[(-5,-5),(12,-5),(12,8),(-5,8)])
        self.assertTrue(ring[20,20] and ring[14,30] and not ring[20,10] and not ring[5,20])
        self.assertEqual(int(t.disc(x,y,(3,-4),1.5).sum()),9)

if __name__=='__main__':unittest.main()

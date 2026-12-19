"""Registration and difference of a city landform against a downstream heightmap."""
from pathlib import Path
import json,sys,unittest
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

    def test_patch_blends_a_terrace_and_only_dredges_water(self):
        # a 4 m terrace and a basin 3 m deep on a flat world 1 m above water. A second basin is already deeper.
        n=160;m=128/70;world=np.full((n,n),1.);city=world.copy()
        land=np.zeros((n,n),bool);land[60:90,30:60]=True;city[land]=5.
        wet=np.zeros((n,n),bool);wet[60:90,100:130]=True;city[wet]=-3.
        deep=np.zeros((n,n),bool);deep[120:140,60:80]=True;city[deep]=-2.;world[deep]=-6.
        r,f=t.patch(city,world,land,wet|deep)
        self.assertEqual((r['land']['mean'],r['land']['max'],r['land']['cut']),(4.,4.,0.))
        self.assertAlmostEqual(r['water']['cut'],900*m*m*4,delta=2)
        self.assertEqual(r['water']['fill'],0.)
        self.assertAlmostEqual(r['water']['waterAdded'],900*m*m,delta=1)
        # 6 m of skirt a metre of difference: 24 m wide to the sample, a mean gradient of 1 in 6, no step
        self.assertAlmostEqual(r['skirt']['widthMax'],24.,delta=m)
        self.assertLess(r['skirt']['slopeP95'],.25)
        self.assertLess(r['skirt']['maxSlope'],.4)
        row=f['after'][75,:32];self.assertEqual(row[0],1.)
        self.assertTrue(np.all(np.diff(row)>=0) and np.diff(row).max()<.55)
        # two works closer than their skirts ramp into each other instead of leaving a notch
        both=land.copy();both[60:90,70:80]=True;near=city.copy();near[60:90,70:80]=.4
        r2,f2=t.patch(near,world,both,wet|deep);gap=f2['after'][75,60:70]
        self.assertTrue(np.all(np.diff(gap)<0) and np.abs(np.diff(f2['after'][75,58:72])).max()<1.6)
        self.assertFalse(f['skirt'][130,70] or f['skirt'][130,50])   # nothing to blend beside the deep basin
        self.assertGreater(r['skirt']['waterAdded'],0)
        with self.assertRaises(ValueError):t.patch(city,world,np.zeros((n,n),bool),np.zeros((n,n),bool))

    def test_bank_between_the_footprint_and_a_river_goes_under_but_not_a_seat(self):
        # a wall on a 6 m pad, a river 13 m east of it cut straight down through the pad, and a bridge seat
        # south of the bank. The bank is a fringe: the river must meet the wall foot. The river is not cut again.
        n=140;world=np.full((n,n),6.);world[:,67:80]=-1.;city=np.full((n,n),2.)
        wall=np.zeros((n,n),bool);wall[:,50:60]=True;seat=np.zeros((n,n),bool);seat[100:106,64:67]=True
        r,f=t.patch(city,world,wall|seat,np.zeros((n,n),bool))
        self.assertTrue((f['after'][30:80,60:67]<=0).all())            # the bank is water up to the wall
        self.assertTrue((f['after'][wall]==2.).all() and (f['after'][seat]==2.).all())   # required ground untouched
        self.assertTrue((f['after'][100:106,60:64]>0).all())           # the bank that joins wall and seat stays
        self.assertGreaterEqual(f['after'][30:80,68:79].min(),-1.01)   # no trench under the river
        self.assertGreater(r['skirt']['trimmed'],0)

    def test_short_crossing_of_world_water_is_spanned_not_dammed(self):
        # a world river runs north to south. The city's own river and bridge lie just west of it and the
        # way leaves the bridge across the world river: that piece of the way must stay water.
        n=120;m=128/70;world=np.full((n,n),2.);world[:,60:68]=-1.;city=np.full((n,n),2.);city[:,48:60]=-2.
        way=np.zeros((n,n),bool);way[56:62,20:100]=True
        r,f=t.patch(city,world,way&(city>0),way&(city<=0))
        self.assertAlmostEqual(r['water']['spanned'],6*8*m*m,delta=1)
        self.assertFalse(f['land'][58,60:68].any());self.assertTrue(f['water'][58,60:68].all())
        self.assertTrue((f['after'][40:80,60:68]<=0).all())            # no dam, no raised shard beside the crossing
        self.assertTrue((f['after'][58,48:68]<=0).all() and f['after'][58,70]==2.)
        # a broad stretch of required ground on world water is still filled
        wide=world.copy();wide[:,60:110]=-1.
        r,f=t.patch(city,wide,way&(city>0),way&(city<=0))
        self.assertEqual(r['water']['spanned'],0.);self.assertTrue((f['after'][58,60:100]>0).all())

    def test_no_spit_is_left_between_two_waters(self):
        # two world rivers 7 m apart. A basin is dredged in the west one, so its skirt takes in the ridge.
        n=120;world=np.full((n,n),2.);world[:,40:50]=-1.;world[:,54:64]=-1.;city=world.copy()
        basin=np.zeros((n,n),bool);basin[50:60,40:50]=True;city[basin]=-2.
        r,f=t.patch(city,world,np.zeros((n,n),bool),basin)
        self.assertGreater(r['skirt']['trimmed'],0)
        self.assertTrue((f['after'][50:60,50:54]<=0).all())            # the ridge beside the basin is under water
        self.assertEqual(f['after'][10,52],2.)                         # outside the patch the world is untouched
        # a 37 m neck between the rivers is ground, not a spit
        world=np.full((n,n),2.);world[:,40:50]=-1.;world[:,70:80]=-1.;city=world.copy();city[basin]=-2.
        r,f=t.patch(city,world,np.zeros((n,n),bool),basin)
        self.assertEqual(r['skirt']['trimmed'],0.);self.assertTrue((f['after'][50:60,55:70]>0).all())
        # a nib of required ground left between waters goes under with them, broad ground does not
        world=np.full((n,n),-1.);city=np.full((n,n),-2.);nib=np.zeros((n,n),bool);nib[55:57,60:62]=True;world[nib]=1.;city[nib]=2.
        isle=np.zeros((n,n),bool);isle[20:40,20:40]=True;world[isle]=1.;city[isle]=2.
        wet=np.zeros((n,n),bool);wet[50:62,50:70]=True
        r,f=t.patch(city,world,nib|isle,wet&~nib)
        self.assertTrue((f['after'][55:57,60:62]<=0).all() and (f['after'][isle]==2.).all())

class SiteTerms(unittest.TestCase):
    """Report regions and required ground come from a site file, tested on an unseen layout."""
    def setUp(self):
        self.y,self.x=np.mgrid[20:-20.5:-.5,-20:20.5:.5][0],np.mgrid[20:-20.5:-.5,-20:20.5:.5][1]
        self.city=np.where(self.x<10,3.,-1.)
        self.ring=[[-8,-8],[8,-8],[8,8],[-8,8]]
        self.wall=t.inside(self.x,self.y,self.ring)
        self.routes={'road/route-ford':[(0,-8),(0,-20)]}
        boxes={'Mill':[(12,0,14,2)],'Barge':[(15,-5,17,-4)]}
        self.hosts=lambda q:[b for k in q.get('labels',[]) for b in boxes.get(k,[])]
        self.args=(self.x,self.y,self.city,self.wall,self.ring,self.routes,{'mill':(13,1)},self.hosts)

    def test_terms_are_conjunctions(self):
        m=t.area({'wall':True,'above':2},*self.args)
        self.assertEqual(m.sum(),self.wall.sum())
        self.assertFalse(t.area({'wall':True,'atMost':2},*self.args).any())
        beyond=t.area({'roads':['road/route-ford'],'half':1,'outside':True},*self.args)
        self.assertTrue(beyond.any() and not (beyond&self.wall).any() and (abs(self.x[beyond])<=1).all())
        self.assertTrue(t.area({'disc':'mill','radius':1},*self.args)[np.hypot(self.x-13,self.y-1)<=1].all())
        r=t.area({'rect':[-1,-1,1,1]},*self.args)
        self.assertEqual(r.sum(),9)

    def test_required_union_and_missing_routes(self):
        spec={'regions':[{'name':'Ford','roads':['road/route-ford','road/route-gone'],'half':2}],
              'required':{'land':[{'wall':True},{'hosts':{'labels':['Mill'],'pad':1}}],'water':[{'hosts':{'labels':['Barge']}}]}}
        built=t.any_of(spec['required']['land'],*self.args)
        self.assertTrue(built[self.wall].all() and built[(self.x==13)&(self.y==1)].all())
        afloat=t.any_of(spec['required']['water'],*self.args)
        self.assertTrue(afloat[(self.x==16)&(self.y==-4.5)].all() and not (afloat&built).any())
        self.assertEqual(t.missing(spec,self.routes),['road/route-gone'])

    def test_gideon_file_names_the_roads_lane_work(self):
        spec=json.loads((Path(__file__).resolve().parents[1]/'cities/gideon/terrain-delta.json').read_text())
        labels={l for term in spec['required']['land'] for l in term.get('hosts',{}).get('labels',[])}
        self.assertLessEqual({'Bridge piers','Road walls','East Road','Watch Track','South Road','East Bridge','Bridge seats','Causeway'},labels)
        ways={r for term in spec['required']['land'] for r in term.get('roads',[])}
        self.assertIn('road/route-watch-track',ways)

if __name__=='__main__':unittest.main()

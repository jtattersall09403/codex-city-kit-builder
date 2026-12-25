"""Physical stock tests for occupied Thorn tiers with roof-supported pylon.

Uses independent packed visual and collision triangle streams, including
mid cuts. No city placement, terrain or room programme is implied.
"""
import unittest
from functools import partial
import numpy as np
from test_factor_back import streams,cast
from palace_tier import tier,pylon,stair_dimensions,STAIR_WIDTH,WALL,profile,_arch,_rail
from streets import leaf
import headroom

W,D,H,PX=19.2,9.6,3.4,4.4
GW,GD,GH=7.4,5.5,3.6
OPENINGS=[(-7.2,1.03,'door'),(-4.1,1.03,'arcade'),(-1.0,.55,'window'),(4.4,1.28,'arcade')]

class PalaceTier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tier=streams(partial(tier,width=W,depth=D,height=H,pylon_x=PX,openings=OPENINGS),key='PalaceTier')
        cls.gallery=streams(partial(tier,width=GW,depth=GD,height=GH,pylon_x=None,stair=False,gallery=True),key='PalaceGallery')
        cls.crown=streams(pylon,key='PalacePylon')
        cls.other=streams(partial(pylon,width=7.2,depth=4.8,height=12.7),key='UpperPylon')
        cls.leaf=streams(partial(leaf,detailed=True),key='PalaceLeaf')

    def test_envelopes_and_budget(self):
        # Gross side-stair width, original bronze crest and real rail
        # count are included. Both stock sizes stay inside their sockets.
        for name,meshes,lo,hi,cap in [
            ('tier',self.tier,[-W/2-.10,-.56,-.14],[W/2+STAIR_WIDTH+.08,D+.10,H+1.10],(32000,6500)),
            ('gallery',self.gallery,[-GW/2-.10,-1.41,-.14],[GW/2+.10,GD+.10,GH+1.10],(12500,3700)),
            ('pylon',self.crown,[-4.3,-.10,-.02],[4.3,5.79,15.31],(8000,4000)),
            ('upper',self.other,[-3.6,-.10,-.02],[3.6,4.89,12.71],(8000,4000))]:
            for mode,t in meshes.items():
                with self.subTest(name=name,mode=mode):
                    v=t.reshape(-1,3)
                    self.assertTrue(np.all(v.min(axis=0)>=lo), v.min(axis=0))
                    self.assertTrue(np.all(v.max(axis=0)<=hi), v.max(axis=0))
                    self.assertLess(len(t),cap[1] if mode=='mid' else cap[0])

    def test_floor_deck_and_roof_supported(self):
        # Actual occupied left interior, avoiding full-depth pylon piers;
        # compare lower floor, ceiling, and level upper public deck.
        for mode,t in self.tier.items():
            with self.subTest(mode=mode):
                x,y=np.meshgrid(np.linspace(-8.4,-2.1,12),np.linspace(1.18,8.45,13))
                a=np.column_stack((x.ravel(),y.ravel(),np.full(x.size,1.35)))
                np.testing.assert_allclose(cast(t,a,[0,0,-1]),1.35,atol=.014)
                np.testing.assert_allclose(cast(t,a,[0,0,1]),H-.27-1.35,atol=.018)
                b=a.copy();b[:,2]=H+.7
                np.testing.assert_allclose(cast(t,b,[0,0,-1]),.7,atol=.014)
                # Each actual pylon bore leg should sit over the roof and
                # be supported by continuous piers below the bearing slab.
                for sign in (-1,1):
                    x,y=np.meshgrid(PX+sign*np.linspace(2.35,4.04,7),np.linspace(.86,5.4,10))
                    z=np.full(x.size,H-.36)
                    p=np.column_stack((x.ravel(),y.ravel(),z))
                    np.testing.assert_allclose(cast(t,p,[0,0,-1]),H-.36,atol=.014)
                    p[:,2]=H+.5
                    np.testing.assert_allclose(cast(t,p,[0,0,-1]),.5,atol=.014)

    def test_actual_pylon_open_bore(self):
        for slot,depth in [(self.crown,5.7),(self.other,4.8)]:
            for mode,t in slot.items():
                with self.subTest(depth=depth,mode=mode):
                    floor=np.array([[0.,-.32,0.],[0.,depth+.32,0.]])
                    self.assertFalse(headroom.test(t,*floor,bottom=.055))
                    for x in (-2.75,2.75):
                        ray=cast(t,[[x,-.6,.6]],[0,1,0]);self.assertTrue(0.<ray[0]<1.3)

    def test_door_and_occupied_alternate_gallery(self):
        for meshes,x in [(self.tier,-7.2),(self.gallery,-GW/4)]:
            for mode,t in meshes.items():
                with self.subTest(x=x,mode=mode):
                    a,b=np.array([x,-.80,0.]),np.array([x,1.3,0.])
                    self.assertFalse(headroom.test(t,a,b,bottom=.055))
                    self.assertTrue(headroom.test(np.concatenate((t,self.leaf[mode]+[x,.70,0])),a,b,bottom=.055))
        for mode,t in self.gallery.items():
            # Real raised gallery, separate doorway and covered approach.
            x,y=np.meshgrid(np.linspace(-2.62,2.62,12),np.linspace(1.05,GD-.95,12))
            p=np.column_stack((x.ravel(),y.ravel(),np.full(x.size,1.35)))
            np.testing.assert_allclose(cast(t,p,[0,0,-1]),1.35,atol=.014)
            np.testing.assert_allclose(cast(t,p,[0,0,1]),GH-.27-1.35,atol=.017)

    def test_side_stair_treads_turn_and_guards(self):
        n,run,landing=stair_dimensions(H,D)
        x=W/2+STAIR_WIDTH/2
        for mode,t in self.tier.items():
            for off in (-.65,0.,.65):
                p=np.array([[x+off,(i+.50)*.325,(i+1)*H/n+.12] for i in range(n)])
                np.testing.assert_allclose(cast(t,p,[0,0,-1]),.12,atol=.012)
            # Turn through real parapet gap, along supported roof plane.
            y=run+.55
            a,b=np.array([x,y,H]),np.array([W/2-1.1,y,H])
            self.assertFalse(headroom.test(t,a,b,bottom=.055))
            # Physical guard at exposed rear, not just visual lattice.
            q=np.array([[W/2-1.2,D-.57,H],[W/2-1.2,D+.45,H]])
            self.assertTrue(headroom.test(t,*q,bottom=.055))

    def test_fanlights_pylon_belts_and_rail_apertures(self):
        # Cut head glazing outside the former triangular backing at one
        # station. Both visible meshes seat the pane in the deep reveal.
        spring,peak=profile(H)
        z=2.45;x=-7.2+.66*_arch(z,1.03,spring,peak)
        for mode in ('near','mid'):
            distance=cast(self.tier[mode],[[x,-1,z]],[0,1,0])[0]
            self.assertTrue(1.53<distance<1.61,float(distance))
        # The side belt is actually cut against the battered face.
        # A ray to one diamond detects the 50–59mm facing projection;
        # a control ray above the strip has no raised geometry.
        body_top=9.57+15.3-11.694;center=body_top*.40
        taper=(8.6/2-.09-1.99)/body_top
        batter=(5.7-3.5-.54)/(2*body_top)
        a=.27+batter*(center+.20)-.04;b=5.7-a
        y=a+(b-a)/max(1,round((b-a)/.40))*.5
        for sign in (-1,1):
            p=np.array([[sign*4.6,y,center],[sign*4.6,y,center+.29]])
            for mode in ('near','mid'):
                distance=cast(self.crown[mode],p,[-sign,0,0])
                projection=4.6-distance-(8.6/2-.09-taper*p[:,2])
                self.assertTrue(.04<projection[0]<.07,projection)
                self.assertLess(abs(projection[1]),.006)
        # The two X panels have real apertures in both visible cuts;
        # the guard's watertight collision remains continuous.
        rail=streams(_rail,(-.86,0),(.86,0),0,key='PalaceRail')
        stations=[[-.355,-1,.506],[.355,-1,.506],[-.60,-1,.506],[.60,-1,.506]]
        for mode in ('near','mid'):
            rays=cast(rail[mode],stations,[0,1,0])
            self.assertTrue(np.all((.88<rays[:2]) & (rays[:2]<.96)),rays)
            self.assertTrue(np.isinf(rays[2:]).all(),rays)
        np.testing.assert_allclose(cast(rail['collision'],stations,[0,1,0]),.83,atol=.005)

    def test_invalid_envelopes(self):
        from fabric import Fabric
        for args in [(6.2,5.0,3.4),(16,9.6,4.5),(16,4.9,3.4)]:
            with self.assertRaises(ValueError):tier(Fabric('trial'),*args)
        with self.assertRaises(ValueError):pylon(Fabric('trial'),4.5,5.5,15.3)

if __name__=='__main__':unittest.main()

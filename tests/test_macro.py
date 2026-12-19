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

class Report(unittest.TestCase):
    """The report driver on a small town with its own pins, gates and remote site, from its own macro.json."""
    def test_unseen_town(self):
        import gzip,json,os,sqlite3,tempfile
        old=os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                for d in ('survey/index','Review','plans'):Path(d).mkdir(parents=True)
                plan=dict(pixels=[200,200],metres=[200,200],origin=[100,100],pins={'Ford':[100,100],'Mill':[160,40]},
                          wall=[[-20,-20],[20,-20],[20,20],[-20,20]],gates={'0':'Ford'},land=[[[0,0],[150,0],[150,200],[0,200]]],
                          roads={'Strand':[[0,-30],[0,30]]})
                Path('survey/plan.json').write_text(json.dumps(plan))
                h=np.full((400,400),2.,'f');h[:,300:]=-1;np.save('survey/height.npy',h)
                db=sqlite3.connect(':memory:')
                db.executescript("""CREATE TABLE meta(k TEXT PRIMARY KEY,v);CREATE TABLE host(id TEXT PRIMARY KEY,label UNIQUE,kind,x,y,z,yaw,levels,description_json);
                 CREATE TABLE placement(id TEXT PRIMARY KEY,ordinal UNIQUE,host,section,piece,x,y,z,yaw,sx,sy,sz,lo_x,lo_y,lo_z,hi_x,hi_y,hi_z);
                 CREATE TABLE segment(route,step,ax,ay,az,bx,by,bz,length,grade,PRIMARY KEY(route,step));""")
                db.execute("insert into meta values('build','t1')")
                hosts=[('h/ford','Ford','assembly',-20,-20,2),('h/wall','Rampart','assembly',0,0,2),('h/inn','Inn','building',5,0,2),
                       ('h/tower','Tower','building',-5,10,9),('h/mill','Mill','assembly',61,58,2)]
                for i,(k,l,kind,x,y,z) in enumerate(hosts):db.execute('insert into host values(?,?,?,?,?,?,0,2,null)',(k,l,kind,x,y,z))
                rows=[('h/wall','Rampart',0,-20,0,20,-19,7.),('h/ford','Throat',-22,-22,0,-18,-18,8.),('h/inn','Wall',2,-3,2,8,3,10.),
                      ('h/tower','Wall',-8,7,9,-2,13,19.),('h/mill','Wheel',58,55,2,64,61,6.)]
                for i,(h,k,ax,ay,az,bx,by,bz) in enumerate(rows):
                    db.execute('insert into placement values(?,?,?,null,?,0,0,0,0,1,1,1,?,?,?,?,?,?)',(str(i),i,h,k,ax,ay,az,bx,by,bz))
                db.execute("insert into segment values('road/route-strand',0,0,-30,2,0,30,2,60,0)")
                db.execute("insert into segment values('road/route-mill',0,0,30,2,61,58,2,67,0)")
                Path('survey/index/city.sqlite.gz').write_bytes(gzip.compress(db.serialize()))
                Path('plans/macro.json').write_text(json.dumps(dict(anchors=[dict(name='Ford origin',pin='Ford',built=[0,0]),
                    dict(name='Mill pin',pin='Mill',shift=[1,-2],built={'host':'Mill'})],curtain='Rampart',hill=6,
                    town=dict(centre=[0,0],radius=40,exclude=[]),silhouette=dict(bounds=[-30,30,-30,30],maxWidth=30,exclude=[]),
                    approaches=[dict(key='mill',site={'placements':'Mill'},radius=10)],sheet=dict(span=[-30,-30,30,30]))))
                r=macro.main()
            finally:os.chdir(old)
        anchors={a['name']:a for a in r['anchors']}
        self.assertEqual(anchors['Ford origin']['miss'],0.)
        self.assertEqual(anchors['Mill pin']['expected'],[61.,58.])
        self.assertEqual(anchors['Mill pin']['miss'],0.)
        self.assertEqual(anchors['Ford gate']['miss'],0.)
        self.assertEqual(r['curtain']['parapet'],7.)
        self.assertEqual(r['curtain']['ridgesBelowParapet'],0)
        self.assertLessEqual(r['shore']['shoreMax'],.5)
        self.assertEqual(len(r['ridges']['all']),2)
        self.assertIn('mill',r)
        self.assertNotIn('giovesse',r)

if __name__=='__main__':unittest.main()

"""Fixed route goals come from the site file, so a moved quay or pier needs no script edit."""
import ast,json,os,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for part in ('review','kits/core','kits/blackwood','cities/gideon'):
    sys.path.append(str(ROOT/part))

def site(dy=0.):
    doc=json.loads((ROOT/'cities/gideon/route-goals.json').read_text())
    # An unseen arrangement: the waterfront moved north with two piers of new length.
    for p in doc['quay']:p[1]+=dy
    doc['piers']['rows']=[[y+dy,L] for y,L in doc['piers']['rows'][:2]]+[[40+dy,9]]
    doc['piers']['headless']=[2]
    doc['goals']=[[k,[x,y+dy,z]] for k,(x,y,z) in doc['goals']]
    return doc

class Goals(unittest.TestCase):
    def setUp(self):
        self.old=os.getcwd();self.tmp=tempfile.TemporaryDirectory();os.chdir(self.tmp.name)
        for name,doc in (('survey/walks.json',{}),('survey/arena.json',{'walks':{}}),('survey/fleet.json',[]),
                         ('survey/district.json',{'homes':[],'roads':{}}),('survey/spaces.json',{'zones':[]}),
                         ('atlas/city.json',{'layout':[],'pieces':{}})):
            Path(name).parent.mkdir(exist_ok=True);Path(name).write_text(json.dumps(doc))
        Path('atlas/city0.bin').write_bytes(bytes(32))
    def tearDown(self):
        os.chdir(self.old);self.tmp.cleanup()

    def test_headroom_reads_site_lines(self):
        import headroom
        doc=site(12.5);headroom.goals=lambda:doc
        rows=list(headroom.route_segments({'homes':[],'roads':{}},{'layout':[]}))
        quay=[r for r in rows if r[0]=='quay' and r[3]==0]
        self.assertEqual([list(quay[0][4]),list(quay[0][5])],doc['quay'])
        piers={r[1] for r in rows if r[0]=='pier'}
        self.assertEqual(piers,{'1','1 head','2','3','3 head'})
        tip=[r[5] for r in rows if r[:2]==('pier','3') and r[3]==0][-1]
        self.assertEqual(list(tip),[-91.987-9+.61,52.5,1.02])

    def test_navigate_reads_site_goals(self):
        import navigate
        doc=site(-7.);navigate.fixed=doc
        goals=dict(navigate.targets())
        self.assertEqual(goals['North quay'],[-85.2,14.,2.61])
        self.assertEqual(goals['Pier 3 tip'],[-100,33.,1.02])
        self.assertNotIn('Pier 4 tip',goals)

    def test_no_site_literals(self):
        # The moved quay, pier, court and bounds values stay out of the scripts.
        for name in ('headroom','navigate'):
            values={n.value for n in ast.walk(ast.parse((ROOT/'review'/(name+'.py')).read_text())) if isinstance(n,ast.Constant)}
            for v in (85.38,91.987,17.395,10.75,308,338,8.05,'Public writs','Twyllbek','coaster','Giovesse','Courthouse','South gate',1.334,1.007):
                self.assertNotIn(v,values,(name,v))

    def test_groups_match_the_fixed_rule(self):
        # Gideon's anchors reproduce the former literal rule: Watch* to the watch, the arena floor to the arena, the rest to the city.
        import navigate
        doc=json.loads((ROOT/'cities/gideon/route-goals.json').read_text());navigate.fixed=doc
        specs=navigate.groups()
        self.assertEqual(list(specs),['Watch','City','Arena'])
        for name in ('Watch ground','Watch interior court','Watch track station 2','Arena floor','South gate','Twyllbek','Giovesse court','Pier 1 tip'):
            want='Watch' if name.startswith('Watch') else 'Arena' if name=='Arena floor' else 'City'
            self.assertEqual([g for g,spec in specs.items() if navigate.member(name,spec,specs)],[want],name)

    def test_site_piece_rules(self):
        # A hatch of a named group gets a goal and a walking line; the same piece elsewhere is a vessel hatch.
        import navigate,headroom
        doc={'pieces':[{'keys':['Hatch'],'group':'Mill','goal':'{group} hatch','at':[0,-1,0],'line':'hatch','walk':[[0,-1,0],[0,-2,0]]}]}
        navigate.fixed=doc;headroom.goals=lambda:doc
        layout=[['Hatch',10.,5.,2.,0.,'Mill',1,1,1],['Hatch',0.,0.,1.,0.,'Barge',1,1,1]]
        navigate.city={'layout':layout,'pieces':{}}
        goals=dict(navigate.targets())
        self.assertEqual(goals['Mill hatch'],[10.,4.,2.])
        self.assertNotIn('Barge hatch',goals)
        rows=[r for r in headroom.route_segments({'homes':[],'roads':{}},{'layout':layout}) if r[0]=='hatch']
        self.assertEqual([(r[1],list(r[4]),list(r[5])) for r in rows],[('Mill',[10.,4.,2.],[10.,3.,2.])])

    def test_bare_site(self):
        # A city with no route goals, boardwalks, arena, fleet or open spaces still sweeps its roads and doors.
        import navigate,headroom
        for name in ('survey/walks.json','survey/arena.json','survey/fleet.json','survey/spaces.json'):Path(name).unlink()
        headroom.goals=lambda:{};navigate.fixed={}
        site={'homes':[{'name':'Inn','doors':[[0,0,1,0]]}],'roads':{'High':[[0,-10,1],[0,-3,1]]}}
        rows=list(headroom.route_segments(site,{'layout':[]}))
        self.assertEqual({r[0] for r in rows},{'entrance','road'})
        navigate.site=site;navigate.city={'layout':[],'pieces':{}}
        goals=dict(navigate.targets())
        self.assertIn('Inn',goals);self.assertIn('High turn 0',goals)
        self.assertEqual(navigate.groups(),{'City':{'at':'Inn'}})

    def test_grid_box_follows_the_site(self):
        # Gideon's box while the survey lies in it; a town 900 m east and 700 m north gets its own box,
        # and metres() puts reach.cpp's cells back at the same survey points.
        import navigate,numpy as np
        old=navigate.site;self.addCleanup(setattr,navigate,'site',old)
        navigate.site={'homes':[{'centre':[100,50,3]}],'roads':{'High':[[0,-300,2],[280,80,9]]}}
        self.assertEqual(navigate.bounds(),navigate.GIDEON)
        navigate.site={'homes':[{'centre':[895,705,4]}],'roads':{'High':[[880,670,2],[910,700,6]]}}
        box=navigate.bounds()
        self.assertEqual(box,(840.,-12.,-745.,950.,34.,-630.))
        cs=16/70;x,y,z=897.3,688.1,3.2
        cell=np.array([[0,int((x-box[0])//cs),int((-y-box[2])//cs),int((z-box[1])/(8/70)),-1,-1,-1,-1]],'i')
        v=navigate.metres(cell)
        self.assertLess(abs(v[0,0]-x),cs);self.assertLess(abs(v[0,1]-y),cs);self.assertLess(abs(v[0,2]-z),8/70)
        os.environ['REACH_BOUNDS']='0,-5,-20,30,20,10'
        try:self.assertEqual(navigate.bounds(),(0.,-5.,-20.,30.,20.,10.))
        finally:del os.environ['REACH_BOUNDS']

if __name__=='__main__':
    unittest.main()

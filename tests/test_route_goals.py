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
            for v in (85.38,91.987,17.395,10.75,308,338,8.05,'Public writs','Twyllbek','coaster'):
                self.assertNotIn(v,values,(name,v))

if __name__=='__main__':
    unittest.main()

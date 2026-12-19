"""A new site runs the generic checks it holds data for and names every skip."""
from pathlib import Path
import json,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
for part in ('review','kits/core','kits/materials','kits/blackwood','targets/skyrim-se'):
    sys.path.append(str(ROOT/part))
import site_checks

class Plan(unittest.TestCase):
    def test_bare_site_skips_by_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            site=Path(tmp);(site/'atlas').mkdir();(site/'atlas/city.json').write_text('{}')
            rows={name:(argv,missing) for name,argv,missing in site_checks.plan(site)}
            self.assertTrue(all(argv is None for argv,_ in rows.values()))
            self.assertEqual(rows['route_walk'][1],['survey/outbound.json'])
            self.assertEqual(rows['moorings'][1],['survey/fleet.json','survey/catalogue.json'])
            (site/'Review').mkdir()
            report=site_checks.run(site)
            self.assertEqual({v['status'] for v in report.values()},{'skipped'})
            self.assertEqual(json.loads((site/'Review/checks.json').read_text()),report)

    def test_roads_and_rooms_bring_their_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            site=Path(tmp)
            for name in ('atlas/city.json','survey/outbound.json','rooms/index.json'):
                (site/name).parent.mkdir(exist_ok=True);(site/name).write_text('{}')
            ran={name for name,argv,_ in site_checks.plan(site) if argv}
            self.assertEqual(ran,{'door_pairs','route_walk'})

    def test_scripts_exist(self):
        for name,needs,argv in site_checks.CHECKS:
            self.assertTrue((ROOT/'review'/argv[0]).is_file(),name)

    def test_project_build_lists_pieces_before_the_mooring_check(self):
        # The registered variant builds in a fresh folder, so it must write its own catalogue.
        lines=(ROOT/'targets/skyrim-argonia/project.sh').read_text().splitlines()
        first=lambda text:next(i for i,line in enumerate(lines) if text in line and not line.lstrip().startswith('#'))
        self.assertLess(first('compose.catalogue()'),first('moorings.py'))

    def test_laid_routes_become_the_outbound_record(self):
        # The Ferry dyke of test_roadway: one laid route with a deck crossing, in the shape route_walk reads.
        import settlement
        site=dict(name='Ferry',datum=2.,streets=[dict(id='Strand',axis=[[0,0],[30,0]],width=4.6)],
                  site=[dict(id='Dyke',recipe='roadway',pose=[32.3,0,0,0],parameters=dict(line=[[0,0],[30,0],[60,-9]],width=4.6,
                  ground=[[0,1.9],[34,2.],[36,-1.],[44,-1.],[46,2.2],[62,2.3]],start=2.))])
        rows,plan,data,views=settlement.design(site)
        record=settlement.outbound(data)
        self.assertEqual(set(record['routes']),{'Dyke'})
        self.assertEqual(record['routes']['Dyke']['width'],4.6)
        self.assertEqual(len(record['crossings']['Dyke']),len(data['routes']['Dyke']['crossings']))
        self.assertTrue(record['crossings']['Dyke'])
        self.assertEqual(json.loads(json.dumps(record))['walls'],{})

if __name__=='__main__':unittest.main()

"""tools/change.sh works on a copy: a built city given through links is never written over."""
import json,os,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Copy(unittest.TestCase):
    def test_a_linked_city_is_left_alone(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);real=d/'real';link=d/'link';link.mkdir();(d/'bin').mkdir()
            for n in ('src','survey','plans','materials'):(real/n).mkdir(parents=True);(link/n).symlink_to(real/n)
            (real/'sources.json').write_text(json.dumps({'build.py':'cities/gideon/build.py'}));(link/'sources.json').symlink_to(real/'sources.json')
            (real/'src/build.py').write_text('as built');(real/'survey/plan.json').write_text('as built')
            (d/'bin/python').write_text('#!/bin/sh\nexit 0\n');(d/'bin/python').chmod(0o755)          # the export itself is not run
            subprocess.run(['sh',ROOT/'tools/change.sh',link,d/'out'],check=True,env={**os.environ,'PATH':f"{d/'bin'}:{os.environ['PATH']}"})
            self.assertEqual([p.relative_to(real).as_posix() for p in sorted(real.rglob('*')) if p.is_file()],['sources.json','src/build.py','survey/plan.json'])
            self.assertEqual((real/'src/build.py').read_text(),'as built');self.assertEqual((real/'survey/plan.json').read_text(),'as built')
            self.assertNotEqual((d/'out/survey/plan.json').read_text(),'as built')
    def test_the_world_s_places_are_asked_for(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);real=d/'real';(d/'bin').mkdir();(d/'project/newworld/story/data/db').mkdir(parents=True);(d/'project/newworld/story/data/db/place.jsonl').write_text('')
            for n in ('src','survey','plans','materials'):(real/n).mkdir(parents=True)
            (real/'sources.json').write_text('{}');(d/'bin/python').write_text('#!/bin/sh\necho "site=$PROJECT_SITE at=$ARGONIA"\n');(d/'bin/python').chmod(0o755)
            env={k:v for k,v in os.environ.items() if k not in('PROJECT_SITE','ARGONIA')};env['PATH']=f"{d/'bin'}:{env['PATH']}"
            run=lambda **kw:subprocess.run(['sh',ROOT/'tools/change.sh',real,d/'out'],check=True,env={**env,**kw},capture_output=True,text=True)
            self.assertIn(f"site=1 at={(d/'project').resolve()}",run().stdout);self.assertIn('NOT FOR THE GAME',run(PROJECT_SITE='').stderr)
if __name__=='__main__':unittest.main()

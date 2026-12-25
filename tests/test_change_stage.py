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
if __name__=='__main__':unittest.main()

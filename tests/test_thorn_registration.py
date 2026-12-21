"""Guard multi-place survey evidence against edits made after an exterior bake."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import json
import unittest
ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
sys.path[:0] = [str(folder) for folder in WORKSHOP]
import thorn_site

class Survey(unittest.TestCase):
    def test_critical_edits_require_rebuild(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in ('survey/plan.json','survey/roads.json','survey/terrain/coast.json',
                         'survey/terrain/source.json','survey/terrain/trial.json','survey/terrain/grading.py',
                         'materials/index.json','Review/grade.json','atlas/city.json','atlas/city0.bin',
                         'atlas/city1.bin','src/house.py','src/thorn_lens.py'):
                path=root/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(b'baseline')
            (root/'sources.json').write_text(json.dumps({k:'kits/thornmarsh/'+k for k in ('house.py','thorn_lens.py')}))
            (root/'Review/registration.json').write_text(json.dumps(thorn_site.registration(root)))
            (root/'src/thorn_lens.py').write_bytes(b'new camera')
            thorn_site.verify_survey(root)
            for name in ('survey/plan.json','src/house.py','atlas/city1.bin','survey/terrain/grading.py'):
                (root/name).write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError,'Rebuild survey'):thorn_site.verify_survey(root)
                (root/name).write_bytes(b'baseline')

if __name__=='__main__':unittest.main()

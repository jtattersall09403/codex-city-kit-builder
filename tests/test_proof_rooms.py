"""Proof rooms are found from their own records, and a site with none still passes."""
import json,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
for part in ('kits/core','kits/blackwood','cities/gideon','review'):sys.path.insert(0,str(ROOT/part))
import watchproof

class ProofRooms(unittest.TestCase):
 def test_found_by_record(self):
  with TemporaryDirectory() as td:
   root=Path(td)
   rows=dict(SaltCrypt=dict(routes=dict(stealth=[],direct=[],down=[]),reserves=[dict(role='sentry marker'),dict(role='smugglers chest')]),
             Larder=dict(routes=dict(direct=[]),reserves=[]),
             Vault=dict(routes=dict(stealth=[],direct=[]),reserves=[dict(role='follower marker')]))
   for shell,room in rows.items():
    (root/shell).mkdir();(root/shell/'room.json').write_text(json.dumps(room))
   self.assertEqual(watchproof.proofs(root),['SaltCrypt'])
 def test_site_without_one(self):
  with TemporaryDirectory() as td:
   root=Path(td);(root/'Larder').mkdir();(root/'Larder/room.json').write_text(json.dumps(dict(routes={},reserves=[])))
   self.assertEqual(watchproof.run(root,None),dict(ok=True,rooms={}))

if __name__=='__main__':unittest.main()

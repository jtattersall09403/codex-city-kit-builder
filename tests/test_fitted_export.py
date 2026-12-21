"""Verify independently addressable paving under eight lamps in a detached site."""
from pathlib import Path
import json
import os
import tempfile
import unittest

from test_pack import pave
import site_export


@unittest.skipUnless(os.environ.get('NIF_WRITER'), 'needs the nifly writer')
class FittedExport(unittest.TestCase):
    def test_unmerged_host_keeps_cuts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = pave(root/'yard', [['Pave',30,30,0,0,'Yard',1,1,1]])
            index = source/'atlas/city.json'
            city = json.loads(index.read_text())
            city['pieces']['Pave']['sockets'] = [
                ['wick',sx*x,sy*y,.5,0] for sx in (-1,1) for sy in (-1,1)
                for x,y in ((7,7),(8,6))]
            index.write_text(json.dumps(city))
            output = root/'output'
            output.mkdir()
            writer = Path(os.environ['NIF_WRITER'])
            policy = root/'policy.json'
            policy.write_text(json.dumps(dict(separate=['Pave'],lights=dict(
                roles={'Pave':'wick'},midCut=[2,3,4],radius=700,floor=280,limit=3))))
            origin = [0,0,0]
            group = site_export.emit(source,None,output,writer,'quay',origin,paths={})
            packed = site_export.pack_exterior(source,group,output,writer,'quay',origin,{},policy)
            self.assertEqual(group['sockets'],packed['sockets'])
            self.assertEqual(group['refs'],packed['refs'])
            self.assertGreater(packed['packing']['packed']['nearShapes'],1)
            self.assertGreater(packed['packing']['packed']['distantShapes'],1)
            for model in packed['models'].values():
                tier = 'distant' if model['lod'] else 'near'
                self.assertEqual(model['shapes'],packed['packing']['packed'][tier+'Shapes'])
                self.assertEqual(model['triangles'],3200)

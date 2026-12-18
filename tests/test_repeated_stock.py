"""Pure repeat-group controls. No city data, compiled tools or DDS required."""
from contextlib import chdir,redirect_stdout
import io
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for sub in ('targets/skyrim-se','kits/core','kits/materials','cities/gideon'):
    sys.path.append(str(ROOT/sub))
import consolidate as c


def part():
    return {'0':[['patina',0,3]],'1':[['patina',0,3]],'sockets':[],'hulls':[]}


def row(x,y=10,z=1,yaw=0,section='Stair'):
    return ['RailBlock',x,y,z,yaw,section,1.,1.,1.]


class RepeatStatic(unittest.TestCase):
    def setUp(self):
        self.rows=[row(i) for i in range(1,7)]
        self.lib={'RailBlock':part()}

    def groups(self,**kwargs):
        args=dict(repeat='RailBlock',step=[1.,0.,0.])
        return c.repeated_stock(self.rows,self.lib,(0,0),**{**args,**kwargs})

    def test_pair_triple_tail_and_rotated_reuse(self):
        self.assertEqual(self.groups(),[[0,1],[2,3],[4,5]])
        self.assertEqual(self.groups(batch=3),[[0,1,2],[3,4,5]])
        self.rows=[row(1),row(2),row(3),row(5,12,yaw=math.pi/2),row(5,13,yaw=math.pi/2)]
        self.assertEqual(self.groups(),[[0,1],[2],[3,4]])
        self.rows[0][6:]=[1,1,1]
        tokens=[c.signature(self.rows,p) for p in ([0,1],[3,4])]
        self.assertEqual(c.repeat_name(tokens[0]),c.repeat_name(tokens[1]))
        self.lib[c.repeat_name(tokens[1])]=part()
        with self.assertRaisesRegex(ValueError,'already used'):
            self.groups()

    def test_anchor_section_and_nonuniform_scale(self):
        # The additional offset splits positions 1..3 from 4..6.
        self.assertEqual(self.groups(also=[(4096-245,0)]),[[0,1],[2],[3,4],[5]])
        self.rows[0][5]='Other'
        self.assertEqual(self.groups(),[[0],[1,2],[3,4],[5]])
        self.rows[1][7]=.7
        self.assertEqual(self.groups(),[[0],[1],[2,3],[4,5]])
        self.rows[2][7]=.7
        with self.assertRaisesRegex(ValueError,'No complete repeated'):
            self.groups()

    def test_rejects_ambiguous_and_unprotected_inputs(self):
        self.rows.append(row(3))
        with self.assertRaisesRegex(ValueError,'Ambiguous'):
            self.groups()
        self.rows.pop()
        for key in ('Leaf','Strongbox','RimSmithBay','MarkLily'):
            self.lib[key]=part()
            with self.assertRaisesRegex(ValueError,'fixed static'):
                self.groups(repeat=key)
        for step in ([0,0,0],[0,0],[0,np.nan,0],None):
            with self.assertRaisesRegex(ValueError,'step'):
                self.groups(step=step)
        for extra in ({'sockets':[['lamp',0,0,0,0]]},{'mergedStatic':True},
                      {'1':[['leafcards',0,3]]},{'0':[['stone',0,60000]]},
                      {'hulls':[[]]*44}):
            self.lib['RailBlock']={**part(),**extra}
            with self.assertRaises(ValueError):
                self.groups()

    def test_isolated_write_and_soil_guard(self):
        self.lib['Unplaced']=part()
        with tempfile.TemporaryDirectory() as root,chdir(root),patch.dict(os.environ,SOILING='1'):
            path=Path('atlas')
            path.mkdir()
            (path/'city.json').write_text(json.dumps(dict(layout=self.rows,pieces=self.lib,surfaces={'patina':[1]})))
            v=np.zeros((3,8),dtype='<f4')
            v[:,5]=1
            v[1,0]=v[2,1]=.25
            for level in (0,1):v.tofile(path/f'city{level}.bin')
            dest=Path('trial')
            opts=dict(repeat='RailBlock',step=(1,0,0),batch=3)
            with self.assertRaisesRegex(ValueError,'Merged static'):
                c.run(dest,(0,0),**opts)
            self.assertFalse(dest.exists())
            with patch.dict(os.environ,SOILING='0'),redirect_stdout(io.StringIO()):
                c.run(dest,(0,0),**opts)
            out=json.loads((dest/'atlas/city.json').read_text())
            self.assertEqual(len(out['layout']),2)
            key=out['layout'][0][0]
            self.assertEqual(out['layout'][1][0],key)
            self.assertEqual(set(out['pieces']),{'Unplaced',key})
            self.assertTrue(out['pieces'][key]['mergedStatic'])
            self.assertEqual(out['pieces'][key]['0'][0][-1],9)
            self.assertEqual(out['pieces']['Unplaced']['0'][0][-1],3)
            with self.assertRaises(ValueError):
                c.require_local_frame(key,out['pieces'][key])


if __name__=='__main__':
    unittest.main()

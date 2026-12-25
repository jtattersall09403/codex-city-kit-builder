"""Direct packed yard walks. Omit terrain so a missing support is observable."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

ROOT = Path(__file__).resolve().parents[1]
for folder in ('review','kits/core','kits/blackwood','kits/materials','kits/thornmarsh'):
    sys.path.insert(0,str(ROOT/folder))

from fabric import frame
import house
import lanes
import moth_house
import moth_yard
import roomkit
import thorn_walks
import watchboat
import watchfort


class Yard(unittest.TestCase):
    @patch.dict(os.environ,KIT_PROFILE='game')
    def test_access(self):
        plan=json.loads((ROOT/'tests/fixtures/thorn-compact.json').read_text())
        cx,cy=plan['fort']['x'],plan['fort']['y']
        lib,rows={},[]
        def put(k,x,y,z=0,a=0,section=''):
            rows.append([k,x,y,z,a,section,1,1,1])

        watchfort.assemble(lib,put)
        moth_yard.assemble(lib,put)
        lib['MothTestApron']=watchboat.apron
        put('MothTestApron',0,19.35)
        for b in plan['buildings']:
            if b.get('place')!='fort-thornmoth':
                continue
            def local(k,x,y,z=0,a=0):
                u,v,_=frame(b['a'])@[x,y,z]
                put(k,b['x']-cx+u,b['y']-cy+v,z,b['a']+a,b['id'])
            house.assemble(lib,local,b['style'],b['w'],b['d'],b['levels'])
            moth_house.dress(lib,local,b)

        road={'Fort':[[x,0,0] for x in (-28,-20,0,20,29)]}
        def grade(x,y):
            return np.abs(y)-1.7,np.zeros_like(y)
        lanes.install(lib,put,road,lambda k:3.4,grade,sh.box(80,80,82,82),detailed=lambda x,y:False)
        lines={k:[[x-cx,y-cy,z] for x,y,z in path]
               for k,path in thorn_walks.lines(plan,{}).items() if k.startswith(('fort/','door/Moth'))}
        self.assertEqual(sum(k.startswith('door/') for k in lines),4)
        # The test ends on the outer apron. Jetty assembly is separate.
        lines['fort/river']=[[0,0,0],[0,21,0]]
        lines['fort/cart']=[[-25,0,0],[22,0,0]]
        meta=json.loads((ROOT/'kits/materials/scales.json').read_text())
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            model,counts=roomkit.bake(root,lib,rows,meta,interior=False)
            self.assertGreater(counts[0],counts[1])
            for mode in ('collision','render'):
                for key,r in thorn_walks.sweep(root/'atlas',model,lines,mode).items():
                    with self.subTest(mode=mode,route=key):
                        self.assertTrue(r['clear'] and r['supported'],r)


if __name__=='__main__':
    unittest.main()

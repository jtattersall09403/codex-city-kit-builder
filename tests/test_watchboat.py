"""Fort Thornmoth. Test the complete watch berth against the measured bank."""
from contextlib import chdir
import os
import runpy
import subprocess
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

import numpy as np
from shapely.geometry import box, shape

ROOT = Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','kits/thornmarsh',
               'targets/skyrim-argonia','targets/skyrim-se','review'):
    sys.path.insert(0, str(ROOT/folder))
import roomcheck
import roomkit as rk
import watchboat


@patch.dict(os.environ, {'KIT_PROFILE':'game','KIT_LEAFCARDS':'0'})
class TestWatchboat(TestCase):
    def test_bank(self):
        land = shape(rk.read(ROOT/'cities/thorn/terrain/coast.json')['land'])
        x,y = -166,-66
        self.assertTrue(land.covers(box(x-1.55,y+20,x+1.55,y+24)))
        self.assertTrue(land.disjoint(box(x-1.55,y+26,x+1.55,y+35)))
        well = y + watchboat.PATH[-1][1]
        self.assertTrue(land.disjoint(box(x-4.1,well-1.35,x+4.1,well+1.35)))

    def test_berth(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            lib, layout = {}, []
            def put(key,x,y,z=0,a=0,section=None):
                layout.append([key,x,y,z,a,section,1.,1.,1.])
            watchboat.assemble(lib,put)
            meta = rk.read(ROOT/'kits/materials/scales.json')
            city,_ = rk.bake(root,lib,layout,meta,interior=False)
            self.assertEqual(set(lib),set(city['pieces']))
            eyes, bitts = [], []
            for key,x,y,z,a,*_ in city['layout']:
                for role,u,v,w,_ in city['pieces'][key]['sockets']:
                    point = rk.frame(a) @ [u,v,w] + [x,y,z]
                    if role=='eye':
                        eyes.append(point)
                    if role=='bittWherry' or (role=='bitt' and key=='WatchWherry'):
                        bitts.append(point)
                    if role=='watch':
                        np.testing.assert_allclose(point,watchboat.PATH[-1],atol=.01)
            self.assertEqual((len(eyes),len(bitts)),(4,4))
            for p in bitts:
                self.assertLess(np.min(np.linalg.norm(eyes-p,axis=1)),.001)
            path = watchboat.PATH
            lines = {'board':path}
            marks = {'arrival':path[0],'stage':path[5],'well':path[-1]}
            rc = Path(os.getenv('RECAST',ROOT.parent/'scratch/recast'))/'Recast'
            driver = roomcheck.recast(root)[1] if rc.exists() else None
            for stream in ('render','collision'):
                tri = roomcheck.geometry(root/'atlas',city,stream)
                row = roomcheck.direct(tri,lines)['board']
                self.assertTrue(row['supported'] and row['clear'],(stream,row))
                import thorn_walks
                window=thorn_walks.sweep(root/'atlas',city,lines,stream)['board']
                self.assertEqual(window['missing'],0)
                self.assertTrue(window['supported'] and window['clear'],(stream,window))
                if driver:
                    result = roomcheck.validate(tri,driver,4,marks,lines,'jetty')
                    self.assertTrue(result['ok'],(stream,result['issues']))
            if driver:
                self.check_city_grid(root,rc.resolve())

    def check_city_grid(self,root,rc):
        # The rig used to break traversal at precisely this grid origin,
        # despite clear body sweeps and a connected high-resolution walk.
        subprocess.run(['g++','-std=c++17','-O2','-I',rc/'Include',ROOT/'review/reach.cpp',
                        *sorted((rc/'Source').glob('*.cpp')),'-o',root/'reach'],check=True)
        (root/'Review').mkdir()
        env = dict(KIT_BINARY_CACHE=str(root),REACH_DRY_MIN='-1.4',
                   REACH_BOUNDS='-246 -12 -35 132 46 270')
        with chdir(root), patch.dict(os.environ,env):
            nav = runpy.run_path(str(ROOT/'review/navigate.py'))
            for row in nav['city']['layout']:
                row[1] -= 166
                row[2] -= 66
            path = (np.asarray(watchboat.PATH)+[-166,-66,0]).tolist()
            for stream in ('render','collision'):
                nav['run'](stream=='render',walks={'board':path},anchor='board')
                turns = rk.read(root/f'Review/nav-{stream}.json')
                legs = rk.read(root/f'Review/direct-{stream}.json')
                self.assertEqual(len(turns),len(path))
                self.assertEqual(len(legs),len(path)-1)
                for key,turn in turns.items():
                    self.assertTrue(turn['passable'],(stream,key,turn))
                for key,leg in legs.items():
                    self.assertTrue(leg['continuous'],(stream,key,leg))


if __name__=='__main__':
    main()

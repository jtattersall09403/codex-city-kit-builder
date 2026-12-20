"""Fort Thornmoth. Test the complete watch berth against the measured bank."""
import os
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


if __name__=='__main__':
    main()

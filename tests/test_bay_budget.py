"""Bound near and distant SSE shape multiplication on repeated window stock."""
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
for package in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.append(str(ROOT/package))
from fabric import Fabric
from streets import library


class BayBudget(unittest.TestCase):
    def test_repeated_game_windows(self):
        # A fixed load fixture from the measured 505 openings. Do not
        # reweight on regeneration, or removed placements could conceal
        # increased material splitting in the operator itself.
        # key, copies, near shapes per copy, distant shapes per copy
        sample=[('ashlarlight',120,9,9),('ochrelight',82,8,8),('ochrelightB',115,8,8),
                ('plasterlight',46,8,4),('plasterlightB',72,8,4),
                ('bricklight',32,11,9),('bricklightB',22,11,9),('Grille',16,10,10)]
        parts={}
        library(parts)
        for lod,limit in ((0,2000000),(1,200000)):
            total=0
            for key,copies,*caps in sample:
                with self.subTest(key=key,lod=lod):
                    f=Fabric(key,lod,profile='game')
                    parts[key](f)
                    mesh=f.pack({m:[1.] for m in f.faces})
                    # The writer splits each material at 60,000 corners.
                    # Keep this per variant so a cut elsewhere cannot hide
                    # an additional per-window split.
                    shapes=sum((len(rows)+59999)//60000 for rows in mesh.values())
                    self.assertLessEqual(shapes,caps[lod],
                        f'{copies} copies add {copies*(shapes-caps[lod])} placed shapes')
                    self.assertTrue(len(mesh.get('quarry',())))
                    self.assertEqual(sum(s[0]=='light' for s in f.sockets),1)
                    self.assertEqual(len(f.hulls),4)
                    total+=copies*sum(len(rows)//3 for rows in mesh.values())
            self.assertLessEqual(total,limit,f'LOD {lod} repeated triangle budget')

if __name__=='__main__':unittest.main()

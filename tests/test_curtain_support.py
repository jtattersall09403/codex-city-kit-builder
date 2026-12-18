"""Town floor inside a curtain whose gate towers turn off the station line. No Gideon data."""
import ast
import unittest
from pathlib import Path
import shapely as sh

ROOT=Path(__file__).resolve().parents[1]

def load():
    # land.py reads the survey when imported, so compile only the operator.
    tree=ast.parse((ROOT/'cities/gideon/land.py').read_text())
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='curtain_support')
    space={'sh':sh}
    exec(compile(ast.Module([node],[]),'land.py','exec'),space)
    return space['curtain_support']

class TestCurtainSupport(unittest.TestCase):
    def test_turned_gate_keeps_floor_inside_the_built_chord(self):
        support=load()
        stations=[(0,0),(30,0),(30,24),(0,24)]
        # The gate on the east side turns, so its south tower stands 2 m inside the station line.
        offsets=[[(0,0),(0,0)],[(28,1.5),(28,1.5)],[(31,20),(29,26)],[(0,24),(0,24)]]
        floor=sh.Polygon(support(stations,offsets,inset=1.))
        ring=sh.Polygon([p for pair in offsets for p in pair])
        self.assertLess(floor.difference(ring).area,1e-9)
        # The splayed bay outside the station line is still kept inside the wall.
        self.assertGreater(floor.difference(sh.Polygon(stations)).area,.5)
        self.assertTrue(floor.contains(sh.Point(15,12)))
    def test_rejects_crossed_curtain(self):
        support=load()
        with self.assertRaises(ValueError):
            support([(0,0),(10,0),(0,10),(10,10)],[[(0,0),(0,0)],[(10,0),(10,0)],[(0,10),(0,10)],[(10,10),(10,10)]])

if __name__=='__main__':unittest.main()

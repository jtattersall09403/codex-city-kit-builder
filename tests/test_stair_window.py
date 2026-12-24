"""No home's stair is built across a window, whatever its wall schedule says; nothing else in the house changes for it."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'kits' / k) for k in ('core', 'materials', 'blackwood')]
import homestead
from fabric import Fabric


class StairWindow(unittest.TestCase):
    def test_no_pane_behind_the_flight(self):
        lib = {}
        homestead.register(lib)
        f = Fabric('Home23', 0)
        lib['Home23'](f)
        h = next(q for q in homestead.houses() if q.shell == 'Home23')
        panes = [p for p, _, _ in f.faces['quarry'] if min(q[1] for q in p) > 1.2 and max(q[2] for q in p) < 3.2]
        self.assertTrue(panes, 'the back window beside the stair stands')
        run = [p for p in panes if max(abs(q[0]) for q in p) < .7]
        self.assertFalse(run, 'the bay the flight climbs over has no glass')
        self.assertTrue(h.crossed(0, 1))
        self.assertFalse(h.crossed(1, 1), 'over the top flight there is none to cross')
        h.plain_stair = False
        self.assertFalse(h.crossed(0, 1), 'a city that did not ask keeps its light')


if __name__ == '__main__':
    unittest.main()

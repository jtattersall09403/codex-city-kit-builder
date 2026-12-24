"""A street door behind its own house's wall is found (Thorn, December 2026: eight of 131)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import leaves
from lite.mesh import Face, Mesh
from lite.parts import outline, panel


def test_a_leaf_behind_a_wall_is_named_and_one_in_its_opening_is_not():
    door = Mesh(); door.quad('openings', (-.5, 0, 0), (.5, 0, 0), (.5, 0, 1), (-.5, 0, 1)); f = Face([-3, 0, 0], [3, 0, 0], [-3, 0, 4], [3, 0, 4]); shut, cut = Mesh(), Mesh(); panel(shut, f, 'wood'); panel(cut, f, 'wood', [outline('rect', 3, 0., 1.2, 2.2)])
    leaf = lambda r: r[0] == 'Door'
    for wall, n in ((shut, 1), (cut, 0)):
        refs = [('Wall', (0, 0, 0), 0., 1., 'house'), ('Door', (0, .3, 0), 0., (1.2, 1, 2.2), 'house|door')]
        assert len(leaves.hidden({'Wall': wall, 'Door': door}, refs, leaf)) == n

"""A wall is open at every hole it is given, a doorway that stands on its foot among them (Thorn, December 2026: eight timber, reed and stone
houses had their street door behind their own wall)."""
import sys
from pathlib import Path
import numpy as np
from shapely.geometry import Point, Polygon
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite.mesh import Face, Mesh
from lite.parts import outline, panel


def wall(holes):
    f = Face([0, 0, 0], [6, 0, 0], [0, 0, 4], [6, 0, 4]); m = Mesh(); panel(m, f, 'wood', holes, tint=lambda P: np.ones(len(P)))
    return np.concatenate([P for rows in m.parts.values() for P, *_ in rows])


def area(T): return np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1).sum()/2


def test_every_hole_is_open_and_the_rest_is_wall():
    door, low, window, side = outline('rect', 3, 0., 1.2, 2.2), outline('pointed', 3, -.1, 1.2, 2.4), outline('round', 1, 1.2, .8, 1.), np.array([(5.2, 1.), (6., 1.), (6., 3.), (5.2, 3.)])
    for holes in ([], [window], [door], [door, window], [low, window], [door, window, side]):
        T = wall(holes); room = Polygon([(0, 0), (6, 0), (6, 4), (0, 4)])
        for h in holes: room = room.difference(Polygon(h))
        assert abs(area(T)-room.area) < 1e-3
        flat = [Polygon(t[:, [0, 2]]) for t in T]
        for h in holes: assert not any(p.contains(Point(Polygon(h).centroid)) for p in flat)
        n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); assert (n[:, 1] < 0).all()

"""Paths, and what a scene is: pieces placed on one ground."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/'kits/red-clay-mound'), str(HERE.parents[1]/'kits/core')]
import numpy as np  # noqa: E402
from lite.mesh import Mesh  # noqa: E402

DEG = math.pi/180


class Scene:
    """pieces {key: Mesh}; refs (key, (x, y, z), turn, scale); fires, doors, lamps, waters in the scene's own metres. at: where its middle lies on the one ground."""
    def __init__(self, id, at): self.id, self.at, self.pieces, self.refs, self.fires, self.doors, self.waters, self.lights, self.soil = id, np.asarray(at, float), {}, [], [], [], [], [], 'RcTrodden'

    def put(self, key, mesh=None, at=(0, 0, 0), yaw=0., scale=1.):
        if mesh is not None and key not in self.pieces: self.pieces[key] = mesh
        self.refs.append((key, tuple(float(v) for v in at), float(yaw), float(scale))); return self

    def site(self, s, *a, **k):
        for key, m in s.finish(*a, **k).items(): self.put(key, m)
        self.fires += s.fires; self.doors += s.doors
        for d in s.doors: self.put(d['key'], None, d['at'], d['yaw'])
        return self

    def part(self, name, seed, tris, make, h=.10, **k):
        """One thing with a body of its own, fine where hands and eyes come near: make(site)."""
        import earth
        s = earth.Site(name, seed, **k); made = make(s); s.made = made; return self.site(s, tris, h=h)

    def small(self, key, m, *places, tint=None):
        """A loose-standing piece, weathered and shaded once, wherever it stands: (x, y, z, turn)."""
        import stock
        from lite import shade, weather
        if key not in self.pieces: weather.apply(m, stock.HOT, stock.KIND, foot=0.); shade.place({'m': m}, [('m', (0, 0, 0), 0., 1.)], reach=2.); self.pieces[key] = m
        for x, y, z, a in places: self.put(key, None, (x, y, z), a)
        return self

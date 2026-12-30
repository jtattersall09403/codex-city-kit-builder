"""Finish any piece or whole assembly. Native dimensions stay in metres.

Use the maker's span and height arguments for occupied parts. Uniform scale
is for fittings and fragments without a fixed doorway or stair pitch.
"""
import numpy as np
from vs_stock import Mesh, OWN


def part(make, *args, scale=1., colours=None, **kwargs):
    """Call a maker with its own measures. Tint by sheet, e.g. {WALL: (.7,.8,1.)}."""
    m = make(*args, **kwargs)
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("positive finite scale required")
    result = Mesh()
    for mat, rgb in (colours or {}).items():
        if mat not in OWN or np.shape(rgb) != (3,) or not np.isfinite(rgb).all() or np.min(rgb) < 0:
            raise ValueError(f"unknown sheet or invalid RGB multiplier for {mat}")
    for mat, rows in m.parts.items():
        rgb = (colours or {}).get(mat, 1.)
        result.parts[mat] = [(p*scale, uv, c*rgb, n) for p, uv, c, n in rows]
    for b in m.boxes:
        result.solid(np.asarray(b[:3])*scale, np.asarray(b[3:6])*scale, b[6])
    for h in m.hulls:
        result.hull(np.asarray(h)*scale)
    return result


def finish(prefix, assembly, colours):
    """Return a new set of named makers with all snaps and placements unchanged."""
    makers, refs = assembly
    if not prefix:
        raise ValueError("name the finish so its parts can stand beside the originals")
    return ({prefix+k: lambda maker=maker: part(maker, colours=colours)
             for k, maker in makers.items()},
            [(prefix+k, *pose) for k, *pose in refs])

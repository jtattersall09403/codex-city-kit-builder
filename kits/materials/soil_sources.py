"""Local deposits on a named piece, applied to optical depth before absorption.

Each plume follows a stack of rectangular sections in unscaled mesh metres.
Rows give z, centre x/y, half widths x/y, peak and horizontal feather width.
All six section properties interpolate linearly with height. End sections
continue outside the range, so use a peak equal to base to end a plume.
Overlaps retain the strongest contribution. Independent of placement and LOD.
"""
from functools import lru_cache
import json
from math import isfinite
import os
from pathlib import Path

import numpy as np


def _number(x):
    return type(x) in (int, float) and isfinite(x)


@lru_cache(maxsize=16)
def _read(file, stamp):
    fields = json.loads(file.read_bytes())['sources']
    if not isinstance(fields, dict):
        raise ValueError(f'{file}: expected sources by piece')
    for key, field in fields.items():
        base, exclude, plumes = field['base'], field['exclude'], field['plumes']
        if not key or not _number(base) or base < 0:
            raise ValueError(f'{key}: invalid source base')
        if not isinstance(exclude, list) or any(not isinstance(m, str) or not m for m in exclude):
            raise ValueError(f'{key}: expected excluded material names')
        if not isinstance(plumes, list) or not plumes:
            raise ValueError(f'{key}: expected one or more plumes')
        for plume in plumes:
            if not isinstance(plume, list) or len(plume) < 2:
                raise ValueError(f'{key}: expected at least two height sections')
            previous = -float('inf')
            for row in plume:
                if not isinstance(row, list) or len(row) != 7 or not all(map(_number, row)):
                    raise ValueError(f'{key}: invalid source section {row!r}')
                z, x, y, dx, dy, peak, fade = row
                if z <= previous or min(dx, dy, fade) <= 0 or peak < base:
                    raise ValueError(f'{key}: invalid section height, size or intensity {row!r}')
                previous = z
    return fields


def sources():
    """Only consult the active soil plan's sibling. Older kits have no fields."""
    file = Path(os.environ.get('SOIL_PLAN', 'plans/soil.json')).with_name('soil-sources.json').resolve()
    try:
        stamp = file.stat().st_mtime_ns
    except FileNotFoundError:
        return {}
    return _read(file, stamp)


def attenuation(key, material, xyz):
    """Multiplier of optical depth, or 1.0 for unaffected pieces and materials."""
    field = sources().get(key) if key else None
    if not field or material in field['exclude']:
        return 1.0
    x, y, z = np.asarray(xyz, dtype='f').T
    base = np.float32(field['base'])
    result = np.full(z.shape, base, dtype='f')
    for plume in field['plumes']:
        rows = np.asarray(plume, dtype='f')
        level = np.clip(np.searchsorted(rows[:, 0], z), 1, len(rows) - 1)
        a, b = rows[level - 1].T, rows[level].T
        t = np.clip((z - a[0]) / (b[0] - a[0]), 0., 1.)
        cx, cy, dx, dy, peak, fade = a[1:] + t * (b[1:] - a[1:])
        edge = np.maximum(np.abs(x - cx) - dx, np.abs(y - cy) - dy)
        u = np.clip(edge / fade, 0., 1.)
        np.maximum(result, peak + (base - peak) * u*u*(3 - 2*u), out=result)
    return result

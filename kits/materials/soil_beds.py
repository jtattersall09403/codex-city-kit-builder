"""Local ground height and continuous pavement coordinates for both detail levels."""
import json
import os
import re
from functools import lru_cache
from math import isfinite
from pathlib import Path


@lru_cache(maxsize=16)
def _read(path,stamp):
    doc=json.loads(path.read_bytes())
    rules=[]
    grids=[]
    for pattern,z in doc.get('rules',[]):
        if type(z) not in (int,float) or not isfinite(z):
            raise ValueError(f'Invalid soil contact height for {pattern!r}')
        rules.append((re.compile(pattern),float(z)))
    for pattern,pitch in doc.get('grids',[]):
        token=re.compile(pattern)
        if token.groups!=4 or type(pitch) not in (int,float) or not isfinite(pitch) or pitch<=0:
            raise ValueError(f'Invalid soil grid definition for {pattern!r}')
        grids.append((token,float(pitch)))
    return tuple(rules),tuple(grids)


def _config():
    path=Path(os.environ.get('SOIL_PLAN','plans/soil.json')).with_name('soil-beds.json').resolve()
    try:
        stamp=path.stat().st_mtime_ns
    except FileNotFoundError:
        return (),()
    return _read(path,stamp)


def bed(key,zmin):
    """Use the first full key match, or the mesh minimum (possibly None)."""
    if key:
        for pattern,z in _config()[0]:
            if pattern.fullmatch(key):
                return z
    return zmin


def origin(key):
    """Get the centre of a signed pavement cell in metres. W1 adjoins E0."""
    if key:
        for pattern,pitch in _config()[1]:
            match=pattern.fullmatch(key)
            if match:
                ew,i,ns,j=match.groups()
                x=int(i) if ew=='E' else -int(i)
                y=int(j) if ns=='N' else -int(j)
                return ((x+.5)*pitch,(y+.5)*pitch)
    return (0.,0.)

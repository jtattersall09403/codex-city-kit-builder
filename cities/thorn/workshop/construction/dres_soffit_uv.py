"""Check packed Canal25 vault undersides for mismatched UVs at coincident vertices."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np


def inspect(atlas, level):
    model = json.loads((atlas / 'city.json').read_bytes())
    path = atlas / f'city{level}.bin'
    data = np.memmap(path, mode='r', dtype='<f4').reshape(-1, 8)
    stations = defaultdict(set)
    faces = 0
    for material, offset, count in model['pieces']['HomeThorn_Canal25'][level]:
        if material not in ('plaster','dreslime'):
            continue
        tris = data[offset//32:offset//32 + count].reshape(-1,3,8)
        normals = np.cross(tris[:,1,:3] - tris[:,0,:3], tris[:,2,:3] - tris[:,0,:3])
        lower = tris[normals[:,2] < -.85 * np.linalg.norm(normals, axis=1)]
        faces += len(lower)
        for vertex in lower.reshape(-1,8):
            stations[tuple(vertex[:3])].add(tuple(vertex[6:]))
    if not stations:
        raise ValueError('no plaster underside')
    gaps = []
    for p, values in stations.items():
        worst = 0.
        for a, b in combinations(sorted(values), 2):
            d = np.subtract(a, b)
            worst = max(worst, float(np.linalg.norm(d - np.round(d))))
        gaps.append((worst, p))
    jump, where = max(gaps)
    return dict(mesh=sha256(path.read_bytes()).hexdigest(), downwardFaces=faces,
                uniqueXYZ=len(stations), jumpsOver001=sum(j>.001 for j,_ in gaps),
                worstCycles=jump, location_m=list(map(float,where)))


if __name__ == '__main__':
    print(json.dumps({k: inspect(Path(sys.argv[1]),k) for k in ('0','1')}, indent=1))

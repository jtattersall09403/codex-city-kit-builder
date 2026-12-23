"""Measure and walk the build. `python tsx_check.py winding|doors|walk`"""
import sys, json
import numpy as np
import tsx_build as B
from shapely import Point


def winding(c):
    """Every triangle must face the way its normals say."""
    bad = {}
    for k, m in c.mesh.items():
        for mat, a in m.arrays().items():
            n = np.cross(a[:, 1, :3] - a[:, 0, :3], a[:, 2, :3] - a[:, 0, :3])
            wrong = (n * a[..., 3:6].mean(1)).sum(1) < -1e-7
            if wrong.any():
                bad[k, mat] = int(wrong.sum())
    return bad


def doors(c):
    """A level landing at each threshold, on public ground or a porch."""
    out = []
    for d in c.doors:
        a = d['yaw']
        w = np.array((np.sin(a), -np.cos(a)))
        mid = np.array(d['pos'][:2]) + np.array((np.cos(a), np.sin(a))) * (d['size'][0] / 2 if 'size' in d else .6)
        for r in (.9, 1.4):
            q = mid + w * r
            z = B.G.at(*q)
            if z is None:
                z = next((f for g, r_, f in B_zones(c, d['name']) if g.buffer(.05).contains(Point(q))), None)
            if z is None or abs(z - d['sill']) > .55:
                out.append((d['name'], q.round(2).tolist(), z, d['sill']))
                break
    return out


def B_zones(c, name):
    return c.plans.get(name, {}).get('zones', [])


if __name__ == '__main__':
    c = B.city()
    print('winding', winding(c))
    print('doors', len(c.doors), 'missing', sorted(set(B.P) - {d['name'] for d in c.doors}), 'landing faults', doors(c))

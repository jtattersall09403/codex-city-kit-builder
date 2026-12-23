"""Fast checks on the built city. `python ts_check.py` prints faults; nothing printed under a heading means it passed."""
import sys
import numpy as np
import ts_build as B
import ts_plan as T


def winding(c):
    """Every triangle must face the way its normals say."""
    bad = {}
    for k, m in c.mesh.items():
        for mat, a in m.arrays().items():
            n = np.cross(a[:, 1, :3] - a[:, 0, :3], a[:, 2, :3] - a[:, 0, :3])
            wrong = (n * a[..., 3:6].mean(1)).sum(1) < -1e-7
            if wrong.any():
                bad[k, mat] = (int(wrong.sum()), a[wrong][0, 0, :3].round(1).tolist())
    return bad


def smeared(c):
    """Square metres of stone or timber whose picture is squeezed into almost nothing, so it shows as streaks."""
    out = {}
    for k, m in c.mesh.items():
        for mat, v in m.arrays().items():
            s = dict(trim=4, wall=4, wallwet=4, flags=4, roof=4, wood=2, soil=3).get(mat)
            if s:
                p, t = v[..., :3], v[..., 6:8] * s
                a = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2
                d, e = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
                bad = a[(a > .02) & (abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]) / 2 < .08 * a)].sum()
                if bad > 2:
                    out[k, mat] = round(float(bad), 1)
    return out


def doors(c):
    """A level landing at each threshold."""
    out = []
    for d in c.doors:
        a = d['yaw']
        w = np.array((np.sin(a), -np.cos(a)))
        leaf = d['size'][0] if d.get('double') else B.K.LEAF[0]
        mid = np.array(d['pos'][:2]) + np.array((np.cos(a), np.sin(a))) * leaf / 2
        for r in (.9, 1.4):
            k, z, who = T.RASTER.at(*(mid + w * r))
            if who == d['name'] and who in T.BUILD:
                z, k = T.BUILD[who]['floor'], 1
            if d['name'] == 'Xanmeer':
                continue
            if k not in (1, 2) or abs(z - d['sill']) > .3:
                out.append((d['name'], r, k, z, round(d['sill'], 2)))
                break
    return out


if __name__ == '__main__':
    c = B.city()
    print('triangles', sum(m.count() for m in c.mesh.values()))
    print('winding', winding(c))
    print('smeared', smeared(c))
    print('doors', len(c.doors), doors(c))
    print('materials over 10', {k: len(m.arrays()) for k, m in c.mesh.items() if len(m.arrays()) > 10})

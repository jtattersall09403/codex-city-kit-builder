"""Cast rays from beneath two different stepped vaults. Only the well admits sky."""
import numpy as np
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector

from place import U, halls


def check(steps, span, rise, gap, worn=.35, projection=.05):
    length = 3 * U
    roof = halls.vault(L=length, span=span, spring=0, rise=rise,
                       steps=steps, gap=gap, worn=worn, projection=projection, lined=True, open_=True)
    triangles = np.concatenate([v[0] for v in roof.merged().values()])
    mesh = trimesh.Trimesh(triangles.reshape(-1, 3), np.arange(triangles.size // 3).reshape(-1, 3), process=False)
    cast = RayMeshIntersector(mesh)
    rng = np.random.default_rng(5)
    eyes = rng.uniform([0, .01, -4], [length, span-.01, -2], (100000, 3))
    targets = rng.uniform([.1, .01, rise], [length-.1, span-.01, rise], eyes.shape)
    missed = ~cast.intersects_any(eyes, targets-eyes)
    leaks = missed & (abs(targets[:, 1]-span/2) > gap/2+.01)
    assert not leaks.any(), f'{steps} courses leak along {leaks.sum()} rays'
    assert missed.any(), 'the light well was closed'
    print(f'{steps} courses, {roof.count} triangles, no gaps outside the well')


if __name__ == '__main__':
    check(10, 8*U, 4.5, 1.8, .65, .18)
    check(13, 8*U, 4.5, 1.8)
    check(4, 5*U, 2.4, 1.3)

"""Test the seams between rock and the top and bottom surfaces of a cut room."""
import numpy as np
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector

from place import inside, outside, U


def check(w, d, h):
    walls = inside.chamber("Rock", w, d, h, "rock", floor=False, roof="none",
                          n=dict(niches=((1.7, 1., 1., .8, .4),)), seed=71)
    parts = [(inside.rock_roof(w, d, seed=3), (0,0,h-.03), 0.),
             (outside.flags(w=w,d=d,seed=5,size=1.30),(0,0,0),0.)]
    parts.extend((make(**args),point,yaw) for _,make,args,point,yaw in walls)
    tris = []
    for mesh, point, yaw in parts:
        c, s = np.cos(yaw), np.sin(yaw)
        for p, *_ in mesh.merged().values():
            tris.append(p @ np.array([[c,s,0],[-s,c,0],[0,0,1]])+point)
    vertices = np.concatenate(tris).reshape(-1,3)
    model = trimesh.Trimesh(vertices,np.arange(len(vertices)).reshape(-1,3),process=False)
    ray = RayMeshIntersector(model)
    rng = np.random.default_rng(912)
    for z in (0.,h):
        eyes = rng.uniform([.4,.4,1.1],[w-.4,d-.4,1.85],(80000,3))
        goals = rng.uniform([0,0,z-.16],[w,d,z+.16], eyes.shape)
        goals[:20000,0] = 0
        goals[20000:40000,0] = w
        goals[40000:60000,1] = 0
        goals[60000:,1] = d
        missed = ~ray.intersects_any(eyes,goals-eyes)
        print(f'{missed.sum()} of {len(eyes)} through the edge at height {z}')
        assert not missed.any()


def check_niche(w, high, deep):
    wall = inside.wall(L=3., h=2.9, kind='rock', niches=((1.5,1.,w,high,deep),), band=None)
    triangles = np.concatenate([part[0] for part in wall.merged().values()])
    mesh = trimesh.Trimesh(triangles.reshape(-1,3),np.arange(triangles.size//3).reshape(-1,3),process=False)
    ray = RayMeshIntersector(mesh)
    eyes = np.random.default_rng(1).uniform([1,-1.5,1.3],[2.,-.5,1.8],(50000,3))
    targets = np.random.default_rng(2).uniform([1.5-w/2,deep,.95],[1.5+w/2,deep,1+high],eyes.shape)
    missed = ~ray.intersects_any(eyes, targets-eyes)
    print(f'{missed.sum()} of {len(eyes)} through the {w} m niche')
    assert not missed.any()


if __name__ == '__main__':
    check_niche(1.,.8,.4)
    check_niche(.55,.6,.3)
    check(5*U,3.2*U,2.9)

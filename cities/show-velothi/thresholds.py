"""Check the actual triangles between each door and its arrival, in metres."""
import sys
import numpy as np
import place
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union


def check(space, models):
    triangles = []
    for key, x, y, turn, z in space.refs:
        if any(d['key'] == key for d in space.doors):
            continue
        for rows in models[key].parts.values():
            triangles.extend(p @ place.spin(turn).T + (x, y, z) for p, *_ in rows)
    if not triangles:
        raise ValueError("no geometry around entrance")
    tris = np.concatenate(triangles)
    for d in space.doors:
        if d['key'] != 'Leaf':
            continue
        # Section through the walker's shoulders, torso and shins. Leave the
        # last 6 cm for door relief and the first 15 cm for floor trims.
        start = np.array(d['at'])
        delta = np.array(d['arrival']) - start
        width = np.cross([0, 0, 1], delta)
        width /= np.linalg.norm(width)
        v, b, c = tris.swapaxes(0, 1)
        e, f = b-v, c-v
        h = np.cross(delta, f)
        det = (e*h).sum(1)
        inv = np.divide(1., det, out=np.zeros_like(det), where=abs(det)>1e-9)
        for side in (-.26, 0., .26):
            for height in (.18, .95, 1.65):
                q = start + side*width + [0, 0, height] - v
                u = (q*h).sum(1)*inv
                cross = np.cross(q, e)
                w = (cross @ delta)*inv
                t = (cross*f).sum(1)*inv
                hit = (u>=0) & (w>=0) & (u+w<=1) & (t>.06/np.linalg.norm(delta)) & (t<1.)
                if hit.any():
                    raise ValueError(f"{d['slot']} blocked at {height} m by {tris[hit][0].round(3)}")
        print(d["slot"], "clear")


def farm_foundations(site, road):
    """No continuous walkable road through a locked building."""
    import farm
    top = road.merged()[place.S.FLOOR][0]
    paving = unary_union([Polygon(tri[:,:2]) for tri in top if tri[:,2].min() > farm.z-.05])
    for slot, name, x, y, _, radius, _, _ in farm.houses:
        if paving.distance(Point(x,y)) < radius-.2:
            raise ValueError(f"Slabs run under {name}")
    for door in site.doors:
        if not paving.contains(Point(door["arrival"][:2])):
            raise ValueError(f"No road under {door['slot']}")


if __name__ == "__main__":
    place.load(*sys.argv[1:])
    models = place.models()
    for s in place.SITES + place.ROOMS:
        check(s, models)
    for s in place.SITES:
        if s.id == "netch-farm":
            farm_foundations(s, models["Crook"])

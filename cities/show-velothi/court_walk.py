"""Take a 1.2 m strip from the reed path round three gates to the pit door."""
import numpy as np
from place import DRAFT, U
from lite import cost, walked
from land import CENTRE


def check():
    path = np.array([(0,-27), (0,-16), (16.3,-16), (16.3,0), (9.65,0),
                     (9.65,9.8), (0,9.8), (0,1.45)])
    strip = []
    for a, b in zip(path, path[1:]):
        length = np.linalg.norm(b-a)
        normal = (b-a)[::-1]*[-1,1]/length
        for off in np.linspace(-.6, .6, 9):
            strip.extend(np.linspace(a, b, 1+int(np.ceil(length/.1)))+normal*off)
    rays = np.column_stack([strip, np.full(len(strip), 3.38)])
    _, refs, *_ = cost.export(DRAFT)
    files = {p.stem:p for p in (DRAFT/"Data"/"meshes").rglob("*.nif")}
    assets, rows = {}, []
    for key, at, yaw, scale in refs:
        loc = np.asarray(at)/U - [*CENTRE['silk'], 0.]
        if np.linalg.norm(loc[:2]) > 45:
            continue
        if key not in assets:
            assets[key] = walked._model(files[key])
        t, solid, roof = assets[key]
        rows.append(walked.stand(key, t, solid, (key, *loc, -yaw, None, scale, scale, scale), roof))
    for kind in ("drawn", "solid"):
        mesh = np.concatenate([q[kind].reshape(-1,3,3) for q in rows if len(q[kind])])
        depth, _ = walked._drop(walked._scene(mesh), rays, 3.)
        bad = np.flatnonzero((depth<1.84) | (depth>2.18))
        if len(bad):
            i = bad[0]
            raise ValueError((kind, len(bad), rays[i], depth[i]))
        print("ReedGate to FeedingPit", kind, len(rays), "samples clear")


if __name__ == "__main__":
    check()

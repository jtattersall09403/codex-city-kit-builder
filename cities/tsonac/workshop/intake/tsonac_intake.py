"""Validate the primary studies and project the first camera trials in the Hist frame."""
import argparse
from hashlib import sha256
import json
import math
import os
from pathlib import Path
from struct import unpack

import numpy as np

AXES = {"East": (1, 0), "North": (0, 1), "West": (-1, 0), "South": (0, -1), "Discovery": (1, 0)}


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sources(site):
    """Archive digests identify concept bytes. They do not certify a visual match."""
    manifest = site / "workshop/intake/references.json"
    catalog = read(manifest)["sources"]
    files = {}
    for row in catalog:
        name = row["id"]
        require(name not in files, f"duplicate reference {name}")
        path = (manifest.parent / row["path"]).resolve()
        require(path.is_relative_to((site / "concepts").resolve()), f"external input {name}")
        data = path.read_bytes()
        require(sha256(data).hexdigest() == row["sha256"], f"changed source {name}")
        require(data[:8] == b"\x89PNG\r\n\x1a\n", f"expected PNG {name}")
        require(list(unpack(">II", data[16:24])) == row["size"], f"size mismatch {name}")
        files[name] = row["size"]
    require({"Discovery", "CompassSheet", *AXES} <= files.keys(), "incomplete reference group")
    return files


def check_allocation(plan, district):
    """Prevent reusing stale conceptual anchors after changing the allocation."""
    from shapely.geometry import shape, Point
    points = plan["points"]
    for control, plot in plan["doors"].items():
        p = district["plots"][plot]
        require(np.allclose(points[control], [*p["door"]["xy"], p["z"]], atol=1e-5, rtol=0),
                f"changed entrance {plot}")
    for control in ("WestWay", "ThornCauseway", "Quay"):
        require(points[control][:2] == district["gates"][control], f"changed gate {control}")
    for control, ring in [("Hist","SleepingHist"),("Mud","Mud")]:
        require(points[control][:2] == district["rings"][ring][:2], f"changed ring {ring}")
    for control, space in [("WestWay","WestWay"),("ThornCauseway","ThornCauseway"),
                           ("Quay","Quay"),("Crane","Cargo"),("Mud","RootLanding"),("Hist","HistSquare")]:
        r = district["spaces"][space]
        require(points[control][2] == r["z"] and shape(r["footprint"]).covers(Point(points[control][:2])),
                f"detached from {space}")
    pyramid = district["plots"]["Xanmeer"]
    require(np.allclose(points["Xanmeer"], [*shape(pyramid["footprint"]).centroid.coords[0],
                                           pyramid["z"] + pyramid["height"]]), "changed summit")


def project(camera, xyz, size):
    """Blender perspective, horizontal 36 mm sensor. Image origin at top left."""
    eye, aim, mm = camera
    d = np.subtract(aim, eye, dtype=float)
    side = np.array([d[1], -d[0], 0.0])
    require(np.linalg.norm(side) > 0 and mm > 0, "expected perspective camera")
    d /= np.linalg.norm(d)
    side /= np.linalg.norm(side)
    up = np.cross(side, d)
    ray = np.subtract(xyz, eye)
    depth = np.dot(ray, d)
    require(depth > 0, "control behind camera")
    scale = size[0] * mm / (36 * depth)
    return np.array(size) / 2 + scale * np.array([ray @ side, -ray @ up])


def measurements(plan, views, sizes):
    require(plan["namespace"] == "tsonac", "wrong workspace")
    require(plan["points"]["Hist"][:2] == [0, 0], "lost Hist datum")
    report = {}
    for key, axis in AXES.items():
        camera = views[key]
        eye, aim, lens = camera
        heading = np.subtract(eye[:2], aim[:2])
        require(heading @ axis > .98 * np.linalg.norm(heading), f"reversed observer {key}")
        size = sizes[key]
        require(all(math.isfinite(v) for v in [*eye, *aim, lens]), f"bad camera {key}")
        controls = plan["observations"][key]
        require({"Xanmeer", "Hist", "Quay", *plan["holdout"]} <= controls.keys(), f"missing landmark {key}")
        samples = {}
        for name, image in controls.items():
            require(all(0 <= a < b for a,b in zip(image, size)), f"off-image {key}/{name}")
            pos = project(camera, plan["points"][name], size)
            samples[name] = dict(predicted=pos.round(1).tolist(), observed=image,
                                 residualPx=round(math.dist(pos, image), 1),
                                 holdout=name in plan["holdout"])
        # The water is east of the square. Its apparent side changes under rotation.
        def winding(attr):
            x, y = np.subtract(samples["Quay"][attr], samples["Hist"][attr])
            return {"Discovery": y, "East": y, "North": -x, "West": -y, "South": x}[key]
        require(min(winding("observed"), winding("predicted")) > 0, f"wrong water side {key}")
        report[key] = dict(size=size, controls=samples)
        for hold, label in [(False,"controlRmsPx"), (True,"holdoutRmsPx")]:
            sq = [a["residualPx"]**2 for a in samples.values() if a["holdout"] == hold]
            report[key][label] = round(math.sqrt(sum(sq)/len(sq)), 1)
    return report


def solve(plan, sizes):
    """Hold plan coordinates fixed. Fit only camera distance, lateral shift, height, tilt and lens."""
    from scipy.optimize import least_squares
    views = {}
    for key, (x,y) in AXES.items():
        def pose(v):
            dist, side, height, look_z, lens = v
            return [[x*dist-y*side, y*dist+x*side, height], [-y*side, x*side, look_z], lens]
        def errors(v):
            camera = pose(v)
            return np.concatenate([project(camera, plan["points"][name], sizes[key]) - pixel
                                   for name,pixel in plan["observations"][key].items()
                                   if name not in plan["holdout"]])
        result = least_squares(errors, [150,0,63,8,44], bounds=([95,-15,30,-4,24],[240,15,120,21,75]),
                               loss="soft_l1", f_scale=40)
        require(result.success, f"pose fit failed {key}")
        views[key] = pose(result.x.round(3).tolist())
    return views


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task", choices=["plan","build","survey","interiors","review"])
    cli.add_argument("--fit", action="store_true", help="print candidate cameras without replacing authored poses")
    args = cli.parse_args()
    site = Path(os.environ["CITY_SITE"])
    plan = read(Path("survey/plan.json"))
    views = read(Path("survey/views.json"))
    sizes = sources(site)
    check_allocation(plan, read(site / plan["allocation"]))
    if args.fit:
        print(json.dumps(solve(plan,sizes),indent=2))
        return
    report = measurements(plan, views, sizes)
    payload = dict(scope="Generated image observations against proposed anchor points only",
                   files=len(sizes), cameras=report)
    Path("Review/intake.json").write_text(json.dumps(payload,indent=2,allow_nan=False)+"\n")
    print("Tsonac study files",len(sizes),"· compass views and panorama",len(report))
    for key,item in report.items():
        print(key, "RMS px",item["controlRmsPx"],"held out",item["holdoutRmsPx"])
    if args.task != "plan":
        raise SystemExit(f"{args.task} requires the Tsonac site driver after the physical and kit reviews. "
                         "Use plan for the concept survey and the workshop trials for physical stock.")


if __name__ == "__main__":
    main()

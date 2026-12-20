"""Cut a reproducible north-up map survey from Skyrim-Argonia's accepted water raster."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from shapely.geometry import box, mapping
from shapely.ops import unary_union


def survey(game, water=None):
    db = game / "newworld/story/data/db"
    def rows(name):
        return [json.loads(x) for x in (db / (name + ".jsonl")).read_text().splitlines()]
    places = rows("place")
    centre = next(p for p in places if p["id"] == "thorn")
    anchor = centre["world_x"], centre["world_y"]
    frame, = rows("map_frame")
    units = frame["units_per_metre"]
    step = frame["cell_units"] / frame["px_per_cell"]
    def local(x, y):
        return [round((x - anchor[0]) / units, 5), round((y - anchor[1]) / units, 5)]
    def point(rec):
        return local(rec["world_x"], rec["world_y"])
    def pixel(x, y):
        return local((x - frame["cell_x0_px"]) * step, (frame["cell_y0_px"] - y) * step)
    assert math.hypot(*pixel(centre["px"], centre["py"])) < 0.002
    water = water or game / "out/newworld/raster/water.png"
    digest = hashlib.sha256(water.read_bytes()).hexdigest()
    expected = json.loads((game / "newworld/sources/water_accepted.json").read_text())
    if digest != expected["water_sha256"]:
        raise ValueError("The water raster differs from the accepted game source")
    mask = np.asarray(Image.open(water)) > 0
    x, y = map(int, (centre["px"], centre["py"]))
    assert bool(mask[y, x]) == centre["on_water"]
    radius = 360
    n = math.ceil(radius * units / step) + 2
    land = []
    for j in range(y - n, y + n):
        row = ~mask[j, x - n:x + n]
        for a, b in np.flatnonzero(np.diff(np.r_[False, row, False])).reshape(-1, 2):
            land.append(box(*pixel(x - n + int(a), j + 1), *pixel(x - n + int(b), j)))
    geom = unary_union(land).intersection(box(-radius, -radius, radius, radius)).simplify(0)
    assert geom.is_valid
    vertices = rows("road_vertex")
    road = [v for v in vertices if v["road_id"] == "335"]
    fort_road = sorted((v for v in vertices if v["road_id"] == "346"), key=lambda v: v["seq"])
    nodes = {p["id"]:p for p in rows("road_node")}
    roads = {p["id"]:p for p in rows("road")}
    if (nodes["14"]["place_id"] != "fort-thornmoth" or roads["346"]["from_node_id"] != "14"
            or roads["346"]["to_node_id"] != "15" or point(fort_road[0]) != point(nodes["14"])
            or point(fort_road[-1]) != point(nodes["15"])):
        raise ValueError("Fort approach changed. Re-register the road and landing.")
    fort_links = sorted(k for k, r in roads.items()
                        if "15" in (r["from_node_id"], r["to_node_id"]) and k != "346")
    road.sort(key=lambda v: v["seq"])
    assert point(road[0]) == [0, 0]
    neighbours = [{"id":p["id"], "xy":point(p), "estimated_radius_m":p["footprint_radius_m"]}
                  for p in places if p != centre and math.hypot(*point(p)) < 430]
    return {"name":"Thorn", "anchor_units":anchor, "units_per_m":units, "water_units":0,
            "pt3_px":[centre["px"], centre["py"]], "map_m_per_px":step / units,
            "water_sha256":digest, "clip_radius_m":radius,
            "land":mapping(geom), "road335":[point(p) for p in road],
            "water_vertices":[p["seq"] for p in road if p["on_water"]], "neighbours":neighbours,
            "road346":[point(v) for v in fort_road],
            "fort_track":{"from_node":"14","to_node":"15","junction_links":fort_links,
                          "water_vertices":[v["seq"] for v in fort_road if v["on_water"]],
                          "table_crossing_m":roads["346"]["crosses_water_m"]}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.write_text(json.dumps(survey(args.game), separators=(",", ":")) + "\n")

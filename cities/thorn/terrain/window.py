"""Import the exact Thorn window from a matching downstream game checkout, without changing the game."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def cut(world, build, site):
    """Preserve LAND sample coordinates and eight extra samples for seam comparisons."""
    if world.shape != (build["height"], build["width"]) or world.dtype != np.float32:
        raise ValueError("Expected the declared north-up float32 LAND raster")
    if site["water_units"] != build["water_level_units"] or build["sample_units"] != 128:
        raise ValueError("Heightmap datum or spacing changed")
    x, y = site["anchor_units"]
    step = build["sample_units"]
    west, north = build["origin_world_x"], build["origin_world_y"]
    col, row = (x - west) / step, (north - y) / step
    n = site["clip_radius_m"] * site["units_per_m"] / step
    j0, j1 = math.floor(col - n) - 8, math.ceil(col + n) + 9
    i0, i1 = math.floor(row - n) - 8, math.ceil(row + n) + 9
    if i0 < 0 or j0 < 0 or i1 > world.shape[0] or j1 > world.shape[1]:
        raise ValueError("Thorn is outside this build")
    sub = world[i0:i1, j0:j1].copy()
    if not np.isfinite(sub).all():
        raise ValueError("Non-finite sample inside Thorn")
    return sub, dict(origin_units=[west + step * j0, north - step * i0],
                     anchor_units=[x, y], row_range=[i0, i1], column_range=[j0, j1],
                     sample_units=step, water_units=site["water_units"],
                     units_per_m=site["units_per_m"], shape=list(sub.shape))


def pinned(game, out):
    site = json.loads(Path(__file__).with_name('source.json').read_text())
    db = game / 'newworld/story/data/db'
    record = json.loads((db / 'terrain_build.jsonl').read_text())
    centre = next(p for p in map(json.loads, (db / 'place.jsonl').read_text().splitlines())
                  if p['id'] == 'thorn')
    if [centre['world_x'], centre['world_y']] != site['anchor_units']:
        raise ValueError("Thorn moved. Regenerate survey and re-register the layout.")
    src = game / 'out/newworld/terrain/heightmap.npy'
    if sha256(src) != record["sha256"]:
        raise ValueError("The heightmap differs from the game's terrain_build record")
    sub, receipt = cut(np.load(src, mmap_mode='r', allow_pickle=False), record, site)
    out.mkdir(parents=True, exist_ok=True)
    dest = out / 'thorn-window.npy'
    np.save(dest, sub, allow_pickle=False)
    receipt.update(build=record["id"], source_sha256=record["sha256"], window_sha256=sha256(dest))
    (out / 'thorn-window.json').write_text(json.dumps(receipt, indent=2) + '\n')
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path, help='Root of the built skyrim-argonia checkout')
    parser.add_argument('out', type=Path, help='Local output directory, e.g. work/Thorn/LAND')
    args = parser.parse_args()
    print(json.dumps(pinned(args.game, args.out), indent=2))

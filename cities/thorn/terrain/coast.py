"""Trace the zero contour of a game-derived signed distance field on the LAND lattice."""
import argparse
import json
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon, box, mapping
from shapely import set_precision
from skimage.measure import find_contours

from window import cut


def trace(values, receipt, half):
    x0, y0 = receipt['origin_units']
    x, y = receipt['anchor_units']
    step, units = receipt['sample_units'], receipt['units_per_m']
    land = Polygon()
    for ring in find_contours(np.pad(values, 1, constant_values=-1), 0):
        rows, cols = (ring - 1).T
        poly = Polygon(np.column_stack(((x0 - x + cols * step) / units,
                                        (y0 - y - rows * step) / units)))
        land = land.symmetric_difference(poly)
    land = land.intersection(box(-half, -half, half, half))
    land = set_precision(land.simplify(0.18, preserve_topology=True), 0.001)
    if not land.is_valid or land.is_empty:
        raise ValueError("Invalid coast")
    return mapping(land)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('distance', type=Path, help='Full north-up terrain_coast field after repair()')
    parser.add_argument('record', type=Path, help='newworld/story/data/db/terrain_build.jsonl')
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    site = json.loads(Path(__file__).with_name('source.json').read_text())
    data, receipt = cut(np.load(args.distance, mmap_mode='r'), json.loads(args.record.read_text()), site)
    receipt.update(stage='terrain_coast.repair', tolerance_m=0.18,
                   land=trace(data, receipt, site['clip_radius_m']))
    args.out.write_text(json.dumps(receipt, separators=(',', ':')) + '\n')

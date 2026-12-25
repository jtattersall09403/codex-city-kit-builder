"""Estimate grade changes at Thorn's plots. Input datum is metres above water at layout z=0."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import shapely as sh
from shapely.affinity import rotate

if __package__:
    from .trial import read
    from .window import sha256
else:
    from trial import read
    from window import sha256

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]/'tools'))
from terrain_delta import compare, register


def assess(plan, datum, raster, info):
    site = json.loads((HERE/'source.json').read_text())
    if info['anchor_units'] != site['anchor_units'] or info['sample_units'] != 128:
        raise ValueError("Survey registration mismatch")
    west, north = info['origin_units']
    ax, ay = site['anchor_units']
    units = info['units_per_m']
    i, j = np.indices(raster.shape)
    x, y = (west + j*128 - ax)/units, (north - i*128 - ay)/units
    z = (raster - info['water_units'])/units

    def sample(xy):
        return round(float(register(raster, [west, north], [ax, ay], *xy, water=info['water_units'])), 3)

    def grade(poly, target):
        mask = sh.contains_xy(poly, x, y)
        heights = z[mask]
        if not len(heights):
            raise ValueError("Region contains no terrain samples")
        report = compare(np.full(heights.shape, target), heights)
        return dict(low=report['worldLow'], median=report['worldMedian'], high=report['worldHigh'],
                    wet_samples=int(np.count_nonzero(heights <= 0)), samples=len(heights),
                    target=target, cut_m3=report['cut'], fill_m3=report['fill'])

    plots = {}
    for b in plan['buildings']:
        u, v, w, d = b['x'], b['y'], 1.6*b['w'], 1.6*b['d']
        floor = rotate(sh.box(u-w, v-d, u+w, v+d), b['a'], use_radians=True)
        plots[b['id']] = grade(floor, b['z'] + datum)
    fort = plan.get('fort')
    gates = {}
    if fort:
        xf, yf, r = fort['x'], fort['y'], fort['side']/2
        gates = dict(yard=grade(sh.box(xf-r, yf-r, xf+r, yf+r), datum),
                     originalPin_m=sample(site['road346'][0]),
                     jettyBed_m={str(i):sample([xf, yf+r+i]) for i in range(0,41,2)})
    return dict(fort=gates, source_sha256=info.get('source_sha256', info.get('sha256')), pinned=info.get('pinned', True),
                datum_m=datum, note='Nominal floor plates and existing ground on LAND samples. '
                'Curtain and plots overlap. Keep their budgets separate. No earthwork applied.',
                pin_m=sample([0, 0]), hist_m=sample(plan['hist']), quay_m=sample(plan['quay']),
                road335_m=list(map(sample, site['road335'])),
                curtain=grade(sh.Polygon(plan['curtain']), datum), plots=plots)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True, help='Explicit historical grading input for a regression comparison')
    parser.add_argument('--datum', type=float, required=True)
    parser.add_argument('--pinned', type=Path, help='Directory produced by window.py. Defaults to stored trial.')
    args = parser.parse_args()
    if args.pinned:
        info = json.loads((args.pinned/'thorn-window.json').read_text())
        path = args.pinned/'thorn-window.npy'
        if sha256(path) != info['window_sha256']:
            raise ValueError("Window receipt mismatch")
        raster = np.load(path, allow_pickle=False)
    else:
        raster, info = read()
    report = assess(json.loads(args.plan.read_text()), args.datum, raster, info)
    print(json.dumps(report, indent=2))

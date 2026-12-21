"""Terrain trial for the new Thorn skyline. Height datums here are above water."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import map_coordinates, distance_transform_edt
import shapely as sh

if __package__ and '.' in __package__:
    from ..grading import Grade, _source, _smooth
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from terrain.grading import Grade, _source, _smooth

HERE = Path(__file__).resolve().parent
GRID = 128/70
FORT = (-245, -35)
LOW, HIGH, HILL = 2.4, 19.2, 720/70
PALACE = sh.box(-77, -60, -45, -42)
MARKET = sh.box(-70, -110, -51, -100)
FORT_PAD = sh.box(-267, -57, -223, -13)
FLIGHTS = [-98.5 + 9.4*i for i in range(4)]


def stairs(y):
    """Surface of four proposed masonry flights before adding the paving thickness."""
    return LOW + .175*sum(np.clip(np.floor((y-s)/.325 + 1e-9)+1, 0, 24) for s in FLIGHTS)


def _box_distance(x, y, b):
    l, d, r, u = b.bounds
    return np.hypot(np.maximum(0, np.maximum(l-x, x-r)), np.maximum(0, np.maximum(d-y, y-u)))


class Relief:
    write = Grade.write  # Same north-up binary change mask and pinned-window restriction.

    def __init__(self, pinned=None):
        site = json.loads((HERE.parent/'source.json').read_text())
        coast = sh.geometry.shape(json.loads((HERE.parent/'coast.json').read_text())['land'])
        self.raw, self.info = _source(pinned)
        info = self.info
        if (info['anchor_units'] != site['anchor_units'] or
                self.raw.shape != tuple(info['shape']) or info['units_per_m'] != 70 or
                info['sample_units'] != 128 or info['water_units'] != 0 or
                not np.isfinite(self.raw).all() or (self.raw % 8).any()):
            raise ValueError('Check north-up LAND, registration and quantization')
        west, north = info['origin_units']
        ax, ay = info['anchor_units']
        self.x = west + np.arange(self.raw.shape[1])*128
        self.y = north - np.arange(self.raw.shape[0])*128
        self.east, self.north = (self.x-ax)/70, (self.y-ay)/70
        x, y = np.meshgrid(self.east, self.north)
        self.land = coast
        self.source = site
        sh.prepare(coast)
        self.protected = sh.union_all([sh.Point(*p['xy']).buffer(p['estimated_radius_m'], quad_segs=64)
                                      for p in site['neighbours'] if p['id'] != 'fort-thornmoth'])
        self.keep = ((self.raw <= 0) | ~sh.contains_xy(coast.buffer(-2), x, y) |
                     sh.intersects_xy(self.protected.buffer(3), x, y) |
                     sh.intersects_xy(sh.LineString(site['road335']).buffer(4), x, y) | (y <= -115))
        base = self.raw.astype(float)/70
        h = base.copy()

        def fit(grade, weight):
            h[:] += weight*(grade-h)

        # A stone-retained bluff against the inlet. Fade high shoulders into a
        # narrower tongue over the public stair. Keep the market landing flat.
        under = stairs(y-GRID)
        under = np.where((under > LOW) & (under < HIGH-1e-8), under-.08, under)
        half = 10 + 8*_smooth((y+100)/40)
        side = _smooth((half+17-np.abs(x+61))/17)
        bank = _smooth((y+115)/3) * _smooth((-y-30)/10)
        margin = distance_transform_edt(~self.keep)*GRID
        fit(under, side*bank*_smooth(margin/6))
        fit(LOW, _smooth((5-_box_distance(x, y, MARKET))/3)*_smooth((y+115)/3))

        # Old road 346 now enters the west gate from vertex 36. Both gates
        # share the courtyard datum. Descend through the neck to the west city gate.
        self.road = [site['road346'][36], [-306, -48], [-284, -39], [-272, -35],
                     [-265, -35], [-225, -35], [-220, -35], [-209, -46],
                     [-176, -53], [-147, -67], [-108, -90]]
        self.postern = [[-225, -22], [-199, -22]]
        xx, yy = np.array(self.road).T
        centre = np.interp(x, xx, yy)
        # End the western ramp on the actual source. Use unmodified 346
        # beyond the tie-in. A taper under the shoulders absorbs crossfall.
        west_run = np.clip((-269-x)/52, 0, 1)
        entry = round(float(self(*self.road[0], before=True))*70/8)*8/70
        east_run = np.clip((x+221)/74, 0, 1)
        ramp = HILL + (entry-HILL)*west_run + (LOW-HILL)*east_run
        weight = (_smooth((16-np.abs(y-centre))/11) * _smooth((-96-x)/10) *
                  _smooth((x+325)/5))
        fit(HILL, _smooth((25-_box_distance(x, y, FORT_PAD))/23))
        fit(ramp, weight)
        # Stepped military path from postern to dry launch apron. Jetty
        # continues on piles above the inlet, outside this terrain patch.
        jet = HILL + (LOW-HILL)*np.clip((x+221)/20, 0, 1)
        fit(jet, _smooth((9-np.abs(y+22))/5)*_smooth((x+226)/5)*_smooth((-195-x)/3))

        h = base + (h-base)*_smooth((y+115)/3)
        self.z = np.where(self.keep, self.raw, np.rint(h*70/8)*8)
        self.change = self.z != self.raw
        self.report = self.measure()

    def __call__(self, x, y, *, before=False):
        x, y = np.broadcast_arrays(x, y)
        u, v = (x-self.east[0])/GRID, (self.north[0]-y)/GRID
        grid = self.raw if before else self.z
        if not np.all((u >= -1e-8) & (u <= grid.shape[1]-1+1e-8) & (v >= -1e-8) & (v <= grid.shape[0]-1+1e-8)):
            raise ValueError('Beyond terrain window')
        return map_coordinates(grid, [v.ravel(), u.ravel()], order=1, mode='nearest').reshape(x.shape)/70

    def measure(self):
        measured = {}
        for label, b, z in [('fort', FORT_PAD, HILL), ('palace', PALACE, HIGH), ('market', MARKET, LOW)]:
            l,d,r,u = b.bounds
            x,y = np.meshgrid(np.arange(l,r+.1,.25),np.arange(d,u+.1,.25))
            if not self.land.covers(b) or not np.allclose(self(x,y), z, atol=1e-6):
                raise ValueError(f'{label} pad lacks dry, level support')
            measured[label] = dict(bounds=b.bounds, z_m=round(z,4),
                coastClear_m=round(b.distance(self.land.boundary),2))
        delta = (self.z-self.raw)/70
        step = max(np.abs(np.diff(self.z, axis=i)).max() for i in (0,1))
        edited = max(np.abs(np.diff(self.z, axis=i))[np.diff(self.change, axis=i) |
                     np.take(self.change, np.arange(self.z.shape[i]-1), axis=i)].max() for i in (0,1))
        if step > 127*8 or np.any(self.change & self.keep) or (
                (self.z > 0) != (self.raw > 0)).any() or (
                self.change[[0,-1],:].any() or self.change[:,[0,-1]].any()):
            raise ValueError('Unsafe patch boundary or height delta')
        x, y = np.meshgrid(np.arange(-65,-56.99,.25), np.linspace(-100,-60,4001))
        gap = stairs(y)-self(x,y)
        if gap.min() < -1e-6:
            raise ValueError('Exposed LAND above stair')
        ways = {}
        for name, points, width in [('toll',self.road,3), ('postern',self.postern,2.4)]:
            path = sh.LineString(points)
            s = np.linspace(0,path.length,int(path.length*10)+1)
            x,y = np.array([path.interpolate(d).coords[0] for d in s]).T
            profile = self(x,y)
            grade = np.abs(np.diff(profile)/np.diff(s))
            if name == 'toll' and grade.max() > .20:
                raise ValueError('Refit road 346 approach before proposing LAND')
            if not self.land.covers(path.buffer(width/2)) or profile.min() <= 0:
                raise ValueError('Approach reached water')
            ways[name] = dict(axis=points, width_m=width, length_m=round(path.length,2),
                maxAxisGrade=round(float(grade.max()),3),
                coastClear_m=round(path.distance(self.land.boundary)-width/2,2))
        return dict(pinned=self.info['pinned'], source=self.info['sha256'], pads=measured,
            stair=dict(x=-61, width_m=8, yStart=-100, yEnd=-60, firstRisers=FLIGHTS,
                       relief_m=16.8, maxSubstructure_m=round(float(gap.max()),3)),
            paths=ways, changed=int(self.change.sum()), changedWet=int((self.change & (self.raw<=0)).sum()),
            cut_m3=round(float(-delta[delta<0].sum()*GRID**2),2),
            fill_m3=round(float(delta[delta>0].sum()*GRID**2),2),
            maxAdjacent_units=float(step), maxEditedAdjacent_units=float(edited))


def solve(*, pinned=None):
    return Relief(pinned)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pinned', type=Path)
    parser.add_argument('--suggestion', type=Path)
    args = parser.parse_args()
    relief = solve(pinned=args.pinned)
    if args.suggestion:
        relief.write(args.suggestion)
    print(json.dumps(relief.report, indent=2))

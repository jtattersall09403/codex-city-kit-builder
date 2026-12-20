"""Thorn's fitted local grades. All authoring coordinates are metres, east/north/up."""
from pathlib import Path
import json

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
import shapely as sh
from shapely.affinity import rotate, translate

if __package__:
    from .trial import read
    from .window import sha256
else:
    from trial import read
    from window import sha256

DECK = 1.5
BEARING = -.028
STEP = .5
FEATHER = 26.


def fort_pad(plan, source):
    """Only a scheduled fort can consume the fort reservation. Keep its original pin."""
    fort = plan.get('fort')
    if not fort:
        return None
    if fort['id'] != 'fort-thornmoth':
        raise ValueError('Unknown fort registration')
    pin = next(p for p in source['neighbours'] if p['id'] == fort['id'])
    x, y, side = fort['x'], fort['y'], fort['side']
    if side <= 0 or sh.Point(*pin['xy']).distance(sh.Point(x, y)) > pin['estimated_radius_m']:
        raise ValueError('Fort footprint or registration outside its brief')
    r = side/2
    # Outer 2m under projecting wall feet. Northern gate approach stops at the
    # actual bank. The jetty's piles span the rest of the way to the wet pin.
    return sh.box(x-r-2, y-r-2, x+r+2, y+r+2).union(sh.box(x-3, y+r, x+3, y+r+6))


def pads(plan, source):
    """Contact depends on the authored front. Include the approach, roof apron and porch."""
    parts = []
    for b in plan['buildings']:
        if b['z'] != 0:
            raise ValueError('A raised or lowered plot requires its own pad profile')
        w, d = b['w'] * 1.6, b['d'] * 1.6
        edge = 1.04 if b['style'] == 'reed' else .96
        porch = 2.30 if b['style'] in ('palace', 'temple', 'dres') else edge
        slab = sh.box(-w-edge, -d-porch, w+edge, d+edge)
        door = sh.box(-1.75, -d-3.5, 1.75, -d)
        local = slab.union(door)
        if b['id'] in ('GuildGranary', 'Ulvarys'):
            local = local.union(sh.box(-4.37, d, 4.37, d+2.30)).union(sh.box(-1.75, d, 1.75, d+3.5))
        parts.append(translate(rotate(local, b['a'], origin=(0, 0), use_radians=True), b['x'], b['y']))
    fort = fort_pad(plan, source)
    if fort is not None:
        parts.append(fort)
    paths = dict(plan['roads'], Coldbrine=[3, source['road335'][3:26]])
    for width, points in paths.values():
        parts.append(sh.LineString(points).buffer(max(4., width/2+1.38)))
    parts.append(sh.LinearRing(plan['curtain']).buffer(2.))
    for x, y in plan['paddies']:
        parts.append(sh.box(x-12, y-8, x+12, y+8))
    parts.append(sh.Point(*plan['hist']).buffer(7))
    for x, y, _ in plan['stations'].values():
        parts.append(sh.Point(x, y).buffer(2.5))
    x, y = plan['quay']
    parts.append(sh.box(x-7, y-31.2, x, y+31.2))
    # Abutments only. Open water beneath the bridge stays on the game bed.
    parts.extend([sh.box(-13, -80, -8, -72), sh.box(32, -80, 41, -72)])
    return sh.union_all(parts)


def _smooth(s):
    t = np.clip(s, 0., 1.)
    return t*t*(3.-2.*t)


def _sample(grid, col, row):
    return map_coordinates(grid, [row.ravel(), col.ravel()], order=1, mode='nearest').reshape(row.shape)


def _source(pinned):
    if pinned is None:
        return read()
    path = Path(pinned)
    info = json.loads((path/'thorn-window.json').read_text())
    tile = path/'thorn-window.npy'
    if info['window_sha256'] != sha256(tile):
        raise ValueError('Window checksum mismatch')
    info.update(pinned=True, sha256=info['source_sha256'])
    return np.load(tile, allow_pickle=False), info


class Grade:
    """Callable local height field and protected, preblended LAND patch."""
    def __init__(self, plan, source, land, pinned):
        raw, info = _source(pinned)
        if (info['anchor_units'] != source['anchor_units'] or raw.shape != tuple(info['shape'])
                or info['units_per_m'] != 70 or info['sample_units'] != 128 or info['water_units'] != 0):
            raise ValueError('Thorn grid registration mismatch')
        self.info = info
        ax, ay = info['anchor_units']
        west, north = info['origin_units']
        self.x = west + np.arange(raw.shape[1])*128
        self.y = north - np.arange(raw.shape[0])*128
        self.left, self.top = (west-ax)/70, (north-ay)/70
        self.base = raw.astype(float)/70 - DECK
        self.land = land
        self.required = pads(plan, source)
        active = plan.get('fort') or {}
        if active:
            x, y, r = active['x'], active['y'], active['side']/2
            if not land.covers(sh.box(x-r, y-r, x+r, y+r)):
                raise ValueError('Fort curtain needs dry bearing')
        self.protected = sh.union_all([sh.Point(*p['xy']).buffer(p['estimated_radius_m'], quad_segs=64)
                                       for p in source['neighbours'] if p['id'] != active.get('id')])
        if self.required.intersection(self.protected).area > 1.e-5:
            raise ValueError('A required grade crosses a neighbouring place')
        left, bottom, right, top = self.required.bounds
        floor = np.floor([left-FEATHER-3, bottom-FEATHER-3])
        ceil = np.ceil([right+FEATHER+3, top+FEATHER+3])
        self.bounds = tuple(map(float, [*floor, *ceil]))
        self.u, self.v = floor[0], ceil[1]
        x, y = np.meshgrid(np.arange(floor[0], ceil[0]+STEP, STEP),
                           np.arange(ceil[1], floor[1]-STEP, -STEP))
        for poly in (self.land, self.required, self.protected):
            sh.prepare(poly)
        # Samples within one cell diagonal of a bearing are held. This makes every
        # interpolant over a dry bearing exactly level, including oblique edges.
        support = sh.intersects_xy(self.required.buffer(.72), x, y)
        dry = sh.intersects_xy(land, x, y)
        exclusion = sh.intersects_xy(self.protected.buffer(.72), x, y)
        distance = distance_transform_edt(~support, sampling=STEP)
        shore = distance_transform_edt(dry, sampling=STEP)
        neighbour = distance_transform_edt(~exclusion, sampling=STEP)
        # Normalised, bounded distances let a low bank reach the building even
        # along a narrow spit. At a wall or quay the built riser owns the edge.
        outer = np.minimum.reduce([shore, neighbour, np.full_like(distance, FEATHER)])
        weight = _smooth(1-distance / np.minimum(FEATHER, np.maximum(distance+outer, STEP)))
        fixed = support & dry & ~exclusion
        locked = ~dry | exclusion | (distance >= FEATHER)
        # Relax the free cells to soften the ridges between nearby aprons.
        for _ in range(6):
            weight = gaussian_filter(weight, sigma=1.6)
            weight[fixed] = 1
            weight[locked] = 0
        weight[support & ~exclusion] = 1.0
        self.weight = weight
        X, Y = np.meshgrid((self.x-ax)/70, (self.y-ay)/70)
        grade = self(X, Y)
        wet = raw <= 0
        reserved = sh.intersects_xy(self.protected, X, Y)
        dry_core = sh.intersects_xy(self.required, X, Y) & sh.intersects_xy(land, X, Y) & ~wet
        # Round only once, after blending. Binary write weights avoid a second blend.
        self.z = np.rint((grade + DECK)*70/8)*8
        self.z[wet | reserved] = raw[wet | reserved]
        changed = self.z != raw
        self.change = changed
        delta = (self.z-raw)/70
        step = max(np.abs(np.diff(self.z, axis=i)).max() for i in (0, 1))
        edited_step = max(np.abs(np.diff(self.z, axis=i))[
            np.diff(changed, axis=i) | np.take(changed, range(changed.shape[i]-1), axis=i)
        ].max(initial=0) for i in (0, 1))
        area = (128/70)**2
        self.report = dict(pinned=info['pinned'], source=info['sha256'], bounds=self.bounds,
            waterLocal_m=-DECK, bearingLocal_m=BEARING, feather_m=FEATHER,
            activeFort=active.get('id'), changedSamples=int(changed.sum()), changedArea_m2=round(float(changed.sum()*area), 1),
            changedWet=int(np.count_nonzero(changed & wet)),
            changedProtected=int(np.count_nonzero(changed & reserved)),
            changedCoast=int(np.count_nonzero((self.z > 0) != (raw > 0))),
            fill_m3=round(float(delta[delta>0].sum()*area), 2),
            cut_m3=round(float(-delta[delta<0].sum()*area), 2),
            maxChange_m=round(float(np.abs(delta).max()), 3),
            maxStep_units=float(step), maxEditedStep_units=float(edited_step), dryCoreSamples=int(dry_core.sum()),
            maxBearingError_m=round(float(np.abs(grade[dry_core]-BEARING).max()), 6),
            maxRoundedError_m=round(float(np.abs(self.z[dry_core]/70-DECK-BEARING).max()), 6),
            structuralOverlapWater_m2=round(float(self.required.difference(land).area), 2))
        if step > 127*8 or self.report['changedCoast'] or self.report['maxBearingError_m'] > 1.e-6:
            raise ValueError(self.report)

    def __call__(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        col, row = (x-self.left)*(70/128), (self.top-y)*(70/128)
        if not (np.isfinite(col).all() and np.isfinite(row).all()
                and np.all((col>=-1e-7) & (col<=self.base.shape[1]-1+1e-7) &
                           (row>=-1e-7) & (row<=self.base.shape[0]-1+1e-7))):
            raise ValueError('Point outside registered height window')
        base = _sample(self.base, col, row)
        weight = _sample(self.weight, (x-self.u)/STEP, (self.v-y)/STEP)
        # On the rendered land, the continuous shore determines the bank.
        # During transfer the native wet-sample veto above has final say.
        valid = (weight>0) & sh.intersects_xy(self.land, x, y)
        z = np.where(valid, np.where(weight >= 1.-1e-12, BEARING, base + weight*(BEARING-base)), base)
        return float(z) if z.ndim == 0 else z

    def write(self, path):
        """A production LAND suggestion can only come from a verified downstream window."""
        if not self.info['pinned']:
            raise ValueError('Rebuild with the pinned window before exporting LAND')
        np.savez_compressed(path, x=self.x, y=self.y, z=self.z.astype('f'), weight=self.change.astype('f'))


def solve(plan, source, land, *, pinned=None):
    return Grade(plan, source, land, pinned)

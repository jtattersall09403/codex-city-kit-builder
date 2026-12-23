"""The walkable ground of Tsonac: every public space as flats and stairs, and where two levels meet.

Input is the approved allocation, blocks/district.json. Heights are metres above the inlet. A street is a centre
line with stairs at measured distances along it; everything between two stairs is flat, so every door has a level
landing. 170 mm risers, 290 mm goings.
"""
from dataclasses import dataclass
from math import hypot, ceil
from pathlib import Path
import json
import numpy as np
from shapely import Polygon, Point, LineString, box, unary_union, STRtree
from shapely.geometry import shape
from shapely.ops import split

ROOT = Path(__file__).resolve().parents[1]
RISE, GOING = .17, .29
SQUARE, MARKET, COURT, HIGH, GATE, LOW, QUAY = 7.7, 5.0, 9.5, 11.2, 12.9, 2.0, 1.6
RING = (34., 0., 4.5)

FLATS = dict(HistSquare=SQUARE, CouncilWalk=SQUARE, TempleBack=SQUARE, DreamCourt=SQUARE, Arcade=MARKET,
             ResinCourt=MARKET, ResinLane=MARKET, BreakersCourt=COURT, ToolPass=COURT, HearthCourt=COURT,
             HearthPass=COURT, PetitionCourt=COURT, EldersTurn=COURT, Fountain=HIGH, WaterRun=HIGH,
             RootLanding=LOW, Quay=QUAY, Cargo=QUAY)
# centre line, height at its start, stairs as (distance along the line, change in height)
STREETS = {
    'MarketStair': ([(15, -4), (20, -4), (27, -4)], SQUARE, [(.15, MARKET - SQUARE)]),
    'ThornCauseway': ([(12, -47), (12, -34), (9, -26), (9, -11)], MARKET, [(30.0, SQUARE - MARKET)]),
    'PupilPass': ([(-1, -28), (11, -28)], SQUARE, [(1.6, MARKET - SQUARE)]),
    'BankWalk': ([(12, -37), (22, -37), (34, -31), (43, -20), (44, -12)], MARKET, [(12, -1.87), (25, QUAY - MARKET + 1.87)]),
    'WestWay': ([(-12, 10), (-22, 20), (-30, 33), (-30, 50)], SQUARE, [(8, COURT - SQUARE), (17.6, HIGH - COURT), (32.4, GATE - HIGH)]),
    'MasonsLane': ([(4, 11), (4, 22), (1, 30), (1, 35)], SQUARE, [(2.2, COURT - SQUARE), (15.8, HIGH - COURT)]),
    'RoofWalk': ([(-29, 31), (-13, 33), (1, 35), (16, 31), (24, 26)], HIGH, [(46.6, COURT - HIGH)]),
    'WaterStair': ([(11, 9), (21, 14), (32, 17), (43, 15)], SQUARE, [(5.4, -1.7), (19.4, -1.7), (24.6, QUAY - SQUARE + 3.4)]),
    'CartPass': ([(24, 15), (24, 25), (32, 29), (51, 18)], SQUARE - 1.7, [(2.9, 3.5), (12, -1.7), (21, -2.7), (30.6, -3.5)]),
}


@dataclass
class Piece:
    space: str
    area: Polygon
    z: float                    # flat height, or the foot of a stair
    top: float = None           # stairs only
    origin: tuple = None        # a point on the foot line
    up: tuple = None            # unit direction of climb
    steps: int = 0

    def height(self, x, y):
        if self.top is None:
            return self.z
        t = ((x - self.origin[0]) * self.up[0] + (y - self.origin[1]) * self.up[1]) / GOING
        i = min(self.steps, max(0, int(np.floor(t + 1e-6)) + 1))
        return self.z + (self.top - self.z) * i / self.steps

    def slope(self, x, y):
        """The line of the nosings, for cheeks and collision."""
        if self.top is None:
            return self.z
        t = ((x - self.origin[0]) * self.up[0] + (y - self.origin[1]) * self.up[1]) / (GOING * self.steps)
        return self.z + (self.top - self.z) * min(1, max(0, t))


def district():
    return json.loads((ROOT / 'blocks/district.json').read_text())


def spaces():
    s = {k: shape(v['footprint']).buffer(0) for k, v in district()['spaces'].items()}
    ring = Point(RING[:2]).buffer(RING[2], quad_segs=6)
    # The landing stair climbs from the root landing to the market beside the mud ring.
    run = box(27, -9, 27 + GOING * 18, -4.75)
    s['LandingStair'] = run
    s['RootLanding'] = s['RootLanding'].difference(run).difference(ring)
    # two steps down to the quay
    s['QuayStep'] = box(40, -9, 40 + 2 * GOING, 6)
    s['Quay'] = s['Quay'].difference(s['QuayStep'])
    return s


def pieces():
    out = []
    S = spaces()
    for k, z in FLATS.items():
        for g in getattr(S[k], 'geoms', [S[k]]):
            out.append(Piece(k, g, z))
    out.append(Piece('LandingStair', S['LandingStair'], LOW, MARKET, (27 + GOING * 18, 0), (-1, 0), 18))
    out.append(Piece('QuayStep', S['QuayStep'], QUAY, LOW, (40 + 2 * GOING, 0), (-1, 0), 2))
    for k, (line, z, stairs) in STREETS.items():
        L = LineString(line)
        P = [S[k]]
        spans = []
        h = z
        for s0, dz in stairs:
            n = max(1, round(abs(dz) / RISE))
            s1 = s0 + n * GOING
            a, b = np.array(L.interpolate(s0).coords[0]), np.array(L.interpolate(s1).coords[0])
            d = (b - a) / np.hypot(*(b - a))
            assert abs(np.hypot(*(b - a)) - n * GOING) < .02, (k, s0, 'stair crosses a bend')
            t = np.array((-d[1], d[0]))
            for q in (a, b):
                cut = LineString([q - 6.5 * t, q + 6.5 * t])
                P = [g for p in P for g in split(p, cut).geoms]
            spans.append((s0, s1, h, h + dz, a, b, d, n))
            h += dz
        for g in P:
            c = np.array(g.representative_point().coords[0])
            for s0, s1, z0, z1, a, b, d, n in spans:
                t = (c - a) @ d
                if 0 < t < n * GOING and abs((c - a) @ (-d[1], d[0])) < 6.5:
                    up = z1 > z0
                    o, v = (a, d) if up else (b, -d)
                    out.append(Piece(k, g, min(z0, z1), max(z0, z1), tuple(o), tuple(v), n))
                    break
            else:
                s = L.project(Point(c))
                hh = z
                for s0, s1, z0, z1, *_ in spans:
                    if s > (s0 + s1) / 2:
                        hh = z1
                out.append(Piece(k, g, hh))
    return [p for p in out if p.area.area > .02]


class Ground:
    """Heights by position. `at` gives the public floor, or None inside a plot or outside the city."""

    def __init__(self):
        self.pieces = pieces()
        self.tree = STRtree([p.area for p in self.pieces])
        self.city = shape(district()['city'])
        self.plots = {k: shape(v['footprint']).buffer(0) for k, v in district()['plots'].items()}
        t = np.load(ROOT / 'terrain/terrain.npz')
        from scipy.interpolate import RegularGridInterpolator
        y, z = t['north_m'], t['z_m']
        if y[0] > y[-1]:
            y, z = y[::-1], z[::-1]
        self.natural_ = RegularGridInterpolator((y, t['east_m']), z, bounds_error=False, fill_value=None)

    def piece(self, x, y):
        for i in self.tree.query(Point(x, y), predicate='intersects'):
            return self.pieces[i]

    def at(self, x, y):
        p = self.piece(x, y)
        return p and p.height(x, y)

    def natural(self, x, y):
        return self.natural_(np.stack(np.broadcast_arrays(y, x), -1))


if __name__ == '__main__':
    g = Ground()
    A = unary_union([p.area for p in g.pieces])
    print(len(g.pieces), 'pieces', round(A.area, 1), 'm2;', sum(p.steps for p in g.pieces), 'steps')
    # every shared edge between two pieces: is it level?
    bad = 0
    for i, p in enumerate(g.pieces):
        for q in g.pieces[i + 1:]:
            e = p.area.buffer(.01).intersection(q.area.buffer(.01))
            if e.area < .01:
                continue
            x, y = e.centroid.coords[0]
            dz = abs(p.slope(x, y) - q.slope(x, y))
            if dz > .25:
                print(p.space, q.space, 'step', round(dz, 2), 'at', round(x, 1), round(y, 1), 'len', round(e.length / 2, 1))

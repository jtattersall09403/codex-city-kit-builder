"""Free wall first, then the piece: stands stores, jars, shelves and chests round a clay room, however crooked it is.

    freewall.fill(s, [('tall jar', 'water'), ('open shelf', 'ware')], c=(0, 0), z=0., start=30)      # returns the rows' ids it found room for

The room's own shape is read (rooms.wall_at), and every bed, table, hearth, niche, door and way already in it keeps its room: a piece is only put where
its outline, at its true measured size, touches none of them.
"""
import json
import math
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon

import rooms

TABLE = json.loads((Path(__file__).resolve().parents[1]/'core/furnish/table.json').read_text())['pieces']
FRONT = dict(chest=.75, bed=.6, table=.6, station=.8, shelf=.55, store=.05)


def size(word):
    """Width, depth and height of a piece with a finger's room round it."""
    w, d, h = TABLE[word]['size']; k = TABLE[word].get('kind'); w, d = (d, w) if k == 'bed' else (w, d); return w+.05, d+.05, h


def rect(p, a, w, d, front=0.):
    c, s = math.cos(a), math.sin(a); return Polygon([(p[0]+x*c-y*s, p[1]+x*s+y*c) for x, y in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2+front), (-w/2, d/2+front))])


def taken(s, z):
    """What is kept on this floor already: things with the room before them, ways, doors, waters."""
    out = []
    for r in s.reserves:
        x, y, h, a = r['position']; w, d = r['extent'][:2]
        if abs(h-z) > 1.4 or r['role'] in ('over', 'floor'): continue
        out.append(rect((x, y), a, w, d, .85 if r['role'] == 'hearth' else .30 if r['role'] == 'top' and h-z > .5 else .62 if r['role'] in ('berth', 'seat', 'table', 'station', 'chest') else .03))
    for d in s.doors:
        if abs(d['at'][2]-z) < 1.2: q = np.array(d['inward'][:2]); out.append(LineString([d['at'][:2], q+(q-np.array(d['at'][:2]))*.45]).buffer(.85))
    out += [LineString(np.asarray(L)[:, :2]).buffer(w/2*.62) for L, w, h in s.ways if np.min(np.abs(np.asarray(L)[:, 2]-z)) < 1.2 and w < 2.6]
    out += [Point(w['at']).buffer(w['r']) for w in s.waters]; out += list(getattr(s, 'keep', [])); return out


def fill(s, pieces, c=(0, 0), z=0., start=0., way=1, off=.10, arc=360, used=None, near=False, tight=.09, most=99.):
    """pieces: [(word, id)]. Goes round the wall from `start` degrees. near: as close to `start` as it can, either way. Returns the ids it stood; what has no room is left out."""
    A = np.arange(0, arc, 3.); A = np.array(sorted(np.r_[A[A <= 120], -A[A <= 120]], key=abs)) if near else A; T = taken(s, z)+(used or []); got = []
    for word, id in pieces:
        w, d, h = size(word); k = TABLE[word].get('kind'); f = FRONT.get(k if k in FRONT else 'store', .05)
        for t in A:
            a = (start+way*t)*rooms.DEG; o = rooms._out(a); v = rooms._out(a+math.pi/2)
            far = min((rooms.wall_at(s, a+math.atan2(x*w/2, 3.)*1., z+q, c, 1.15)[:2]-c) @ o[:2] for x in (-1, 0, 1) for q in (.10, .5, min(h, 1.4)))-off
            pts = lambda r: np.array([[*(np.asarray(c)+o[:2]*(r-y)+v[:2]*x*w/2), z+q] for x in (-1, -.5, 0, .5, 1) for y in (0, d/2) for q in (.10, .3, .8, min(h, 1.7))], 'f4')
            while far > d+.4 and s.b.field(pts(far)).max() > -tight: far -= .04
            p = np.asarray(c)+o[:2]*(far-d/2)
            if far > most or far <= d+.4 or s.b.field(np.array([[*(np.asarray(c)+o[:2]*(far+.30)), z+min(h, .8)]], 'f4'))[0] < 0: continue          # nothing behind it: an opening
            g = rect(p, a+math.pi/2, w, d); front = rect(p, a+math.pi/2, w, d, f)
            if any(g.intersects(q) for q in T) or (f > .1 and any(front.intersects(rect(r['position'], r['position'][3], *r['extent'][:2])) for r in s.reserves if abs(r['position'][2]-z) < .5 and r['role'] not in ('over', 'floor'))): continue
            role = {'chest': 'chest', 'bed': 'berth', 'table': 'table', 'station': 'station'}.get(k, 'store'); s.hold(id, role, p, a+math.pi/2, (w, d, h), z, built=False); T.append(front); got.append(id); break
    return got

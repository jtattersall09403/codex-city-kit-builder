"""Measure the proposed Thorn field commons. Run from the repository root."""
import json
import heapq
from math import dist
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.geometry import shape

if __package__ and '.' in __package__:
    from ..terrain.trial import read
else:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from terrain.trial import read

HERE = Path(__file__).resolve().parent
TERRAIN = HERE.parent / 'terrain'
GATE = (-73.17143, -154.79857)
GATE_VERTEX = 21
LAST_VERTEX = 43
GATE_WIDTH = 3.
# One interval of clear ground between adjacent wet beds for a walk, two shoulders
# and the supply / tail ditches. The two high bands sit astride the ridge.
# id, bed edge x0,x1, head, tail, wet level, first plot, last plot (north to south)
BANDS = [
    ('W', -197, -169, -166, -200, 2.45, 1, 6),
    ('A', -161, -139, -136, -164, 4.32, 1, 6),
    ('B', -129, -107, -136, -104, 4.58, 2, 6),
    ('E', -72, -48, -78, -45, 1.93, 4, 6),
]
# Flow regulated by gate boards. Elevations are design levels above sea in metres.
HEAD = {-136: 5.42, -166: 3.08, -78: 2.26}
TAIL = {-200: 1.42, -164: 3.48, -104: 3.54, -45: 1.07}
HARVEST = ('W2', 'W5', 'A3', 'B4', 'B6', 'E4')


def survey():
    source = json.loads((TERRAIN/'source.json').read_text())
    coast = shape(json.loads((TERRAIN/'coast.json').read_text())['land'])
    return source, coast


def draw_up():
    source, _ = survey()
    road = source['road335']
    # Meet road 335 outside the curtain. Keep the original road available as
    # the onward connection through both fields to the mine.
    paths = [
        dict(id='gate', width=GATE_WIDTH, xy=road[GATE_VERTEX:LAST_VERTEX+1]),
        dict(id='ridge', width=2., xy=[(-132,-122), (-132,-242)]),
        dict(id='east', width=2., xy=[(-75,-182), (-75,-242)]),
        dict(id='intake', width=1.8, xy=[(-203,-142), (-203,-202)]),
    ]
    for i in range(1, 7):
        y = -122 - 20*i
        right = (-132 if i == 1 else -79 if i == 2 else -43)
        paths.append(dict(id=f'bund{i}', width=2.8 if i == 3 else 2.,
                          xy=[(-203,y), (right,y)]))

    # Directed graph lifted at the intake and branching on both sides of the crest.
    # Each gate has its own supply, so closing one bay never isolates its neighbour.
    water, plots, levels = [], [], {}
    def edge(start, end, kind, width=0.85):
        for x,y,z in [start, end]:
            if (x,y) in levels and levels[x,y] != z:
                raise ValueError('Unresolved water datum')
            levels[x,y] = z
        water.append(dict(kind=kind, width=width, xyz=[start, end]))

    # Covered, pumped rising main shares the north bank of the first bund.
    edge((-224,-140,0.), (-203,-140,0.35), 'intake')
    edge((-203,-140,0.35), (-136,-140,5.44), 'lift')
    # Level controls and junctions along each channel
    split = {-136: -140, -166: -180, -78: -180, -200: -200,
             -164: -180, -104: -180, -45: -210}
    def point(x,y):
        z = (HEAD[x] - abs(y-split[x])*.001 if x in HEAD
             else TAIL[x] + abs(y-split[x])*.001)
        if x == -136:
            z += .02
        return (x,y,round(z,3))

    for label, x0,x1, head,tail,z, first,last in BANDS:
        for i in range(first, last+1):
            south = -122-20*i
            id_ = label + str(i)
            y = south+10
            a,b = (x0,x1) if head < tail else (x1,x0)
            mid = (x0+x1)/2
            # The bed is a storage node. The centreline is a flow diagram,
            # never a trench excavated across the crop.
            edge(point(head,y), (a,y,z), 'gate', .48)
            edge((a,y,z), (b,y,z), 'pond', 0)
            edge((b,y,z), point(tail,y), 'spill', .48)
            plot = dict(id=id_, bounds=[x0,south+3,x1,south+17],
                        water=z, bed=round(z-.14,2), walk=[mid,south],
                        area=(x1-x0)*14, use='grain')
            if id_ in HARVEST:
                plot.update(harvest=[mid,south+3.18], stand=[mid,south+2.28],
                            use='grain and service 20')
            plots.append(plot)

    # Drains from the upper tier meet each lower supply at a check gate.
    # These may be shut independently when a plot is under dispute.
    # Covered conduits split at each upper collector.
    for a,b,c in [(-136,-164,-166), (-136,-104,-78)]:
        edge(point(a,-180), point(b,-180), 'bypass')
        edge(point(b,-180), point(c,-180), 'drop')
    edge(point(-200,-200), (-239,-200,0.), 'outfall')
    edge(point(-45,-210), (-24,-210,0.), 'outfall')
    for x, origin in split.items():
        for direction in [1,-1]:
            ys = sorted([y for xx,y in levels if xx==x and (y-origin)*direction > 0],
                        reverse=direction<0)
            prev = point(x,origin)
            for y in ys:
                nxt = point(x,y)
                if x in HEAD:
                    edge(prev,nxt,'supply')
                else:
                    edge(nxt,prev,'drain')
                prev = nxt
    # Reserve the full installed plan envelope of kit fieldwork._stook on
    # the dry shoulder. Entries are anchors for later bearing and mesh checks.
    for p in plots:
        x,y = p['walk']
        p['stook'] = [x-5, y+2.2]
    return dict(version=1, status='survey draft', coordinates='Thorn local metres E,N,up',
                paths=paths, water=water, plots=plots,
                work=dict(id='owing', stand=[-148,-179.8], follower=[-146,-179.8],
                          duty='repair planks above west bypass', access=[-148,-182]))


def gate_distances(d):
    """Split at actual intersections, measure along walks to the gate."""
    centres = [sh.LineString(p['xy']) for p in d['paths']]
    for p in d['plots']:
        x,y=p['walk']
        centres.append(sh.LineString([(x,y),(x,y+2.28)]))
    centres.append(sh.LineString([d['work']['access'], d['work']['stand']]))
    graph = {}
    for segment in sh.get_parts(sh.union_all(centres)):
        nodes = list(segment.coords)
        for a,b in zip(nodes, nodes[1:]):
            graph.setdefault(a,set()).add(b)
            graph.setdefault(b,set()).add(a)
    costs = {GATE:0}
    todo = [(0,GATE)]
    while todo:
        old,a = heapq.heappop(todo)
        for b in graph.get(a,()):
            cost = old + dist(a,b)
            if cost < costs.get(b,float('inf')):
                costs[b]=cost
                heapq.heappush(todo,(cost,b))
    for p in d['plots']+[d['work']]:
        end=tuple(p.get('walk',p.get('stand')))
        if end not in costs:
            raise ValueError('Disconnected from gate')
        p['gateWalkM']=round(costs[end],2)


def measure(d):
    source, coast = survey()
    # One shared route vertex at the join. A duplicated entry point produces
    # a zero-length grade interval and an undefined first heading.
    gates = [p for p in d['paths'] if p['id']=='gate']
    expected = source['road335'][GATE_VERTEX:LAST_VERTEX+1]
    if (len(gates)!=1 or gates[0]['width']!=GATE_WIDTH or
            len(expected)!=LAST_VERTEX-GATE_VERTEX+1 or
            tuple(expected[0])!=GATE or gates[0]['xy']!=expected or
            any(a==b for a,b in zip(expected, expected[1:]))):
        raise ValueError('Coldbrine alignment')
    protected = sh.union_all([sh.Point(p['xy']).buffer(p['estimated_radius_m'])
                              for p in source['neighbours']])
    bed = [sh.box(*p['bounds']) for p in d['plots']]
    all_beds = sh.union_all(bed)
    if sum(b.area for b in bed) > all_beds.area or not coast.covers(all_beds):
        raise ValueError('Overlapping or offshore paddy')
    roads = [sh.LineString(p['xy']).buffer(p['width']/2) for p in d['paths']]
    network = sh.union_all(roads)
    if sh.union_all([sh.LineString(p['xy']) for p in d['paths']]).buffer(.01).geom_type != 'Polygon':
        raise ValueError('Disconnected centreline')
    if network.geom_type != 'Polygon' or not network.covers(sh.Point(GATE)):
        raise ValueError('Broken farm route')
    if network.intersects(all_beds) or not coast.covers(network):
        raise ValueError('Path flooded or inside bed')
    if protected.intersects(network.union(all_beds)):
        raise ValueError('Neighbour conflict')
    gate_distances(d)
    if {p['id'] for p in d['plots'] if 'harvest' in p} != set(HARVEST):
        raise ValueError('Service 20 incomplete')
    for p,b in zip(d['plots'], bed):
        x,y=p['stook']
        rack=sh.box(x-.968,y-.501,x+.968,y+.501)
        if rack.intersects(network.union(all_beds)):
            raise ValueError('Rack blocks bund or bed')
        feeders = [e for e in d['water'] if e['kind']=='pond'
                   and b.covers(sh.LineString([q[:2] for q in e['xyz']]))]
        if len(feeders)!=1 or any(q[2]!=p['water'] for q in feeders[0]['xyz']):
            raise ValueError('Missing field gate')
        if not network.covers(sh.Point(p['walk'])) or b.distance(sh.Point(p['walk'])) > 3:
            raise ValueError('Detached gate')
        if 'stand' in p:
            h,s = sh.Point(p['harvest']), sh.Point(p['stand'])
            apron = sh.LineString([p['walk'], p['stand']]).buffer(.55)
            if not b.covers(h) or s.distance(h)>1 or apron.intersects(all_beds):
                raise ValueError('Harvest reach')
    fwd, rev, crossing = {}, {}, []
    for i, e in enumerate(d['water']):
        a,b = map(tuple,e['xyz'])
        if b[2]>a[2] and e['kind'] not in ('lift','intake'):
            raise ValueError('Uphill flow')
        fwd.setdefault(a,set()).add(b)
        rev.setdefault(b,set()).add(a)
        ch = sh.LineString([a[:2],b[:2]])
        if e['kind'] not in ('gate','spill','pond') and ch.buffer(e['width']/2).intersects(all_beds):
            raise ValueError('Ditch in a plot')
        if protected.intersects(ch.buffer(e['width']/2)):
            raise ValueError('Channel in neighbour')
        if e['kind'] in ('intake','outfall'):
            if not ch.crosses(coast):
                raise ValueError('Disconnected shore')
        elif not coast.covers(ch):
            raise ValueError('Inland channel leaves bank')
        for path in d['paths']:
            point = ch.intersection(sh.LineString(path['xy']))
            if not point.is_empty:
                x,y=point.coords[0]
                crossing.append(dict(path=path['id'], water=i, xy=[round(x,3),round(y,3)],
                                     kind='covered conduit' if e['kind'] in ('lift','drop','bypass') else 'culvert'))
    def reach(graph, start):
        reached = set()
        while start:
            q = start.pop()
            if q not in reached:
                reached.add(q)
                start.extend(graph.get(q, ()))
        return reached
    nodes = set(fwd) | set(rev)
    if (reach(fwd,[(-224,-140,0.)]) != nodes or
        reach(rev,[(-239,-200,0.),(-24,-210,0.)]) != nodes):
        raise ValueError('Broken water circuit')
    # Record design widths at every intersection for later bridge sizing.
    for c in crossing:
        c['deckWidth']=next(p['width'] for p in d['paths'] if p['id']==c['path'])
        c['waterWidth']=d['water'][c['water']]['width']
    # Compare every covered replay sample to the proposed bottom of its pond.
    raw,info=read()
    ax,ay=info['anchor_units']
    wx,ny=info['origin_units']
    step=info['sample_units']
    unit=info['units_per_m']
    yy,xx=np.indices(raw.shape)
    x,y=(wx-ax+step*xx)/unit,(ny-ay-step*yy)/unit
    cut=fill=0
    for p,b in zip(d['plots'],bed):
        z=raw[sh.contains_xy(b,x,y)].astype(float)/unit
        if not z.size or z.min()<=0:
            raise ValueError('Missing or wet LAND')
        p['sourceMinMax']=[round(float(z.min()),2),round(float(z.max()),2)]
        cut+=float(np.maximum(z-p['bed'],0).sum())
        fill+=float(np.maximum(p['bed']-z,0).sum())
    d.update(crossings=crossing, trial=info['sample_sha256'],
             area=all_beds.area, bankMargin=round(coast.boundary.distance(all_beds),2),
             cutM3=round(cut*(step/unit)**2),fillM3=round(fill*(step/unit)**2))
    return d


if __name__ == '__main__':
    data = measure(draw_up())
    (HERE/'network.json').write_text(json.dumps(data,indent=1)+'\n')
    print(len(data['plots']),data['area'],data['bankMargin'],len(data['crossings']),
          data['cutM3'],data['fillM3'])

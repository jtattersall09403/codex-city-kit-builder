"""Every room of Tsonac as a drawn plan. Maps are north up, one letter a cell of 64 units (0.914 m).

Doors and windows come from the exterior's record (`rooms/fitted-to.json`); a room only says what its people built into it.
"""
import json
from math import cos, sin
from pathlib import Path
from . import kit, backs
from roomcell.fit import fit
from roomcell.mesh import U
from roomcell.plan import RUN, START, TURN, Room
from roomcell.soil import soot

RECORD = json.loads((Path(__file__).resolve().parents[1] / 'rooms/fitted-to.json').read_text())
B = RECORD['buildings']
B = {b['id']: b for b in B} if isinstance(B, list) else B
ROOMS = {}


DRESSING = Path(__file__).with_name('dressing.json')


def stand(r, spot):
    """One of the trade's fittings where the finder put it (dress.py): metres, and its turn."""
    kind, args, x, y, z, a = spot
    r.put(kind, tuple(args), x / U, y / U, z, a)


def build(name, dressed=True):
    """A room as it is built, with the fittings of its trade or without."""
    return ROOMS[name](dressed)


def room(fn):
    def make(dressed=True):
        r = fn()
        for q in json.loads(DRESSING.read_text()).get(fn.__name__, {}).get('fits', []) if dressed and DRESSING.exists() else []:
            stand(r, q['fit'])
        finish(r)
        soot(r)
        backs.close(r.pieces)
        r.about = ' '.join(fn.__doc__.split())
        return r
    ROOMS[fn.__name__] = make
    return make


# What is underfoot, by building and part. Where a row is missing the floor is rubbed paving.
UNDERFOOT = dict(
    ListeningRoom=dict(A='dressed'), DreamLodgings=dict(B='boards', C='boards', D='boards'), ElderWest=dict(B='earth', C='boards'), ElderEast=dict(B='boards', C='boards'),
    HighWatch=dict(A='cobble'), MasonWest=dict(A='cobble', C='boards', D='boards'), MasonEast=dict(A='dressed', B='earth', C='earth'), QuarryHouse=dict(A='earth'),
    GamMeeshHouse=dict(A='cobble', B='boards'), QuarryBunks=dict(A='cobble'), HuntersHouse=dict(A='earth', B='boards'), SmokeHouse=dict(A='earth'), CartStore=dict(A='cobble'),
    Wheelwright=dict(A='boards'), RaftStore=dict(A='cobble', V='cobble'), CarversYard=dict(A='dressed'), CaravanHouse=dict(B='boards', C='boards'),
    QuayHouse=dict(A='dressed', C='boards', D='boards', W='boards', E='boards'), SapSeller=dict(A='boards', C='earth'), FruitReturn=dict(A='cobble'),
    CarversHomes=dict(A='earth', B='dressed', C='boards', D='boards'), MarketHomes=dict(A='earth', B='boards'), LowWatch=dict(A='dressed'))


def new(name, text, zones, **k):
    for c, m in UNDERFOOT.get(name, {}).items():
        if c in zones and zones[c].get('floor') == 'flags':
            zones[c]['floor'] = m
    return Room(name, kit.MAKERS, text, zones, **k)


def box(w, h, c='A'):
    return '\n'.join([c * w] * h)


def Z(wall, ceil='pole', h=3.0, floor='flags', **k):
    return dict(wall=wall, floor=floor, ceil=(ceil, h) if ceil else None, **k)


def eye(r, name, x, y, tx, ty, *, z=1.62, tz=1.25, lens=18, floor=None):
    b = r.level(x, y) if floor is None else floor
    r.meta['views'][name] = ([x * U, y * U, b + z], [tx * U, ty * U, b + tz], lens)


def finish(r):
    """A lamp ledge near every part a person uses after dark, a bowl on each ledge, and the marks the furnishing reads."""
    parts = [(r, 0, 0, 0), *r.above]
    for k in list(r.sockets()):
        if k['role'] == 'bed':
            (x, y, h), a = k['at'], k['yaw']
            z = max(l for l in (0, *(p[3] for p in r.above)) if l < h)
            wake = [round(x + .95 * sin(a), 3), round(y - .95 * cos(a), 3), z]
            r.uses.append(dict(id=f'berth-{len(r.uses) + 1}', role='berth', who='', position=[round(x, 3), round(y, 3), round(h, 3), round(a, 4)], extent=[2.1, .95, 1.3], fill=False, wake=wake))
            r.areas.append(dict(use=f"sleep {sum(a['use'].startswith('sleep') for a in r.areas) + 1}", at=wake, size=[1.6, 1.6]))
    lit = [k['at'] for k in r.sockets() if k['role'] in ('lamp', 'fire')]
    dist = lambda p, q: ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2] + 1.6) ** 2 * 4) ** .5
    for a in r.areas:
        if any(dist(a['at'], q) < 3.7 for q in lit):
            continue
        best = None
        for q, dx, dy, z in parts:
            for (i, j, d), k in q.edges.items():
                if k[0] != 'out' or any((i, j, d) in span(*f) for f in q.feat.items()):
                    continue
                x, y = i + START[d][0] + RUN[d][0] / 2, j + START[d][1] + RUN[d][1] / 2
                at = ((x + dx) * U, (y + dy) * U, q.level(i, j) + z + 1.95)
                # Not where a stair, a hearth or a post already stands.
                if any(((at[0] - o[1]) ** 2 + (at[1] - o[2]) ** 2) ** .5 < 1.0 and o[0].split('-')[0] in ('Oven', 'Steps', 'Stairwall', 'Stub', 'Pier', 'Screen') for o in r.items):
                    continue
                e = dist(a['at'], at)
                if best is None or e < best[0]:
                    best = e, at, d
        if best and best[0] < 5:
            _, at, d = best
            r.put('sconce', (), at[0] / U, at[1] / U, at[2], TURN[d])
            lit.append(at)
    lamps(r)


def span(at, f):
    (i, j, d), n = at, f[2]
    return [(i + RUN[d][0] * k, j + RUN[d][1] * k, d) for k in range(n)]


def lamps(r):
    """A bronze bowl on every lamp ledge."""
    for k in list(r.sockets()):
        if k['role'] == 'lamp':
            x, y, z = k['at']
            r.put('bowl', (.17, k['out']) if k.get('out') else (), x / U, y / U, z, k['yaw'] if k.get('out') else 0)


def above(u, dx=0, dy=0):
    """The upper storey's own windows, then its shell."""
    b = B[u.name]
    fit(u, b, doors=False, storey=1, shift=(dx, dy))
    u.shell()


def start(r, **k):
    """Doors and windows from the record, then the shell."""
    fit(r, B[r.name], **k)
    r.shell()


# ------------------------------------------------------------------ the council quarter

@room
def TreeMindersHall():
    """The tree-minder's teaching hall and spell shop. A screen with a tree worked in dark cord, lit from behind, ends the room; the
    teaching floor lies one step down before it, and Akeeta-Sul and the pupil sleep behind the timber wall."""
    r = new('TreeMindersHall', '''
AAAAAAAAAA
AAAAAAAAAA
ACCCCAAAAA
ACCCCAAAAA
ACCCCAAAAA
BBBBAAAAAA
BBBBAAAAAA
BBBBAAAAAA
''', dict(A=Z('temple', 'plank', 3.55), B=Z('lined'), C=Z('temple', 'plank', 3.55, floor='flags', z=-.23)), open=['AC'])
    r.mark(3, 1, 'e', 'opening', n=2)
    start(r)
    r.free('treescreen', (2.4,), .75, 4.5, -90, z=0)
    r.beams('stone', 2.98, [(6.0, 0, 7, 'y')], 'wave')
    r.free('pier', (2.98,), 6.0, 5.4, 90, w=.7, panel='tree')
    r.free('pier', (2.98,), 6.0, 1.6, 90, w=.7, panel='tree')
    r.free('counter', (2,), 6.9, 2.6, 0, face='glyph')
    r.berth(0, 0, 'w', .15)
    r.berth(1, 2, 'n', .4)
    r.use('sell', 7, 1.1, 8.8, 1.9, 'n', fill=0, who='Akeeta-Sul', id='behind-counter')
    r.use('teach', 2, 3.4, 4.6, 5.6, 'e', h=.4, fill=0, who='Akeeta-Sul and the pupil', id='teaching-mat')
    r.use('write', 4.4, 7.0, 6.2, 7.9, 's', h=.9, who='members of the order', id='order-table')
    r.use('keep', 7.2, 7.2, 8.3, 7.9, 's', h=.8, who='members of the order', id='order-chest')
    r.bare(1, 6, 'n', 1, 'banner of the Sisei-Xul')
    eye(r, 'door', 9.2, 5.6, 1.5, 4)
    eye(r, 'mat', 7.4, 3.4, 1, 4.6)
    return r


@room
def ListeningRoom():
    """Where the tree-minder's students sit with those who have dreamed of the Hist. Two steps down to a listening floor under a
    square of sky, stone seats round it, and two reed stalls for what is said alone."""
    r = new('ListeningRoom', '''
AAAAAAAAA
AAACCCCAA
AAACCCCAA
AAACCCCAA
AAAAAAAAA
AAAAAAAAA
''', dict(A=Z('hall', 'pole', 3.42), C=dict(wall='hall', floor='slab', z=-.46, ceil=('pole', 3.42))), open=['AC'])
    r.holes = [(4, 3, 2, 1)]
    r.mark(8, 1, 'e', 'niche', 'lamp')
    start(r)
    for x, y, d, n in ((3, 4.72, 0, 4),):
        r.free('steps', (.46, 1.4), 5.8, 1.98, 180, z=0)
    r.free('screen', (2,), 1.9, 4.0, 90)
    r.free('screen', (1,), 0, 2.4, 0)
    r.fit('bench', (2,), 0, 5, 'n', dx=0)
    r.fit('bench', (1,), 0, 1, 'w', dx=0)
    r.free('plinth', (.62, .42), 2.6, 5.55)
    r.free('plinth', (.62, .42), 7.6, 5.55)
    r.use('sit', 4, 2.2, 6, 4.3, 's', h=.4, fill=0, who='students and dreamers', id='listening-floor')
    r.use('sit', .2, 4.2, 1.6, 5.2, 'e', h=1.2, fill=0, who='one dreamer and one student', id='stall-north')
    r.use('craft', .1, 2.7, 1.4, 3.9, 'e', h=1.2, fill=0, who='the students, and a visitor who asks', id='enchanting-floor')      # the held enchanting table stands here
    for k, (x, y) in enumerate(((3.55, 2.55), (3.42, 3.5), (3.6, 4.42), (6.45, 2.55), (6.58, 3.45), (6.4, 4.45), (4.5, 4.62), (5.5, 4.6))):
        r.free('pad', (.24 + .01 * (k % 3), k), x, y, 47 * k, z=-.4595)     # each listener's own, round the square of sky
    for k, (x, y, d) in enumerate(((4.4, 5, 0), (6.1, 5, 0), (3, 3.4, 90), (7, 3.6, -90))):
        r.free('drape', (.9 + .1 * (k % 2), 'blanket-' + 'ab'[k % 2], k + 20), x, y, d, z=0)
    r.bare(8, 5, 'e', 1, 'dream cords')
    eye(r, 'door', 4.7, .5, 4.6, 5.4)
    eye(r, 'corner', 8.4, 5.4, 1, 1.2)
    return r


@room
def DreamLodgings():
    """A sleeping gallery for families who come to dream near the tree. Three deep stone bays, each closed by a reed screen, face a
    long walk; a shared hearth and baggage ledge stand by the door."""
    r = new('DreamLodgings', '''
AAAAAAAAAAAA
AAAAAAAAAAAA
AAAAAAAAAAAA
BBBCCCDDDAAA
BBBCCCDDDAAA
BBBCCCDDDAAA
''', dict(A=Z('elder', 'pole', 3.05), **{c: Z('elder', 'mat', 2.55, z=.15) for c in 'BCD'}), open=['AB', 'AC', 'AD'])
    start(r)
    for i in range(3):
        r.berth(3 * i + 2, 0, 's', .35)
        r.free('screen', (1,), 3 * i + .08, 2.72, 0, z=.15)
    r.beams('log', 2.75, [(0, 3, 12, 'x')])
    r.free('fascia', (3,), 9, 0, 90, z=0, z0=2.5, z1=3.2, m='wave')
    r.free('fascia', (9,), 9, 2.96, 180, z=0, z0=2.66, z1=3.07, m='wave')       # over the bays' lower ceilings, behind the beam
    r.fit('oven', (1.2,), 11, 2, 'e', dx=.5)
    r.fit('bench', (2,), 10, 0, 's', dx=0)
    r.use('store', 10.2, .1, 11.8, .9, 'n', who='guests', id='baggage')
    r.use('eat', 8.4, 1.3, 10, 2.6, 'n', h=.8, who='guests', id='shared-table')
    r.use('sleep', .05, 4.72, 2.48, 5.93, 's', h=.6, who='a stranger', id='stranger-bed')
    r.bare(2, 5, 'n', 1, 'mats airing')
    eye(r, 'door', 8.4, 5.4, .5, 2.2)
    eye(r, 'hearth', 7.2, 4.8, 11.4, 1)
    eye(r, 'bay', 3.4, 5.2, 1.5, .4)
    return r


@room
def ElderWest():
    """An elder's house under a corbel vault, the oldest roof in the quarter. The household gathers round a floor hearth; the
    papers room and the bed lie behind a stepped arch, out of a petitioner's sight."""
    r = new('ElderWest', '''
BBBBAAAAAAA
BBBBAAAAAAA
BBBBAAAAAAA
CCCCAAAAAAA
CCCCAAAAAAA
CCCCAAAAAAA
''', dict(A=dict(wall='vaulted', floor='flags', ceil=('vault', 2.42, 'x', (0, 1))), B=Z('elder'), C=Z('elder')))
    r.mark(3, 4, 'e', 'opening', n=2, kind='arch', w=1.5, h=2.1)
    r.mark(1, 2, 'n', 'opening', n=2, w=1.22, h=2.2)
    r.mark(8, 5, 'n', 'niche', 'lamp')
    start(r)
    r.free('firepit', (), 7.2, 3.1)
    r.free('potframe', (), 7.2, 3.1, 0)
    r.fit('bench', (4,), 5, 5, 'n', dx=-.5)
    r.fit('bench', (3,), 9, 0, 's', dx=0)
    r.berth(0, 1, 'w', -.85)
    r.fit('bench', (3,), 0, 5, 'n', d=.62, h=.76, ends=2)
    r.use('write', 1, 4.3, 2.4, 5.2, 's', h=.9, fill=0, who='the elder', id='writing-ledge')
    r.use('store', 1.3, .1, 2.6, .8, 'n', who='the household', id='chests')
    r.berth(3, 1, 'e', -.35)
    r.use('cook', 5.4, 2.4, 6.3, 3.8, 'w', h=.4, fill=0, who='the household', id='hearth-side')
    r.bare(0, 3, 'w', 1, 'papers')
    eye(r, 'door', 10.4, 1.9, 5, 3.4, tz=1.4)
    eye(r, 'papers', 3.4, 3.3, .6, 5.6)
    return r


@room
def ElderEast():
    """The second elder's house, squarer and drier than the neighbour's. Petitioners wait on the bench inside the door; a painted
    pier hides the household; the writing ledge has the only morning light."""
    r = new('ElderEast', '''
AAAAAABBBB
AAAAAABBBB
AAAAAABBBB
AAAAAACCCC
AAAAAACCCC
AAAAAACCCC
''', dict(A=Z('civic', 'slab', 3.42), B=Z('elder', 'plank', 3.0), C=Z('elder', 'pole', 3.0)))
    r.zones['A']['wall'] = 'hall'
    r.holes = [(2, 3, 2, 1)]
    r.mark(5, 2, 'e', 'opening', n=2, kind='arch')
    r.mark(8, 2, 'n', 'opening', n=2, w=1.22, h=2.2)
    r.mark(2, 5, 'n', 'niche', 'shelf', n=2)
    start(r)
    r.beams('stone', 2.86, [(0, 2.5, 6, 'x')], 'eye')
    r.free('pier', (2.86,), 3.0, 2.5, 0, w=.66, panel='serpent')
    r.fit('bench', (3,), 3, 0, 's', dx=0)
    r.fit('oven', (1.15,), 5, 4, 'e', dx=.5)
    r.fit('bench', (2,), 8, 0, 's', d=.62, h=.76, dx=-.8)
    r.berth(7, 5, 'n', .55)
    r.berth(6, 4, 'w', -.75)
    r.use('write', 7.2, .75, 8.8, 1.6, 'n', h=.9, fill=0, who='the elder', id='writing-seat')
    r.use('eat', 1.4, 3.4, 3.4, 4.6, 's', h=.8, who='the household', id='low-table')
    r.use('keep', .1, 2.2, .8, 3.3, 'e', h=.8, who='the elder who keeps the law', id='stolen-goods-chest')
    r.bare(0, 4, 'w', 1, 'calendar cords')
    eye(r, 'door', .6, 1.0, 5.6, 3.6)
    eye(r, 'ledge', 9.5, 2.5, 7, .2)
    return r


@room
def HighWatch():
    """The west watch's shelter over the hill's cistern. Rain comes in by the roof well and stands in a deep stone tank; two watch
    beds and a spear rail are all the comfort."""
    r = new('HighWatch', box(10, 7), dict(A=Z('watch', 'slab', 3.05)))
    r.holes = [(4, 4, 2, 2)]
    start(r)
    r.free('basin', (2.3, 2.0), 5, 5.0)
    r.free('drain', (3,), 6.4, 4.2, 0)
    r.berth(0, 5, 'w', -1.4)
    r.berth(2, 0, 's', .6)
    r.free('stub', (2.75,), 3, 3.2, 90, m='slab')
    r.free('stub', (2.75,), 7, 3.2, 90, m='slab')
    r.beams('log', 2.75, [(0, 3.2, 10, 'x')])
    r.use('eat', 5.6, 1.5, 7.2, 2.5, 'n', h=.8, who='the watch', id='watch-table')
    r.use('store', 8.2, 5.7, 9.8, 6.7, 's', who='the watch', id='pitchers')
    eye(r, 'door', 8.6, .7, 3.6, 6)
    eye(r, 'tank', 1.5, 1.9, 5.6, 6)
    eye(r, 'arms', 3.4, 2.3, 9.4, 2.9)
    return r


# ------------------------------------------------------------------ the masons' terraces

@room
def MasonWest():
    """The older mason family. A long workroom with a measuring bench under the window, tool recesses cut in the hill wall, and a
    stair to the family's floor, from which a room bridges the lane."""
    r = new('MasonWest', box(13, 6), dict(A=Z('work', 'plank', 3.0)))
    u = new('MasonWest', '''
CCCCCCCCC....
CCCCCCCCCDDDD
CCCCCCCCCDDDD
CCCCCCCCCDDDD
CCCCCCCCCDDDD
'''.replace('.', ' '), dict(C=Z('mason', 'pole', 3.0), D=Z('lined', 'mat', 3.0)))
    r.mark(3, 5, 'n', 'niche', 'shelf', n=2)
    r.mark(9, 5, 'n', 'niche', 'shelf', n=2)
    r.mark(7, 5, 'n', 'niche', 'lamp')
    r.flight(u, 6, 0, 4, 2, 'w', dx=4, dy=0, open='r', tread=.235, cut='maze')
    start(r)
    r.beams('log', 2.72, [(3.5, 0, 6, 'y'), (9.5, 0, 6, 'y')])
    r.free('table', (2.2, .95), 1.5, 2.8, 90)
    r.fit('sconce', (), 11, 0, 's', dx=.5, up=1.95)
    r.free('block', (), 7.4, 3.6, 12)
    r.free('flakes', (3.0, 2.6, 84), 7.4, 3.6, 12)
    r.free('flakes', (2.6, 3.0, 60, 1), 2.1, 2.8)
    r.use('work', 2.1, 2, 3, 3.6, 'e', fill=0, who='the mason', id='measuring-bench')
    r.use('store', .1, .1, 1.8, 1, 'n', who='the mason', id='tool-chest')
    r.bare(12, 5, 'e', 2, 'chisels and lines')
    u.mark(8, 1, 'e', 'opening', n=2, kind='arch')
    u.mark(11, 3, 'n', 'light', n=2, w=.8, z0=1.75, h=1.1)      # the bridge's own two, by `links`
    u.mark(12, 0, 's', 'light', n=2, w=.8, z0=1.75, h=1.1)
    above(u, 4, 0)
    u.fit('oven', (1.2,), 2, 4, 'n', dx=.5)
    u.berth(6, 4, 'n', .5)
    u.free('screen', (1,), 6.3, 3.95, 90)
    u.berth(12, 0, 's', .2)
    u.fit('bench', (3,), 9, 3, 'n', dx=.5)
    u.use('eat', 3.7, 3.2, 5.1, 4.2, 'w', h=.8, who='the family', id='table')
    u.use('sit', 9.6, 1.4, 12.4, 2.6, 's', h=.5, fill=0, who='the family', id='bridge-room')
    eye(u, 'family', 5.5, 2.3, 1.4, 4.4)
    eye(u, 'bridge', 9.4, .5, 12.6, 3.4)
    r.stack(u, 4, 0)
    eye(r, 'door', 12.3, 1.1, 1, 4.2)
    eye(r, 'bench', 3.3, 5.3, .8, .6)
    eye(r, 'work', 9.6, 5.1, 1.2, 2.2, tz=.8)
    return r


@room
def MasonEast():
    """The rival family, who trade from the front room. A stone counter faces the door, the disputed seam is drawn on the survey
    slab under the wide window, and a plank wall keeps buyers out of the home."""
    r = new('MasonEast', '''
BBBBBCCCC
BBBBBCCCC
BBBBBCCCC
AAAAAAAAA
AAAAAAAAA
AAAAAAAAA
AAAAAAAAA
''', dict(A=Z('work', 'plank', 3.05), B=Z('mason', 'pole', 3.0), C=Z('mason', 'pole', 3.0)))
    r.mark(5, 3, 'n', 'opening', n=2, w=1.22, h=2.2)
    r.mark(4, 5, 'e', 'opening', n=2, w=1.22, h=2.2)
    start(r)
    r.beams('log', 2.75, [(4.5, 0, 4, 'y')])
    r.free('counter', (2,), 4.9, 0, 90, face='red', ends=2, wash='ochre')
    r.fit('oven', (1.2,), 2, 6, 'n', dx=.5)
    r.berth(5, 6, 'n', .25)
    r.use('work', 6.0, 1.7, 7.7, 2.5, 'n', fill=0, who='the rival mason', id='survey-slab')
    r.use('store', 8, 2.2, 8.9, 3.4, 'w', who='the rival mason', id='tool-baskets')
    r.berth(8, 6, 'e', .5, 'children')
    r.use('eat', .7, 4.4, 2.1, 5.3, 'e', h=.8, who='the family', id='table')
    r.bare(8, 1, 'e', 1, 'seam drawings')
    eye(r, 'door', 2.4, .6, 7.6, 3.4)
    eye(r, 'home', 3.5, 4.4, .9, 6.9)
    return r


@room
def QuarryHouse():
    """The Kaochalit crew's lodge, one long low room. A lashed bed in each corner, a wash trough and pick rail by the door for dirty boots,
    and the crew's chest in its own stone surround at the far end."""
    r = new('QuarryHouse', box(13, 4), dict(A=Z('store', 'plank', 3.0)))
    r.mark(6, 3, 'n', 'niche', 'shelf', n=2)
    r.mark(3, 3, 'n', 'niche', 'lamp')
    r.mark(10, 3, 'n', 'niche', 'lamp')
    start(r)
    r.beams('log', 2.72, [(x, 0, 4, 'y') for x in (3.5, 6.0, 9.5)])
    r.berth(0, 3, 'n', .9)
    r.berth(10, 3, 'n', .62)
    r.berth(0, 0, 'w', .02)
    r.berth(12, 0, 'e', -1.35)
    r.fit('basin', (1.3, .8, .7), 9, 0, 's', dx=.6, out=.45)
    r.use('store', .1, .2, 1, 1.6, 'e', who='the crew', id='crew-chest')
    r.use('eat', 3.8, 1.6, 5.6, 2.6, 's', h=.8, who='the crew', id='mess-table')
    r.bare(0, 3, 'w', 1, 'packs')
    eye(r, 'door', 7.8, .6, 1.6, 3.2)
    eye(r, 'east', 5.6, 1, 12.4, 2.8)
    return r


@room
def GamMeeshHouse():
    """The smith's home beside the forge, one room and a loft. A tool ledge runs in from the door, the hearth shares the forge's
    wall, and the bed is up under the poles where the warmth goes."""
    r = new('GamMeeshHouse', '''
AAAAAAA
AAAAAAA
AAAAAAA
AAAAAAA
AAAAAAA
''', dict(A=Z('smith', 'plank', 3.0)))
    u = new('GamMeeshHouse', box(7, 5, 'B'), dict(B=Z('smith', 'pole', 2.7)))
    r.flight(u, 1, 3, 4, 2, 'e', open='r', tread=.235, cut='lamp')
    r.mark(6, 4, 'n', 'niche', 'shelf')
    start(r)
    r.fit('oven', (1.2,), 6, 3, 'e', dx=.6)
    r.fit('bench', (2,), 1, 0, 's', dx=0, d=.62, h=.82)
    r.free('bellows', (), 2.95, 3.15, 0)                        # against the stair's wall: whose house this is, from the door
    r.use('eat', 4.6, .1, 6.9, 1.9, 'w', h=.8, who='the household', id='table')
    r.use('store', 6.0, 1.7, 6.9, 2.5, 'w', who='the household', id='food-and-fuel')
    above(u)
    u.berth(0, 1, 'w', -.9)
    u.use('sleep', 3.2, .1, 5.55, 1.15, 'n', h=.6, who='kin', id='second-bed')
    u.use('store', 1.9, .1, 3.1, .9, 'n', who='Gam-Meesh', id='clothes')
    eye(u, 'loft', 1.1, 4.1, 6.0, .9)
    r.stack(u)
    eye(r, 'door', 4.8, .5, 2, 4)
    eye(r, 'hearth', .8, .6, 6.4, 3.4)
    return r


# ------------------------------------------------------------------ the hill row

@room
def QuarryBunks():
    """The quarry's second sleeping wing. Porters come through at all hours, so the beds stand in stone stalls with their backs to
    the walk, and a kneeling serpent on each post tells a sleeper which stall is theirs."""
    r = new('QuarryBunks', box(12, 6), dict(A=Z('store', 'plank', 3.05)))
    start(r)
    r.beams('log', 2.75, [(x, 0, 6, 'y') for x in (2.5, 5.0, 6.95, 9.45)])
    for x in (2.5, 5.0, 6.95, 9.45):
        r.free('stub', (2.75,), x, 3.7, 90)
        r.free('screen', (2,), x, 4.0, 90)
    for x in (.08, 2.60, 7.05, 9.58):                  # one to a stall
        r.berth(0, 5, 'n', x)
    r.free('firepit', (.56,), 8.75, 1.6)
    r.use('store', .1, .1, 1, 2.2, 'e', who='the porters', id='packs-and-poles')
    r.use('sleep', 10.9, .4, 11.95, 2.75, 'w', h=.6, who='a lodger', id='spare-bed')
    r.bare(11, 3, 'e', 1, 'ropes')
    eye(r, 'door', 6.2, .6, 1, 5)
    eye(r, 'east', 1.4, 2.8, 11.4, 2)
    eye(r, 'beds', 3.6, 1.7, 2.2, 5.8)
    return r


@room
def CookRow():
    """The hill's shared kitchen: three domed hearths in one wall, a household to each. Work slabs face them across a drained aisle
    and the flour and oil stand in cool recesses at either end."""
    r = new('CookRow', box(13, 4), dict(A=Z('work', 'slab', 3.05)))
    r.mark(12, 3, 'e', 'niche', 'shelf', n=2)
    r.mark(0, 2, 'w', 'niche', 'shelf', n=2)
    start(r, windows=True)
    for x in (3.9, 8.7):
        r.fit('oven', (1.35,), 0, 3, 'n', dx=x)
    r.free('drain', (9,), 2, 1.95)
    r.fit('basin', (1.2, .8, .7), 4, 0, 's', dx=.4, out=.45)
    r.free('hangpole', (3., 6), 6.3, 2.6, 0, z=2.25)
    r.free('counter', (2,), 5.95, 2.97, 0, face='meander', wash='rose')       # hot food over it, to whoever comes in
    r.free('firepit', (.5,), 1.95, 3.25)                       # and a pot anybody may cook at
    r.use('cook', 1.2, 1.7, 2.7, 2.5, 's', fill=0, who='anybody', id='open-pot')
    r.use('store', 8.4, .1, 9.4, .9, 'n', who='three households', id='fuel')
    r.use('cook', 5.5, 3.02, 7.3, 3.95, 's', h=1., who='three households', id='bread-stand')
    r.bare(0, 0, 'w', 1, 'ladles')
    eye(r, 'door', 6.4, .5, 9.8, 3.4)
    eye(r, 'row', .9, .9, 12, 3)
    return r


@room
def HuntersHouse():
    """The hunters' lodge. A square room about a stone drain where hides are fleshed, four trunk posts, hanging poles over all;
    the party sleeps dry on a boarded floor at the back, one low step up."""
    r = new('HuntersHouse', '''
BBBBBBBBB
BBBBBBBBB
BBBBBBBBB
AAAAAAAAA
AAAAAAAAA
AAAAAAAAA
AAAAAAAAA
AAAAAAAAA
AAAAAAAAA
''', dict(A=Z('lined', 'pole', 3.4), B=Z('lined', 'pole', 3.4, z=.15, floor='timber')), open=['AB'])
    start(r)
    r.beams('log', 3.1, [(0, 2.2, 9, 'x'), (0, 5.6, 9, 'x')])
    for x in (2.4, 6.6):
        r.free('stub', (3.1,), x, 2.2)
        r.free('stub', (3.1,), x, 5.6)
    r.free('drain', (4,), 4.5, 1, 90)
    for y in (1.6, 3.6):
        r.free('hangpole', (3.2,), 4.5, y, 0, z=2.45)
        r.free('hides', (2.6, 3, .55, int(y)), 4.5, y, 0, z=2.47)
    r.berth(0, 8, 'n', .1)
    r.berth(6, 8, 'n', .65)
    r.fit('bench', (2,), 8, 3, 'e', dx=0)
    r.use('work', 5.1, 1.3, 6.1, 3.6, 'e', fill=0, who='the hunters', id='fleshing-stand')
    r.use('store', .1, 2.6, 1, 4, 'e', who='the hunters', id='bows-and-traps')
    r.use('eat', 6.9, .5, 8.6, 1.5, 'w', h=.8, who='the hunters', id='table')
    r.use('sleep', 2.9, 7.85, 5.25, 8.9, 's', h=.6, who='the hunters', id='third-bed')
    r.bare(0, 5, 'w', 1, 'trophies')
    eye(r, 'door', 3.7, .9, 4.6, 8)
    eye(r, 'beds', 1.4, 5.2, 7.6, 8)
    eye(r, 'bows', 2.6, 5.0, 6.2, .3)
    return r


# ------------------------------------------------------------------ the quay and the cart yard

@room
def SmokeHouse():
    """Hides and fish cure here, in a tall black room. Two tiers of poles cross it above a long fire trench, an open louvre over the
    fires draws the smoke up, and the walls are tarred to the height of a hung hide."""
    r = new('SmokeHouse', box(9, 8), dict(A=Z('tarred:5.2', 'pole', 5.0)))
    r.holes.append((4, 3, 1, 2))                           # the smoke goes out over the trench, and day comes down through it
    start(r)
    r.beams('log', 2.66, [(0, 2.6, 9, 'x'), (0, 6.2, 9, 'x')])
    r.beams('log', 3.9, [(0, 2.6, 9, 'x'), (0, 6.2, 9, 'x')])
    for x in (2.2, 6.8):
        for y in (2.6, 6.2):
            r.free('stub', (3.9,), x, y)
    for x in (3.2, 4.5, 5.8):
        r.free('hangpole', (3.7,), x, 4.4, 90, z=2.875 if x == 4.5 else 2.86)
        r.free('hangpole', (3.7,), x, 4.4, 90, z=4.24)
        if x != 4.5:                                       # the middle pole, over the fires, is for fish
            r.free('hides', (3.2, 4, .80, int(x)), x, 4.4, 90, z=2.88)
        r.free('hides', (3.2, 3, .95, int(x) + 9), x, 4.4, 90, z=4.26)
    r.free('firepit', (.62,), 4.5, 3.40)
    r.free('firepit', (.62,), 4.5, 5.09)
    r.fit('basin', (1.4, .9, .7), 8, 2, 'e', dx=1, out=.5)
    r.free('counter', (1.4,), 3.95, 1.42, -90, face='jade', ends=1, wash='chalk')       # by the door, its face to whoever comes in
    r.use('sell', 2.2, .3, 3.1, 1.5, 'w', fill=0, who='buyers', id='before-counter')
    r.use('store', .1, 4.4, 1, 6.2, 'e', who='the hunters', id='salt-and-barrels')
    r.use('work', 6.9, 3.4, 7.8, 5.6, 'w', fill=0, who='hide workers', id='turning-side')
    r.use('store', 7.9, 5.6, 8.9, 7.4, 'w', who='the hunters', id='cured-stock')
    eye(r, 'door', 3.6, .6, 5, 6, tz=1.6)
    eye(r, 'up', .8, 7.3, 6, 2, tz=2.5)
    eye(r, 'counter', 7.6, 3.3, 3.4, .5, tz=1.3)
    return r


@room
def CartStore():
    """The caravan's tack room. Harness hangs on peg rails between two hewn posts and spare wheels lean in a stone recess; the
    floor is rutted from the yard."""
    r = new('CartStore', box(8, 5), dict(A=Z('tack', 'plank', 3.05)))
    start(r)
    r.beams('log', 2.75, [(0, 2.5, 8, 'x')])
    r.free('stub', (2.75,), 2.3, 2.5)
    r.free('stub', (2.75,), 5.7, 2.5)
    r.use('store', 2.4, 4, 5.4, 4.9, 's', who='the caravan owners', id='tack-chests')
    r.use('store', 6.4, .1, 7.8, 1.2, 'w', who='the caravan owners', id='spare-wheels')
    r.use('work', 3, 1.0, 5, 2.2, 's', h=.2, fill=0, who='carters', id='clear-floor')
    eye(r, 'door', 4, .5, 1.6, 4.2)
    eye(r, 'back', 4.9, .6, 7.7, 4.4)
    return r


@room
def Wheelwright():
    """One small bright shop, a window to every bench. A stone counter meets whoever comes in, with bows and shields for sale; behind it a
    wheel stands half spoked and the wheelwright walks round it."""
    r = new('Wheelwright', box(6, 4), dict(A=Z('lined', 'plank', 3.05)))
    start(r)
    r.free('spoking', (.46,), 2.45, 2.25, 0)                # the wheel being made
    r.fit('bench', (2,), 0, 3, 'n', d=.62, h=.84, dx=.0)
    r.fit('bench', (1.5,), 3, 0, 's', d=.42, h=.56, dx=.64)            # under the window: bows and shields for sale
    r.use('work', 1.1, .3, 3.2, 1.3, 'n', h=.2, fill=0, who='the wheelwright', id='axle-side')
    r.berth(3, 3, 'n', .55, 'the wheelwright')
    r.free('counter', (1.5,), 3.45, .02, 90, face='stripes', ends=2)      # a buyer comes in on its east side; the shop is behind it
    r.use('sell', 4.2, .5, 4.9, 1.9, 'e', fill=0, who='buyers', id='before-counter')
    r.use('craft', .1, .9, .9, 1.9, 'e', h=1., who='the wheelwright', id='shaving-horse')
    r.bare(2, 3, 'n', 1, 'spokeshaves')
    eye(r, 'door', 5.4, .5, 1, 3.2)
    eye(r, 'wheels', .6, 3.3, 5.4, .9)
    eye(r, 'tools', 5.3, 2.4, .3, 1.8)
    return r


@room
def RaftStore():
    """The raft-master's store, tall and narrow. Poles and paddles stand below, with a bed under the loft for the one who calls the
    worm; a stair climbs to the raft-master's own bed among the ropes, open to the store and with a window over the cart pass."""
    r = new('RaftStore', '''
AAAA
AAAA
AAVV
VVVV
VVVV
VVVV
''', dict(A=Z('store:2.97', 'plank', 2.42), V=Z('store:2.97', None)), open=['AV'])
    u = new('RaftStore', '''
AAAA
AAAA
AAVV
VVVV
VVVV
VVVV
''', dict(A=Z('store:3.2', 'pole', 3.05, floor='boards'), V=Z('store:3.2', 'pole', 3.05, floor=None)), open=['AV'])
    start(r)
    u.mark(3, 5, 'n', 'light', 'slot', w=.6, z0=1.2, h=.9)
    u.mark(0, 1, 'w', 'light', 'slot', w=.6, z0=1.2, h=.9)
    u.shell()
    r.free('fascia', (2,), 0, 3, 0, z=0, z0=2.36, z1=2.97, m='fret')
    r.free('fascia', (1,), 2, 3, 90, z=0, z0=2.36, z1=2.97, m='fret')
    for n, x, y, a in ((4, 4, 0, 180), (3, 0, 0, 90), (4, 4, 4, 270)):
        r.free('course', (n,), x, y, a, z=2.97)
    s = r.free('steps', (2.97, 1.3), 2.53, 4, 0, z=2.97, tread=.235, rise=.2286)
    r.free('stairwall', (round(s.run, 3), 2.97), 2.18, 4, 0, z=2.97, foot=.7)
    u.free('parapet', (2,), 0, 3.2, 0)
    r.free('paddles', (3,), 2.17, 3.42, -90, z=-.18)          # the first thing seen, on the stair's wall
    u.berth(0, 3, 'w', .6, 'the raft-master')
    u.use('store', 1.3, 5.2, 2.3, 5.9, 's', who='the raft-master', id='rope-coils')
    eye(u, 'loft', 3.7, 5.7, .3, 3.6, tz=.9)
    r.stack(u, z=2.97)
    r.berth(0, 5, 'n', .05, 'the one who calls the worm')
    r.use('store', .1, 1.9, .9, 3.5, 'e', who='the raft-master', id='poles-and-paddles')
    eye(r, 'door', .7, 1.4, 3.2, 5, tz=1.7)
    eye(r, 'corner', 2.1, .8, .7, 5.4, tz=1.1)
    return r


@room
def CarversYard():
    """The carvers' lockable stock bay behind the open yard. Stone shelves on three sides, everything in reach of one lamp, and room
    for two people to argue over a price."""
    r = new('CarversYard', box(4, 5), dict(A=Z('hall:3.2', 'slab', 3.05)))
    r.zones['A']['wall'] = 'watch'
    r.mark(0, 1, 'w', 'niche', 'shelf', n=2)
    r.mark(0, 3, 'w', 'niche', 'lamp')
    start(r)
    r.fit('counter', (2,), 2, 0, 's', dx=.4, face='meander', wash='ochre')
    r.fit('sconce', (), 2, 0, 's', dx=.3, up=1.95)
    r.use('store', .1, 3.6, 1, 4.9, 's', who='the carver family', id='sealed-chest')
    r.use('sell', 1.2, 1.6, 2.8, 3.4, 'e', h=.2, fill=0, who='the carver family', id='clear-floor')
    eye(r, 'door', 3.5, .9, .8, 3.6, lens=16)
    eye(r, 'counter', 3.3, 4.4, .6, .6, lens=16)
    return r


@room
def CaravanHouse():
    """The caravan owners' house. The ledger stands on a raised stone desk facing the door; families of the guards eat at the long
    hearth behind; the owners sleep above, and a dead guard's family has the small room beside them."""
    r = new('CaravanHouse', box(9, 6), dict(A=Z('inn', 'plank', 3.05)))
    u = new('CaravanHouse', '''
BBBBCCCC
BBBBCCCC
BBBBCCCC
BBBBBBBB
BBBBBBBB
''', dict(B=Z('caravan', 'pole', 2.8), C=Z('caravan', 'pole', 2.8)))
    r.zones['A']['wall'] = 'caravan'
    r.flight(u, 4, 0, 4, 2, 'w', open='r', tread=.235, cut='lamp')
    start(r)
    r.free('stub', (2.72,), 4.5, 3.2)
    r.beams('log', 2.72, [(0, 3.2, 9, 'x')])
    r.free('counter', (2,), 2.3, 3.35, 0, face='stripes', wash='rose')
    r.fit('oven', (1.5,), 5, 5, 'n', dx=.5)
    r.fit('bench', (2,), 7, 5, 'n', dx=0)
    r.use('write', 2.5, 4.3, 4.1, 5.1, 'n', fill=0, who='the owners', id='ledger-desk')
    r.use('store', .1, 1, 1, 2.3, 'e', who='the owners', id='strongbox')
    r.use('eat', 6.8, 3.3, 8.4, 4.2, 'n', h=.8, who='guards’ families', id='long-table')
    r.bare(0, 3, 'w', 1, 'route cords')
    r.free('bales', (5, 0), .03, 2.45, 90)                 # the next caravan's goods, under the route cords, where whoever comes in sees them
    r.put('sconce', (), 3.35, 6, 1.95, TURN['n'])          # the ledger is read after dark, and the goods are watched
    r.put('sconce', (), 0, 1.0, 1.95, TURN['w'])           # by the door
    u.mark(3, 3, 'e', 'opening', n=2, w=1.22, h=2.2)
    above(u)
    u.berth(0, 2, 'w', .65, 'an owner')
    u.berth(0, 0, 'w', .15, 'an owner')
    u.berth(4, 4, 'n', .25, 'a dead guard’s widow')
    u.berth(7, 4, 'e', .55, 'the widow’s child')
    u.use('sit', 4.9, 2.4, 6.4, 3.7, 'n', h=.4, fill=0, who='the bereaved', id='mourning-room')
    eye(u, 'upper', 3.5, .7, .4, 4.6)
    r.stack(u)
    eye(r, 'door', 3.2, .7, 2.2, 5.6, tz=1.1)
    eye(r, 'hearth', 2.7, 5.05, 7.8, 2.9)
    return r


@room
def QuayHouse():
    """The lodging house over the quay. Two halls under one ridge of painted beams: a service counter and great hearth on the hill
    side, long tables by the lattice windows. Up the stone stair the keeper sleeps behind a reed wall on the landing, a visitor's room
    looks on the street, and the buyers from Thorn hold the long room that crosses the water stair."""
    r = new('QuayHouse', box(10, 7), dict(A=Z('inn', 'plank', 3.05)))
    u = new('QuayHouse', '''
....CCCC
....CCCC
....CCCC
....CCCC
....CCCC
WWWWWWWW
WWWWWWEE
WWWWWEEE
WWWWWEEE
WWWWDDDD
WWWWDDDD
WWWWDDDD
'''.replace('.', ' '), dict(C=Z('lined', 'mat', 2.7), D=Z('quay', 'pole', 2.8), W=Z('quay', 'pole', 2.8), E=Z('quay', 'pole', 2.8)))
    r.mark(6, 6, 'n', 'niche', 'shelf', n=2)
    r.flight(u, 0, 1, 2, 4, 'n', open='r', tread=.235, cut='shelf')
    start(r)
    r.beams('stone', 2.62, [(2, 3.5, 8, 'x')], 'wave')
    r.free('pier', (2.62,), 5.4, 3.5, 0, w=.6, panel='serpent')
    r.free('counter', (3,), 5.2, 5.35, 0, face='scales')
    r.fit('oven', (1.7,), 3, 6, 'n', dx=.6)
    r.free('hangpole', (2.4, 5), 6.6, 4.6, z=2.3)
    r.free('lantern', (.8,), 7.6, 1.6, z=2.2)          # over the long table
    r.fit('bench', (3,), 7, 0, 's', dx=-.6)
    r.fit('bench', (3,), 9, 3, 'e', dx=0)
    r.use('sell', 5.4, 5.5, 8, 6.4, 's', fill=0, who='the innkeeper', id='behind-counter')
    r.use('eat', 6.6, 1.0, 8.6, 2.2, 'n', h=.8, who='guests', id='table-south')
    r.use('store', 9, 4.4, 9.9, 6, 'w', who='the innkeeper', id='barrels')
    r.use('cook', 3.3, 4.5, 5.0, 5.3, 'n', fill=0, who='the innkeeper and guests', id='hearth-pot')
    r.bare(9, 6, 'e', 1, 'smoked fish')
    u.mark(4, 6, 'n', 'opening', n=2, w=1.22, h=2.2, kind='arch')
    u.mark(7, 9, 'e', 'light', w=.8, z0=1.4, h=1.1)    # the crossing room's own two, by `links`
    u.mark(4, 9, 'w', 'light', w=.8, z0=1.4, h=1.1)
    u.mark(3, 2, 'e', 'opening', n=2, w=1.22, h=2.2)
    u.mark(4, 4, 'e', 'opening', n=2, w=1.22, h=2.2)
    above(u)
    u.berth(5, 11, 'n', .4, 'a buyer from Thorn')
    u.berth(7, 9, 'e', -.35, 'a buyer from Thorn')
    u.berth(6, 0, 's', -.85, 'the renter')
    u.berth(7, 5, 'e', .5, 'the innkeeper')
    u.use('store', 4.1, 8.9, 5, 10.2, 'e', who='the buyers from Thorn', id='sample-chests')
    u.use('store', 6.4, 2.05, 7.7, 2.75, 's', who='the renter', id='rental-chest')
    u.use('sit', 3.0, 5.4, 4.5, 6.4, 'w', h=.6, fill=0, who='guests', id='landing-seat')
    u.use('store', 5.2, 3.1, 6.2, 3.8, 'n', who='the innkeeper', id='keeper-chest')
    eye(u, 'thorn', 4.6, 7.5, 7.2, 11.6)
    eye(u, 'rent', 4.4, 2.6, 7.6, .4)
    eye(u, 'keeper', 5.35, 3.35, 7.7, 5.4)
    eye(u, 'landing', 2.6, 3.4, 7.6, 6.2)
    r.stack(u)
    eye(r, 'door', 4.2, .6, 6.6, 6)
    eye(r, 'tables', 3.4, 5, 9, 1)
    return r


# ------------------------------------------------------------------ the lower market

@room
def SapSeller():
    """The sap-seller's shop, still room and home in one long house. Herbs dry on poles over a stone counter with the light behind
    the buyer; the still room keeps its fire; the family sleeps at the far end behind reeds."""
    r = new('SapSeller', '''
AAAAAAAA
AAAAAAAA
AAAAAAAA
AAAAAAAA
AAAAAAAA
BBBBBBBB
BBBBBBBB
BBBBBBBB
CCCCCCCC
CCCCCCCC
CCCCCCCC
''', dict(A=Z('lined', 'plank', 3.05), B=Z('work', 'plank', 3.05), C=Z('home', 'pole', 3.0)))
    r.mark(4, 5, 'n', 'opening', n=2)
    r.mark(2, 2, 'n', 'opening', n=2, w=1.22, h=2.2)
    r.mark(7, 8, 'e', 'niche', 'shelf', n=2)
    start(r)
    r.beams('log', 2.75, [(0, 8.4, 8, 'x')])
    r.free('counter', (3,), 1.0, 8.6, 0)
    r.free('hangpole', (2.8,), 2.5, 8.26, 0, z=2.35)       # over the counter
    r.free('hangpole', (2.8,), 1.8, 5.62, 0, z=2.35)       # over the still room's ledge
    r.fit('oven', (1.3,), 7, 4, 'e', dx=.5)
    r.fit('bench', (3,), 0, 5, 'n', d=.98, h=.84, dx=.3)
    r.berth(5, 0, 's', -.3)
    r.berth(2, 0, 's', .6)
    r.free('screen', (1,), 3.8, .1, 90)
    r.use('sell', 1.1, 8.85 - 2.0, 3.8, 7.7, 'n', fill=0, who='the sap-seller', id='behind-counter')
    r.use('craft', 3.6, 3.2, 5.0, 4.0, 'n', h=1.3, who='the sap-seller', id='alchemy-bench')
    r.use('store', .1, 1.7, 1.3, 2.7, 'e', who='the household', id='household-goods')
    r.use('eat', 6.2, .5, 7.7, 1.6, 'w', h=.8, who='the household', id='table')
    r.bare(7, 5, 'e', 1, 'resin strings')
    eye(r, 'door', 6.8, 10.4, 2.4, 7)
    eye(r, 'still', 4.9, 5.2, .5, 3.9)
    eye(r, 'home', .6, 2.5, 7.4, .8)
    return r


@room
def ApothecaryStores():
    """Where the resin is drained and the jars are thrown. A long stone draining board falls to a gutter, a clay pit stands wet in the
    corner, and jars fill every ledge."""
    r = new('ApothecaryStores', box(8, 5), dict(A=Z('work', 'pole', 3.05)))
    r.mark(6, 0, 's', 'niche', 'shelf', n=2)
    start(r)
    r.fit('basin', (1.3, 1.0, .5), 7, 1, 'e', dx=.7, out=.55)
    r.free('counter', (3,), 1.1, 2.3, 0, face='jade', wash='sea')
    r.free('drain', (5,), 1, 2.6)
    r.use('craft', 5.2, 1.2, 6.2, 2.2, 'w', h=.8, who='the potter', id='wheel')
    r.use('work', 1.2, .25, 3.8, 1.4, 'n', fill=0, who='herbalists', id='draining-board')
    r.use('store', .1, 3.6, 1.6, 4.8, 'e', who='the household', id='jars')
    r.bare(0, 2, 'w', 1, 'sieves')
    eye(r, 'door', 3.9, 4.5, 6, .4)
    eye(r, 'board', 7.3, 4, 1, 1)
    return r


@room
def FruitReturn():
    """The fruit seller's cool store round the market bend. Thick half walls break it into three bins, slab shelves hold the soft
    fruit, and a drain runs the length so the floor can be sluiced each dusk."""
    r = new('FruitReturn', box(11, 4), dict(A=Z('store', 'slab', 3.05)))
    r.zones['A']['wall'] = 'store'
    start(r)
    r.free('drain', (10,), .4, 2.35)
    for x in (3.0, 6.0):
        r.free('parapet', (2,), x, .05, 90, h=1.15)
    r.fit('bench', (6,), 1, 3, 'n', d=.55, h=.84)
    r.use('store', .2, .1, 2.7, 1.1, 'n', h=1., who='the fruit seller', id='bin-hard-fruit')
    r.use('store', 3.4, .1, 5.7, 1.1, 'n', h=1., who='the fruit seller', id='bin-roots')
    r.use('store', 6.4, .1, 8.6, 1.1, 'n', h=1., who='the fruit seller', id='bin-greens')
    r.use('work', 9, .8, 10.6, 2.2, 'w', h=.2, fill=0, who='the fruit seller', id='sorting-floor')
    eye(r, 'door', 10.1, 3.4, 3, 1.2)
    eye(r, 'bins', .6, 2.8, 10, .8)
    eye(r, 'sorting', 5.0, 2.7, 10.6, .7)
    return r


@room
def CarversHomes():
    """Two carver households under one roof with a stone wall between them and a hatchway they seldom shut. Each has its hearth on
    the shared wall and its beds along the bank; the eastern house keeps the better mouldings."""
    r = new('CarversHomes', '''
AAAAAAAAAAAAAAA
AAAAAAAAAAAAAAA
AAAAAAAAAAAAAAA
AAAAAAAAAAAAAAA
AAAAAAAAAAAAAAA
CCCCCCCDDDDDDDD
CCCCCCCDDDDDDDD
CCCCCCCDDDDDDDD
'''.replace('AAAAAAAAAAAAAAA', 'AAAAAAABBBBBBBB'), dict(A=Z('home', 'pole', 3.0), B=Z('elder', 'plank', 3.05), C=Z('home', 'mat', 2.7), D=Z('elder', 'pole', 2.9)))
    r.mark(6, 7, 'e', 'opening', n=2, w=1.22, h=2.2)
    r.mark(4, 2, 'n', 'opening', n=2)
    r.mark(8, 2, 'n', 'opening', n=2, kind='arch')
    start(r)
    r.free('oven', (1.3,), 6.82, 4.2, -90)
    r.free('oven', (1.3,), 7.18, 4.2, 90)
    r.beams('log', 2.72, [(0, 5.4, 7, 'x')])
    r.beams('stone', 2.62, [(7, 5.4, 8, 'x')], 'glyph')
    r.free('pier', (2.62,), 11, 5.4, 0, w=.56, panel='maze')
    r.free('stub', (2.72,), 3, 5.4)
    r.berth(1, 0, 's', -.7)
    r.berth(5, 0, 's', -.5)
    r.berth(9, 0, 's', .0)
    r.berth(13, 0, 's', -.6)
    r.free('screen', (1,), 11, .1, 90)
    r.fit('bench', (3,), 0, 3, 'w', dx=0)
    r.use('eat', 1.4, 3.6, 3, 4.6, 'e', h=.8, who='the western household', id='table-west')
    r.use('eat', 11.6, 3.4, 13.4, 4.5, 'w', h=.8, who='the eastern household', id='table-east')
    r.use('work', 4.4, 6.8, 5.5, 7.8, 's', h=1., who='a carver', id='evening-bench-west')
    r.use('store', 13.9, 5.6, 14.9, 7, 'w', who='the eastern household', id='stores-east')
    r.use('store', .1, 6.3, 1, 7.6, 'e', who='the western household', id='stores-west')
    r.bare(14, 3, 'e', 1, 'pattern stones')
    eye(r, 'west', 3.6, 7.3, 5, 1.8)
    eye(r, 'east', 12, 7.3, 8, 2.4)
    eye(r, 'bench', 4.6, 5.6, .5, 3.6)
    return r


@room
def MarketHomes():
    """Two stallkeeper families share a light well. Rain falls into a stone cistern between their doors, ferns grow where it
    splashes, and each family's rooms turn their backs on the market's noise."""
    r = new('MarketHomes', '''
AAAAAAWWWWBBBBBB
AAAAAAWWWWBBBBBB
AAAAAAWWWWBBBBBB
AAAAAAWWWWBBBBBB
AAAAAAWWWWBBBBBB
AAAAAAWWWWBBBBBB
''', dict(A=Z('home', 'pole', 3.0), B=Z('lined', 'pole', 3.0), W=Z('watch', 'slab', 3.05)))
    r.holes = [(7, 2, 2, 2)]
    r.mark(5, 4, 'e', 'opening', n=2)
    r.mark(9, 4, 'e', 'opening', n=2)
    start(r)
    r.free('basin', (1.75, 1.75, .56), 8, 3)
    r.fit('oven', (1.3,), 5, 1, 'e', dx=.6, out=.17)
    r.fit('oven', (1.3,), 10, 1, 'w', dx=-.6, out=.17)
    r.berth(0, 1, 'w', -.9)
    r.berth(15, 5, 'e', .3)
    r.free('screen', (2,), 2.4, .1, 90)
    r.fit('bench', (2,), 7, 5, 'n', dx=0)
    r.fit('bench', (2,), 8, 0, 's', dx=0)
    r.use('eat', 1.6, 3.4, 3.4, 4.4, 'e', h=.8, who='the western family', id='table-west')
    r.use('eat', 12.4, 2.4, 13.8, 3.8, 'w', h=.8, who='the eastern family', id='table-east')
    r.use('sleep', 13.5, .1, 15.85, 1.15, 'n', h=.6, who='children', id='children-east')
    r.use('store', .1, 5, 1, 5.9, 's', who='the western family', id='stock-west')
    r.use('store', 10.2, 2.4, 10.9, 3.6, 'e', who='the eastern family', id='stock-east')
    r.bare(0, 3, 'w', 1, 'market aprons')
    eye(r, 'west', 4.4, 5.3, 2, .8)
    eye(r, 'well', 6.4, 5.4, 9.4, .4)
    eye(r, 'east', 11, 5, 15, 1)
    return r


@room
def LowWatch():
    """The Thorn gate's watch. A plain square room round a covered cistern, a stone bed each for the two who have the night,
    one by the cistern and one by the gate lamp."""
    r = new('LowWatch', box(6, 6), dict(A=Z('watch', 'slab', 3.05)))
    r.mark(5, 2, 'e', 'niche', 'lamp')
    start(r)
    r.free('basin', (1.7, 1.4, .66), 3.9, 4.6)
    r.berth(5, 1, 'e', -.4)
    r.berth(1, 5, 'n', -.9)
    r.use('eat', 2.2, 1.3, 3.4, 2.3, 'w', h=.8, who='the watch', id='dice-table')
    r.use('guard', .1, .1, 1, .9, 'n', h=1.4, who='the watch', id='spears')
    r.bare(0, 1, 'w', 1, 'orders')
    eye(r, 'door', 4.6, 3.4, .8, .3)
    return r


# ------------------------------------------------------------------ the pyramid

@room
def Xanmeer():
    """The elders' council under the pyramid. Painted beams on carved piers stand round a sunken debating floor open to a square of
    sky. In the corner a stair goes down past lamps to the older foundations, and there a sealed door hides the masons' cut."""
    r = new('Xanmeer', '''
AAAAAAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAAAAAA
AAAAAABBBBBBBBBBBAAAAAAA
AAAAAABBBBBBBBBBBAAAAAAA
AAAAAABBBBBBBBBBBAAAAAAA
AAAAAABBBBBBBBBBBAAAAAAA
AAAAAABBBBBBBBBBBAAAAAAA
AAAAAABBBBBBBBBBBAAAAAAA
AAAAAABBBBBBBBBBBAAAAAAA
AAAAAABBBBBBBBBBBAAAAAAA
AAAAAAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAAAAAA
''', dict(A=Z('civic', 'slab', 4.06), B=Z('civic', 'slab', 4.06, z=-.92, bench=1)), open=['AB'])
    for j in (3.5, 12.5):
        for i in (5.5, 11.5, 17.5):
            r.free('pier', (3.42,), i, j, 0 if j < 8 else 180, z=0)
    r.beams('stone', 3.42, [(0, 3.5, 24, 'x'), (0, 12.5, 24, 'x')], 'eye')
    r.beams('stone', 3.42, [(5.5, 0, 16, 'y'), (11.5, 0, 16, 'y'), (17.5, 0, 16, 'y')], 'eye')
    r.holes = [(7, 7, 3, 2), (13, 7, 3, 2)]
    r.mark(23, 8, 'e', 'door', n=2, w=1.56, h=3.0)
    for i in (2, 8, 14, 20):
        r.mark(i, 15, 'n', 'light', w=.7, z0=1.55, h=.95)
        r.mark(i, 0, 's', 'light', w=.7, z0=1.55, h=.95)
    for i in (5, 11, 17):
        r.mark(i, 15, 'n', 'niche', 'lamp')
    r.mark(0, 4, 'w', 'niche', 'lamp')
    low = foundations(r)
    r.shell()
    for x, y, d in ((17, 8, -90), (6, 8, 90)):
        r.free('steps', (.92, 2.2), x + (0 if d == -90 else 0), y + (1.2 if d == -90 else -1.2), d, z=0)
    for i, j in ((4.3, 3.5), (18.7, 3.5), (4.3, 12.5), (18.7, 12.5)):
        r.free('plinth', (), i, j)
    r.free('plinth', (.95, .8), 2.4, 8)
    r.free('firepit', (.62,), 11.5, 10.4, z=-.92)
    # The seats of the four quarters: each side of the floor keeps its own cloths and pads, and its staff stands at the corner it speaks from.
    for k, (x, y, d) in enumerate(((7.6, 12, 0), (9.0, 12, 0), (14.2, 12, 0), (8.4, 4, 180), (14.6, 4, 180), (6, 6.0, 90), (6, 10.4, 90), (17, 5.6, -90), (17, 10.6, -90))):
        r.free('drape', (.9 + .1 * (k % 3), 'blanket-' + 'ab'[(k // 2) % 2], k), x, y, d, z=0)
    for k, (x, y) in enumerate(((10.3, 11.74), (11.1, 11.76), (12.6, 11.73), (15.5, 11.75), (7.0, 4.26), (10.4, 4.25), (12.2, 4.27), (6.26, 7.4), (6.25, 11.2), (16.74, 11.4), (16.75, 6.7))):
        r.free('pad', (.22 + .01 * (k % 3), k), x, y, 37 * k, z=-.4595)
    for k, (x, y, d) in enumerate(((17.9, 5.2, 90), (17.9, 10.9, 90), (5.1, 5.2, -90), (5.1, 10.9, -90))):
        r.free('standard', (k,), x, y, d, z=0)
    r.use('speak', 10, 6.4, 13, 9.6, 's', h=.2, fill=0, who='whoever holds the oath stone', id='debating-floor')
    r.use('sit', 1.0, 6.6, 1.9, 9.4, 'e', h=1., who='the elders', id='elders-dais')
    r.use('petition', 18.6, 7, 20.6, 9, 'e', h=.2, fill=0, who='petitioners', id='petition-stand')
    r.bare(0, 7, 'w', 2, 'council banner')
    q = B['Xanmeer']['doors'][0]
    r.doors = [dict(id=q['id'], hinge=q['hinge'], at=[23, 8, 'e'], wall='E', centre=q['centre'], yaw=q['yaw'], leaves=2)]
    r.stack(low, -4, 1, z=-DOWN)
    # The masons' cut once the elders have it closed: fitted stone in the broken wall, the sawn block and the spoil gone.
    r.other = dict(id='masons-cut', now='open', gone=('Block', 'Heap'), put=[r.make('cutfill', (4,), 13 - 4, 6 + 1, -DOWN)])
    r.gates = [dict(id='masons-gate', model=r.gate, note='A slab that swings on a pin at its south edge, hung in its own frame. The door row has it shut, and it locks. The pictures show it open.')]
    eye(r, 'door', 22.4, 8, 6, 8)
    eye(r, 'pier', 18.6, 7.2, 17.4, 3.9, tz=1.5)
    eye(r, 'well', 9.6, 12.9, 2, 14.6, tz=.3)
    eye(r, 'floor', 7.2, 5, 17, 13, tz=1.9)
    eye(r, 'study', 3.6, 6.4, 16, 10.8, z=1.5, tz=1.5)
    return r


DOWN = round(24 * .2286, 3)                            # floor of the foundations under the council's


def foundations(up):
    """The older stone under the hill. Fat dark piers hold the council's floor up. A slab on a pin shuts off the masons' cut, where
    fresh rock, a row of Velothi seats and a broken wall of ivory stone meet."""
    r = new('Foundations', '''
FFFFFFFFFFFMMMMMMM..
FFFFFFFFFFFMMMMMMMM.
FFFFFFFFFFFMMMMMMMMM
FFFFFFFFFFFMMMMMMMMM
FFFFFFFFFFFMMMMMMMMM
FFFFFFFFFFFMMMMMMMMM
FFFFFFFFFFFMMMMMMMMM
FFFFFFFFFFFMMMMMMMM.
...........MMMMMMMM.
............IIIIII..
............IIIIII..
............IIIIII..
............IIIIII..
............IIIIII..
............IIIIII..
'''.replace('.', ' '), dict(F=Z('old', 'old', 3.9, floor='old'), M=Z('cut', 'rock', 4.1, floor='old'), I=dict(wall='ivory', floor='pale')))
    r.skip |= {(i, 0, 's') for i in range(12, 18)} | {(i, j, d) for j in range(6) for i, d in ((12, 'w'), (17, 'e'))}
    r.mark(10, 10, 'e', 'opening', n=2, w=1.5, h=2.5, kind='arch')
    r.mark(13, 5, 'n', 'breach', n=4)
    for j in (9, 12):
        r.mark(0, j, 'w', 'niche', 'lamp')
    r.flight(up, 4, 13, 7, 2, 'e', dx=4, dy=-1, rise=DOWN, open='r')
    r.shell()
    for i in (3.6, 7.6):
        r.free('oldpier', (3.24,), i, 9.6, 0, panel='serpent')
        r.free('oldbeam', ('stone', 6, 'eye'), i, 7, 90, z=3.24)
    r.free('oldbeam', ('stone', 11, 'eye'), 0, 9.6, 0, z=3.24)
    r.fit('oldbench', (3,), 8, 7, 's', dx=-2.5)
    r.free('oldbowl', (), 9.9, 11.9)
    r.free('oldplinth', (.95, .8), 9.9, 7.9)
    r.free('oldbowl', (), 11.95, 13.9)
    r.free('oldbowl', (), 12.1, 6.9)
    r.free('oldplinth', (.95, .8), 5.6, 7.7)
    face, jamb = 11 + .32 / U, 10 - .75 / U                 # the slab hangs on the cut's side of the arch, its pin at the south jamb
    r.free('gateframe', (1.5, 2.5), face, jamb, 90)
    leaf = r.free('gateleaf', (1.54, 2.5), face + .235 / U, jamb - .02 / U, -6)
    r.gate = up.gate = leaf.key
    # The cut: three Velothi seats on the north wall, the sawn block on its chocks, the spoil under the breach.
    for i in (13.8, 16.0):
        r.free('arch', (1.35, 2.35), i, 14.72)
    r.free('block', (1.9, 1.4, 1.5), 18.3, 9.2, 74)
    r.free('rubbleheap', (2.2, 1.5, .7), 18.4, 7.4, 10)
    r.free('rubbleheap', (1.3, .9, .4, 2), 17.2, 6.75, 40)
    # The ivory hall behind the broken wall.
    r.free('pointvault', (6, 6), 12, 0)
    r.free('pointend', (6,), 18, .02, 180, z=0)
    for y in (.35, 2.6, 4.7):
        r.free('arch', (6 * U - .78, 3.7, .34, 'ivory'), 15, y, back=0)
    r.free('coldstone', (), 15, 1.6)
    r.use('store', .1, 10.2, 1.1, 11.8, 'e', who='the elders', id='old-records')
    r.use('work', 15.6, 8.6, 17.2, 10, 'e', fill=0, who='the masons', id='stone-dressing')
    r.use('pray', 14.2, 2.3, 15.8, 3.5, 's', h=.2, fill=0, who='nobody living', id='ivory-floor')
    r.bare(6, 7, 's', 2, 'survey marks')
    r.hist = [dict(id='cut-root', role='hist', position=[round(18.7 * U, 3), round(12.2 * U, 3), 0, 0], extent=[1.4, 2.0, 3.2])]
    eye(r, 'foundations', 1.2, 12.4, 9, 8)
    eye(r, 'gate', 7.6, 10.9, 12.5, 9.8, tz=1.4)
    eye(r, 'cut', 12.0, 12.6, 17.2, 6.4, tz=1.5)
    eye(r, 'seats', 16.6, 10.2, 13.2, 14.8, tz=1.4)
    eye(r, 'ivory', 15.6, 6.6, 14.8, 0, tz=1.9)
    return r

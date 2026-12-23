"""Every room of Tsonac as a drawn plan. Maps are north up, one letter a cell of 64 units (0.914 m)."""
from . import kit
from roomcell.plan import Room
from roomcell.mesh import U

ROOMS = {}


def room(fn):
    ROOMS[fn.__name__] = fn
    return fn


def new(name, text, zones, **k):
    return Room(name, kit.MAKERS, text, zones, **k)


def eye(r, name, x, y, tx, ty, *, z=1.62, tz=1.3, lens=19, floor=None):
    b = r.level(x, y) if floor is None else floor
    r.meta['views'][name] = ([x * U, y * U, b + z], [tx * U, ty * U, b + tz], lens)


def lamps(r):
    """A bronze bowl on every lamp ledge."""
    for k in list(r.sockets()):
        if k['role'] == 'lamp':
            x, y, z = k['at']
            r.put('bowl', (), x / U, y / U, z)


@room
def Council():
    """The elders' hall behind the pyramid's door: piers and painted beams round a sunken debating floor, stairs down in the corner."""
    r = new('Council', '''
AAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAA
AAAAABBBBBBBBAAAAAAA
AAAAABBBBBBBBAAAAAAA
AAAAABBBBBBBBAAAAAAA
AAAAABBBBBBBBAAAAAAA
AAAAABBBBBBBBAAAAAAA
AAAAABBBBBBBBAAAAAAA
AAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAA
''', dict(A=dict(wall='civic', floor='flags', ceil=('slab', 4.06)), B=dict(wall='civic', floor='flags', z=-.92, bench=1, ceil=('slab', 4.06))), open=['AB'])
    for j in (3, 9):
        for i in (4, 9, 14):
            r.free('pier', (3.42,), i + .5, j + (-.5 if j == 3 else .5), 0 if j == 3 else 180, z=0)
    r.beams('stone', 3.42, [(0, 2.5, 20, 'x'), (0, 9.5, 20, 'x')], 'eye')
    r.beams('stone', 3.42, [(4.5, 0, 12, 'y'), (9.5, 0, 12, 'y'), (14.5, 0, 12, 'y')], 'eye')
    r.holes = [(7, 5, 3, 2)]
    r.mark(19, 6, 'e', 'door', n=2)
    for i in (1, 6, 11, 16):
        r.mark(i, 11, 'n', 'light', w=.6, z0=1.6, h=.9)
    for i in (3, 8, 13, 18):
        r.mark(i, 0, 's', 'niche', 'lamp')
    r.shell()
    for i, j in ((3, 2), (3, 9.8), (15.7, 2.2), (15.7, 9.8)):
        r.free('plinth', (), i, j)
    lamps(r)
    eye(r, 'door', 18.2, 6, 5, 6)
    eye(r, 'floor', 7, 4.2, 14, 9.5, tz=2.2)
    return r


@room
def SapSeller():
    """Shop, still room and home. Timber lined shop front; the household behind sleeps under a reed ceiling."""
    r = new('SapSeller', '''
CCCCCAAAAAAA
CCCCCAAAAAAA
CCCCCAAAAAAA
CCCCCAAAAAAA
BBBBBAAAAAAA
BBBBBAAAAAAA
BBBBBAAAAAAA
''', dict(A=dict(wall='lined', floor='flags', ceil=('plank', 3.0)), B=dict(wall='home', floor='flags', ceil=('pole', 3.0)), C=dict(wall='home', floor='flags', ceil=('pole', 3.0))))
    r.mark(11, 4, 'e', 'door', n=2)
    r.mark(8, 0, 's', 'light', w=.9, z0=1.3, h=.9, n=2)
    r.mark(9, 6, 'n', 'niche', 'shelf', n=2)
    r.mark(6, 6, 'n', 'niche', 'shelf', n=2)
    r.mark(4, 2, 'e', 'opening', n=2)
    r.mark(1, 2, 'n', 'opening', n=2, kind='arch')
    r.mark(0, 1, 'w', 'light', 'reed', w=.7, z0=1.35, h=.8)
    r.mark(1, 6, 'n', 'niche', 'bed', n=3)
    r.mark(0, 4, 'w', 'niche', 'lamp')
    r.shell()
    r.beams('log', 2.72, [(5, 3.5, 7, 'x')])
    r.beams('log', 2.72, [(2.5, 0, 7, 'y')])
    r.free('counter', (3,), 8.2, 2.0, 90)
    r.fit('oven', (1.3,), 3, 0, 's', dx=.5)
    r.fit('rack', (2,), 6, 0, 's', dx=-.6)
    r.free('hangpole', (2.6,), 6.6, 4.2, 90, z=2.3)
    r.free('lantern', (), 9.8, 3.5, z=1.85)
    r.fit('table', (1.7, .62), 0, 0, 's', dx=0.0, out=.4) if 0 else None
    lamps(r)
    eye(r, 'door', 11.3, 3.4, 5, 3.2)
    eye(r, 'home', 4.3, 6.2, .5, 1.0)
    return r


@room
def ElderWest():
    """One elder's house: a corbel vaulted hall with the papers room behind a stepped opening."""
    r = new('ElderWest', '''
AAAAAAAAABBBB
AAAAAAAAABBBB
AAAAAAAAABBBB
AAAAAAAAABBBB
AAAAAAAAABBBB
''', dict(A=dict(wall='vaulted', floor='flags', ceil=('vault', 2.30, 'x', (1, 0))), B=dict(wall='elder', floor='flags', ceil=('pole', 3.0))))
    r.mark(5, 0, 's', 'door', n=2)
    r.mark(8, 3, 'e', 'opening', n=2, kind='arch', h=2.1)
    r.mark(12, 3, 'e', 'light', 'slot', w=.55, z0=1.5, h=.7)
    r.mark(9, 4, 'n', 'niche', 'shelf', n=2)
    r.mark(2, 0, 's', 'niche', 'lamp')
    r.mark(6, 4, 'n', 'niche', 'lamp')
    r.shell()
    r.free('firepit', (), 3.6, 2.5)
    r.fit('bench', (4,), 1, 4, 'n')
    r.fit('bunk', (2,), 12, 1, 's', dx=.1)
    lamps(r)
    eye(r, 'door', 7.6, .8, 1.2, 3.6, tz=1.5)
    return r

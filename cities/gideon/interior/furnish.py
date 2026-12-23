"""The furniture of Gideon's rooms, room by room: python cities/gideon/interior/furnish.py [ROOM...] [--see]

Writes `uses` into each room.json and the whole of furnish.json, then checks every room named (all of them with no name), four at a time. `--see` also
draws each into work/see/<Room>, with its plan. A room is a short list of groups and what is its own. A group is what comes back from room to room (a
sleeping corner, a table with its seats, a wall of stores), told who it is for. Nothing here gives a position in the room: a part is named once in
`uses`, and everything stands by a part or by another thing.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from math import cos, radians, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / 'kits/core'), str(HERE)]
from furnish import check as fc                                          # noqa: E402

ROOMS = {}


def room(fn):
    ROOMS[fn.__name__] = fn
    return fn


class Fit:
    """One room as it is furnished: its parts, its things, and who owns what stands in it."""

    def __init__(self, name, about, owner):
        self.name, self.about, self.owner, self.uses, self.things, self.free, self.side = name, about, owner, [], [], [], {}
        self.off = 0                               # how far things keep off a wall that is not flat: a hull with its ribs
        self.need = f'room-{name.lower()}'

    # ---- parts
    def use(self, name, at, size=(1.4, 1.4), side=None):
        self.uses.append(dict(use=name, at=[round(float(v), 3) for v in at], size=[round(float(v), 3) for v in size]))
        self.side[name] = side
        return name

    # ---- things
    def add(self, id, piece, role, put, why, must=False, **more):
        self.things.append(dict(id=id, piece=piece, role=role, put=put, **more, **(dict(must=True) if must else {}), why=why))
        return id

    def goods(self, id, on, kind, amount, why, owner=None, within=False):
        self.things.append(dict(id=id, role='goods', put={'in' if within else 'on': on}, goods=kind, owner=owner or self.owner, amount=amount, why=why))

    def row(self, id, part, kind, wide, why, amount='full', along='middle', height=None, owner=None):
        """A run of goods on the floor along a part's wall, or on the wall itself where a height is given."""
        put = self.by(part, along, 'hung', height=height) if height else self.by(part, along)
        self.things.append(dict(id=id, role='goods', put=put, goods=kind, wide=wide, owner=owner or self.owner, amount=amount, why=why))

    def by(self, part, along='middle', key='against', **more):
        """Its back to the wall of a part, or hung on it."""
        return {key: self.side[part], 'in': part, **({} if 'beside' in more else dict(along=along)), **(dict(off=self.off) if self.off and key == 'against' else {}), **more}

    def hang(self, id, piece, part, why, along='middle', height=1.5, role='dressing', **more):
        return self.add(id, piece, role, self.by(part, along, 'hung', height=height), why, **more)

    def store(self, id, piece, part, why, along='middle', **more):
        """A store that does not open, or a barrel or chest with an owner and contents."""
        if piece in ('store barrel', 'household chest'):
            more = dict(dict(owner=self.owner, contents='food', lock=0), **more)
            return self.add(id, piece, 'container', self.by(part, along), why, **more)
        return self.add(id, piece, 'store', self.by(part, along), why, **more)

    def beside(self, id, piece, part, other, to, why, gap=.05, **more):
        role = 'container' if piece in ('store barrel', 'household chest') else more.pop('role', 'store')
        if role == 'container':
            more = dict(dict(owner=self.owner, contents='food', lock=0), **more)
        return self.add(id, piece, role, self.by(part, beside=other, to=to, gap=gap), why, **more)

    def over(self, id, piece, part, why, where=(.5, .5), foot=None, role='dressing', **more):
        return self.add(id, piece, role, dict(over=part, where=list(where), **(dict(foot=foot) if foot else {})), why, **more)

    # ---- groups
    def bed(self, spot, who, why, id='bed', mat=None, side='front', piece='sleeping pallet', **put):
        """A bed on its reserved spot, and what bare feet meet in the morning."""
        self.add(id, piece, 'bed', dict(fills=spot, **put), why, must=True, user=who, serves=[self.need])
        if mat:
            self.add(f'{id}-mat', 'rush rug', 'dressing', dict(at=id, side=side, gap=.03), mat)

    def table(self, part, seats, meal, why, piece='small table', seat='stool', along='middle', id='table', amount='some', goods='kitchen'):
        """A table at a part's wall with a seat for each: seats = {side: (who, why)}."""
        self.add(id, piece, 'table', self.by(part, along), why, must=True, user=self.owner, serves=[self.need])
        for n, (side, (who, w)) in enumerate(seats.items()):         # 'front<' and 'front>' are the two ends of its front
            put = dict(at=id, side=side.rstrip('<>'), **({'slide': -1 if side[-1] == '<' else 1} if side[-1] in '<>' else {}))
            self.add(f'{id}-seat-{n + 1}', seat, 'seat', put, w, must=True, user=who)
        self.goods(f'{id}-things', id, goods, amount, meal)

    def chest(self, part, why, on=None, along='middle', id='chest'):
        """The household's one main chest, with what lies on its lid."""
        self.store(id, 'household chest', part, why, along, contents='household', must=True, serves=[self.need])
        if on:
            self.goods(f'{id}-top', id, 'household', 'few', on)

    def shelf(self, id, part, holds, why, kind='kitchen', amount='some', along='middle', height=1.45):
        """A shelf on the wall and what stands on it."""
        self.hang(id, 'wall shelf', part, why, along, height, 'store')
        self.goods(f'{id}-things', id, kind, amount, holds)

    def write(self):
        d = HERE / 'rooms' / self.name
        rec = json.loads((d / 'room.json').read_text())
        rec['uses'] = self.uses
        if self.name in HEARTHS:                       # docs/fire-kit.md; its light stands before the mouth
            x, y = HEARTHS[self.name]
            rec['fires'] = [dict(id='hearth', kind='hearth', at=[x, y, .15], width=.86, light=True, light_at=[round(x + .75, 2), y, .8], shadow=True, fixture='built in')]
        if self.name in FIRES:
            kind, at, width, light = FIRES[self.name]
            rec['fires'] = [dict(id=kind, kind=kind, at=list(at), width=width, light=True, light_at=list(light), shadow=True, fixture='built in')]
        # as pack.py writes it, so that only `uses` and `fires` change
        (d / 'room.json').write_text(json.dumps(rec, separators=(',', ':')).replace('},{', '},\n{').replace(',"', ',\n"', 1) + '\n')
        if self.things:
            (d / 'furnish.json').write_text(json.dumps(dict(room=self.name, about=self.about, things=self.things, left_free=self.free)))


# ---------------------------------------------------------------- the reed lodges
# Twelve sides, 6 m across, the door at the south. A side is told by the hour hand: 12 is north, across from the door, 3 is east.
def lodge(name, about, owner, **sides):
    """A lodge with the part of its life each side holds: h1='sleep', h11='stores' and so on."""
    f = Fit(name, about, owner)
    for k, part in sides.items():
        h = int(k[1:])
        part, slew, wide = part if isinstance(part, tuple) else (part, 0, 1.5)      # degrees round from the side's middle, where a fitting takes half of it
        a = radians(90 - 30 * h - slew)
        far = 1.15 if part.startswith('sleeping') else 1.75     # a side a bed fills is come to before the bed
        f.use(part, (far * cos(a), far * sin(a), 0), (wide, wide), side={11: 'n', 12: 'n', 1: 'n', 2: 'e', 3: 'e', 4: 'e', 5: 's', 7: 's', 8: 'w', 9: 'w', 10: 'w'}[h])
    return f


@room
def Lodge1():
    f = lodge('Lodge1', "A guide who lives by knowing the walks. Her route table, with the rope walks laid out on it in pebbles and cord, meets whoever comes in, her night lantern over it. "
              "The boy's tackle fills the side by the foot of her bed, his own bed is the inner one, and what little they own is kept behind the reed screen.", 'Jeela-Ruus',
              h5='eating side', h4='bed foot', h7='own things', h9="boy's tackle", h12='bed head', h3='sleeping side')
    f.use('behind the screen', (-1.95, 1.45, 0), (1, 1), 'w')
    f.use('route table', (-1.6, -.96, 0), (.8, .8))
    f.bed('first-mat', 'Jeela-Ruus', 'on the door side of the boy, to hear a stranger call')
    f.bed('second-mat', 'Paxa', 'the inner bed is the child\'s', id='bed-paxa')
    f.goods('routes', 'route table', 'tools', 'some', 'pebbles, shells and cord that stand for the walks and the lodges, moved about while she explains')
    f.over('guide-lantern', 'hanging lantern', 'route table', 'she carries it ahead of strangers after dark; it lights the table meanwhile', role='light')
    f.table('eating side', {'right': ('Jeela-Ruus', 'hers, by the door'), 'front': ('Paxa', 'his')},
            'last night\'s bowls and a heel of bread from the cookhouse', 'the light from the window falls on it', amount='few', along=.3)
    f.add('stranger-seat', 'stool', 'seat', dict(at='bed', side='front', slide=1, faces='same', gap=.1), 'kept by her bed and pulled up to either table when a stranger comes', must=True, user='a stranger')
    f.shelf('bowl-shelf', 'eating side', 'two bowls, two cups, a spare for a guest', 'over the table, out of the damp', amount='few', height=1.55)
    f.store('water', 'tall jar', "boy's tackle", 'he fills it at the landing every morning', .2)
    f.hang('lines', 'flat basket', "boy's tackle", 'his lines are wound round it to dry', .8, 1.5)
    f.chest('own things', 'by the door, where she can see who goes near it', 'his other shirt, half mended')
    f.hang('pegs', 'cloak pegs', 'own things', 'her rain cloak and his', height=1.85)
    f.store('catch-1', 'wide basket', 'bed foot', 'his catch goes to the cookhouse in it', .15)
    f.hang('star', 'woven star', 'sleeping side', 'her mother\'s weaving, over the bed', height=1.6)
    f.store('meal', 'wide jar', 'behind the screen', 'root meal, kept from the mice', 'left')
    f.beside('fish', 'lidded basket', 'behind the screen', 'meal', 'right', 'dried fish')
    f.hang('panel', 'woven panel', 'bed head', 'the one good thing in the room, seen from the door across his bed', .3, height=1.3)
    f.hang('hat', 'flat basket', 'bed foot', 'her hat for the sun', height=1.65)
    f.over('floats', 'hanging basket', 'bed foot', 'floats and rope ends the boy has collected', (.8, .6), 1.96)
    f.free.append(dict(id='crossing', at='sleeping side', why='the middle of the floor is where she walks a stranger through the route'))
    return f


@room
def Lodge2():
    f = lodge('Lodge2', "A maker of net needles, alone, who works from light to dark. The chopping block stands in the middle with his stool at it, reed bundles behind it and the finished needles "
              "on the bench by the window. Everything that is not needles is pushed against the wall.", 'Hixal',
              h5=('eating side', 3, 1.5), h4='orders', h7='own things', h1=('bone store', 9, 1.5), h11=('soaking side', -6, 1.1), h10='bed head', h9='sleeping side', h8='bed foot')
    f.use('block', (0, 0, 0), (.6, .6))
    f.use('needle bench', (2.33, .21, 0), (.6, 1.6))
    f.use('bundle rack', (.13, 2.36, 0), (2.1, .4))
    f.bed('bedroll', 'Hixal', 'the dark side of the lodge: he is asleep before the light goes')
    f.add('work-seat', 'stool', 'seat', dict(fills='needle-work'), 'he sits to the block here from eight to six', must=True, user='Hixal', serves=[f.need])
    f.goods('cutting', 'block', 'tools', 'some', 'a blade, a rasp and the needle he is cutting')
    f.goods('needles', 'needle bench', 'for sale', 'full', 'finished needles by size, bone at one end and reed at the other')
    f.goods('bundles', 'bundle rack', 'tools', 'full', 'split reed in bundles, the oldest in front')
    f.table('eating side', dict(right=('Hixal', 'his own'), **{'front': ('a buyer', 'a fisher sits here to try a needle')}), 'one bowl, one cup and three needles somebody has ordered',
            'he clears it only to eat', amount='few', along=.3)
    f.hang('patterns', 'flat basket', 'eating side', 'the first mesh he ever knotted is stretched in it', height=1.5)
    f.hang('mould', 'flat basket', 'bed head', 'a sieve for bone dust', height=1.3)
    f.chest('own things', 'by the door, where he can see it from the block', 'a folded blanket')
    f.shelf('cup-shelf', 'own things', 'bowls, a lamp and dried fish', 'over the chest')
    f.store('soak-1', 'tall jar', 'soaking side', 'reed soaks a week before it will split clean')
    f.store('soak-2', 'wide jar', 'bed head', 'bone soaks in lye', .85)
    f.store('bone', 'lidded basket', 'bone store', 'fish bone and eel jaw, sorted', .4)
    f.store('order', 'crate', 'orders', 'an order for the pier, packed', .3)
    f.store('food', 'lidded basket', 'bed head', 'smoked fish for the week', 'left')
    f.store('scraps', 'wide basket', 'bed foot', 'shavings, for the cookhouse fire', .3)
    f.hang('star', 'woven star', 'sleeping side', 'over the bed, as every lodge has one', height=1.6)
    f.over('roots', 'hanging basket', 'bed head', 'roots, off the floor', (.1, .6), 1.96)
    f.over('roots-2', 'hanging basket', 'bone store', 'the drying bone hangs where the smoke would, if he had a fire', (.6, .6), 1.96)
    return f


@room
def Lodge3():
    f = lodge('Lodge3', "A mender of canoe cloth. Her long rail of patched sail crosses the whole lodge and everything else gives way to it: she sleeps behind it, eats beside the door, and "
              "keeps cloth, not food, on her best shelf.", 'Weesha-Tel',
              h5='eating side', h7='own things', h8='dye side', h10='thread side', h9='passage', h3='cloth store')
    f.use('mending rail', (.21, .44, 0), (.8, .5))
    f.use('cutting rack', (1.78, 1.61, 0), (.6, .6))
    f.bed('folding-cot', 'Weesha-Tel', 'behind the rail, with the cloth for a curtain')
    f.add('stitch-seat', 'stool', 'seat', dict(fills='stitch-idle'), 'she works along the rail from this end', must=True, user='Weesha-Tel', serves=[f.need])
    f.goods('stitching', 'mending rail', 'tools', 'some', 'needles, wax, a palm guard and the seam she is on')
    f.goods('patches', 'cutting rack', 'tools', 'some', 'patches cut and waiting')
    f.table('eating side', {'right': ('Weesha-Tel', 'hers, by the door'), 'left': ('a boatman', 'whoever brings a torn sail sits here')}, 'a bowl, a cup and a boatman\'s coins',
            'as far from the cloth as food can be', amount='few', along=.3)
    f.shelf('bowls', 'eating side', 'bowls and a jar of salt fish', 'over the table', amount='few', height=1.55)
    f.chest('own things', 'beside the door', 'her own dress, patched like the sails')
    f.hang('pegs', 'cloak pegs', 'own things', 'two cloaks a boatman has not paid for', height=1.85)
    f.add('cloth-shelf', 'open shelf', 'store', f.by('cloth store', 'right'), 'whole cloth folded by colour, on the wall under the east window', user='Weesha-Tel', serves=[f.need], must=True)
    f.goods('cloth', 'cloth-shelf', 'tools', 'full', 'folded cloth, cord and hanks of thread')
    f.store('dye', 'wide jar', 'dye side', 'tan bark, that keeps rot out of the cloth', .1)
    f.store('thread', 'lidded basket', 'thread side', 'thread', .75)
    f.beside('offcuts', 'wide basket', 'dye side', 'torn', 'right', 'offcuts, too good to burn')
    f.store('torn', 'wide basket', 'dye side', 'torn cloth as it was brought in', .5)
    f.hang('star', 'woven star', 'passage', 'her pattern for a neat edge', height=1.5)
    f.hang('trays', 'flat basket', 'thread side', 'thread is coiled on it', height=1.3)
    f.over('cord', 'hanging basket', 'thread side', 'cord, off the damp boards', (.2, .5), 1.96)
    return f


@room
def Lodge4():
    f = lodge('Lodge4', "A pilot who is home for the hours between two tides. His spare paddles hang overhead, the desk under the window holds his channel marks with a lantern over it, "
              "and things from Soulrest that his neighbours do not have stand about: an oak barrel, a crate, wind chimes to tell him the wind in bed.", 'Seeks-Kesh',
              h8='eating side', h7='own things', h10='chart shelf', h9='stores', h5='sea bag', h2='water side', h3='watch side', h12='sleeping side')
    f.use('channel desk', (1.8, -1.1, 0), (1.4, 1.4))
    f.bed('night-mat', 'Seeks-Kesh', 'under the paddles, his head to the wind')
    f.add('desk-seat', 'stool', 'seat', dict(fills='seat'), 'he sits here to mark where the bar has moved', must=True, user='Seeks-Kesh', serves=[f.need])
    f.goods('marks', 'channel desk', 'papers', 'some', 'channel marks on bark paper, a sounding lead and its line')
    f.over('lantern', 'hanging lantern', 'watch side', 'he leaves before dawn as often as not', (.6, .4), 1.96, role='light')
    f.table('eating side', {'front': ('Seeks-Kesh', 'his, the door in sight'), 'right': ('a skipper', 'a skipper sits here to fix the hour')}, 'rice, river fish and a cup',
            'by the door, for a man who eats and goes')
    f.chest('own things', 'the first thing to hand by the door', 'a dry shirt')
    f.hang('pegs', 'cloak pegs', 'stores', 'oiled cloaks for the deck', .3, height=1.45)
    f.add('charts', 'open shelf', 'store', f.by('chart shelf'), 'his own marks for every channel in the harbour', user='Seeks-Kesh', serves=[f.need], must=True)
    f.goods('chart-rolls', 'charts', 'papers', 'full', 'rolled channel marks, a few clay jars and shells for weights')
    f.store('barrel', 'store barrel', 'sea bag', 'salt fish from Teth-Kasa, bought for the coaster', .25)
    f.goods('barrel-top', 'barrel', 'kitchen', 'few', 'a knife and a half eaten fish')
    f.store('crate', 'crate', 'stores', 'packed for the next run to Soulrest', .95)
    f.store('water', 'tall jar', 'water side', 'sweet water from upriver', 'left')
    f.beside('rope', 'wide basket', 'water side', 'water', 'right', 'a new line, still coiled')
    f.hang('star', 'woven star', 'sleeping side', 'made by his aunt', height=1.6)
    f.hang('float', 'flat basket', 'own things', 'his sun hat', .5, 1.75)
    f.hang('tray', 'flat basket', 'sea bag', 'fish are dried on it', .7, 1.55)
    f.over('chimes', 'wind chimes', 'water side', 'he hears the wind turn without getting up', (.5, .6), 1.96)
    f.over('food-net', 'hanging basket', 'stores', 'roots', (.2, .7), 1.96)
    f.free.append(dict(id='turning', at='sleeping side', why='the paddles are lifted down here, and each is two metres long'))
    return f


@room
def Lodge5():
    f = lodge('Lodge5', "The one fire of the water district. Everybody eats here, so nothing belongs to one person: one pot, six places round it, bowls for all on one shelf, and fish, roots and "
              "herbs hung wherever there is a pole.", 'the water district',
              h12='north place', h11='water side', h1='bowl side', h2='root side', h4='fish side', h5='wood side', h7='cook side', h8='meal side', h10='wash side')
    f.use('fire', (0, 0, 0), (1.25, 1.25))
    f.use('cutting table', (-2.24, .36, 0), (.6, 1.7))
    f.use('serving table', (1.94, .06, 0), (.6, 1.8))
    f.add('pot', 'cooking pot', 'station', dict(on='fire'), 'it is never off the fire', must=True, user='everyone', serves=[f.need])
    f.add('place-1', 'stool', 'seat', dict(fills='north-seat'), 'round the fire, near enough to reach the pot', must=True, user='a neighbour')
    f.add('place-2', 'stool', 'seat', dict(fills='south-seat'), 'round the fire', must=True, user='a neighbour')
    f.add('place-3', 'stool', 'seat', f.by('cook side', .3), 'the cook\'s own, with the door in reach', must=True, user='whoever cooks')
    f.add('place-4', 'stool', 'seat', f.by('wood side', .85), 'the child who feeds the fire, by the wood', must=True, user='a neighbour')
    f.add('place-5', 'stool', 'seat', f.by('north place', .15), 'an elder, facing the fire and the door', must=True, user='an elder')
    f.add('place-6', 'stool', 'seat', f.by('north place', .7), 'and whoever the elder is teaching', must=True, user='a neighbour')
    f.goods('cutting', 'cutting table', 'kitchen', 'full', 'fish half cleaned, roots, two knives and a salt dish')
    f.goods('serving', 'serving table', 'kitchen', 'full', 'bread, bowls set out, a ladle and tonight\'s fruit')
    f.add('bowls', 'open shelf', 'store', f.by('bowl side'), 'bowls stacked for everyone in the district', must=True, user='everyone', serves=[f.need])
    f.goods('bowl-stacks', 'bowls', 'kitchen', 'full', 'bowls in stacks, cups, spoons in a jar')
    f.store('water', 'tall jar', 'water side', 'filled at dawn by whoever wakes first', .3)
    f.beside('water-2', 'wide jar', 'water side', 'water', 'right', 'rinsing water')
    f.store('roots', 'wide basket', 'root side', 'roots, as dug', .4)
    f.beside('greens', 'lidded basket', 'root side', 'roots', 'right', 'water greens under a wet cloth')
    f.store('fish', 'wide basket', 'fish side', 'this morning\'s fish', .3)
    f.beside('fish-2', 'lidded basket', 'fish side', 'fish', 'right', 'eels, with the lid tied')
    f.store('wood', 'firewood', 'wood side', 'every lodge brings its share', 'left')
    f.add('basin', 'washstand', 'store', f.by('cook side', 'right'), 'hands are washed before anybody sits')
    f.store('meal', 'store barrel', 'meal side', 'root meal, bought together at the grain store', 'right')
    f.goods('meal-top', 'meal', 'kitchen', 'few', 'a scoop and a sieve')
    for n, (part, along, h) in enumerate((('fish side', .5, 1.5), ('root side', .5, 1.5), ('wash side', .7, 1.35))):
        f.hang(f'tray-{n + 1}', 'flat basket', part, 'fish are split and dried on these', along, h)
    f.over('herb-1', 'drying elves ear', 'cutting table', 'within the cook\'s reach', (.3, .12))
    f.over('herb-2', 'drying frost mirriam', 'cutting table', 'within the cook\'s reach', (.6, .8))
    f.over('herb-3', 'drying elves ear', 'serving table', 'dried and crumbled into the pot', (.8, .1))
    f.over('net-1', 'hanging basket', 'root side', 'onions', (.8, .5), 1.96)
    f.over('net-2', 'hanging basket', 'fish side', 'smoked fish', (.8, .4), 1.96)
    f.over('net-3', 'hanging basket', 'wash side', 'dried pods', (.2, .6), 1.96)
    return f


@room
def Lodge6():
    f = lodge('Lodge6', "A man who scrapes reed for the roper, up to his knees in it. Raw reed stands in jars on one side, scraped fibre fills basket after basket on the other, and the hanks for the "
              "roper hang finished at the back. His bed is the only clear surface.", 'Tsux-Nei',
              h5='eating side', h7='own things', h11=('steeping side', -6, 1.1), h1=('fibre store', 6, 1.1), h10='raw reed', h2='bed head', h4='bed foot', h3='sleeping side', h12='hank wall')
    f.use('scraping bench', (-1.48, -.16, 0), (.5, 2.4))
    f.use('cordage rack', (.02, 2.36, 0), (2, .6))
    f.bed('sleeping-mat', 'Tsux-Nei', 'on the boards, up out of the scrapings')
    f.add('scrape-seat', 'stool', 'seat', dict(fills='splicing-idle'), 'he sits to the bench with the light behind him', must=True, user='Tsux-Nei', serves=[f.need])
    f.goods('scraping', 'scraping bench', 'tools', 'full', 'reed under the blade, a scraper, a heap of wet fibre')
    f.goods('hanks', 'cordage rack', 'for sale', 'full', 'hanks tied for the roper, and the first arm\'s length of a cord he tried himself')
    f.table('eating side', {'front': ('Tsux-Nei', 'his'), 'right': ('the roper\'s boy', 'the roper\'s boy waits here on collecting day')}, 'a bowl from the cookhouse to take back, a cup',
            'the end of the room with no reed in it', amount='few', along=.3)
    f.hang('eat-tray', 'flat basket', 'eating side', 'what he carries his bowl home on', height=1.5)
    f.chest('own things', 'by the door', 'his cleaner cloak')
    f.shelf('shelf', 'own things', 'dried fish, a lamp, a whistle', 'over the chest', 'household', 'few')
    f.store('steep-1', 'tall jar', 'steeping side', 'reed steeps until the skin slips', .3)
    f.store('raw-1', 'tall jar', 'raw reed', 'reed cut this week, stood on end', .2)
    f.store('fibre-4', 'wide basket', 'bed foot', 'skins, for the cookhouse fire', .3)
    f.store('fibre-1', 'wide basket', 'fibre store', 'fibre, first scraping', .3)
    f.beside('fibre-2', 'lidded basket', 'fibre store', 'fibre-1', 'right', 'fibre, combed')
    f.hang('star', 'woven star', 'sleeping side', 'plaited from his own fibre', height=1.6)
    f.hang('tray-1', 'flat basket', 'raw reed', 'wet fibre is spread on it', .6, 1.3)
    f.hang('tray-2', 'flat basket', 'bed foot', 'and on this', .5, 1.5)
    f.over('net', 'hanging basket', 'fibre store', 'food, away from the wet', (.7, .5), 1.96)
    return f


@room
def Lodge7():
    f = lodge('Lodge7', "The herb boat's keeper, who also tends the Hist cutting. It smells of leaf: bunches hang from every pole, the rack by the wall holds what is dry and the bench what is being "
              "weighed. She has the only burner in the lodges beside the cookhouse, because leaf is steeped here. The feathers on the wall say whom she speaks for.", 'Ree-Sheeh',
              h1='dry store', h5='eating side', h7='brewing side', h11='own things', h9='sleeping side', h10='bed head', h12='cutting wall')
    f.use('weighing bench', (.06, 1.91, 0), (1.3, .5))
    f.use('herb rack', (1.81, .04, 0), (.4, 2.1))
    f.bed('bedroll', 'Ree-Sheeh', 'behind her table, away from the leaf dust')
    f.add('burner', 'wood burner', 'station', f.by('brewing side', .3), 'leaf is steeped on it, and it is the one fire a lodge has of its own', must=True, user='Ree-Sheeh', serves=[f.need])
    f.goods('weighing', 'weighing bench', 'tools', 'full', 'scales, a mortar, leaf in heaps')
    f.goods('racked', 'herb rack', 'for sale', 'full', 'dry leaf, bark and roots for the boat, in bundles')
    f.add('still', 'still', 'dressing', dict(on='weighing bench', where=[.9, .5]), 'it drips while she weighs')
    f.table('eating side', {'right': ('Ree-Sheeh', 'hers'), 'front': ('someone with a cough', 'someone with a cough sits here')}, 'a bowl, a cup of something bitter, a root half peeled',
            'near the door, for those who only want a word', along=.3)
    f.shelf('remedies', 'eating side', 'small jars for the people who come to the door', 'over the table, in her reach and out of theirs', 'for sale', 'some', height=1.55)
    f.chest('own things', 'behind the bed', 'a clean shawl for the garden')
    f.store('bark', 'wide jar', 'dry store', 'bark', .3)
    f.beside('resin', 'lidded basket', 'dry store', 'bark', 'right', 'resin')
    f.store('water', 'tall jar', 'bed head', 'rain water, for steeping and for the garden', 'left')
    f.hang('feathers', 'feather hanging', 'cutting wall', 'only one who tends a Hist hangs these', height=1.62)
    f.hang('star', 'woven star', 'sleeping side', 'over the bed', height=1.6)
    f.hang('sieve', 'flat basket', 'own things', 'leaf is sifted through it', height=1.6)
    f.hang('sieve-2', 'flat basket', 'dry store', 'the finer one', height=1.3)
    f.over('herb-1', 'drying elves ear', 'herb rack', 'hung as it is cut', (.2, .1))
    f.over('herb-2', 'drying frost mirriam', 'herb rack', 'hung as it is cut', (.2, .9))
    f.over('herb-3', 'drying elves ear', 'weighing bench', 'dry enough to weigh', (.1, .6))
    f.over('herb-4', 'drying frost mirriam', 'dry store', 'turned every day', (.6, .7), 1.96)
    f.over('herb-5', 'drying elves ear', 'brewing side', 'over the warmth', (.2, .2), 1.96)
    f.over('net', 'hanging basket', 'bed head', 'her own food', (.2, .7), 1.96)
    return f


@room
def Lodge8():
    f = lodge('Lodge8', "A paddle maker with a second love. The shaving horse stands in the middle, the finished paddles on the rack to the left, billets by the door. At the back, where a visitor is "
              "taken last, are his drawings of the old Kothringi hulls at Pelaxis.", 'Moon-Shell',
              h11='drawing side', h1='rolled drawings', h5='billet side', h7='own things', h10='food side', h12='hull wall', h3='sleeping side', h4='bed foot')
    f.use('shaving horse', (.17, -.01, 0), (.4, 1.4))
    f.use('paddle rack', (-2.16, -.21, 0), (.4, 1.9))
    f.bed('sleeping-mat', 'Moon-Shell', 'the side the shavings do not fly')
    f.add('horse-seat', 'stool', 'seat', dict(fills='stool'), 'he turns round on it to sand what he has shaved', must=True, user='Moon-Shell', serves=[f.need])
    f.goods('shaving', 'shaving horse', 'tools', 'some', 'a draw knife and a blade half shaped')
    f.goods('racked', 'paddle rack', 'for sale', 'full', 'paddles, short and long')
    f.table('drawing side', {'right': ('Moon-Shell', 'his'), 'front': ('a boatman', 'a boatman who asks about the drawings is not let go soon')}, 'a hull drawn on bark, a bowl on top of it, a cup',
            'he eats over his drawings', goods='papers')
    f.shelf('models', 'hull wall', 'three hulls whittled from offcuts', 'where he sees them from the horse', 'household', 'some', height=1.5)
    f.store('rolls', 'scroll chest', 'rolled drawings', 'eleven trips to Pelaxis, rolled', 'right')
    f.chest('own things', 'by the door', 'a blanket')
    f.store('billets', 'firewood', 'billet side', 'split billets, drying', .4)
    f.hang('pegs', 'cloak pegs', 'billet side', 'his apron and a cloak', height=1.5)
    f.store('barrel', 'lidded basket', 'food side', 'fish and meal', .9)
    f.hang('tray', 'flat basket', 'own things', 'bread comes home on it', .5, 1.75)
    f.store('shavings', 'wide basket', 'bed foot', 'shavings for the cookhouse', .1)
    f.hang('star', 'woven star', 'sleeping side', 'over the bed', height=1.6)
    f.hang('oil-tray', 'flat basket', 'rolled drawings', 'oiled rag is dried on it', height=1.3)
    f.over('net', 'hanging basket', 'food side', 'roots', (.2, .6), 1.96)
    f.free.append(dict(id='swing', at='shaving horse', why='a paddle two metres long is swung round here'))
    return f


@room
def Lodge9():
    f = lodge('Lodge9', "She writes down the tide. The ledger table and the signal shelf stand in the light and everything points at them; the old ledgers have the best shelf, dry and in order. The rest is "
              "as bare as a watch hut: one bed, one bowl, one good lantern.", 'Uxith-Tal',
              h5='eating side', h7='own things', h12='old ledgers', h1='sealed years', h9='water side', h3='sleeping side', h2='bed head')
    f.use('ledger table', (-1.1, 1.36, 0), (.8, .8))
    f.use('signal shelf', (-2.17, -1.24, 0), (.6, .6))
    f.bed('night-berth', 'Uxith-Tal', 'the window beside it looks at the channel')
    f.goods('ledger', 'ledger table', 'papers', 'some', 'this year\'s ledger, open, a reed pen and a cup of ink')
    f.over('lantern', 'hanging lantern', 'ledger table', 'she writes the night tides by it, and it is her signal to the boats', role='light')
    f.goods('signals', 'signal shelf', 'tools', 'some', 'coloured cloths, a horn and a sand glass')
    f.table('eating side', {'right': ('Uxith-Tal', 'hers, so that she can still see the shelf'), 'front': ('a pilot', 'a pilot sits here to be told the hour')}, 'one bowl, one cup',
            'she eats when the tide lets her', amount='few', along=.3)
    f.shelf('cup-shelf', 'eating side', 'dried fish, meal and the pilot\'s cup', 'over the table', height=1.55)
    f.add('ledgers', 'open shelf', 'store', f.by('old ledgers'), 'the tide for thirty years, by moon', user='Uxith-Tal', serves=[f.need], must=True)
    f.goods('ledger-rows', 'ledgers', 'papers', 'full', 'ledgers and tied rolls in order')
    f.store('sealed', 'scroll chest', 'sealed years', 'her teacher\'s ledgers, not to be opened with wet hands', .35)
    f.chest('own things', 'by the door', 'a folded cloak')
    f.store('water', 'tall jar', 'water side', 'its level is marked with the hour the last tide turned', .9)
    f.beside('wet', 'wide basket', 'water side', 'water', 'left', 'wet cloths from the morning signals')
    f.hang('pegs', 'cloak pegs', 'own things', 'the cloak she wears on the shelf outside', height=1.85)
    f.hang('star', 'woven star', 'sleeping side', 'over the bed', height=1.6)
    f.hang('hat', 'flat basket', 'water side', 'her hat', .0, 1.5)
    f.hang('tray-2', 'flat basket', 'sealed years', 'cloths are dried on it', height=1.3)
    f.over('chimes', 'wind chimes', 'bed head', 'a west wind holds the tide back an hour', (.6, .6), 1.96)
    f.free.append(dict(id='pacing', at='sleeping side', why='she goes from the ledger to the shelf and back in the dark, so nothing stands between'))
    return f


# ---------------------------------------------------------------- the run


# ---------------------------------------------------------------- the boats
@room
def PlaitCabin():
    f = Fit('PlaitCabin', "The reed shelter on a twin canoe that is here for a few days. A family of the river people owns only what it can carry: mats to sit and sleep on, dry baskets of every size, "
            "fishing gear on the walls. There is no table, no chest and no bed.", 'the Tide-Born family')
    f.off = .07
    f.use('sleeping end', (0, 2.6, 0), (2.2, 1.4), 'n')
    f.use('basket side', (-.6, 1.9, 0), (1.2, 2.4), 'w')
    f.use('gear side', (.6, 1.9, 0), (1.2, 2.4), 'e')
    f.add('mat-1', 'rush rug', 'dressing', dict(middle='sleeping end', long='x'), 'the family lies side by side across the shelter, heads to the gear', must=True, serves=[f.need])
    f.store('basket-1', 'lidded basket', 'basket side', 'dry clothes, tied down against spray', .98, must=True, serves=[f.need])
    f.beside('basket-2', 'wide basket', 'basket side', 'basket-1', 'left', 'rice for the road')
    f.beside('basket-3', 'lidded basket', 'basket side', 'basket-2', 'left', 'what they trade: shell, resin, dried eel')
    f.beside('basket-4', 'wide basket', 'basket side', 'basket-3', 'left', 'half unpacked: a child has been in it')
    f.row('gear-1', 'gear side', 'tools', .8, 'nets and floats', along=.1)
    f.row('gear-2', 'gear side', 'tools', .7, 'a fish trap that needs a new rib, and the splint for it', 'some', along=.95)
    f.hang('tray-1', 'flat basket', 'sleeping end', 'fish are dried on it on deck', .05, .95)
    f.hang('tray-2', 'flat basket', 'sleeping end', 'the larger one is for rice', .95, .95)
    f.over('net-1', 'hanging basket', 'gear side', 'food, out of the bilge water', (.5, .8), 1.95)
    f.over('net-2', 'hanging basket', 'basket side', 'a sleeping child\'s things', (.5, .75), 1.95)
    f.free.append(dict(id='sitting', at='zone:A', why='they carry everything ashore at each stop, and the bare middle is where all of them sit'))
    return f


@room
def RiverCabin():
    f = Fit('RiverCabin', "The stern cabin of the coaster that runs to Soulrest. The captain sleeps, reckons and keeps the takings here. All of it is low, against a wall and lidded, so that nothing "
            "slides when she heels; a passenger can always reach the door.", 'Coaster captain')
    f.use('berth', (0, 1.8, 0), (2.2, 2.0), 'n')
    f.use('chart table', (-.3, 1.6, 0), (1.2, 1.4), 'e')
    f.use('strongbox side', (0, .8, 0), (1.6, 1.3), 'e')
    f.add('bed', 'sleeping pallet', 'bed', {'against': 'n', 'in': 'berth'}, 'across the stern under the lantern, where a passenger can sit on it by day', must=True, user='the captain', serves=[f.need])
    f.add('strongbox', 'household chest', 'container', f.by('strongbox side', 'right'), 'the takings and the papers of whoever is aboard: locked, and in sight of the berth',
          must=True, serves=[f.need], owner=f.owner, contents='valuables', lock=2)
    f.goods('strongbox-top', 'strongbox', 'household', 'few', 'a folded oilcloth')
    f.table('chart table', {'front': ('the captain', 'the captain\'s, back to the hull')}, 'the chart to Soulrest under two lead weights, a cup, a pen', 'at the window, for the light', goods='papers')
    f.things[-3]['put'] = f.by('chart table', beside='strongbox', to='left', gap=.01)
    f.things[-2]['put'].update(gap=-.14, slide=-1)
    f.over('net', 'hanging basket', 'bed', 'fruit and bread swing instead of sliding', (.12, .4), 1.75)
    return f


@room
def CoastHold():
    f = Fit('CoastHold', "The hold under the cabin, loaded for Soulrest: jars and baskets down the port side, casks and crates to starboard, everything against the hull where the rings are and the "
            "heavy things nearest the mast. Forward of the ladder are the ship's own rope, water and sailcloth.", 'Soulrest coaster')
    f.off = .1
    f.use('aft port', (-3.3, .5, 0), (1.2, 1.4), 'n')
    f.use('aft starboard', (-2.6, -.5, 0), (2.4, 1.4), 's')
    f.use('mast port', (1.2, .5, 0), (2.4, 1.4), 'n')
    f.use('mast starboard', (-.5, -.5, 0), (2.0, 1.4), 's')
    f.use('fore port', (3.6, .5, 0), (2.4, 1.4), 'n')
    f.use("ship's stores", (3.8, -.5, 0), (2.8, 1.4), 's')
    f.row('jars', 'aft port', 'stores', 1.1, 'oil and resin in jars, packed in straw', along=0.)
    f.row('bales', 'aft starboard', 'stores', 1.1, 'reed cloth in bales', along=0.)
    f.row('herbs', 'aft starboard', 'stores', 1.0, 'dried herb in baskets', along=.94)
    f.row('sacks', 'mast port', 'stores', 1.0, 'rice in sacks, the heaviest thing aboard, by the mast', along=.2)
    f.row('sacks-2', 'mast port', 'stores', 1.0, 'rice', along=1.)
    f.store('cask-1', 'store barrel', 'mast starboard', 'smoked eel for Soulrest', .35, must=True, serves=[f.need])
    f.row('late', 'fore port', 'for sale', 1.0, 'what came aboard last: lamps, bowls, a crate not nailed down yet', 'some')
    f.store('water', 'tall jar', "ship's stores", 'drinking water', 1., must=True, serves=[f.need])
    f.beside('water-2', 'wide jar', "ship's stores", 'water', 'left', 'and more of it')
    f.row('rope', "ship's stores", 'tools', .9, 'coiled rope, a spare block and folded sailcloth', along=.25)
    f.free.append(dict(id='hull', at='zone:A', why='the hull leans over the cargo, and a load is never stacked above the rings that hold it'))
    return f


@room
def SaltHold():
    f = Fit('SaltHold', "The hold of a lighter that carries two things: salt up the river and iron with it. Sacks lie level along both sides outside the battens, the better salt is in kegs and a barrel at the two ends, and the iron is by the ladder. "
            "It is the plainest room in the city, and the evenness of the load is what a visitor sees.", 'Salt lighter')
    f.off = .05
    f.use('aft end', (-2.6, 0, 0), (1.9, 1.2), 'w')
    f.use('aft north', (-2.6, .3, 0), (1.6, 1.2), 'n')
    f.use('aft south', (-2.1, -.3, 0), (2.4, 1.2), 's')
    f.use('north side', (.2, .3, 0), (2.4, 1.2), 'n')
    f.use('south side', (.8, -.3, 0), (3.0, 1.2), 's')
    f.use('fore end', (3.2, .1, 0), (2.0, 1.2), 'e')
    f.row('salt-1', 'aft south', 'stores', 1.0, 'salt in sacks, one course high', along=.6)
    f.row('kegs', 'aft north', 'stores', .6, 'the better salt in kegs, as many as leave a way past the mast', along=.0)
    f.row('salt-4', 'south side', 'stores', 1.0, 'salt in sacks, as many as opposite', along=.7)
    f.row('iron', 'north side', 'tools', .95, 'iron in bars laid along the boat, low and next to the ladder where it is lifted out first', along=1.)
    f.store('cask', 'store barrel', 'fore end', 'a full barrel at the bow, to trim her', must=True, serves=[f.need])
    f.free.append(dict(id='hull', at='zone:A', why='salt is stowed low, so that the lighter does not roll'))
    return f


# ---------------------------------------------------------------- the houses: what each part is for, until their furniture is in the table
# Each shape names its places once: (x, y, floor, width, depth, the wall it is against). The stair goes up the north side, the fire is at the west end.
ROW = dict(fire=(-3.5, -.3, 0, 1.2, 1.6, 'w'), bench=(-3.0, -.7, 0, 2.0, 1.2, 's'), hall=(0, -.7, 0, 2.4, 1.2, 's'), north=(2.3, .7, 0, 2.6, 1.4, 'n'), south=(2.9, -.7, 0, 2.6, 1.4, 's'),
           end=(3.9, .1, 0, 1.3, 2.4, 'e'), bed=(-3.0, -.5, 3.4, 2.4, 1.7, 's'), head=(-3.9, .5, 3.4, 1.4, 1.6, 'w'), landing=(.2, -.8, 3.4, 3.0, 1.1, 's'), upnorth=(3.4, .7, 3.4, 2.2, 1.3, 'n'),
           upsouth=(3.6, -.7, 3.4, 2.0, 1.3, 's'), upend=(3.9, 0, 3.4, 1.3, 2.4, 'e'))
SHAPES = dict(
    row=ROW,
    long={**ROW, 'fire': (-5.1, -.2, 0, 1.2, 1.6, 'w'), 'bench': (-4.2, -.8, 0, 2.6, 1.2, 's'), 'hall': (-1.4, -.8, 0, 2.4, 1.2, 's'), 'north': (2.2, .7, 0, 2.6, 1.4, 'n'), 'south': (4.0, -.8, 0, 2.6, 1.4, 's'),
          'end': (5.5, 0, 0, 1.3, 2.4, 'e'), 'bed': (4.8, -.5, 3.4, 2.4, 1.7, 's'), 'head': (5.0, .7, 3.4, 2.2, 1.3, 'n'), 'landing': (0, -.8, 3.4, 3.0, 1.1, 's'), 'upnorth': (-4.6, .7, 3.4, 2.2, 1.3, 'n'),
          'upsouth': (-5.0, -.8, 3.4, 2.2, 1.3, 's'), 'upend': (-5.5, 0, 3.4, 1.3, 2.4, 'w')},
    single=dict(fire=ROW['fire'], bench=ROW['bench'], hall=ROW['hall'], west=(-3.2, .8, 0, 2.0, 1.3, 'n'), north=(-.3, .8, 0, 2.8, 1.3, 'n'), bed=(3.0, .5, 0, 2.4, 1.7, 'n'), south=ROW['south'], end=ROW['end']),
    small=dict(west=(-2.4, -.2, 0, 1.2, 1.8, 'w'), front=(-1.3, -.8, 0, 2.2, 1.2, 's'), sink=(1.4, .1, 0, 1.6, 1.4, 'n'), end=(2.4, 0, 0, 1.2, 2.2, 'e'), bed=(-1.5, -.5, 3.4, 2.4, 1.7, 's'),
               head=(-2.4, .5, 3.4, 1.2, 1.6, 'w'), upsouth=(1.5, -.8, 3.4, 2.2, 1.2, 's'), upend=(2.4, .3, 3.4, 1.2, 2.0, 'e')),
    square=dict(fire=(-2.1, -1.1, 0, 1.4, 1.8, 'w'), bench=(-1.5, -2.0, 0, 2.2, 1.4, 's'), table=(.6, -.2, 0, 2.2, 2.0, None), east=(2.4, -.2, 0, 1.3, 2.6, 'e'), corner=(2.0, 2.2, 0, 1.9, 1.5, 'n'), door=(2.4, -2.4, 0, 1.2, 1.2, 'e'),
                bed=(-1.5, -2.0, 3.4, 2.4, 1.9, 's'), head=(-2.4, -.3, 3.4, 1.3, 2.0, 'w'), upsouth=(1.6, -2.2, 3.4, 2.4, 1.5, 's'), upend=(2.4, .4, 3.4, 1.3, 2.8, 'e')),
    deep=dict(fire=(-3.6, -.2, 0, 1.5, 1.8, 'w'), bench=(-3.2, -2.1, 0, 2.4, 1.5, 's'), back=(-3.6, 2.2, 0, 1.8, 1.5, 'n'), table=(-.8, -.4, 0, 2.4, 2.0, None), south=(2.8, -2.2, 0, 2.6, 1.5, 's'), east=(3.9, 0, 0, 1.4, 2.8, 'e'),
              north=(2.6, 2.2, 0, 3.0, 1.5, 'n'), bed=(-3.1, -2.0, 3.4, 2.4, 1.9, 's'), head=(-3.9, .3, 3.4, 1.4, 2.2, 'w'), landing=(.1, -2.3, 3.4, 2.4, 1.3, 's'), upsouth=(3.2, -2.2, 3.4, 2.4, 1.5, 's'), upend=(3.9, .2, 3.4, 1.4, 2.8, 'e'),
              upnorth=(3.4, 2.2, 3.4, 2.2, 1.5, 'n')))
SHAPES['wide'] = {k: (x - 1.6 if x < -3 else x + 1.6 if x > 2 else x, *q) for k, (x, *q) in SHAPES['deep'].items()}
SHAPES['yard'] = {k: (x, y * 1.55 if abs(y) > 1.9 else y, *q) for k, (x, y, *q) in SHAPES['deep'].items()} | {'bed': (-.1, -3.6, 3.4, 2.4, 1.9, 's')}
# a house in the town wall: its door is at x = -1.8, its deep window over the other half, a store beyond the fire arch
WALL = dict(store=(-4.0, 1.7, 0, 1.3, 2.0, 'w'), fire=(-3.2, 2.0, 0, 1.4, 1.4, 'n'), hall=(-.2, .9, 0, 1.8, 1.2, 's'), window=(2.0, .9, 0, 2.2, 1.2, 's'), back=(2.0, 2.4, 0, 2.2, 1.2, 'n'), end=(2.8, 1.6, 0, 1.2, 2.2, 'e'),
            bed=(-3.7, 2.0, 3.4, 2.3, 1.8, 'n'), head=(-4.0, .9, 3.4, 1.3, 1.2, 'w'), landing=(-1.2, .8, 3.4, 2.4, 1.1, 's'), upwindow=(1.6, .9, 3.4, 2.4, 1.2, 's'), upend=(2.8, 1.8, 3.4, 1.2, 2.2, 'e'))
SHAPES['wall'] = WALL
SHAPES['wall east'] = {k: (-x, *q[:-1], {'w': 'e', 'e': 'w'}.get(q[-1], q[-1])) for k, (x, *q) in WALL.items()}


# the brick fireplace is one model everywhere: a mouth 0.96 m wide, its bed 0.15 m up. Here is the middle of the bed in each room, measured
HEARTHS = {'Home14': (-5.66, -0.16),
               'Home15': (-2.46, -1.25),
               'Home16': (-5.66, 0.0),
               'Home17': (-4.06, -0.16),
               'Home18': (-5.66, -0.16),
               'Home19': (-4.06, -0.16),
               'Home20': (-4.06, -0.16),
               'Home21': (-4.06, -0.16),
               'Home22': (-4.06, 0.0),
               'Home23': (-4.06, 0.0),
               'Home25': (-4.06, -0.16),
               'Home26': (-4.06, -0.16),
               'Home27': (-4.06, -0.16),
               'Home28': (-5.66, -0.16),
               'Home30': (-2.46, -1.25),
               'Home31': (-4.06, 0.0),
               'Home32': (-4.06, -0.16),
               'Home33': (-4.06, -0.16),
               'Home34': (-4.06, -0.16),
               'Home35': (-2.46, -1.25),
               'Home36': (-4.06, 0.0),
               'Home37': (-4.06, 0.0),
               'Home38': (-4.06, 0.0),
               'Home39': (-2.46, 0.0),
               'Home40': (-4.06, 0.0),
               'Home41': (-4.06, 0.0),
               'HomeCompany': (-4.06, 0.16),
               'HomeDyer': (-4.06, 0.0),
               'HomeHerbalist': (-5.66, -0.16),
               'HomeWeaver': (-4.06, 0.0)}
# the four public fires have beds of their own: (kind, the middle of the bed, its width, its light)
FIRES = {'Shopfloor': ('hearth', (-3.55, -.05, .13), .9, (-3.55, -.8, .8)), 'SmithyShop': ('forge', (-3.3, -.45, .13), 1.5, (-2.3, -.45, 1.0)),
         'BathInn': ('hearth', (-1.25, 1.82, .13), .9, (-1.25, 1.1, .8)), 'Dibellaseum': ('hearth', (-5.65, -.05, .13), .9, (-5.65, -.8, .8))}


def home(name, about, owner, shape, more=(), **parts):
    """A house by its shape, with what each of its places is for: fire='cook side', south='boot stock' and so on. `more` adds places of its own."""
    f = Fit(name, about, owner)
    for k, part in parts.items():
        x, y, z, w, d, side = SHAPES[shape][k]
        f.use(part, (x, y, z), (w, d), side)
    for part, x, y, z, w, d, side in more:
        f.use(part, (x, y, z), (w, d), side)
    return f


def planned(name, *a, **k):
    """A house whose furniture waits for its pieces: only its parts are written."""
    PLANNED[name] = lambda: home(name, *a, **k)


PLANNED = {}
planned('Home14', "A carter who is home three nights a week. The big back shed is hers and is full of tack, hay and spare wheels; she lives at the fire end of the front room with one good cushion and a lamp from every town on her road.", "Ma'zahra", 'deep',
        fire='cook side', table='eating table', bench='harness bench', south='boots and cloaks', north='parcels to deliver', east='tack wall',
        more=[('bed side', -4.6, 2.1, 0, 2.6, 1.8, 'n'), ('hay and wheels', 10.1, 1.0, 0, 2.6, 2.0, None)])
planned('Home15', "The temple's candle man. Dipped candles hang in rows to dry from every beam near the bench, wax and wick below; upstairs he has a bed and very little else.", 'Dips-the-Wick', 'square',
        fire='wax fire', bench='dipping bench', table='eating table', east='finished candles', corner='tallow and wick', bed='bed side', head='own things', upsouth='offerings to sell', upend='empty loft')
planned('Home16', "A relic dealer in another man's rooms. The letter writer's desk still stands by the fire; the long east end is a viewing table under a lamp, with leaf-carved stone along the wall and one locked case he shows last.", 'Ovinius Calo', 'long',
        fire='cook side', bench="letter writer's desk", hall='callers', north='carved stone', south='viewing table', end='locked case', bed='bed side', head='clothes', landing='packing', upnorth='unsold pieces', upsouth='dinner table', upend='digging gear')
planned('Home17', "A herb sorter. The ground floor is a sorting table with a heap at each corner; the long loft beyond her bed is hung from end to end with drying bundles, and she can smell when one turns.", 'Oleen-Ta', 'deep',
        fire='cook side', bench='sorting bench', table='eating table', south='sacks from Hixinoag', east='jars by kind', north='stall baskets', bed='bed side', head='own things', landing='seed chest',
        more=[('drying loft', -10.6, -.3, 3.4, 3.0, 2.0, None), ('loft north', -10.6, 1.5, 3.4, 3.0, 1.3, 'n'), ('loft south', -10.6, -2.3, 3.4, 3.0, 1.3, 's')])
planned('Home18', "A spice broker's house, meant to be sat in. A buyer comes to a good table with small bowls laid out on a cloth, and the samples are along the east wall behind him. Upstairs is quieter and richer than he admits.", 'Cassius Nerva', 'wide',
        fire='sitting side', bench='bargaining table', back='pantry', table='dinner table', south='sample wall', east='scales and ledgers', north='spice jars', bed='bed side', head='clothes', landing='council papers', upsouth='writing side', upend='wine and gifts', upnorth='guest corner')
planned('Home19', "The temple's singer in the old laundry. The stone wash trough is where she stands her flowers and her washing-up; upstairs a stool in the middle of a bare floor, because she practises there, with her costumes on the wall.", 'Ysolde Marrec', 'deep',
        fire='tea side', back='laundry leavings', table='eating table', south='wash trough', east='guest seats', north='borrowed books', bed='bed side', head='dressing side', landing='practice floor', upsouth='mending', upend='costumes', upnorth='instruments')
planned('Home20', "She keeps the rootworm's pool and the deed to the Hist garden. The square room below is for riders waiting to leave, with red clay trodden in; the deed is in the cupboard, and the case papers have a table to themselves upstairs.", 'Heem-Tolu', 'yard',
        fire='cook side', bench='kitchen bench', back='clay-stained gear', table='riders\' table', south='cupboard side', east='waiting bench', north='riders\' baggage', bed='bed side', head='family things', landing='case papers', upsouth='garden seed', upend='spare beds')
planned('Home21', "A baker. Flour, trough, oven peel and cooling racks take the ground floor in the order he uses them, so he can work it half asleep; he sleeps directly over the oven.", 'Pullus Deeh', 'deep',
        fire='oven side', bench='kneading bench', back='flour store', table='cooling racks', south='bread to go out', east='eating table', north='skewers and baskets', bed='bed side', head='own things', landing='clean aprons', upsouth='sacks up from the damp', upend='empty trays')
planned('Home22', "One room, shared with her pots. Red clay from the Onkobra delta stands in straw down the whole north wall; the book stitcher's frame by the fire holds her shawls now.", "Ri'shana", 'single',
        fire='cook side', bench="stitcher's frame", west='tea things', north='pots in straw', bed='bed side', south='eating table', end='stall gear')
planned('Home23', "A courier who is hardly here. Downstairs is boots, cloak, a map and a door he can reach quickly; the letters are upstairs in a chest, sorted by road.", 'Faendir', 'row',
        fire='cook side', bench='eating table', hall='boots and cloak', north='road map', south='packing bench', end='bow and quiver', bed='bed side', head='own things', landing='letters by road', upnorth='lost letters', upsouth='letter chest')
planned('Home24', "An eel smoker, and it is in the walls. Split eels hang over the stair, green wood is stacked wherever there is floor, and he sits by the brine trough to gut.", 'Smokes-the-Eel', 'small',
        west='green wood', front='eating table', sink='gutting trough', end='smoked eels', bed='bed side', head='own things', upsouth='hooks and strings', upend='second smoking')
planned('Home26', "The old spice mill, grinding the garden ward's seed. The quern has the middle of the bench, sacks come in at one side and go out at the other, and there is a fine dust on everything but the bed.", 'Vibius Tsaxi', 'deep',
        fire='cook side', bench='quern bench', back='sieves', table='eating table', south='seed grain', east='meal in sacks', north='stall produce', bed='bed side', head='own things', landing='seed drawers', upsouth='seedlings', upend='dried gourds')
planned('Home27', "The Company's mage, in a rope splicer's house she thinks beneath her. Books and a warded chest upstairs, a long practice floor beyond with scorched targets, and below it a proper table for paying pupils.", 'Earanwe', 'deep',
        fire='sitting side', bench='potion bench', back='rope left behind', table='lesson table', south='pupils\' seats', east='book wall', north='dinner side', bed='bed side', head='clothes', landing='writing side', upsouth='warded chest',
        more=[('practice floor', 10.7, -1.8, 3.4, 3.0, 2.0, None)])
planned('Home29', "A mender with one of everything, all of it patched. Boots waiting stand in pairs along the wall, each with a chalk mark; she owns a bed, a stool and good shears.", 'Faustina Ree', 'small',
        west='boots waiting', front='mending table', sink='wash trough', end='own chest', bed='bed side', head='pilgrims\' cloaks', upsouth='padding and wraps', upend='rags by colour')
planned('Home30', "A smith who mends no lamps, in a lamp repairer's house. Old lamps still hang there and he uses them all. His own work is one banded shield on the wall and tools too good to leave at the forge.", 'Gaxeel Ironhand', 'square',
        fire='cook side', bench='old lamp bench', table='eating table', east='shield wall', corner='iron from upriver', door='oil jars', bed='tools brought home', head='drawings', upsouth='bed side', upend='river things')
planned('Home31', "A copyist. Two desks under the south windows, one for the court's deeds and one for himself, and rubbings of old inscriptions pinned over every wall he can reach.", 'Lucan Severinus', 'row',
        fire='tea side', bench='eating table', hall='deeds to return', north='his own desk', south='court desk', end='rubbings', bed='bed side', head='clothes', landing='rolled rubbings', upnorth='bookcase', upsouth='broken lintel pieces')
planned('Home32', "The watch captain lodges here alone in rooms made for six. It is as tidy as a barracks: a map of the bay with pins on the wall, one chair set for whoever has come to report, his armour on its stand upstairs.", 'Captain Severus Arrius', 'deep',
        fire='sitting side', bench='kitchen bench', back='firewood', table='report table', south='bay map', east='weapon wall', north='dinner side', bed='bed side', head='uniform', landing='letters home', upsouth='armour stand', upend='empty bunks')
planned('Home33', "The judge at home. The case that has sat on her bench a season is on her table too, in piles; the best chair faces the fire with its back to them.", 'Hortensia Vel', 'deep',
        fire='fireside chair', bench='pantry bench', back='wine', table='case table', south='crates never unpacked', east='law books', north='dinner table', bed='bed side', head='robes', landing='private letters', upsouth='dressing side', upend='old judge\'s things')
planned('Home34', "A basket weaver. Withies soak in the trough, a half made basket stands at her stool, and the finished ones hang from the beams in order of size.", 'Neeta Kur', 'deep',
        fire='cook side', bench='soaking trough', back='withies', table='weaving floor', south='herbs to sell', east='finished baskets', north='eating table', bed='bed side', head='own things', landing='dyed reed', upsouth='brought from Hixinoag', upend='big baskets',)
planned('Home35', "A sellsword in a net loft. He uses one corner of it: a bed, a sword rack, a small carpet from home. The nets of the last tenant fill the long rooms and he has never asked whose they are.", 'Hamid al-Tarik', 'square',
        fire='coffee side', bench='net bench', table='eating table', door='twine chest', bed='bed side', head='prayer carpet', upend='sword rack',
        more=[('old nets', 9.4, -.4, 0, 3.0, 2.0, None), ('net loft', 9.4, -.4, 3.4, 3.0, 2.0, None)])
planned('Home36', "The Speaker of the council in a small house. The rooms are narrow and everything in them is fine: spice boxes from her family, a reading chair by the upper window, and one empty place at the table.", 'Aurelia Hul-Keeth', 'row',
        fire='sitting side', bench='spice boxes', hall='petitioners', north='dinner table', south='ink trough', end='family cabinet', bed='bed side', head='reading chair', landing='council papers', upnorth='bookcase', upsouth='writing side', upend='clothes')
planned('Home37', "A cobbler. Lasts hang on the wall by customer, hides are over the stair rail, and the bench under the window has a boot on it in every state from cut to laced.", 'Uta-Meeh', 'row',
        fire='cook side', bench='eating table', hall='boots for the watch', north='hides', south='boot bench', end='wall of lasts', bed='bed side', head='own things', landing='finished pairs', upnorth='thread and wax', upsouth='hides to season')
planned('Home38', "An eel dealer who hates the landing toll and keeps every receipt. Live eels in the trough, salt fish in barrels, the receipts on a spike over his dinner.", 'Tavius Sharp-Tooth', 'row',
        fire='cook side', bench='eating table', hall='scales', north='salt fish', south='eel trough', end='barrels', bed='bed side', head='own things', landing='toll receipts', upnorth='spare baskets', upsouth='larder chest')
planned('Home40', "A fixer in the pilgrims' old wash room. Shelves of other people's things with no labels, a bed he can see the door from, and a chair for the visitor that is lower than his own.", 'Drusus Faleria', 'single',
        fire='sitting side', bench='bargain table', west='linen chest', north='other people\'s things', bed='bed side', south='wash trough', end='locked shelf')
planned('Home41', "A novice fighter. A straw post with the stuffing out, wraps drying by the fire, liniment, and the one cup she has won standing where it can be seen from the door.", 'Khajiit-Who-Strikes', 'row',
        fire='wraps drying', bench='eating table', hall='the one cup', north='straw post', south='liniment bench', end='practice weapons', bed='bed side', head='own things', landing='caravan keepsakes', upnorth='spare beds', upsouth='wraps chest')
planned('HomeWeaver', "A linen weaver. The loom has the light end of the room and the cloth on it is half done; flax comes in by the door, and what is finished lies folded upstairs away from the smoke.", 'Gemma Ruso', 'row',
        fire='cook side', bench='eating table', hall='flax by the door', south='loom side', end='yarn wall', bed='bed side', head='own things', landing='folding table', upnorth='finished linen', upsouth='orders for the baths')
planned('HomeDyer', "A dyer, red to the elbow. The vat and its drain fill the east end, madder and weld are kept dry upstairs, and wet cloth hangs the length of the far loft.", 'Dyes-Her-Hands', 'row',
        fire='cook side', bench='eating table', hall='linen to dye', north='wet cloth', bed='bed side', head='own things', landing='colour samples', upnorth='mordant jars', upsouth='madder and weld',
        more=[('vat side', 2.0, -.6, 0, 1.2, 1.2, None), ('drying loft', 6.1, .3, 3.4, 1.4, 2.4, None)])
planned('HomeCastleBankFactors', "The Company's factor and the harbour's officer are married, and the two halves of the house do not discuss work: her ledgers by the window, his seals in the customs chest, one table between.", 'Nuxal-Tei', 'wall',
        store='cargo samples', fire='brazier side', hall='dinner table', window='her ledgers', back='customs chest', end='his desk', bed='bed side', head='second bed', landing='clothes', upwindow='window seat', upend='gifts from captains')
planned('HomeCastleBankTallyHouse', "Two clerks who work for the same bank and share a house to save rent. One is neat and one is not, and a visitor can tell whose side is whose from the ink.", 'Wets-the-Ink', 'wall east',
        store='firewood', fire='brazier side', hall='eating table', window='ink-stained desk', back='tally chest', end='old folios', bed='two beds', head='Yusra\'s things', landing='washing', upwindow='neat desk', upend='Wets-the-Ink\'s things')
planned('HomeUpperGateEelSeller', "An eel fisher and an eel seller, very poor. Traps hang wet over the door, tubs stand on the stone, and the two of them eat on an upturned crate by the fire.", 'Neetra-Ussa', 'wall',
        store='eel tubs', fire='brazier side', hall='wet traps', window='trap mending', back='family chest', end='selling baskets', bed='bed side', head='second bed', landing='oilskins', upwindow='net twine', upend='from Giovesse')
planned('HomeUpperGateHerbDryer', "Two herb dryers. The deep sill is covered with leaves to be turned, bunches hang from every beam on both floors, and the bed is the one place with nothing over it.", 'Tsalla-Mei', 'wall east',
        store='fresh cut', fire='brazier side', hall='eating table', window='turning sill', back='family chest', end='dried and tied', bed='bed side', head='second bed', landing='string and sacking', upwindow='upper sill', upend='winter herbs')
planned('HomeCastleGateTollHouse', "Two toll clerks from two gates. Marcia's end is counted and stacked, Teeka-Vel's is broken seals pinned to a board; the toll money is under both their beds' eyes.", 'Marcia Tullus', 'wall east',
        store='broken seals', fire='brazier side', hall='eating table', window='counting desk', back='tally chest', bed='two beds', head='clothes', landing='lanterns', upwindow='seal books',
        more=[('eel basket tallies', -5.8, 1.6, 0, 2.6, 1.6, None), ('gate gear', -5.8, 1.6, 3.4, 2.6, 1.6, None), ('confiscated bales', 6.0, 1.6, 0, 2.0, 1.6, None)])


def one(job):
    name, see = job
    d = HERE / 'rooms' / name
    ROOMS[name]().write()
    from io import StringIO
    from contextlib import redirect_stdout
    said, out = StringIO(), ROOT / 'work/see' / name
    out.mkdir(parents=True, exist_ok=True)
    with redirect_stdout(said):
        bad = fc.main([str(d), *(['--plan', str(out / 'plan.png')])])
        if see:
            import see as eyes
            eyes.SIZE = (640, 360)                 # to judge by; the gallery's pictures are see.py's own size
            e = eyes.Eye(d)
            for v in [*e.record['views'], *(f"top:{z['zone']}" for z in e.record['zones'])]:
                px = e.top(v[4:]) if v.startswith('top:') else e.view(*e.record['views'][v][:2])
                eyes.Image.fromarray((np.clip(px, 0, 1) * 255).astype('u1')).save(out / (v.replace(':', '-') + '.jpg'), quality=90)
    return name, bad, said.getvalue()


# ---- the shops, then the great rooms: each place by name, x, y, floor, width, depth and the side it backs on ----
planned('Shopfloor', "A general store four generations deep. The counter runs out from the hearth with everything small and stealable behind it; torches, pots and cloth stand where a hand can reach. One basket by the counter is packed for his brother held at Slough Point.", 'Titus Faenius', 'row', more=[
    ('behind the counter', -2.9, 1.6, 0, 2.6, 1.6, 'n'), ('customers', -1.4, -.5, 0, 1.8, 1.2, None), ('red clay pottery', -3.9, -1.9, 0, 1.2, 2.0, 'w'), ('cloth and rope', -2.5, -2.6, 0, 2.0, .9, 's'), ('tools and torches', 2.4, -2.5, 0, 2.8, 1.0, 's'),
    ('provisions', .1, 2.1, 0, 1.8, 1.2, 'n'), ('barrels', 4.0, -2.1, 0, 1.1, 1.6, 'e'), ('stock on the turn', 4.0, 1.9, 1.7, 1.1, 1.0, 'n'),
    ('bed side', -3.2, -1.8, 3.4, 2.4, 1.8, 's'), ('own table', -2.6, .4, 3.4, 2.0, 1.6, None), ('own chest', -2.8, 2.1, 3.4, 2.2, 1.2, 'n'), ('for his brother', -.2, -2.2, 3.4, 1.8, 1.1, 's'), ('order books', 2.6, -2.2, 3.4, 2.6, 1.1, 's'), ('old stock', .1, 2.1, 3.4, 1.5, 1.2, 'n')])
planned('SmithyShop', "A working smithy cut in three by its floor: fire on the left, a clear stone aisle, the sales rail and the armour bench on the right. The Company's half-made banded shield is on the bench; a row of fighters' blades wait their turn with tags on.", 'Gaxeel Ironhand', 'row', more=[
    ('forge side', -2.2, -.5, 0, 1.3, 2.2, 'w'), ('grindstone', -3.0, 1.8, 0, 1.8, 1.4, 'n'), ('coal and scrap', -2.9, -2.5, 0, 2.0, 1.1, 's'), ('armour bench', 3.0, 1.6, 0, 2.0, 1.4, 'n'), ('buyers', 1.2, -.7, 0, 1.2, 2.2, None),
    ('sales rail', 3.1, -1.2, 0, 1.0, 2.0, 'e'), ('blades waiting', 2.9, -2.6, 0, 1.8, .9, 's'), ('bar iron', -.2, 1.8, 0, 1.8, .9, 'n')])
planned('HomeHerbalist', "Marsh Physic. The street end is hers, behind the counter with the jars; the garden end is anyone's, with the alchemy bench in the light and the smell of whatever was hung this morning. Upstairs is a plain room with nothing green in it.", 'Meeh-Sei', 'row', more=[
    ('stove side', -5.0, 0, 0, 1.4, 1.7, 'w'), ('behind the counter', -3.6, -.4, 0, 1.6, 1.6, None), ('stock jars', -4.2, -2.5, 0, 2.6, 1.0, 's'), ('customers', -1.5, -2.3, 0, 2.2, 1.2, 's'), ('baskets from Hixinoag', -4.6, 2.3, 0, 2.0, 1.2, 'n'),
    ('alchemy bench', 4.4, -.9, 0, 1.6, 2.0, 'e'), ('wash trough', 4.9, 1.8, 0, 1.3, 1.6, 'e'), ('drying lines', 2.6, 1.7, 0, 2.6, 2.0, 'n'), ('cut and tied', 2.6, -2.5, 0, 2.4, 1.0, 's'),
    ('bed side', -1.6, -1.8, 3.4, 2.4, 1.9, 's'), ('own chest', -.1, -2.2, 3.4, 1.4, 1.2, 's'), ('own table', -3.0, .4, 3.4, 2.0, 1.6, None), ('clothes', -5.2, -2.2, 3.4, 1.8, 1.3, 's'), ('books', -5.4, 1.6, 3.4, 1.4, 2.2, 'w'), ('roots in sand', 3.6, -2.2, 3.4, 2.8, 1.3, 's'), ('empty jars', 4.6, 1.6, 3.4, 2.4, 1.6, 'n')])
planned('Home25', "The Castle Bank. A caller stands at a counter with nothing on it but a scale and a bell; the strongbox is behind. Three desks upstairs, one for each hand: hers squared off, Yusra's in columns, Wets-the-Ink's spattered. The top floor is hers and has the only soft chair in the building.", 'Flavia Castellan', 'row', more=[
    ('fire side', -3.4, 0, 0, 1.4, 1.6, 'w'), ('bench by the window', -3.2, -2.2, 0, 2.4, 1.3, 's'), ('callers', 0, -.9, 0, 2.0, 1.4, None), ('counter', 2.6, -.2, 0, 1.4, 2.2, None), ('strongbox', 3.8, 1.9, 0, 1.4, 1.6, 'e'), ('folios', 2.3, 2.3, 0, 2.0, 1.2, 'n'), ('coin table', 3.6, -2.2, 0, 1.7, 1.3, 's'),
    ("Yusra's desk", -3.3, -2.1, 3.4, 2.0, 1.5, 's'), ("Wets-the-Ink's desk", -.8, -2.1, 3.4, 2.2, 1.5, 's'), ("her desk", 2.8, -1.9, 3.4, 2.4, 1.6, 's'), ('ledgers', -3.8, 2.0, 3.4, 1.4, 1.6, 'w'), ('meeting table', 6.8, -.2, 3.4, 2.6, 2.2, None), ('old deeds', 6.6, 2.1, 3.4, 2.4, 1.2, 'n'),
    ('bed side', -3.0, -1.9, 6.8, 2.4, 1.9, 's'), ('clothes', -4.0, .3, 6.8, 1.3, 2.0, 'w'), ('dressing side', .2, -2.2, 6.8, 2.2, 1.3, 's'), ('sitting side', 3.3, -1.6, 6.8, 2.4, 2.2, 'e'), ('own table', 3.4, 1.4, 6.8, 2.2, 2.0, 'e')])
planned('Home28', "An eating house for people with half an hour. Two long tables with odd seats, a pot that never empties, and one good shelf dusted every morning for the wine that went down with the Grey Heron.", 'Sabina Hissel', 'row', more=[
    ('pot side', -5.0, -.1, 0, 1.5, 1.7, 'w'), ('kitchen bench', -4.6, -2.3, 0, 2.6, 1.3, 's'), ('stores', -5.0, 2.2, 0, 1.8, 1.4, 'n'), ('serving table', -2.6, -.4, 0, 1.4, 1.8, None), ('first table', .6, -.5, 0, 2.6, 2.2, None), ('second table', 4.0, -.6, 0, 2.6, 2.2, None),
    ('barrels', 5.3, 2.1, 0, 1.6, 1.5, 'n'), ('wine shelf', 3.0, 2.5, 0, 2.2, 1.0, 'n'), ('bowls and bread', 3.6, -2.6, 0, 2.6, .9, 's'),
    ('bed side', -4.6, -1.8, 3.4, 2.4, 1.9, 's'), ('own chest', -5.5, .2, 3.4, 1.3, 1.8, 'w'), ('own seat', -2.7, .4, 3.4, 1.8, 1.5, None), ('flour and roots', 1.6, -2.2, 3.4, 2.8, 1.3, 's'), ('washing', 4.6, -1.4, 3.4, 2.4, 2.2, 'e'), ('broken stools', 4.6, 2.0, 3.4, 2.4, 1.4, 'n')])
planned('Home39', "The fish cutting room. A scrubbed table, a tub each side of it for what is kept and what is not, and the day's catch hung by the tail along the back wall. The fire is only for hot water.", 'the city', 'row', more=[
    ('hot water', -1.9, -.1, 0, 1.0, 1.4, 'w'), ('cutting table', .5, .1, 0, 2.0, 1.5, None), ('hung fish', .7, 1.1, 0, 2.8, .8, 'n'), ('baskets in', 2.4, -.5, 0, 1.1, 1.8, 'e'), ('knives', -.9, 1.0, 0, 1.4, .9, 'n'), ('scraps', -.4, -1.1, 0, 1.4, .8, 's')])
planned('BathInn', "The Blackwood Baths: steam at one end, stew at the other. Wet people come out past the bench with their clothes on it; dry ones eat at the far wall under the stair. The guest's room upstairs is plainly better kept than hers.", 'Junia Seeleesh', 'row', more=[
    ('pool side', -3.2, 0, 0, .9, 3.0, None), ('changing side', -1.1, -2.2, 0, 2.6, 1.2, 's'), ('pot side', -1.4, .7, 0, 1.4, 1.1, None), ('behind the counter', .8, 2.2, 0, 2.0, 1.0, 'n'), ('customers', .5, .2, 0, 1.6, .9, None), ('first table', 1.7, -1.6, 0, 1.8, 1.8, None), ('second table', 4.6, -1.5, 0, 2.6, 2.0, 'e'), ('musician', 5.3, -.2, 0, 1.2, .8, 'e'),
    ('guest room', -1.6, 1.3, 3.4, 2.8, 2.4, 'n'), ('her room', -4.6, 1.4, 3.4, 2.4, 2.4, 'w'), ('gallery seats', -4.6, -2.0, 3.4, 2.4, 1.8, 's'), ('towels drying', -.8, -2.3, 3.4, 3.0, 1.1, 's'), ('linen', 5.0, -1.5, 3.4, 1.6, 1.7, 'e'), ('mud jars', 2.6, -2.3, 3.4, 2.2, 1.1, 's')])
planned('HomeCompany', "The Topal Bay Company. A newcomer meets a desk with a contract on it before anything else, sees the mage's counter on the right and an iron door on the left, and only then the long table in the back where the real talk is. The Master's room overhead is rich and has a bed that somebody else could want.", 'Opilia Cassena', 'row', more=[
    ('fire side', -3.2, .3, 0, 1.4, 1.5, 'w'), ('signing desk', .9, .9, 0, 2.2, 1.6, None), ("mage's counter", 3.0, -2.4, 0, 2.6, 1.0, 's'), ('buyers', 2.6, -.6, 0, 2.2, .9, None), ('spell books', 4.1, -2.5, 0, 1.0, 1.0, 'e'), ("guard's spot", -.8, -1.9, 0, 1.2, 1.4, 'w'), ('strongroom', -3.3, -2.0, 0, 2.2, 1.7, 's'),
    ('cargo samples', 3.0, 2.4, 0, 2.6, 1.1, 'n'), ('company table', 6.2, .3, 0, 2.6, 2.6, None), ('bay charts', 5.4, 2.6, 0, 1.4, 1.6, 'n'),
    ("Master's bed", -3.1, -1.9, 3.4, 2.4, 1.9, 's'), ("Master's clothes", -4.0, .4, 3.4, 1.3, 2.0, 'w'), ("Master's chest", -3.9, 2.3, 3.4, 1.5, 1.4, 'n'), ("Master's desk", .8, -1.9, 3.4, 2.4, 1.7, 's'), ('wine and chairs', 3.3, -1.7, 3.4, 2.4, 2.2, 'e'), ('letters', 3.7, 1.6, 3.4, 1.6, 2.2, 'e')])
planned('Dibellaseum', "The temple. The flower in the floor is left bare so the eye goes over it to the altar, which is crowded with small gifts. She teaches at the west side by the tome case; upstairs the singer has two seats and a stand, and one corner is for people who would rather not be seen praying.", 'the temple of Dibella', 'row', more=[
    ('altar', 0, 2.1, .2, 2.4, 1.4, 'n'), ('kneeling', 0, .9, 0, 1.6, .9, None), ('west benches', -2.0, -3.3, 0, 2.6, 1.4, 's'), ('east benches', 2.0, -3.3, 0, 2.6, 1.4, 's'), ('tome case', -6.4, -2.4, 0, 1.6, 2.4, 'w'), ('spell counter', -4.0, -.8, 0, 1.6, 1.8, None), ('teaching', -5.6, 2.6, 0, 2.6, 1.8, 'n'),
    ('offerings', 5.8, -2.4, 0, 2.4, 2.4, 'e'), ('flowers', -6.4, .6, 0, 1.4, 2.0, 'w'),
    ('choir', -.4, 3.0, 3.4, 3.0, 1.4, 'n'), ('singer', 1.9, 3.0, 3.4, 1.2, 1.4, 'n'), ('private prayer', -5.6, 2.6, 3.4, 2.6, 1.8, 'n'), ('gallery west', -5.6, -2.4, 3.4, 2.6, 2.4, 'w'), ('gallery south', 0, -3.5, 3.4, 4.0, 1.1, 's'), ('candle store', 5.6, -2.4, 3.4, 2.6, 2.4, 'e')])
planned('Vesting', "Temple linen, folded and stacked, a little more of it than one priestess needs. Two rolled beds are behind the lowest pile and the bread is fresh, though nobody is said to eat here.", 'the temple of Dibella', 'row', more=[
    ('vestments', -2.0, .7, 0, 1.6, .9, 'n'), ('linen press', 1.9, -.4, 0, 1.4, 1.4, 'e'), ('two rolls of bedding', -2.4, -1.1, 0, 1.3, 1.0, 'w'), ('stores with bread', -.3, -1.2, 0, 2.0, .8, 's'), ('standing room', .3, .1, 0, 1.6, 1.2, None), ('changing side', 1.5, .7, 0, 1.6, .9, 'n')])
planned('Retreat', "A cell with a narrow bed, a bench, eleven books and a chest. The one thing in it that is not needed is a flower in a cup, and it is today's.", 'Calvia Ennodius', 'row', more=[
    ('bed side', -1.4, .1, 0, 2.2, 1.5, 'n'), ('prayer bench', 1.0, .1, 0, 1.4, 1.2, 'n'), ('books', 2.2, .1, 0, 1.0, 1.6, 'e'), ('own chest', -2.1, -1.0, 0, 1.2, .8, 'w'), ('writing sill', .8, -1.0, 0, 1.8, .8, 's')])
planned('Custody', "The custody house. The desk faces the door and the drunk who comes through it; everything a prisoner owned goes up the stairs and behind a gate, in one of two chests that must never be mixed up. The warders share a table they are never at together.", 'the Gideon watch', 'row', more=[
    ("warders' desk", 2.7, -2.0, 0, 1.7, 1.5, 'e'), ('left cell', -1.5, 1.8, 0, 1.6, 1.5, 'n'), ('right cell', 2.9, 1.9, 0, 1.6, 1.4, 'n'), ('search', 0, -1.7, 0, 1.4, 1.2, None), ('inspection', 1.4, .1, 0, 2.6, .8, None),
    ("Gaius's bunk", .2, -1.9, 3.4, 2.4, 1.5, 's'), ("Seeka-Neth's bunk", .2, 1.9, 3.4, 2.4, 1.5, 'n'), ('shared table', -.5, 0, 3.4, 1.8, 1.6, None), ('weapon rack', -1.8, -2.2, 3.4, 1.4, 1.0, 's'), ('stolen goods', 3.2, -1.6, 3.4, 1.6, 1.6, 'e'), ("prisoners' things", 3.2, 1.6, 3.4, 1.6, 1.6, 'e')])
planned('Archive', "The Hall of Records. Paper comes in over the counter, is copied under the east window and never leaves the west end again. One desk is cleared; the other has a rubbing of a lintel under the deed he should be copying.", 'Lucan Severinus', 'row', more=[
    ('intake', -1.7, -1.1, 0, 1.8, 1.3, None), ('waiting bench', -3.0, -2.4, 0, 1.8, 1.0, 's'), ('new papers', -3.0, 1.7, 0, 1.8, 1.4, 'n'), ('first copy desk', 2.6, -2.2, 0, 2.2, 1.2, 's'), ('second copy desk', 2.4, -.3, 0, 1.8, 1.4, None), ('dry stacks', 2.6, 2.0, 0, 2.6, 1.2, 'n'), ('rolls', -.6, 2.2, 0, 1.6, .9, 'n'), ('east shelves', 3.6, .8, 0, 1.0, 1.6, 'e')])
planned('HearingHall', "The courthouse. Benches stop well short of the bench, so whoever is speaking stands alone on the round in the floor. The case files are on the east side where the clerk can reach them without crossing the court; the Hist-cutting case has its own table and has had it a season.", 'the civic court', 'row', more=[
    ('front hall', 0, -10.8, 0, 3.0, 1.8, 's'), ('west benches', -1.0, -4.6, 0, 1.4, 6.0, None), ('east benches', 1.0, -4.6, 0, 1.4, 6.0, None), ('witness', 0, 1.8, 0, 1.8, 1.4, None), ('escort', -3.2, 1.6, 0, 1.4, 1.8, 'w'), ('waiting west', -3.4, -6.0, 0, 1.2, 4.0, 'w'), ("clerk's desk", 3.2, 2.0, 0, 1.6, 2.2, 'e'), ('case files', 3.3, 6.8, 0, 1.4, 3.0, 'e'), ('Hist-cutting case', 3.3, -3.0, 0, 1.4, 2.4, 'e'), ("judge's bench", 0, 5.9, .5, 2.6, 1.6, 'n'), ('behind the bench', 0, 8.9, 0, 3.0, 1.4, 's'),
    ("judge's desk", 0, 8.6, 3.4, 2.8, 1.8, 's'), ("judge's books", 3.2, 7.4, 3.4, 1.4, 3.0, 'e'), ("judge's chair", -3.2, 7.6, 3.4, 1.4, 2.6, 'w'), ('copy desks', 3.2, -4.8, 3.4, 1.6, 4.0, 'e'), ('old cases', -3.2, -4.8, 3.4, 1.6, 4.0, 'w'), ('upper front', 0, -11.0, 3.4, 4.0, 1.6, 's')])
planned('CouncilSeat', "The mansion where nobody lives any more. Five good chairs on the far side of a floor with nothing on it: a petitioner has the whole star to cross. The wings are where the work is done, west for paper and east for people, and a governor's fine furniture has been put to use in all of them.", 'the civic council', 'row', more=[
    ("Speaker's chair", 0, 3.4, 0, 2.2, 1.6, 'n'), ("councillors' west seats", -3.0, 3.3, 0, 2.8, 1.5, 'n'), ("councillors' east seats", 3.0, 3.3, 0, 2.8, 1.5, 'n'), ("clerk's desk", 5.6, 2.4, 0, 2.0, 1.8, 'e'), ('west public benches', -3.6, -3.3, 0, 3.6, 1.4, 's'), ('east public benches', 3.6, -3.3, 0, 3.6, 1.4, 's'), ("merchant councillor's table", -6.6, .8, 0, 1.4, 1.8, 'w'),
    ('west cloaks', -11.4, 3.2, 0, 3.0, 1.6, 'n'), ('west shelves', -15.6, 1.8, 0, 2.0, 3.0, 'w'), ('dispatch desk', -13.0, -8.4, 0, 2.6, 1.8, None), ('copy room', -13.0, -12.2, 0, 3.0, 2.0, 's'), ('paper store', -16.4, -10.0, 0, 1.2, 3.4, 'w'),
    ('ushers', 13.0, -8.4, 0, 2.4, 1.8, None), ('visitors waiting', 13.0, -12.4, 0, 3.4, 1.8, 's'), ('east cabinet', 15.6, 1.8, 0, 2.0, 3.0, 'e'), ('gifts to the city', 11.4, 3.2, 0, 3.0, 1.6, 'n'), ('tea things', 16.4, -10.0, 0, 1.2, 3.0, 'e'),
    ('council table', 0, 1.8, 4.1, 5.0, 2.6, None), ("council clerk", -5.9, 1.8, 4.1, 1.8, 1.8, 'w'), ('gallery south', 0, -3.6, 4.1, 5.0, 1.3, 's'), ('minute room', -13.4, 2.6, 4.1, 3.4, 2.2, 'n'), ('minute books', -16.4, -.2, 4.1, 1.2, 2.6, 'w'), ('private letters', -13.2, -10.4, 4.1, 2.6, 2.2, None), ('west loft shelves', -16.4, -9.6, 4.1, 1.2, 3.4, 'w'),
    ('receiving room', 13.0, -10.4, 4.1, 3.2, 2.6, None), ('wine table', 16.4, -9.6, 4.1, 1.2, 3.0, 'e'), ("governor's old study", 13.6, 2.4, 4.1, 3.4, 2.4, 'n'), ('portrait wall', 16.4, -.2, 4.1, 1.2, 2.6, 'e')])
planned('RuctionHall', "The Ruction Ring. The floor is bare sand and stays so. Round it are benches worn by the same backs, a table where the odds are chalked, and at each fighter's side a stool, a bucket and a heap of torn linen. The fixer's screen is at the far end, where a man can be seen to walk to it.", 'Drusus Faleria', 'row', more=[
    ('west corner stool', -10.0, 2.6, 0, 1.4, 1.2, 'w'), ('west bandages', -10.0, -2.6, 0, 1.4, 1.2, 'w'), ('east corner stool', 10.0, 2.6, 0, 1.4, 1.2, 'e'), ('east slops', 10.0, -2.6, 0, 1.4, 1.2, 'e'), ('watchers southwest', -5.4, -8.2, 0, 2.6, 1.4, None), ('watchers southeast', 5.4, -8.2, 0, 2.6, 1.4, None), ('watchers northwest', -5.4, 8.2, 0, 2.6, 1.4, None),
    ('betting table', 5.4, 8.0, 0, 2.4, 1.6, None), ("fixer's counter", 0, 10.2, 0, 2.2, 1.0, 'n'), ('customers', 0, 8.2, 0, 1.8, 1.0, None), ('quay cargo', -2.6, 9.9, 0, 1.6, 1.2, 'n'), ('locked goods', 2.6, 9.9, 0, 1.6, 1.2, 'n'), ('drink barrels', -8.2, -6.0, 0, 1.6, 1.6, None)])


def main(argv):
    for plan in PLANNED.values():                      # their furniture comes when its pieces are in the table
        plan().write()
    names = [a for a in argv if not a.startswith('-')] or list(ROOMS)
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(one, [(n, '--see' in argv) for n in names]))
    print(''.join(s for _, _, s in got) + f'{sum(not b for _, b, _ in got)} of {len(got)} rooms without a fault')
    return int(any(b for _, b, _ in got))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

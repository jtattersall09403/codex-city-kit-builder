"""The furniture of Gideon's rooms, room by room: python cities/gideon/interior/furnish.py [ROOM...] [--see]

Writes `uses` into each room.json and the whole of furnish.json, then checks every room named (all of them with no name), four at a time. `--see` also
draws each into work/see/<Room>, with its plan. A room is a short list of groups and what is its own. A group is what comes back from room to room (a
sleeping corner, a table with its seats, a wall of stores), told who it is for. Nothing here gives a position in the room: a part is named once in
`uses`, and everything stands by a part or by another thing.
"""
import collections
import hashlib
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from math import cos, radians, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / 'kits/core'), str(HERE)]
from furnish import check as fc                                          # noqa: E402
from furnish.put import needs                                            # noqa: E402

ROOMS = {}
KINDS = dict(WatchCellar='store', Shopfloor='shop', SmithyShop='works', HomeHerbalist='shop', Home25='office', Home28='inn', Home39='works', BathInn='inn', HomeCompany='office', Dibellaseum='temple', Vesting='store', Custody='guard', Archive='office', HearingHall='hall',
             CouncilSeat='hall', RuctionHall='ring')                                   # how full a room is meant to be goes by this; the rest are homes
OPEN = {'WatchCellar': [dict(id=f'old-stone-{z}-{w}'.lower(), at=f'zone:{z}', wall=w, why='bare stone of the old watch: whoever lifts the hatch is meant to see an empty cellar') for z, w in ('An', 'As', 'Aw', 'Bn', 'Be', 'Bs', 'Bw')],
        'RuctionHall': [dict(id='sand', at='zone:A', why='the fighting floor: nothing stands or hangs there')],
        'HearingHall': [dict(id='the-round', at='zone:A', why='the open floor before the judge: whoever is heard stands on it alone, and the public benches stop short of it')],
        'HomeCastleGateTollHouse': [dict(id='board-wall', at='zone:A', wall='n', why='the long boards on this wall are built, with the tally sticks and lost things on them')],
        'Home39': [dict(id='wet-wall', at='zone:A', wall='s', why='the wall beside the door is where the water and scales are thrown when the room is washed down, so nothing is kept on it')],
        'CouncilSeat': [dict(id='stair-wall', at='zone:B', wall='s', why='the stairs come up before the bare lengths of this wall, so nobody can stand there to hang anything'),
                        dict(id='star', at='zone:A', wall='middle', why='the public floor: petitioners and their witnesses stand on the star, before the chairs')]}
BARE_FLOOR = {'RuctionHall': (-7.5, -7, 7.5, 7, -.3), 'HearingHall': (-2.1, -.8, 2.1, 7.6, .4)}      # (from, to, no higher than): nothing at all stands there but a seat
FACE = {'CouncilSeat': 'Petitions'}                # the view that shows what the room is, where the fullest one does not
PILLAR = ('Home24', 'Home29')
PIECES = fc.table()['pieces']
WORDS = {                                          # the words the rooms are written in: the shared table's, or a run of goods where the thing itself is a loose one
    'bed': 'narrow bed', 'good bed': 'fine narrow bed', 'good chair': 'fine chair', 'plain stool': 'high stool', 'plain bench': 'long bench', 'settle': 'long bench',
    'candle': 'table candle', 'table lamp': 'table candle', 'standing lamp': 'candle stand', 'wall lamp': 'wall candle', 'ceiling lamp': 'candle lantern', 'hanging lantern': 'candle lantern',
    'table': 'square table', 'side table': 'end table', 'low table': 'end table', 'work bench': 'narrow table', 'low cupboard': 'dresser', 'show case': 'fine chest', 'standing shelf': 'mid shelf',
    'small crate': 'crate', 'large crate': 'crate', 'sack pile': 'sack', 'small barrel': 'store barrel', 'basket': 'deep basket', 'small stove': 'brazier', 'iron pot': 'iron cooking pot', 'slate': 'small hanging',
    'shield': 'row tools .6 @1.6', 'crossed blades': 'row tools .8 @1.6', 'quern': 'row kitchen .7',
    'bucket': 'row household .5', 'tub': 'row household .8', 'timber stack': 'row stores 1.6', 'bale': 'row stores .9', 'plant pot': 'row household .5', 'lectern': 'end table', 'easel': 'row household .7',
    'tool rail': 'row tools 1 @1.5', 'pan rail': 'row kitchen 1 @1.5', 'candle rack': 'row household .8 @1.7', 'hanging cloth': 'row clothes 1 @1.6', 'hanging net': 'row tools 1 @1.6'}
HOLDS = {'store barrel': 'food', 'cupboard': 'kitchen', 'dresser': 'kitchen', 'wardrobe': 'clothes', 'chest of drawers': 'clothes'}
SMALLER = {'small table': 'saxhleel small table', 'long table': 'square table', 'square table': 'round table', 'round table': 'end table', 'fine square table': 'fine round table', 'narrow table': 'end table', 'desk': 'end table', 'long bench': 'chair', 'chair': 'high stool',
           'fine chair': 'chair', 'armchair': 'fine chair', 'bookcase': 'low shelf', 'mid shelf': 'low shelf', 'low shelf': 'small low shelf', 'small low shelf': 'wall shelf', 'wardrobe': 'chest of drawers', 'chest of drawers': 'night table',
           'cupboard': 'dresser', 'dresser': 'end table', 'end table': 'night table', 'household chest': 'small chest', 'fine chest': 'small chest', 'woven rug': 'small rug', 'tapestry': 'small hanging', 'cloak pegs': 'small hanging',
           'firewood': 'short firewood', 'sack': 'tied sack', 'store barrel': 'wide jar', 'candle stand': 'candle lantern'}      # what stands there where the first does not fit
ALIKE = {'table': ('table', 'container'), 'store': ('store', 'shelf')}      # an end table does for a table, and it opens
HANGS = {'cloak pegs': 1.5, 'wall shelf': 1.5, 'tapestry': 1.55, 'wall candle': 1.75, 'shield': 1.7, 'crossed blades': 1.75}       # the middle of a thing on the wall, where it is not 1.6 m
SETTLED = Path(os.environ.get('SETTLED', HERE / 'settled.json'))                    # where along its wall each thing was found to fit, written by --settle


def room(fn):
    ROOMS[fn.__name__] = fn
    return fn

OURS = HERE / 'ours.json'                                                          # the made pieces (furniture.py) of each room: what each stands in for, what was added, what gave way

class Fit:
    """One room as it is furnished: its parts, its things, and who owns what stands in it."""

    def __init__(self, name, about, owner):
        self.name, self.about, self.owner, self.uses, self.things, self.free, self.side = name, about, owner, [], [], [], {}
        self.kept = []
        self.short = False                         # written in short lines: its walls are shared out and settled
        self.off = 0                               # how far things keep off a wall that is not flat: a hull with its ribs
        self.need = f'room-{name.lower()}'
        self.spots = [q.get('id') for q in json.loads((HERE / 'rooms' / name / 'room.json').read_text())['reserves']]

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
        """The household's one main chest. Nothing lies on its lid, which opens: `on`, what they keep by it, hangs on the wall over it, clear of the lid."""
        self.add(id, 'small chest', 'container', self.by(part, along), why, owner=self.owner, contents='household', lock=0, must=True, serves=[self.need])
        if on:
            self.row(f'{id}-top', part, 'household', .5, on, 'few', height=1.6)

    def shelf(self, id, part, holds, why, kind='kitchen', amount='some', along='middle', height=1.45):
        """A shelf on the wall and what stands on it."""
        self.hang(id, 'wall shelf', part, why, along, height, 'store')
        self.goods(f'{id}-things', id, kind, amount, holds)

    # ---- a room in short lines
    def lines(self, text):
        """Rows in short lines, one a thing. PART is a name in `uses`; the first thing on a part is what seats and lamps after it mean.
            part > piece : why = goods amount what lies on it        its back to the part's wall, or in the middle where the part has no wall
            part > row kind width [@height] : what and why           goods along the wall, or on it at that height
            part < side piece : who, why                             a seat at the part's table (side front, back, left, right; < or > after it for an end)
            part ^ piece : why                                       on the part's table
            part * kind amount : what                                goods on something built
            walls > piece : why      more > row kind width : what      what may hang on any wall found blank, or lie wherever the floor is bare
        `!` before a part: the room cannot do without it, and it serves the need. `#n` after a piece: locked, n hard."""
        self.short, first = True, {}
        for line in filter(None, (q.strip() for q in text.split('\n'))):
            head, _, tail = line.partition(' : ')
            tail, _, lies = tail.partition('= ')
            tail = tail.strip() or f"for {lies.split(' ', 2 if not lies.startswith('for sale') else 3)[-1]}"
            must = head.startswith('!')
            head = head.lstrip('!')
            mark = next(m for m in (' > ', ' < ', ' ^ ', ' * ') if m in head)
            part, what = (q.strip() for q in head.split(mark))
            what, _, lock = what.partition(' #')
            pre, word = what.split(' ', 1) if mark == ' < ' else ('', what)
            what = f"{pre} {'chair' if word in ('plain stool', 'plain bench') and mark == ' < ' else WORDS.get(word, word)}".strip() + (f' #{lock}' if lock else '')
            if part in ('walls', 'more'):              # kept for wherever a wall is found blank, or a floor bare
                self.kept.append((part, what, tail))
                continue
            if part not in self.side and part not in self.spots:
                raise ValueError(f'{self.name}: no part is called {part!r}')
            slug = lambda w: f"{part} {w}".replace("'", '').replace(' ', '-').lower()
            new = lambda w: next(i for i in [slug(w), *(f'{slug(w)}-{k}' for k in range(2, 99))] if i not in {r['id'] for r in self.things})
            serves = dict(must=True, serves=[self.need]) if must else {}
            if mark == ' * ':
                kind, amount = what.rsplit(' ', 1)
                self.goods(new('goods'), part, kind, amount, tail)
            elif mark == ' ^ ':
                self.add(new(what), what, 'light' if self.lit(what) else 'dressing', dict(on=first[part], where=[.88, .8]), tail)
            elif mark == ' < ':
                side, seat = what.split(' ', 1)
                who, _, why = tail.partition(', ')
                put = dict(at=first[part], side=side.rstrip('<>'), **({'slide': -.9 if side[-1] == '<' else .9} if side[-1] in '<>' else {}))
                self.add(new('seat'), seat, 'seat', put, why or f'a place at the {part}', must=True, user=who)
            elif what.startswith('row '):
                *kind, wide = what[4:].split()
                height = None
                if wide.startswith('@'):
                    height, wide = float(wide[1:]), kind.pop()
                self.row(new('goods'), part, ' '.join(kind), float(wide), tail, along='middle', height=height)
            else:
                what, _, lock = what.partition(' #')
                q = PIECES[what]
                kind, i = q['kind'], new(what)
                role = 'light' if q.get('light') else {'shelf': 'store', 'hearth': 'station', 'small': 'dressing', 'hung': 'dressing', 'over': 'dressing', 'rug': 'dressing'}.get(kind, kind)
                more = dict(user=self.owner) if kind in ('station', 'table') and must else {}
                if kind == 'container':
                    more = dict(owner=self.owner, lock=int(lock or 0), contents=HOLDS.get(what, 'household'))
                if kind == 'seat':
                    who, _, tail = tail.partition(', ')
                    more, tail = dict(user=who), tail or f'a seat at the {part}'
                if kind == 'over':
                    put = dict(over=part, where=[.5, .5])
                elif kind == 'hung':
                    put = self.by(part, 'middle', 'hung', height=HANGS.get(what, 1.6))
                elif kind == 'bed':
                    put = dict(fills=part) if part in self.spots else self.by(part)
                    who, _, rest = tail.partition(', ') if tail.startswith('@') else ('@' + self.owner, '', tail)
                    more, tail = dict(user=who[1:]), rest
                elif self.side.get(part) is None or kind == 'rug':
                    put = dict(middle=part)
                else:
                    put = self.by(part)
                self.add(i, what, role, put, tail, **more, **serves)
                if kind != 'rug':
                    first.setdefault(part, i)
            if lies:
                kind, amount, holds = re.match(r'(for sale|\S+) (few|some|full) (.*)', lies).groups()
                self.goods(f'{i}-holds', i, kind, amount, holds)
        return self

    def spread(self):
        """Things on one stretch of wall side by side, then each where --settle found it to fit."""
        found = json.loads(SETTLED.read_text()).get(self.name, {}) if SETTLED.exists() else {}
        for key in ('against', 'hung') if self.short else ():
            walls = {}
            for r in self.things:
                if key in r['put'] and r['put'].get('along') == 'middle':
                    walls.setdefault((r['put'][key], r['put']['in']), []).append(r)
            for rows in walls.values():
                for n, r in enumerate(rows):
                    r['put']['along'] = round((n + .5) / len(rows), 2) if key == 'hung' or len(rows) == 1 else round(n / (len(rows) - 1), 2)
        ours = json.loads(OURS.read_text()).get(self.name, {}) if OURS.exists() else {}
        for step in (found, ours):                     # where it fits; then which of them is a piece of our own making, and what gave way to one
            for r in self.things:
                if r['id'] in step:
                    r.update(step[r['id']] or dict(put=None))
            self.things += [dict(r) for r in step.get('+', []) if r['id'] not in {q['id'] for q in self.things}]
        gone = {r['id'] for r in self.things if r['put'] is None}
        self.things = [r for r in self.things if r['id'] not in gone and not {r['put'].get(k) for k in ('on', 'at')} & gone]

    def lit(self, piece):
        return bool(PIECES[piece].get('light'))

    def write(self):
        self.spread()
        for r in [q for q in self.things if q.get('piece') == 'iron cooking pot']:      # it has ears to hang by: it hangs in a frame over the fire, never on a floor
            if 'fire' not in {u['use'] for u in self.uses}:
                self.use('fire', FIRES[self.name][1], (.8, .8), None)
            self.things.insert(self.things.index(r), dict(id='pot-frame', piece='pot frame', role='store', put=dict(middle='fire', faces='s' if self.name == 'BathInn' else 'e'), why='the pot hangs from its hooks'))
            r['put'] = dict(on='pot-frame')
        for r in self.things:                          # a table with a drawer that opens has something in the drawer
            if PIECES.get(r.get('piece'), {}).get('kind') == 'container' and not r.get('contents'):
                r.update(role='container', owner=r.get('owner') or self.owner, lock=0, contents='household')
        u = USES.get(self.name) or dict(gives='', on='')
        for r in self.things if 'locked' in u['gives'] else ():         # what the table calls locked is locked
            if r['id'] in u['on'].split('; ') and r.get('contents') and not r.get('lock'):
                r['lock'] = 2
        shelf = {r['id'] for r in self.things if PIECES.get(r.get('piece'), {}).get('kind') == 'shelf'}
        for r in self.things:                          # a top has a few things laid loose, as Skyrim's have six to eight; only a shelf is packed
            if r['role'] == 'goods' and r['put'].get('on') in {q['id'] for q in self.things} - shelf and r['amount'] == 'full':
                r['amount'] = 'some'
        d = HERE / 'rooms' / self.name
        rec = json.loads((d / 'room.json').read_text())
        rec['uses'] = self.uses
        if self.name in HEARTHS:                       # docs/fire-kit.md; its light stands before the mouth
            x, y = HEARTHS[self.name]
            rec['fires'] = [dict(id='hearth', kind='hearth', at=[x, y, .15], width=.86, light=True, light_at=[round(x + .75, 2), y, .8], shadow=True, fixture='built in')]
        if self.name in FIRES:
            kind, at, width, light = FIRES[self.name]
            rec['fires'] = [dict(id=kind, kind=kind, at=list(at), width=width, light=True, light_at=list(light), shadow=True, fixture='built in')]
        lit = np.array([q['at'] for q in fc.lamps(rec)] or [(0, 0, -99)])
        reach = np.array([q.get('radius', fc.REACH) for q in fc.lamps(rec)] or [0])
        many = lambda at: int((np.linalg.norm(lit - (np.array(at) + (0, 0, 1)), axis=1) < reach).sum())
        for u in rec['uses']:                          # five lights at most reach a place before its own lamp: it is moved a step where more do
            if many(u['at']) > 5 and u['use'] not in ('fire', 'ledge') and 'boards' not in u['use']:
                x, y, z = u['at']
                near = sorted((round(float(np.hypot(a, b)), 2), round(x + float(a), 2), round(y + float(b), 2)) for a in np.arange(-1.6, 1.7, .1) for b in np.arange(-1.6, 1.7, .1))
                u['at'] = next(([a, b, z] for d, a, b in near if d <= 1.6 and many((a, b, z)) <= 5), u['at'])
        for q in rec['lights'] if self.name in ('CouncilSeat', 'HearingHall') else ():      # the great halls' lamps say what they are
            if q.get('size') == dict(CouncilSeat=.34, HearingHall=.621)[self.name]:
                q['kind'] = 'hanging lamp'
        # as pack.py writes it, so that only `uses` and `fires` change
        (d / 'room.json').write_text(json.dumps(rec, separators=(',', ':')).replace('},{', '},\n{').replace(',"', ',\n"', 1) + '\n')
        if self.things:
            (d / 'furnish.json').write_text(json.dumps(dict(room=self.name, **OWNER.get(self.name, {}), kind=KINDS.get(self.name, 'hold' if self.name.endswith(('Hold', 'Cabin')) else 'home'), about=self.about, use=USES[self.name]['use'], open=USES[self.name]['open'], gives=USES[self.name]['gives'], things=self.things,
                                                              left_free=[*self.free, *(dict(id=f"{r['id']}-full", at=r['id'], why='its weapons are fixed to it') for r in self.things if r.get('piece') == 'weapon rack'), *OPEN.get(self.name, [])])))


# whose room it is, and which side of the owner's business it shows, as the programme's table says
OWNER = {r['room']: {k: r[k] for k in ('whose', 'side') if r.get(k)} for r in json.loads((HERE.parent / 'programme.json').read_text())['rooms'] if r.get('whose')}


# What every building is for: who has it, its use before and now, when its door is open ('-': locked, or a boat's own), what a player can do or take there, the
# things of the room it sits on, the record that supports it, and what the people and stock records follow. A give is a service, a quest, a chest our rows say
# is locked, a thing worth taking, or word of a place that has one. A view, or a trade only watched, is none.
USES = """
Archive | Lucan Severinus | office | shop | 8-18 | buy or read books and copies of old deeds; a skill book on the stacks | intake-goods; east-shelves-bookcase-holds | he copies what the court files and knows old inscriptions; nobody else in the city sells books | he works here 8-18, not 9-17; gains a bookseller's stock
BathInn | Junia Seeleesh | inn | inn | always | food and drink, a rented bed, a cooking pot; her locked takings | her-room-small-chest | place record: the inn's food, its bed and its pot |
CoastHold | the Soulrest coaster | boat | boat | - | a locked chest somebody paid extra to hide; Soulrest cargo a thief can take | load-13 | the pilot takes passengers to Soulrest on this boat, so a player is already aboard | the chest load-13 is a locked container
CouncilSeat | the council: Aurelia Hul-Keeth, Cassius Nerva | hall | hall | 8-18 | a trainer: Cassius Nerva, Speech; the Speaker's locked letters | private-letters-fine-chest | place record: the Expert Speech trainer | Cassius is here 8-13 only
Custody | Captain Arrius, Gaius Torquis, Seeka-Neth | jail | jail | always | the jail: a sentence served, or broken out of; stolen goods and a prisoner's own things, both locked | evidence-stol-household-chest; evidence-plcn-household-chest | the city keeps written law and a watch |
Dibellaseum | Calvia Ennodius, Ysolde Marrec | temple | temple | always | a blessing at the altar; Restoration and Illusion spells for sale; a trainer: Calvia Ennodius, Restoration | - | place record: the blessing, the spells and the trainer |
HearingHall | Hortensia Vel | court | court | 8-18 | a quest: a letter is handed to the judge at her seat; sealed orders, locked | judges-chair-end-table; judges-books-strongbox | the Company's quests end one way at this court |
Home14 | Ma'zahra | home | store | 6-20 | a way on: her road map marks the waystation where bandits hold a carter and their chest | parcels-to-deliver-wall-map | she drives the old roads; Nine Reeds Waystation has the bandits and the chest | the carters' store, open while she is at the gate; a note on the map
Home15 | Dips-the-Wick | home | shop | 14-18 | candles, torches and lamp oil for the ruins, and offerings, for sale | finished-candles-mid-shelf-holds | he dips the temple's candles and already sells at its door | temple door 8-13, here 14-18; gains a small stock
Home16 | Ovinius Calo | home | shop | 15-20 | relics, old silver and carved stone bought and sold; a locked case; a locked chest of maps and money | viewing-table-square-table-holds; locked-case-fine-chest; digging-gear-household-chest | he buys what the diggers carry back; the room already has his viewing table | his stall hours 6-14 stay as the main quest needs; gains a trader's stock
Home17 | Oleen-Ta | home | shop | 14-18 | alchemy ingredients by the basket, more than her stall has; a locked chest of seed, its key on the nail above | stall-baskets-goods; seed-chest-small-chest | she sorts all that Hixinoag sends | stall 8-13, here 14-18; one trader with one stock, in two places
Home18 | Cassius Nerva | home | shop | 14-19 | a dealer in costly things: spice, wine, silver, jewellery; he also teaches Speech here; bribes he turned down, locked | bargaining-table-square-table-holds; council-papers-small-chest | a spice broker, and the room is laid out for a buyer | mansion 8-13, here 14-19; gains a trader's stock
Home19 | Ysolde Marrec | home | home | - | a Speech skill book beside her stool | - | she sings and speaks for a living, and a skill book belongs where its owner has the skill | one book
Home20 | Heem-Tolu | home | guest house | always | a free bed for anyone waiting for the rootworm; the deed to the Hist garden, locked | spare-beds-narrow-bed; cupboard-side-cupboard | she keeps the rootworm stop; the room below is already the riders' | new bed, free to all; her own floor things stay hers
Home21 | Pullus Deeh | home | shop | 6-12 | a bakery: bread, flat bread and flour over the counter | bread-to-go-out-small-low-shelf | he bakes for the arcade and already sells at the arena | bakes and sells here 6-12, the arena stand after 13 as now
Home22 | Ri'shana | home | store | 8-12 | Khajiit goods with her pots: sugar, spice, red clay flasks; a locked chest, her takings | pots-in-straw-goods; bed-side-small-chest | she trades up from the Onkobra on the coaster | here 8-12, market 13-18, so that the Spice market has a seller all day; gains a small stock a traveller can use
Home23 | Faendir | home | home | - | a way on: a dead courier's last letter, which tells where his strongbox stands | own-things-small-chest | he runs the letters; Aldanus Watchtower has the courier's strongbox | the letter is in the chest; no new quest
Home24 | Smokes-the-Eel | home | workshop | 12-17 | smoked eel and fish for sale where they are smoked | smoked-eels-goods | he smokes it here and sells it at the fish court | fish court 6-11, here 12-17
Home25 | Flavia Castellan, Yusra at-Hadri, Wets-the-Ink | bank | bank | 8-18 | the bank's locked strongbox, the hardest lock in the city | strongbox-fine-chest | the counting house of the Leyawiin trade |
Home26 | Vibius Tsaxi | home | workshop | 14-18 | the spice mill sells what a cook needs: salt, flour, spice, greens and seed | stall-produce-goods | he grinds the garden ward's seed here | stall 8-13, here 14-18
Home27 | Earanwe | home | trainer | 20-22 | a trainer: Earanwe, Destruction, on her practice floor; a warded chest, locked; a Conjuration skill book on the shelf that pupils may use | lesson-table-long-table; warded-chest-household-chest; book-wall-bookcase-2-holds | the Company's mage; the room has a lesson table and scorched targets | gains Journeyman training; at the Company house 8-19, here 20-22
Home28 | Sabina Hissel | eating house | eating house | 10-21 | hot food and drink at the shared tables; a locked chest, her share | own-chest-household-chest | she serves stew and Leyawiin bread to the arcade | gains a food seller's stock; the door is open 10-21
Home29 | Faustina Ree | home | shop | 14-18 | patched boots, cloaks and light armour sold cheap; robes pilgrims never fetched | pilgrims-cloaks-goods; boots-waiting-goods | she mends pilgrims' and fighters' gear | arena bay 8-13, here 14-18; gains a second-hand stock
Home30 | Gaxeel Ironhand | home | home | - | a Smithing skill book with his tools | river-things-household-chest | the city's smith, and a skill book belongs where its owner has the skill | one book
Home31 | Lucan Severinus | home | home | - | a way on: his rubbing of the lintel at Dorianth, with the family's strongroom marked on his plan | his-own-desk-desk-holds | he walks out to copy that lintel; Dorianth has the strongroom chest | a note on his own desk
Home32 | Captain Severus Arrius | home | office | 8-20 | the watch's report room: a way on to the smugglers at Gideon South Watch, pinned on his map and written in the day's report | bay-map-wall-map; report-table-square-table-holds | he rows down to South Watch himself when they grow bold | open 8-20; he hears reports 18-20; the floor above is his own
Home33 | Hortensia Vel | home | home | - | the judge's private letters, in a locked chest of drawers | dressing-side-chest-of-drawers | the city's judge |
Home34 | Neeta Kur | home | guest house | 13-20 | a pilgrim's bed to let; baskets of herbs for sale | dyed-reed-narrow-bed; herbs-to-sell-goods | she already sells to pilgrims at the Pilgrim court | Pilgrim court 7-12, here 13-20; lets one bed, cheaper than the baths
Home35 | Hamid al-Tarik | home | trainer | 20-22 | a trainer: Hamid al-Tarik, One-handed, at the straw post in the net loft; his pay and a spare key to the Company's strongroom, locked | net-loft-straw-post; bed-side-small-chest | a Redguard sellsword with practice blades and an empty loft | gains Journeyman training; Company house 8-19, here 20-22
Home36 | Aurelia Hul-Keeth | home | home | - | the Speaker's family things, in a locked cabinet | family-cabinet-fine-chest | the richest household in the city |
Home37 | Uta-Meeh | home | shop | 8-18 | boots, gloves and leather for sale; she buys hides | finished-pairs-mid-shelf-holds | she makes the watch's boots, and buys hides from Nul-Sakeesh | already works here 8-18; gains a stock
Home38 | Tavius Sharp-Tooth | home | store | 6-11 | salt fish and eel by the barrel, for the road; the toll receipts and the money with them, locked | salt-fish-goods; larder-chest-small-chest | he buys all the Olvani catch and hates the toll | here 6-11, fish court 12-17, after Smokes-the-Eel leaves it; the small chest is locked
Home39 | Okeel-Wan | workshop | workshop | 6-18 | raw fish, roe and scales for sale, to cook or to brew | hung-fish-goods | he fishes the moat and cuts the catch here | gains a small stock, sold 13-17
Home40 | Drusus Faleria | home | hideout | - | the fixer's own store: two locked chests, one of them what he is owed | linen-chest-household-chest; locked-shelf-small-chest | he buys what is stolen; the pilgrims' wash room is his cover |
Home41 | Khajiit-Who-Strikes | home | home | - | her stake for the next fight, in a locked chest | wraps-chest-small-chest | the Ring's novice; its fighters play for stakes | the small chest is locked
HomeCastleBankFactors | Nuxal-Tei, Varro Hixeet | home | home | - | customs seals and what was taken at the quay, locked | customs-chest-household-chest | the harbour's officer lives here |
HomeCastleBankTallyHouse | Yusra at-Hadri, Wets-the-Ink | home | home | - | the bank's tallies of who owes what, locked | tally-chest-household-chest | the bank's two clerks live here |
HomeCastleGateTollHouse | Marcia Tullus, Teeka-Vel | home | office | 6-20 | the toll money, locked, one floor below where they sleep | tally-chest-household-chest | the two gates' toll is counted here | open 6-20; the clerks are at the gates by day
HomeCompany | Opilia Cassena, Earanwe, Nuxal-Tei, Hamid al-Tarik | hall | hall | 8-20 | a quest: the player signs on with the Company; Destruction and Conjuration spells for sale; the locked strongroom | signing-desk-desk; strongroom-household-chest | the Company's quests begin and end here |
HomeDyer | Dyes-Her-Hands | home | shop | 8-18 | a clothier: dyed shirts, gowns, hoods and cloaks | vat-side-small-low-shelf | she dyes the weaver's linen; nobody else in the city sells clothes | already works here 8-18; gains a clothier's stock, the weaver's work with it
HomeHerbalist | Meeh-Sei | shop | shop | 8-20 | potions and herbs for sale; an alchemy bench anyone may use | - | place record: the apothecary and her bench |
HomeUpperGateEelSeller | Neetra-Ussa, Okeel-Wan | home | home | - | a way on: a letter from her family at Giovesse about the gaoler's chest under the old castle | family-chest-small-chest | her family came from Giovesse, which has that chest | the letter is in the chest, unlocked
HomeUpperGateHerbDryer | Tsalla-Mei, Hul-Xeeth | home | shop | 7-17 | dried herbs for potions, sold off the drying beams | dried-and-tied-goods | Hul-Xeeth dries them here all day | he sells here while she is at the gate; the two sell from one stock
HomeWeaver | Gemma Ruso | home | workshop | 8-18 | she buys linen, flax and cloth from anyone; her fine linen, in a locked chest | finished-linen-household-chest | she weaves for the baths and the temple | already works here 8-18; buys cloth, sells through the dyer
Lodge1 | Jeela-Ruus, Paxa | home | home | - | pearls and old coins the boy has dived up, in the basket of floats | floats | he fishes from the landing all day | a few small finds, in plain sight
Lodge2 | Hixal | home | workshop | 8-18 | arrows for sale: bone heads on reed shafts | needles | he cuts bone and reed to fine points already; no shop here has arrows as its trade | already works here 8-18; gains a fletcher's stock
Lodge3 | Weesha-Tel | home | workshop | 8-18 | waxed hoods, cloaks and gloves of canoe cloth for sale | cloth; hoods | she stitches canoe cloth and wax thread | already works here 8-18; gains a small stock
Lodge4 | Seeks-Kesh | home | home | - | his channel chart, which shows where the bay's wrecks lie; the ferry money, locked | chart-rolls; chest | he pilots every coaster through the channels | the chart lies with the chart rolls; the chest is locked
Lodge5 | all the lodges | cookhouse | public | always | a cooking pot anyone may use, with fish and roots there for the taking | - | the one fire of the water district | the door is never locked; the food is nobody's
Lodge6 | Tsux-Nei | home | workshop | 8-18 | finished cord and the roper's money, in a locked chest | chest | he dresses the fibre for the roper's cord | the chest is locked
Lodge7 | Ree-Sheeh | home | trainer | 12-18 | a trainer: Ree-Sheeh, Alchemy; remedies for sale; an Alchemy skill book | remedies-things; racked | she tends the Hist cutting and works the lodges' only burner | herb boat 6-11, here 12-18; gains Journeyman training and a small stock
Lodge8 | Moon-Shell | home | workshop | 8-18 | bows and staves for sale; a way on: his drawings of the slip at Pelaxis | racked; rolls | he shapes long blades on a shaving horse and paddles out to Pelaxis | already works here 8-18; gains a bowyer's stock
Lodge9 | Uxith-Tal | home | workshop | 5-21 | her teacher's ledgers of every ship lost in the bay, in a locked chest | sealed | she writes the tide's ledger | the station is open while she watches
PlaitCabin | the visiting canoe family | boat | boat | - | river pearls and shells for trade, in a lidded basket | basket-3 | river people carry what they trade | a few small finds in one basket
Retreat | Calvia Ennodius | home | home | - | a Restoration skill book among her eleven; her letters, locked | own-chest-small-chest | she teaches Restoration | one book; the chest is locked
RiverCabin | the Soulrest coaster | boat | boat | - | the captain's locked strongbox | strongbox | the takings of the Soulrest run |
RuctionHall | Drusus Faleria | fighting hall | fighting hall | 14-4 | a quest: the fights; Drusus Faleria buys stolen goods; his locked goods | locked-goods-household-chest | the Ring, and the city's one fence |
SaltHold | the Salt lighter | boat | boat | - | iron bars by the ladder, light enough to steal | iron | she carries salt and iron up the river | the bars can be picked up; taking them is theft
Shopfloor | Titus Faenius | shop | shop | 8-20 | general goods for sale; his locked takings | behind-the-counter-small-chest | place record: the general trader |
SmithyShop | Gaxeel Ironhand | shop | shop | 8-20 | arms, armour and iron for sale; a forge, a grindstone and an armour bench | - | place record: the smith and his four stations |
Vesting | the temple of Dibella | store | store | always | a quest: two people in hiding stand and talk to the player; the temple's offering chest, locked | vestments-small-chest | the priestess hides people here until a boat takes them |
WatchCellar | the smugglers | hideout | hideout | - | the smugglers' strongroom chest, locked; the tally that says which night | strongroom-chest-household-chest; counting-table-desk-holds | the programme gives it to the ring that Gideon South Watch serves | it is under the old watch, not in the city
"""
USES = {r[0]: dict(zip(('who', 'before', 'use', 'open', 'gives', 'on', 'because', 'follow'), r[1:])) for r in ([c.strip() for c in line.split('|')] for line in USES.strip().split('\n'))}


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
    f.row('own-box', 'own things', 'household', .6, 'a box with a lid that lifts off: her other dress, his winter shirt half mended')
    f.hang('pegs', 'cloak pegs', 'own things', 'her rain cloak and his', height=1.85)
    f.store('catch-1', 'wide basket', 'own things', 'his catch goes to the cookhouse in it', .15)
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
    f.goods('cutting', 'block', 'tools', 'some', 'a knife, a chisel and the bone he is cutting')
    f.goods('needles', 'needle bench', 'for sale', 'full', 'arrows: bone heads by size in a shell at one end, reed shafts in bundles at the other, and the pegs he began with')
    f.goods('bundles', 'bundle rack', 'tools', 'full', 'split reed in bundles, the oldest in front')
    f.table('eating side', dict(right=('Hixal', 'his own'), **{'front': ('a buyer', 'a fisher sits here to try a needle')}), 'one bowl, one cup and a carved peg somebody has ordered',
            'he clears it only to eat', amount='few', along=.3)
    f.hang('patterns', 'flat basket', 'eating side', 'the first mesh he ever knotted is stretched in it', height=1.5)
    f.hang('mould', 'flat basket', 'bed head', 'a sieve for bone dust', height=1.3)
    f.chest('own things', 'by the door, where he can see it from the block', 'folded linen')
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
    f.goods('stitching', 'mending rail', 'tools', 'some', 'twine, wax, a leather glove and the shirt she is on')
    f.goods('patches', 'cutting rack', 'tools', 'some', 'patches cut and waiting')
    f.table('eating side', {'right': ('Weesha-Tel', 'hers, by the door'), 'left': ('a boatman', 'whoever brings a torn sail sits here')}, 'a bowl, a cup and a boatman\'s coins',
            'as far from the cloth as food can be', amount='few', along=.3)
    f.shelf('bowls', 'eating side', 'bowls and a jar of salt fish', 'over the table', amount='few', height=1.55)
    f.chest('own things', 'beside the door', 'her own dress, patched like the sails')
    f.hang('pegs', 'cloak pegs', 'own things', 'two cloaks a boatman has not paid for', height=1.85)
    f.add('cloth-shelf', 'open shelf', 'store', f.by('cloth store', 'right'), 'whole cloth folded by colour, on the wall under the east window', user='Weesha-Tel', serves=[f.need], must=True)
    f.goods('cloth', 'cloth-shelf', 'for sale', 'full', 'waxed coats, hats and gloves, folded, and hanks of twine')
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
    f.table('eating side', {'front': ('Seeks-Kesh', 'his, the door in sight'), 'right': ('a skipper', 'a skipper sits here to fix the hour')}, 'bread, river fish and a cup',
            'by the door, for a man who eats and goes')
    f.chest('own things', 'the ferry money, the first thing to hand by the door; he has the key', 'a dry shirt')
    f.hang('pegs', 'cloak pegs', 'stores', 'oiled cloaks for the deck', .3, height=1.45)
    f.add('charts', 'open shelf', 'store', f.by('chart shelf'), 'his own marks for every channel in the harbour', user='Seeks-Kesh', serves=[f.need], must=True)
    f.goods('chart-rolls', 'charts', 'papers', 'full', 'rolled channel charts, a few clay jars, and shells to hold them flat')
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
    f.chest('own things', 'by the door: the finished cord and the roper\'s money; he has the key', 'his cleaner shirt')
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
    f.goods('weighing', 'weighing bench', 'tools', 'full', 'a mortar, a scoop, leaf in heaps')
    f.goods('racked', 'herb rack', 'for sale', 'full', 'dry leaf, bark and roots for the boat, in bundles')
    f.add('still', 'still', 'dressing', dict(on='weighing bench', where=[.9, .5]), 'it drips while she weighs')
    f.table('eating side', {'right': ('Ree-Sheeh', 'hers'), 'front': ('someone with a cough', 'someone with a cough sits here')}, 'a bowl, a cup of something bitter, a root half peeled',
            'near the door, for those who only want a word', along=.3)
    f.shelf('remedies', 'eating side', 'small jars for the people who come to the door', 'over the table, in her reach and out of theirs', 'for sale', 'some', height=1.55)
    f.chest('own things', 'behind the bed', 'a clean apron for the garden')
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
    f.goods('racked', 'paddle rack', 'for sale', 'full', 'bows, staves and paddles, short and long')
    f.table('drawing side', {'right': ('Moon-Shell', 'his'), 'front': ('a boatman', 'a boatman who asks about the drawings is not let go soon')}, 'a hull drawn on bark, a bowl on top of it, a cup',
            'he eats over his drawings', goods='papers')
    f.shelf('models', 'hull wall', 'three hulls whittled from offcuts', 'where he sees them from the horse', 'household', 'some', height=1.5)
    f.store('rolls', 'scroll chest', 'rolled drawings', 'eleven trips to Pelaxis, rolled', 'right')
    f.chest('own things', 'by the door', 'a pillow')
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
    f.goods('signals', 'signal shelf', 'tools', 'some', 'a horn, a lantern and a whistle')
    f.table('eating side', {'right': ('Uxith-Tal', 'hers, so that she can still see the shelf'), 'front': ('a pilot', 'a pilot sits here to be told the hour')}, 'one bowl, one cup',
            'she eats when the tide lets her', amount='few', along=.3)
    f.shelf('cup-shelf', 'eating side', 'dried fish, meal and the pilot\'s cup', 'over the table', height=1.55)
    f.add('ledgers', 'open shelf', 'store', f.by('old ledgers'), 'the tide for thirty years, by moon', user='Uxith-Tal', serves=[f.need], must=True)
    f.goods('ledger-rows', 'ledgers', 'papers', 'full', 'ledgers and tied rolls in order')
    f.store('sealed', 'scroll chest', 'sealed years', 'her teacher\'s ledgers, not to be opened with wet hands', .35)
    f.chest('own things', 'by the door', 'a folded coat')
    f.store('water', 'tall jar', 'water side', 'its level is marked with the hour the last tide turned', .9)
    f.beside('wet', 'wide basket', 'water side', 'water', 'left', 'wet cloths from the morning signals')
    f.hang('pegs', 'cloak pegs', 'sleeping side', 'the cloak she wears on the shelf outside', height=1.85)
    f.hang('star', 'woven star', 'own things', 'her own, begun and not finished', height=1.6)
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
    f.row('gear-1', 'gear side', 'tools', .8, 'rope and a paddle', along=.1)
    f.row('gear-2', 'gear side', 'tools', .7, 'a fish basket that needs a new rib, and the twine for it', 'some', along=.95)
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
    f.goods('strongbox-top', 'strongbox', 'household', 'few', 'a folded coat')
    f.table('chart table', {'front': ('the captain', 'the captain\'s, back to the hull')}, 'the chart to Soulrest held flat by two shells, a cup, a pen', 'at the window, for the light', goods='papers')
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
    for i, (piece, part, why, along) in enumerate([
            ('tall jar', 'aft port', 'lamp oil, its neck tied down', 0.), ('wide jar', 'aft port', 'resin', .5), ('murk jar', 'aft port', 'a small one, wrapped', 1.),
            ('deep basket', 'aft starboard', 'dried herb', 0.), ('wicker basket', 'aft starboard', 'reed cloth, folded', .4), ('deep basket', 'aft starboard', 'more herb', .7), ('net basket', 'aft starboard', 'floats', 1.),
            ('sack', 'mast port', 'rice, the heaviest thing aboard, by the mast', .1), ('tied sack', 'mast port', 'rice', .4), ('tied sack', 'mast port', 'beans, slipped off the pile', .7), ('sack', 'mast port', 'rice', 1.),
            ('crate', 'fore port', 'lamps, its paper says; it is locked, and somebody paid extra; the captain has the key', .1), ('crate', 'fore port', 'bowls; the lid is not nailed down yet', .8), ('fish basket', 'fore port', 'empty, going home', .5),
            ('crate', 'mast starboard', 'candles', .9), ('rope coil', "ship's stores", 'the spare line', .3)]):
        f.store(f'load-{i + 1}', piece, part, why, along)
    f.row('straw', 'mast port', 'stores', .5, 'odd small jars pushed in where they fit', 'some', along=.55)
    f.row('late', 'fore port', 'for sale', .6, 'what came aboard last', 'full')
    f.store('cask-1', 'store barrel', 'mast starboard', 'smoked eel for Soulrest', .35, must=True, serves=[f.need])
    f.store('water', 'tall jar', "ship's stores", 'drinking water', 1., must=True, serves=[f.need])
    f.beside('water-2', 'wide jar', "ship's stores", 'water', 'left', 'and more of it')
    f.row('rope', "ship's stores", 'tools', .6, 'a coil of rope, a mallet, a paddle with a split blade', 'some', along=.25)
    f.free.append(dict(id='hull', at='zone:A', why='the hull leans over the cargo, and a load is never stacked above the rings that hold it'))
    return f


@room
def SaltHold():
    f = Fit('SaltHold', "The hold of a lighter that carries two things: salt up the river and iron with it. Sacks lie level along both sides outside the battens, the better salt is in kegs at the two ends, and the iron is by the ladder. "
            "It is the plainest room in the city, and the evenness of the load is what a visitor sees.", 'Salt lighter')
    f.off = .05
    f.use('aft end', (-2.6, 0, 0), (1.9, 1.2), 'w')
    f.use('aft north', (-2.6, .3, 0), (1.6, 1.2), 'n')
    f.use('aft south', (-2.1, -.3, 0), (2.4, 1.2), 's')
    f.use('north side', (.2, .3, 0), (2.4, 1.2), 'n')
    f.use('south side', (.8, -.3, 0), (3.0, 1.2), 's')
    f.use('fore end', (3.2, .1, 0), (2.0, 1.2), 'e')
    f.row('salt-1', 'aft south', 'stores', 1.0, 'salt in sacks, one course high', along=.6)
    f.row('kegs', 'aft north', 'stores', .6, 'the better salt in kegs, as many as leave a way past', along=.0)
    f.row('salt-4', 'south side', 'stores', 1.0, 'salt in sacks, as many as opposite', along=.7)
    f.row('iron', 'north side', 'tools', .95, 'iron in bars laid along the boat, low and next to the ladder where it is lifted out first', along=1.)
    f.things[0].update(must=True, serves=[f.need])
    f.row('bow', 'fore end', 'stores', .6, 'kegs at the bow, to trim her')
    for i, (piece, part, why, along) in enumerate([('tied sack', 'aft south', 'a sack that split and was tied again', 1.), ('tied sack', 'south side', 'salt', 0.), ('sack', 'north side', 'salt, not yet stowed', .2),
                                                   ('rope coil', 'fore end', 'the mooring line, wet', .2), ('deep basket', 'aft end', 'the shovel and the scoop live in it', .5), ('wide jar', 'fore end', 'drinking water', .9), ('crate', 'aft north', 'nails, for the smith', .9)]):
        f.store(f'load-{i + 1}', piece, part, why, along)
    f.free.append(dict(id='hull', at='zone:A', why='salt is stowed low, so that the lighter does not roll'))
    return f


# ---------------------------------------------------------------- the houses: what each part is for, until their furniture is in the table
# Each shape names its places once: (x, y, floor, width, depth, the wall it is against). The stair goes up the north side, the fire is at the west end.
# the stair cuts a narrow house in two: what needs room stands in its east part, the bed along the end wall upstairs, and only hung things by the stair
ROW = dict(fire=(-3.5, -.3, 0, 1.2, 1.6, 'w'), bench=(1.8, .6, 0, 1.7, 1.5, 'n'), hall=(0, -.7, 0, 2.4, 1.2, 's'), north=(3.5, .75, 0, 2.0, 1.3, 'n'), south=(2.9, -.7, 0, 2.6, 1.4, 's'),
           end=(3.9, .1, 0, 1.3, 2.4, 'e'), bed=(-3.6, -.4, 3.4, 1.9, 1.9, 'w'), head=(-3.0, -.95, 3.4, 1.2, .9, 's'), landing=(.2, -.8, 3.4, 3.0, 1.1, 's'), upnorth=(3.4, .7, 3.4, 2.2, 1.3, 'n'),
           upsouth=(3.6, -.7, 3.4, 2.0, 1.3, 's'), upend=(3.9, 0, 3.4, 1.3, 2.4, 'e'))
SHAPES = dict(
    row=ROW,
    long={**ROW, 'fire': (-5.1, -.2, 0, 1.2, 1.6, 'w'), 'bench': (-4.2, -.8, 0, 2.6, 1.2, 's'), 'hall': (-1.4, -.8, 0, 2.4, 1.2, 's'), 'north': (2.2, .7, 0, 2.6, 1.4, 'n'), 'south': (4.0, -.8, 0, 2.6, 1.4, 's'),
          'end': (5.5, 0, 0, 1.3, 2.4, 'e'), 'bed': (4.8, -.5, 3.4, 2.4, 1.7, 's'), 'head': (5.0, .7, 3.4, 2.2, 1.3, 'n'), 'landing': (0, -.8, 3.4, 3.0, 1.1, 's'), 'upnorth': (-4.6, .7, 3.4, 2.2, 1.3, 'n'),
          'upsouth': (-5.0, -.8, 3.4, 2.2, 1.3, 's'), 'upend': (-5.5, 0, 3.4, 1.3, 2.4, 'w')},
    single=dict(fire=ROW['fire'], bench=(-3.0, -.7, 0, 2.0, 1.2, 's'), hall=ROW['hall'], west=(-3.2, .8, 0, 2.0, 1.3, 'n'), north=(-.3, .8, 0, 2.8, 1.3, 'n'), bed=(3.0, .5, 0, 2.4, 1.7, 'n'), south=ROW['south'], end=ROW['end']),
    small=dict(west=(-2.4, -.2, 0, 1.2, 1.8, 'w'), front=(2.45, .75, 0, 1.2, 1.3, 'e'), sink=(1.3, .3, 0, 1.4, 1.4, 'n'), end=(2.5, -.5, 0, 1.1, 1.3, 'e'), bed=(-2.1, -.4, 3.4, 1.8, 1.9, 'w'),
               head=(-1.5, -.95, 3.4, 1.2, .9, 's'), upsouth=(1.5, -.8, 3.4, 2.2, 1.2, 's'), upend=(2.4, .3, 3.4, 1.2, 2.0, 'e')),
    square=dict(fire=(-2.1, -1.1, 0, 1.4, 1.8, 'w'), bench=(-1.5, -2.0, 0, 2.2, 1.4, 's'), table=(.6, -.2, 0, 2.5, 2.5, None), east=(2.4, -.2, 0, 1.3, 2.6, 'e'), corner=(2.0, 2.2, 0, 1.9, 1.5, 'n'), door=(2.4, -2.4, 0, 1.2, 1.2, 'e'),
                bed=(-1.5, -2.0, 3.4, 2.4, 1.9, 's'), head=(-2.4, -.3, 3.4, 1.3, 2.0, 'w'), upsouth=(1.6, -2.2, 3.4, 2.4, 1.5, 's'), upend=(2.4, .4, 3.4, 1.3, 2.8, 'e')),
    deep=dict(fire=(-3.6, -.2, 0, 1.5, 1.8, 'w'), bench=(-3.2, -2.1, 0, 2.4, 1.5, 's'), back=(-3.6, 2.2, 0, 1.8, 1.5, 'n'), table=(-.8, -.4, 0, 2.6, 2.6, None), south=(2.8, -2.2, 0, 2.6, 1.5, 's'), east=(3.9, 0, 0, 1.4, 2.8, 'e'),
              north=(2.6, 2.2, 0, 3.0, 1.5, 'n'), bed=(-3.1, -2.0, 3.4, 2.4, 1.9, 's'), head=(-3.9, .3, 3.4, 1.4, 2.2, 'w'), landing=(.1, -2.3, 3.4, 2.4, 1.3, 's'), upsouth=(3.2, -2.2, 3.4, 2.4, 1.5, 's'), upend=(3.9, .2, 3.4, 1.4, 2.8, 'e'),
              upnorth=(3.4, 2.2, 3.4, 2.2, 1.5, 'n')))
SHAPES['wide'] = {k: (x - 1.6 if x < -3 else x + 1.6 if x > 2 else x, *q) for k, (x, *q) in SHAPES['deep'].items()}
SHAPES['yard'] = {k: (x, y * 1.55 if abs(y) > 1.9 else y, *q) for k, (x, y, *q) in SHAPES['deep'].items()} | {'bed': (-.1, -3.6, 3.4, 2.4, 1.9, 's')}
# a house in the town wall: its door is at x = -1.8, its deep window over the other half, a store beyond the fire arch
WALL = dict(store=(-4.2, 1.5, 0, 1.2, 2.2, 'w'), shelves=(-4.3, 3.1, 0, .9, .3, None), fire=(-3.0, 2.6, 0, 1.2, 1.1, 'n'), hall=(1.0, 2.5, 0, 1.5, 1.6, 'n'), window=(2.0, .9, 0, 2.2, 1.2, 's'), back=(2.6, 2.7, 0, 1.4, 1.2, 'n'), end=(2.8, 1.6, 0, 1.2, 2.2, 'e'),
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
# the work ledges and troughs built under the south windows, measured: the middle, how wide, how deep
LEDGES = {'Home14': (-1.59, -2.73, 2., .65), 'Home15': (-1.56, -2.73, 2., .7), 'Home16': (-4.75, -1.32, 1.5, .25), 'Home17': (-3.15, -2.73, 2., .7), 'Home18': (-4.77, -2.73, 2., .7), 'Home19': (3.11, -2.73, 1.9, .7),
          'Home20': (-3.15, -4.35, 2., .65), 'Home21': (-3.14, -2.73, 2., .65), 'Home22': (-3.15, -1.33, 1.5, .3), 'Home23': (3.17, -1.29, 1.5, .3), 'Home24': (1.34, .63, 1.4, .25), 'Home25': (-3.16, -2.73, 2., .7),
          'Home26': (-3.14, -2.73, 2., .7), 'Home27': (-3.17, -2.75, 2., .65), 'Home28': (-4.77, -2.71, 2., .7), 'Home30': (-1.56, -2.73, 2., .7), 'Home32': (-3.16, -2.73, 2., .7), 'Home33': (-3.16, -2.75, 2., .65),
          'Home34': (-3.15, -2.73, 1.9, .7), 'Home35': (-1.56, -2.73, 2., .65), 'Home37': (3.17, -1.27, 1.5, .35), 'Home39': (-1.61, -1.33, 1.5, .3), 'Home40': (3.17, -1.33, 1.5, .3), 'Home41': (3.17, -1.27, 1.5, .35),
          'HomeCastleBankFactors': (2.08, .48, 1.9, .35), 'HomeCastleBankTallyHouse': (-2.03, .48, 1.9, .35), 'HomeCastleGateTollHouse': (-2.02, .48, 1.9, .35), 'HomeUpperGateEelSeller': (2.08, .48, 1.9, .35),
          'HomeUpperGateHerbDryer': (-2.08, .45, 1.9, .35)}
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
    if name in HEARTHS:
        f.use('fire', (*HEARTHS[name], .15), (.8, .86), None)
    if name in LEDGES:                                 # what the builder set under the south windows
        x, y, w, d = LEDGES[name]
        f.use('ledge', (x, y, 0), (w, d), 's')
    return f


def planned(name, *a, **k):
    """A house whose furniture waits for its pieces: only its parts are written."""
    PLANNED[name] = lambda: home(name, *a, **k)


PLANNED = {}
TEXT = {}                                          # a planned house's furniture in short lines (Fit.lines); without any, only its parts are written


def rows(name, text):
    TEXT[name] = text
    ROOMS[name] = lambda: PLANNED[name]().lines(text)


planned('Home14', "A carter who is home three nights a week. The big back shed is hers and is full of tack, hay and spare wheels; she lives at the fire end of the front room with one good cushion and a lamp from every town on her road.", "Ma'zahra", 'deep',
        fire='cook side', table='eating table', bench='harness bench', south='boots and cloaks', north='parcels to deliver', east='road gear',
        more=[('bed side', -4.6, 2.1, 0, 2.6, 1.8, 'n'), ('hay and wheels', 10.6, .6, 0, 3.0, 1.8, 's'), ('tack wall', 8.8, 2.9, 0, 2.4, 1.6, 'n')])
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
planned('Home20', "The rootworm's pool is in her care, and so is the deed to the Hist garden. The square room below is for riders waiting to leave, with red clay trodden in; the deed is in the cupboard, and the case papers have a table to themselves upstairs.", 'Heem-Tolu', 'yard',
        fire='cook side', bench='kitchen bench', back='clay-stained gear', table='riders\' table', south='cupboard side', east='waiting bench', north='riders\' baggage', bed='bed side', head='family things', landing='case papers', upsouth='garden seed', upend='spare beds')
planned('Home21', "A baker. Flour, trough, oven peel and cooling racks take the ground floor in the order he uses them, so he can work it half asleep; he sleeps directly over the oven.", 'Pullus Deeh', 'deep',
        fire='oven side', bench='kneading bench', back='flour store', table='cooling racks', south='bread to go out', east='eating table', north='skewers and baskets', bed='bed side', head='own things', landing='clean aprons', upsouth='sacks up from the damp', upend='empty trays')
planned('Home22', "One room, shared with her pots. Red clay from the Onkobra delta stands in straw down the whole north wall; the book stitcher's frame by the fire holds her shawls now.", "Ri'shana", 'single',
        fire='cook side', bench="stitcher's frame", west='tea things', north='pots in straw', bed='bed side', south='eating table', end='stall gear')
planned('Home23', "A courier who is hardly here. Downstairs is boots, cloak, a map and a door he can reach quickly; the letters are upstairs in a chest, sorted by road.", 'Faendir', 'row',
        fire='cook side', bench='eating table', hall='boots and cloak', north='road map', south='packing bench', end='bow and quiver', bed='bed side', head='own things', landing='letters by road', upnorth='lost letters', upsouth='letter chest')
planned('Home24', "An eel smoker, and it is in the walls. Split eels hang over the stair, green wood is stacked wherever there is floor, and he sits by the brine trough to gut.", 'Smokes-the-Eel', 'small',
        west='green wood', sink='gutting trough', end='smoked eels', head='own things', upsouth='hooks and strings', upend='second smoking',
        more=[('eating table', 2.2, .4, 0, 2.0, 2.0, 'e'), ('bed side', -2.45, -.02, 3.4, 2.2, 2.7, 'w')])
planned('Home26', "The old spice mill, grinding the garden ward's seed. The quern has the middle of the bench, sacks come in at one side and go out at the other, and there is a fine dust on everything but the bed.", 'Vibius Tsaxi', 'deep',
        fire='cook side', bench='quern bench', back='sieves', table='eating table', south='seed grain', east='meal in sacks', north='stall produce', bed='bed side', head='own things', landing='seed drawers', upsouth='seedlings', upend='dried gourds')
planned('Home27', "The Company's mage, in a rope splicer's house she thinks beneath her. Books and a warded chest upstairs, a long practice floor beyond with scorched targets, and below it a proper table for paying pupils.", 'Earanwe', 'deep',
        fire='sitting side', bench='potion bench', back='rope left behind', table='lesson table', south='pupils\' seats', east='book wall', north='dinner side', bed='bed side', head='clothes', landing='writing side', upsouth='warded chest',
        more=[('practice floor', 10.7, -1.8, 3.4, 3.0, 2.0, None)])
planned('Home29', "A mender with one of everything, all of it patched. Boots waiting stand in pairs along the wall, each with a chalk mark; she owns a bed, a stool and good shears.", 'Faustina Ree', 'small',
        sink='wash trough', head='pilgrims\' cloaks', more=[('rags by colour', .6, -.9, 3.4, 1.8, .9, 's'), ('mending table', 2.2, -.4, 3.4, 1.6, 2.0, 'e'), ('own chest', -2.4, -.8, 0, 1.3, 1.3, 'w'), ('padding and wraps', 2.4, -.6, 0, 1.2, 1.3, 'e'), ('boots waiting', 2.4, .5, 0, 1.2, 1.7, 'e'), ('bed side', -2.45, -.02, 3.4, 2.2, 2.7, 'w')])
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
        store='cargo samples', shelves='store boards', fire='store side', hall='dinner table', window='her ledgers', back='customs chest', end='gifts from captains', bed='bed side', head='second bed', landing='clothes', upwindow='window seat', upend='his desk')
planned('HomeCastleBankTallyHouse', "Two clerks who work for the same bank and share a house to save rent. One is neat and one is not, and a visitor can tell whose side is whose from the ink.", 'Wets-the-Ink', 'wall east',
        store='firewood', shelves='store boards', fire='store side', hall='eating table', window='ink-stained desk', back='tally chest', end='old folios', bed='two beds', head='Yusra\'s things', landing='washing', upwindow='neat desk', upend='Wets-the-Ink\'s things')
planned('HomeUpperGateEelSeller', "An eel fisher and an eel seller, very poor. Traps hang wet over the door, tubs stand on the stone, and the two of them eat on an upturned crate by the fire.", 'Neetra-Ussa', 'wall',
        store='eel tubs', shelves='store boards', fire='store side', hall='crate table', window='trap mending', back='family chest', end='selling baskets', bed='bed side', head='second bed', landing='oilskins', upwindow='net twine', upend='from Giovesse')
planned('HomeUpperGateHerbDryer', "Two herb dryers. The deep sill is covered with leaves to be turned, bunches hang from every beam on both floors, and the bed is the one place with nothing over it.", 'Tsalla-Mei', 'wall east',
        store='fresh cut', shelves='store boards', fire='store side', hall='eating table', window='turning sill', back='family chest', end='dried and tied', bed='bed side', head='second bed', landing='string and sacking', upwindow='upper sill', upend='winter herbs')
planned('HomeCastleGateTollHouse', "Two toll clerks from two gates. Marcia's end is counted and stacked, Teeka-Vel's is broken seals pinned to a board; the toll money is under both their beds' eyes.", 'Marcia Tullus', 'wall east',
        store='broken seals', fire='store side', hall='eating table', window='counting desk', back='tally chest', bed='two beds', head='clothes', landing='lanterns', upwindow='seal books',
        more=[('west boards', -6, 3.1, 0, 3.6, .3, None), ('east boards', 5.8, 3.1, 0, 3.2, .3, None), ('his end', 5.9, 1.5, 3.4, 2.4, 2.2, 'e'), ('eel basket tallies', -5.8, 1.6, 0, 2.6, 1.6, None), ('gate gear', -5.8, 1.6, 3.4, 2.6, 1.6, None), ('confiscated bales', 6.0, 1.6, 0, 2.0, 1.6, None)])


SOFT = ('lights reach', 'dark at night', 'it is bare', 'blank for', 'serves this need', 'no bed fills', 'nothing lies on it')      # what a half furnished room is rightly told


def settle(name):
    """Put the things in one after another, the ones the room cannot do without first, each where its line says or the nearest way that has no
    fault; what fits nowhere is left out and said. Then runs of goods are made longer until the room is as full as Skyrim's.
    (name, {id: its put and width, or None for left out}, what is still wrong)"""
    d = HERE / 'rooms' / name
    fit_ = ROOMS[name]()
    fit_.write()
    rec, (solids, drawn) = fc.read_record(d), building(name)
    world, blank = fc.Drawn(drawn, solids), fc.blank
    for how in ('cast', 'inside'):                     # the building stands still: what was once asked of it is remembered
        def ask(*a, _f=getattr(world, how), _seen={}, **k):
            key = (*(hashlib.md5(np.asarray(q, float).tobytes()).digest() for q in a), *k.items())
            if key not in _seen:
                _seen[key] = _f(*a, **k)
            return _seen[key].copy() if hasattr(_seen[key], 'copy') else _seen[key]
        setattr(world, how, ask)
    fc.Drawn = lambda *a: world
    from furnish.put import Room, Unput
    if not hasattr(Room, 'asked'):                     # nor does the check work out twice where the same row stands by the same things
        walked = {}
        Room.asked, put_, stands, under = {}, Room.put, Room.stands, fc.Floors.under

        def put_once(self, row):
            key = (name, json.dumps([row.get('piece'), row.get('put'), row.get('wide'), row.get('role')]), *(str(self.things[n].pose) for n in needs(row) if n in self.things))
            if key not in Room.asked:
                try:
                    Room.asked[key] = put_(self, row)
                except Unput as e:
                    Room.asked[key] = e
            got = Room.asked[key]
            if isinstance(got, Unput):
                raise got
            t = self.things[row['id']] = type(got)(row, got.piece, got.pose, got.on)
            return t

        def stands_once(self, *a):
            key = (name, *(np.asarray(q, float).tobytes() for q in a))
            if key not in Room.asked:
                Room.asked[key] = stands(self, *a)
            return Room.asked[key].copy()

        def under_once(self, t, q, shape):
            key = (name, t.t.row.get('piece'), t.t.row.get('wide'), str(t.t.pose), q)
            if key not in Room.asked:
                Room.asked[key] = under(self, t, q, shape)
            return Room.asked[key]

        def maps_once(self, things):                   # a storey is walked again only when something on that storey has changed
            out = []
            for k, (q, m) in enumerate(zip(self.z, self.bare)):
                here = [t for t in things if len(self.under(t, q, m.shape))]
                key = (k, *sorted(f"{t.t.row.get('piece')} {t.t.row.get('wide')} {t.t.pose}" for t in here))
                if key not in walked:
                    if len(walked) > 120:              # the oldest is forgotten: a great hall's floor is two megabytes
                        del walked[next(iter(walked))]
                    m = m.copy()
                    for t in here:
                        i = self.under(t, q, m.shape)
                        m[i[:, 0], i[:, 1]] = False
                    far = fc.ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] * fc.CELL
                    walked[key] = [fc.ndi.label(far >= w)[0].astype(np.int16) for w in (fc.WIDE, fc.WALK, fc.SLIM)]
                out.append(walked[key])
            return out
        Room.put, Room.stands, fc.Floors.under, fc.Floors.maps = put_once, stands_once, under_once, maps_once
    fit, pieces = json.loads((d / 'furnish.json').read_text()), fc.table()
    before = {r['id']: (dict(r['put']), r.get('wide'), r.get('piece')) for r in fit['things']}

    def look(rows, whole=False):
        fc.blank = blank if whole else lambda *a: []
        bad, room = fc.check(rec, dict(fit, left_free=[f for f in fit['left_free'] if not f['id'].endswith('-full') or f['at'] in {r['id'] for r in rows}], things=[dict(r, put=dict(r['put'])) for r in rows]), solids, pieces=pieces, drawn=drawn)
        bad = [(i, w) for i, w in bad if whole or not any(q in w for q in SOFT) or 'lights reach' in w]
        for i, t in room.things.items():
            lo, hi = min(q[0] for q in t.layers()), max(q[1] for q in t.layers())
            if t.row.get('piece') != 'loom' and any(lo - .1 < e[2] < hi + .1 and np.linalg.norm(np.maximum(np.abs(np.array(e[:2]) - t.middle()) - [t.half(np.array(d)) for d in ((1., 0), (0, 1.))], 0)) < .35 for e in eyes):
                bad.append((i, 'a person standing there would have it in their face'))
            if (b := BARE_FLOOR.get(name)) and t.pose[2] < b[4] and b[0] < t.middle()[0] < b[2] and b[1] < t.middle()[1] < b[3]:
                bad.append((i, 'that floor is kept bare'))
            if t.piece['kind'] == 'hung' and hearth is not None and abs(lo - hearth[2]) < 2 and np.linalg.norm(t.middle() - hearth[:2]) < 1.15:
                bad.append((i, 'it hangs over the mouth of the fire'))
            for w in panes:                            # nor is any part of a window hidden, by what hangs or by a tall piece
                if (t.piece['kind'] == 'hung' or hi - w[2] > -.1 and t.piece['kind'] not in ('over', 'rug')) and lo < w[2] + .6 and hi > w[2] - .6 and fc.Laid(t).plan.distance(fc.Point(w[:2])) < (.55 if t.piece['kind'] == 'hung' else .3):
                    bad.append((i, 'it hides a part of a window'))
        hung = [(i, min(q[0] for q in t.layers()), max(q[1] for q in t.layers()), fc.Laid(t).plan) for i, t in room.things.items() if t.piece['kind'] == 'hung' and 'on' not in t.row['put']]
        for k, (i, lo, hi, p) in enumerate(hung):          # and nothing hangs in front of another hanging
            bad += [(i, f'it hangs across {j}') for j, a, b, q in hung[:k] if min(hi, b) - max(lo, a) > .04 and p.distance(q) < .1]
        return [q for q in bad if whole or q not in was], room

    eyes = [v[0] for v in rec['views'].values()]
    hearth = np.array([*HEARTHS[name], .15]) if name in HEARTHS else None
    panes = [q['at'] for q in fc.lamps(rec) if q['kind'] == 'daylight']
    was = []
    was = [q for q in look([])[0]]                     # what is wrong with the bare room is no fault of a thing put in it

    def goal(room):
        """How many things make it as full as a well filled room of Skyrim's, not as its barest."""
        n, least, most = fc.fullness(room, KINDS.get(name, 'home'))
        return n, least + .6 * (most - least)

    def bare(rows):
        """The stretches of wall over 1.5 m with nothing on them, the longest first."""
        fc.BLANK, was = 1.5, fc.BLANK
        try:
            return [(z, side) for z, side, *_ in sorted(blank(rec, look(rows)[1]), key=lambda q: -q[2])]
        finally:
            fc.BLANK = was

    parts = {u['use']: u for u in rec['uses']}

    def off(t, w):
        """How far a thing has come from the part it was meant for."""
        u = parts.get(w.get('in') or w.get('over') or w.get('middle')) if not isinstance(w.get('middle'), list) else None
        if u is None:
            return 0
        return float(np.linalg.norm(np.maximum(np.abs(t.middle() - np.array(u['at'][:2])) - np.array(u['size']) / 2, 0)))

    def ways(r):
        for short in (0, .6, 1.2) if r['role'] == 'goods' and r.get('wide') else (0,):      # a run may be shorter where there is less wall
            wide = round(r['wide'] - short, 2) if short else r.get('wide')
            if short and wide < .5:
                continue
            for put in walls(r):
                yield put, dict(r, put=put, **({'wide': wide} if wide else {}))
        word = r.get('piece')
        while word in SMALLER and pieces['pieces'][SMALLER[word]]['kind'] in ALIKE.get(r['role'], (pieces['pieces'][word]['kind'],)):
            word = SMALLER[word]
            for put in walls(dict(r, piece=word)):
                yield put, dict(r, put=put, piece=word)
        if r.get('piece') in ('standing shelf', 'mid shelf', 'low shelf', 'bookcase', 'end table') and 'against' in r['put'] and r['role'] != 'container':
            hung = {k: v for k, v in r['put'].items() if k in ('in', 'along')}       # no floor for it: a shelf on that wall
            for put in walls(dict(r, piece='wall shelf', put=dict(hung, hung=r['put']['against'], height=1.5))):
                yield put, dict(r, put=put, piece='wall shelf')
        if r['role'] == 'goods' and 'against' in r['put'] and r['goods'] in ('for sale', 'household', 'kitchen', 'tools', 'clothes'):
            hung = {k: v for k, v in r['put'].items() if k in ('in', 'along')}
            for put in walls(dict(r, put=dict(hung, hung=r['put']['against'], height=1.55))):
                yield put, dict(r, put=put, wide=min(r['wide'], 1.))

    def lights(rows):
        at = [(np.array(l['at']), l.get('radius', fc.REACH)) for l in fc.lamps(rec)]
        _, room = look(rows)
        at += [(np.array([*t.middle(), min(q[0] for q in t.layers()) + .3]), fc.REACH) for t in room.things.values() if t.piece.get('light')]
        return max(sum(np.linalg.norm(np.array(u['at']) + (0, 0, 1) - q) < far for q, far in at) for u in rec['uses'])

    def walls(r):
        w = r['put']
        yield w
        rest = {k: v for k, v in w.items() if k not in ('against', 'hung', 'along', 'beside', 'to', 'gap')}
        for key in ('against', 'hung'):
            if key in w:
                sides = [w[key]] if w[key] else []
                for h in ([w.get('height'), 1.75] if key == 'hung' else [None]):
                    for side in [*sides, *(q for q in 'nesw' if q not in sides)]:
                        for v in (.5, 0, 1, .25, .75, .12, .38, .62, .88) if side in sides else (.5, .05, .95, .25, .75):
                            yield {**rest, key: side, 'along': v, **({'height': h} if h else {})}
                if key == 'against' and r['role'] != 'goods':
                    yield {'middle': w['in']}
                box = parts.get(w['in'])
                for z in rec['zones'] if box else ():  # the walls of the whole floor, as near as they come
                    if abs(z['lo'][2] - box['at'][2]) < 1:
                        near = sorted('nesw', key=lambda q: q not in sides)
                        for side in near:
                            i = side in 'ew'
                            lo, hi = (z['lo'][i] - .5, z['hi'][i] + .5)
                            for v in np.linspace(0, 1, 15):
                                at = hi + (lo - hi) * v if side == 'e' else lo + (hi - lo) * v if side in 'nw' else hi + (lo - hi) * v
                                if abs(at - box['at'][i]) < box['size'][i] / 2 + 1.2:
                                    yield {**rest, key: side, 'in': f"zone:{z['zone']}", 'along': round(float(v), 2), **({'height': w['height']} if w.get('height') else {})}
        if 'fills' in w:
            for slide in (0, .3, -.3, .6, -.6):
                for back in (0, .15, .3):
                    yield {**w, 'back': back, 'slide': slide}
            near = min(parts, key=lambda u: np.linalg.norm(np.array(parts[u]['at']) - next(q['position'][:3] for q in rec['reserves'] if q['id'] == w['fills'])))
            if name in PILLAR:                         # the west wall, behind the pillar
                for v in (0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1):
                    for head in ({}, {'head': 'left'}):
                        yield {'against': 'w', 'in': 'bed side', 'along': v, 'berth': w['fills'], **head}
            for z in [q['zone'] for q in rec['zones'] if abs(q['lo'][2] - parts[near]['at'][2]) < 1]:
                for side in 'wesn':
                    for v in np.linspace(0, 1, 9):
                        for proud in (0, .12, .22):    # a sill's brackets may stand out over it
                            yield {'against': side, 'in': f'zone:{z}', 'along': round(float(v), 2), 'berth': w['fills'], **({'off': proud} if proud else {})}
        if 'over' in w:
            for foot in ({}, {'foot': 2.0}):
                for u in (.5, .2, .8, 0, 1):
                    for v in (.5, .2, .8, 0, 1):
                        yield {**rest, 'where': [u, v], **foot}
        if 'middle' in w:
            steps = sorted(((a, b) for a in (0, .4, -.4, .8, -.8) for b in (0, .4, -.4, .8, -.8)), key=lambda q: abs(q[0]) + abs(q[1])) if r['role'] != 'dressing' else [(0, 0)]
            for by in steps:
                for q in ('ne' if r['role'] == 'table' else 'nesw'):
                    yield {**w, 'faces': q, **({'by': list(by)} if any(by) else {})}
            for q in 'nesw':
                yield {'against': q, 'in': w['middle'], 'along': .5}
            if r['role'] != 'dressing' and isinstance(w['middle'], str):
                yield from walls(dict(r, put={'against': 'n', 'in': w['middle'], 'along': 0}))
        if 'on' in w and 'where' in w:
            for u, v in ((.12, .8), (.88, .2), (.12, .2), (.5, .5)):
                yield {**w, 'where': [u, v]}
        if 'at' in w and r['role'] == 'seat':
            for q in (w['side'], 'front', 'back', 'left', 'right'):
                for v in (0, -.6, .6, -1, 1):
                    yield {**w, 'side': q, 'slide': v, **({'faces': 'away', 'gap': .02} if r['piece'] == 'high stool' else {})}      # a round stool is got onto from the room

    laid = []

    def try_(r, parts_):
        room = Room(rec, world, pieces['pieces'])
        for q in laid:
            if q['role'] != 'goods' or set(q['put']) & {'against', 'hung'}:
                room.put(q)
        there = [fc.Laid(t) for t in room.things.values()]
        for part in parts_:
            for w, q in ways(dict(r, put={**r['put'], 'in': part})):
                try:
                    t = fc.Laid(room.put(q))
                except Unput:
                    continue
                if any(o.flat == t.flat and t.t.on != o.t.id and t.crosses(o) > fc.SKIN for o in there):
                    continue
                if not look([*laid, q])[0]:
                    return q

    out, left = [], sorted(fit['things'], key=lambda r: (0 if 'fills' in r['put'] else 1 if r.get('must') and r['role'] != 'seat' else 2 if r['role'] == 'seat' or not r['put'].get('over') else 3) + 2 * (r['role'] == 'light'))
    names = {r['id'] for r in left}
    while left:
        r = next((r for r in left if not {n for n in needs(r)} & names - {q['id'] for q in laid}), None)
        if r is None:
            out += [f"{r['id']}: what it goes with is not there" for r in left]
            break
        left.remove(r)
        if len(names) > 60:                            # a great hall says how far it is
            print(f'  {name} {len(laid)} of {len(names)}: {r["id"]}', file=sys.stderr, flush=True)
        best, tries = (None, []), 0
        why, said, room = None, collections.Counter(), Room(rec, world, pieces['pieces'])
        for q in laid:
            if q['role'] != 'goods' or set(q['put']) & {'against', 'hung'}:
                room.put(q)
        there = [fc.Laid(t) for t in room.things.values()]
        for put, q in ways(r):
            if r['role'] != 'goods' or set(put) & {'against', 'hung'}:      # the quick questions first
                try:
                    t = fc.Laid(room.put(q))
                    if off(t.t, r['put']) > (1.6 if r.get('must') else .9):
                        why = why or 'there is no place near enough'
                        continue
                except Unput as e:
                    why = why or str(e)
                    continue
                into = next((o.t.id for o in there if o.flat == t.flat and t.t.on != o.t.id and t.crosses(o) > fc.SKIN), None)
                if into:
                    why = why or f'it goes into {into}'
                    continue
            bad, _ = look([*laid, q])
            if not bad and r['role'] == 'light' and lights([*laid, q]) > max(5, lights(laid)):      # room is kept for the lamps that dark places will want
                bad = [(r['id'], 'there are lamps enough about it')]
            if not bad:
                seats = [o for o in left if o['role'] == 'seat' and o['put'].get('at') == r['id']] if set(q['put']) & {'middle', 'against'} else []
                if seats:                              # a table goes where people can also sit at it: the first such place, or the one with most seats
                    got = []
                    here = Room(rec, world, pieces['pieces'])
                    for o in [*(k for k in laid if k['role'] != 'goods' or set(k['put']) & {'against', 'hung'}), q]:
                        here.put(o)
                    for o in seats:
                        for _, c in ways(o):
                            here.things.pop(c['id'], None)
                            try:
                                t = fc.Laid(here.put(c))
                            except Unput:
                                continue
                            if not any(e.flat == t.flat and t.crosses(e) > fc.SKIN for e in map(fc.Laid, [k for i, k in here.things.items() if i not in (c['id'], r['id'])])) and not look([*laid, q, *got, c])[0]:
                                got.append(c)
                                break
                        else:
                            here.things.pop(o['id'], None)
                    tries += 1
                    if best[0] is None or len(got) > len(best[1]):
                        best = q, got
                    if len(got) < len(seats) and tries < 7:
                        continue
                laid.append(q) if not seats else None
                break
            why = why or '; '.join(f'{i}: {w}' for i, w in bad)
            said['; '.join(w for _, w in bad)] += 1
        else:
            u = parts.get(r['put'].get('in')) if best[0] is None else None
            q = try_(r, sorted((k for k in parts if k != r['put']['in'] and abs(parts[k]['at'][2] - u['at'][2]) < 1), key=lambda k: np.linalg.norm(np.array(parts[k]['at']) - u['at']))[:3]) if u and set(r['put']) & {'against', 'hung'} else None
            if q:                                      # no room for it in its own place: the nearest other one on that floor
                laid.append(q)
                continue
            if best[0] is None:
                out.append(f"{'MUST ' if r.get('must') else ''}{r['id']} left out: {why} || {said.most_common(2)}")
        if best[0]:
            laid += [best[0], *best[1]]
            left = [o for o in left if o['id'] not in {c['id'] for c in best[1]}]
    more, spare = [], [k for k in fit_.kept if k[2] not in {r.get('why') for r in laid}]

    for _ in range(16):                                # a blank wall gets the next thing kept for one
        blanks = bare(laid)
        done = False
        for kept in [k for k in spare if k[0] == 'walls']:
            for z, side in blanks:
                piece = kept[1]
                run = piece.startswith('row ')
                kind = 'hung' if run else pieces['pieces'][piece]['kind']
                n = sum(r['id'].startswith('wall-') for r in [*laid, *more])
                r = dict(id=f"wall-{piece.replace(' ', '-')}-{n + 1}", piece=piece, role='store' if kind == 'store' else 'dressing', why=kept[2])
                if run:
                    q_, wide, high = piece[4:].rsplit(' ', 2)
                    r = dict(id=f'wall-goods-{n + 1}', role='goods', goods=q_, amount='full', wide=float(wide), owner=fit_.owner, why=kept[2])
                for v in (.5, .4, .6, .3, .7, .2, .8, .1, .9, 0, 1):
                    q = dict(r, put={'hung' if kind == 'hung' else 'against': side, 'in': z, 'along': v, **({'height': float(high[1:]) if run else HANGS.get(piece, 1.6)} if kind == 'hung' else {})})
                    if look([*laid, q])[0] or (z, side) in bare([*laid, q]) and v not in (.3, .7, .2, .8):
                        continue
                    laid.append(q)
                    more.append(q)
                    spare.remove(kept)
                    done = True
                    break
                if done:
                    break
            if done:
                break
        if not done:
            break
    for _, what, tail in [k for k in spare if k[0] == 'more']:
        room = look(laid)[1]
        n, want = goal(room)
        if n >= want:
            break
        *kind, wide = what.removeprefix('row ').split()
        height = float(wide[1:]) if wide.startswith('@') else None
        wide = float(kind.pop() if height else wide)
        i = f"more-{tail.split()[0].strip(',').lower()}"
        i = next(q for q in (i, *(f'{i}-{k}' for k in range(2, 99))) if q not in {r['id'] for r in laid})
        r = dict(id=i, role='goods', goods=' '.join(kind), amount='full', why=tail, wide=wide, owner=fit_.owner,
                 put={'hung': None, 'height': height} if height else {'against': None})
        q = try_(r, [u for u in sorted(parts, key=lambda u: sum(np.linalg.norm(np.array(t.pose[:3]) - parts[u]['at']) < 2 for t in room.things.values()))])
        if q:
            laid.append(q)
            more.append(q)
    for _ in range(12):                                # fuller, by longer runs of what is kept here already
        _, room = look(laid)
        n, want = goal(room)
        if n >= want:
            break
        grown = False
        for r in [r for r in laid if r['role'] == 'goods' and r.get('wide', 9) < 3.6]:
            for put in list(walls(r))[:10]:
                q = dict(r, wide=round(r['wide'] + .5, 2), put=put)
                if not look([q if o is r else o for o in laid])[0]:
                    laid[laid.index(r)], grown = q, True
                    break
        if not grown:
            break
    for part in [i for i, w in look(laid, True)[0] if 'dark at night' in w]:      # a lamp by each place still dark, the wall before the ceiling
        if not any(i == part and 'dark at night' in w for i, w in look(laid, True)[0]):
            continue
        u = parts[part]
        lamp = dict(id=f"{part.replace(chr(39), '').replace(' ', '-').lower()}-lamp", role='light', why='so that this place can be used after dark')
        for piece, put in [('wall candle', dict(hung=None, height=1.75, **{'in': part})), ('candle lantern', dict(over=part, where=[.5, .5])), ('candle stand', {'against': None, 'in': part})]:
            r = dict(lamp, piece=piece, put=put)
            for w, q in ways(r):
                try:
                    t = Room(rec, world, pieces['pieces']).put(q) if 'on' not in w else None
                except Unput:
                    continue
                if off(t, put) > 1 or look([*laid, q])[0]:
                    continue
                laid.append(q)
                more.append(q)
                break
            else:
                continue
            break
    more = [q for q in laid if q['id'] in {r['id'] for r in more}]
    before.update({r['id']: (r['put'], r.get('wide'), r.get('piece')) for r in more})
    order = [q for q in before]
    laid.sort(key=lambda r: order.index(r['id']))
    bad, _ = look(laid, True)
    now = {r['id']: (r['put'], r.get('wide'), r.get('piece')) for r in laid}
    found = {i: dict(put=now[i][0], **({'wide': now[i][1]} if now[i][1] else {}), **({'piece': now[i][2]} if now[i][2] else {})) if i in now else None for i in before if now.get(i) != before[i]}
    if more:
        found['+'] = [{k: v for k, v in r.items() if k not in ('pose', 'form')} for r in more]
    return name, found, out + [f'! {i}: {w}' for i, w in bad]


def building(name):
    """(its solids, its drawn triangles). In two houses the pillar upstairs is to stand 0.35 m further east, which gives the bed its wall; until
    the packed shell shows it so, the drawn room is moved here to match solids.json. Once it does nothing is found to move and this does nothing."""
    d = HERE / 'rooms' / name
    solids, drawn = fc.read_solids(d / 'solids.json'), np.load(d / 'shell.npy')
    if name in PILLAR:
        q, lo, hi = drawn, (-2.45, .18, 3.1), (-1.8, .86, 6.9)
        i = ((q > lo) & (q < hi)).all((1, 2))
        if i.any() and q[i][:, :, 0].min() < -2.2:
            drawn = q.copy()
            drawn[i, :, 0] += .35
            solids = [(np.array(c, float) + ((.35, 0, 0) if -2.4 < c[0] < -1.9 and .2 < c[1] < .85 and 3.5 < c[2] < 6 and max(h[:2]) < .7 else (0, 0, 0)), h, R) for c, h, R in solids]
    return solids, drawn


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
    if name in PILLAR and bad:
        solids, drawn = building(name)
        left = fc.check(fc.read_record(d), json.loads((d / 'furnish.json').read_text()), solids, drawn=drawn)[0]
        said.write(f'   {name} with its pillar moved: {len(left)} faults ' + '; '.join(f'{i}: {w}' for i, w in left) + '\n')
    return name, bad, said.getvalue()


# ---- the shops, then the great rooms: each place by name, x, y, floor, width, depth and the side it backs on ----
planned('Shopfloor', "A general store four generations deep. The counter runs out from the hearth with everything small and stealable behind it; torches, pots and cloth stand where a hand can reach. One basket by the counter is packed for his brother held at Slough Point.", 'Titus Faenius', 'row', more=[
    ('behind the counter', -2.9, 1.6, 0, 2.6, 1.6, 'n'), ('customers', -1.4, -.5, 0, 1.8, 1.2, None), ('red clay pottery', -3.9, -1.9, 0, 1.2, 2.0, 'w'), ('cloth and rope', -2.5, -2.6, 0, 2.0, .9, 's'), ('tools and torches', 2.4, -2.5, 0, 2.8, 1.0, 's'),
    ('counter top', -1.9, .38, 1.05, 1.4, .45, 'n'), ('low pigeonholes', -1.6, 2.46, .84, 1.5, .2, 'n'), ('second pigeonholes', -1.6, 2.46, 1.17, 1.5, .2, 'n'), ('third pigeonholes', -1.6, 2.46, 1.51, 1.5, .2, 'n'), ('top pigeonholes', -1.6, 2.46, 1.84, 1.5, .2, 'n'),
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
    ('altar', 0, 2.1, .2, 2.4, 1.4, 'n'), ('altar top', 0, 3.34, .42, 2.2, .2, 'n'), ('counter top', -3.15, -.05, 1.0, .7, 1.8, 'e'), ('kneeling', 0, .9, 0, 1.6, .9, None), ('west candles', -2.3, .7, 0, 1.2, 1.4, 'n'), ('east candles', 2.3, .7, 0, 1.2, 1.4, 'n'), ('west benches', -2.0, -3.3, 0, 2.6, 1.4, 's'), ('east benches', 2.0, -3.3, 0, 2.6, 1.4, 's'), ('tome case', -6.4, -2.4, 0, 1.6, 2.4, 'w'), ('spell counter', -4.0, -.8, 0, 1.6, 1.8, None), ('teaching', -5.6, 2.6, 0, 2.6, 1.8, 'n'),
    ('offerings', 5.8, -2.4, 0, 2.4, 2.4, 'e'), ('flowers', -6.4, .6, 0, 1.4, 2.0, 'w'),
    ('choir', -.4, 3.0, 3.4, 3.0, 1.4, 'n'), ('singer', 1.9, 3.0, 3.4, 1.2, 1.4, 'n'), ('private prayer', -5.6, 2.6, 3.4, 2.6, 1.8, 'n'), ('gallery west', -5.6, -2.4, 3.4, 2.6, 2.4, 'w'), ('gallery south', 0, -3.5, 3.4, 4.0, 1.1, 's'), ('candle store', 5.6, -2.4, 3.4, 2.6, 2.4, 'e')])
planned('Vesting', "Temple linen, folded and stacked, a little more of it than one priestess needs. Two rolled beds are behind the lowest pile and the bread is fresh, though nobody is said to eat here.", 'the temple of Dibella', 'row', more=[
    ('vestments', -2.0, .7, 0, 1.6, .9, 'n'), ('linen press', 1.9, -.4, 0, 1.4, 1.4, 'e'), ('two rolls of bedding', -2.4, -1.1, 0, 1.3, 1.0, 'w'), ('stores with bread', -.3, -1.2, 0, 2.0, .8, 's'), ('standing room', .3, .1, 0, 1.6, 1.2, None), ('low shelf', 2.52, -.4, 1.15, .25, 1.1, 'e'), ('middle shelf', 2.52, -.4, 1.54, .25, 1.1, 'e'), ('high shelf', 2.52, -.4, 1.92, .25, 1.1, 'e'), ('changing side', 1.5, .7, 0, 1.6, .9, 'n')])
planned('Retreat', "A cell with a narrow bed, a bench, eleven books and a chest. The one thing in it that is not needed is a flower in a cup, and it is today's.", 'Calvia Ennodius', 'row', more=[
    ('bed side', -1.4, .1, 0, 2.2, 1.5, 'n'), ('prayer bench', 1.0, .1, 0, 1.4, 1.2, 'n'), ('books', 2.2, .1, 0, 1.0, 1.6, 'e'), ('own chest', -2.1, -1.0, 0, 1.2, .8, 'w'), ('writing sill', .8, -1.0, 0, 1.8, .8, 's')])
planned('Custody', "The custody house. The desk faces the door and the drunk who comes through it; everything a prisoner owned goes up the stairs and behind a gate, in one of two chests that must never be mixed up. The warders share a table they are never at together.", 'the Gideon watch', 'row', more=[
    ("warders' desk", 2.7, -2.0, 0, 1.7, 1.5, 'e'), ('left cell', -1.5, 1.8, 0, 1.6, 1.5, 'n'), ('right cell', 1.2, 1.4, 0, 2.2, 1.2, 'n'), ('search', 0, -1.7, 0, 1.4, 1.2, None), ('inspection', 1.4, .1, 0, 2.6, .8, None),
    ("Gaius's bunk", 0, -1.3, 3.4, 1.8, 1.2, 's'), ("Seeka-Neth's bunk", 0, 1.3, 3.4, 1.8, 1.2, 'n'), ('shared table', -.5, 0, 3.4, 1.8, 1.6, None), ('weapon rack', -1.8, -2.2, 3.4, 1.4, 1.0, 's'), ('stolen goods', 3.2, -1.6, 3.4, 1.6, 1.6, 'e'), ("prisoners' things", 3.2, 1.6, 3.4, 1.6, 1.6, 'e')])
planned('Archive', "The Hall of Records. Paper comes in over the counter, is copied under the east window and never leaves the west end again. One desk is cleared; the other has a rubbing of a lintel under the deed he should be copying.", 'Lucan Severinus', 'row', more=[
    ('intake', -1.7, -1.1, 0, 1.8, 1.3, None), ('waiting bench', -3.0, -2.4, 0, 1.8, 1.0, 's'), ('new papers', -3.0, 1.7, 0, 1.8, 1.4, 'n'), ('first copy desk', 2.6, -2.2, 0, 2.2, 1.2, 's'), ('second copy desk', 2.4, -.3, 0, 1.8, 1.4, None), ('dry stacks', 2.6, 2.0, 0, 2.6, 1.2, 'n'), ('rolls', -.6, 2.2, 0, 1.6, .9, 'n'), ('east shelves', 3.6, .8, 0, 1.0, 1.6, 'e')])
planned('HearingHall', "The courthouse. Benches stop well short of the bench, so whoever is speaking stands alone on the round in the floor. The case files are on the east side where the clerk can reach them without crossing the court; the Hist-cutting case has its own table and has had it a season.", 'the civic court', 'row', more=[
    ('front hall', 0, -10.8, 0, 3.0, 1.8, 's'), ('front bench', 0, -3.9, 0, 3.0, 1.2, None), ('middle bench', 0, -5.5, 0, 3.0, 1.2, None), ('back bench', 0, -7.1, 0, 3.0, 1.2, None), ('witness', 0, 1.8, 0, 1.8, 1.4, None), ('escort', -3.2, 1.6, 0, 1.4, 1.8, 'w'), ('waiting west', -3.4, -6.0, 0, 1.2, 4.0, 'w'), ("clerk's desk", 3.2, 2.0, 0, 1.6, 2.2, 'e'), ('case files', 3.3, 6.8, 0, 1.4, 3.0, 'e'), ('Hist-cutting case', 3.3, -3.0, 0, 1.4, 2.4, 'e'), ("judge's bench", 0, 5.9, .5, 2.6, 1.6, 'n'), ('behind the bench', 0, 8.9, 0, 3.0, 1.4, 's'),
    ("judge's desk", 0, 8.6, 3.4, 2.8, 1.8, 's'), ("judge's books", 3.2, 7.4, 3.4, 1.4, 3.0, 'e'), ("judge's chair", -3.2, 7.6, 3.4, 1.4, 2.6, 'w'), ('copy desks', 3.2, -4.8, 3.4, 1.6, 4.0, 'e'), ('old cases', -3.2, -4.8, 3.4, 1.6, 4.0, 'w'), ('upper front', 0, -11.0, 3.4, 4.0, 1.6, 's')])
planned('CouncilSeat', "The mansion where nobody lives any more. Five good chairs on the far side of a floor with nothing on it: a petitioner has the whole star to cross. The wings are where the work is done, west for paper and east for people, and a governor's fine furniture has been put to use in all of them.", 'the civic council', 'row', more=[
    ("Speaker's chair", 0, 3.4, 0, 2.2, 1.6, 'n'), ("councillors' west seats", -3.0, 3.3, 0, 2.8, 1.5, 'n'), ("councillors' east seats", 3.0, 3.3, 0, 2.8, 1.5, 'n'), ("clerk's desk", 5.6, 2.4, 0, 2.0, 1.8, 'e'), ('west public benches', -3.6, -3.3, 0, 3.6, 1.4, 's'), ('east public benches', 3.6, -3.3, 0, 3.6, 1.4, 's'), ("merchant councillor's table", -6.6, .8, 0, 1.4, 1.8, 'w'),
    ('west cloaks', -11.4, 3.2, 0, 3.0, 1.6, 'n'), ('west shelves', -15.6, 1.8, 0, 2.0, 3.0, 'w'), ('dispatch desk', -13.0, -8.4, 0, 2.6, 1.8, None), ('copy room', -13.0, -12.2, 0, 3.0, 2.0, 's'), ('paper store', -16.4, -10.0, 0, 1.2, 3.4, 'w'),
    ('ushers', 13.0, -8.4, 0, 2.4, 1.8, None), ('visitors waiting', 13.0, -12.4, 0, 3.4, 1.8, 's'), ('east cabinet', 15.6, 1.8, 0, 2.0, 3.0, 'e'), ('gifts to the city', 11.4, 3.2, 0, 3.0, 1.6, 'n'), ('tea things', 16.4, -10.0, 0, 1.2, 3.0, 'e'),
    ('council table', 0, 1.8, 4.1, 5.0, 2.6, None), ("council clerk", -5.9, 1.8, 4.1, 1.8, 1.8, 'w'), ('gallery south', -4.4, -2.9, 4.1, 3.0, 2.4, 's'), ('minute room', -13.4, 2.6, 4.1, 3.4, 2.2, 'n'), ('minute books', -16.4, -.2, 4.1, 1.2, 2.6, 'w'), ('private letters', -13.2, -10.4, 4.1, 2.6, 2.2, None), ('west loft shelves', -16.4, -9.6, 4.1, 1.2, 3.4, 'w'),
    ('receiving room', 13.0, -10.4, 4.1, 3.2, 2.6, None), ('wine table', 16.4, -9.6, 4.1, 1.2, 3.0, 'e'), ("governor's old study", 13.6, 2.4, 4.1, 3.4, 2.4, 'n'), ('portrait wall', 16.4, -.2, 4.1, 1.2, 2.6, 'e')])
planned('RuctionHall', "The Ruction Ring. The floor is bare sand and stays so. Round it are benches worn by the same backs, a table where the odds are chalked, and at each fighter's side a stool, a bucket and a heap of torn linen. The fixer's screen is at the far end, where a man can be seen to walk to it.", 'Drusus Faleria', 'row', more=[
    ('west corner stool', -10.0, 2.6, 0, 1.4, 1.2, 'w'), ('west bandages', -10.0, -2.6, 0, 1.4, 1.2, 'w'), ('east corner stool', 10.0, 2.6, 0, 1.4, 1.2, 'e'), ('east slops', 10.0, -2.6, 0, 1.4, 1.2, 'e'), ('watchers southwest', -5.4, -8.2, 0, 2.6, 1.4, None), ('watchers southeast', 5.4, -8.2, 0, 2.6, 1.4, None), ('watchers northwest', -5.4, 8.2, 0, 2.6, 1.4, None),
    ('betting table', 5.4, 8.0, 0, 2.4, 1.6, None), ("fixer's counter", 0, 10.2, 0, 2.2, 1.0, 'n'), ('customers', 0, 8.2, 0, 1.8, 1.0, None), ('quay cargo', -2.6, 9.9, 0, 1.6, 1.2, 'n'), ('locked goods', 2.6, 9.9, 0, 1.6, 1.2, 'n'), ('drink barrels', -8.2, -6.0, 0, 1.6, 1.6, None)])

# Under Gideon South Watch: three bays off one clear way, and behind them the covered way round, which is left as it is
planned('WatchCellar', "What nobody is meant to find under the old watch. The bays nearest the ladder smell of hides and salt, which ends most searches; behind them the casks are stacked by the night they came in; at the far end, swept and dry, a table with nothing on it that is not in its place.", 'the smugglers', 'row', more=[
    ('hides and salt', -11.2, 1.75, -1.005, 3.6, 1.5, 'n'), ('pelts in bales', -11.2, -1.75, -1.005, 3.6, 1.5, 's'), ("this week's casks", -16.8, 1.75, -1.005, 3.6, 1.5, 'n'), ("last week's", -18.0, -1.8, -1.005, 1.2, 1.4, 's'),
    ('watch post', -15.7, -1.75, -1.005, 1.4, 1.5, 's'), ('counting table', -21.7, 1.7, -1.005, 2.6, 1.6, 'n'), ('strongroom chest', -24.1, 0, -.709, 1.3, 2.4, 'w'),
    ('stair foot', -6.5, 1.75, -1.005, 2.8, 1.5, 'n'), ('ladder foot', 1.3, 1.5, .02, 1.8, 1.6, 'n')])

# ---- the furniture of the houses, in short lines (Fit.lines)
rows('WatchCellar', """
ladder foot > crate : an honest one: rope, in case anybody looks down
ladder foot > candle lantern : shuttered on the side that faces the hatch
stair foot > store barrel : salt, and only salt
stair foot > row stores 1.4 : a pail, rope, a sack of salt
stair foot > candle lantern : the first one anybody lights
hides and salt > hide frame : one hide always wet, for the smell
hides and salt > sack : salt
hides and salt > tied sack : more salt, for weight
hides and salt > wall candle : hung low, for scraping by
pelts in bales > crate : pelts on top, sugar under them
pelts in bales > crate : the same again
pelts in bales > deep basket : pelts, the good ones underneath
this week's casks > small casks : for one buyer
this week's casks > short cargo rack : a shelf to a buyer = stores some jars sealed with wax, bottles, a tusk
this week's casks > store barrel : sugar under a hand of salt
this week's casks > wall candle : never lit while the hatch is up
last week's > crate : silk, by the smell; it should have gone already
last week's > tied sack : sugar, weighed twice
last week's > wall candle : so that a cask can be found by its mark
watch post > weapon rack : for the night it goes wrong
!counting table > desk : kept as neat as the rest is foul = papers some the ledger, a quill, coin in piles
counting table < front panel chair : the one who counts, facing the wall and the figures
counting table ^ table candle : one lamp, for the scales
strongroom chest > wall candle : it shows the lock and nothing else
counting table > letter rack : a hole to a buyer = papers some letters, receipts, a permit
counting table > tied sack : sugar, weighed and sewn shut
pelts in bales > store barrel : brine under a false lid
this week's casks > crate : wine that paid no duty
stair foot > crate : lamp oil, honestly bought
watch post > turned stool : whoever sits up, from here he hears the ladder
ladder foot > cloak pegs : wet coats stay here
counting table > tally board : a peg to a night: which barge, which gate, who was paid
!strongroom chest > household chest #4 : what the whole ring owns together
""")
rows('Home14', """
!fire > iron pot : stew that is three days old when she is home, and nothing when she is not
cook side > short firewood : enough for one night
cook side > pan rail : two pans; the rest is in the cart
!eating table > table : the only table, so everything lands on it = kitchen some bread, a jar of honey, road tallies held down with a spoon
eating table < front chair : Ma'zahra, hers, the good cushion on it
eating table < right plain stool : another carter, whoever rides with her
eating table ^ candle : a lamp from Rimmen
ledge * tools full : straps laid open for mending: a knife, wax, brass rivets in a dish
harness bench > plain stool : Ma'zahra, she mends sitting, by the window
harness bench > hanging basket : buckles and bells
boots and cloaks > cloak pegs : a road cloak stiff with dust and one she wears to town
boots and cloaks > row household .9 : three pairs of boots, only one pair fit to wear
boots and cloaks > wall lamp : a lamp from Leyawiin
parcels to deliver > row stores 1.6 : parcels tied and chalked with a door each
parcels to deliver > small crate : glass, marked twice
parcels to deliver > wall map : her road, with the bad bridges crossed out
tack wall > row tools 1.8 @1.5 : straps, a coil of rope and a hammer on nails
road gear > weapon rack : whips and goads, and a spear for the bad stretch
road gear > small barrel : hoof oil
parcels to deliver > ceiling lamp : one from Senchal, never lit at home till now
tack wall > basket : bits and curb chains
tack wall > ceiling lamp : a stable lamp
!single-bed > bed : she sleeps by the fire and does not climb the stair-foot twice
!bed side > household chest : what she owns that is not for carting
bed side > small rug : from Rimmen, moth at one corner
bed side > small hanging : the caravan's flag, kept
hay and wheels > large crate : tools too big for the house
hay and wheels > row fuel 1.8 : hay, forked against the wall
hay and wheels > bale : hay, waiting for the dry road
hay and wheels > bale : more hay, and a sack of grain
hay and wheels > store barrel : axle grease
hay and wheels > basket : turnips, which are the horse's
hay and wheels > timber stack : a pail of pegs, a mallet, straps for the cart
hay and wheels > hanging net : rope and slings
hay and wheels > ceiling lamp : one lamp for the whole shed
walls > tapestry : from a caravan tent
walls > small hanging : a horse brass on red cloth
walls > tool rail : hooves want tools
walls > cloak pegs : for whoever drives with her
more > row tools 2 : spare shafts, a jack, grease
more > row stores 2 : feed, in sacks
more > row fuel 2 : more hay
more > row tools 1.6 @1.5 : straps and rope
more > row stores 2.4 : crates waiting for a full load
more > row household 1.6 : blankets for the horses
""")
rows('Home15', """
!fire > iron pot : wax and tallow, kept just warm
wax fire > short firewood : small wood, for a low fire
wax fire > pan rail : ladles and a skimmer
!ledge * tools full : a dipping frame, wicks cut to length, a tray of drips to melt again
dipping bench > candle rack : this morning's dips, still soft
dipping bench > tub : cold water to set the wax
!eating table > square table : half of it is eating table, half is candles = kitchen some a bowl, a cheese, candle ends in a dish
eating table < front plain stool : Dips-the-Wick, his
eating table < left plain stool : a temple runner, whoever is sent for the day's candles
eating table ^ candle : he burns only the crooked ones
finished candles > standing shelf : by length, and the temple's apart = for sale full candles in bundles of twelve, tied with their own wick
finished candles > candle rack : yesterday's, hard now
tallow and wick > small barrel : tallow
tallow and wick > wide jar : wick soaking in salt
tallow and wick > sack pile : beeswax, paid for by the temple
finished candles > wall lamp : over the door, to show what he sells
!bed > bed : narrow and tidy
!own things > household chest : a second robe and very little else
own things > cloak pegs : one robe, spotted with wax
own things > candle rack : the best ones, for the shrine
offerings to sell > low table : where he puts up small bundles for the door = offerings some votive candles, dried flowers to tie to them
offerings to sell > plain stool : Dips-the-Wick, he ties bundles here at night
offerings to sell > small hanging : a lily somebody embroidered for him
empty loft > row stores 1.2 : empty moulds
empty loft > small crate : straw to pack candles
empty loft > standing lamp : it lights the whole of the empty end
walls > small hanging : a prayer to Dibella, waxed
more > row stores 1 : tallow
""")

rows('Home16', """
!fire > iron pot : one bowl's worth of soup
cook side > short firewood : delivered, and paid for late
letter writer's desk > side table : it was here when he took the rooms, ink stains and all = papers full other people's letters he has never moved
letter writer's desk < front chair : Ovinius Calo, he does his own accounts on it
callers > small rug : a good one, so that a buyer looks down and thinks well of him
carved stone > row for sale 1.8 : blocks of leaf carving off a broken wall, stood face out
carved stone > wall shelf : small heads and a stone hand = for sale some carved heads, one plainly new
!viewing table > square table : the light falls on it and nothing else does = for sale few a silver bowl, a clay jar and a carved tusk, well apart
viewing table < back good chair : a buyer, nobody hurries from a good chair
viewing table < left plain stool : Ovinius Calo, he sits lower and talks
viewing table ^ table lamp : he moves it to hide a repair
!locked case > show case #4 : the piece he shows last; he has the key on his neck
locked case > tapestry : it hides the damp behind the case
!berth > bed : let with the rooms
bed side > small rug : worn
clothes > wardrobe : two fine coats for selling in, one bad one
clothes > mirror : he practises his face in it
packing > row stores 1.4 : boxes and straw
packing > timber stack : straw for packing, a mallet, a pail of nails
unsold pieces > row for sale 1.4 : what three buyers have refused
unsold pieces > crate : fakes, and he knows it
dinner table > square table : he eats up here, away from the goods = kitchen few half a pie, a bottle
dinner table < front chair : Ovinius Calo, his back to the unsold pieces
dinner table ^ candle : one, to save oil
digging gear > row tools 1.4 : two shovels, a spade, muddy rope
digging gear > household chest #2 : maps of where he digs, and money; he has the key
digging gear > row clothes .8 @1.5 : a coat still muddy and a wide hat
walls > painting : a ruin, so buyers have something to ask about
walls > tapestry : old, or made to look it
walls > wall map : the marsh as it is thought to have been
""")
rows('Home17', """
!fire > iron pot : barley and whatever she pulled out as too old to sell
cook side > short firewood : kept far from the leaves
cook side > pan rail : two pots
!sorting bench > work bench : one heap in from the garden, one heap out = tools full small knives, string, a heap of stalks
sorting bench < front plain stool : Oleen-Ta, she sorts from first light
sorting bench > hanging basket : what the temple has asked for
ledge * stores full : trays of leaves picked over this morning
eating table > square table : pushed up near the light = kitchen some bread, a leek, leaves that got everywhere
eating table < front chair : Oleen-Ta, hers
eating table < left plain stool : Hixinoag's runner, who eats when a load comes in
eating table ^ candle : tallow, she hates the smell on the herbs
sacks from Hixinoag > row stores 2 : sacks tagged in Hixinoag's hand
sacks from Hixinoag > small hanging : a charm against mould
jars by kind > standing shelf : by kind and then by year = stores full jars with a leaf tied on each
jars by kind > tall jar : mint, too big for the shelf
jars by kind > wide jar : salt to dry with
stall baskets > row for sale 1.6 : baskets made up for tomorrow's stall
stall baskets > drying elves ear : last of the week's
!beds > bed : the smell comes down on it from the loft
bed side > small rug : rushes and rag
own things > household chest : her clothes, with lavender laid through them
own things > cloak pegs : a shawl and a sun hat
seed chest > small chest #1 : seed, sorted in twists; the key is on the nail above
seed chest > row stores 1.2 : last year's seed, not trusted
drying loft > drying frost mirriam : a day from ready
drying loft > drying elves ear : two days
drying loft > hanging basket : flower heads
loft north > large crate : seed heads between sheets of paper
loft north > basket : stalks, for kindling
drying loft > basket : what fell this morning
drying loft > small barrel : ash, to keep the damp down
loft north > row stores 2.6 : dried bundles boxed for winter
loft north > drying elves ear : hung this morning
loft north > drying frost mirriam : the ones she keeps turning
loft south > row stores 2.6 : baskets nested in each other
loft south > hanging basket : roots
loft south > drying frost mirriam : near the window, turning too fast
loft south > plain stool : Oleen-Ta, to reach the beams
walls > small hanging : pressed leaves, sewn on linen
walls > tapestry : a garden in Cyrodiil
walls > tool rail : a saw and a hatchet
walls > cloak pegs : aprons, stiff with sap
walls > wall map : who grows what
walls > small hanging : a calendar of when to cut
walls > tool rail : string on pegs
walls > small hanging : more leaves
more > row stores 2 : dry bundles in sacks
more > row household 1.6 : baskets inside baskets
more > row stores 2 : poppy heads, boxed
more > row stores 1.6 : bark
""")
rows('Home18', """
fire > iron pot : wine warming with clove
sitting side > armchair : a buyer, the fire on his hands makes him slow
sitting side > woven rug : from Rihad, the first thing anyone remarks on
sitting side > short firewood : apple wood, for the smell
!bargaining table > table : small bowls on a cloth, set out before the buyer knocks = for sale few six small bowls: salt, sugar, garlic, herbs, honey, amber
bargaining table < front good chair : a buyer, facing the samples he cannot afford
bargaining table < back chair : Cassius Nerva, his back to the light
bargaining table ^ table lamp : glass, bought in Leyawiin
ledge * for sale full : bowls to smell, each with its spoon
pantry > low cupboard : bread and cheese; the cook comes by day = kitchen some bread under a bowl, a jug, cheese
pantry > row stores 1 : potatoes, a crock of butter
dinner table > table : four can sit, two usually do = kitchen some a covered dish, good cups
dinner table < front chair : Cassius Nerva, his place
dinner table < back chair : a captain, whoever has brought a cargo
dinner table ^ candle : beeswax
sample wall > standing shelf : a jar of everything, the dear ones at eye height = for sale full small jars with their best side out, a scoop
sample wall > standing shelf : what came by the last ship = for sale full jars and paper twists
scales and ledgers > low cupboard : the scale stands on top where all can see it = papers some an order book, a scoop, coins in a dish
scales and ledgers > wall lamp : he weighs after dark
scales and ledgers > wall map : the ports he buys from
spice jars > row for sale 2 : salt and herbs in tall jars
spice jars > tapestry : a ship under sail
!berth > good bed : a better bed than the buyers would guess
bed side > woven rug : thick
bed side > tapestry : flowers, Rihad work
clothes > wardrobe : silk, on hooks, with camphor
clothes > mirror : a real one
council papers > standing shelf : what he should have read before the sitting = papers full council papers, rolled, and a ledger
council papers > small chest #2 : bribes he turned down, noted; he has the key
writing side > desk : letters go out from here, not from below = papers some letters, an inkwell, three pens
writing side < front good chair : Cassius Nerva, he writes at night
writing side ^ table lamp : so the street sees he is working
wine and gifts > low cupboard : wine = kitchen some bottles, two cups out
wine and gifts > row household 1.2 : presents he has not opened
wine and gifts > painting : a lady with a fan
guest corner > settle : a guest, and once a stranded captain
guest corner > side table : for the guest's cup = household few a cup and a dish of cake
guest corner > plant pot : a tall jar of dried flowers, a gift nobody liked
walls > tapestry : camels, or what a weaver thought they were
walls > painting : the harbour at Senchal
walls > painting : a stern man in furs
walls > mirror : smoked glass
more > row stores 1.8 : chests from the ship
more > row household 1.6 : cushions, rugs in a roll
more > row stores 1.4 : herbs in bundles
""")
rows('Home19', """
!fire > iron pot : water, for tea and for her throat
tea side > short firewood : a neighbour carries it in for a song
tea side > wall shelf : tea from three provinces = kitchen some tea in small tins, honey
laundry leavings > tub : the old laundry's, too heavy to throw out
laundry leavings > row household 1.2 : cracked paddles and a mangle
!eating table > table : set for two, in hope = kitchen some cakes on a plate, a good pot
eating table < front chair : Ysolde Marrec, hers
eating table < back chair : an admirer, whoever is allowed to stay for tea
eating table ^ candle : in a bottle, dripped many colours
ledge * offerings full : flowers from last night standing in the wash trough, and her washing up
wash trough > plant pot : one that lived
wash trough > small hanging : a playbill from Leyawiin
guest seats > settle : guests, two if they like each other
guest seats > small rug : bright
guest seats > painting : herself, ten years ago
borrowed books > bookcase : none of them hers = papers full plays and song books with other people's names in them
borrowed books > row household 1 : hat boxes
!berth > bed : behind a curtain once; the rail is still there
bed side > small rug : where she says her prayers
dressing side > side table : paint and powder = household full pots of colour, a dead flower, a lace glove
dressing side > plain stool : Ysolde Marrec, an hour before every service
dressing side > mirror : the best thing in the house
practice floor > plain stool : Ysolde Marrec, she stands beside it and puts one foot up
practice floor > lectern : the words, large
mending > low table : hems = household some a torn shirt, twine, a cup gone cold
mending > candle rack : she sews at night
mending > row household 1 : linen
costumes > cloth rack : saints and one demon
costumes > row clothes 1.6 @1.6 : gowns, each with its hat
costumes > household chest : wigs
instruments > row household 1.4 : a lute with four strings, a drum, a flute case
instruments > wall shelf : strings and rosin = household some strings, a pitch pipe
walls > tapestry : dancers
walls > painting : a stage, and a small figure on it
walls > small hanging : a playbill
walls > small hanging : ribbons people have thrown
walls > painting : somebody who used to live in Anvil
more > row household 1.4 : hat boxes
""")
rows('Home20', """
!fire > iron pot : big enough for a table of riders
cook side > firewood : split small
cook side > pan rail : ladle and pan
kitchen bench > work bench : she cooks for whoever is waiting = kitchen full carrots half cut, a knife, bowls
kitchen bench > hanging basket : onions
ledge * kitchen full : bowls in a stack, a pail, wet greens
clay-stained gear > row clothes 1.2 @1.5 : waders and long gloves, red to the elbow
clay-stained gear > tub : where the red comes off
clay-stained gear > row tools 1 : a broom, and a long paddle for the pool
!riders' table > long table : names are cut in it = kitchen some bread, a jug, cups nobody has cleared
riders' table < front< chair : a rider, waiting for the pool to settle
riders' table < front> chair : her brother, asleep on his arms
riders' table < back< chair : another rider, who has gone quiet
riders' table < back> chair : nobody yet
riders' table ^ candle : guttering
riders' table > ceiling lamp : lit all night when somebody is due
!cupboard side > cupboard #4 : the deed to the Hist garden is behind the plates; the key is on her
cupboard side > small hanging : the garden's mark, stitched
waiting bench > long bench : riders, with an hour to think about it
waiting bench > row household 1.4 : boots, a book and a basket people have asked her to mind
waiting bench > tapestry : roots, made long before her
riders' baggage > row stores 2 : crates and a rolled hide, a rider's name on each
riders' baggage > crate : never called for
riders' baggage > cloak pegs : cloaks left as pledges
!beds > bed : she sleeps lightly, for the bell
bed side > small rug : rag
bed side > small hanging : her egg-year sign
family things > household chest #1 : her mother's things; the key is in the lock most days
family things > wall shelf : small clay figures from the pool = offerings some clay figures, a smooth stone
!case papers > table : the court case over the garden, spread so that she can see it whole = papers full depositions in piles, a stone on each
case papers < front chair : Heem-Tolu, when she cannot sleep
case papers ^ table lamp : the good one
case papers > bookcase : every paper back to the first deed = papers full rolled deeds, copies
garden seed > row stores 1.6 : seed in small sacks
garden seed > low shelf : bulbs = stores full garlic and bulbs in clay pots, a scoop
garden seed > hanging basket : pods, drying
!spare beds > bed : any rider, free, made up for a night when nobody can leave
spare beds > row household 1.6 : straw mats rolled and tied, for the ones who come after
spare beds > large crate : blankets
spare beds > cloak pegs : nightshirts, all one size
walls > tapestry : water, and something in it
walls > small hanging : a rider's thanks, badly stitched
walls > wall map : where the rootworms go, as far as she will say
walls > tapestry : another, of reeds
walls > cloak pegs : whatever got left
walls > small hanging : a list of fares
walls > small hanging : a pressed Hist leaf
more > row household 1.8 : bundles for the next ride
more > row stores 1.8 : food for the road
more > row stores 1.6 : clay in tubs
""")
rows('Home21', """
!fire > iron pot : his own supper, set at the edge
oven side > firewood : oak, for the bread
oven side > tool rail : a shovel for the ash, a broom, tongs
oven side > row fuel 1.2 : more, he hates to run out
!kneading bench > work bench : floured, with a dough under a cloth = kitchen full flour everywhere, a big bowl, eggs, a loaf that failed
kneading bench > wall shelf : salt, honey, seed = kitchen some small crocks
ledge * kitchen full : loaves proving in rows
flour store > row stores 2 : flour, kept up off the floor
flour store > small barrel : yeast, warm by the wall
cooling racks > standing shelf : this morning's = for sale full round loaves, some gone from the front
cooling racks > low shelf : flat breads = for sale full flat breads in stacks
!bread to go out > small low shelf : he sells across it from six to noon = for sale full bread by the loaf, flat bread, flour in small jars
bread to go out > slate : who owes
!eating table > square table : small, he eats standing as often as not = kitchen some the loaf that split, butter
eating table < front chair : Pullus Deeh, at noon, which is his evening
eating table < left plain stool : the boy who carries, he is always early
eating table ^ candle : he starts in the dark
skewers and baskets > row household 1.4 : baskets back from the stall
skewers and baskets > row kitchen 1 @1.5 : a ladle, two pans on their nails, a wooden spoon
!berth > bed : over the oven, warm all year
bed side > small rug : rag
own things > household chest : clean shirts and not much money
own things > painting : a harbour, bought drunk
clean aprons > row clothes 1.2 @1.5 : aprons, six the same
clean aprons > washstand : he scrubs to the elbow
sacks up from the damp > row stores 2.4 : flour that must keep dry
sacks up from the damp > crate : dried fruit
empty trays > row kitchen 1.4 : trays and tins
empty trays > large crate : broken baskets, for kindling
walls > pan rail : tins
walls > small hanging : his guild paper
walls > tool rail : cutters
walls > tapestry : wheat, a gift from the miller
walls > small hanging : days of the week, one loaf to each
more > row stores 1.8 : rye
more > row fuel 1.4 : kindling
""")
rows('Home22', """
!fire > iron pot : sugar and milk, watched
cook side > short firewood : driftwood
stitcher's frame > cloth rack : a book stitcher's frame; it holds her shawls now
stitcher's frame > row clothes .8 @1.5 : a stall apron and a straw hat
ledge * household full : a wet pot, a clay bowl, a feather for the pattern
tea things > low cupboard : moon sugar at the back = kitchen some a brass pot, tiny cups
tea things > small hanging : a moon, both faces
!pots in straw > row for sale 2.4 : red clay from the Onkobra, stood in straw
pots in straw > wall shelf : the small ones, and one with a thumb mark she will not sell = for sale full small cups and lamps
!bedroll > bed : low, piled with shawls
bed side > small rug : bright as she could find
bed side > small chest #1 : takings; the key is in a pot, and she forgets which
eating table > square table : half of it is price tags = kitchen some fish, a bowl of sugar, a list of orders
eating table < front plain stool : Ri'shana, hers
eating table < left plain stool : a neighbour, who has come to borrow
eating table ^ candle : in one of her own lamps
stall gear > row tools 1.2 : poles, an awning, a folding trestle
stall gear > crate : straw
walls > tapestry : a tent wall from home
walls > small hanging : beads
more > row for sale 1.2 : seconds, cheap
""")
rows('Home23', """
fire > iron pot : cold; he eats on the road
cook side > short firewood : a week's dust on it
!eating table > square table : nothing on it is older than yesterday = kitchen few travel bread, an apple
eating table < front plain stool : Faendir, seldom
eating table ^ candle : new, hardly burnt
!boots and cloak > cloak pegs : a cloak he can take without stopping
boots and cloak > row clothes .8 @1.5 : a second coat, wet
boots and cloak > row household 1 : two pairs of boots, toes to the door
!road map > wall map : every road he runs, with days marked on it
road map > low shelf : dry food in measured bags = stores full travel bread, dried fruit, water skins
packing bench > plain bench : Faendir, he laces his boots here
packing bench > row stores 1.2 : a pack ready to go
ledge * tools full : wax, a knife, a strap being mended
bow and quiver > weapon rack : one bow, unstrung, and arrows
bow and quiver > shield : left by the last tenant; he does not use one
!bed > bed : made tight, not slept in this week
bed side > small rug : the only soft thing here
own things > small chest : little enough to carry
own things > small hanging : a leaf, from home
letters by road > standing shelf : a shelf to a road = papers full letters in bundles
letters by road > side table : the ones for tomorrow = papers some a bundle tied in red
lost letters > row household 1 : a sack of letters for people who have gone
lost letters > wall shelf : the ones he still means to try = papers some old letters
letter chest > household chest #3 : letters with money in them; he has the key
letter chest > wall lamp : he sorts at night
walls > wall map : the coast
walls > cloak pegs : a spare strap and a lantern
walls > painting : a white tree, left by the last tenant
more > row stores 1 : horse biscuit
""")
rows('Home24', """
green wood > firewood : alder, still wet
green wood > row fuel 1.4 : more of it, wherever there is floor
!eating table > side table : pushed out of the way of the wood = kitchen some smoked fish, bread from the cookhouse, a jug
eating table < front plain stool : Smokes-the-Eel, he smells of it
eating table ^ candle : eel oil, and it spits
gutting trough > bucket : heads
gutting trough > plain stool : Smokes-the-Eel, half the day
ledge * kitchen full : split fish, a thin knife, salt
!smoked eels > hanging fish : done, and dark as wood
smoked eels > hanging fish : done yesterday
smoked eels > small barrel : packed in salt for upriver
smoked eels > row for sale 1.2 : boxes for the stall
!bedroll > bed : he no longer notices the smell
bed side > small rug : reeds
own things > small chest : one clean shirt, in cloth against the smoke
own things > cloak pegs : an oilskin
hooks and strings > row tools 1.4 @1.5 : knotted cord, a paddle, a knife on a nail
hooks and strings > small crate : lead weights
second smoking > hanging fish : these take two days
second smoking > row stores 1.2 : bark chips
walls > tool rail : knives
walls > small hanging : an eel, cut from tin
more > row stores 1 : salt
walls > small hanging : a tally of catches
walls > row tools .8 @1.6 : hooks
walls > small hanging : a smoked skin, pinned
""")
rows('Home26', """
!fire > iron pot : porridge, what else
cook side > short firewood : kept low; dust burns
cook side > pan rail : a pan and a skimmer
!quern bench > quern : it was cut for salt and it still tastes of it
quern bench > plain stool : Vibius Tsaxi, turning
ledge * kitchen full : meal in bowls, coarse to fine
sieves > row tools 1.2 @1.5 : scoops and a wooden bowl, coarse work to fine
sieves > small barrel : bran for the pigs
eating table > square table : he wipes it and it is white again by noon = kitchen some flat bread, soft cheese
eating table < front chair : Vibius Tsaxi, his
eating table < left plain stool : a gardener, waiting for her flour
eating table ^ candle : inside a glass, for the dust
seed grain > row stores 2 : seed in, tagged by garden
seed grain > small hanging : a sheaf, for luck
!meal in sacks > row stores 1.8 : meal out, sewn shut
meal in sacks > large crate : the big scale and its stones
stall produce > row for sale 1.6 : gourds and cabbages for the stall
stall produce > wall shelf : what the gardeners pay him in = for sale full eggs, honey, tomatoes
!berth > bed : a sheet over it by day against the dust
bed side > small rug : beaten every morning
own things > household chest : clothes, all of them pale
own things > cloak pegs : a hood for grinding
seed drawers > chest of drawers : a seed to a drawer = household some paper twists of seed
seed drawers > low shelf : the good years = stores full jars of seed
seedlings > row household 1.6 : pots at the window
seedlings > work bench : potting = tools some a dibber, soil, small pots
dried gourds > row stores 1.4 : gourds, dry enough to rattle
dried gourds > hanging basket : beans in the pod
walls > tool rail : mallets and a dressing pick for the stone
walls > tapestry : harvest
walls > small hanging : the mill as it was
walls > painting : an old miller, floured
walls > small hanging : prices
more > row stores 1.8 : barley
more > row stores 1.6 : husks
""")
rows('Home27', """
fire > iron pot : she forgets it and buys supper
!sitting side > armchair : Earanwe, facing the door, a book open on the arm
sitting side > woven rug : hers; it did not come with the house
sitting side > short firewood : carried in by a pupil
!potion bench > work bench : glass from home, set out like a dinner = tools full flasks, a burner, a small brass mortar
potion bench > wall shelf : what must not be spilt = tools some stoppered bottles
ledge * tools full : roots in water, a pestle, a stain
rope left behind > row household 1.2 : the splicer's rope; she has asked twice for it to be gone
rope left behind > small barrel : pitch, likewise
!lesson table > long table : pupils on one side, she stands on the other = papers full primers, a scroll, a scorched glove
lesson table < front plain bench : a pupil, who has paid for ten lessons
lesson table < back chair : Earanwe, when they are writing
lesson table ^ table lamp : it burns blue and she says that is normal
lesson table > ceiling lamp : over the page
pupils' seats > plain bench : pupils, waiting their turn
pupils' seats > row clothes 1 @1.5 : robes the pupils leave behind
book wall > bookcase : for pupils to see, not to touch = papers full fine bindings
book wall > bookcase : for pupils to touch = papers full primers with the corners gone
book wall > tapestry : a tower by the sea
dinner side > square table : laid properly for one = kitchen some a covered plate, one cup, a folded letter
dinner side < front chair : Earanwe, alone, on time
dinner side ^ candle : two were too many
!berth > good bed : sent for from Alinor at great cost
bed side > woven rug : blue
clothes > wardrobe : robes by season
clothes > mirror : tall
writing side > desk : reports to the Company, short ones = papers some a report, a quill, a letter home not sent
writing side < front good chair : Earanwe, late
writing side ^ table lamp : steady
writing side > bookcase : hers, in order = papers full spell books
!warded chest > household chest #5 : what the Company would like to know about; it opens to her voice, she says
warded chest > small rug : with a circle woven in it
warded chest > row household 1.2 : gems boxed in straw
practice floor > straw post : more black than straw
practice floor > straw post : the new one
practice floor > large crate : pots to be broken, straw between them
practice floor > small barrel : lamp oil, moved well back
practice floor > basket : chalk and rags
practice floor > row household 1.8 : wet sacks and buckets of water
practice floor > tub : water, always full
walls > tapestry : a swan ship
walls > painting : a sharp faced woman, her teacher
walls > painting : cliffs
walls > wall map : the sky in Hearthfire
walls > tapestry : plain gold
walls > small hanging : rules for pupils
walls > shield : scorched, for practice
walls > wall map : a circle, with parts named
more > row household 1.8 : pupils' targets, stacked
more > row stores 1.8 : reagents in jars
more > row household 1.8 : trunks from the ship
more > row household 1.6 : books not yet unpacked
more > row stores 1.4 : charcoal
""")
rows('Home29', """
!boots waiting > row household 2 : boots in pairs, some waiting for their owner and some for a buyer
boots waiting > row clothes 1 @1.5 : coats waiting for elbows
!mending table > side table : upstairs, where it is quiet; she eats at it too = tools full a good knife, leather, a bowl from the cookhouse
mending table < front plain stool : Faustina Ree, hers; the leg is mended
mending table ^ candle : she counts them
wash trough > bucket : rags soaking
wash trough > washstand : mended with wire
own chest > household chest : patched at two corners, and it holds what patches are cut from
own chest > small hanging : squares of everything she has ever mended
!bedroll > bed : the cover is all patches
bed side > small rug : plaited from what was too small to sew
pilgrims' cloaks > row clothes 1.4 @1.6 : robes and hoods pilgrims never fetched, mended and for sale
padding and wraps > row household 1.4 : wadding, bandage rolls for the ring
padding and wraps > small crate : buttons
rags by colour > standing shelf : by colour, since she has the time = household full folded rags, red to blue
rags by colour > row household .8 : a sack of white
walls > small hanging : one of each stitch
walls > cloak pegs : her own coat
more > row household 1 : a heap of soles
""")
rows('Home30', """
!fire > iron pot : stew he can leave all day
cook side > firewood : he brings it back from the forge
cook side > pan rail : pans he beat out himself
old lamp bench > row household 1 : lamps nobody came back for
old lamp bench > hanging lantern : one that works
!ledge * tools full : lamps in pieces, a vice, a file, wire
!eating table > square table : iron legs, his own = kitchen some meat, a heel of bread, a mug the size of a pot
eating table < front chair : Gaxeel Ironhand, made for his weight
eating table < left plain stool : his forge boy, on pay day
eating table ^ table lamp : the best of the old lamps
!shield wall > shield : banded, the first he was not ashamed of
shield wall > crossed blades : his master's
shield wall > low cupboard : he keeps his plates in it = household some a clean rag, polish
iron from upriver > row stores 1.4 : bar and scrap
iron from upriver > small barrel : quench oil
oil jars > row stores 1.2 : jars and an old lantern, left with the house
!bed > bed : short of his feet by a hand
bed side > small rug : a hide
bed side > wall lamp : an old brass one
river things > household chest : his clothes, and a net he means to use
river things > row tools 1 @1.5 : rods and a fish spear
river things > small hanging : scales painted on bark, from home
tools brought home > row tools 1.6 @1.5 : hammers too good to leave
tools brought home > work bench : he cannot leave it alone at night = tools full half made hinges, tongs, a small hammer
drawings > side table : charcoal = papers full drawings of hinges, blades, one of a bird
drawings > painting : a gate he would like to make
walls > tool rail : files
walls > shield : dented, not his work, kept as a warning
walls > small hanging : a tally of blades made
more > row stores 1.2 : hinges in a box
""")
rows('Home31', """
fire > iron pot : tea, black
tea side > short firewood : and spoiled sheets to start it
eating table > side table : cleared once a day, and he eats standing = kitchen few a cup, a plate over a plate
deeds to return > low shelf : due back at the hall, and one is late = papers full deeds, rolled
deeds to return > row household .8 : a basket of spoilt paper
!his own desk > desk : his own work, face down when someone knocks = papers full rubbings, a lens, notes in a small hand
his own desk < front plain stool : Lucan Severinus, the happiest hour
his own desk ^ candle : the better oil goes on this side
!court desk > desk : squared off, dull = papers some a deed, a quill, a clean copy
court desk < front chair : Lucan Severinus, mornings
court desk ^ table lamp : the court pays for the oil
rubbings > wall map : a whole lintel, taken in four sheets
rubbings > row household 1.2 : rolls stood in a crock
rubbings > small hanging : a hand, or a leaf; he changes his mind
!berth > bed : papers under the pillow
bed side > small rug : inky at one corner
clothes > wardrobe : one court gown, four shirts
rolled rubbings > row household 1.4 : tubes, chalked by place
rolled rubbings > easel : one he is joining up
bookcase > bookcase : dictionaries of a language nobody speaks = papers full old books, slips in every page
bookcase > small hanging : an alphabet, with gaps
broken lintel pieces > row household 1.4 : stone, bedded in straw
broken lintel pieces > side table : the piece he looks at = offerings few one carved stone, a chisel, a rubbing on paper
walls > wall map : a rubbing of a door
walls > small hanging : letters of an old alphabet
walls > painting : a ruin, drawn on the spot
more > row household 1 : tubes
""")
rows('Home32', """
!fire > iron pot : barrack stew, the only thing he can cook
sitting side > chair : Captain Severus Arrius, straight backed
sitting side > small rug : regiment red
kitchen bench > low cupboard : one of each thing, washed = kitchen some a plate, a cup, a loaf under a bowl
ledge * kitchen few : a knife, a pan, a bowl, all scrubbed
firewood > firewood : stacked by length
firewood > row fuel 1.2 : tomorrow's
!report table > table : bare but for the day's report = papers few one report, squared to the edge
report table < right chair : Captain Severus Arrius, his side to the fire
report table < left plain stool : a watchman, who does not stay long
report table ^ table lamp : trimmed
!bay map > wall map : pins for boats, a black one for each he has lost
bay map > low shelf : tide books = papers full tide tables, watch lists
bay map > row household 1 : a horn and an old hat
!weapon wall > weapon rack : six places, one sword
weapon wall > shield : the watch's
weapon wall > crossed blades : his first two
weapon wall > straw post : he still does his hour
dinner side > square table : one plate = kitchen few a plate, salt
dinner side < front chair : Captain Severus Arrius, at six
dinner side ^ candle : straight
dinner side > row stores 1 : dry stores: flour, salt, grain, the oldest in front
!bunks > bed : corners you could cut yourself on
bed side > household chest : everything folded to one size
bed side > small rug : square to the bed
uniform > wardrobe : two uniforms, one mourning band
uniform > row clothes .8 @1.5 : the wet one
letters home > desk : a letter begun eleven times = papers some a letter, a small portrait
letters home < front chair : Captain Severus Arrius, on Sundas
letters home ^ candle : low
!armour stand > armour stand : polished, standing as he would
armour stand > row tools .8 @1.5 : straps, a glove, a pot of wax
empty bunks > row household 2 : five men's bedding, rolled, never sent for
empty bunks > row household 1 @1.5 : five empty pegs, and one hat
walls > wall map : the city's posts
walls > shield : old, with a name under the rim
walls > painting : a troop, with seven gone
walls > tapestry : the Empire's dragon
walls > small hanging : standing orders
more > row stores 1.4 : candles and a lantern
more > row household 1.4 : winter blankets
""")
rows('Home33', """
fire > iron pot : left by a woman who comes in the mornings
!fireside chair > armchair : Hortensia Vel, its back to the papers
fireside chair > woven rug : dark blue, worn to a path
fireside chair > side table : for a glass = household few a glass, a book face down
pantry bench > low cupboard : plain food, good plates = kitchen some bread, cold fowl under a cover
ledge * kitchen some : a dish of apples, plates
wine > row stores 1.4 : wine, more than a guest would remark on
wine > small barrel : brandy
!case table > long table : the case, in piles, a season old = papers full depositions in five piles, a dried cutting in a jar
case table < front chair : Hortensia Vel, when she gives up on the chair
case table ^ table lamp : left burning again
crates never unpacked > row stores 1.8 : from the last posting
crates never unpacked > large crate : it has a cloth on it and does as a table
!law books > bookcase : used = papers full law books with slips in them
law books > bookcase : inherited = papers full tall old law books
law books > painting : a judge, not a kind one
dinner table > square table : laid by someone else = kitchen some a covered plate, one glass
dinner table < front chair : Hortensia Vel, late
dinner table < back chair : her clerk, once a week
dinner table ^ candle : good wax
!berth > good bed : carved, came with the office
bed side > woven rug : plain
robes > wardrobe : three robes, black, and one green dress
robes > mirror : small, hung high
private letters > desk : locked drawer = papers some letters tied in tape
private letters < front chair : Hortensia Vel, not often
private letters ^ candle : half burnt
dressing side > chest of drawers : linen = household some a lace glove, a candle, a bottle to sleep by
dressing side > small rug : by it
old judge's things > row household 1.6 : his boxes; nobody has come
old judge's things > armchair : nobody, the old judge's; she has never sat in it
old judge's things > tapestry : a hunt, his taste
walls > painting : a lake
walls > tapestry : scales and a sword
walls > painting : a woman in grey
walls > small hanging : an oath, framed in cloth
walls > tapestry : plain green, for the draught
more > row household 1.6 : trunks
more > row stores 1.4 : candles and jars
""")

rows('Home34', """
!fire > iron pot : fish and rice, kept at the back
cook side > short firewood : offcuts burn fast
cook side > pan rail : one pan, one ladle, a basket she wove
ledge * tools full : withies soaking in a pail, a knife with a wrapped handle, twine
soaking trough > bucket : for topping up
withies > row stores 1.8 : withies, peeled and not
withies > tall jar : the thin ones for handles
!weaving floor > plain stool : Neeta Kur, low, with room for a basket between her knees
weaving floor > rush rug : her own work, to save her feet
weaving floor > basket : half made, its ribs standing up
weaving floor > hanging basket : the pattern
herbs to sell > row for sale 1.2 : herbs, in baskets that cost more than the herbs
herbs to sell > drying elves ear : a pilgrim asked for it
!finished baskets > row for sale 1.8 : small to large
finished baskets > hanging basket : the smallest
finished baskets > wall shelf : lids = for sale full lids and trivets
eating table > square table : reed ends swept to one side = kitchen some a bowl of stew, a fish, a jug
eating table < front plain stool : Neeta Kur, hers
eating table < left plain stool : a neighbour, who brings the herbs
eating table ^ candle : in a holder of twisted reed
!berth > bed : a woven mat under the mattress
bed side > small rug : red and undyed reed
own things > household chest : clothes, with a basket for each kind
own things > small hanging : her mother's knot
dyed reed > row stores 1.6 : red, black and green reed, in hanks
dyed reed > row household 1 @1.6 : hanks drying
!dyed reed > bed : a pilgrim, who pays by the night
brought from Hixinoag > row household 1.4 : baskets from home, not for sale
brought from Hixinoag > small chest : letters, and a lump of home clay
big baskets > row stores 1.8 : baskets as tall as a child
big baskets > large crate : handles
walls > small hanging : a sampler of weaves
walls > tapestry : woven grass, a wedding piece
walls > tool rail : a hatchet and a coil of cord
walls > hanging basket : more
walls > small hanging : a fish in split cane
more > row stores 1.6 : willow, from upriver
more > row for sale 1.4 : seconds
walls > small hanging : a pattern for a lid
walls > row tools .8 @1.6 : knives and a small saw
walls > small hanging : her mother's knot again, smaller
walls > row household 1 @1.6 : hats she made and did not sell
""")
rows('Home35', """
!coffee side > side table : coffee, the one thing he does slowly = kitchen some a brass pot, a tiny cup
fire > iron pot : hot water
coffee side > small rug : for sitting on
coffee side > short firewood : a small neat stack
net bench > tool rail : twine, a knife, the pegs the last tenant left
ledge * tools some : a bottle, a knife, a coil of twine nobody has moved
!eating table > square table : clean = kitchen few flat bread, cheese, a tankard
eating table < front plain stool : Hamid al-Tarik, back to the wall
eating table ^ candle : one
twine chest > household chest : twine; he has looked and shut it again
twine chest > cloak pegs : a travelling cloak, a head cloth
!berth > bed : a blanket pulled flat
bed side > small chest #2 : his pay; the key is round his neck
prayer carpet > small rug : small, red, and facing the right way
prayer carpet > wall lamp : pierced brass, from Sentinel
prayer carpet > small hanging : a line of fine writing
!sword rack > weapon rack : three swords, one wrapped
sword rack > crossed blades : practice ones
sword rack > armour stand : light mail
old nets > row stores 2 : rope in heaps
old nets > hanging net : left to dry a year ago
old nets > hanging net : another
old nets > bale : barrels, never opened
old nets > bale : a crate, opened once
old nets > large crate : anchors too small for any boat now built
old nets > store barrel : pitch, set hard
old nets > small barrel : floats
old nets > large crate : lead weights
net loft > hanging net : grey with dust
net loft > hanging net : with the holes half mended
net loft > large crate : floats, cork and glass
net loft > bale : netting, new, bought at a bad price
net loft > small barrel : tar oil
!net loft > straw post : for whoever pays to learn, with room to swing
net loft > basket : shuttles
net loft > row stores 2.4 : cork, rope and rotten line
net loft > row tools 1.2 @1.5 : wooden paddles
walls > tapestry : the only thing he bought here
walls > small hanging : a number painted by the last tenant
walls > tool rail : gaffs
walls > shield : round, scarred
walls > cloak pegs : oilskins, not his
walls > tool rail : more needles
walls > small hanging : tide marks in chalk on a board
walls > tapestry : an old sail
more > row stores 2.4 : old rope
more > row stores 2 : cork
more > row stores 2 : rope, coiled
more > row household 1.6 : a broken boat seat and oars
more > row stores 2 : rope and empty baskets
""")
rows('Home36', """
fire > iron pot : broth, sent in
!sitting side > armchair : Aurelia Hul-Keeth, closest to the warmth
sitting side > small rug : fine
sitting side > short firewood : in a brass box
spice boxes > low cupboard : inlaid boxes, a gift at each birth = household some small inlaid boxes
petitioners > settle : a petitioner, on hard cushions
petitioners > painting : the council, forty years ago
!dinner table > side table : laid for two and used by one = kitchen some two places, one untouched
dinner table < left chair : Aurelia Hul-Keeth, hers
dinner table < right chair : nobody, it is her mother's place and it is still laid
dinner table ^ candle : silver
ink trough > row household .6 : she washes her own pens, and they dry here
ink trough > small hanging : a family crest
!family cabinet > show case #2 : portraits, a ring, her mother's comb; she has the key
family cabinet > painting : all of them
!berth > good bed : dark wood, high at the head
bed side > small rug : silk
reading chair > armchair : Aurelia Hul-Keeth, with the river under the window
reading chair > standing lamp : tall, by her shoulder
council papers > standing shelf : this year's = papers full council papers, tied by month
bookcase > bookcase : histories = papers full histories, two of them by her
writing side > side table : speeches, and she writes them standing = papers some a speech with half of it struck out
writing side ^ table lamp : green glass
clothes > wardrobe : grey, and one red for sittings
clothes > mirror : old glass
walls > tapestry : the city, in thread
walls > painting : her mother, young
walls > small hanging : a pressed flower, framed
more > row household 1 : boxes of old papers
""")
rows('Home37', """
!fire > iron pot : glue, and next to it soup; she has mixed them up once
cook side > short firewood : and old soles
eating table > square table : swept, not wiped = kitchen some bread, a jar of cabbage, nails
eating table < front chair : Uta-Meeh, hers
eating table ^ candle : smoky
!boots for the watch > row for sale 1.6 : twelve pairs the same, in two lines
boots for the watch > slate : who has paid
hides > row stores 1.4 : hides, rolled
hides > cloth rack : one stretched
!boot bench > plain stool : Uta-Meeh, worn to her shape
ledge * tools full : a boot at every stage, a hammer, wax, leather
wall of lasts > row tools 1.4 @1.6 : lasts, a name on each
wall of lasts > low shelf : more lasts = tools full wooden feet in pairs
!berth > bed : plain
bed side > small rug : sheepskin
own things > household chest : and boots on it, her own worst pair
own things > cloak pegs : a leather apron
finished pairs > standing shelf : waiting to be fetched = for sale full shoes in pairs
finished pairs > side table : one very fine pair, ordered by nobody = for sale few red shoes
thread and wax > row tools 1 @1.5 : hanks of cord
thread and wax > low shelf : = tools full wax, rivets, laces in coils
hides to season > row stores 1.4 : hides that want another month
hides to season > small barrel : bark liquor
walls > tool rail : knives
walls > small hanging : a boot, painted, an old shop sign
walls > tapestry : hide, tooled all over
more > row stores 1 : scraps
""")
rows('Home38', """
!fire > iron pot : eel, again
cook side > short firewood : driftwood off his own bank
cook side > pan rail : a wide flat pan
!eating table > square table : receipts on a spike in the middle of it = kitchen some fried fish, bread, a heap of receipts
eating table < front chair : Tavius Sharp-Tooth, chewing and reading
eating table ^ candle : he counts by it
scales > side table : a scale with a thumb mark on it = tools some a tally, a knife, coins in a saucer
scales > slate : prices, rubbed out twice today
!salt fish > row for sale 1.6 : boxes of salt fish
salt fish > hanging fish : the good ones
eel trough > tub : live ones, turning over
eel trough > bucket : ice melt
eel trough > tool rail : paddles and a long ladle
!barrels > store barrel : eels in brine
barrels > small barrel : eels in oil
barrels > row stores 1 : salt
!bed > bed : damp, whatever he does
bed side > small rug : sacking
own things > household chest : clothes in cedar shavings
own things > cloak pegs : oilskins and one good hat
toll receipts > side table : a complaint, fifth draft = papers full receipts in piles by month, a letter
toll receipts < front plain stool : Tavius Sharp-Tooth, nightly
toll receipts > low shelf : earlier years = papers full receipts, boxed
spare baskets > row household 1.4 : fish baskets, empty
larder chest > small chest : the toll receipts, and the money with them; he has the key
larder chest > row stores 1 : potatoes, flour
walls > wall map : the river, with every landing and its toll
walls > small hanging : the largest eel, traced
walls > painting : a boat he had to sell
more > row stores 1 : ropes
""")
rows('Home40', """
fire > iron pot : he has it brought in
!sitting side > armchair : Drusus Faleria, his; it sees the door and the bed
sitting side > short firewood : enough
sitting side > small rug : somebody's
bargain table > square table : nothing on it until you put something there = papers few a slip of paper, face down
bargain table < front plain stool : a visitor, who sits lower than he does
bargain table ^ candle : on the visitor's side
linen chest > household chest #2 : towels on top; he has the key
linen chest > small hanging : the wash room's old rules
!other people's things > standing shelf : no labels = household full a clock, a flute, one boot, a sealed jar
other people's things > row household 1.6 : baskets and boots, none of them his
other people's things > wall shelf : small things of worth = household full silver in a saucer, a knife, a flute
!bedroll > bed : a clear line to the door
bed side > small rug : over the loose board
ledge * household some : a razor, a basin, a clean shirt folded
wash trough > mirror : he can see behind him in it
locked shelf > small chest #5 : what is owed; he has the only key
locked shelf > cloak pegs : four coats, four sizes
walls > painting : a stranger's grandmother
walls > small hanging : a pilgrim badge or two
more > row household 1 : more bags
walls > small hanging : a list of dates, no names
walls > row household 1 @1.6 : hats and a cane, all left behind
walls > small hanging : a calendar two years old
walls > painting : a ship, face not quite square to the wall
walls > row clothes 1 @1.6 : coats nobody has come for
""")
rows('Home41', """
fire > iron pot : beans
wraps drying > row clothes 1 @1.6 : wraps, washed pink
wraps drying > short firewood : split for exercise
!eating table > square table : she eats for two = kitchen full a mound of bread, fish, sugar in a bowl
eating table < front plain stool : Khajiit-Who-Strikes, one foot on the rung
eating table ^ candle : short
!the one cup > side table : where it can be seen from the door = offerings few one dented cup, polished
the one cup > small hanging : the bill for that fight
!straw post > straw post : the stuffing is out on her good side
straw post > row household 1 : spare straw, sewn into sacks
straw post > shield : for somebody else to hold
liniment bench > plain stool : Khajiit-Who-Strikes, afterwards
ledge * household full : bandages, a basin, a bottle, torn linen
practice weapons > weapon rack : wood, all of it chipped
practice weapons > crossed blades : blunt
!beds > bed : she falls into it
bed side > small rug : moons on it
own things > household chest : one silk shirt, for when she wins
own things > cloak pegs : a hooded cloak
caravan keepsakes > low table : = offerings some a horn, a braid of horse hair, a shell
caravan keepsakes > woven rug : from the tent she was born in
spare beds > row household 1.4 : mats for fighters who cannot get home
spare beds > row clothes .8 @1.5 : their coats
wraps chest > small chest : her stake for the next fight, under the clean wraps; she has the key
wraps chest > hanging cloth : more, drying
walls > tapestry : a tent door
walls > small hanging : a list of names, four crossed through
walls > painting : a fighter she hopes to meet
more > row stores 1 : rice and beans
""")
rows('HomeWeaver', """
!fire > iron pot : lentils
cook side > short firewood : kept well away
eating table > side table : a cloth on it, her own = kitchen some soup, bread, a cup with a cracked lip
eating table < front chair : Gemma Ruso, hers
eating table ^ candle : for eating only, never by the loom
flax by the door > row stores 1.4 : flax as it comes, in stooks
flax by the door > tub : some of it steeping
!loom > loom : a sheet half done on it
loom side > plain stool : Gemma Ruso, at the loom
loom side > spinning wheel : for the girl who winds
loom side > basket : bobbins
!yarn wall > row household 1.4 @1.6 : hanks of cord, by thickness
yarn wall > low shelf : = stores full spools and cones
!berth > bed : the best sheets in the ward
bed side > small rug : rag, from thrums
own things > household chest : her wedding linen
own things > cloak pegs : a shawl
!folding table > side table : big enough for a sheet = household full folded linen, an iron, a sprig
folding table > ceiling lamp : over the fold
finished linen > standing shelf : away from the smoke = for sale full folded sheets, tied with tape
finished linen > household chest #1 : the fine stuff; she has the key
orders for the baths > row for sale 1.4 : linen in tens
orders for the baths > slate : what the baths owe
walls > tapestry : her masterpiece, twenty years old
walls > small hanging : a pattern
walls > small hanging : another, never finished
walls > tool rail : pegs and cord
more > row stores 1.2 : tow, for stuffing
""")
rows('HomeDyer', """
!fire > iron pot : food, and marked so
cook side > short firewood : a good deal goes under the vat
eating table > side table : red rings on it = kitchen some a pie, a cup that will never be clean
eating table < front plain stool : Dyes-Her-Hands, hers
eating table ^ candle : she matches colour by day only
wet cloth > hanging cloth : red, dripping
wet cloth > hanging cloth : a second time through
!vat side > small low shelf : what is dry and dyed, for sale = for sale full shirts and gowns folded by colour, a hood on top, gloves
!vat side > plain stool : Dyes-Her-Hands, stirring, on it to reach
vat side > bucket : for the drain
vat side > tool rail : paddles, each a colour
!berth > bed : red finger marks on the post
bed side > small rug : her first good red
own things > household chest : clothes, none of them white
own things > cloak pegs : a leather apron
!colour samples > side table : = for sale full bowls of colour in order, light to dark
colour samples > row for sale 1.2 @1.6 : skeins, light to dark
mordant jars > standing shelf : out of reach of anyone's children = stores full jars of alum and iron, sealed
mordant jars > tall jar : stale, on purpose
!madder and weld > row stores 1.8 : roots and yellow stalks, dry
madder and weld > wide jar : ground
drying loft > hanging cloth : red
drying loft > hanging cloth : yellow
drying loft > hanging cloth : a mistake, and rather good
drying loft > row household 1.2 : pegs and poles
walls > tapestry : every red she can make
walls > small hanging : a hand print
walls > tool rail : tongs
walls > small hanging : a bird, in weld yellow
more > row stores 1.4 : madder, unpacked, and white linen from the weaver
more > row household 1.2 : cloth to send back
walls > row tools .8 @1.6 : scoops and strainers
""")
rows('HomeCastleBankFactors', """
!cargo samples > bed : @Varro Hixeet, by the door; he is up before the tide and does not wake her
cargo samples > row clothes .6 @1.5 : his sea coat
store boards * stores full : a basket from every hold: grain, salt, fruit
store side > crate : samples not yet entered
!dinner table > side table : they talk about food here = kitchen some two plates, a dish with a lid
dinner table < left chair : Nuxal-Tei, the factor
dinner table < right chair : Varro Hixeet, her partner
dinner table ^ candle : between them
!ledge * papers full : her ledgers, open, in the light
her ledgers > plain stool : Nuxal-Tei, sideways to the window
!customs chest > household chest #4 : customs seals and what was taken; only he has the key and she has never asked
customs chest > small hanging : the harbour's seal
!his desk > side table : squared off = papers some a tide book, wax, an inkwell
his desk > wall map : the anchorage
!family-bed > bed : hers
second bed > row household 1 : spare linen and a packed basket
bed side > small rug : shared
clothes > cloak pegs : two coats of office
clothes > chest of drawers : hers above, his below = household some gloves, a silver cup
window seat > plain bench : Nuxal-Tei, watching for a sail
window seat > small rug : a cushion's worth
gifts from captains > low shelf : none of it was asked for = offerings full shells, a carved whale, a bottle
gifts from captains > row household 1 : more in boxes
walls > painting : a boat they came home in
walls > small hanging : signal flags
walls > tapestry : a harbour
more > row stores 1 : tea
walls > small hanging : a tide table
walls > row household .8 @1.6 : hats for a windy deck
""")
rows('HomeCastleBankTallyHouse', """
!firewood > bed : @Wets-the-Ink, never made; Yusra will not have the ink upstairs
store boards * household full : two of everything, each marked
store side > firewood : shared, and argued over
!eating table > side table : a line of ink across the middle = kitchen some two bowls, one washed
eating table < left chair : Wets-the-Ink, on the stained side
eating table < right chair : Yusra at-Hadri, on the clean one
eating table ^ candle : Yusra's
!ledge * papers full : pens, blots, a page she has ruined
ink-stained desk > plain stool : Wets-the-Ink, on a stained one
!tally chest > household chest #3 : tallies, bank business; each has a key
tally chest > slate : who paid for what
old folios > standing shelf : borrowed from the bank = papers full folios
!paired-bunks > bed : @Yusra at-Hadri, made flat
two beds > small rug : Yusra's, beaten weekly
Yusra's things > small chest : folded
Yusra's things > mirror : clean
Yusra's things > low shelf : in height order = household full jars, books, a flower in a cup
washing > hanging cloth : shirts, some of them grey
washing > washstand : scrubbed by Yusra
!neat desk > side table : columns = papers some a ruled page, one pen
neat desk > plain stool : Yusra at-Hadri, straight
Wets-the-Ink's things > row household 1.2 : a heap
Wets-the-Ink's things > cloak pegs : everything she owns, on the same peg
walls > small hanging : a prayer, Yusra's
walls > painting : a crooked boat, by Wets-the-Ink
walls > wall map : Taneth
more > row household 1 : boxes neither will unpack
walls > small hanging : whose week it is to sweep
walls > row household .8 @1.6 : bags, one of them stained
walls > painting : a clean copy of the crooked boat, by Yusra
""")
rows('HomeUpperGateEelSeller', """
!eel tubs > bed : @Okeel-Wan, down here with the tubs; he wakes when they stop splashing
store boards * tools full : baskets in a stack, a paddle, rope
store side > tub : a bucket of live fish
crate table > low table : a door on two crates = kitchen some two bowls of stew, one spoon
crate table < left plain stool : Neetra-Ussa, hers
crate table < right plain stool : Okeel-Wan, his
crate table > hanging net : dripping
!trap mending > plain stool : Neetra-Ussa, for the light
ledge * tools full : split cane, twine, a basket with its side out
!family chest > small chest : all they have, and room to spare
family chest > small hanging : a fish bone, on thread
selling baskets > row for sale 1.2 : baskets of fish under wet leaves
selling baskets > hanging fish : what did not sell
!family-bed > bed : with every blanket they own
second bed > row stores 1 : straw, for when there is a third
bed side > rush rug : for both
oilskins > cloak pegs : one good, one mended past mending
net twine > row stores 1 : twine in balls
net twine > plain stool : Okeel-Wan, evenings
from Giovesse > low table : = offerings some a painted egg, a shell, a drawing of a house
from Giovesse > row household 1 : what they carried here
walls > small hanging : sacking, over a crack
walls > tool rail : a paddle and a coil of rope
walls > small hanging : a child's shirt, kept
more > row stores 1 : cane
walls > row tools .8 @1.6 : knives and a hank of twine
walls > small hanging : more sacking, over another crack
walls > row household .8 @1.6 : baskets on nails
walls > small hanging : a tally of what they owe
""")
rows('HomeUpperGateHerbDryer', """
!fresh cut > bed : @Hul-Xeeth, down here under what was cut today; nothing over it
fresh cut > drying elves ear : the first of it, up already
store boards * stores full : cut today, wet
store side > bucket : stems in water
!eating table > side table : leaves get into everything = kitchen some flat bread, green cheese
eating table < left plain stool : Tsalla-Mei, hers
eating table < right plain stool : Hul-Xeeth, who turns the leaves
eating table ^ candle : in a glass
!ledge * stores full : leaves in one layer, to be turned at noon
turning sill > drying frost mirriam : above it
family chest > household chest : clothes for two, smelling of sage
family chest > small hanging : two hands, stitched
!dried and tied > row for sale 1.2 : bunches, by the dozen
dried and tied > drying elves ear : ready
!family-bed > bed : nothing over it
second bed > row stores 1 : stems for the fire
bed side > small rug : woven grass
string and sacking > row stores 1 : sacking, string in balls
upper sill > plain stool : Tsalla-Mei, picking over
upper sill > side table : = stores full stripped leaves
winter herbs > drying frost mirriam : for the cold months
winter herbs > drying elves ear : likewise
winter herbs > low shelf : = stores full sealed jars
walls > small hanging : a leaf chart
walls > tool rail : small sickles
walls > tapestry : a field in flower
more > row stores 1 : stalks for the fire
walls > small hanging : another leaf chart, by someone better
walls > row household 1 @1.6 : hats and a basket
walls > row household .8 @1.6 : bunches on nails
""")
rows('HomeCastleGateTollHouse', """
!broken seals > slate : Teeka-Vel's broken seals, pinned in rows with the owner's name
broken seals > row household 1.2 : boxes of more
broken seals > side table : = papers some wax, a knife, a pot of glue, a permit cut in half
store side > short firewood : taken in toll
gate gear > tapestry : an old banner of the gate, brown at the folds
gate gear > cloak pegs : ropes and a chain
eel basket tallies > wall map : the ponds, with who owes from which
eel basket tallies > small hanging : tally strings, knotted by the week
his end > small hanging : reeds from home
his end > cloak pegs : his coat and his other coat
west boards * household full : tally sticks, lost gloves, a broken lute
east boards * stores full : sealed jars and small bales, each with a ticket
!eating table > side table : they eat in turns = kitchen some soup under a plate, a note
eating table < left chair : Marcia Tullus, at six
eating table < right chair : Teeka-Vel, at ten
eating table ^ candle : left lit for the other
!ledge * papers full : coin in piles of ten, a tally book
counting desk > plain stool : Marcia Tullus, no one speaks to her while she counts
!tally chest > household chest #4 : the toll money; it wants both their keys
tally chest > small hanging : the table of tolls
!paired-bunks > bed : @Marcia Tullus, she can see down the stair from it
his end > bed : @Teeka-Vel, as far from hers as the floor allows
his end > small rug : rush
his end > household chest : his; seals, and one good shirt
his end > row household 1.4 : old ledgers, tied in stacks
two beds > small rug : worn at one side
clothes > cloak pegs : gate coats
clothes > chest of drawers : a drawer each = household some a whistle, a glove
lanterns > row tools 1 @1.6 : gate lanterns, trimmed
lanterns > low shelf : = tools full candles, wicks, a lantern
seal books > side table : = papers full books of permits, true ones
seal books > plain stool : Teeka-Vel, comparing
eel basket tallies > row stores 1.8 : tally sticks by the bundle
eel basket tallies > low shelf : = papers full tally books, damp
eel basket tallies > basket : one, held as evidence
gate gear > weapon rack : two spears for show
gate gear > row tools 1.8 : rope, a mallet, a lantern
gate gear > large crate : festival bunting
confiscated bales > bale : linen, undeclared
confiscated bales > bale : wine that was declared as cabbages
confiscated bales > row stores 1.4 : what nobody has claimed
walls > tapestry : the city arms
walls > wall map : the roads in
walls > shield : the gate's
walls > small hanging : fines
walls > cloak pegs : wet things
walls > tool rail : hooks
walls > small hanging : a calendar of market days
more > row stores 1.6 : bales
more > row household 1.4 : lost property
more > row stores 1.4 : barrels of lamp oil, small
walls > small hanging : the watch's hours
walls > painting : the gate when it was new
walls > row tools 1 @1.6 : keys for doors that are gone
walls > small hanging : a warning about onions
walls > wall map : the marsh roads, most crossed out
walls > tapestry : a faded market
walls > row clothes 1 @1.6 : cloaks taken for toll
walls > row household 1 @1.6 : hats, left behind
""")
rows('Shopfloor', """
!behind the counter > standing shelf : small and stealable things, at his back = for sale full knives, twine, candles, pegs in jars
behind the counter > small chest #3 : takings; the key is on his belt
behind the counter > plain stool : Titus Faenius, when it is quiet
customers > small rug : worn through by the counter
red clay pottery > standing shelf : from the delta = for sale full red bowls and jugs, largest at the bottom
red clay pottery > row for sale 1.2 : big pots
!cloth and rope > cloth rack : bolts
cloth and rope > row for sale 1.2 : rope by the coil
!tools and torches > row for sale 1.6 @1.6 : spades, saws, torches
tools and torches > row for sale 1.4 : buckets, a plough share, torches in a tub
tools and torches > low shelf : = for sale full lamps, hinges, nails by the scoop
provisions > low shelf : = for sale full salt, hard cheese, dried fruit
provisions > hanging meat : ham
!barrels > store barrel : ale
barrels > small barrel : pickled fish
barrels > row for sale 1 : apples, and some better apples
stock on the turn > crate : not yet priced
!counter top * for sale some : what the last customer turned over and left
!low pigeonholes * for sale full : nails and hinges, a kind to a hole
!second pigeonholes * for sale full : candles, soap, small jars
!third pigeonholes * for sale full : twine, spoons, cups
!top pigeonholes * papers full : what is owed, by street
!own chest > household chest #1 : four generations of good shirts
bed side > small rug : from stock
!bed > good bed : his grandfather's
own table > square table : he eats when he shuts = kitchen some a pie, ale
own table < front chair : Titus Faenius, his
own table < left chair : his brother, held at Slough Point; it is kept for him
own table ^ candle : from stock
for his brother > side table : a basket packed again each week = offerings some warm socks, a cake, a letter
for his brother > cloak pegs : his brother's coat
order books > desk : = papers full order books, a list that says who owes
order books < front plain stool : Titus Faenius, after closing
order books ^ table lamp : good
old stock > row household 1.2 : what never sold, back to his great grandmother
old stock > large crate : hats
walls > painting : the shop, a hundred years ago
walls > slate : no credit, and four exceptions
walls > tapestry : a remnant
walls > small hanging : the founder's licence
walls > cloak pegs : aprons
walls > tool rail : ladles and scoops
more > row stores 1.6 : flour and beans
more > row for sale 1.4 : baskets
more > row stores 1.4 : things to unpack
more > row for sale 1.4 : boots
""")
rows('SmithyShop', """
!forge side > anvil : an arm's length from the fire
forge side > tool rail : tongs and hammers
forge side > tub : to quench in
grindstone > grindstone : the wheel is his, the frame was here
grindstone > bucket : water for the stone
coal and scrap > row fuel 1.2 : coal
coal and scrap > small crate : scrap
!armour bench > armour bench : the Company's banded shield, half made
armour bench > tool rail : rivets, tongs and leather
!sales rail > weapon rack : for sale, all plain, all sound
sales rail > shield : for sale
sales rail > armour stand : a chest piece somebody ordered and did not fetch
!blades waiting > row for sale 1.2 @1.5 : swords and axes, waiting for their fighters
blades waiting > small barrel : more, points down
bar iron > row stores 1.4 : bars by thickness
bar iron > small hanging : his mark, and his price
walls > crossed blades : not for sale
walls > slate : jobs, in order
walls > shield : dented, brought in to be saved
walls > cloak pegs : leather aprons
more > row stores 1 : charcoal
more > row tools 1 @1.6 : moulds and old horseshoes
""")
rows('HomeHerbalist', """
!stove side > iron pot : a syrup, stirred when she passes
stove side > short firewood : dry
!behind the counter > standing shelf : what must be asked for = for sale full stoppered bottles
behind the counter > plain stool : Meeh-Sei, seldom
!stock jars > standing shelf : by complaint, not by name = for sale full jars, with a drawing before each: a head, a stomach, a foot
stock jars > tall jar : bark
stock jars > wide jar : leeches, with a cloth tied over
customers > plain bench : the sick, waiting
customers > small rug : easy to wash
baskets from Hixinoag > row stores 1.6 : came this morning, wet
baskets from Hixinoag > drying elves ear : up first
!alchemy bench > alchemy set : anyone may use it, for a coin
alchemy bench > wall shelf : clean glass = tools some flasks, a mortar and pestle
wash trough > bucket : muddy roots
!drying lines > drying frost mirriam : a week old
drying lines > drying elves ear : a day old
drying lines > hanging basket : flower heads
cut and tied > work bench : = stores full bundles, string, a small sickle
cut and tied > row for sale 1 : ready for the stall
!single-bed > bed : plain
!own chest > household chest : linen
bed side > small rug : undyed
own table > square table : nothing green on it = kitchen some bread, a boiled egg
own table < front chair : Meeh-Sei, hers
own table ^ candle : unscented
clothes > wardrobe : three smocks, one dress
books > bookcase : herbals, two that contradict each other = papers full herbals, notes
books > small hanging : a chart of the body, wrong in two places
roots in sand > row stores 2 : carrots and garlic in boxes of straw
empty jars > row household 1.6 : jars, washed
empty jars > large crate : corks
walls > tapestry : plain weave, to keep the room warm
walls > painting : hills, not a marsh
walls > small hanging : hours, and what she will not treat
walls > cloak pegs : smocks
walls > tool rail : a scoop and bunches of herbs
walls > small hanging : thanks, from a mother
more > row stores 1.6 : dry stalks
more > row household 1.4 : baskets to go back
more > row stores 1.4 : honey
""")
rows('Home25', """
fire side > firewood : good logs
fire side > armchair : a client, one of some standing
bench by the window > plain bench : callers, before they are called
bench by the window > plant pot : healthy
callers > woven rug : the way to the counter
!counter > counter : nothing on it but a scale and a bell = papers few a ledger, coins in a dish, a receipt waiting for its owner
counter > ceiling lamp : straight down on the coin
!strongbox > fine chest #5 : the bank; Flavia Castellan has the key and there is no second
strongbox > large crate : iron strapped, for coin going out
folios > bookcase : every account since the bank opened = papers full tall ledgers
folios > low shelf : this year = papers full ledgers, a folio of drawings, a box of receipts
ledge * papers full : paper, an inkwell, a jug of worn pens
coin table > square table : coins to be weighed = papers some coin in dishes, a tally, a candle
coin table < front plain stool : Yusra at-Hadri, mornings
coin table ^ table lamp : bright
!Yusra's desk > desk : columns = papers some a page of columns, a quill laid true, an apple
Yusra's desk < front chair : Yusra at-Hadri, straight
Yusra's desk ^ candle : trimmed
!Wets-the-Ink's desk > desk : spattered = papers full blots, crumpled sheets, three open bottles
Wets-the-Ink's desk < front chair : Wets-the-Ink, on one leg of it
!her desk > desk : hers, squared off = papers some one file, one pen
her desk < front good chair : Flavia Castellan, she looks at them over it
her desk ^ table lamp : brass
ledgers > bookcase : closed accounts = papers full ledgers
meeting table > long table : where loans are refused = papers some a contract, a jug of water, cups
meeting table < front chair : a borrower, facing the window
meeting table < front> chair : a borrower's brother
meeting table < back good chair : Flavia Castellan, the light behind her
meeting table ^ table lamp : low
old deeds > bookcase : = papers full deeds in boxes
old deeds > row household 1.6 : deed boxes, by street
!berth > good bed : plain, dear
bed side > woven rug : thick
clothes > wardrobe : grey, all of it good
dressing side > chest of drawers : = household some gloves, a bottle, a silver dish
dressing side > mirror : true
sitting side > armchair : Flavia Castellan, the only soft chair in the building
sitting side > side table : = household some a novel, wine
sitting side > woven rug : warm
own table > square table : = kitchen some supper for one, on silver
own table < front chair : Flavia Castellan, late
own table ^ candle : tall
walls > painting : the founder
walls > tapestry : the arms of Leyawiin
walls > painting : a counting house
walls > wall map : who holds what, by street
walls > painting : a girl with a cat
walls > tapestry : grey and gold
walls > small hanging : the bank's rules
walls > painting : a still sea
walls > tapestry : vines
walls > small hanging : a charter
walls > mirror : small
more > row household 1.8 : deed boxes
more > row household 1.6 : ledgers waiting for a shelf
more > row stores 1.4 : paper, ink
more > row household 1.6 : trunks
more > row stores 1.4 : candles
""")
rows('Home28', """
!fire > iron pot : it never empties and nobody asks
pot side > firewood : a day's worth
pot side > pan rail : pans, blackened
!kitchen bench > work bench : = kitchen full chopped roots, fish heads, a cleaver
kitchen bench > wall shelf : = kitchen full salt, garlic, bay leaves
ledge * kitchen full : bowls draining
stores > row stores 1.4 : potatoes, carrots, cabbages
stores > hanging meat : bacon
!serving table > table : = kitchen full bread cut thick, bowls, a jug
!first table > long table : = kitchen full bowls, crusts, spilt ale
first table < front plain bench : porters, who eat fast
first table < back plain bench : a clerk, who does not
first table > ceiling lamp : smoky
!second table > long table : = kitchen some bowls, cups, a heap of coins still to be won
second table < front plain bench : boatmen, until noon
second table < back plain stool : anyone, on the odd stool
second table < back> chair : an old boatman, whose chair it is
second table > ceiling lamp : smoky too
barrels > store barrel : ale
barrels > small barrel : cider
barrels > small barrel : vinegar, and it has been served by mistake
!wine shelf > standing shelf : dusted every morning = household full bottles from the Grey Heron, none for sale
bowls and bread > low cupboard : = kitchen full bowls in stacks, loaves
bowls and bread > slate : stew, bread, stew and bread
!berth > bed : over the noise
bed side > small rug : from a sailor
own chest > household chest #1 : her share; the key is with the bacon
own chest > cloak pegs : aprons
own seat > chair : Sabina Hissel, shoes off
own seat > side table : = household some a pipe, a cup
flour and roots > row stores 2 : flour, roots in straw
washing > tub : linen soaking in a tub, soap
washing > hanging cloth : shirts, grey
broken stools > row household 1.6 : stools with a leg off, for a wet day
walls > painting : the Grey Heron under sail
walls > small hanging : a lifebelt's rope and a name
walls > tapestry : a harvest supper
walls > shield : an inn's
walls > cloak pegs : coats
walls > small hanging : no fighting
walls > pan rail : ladles
walls > painting : a fat eel
more > row stores 1.8 : beans and barley
more > row stores 1.6 : charcoal and kindling
more > row household 1.4 : a table top without legs
""")
rows('Home39', """
!fire > iron pot : hot water, only that
hot water > bucket : to carry it in
!cutting table > work bench : scrubbed white = kitchen full fish, split and whole, two knives
cutting table > ceiling lamp : bright, over the knives
!hung fish > hanging fish : by the tail
hung fish > hanging fish : by the tail
hung fish > row for sale 1.4 @1.6 : a line of flat ones
!baskets in > row stores 1.2 : the morning's catch
knives > tool rail : knives by length
!scraps > tub : what is not kept
scraps > tub : what is
scraps > small barrel : salt
scraps > cloak pegs : wet aprons, the morning's
scraps > small hanging : tide times, chalked over
knives > small hanging : who owes the room a day
ledge * tools full : fish, a thin knife, a pail of heads
walls > slate : whose turn, whose fish
walls > cloak pegs : wet aprons
more > row stores .8 : salt
walls > row tools 1.2 @1.6 : knives by length
walls > small hanging : the price of eel, by the day
walls > row tools 1 @1.6 : aprons' hooks, scrapers, a saw
walls > small hanging : the rule about washing down
""")

rows('BathInn', """
pool side > row household 1 : jugs for pouring, and one good sponge
pool side > row clothes 1 @1.6 : wraps for the pool, damp
!changing side > plain bench : a bather, with one boot on
changing side > small chest : for clothes, while their owner is in the mud
changing side > row clothes 1.4 @1.6 : coats, a hat, a pair of boots under them
!pot side > iron pot : eel stew, for whoever has a bowl
pot side > short firewood : for the pot
behind the counter > row kitchen 1.2 : jugs and clean bowls
behind the counter > wall shelf : = kitchen full cups, a jar of salt
!first table > square table : = kitchen full bowls, bread, a wet elbow mark
first table < front chair : a traveller, hair still wet
first table < back chair : a traveller, who paid double for the mud
first table < left chair : a boatman, who comes only for the stew
first table ^ candle : low
second table > square table : = kitchen full a pie cut in six, cups
second table < front chair : a captain, dry
second table < back chair : a clerk, with an hour
second table < left chair : anyone
second table ^ candle : low
musician > plain stool : whoever plays tonight
musician > row household .6 : a drum and a hat for coins
!guest-bed > good bed : the rented one, and the better of the two
!guest room > small chest : for the guest, at the foot of the bed
guest room > small rug : new
guest room > side table : = household few a jug, folded linen, a flower
guest room > painting : the baths in the old days, with columns
!host-bed > bed : hers, with a dip in it
her room > small chest #2 : her takings and her good dress; she has the key
her room > cloak pegs : three aprons
her room > small rug : worn
gallery seats > settle : two people who do not want to be downstairs
gallery seats > side table : = household some two cups, a bowl of apples, a book left open
gallery seats > tapestry : herons
towels drying > row clothes 2 @1.6 : linen drying
towels drying > row household 1.6 : baskets of linen, wet and dry apart
!linen > wardrobe : sheets
linen > row household 1 : more linen, and soap
mud jars > row for sale 1.6 : jars of the mud, for people who believe in it
mud jars > small hanging : what it cures
walls > tapestry : reeds
walls > painting : a fat man, floating
walls > small hanging : no blades in the water
walls > small hanging : prices
walls > mirror : steamed over
walls > cloak pegs : guests' coats
walls > tapestry : a river in flood
walls > row clothes 1.2 @1.6 : robes
walls > small hanging : a thank you, in Khajiiti
walls > painting : her grandmother, with a ladle
more > row stores 1.8 : roots and flour
more > row household 1.8 : linen in baskets
more > row stores 1.8 : ale
more > row household 1.4 : wooden clogs in pairs
more > row stores 1.6 : salt and soap
""")
rows('HomeCompany', """
fire side > armchair : whoever the Company wants to please
fire side > small rug : under it
fire side > firewood : dry oak
!signing desk > desk : the contract is already on it = papers some a contract, a pen laid ready, wax
signing desk < front chair : a newcomer, who signs here
signing desk < back good chair : Nuxal-Tei, the factor, facing the door
signing desk ^ table lamp : bright, over the small print
mage's counter > wall shelf : = for sale full scrolls, soul gems, a skull
mage's counter > small hanging : what she charges, and for what
buyers > small rug : with one burn
!spell books > low shelf : behind her, where a buyer can read the backs = papers full spell books, chained
guard's spot > plain stool : Hamid al-Tarik, though he stands
guard's spot > shield : the Company's
!strongroom > household chest #5 : the Company's gold and letters; Opilia Cassena has the key
strongroom > row stores 1.4 : sealed boxes
strongroom > strongbox : ship's money
cargo samples > row for sale 1.8 : a basket from each hold, tipped open
cargo samples > row for sale 1.2 : amber and tusk
!company table > square table : where the real talk is = papers full charts, cups, a list with names crossed through
company table < front good chair : a captain of the Company
company table < back good chair : another captain
company table < left good chair : Opilia Cassena, at the head
company table < right good chair : Nuxal-Tei
company table > tapestry : the bay, woven, with one port picked out
company table > wall map : every river that can take a keel
company table > painting : the first ship
company table > row stores 1.2 : cargo samples, sealed
bay charts > low shelf : = papers full charts in rolls
bay charts > wall map : the bay, with wrecks marked
!berth > good bed : rich, and somebody else could want it
Master's bed > woven rug : from Rihad
Master's bed > tapestry : a ship, gold thread
Master's clothes > wardrobe : velvet, and a plain sea coat
Master's clothes > mirror : tall
!Master's chest > fine chest #4 : hers; the key never leaves her
!Master's desk > desk : = papers some a letter to Leyawiin, a chart, a dagger taken off a pirate
Master's desk < front good chair : Opilia Cassena, nights
Master's desk ^ table lamp : ship's brass
wine and chairs > armchair : Opilia Cassena, with a view of the bed's far side
wine and chairs > armchair : a guest, who is being weighed up
wine and chairs > side table : = household some wine, two good cups
letters > fine bookcase : = papers full letters by port
walls > painting : the first Master
walls > wall map : Topal Bay
walls > tapestry : the Company's flag
walls > painting : a brig in a storm
walls > shield : with the Company's mark
walls > crossed blades : taken off a pirate
walls > small hanging : the Company's rules
walls > painting : Leyawiin's harbour
walls > wall map : pirate sightings
walls > tapestry : waves
walls > small hanging : flags and what they mean
walls > cloak pegs : sea coats
more > row stores 2 : tea chests
more > row stores 2 : cargo not to be spoken of
more > row household 1.6 : sea chests
more > row stores 1.8 : rope and canvas
more > row for sale 1.6 : samples nobody wanted
""")
rows('Dibellaseum', """
!altar top * offerings full : flowers, a silver dish, a doll, honey, small gifts
counter top * household some : flowers in a jug, a book of hymns, soap from the baths
kneeling > small rug : worn in two places
!west benches > long bench : people who come for the singing
!east benches > long bench : people who come to be seen
west benches > row household 1.2 : cushions
tome case > bookcase : = papers full hymns, a life of Dibella in nine books
tome case > small hanging : a lily
!spell counter > side table : = papers some two spell tomes, a bowl for coins
teaching > chair : a pupil, learning to close a cut
teaching > chair : Calvia Ennodius, across from them
teaching > small rug : for kneeling to the work
!offerings > low shelf : = offerings full honey, flowers, a clay heart, painted eggs
offerings > side table : = offerings full flowers in every cup the temple owns
offerings > standing lamp : it is never let go out
flowers > row household 1.6 : flowers in jars
flowers > low shelf : = offerings full cut flowers, some already going
!choir > chair : a singer
choir > chair : a singer
!singer > small rug : where Ysolde Marrec stands
private prayer > plain bench : someone who would rather not be seen
private prayer > small rug : soft
private prayer > small hanging : no words, only gold
private prayer > side table : = offerings some one flower, a folded note
gallery west > settle : people with babies
gallery west > row household 1.4 : hymn books in a basket
gallery west > tapestry : Dibella with a lute
gallery south > row household 1.8 : garlands for the next feast
gallery south > long bench : late comers
candle store > low shelf : = stores full candles by length
candle store > row stores 1.8 : wax, candles, a jar of spare wicks
candle store > crate : lamp glass
walls > tapestry : lilies
walls > tapestry : dancers, hand in hand
walls > tapestry : a garden wall
walls > painting : a woman washing her hair
walls > painting : two faces, one asleep
walls > small hanging : gold leaf on red
walls > small hanging : a prayer for lovers
walls > small hanging : a prayer for after
walls > tapestry : Kothringi women with silver skin, bringing flowers
walls > painting : the temple when it was new
walls > small hanging : ribbons, tied by brides
walls > tapestry : roses
walls > mirror : for looking kindly
more > row household 1.8 : cushions in stacks
more > row household 1.8 : vases
more > row stores 1.8 : lamp oil
more > row household 1.6 : garlands, last month's
more > row household 1.8 : wreaths
more > row stores 1.6 : incense
more > row household 1.6 : festival lanterns
more > row household 1.6 : baskets for flowers
""")
rows('Vesting', """
!vestments > row clothes 1.4 @1.6 : robes in the order of the feasts
vestments > small chest : sashes
!linen press > dresser : temple linen, folded; there is more than one priestess needs = household full altar linen in stacks
!two rolls of bedding > row household 1.2 : linen in piles, and two rolled beds behind the lowest
two rolls of bedding > small hanging : a list of the linen, one line longer than it should be
!stores with bread > row stores 1.4 : flour, oil, and a cloth with today's bread in it
stores with bread > wall shelf : = kitchen some a water jug, two cups, dried fish
standing room > small rug : where three people have stood talking
!low shelf * household full : linen for the altar, folded
!middle shelf * household full : bowls and a silver cup, wiped dry
!high shelf * papers some : hymn books, one for each feast
changing side > cloak pegs : two travelling cloaks among the robes
changing side > mirror : small
walls > small hanging : an old altar front
walls > tapestry : lilies, faded
more > row stores 1 : candle ends
""")
rows('Retreat', """
!single-bed > bed : narrow, one blanket
bed side > small rug : a square of felt
!prayer bench > plain bench : Calvia Ennodius, kneeling more than sitting
prayer bench > small hanging : a lily, badly drawn, by a child
!books > side table : eleven books and no room for a twelfth = papers full eleven books
!own chest > small chest : two robes, and her letters from Leyawiin
writing sill > candle stand : one, for reading
writing sill > row household .5 : a flower in a cup, today's
walls > cloak pegs : a grey cloak
walls > small hanging : her rule, in her own hand
""")
rows('Custody', """
!warders' desk > side table : = papers full the book every prisoner signs, an inkwell tied down
warders' desk > chair : Gaius Torquis, facing the door
!left-prison-bed > bed : straw, boards, nothing that comes loose
!right-prison-bed > bed : the same
search > row household .6 : a basket for laces, knives and whatever else comes out of a pocket
!warder-bunk--1 > bed : @Gaius Torquis, his; nights
!warder-bunk-1 > bed : @Seeka-Neth, hers; days, with the shutter closed
Gaius's bunk > small hanging : a letter in a good hand, pinned up
Seeka-Neth's bunk > small rug : so that the day warder does not wake her
!shared table > side table : = kitchen some his cup, her cup, a note between them
shared table < front chair : Gaius Torquis, by night
shared table < back chair : Seeka-Neth, by day
!weapon rack > weapon rack : a floor away from the cells
weapon rack > small chest : the warders' own
!evidence-stol > household chest #5 : stolen goods; the captain has the key
!evidence-plcn > household chest #5 : a prisoner's own things; the warder on duty has the key
stolen goods > row stores 1 : what would not go in the chest: a jug, a lute, a pair of boots
prisoners' things > row household 1 : boots in pairs, tied
walls > small hanging : the city's law on cells
walls > shield : the watch's
walls > wall map : the watch's rounds
walls > cloak pegs : wet capes
walls > small hanging : faces, wanted
walls > row tools .8 @1.6 : irons and keys, on her side of the gate
more > row stores 1 : lamp oil, straw
more > row household 1 : blankets, counted
""")
rows('Archive', """
!intake > row household 1 : papers handed in today, and books and fair copies for sale
waiting bench > plain bench : people with deeds under their arms
waiting bench > small hanging : what a copy costs
waiting bench > cloak pegs : wet cloaks stay at this end
new papers > low shelf : not yet entered = papers full deeds in trays by day
!first copy desk > desk : cleared = papers few a clean sheet of paper, two quills, a full inkwell
first copy desk < front chair : a second copyist, when there is money for one
first copy desk ^ table lamp : trimmed
!second copy desk > desk : a rubbing of a lintel under the deed he should be copying = papers full a deed, a rubbing, three pens
second copy desk < front chair : Lucan Severinus, his
second copy desk ^ table lamp : smoking a little
!dry stacks > bookcase : = papers full rulings by year
dry stacks > bookcase : = papers full deeds by street
!rolls > low shelf : = papers full rolls, tied
rolls > row household 1 : scrolls and rolled charts in tall jars
!east shelves > bookcase : = papers full folios
walls > wall map : the city, plot by plot
walls > painting : the first archivist
walls > small hanging : no flame past this line
walls > tapestry : the city arms
walls > wall map : the city before the flood
more > row household 1.6 : deed boxes
more > row stores 1.2 : paper in bales, ink
more > row household 1.4 : boxes to be sorted
""")
rows('HearingHall', """
front hall > long bench : people waiting to hear their name
front hall > cloak pegs : cloaks
front hall > small hanging : today's cases
!front bench > long bench : those whose case it is, close enough to be heard
!middle bench > long bench : the public
!back bench > long bench : the public, and whoever came in out of the rain
waiting west > long bench : witnesses, told not to talk
waiting west > long bench : witnesses, talking
waiting west > row household 1.4 : what they brought as proof
!clerk's desk > desk : = papers full the record, three pens, an inkwell
clerk's desk < front chair : the clerk, who writes everything down
clerk's desk ^ table lamp : steady
!case files > bookcase : = papers full case files by year
case files > low shelf : this season's = papers full case files, tied
Hist-cutting case > square table : it has had its own table for a season = papers full depositions, a cutting in a jar, the saw that took it
Hist-cutting case > row household 1 : more of it, on the floor
!judge's bench > armchair : Hortensia Vel, above everybody
behind the bench > row household 1.6 : law books and a spare robe in a chest
behind the bench > tapestry : the scales
!judge's desk > desk : = papers some a ruling half written
judge's desk < front good chair : Hortensia Vel
judge's desk ^ table lamp : green
judge's desk > woven rug : dark
!judge's books > fine bookcase : = papers full law, bound
judge's books > fine bookcase : = papers full older law
judge's books > strongbox : sealed orders
!judge's chair > armchair : Hortensia Vel, between cases
judge's chair > side table : = household some a cup of water, a book of rulings, a candle
judge's chair > small rug : by it
copy desks > desk : = papers full copies, wet
copy desks > desk : = papers full copies, dry
copy desks < front chair : a copyist
old cases > bookcase : = papers full closed cases
old cases > bookcase : = papers full closed cases, some of them wrongly
old cases > bookcase : = papers full closed cases, older than the city's walls
upper front > row household 2 : linen for the law day, and candles
upper front > settle : clerks, at noon
walls > tapestry : the Empire's dragon, never taken down
walls > tapestry : the city arms
walls > painting : a judge
walls > painting : another judge, his pupil
walls > painting : a third
walls > small hanging : the oath
walls > small hanging : the oath, in Jel
walls > tapestry : a river between two banks
walls > wall map : the court's bounds
walls > painting : the hall being built
walls > tapestry : scales
walls > small hanging : fines
walls > tapestry : plain red
walls > tapestry : plain red, its pair
walls > painting : a trial, crowded
walls > small hanging : who may speak, and when
more > row household 2.4 : case boxes, this year
more > row household 2.4 : case boxes, last year
more > row stores 2 : paper and wax
more > row household 2.4 : things shown in court and not collected
more > row household 2 : robes in baskets
more > row household 2.4 : boxes from the old court
more > row stores 2 : candles
more > row household 2.4 : ledgers of fines
""")
rows('CouncilSeat', """
!Speaker's chair > armchair : Aurelia Hul-Keeth, in the middle
!councillors' west seats > good chair : a councillor
councillors' west seats > good chair : a councillor
!councillors' east seats > good chair : a councillor
councillors' east seats > good chair : a councillor
!clerk's desk > desk : = papers full the minutes, an inkwell, two quills, a candle burnt low
clerk's desk < front chair : the council's clerk
clerk's desk ^ table lamp : steady
!west public benches > long bench : the public
!east public benches > long bench : the public
west public benches > small hanging : the order of speaking
!merchant councillor's table > side table : = papers some a contract used for teaching, a ledger, a few coins
merchant councillor's table > good chair : Cassius Nerva, on the days he teaches
west cloaks > cloak pegs : councillors' cloaks
west cloaks > mirror : to go in looking right
west cloaks > row clothes 1.6 @1.6 : robes of office
west shelves > fine bookcase : = papers full the city's acts
west shelves > low shelf : = papers full petitions
!dispatch desk > desk : = papers full letters going out, sealing wax
dispatch desk < front chair : a messenger, writing where he is told
dispatch desk ^ table lamp : bright
!copy room > desk : = papers full a petition in three copies
copy room > desk : = papers full a petition in one
copy room > chair : a copyist
copy room > chair : a copyist
paper store > bookcase : = papers full clean paper, by size
paper store > row stores 2 : paper in bales
ushers > side table : = papers some a list of names, a quill, a whistle
ushers > chair : an usher
visitors waiting > settle : visitors, on cushions
visitors waiting > settle : visitors, longer
visitors waiting > woven rug : a governor's
visitors waiting > side table : = household some a dish of apples nobody dares touch
east cabinet > fine cupboard : = household full the governor's plate
east cabinet > painting : the last governor
gifts to the city > low shelf : = offerings full a gold paddle, a stone frog, a ship in amber
gifts to the city > row household 1.6 : gifts too large for a shelf
tea things > fine cupboard : = kitchen full cups for forty
tea things > row kitchen 1.6 : urns
!council table > long table : = papers full papers at every place, a jug, cups for water
council table < front good chair : a councillor
council table < front< good chair : a councillor
council table < front> good chair : a councillor
council table < back good chair : a councillor
council table < back< good chair : a councillor
council table < back> good chair : a councillor
council table < left good chair : Aurelia Hul-Keeth, at the head
council clerk > side table : = papers some a pen, notes in a quick hand
council clerk > chair : the clerk, apart
gallery south > settle : people who may listen but not speak
!minute room > desk : = papers full minutes, fair and foul
minute room > chair : a clerk
minute room > woven rug : a governor's bedroom carpet
minute books > fine bookcase : = papers full minutes since the first sitting
minute books > low shelf : = papers full this year's
private letters > desk : = papers some letters that are not in the minutes
private letters < front good chair : whoever has the key that week
private letters > fine chest #4 : more of them; the Speaker has the key
west loft shelves > bookcase : = papers full maps, surveys
west loft shelves > bookcase : = papers full taxes
!receiving room > fine round table : = household some wine, small cakes, a bowl of flowers
receiving room < front armchair : an envoy
receiving room < back armchair : the Speaker
receiving room < left good chair : an interpreter
receiving room > woven rug : the best in the city
wine table > fine cupboard : = household full wine, a jug, silver goblets and one cup that does not match
governor's old study > desk : = papers few a globe, a dry inkwell
governor's old study < front armchair : nobody, but it is dusted
governor's old study > fine bookcase : = papers full the governor's own books
governor's old study > woven rug : red
portrait wall > painting : a governor
portrait wall > painting : a governor, sterner
portrait wall > small rug : under them
walls > tapestry : the city's founding
walls > tapestry : the river, all four walls long once
walls > tapestry : an Imperial hunt
walls > tapestry : a market
walls > painting : a governor's wife
walls > painting : a governor's horse
walls > painting : Gideon from the water
walls > painting : the council of 4E 100
walls > wall map : Black Marsh, with most of it blank
walls > wall map : the city's wards
walls > mirror : gilt
walls > mirror : gilt, its pair
walls > tapestry : gold and black
walls > tapestry : a treaty being signed
walls > small hanging : the council's oath
walls > small hanging : the oath in Jel
walls > tapestry : egrets
walls > painting : a still sea
walls > painting : an old man with a map
walls > tapestry : vines
walls > tapestry : an army leaving
walls > painting : the mansion in its garden
more > row household 2.6 : papers in boxes, this year's petitions
more > row household 2.6 : papers in boxes, last year's
more > row stores 2.4 : candles and a spare lantern
more > row household 2.6 : folded linen and a basket of candles
more > row household 2.6 : spare chairs' cushions
more > row household 2.4 : urns and tall vases
more > row household 2.4 : deed boxes
more > row household 2.4 : a governor's trunks
more > row stores 2.4 : wine
more > row household 2.4 : feast plates and jugs
more > row household 2.4 : surveys, rolled in jars
more > row household 2.4 : tax rolls in chests
""")
rows('RuctionHall', """
!west corner stool > chair : the challenger, between rounds
west corner stool > bucket : water
!west bandages > side table : = household full bandages, a bottle, a bowl gone pink
west bandages > bucket : slops
!east corner stool > chair : Khajiit-Who-Strikes, between rounds
east corner stool > bucket : water
!east slops > bucket : slops
east slops > side table : = household full linen, soap, teeth in a saucer
!watchers southwest > long bench : six backs have worn it
watchers southwest > row household 1 : cups, dropped
!watchers southeast > long bench : regulars
!watchers northwest > long bench : people who owe money
!betting table > square table : the odds are chalked on it and rubbed out = tools full coin, a list of names, a tankard
betting table < front chair : the bookmaker, back to the pillar
betting table ^ candle : he watches hands by it
fixer's counter > row stores 1 : what is for sale tonight
fixer's counter > plain stool : Drusus Faleria, behind his screen
!locked goods > household chest #5 : what is not for sale to just anyone; Drusus Faleria has the key
locked goods > row stores 1 : sealed boxes
!quay cargo > row stores 1.4 : crates with the quay's mark half scraped off
quay cargo > crate : silk, by the smell of camphor
drink barrels > store barrel : ale
drink barrels > store barrel : the other ale
drink barrels > row kitchen 1 : cups
walls > shield : a champion's
walls > crossed blades : the ones that settled it
walls > small hanging : winners
walls > small hanging : the only three rules
walls > tapestry : two fighters and a crowd, smoke black
walls > shield : split in two
walls > weapon rack : blunt ones, for the novices
walls > cloak pegs : coats
walls > small hanging : a list of the dead, short
walls > crossed blades : rusty
walls > shield : small, a child's
walls > tapestry : red, to hide it
walls > row tools 1.4 @1.6 : hooks and ropes
more > row stores 2.4 : sand in sacks
more > row household 2.4 : benches broken up
more > row stores 2.4 : ale
more > row household 2 : straw, for the floor
more > row stores 2.4 : lamp oil
more > row household 2.4 : old padding
more > row stores 2 : more from the quay
""")

def picture(name):
    """The block picture of a room, for checking fit only (progress/gallery takes a room only when it is drawn with its real models): from the one of its views that shows the most furniture, none of it filling the picture."""
    import see as eyes
    e = eyes.Eye(HERE / 'rooms' / name)
    own, best = len(eyes.opened(HERE / 'rooms' / name)[0]), None
    stands = [q[:2] for q in e.record['views'].values()]
    if name in FACE:
        stands = [e.record['views'][FACE[name]][:2]]
    for z in e.record['zones'] if name not in FACE else ():      # or from a corner, looking across the floor
        lo, hi = np.array(z['lo']), np.array(z['hi'])
        stands += [([x, y, lo[2] + 1.65], [*((lo + hi) / 2)[:2] * .8 + np.array([a, b]) * .2, lo[2] + .8]) for x, a in ((lo[0] + .5, hi[0]), (hi[0] - .5, lo[0])) for y, b in ((lo[1] + .5, hi[1]), (hi[1] - .5, lo[1]))]
    for eye, at in stands:
        f = np.array(at, float) - eye
        f /= np.linalg.norm(f)
        r = np.cross(f, (0, 0, 1.))
        r /= np.linalg.norm(r)
        x, y = (q.reshape(-1, 1) for q in np.meshgrid(np.linspace(-1, 1, 160), np.linspace(1, -1, 90)))
        d = f + .767 * (x * r + y * .5625 * np.cross(r, f))
        i, far = e.hit(np.tile(np.array(eye, float), (len(d), 1)), d / np.linalg.norm(d, axis=1, keepdims=True))
        if (far < .9).mean() > .12:                    # something is right before the eye
            continue
        mine = (i >= own) & (far > 1.2)
        _, n = np.unique((i[mine] - own) // 12, return_counts=True)
        score = np.minimum(n / len(i), .02).sum()
        if best is None or score > best[0]:
            best = score, eye, at
    out = ROOT / 'cities/gideon/progress/block-pictures' / f'{name.lower()}.jpg'
    eyes.Image.fromarray((np.clip(e.view(best[1], best[2]), 0, 1) * 255).astype('u1')).save(out, quality=88)
    return name


def gallery(names):
    """A picture and its line in captions.jsonl for each of these rooms."""
    from datetime import datetime, timezone
    what = {w: q['what'] for q in json.loads((ROOT / 'cities/gideon/programme.json').read_text())['needs'] if q['id'].startswith('room-') for w in q.get('where') or []}
    f = ROOT / 'cities/gideon/progress/block-pictures/captions.jsonl'
    lines = {q['file']: q for q in map(json.loads, f.read_text().splitlines())}
    with ProcessPoolExecutor(3) as pool:
        for n in pool.map(picture, names):
            about = json.loads((HERE / 'rooms' / n / 'furnish.json').read_text())['about']
            title = what.get(n) or lines.get(f'{n.lower()}.jpg', {}).get('title') or n
            lines[f'{n.lower()}.jpg'] = dict(file=f'{n.lower()}.jpg', at=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), title=title, note=about + ' '
                'All the furniture here is a stand-in: plain blocks the size of the real pieces, yellow for tables and seats, purple for chests, green for stores and goods, '
                'blue-green for what hangs, pink for beds and rugs. Small things on the tables are not drawn.')
    f.write_text(''.join(json.dumps(q, ensure_ascii=False) + '\n' for q in lines.values()))


OTHERS = """
Gardens | Heem-Tolu | the rootworm to Helstrom | gideon give 0
Port | Seeks-Kesh | the boat to Soulrest | gideon give 1
Port customs | Varro Hixeet | the bonded chest of goods held for the toll, locked | the chest is built into the customs table
East | Ma'zahra | the coach to Gul-Tej, Slough Point and Soulrest | gideon give 17
North | Neetra-Ussa, Tsalla-Mei | fresh eel and dried herbs for sale | gideon gives 19 and 20
Fishmongers back court | Smokes-the-Eel, Tavius Sharp-Tooth | smoked eel, salt fish and shellfish for sale | gideon gives 21 and 22
Arena | Khajiit-Who-Strikes | the way in to the fights below | the Ring's quests start under it
Ruction Ring | Drusus Faleria | the fights and the fence: the room RuctionHall above | gideon give 15
West arena yard | Faustina Ree, Gaxeel Ironhand | gear mended and sold at the two bays | the shears and anvil signs
South arena yard | Ovinius Calo | relics for sale, and a main quest at his counter | gideon need 0
East arena yard | Vibius Tsaxi | greens, seed and small game for sale | gideon give 25
Temple | Dips-the-Wick | offerings and candles for sale | the temple entry seller
Forge lean-to | Gaxeel Ironhand | the smith's overflow: nothing of its own, it serves the forge beside it | -
Fighters passage | nobody | a way through to the arena, no room | -
Quay | nobody | a gate, no room | -
Water | nobody | a gate, no room | -
South | nobody | a gate, no room | -
Curtain | nobody | wall towers, solid, no room | -
Saxhleel | Jeela-Ruus | the walks between the nine lodges, each with its own row above | -
Twyllbek cellar | nobody | the closed Ayleid quarter: designed, no way in is built yet | -
Soulrest coaster | Seeks-Kesh | the locked strongbox: the room RiverCabin above | -
Coaster hold | the Soulrest coaster | the locked crate: the room CoastHold above | -
Salt lighter | the Salt lighter | iron to steal: the room SaltHold above | -
Tide-Born visitor | the visiting canoe family | pearls and shells: the room PlaitCabin above | -
Giovesse | nobody | the gaoler's chest, in the gaol under the court | giovesse give 0
Giovesse common | the squatters | yams and swamp fungus to gather, a free bedroll in the hut | giovesse gives 1 and 2
Giovesse tower | nobody | a ruin with no door, left as built | -
Watch | the smugglers | the smugglers' post, a fight | the main quest goes there
South Watch | the smugglers | the locked chest in the inner room | the main quest goes there
"""


def purposes():
    """cities/gideon/progress/WHAT-EACH-BUILDING-IS-FOR.md, from USES and OTHERS."""
    homes, day = sum(u['use'] == 'home' for u in USES.values()), [n for n, u in USES.items() if u['open'] == 'always' or u['open'] != '-' and int(u['open'].split('-')[0]) < 18]
    line = lambda n, u: f"| `{n}` | {u['who']} | {u['before']} | {'**' + u['use'] + '**' if u['use'] != u['before'] else u['use']} | {u['open'] if u['open'] != '-' else 'locked, or a boat'} | {u['gives']} | {u['on']} | {u['because']} |"
    text = ["# What each of Gideon's buildings is for", '', "Written by `furnish.py --worklog` from the one table in `furnish.py`. The people, stock and furnishing records follow it. Nobody is new, nobody is renamed, and no shell is changed.", '',
            '| Measure | Gideon now | The mark we aim at |', '|---|---|---|', f"| Buildings that are only homes | {homes} of {len(USES)}, {homes / len(USES):.0%} | about a fifth |",
            f"| Doors open for some part of the day | {len(day)} of {len(USES)}, {len(day) / len(USES):.0%} | about 60% |", f"| Buildings that give the player something | {sum(bool(u['gives']) for u in USES.values())} of {len(USES)} | four homes in five |",
            f"| Buildings with a new use | {sum(u['use'] != u['before'] for u in USES.values())} | - |", '', '## The rooms', '', '| Room | Who has it | Use before | Use now | Open | What a player gets | On which things | Why |', '|---|---|---|---|---|---|---|---|', *(line(n, u) for n, u in USES.items()),
            '', '## What the people and stock records follow', '', '| Room | Change |', '|---|---|', *(f"| `{n}` | {u['follow']} |" for n, u in USES.items() if u['follow']),
            '', '## The other 29 spaces', '', 'These are gates, yards, boats and the two ruins. Those marked "no room" have no door, so they need no use of their own.', '', '| Space | Who | What a player gets | Record |', '|---|---|---|---|', *('| ' + r + ' |' for r in OTHERS.strip().split('\n'))]
    (ROOT / 'cities/gideon/progress/WHAT-EACH-BUILDING-IS-FOR.md').write_text('\n'.join(text) + '\n')


def faults(name):
    """What the check finds in a room as its files stand."""
    d = HERE / 'rooms' / name
    if not (d / 'furnish.json').exists():
        return []
    return list(fc.check(fc.read_record(d), json.loads((d / 'furnish.json').read_text()), fc.read_solids(d / 'solids.json'), drawn=np.load(d / 'shell.npy') if (d / 'shell.npy').exists() else None)[0])


def worklog():
    """cities/gideon/progress/WORKLOG.md, one row a room, from the rooms as they are: read before choosing what to do next."""
    import subprocess
    done, looked = (set((HERE / f).read_text().split()) if (HERE / f).exists() else set() for f in ('done.txt', 'looked.txt'))
    marks = json.loads((HERE / 'marks.json').read_text()) if (HERE / 'marks.json').exists() else {}      # {room: [a reader's mark, the first thing they would change]}
    out, names = [], sorted(p.parent.name for p in (HERE / 'rooms').glob('*/room.json'))
    with ProcessPoolExecutor(4) as pool:
        found = dict(zip(names, pool.map(faults, names)))
    for name in names:
        d = HERE / 'rooms' / name
        rec, f = json.loads((d / 'room.json').read_text()), d / 'furnish.json'
        if not f.exists():
            out.append(((0, -99), name, 'planned; no furniture yet', '-', 'empty'))
            continue
        fit = json.loads(f.read_text())
        bad = found[name]
        at = (2, marks[name][0]) if name in marks and not bad else (1, 0) if not bad else (0, -len(bad))
        state = 'handed over' if name in done and not bad else 'no fault, looked at' if not bad and name in looked else 'no fault' if not bad else 'faults'
        want = [f"{len(bad)} faults: {'; '.join(f'{i}, {w}' for i, w in bad)[:140]}"] if bad else []
        want += ['to be looked at from its views'] if not bad and name not in looked and name not in done else []
        want += [marks[name][1]] if name in marks else ['the lead\'s sitting'] if not bad else []
        sha = subprocess.run(['git', 'log', '-1', '--format=%h', '--', str(d)], capture_output=True, text=True, cwd=ROOT).stdout.strip()
        out.append((at, name, '; '.join(want).replace('|', '/') or 'nothing', sha, state))
    out.sort()
    n = collections.Counter(q[4] for q in out)
    mine = json.loads((ROOT / 'kits/core/furnish/made/gideon.json').read_text())
    mine, where = mine.get('pieces', mine), collections.defaultdict(set)
    for name in names:
        for q in json.loads((HERE / 'rooms' / name / 'furnish.json').read_text())['things']:
            where[q.get('piece')].add(name)
    made = [(k, v['triangles'], v['form'].split(':')[-1], ', '.join(sorted(where[k])) if len(where[k]) < 7 else f'{len(where[k])} rooms', v['suits'], v['made'].get('tried', '-') if isinstance(v['made'], dict) else v['made']) for k, v in mine.items()]
    backs = json.loads((HERE / 'backs.json').read_text()) if (HERE / 'backs.json').exists() else {}
    beds = [(q['id'], r[1]) for r in out if (HERE / 'rooms' / r[1] / 'furnish.json').exists() for q in json.loads((HERE / 'rooms' / r[1] / 'furnish.json').read_text())['things'] if q.get('role') == 'bed']
    read = {q.get('room'): q.get('read') for q in json.loads((HERE.parent / 'draft/seen.json').read_text())}      # a stranger's reading of the room's picture; the outside is the building branch's
    per = lambda k: 40 if found[k] else dict(good=90, basic=75, broken=50).get(read.get(k), '')       # against the bar of 90, from the reading alone
    text = [f"At 90 or over: {sum(per(k) == 90 for k in names)} of {len(names)}", '', '# Gideon interiors: where each room stands', '', f"{n['handed over']} of {len(out)} rooms handed over, {len(out) - n['faults'] - n['empty']} without a fault. Furthest behind: {', '.join(q[1] for q in out[:3])}.", '',
            'Written by `furnish.py --worklog` from the rooms themselves. Every loose thing is a held one, asked for by a goods row; the furniture is held, or one of the made pieces listed below. '
            "A mark here is only ever one from the lead's sitting, where a reader with no brief sees our rooms beside Skyrim's own; at the bar means level with Skyrim's in that sitting. The builder's own mark does not count and is not given.", '',
            '| For every room | How it stands |', '|---|---|',
            f'| Beds and seats that can be reached and got into | {len(beds)} beds stand and every one has its clear side; the check asks it of each bed, seat, chest and work place. Ten beds were moved for it: those of the ten narrow houses |',
            '| Bedding | every bed used is a held piece that brings its own; nothing is laid on it |',
            f"| What it gives the player | every room gives something; what, where and why is in WHAT-EACH-BUILDING-IS-FOR.md. A lock is what our row says: it is set when the room is taken in |",
            f'| Cost, by docs/cost.md | {len(made)} made models, {min(q[1] for q in made)} to {max(q[1] for q in made)} triangles, on six shared sheets, no bake but corner shade in the vertex colours; {sum(q[1] > 2500 for q in made)} are over 2,500 (the casks, the candle frame, the drawer cabinet). One light to a fixture; no spot is reached by more than six |',
            '| Cost of the shells | the 62 rooms draw 65,000 triangles at the middle, their doors and parts with them, and the council mansion 456,000; from the master they drew 530,000 and 4.1 million. Each room is in ROOM-COST.md |',
            '', '| Ruling we work to | How the rooms meet it |', '|---|---|',
            '| Every interior serves the player | all rooms give something to do or take; the uses were changed for it |',
            '| A view is not a give | no row of the table counts a view or a trade only watched |',
            '| Nobody new, no shell rebuilt | each new use belongs to a person who already lives or works there; made furniture now stands in 56 rooms |',
            '| Wares on show are what the trader sells | the table points to the goods row in each shop; the stock lists must match those rows |',
            '| Loose things are held ones | every loose thing a row asks for is on the held list; none is made |',
            '| Placed by the real shapes, in one run | each thing stands by a wall, a corner or another thing, and is tested against the triangles of the room and of every other thing |',
            '| Ways stay clear | 1.0 m is left to every part of every room |',
            '| A pot hangs over its own fire, and nothing burns aboard a boat | short of it for an hour: two lanterns were hung in the boats and are out again; no fire, pot or lantern in the four boat rooms |',
            '| Every interior serves the player, and a give is used | **was short:** nine rooms promised something locked whose chest had no lock, or no chest that opens. Each has a locked container now, and the writer sets the lock from the table |',
            '| Every chest opens | **was short:** seven tables with a drawer had nothing in it. Each has contents now, and the writer adds them |',
            '| Made furniture with the same care | **was short:** no piece was made. The made ones are listed below, each cut with real joints and looked at close up; four generated studies were used, and none is in the repository |',
            '| Loose things are never remodelled | met: nothing a player could take was made; a book, weights and candles on a made piece are fixed to it |',
            '| Not one room like another | **was short:** small hanging stood in 46 rooms of the first 61, small rug in 41, chair in 39. The commonest now are the lamps (36 and 34), the peg shelf and the narrow bed (33 each), the small chest (32) and the tapestry (31); every other kind is in fewer than half |',
            '| Every room dressed for its use | **was short:** the shops of one room had no counter, the offices no pigeonholes or high desk, the boats four kinds of thing. See the list below |',
            '| A chair faces its table | met: a seat is placed by its table and turned to it; the new chairs took the same places |',
            '| No fur on beds | the bed forms are held ones; the change of cover is made where the rooms are taken in |',
            '| The simplest thing gives way | thirteen rows left for a made piece, among them no quest thing, no locked chest and nothing the table names |',
            "| Not under-furnished | no room has fewer pieces than the range measured in the game's own rooms for the same floor; the boat holds are over it, and more would close the way past the mast |",
            "| Locks by wealth | a door marked locked in the table takes its household's lock when the rooms are taken in |",
            '',
            *(HERE / 'owners.md').read_text().strip().split('\n'), '',        # written by hand: whose room it is, and what would say so
            '## Left at 90', '',
            '- Three places that sell have no counter with a side for the buyer, because none fits with a way past it: Archive (over the desk), Home29 (12 square metres and a stair) and HomeUpperGateHerbDryer (off the drying rack). SmithyShop sells from the rail and the wall of blades.',
            '- Wall candle, table candle, peg shelf, narrow bed, small chest and tapestry are each in about half the rooms.',
            '- The four boat rooms have 7 to 17 kinds of thing. More would close the way through them.',
            '- Two cask pieces, the candle frame and the drawer cabinet are 3,016 to 3,360 triangles, over the 2,500 we aim at.',
            '- The folding screen shows a narrow gap beside its cloth, and the made pieces have slivers at some joints.',
            '- In some rooms built cloth, cord or glass measures as one-sided in the list below. The list reads shells rounded to a centimetre, so cloth thinner than that shows there though it has both sides; measured from the kit itself, none is left that shows.', '',
            '| Made piece | Model | Triangles | Rooms | Made for | Held pieces tried first |', '|---|---|---|---|---|---|', *(f'| {q[0]} | `{q[2]}` | {q[1]} | {q[3]} | {q[4]} | {q[5]} |' for q in made), '',
            f'Surfaces seen from behind, by `backcheck.py` (lite.faces.backs): {len(backs)} rooms looked at, {sum(v[2] == 0 for v in backs.values())} have none. It looks at the built shells only, and these are the rest. The made furniture has its own check, `furniture.py --backs`, which finds only slivers at joints:', '',
            '| Room | Faces | Square metres | Built of |', '|---|---|---|---|', *(f"| {k} | {v[2]} | {v[3]} | {', '.join(v[4])} |" for k, v in sorted(backs.items(), key=lambda q: -q[1][3]) if v[2]), '',
            "| Room | Per cent | State | Gives the player | Reader's mark | Still missing | Commit |", '|---|---|---|---|---|---|---|', *(f"| {n} | {per(n)} | {t} | {USES[n]['gives']} | {f'{marks[n][0]}' if n in marks else '-'} | {w} | {c} |" for a, n, w, c, t in out)]
    (ROOT / 'cities/gideon/progress/WORKLOG.md').write_text('\n'.join(text) + '\n')
    print(text[0], text[4])


def main(argv):
    if '--worklog' in argv:
        purposes()
        return worklog()
    if '--gallery' in argv:
        return gallery([a for a in argv if not a.startswith('-')])
    for name, plan in PLANNED.items():
        if name not in TEXT:
            plan().write()
    names = [a for a in argv if not a.startswith('-')] or list(ROOMS)
    if '--settle' in argv:                             # with `--anew` from where the lines put things, else from where they were found to fit
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as pool:
            kept = json.loads(SETTLED.read_text()) if SETTLED.exists() else {}
            if '--anew' in argv:
                kept = {k: v for k, v in kept.items() if k not in names}
            for k in names:                            # what filled the room up is found again after the rest has moved
                kept.get(k, {}).pop('+', None)
            SETTLED.write_text(json.dumps(kept))
            for name, found, bad in pool.map(settle, names):
                was = kept.get(name, {})
                kept[name] = {**was, **found}
                SETTLED.write_text(json.dumps(kept))
                print(f'{name}: {len(found)} moved', *(f'\n   {b[:230]}' for b in bad), flush=True)
        text = '{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in sorted(kept.items()) if v) + '\n}\n'
        SETTLED.write_text(text)
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(one, [(n, '--see' in argv) for n in names]))
    print(''.join(s for _, _, s in got) + f'{sum(not b for _, b, _ in got)} of {len(got)} rooms without a fault')
    return int(any(b for _, b, _ in got))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

"""python cities/tsonac/interior/furnish.py Room...   Furnish the rooms written here, check them and draw each plan, in seconds.

Each room's furniture is written beside this line by what it stands by, never by a position (docs/furnish-while-building.md).
Our own counters, ledges, benches, tables and shelves are in room.json as reserves of the role `top`: counter-1, ledge-1, shelf-1.
"""
import sys
from math import cos, pi, sin
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / 'kits/core'), str(HERE.parents[1])]
import json, tempfile                                   # noqa: E402
import numpy as np                                      # noqa: E402
from furnish import check as C                          # noqa: E402
from roomcell.prove import boxes                        # noqa: E402

BUILT = dict(Counter='counter', Bench='ledge', Table='slab', Plinth='plinth', Tier='tier')


def tops(r):
    """What is built in and has a top, by a name furniture can be put on. Counted in the order the room lays them."""
    n, out = {}, []
    for key, x, y, z, a in r.items:
        kind = key.split('-')[0]
        p = r.pieces[key]
        rows = []
        if kind in BUILT and p.boxes:
            at, size, _ = max(p.boxes, key=lambda b: b[0][2] + b[1][2] / 2)
            rows = [(BUILT[kind], at[0], at[1], size[0], size[1], at[2] + size[2] / 2)]
        elif kind == 'Niche' and '-shelf-' in key:
            s = [k for k in p.sockets if k['role'] == 'shelf']
            rows = [('shelf', s[0]['at'][0], s[0]['at'][1], s[0]['w'], s[0]['d'], 1.6)]
        elif kind in ('Rack', 'Trays'):                 # every board of it
            rows = [({'Rack': 'rack', 'Trays': 'dryer'}[kind], k['at'][0], k['at'][1], k['w'], k['d'], k['at'][2]) for k in p.sockets if k['role'] == 'shelf']
        for name, u, v, w, d, h in rows:
            n[name] = n.get(name, 0) + 1
            out.append(dict(id=f'{name}-{n[name]}', role='top', position=[round(x + cos(a) * u - sin(a) * v, 3), round(y + sin(a) * u + cos(a) * v, 3), round(z, 3), round((a + pi) % (2 * pi), 4)],
                            extent=[round(w, 3), round(d, 3), round(h, 3)], built=True))
    return out


def t(id, piece, role, put, why, **k):
    return dict(id=id, piece=piece, role=role, put=put, why=why, **k)


def goods(id, on, kind, owner, amount, why):
    return dict(id=id, role='goods', put={'on': on}, goods=kind, owner=owner, amount=amount, why=why)


def sap_seller():
    """A maker who sells. The still room is seen from the counter through the wide opening, so a buyer watches the sap being cooked.
    Tall jars of raw sap stand by the ledge, resin and herbs hang over what they are used at, and the home behind is small and plain."""
    me, kin, ap = 'the sap-seller', 'the household', ['apothecary']
    return dict(things=[
        t('bed-seller', 'sleeping pallet', 'bed', {'fills': 'berth-1'}, 'nearest the still room, to hear the fire', user=me, serves=ap, must=True),
        t('bed-kin', 'sleeping pallet', 'bed', {'fills': 'berth-2'}, 'behind the reed screen', user='kin of the sap-seller', must=True),
        t('trade-chest', 'household chest', 'container', {'against': 'w', 'in': 'zone:A', 'along': .12}, 'behind the counter, where a buyer cannot reach', owner=me, contents='stock', lock=2, serves=ap, must=True),
        t('brew-table', 'small table', 'table', {'against': 's', 'in': 'zone:B', 'along': .30}, 'faces the opening, so a buyer sees the work', user=me, serves=ap, must=True),
        t('alchemy', 'alchemy set', 'station', {'on': 'ledge-1', 'where': [.62, .5]}, 'a visitor may use it without passing the counter', user=me, serves=ap, must=True),
        t('still', 'still', 'dressing', {'on': 'ledge-1', 'where': [.25, .5]}, 'the second still, cooling on the ledge', user=me, serves=ap),
        t('sap-1', 'tall jar', 'store', {'against': 'n', 'in': 'zone:A', 'along': .62}, 'raw sap as the gatherers bring it'),
        t('herbs-1', 'drying elves ear', 'dressing', {'over': 'ledge-1', 'where': [.10, .5]}, 'dries in the warmth of the still room'),
        t('herbs-2', 'drying elves ear', 'dressing', {'over': 'ledge-1', 'where': [.92, .5]}, 'dries in the warmth of the still room'),
        t('herbs-3', 'drying elves ear', 'dressing', {'over': 'counter-1', 'where': [.06, .5]}, 'sold by the bunch, hung at the end so faces stay clear'),
        t('herbs-4', 'drying frost mirriam', 'dressing', {'over': 'counter-1', 'where': [.95, .5]}, 'the other end of the pole'),
        t('ware', 'long shelf', 'store', {'against': 'w', 'in': 'zone:A', 'along': .88}, 'finished ware on the wall a buyer sees while waiting', user=me, serves=ap, must=True),
        t('sold-1', 'tall jar', 'store', {'against': 'n', 'in': 'zone:A', 'along': .52}, 'sold by the jar and carried straight out'),
        t('sold-2', 'wide jar', 'store', {'against': 'n', 'in': 'zone:A', 'beside': 'sold-1', 'to': 'left'}, 'dried bark and leaf'),
        t('empties', 'wide basket', 'store', {'against': 'e', 'in': 'zone:A', 'beside': 'wait', 'to': 'left'}, 'empty bottles brought back'),
        t('wait', 'back bench', 'seat', {'against': 'e', 'in': 'zone:A', 'along': 'right'}, 'whoever is ill sits while the draught is mixed', user='customers', must=True),
        t('pegs', 'cloak pegs', 'dressing', {'hung': 's', 'in': 'zone:A', 'along': .13, 'height': 1.55}, 'the gathering cloak, on the seller\'s way out by the bench'),
        t('resin', 'lidded basket', 'store', {'against': 'n', 'in': 'zone:A', 'beside': 'sold-2', 'to': 'left'}, 'resin, sold by weight'),
        t('table', 'small table', 'table', {'against': 'e', 'in': 'eat', 'along': 'middle'}, 'the two of them eat here', user=kin, must=True),
        t('seat-1', 'stool', 'seat', {'at': 'table', 'side': 'left'}, 'one each', user=me, must=True),
        t('seat-2', 'stool', 'seat', {'at': 'table', 'side': 'front'}, 'one each', user='kin of the sap-seller', must=True),
        t('home-chest', 'household chest', 'container', {'against': 'w', 'in': 'zone:C', 'along': 'right'}, 'clothes and money, at the foot of the beds', owner=kin, contents='household', lock=0, must=True),
        t('food', 'store barrel', 'container', {'against': 'n', 'in': 'zone:A', 'along': .16}, 'dried fruit and fish, taken in trade for sap', owner=kin, contents='food', lock=0),
        t('mat', 'rush rug', 'dressing', {'at': 'berth-1', 'side': 'front', 'gap': .02}, 'bare feet in the morning'),
        t('mat-kin', 'rush rug', 'dressing', {'at': 'berth-2', 'side': 'front', 'gap': .02}, 'the other bed has one too'),
        t('buyers-mat', 'rush rug', 'dressing', {'at': 'counter-1', 'side': 'back', 'gap': .10}, 'buyers come in from a wet street'),
        t('sieves-1', 'flat basket', 'dressing', {'hung': 'w', 'in': 'zone:B', 'along': .75, 'height': 1.75}, 'leaf is sifted and dried on these'),
        t('sieves-2', 'flat basket', 'dressing', {'hung': 's', 'in': 'zone:B', 'along': .12, 'height': 1.80}, 'the second sieve, by the working table'),
        t('small-jars', 'wall shelf', 'store', {'hung': 's', 'in': 'zone:B', 'along': .34, 'height': 1.55}, 'measures and strong essences, over the table they are used at', user=me, serves=ap),
        t('roots', 'hanging basket', 'dressing', {'over': 'ledge-1', 'where': [.44, .5]}, 'roots kept out of the damp'),
        t('sign-cloth', 'woven panel', 'dressing', {'hung': 'n', 'in': 'zone:A', 'along': .65, 'height': 1.45}, 'the family\'s own weave, seen from the street door'),
        t('star', 'woven star', 'dressing', {'hung': 'w', 'in': 'zone:C', 'along': .30, 'height': 1.75}, 'over the beds, as in every home here'),
        t('home-shelf', 'wall shelf', 'store', {'hung': 'e', 'in': 'zone:C', 'along': .5, 'height': 1.55}, 'cups, a comb and a lamp', user=kin),
        t('home-pegs', 'cloak pegs', 'dressing', {'hung': 'n', 'in': 'zone:C', 'along': .5, 'height': 1.55}, 'dry clothes for the morning'),
        goods('draughts', 'counter-1', 'for sale', me, 'some', 'bottles and jars for sale'),
        goods('essences', 'small-jars', 'for sale', me, 'full', 'essences by the thimble'),
        goods('brewing', 'brew-table', 'tools', me, 'some', 'the batch in hand'),
        goods('own-things', 'home-shelf', 'household', kin, 'some', 'what the two of them own'),
        goods('ledger', 'trade-chest', 'papers', me, 'few', 'who owes for what'),
        goods('folded', 'home-chest', 'household', kin, 'few', 'a coat folded on the lid'),
        goods('stock', 'shelf-1', 'for sale', me, 'full', 'bottles against the light by the door'),
        goods('finished', 'ware', 'for sale', me, 'full', 'larger jars of draught'),
        goods('makings', 'ledge-1', 'tools', me, 'some', 'knives, bowls and a scoop'),
        goods('meal', 'table', 'kitchen', kin, 'few', 'the last meal')],
        left_free=[dict(id='before-counter', at='counter-1', why='three buyers stand here at the morning rush')])


def elder_west():
    """An elder who hears people at home. The elder's seat faces the door across the hearth, under the feather hanging, with a mat
    before it for whoever asks. Others wait on the stone ledges. The papers and the beds are behind the arch, out of sight."""
    me, kin = 'the elder', 'the household'
    return dict(things=[
        t('bed-elder', 'sleeping pallet', 'bed', {'fills': 'berth-1'}, 'against the outer wall, away from the door', user=me, must=True),
        t('bed-kin', 'sleeping pallet', 'bed', {'fills': 'berth-3'}, 'across the room from the elder, the chest between them', user='kin of the elder', must=True),
        t('elder-seat', 'back bench', 'seat', {'against': 'w', 'in': 'zone:A', 'along': .42}, 'faces the door across the fire: the first thing a petitioner sees', user=me, must=True),
        t('feathers', 'feather hanging', 'dressing', {'hung': 'w', 'in': 'zone:A', 'along': .43, 'height': 1.52}, 'marks the elder and nobody else in the quarter'),
        t('asking-mat', 'rush rug', 'dressing', {'at': 'elder-seat', 'side': 'front', 'gap': .15}, 'a petitioner kneels here'),
        t('pot', 'cooking pot', 'station', {'on': 'light-2'}, 'food is always on for whoever comes', user=kin, must=True),
        t('table', 'small table', 'table', {'against': 's', 'in': 'zone:A', 'along': .22}, 'the household eats by the fire', user=kin, must=True),
        t('seat-1', 'stool', 'seat', {'at': 'table', 'side': 'front'}, 'one each', user='kin of the elder', must=True),
        t('seat-2', 'stool', 'seat', {'at': 'table', 'side': 'right'}, 'one each', user=me, must=True),
        t('food', 'store barrel', 'container', {'against': 'n', 'in': 'zone:A', 'along': .82}, 'grain and dried fish that callers bring', owner=kin, contents='food', lock=0),
        t('water', 'wide jar', 'store', {'corner': 'ne', 'in': 'zone:A', 'back': 'n'}, 'water to rinse the hands on coming in'),
        t('papers', 'open shelf', 'store', {'corner': 'sw', 'in': 'zone:B', 'back': 'w'}, 'forty years of judgements', user=me, must=True),
        t('scrolls', 'scroll chest', 'store', {'against': 'w', 'in': 'zone:B', 'beside': 'papers', 'to': 'right'}, 'the oldest papers, kept closed', user=me),
        t('writing-seat', 'stool', 'seat', {'at': 'ledge-3', 'side': 'front', 'gap': .10, 'slide': .5}, 'the ledge is the desk, with the light on it', user=me, must=True),
        t('chest', 'household chest', 'container', {'against': 's', 'in': 'store', 'along': 'middle'}, 'the toll money for the wardens, under the good cloth', owner=me, contents='stock', lock=3, must=True),
        t('star', 'woven star', 'dressing', {'hung': 'w', 'in': 'zone:C', 'along': 'right', 'height': 1.75}, 'over the elder\'s head at night'),
        t('mat-kin', 'rush rug', 'dressing', {'at': 'berth-3', 'side': 'front', 'gap': .02}, 'one mat between the two beds'),
        t('caller-pegs', 'cloak pegs', 'dressing', {'hung': 'n', 'in': 'zone:A', 'along': .5, 'height': 1.55}, 'wet cloaks come off by the door'),
        t('trays', 'flat basket', 'dressing', {'hung': 'n', 'in': 'zone:A', 'along': .28, 'height': 1.75}, 'food is carried round to callers on this'),
        t('kitchen-shelf', 'wall shelf', 'store', {'hung': 'w', 'in': 'zone:A', 'along': .05, 'height': 1.55}, 'bowls enough for a full room of callers', user=kin),
        t('wall-cloth', 'woven panel', 'dressing', {'hung': 'e', 'in': 'zone:A', 'along': .25, 'height': 1.45}, 'a gift from the first quarrel settled here'),
        t('bed-shelf', 'wall shelf', 'store', {'hung': 'e', 'in': 'zone:C', 'along': .5, 'height': 1.55}, 'a cup, a comb and the elder\'s old tools', user=kin),
        goods('meal', 'table', 'kitchen', kin, 'some', 'bowls for the next meal'),
        goods('bowls', 'kitchen-shelf', 'kitchen', kin, 'full', 'bowls, cups and a ladle'),
        goods('bed-things', 'bed-shelf', 'household', kin, 'some', 'what is wanted at night'),
        goods('folded', 'chest', 'household', kin, 'few', 'the good robe, folded on the lid'),
        goods('letters', 'ledge-3', 'papers', me, 'some', 'the case in hand'),
        goods('records', 'papers', 'papers', me, 'full', 'the judgements'),
        goods('gifts', 'ledge-1', 'offerings', me, 'some', 'what callers leave: fruit, honey, an amber drop')],
        left_free=[dict(id='hearth-floor', at='hearth-side', why='people stand round the fire when both sides of a quarrel are heard')])


ROOMS = dict(SapSeller=sap_seller, ElderWest=elder_west)      # furnish_more adds the other 25 at the foot of this file


# Whose beds they are (beds.py): no two in a room alike, and no two houses the same pair.
OPEN, GUEST = 'pegged bed left open', 'pegged bed for a guest'
OWN = {'*': ('pegged bed', OPEN), 'TreeMindersHall': ('stepped bed', GUEST), 'ElderWest': ('stepped bed', OPEN), 'ElderEast': ('stepped bed', 'pegged bed'), 'DreamLodgings': ('stone bed for a guest', 'stone bed'),
       'HighWatch': ('stone bed', 'stone bed for a guest'), 'LowWatch': ('stone bed', 'stone bed for a guest'), 'MasonWest': ('pegged bed', GUEST), 'MasonEast': (OPEN, 'pegged bed'), 'GamMeeshHouse': ('pegged bed', OPEN),
       'QuarryHouse': ('pole bed left open', GUEST, 'pole bed', OPEN), 'QuarryBunks': ('pole bed left open', 'stone bed for a guest', 'stone bed'), 'HuntersHouse': ('pole bed', 'pole bed left open', GUEST),
       'RaftStore': ('pole bed', 'pole bed left open'), 'Wheelwright': (OPEN,), 'CaravanHouse': ('pegged bed', 'pole bed left open', GUEST, OPEN), 'QuayHouse': ('stepped bed', GUEST, 'pegged bed', OPEN),
       'CarversHomes': (OPEN, 'pegged bed', 'pole bed left open', GUEST), 'MarketHomes': ('pegged bed', OPEN, GUEST), 'SapSeller': ('pegged bed', GUEST)}


# What Skyrim's rooms of the same kind say of how full each should be. The rest are homes.
KIND = dict(TreeMindersHall='hall', ListeningRoom='temple', Xanmeer='temple', HighWatch='guard', LowWatch='guard', DreamLodgings='inn', QuayHouse='inn', CartStore='store', ApothecaryStores='store', RaftStore='store',
            SmokeHouse='works', CarversYard='works', Wheelwright='works', QuarryHouse='guard', QuarryBunks='guard', CaravanHouse='office', FruitReturn='shop', SapSeller='shop', CookRow='works')


def base(name):
    """What the room must have, as written here by hand."""
    f = ROOMS[name]()
    kinds, n = OWN.get(name, OWN['*']), 0
    for q in f['things']:
        if q.get('role') == 'bed':
            q['piece'] = kinds[n % len(kinds)]
            n += 1
    return f


def whole(name):
    """And with what dress.py found a place for."""
    f, more = base(name), HERE.with_name('dressing.json')
    if more.exists():
        f['things'] += json.loads(more.read_text()).get(name, {}).get('things', [])
    return f


def spared(name, rec, f):
    """What is left free on purpose: the rows written by hand, walls meant to be bare, and stores nobody sits in after dark."""
    from .dress import BARE
    out = list(f['left_free'])
    for z, d, why in BARE.get(name, ()):
        out.append(dict(id=f'bare-{z}{d}', at=f'zone:{z}', **(dict(wall=d) if d else {}), why=why))
    out += [dict(id=f"unlit-{u['use'].replace(' ', '-')}", at=u['use'], why='things are fetched from it by a carried lamp; nobody sits or sleeps here') for u in rec['uses'] if u['use'].startswith('store')]
    return out


FIXED = {'Hides': 'tied to the smoking poles, over head height and out of reach', 'HideFrame': 'a frame let into the floor with its skin laced to it', 'Trays': 'pegged into their rack', 'BedP': 'a bed', 'BedS': 'a bed'}


def furnish(name, r, rec):
    """(furnish.json's body with every pose, faults, the laid Room, rows of solids)."""
    f = dict(room=name, kind=KIND.get(name, 'home'), about=' '.join(ROOMS[name].__doc__.split()), table=C.table()['digest'], **whole(name))
    f['left_free'] = spared(name, rec, f)
    f['fixed'] = {k: why for k in sorted({q['mesh'].split('-')[0] for q in rec.get('refs') or [] if q.get('mesh')}) for w, why in FIXED.items() if w in k}
    solid = [(c, s, R) for c, s, R in boxes(r)]
    faults, room = C.check(rec, f, solid, drawn=drawn(r))
    return f, faults, room, solid


def drawn(r):
    """The room's drawn triangles, as furnish.check.write_room leaves them."""
    with tempfile.TemporaryDirectory() as d:
        C.write_room(d, r)
        return np.load(Path(d) / 'shell.npy')


def write(folder, f, r):
    head = {k: v for k, v in f.items() if k not in ('things', 'left_free')}
    (folder / 'furnish.json').write_text('{' + json.dumps(head)[1:-1] + ',\n "things": [\n' + ',\n'.join('  ' + json.dumps(q) for q in f['things']) + '\n ],\n "left_free": ' + json.dumps(f['left_free']) + '}\n')
    C.write_room(folder, r)


def main(names):
    from interior import export, gives, needs, rooms
    for n in names or ROOMS:
        r = rooms.ROOMS[n]()
        rec = export.record(n, r, [], {})
        needs.mark(n, rec)
        f, faults, room, _ = furnish(n, r, rec)
        out = ROOT.parent / f'work/tsonac/shots/{n}-plan.png'
        C.plan(room, rec, out)
        print(n, len(room.things), 'things,', len(faults), 'faults', out)
        for i, w in [*faults, *(('shell', w) for w in rec['faults']), *(('gives', w) for w in gives.prove(n, rec, f['things']))]:
            print('  ', i, w)


if __name__ == '__main__':
    from interior import furnish
    furnish.main(sys.argv[1:])
else:
    from . import furnish_more                          # its helpers are this file's own
    ROOMS.update(furnish_more.ROOMS)

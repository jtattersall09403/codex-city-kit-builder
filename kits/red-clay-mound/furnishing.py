"""python kits/red-clay-mound/furnishing.py        Writes furnish.json: what each people of this kit puts in each kind of room and yard, as groups that a builder picks from and turns about.

A group is a few pieces that stand together, each by what it stands by, with its loose things. `pick` says how many of a list a room takes, so that a hundred rooms come out of it and
no two alike: freewall.fill finds the free wall for each. Every word is one of kits/core/furnish/table.json and every loose thing one of held.json: the script stops at one that is not.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = json.loads((HERE.parent/'core/furnish/table.json').read_text())['pieces']; HELD = json.loads((HERE.parent/'core/furnish/held.json').read_text())['things']


def ids(names):
    out = []
    for n in names.split(', '):
        got = sorted(i for i, r in HELD.items() if r['name'] == n)
        if not got: raise SystemExit(f'{n} is not in held.json')
        out += got[:3]
    return out


def g(what, pieces, goods=(), **k):
    """pieces: 'word: how it stands'. goods: (on, kind, amount, 'held names')."""
    P = [dict(piece=w, put=h) for w, _, h in (p.partition(': ') for p in pieces)]; bad = [p['piece'] for p in P if p['piece'] not in TABLE]
    if bad: raise SystemExit(f'{bad} not in table.json')
    return dict(what=what, pieces=P, goods=[dict(on=o, goods=c, amount=a, items=ids(n)) for o, c, a, n in goods], **k)


PEOPLES = {
    'clay-mound': dict(first='what a visitor sees first is made of the house itself: a bed, a bench and a hearth in the wall', earth=['RcRed', 'RcOchre', 'RcSlip'], cloth=['red', 'yellow'], bands=['steps', 'water', 'hands', 'roots', 'eggs', 'eels'], wealth='pots nobody would sell, stood where the door light falls on them', floor='rush or woven mats, never fur',
        habits=['ware stands in rows, in the order in which it will be fired', 'one niche by the door has something for the dead under the floor: a shell, a candle, a turtle', 'nothing is kept on the floor within a metre of the hearth', 'wet things hang from one pole across the dome', 'a guest finds a trowel and a bucket of clay by the door'], never=['iron pots as a show', 'timber walls', 'fur', 'silver']),
    'paatru': dict(first='the fire in its thick rim, and wet mud beyond it', earth=['RcMud'], cloth=['hide'], bands=[], wealth='teeth, horns and shells of what was hunted', floor='trodden mud, a reed mat where people sleep', habits=['everything hangs on a root peg or stands in a basket: the floor is wet', 'the drier the room, the older the person who sleeps in it', 'gifts lie on ledges near the water, each with a small light', 'bows stand in mud to stay supple'], never=['metal cooking gear', 'doors of plank', 'colour, but for the red mud', 'any light outside']),
    'stormhold-north': dict(first='in a mud house the hanging herbs, in a stone hall the hearth and the shrine', earth=['RcOchre', 'RcSlip', 'RcDunmer'], cloth=['red', 'brown'], bands=['teeth', 'stripes'], wealth='coloured silk lanterns, a rug from over the border', floor='mats below, rugs above', habits=['Dunmer furniture never stands in a mud house, nor clay furniture in a stone hall', 'every Dunmer room has its dead: an urn in a niche, a red cloth, two candles', 'an Argonian shop has shells pressed in its counter'], never=['stone and mud in one wall', 'Nordic work']),
}
BUILT = {'bed': 'rooms.bed', 'bench': 'rooms.bench', 'counter': 'rooms.bench(high=.9)', 'hearth': 'kilns.hearth', 'niche': 'rooms.niche', 'pole': 'insides.pole over rooms.dry_pole', 'wheel': 'rooms.wheel', 'shelf of clay': 'yard.kiln_shelf', 'mud hearth and its pole': 'insides.burrow, insides.hearth_pole', 'shrine': 'border.shrine', 'lantern': 'border.silk_lantern', 'dye vat': 'insides.shop'}
C, P, S = 'clay-mound', 'paatru', 'stormhold-north'
GROUPS = {
    'sleep-in-the-wall': g('a bed-place with what its owner wants by the head', ['sleeping pallet: fills the built bed', 'saxhleel log chest: beside it, toward the door'], [('the niche by the head', 'household', 'few', 'candle, shell, doll turtle, saxhleel bone flute')], people=[C, S], vary='a small chest for a poor house, a lidded basket for a child'),
    'sleep-on-a-mat': g('a second sleeper', ['sleeping pallet: against the cool wall, away from the door', 'small lidded basket: beside its head'], people=[C, S, P]),
    'meal': g('where the family eats, their backs to the fire', ['small table: a stride from the hearth', 'stool: at its left', 'stool: at its right'], [('small table', 'kitchen', 'some', 'food bread a, food gourd, bowl, saltrice porridge, beaker, saltrice flatbread')], people=[C, S], vary='three stools and the work table for five'),
    'hearth-side': g('what a cook reaches for', ['short firewood: within reach of the hearth, never before it', 'murk jar: against the wall beyond it', 'tall jar: beside that'], [('the nearest niche', 'kitchen', 'some', 'salt, garlic, crock, glazed bowl')], people=[C, S]),
    'potter-at-work': g('a wheel, a bench for painting, clay and slip', ['work table: under a window', 'stool: at its front', 'deep basket: beside the wheel', 'wide jar: beside that', 'open shelf: against the coolest wall'], [('work table', 'tools', 'some', 'bowl, chisel, dye, pen, shell'), ('open shelf', 'for sale', 'full', 'bowl, glazed bowl, glazed pot, beaker, bottle')], people=[C]),
    'ware-to-go': g('fired ware that waits for the boat', ['stack of jars: against a wall', 'small crate: beside it', 'lidded basket: beside that'], people=[C]),
    'dyer-at-work': g('steeping jars, cloth to sell, powders', ['wide jar: against a wall', 'tall jar: beside it', 'rack of cloth bolts: where the door light falls', 'spice stand: beside the counter'], [('spice stand', 'for sale', 'full', 'bowl, glazed pot, dye'), ('the counter', 'for sale', 'full', 'dye, mortar, bowl, mountain flower red'), ('a niche', 'for sale', 'full', 'mountain flower red, mountain flower blue, nightshade, death bell'), ('a niche', 'for sale', 'full', 'ash salts, salt, bone meal')], people=[C]),
    'potion-seller': g('jars sealed with clay, herbs bought at the door', ['work table: before the counter', 'alchemy set: on the work table', 'narrow chest of drawers: behind the counter', 'lidded basket: beside it'], [('the counter', 'for sale', 'full', 'bottle, mortar, honey, glazed pot, hanging moss'), ('a niche', 'for sale', 'full', 'trama root, swamp fungal pod, root, garlic'), ('a niche', 'for sale', 'full', 'bottle, beaker, glazed bowl')], people=[C, S]),
    'brewer': g('jars of beer over a warm wall', ['great urn: against the warm wall', 'great urn: beside it', 'store barrel: by the counter', 'low shelf: behind the counter'], [('low shelf', 'for sale', 'full', 'glazed pot, crock, bog brew, beaker')], people=[C]),
    'guest': g('a clean mat, a peg and a chest with nothing in it', ['sleeping pallet: under a window', 'cloak pegs: hung over it', 'small chest: at its foot', 'rush rug: before it'], [('the sill', 'household', 'few', 'beaker, candle, glazed pot')], people=[C, S], vary='a net and snare rail in a fisher\'s house'),
    'plaster-by-the-door': g('every guest is handed a trowel', ['wide jar: by the door', 'mason\'s tool board: hung over it'], [('the floor by it', 'stores', 'some', 'bucket, clay, shovel')], people=[C]),
    'kiln-ware': g('what stands in a chamber between firings', ['stack of jars: against the wall', 'open shelf: beside it', 'stool: where the fire can be seen'], [('open shelf', 'for sale', 'full', 'bowl, beaker, glazed bowl, pot')], people=[C], made='yard.kiln_shelf, one to a wall'),
    'eggs': g('the tree-minder\'s corner by the warm pit', ['wide jar: by the pit', 'rush rug: before it', 'lidded basket: beside the jar'], [('a niche', 'offerings', 'few', 'shell, doll')], people=[C]),
    'diggings': g('left where the digger stood', ['crate: against a prop', 'deep basket: beside it', 'rope coil: at the head of a drop'], [('a niche', 'offerings', 'few', 'skull, coin, candle')], people=[C]),
    'left-to-the-silt': g('a room that water took', ['small table: half sunk, against a wall', 'stool: pushed back from it', 'unfinished basket: in a corner'], [('small table', 'household', 'some', 'bowl, beaker, doll turtle')], people=[C], amount='a third of a lived-in room; every piece leans or is part buried'),
    'seed-store': g('tall jars round a dry wall', ['great urn: against the wall', 'great urn: beside it', 'painted urn: beside that', 'great urn: across from them'], people=[C]),
    'burrow-fire': g('round the mud hearth', ['stool: at its right', 'stool: at its back', 'chopping block: a stride from it', 'wide jar: against the near wall'], [('the mud ledge', 'for sale', 'full', 'bottle, glazed pot, hanging moss, crocodile pelt, frog toad leg')], people=[P]),
    'burrow-hunt': g('what the hunters bring in', ['hide frame: near the mouth, for the light', 'fish basket: beside it', 'net basket: beside that', 'narrow herb drying frame: against a dry wall'], [('a niche', 'household', 'some', 'teeth, trike horn, tusk'), ('a niche', 'tools', 'few', 'iron dagger, claw')], people=[P]),
    'burrow-mud': g('gourds and jars by the red mud', ['stack of jars: at the edge of the mud', 'lidded basket: beside it', 'tall jar: beside that'], people=[P]),
    'gifts': g('what the figure is given', [], [('a ledge near the water', 'offerings', 'some', 'skull, coin, turtle young shell, amber bee, shell')], people=[P], light='a candle to every second gift'),
    'dunmer-trade': g('a counter that faces the door, accounts behind it', ['dunmer table: facing the door', 'dunmer mid shelf: against the wall behind it', 'strongbox: beside the shelf', 'armour stand: where the hearth lights it'], [('dunmer table', 'for sale', 'full', 'chitin plate, lockpick, netch leather, torch, old velothi scrap'), ('dunmer mid shelf', 'household', 'full', 'book, old velothi ingot, candle, dish')], people=[S]),
    'dunmer-table': g('a long bargain before the fire', ['dunmer square table: before the hearth', 'dunmer chair: at its left', 'dunmer chair: at its right', 'large rug: under them'], [('dunmer square table', 'kitchen', 'some', 'sujamma poisoned, bowl, baked ash yam')], people=[S]),
    'dunmer-bed': g('away from the door, a hanging over it', ['dunmer bed: in the far corner', 'woven rug: beside it', 'small hanging: hung over it', 'dunmer box: at its foot'], people=[S]),
    'dunmer-dead': g('urns by the door, a shrine in the wall', ['dunmer urn: left of the door', 'dunmer urn: right of the door'], [('the shrine', 'offerings', 'few', 'candle, ash salts, dish')], people=[S]),
    # out of doors
    'yard-potters': g('before the kilns: a table of this firing, jars for the boat', ['work table: facing the road', 'stack of jars: beside it', 'stack of jars: beside that', 'great urn: at the corner of the yard, as its sign', 'stool: where two fires can be seen', 'firewood: behind the kiln', 'handcart on its legs: at the way in'], [('work table', 'for sale', 'full', 'glazed pot, glazed bowl, beaker, bowl, bottle')], people=[C], outdoors=True),
    'yard-dyers': g('at the pools: a table to fold on, jars and baskets round it', ['work table: beside a pool', 'wide basket: beside it', 'tall jar: by the next pool', 'rack of cloth bolts: under cover'], [('work table', 'tools', 'some', 'dye, shell, cloak')], people=[C], outdoors=True),
    'shore': g('nets, baskets and clay for the wall', ['drying net: across the wind', 'stool: before it', 'fish basket: beside it', 'deep basket: against the wall', 'rope coil: at the landing', 'fish frame: clear of the way'], people=[C], outdoors=True),
    'mouth-yard': g('to one side of the mouth, never before it', ['fish frame: over the smoke pit', 'stool: beside it', 'wide jar: by the mouth, to wash from', 'deep basket: beside it', 'chopping block: a stride off'], people=[P], outdoors=True),
    'border-market': g('one stall for each people, back to back', ['store barrel: behind the counter', 'tied sack: beside it', 'wide basket: before the counter', 'stack of crates: at the foot of the stair', 'handcart on its legs: beside them'], [('the counter', 'for sale', 'full', 'food gourd, argonia mullet, bottle, hanging moss, saltrice flatbread')], people=[S], outdoors=True),
}
def room(who, must, pick, n, built, light, why=''): return dict(people=who, must=must, pick=pick, of=n, built=built, light=light, **({'why': why} if why else {}))


ROOMS = {
    'home of a potter': room([C], ['sleep-in-the-wall', 'meal', 'hearth-side', 'potter-at-work'], ['sleep-on-a-mat', 'ware-to-go', 'plaster-by-the-door'], 2, ['bed', 'hearth', 'niche', 'niche', 'niche', 'bench', 'pole', 'wheel'], 'the smoke hole, one or two round windows, the hearth'),
    'home': room([C, S], ['sleep-in-the-wall', 'meal', 'hearth-side'], ['sleep-on-a-mat', 'ware-to-go', 'guest', 'plaster-by-the-door'], 2, ['bed', 'hearth', 'niche', 'niche', 'bench', 'pole'], 'the smoke hole, one round window, the hearth'),
    'dye shop': room([C], ['dyer-at-work', 'sleep-in-the-wall', 'hearth-side'], ['potion-seller', 'meal'], 1, ['counter', 'hearth', 'bed', 'niche', 'niche', 'niche', 'pole', 'dye vat'], 'the smoke hole and a lantern behind the counter'),
    'potion shop': room([C, S], ['potion-seller', 'hearth-side'], ['sleep-in-the-wall', 'meal'], 1, ['counter', 'hearth', 'niche', 'niche', 'pole', 'pole'], 'the hole in the reed roof, the hearth'),
    'brewhouse': room([C], ['brewer'], ['meal', 'guest'], 1, ['counter', 'niche', 'bench'], 'a window and a lantern'),
    'guest room': room([C], ['guest', 'meal', 'plaster-by-the-door'], ['guest', 'hearth-side', 'sleep-in-the-wall'], 2, ['bed', 'hearth', 'niche', 'niche'], 'a deep window in each bay'),
    'kiln chamber': room([C], ['kiln-ware'], ['kiln-ware'], 1, ['shelf of clay', 'bench'], 'coals low in the wall, one lamp'),
    'root pool and egg pit': room([C], ['eggs'], [], 0, ['niche'], 'the pool itself'),
    'diggings': room([C], ['diggings'], [], 0, ['niche'], 'a lamp somebody left, at most one to a bend'),
    'buried street': room([C], ['left-to-the-silt'], ['seed-store'], 1, ['niche'], 'day through one hole, fungus'),
    'burrow': room([P], ['burrow-fire', 'burrow-hunt', 'sleep-on-a-mat'], ['burrow-mud', 'gifts'], 2, ['bed', 'mud hearth and its pole', 'niche', 'niche'], 'the mouth and the fire; below, fungus and what comes from the river'),
    'stone hall': room([S], ['dunmer-trade', 'dunmer-table', 'dunmer-dead'], ['dunmer-bed'], 1, ['shrine', 'lantern', 'lantern', 'lantern'], 'the hearth, three to five silk lanterns, slits'),
}

if __name__ == '__main__':
    bad = [k for r in ROOMS.values() for k in r['must']+r['pick'] if k not in GROUPS]
    if bad: raise SystemExit(f'no such group: {bad}')
    out = dict(kit='red-clay-mound', how='Take a kind of room. Build what `built` names, by the kit\'s own calls. Put in every group of `must` and `of` of those in `pick`, each turned and changed by its `vary`; give the rows to freewall.fill for the free wall. Then a wealth, a trade and one thing that nobody else has.', peoples=PEOPLES, built=BUILT, groups=GROUPS, rooms=ROOMS)
    (HERE/'furnish.json').write_text(json.dumps(out, indent=1, ensure_ascii=False)+'\n'); print(len(GROUPS), 'groups', len(ROOMS), 'kinds of room')

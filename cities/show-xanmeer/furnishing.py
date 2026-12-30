"""What stands and lies in each room and open space: furniture by its word, loose things by id. The groups come from kits/xanmeer-stone/furnish.json, which the next builder draws from too."""
import json
from place import ROOT

HELD = json.loads((ROOT/'kits/core/furnish/held.json').read_text())['things']


def ids(*names):
    """The ids of held things by name, 'name' or 'name:2' for the second of that name."""
    out = []
    for n in names:
        n, _, k = n.partition(':'); got = [i for i, v in HELD.items() if v['name'] == n]
        if not got: raise KeyError(n)
        out.append(got[int(k or 1)-1 if len(got) >= int(k or 1) else 0])
    return out


def t(id, piece, role, put, why, **k): return dict(id=id, piece=piece, role=role, put=put, why=why, **k)


def goods(id, put, kind, owner, amount, why, *items, **k): return dict(id=id, role='goods', put=put, goods=kind, owner=owner, amount=amount, why=why, items=ids(*items), **k)


ROOMS = {}
ROOMS['WaterHall'] = dict(kind='temple', things=[
    t('divers-chest', 'small chest', 'container', {'against': 's', 'in': 'zone:S', 'along': .16}, 'what the divers have brought up and not yet carried out', owner="the divers", contents='salvage', lock=1, must=True),
    t('rope', 'rope coil', 'store', {'against': 's', 'in': 'zone:S', 'along': .30}, "the divers' line, long enough for the pool"),
    t('basket', 'net basket', 'store', {'against': 's', 'in': 'zone:S', 'along': .72}, 'lowered into the water and drawn up full'),
    t('crate', 'small crate', 'store', {'against': 's', 'in': 'zone:S', 'along': .84}, 'packed with moss for the pottery'),
    t('mat', 'sleeping pallet', 'bed', {'against': 'w', 'in': 'zone:S', 'along': .62}, 'whoever is on watch sleeps here, away from the damp'), t('stool', 'stool', 'seat', {'against': 'e', 'in': 'zone:S', 'along': .52}, 'where the line is held'),
    t('net', 'rope and net on a post', 'store', {'against': 'e', 'in': 'zone:S', 'along': .8}, 'the net that sieves the mud'), t('cask', 'stack of small casks', 'store', {'against': 'e', 'in': 'zone:S', 'along': .15}, 'drinking water: nobody drinks from the hall'),
    t('ledge-urn-6', 'woven urn', 'store', {'fills': 'bay-3'}, 'one more of the procession'), t('basket-2', 'deep basket', 'store', {'against': 'w', 'in': 'zone:S', 'along': .12}, 'broken pottery, sorted'), t('fish', 'fish basket', 'store', {'against': 's', 'in': 'zone:S', 'along': .06}, 'what the pool gives to eat'), t('north-jar', 'stack of jars', 'store', {'against': 'e', 'in': 'zone:N', 'along': .45}, 'small jars for the lamps, never lit again'), t('north-jar-2', 'murk jar', 'store', {'against': 'e', 'in': 'zone:N', 'along': .75}, 'black oil'), t('star-jar', 'stack of jars', 'store', {'against': 'e', 'in': 'zone:T', 'along': .12}, 'salt and resin for the dead'),
    t('urn-1', 'great urn', 'store', {'corner': 'ne', 'in': 'zone:N', 'back': 'n'}, 'temple water was kept in it'), t('urn-2', 'great urn', 'store', {'corner': 'nw', 'in': 'zone:N', 'back': 'n'}, 'its fellow, on the other side of the sun'),
    t('urn-3', 'painted urn', 'store', {'against': 'n', 'in': 'zone:N', 'along': .20}, 'an offering jar, stopped with wax'), t('urn-4', 'woven urn', 'store', {'against': 'n', 'in': 'zone:N', 'along': .80}, 'an offering jar, open and dry'),
    t('ledge-urn-1', 'painted urn', 'store', {'fills': 'bay-1'}, 'stands where the procession set it down'), t('ledge-urn-2', 'woven urn', 'store', {'fills': 'bay-2'}, 'the same, its lid gone'), t('ledge-urn-3', 'painted urn', 'store', {'fills': 'bay-4'}, 'the same, still full of black seed'), t('ledge-urn-4', 'murk jar', 'store', {'fills': 'bay-5'}, 'lamp oil for the bowls outside'), t('ledge-urn-5', 'great urn', 'store', {'fills': 'bay-6'}, 'the largest of the five, too heavy to steal'),
    t('chest', 'saxhleel log chest', 'container', {'fills': 'chest'}, "the priests' own chest, in the room they shut", owner='free', contents="the priests' offerings", lock=3, must=True),
    t('star-urn', 'woven urn', 'store', {'corner': 'sw', 'in': 'zone:T', 'back': 's'}, 'oil for the dead'), t('star-urn-2', 'painted urn', 'store', {'against': 'n', 'in': 'zone:T', 'along': .5}, 'set between the two priests'),
    goods('altar-goods', {'on': 'altar'}, 'offerings', 'free', 'some', 'a skull, two feathers and a bowl the divers left out of respect', 'skull', 'bowl', 'hackwing feathers', 'saxhleel bone flute'),
    goods('star-goods', {'on': 'star'}, 'offerings', 'free', 'some', 'gems and gold, one lot to a star', 'gem emerald', 'gem amethyst', 'ingot gold', 'obsidian', 'gem garnet', 'coin'),
    goods('shelf-goods', {'on': 'shelf'}, 'offerings', 'free', 'full', 'jade, shell, a turtle and old silver, in rows', 'shell', 'turtle shell', 'ingot malachite', 'ingot silver', 'dish', 'beaker', 'lizard tooth'),
    goods('chest-top', {'on': 'chest'}, 'offerings', 'free', 'few', 'the last priest laid his flute here', 'saxhleel bone flute', 'bowl'),
    *[goods(f'niche-{i}-goods', {'on': f'niche-{i}'}, 'offerings', 'free', 'few', w, *g) for i, w, g in ((3, 'a dish and a shell', ('dish', 'shell')), (4, 'two cups', ('beaker', 'bowl')), (6, 'a dish of teeth', ('dish', 'lizard tooth')), (7, 'one feather in a cup', ('beaker', 'serpent feathers')), (9, 'resin to burn', ('resin', 'dish')), (10, 'a turtle shell', ('turtle shell',)), (12, 'a bowl', ('bowl', 'root')))],
    ], left_free=[dict(id=f'wall-{z}{w}', at=f'zone:{z}', wall=w, why=y) for z, w, y in (('S', 's', 'temple stone round the door, with a niche on each side'), ('S', 'w', 'the watch sleeps against it; the stone is the wall\'s own dressing'), ('N', 'n', 'the bronze sun hangs here, higher than the eye, between two uprights'), ('W', 'w', 'a wall of niches'), ('E', 'e', 'a wall of niches'), ('Q', 'n', 'the wall beside the stair, half under water'), ('Q', 's', 'the wall beside the stair, half under water'), ('Q', 'e', 'the drowned wall under the ledge'), ('Q', 'w', 'the drowned wall under the ledge'), ('T', 'n', 'two long niches over the two priests'), ('T', 'e', 'the carved slab, and bare stone'), ('T', 'w', 'the shelves of offerings stand under two niches'))]+
    [dict(id=f'empty-niche-{i}', at=f'niche-{i}', why='a glowing stone stands in it, or it was emptied long ago') for i in range(1, 16) if i not in (3, 4, 6, 7, 9, 10, 12)]+[dict(id='bier-1-dead', at='bier-1', why='a priest lies on it'), dict(id='bier-2-dead', at='bier-2', why='a priest lies on it'), dict(id='floor', at='swim', why='a beast of the water hunts here')])

ROOMS['DiversCamp'] = dict(kind='works', things=[
    t('bench', 'narrow workbench', 'table', {'against': 'e', 'in': 'zone:A', 'along': .42}, 'finds are cleaned and priced here', must=True), t('bed-1', 'sleeping pallet', 'bed', {'corner': 'nw', 'in': 'zone:A', 'back': 'n'}, 'the lead diver sleeps by the door', must=True), t('bed-2', 'sleeping pallet', 'bed', {'corner': 'se', 'in': 'zone:A', 'back': 's'}, 'the second diver'),
    t('stool-1', 'stool', 'seat', {'against': 's', 'in': 'zone:A', 'along': .55}, 'one eats while the other cooks'), t('pot', 'cooking pot', 'station', {'on': 'light-1'}, 'crab and root'), t('chest', 'saxhleel log chest', 'container', {'against': 'n', 'in': 'zone:A', 'along': .82}, 'the best of the finds', owner='the divers', contents='salvage', lock=2, must=True),
    t('rack', 'fish basket', 'store', {'corner': 'sw', 'in': 'zone:A', 'back': 's'}, 'what was caught this morning'), t('rope', 'rope coil', 'store', {'against': 'e', 'in': 'zone:A', 'along': .78}, 'the spare line'), t('basket', 'wide basket', 'store', {'against': 'e', 'in': 'zone:A', 'along': .12}, 'for hauling'), t('wood', 'short firewood', 'store', {'against': 'n', 'in': 'zone:A', 'along': .52}, 'driftwood, split'), t('star', 'woven star', 'dressing', {'hung': 'n', 'in': 'zone:A', 'along': .55, 'height': 1.7}, 'plaited by one of them on a slow day'),
    goods('finds', {'on': 'bench'}, 'for sale', 'the divers', 'full', 'bronze, jade and shell, wiped and set in rows', 'dish', 'beaker', 'shell', 'ingot malachite', 'coin', 'obsidian', 'saxhleel metal pot'), t('net', 'net and snare rail', 'dressing', {'hung': 's', 'in': 'zone:A', 'along': .5, 'height': 1.75}, 'nets hang here to dry'), goods('tools', {'hung': 'e', 'in': 'zone:A', 'along': .5, 'height': 1.6}, 'tools', 'the divers', 'some', 'a knife, a hook and a bucket on pegs', 'iron dagger', 'bucket', wide=1.2),
    ], left_free=[])

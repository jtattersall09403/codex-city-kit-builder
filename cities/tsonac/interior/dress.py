"""python cities/tsonac/interior/dress.py [--more | --also] [Room...]   Find a free place for everything a room's people would still own, and write it down in dressing.json.

furnish.py and furnish_more.py hold what each room must have, placed by hand. This holds what makes it lived in: the trade's own fittings (fittings.py)
and the second layer of stores, hangings and mats. A wish says what, in which part of the room, near what, and why; the finder tries every wall and
spot of that part and keeps the first that passes the whole furnishing check, so no wish can shut a way or cross a window. Hangings go as far from
each other as they can, floor things go beside something. dressing.json is then the room: change a row there by hand and it stays.
--more keeps all of it and only fills the walls and floors still bare; --also keeps all of it and finds a place for the rows of ALSO.

A run may be stopped at any time and started again: every place found is written to a journal at once (`JOURNAL`, not in the repository), under a key
made of all it depends on (the room, the check's own code, what already stands there and the wish). The next run reads those back in no time and goes on
from the first it does not know, so after a change only what follows from the change is searched for again.
"""
import hashlib, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from math import cos, sin
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
os.environ.setdefault('OMP_NUM_THREADS', '1')            # four rooms at once on four cores
sys.path[:0] = [str(ROOT / 'kits/core'), str(HERE.parents[1])]
import numpy as np                                      # noqa: E402
from furnish.put import Drawn, Unput, goods_run, lay    # noqa: E402

OUT = HERE.with_name('dressing.json')
JOURNAL = Path(os.environ.get('DRESS_JOURNAL', ROOT / 'work/tsonac-dressing'))
BIG = 'MasonWest', 'QuayHouse', 'Xanmeer', 'MarketHomes', 'CarversHomes'      # the longest first, so that none is left running alone at the end
HEIGHT = {'wall shelf': 1.55, 'cloak pegs': 1.55, 'woven panel': 1.5, 'woven star': 1.8, 'flat basket': 1.75, 'feather hanging': 1.65}
ALONG = (.5, 0, 1, .25, .75, .12, .88, .37, .63)


def fit(kind, args, zones, why, near=(), high=None):
    return dict(fit=kind, args=args, zones=[q.replace('_', ' ') for q in zones.split()], why=why, near=near, high=high)


def w(id, piece, zones, why, *near, **k):
    return dict(id=id, piece=piece, zones=[q.replace('_', ' ') for q in zones.split()], why=why, near=near, **k)


def g(kind, owner, amount, why):
    return dict(kind=kind, owner=owner, amount=amount, why=why)


def laid(id, on, kind, owner, amount, why):
    return dict(id=id, on=on, **g(kind, owner, amount, why))


J, WJ, LB, WB, CR, FW = 'tall jar', 'wide jar', 'lidded basket', 'wide basket', 'crate', 'firewood'
SH, PEG, CLOTH, STAR, TRAY, FEATHER, RUG = 'wall shelf', 'cloak pegs', 'woven panel', 'woven star', 'flat basket', 'feather hanging', 'rush rug'
EAR, MIRR, HB, CHIME = 'drying elves ear', 'drying frost mirriam', 'hanging basket', 'wind chimes'

WISHES = dict(
    SapSeller=[
        fit('still', (1.5,), 'B', 'the sap still, the reason for the house', ('sap-1', 'food')),
        fit('gourds', (1.5, 10, 1), 'A', 'sap by the gourd: the binding says which tree', high=1), fit('gourds', (1.1, 7, 2), 'B', 'last year\'s, ageing', high=1),
        w('ware-3', SH, 'A', 'funnels and strainers where the hand finds them', goods=g('tools', 'the sap-seller', 'full', 'bottles, a ladle and a knife')), w('spouts', PEG, 'A', 'tapping gear'), w('sap-3', J, 'A', 'the thin sap, for lamps', 'trade-chest', 'sold-1'),
        w('thin', LB, 'B', 'strainer cloths', 'food', 'sap-1'), w('fuel', FW, 'B', 'a slow fire wants small wood', 'sap-1', 'food'), w('kin-cloth', CLOTH, 'C', 'hides the wall the damp comes through'),
        w('ware-2', LB, 'A', 'lamp resin, the cheap kind', 'trade-chest', 'sold-1')],
    ElderWest=[
        fit('knots', (1.5, 13, 2.0, 1.0), 'A B', 'each quarrel settled here is a cord, and its terms are the knots', high=1),
        w('fuel', FW, 'A', 'callers bring wood instead of a gift', 'food', 'water'), w('gift-basket', WB, 'A', 'gifts not yet put away', 'food', 'elder-seat'), w('grain', LB, 'A', 'meal for the pot', 'food', 'table'),
        w('mat-elder', RUG, 'berth-1', 'by the bed'), w('herbs', EAR, 'table seat-1 zone:A', 'for the pot'), w('robe', PEG, 'C B', 'the elder\'s good cloak'),
        w('oil', WJ, 'B C', 'lamp oil, for writing after dark', 'papers', 'scrolls', 'chest'), fit('loom', (1.2, 1.75, .3), 'A', 'what she sells is made here, in sight of whoever comes to buy', ('table', 'food')),
        laid('waiting', 'ledge-2', 'for sale', 'the weaver', 'full', 'shirts, robes and shoes, folded for a buyer')],
    TreeMindersHall=[
        fit('knots', (1.7, 15, 2.05, 1.2), 'A', 'the years of the tree, a cord for each season, read aloud to pupils', high=1),
        w('sap', J, 'A', 'sap given out on feast days', 'spell-shelf', 'till'), w('sap-2', WJ, 'A', 'water the tree was washed with', 'sap'), w('dust', LB, 'A', 'dust and dried bark, sold by the pinch', 'spell-shelf'),
        w('roots', CR, 'A', 'roots waiting to be ground', 'order-chest', 'till'), w('wait', 'back bench', 'A', 'whoever waits for a turn at the screen', user='visitors'),
        w('mat-minder', RUG, 'berth-1', 'by the bed'), w('mat-pupil', RUG, 'berth-2', 'by the bed'), w('pupil-shelf', SH, 'B', 'the pupil\'s few things', goods=g('household', 'the pupil', 'some', 'a flute, a cup and a borrowed scroll')),
        w('cloth', CLOTH, 'A', 'a tree in every colour the dyers had'), w('star', STAR, 'B', 'over the beds'), w('tray', TRAY, 'A', 'offerings are carried on it'),
        w('bark', EAR, 'counter-1 order-table order-chest', 'bark and leaf drying over the work'), w('chimes', CHIME, 'counter-1 till order-table', 'answers when the door opens'), w('food', 'store barrel', 'A B', 'meal for two', owner='Akeeta-Sul', contents='food', lock=0),
        w('own', 'household chest', 'B', 'what a minder may still own', owner='Akeeta-Sul', contents='household', lock=1)],
    ListeningRoom=[
        fit('knots', (1.9, 17, 2.05, 1.3), 'A', 'a cord for each dreamer and a knot for each dream; families look for their own', high=1),
        fit('knots', (1.2, 10, 2.0, 1.1), 'A', 'last year\'s dreamers', high=1),
        w('pillows', LB, 'A', 'mats and head-rests', 'records', 'bench', 'water'), w('leaf', WJ, 'A', 'the leaf that brings sleep', 'water', 'pillows'), w('wait-stool', 'stool', 'A', 'whoever writes the dream down', 'records', user='the students'),
        w('mat-door', RUG, 'bench ledge-1', 'feet are dried before the steps'), w('mat-stall', RUG, 'stall-stool', 'for what is said alone'), w('cloaks', PEG, 'A', 'wet cloaks'), w('cloth', CLOTH, 'A', 'a dream somebody could not say, woven'),
        w('herb', EAR, 'records sealed ledge-1', 'smells of rain'), w('chimes-2', CHIME, 'ledge-2 bench ledge-1', 'the second note'), w('oil', J, 'A', 'oil: a light is kept all night', 'records', 'sealed'),
        laid('bowls', 'ledge-2', 'household', 'the students', 'some', 'bowls and folded robes'), laid('given-1', 'plinth-1', 'offerings', 'the students', 'few', 'a thank gift'), laid('given-2', 'plinth-2', 'offerings', 'the students', 'few', 'a thank gift')],
    DreamLodgings=[
        w('wood', FW, 'A', 'guests feed the fire themselves', 'stores', 'jar'), w('meal', LB, 'A', 'roots and dried fish', 'stores', 'bedding'), w('pot-jar', WJ, 'A', 'washing water', 'jar', 'bedding'), w('packs', CR, 'A', 'boxes left by those still asleep', 'bedding', 'mat'),
        w('bag-3', LB, 'C', 'a family\'s baggage'), w('bag-4', WB, 'C D', 'shoes and wet things'), w('cloth-b', CLOTH, 'B C D', 'each bay has its own colour, so a child finds the right one'), w('star-c', STAR, 'C B D', 'against bad dreams'), w('feather-d', FEATHER, 'D C B', 'against bad dreams'),
        w('pegs-2', PEG, 'A', 'more cloaks than pegs, always'), w('tray', TRAY, 'A', 'bread is handed round'), w('shelf', SH, 'A', 'cups for twenty', goods=g('household', 'the tree-minders', 'full', 'cups, bowls and a lamp')),
        w('dream-cords', STAR, 'A', 'left by a guest'), w('onions', MIRR, 'table stores', 'for the pot'), w('fish', HB, 'stores table', 'kept from the rats'), w('chimes', CHIME, 'ledge-1 table', 'made by children here'),
        w('mat-2', RUG, 'ledge-1 table', 'muddy feet'), w('seat-4', 'bench', 'A', 'the long wait', user='guests'),
        fit('hangboards', (1.3, 2, 5), 'A', 'clean blankets for whoever comes', high=1)],
    MasonWest=[
        w('grindstone', 'grindstone', 'A', 'chisels are ground here all day, and a visitor may use it', role='station', user='anybody', must=True), fit('banker', (1.25,), 'A', 'the block in hand, half to the line', ('wedges', 'sand', 'level')),
        fit('templates', (1.9, 5), 'A', 'every moulding the family has cut, one board each', high=1), fit('templates', (1.4, 4), 'A', 'the grandfather\'s set', high=1), fit('wheel', (.42, .2), 'A', 'the spare for the block cart', ('deeds', 'templates')),
        w('coil-1', 'rope coil', 'A', 'hoisting rope', 'wedges', 'sand'), fit('poles', (5, 2.5, .7), 'A', 'levers', ('templates', 'deeds')),
        w('chips', WB, 'A', 'clean chips, sold for paths', 'templates', 'level'), w('water-w', J, 'A', 'water for the saw', 'sand', 'deeds'), w('pegs-w', PEG, 'A', 'dusty cloaks stay down here'), w('tool-shelf', SH, 'A', 'plumb bobs and chalk', goods=g('tools', 'the mason', 'full', 'a hammer, chisels and cord')),
        w('lamp-oil', WJ, 'A', 'the slab is worked by lamp from noon', 'deeds'), w('crate-2', CR, 'A', 'bronze clamps', 'wedges', 'sand', 'deeds'),
        w('water', J, 'C', 'carried up twice a day', 'food', 'clothes'), w('roots', LB, 'C', 'roots and greens', 'food', 'clothes', 'water'), w('kitchen', SH, 'C', 'the family\'s crocks', goods=g('kitchen', 'the family', 'full', 'crocks, bowls and a ladle')), w('cloth-c', CLOTH, 'C', 'from the wedding'),
        w('tray-c', TRAY, 'C', 'the bread tray'), w('pegs-c', PEG, 'C', 'clean cloaks stay up here'), w('herbs-c', EAR, 'food table', 'for the pot'), w('ham', HB, 'table food', 'out of the children\'s reach'), w('mat-c', RUG, 'table clothes', 'the floor is cold stone'),
        w('mat-kids', RUG, 'berth-2', 'by the bed'), w('toys', WB, 'D', 'everything the children have collected'), w('cloth-d', CLOTH, 'D', 'the best cloth, in the best room'), w('star-d', STAR, 'D C', 'over the children'), w('seat-d', 'back bench', 'D', 'visitors sit over the lane', user='visitors'),
        w('kids-chest', LB, 'D', 'the children\'s clothes', 'toys')],
    MasonEast=[
        fit('banker', (1.05,), 'A', 'a sample block, left half rough so the work shows', ('contracts', 'samples', 'wait')),
        fit('hangboards', (.9, 2, 3), 'B A', 'blankets for the children', high=1),
        fit('templates', (1.6, 5), 'A', 'hung where a buyer counts them', high=1), fit('carving', ('maze', .72, 1.35), 'A', 'half cut and never finished: it shows how sharp the work is', ('contracts', 'wait')),
        w('chips', WB, 'A', 'sample chips to take away', 'samples', 'contracts'), w('jar-a', J, 'A', 'polishing sand', 'contracts', 'samples'), w('star-a', STAR, 'A', 'for luck in contracts'), w('mat-a', RUG, 'wait counter-1', 'buyers are made comfortable'),
        w('chimes', CHIME, 'counter-1', 'the counter is not always manned'), w('water', J, 'B C', 'drinking water', 'food', 'clothes'), w('wood', FW, 'B', 'for the hearth', 'food', 'table'), w('shelf-b', SH, 'B', 'crocks', goods=g('kitchen', 'the rival family', 'full', 'crocks and spoons')),
        w('tray-b', TRAY, 'B', 'the bread tray'), w('herbs', MIRR, 'food table', 'for the pot'), w('pegs-c', PEG, 'C', 'working clothes'), w('cloth-c', CLOTH, 'C B', 'the old family mark, not shown to buyers'), w('mat-kids', RUG, 'berth-3', 'by the bed')],
    CookRow=[
        fit('quern', (.62,), 'A', 'one grinding stone for three households, and a rule about whose turn it is'),
        w('wood-1', FW, 'A', 'wood is bought together', 'greens', 'grain', 'oil'), w('fish-jar', WJ, 'A', 'fish sauce', 'salt', 'oil'), w('slops', WB, 'A', 'peelings, for somebody\'s pig', 'flour', 'greens'), w('eggs', LB, 'A', 'eggs in straw', 'greens', 'flour', 'grain'),
        w('peel-2', TRAY, 'A', 'the second household\'s tray'), w('peel-3', TRAY, 'A', 'the third household\'s tray'), w('aprons', PEG, 'A', 'three aprons, never mixed up'), w('spice', SH, 'A', 'spice, bought by the pinch', goods=g('kitchen', 'the second household', 'full', 'herbs, pots and a pestle')),
        w('star', STAR, 'A', 'keeps milk from turning'), w('fish-2', HB, 'board-2 oil greens', 'smoked eel'), w('onions', MIRR, 'board-1 board-2', 'strung roots'), w('onions-2', EAR, 'board-2 greens oil', 'greens drying'), w('tub', J, 'A', 'water, filled by whoever empties it', 'grain', 'flour', 'greens')],
    CaravanHouse=[
        fit('knots', (1.7, 15, 2.05, 1.1), 'A', 'the road in cord: a string for each stop and a knot for each day', high=1), w('coil-2', 'rope coil', 'A', 'pack rope', 'food', 'food'), fit('wheel', (.46, .2), 'A', 'came home without its cart', ('food', 'ledgers')),
        w('goods-4', CR, 'A', 'not yet unpacked', 'food', 'food'), w('goods-5', J, 'A', 'oil for the next journey', 'food', 'ledgers', 'food'), w('roots', LB, 'A', 'roots and greens', 'food'), w('wood', FW, 'A', 'the long hearth eats wood', 'food'),
        w('packs', PEG, 'A', 'the guards\' cloaks'), w('tray', TRAY, 'A', 'a tray for eight'), w('shelf', SH, 'A', 'tallies and seals', goods=g('papers', 'the owners', 'full', 'tallies, wax and a road book')), w('fish', HB, 'table ledge-1', 'dried fish'), w('onions', MIRR, 'table ledge-1', 'for the pot'),
        w('mat-desk', RUG, 'counter-1 table', 'guards come in with the road on their feet'),
        w('own-cloth', CLOTH, 'B', 'bought in Thorn, too dear'), w('own-star', STAR, 'B', 'over the beds'), w('own-mat', RUG, 'berth-1', 'by the bed'), w('own-jar', WJ, 'B', 'washing water', 'clothes'), w('own-shelf', SH, 'B', 'things from the road', goods=g('household', 'the owners', 'full', 'cups, a vase and a carved bowl')),
        w('own-chest', 'scroll chest', 'B', 'letters', 'clothes'), w('w-mat', RUG, 'berth-3', 'by the bed'), w('w-star', STAR, 'C', 'made by the child'), w('w-toys', WB, 'C B', 'the child\'s')],
    QuayHouse=[
        w('table-2', 'work table', 'A', 'the second long table', user='guests', goods=g('kitchen', 'the innkeeper', 'full', 'bowls, cups and the end of a loaf')), w('t2-bench', 'bench', '@table-2', 'a bench for three', user='guests'),
        w('table-3', 'small table', 'A', 'the table by the stair, for two who want to be alone', user='guests', goods=g('household', 'the innkeeper', 'some', 'two cups and a wine bottle')), w('t3-a', 'stool', '@table-3', 'one each', user='guests'),
        w('ale-2', 'store barrel', 'A', 'the second barrel', 'ale-1', owner='the innkeeper', contents='food', lock=0), w('ale-3', J, 'A', 'the strong stuff', 'ale-2', 'ale-1'), w('wine', WJ, 'A', 'wine from Thorn', 'ale-3', 'ale-2', 'ale-1'), w('wood', FW, 'A', 'for the hearth'),
        w('eels', CR, 'A', 'this morning\'s eels', 'ale-1', 'wood'), w('greens', WB, 'A', 'greens off the first raft', 'eels', 'wood'),
        w('cloaks', PEG, 'A', 'guests\' cloaks'), w('cloaks-2', PEG, 'A', 'more cloaks'), w('cloth-a', CLOTH, 'A', 'a raft race, long ago'), w('shelf-a', SH, 'A', 'jugs with owners', goods=g('household', 'the innkeeper', 'full', 'each regular keeps a cup here')), w('feather', FEATHER, 'A', 'a debt paid in feathers'),
        w('fish-1', HB, 'counter-1 hearth-pot', 'smoked fish'), w('fish-2', MIRR, 'counter-1 table-2', 'roots drying'), w('chimes', CHIME, 'ledge-2 ledge-1', 'the window draught plays it'), w('mat-a', RUG, 'counter-1 long-table', 'where drinkers stand'),
        w('table-c', 'small table', 'C', 'samples are laid out on it', user='the buyers from Thorn', goods=g('papers', 'the buyers from Thorn', 'some', 'samples and a price list')), w('pegs-c', PEG, 'C', 'good foreign cloaks'), w('cloth-c', CLOTH, 'C', 'the best room has a cloth'), w('jar-c', WJ, 'C', 'washing water'),
        w('mat-d', RUG, 'berth-3', 'by the bed'), w('shelf-d', SH, 'D', 'all the renter unpacked', goods=g('household', 'the renter', 'some', 'a cup, a razor and a letter')), w('jar-d', WJ, 'D', 'washing water', 'rent-chest'), w('star-d', STAR, 'D', 'came with the room'),
        w('mat-e', RUG, 'berth-4', 'by the bed'), w('linen', LB, 'E W', 'clean mats for the rooms'), w('keeper-chest', 'household chest', 'E', 'the keeper\'s own', owner='the innkeeper', contents='household', lock=2), w('pegs-e', PEG, 'E', 'the keeper\'s clothes'),
        w('table-w', 'small table', 'W', 'late drinkers sit here over the noise', 'landing', user='guests', goods=g('household', 'the innkeeper', 'some', 'cups and a lamp')), w('seat-w', 'stool', '@table-w', 'one each', user='guests'), w('cloth-w', CLOTH, 'W', 'hides a crack'), w('tray-w', TRAY, 'W', 'left by the stair'),
        w('mat-w', RUG, 'landing', 'so that feet are quiet at night'), w('jar-w', J, 'W', 'water for the rooms', 'landing'), w('ham-w', FEATHER, 'W', 'hung out of the smoke'),
        laid('window', 'ledge-1', 'household', 'the innkeeper', 'some', 'cups nobody has cleared')],
    RaftStore=[
        fit('net', (1.4, 1.2, 2), 'V A', 'the landing net, drying', high=1), fit('poles', (4, 2.4, .55), 'V A', 'raft poles, shod in bronze', ('pitch', 'rope')), w('coil-3', 'rope coil', 'V A', 'mooring rope', 'gear', 'pitch', 'rope'), w('coil-4', 'rope coil', 'V A', 'tow line', 'gear', 'pitch'),
        w('coats', PEG, 'V A', 'oiled coats'), w('lamps', SH, 'A V', 'lamps for the root road', goods=g('tools', 'the raft-master', 'full', 'lamps, wicks and a horn')), w('bait', WB, 'V A', 'what the worm likes', 'own', 'pitch'),
        w('floats', TRAY, 'V A', 'measures the dues in grain'), w('own-mat', RUG, 'berth-1', 'by the bed'), w('up-star', STAR, 'A_2', 'over the bed'), w('up-jar', WJ, 'A_2 V_2', 'water', 'fares'), w('up-shelf', SH, 'A_2', 'the raft-master\'s own', goods=g('household', 'the raft-master', 'some', 'a cup, a flute and dried fish')),
        w('fish', HB, 'fares gear', 'smoked fish'), w('up-basket', LB, 'A_2', 'clothes', 'fares')],
    Xanmeer=[
        fit('knots', (2.3, 21, 2.2, 1.4), 'A', 'the oldest judgements are in cord; two people alive can read them', high=1), fit('knots', (2.3, 21, 2.2, 1.3), 'A', 'judgements of this council', high=1),
        w('coil-5', 'rope coil', 'F', 'hauling rope', 'camp-chest', 'camp-tools'), fit('templates', (1.4, 4), 'F', 'the masons copy the old mouldings before they cut', high=1), fit('poles', (5, 2.5, .7), 'F', 'levers and props', ('camp-tools', 'camp-basket')),
        w('records-2', 'open shelf', 'A', 'rolls of the four quarters', 'records', goods=g('papers', 'the four quarters', 'some', 'rolls and tallies')), w('scrolls-2', 'scroll chest', 'A', 'sealed until somebody dies', 'records', 'seal'), w('petition-3', 'bench', 'A', 'more petitioners than benches', user='petitioners'),
        w('elder-4', 'back bench', 'A', 'the fourth quarter\'s elder', user='the elders'), w('water', J, 'A', 'speaking is dry work', 'gifts', 'petition-1'), w('water-2', WJ, 'A', 'cups are dipped in this', 'water'), w('gifts-2', LB, 'A', 'gifts not to be looked at yet', 'gifts'), w('gifts-3', CR, 'A', 'a gift from the quarry', 'gifts'),
        w('oil', J, 'A', 'oil for the bowls', 'seal', 'records'), w('banner-3', CLOTH, 'A', 'the raft folk\'s banner'), w('banner-4', CLOTH, 'A', 'the carvers\' banner'), w('banner-5', CLOTH, 'A', 'the market\'s banner'), w('banner-6', CLOTH, 'A', 'the banner of those who drowned'),
        w('plume-1', FEATHER, 'A', 'over the door'), w('plume-2', FEATHER, 'A', 'for the first speaker'), w('star-1', STAR, 'A', 'a child\'s, and nobody dares take it down'), w('mat-1', RUG, 'petition-1', 'petitioners kneel first'), w('mat-2', RUG, 'elder-1', 'under the eldest\'s feet'), w('mat-3', RUG, 'elder-2', 'under the elders\' feet'),
        w('cloaks', PEG, 'A', 'cloaks are left by the door'), w('camp-jar', J, 'F', 'water, carried down', 'camp-basket', 'camp-chest'), w('camp-bed', 'bench', 'F', 'they take turns to sleep on it', user='the masons'), w('camp-crate', CR, 'F', 'finds, in straw', 'camp-chest', 'camp-tools'), w('camp-pegs', PEG, 'F', 'cloaks; it is cold down here'),
        w('camp-oil', WJ, 'F', 'lamp oil', 'camp-jar', 'camp-tools'), w('camp-wood', FW, 'F', 'for the brazier', 'camp-chest'),
        *(laid(f'left-{i}', f'plinth-{i}', 'offerings', 'the council', 'few', y) for i, y in ((1, 'fruit under the first lamp'), (2, 'a gem in a cup'), (3, 'a carved fish'), (4, 'a dish of meal'), (6, 'what the masons turned up: they put it back at night'), (7, 'a lamp left burning by somebody')))],
    GamMeeshHouse=[
        fit('wheel', (.42, .2), 'A', 'waits for its tyre', ('food', 'water')), w('charcoal', WB, 'A', 'forge charcoal', 'food', 'water'), w('wood', FW, 'A', 'for the oven', 'water', 'food'), w('oil-jar', J, 'A', 'quenching oil', 'food', 'water'), w('iron', CR, 'A', 'bar ends', 'food'),
        w('tongs', PEG, 'A', 'tongs, too hot to bring near a bed'), w('star', STAR, 'A', 'the smith laughs at it and leaves it up'), w('spice', SH, 'A', 'spice and salt', goods=g('kitchen', 'the household', 'full', 'herbs, salt and a knife')), w('fish', HB, 'table food', 'dried fish'), w('roots', MIRR, 'table food', 'strung roots'),
        w('mat-a', RUG, 'table ledge-1', 'sparks have been at it'), w('kin-mat', RUG, 'second-bed', 'by the bed'), w('loft-cloth', CLOTH, 'B', 'keeps the draught off'), w('loft-star', STAR, 'B', 'over the bed'), w('loft-pegs', PEG, 'B', 'clothes that never go near the forge'),
        w('loft-shelf', SH, 'B', 'the first things the smith made', goods=g('household', 'Gam-Meesh', 'some', 'a bent knife, a cup and a brooch')), w('loft-jar', WJ, 'B', 'water', 'clothes', 'loft-basket')],
    ElderEast=[
        fit('hangboards', (1.2, 2, 4), 'B A C', 'gifts of cloth, kept and never worn', high=1),
        fit('knots', (1.4, 12, 2.0, 1.0), 'A C B', 'each cord is a thing that was stolen; a red one was never found', high=1), w('wood', FW, 'A', 'for the hearth', 'jar', 'claims'), w('meal', LB, 'A', 'meal', 'jar', 'clothes'), w('claims-crate', CR, 'A C', 'what nobody has claimed', 'claims-basket', 'claims', 'scrolls'),
        w('cloth-c', CLOTH, 'C', 'behind the desk, for the look of it'), w('tray', TRAY, 'A', 'the bread tray'), w('mat-2', RUG, 'berth-2', 'by the bed'), w('robe', PEG, 'B C', 'the elder\'s robe'), w('herbs', EAR, 'table jar', 'for the pot'), w('oil', WJ, 'C B', 'lamp oil', 'papers', 'scrolls'),
        w('bed-shelf', SH, 'B', 'a cup and a comb', goods=g('household', 'the elder', 'some', 'a cup, a candle and a borrowed book')), w('fish', HB, 'jar table clothes', 'dried fish'), laid('callers', 'ledge-1', 'household', 'the household', 'few', 'cups for callers')],
    CarversHomes=[
        fit('hangboards', (.9, 2, 2), 'C B', 'their bedding and their good cloth', high=1), fit('cradle', (0,), 'A B C', 'empty since spring; nobody will move it', ('bed-1', 'bed-2')),
        fit('carving', ('serpent', .78, 1.5), 'A', 'ordered by the eastern house, and late', ('bench',)), fit('carving', ('tree', .7, 1.3), 'B A', 'the eastern household shows this one to buyers', ('chest-e', 'jar-e')), fit('templates', (1.4, 4), 'A', 'border patterns', high=1),
        w('blanks', CR, 'A', 'blanks', 'food-w', 'bench'), w('dust', WB, 'A', 'chips, swept up twice a day', 'bench', 'blanks'), w('water-w', J, 'A', 'water, for the stone and the pot', 'food-w'), w('shelf-w', SH, 'A', 'crocks and rasps together', goods=g('household', 'the western household', 'full', 'crocks, chisels and a book on carving')),
        w('roots-w', MIRR, 'table-w food-w', 'strung roots'), w('star-w', STAR, 'C', 'over the beds'), w('basket-w', LB, 'C A', 'clothes that need mending', 'chest-w'), w('cloth-w', CLOTH, 'C', 'the one good thing from the mother\'s house'), w('mat-w', RUG, 'berth-1', 'a mat after all, a worn one'),
        w('wood-e', FW, 'B', 'cut small and stacked straight', 'food-e', 'jar-e'), w('meal-e2', LB, 'B', 'white meal, for guests', 'food-e', 'jar-e'), w('shelf-e', SH, 'B', 'glazed bowls nobody uses', goods=g('household', 'the eastern household', 'full', 'glazed bowls and two figures')), w('tray-e', TRAY, 'B', 'a painted tray'),
        w('feather-e', FEATHER, 'B', 'from an elder, they say'), w('pegs-e', PEG, 'D B', 'more cloaks than people'), w('fish-e', HB, 'table-e food-e', 'smoked fish'), w('mat-e3', RUG, 'table-e chest-e', 'the good mat'), w('basket-e', LB, 'D', 'linen'), w('cloth-e2', CLOTH, 'D', 'the second good cloth'),
        w('bench-e', 'back bench', 'B', 'buyers are asked to sit', user='buyers'), w('jar-e2', WJ, 'D B', 'washing water', 'basket-e')],
    MarketHomes=[
        fit('loom', (1.45, 1.95), 'B', 'the cloth on the stall is made on this'), fit('loom', (1.2, 1.75, .3), 'B', 'the children are learning on the small one'), fit('trays', (1.1, .5, 3, 1.5), 'A W', 'fruit is dried for the stall', ('stock-1', 'chest-w')),
        w('greens', WB, 'A', 'greens, bought before light', 'stock-1', 'chest-w'), w('eggs', LB, 'A', 'eggs in straw', 'stock-2', 'chest-w'), w('water-w', WJ, 'A', 'pickles', 'stock-1', 'stock-2'), w('shelf-w', SH, 'A', 'spice for the stall', goods=g('for sale', 'the western family', 'full', 'herbs in twists of leaf')),
        w('star-w', STAR, 'A', 'over the bed'), w('mat-w', RUG, 'berth-1', 'by the bed'), w('eels', HB, 'table-w stock-1', 'smoked eel'), w('roots', MIRR, 'table-w stock-1 stock-2', 'strung roots'), w('herbs', EAR, 'stock-2 table-w', 'sold by the bunch'),
        w('dye-1', J, 'B', 'red dye', 'cloth-stock'), w('dye-2', WJ, 'B', 'blue dye', 'dye-1', 'cloth-stock'), w('cloth-2', CLOTH, 'B', 'last season\'s, marked down'), w('cloth-3', CLOTH, 'B', 'not for sale'), w('food-e', 'store barrel', 'B', 'meal', owner='the eastern family', contents='food', lock=0),
        w('pegs-e', PEG, 'B', 'small cloaks on low pegs'), w('mat-e2', RUG, 'berth-2', 'by the bed'), w('shelf-e', SH, 'B', 'bobbins and shears', goods=g('tools', 'the eastern family', 'full', 'cord, a knife and pegs')), w('yarn', WB, 'B', 'wound yarn', 'food-e', 'cloth-stock'),
        w('pitcher-2', WJ, 'W', 'the small pitcher', 'pitcher'), w('tray-well', TRAY, 'W', 'dries in the draught'), w('pegs-well', PEG, 'W', 'the wash'), w('seat-w3', 'stool', 'W', 'children are washed here', user='both houses'),
        fit('hangboards', (1.05, 2, 1), 'B', 'cloth for the stall, folded', high=1), fit('cradle', (1,), 'B', 'the youngest of the eastern house', ('children-east', 'bed-2'))],
    QuarryHouse=[
        fit('sledge', (1.5,), 'A B', 'tomorrow\'s first load, roped where the damp cannot split it'),
        fit('poles', (5, 2.4, .7), 'A', 'pry bars', ('boots', 'food')), w('coil-6', 'rope coil', 'A', 'hauling rope', 'rope', 'food', 'crew-chest'), w('wood', FW, 'A', 'the crew comes in wet', 'food', 'crew-chest'), w('dust', PEG, 'A', 'dust cloths'), w('meal', LB, 'A', 'roots', 'food', 'water'),
        w('helms', SH, 'A', 'lamps and wedges', goods=g('tools', 'the crew', 'full', 'lamps, wedges and a whistle')), w('star', STAR, 'A', 'for the two who did not come up'), w('tally', CLOTH, 'A', 'one stripe for each good week'), w('fish', HB, 'table food', 'dried fish'), w('roots', MIRR, 'table food', 'strung roots'), w('mat', RUG, 'crew-chest table', 'takes the grit off'),
        w('lunch', WB, 'A', 'tomorrow\'s bread', 'crew-chest', 'meal')],
    QuarryBunks=[w('rexu-box', 'small chest', 'A', 'things nobody asks Rexu about', owner='Rexu', contents='stock', lock=2, must=True), 
        fit('bales', (3, 5), 'A B', 'loads for the morning: the porters sleep beside what they carry'),
        w('coil-7', 'rope coil', 'A', 'lowering rope', 'ropes', 'loan', 'food'), fit('poles', (4, 2.4, .6), 'A', 'carrying poles', ('loan', 'bench')), fit('hideframe', (1.2, 1.7), 'A', 'a porter\'s own trade in the evenings'),
        w('wood', FW, 'A', 'for the pit', 'food', 'bench'), w('water', J, 'A', 'water', 'food', 'bench'), w('packs-1', LB, 'A', 'somebody\'s everything', 'bench', 'loan'), w('packs-2', CR, 'A', 'somebody\'s everything', 'packs-1', 'food'), w('packs-3', WB, 'A', 'somebody\'s everything', 'packs-2', 'food'),
        w('seat-1', 'stool', '@table', 'one of the two who eat at a time', user='the porters'), w('seat-2', 'stool', '@table', 'the other', user='the porters'), w('shelf', SH, 'A', 'cups on nails', goods=g('household', 'the porters', 'full', 'cups, a flute and a bottle')), w('star', STAR, 'A', 'someone was homesick'),
        w('cloth', CLOTH, 'A', 'the colours of three villages'), w('fish', HB, 'table food', 'hard fish'), w('roots', MIRR, 'food table', 'strung roots'), w('mat', RUG, 'spare-bed table', 'by the bed'), w('pegs-3', PEG, 'A', 'more wet cloaks'), w('straps', TRAY, 'A', 'padding for loads')],
    HuntersHouse=[
        fit('butt', (.46,), 'A', 'whoever wants to learn the bow shoots across the room at it'), w('frame', 'hide frame', 'A', 'this week\'s big skin'), fit('hideframe', (1.05, 1.5), 'A', 'a small one, for a child\'s coat'),
        w('horn', WB, 'A', 'horn and claw', 'skins', 'jar'), w('tallow', WJ, 'A', 'tallow', 'jar', 'salt'), w('wood', FW, 'A', 'for the fire', 'jar', 'salt'), w('brains', LB, 'A', 'bark for tanning', 'skins', 'salt'), w('traps', CR, 'A B', 'snares and stakes', 'jar', 'kit'),
        w('fish', HB, 'table jar', 'smoked meat'), w('roots', MIRR, 'table jar', 'strung roots'), w('trophy-2', FEATHER, 'A', 'the second best bird'), w('shelf', SH, 'A', 'crocks', goods=g('kitchen', 'the hunters', 'full', 'crocks and a salt box')), w('knives', PEG, 'A', 'belts and game bags'), w('tray', TRAY, 'A', 'the bread tray'),
        w('b-pegs', PEG, 'B', 'dry clothes'), w('b-star', STAR, 'B', 'over the beds'), w('b-shelf', SH, 'B', 'tufts, beads and bad carvings', goods=g('household', 'the hunters', 'some', 'claws, feathers and a bad carving')), w('b-basket', LB, 'B', 'clothes', 'kit'), w('mat-1', RUG, 'berth-1', 'by the bed'), w('mat-2', RUG, 'berth-2', 'by the bed')],
    ApothecaryStores=[
        fit('herbrack', (1.5, 1), 'A', 'this season\'s leaf and root'), fit('herbrack', (1.2, 2), 'A', 'bark and flower, slower to dry'), fit('gourds', (1.1, 7, 3), 'A', 'oils and syrups', high=1),
        fit('trays', (1.2, .55, 4, 1.7), 'A', 'roots and bark dry for a week', ('racks', 'stock')), fit('vat', (.38, .85, 1), 'A', 'resin settles for nine days under its lid', ('raw-1', 'racks')),
        w('raw-4', J, 'A', 'the last of the old load', 'bark', 'racks'), w('cloths', WB, 'A', 'straining cloths', 'bark', 'racks'), w('strings-3', EAR, 'raw-2 bark counter-1', 'dries in the draught'), w('strings-4', HB, 'racks bark stock', 'seed kept from mice'), w('measures', SH, 'A', 'measures', goods=g('tools', 'the herbalists', 'full', 'measures, stoppers and wax')),
        w('sieve-3', TRAY, 'A', 'the one with the hole'), w('mat', RUG, 'counter-1 door-1', 'resin sticks to bare feet'), w('star', STAR, 'A', 'keeps mould off')],
    CartStore=[
        fit('cart', (2.3, 1), 'A', 'the light cart, in from the wet', ('nails', 'feed-3', 'grease')), fit('bales', (3, 4), 'A', 'not yet loaded', ('feed-1', 'feed-3')), fit('planks', (1.0, 2.1, 6, 2), 'A', 'boards for mending beds of carts'),
        fit('wheel', (.55, .2), 'A', 'the spare: every cart on the road takes this size', ('nails', 'feed-3')), fit('wheel', (.55, .28, .52), 'A', 'waiting for a new plank'), w('coil-8', 'rope coil', 'A', 'load rope', 'rope', 'feed-3'), fit('poles', (4, 2.5, .6), 'A', 'two cart poles and two spares'),
        w('harness-3', PEG, 'A', 'the old set, for parts'), w('tools', SH, 'A', 'awls and wax', goods=g('tools', 'the caravan owners', 'full', 'knives, wax and cord')), w('sacks', LB, 'A', 'nose bags', 'feed-1', 'feed-3'), w('oil', J, 'A', 'lamp oil for the road', 'grease', 'feed-3'),
        w('hang-1', HB, 'tack feed-1', 'medicine for the beasts, out of their reach'), w('hang-2', MIRR, 'feed-1 feed-2 tack', 'fly weed')],
    CarversYard=[
        fit('carving', ('tree', .66, 1.3), 'A', 'half done: a buyer pays by watching it grow', ('blanks', 'stool')), fit('carving', ('serpent', .6, 1.15), 'A', 'borders by number', high=1),
        w('rasps', SH, 'A', 'rasps and wax', goods=g('tools', 'the carver family', 'full', 'chisels, wax and a mallet')), w('aprons', PEG, 'A', 'aprons'), w('mat', RUG, 'counter-1', 'dropped stone should not break'), w('small', HB, 'counter-1 blanks patterns', 'packing straw'), w('water', WJ, 'A', 'water, to lay the dust', 'dust', 'patterns')],
    FruitReturn=[
        *(fit('fruitbin', (w, k), 'store store_2 store_3 A', why, ('bin-1a', 'bin-2a', 'bin-3a', 'takings')) for w, k, why in ((1.1, 0, 'this week\'s, bruised ones already out'), (1.0, 1, 'green, to ripen in the dark'), (1.1, 2, 'the kind that travels'), (.9, 0, 'for the inn'))),
        fit('trays', (1.2, .5, 4, 1.7), 'A', 'fruit that will not last is dried'), fit('trays', (.95, .5, 3, 1.4), 'A', 'the second week\'s'),
        w('trays-3', TRAY, 'A', 'carrying trays'), w('trays-4', TRAY, 'A', 'carrying trays'), w('aprons', PEG, 'A', 'juice stains'), w('knives', SH, 'A', 'knives and tallies', goods=g('tools', 'the fruit seller', 'full', 'knives, a tally and stoppers')), w('bin-d', WB, 'A', 'for the pigs', 'takings', 'sorting'), w('crate-d', CR, 'A', 'packed for the quay', 'takings', 'sorting'),
        w('strung-4', EAR, 'sorting takings bin-3c', 'leaf against flies'), w('strung-5', HB, 'bin-1b bin-2b bin-3b', 'the dearest fruit'), w('star', STAR, 'A', 'against wasps'), w('stool', 'stool', '@sorting', 'for the long sorts', user='the fruit seller')],
    LowWatch=[
        fit('drum', (.36,), 'A', 'answers the drum up the hill'),
        w('wood', FW, 'A', 'the watch is cold and the quarter pays', 'water', 'seized'), w('food', 'store barrel', 'A', 'bread and hard fish', 'water', 'seized', owner='the watch', contents='food', lock=0), w('cloaks-2', PEG, 'A', 'belts and whistles'), w('shelf', SH, 'A', 'lamps and the horn', goods=g('tools', 'the watch', 'full', 'a lamp, a horn and a book on holding a shield')),
        w('orders', CLOTH, 'A', 'the marks of those not to be let in'), w('seized-2', CR, 'A', 'what nobody asked for back', 'seized'), w('mat-1', RUG, 'berth-1', 'by the bed'), w('mat-2', RUG, 'berth-2', 'by the bed'), w('fish', HB, 'table water', 'smoked fish'), w('own', LB, 'A', 'a spare set of clothes each', 'seized', 'water'),
        w('tray', TRAY, 'A', 'supper comes on this'), laid('taken', 'seized', 'papers', 'the watch', 'few', 'the list of what was taken')],
    HighWatch=[
        fit('sparpost', (1.72,), 'A', 'the captain teaches at it, and whoever comes may be taught', ('table',)), fit('drum', (.38,), 'A', 'one beat for a raft, two for a stranger, and it has never been beaten three times'),
        w('coil-9', 'rope coil', 'A', 'the rescue line, for the steps in rain', 'kit', 'pitcher-3'), fit('poles', (4, 2.4, .6), 'A', 'staves', ('kit',)),
        w('wood', FW, 'A', 'for the brazier', 'kit', 'pitcher-3'), w('food', 'store barrel', 'A', 'bread and hard fish', 'kit', 'pitcher-3', owner='the watch', contents='food', lock=0), w('meal', LB, 'A', 'roots', 'food', 'kit'), w('oil', WJ, 'A', 'lamp oil', 'kit', 'table'), w('dippers', TRAY, 'A', 'covers the tank in the dry months'),
        w('shelf', SH, 'A', 'dippers and cups', goods=g('household', 'the watch', 'full', 'dippers, cups and a horn')), w('star', STAR, 'A', 'the last watch made it'), w('straps', PEG, 'A', 'carrying straps'), w('tally', CLOTH, 'A', 'the rains, a stripe for each'), w('mat-1', RUG, 'berth-1', 'by the bed'), w('mat-2', RUG, 'berth-2', 'by the bed'),
        w('mat-t', RUG, 'table kit', 'the floor is always wet'), w('fish', HB, 'table food', 'smoked fish'), w('wait', 'bench', 'A', 'people wait their turn at the water', user='those who come for water'), w('basket', WB, 'A', 'lost cups', 'pitcher-3', 'kit')],
    Wheelwright=[fit('planks', (.8, 2.1, 5, 1), 'A', 'ash and swamp oak, seasoning'), w('apron', PEG, 'A', 'apron and cloak'),
        fit('wheel', (.55, .2), 'A', 'finished, and not paid for'), fit('wheel', (.42, .26, .46), 'A', 'a barrow wheel'), w('wood', FW, 'A', 'offcuts; the shop warms itself', 'spokes', 'glue'), w('planks', TRAY, 'A', 'the pattern for a hub'), w('shavings', WB, 'A', 'shavings, for lighting fires', 'glue', 'own'),
        w('augers', SH, 'A', 'augers by size', goods=g('tools', 'the wheelwright', 'full', 'augers and pegs')), w('mat', RUG, 'berth-2', 'by the bed'), w('supper', HB, 'ledge-1 own', 'supper, off the floor')],
    SmokeHouse=[
        w('frame', 'hide frame', 'A', 'scraped and drying'), fit('hideframe', (1.2, 1.75), 'A', 'scraped and drying'), w('coil-10', 'rope coil', 'A', 'hanging cord', 'cured', 'brine'), fit('vat', (.38, .85, 0), 'A', 'skins soak in bark water', ('brine', 'salt-2')), fit('vat', (.34, .75, 1), 'A', 'the second soak, stronger', ('salt-2', 'brine')),
        w('bark', LB, 'A', 'bark for the vats', 'brine', 'salt-2'), w('leaf', CR, 'A', 'leaf for wrapping', 'bundles', 'cured'), w('hooks', PEG, 'A', 'hooks and poles'), w('fish-1', MIRR, 'scraping bundles cured', 'river fish, split'), w('fish-2', HB, 'cured rest', 'done, and waiting to be fetched'), w('tray', TRAY, 'A', 'fish is laid out on it'),
        w('fuel-2', FW, 'A', 'dry wood, to start it', 'fuel'), w('stool', 'stool', 'A', 'the night watcher', 'cured', user='hide workers')],
)


# What fills a wall still blank, and a floor still bare, once the wishes are in: runs of goods along it. (kind, whose, why), taken in turn.
HANG = dict(
    SapSeller=(('for sale', 'the sap-seller', 'bundles of leaf and bark, hung where a buyer can smell them'), ('tools', 'the sap-seller', 'tapping knives, cups and hooks')),
    ElderWest=(('household', 'the household', 'baskets and a net bag'),), TreeMindersHall=(('household', 'Akeeta-Sul', 'baskets, gourds and a rain cloak'), ('tools', 'Akeeta-Sul', 'pruning hooks and binding cord')),
    ListeningRoom=(('household', 'the students', 'what dreamers left behind, hung so that they can find it'), ('clothes', 'dreamers', 'dry cloaks to sleep in')),
    DreamLodgings=(('clothes', 'guests', 'travelling clothes'), ('household', 'guests', 'packs, slings and a cradle basket')),
    MasonWest=(('tools', 'the mason', 'saws, lines and mallets'), ('tools', 'the mason', 'chisels by width, the oldest nearest the door'), ('clothes', 'the family', 'aprons white with dust')),
    MasonEast=(('tools', 'the rival mason', 'tools hung for show, all clean'), ('household', 'the rival family', 'baskets and a child\'s sling'), ('clothes', 'the rival family', 'clothes')),
    CookRow=(('kitchen', 'three households', 'pans, ladles and strainers'), ('kitchen', 'the first household', 'strung roots and a sieve')),
    CaravanHouse=(('clothes', 'the guards\' families', 'road cloaks'), ('tools', 'the owners', 'harness and lamp hooks'), ('household', 'the widow', 'baskets')),
    QuayHouse=(('kitchen', 'the innkeeper', 'jugs on hooks'), ('clothes', 'guests', 'wet cloaks'), ('household', 'guests', 'packs')), RaftStore=(('tools', 'the raft-master', 'hooks, blocks and line'), ('clothes', 'the raft-master', 'oiled coats')),
    Xanmeer=(('mat', 'the council', 'the mat of one of the eight quarters, hung where its people stand'), ('mat', 'the council', 'an old council mat, its colours gone'), ('household', 'the council', 'gifts to the council, hung where the giver can see them'), ('household', 'the council', 'baskets from each quarter'), ('clothes', 'petitioners', 'coats')),
    GamMeeshHouse=(('tools', 'Gam-Meesh', 'tongs and hammers'), ('clothes', 'the household', 'clothes')), ElderEast=(('household', 'the household', 'baskets and a net bag'),),
    CarversHomes=(('tools', 'the western household', 'rasps and saws'), ('household', 'the eastern household', 'baskets, more than they need'), ('clothes', 'the eastern household', 'clothes hung where they show')),
    MarketHomes=(('household', 'the eastern family', 'skeins of dyed thread and baskets'), ('for sale', 'the western family', 'strings of dried fruit'), ('clothes', 'the eastern family', 'clothes for the stall')),
    QuarryHouse=(('tools', 'the crew', 'picks, wedges and lamps'), ('clothes', 'the crew', 'wet clothes')), QuarryBunks=(('clothes', 'the porters', 'wet clothes'), ('tools', 'the porters', 'straps and hooks')),
    HuntersHouse=(('tools', 'the hunters', 'traps, line and skinning knives'), ('clothes', 'the hunters', 'hide coats')), ApothecaryStores=(('tools', 'the herbalists', 'sieves and funnels'),),
    CartStore=(('tools', 'the caravan owners', 'harness, hames and trace chains'),), CarversYard=(('tools', 'the carver family', 'mallets, saws and a square'),), FruitReturn=(('tools', 'the fruit seller', 'baskets, hooks and a picking bag'),),
    LowWatch=(('tools', 'the watch', 'staves, cord and lamps'), ('clothes', 'the watch', 'rain cloaks')), HighWatch=(('tools', 'the watch', 'line, hooks and lamps'), ('clothes', 'the watch', 'rain cloaks')),
    Wheelwright=(('tools', 'the wheelwright', 'saws, felloe patterns and a drawknife'),), SmokeHouse=(('tools', 'hide workers', 'knives, a tusk scraper and cord'), ('for sale', 'the hunters', 'cured skins, rolled')))
FLOOR = {'*': (('stores', 'jars, sacks and baskets'), ('household', 'baskets and folded things'), ('stores', 'sacks and jars')), 'MasonWest': (('tools', 'blocks marked for the next job, and wedges'), ('stores', 'lime, sand and pegs'), ('household', 'baskets')),
         'Xanmeer': (('household', 'gifts of the quarters, on the floor before the wall'), ('stores', 'oil and lamp wick'), ('household', 'baskets of offerings')), 'SmokeHouse': (('stores', 'salt, bark and brine'), ('fuel', 'green wood')), 'QuarryHouse': (('tools', 'picks and wedges'), ('stores', 'sacks and jars')),
         'CartStore': (('tools', 'wheel parts and chain'), ('stores', 'feed')), 'HuntersHouse': (('stores', 'salt and tallow'), ('fuel', 'wood')), 'CookRow': (('kitchen', 'roots, pans and jars'), ('fuel', 'wood'))}
BARE = {'TreeMindersHall': (('C', 'w', 'the screen with the corded tree is this wall, and nothing hangs across the tree'), ('A', 'w', 'the screen with the corded tree is this wall')), 'CarversYard': (('A', 'w', 'its stone shelf and lamp are built into it'),), 'Xanmeer': (('A', 'n', 'windows under the painted band; the stretch between two quarters\' mats is left so that neither claims it'), ('A', 's', 'windows under the painted band; the petitioners wait here and the wall is kept clear for them'), ('F', 's', 'the oldest masonry in the city, and nobody would drive a peg into it'), ('F', 'e', 'the oldest masonry in the city'), ('I', '', 'nobody has touched it, and it should look so'), ('M', '', 'the masons\' cut: raw rock and dust'), ('B', '', 'the sunken floor has steps, not walls'))}


# ---- the finder


# One more working part of the same life for a room that stood barer than Skyrim's of its kind (full.py counts it). Found a place in the room as it is:
# `dress.py --also Room` moves nothing that stands there. A piece written "a|b" is the first of them that fits.
ALSO = dict(
    Xanmeer=[
        w('oath-urn', 'great urn', 'zone:A', 'oil given by the raft folk, a jar from each family', user='the council'), w('oath-urn-2', 'painted urn', 'zone:A', 'ash of old records', user='the council'),
        w('petition', 'saxhleel back bench', 'zone:A', 'whoever has a case waits here to be called', user='petitioners'), w('scribe-desk', 'desk|work table', 'zone:A', 'what is agreed is written down here', user='the council', goods=g('papers', 'the council', 'full', 'scrolls, ink and an open record')),
        w('scribe-chair', 'saxhleel chair|stool', '@scribe-desk', 'whoever writes sits to it', user='the council'), w('cases', 'saxhleel bookcase|saxhleel mid shelf', 'zone:A', 'judgements by year', user='the council', goods=g('papers', 'the council', 'full', 'bound judgements and rolled claims'))],
    LowWatch=[w('spears', 'weapon rack', 'zone:A', 'both watchmen reach their arms from bed', 'seized', 'table', user='the watch')],
    GamMeeshHouse=[w('loft-shelf', 'wall shelf', 'zone:B', 'what the two of them read and mend by the lamp', 'clothes', goods=g('household', 'kin', 'full', 'cups, a book and a flute')),
        w('loft-pegs', 'cloak pegs', 'zone:B', 'clothes for the forge and clothes for the street', 'clothes')],
    FruitReturn=[w('scale', 'crate', 'zone:A', 'what was packed today', 'takings', owner='the fruit seller', contents='food', lock=0)],
    HighWatch=[w('spears', 'weapon rack', 'zone:A', 'the watch takes its arms from here at the bell', 'kit', user='the watch')],
    CaravanHouse=[w('food', 'store barrel', 'zone:A', 'meal for the families', 'wood', owner='the owners', contents='food', lock=0), w('goods-5', 'tall jar', 'zone:A', 'oil for the next journey', 'ledgers', 'food'),
        w('mat-desk', 'rush rug', 'ledger-desk counter-1', 'guards come in with the road on their feet')],
    HuntersHouse=[
        w('block', 'chopping block', 'zone:A', 'joints are cut on this, by the drain', user='the hunters'),
        w('catch', 'fish basket|wicker basket', 'zone:A', 'the day\'s fish, still wet', 'food', 'block', owner='the hunters', contents='food', lock=0),
        w('arrow-chest', 'saxhleel log chest|small chest', 'zone:A zone:B', 'shafts, feathers and glue', owner='the hunters', contents='stock', lock=0),
        w('long-table', 'saxhleel square table|round table', 'zone:A', 'all three eat here and share out the day\'s kill', 'kit', user='the hunters', goods=g('kitchen', 'the hunters', 'some', 'roast fowl, a jug and three bowls')),
        w('long-1', 'stool', '@long-table', 'one each', user='the hunters'), w('long-2', 'stool', '@long-table', 'one each', user='the hunters'),
        w('furs', 'saxhleel low sideboard', 'zone:A zone:B', 'wraps and boots for wet nights', owner='the hunters', contents='household', lock=0)],
    SmokeHouse=[
        w('gutting', 'chopping block', 'zone:A', 'fish are headed and gutted on this', 'brine', 'salt', user='hide workers'),
        w('landed', 'fish basket|wicker basket', 'zone:A', 'fish as they came off the raft', 'gutting', owner='the hunters', contents='food', lock=0),
        w('orders', 'saxhleel log chest', 'zone:A', 'cured skins, folded and paid for', owner='the hunters', contents='stock', lock=1),
        w('wait', 'saxhleel back bench|back bench', 'zone:A', 'whoever brings a skin waits here for its price', user='sellers of skins'),
        w('split', 'long table|work table', 'zone:A', 'river fish are split here before they are smoked', 'salt-2', user='hide workers', goods=g('kitchen', 'the hunters', 'full', 'fish, knives and a bowl of salt')),
        w('pack', 'work table|small table', 'zone:A', 'smoked fish and folded skins are packed here for the raft', 'cured', user='the hunters', goods=g('for sale', 'the hunters', 'full', 'smoked fish in leaf, meat and cord'))],
    ApothecaryStores=[
        w('sacks', 'crate', 'zone:A', 'dry bark by the crate, off the wet floor', 'cloths', 'racks', owner='the herbalists', contents='ingredient', lock=0),
        w('pound', 'work table|small table', 'zone:A', 'bark is pounded here to thicken the resin', 'bark', user='the herbalists', goods=g('tools', 'the herbalists', 'full', 'a mortar, bark and a scoop')),
        w('empties', 'saxhleel mid shelf|open shelf', 'zone:A', 'washed jars, sorted by size', user='the herbalists', goods=g('household', 'the herbalists', 'full', 'empty jars'))],
    CarversHomes=[
        w('spun', 'cloth rack', 'zone:D zone:B', 'their wet things, turned to the oven', user='the eastern household'),
        w('elder-chair', 'wicker armchair|woven chair', 'zone:D zone:B', 'a soft seat, turned to the carving', user='the eastern household'),
        w('log-w', 'saxhleel log chest|small chest', 'zone:A zone:C', 'work clothes and leather aprons', owner='the western household', contents='household', lock=0),
        w('meal-sack', 'sack|tied sack', 'zone:A', 'root flour', 'food-w', owner='the western household', contents='food', lock=0),
        w('robes-w', 'saxhleel low sideboard|household chest', 'zone:C zone:A', 'bedding and winter wraps', owner='the western household', contents='household', lock=0),
        w('dresser-e', 'saxhleel wardrobe|saxhleel low sideboard', 'zone:D zone:B', 'more clothes than the neighbours own', owner='the eastern household', contents='household', lock=1)],
    MasonWest=[
        w('block-w', 'chopping block', 'zone:A', 'wedges are split on this', 'wedges', user='the apprentice'),
        w('mallets', 'saxhleel log chest', 'zone:A', 'mallets, wet cloths and old gloves', owner='the mason', contents='stock', lock=0),
        w('drying', 'cloth rack', 'zone:C', 'dusty clothes, washed and hung by the oven', user='the family'),
        w('old-chair', 'wicker armchair|woven chair', 'zone:C zone:D', 'he rests his back here after the bench', user='the mason'),
        w('apprentice', 'work table|small table', 'zone:A', 'the apprentice cuts practice marks here', user='the apprentice', goods=g('tools', 'the mason', 'some', 'a practice stone, a chisel and a mallet')), w('apprentice-seat', 'stool', '@apprentice', 'the apprentice sits to it', user='the apprentice'),
        w('seam', 'saxhleel low sideboard', 'zone:A', 'flat drawers of drawings, one for each bed of the quarry', owner='the mason', contents='stock', lock=1),
        w('samples', 'long shelf|open shelf', 'zone:A', 'thin slabs, sorted by the bed they were cut from', user='the mason', goods=g('tools', 'the mason', 'full', 'sample stones, line and pegs'))])


def shape(p, high):
    """One of our own fittings as the furnishing check reads a piece: its outline, its height, and that its back is at +y."""
    q = np.concatenate([np.reshape([t[0] for t in v], (-1, 3)) for v in p.tri.values()])
    lo, hi = q.min(0), q.max(0)
    box = [[lo[0], lo[1]], [hi[0], lo[1]], [hi[0], hi[1]], [lo[0], hi[1]]]
    return dict(form='built', kind='hung' if high else 'store', suits='', size=(hi - lo).tolist(), middle=((lo + hi) / 2)[:2].tolist(), front='-y', tops=[],
                layers=[dict(z=[0., float(hi[2] - lo[2])], outlines=[box])]), float(lo[2])


def zone(k):
    return k if ':' in k else f'zone:{k}'


def spots(q, kind, room):
    """Every `put` worth trying for a wish."""
    if kind == 'over':
        return [dict(over=o, where=[u, v]) for o in q['zones'] for u, v in ((.5, .5), (.15, .5), (.85, .5), (.5, .15), (.5, .85), (.3, .3), (.7, .7))]
    if kind == 'rug':
        return [dict(at=o, side=s, gap=gap) for o in q['zones'] for s in ('front', 'back') for gap in (.02, .12, .3)]
    if q['zones'][0][0] == '@':
        return [dict(at=q['zones'][0][1:], side=s) for s in ('front', 'left', 'right', 'back')]
    key = 'hung' if kind == 'hung' else 'against'
    high = dict(height=q['height']) if kind == 'hung' else {}
    out = []
    if kind != 'hung':
        for n in q['near']:
            row = room.things[n].row['put'] if n in room.things else {}
            side = row.get('against') or row.get('back') or (row.get('corner') or ' ')[0]
            if side in ('n', 'e', 's', 'w') and 'in' in row:
                out += [{key: side, 'in': row['in'], 'beside': n, 'to': s} for s in ('right', 'left')]
    return out + [{key: d, 'in': zone(z), 'along': a, **high} for z in q['zones'] for d in 'nesw' for a in ALONG]


def dress(name, more=False, also=False):
    """(name, its fittings and rows, what found no place, seconds). more: keep what the room has and only fill the walls and floors still bare. also: keep it and add ALSO."""
    from interior import export, furnish as F, needs, rooms
    from interior.fittings import MAKERS
    t0, C = time.time(), F.C
    r = rooms.build(name, more or also)
    body, T, old = F.whole(name) if more or also else F.base(name), C.table(), []
    more = more or also
    wishes = [q for q in ALSO[name] if q['id'] not in {t['id'] for t in body['things']}] if also else [] if more else WISHES[name]
    P, rows, fits, lost, tried, misses = dict(T['pieces']), body['things'], [], [], {}, 0

    JOURNAL.mkdir(parents=True, exist_ok=True)
    log, known = JOURNAL / f'{name}.jsonl', {}
    for line in log.read_text().splitlines() if log.exists() else ():
        try:
            q = json.loads(line)
            known[q['key']] = q
        except ValueError:                              # the line it was stopped in
            pass
    code = b''.join((ROOT / 'kits/core/furnish' / f).read_bytes() for f in ('put.py', 'check.py', 'table.json'))

    def ready():
        rec = export.record(name, r, [], {})
        needs.mark(name, rec)
        solid = [(c, s, R) for c, s, R in F.boxes(r)]
        dr = F.drawn(r)
        plain = {k: v for k, v in rec.items() if k != 'refs'}
        mark = hashlib.sha1(code + json.dumps(plain, sort_keys=True, default=str).encode() + np.round(np.asarray(dr, float), 3).tobytes()).hexdigest()
        return rec, solid, mark, Drawn(dr, solid)
    rec, solid, mark, world = ready()
    body['left_free'] = F.spared(name, rec, body)
    every = lambda more, full=True: C.check(rec, dict(body, things=[*json.loads(json.dumps(rows)), *more]), solid, pieces=dict(T, pieces=P), drawn=world, full=full)
    faults = lambda more: every(more, False)[0]

    def find(q, row, piece, only=None):
        ask = json.dumps([mark, rows, {k: v for k, v in q.items() if k != 'why'}, {k: v for k, v in row.items() if k != 'why'}, piece['size'], fits], sort_keys=True, default=str)
        key = hashlib.sha1(ask.encode()).hexdigest()
        if key not in known:
            k, pose = search(q, row, piece, only)
            known[key] = dict(key=key, put=k and k['put'], pose=pose)
            with open(log, 'a') as f:
                f.write(json.dumps(known[key]) + '\n')
        got = known[key]
        return (dict(row, put=got['put']), got['pose']) if got['put'] else (None, None)

    def search(q, row, piece, only=None):
        room, _ = lay(rec, [k for k in rows if k.get('put')], world, P)
        L = {i: C.Laid(t) for i, t in room.things.items()}
        kind = piece['kind']
        bare, got = {(z, d) for z, d, *_ in C.blank(rec, room)}, []
        for n, put in enumerate(spots(q, kind, room)):
            if only and not only(put):
                continue
            k = dict(row, put=put)
            try:
                t = room.put(k)
            except (Unput, KeyError, ValueError):
                continue
            finally:
                room.things.pop(row['id'], None)
            if 'in' in put:                             # an open side looks through to the next part's wall: that is not this part's
                c, h = room.spot(put['in'])
                if (np.abs(np.array(t.middle()) - c[:2]) > h + .25).any():
                    continue
            me = C.Laid(t)
            if any(o.flat == me.flat and me.crosses(o) > C.SKIN for o in L.values()):
                continue
            c = np.array([*t.middle(), t.pose[2] + piece['size'][2] / 2])
            others = [np.linalg.norm(c - [*o.t.middle(), (o.lo + o.hi) / 2]) for i, o in L.items() if (o.t.piece['kind'] in ('hung', 'over')) == (kind in ('hung', 'over'))]
            d = min(others, default=3.)
            blank = 6 if kind == 'hung' and (put.get('in'), put.get('hung')) in bare else 0
            got.append((-min(d, 2.5) - blank if kind in ('hung', 'over') else n if 'beside' in put or 'at' in put else 100 + min(d, 4.), n, k, t.pose))
        for *_, k, pose in sorted(got, key=lambda v: v[:2])[:24]:
            if not faults([json.loads(json.dumps(k))]):
                return k, pose
        return None, None

    for i, q in enumerate(k for k in wishes if 'fit' in k):      # what is built in first: the rest goes round it
        p = MAKERS[q['fit']](*q['args'])
        P['built'], foot = shape(p, q['high'])
        q['height'] = foot + P['built']['size'][2] / 2
        k, pose = find(q, dict(id='built', piece='built', role='dressing', why=q['why']), P['built'])
        if k is None:
            lost.append(q['fit'])
            continue
        x, y, z, a = pose
        spot = [q['fit'], q['args'], round(x, 3), round(y, 3), round(z - foot, 3), round(a, 4)]
        fits.append(dict(fit=spot, why=q['why']))
        rooms.stand(r, spot)
        rec, solid, mark, world = ready()
        if faults([]) or [w for w in rec['faults'] if w not in old]:    # the drawn piece, not its outline, has the last word
            lost.append(f"{q['fit']}: {(faults([]) or rec['faults'])[0]}")
            r.items.pop()
            fits.pop()
            rec, solid, mark, world = ready()
    for q in (k for k in wishes if 'piece' in k):
        for q in ({**q, 'piece': one} for one in q['piece'].split('|')):
            piece = P[q['piece']]
            kind = piece['kind']
            q.setdefault('height', HEIGHT.get(q['piece']))
            role = {'seat': 'seat', 'table': 'table', 'container': 'container'}.get(kind, 'store' if kind in ('store', 'shelf') or q['piece'] == SH else 'dressing')
            row = dict(id=q['id'], piece=q['piece'], role=role, put=None, why=q['why'], **{k: q[k] for k in ('user', 'owner', 'contents', 'lock') if k in q})
            k, _ = find(q, row, piece)
            if k:
                break
        if k is None:
            lost.append(q['id'])
            continue
        rows.append(k)
        if 'goods' in q:
            rows.append(goods_row(f"{q['id']}-goods", q['id'], q['goods']))
    n = len(F.base(name)['things'])
    parts = {t['id'] for t in rows} | {u.get('id') for u in rec['reserves']}
    for q in (k for k in wishes if 'on' in k):
        rows.append(goods_row(q['id'], q['on'], q)) if q['on'] in parts else lost.append(q['id'])
    kinds = {}
    for f in fits:                                      # what lies on the drying trays
        kinds[f['fit'][0]] = kinds.get(f['fit'][0], 0) + 1
    if more:
        fits = json.loads(OUT.read_text())[name]['fits']
    for i in range(0 if more else sum(u.get('id', '').startswith('dryer-') for u in rec['reserves'])):
        rows.append(goods_row(f'drying-{i + 1}', f'dryer-{i + 1}', DRYING.get(name, DRYING['*'])))
    past = len([t for t in rows if t['id'].startswith(('wall-', 'floor-'))]) + 1
    for i in range(past, past + 40):                                 # walls still blank, then floors still bare
        fl, room = every([])
        walls = [(z, d) for z, d, *_ in C.blank(rec, room) if (z, d) not in free(body) and z not in {q.get('at') for q in body['left_free'] if not q.get('wall')}]
        thin = any('it is bare' in f[1] for f in fl)
        if not walls and not thin:
            break
        walls = [w for w in walls if tried.get(w, 0) < 3]
        if walls:
            z, d = walls[0]
            tried[z, d] = tried.get((z, d), 0) + 1
            kind, who, why = HANG[name][i % len(HANG[name])]
            q, wide = dict(zones=[z], near=(), height=1.7), (1.3, .8, .7)[tried[z, d] - 1]
            row = dict(id=f'wall-{i}', role='goods', put=dict(hung=d), wide=wide, goods=kind, owner=who, amount='some', why=why)
            if kind == 'mat':                           # a great wall takes a great mat, not a peg rail
                row = dict(id=f'wall-{i}', piece='woven panel', role='dressing', put=dict(hung=d), why=why)
            only = lambda put: put.get('hung') == d and put.get('in') == z
        elif thin and misses < 5:
            kind, why = FLOOR.get(name, FLOOR['*'])[i % len(FLOOR.get(name, FLOOR['*']))]
            q = dict(zones=sorted({k for k in room.parts if k.startswith('zone:')} - {q['at'] for q in body['left_free']}), near=())
            row = dict(id=f'floor-{i}', role='goods', put=dict(against='n'), wide=(1.5, 1.0, .7)[min(misses, 2)], goods=kind, owner=HANG[name][0][1], amount='some', why=why)
            only = None
            if not q['zones']:                          # every part of it is kept open, and says why
                break
        else:
            break
        k, _ = find(q, row, P[row['piece']] if 'piece' in row else goods_run(row), only)
        if k is None:
            misses += 1
        else:
            rows.append(k)
    left = [f'{a}: {b[:60]}' for a, b in every([])[0]]
    return name, dict(fits=fits, things=rows[n:]), lost + left, round(time.time() - t0)


def free(body):
    return {(q.get('at'), q['wall']) for q in body['left_free'] if q.get('wall')}


DRYING = {'ApothecaryStores': g('tools', 'the herbalists', 'full', 'roots, bark and flower heads drying'), 'FruitReturn': g('kitchen', 'the fruit seller', 'full', 'sliced fruit drying'), '*': g('kitchen', 'the western family', 'full', 'sliced fruit drying')}


def goods_row(id, on, q):
    return dict(id=id, role='goods', put={'on': on}, goods=q['kind'], owner=q['owner'], amount=q['amount'], why=q['why'])


def main(names):
    from interior import rooms                          # noqa: F401
    more = '--more' in names
    also = '--also' in names
    names = [n for n in names if n[:2] != '--'] or list(ALSO if also else WISHES)
    names.sort(key=lambda n: BIG.index(n) if n in BIG else 9)
    broken = []
    with ProcessPoolExecutor(4) as ex:
        for job in as_completed([ex.submit(dress, n, more, also) for n in names]):      # each room is kept the moment it is done
            if job.exception():                         # the others are still worth having
                broken.append(job.exception())
                continue
            name, got, lost, s = job.result()
            have = json.loads(OUT.read_text()) if OUT.exists() else {}      # read again: a hand may have edited another room since
            have[name] = got
            print(f"{name:17} {len(got['fits'])} fittings, {len(got['things'])} rows, {s} s; no place for: {', '.join(lost) or 'nothing'}", flush=True)
            text = ',\n'.join(f'"{k}": {{"fits": [\n' + ',\n'.join('  ' + json.dumps(q) for q in v['fits']) + '\n ], "things": [\n' + ',\n'.join('  ' + json.dumps(q) for q in v['things']) + '\n ]}' for k, v in sorted(have.items()))
            OUT.write_text('{' + text + '}\n')
    if broken:
        raise broken[0]


if __name__ == '__main__':
    from interior import dress as D
    D.main(sys.argv[1:])

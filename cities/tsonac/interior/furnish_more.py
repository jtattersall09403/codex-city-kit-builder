"""The furniture of every room but the Sap-Seller and the elder's house, written by what each piece stands by (furnish.py holds the words used here).
"""
from .furnish import goods, t

BED, RUG, STOOL, CHEST, BARREL = 'sleeping pallet', 'rush rug', 'stool', 'household chest', 'store barrel'


def bed(n, who, why, **k):
    return t(f'bed-{n}', BED, 'bed', {'fills': f'berth-{n}' if isinstance(n, int) else n}, why, user=who, must=True, **k)


def on(id, piece, wall, zone, along, why, role='store', **k):
    """Stands against a wall."""
    return t(id, piece, role, {'against': wall, 'in': f'zone:{zone}' if len(zone) == 1 else zone, 'along': along}, why, **k)


def hung(id, piece, wall, zone, along, height, why, role='dressing', **k):
    return t(id, piece, role, {'hung': wall, 'in': f'zone:{zone}', 'along': along, 'height': height}, why, **k)


def by(id, piece, other, to, why, wall, zone, role='store', **k):
    """Stands beside another piece on the same wall."""
    return t(id, piece, role, {'against': wall, 'in': f'zone:{zone}', 'beside': other, 'to': to}, why, **k)


def seat(id, table, side, who, why='one each', piece=STOOL, **k):
    return t(id, piece, 'seat', {'at': table, 'side': side, **k}, why, user=who, must=True)


def over(id, piece, top, where, why):
    return t(id, piece, 'dressing', {'over': top, 'where': where}, why)


def free(id, at, why):
    return dict(id=id, at=at, why=why)


def apothecary_stores():
    """The herbalists' wet work. Raw resin comes in on the west side, drains on the long board and leaves in jars on the east. Nobody
    lives here, so there is one stool, no bed, and everything that hangs is drying."""
    me = 'the herbalists'
    return dict(things=[
        t('raw-1', 'tall jar', 'store', {'corner': 'nw', 'in': 'zone:A', 'back': 'n'}, 'raw resin, straight off the raft'),
        by('raw-2', 'tall jar', 'raw-1', 'right', 'the second jar of the load', 'n', 'A'),
        by('raw-3', 'wide jar', 'raw-2', 'right', 'the dregs, kept for lamp pitch', 'n', 'A'),
        by('bark', 'lidded basket', 'raw-3', 'right', 'bark to thicken it', 'n', 'A'),
        on('racks', 'open shelf', 'e', 'A', .52, 'thrown jars dry here before they are filled', user=me, serves=['apothecary'], must=True),
        on('stock', CHEST, 'e', 'A', .02, 'the costly gums, locked', 'container', owner=me, contents='stock', lock=1, must=True),
        t('bench-seat', STOOL, 'seat', {'against': 'w', 'in': 'zone:A', 'along': .45}, 'draining is slow and somebody watches it', user=me, must=True),
        hung('sieve-1', 'flat basket', 'n', 'A', .62, 1.7, 'the coarse sieve'), t('sieve-2', 'flat basket', 'dressing', {'hung': 'n', 'in': 'zone:A', 'along': .5, 'height': 1.7}, 'the fine sieve'), 
        hung('aprons', 'cloak pegs', 's', 'A', .5, 1.55, 'resin never washes out, so aprons stay here'),
        over('strings-1', 'drying frost mirriam', 'counter-1', [.08, .5], 'dries over the board, clear of the hands'),
        over('strings-2', 'drying elves ear', 'counter-1', [.92, .5], 'dries over the board, clear of the hands'),
        goods('draining', 'counter-1', 'tools', me, 'full', 'ladles, bowls, knives and bark'), goods('jars', 'racks', 'household', me, 'full', 'empty jars and a book on potions'),
        goods('ready', 'shelf-1', 'for sale', me, 'full', 'filled jars waiting to go up to the shop')],
        left_free=[free('board-side', 'draining-board', 'two people carry a full jar between them here')])


def cart_store():
    """The carters' tack room. Heavy things stand where a cart can back to the door and harness hangs at arm's reach; the middle stays
    bare because a wheel is rolled through it."""
    me = 'the caravan owners'
    return dict(things=[
        on('tack', CHEST, 'n', 'A', .55, 'the good harness, locked', 'container', owner=me, contents='stock', lock=1, serves=['caravan'], must=True),
        by('grease', 'wide jar', 'tack', 'left', 'axle grease', 'n', 'A'), by('nails', 'crate', 'tack', 'right', 'nails and linch pins', 'n', 'A'),
        by('rope', 'wide basket', 'nails', 'right', 'coiled rope', 'n', 'A'),
        on('spares', 'long shelf', 'w', 'A', .5, 'spare straps, buckles and blocks', user='carters', must=True),
        t('feed-1', BARREL, 'store', {'corner': 'se', 'in': 'zone:A', 'back': 'e'}, 'feed for the draught beasts'), by('feed-2', BARREL, 'feed-1', 'left', 'more of the same', 'e', 'A'),
        by('feed-3', 'lidded basket', 'feed-2', 'left', 'salt for the beasts', 'e', 'A'),
        hung('harness-1', 'cloak pegs', 'n', 'A', .12, 1.6, 'harness in daily use'), hung('harness-2', 'cloak pegs', 's', 'A', .5, 1.6, 'the wet weather set'),
        t('stool', STOOL, 'seat', {'against': 'n', 'in': 'zone:A', 'along': .28}, 'straps are mended sitting under the lamp', user='carters', must=True),
        goods('straps', 'spares', 'tools', me, 'full', 'straps, rope and a hammer'), goods('on-tack', 'tack', 'tools', me, 'few', 'the strap being mended')],
        left_free=[free('floor', 'clear-floor', 'a wheel is rolled and a pole turned round here')])


def carvers_yard():
    """The carvers' lockable bay. Finished work is on the stone counter where the light falls, the blanks are on the floor, and there is
    just room for a buyer to stand back and look."""
    me = 'the carver family'
    return dict(things=[
        t('strongbox', CHEST, 'container', {'against': 'e', 'in': 'zone:A', 'along': .05}, 'the takings and the best pieces', owner=me, contents='stock', lock=2, serves=['stone-landing'], must=True),
        on('blanks', 'crate', 'n', 'A', .3, 'roughed out blanks'), by('dust', 'wide basket', 'blanks', 'right', 'chippings, sold for paths', 'n', 'A'),
        on('patterns', 'open shelf', 'e', 'A', .4, 'finished figures by size', user=me, serves=['general-trade'], must=True),
        hung('sample', 'woven panel', 'n', 'A', .72, 1.45, 'the pattern most buyers ask for'),
        t('stool', STOOL, 'seat', {'against': 'w', 'in': 'zone:A', 'along': .5}, 'a price takes time', user='customers', must=True),
        goods('figures', 'patterns', 'for sale', me, 'full', 'small carved figures and bowls'), goods('on-show', 'counter-1', 'for sale', me, 'some', 'carved figures, and the chisels they were cut with'),
        goods('chisels', 'shelf-1', 'tools', me, 'full', 'chisels, mallets and half cut figures put up for the night')],
        left_free=[free('floor', 'clear-floor', 'two people stand here with a carving between them')])


def fruit_return():
    """The fruit seller's cool store. Each bin holds one kind so that rot in one does not reach the next, soft fruit is on the slab where
    it is looked at first, and the sorting is done standing by the door."""
    me = 'the fruit seller'
    rows = []
    for i, (zone, a, b, c) in enumerate((('store', 'tall jar', 'wide jar', 'lidded basket'), ('store 2', 'crate', 'wide basket', 'crate'), ('store 3', BARREL, 'wide jar', 'wide basket')), 1):
        why = ('pickled fruit', 'hard fruit in straw', 'juice laid down to turn')[i - 1]
        rows += [t(f'bin-{i}a', a, 'store', {'against': 's', 'in': zone, 'along': .12}, why), t(f'bin-{i}b', b, 'store', {'against': 's', 'in': zone, 'beside': f'bin-{i}a', 'to': 'right'}, why),
                 t(f'bin-{i}c', c, 'store', {'against': 's', 'in': zone, 'beside': f'bin-{i}b', 'to': 'right'}, why)]
    return dict(things=[*rows,
        on('sorting', 'small table', 'w', 'A', .3, 'sorted here into sell, dry and throw away', 'table', user=me, serves=['market'], must=True),
        on('takings', CHEST, 'e', 'A', .9, 'scales, cloths and the day\'s money', 'container', owner=me, contents='stock', lock=1),
        hung('trays-2', 'flat basket', 'n', 'A', .05, 1.7, 'carrying trays'),
        over('strung-1', 'drying frost mirriam', 'ledge-1', [.15, .5], 'strung fruit drying in the draught'), over('strung-2', 'hanging basket', 'ledge-1', [.5, .5], 'eggs and soft berries, away from rats'),
        over('strung-3', 'drying frost mirriam', 'ledge-1', [.85, .5], 'strung fruit drying in the draught'),
        goods('soft', 'ledge-1', 'for sale', me, 'full', 'soft fruit, to be sold today'), goods('sorted', 'sorting', 'for sale', me, 'full', 'fruit, half sorted')],
        left_free=[free('sluice', 'sorting-floor', 'the floor is washed down here every dusk')])


def low_watch():
    """The Thorn gate's watch. The table is by the gate lamp with both stools able to see the door, and each of the two keeps their own
    things at the foot of their own bed."""
    me = 'the watch'
    return dict(things=[
        bed(1, 'the gate watch', 'by the lamp, first out of the door'), bed(2, 'the cistern watch', 'by the cistern they answer for', serves=['watch-beds']),
        t('table', 'small table', 'table', {'against': 's', 'in': 'zone:A', 'along': .42}, 'dice, bread and the gate book', user=me, serves=['thorn-gate'], must=True),
        seat('seat-1', 'table', 'left', 'the gate watch'), seat('seat-2', 'table', 'front', 'the cistern watch'),
        on('seized', CHEST, 'e', 'A', .5, 'what was taken at the gate', 'container', owner=me, contents='stock', lock=2, must=True),
        t('water', 'wide jar', 'store', {'corner': 'ne', 'in': 'zone:A', 'back': 'e'}, 'drinking water'),
        hung('cloaks', 'cloak pegs', 'w', 'A', .08, 1.55, 'wet cloaks, near no bed'), hung('sign', 'woven star', 'w', 'A', .85, 1.75, 'nailed up by somebody\'s mother'),
        
        goods('game', 'table', 'household', me, 'some', 'cups, cards and the gate book')],
        left_free=[free('rack', 'spears', 'its arms are fixed on it'), free('gate-side', 'guard', 'whoever is stopped at the gate stands here')])


def high_watch():
    """The west watch's shelter. The cistern takes the middle, so the two watchers live along the dry walls: a table by the door, jars for
    whoever comes for water, and the beds as far from the drip as they go."""
    me = 'the watch'
    return dict(things=[
        bed(1, 'a watcher', 'under the west window'), bed(2, 'a watcher', 'in the corner, out of the draught', serves=['watch-beds']),
        on('table', 'small table', 's', 'A', .30, 'stands where the door and the hill are both seen', 'table', user=me, serves=['west-gate'], must=True),
        seat('seat-1', 'table', 'left', me), seat('seat-2', 'table', 'front', me),
        t('pitcher-1', 'tall jar', 'store', {'corner': 'ne', 'in': 'zone:A', 'back': 'n'}, 'filled each morning for the terraces'),
        by('pitcher-2', 'tall jar', 'pitcher-1', 'left', 'the second of the round', 'n', 'A'), by('pitcher-3', 'wide jar', 'pitcher-2', 'left', 'the small one a child can carry', 'n', 'A'),
        on('kit', CHEST, 'e', 'A', .55, 'the watch\'s arms, under lock', 'container', owner=me, contents='stock', lock=2, must=True),
        hung('cloaks', 'cloak pegs', 'n', 'A', .3, 1.55, 'by the beds, to be found in the dark'), hung('chart', 'woven panel', 'n', 'A', .1, 1.45, 'the hill and its paths, woven'),
        
        goods('supper', 'table', 'kitchen', me, 'some', 'bread, a jug and the watch tally'), goods('on-kit', 'kit', 'tools', me, 'few', 'a lamp being trimmed')],
        left_free=[free('rack', 'spears', 'its arms are fixed on it'), free('tank-side', 'zone:A', 'people come with pitchers and queue round the tank')])


def wheelwright():
    """The wheelwright's shop and bed. A buyer stands at the counter with the bows under the window behind it; the bed is only there because the work runs late."""
    me = 'the wheelwright'
    return dict(things=[
        bed(2, me, 'across the shop, out of the shavings'),
        t('turning-stool', STOOL, 'seat', {'at': 'ledge-1', 'side': 'front', 'gap': .1, 'slide': .3}, 'spokes are shaved sitting', user=me, must=True),
        
        on('own', CHEST, 'w', 'A', .06, 'clothes and coin', 'container', owner=me, contents='household', lock=1, must=True),
        by('glue', 'wide jar', 'own', 'right', 'hide glue', 'w', 'A'), t('spokes', 'crate', 'store', {'at': 'ledge-1', 'side': 'right'}, 'cut spokes'),
        hung('spokeshaves', 'wall shelf', 'w', 'A', .1, 1.55, 'the small tools', 'store', user=me), 
        hung('star', 'woven star', 'n', 'A', .85, 1.75, 'over the bed'), 
        goods('bench-tools', 'ledge-1', 'tools', me, 'full', 'mallet, augers and a half made hub'), goods('small-tools', 'spokeshaves', 'tools', me, 'full', 'chisels, a mallet and pegs'),
        goods('counter', 'counter-1', 'for sale', me, 'some', 'arrows by the bundle and a bow a buyer has asked to see'),
        goods('bows', 'ledge-2', 'for sale', me, 'full', 'bows, quivers and wooden shields, propped under the window behind the seller')],
        left_free=[free('axle', 'axle-side', 'the wheelwright walks round the wheel')])


def smoke_house():
    """The curing room. Green hides hang near the door side of the fires and cured ones on the far side; salt is in the dry corner. Two
    people turn the hides, and nothing that burns stands near the pits."""
    me = 'the hunters'
    return dict(things=[
        on('salt', BARREL, 'w', 'A', .6, 'salt, dry in the west corner', 'container', owner=me, contents='food', lock=0, must=True), by('salt-2', BARREL, 'salt', 'right', 'the second barrel', 'w', 'A'),
        by('brine', 'tall jar', 'salt', 'left', 'brine for the fish', 'w', 'A'),
        on('cured', CHEST, 'e', 'A', .5, 'cured skins, folded and locked', 'container', owner=me, contents='stock', lock=1, serves=['tanning'], must=True), by('bundles', 'lidded basket', 'cured', 'left', 'smoked fish in leaf', 'e', 'A'),
        on('scraping', 'work table', 'n', 'A', .36, 'hides are scraped before they hang', 'table', user='hide workers', must=True),
        t('scraps', 'wide basket', 'store', {'at': 'scraping', 'side': 'left'}, 'scraps, for the dogs'),
        on('fuel', 'firewood', 'w', 'A', .1, 'green wood, for smoke more than heat'),
        t('rest', 'bench', 'seat', {'against': 's', 'in': 'zone:A', 'along': .1}, 'smoke has to be watched all night', user='hide workers', must=True),
        hung('knives', 'wall shelf', 'w', 'A', .5, 1.30, 'scrapers and hooks', 'store', user='hide workers'), hung('aprons', 'cloak pegs', 'n', 'A', .12, 1.55, 'greasy aprons'),
        goods('scrapers', 'knives', 'tools', me, 'full', 'knives, a tusk scraper and cord'), goods('hide', 'scraping', 'tools', me, 'some', 'a half scraped hide and its tools'),
        goods('counter', 'counter-1', 'for sale', me, 'full', 'smoked fish in leaf, meat and a pelt'),
        dict(id='pelts', role='goods', put={'hung': 's', 'in': 'zone:A', 'along': .52, 'height': 1.5}, wide=1.3, goods='for sale', owner=me, amount='full', why='cured pelts, behind the seller')],
        left_free=[free('turning', 'turning-side', 'two people turn a hide on its pole here')])


def gam_meesh():
    """The smith's home. Work follows the smith indoors: the tool ledge is by the door and fuel for the forge is stacked under the stair
    side. The household eats in the middle, near the oven the forge keeps warm, and sleeps in the loft."""
    me, kin = 'Gam-Meesh', 'the household'
    return dict(things=[
        bed(1, me, 'in the loft over the oven'), bed('second-bed', 'kin', 'across the loft, by the stair head'),
        t('table', 'small table', 'table', {'against': 'w', 'in': 'zone:A', 'along': .2}, 'across from the oven, clear of the door', user=kin, must=True),
        seat('seat-1', 'table', 'right', me), seat('seat-2', 'table', 'front', 'kin'),
        on('food', BARREL, 's', 'A', .02, 'meal and dried fish', 'container', owner=kin, contents='food', lock=0, must=True), on('water', 'wide jar', 'w', 'A', .98, 'water, for the pot and for burns'),
        t('clothes', CHEST, 'container', {'against': 'e', 'in': 'zone:B', 'along': .6}, 'clothes and the forge\'s money', owner=me, contents='household', lock=1, must=True),
        hung('aprons', 'cloak pegs', 'w', 'A', .95, 1.55, 'the leather apron comes off here'), hung('pans', 'flat basket', 'w', 'A', .12, 1.75, 'bread is turned out on this'),
        t('loft-mat', RUG, 'dressing', {'at': 'berth-1', 'side': 'front', 'gap': .02}, 'boards are loud under claws'),
        on('loft-basket', 'lidded basket', 'e', 'B', .25, 'bedding for guests'), 
        goods('tools', 'ledge-1', 'tools', me, 'full', 'files, tongs and a blade being fitted'), goods('meal', 'table', 'kitchen', kin, 'some', 'the meal'), goods('cups', 'shelf-1', 'household', kin, 'full', 'cups, bowls and a book on forge work'),
        goods('folded', 'clothes', 'household', kin, 'some', 'a folded tunic')],
        left_free=[free('oven-front', 'zone:A', 'the oven is worked from here')])


def elder_east():
    """The second elder's house, where things that were stolen are brought and claimed. The bench faces a chest with a good lock; the
    household's own table is behind the painted pier and the ledge under the morning light is only for writing."""
    me, kin = 'the elder', 'the household'
    return dict(things=[
        bed(1, me, 'the drier wall'), bed(2, 'kin of the elder', 'nearest the hearth'),
        on('claims', CHEST, 'w', 'A', .6, 'what was stolen and waits for its owner', 'container', owner=me, contents='stock', lock=3, serves=['stolen-goods'], must=True),
        by('claims-basket', 'lidded basket', 'claims', 'right', 'small finds, in a sealed basket', 'w', 'A'),
        on('table', 'small table', 'n', 'A', .3, 'the household eats by the hearth', 'table', user=kin, must=True), seat('seat-1', 'table', 'front', me), seat('seat-2', 'table', 'right', 'kin of the elder'),
        t('write-seat', STOOL, 'seat', {'at': 'ledge-2', 'side': 'front', 'gap': .1, 'slide': .2}, 'the ledge is the desk', user=me, must=True),
        on('papers', 'open shelf', 's', 'C', .97, 'claims, year by year', user=me, must=True), on('scrolls', 'scroll chest', 'e', 'C', .6, 'the sealed ones'),
        on('clothes', CHEST, 'e', 'A', .97, 'clothes and savings', 'container', owner=me, contents='household', lock=2, must=True),
        t('jar', 'tall jar', 'store', {'corner': 'nw', 'in': 'zone:A', 'back': 'w'}, 'drinking water'),
        hung('cloth', 'feather hanging', 'e', 'A', .95, 1.45, 'a gift for a quarrel well ended'), hung('pegs', 'cloak pegs', 'e', 'A', .02, 1.55, 'callers\' cloaks'),
        hung('star', 'woven star', 'n', 'B', .5, 1.75, 'over the elder\'s bed'), t('mat', RUG, 'dressing', {'at': 'berth-1', 'side': 'front', 'gap': .02}, 'by the bed'),
        t('caller-mat', RUG, 'dressing', {'at': 'ledge-1', 'side': 'front', 'gap': .15}, 'callers sit with their feet dry'),
        goods('register', 'ledge-2', 'papers', me, 'full', 'the register of claims'), goods('files', 'papers', 'papers', me, 'full', 'claims, year by year'), goods('meal', 'table', 'kitchen', kin, 'some', 'bowls and a pot'),
        goods('bowls', 'shelf-1', 'kitchen', kin, 'full', 'crocks and a jug'), goods('token', 'claims', 'papers', me, 'few', 'the receipt of the last thing brought in')],
        left_free=[free('floor', 'zone:A', 'two claimants stand here with the elder between them')])


def carvers_homes():
    """Two carver households. The west one works at home, so its floor holds a carving bench and its beds are plain. The east one sells more
    than it carves: a longer table, a locked chest and a woven cloth, all placed where the hatchway shows them to the neighbours."""
    a, b = 'the western household', 'the eastern household'
    return dict(things=[
        bed(1, 'the elder carver', 'along the bank'), bed(2, 'the carver\'s kin', 'along the bank'), bed(3, 'the eastern carver', 'along the bank'), bed(4, 'the eastern carver\'s kin', 'by the lamp'),
        t('table-w', 'small table', 'table', {'against': 's', 'in': 'zone:A', 'along': .72}, 'pushed aside when there is carving to do', user=a, must=True), seat('w-1', 'table-w', 'front', 'the elder carver'), seat('w-2', 'table-w', 'left', 'the carver\'s kin'),
        on('bench', 'work table', 'n', 'A', .02, 'the carving bench, by the door for the light', 'table', user=a, must=True), 
        on('chest-w', CHEST, 's', 'C', .5, 'clothes and the patterns', 'container', owner=a, contents='household', lock=0, must=True), on('food-w', BARREL, 'n', 'A', 0.75, 'meal and dried roots', 'container', owner=a, contents='food', lock=0),
        t('table-e', 'work table', 'table', {'against': 's', 'in': 'zone:B', 'along': .5}, 'a longer table than the neighbours have', user=b, must=True), seat('e-1', 'table-e', 'front', 'the eastern carver'), seat('e-2', 'table-e', 'right', 'the eastern carver\'s kin'),
        on('chest-e', CHEST, 'e', 'B', .32, 'the good cloth and the money', 'container', owner=b, contents='household', lock=2, must=True), by('jar-e', 'tall jar', 'chest-e', 'right', 'oil, bought by the jar', 'e', 'B'),
        on('food-e', BARREL, 'e', 'B', .95, 'meal and smoked fish', 'container', owner=b, contents='food', lock=0),
        hung('cloth-e', 'woven panel', 'n', 'B', .1, 1.45, 'seen through the hatch'), hung('pegs-w', 'cloak pegs', 'e', 'C', .6, 1.5, 'work smocks'), hung('star-e', 'woven star', 'e', 'D', .5, 2.06, 'over the beds'),
        hung('tray-w', 'flat basket', 'n', 'A', .95, 1.75, 'the bread tray'), t('mat-e', RUG, 'dressing', {'at': 'berth-3', 'side': 'front', 'gap': .02}, 'only this side has mats'), t('mat-e2', RUG, 'dressing', {'at': 'berth-4', 'side': 'front', 'gap': .02}, 'only this side has mats'),
        goods('carving', 'bench', 'tools', a, 'full', 'a half cut serpent and the chisels'), goods('meal-w', 'table-w', 'kitchen', a, 'few', 'a pot and two spoons'), goods('meal-e', 'table-e', 'kitchen', b, 'full', 'more dishes than two people need'),
        goods('stones', 'ledge-1', 'tools', a, 'some', 'pattern stones'), goods('cloth', 'chest-e', 'household', b, 'few', 'a robe folded where it shows')],
        left_free=[free('hatch', 'zone:A', 'the hatchway between the houses is kept clear, whatever they say of each other')])


def market_homes():
    """Two stallkeeper families and the well they share. The west family sells food and its room is half larder; the east family sells cloth
    and has three beds, a mat and a chest of stock. The well room belongs to both, and holds only what is used at water."""
    a, b = 'the western family', 'the eastern family'
    return dict(things=[
        bed(1, 'the western stallkeeper', 'behind the screen'), bed(2, 'the eastern stallkeeper', 'the quiet corner'), bed('children-east', 'the eastern children', 'where the mother can see them'),
        t('table-w', 'small table', 'table', {'against': 'w', 'in': 'zone:A', 'along': .63}, 'by the way to the well', user=a, must=True), seat('w-1', 'table-w', 'front', 'the western stallkeeper'), seat('w-2', 'table-w', 'left', 'kin of the stallkeeper'),
        t('table-e', 'small table', 'table', {'against': 'n', 'in': 'zone:B', 'along': .54}, 'under the window', user=b, must=True), seat('e-1', 'table-e', 'front', 'the eastern stallkeeper'), seat('e-3', 'table-e', 'right', 'the eastern children'),
        t('stock-1', 'tall jar', 'store', {'against': 'n', 'in': 'zone:A', 'along': .04}, 'tomorrow\'s stall'), by('stock-2', BARREL, 'stock-3', 'right', 'meal, for the stall and the pot', 'n', 'A', 'container', owner=a, contents='food', lock=0), by('stock-3', 'wide basket', 'stock-1', 'right', 'greens', 'n', 'A'),
        on('chest-w', CHEST, 's', 'A', .35, 'clothes and coin', 'container', owner=a, contents='household', lock=1, must=True),
        on('cloth-stock', CHEST, 'e', 'B', .56, 'cloth for the stall', 'container', owner=b, contents='stock', lock=1, must=True), by('cloth-basket', 'lidded basket', 'cloth-stock', 'right', 'thread and ends', 'e', 'B'),
        t('pitcher', 'tall jar', 'store', {'corner': 'nw', 'in': 'zone:W', 'back': 'n'}, 'filled at the cistern'), t('wash', 'wide basket', 'store', {'corner': 'se', 'in': 'zone:W', 'back': 's'}, 'the wash of both houses'),
        hung('aprons', 'cloak pegs', 'n', 'A', .97, 1.55, 'stall aprons'), hung('cloth-1', 'woven panel', 'e', 'B', .95, 1.84, 'this season\'s pattern'), hung('tray', 'flat basket', 's', 'A', .3, 1.75, 'the stall tray'),
        t('mat-e', RUG, 'dressing', {'at': 'children-east', 'side': 'front', 'gap': .02}, 'the children play here'),
        goods('meal-w', 'table-w', 'kitchen', a, 'some', 'supper'), goods('meal-e', 'table-e', 'kitchen', b, 'some', 'bowls and a toy boat'), goods('washing', 'ledge-1', 'household', b, 'few', 'soap and a scrubbing stone'), goods('crocks', 'ledge-2', 'kitchen', a, 'some', 'crocks drying')],
        left_free=[free('well', 'zone:W', 'rain falls through here')])


def quarry_house():
    """The crew's lodge. Four sleep in lashed beds, one in each corner, a pair to each end so that two shifts do not wake each other. They eat in the middle
    and share one chest; everything else is boots, picks and rope."""
    crew = 'the crew'
    return dict(things=[
        bed(1, crew, 'the west end, for the shift that is up first'), bed(3, crew, 'under the packs'), bed(2, crew, 'the east end, for the late shift'), bed(4, crew, 'nearest the warm wall'),
        on('table', 'work table', 's', 'A', .63, 'the crew eats together once a day', 'table', user=crew, must=True), t('bench', 'bench', 'seat', {'at': 'table', 'side': 'front'}, 'one long seat for four', user=crew, must=True),
        on('crew-chest', CHEST, 'n', 'A', .3, 'wages, held in common', 'container', owner=crew, contents='household', lock=2, must=True),
        on('boots', 'open shelf', 's', 'A', .8, 'boots and gloves dry here', user=crew, must=True), by('rope', 'wide basket', 'boots', 'left', 'rope and wedges', 's', 'A'), on('food', BARREL, 's', 'A', .2, 'the crew\'s meal', 'container', owner=crew, contents='food', lock=0),
        by('water', 'tall jar', 'food', 'left', 'water', 's', 'A'), hung('packs', 'cloak pegs', 's', 'A', .24, 1.55, 'packs'), 
        goods('meal', 'table', 'kitchen', crew, 'full', 'one pot and four bowls'), goods('gear', 'boots', 'tools', crew, 'full', 'boots, gloves and wedges'), goods('keepsakes', 'shelf-1', 'household', crew, 'some', 'a carved toy, a flute, a letter')],
        left_free=[free('walk', 'zone:A', 'the walk between the beds')])


def quarry_bunks():
    """The porters' wing. Each stall is a stone bed with its mat and whatever its sleeper carried in; the one table is by the door, and the chest by the ropes holds
    what the quarry lends out."""
    me = 'the porters'
    return dict(things=[
        *(bed(i, me, w) for i, w in ((1, 'the first stall'), (2, 'the second'), (3, 'past the table'), (4, 'the last, by the lodger'))),
        bed('spare-bed', 'a stranger', 'by the fire and out of the stalls, for whoever the rain keeps'),
        on('loan', CHEST, 'w', 'A', .1, 'gloves, lamps and hooks lent to porters', 'container', owner='the quarry', contents='stock', lock=1, must=True), by('ropes', 'wide basket', 'loan', 'right', 'coiled rope', 'w', 'A'),
        on('table', 'work table', 'n', 'A', .505, 'the middle stall has no bed: they eat there at any hour', 'table', user=me, must=True), 
        
        on('bench', 'back bench', 'w', 'A', .7, 'the one seat, facing the fire', 'seat', user=me, must=True), hung('pegs-2', 'cloak pegs', 'e', 'A', .3, 1.55, 'carrying straps'), on('food', BARREL, 's', 'A', .75, 'hard bread and fish', 'container', owner='the quarry', contents='food', lock=0), by('water', 'tall jar', 'food', 'right', 'water', 's', 'A'),
        hung('pegs-1', 'cloak pegs', 's', 'A', .95, 1.55, 'wet cloaks'), 
        goods('meal', 'table', 'kitchen', me, 'some', 'bread, a jug and mugs'), goods('lent', 'loan', 'tools', 'the quarry', 'few', 'a lamp left to be filled')],
        left_free=[free('walk', 'zone:A', 'loads are carried through at all hours')])


def hunters_house():
    """The hunters' lodge. Wet work is by the drain, food and seats are on the dry side, and all three sleep on the raised floor with their
    own kit at hand. The trophies have a wall to themselves."""
    me = 'the hunters'
    return dict(things=[
        bed(1, 'a hunter', 'on the dry floor'), bed(2, 'a hunter', 'on the dry floor'), bed('third-bed', 'a guest hunter', 'the middle place, for whoever joins them'),
        t('flesh', 'work table', 'table', {'against': 'w', 'in': 'zone:A', 'along': .82}, 'skins are cut and scraped here', user=me, serves=['tanning'], must=True),
        on('skins', CHEST, 'w', 'A', .5, 'dressed skins', 'container', owner=me, contents='stock', lock=1, must=True), by('salt', BARREL, 'skins', 'left', 'salt', 'w', 'A', 'container', owner=me, contents='food', lock=0),
        t('table', 'small table', 'table', {'against': 's', 'in': 'zone:A', 'along': .27}, 'arrows are fletched here, under the bows', user=me, must=True), seat('seat-1', 'table', 'left', me), seat('seat-2', 'table', 'right', me),
        t('jar', 'tall jar', 'store', {'corner': 'se', 'in': 'zone:A', 'back': 'e'}, 'water'), on('kit', CHEST, 'e', 'B', .97, 'snares, spare strings and coin', 'container', owner=me, contents='household', lock=1, must=True),
        hung('trophy', 'feather hanging', 's', 'A', .9, 1.6, 'the wading bird that nearly got away'), hung('bows', 'cloak pegs', 's', 'A', .62, 1.5, 'bows and quivers'), hung('nets', 'woven panel', 'n', 'B', .35, 1.84, 'a net, mended and kept'),
        t('mat', RUG, 'dressing', {'at': 'third-bed', 'side': 'front', 'gap': .02}, 'shared by all three'),
        hung('book-shelf', 'wall shelf', 's', 'A', .42, 1.30, 'by the bows, over the table where they are strung', 'store', user=me), goods('archery', 'book-shelf', 'household', me, 'few', 'a book on archery, a feather in it to mark the place'),
        goods('knives', 'flesh', 'tools', me, 'full', 'knives, pegs and a fresh skin'), goods('fletching', 'table', 'tools', me, 'some', 'feathers, cord and half made arrows'), goods('snares', 'ledge-1', 'tools', me, 'some', 'cord and pegs, half tied'),
        on('gut-shelf', 'open shelf', 'e', 'A', .92, 'gut, glue and feathers, sorted for the fletching', user=me), goods('gut', 'gut-shelf', 'tools', me, 'full', 'feathers, cord and a knife')],
        left_free=[free('drain-side', 'fleshing-stand', 'a carcass is laid out by the drain')])


def tree_minders_hall():
    """The tree-minder's hall. A visitor meets the counter first, sees the lit screen past it and the teaching mat before the screen. The
    order's table and chest are along the back, and what Akeeta-Sul and the pupil own is behind the timber wall."""
    me, order, need = 'Akeeta-Sul', 'the Sisei-Xul', ['tree-minders-hall']
    return dict(things=[
        bed(1, me, 'the inner bed'), bed(2, 'the pupil', 'by the door of the sleeping room'),
        t('spell-shelf', 'long shelf', 'store', {'against': 's', 'in': 'zone:A', 'along': .25}, 'behind the counter: scrolls and staves for sale', user=me, serves=need, must=True),
        t('till', CHEST, 'container', {'against': 'e', 'in': 'zone:A', 'along': .58}, 'the takings, in reach of the seller', owner=me, contents='stock', lock=2, must=True),
        t('mat-1', RUG, 'dressing', {'middle': 'teaching-mat'}, 'pupils sit on the floor before the screen'),
        t('order-table', 'work table', 'table', {'against': 'n', 'in': 'zone:A', 'along': .36}, 'members of the order write here', user=order, serves=need, must=True), seat('order-1', 'order-table', 'front', order), seat('order-2', 'order-table', 'right', order),
        t('order-chest', CHEST, 'container', {'against': 'n', 'in': 'zone:A', 'along': .62}, 'the order\'s own books and dues', owner=order, contents='stock', lock=3, must=True), t('scrolls', 'scroll chest', 'store', {'against': 'n', 'in': 'zone:A', 'along': .22}, 'teachings, lent to nobody'),
        t('pupil-chest', 'small chest', 'container', {'against': 's', 'in': 'zone:B', 'along': .15}, 'all the pupil owns', owner='the pupil', contents='household', lock=1, must=True), hung('robes', 'cloak pegs', 's', 'B', .35, 1.55, 'robes of the order'), 
        hung('banner', 'woven panel', 'n', 'A', .98, 1.5, 'the banner of the Sisei-Xul'), hung('feathers', 'feather hanging', 'n', 'B', .72, 1.7, 'an offering from the first pupil'),
        t('offerings', 'wide basket', 'store', {'at': 'counter-1', 'side': 'right'}, 'what people bring for the tree'),
        goods('spells', 'spell-shelf', 'for sale', me, 'full', 'scrolls, dust and two staves'), goods('counter', 'counter-1', 'for sale', me, 'some', 'a scroll unrolled for a buyer'), goods('writing', 'order-table', 'papers', order, 'full', 'a teaching being copied'),
        goods('dues', 'order-chest', 'papers', order, 'few', 'the roll of members')],
        left_free=[free('screen-front', 'teaching-mat', 'pupils sit here'), free('counter-front', 'zone:A', 'buyers stand between the door and the counter')])


def listening_room():
    """A room for being heard. Seats go round the sunken floor, the two stalls have a stool and a mat each, and the cords that record the dreams
    hang where everyone can see how many there are."""
    me, need = 'the students', ['dream-visitors', 'tree-minders-hall']
    return dict(things=[
        t('mid-mat', RUG, 'dressing', {'middle': 'listening-floor'}, 'whoever is telling a dream sits in the middle'),
        on('gifts', CHEST, 's', 'A', .26, 'gifts left for the tree, more than the plinths can carry', 'container', owner=me, contents='stock', lock=2, must=True),
        t('stall-stool', STOOL, 'seat', {'against': 'w', 'in': 'zone:A', 'along': .78}, 'for what is said alone', user='one dreamer', must=True, serves=need),
        on('records', 'open shelf', 'e', 'A', .2, 'dreams, written down the same day', user=me, must=True), by('sealed', 'scroll chest', 'records', 'right', 'the ones nobody else may read', 'e', 'A'),
        t('bench', 'back bench', 'seat', {'against': 's', 'in': 'zone:A', 'along': .5}, 'families wait here', user='dreamers', must=True),
        hung('cords', 'woven panel', 'e', 'A', .5, 2.02, 'dream cords, a knot for each'), hung('star', 'woven star', 's', 'A', .25, 1.75, 'made by a dreamer'),
        t('water', 'wide jar', 'store', {'corner': 'se', 'in': 'zone:A', 'back': 's'}, 'people wake thirsty'), over('chimes', 'wind chimes', 'ledge-1', [.5, .5], 'rung softly to bring a dreamer back'),
        goods('files', 'records', 'papers', me, 'full', 'dreams by season, and a book on Alteration'), goods('cups', 'ledge-1', 'household', me, 'some', 'cups and a sleeping draught'),
        # the scribe sits by the shelf, so a dream is written down while it is fresh
        t('scribe', 'small table', 'table', {'against': 'n', 'in': 'zone:A', 'along': .56}, 'a dream is written down here while it is fresh', user='the scribe', must=True), seat('scribe-seat', 'scribe', 'right', 'the scribe'),
        t('bench-2', 'back bench', 'seat', {'against': 'n', 'in': 'zone:A', 'along': .3}, 'for those who come only to listen', user='dreamers'),
        goods('fresh', 'scribe', 'papers', me, 'some', 'a dream half written, a quill and an inkwell')],
        left_free=[free('floor', 'listening-floor', 'people sit in a ring on the steps')])


def dream_lodgings():
    """A place for families for a night or two. Each bay has its stone bed, so all that is added is a mat and a place for
    baggage in each; food, seats and warmth are shared by the door."""
    me, need = 'the tree-minders', ['dream-visitors']
    return dict(things=[
        *(bed(i, 'whoever comes to dream', f'the {w} bay') for i, w in ((1, 'west'), (2, 'middle'), (3, 'east'))), bed('stranger-bed', 'a stranger', 'for one who has come alone, across the walk from the families'),
        t('bag-1', 'lidded basket', 'store', {'against': 'w', 'in': 'zone:B', 'along': .9}, 'a family\'s baggage'), t('bag-2', 'wide basket', 'store', {'corner': 'nw', 'in': 'zone:D', 'back': 'w'}, 'a family\'s baggage'),
        t('table', 'work table', 'table', {'against': 'n', 'in': 'zone:A', 'along': .87}, 'strangers eat together here', user='guests', serves=need, must=True), seat('seat-1', 'table', 'left', 'guests'), seat('seat-2', 'table', 'right', 'guests'), seat('seat-3', 'table', 'front', 'guests'),
        on('stores', BARREL, 'e', 'A', .9, 'meal, given to guests', 'container', owner=me, contents='food', lock=0, must=True), t('bedding', CHEST, 'container', {'against': 'n', 'in': 'zone:A', 'along': .36}, 'clean bedding', owner=me, contents='household', lock=0),
        t('jar', 'tall jar', 'store', {'against': 'n', 'in': 'zone:A', 'beside': 'bedding', 'to': 'left'}, 'water'), hung('pegs', 'cloak pegs', 'n', 'A', .3, 1.55, 'travelling cloaks'), hung('hanging', 'feather hanging', 'n', 'A', .9, 1.7, 'left by a family whose child woke'),
        goods('meal', 'table', 'kitchen', me, 'full', 'one large pot and many bowls'), goods('left', 'ledge-1', 'offerings', me, 'some', 'thank gifts')],
        left_free=[free('walk', 'zone:A', 'the walk along the bays stays clear at night')])


def mason_west():
    """The older mason family. Below is all work: the measuring slab, the tools in their recesses and stock by the lane door. Above, the family
    has a table by the stair, beds in the warm end and a sitting room over the lane with the best mat."""
    me, kin = 'the mason', 'the family'
    return dict(things=[
        t('level', 'work table', 'table', {'against': 's', 'in': 'zone:A', 'along': .5}, 'templates are cut here', user=me, serves=['rival-masons'], must=True), t('drawing-seat', STOOL, 'seat', {'at': 'slab-1', 'side': 'front', 'gap': .1}, 'measuring is done sitting down', user=me, must=True),
        on('wedges', 'crate', 'w', 'A', .04, 'wedges and line pins'), by('lime', BARREL, 'wedges', 'right', 'lime', 'w', 'A'), by('sand', 'wide basket', 'lime', 'right', 'fine sand', 'w', 'A'),
        on('deeds', CHEST, 'e', 'A', .6, 'the family\'s claim to the seam', 'container', owner=me, contents='stock', lock=3, must=True), on('templates', 'open shelf', 'e', 'A', .15, 'templates, fifty years of them', user=me, must=True),
        hung('guild-cloth', 'woven panel', 'n', 'A', .15, 1.83, 'the marks of the jobs they have finished'),
        dict(id='chisels', role='goods', put=dict(hung='n', **{'in': 'zone:A'}, along=.67, height=1.7), wide=.9, goods='tools', owner=me, amount='some', why='chisels by width, by the lamp'),
        dict(id='saws', role='goods', put=dict(hung='w', **{'in': 'zone:A'}, along=.35, height=1.7), wide=1.2, goods='tools', owner=me, amount='some', why='saws, cord and mallets, over the block'),
        bed(1, me, 'the warm end'), bed(2, 'the mason\'s children', 'the room over the lane'),
        t('table', 'small table', 'table', {'against': 'n', 'in': 'zone:C', 'along': .45}, 'the family eats by the stair window', user=kin, must=True), seat('seat-1', 'table', 'front', me), seat('seat-3', 'table', 'right', kin),
        t('clothes', CHEST, 'container', {'against': 'w', 'in': 'zone:C', 'along': .62}, 'clothes and money', owner=kin, contents='household', lock=1, must=True), t('food', BARREL, 'container', {'against': 's', 'in': 'zone:C', 'along': .28}, 'meal', owner=kin, contents='food', lock=0),
        t('bridge-mat', RUG, 'dressing', {'at': 'ledge-1', 'side': 'front', 'gap': .1}, 'the best mat, where visitors are taken'), t('mat', RUG, 'dressing', {'at': 'berth-1', 'side': 'front', 'gap': .02}, 'by the bed'),
        hung('squares', 'cloak pegs', 's', 'A', .8, 1.55, 'squares, lines and aprons'),
        goods('measuring', 'slab-1', 'tools', me, 'full', 'cord, a chisel and a drawing'), goods('chisels-1', 'shelf-1', 'tools', me, 'full', 'chisels by width'), goods('chisels-2', 'shelf-2', 'tools', me, 'full', 'mallets and points'), goods('patterns', 'templates', 'tools', me, 'full', 'templates'),
        goods('cutting', 'level', 'tools', me, 'some', 'a template half cut'), goods('meal', 'table', 'kitchen', kin, 'some', 'supper'), goods('toys', 'ledge-1', 'household', kin, 'some', 'stone animals the children play with')],
        left_free=[free('block-way', 'measuring-bench', 'a block on rollers is turned here')])


def mason_east():
    """The rival family. The front room is for show: the counter, sample stones on the shelf and the seam drawing on its slab in the window. The
    home behind the plank wall is small, and three sleep in it."""
    me, kin = 'the rival mason', 'the rival family'
    return dict(things=[
        t('survey', 'work table', 'table', {'against': 's', 'in': 'survey-slab', 'along': 'middle'}, 'the disputed seam lies drawn on it for anyone to see', user=me, serves=['rival-masons'], must=True),
        on('samples', 'long shelf', 'w', 'A', .5, 'sample stones, cut and polished', user=me, must=True), t('contracts', CHEST, 'container', {'against': 'e', 'in': 'zone:A', 'along': .1}, 'contracts and deposits', owner=me, contents='stock', lock=2, must=True),
        t('wait', 'back bench', 'seat', {'against': 'n', 'in': 'zone:A', 'along': .15}, 'buyers wait, looking at the samples', user='customers', must=True), hung('sign', 'woven panel', 'n', 'A', .5, 1.5, 'the rival mark, larger than the other family\'s'),
        bed(1, me, 'behind the plank wall'), bed(3, 'the mason\'s children', 'by the lamp'),
        t('table', 'small table', 'table', {'against': 'w', 'in': 'zone:B', 'along': .44}, 'the family eats by the hearth', user=kin, must=True), seat('seat-1', 'table', 'front', me), 
        t('food', BARREL, 'container', {'against': 'n', 'in': 'zone:B', 'along': .92}, 'meal and oil', owner=kin, contents='food', lock=0), t('clothes', 'lidded basket', 'store', {'corner': 'nw', 'in': 'zone:B', 'back': 'n'}, 'clothes', user=kin),
        t('mat', RUG, 'dressing', {'at': 'berth-1', 'side': 'front', 'gap': .02}, 'by the bed'),
        goods('drawing', 'survey', 'papers', me, 'full', 'the drawing of the seam, weighted at its corners'), goods('stones', 'samples', 'for sale', me, 'full', 'sample stones'), goods('quote', 'counter-1', 'papers', me, 'some', 'a price being worked out beside a book on the trade'), goods('meal', 'table', 'kitchen', kin, 'some', 'the meal')],
        left_free=[free('front', 'survey-slab', 'both families have stood here shouting')])


def cook_row():
    """Three households cook here and trust each other to a point. Each has a table and a locked barrel by its own hearth end; jars, firewood
    and the washing up are shared."""
    a, b, c = 'the first household', 'the second household', 'the third household'
    return dict(things=[
        t('board-1', 'work table', 'table', {'against': 's', 'in': 'zone:A', 'along': .2}, 'faces its own hearth', user=a, must=True), t('board-2', 'work table', 'table', {'against': 's', 'in': 'zone:A', 'along': .8}, 'faces its own hearth', user=c, must=True),
        t('flour', BARREL, 'container', {'corner': 'se', 'in': 'zone:A', 'back': 'e'}, 'flour, locked since the spring', owner=a, contents='food', lock=1, must=True), t('grain', BARREL, 'container', {'corner': 'sw', 'in': 'zone:A', 'back': 'w'}, 'grain', owner=c, contents='food', lock=1),
        t('oil', 'tall jar', 'store', {'against': 's', 'in': 'zone:A', 'along': .46}, 'oil, bought together'), t('salt', 'wide jar', 'store', {'against': 's', 'in': 'zone:A', 'beside': 'oil', 'to': 'left'}, 'salt'), 
        hung('peel-1', 'flat basket', 's', 'A', .1, 1.75, 'bread trays'), 
        t('greens', 'wide basket', 'store', {'against': 'w', 'in': 'zone:A', 'along': .5}, 'greens and clean cloths'), t('fish', 'hanging basket', 'dressing', {'over': 'board-1', 'where': [.9, .3]}, 'dried fish out of the cats\' reach'), t('herbs', 'drying elves ear', 'dressing', {'over': 'board-2', 'where': [.1, .3]}, 'herbs for the pot'),
        goods('dough', 'board-1', 'kitchen', a, 'full', 'flour, eggs and a bowl'), goods('stew', 'board-2', 'kitchen', c, 'full', 'roots, a knife and a pot'), goods('crocks-1', 'shelf-1', 'kitchen', b, 'full', 'crocks'), goods('crocks-2', 'shelf-2', 'kitchen', 'the three households', 'full', 'crocks and jars'),
        t('pot', 'cooking pot', 'station', {'on': 'light-3'}, 'anybody may cook at it', user='anybody', must=True), goods('counter', 'counter-1', 'for sale', 'Seetha-Lu', 'full', 'soup, bread and pie, hot')],
        left_free=[free('aisle', 'cook', 'three cooks work with their backs to each other')])


def caravan_house():
    """The caravan owners' house. The ledger desk meets the door, the long hearth behind it feeds the guards' families, and above there are two
    kinds of quiet: the owners' room with its chest, and the small room of a widow and her child."""
    me, w, need = 'the owners', 'the widow', ['caravan']
    return dict(things=[
        t('ledger-seat', STOOL, 'seat', {'at': 'counter-1', 'side': 'back', 'gap': .1}, 'faces the door over the ledger', user='the owners', serves=need, must=True),
        t('strongbox', CHEST, 'container', {'against': 'w', 'in': 'zone:A', 'along': 1}, 'the caravan\'s money', owner=me, contents='stock', lock=3, must=True), t('ledgers', 'open shelf', 'store', {'against': 'n', 'in': 'zone:A', 'along': .33}, 'every journey, in order', user=me, must=True),
        t('table', 'work table', 'table', {'against': 'e', 'in': 'zone:A', 'along': .33}, 'guards\' families eat here', user='the guards\' families', must=True), seat('seat-1', 'table', 'front', 'a guard\'s family'), seat('seat-2', 'table', 'right', 'a guard\'s family'),
        
        hung('route', 'woven panel', 'w', 'A', .45, 1.96, 'the road to Thorn in knots, a cord for each stop'),
        bed(1, 'an owner', 'the owners\' room'), bed(2, 'an owner', 'the owners\' room'), bed(3, w, 'the small room'), bed(4, 'the widow\'s child', 'beside the mother'),
        t('clothes', CHEST, 'container', {'against': 'n', 'in': 'zone:B', 'along': .32}, 'the owners\' clothes, between their beds', owner=me, contents='household', lock=1, must=True), t('w-basket', 'lidded basket', 'store', {'against': 's', 'in': 'zone:B', 'along': .62}, 'all they brought with them'),
        hung('shield-cloth', 'feather hanging', 's', 'C', .55, 1.6, 'made from the dead guard\'s cloak'), 
        goods('ledger', 'counter-1', 'papers', me, 'full', 'the ledger, open'), goods('journeys', 'ledgers', 'papers', me, 'full', 'old ledgers'), goods('meal', 'table', 'kitchen', 'the guards\' families', 'full', 'a pot for eight'), goods('crocks', 'ledge-1', 'kitchen', me, 'some', 'crocks')],
        left_free=[free('desk-front', 'ledger-desk', 'guards line up here to be paid')])


def quay_house():
    """The inn over the quay. Tables by the windows, the keeper's counter by the hearth, barrels in reach behind it. Above, each guest's room
    has a chest: the renter's is modest, the Thorn buyers' room is full of samples."""
    me, need = 'the innkeeper', ['inn']
    return dict(things=[
        t('long-table', 'work table', 'table', {'at': 'ledge-2', 'side': 'front', 'gap': .15}, 'the window table, its bench the stone ledge', user='guests', serves=need, must=True), seat('s-2', 'long-table', 'front', 'guests'), seat('s-3', 'long-table', 'right', 'guests'),
        
        t('ale-1', BARREL, 'container', {'corner': 'ne', 'in': 'zone:A', 'back': 'e'}, 'ale and fish', owner=me, contents='food', lock=0, must=True), 
        hung('trays', 'flat basket', 'n', 'A', .05, 1.75, 'serving trays'), hung('sign', 'woven panel', 's', 'A', .8, 1.5, 'the inn\'s mark'), over('ham', 'drying frost mirriam', 'counter-1', [.95, .5], 'herbs over the counter\'s end'),
        bed(1, 'a buyer from Thorn', 'the long room'), bed(2, 'a buyer from Thorn', 'the long room'), bed(3, 'the renter', 'the street room'), bed(4, me, 'behind the reed wall'),
        t('samples', CHEST, 'container', {'against': 'w', 'in': 'store 2', 'along': 'middle'}, 'samples to carry back to Thorn', owner='the buyers from Thorn', contents='stock', lock=3, must=True), t('samples-2', 'crate', 'store', {'against': 'n', 'in': 'zone:C', 'along': .1}, 'more samples'), t('buyers-mat', RUG, 'dressing', {'at': 'berth-1', 'side': 'front', 'gap': .02}, 'the good room has a mat'),
        t('rent-chest', CHEST, 'container', {'against': 'e', 'in': 'zone:D', 'along': .1}, 'comes with the room', owner='the renter', contents='household', lock=0, must=True, serves=need), 
        t('landing', 'back bench', 'seat', {'against': 'n', 'in': 'zone:W', 'along': .42}, 'guests sit over the stair', user='guests', must=True), 
        goods('supper', 'long-table', 'kitchen', me, 'full', 'jugs, bowls and a platter of fish'), goods('service', 'counter-1', 'kitchen', me, 'full', 'jugs and cups'), goods('best', 'shelf-1', 'for sale', me, 'full', 'the good bottles'), goods('sill', 'ledge-2', 'household', me, 'few', 'a pot of cut reeds')],
        left_free=[free('service', 'behind-counter', 'the keeper turns between hearth, counter and barrels'), free('hall', 'zone:A', 'the floor is danced on when the rafts are in')])


def raft_store():
    """The raft-master's store. Everything below is rope, poles and pitch in the order it goes on a raft; the caller's bed is under the loft and
    the raft-master sleeps above the stock, where theft would wake anyone."""
    me, c = 'the raft-master', 'the one who calls the worm'
    return dict(things=[
        bed(1, me, 'over the stock'), bed(2, c, 'under the loft, first down to the water'),
        t('gear', 'open shelf', 'store', {'against': 'w', 'in': 'zone:A', 'along': .4}, 'hooks, blocks and lamps', user=me, serves=['raft-boarding'], must=True), t('rope', 'wide basket', 'store', {'against': 's', 'in': 'zone:V', 'along': .5}, 'coiled line'),
        t('pitch', 'tall jar', 'store', {'against': 's', 'in': 'zone:V', 'along': .9}, 'pitch'), t('fares', CHEST, 'container', {'against': 'n', 'in': 'zone:A 2', 'along': .55}, 'fares', owner=me, contents='stock', lock=2, serves=['root-landing'], must=True),
        t('own', 'lidded basket', 'store', {'against': 'n', 'in': 'zone:A', 'along': .95}, 'all the caller owns'),
        goods('gear-goods', 'gear', 'tools', me, 'full', 'rope, a hammer and lamps'), goods('tally', 'fares', 'papers', me, 'few', 'the passenger tally')],
        left_free=[free('floor', 'zone:V', 'poles are carried out at full length')])


def xanmeer():
    """The council hall. The floor in the middle is for whoever holds the oath stone and has nothing on it. Elders have benches on the north
    side, petitioners stand on the east by the door, and the records are where both can see them. Below, the masons have left a camp and the ivory
    floor is as it was found."""
    me, need = 'the council', ['council-hall']
    return dict(things=[
        *(t(f'elder-{i}', 'back bench', 'seat', {'against': 'n', 'in': 'zone:A', 'along': a}, 'the elders sit in a row over the floor', user='the elders', must=True, **({'serves': need} if i == 1 else {})) for i, a in ((1, .36), (2, .60), (3, .68))),
        t('petition-1', 'bench', 'seat', {'against': 's', 'in': 'zone:A', 'along': .12}, 'petitioners wait near the door', user='petitioners', must=True), t('petition-2', 'bench', 'seat', {'against': 's', 'in': 'zone:A', 'along': .30}, 'petitioners wait near the door', user='petitioners'),
        t('clerk', 'work table', 'table', {'against': 'w', 'in': 'zone:A', 'along': .72}, 'the clerk writes what is agreed', user='the clerk', must=True), seat('clerk-seat', 'clerk', 'front', 'the clerk'), t('records', 'long shelf', 'store', {'against': 'w', 'in': 'zone:A', 'along': .9}, 'judgements', user=me, must=True),
        t('seal', CHEST, 'container', {'against': 'w', 'in': 'zone:A', 'along': .12}, 'the seal and the oath stone', owner=me, contents='stock', lock=4, must=True), t('gifts', 'wide basket', 'store', {'against': 's', 'in': 'zone:A', 'along': .5}, 'offerings to the hall'), t('gifts-2', 'tall jar', 'store', {'against': 's', 'in': 'zone:A', 'along': .55}, 'offerings to the hall'),
        t('sap-urn', 'great urn', 'store', {'against': 'w', 'in': 'zone:A', 'along': .33}, 'water every quarter pours together when an oath is sworn'), hung('banner', 'woven panel', 'n', 'A', .05, 1.5, 'the council banner'), hung('feathers', 'feather hanging', 'n', 'A', .28, 1.8, 'over the eldest\'s place'), hung('banner-2', 'woven panel', 's', 'A', .62, 1.5, 'the quarry\'s banner'),
        t('camp-tools', 'crate', 'store', {'against': 'w', 'in': 'zone:F', 'along': .3}, 'the masons\' chisels', serves=['old-foundations']), t('camp-chest', CHEST, 'container', {'against': 'n', 'in': 'zone:F', 'along': .3}, 'what the masons found and have not reported', owner='the masons', contents='stock', lock=2, must=True, serves=['old-foundations']),
        t('camp-stool', STOOL, 'seat', {'against': 'w', 'in': 'zone:F', 'along': .5}, 'one mason rests while the other cuts', user='the masons', must=True), t('camp-basket', 'wide basket', 'store', {'against': 'w', 'in': 'zone:F', 'along': .7}, 'bread and lamps'),
        goods('minutes', 'clerk', 'papers', me, 'full', 'the day\'s business'), goods('rolls', 'records', 'papers', me, 'full', 'judgements'), goods('laid', 'plinth-5', 'offerings', me, 'few', 'an offering'), goods('camp', 'ledge-1', 'tools', 'the masons', 'some', 'lamps, a loaf and a rubbing of the carvings'),
        # those who wait to be heard sit where they see the floor, and what the quarters send in is counted at the west end
        t('wait-1', 'saxhleel back bench', 'seat', {'against': 'e', 'in': 'zone:A', 'along': .80}, 'the next to be heard wait inside the door', user='petitioners'), t('wait-2', 'saxhleel back bench', 'seat', {'against': 'e', 'in': 'zone:A', 'along': .22}, 'the next to be heard wait inside the door', user='petitioners'),
        t('robes', 'saxhleel wardrobe', 'container', {'against': 'n', 'in': 'zone:A', 'along': .95}, 'the elders\' robes for an oath day', owner=me, contents='household', lock=2),
        t('dues', 'work table', 'table', {'against': 'n', 'in': 'zone:A', 'along': .5}, 'bread and water for a long sitting', user=me, must=True), goods('dues-goods', 'dues', 'kitchen', me, 'full', 'bread, fruit, jugs and bowls'),
        t('rolls-2', 'saxhleel mid shelf', 'store', {'against': 'n', 'in': 'zone:A', 'along': .82}, 'oaths of the last hundred years', user=me), goods('oaths', 'rolls-2', 'papers', me, 'full', 'oaths, tied in bundles'),
        t('trestle', 'work table', 'table', {'against': 'w', 'in': 'zone:M', 'along': .3}, 'the masons\' drawings are weighed down here', user='the masons', serves=['old-foundations']), goods('drawings', 'trestle', 'papers', 'the masons', 'some', 'drawings of the carvings, a lamp and a measuring line')],
        left_free=[free('floor', 'debating-floor', 'only the one who holds the oath stone stands here'), free('ivory', 'ivory-floor', 'nobody has touched it, and it should look so'), free('petition', 'petition-stand', 'petitioners stand here to speak')])


ROOMS = dict(TreeMindersHall=tree_minders_hall, ListeningRoom=listening_room, DreamLodgings=dream_lodgings, MasonWest=mason_west, MasonEast=mason_east, CookRow=cook_row, CaravanHouse=caravan_house,
             QuayHouse=quay_house, RaftStore=raft_store, Xanmeer=xanmeer,
             GamMeeshHouse=gam_meesh, ElderEast=elder_east, CarversHomes=carvers_homes, MarketHomes=market_homes, QuarryHouse=quarry_house, QuarryBunks=quarry_bunks, HuntersHouse=hunters_house,
             ApothecaryStores=apothecary_stores, CartStore=cart_store, CarversYard=carvers_yard, FruitReturn=fruit_return, LowWatch=low_watch, HighWatch=high_watch,
             Wheelwright=wheelwright, SmokeHouse=smoke_house)

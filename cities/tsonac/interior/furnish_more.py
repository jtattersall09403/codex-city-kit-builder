"""The furniture of every room but the two of the trial, written by what each piece stands by (furnish.py holds the words used here).

HELD rooms are checked and drawn with their neighbours and are not exported until the trial's two rooms have passed on the real pieces.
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
        hung('sieve-1', 'flat basket', 'n', 'A', .62, 1.7, 'the coarse sieve'), t('sieve-2', 'flat basket', 'dressing', {'hung': 'n', 'in': 'zone:A', 'beside': 'sieve-1', 'to': 'right', 'height': 1.7}, 'the fine sieve'), 
        hung('aprons', 'cloak pegs', 's', 'A', .12, 1.55, 'resin never washes out, so aprons stay here'),
        over('strings-1', 'drying frost mirriam', 'counter-1', [.08, .5], 'dries over the board, clear of the hands'),
        over('strings-2', 'drying elves ear', 'counter-1', [.92, .5], 'dries over the board, clear of the hands'),
        goods('draining', 'counter-1', 'tools', me, 'some', 'ladles, cloths and a skimmer'), goods('jars', 'racks', 'household', me, 'full', 'empty jars'),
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
        hung('harness-1', 'cloak pegs', 'n', 'A', .12, 1.6, 'harness in daily use'), hung('harness-2', 'cloak pegs', 's', 'A', .2, 1.6, 'the wet weather set'),
        t('stool', STOOL, 'seat', {'against': 'n', 'in': 'zone:A', 'along': .28}, 'straps are mended sitting under the lamp', user='carters', must=True),
        goods('straps', 'spares', 'tools', me, 'full', 'straps, buckles and pulley blocks'), goods('on-tack', 'tack', 'tools', me, 'few', 'the strap being mended')],
        left_free=[free('floor', 'clear-floor', 'a wheel is rolled and a pole turned round here')])


def carvers_yard():
    """The carvers' lockable bay. Finished work is on the stone counter where the light falls, the blanks are on the floor, and there is
    just room for a buyer to stand back and look."""
    me = 'the carver family'
    return dict(things=[
        t('strongbox', CHEST, 'container', {'against': 'e', 'in': 'zone:A', 'along': .05}, 'the takings and the best pieces', owner=me, contents='stock', lock=2, serves=['stone-landing'], must=True),
        on('blanks', 'crate', 'n', 'A', .3, 'roughed out blanks'), by('dust', 'wide basket', 'blanks', 'right', 'chippings, sold for paths', 'n', 'A'),
        on('patterns', 'open shelf', 'w', 'A', .12, 'finished figures by size', user=me, serves=['general-trade'], must=True),
        hung('sample', 'woven panel', 'n', 'A', .72, 1.45, 'the pattern most buyers ask for'),
        t('stool', STOOL, 'seat', {'against': 'w', 'in': 'zone:A', 'along': .5}, 'a price takes time', user='customers', must=True),
        goods('figures', 'patterns', 'for sale', me, 'full', 'small carved beasts and tiles'), goods('on-show', 'counter-1', 'for sale', me, 'some', 'the piece being argued over'),
        goods('chisels', 'shelf-1', 'tools', me, 'some', 'chisels put up for the night')],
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
        on('sorting', 'small table', 'e', 'A', .04, 'sorted here into sell, dry and throw away', 'table', user=me, serves=['market'], must=True),
        on('takings', CHEST, 'e', 'A', .9, 'scales, cloths and the day\'s money', 'container', owner=me, contents='stock', lock=1),
        hung('trays-1', 'flat basket', 'w', 'A', .2, 1.7, 'carrying trays'), hung('trays-2', 'flat basket', 'w', 'A', .8, 1.7, 'carrying trays'),
        over('strung-1', 'drying frost mirriam', 'ledge-1', [.15, .5], 'strung fruit drying in the draught'), over('strung-2', 'hanging basket', 'ledge-1', [.5, .5], 'eggs and soft berries, away from rats'),
        over('strung-3', 'drying frost mirriam', 'ledge-1', [.85, .5], 'strung fruit drying in the draught'),
        goods('soft', 'ledge-1', 'for sale', me, 'full', 'soft fruit, to be sold today'), goods('sorted', 'sorting', 'for sale', me, 'some', 'half sorted')],
        left_free=[free('sluice', 'sorting-floor', 'the floor is washed down here every dusk')])


def low_watch():
    """The Thorn gate's watch. The table is by the gate lamp with both stools able to see the door, and each of the two keeps their own
    things at the foot of their own bed."""
    me = 'the watch'
    return dict(things=[
        bed(1, 'the gate watch', 'by the lamp, first out of the door'), bed(2, 'the cistern watch', 'by the cistern they answer for', serves=['watch-beds']),
        t('table', 'small table', 'table', {'against': 's', 'in': 'zone:A', 'along': .42}, 'dice, bread and the gate book', user=me, serves=['thorn-gate'], must=True),
        seat('seat-1', 'table', 'left', 'the gate watch'), seat('seat-2', 'table', 'front', 'the cistern watch'),
        on('seized', CHEST, 'e', 'A', .72, 'what was taken at the gate', 'container', owner=me, contents='stock', lock=2, must=True),
        t('water', 'wide jar', 'store', {'corner': 'ne', 'in': 'zone:A', 'back': 'e'}, 'drinking water'),
        hung('cloaks', 'cloak pegs', 'w', 'A', .08, 1.55, 'wet cloaks, near no bed'), hung('sign', 'woven star', 'w', 'A', .85, 1.75, 'nailed up by somebody\'s mother'),
        
        goods('game', 'table', 'household', me, 'some', 'dice, cups and the gate book')],
        left_free=[free('gate-side', 'guard', 'whoever is stopped at the gate stands here')])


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
        on('kit', CHEST, 'e', 'A', .55, 'oil, bandage and the horn', 'container', owner=me, contents='household', lock=1, must=True),
        hung('cloaks', 'cloak pegs', 'n', 'A', .3, 1.55, 'by the beds, to be found in the dark'), hung('chart', 'woven panel', 's', 'A', .62, 1.45, 'the hill and its paths, woven'),
        
        goods('supper', 'table', 'kitchen', me, 'some', 'bread, a jug and the watch tally'), goods('on-kit', 'kit', 'tools', me, 'few', 'a lamp being trimmed')],
        left_free=[free('tank-side', 'zone:A', 'people come with pitchers and queue round the tank')])


def wheelwright():
    """The wheelwright's shop and bed. Everything is within a step of the axle; the bed is only there because the work runs late."""
    me = 'the wheelwright'
    return dict(things=[
        bed(2, me, 'behind the axle, out of the shavings'),
        t('turning-stool', STOOL, 'seat', {'at': 'ledge-1', 'side': 'front', 'gap': .1, 'slide': .3}, 'spokes are shaved sitting', user=me, must=True),
        
        on('own', CHEST, 'w', 'A', .06, 'clothes and coin', 'container', owner=me, contents='household', lock=1, must=True),
        by('glue', 'wide jar', 'own', 'right', 'hide glue', 'w', 'A'), t('spokes', 'crate', 'store', {'at': 'ledge-1', 'side': 'right'}, 'cut spokes'),
        hung('spokeshaves', 'wall shelf', 'w', 'A', .1, 1.55, 'the small tools', 'store', user=me), hung('apron', 'cloak pegs', 's', 'A', .15, 1.55, 'apron and cloak by the door'),
        hung('star', 'woven star', 'n', 'A', .85, 1.75, 'over the bed'), 
        goods('bench-tools', 'ledge-1', 'tools', me, 'full', 'mallet, augers and a half made hub'), goods('small-tools', 'spokeshaves', 'tools', me, 'full', 'spokeshaves and chalk')],
        left_free=[free('axle', 'axle-side', 'the wheelwright walks round the axle')])


def smoke_house():
    """The curing room. Green hides hang near the door side of the fires and cured ones on the far side; salt is in the dry corner. Two
    people turn the hides, and nothing that burns stands near the pits."""
    me = 'the hunters'
    return dict(things=[
        on('salt', BARREL, 'w', 'A', .6, 'salt, dry in the west corner', 'container', owner=me, contents='food', lock=0, must=True), by('salt-2', BARREL, 'salt', 'right', 'the second barrel', 'w', 'A'),
        by('brine', 'tall jar', 'salt', 'left', 'brine for the fish', 'w', 'A'),
        on('cured', CHEST, 'e', 'A', .5, 'cured skins, folded and locked', 'container', owner=me, contents='stock', lock=1, serves=['tanning'], must=True), by('bundles', 'lidded basket', 'cured', 'left', 'smoked fish in leaf', 'e', 'A'),
        on('scraping', 'work table', 'n', 'A', .5, 'hides are scraped before they hang', 'table', user='hide workers', must=True),
        t('scraps', 'wide basket', 'store', {'at': 'scraping', 'side': 'right'}, 'scraps, for the dogs'),
        on('fuel', 'firewood', 'w', 'A', .1, 'green wood, for smoke more than heat'),
        t('rest', 'bench', 'seat', {'against': 's', 'in': 'zone:A', 'along': .1}, 'smoke has to be watched all night', user='hide workers', must=True),
        hung('knives', 'wall shelf', 'n', 'A', .5, 1.55, 'scrapers and hooks', 'store', user='hide workers'), hung('aprons', 'cloak pegs', 'n', 'A', .12, 1.55, 'greasy aprons'),
        goods('scrapers', 'knives', 'tools', me, 'full', 'scrapers, hooks and cord'), goods('hide', 'scraping', 'tools', me, 'some', 'a half scraped hide and its tools')],
        left_free=[free('turning', 'turning-side', 'two people turn a hide on its pole here')])


def gam_meesh():
    """The smith's home. Work follows the smith indoors: the tool ledge is by the door and fuel for the forge is stacked under the stair
    side. The household eats in the middle, near the oven the forge keeps warm, and sleeps in the loft."""
    me, kin = 'Gam-Meesh', 'the household'
    return dict(things=[
        bed(1, me, 'in the loft over the oven'), bed('second-bed', 'kin', 'across the loft, by the stair head'),
        t('table', 'small table', 'table', {'against': 's', 'in': 'zone:A', 'along': .02}, 'within reach of the oven', user=kin, must=True),
        seat('seat-1', 'table', 'right', me), seat('seat-2', 'table', 'front', 'kin'),
        on('food', BARREL, 'e', 'A', .12, 'meal and dried fish', 'container', owner=kin, contents='food', lock=0, must=True), on('water', 'wide jar', 'w', 'A', .98, 'water, for the pot and for burns'),
        t('clothes', CHEST, 'container', {'against': 'e', 'in': 'zone:B', 'along': .6}, 'clothes and the forge\'s money', owner=me, contents='household', lock=1, must=True),
        hung('aprons', 'cloak pegs', 'w', 'A', .3, 1.55, 'the leather apron comes off here'), hung('pans', 'flat basket', 'w', 'A', .62, 1.75, 'bread is turned out on this'),
        t('loft-mat', RUG, 'dressing', {'at': 'berth-1', 'side': 'front', 'gap': .02}, 'boards are loud under claws'),
        on('loft-basket', 'lidded basket', 'e', 'B', .25, 'bedding for guests'), hung('loft-cloth', 'woven panel', 'n', 'B', .5, 1.35, 'their marriage cloth'),
        goods('tools', 'ledge-1', 'tools', me, 'full', 'files, tongs and a blade being fitted'), goods('meal', 'table', 'kitchen', kin, 'some', 'the meal'), goods('cups', 'shelf-1', 'household', kin, 'full', 'cups and bowls'),
        goods('folded', 'clothes', 'household', kin, 'few', 'a folded shawl')],
        left_free=[free('oven-front', 'zone:A', 'the oven is worked from here')])


def elder_east():
    """The second elder's house, where things that were stolen are brought and claimed. The bench faces a chest with a good lock; the
    household's own table is behind the painted pier and the ledge under the morning light is only for writing."""
    me, kin = 'the elder', 'the household'
    return dict(things=[
        bed(1, me, 'the drier wall'), bed(2, 'kin of the elder', 'nearest the hearth'),
        on('claims', CHEST, 'w', 'A', .55, 'what was stolen and waits for its owner', 'container', owner=me, contents='stock', lock=3, serves=['stolen-goods'], must=True),
        by('claims-basket', 'lidded basket', 'claims', 'right', 'small finds, in a sealed basket', 'w', 'A'),
        on('table', 'small table', 'n', 'A', .3, 'the household eats by the hearth', 'table', user=kin, must=True), seat('seat-1', 'table', 'front', me), seat('seat-2', 'table', 'right', 'kin of the elder'),
        t('write-seat', STOOL, 'seat', {'at': 'ledge-2', 'side': 'front', 'gap': .1, 'slide': .2}, 'the ledge is the desk', user=me, must=True),
        on('papers', 'open shelf', 's', 'C', .97, 'claims, year by year', user=me, must=True), on('scrolls', 'scroll chest', 'e', 'C', .6, 'the sealed ones'),
        on('clothes', CHEST, 'e', 'A', .97, 'clothes and savings', 'container', owner=kin, contents='household', lock=0, must=True),
        t('jar', 'tall jar', 'store', {'corner': 'nw', 'in': 'zone:A', 'back': 'w'}, 'drinking water'),
        hung('cloth', 'woven panel', 's', 'A', .45, 1.45, 'the five laws of the quarter, woven'), hung('pegs', 'cloak pegs', 'n', 'A', .85, 1.55, 'callers\' cloaks'),
        hung('star', 'woven star', 'n', 'B', .5, 1.75, 'over the elder\'s bed'), t('mat', RUG, 'dressing', {'at': 'berth-1', 'side': 'front', 'gap': .02}, 'by the bed'),
        t('caller-mat', RUG, 'dressing', {'at': 'ledge-1', 'side': 'front', 'gap': .15}, 'callers sit with their feet dry'),
        goods('register', 'ledge-2', 'papers', me, 'full', 'the register of claims'), goods('files', 'papers', 'papers', me, 'full', 'claims, year by year'), goods('meal', 'table', 'kitchen', kin, 'some', 'bowls and a pot'),
        goods('bowls', 'shelf-1', 'kitchen', kin, 'full', 'crocks and oil'), goods('token', 'claims', 'papers', me, 'few', 'the tag of the last thing brought in')],
        left_free=[free('floor', 'zone:A', 'two claimants stand here with the elder between them')])


def carvers_homes():
    """Two carver households. The west one works at home, so its floor holds a carving bench and its beds are plain. The east one sells more
    than it carves: a longer table, a locked chest and a woven cloth, all placed where the hatchway shows them to the neighbours."""
    a, b = 'the western household', 'the eastern household'
    return dict(things=[
        bed(1, 'the elder carver', 'along the bank'), bed(2, 'the carver\'s kin', 'along the bank'), bed(3, 'the eastern carver', 'along the bank'), bed(4, 'the eastern carver\'s kin', 'by the lamp'),
        t('table-w', 'small table', 'table', {'against': 's', 'in': 'zone:A', 'along': .72}, 'pushed aside when there is carving to do', user=a, must=True), seat('w-1', 'table-w', 'front', 'the elder carver'), seat('w-2', 'table-w', 'left', 'the carver\'s kin'),
        on('bench', 'work table', 'w', 'A', .98, 'the carving bench, by the door for the light', 'table', user=a, must=True), 
        on('chest-w', CHEST, 's', 'C', .5, 'clothes and the patterns', 'container', owner=a, contents='household', lock=0, must=True), on('food-w', BARREL, 'n', 'A', .75, 'meal and dried roots', 'container', owner=a, contents='food', lock=0),
        t('table-e', 'work table', 'table', {'against': 'n', 'in': 'zone:B', 'along': .72}, 'a longer table than the neighbours have', user=b, must=True), seat('e-1', 'table-e', 'front', 'the eastern carver'), seat('e-2', 'table-e', 'right', 'the eastern carver\'s kin'),
        on('chest-e', CHEST, 'e', 'B', .32, 'the good cloth and the money', 'container', owner=b, contents='household', lock=2, must=True), by('jar-e', 'tall jar', 'chest-e', 'right', 'oil, bought by the jar', 'e', 'B'),
        on('food-e', BARREL, 'e', 'B', .95, 'meal and smoked fish', 'container', owner=b, contents='food', lock=0),
        hung('cloth-e', 'woven panel', 'n', 'B', .1, 1.45, 'seen through the hatch'), hung('pegs-w', 'cloak pegs', 'e', 'C', .6, 1.5, 'work smocks'), hung('star-e', 'woven star', 'e', 'D', .5, 1.75, 'over the beds'),
        hung('tray-w', 'flat basket', 'n', 'A', .95, 1.75, 'the bread tray'), t('mat-e', RUG, 'dressing', {'at': 'berth-3', 'side': 'front', 'gap': .02}, 'only this side has mats'), t('mat-e2', RUG, 'dressing', {'at': 'berth-4', 'side': 'front', 'gap': .02}, 'only this side has mats'),
        goods('carving', 'bench', 'tools', a, 'full', 'a half cut serpent and the chisels'), goods('meal-w', 'table-w', 'kitchen', a, 'few', 'a pot and two spoons'), goods('meal-e', 'table-e', 'kitchen', b, 'full', 'more dishes than two people need'),
        goods('stones', 'ledge-1', 'tools', a, 'some', 'pattern stones'), goods('cloth', 'chest-e', 'household', b, 'few', 'cloth folded where it shows')],
        left_free=[free('hatch', 'zone:A', 'the hatchway between the houses is kept clear, whatever they say of each other')])


def market_homes():
    """Two stallkeeper families and the well they share. The west family sells food and its room is half larder; the east family sells cloth
    and has three beds, a mat and a chest of stock. The well room belongs to both, and holds only what is used at water."""
    a, b = 'the western family', 'the eastern family'
    return dict(things=[
        bed(1, 'the western stallkeeper', 'behind the screen'), bed(2, 'the eastern stallkeeper', 'the quiet corner'), bed('children-east', 'the eastern children', 'where the mother can see them'),
        t('table-w', 'small table', 'table', {'against': 'w', 'in': 'zone:A', 'along': .63}, 'by the way to the well', user=a, must=True), seat('w-1', 'table-w', 'front', 'the western stallkeeper'), seat('w-2', 'table-w', 'left', 'kin of the stallkeeper'),
        t('table-e', 'small table', 'table', {'against': 'n', 'in': 'zone:B', 'along': .58}, 'under the window', user=b, must=True), seat('e-1', 'table-e', 'front', 'the eastern stallkeeper'), seat('e-3', 'table-e', 'right', 'the eastern children'),
        t('stock-1', 'tall jar', 'store', {'against': 'n', 'in': 'zone:A', 'along': .04}, 'tomorrow\'s stall'), by('stock-2', BARREL, 'stock-3', 'right', 'meal, for the stall and the pot', 'n', 'A', 'container', owner=a, contents='food', lock=0), by('stock-3', 'wide basket', 'stock-1', 'right', 'greens', 'n', 'A'),
        on('chest-w', CHEST, 's', 'A', .35, 'clothes and coin', 'container', owner=a, contents='household', lock=0, must=True),
        on('cloth-stock', CHEST, 'e', 'B', .56, 'cloth for the stall', 'container', owner=b, contents='stock', lock=1, must=True), by('cloth-basket', 'lidded basket', 'cloth-stock', 'right', 'thread and ends', 'e', 'B'),
        t('pitcher', 'tall jar', 'store', {'corner': 'nw', 'in': 'zone:W', 'back': 'n'}, 'filled at the cistern'), t('wash', 'wide basket', 'store', {'corner': 'se', 'in': 'zone:W', 'back': 's'}, 'the wash of both houses'),
        hung('aprons', 'cloak pegs', 'n', 'A', .97, 1.55, 'stall aprons'), hung('cloth-1', 'woven panel', 's', 'B', .75, 1.4, 'this season\'s pattern'), hung('tray', 'flat basket', 's', 'A', .3, 1.75, 'the stall tray'),
        t('mat-e', RUG, 'dressing', {'at': 'children-east', 'side': 'front', 'gap': .02}, 'the children play here'),
        goods('meal-w', 'table-w', 'kitchen', a, 'some', 'supper'), goods('meal-e', 'table-e', 'kitchen', b, 'some', 'bowls and a toy boat'), goods('washing', 'ledge-1', 'household', b, 'few', 'soap and a scrubbing stone'), goods('crocks', 'ledge-2', 'kitchen', a, 'some', 'crocks drying')],
        left_free=[free('well', 'zone:W', 'rain falls through here')])


def quarry_house():
    """The crew's lodge. Four sleep in two built bunks on their own woven mats, one pair at each end so that two shifts do not wake each other. They eat in the middle
    and share one chest; everything else is boots, picks and rope."""
    crew = 'the crew'
    return dict(things=[
        on('table', 'work table', 's', 'A', .63, 'the crew eats together once a day', 'table', user=crew, must=True), t('bench', 'bench', 'seat', {'at': 'table', 'side': 'front'}, 'one long seat for four', user=crew, must=True),
        on('crew-chest', CHEST, 'e', 'A', .3, 'wages, held in common', 'container', owner=crew, contents='household', lock=2, must=True),
        on('boots', 'open shelf', 's', 'A', .97, 'boots and gloves dry here', user=crew, must=True), by('rope', 'wide basket', 'boots', 'left', 'rope and wedges', 's', 'A'), on('food', BARREL, 's', 'A', .1, 'the crew\'s meal', 'container', owner=crew, contents='food', lock=0),
        by('water', 'tall jar', 'food', 'left', 'water', 's', 'A'), hung('packs', 'cloak pegs', 's', 'A', .24, 1.55, 'packs'), 
        goods('meal', 'table', 'kitchen', crew, 'full', 'one pot and four bowls'), goods('gear', 'boots', 'tools', crew, 'full', 'boots, gloves and wedges'), goods('keepsakes', 'shelf-1', 'household', crew, 'some', 'a carved toy, a flute, a letter')],
        left_free=[free('walk', 'zone:A', 'the walk between the bunks')])


def quarry_bunks():
    """The porters' wing. Each stall is a stone bed with its mat and whatever its sleeper carried in; the one table is by the door, and the chest by the ropes holds
    what the quarry lends out."""
    me = 'the porters'
    return dict(things=[
        bed('spare-bed', 'a lodger', 'by the fire and out of the stalls, for whoever the rain keeps'),
        on('loan', CHEST, 'w', 'A', .1, 'gloves, lamps and hooks lent to porters', 'container', owner='the quarry', contents='stock', lock=1, must=True), by('ropes', 'wide basket', 'loan', 'right', 'coiled rope', 'w', 'A'),
        on('table', 'work table', 'n', 'A', .505, 'the middle stall has no bed: they eat there at any hour', 'table', user=me, must=True), 
        
        on('bench', 'back bench', 'w', 'A', .7, 'the one seat, facing the fire', 'seat', user=me, must=True), hung('pegs-2', 'cloak pegs', 'e', 'A', .3, 1.55, 'carrying straps'), on('food', BARREL, 's', 'A', .75, 'hard bread and fish', 'container', owner='the quarry', contents='food', lock=0), by('water', 'tall jar', 'food', 'right', 'water', 's', 'A'),
        hung('pegs-1', 'cloak pegs', 's', 'A', .95, 1.55, 'wet cloaks'), 
        goods('meal', 'table', 'kitchen', me, 'some', 'bread, a jug and dice'), goods('lent', 'loan', 'tools', 'the quarry', 'few', 'a lamp left to be filled')],
        left_free=[free('walk', 'zone:A', 'loads are carried through at all hours')])


def hunters_house():
    """The hunters' lodge. Wet work is by the drain, food and seats are on the dry side, and all three sleep on the raised floor with their
    own kit at hand. The trophies have a wall to themselves."""
    me = 'the hunters'
    return dict(things=[
        bed(1, 'a hunter', 'on the dry floor'), bed(2, 'a hunter', 'on the dry floor'), bed('third-bed', 'a guest hunter', 'the middle place, for whoever joins them'),
        t('flesh', 'work table', 'table', {'against': 'w', 'in': 'zone:A', 'along': .82}, 'skins are cut and scraped here', user=me, serves=['tanning'], must=True),
        on('skins', CHEST, 'w', 'A', .2, 'dressed skins', 'container', owner=me, contents='stock', lock=1, must=True), by('salt', BARREL, 'skins', 'left', 'salt', 'w', 'A', 'container', owner=me, contents='food', lock=0),
        t('table', 'small table', 'table', {'against': 's', 'in': 'zone:A', 'along': .27}, 'they eat what they catch', user=me, must=True), seat('seat-1', 'table', 'left', me), seat('seat-2', 'table', 'right', me),
        t('jar', 'tall jar', 'store', {'corner': 'se', 'in': 'zone:A', 'back': 'e'}, 'water'), on('kit', CHEST, 'e', 'B', .97, 'snares, spare strings and coin', 'container', owner=me, contents='household', lock=1, must=True),
        hung('trophy', 'feather hanging', 'w', 'A', .5, 1.6, 'the wading bird that nearly got away'), hung('bows', 'cloak pegs', 's', 'A', .62, 1.5, 'bows and quivers'), hung('nets', 'woven panel', 'n', 'B', .35, 1.35, 'a net, mended and kept'),
        t('mat', RUG, 'dressing', {'at': 'third-bed', 'side': 'front', 'gap': .02}, 'shared by all three'),
        goods('knives', 'flesh', 'tools', me, 'full', 'knives, pegs and a fresh skin'), goods('meal', 'table', 'kitchen', me, 'some', 'roast fowl and a jug'), goods('snares', 'ledge-1', 'tools', me, 'some', 'snares being mended')],
        left_free=[free('drain-side', 'fleshing-stand', 'a carcass is laid out by the drain')])


ROOMS = dict(GamMeeshHouse=gam_meesh, ElderEast=elder_east, CarversHomes=carvers_homes, MarketHomes=market_homes, QuarryHouse=quarry_house, QuarryBunks=quarry_bunks, HuntersHouse=hunters_house,
             ApothecaryStores=apothecary_stores, CartStore=cart_store, CarversYard=carvers_yard, FruitReturn=fruit_return, LowWatch=low_watch, HighWatch=high_watch,
             Wheelwright=wheelwright, SmokeHouse=smoke_house)

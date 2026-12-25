"""What each trade of Thorn keeps where it works. A row: the bench, whether its worker sits, what stands beside it, what lies on it, what hangs over it.

Bench: 'small', 'work', 'floor' (the work is done on the ground, on a mat) or None (it needs a thing the table does not have yet: said in `wants`).
"""
B, CR, TJ, WJ, LB, WB = 'store barrel', 'crate', 'tall jar', 'wide jar', 'lidded basket', 'wide basket'
EAR, MIR, BAS, STAR, FLAT = 'drying elves ear', 'drying frost mirriam', 'hanging basket', 'woven star', 'flat basket'
#      trade              bench    sits  beside it                                                     on it                                   over it or on the wall
TRADE = {
 'wheelwright':          ('work', False, [(CR, 'spokes, cut and drying'), (B, 'tar and grease')], 'draw-knives, hubs half cut', None),
 'bowyer':               ('work', False, [(CR, 'staves of swamp oak, drying'), (LB, 'feathers for fletching')], 'draw-knives and a bow half shaved', None),
 'digger':               ('work', True, [(CR, 'finds not yet cleaned'), (TJ, 'lamp oil')], 'brushes, a lamp and lockpicks', None),
 'lost property':        ('small', True, [(LB, 'gloves and hats'), (WB, 'shoes, none of them a pair')], 'a ring, a purse and one glove', None),
 'grain sampler':        ('work', True, [(LB, 'samples, a basket to a landing'), (WB, 'sweepings')], 'bowls of grain and a tally', None),
 'kit mender':           ('small', True, [(CR, 'straps and buckles'), (WB, 'rags')], 'leather, wax and a dented helm', None),
 'weight checker':       ('small', True, [('scroll chest', 'the book of the balance')], 'weights in order and a small file', None),
 'field papers':         ('small', True, [('scroll chest', 'field claims')], 'a field map and a knotted cord', None),
 'seed sorter':          ('small', True, [(LB, 'seed, picked over'), (WB, 'chaff')], 'seed in heaps, good and bad', None),
 'scales':               ('small', True, [(CR, 'moon sugar in plain crates'), (LB, 'empty purses')], 'scales, a tally and small coin', None),
 'day board':            ('work', False, [(LB, 'sickles, lent by the day'), (WB, 'wading sandals')], 'tally sticks and chalk', None),
 'cloth mender':         ('small', True, [(LB, 'clothes waiting to be mended'), (WB, 'scraps sorted by colour')], 'needles, thread, a coat in pieces', None),
 'scribe for hire':      ('small', True, [('scroll chest', 'copies of what was written for whom'), (LB, 'spoiled paper, kept for its backs')], 'ink, pens and a letter begun', None),
 'lamp trimmer':         ('small', True, [(TJ, 'lamp oil'), (CR, 'lamps brought in from the lane')], 'wicks, shears, a lamp in pieces', None),
 'meal sifter':          ('work', False, [(B, 'meal from the old mill'), (WB, 'bran')], 'sieves and a scoop', BAS),
 'salt packer':          ('work', False, [(WJ, 'salt, sealed with wax'), (TJ, 'coarse salt'), (CR, 'jars for the quay')], 'scoops and a small scale', None),
 'candle maker':         ('small', False, [(B, 'tallow'), (LB, 'candles by the dozen')], 'wicks and a dipping pan', None),
 'laundry':              ('small', False, [(B, 'rinsing water'), (WB, 'wet cloth'), (LB, 'dry cloth, folded')], 'soap and a beating stick', None),
 'eel trap maker':       ('floor', True, [(WB, 'traps ready for the canal'), (LB, 'split withies')], None, FLAT),
 'mat weaver':           ('floor', True, [(LB, 'dyed rush'), (WB, 'plain rush')], None, STAR),
 'sail stitcher':        ('work', True, [(CR, 'canvas by the bolt'), (WB, 'twine and tarred rope')], 'palm, needles and a torn sail', None),
 'locksmith':            ('small', True, [(CR, 'locks sent in for keys'), (LB, 'scrap brass')], 'files, blanks and a lock laid open', None),
 'spice grinder':        ('work', False, [(WJ, 'pepper'), (LB, 'bark and seed')], 'mortars and sieves', MIR),
 'dyer':                 ('work', False, [(TJ, 'red madder'), (TJ, 'indigo'), (WJ, 'alum')], 'dye cakes and stirring sticks', None),
 'wood carver':          ('work', False, [(CR, 'blanks of swamp oak'), (WB, 'shavings for the fire')], 'gouges and a panel half cut', None),
 'cobbler':              ('small', True, [(LB, 'shoes to be fetched'), (WB, 'leather scraps')], 'awl, last and a boot without its sole', None),
 'incense roller':       ('small', True, [(WJ, 'resin dust'), (LB, 'rolled sticks')], 'resin, bark and rolling board', EAR),
 'stone carver':         ('work', False, [(CR, 'small panels, face down'), (WB, 'stone chips')], 'chisels, a fret begun', None),
 'bead stringer':        ('small', True, [(LB, 'beads by colour'), (WB, 'shell to be drilled')], 'thread, a bow drill, a necklace half strung', None),
 'basket weaver':        ('floor', True, [(LB, 'finished'), (WB, 'finished'), (WJ, 'water for the withies')], None, FLAT),
 'net mender':           ('small', True, [(WB, 'a net to be mended'), (LB, 'floats')], 'twine, needles of bone', BAS),
 'reed splitter':        ('work', False, [(LB, 'split reed'), (WB, 'reed ends for the fire')], 'knives and a splitting block', None),
 'cloth dryer':          (None, False, [(WB, 'wet cloth'), (LB, 'dry cloth')], None, None),
 'fish smoker':          ('work', False, [(B, 'fish in brine'), ('firewood', 'alder for the smoke')], 'knives and split fish', MIR),
 'tile painter':         ('small', True, [(WJ, 'blue glaze'), (CR, 'fired tiles')], 'brushes, a tile with its pattern pricked out', None),
 'hide scraper':         ('work', False, [(B, 'lime water'), (WB, 'scraped hair')], 'scrapers and pegs', None),
 'herb seller':          ('small', True, [(LB, 'dried leaf'), (WB, 'fresh this morning')], 'bunches tied with grass', EAR),
 'fishmonger':           ('work', False, [(B, 'the morning\'s fish'), (WB, 'shellfish'), (LB, 'salt')], 'knives and a scaling board', None),
 'basket maker':         ('floor', True, [(LB, 'finished'), (WB, 'finished')], None, FLAT),
 'pot mender':           ('small', True, [(WJ, 'pots with a crack'), (LB, 'rivets and wire')], 'glue, wire, a jar in three pieces', None),
 'tutor':                ('small', True, [('scroll chest', 'copybooks'), (LB, 'slates')], 'a child\'s letters, corrected', None),
 'boat builder':         ('work', False, [(CR, 'planks and pegs'), (B, 'pitch')], 'adze, plane, a rib marked out', None),
 'boat tackle maker':    ('work', False, [(WB, 'rope'), (CR, 'blocks')], 'splicing tools', None),
 'work bench':           ('work', False, [(WB, 'offcuts')], 'the tools of the house', None),
 'spinning':             ('small', True, [(LB, 'spun thread'), (WB, 'fleece')], 'spindle and carding combs', None),
 'boat tackle':          ('work', False, [(WB, 'rope'), (CR, 'a ferry pump in pieces')], 'splicing tools', None),
 'drying place':         (None, False, [(WB, 'washing to be hung')], None, None),
 'drying racks':         (None, False, [(WB, 'what is ready to come down')], None, None),
 'drying rack':          (None, False, [(WJ, 'salt for the hides')], None, None),
 'drying rail':          (None, False, [(WB, 'cloth to be hung')], None, None),
 'sorting table':        ('work', True, [(LB, 'clear resin'), (WB, 'bark and dirt picked out')], 'lumps of resin by colour', None),
 "healer's table":       ('work', False, [(LB, 'clean linen'), (WJ, 'boiled water')], 'bandages, bowls, a saw kept covered', EAR),
 'repair bench':         ('work', True, [(WB, 'rope to be spliced'), (LB, 'cord by thickness')], 'cord, wax and a fid', None),
 'offerings':            ('small', False, [], 'fruit, a candle, a folded prayer', None),
}
KEPT = {'work bench', 'spinning', 'boat tackle', 'drying place', 'drying racks', 'drying rack', 'drying rail', 'sorting table', "healer's table", 'repair bench', 'offerings', 'alchemy table', 'quench trough', 'shield rest', 'shelf', 'cell', 'confiscation store', 'evidence and stolen goods', 'strongroom', 'carved stone'}


def hang(p, over, piece, why):
    """Over the work from the beams, or on the wall by it."""
    if piece in (STAR, FLAT): p.add('sign', piece, 'dressing', p.cards('hung', (.5, .25, .75), height=1.75), why)
    else: p.add('dry', piece, 'dressing', [{'over': over, 'where': w} for w in ([.15, .5], [.85, .5], [.5, .85], [.5, .15])], why)


def bench(p, q):
    k = q['role'].removesuffix(' station'); me = p.h.trade or p.folk
    if k == 'alchemy table': return still(p, q)
    if k in ('confiscation store', 'evidence and stolen goods', 'strongroom', 'cell', 'quench trough', 'shield rest', 'carved stone'):
        if k == 'confiscation store':
            a = p.add('seized', CR, 'store', [{'middle': q['id'], 'faces': f} for f in 'nsew'], 'moon sugar in plain crates'); p.add('seized', LB, 'store', [{'at': a, 'side': s} for s in ('left', 'right', 'back')], 'pipes and scales'); p.add('seized', B, 'store', [{'at': a, 'side': s} for s in ('right', 'left', 'back')], 'skooma in a wine cask')
        if k == 'quench trough': p.leave(q['id'], 'the smith turns from the fire to the water here')
        if k == 'carved stone': p.wants.append('one large carved stone, old Saxhleel work, lashed for a voyage'); p.leave(q['id'], 'the carved stone the story wants is lashed down here')
        return
    if k == 'shelf': i = p.add('ledge', 'wall shelf', 'store', [{'hung': q['id']+'-wall', 'along': 'middle', 'height': h} for h in (1.4, 1.2)]+p.cards('hung', (.5, .2, .8), height=1.4), q.get('note', ''), serves=p.serves); return
    kind, sits, beside, on, over = TRADE[k]; note = q.get('note') or k; i = None
    if kind is None: p.add('rack', 'drying rack', 'store', [{'middle': q['id'], 'faces': f} for f in 'nesw']+p.spot(q), q['note'] if q.get('note') and 'air' not in q['note'] else 'hides and cloth hang here until they are dry', must=True, serves=p.serves)
    elif kind == 'floor':
        i = p.add('mat', 'rush rug', 'dressing', [{'middle': q['id'], 'faces': f} for f in 'nsew'], f'the {k} works sitting on the ground')
    else: i = p.add('bench', ['work table', 'small table'] if kind == 'work' else ['small table'], 'table', p.spot(q), f'the {k}\'s bench, in the best light' if q['role'].endswith('station') else note, must=True, user=me, serves=p.serves)
    if i and sits and kind != 'floor': p.add('seat', 'stool', 'seat', [{'at': i, 'side': 'front'}, {'at': i, 'side': 'left'}, {'at': i, 'side': 'right'}], 'the work is done sitting', must=True, user=me)
    if i and on: p.goods(i, 'tools', me, 'some', on)
    if k == 'drying rack' and 'herb' in (q.get('note') or ''): beside = [(LB, 'dry already')]
    for n, (piece, what) in enumerate(beside):
        sides = ('left', 'right') if n % 2 == 0 else ('right', 'left'); at = i if i and kind != 'floor' else q['id']
        puts = [{'at': at, 'side': s, 'gap': .06, 'faces': 'same'} for s in sides]+p.cards(at=(.1, .9, .5))
        p.add('stock', piece, 'container' if piece == B else 'store', puts, what, **(dict(owner=me, contents='stock', lock=0) if piece == B else {}), serves=p.serves)
    if over: hang(p, i if i and kind != 'floor' else q['id'], over, f'what the {k} has finished' if over in (STAR, FLAT) else 'drying where the air is warm' if over != BAS else 'kept from the rats')


def still(p, q):
    """The resin seller's still room: a set a visitor may use, the seller's own still beside it."""
    if p.rec['building'] != 'ResinShop':          # a house's own: the set on its table, and room to work
        a = p.add('brew', 'work table', 'table', p.spot(q), q.get('note') or 'potions are made here', must=True, user=p.folk, serves=p.serves); p.add('alchemy', 'alchemy set', 'station', [{'on': a}], 'whoever makes potions', must=True, user=p.folk, serves=p.serves); return
    a = p.add('brew', 'work table', 'table', p.spot(q), 'a visitor may use it without passing the counter', must=True, user=p.folk, serves=p.serves); p.add('alchemy', 'alchemy set', 'station', [{'on': a}], 'whoever makes potions', must=True, user=p.folk, serves=p.serves)
    b = p.add('bench', 'small table', 'table', [{'at': a, 'side': s, 'gap': g} for g in (.02, .3) for s in ('left', 'right')], 'the seller\'s own work', user=p.folk); p.add('still', 'still', 'dressing', [{'on': b, 'where': [.3, .5]}], 'resin is run off slowly here', user=p.folk)
    for n, v in ((EAR, [.1, .6]), (MIR, [.9, .6])): p.add('dry', n, 'dressing', [{'over': a, 'where': v}, {'over': q['id'], 'where': v}], 'dries in the warmth of the still')


def loom(p, q):
    i = p.add('loom', 'loom', 'station', p.spot(q)+[{'middle': q['id'], 'faces': f} for f in 'nesw'], 'in light from one side', must=True, user=p.folk, serves=p.serves); p.add('seat', 'stool', 'seat', [{'at': i, 'side': 'front', 'gap': g} for g in (-.05, .05, .15)], 'whoever weaves sits to the loom', user=p.folk)
    for n, (a, w) in enumerate(((LB, 'dyed yarn'), (WB, 'yarn to be wound'))): p.add('stock', a, 'store', [{'at': q['id'], 'side': s, 'gap': .08} for s in (('left', 'right') if n else ('right', 'left'))]+p.cards(at=(.1, .9, .5)), w)

"""The larger rooms of Thorn, filled for what goes on in them: whole groups (a table with its seats and what lies on it), not single things.

MORE: interior -> [(room, kind, how many, why, what lies on it)]. Kinds are the functions below. A group on the open floor is placed midway between
the room's middle and one of its lamps or fixtures, so it stands in light and leaves the middle and the walls; a group at a wall takes any wall.
"""
B, CR, TJ, WJ, LB, WB = 'store barrel', 'crate', 'tall jar', 'wide jar', 'lidded basket', 'wide basket'
MORE = {
 'Canal09': [('1.0', 'jars', 1, 'water carried in at dawn'), ('1.0', 'hang', 2, 'woven by someone in the house'), ('0.0', 'jars', 1, 'oil and pickles'), ('1.0', 'store', 1, 'what the boat brought')],
 'ThornPalace': [('0.0', 'hang', 6, 'one for each family that sits here'), ('0.0', 'mat', 2, 'so forty pairs of boots are not heard'), ('0.0', 'lamp', 4, 'hearings run past dusk'), ('0.1', 'hang', 4, 'gifts from the paddies'), ('0.1', 'lamp', 2, 'lit for a dinner'), ('0.0', 'board', 2, 'families write out their claims before they are heard', 'papers'), ('0.0', 'wait', 6, 'people come early and wait all morning'), ('0.0', 'shelf', 3, 'land records, a shelf for each quarter', 'papers'), ('0.0', 'jars', 2, 'water for whoever waits'), ('0.0', 'desk', 2, 'a clerk takes down each petition'),
                 ('0.1', 'dine', 3, 'council dinners: the families sit by paddy, not by rank', 'kitchen'), ('0.1', 'shelf', 3, 'dishes for forty', 'kitchen'), ('0.1', 'cask', 2, 'rice wine for the table'), ('0.1', 'wait', 3, 'for whoever has eaten'), ('0.1', 'jars', 2, 'water and oil'),
                 ('0.2b', 'board', 1, 'two families can lay two maps side by side', 'papers'), ('0.2b', 'shelf', 2, 'claims by paddy', 'papers'), ('0.2', 'wait', 1, 'a guest who has come to talk'), ('0.2c', 'store', 1, 'a guest\'s baggage')],
 'MerchantHall': [('0.0', 'board', 3, 'a broker\'s table: whoever sits is open for business', 'for sale'), ('0.0', 'pile', 3, 'sold this morning, not yet fetched'), ('0.0', 'shelf', 2, 'samples, a shelf to a house', 'for sale'), ('0.0', 'wait', 2, 'porters wait to be hired'), ('0.1', 'desk', 2, 'two clerks copy each bargain', 'papers'), ('0.1', 'board', 2, 'a bargain is finished sitting down', 'papers'), ('0.1', 'shelf', 3, 'bargains by year', 'papers'), ('0.1', 'wait', 2, 'the other side waits here')],
 'StoneMarket': [('0.0', 'stall', 1, 'a third pitch, let when trade is good', 'for sale'), ('0.0', 'pile', 2, 'waiting for the balance'), ('0.0', 'jars', 1, 'measures of oil and grain'), ('0.0', 'cask', 1, 'proof weights for barrels')],
 'Nine': [('0.0', 'mat', 2, 'for whoever kneels to one god alone'), ('0.0', 'lamp', 4, 'lit for each hour of prayer'), ('0.0', 'offer', 1, 'bread and candles are left here', 'offerings'), ('0.0', 'wait', 1, 'the priest hears people here')],
 'SaintRoris': [('0.0', 'mat', 4, 'a pilgrim kneels here'), ('0.0', 'lamp', 3, 'a light bought by a family for its dead'), ('0.0', 'wait', 2, 'for those who cannot kneel'), ('0.0', 'jars', 1, 'oil given by the quays'), ('0.0', 'offer', 1, 'more is left than the altar can hold', 'offerings')],
 'SaintRorisReturn1': [('0.0b', 'board', 1, 'vestments are mended and folded here', 'household'), ('0.0b', 'shelf', 1, 'the saint\'s days, a robe for each', 'household'), ('0.0d', 'store', 1, 'blankets for pilgrims'), ('0.0', 'cask', 1, 'rice given by the gangs')],
 'GuildGranary': [('2.0', 'pile', 2, 'sewn and ready for the ships'), ('2.0', 'store', 2, 'sacks to be mended'), ('0.0', 'store', 1, 'empty sacks'), ('1.0', 'pile', 1, 'just carried up')],
 'SaltriceQueen': [('0.0', 'pile', 2, 'cargo for the next port, lashed'), ('0.0', 'cask', 2, 'ballast that can be drunk'), ('0.1b', 'store', 1, 'a sailor\'s bundle'), ('0.0b', 'store', 1, 'everything one sailor owns')],
 'OldKeep': [('0.3', 'cask', 1, 'rainwater'), ('0.3', 'wait', 1, 'the long watch is sat out'), ('0.1', 'wait', 1, 'whoever is being asked questions'), ('0.1', 'shelf', 1, 'closed cases', 'papers'), ('1.0', 'store', 1, 'lanterns to be trimmed'), ('0.2', 'jars', 1, 'the sergeant drinks only water')],
 'OldKeepReturn1': [('1.1', 'kit', 2, 'one guard\'s kit, squared away'), ('1.1b', 'kit', 2, 'one guard\'s kit, not squared away'), ('0.1', 'kit', 2, 'one guard\'s kit'), ('0.1b', 'kit', 1, 'one guard\'s kit'), ('1.1', 'board', 1, 'dice, when the sergeant is out', 'household'), ('1.0', 'wait', 2, 'those who have been hit sit down'), ('1.0', 'store', 1, 'padding and wrapped sticks'), ('0.0b', 'store', 1, 'straps and buckles'), ('0.1', 'pair', 1, 'boots are cleaned here')],
 'OldKeepReturn1.1': [('2.1', 'kit', 2, 'one guard\'s kit'), ('2.1b', 'kit', 1, 'one guard\'s kit'), ('2.1', 'pair', 1, 'two friends from one lane')],
 'TollClerk': [('1.0', 'desk', 1, 'the second copy is made here', 'papers'), ('1.0', 'wait', 2, 'carters wait for their paper'), ('1.0', 'store', 1, 'seized for want of a stamp')],
 'TollClerkReturn1': [('0.0', 'shelf', 2, 'tolls by year', 'papers')],
 'Ulvarys': [('0.1', 'desk', 1, 'a third clerk in harvest', 'papers'), ('0.1', 'shelf', 2, 'ledgers by ship', 'papers'), ('0.1', 'board', 1, 'coin is counted twice, by two people', 'papers'), ('0.1', 'pile', 1, 'light goods, kept dry up here'), ('2.0', 'pair', 1, 'the watchmen eat between rounds'), ('0.0', 'pile', 1, 'cloth for Tear')],
 'WestForge': [('0.0', 'wait', 1, 'whoever waits for a hinge'), ('0.0', 'shelf', 1, 'finished ironwork', 'for sale'), ('0.0', 'store', 1, 'to be collected'), ('0.1', 'store', 1, 'rice and dried fish'), ('1.0', 'cask', 1, 'water, always'), ('1.0', 'store', 1, 'scrap to be drawn out again')],
 'ConclaveOne': [('0.0', 'desk', 1, 'the enchanter reads with one hand on the page', 'papers'), ('0.0', 'shelf', 2, 'scrolls in the order they were learned', 'for sale'), ('0.0', 'jars', 1, 'salts, kept dry'), ('0.0', 'wait', 1, 'buyers are made to wait')],
 'Canal25': [('0.0', 'shelf', 1, 'cups and lamps dug out of old floors', 'for sale'), ('0.0', 'board', 1, 'pieces are looked at under the window', 'for sale'), ('0.0', 'wait', 1, 'sellers wait for a price'), ('0.1b', 'desk', 1, 'false papers and true ones are written here', 'papers'), ('0.1b', 'store', 1, 'not for show')],
 'MothBarracks': [('0.1', 'kit', 2, 'one guard\'s kit'), ('0.0', 'kit', 1, 'one guard\'s kit')], 'MothBond': [('0.0', 'store', 1, 'blankets for the cells'), ('0.0', 'cask', 1, 'drinking water')],
 'MothArms': [('1.0', 'guard', 2, 'coats and shields that wait to be issued'), ('0.0', 'guard', 1, 'shows a buyer what the fort sells'), ('0.0', 'lamp', 1, 'so a blade can be looked over before it is paid for'), ('1.0', 'rack', 1, 'spears that have been mended', 'arms'), ('1.0', 'store', 1, 'arrow shafts'), ('0.0', 'wait', 1, 'guards wait to be issued with things'), ('0.0', 'store', 1, 'straps')],
 'Vicecanons.1': [('1.0', 'wait', 3, 'anyone may listen'), ('1.0', 'desk', 1, 'the second clerk', 'papers')], 'Vicecanons': [('0.0', 'store', 1, 'found, not claimed')],
 'HideStore': [('0.0b', 'cask', 2, 'brine'), ('0.0b', 'store', 1, 'hides coming off the salt'), ('0.1b', 'store', 1, 'furs, for people who can pay')],
 'DockTavern': [('1.0', 'pair', 1, 'two people who do not want to be joined', 'kitchen'), ('0.0', 'jars', 1, 'oil and vinegar'), ('1.1b', 'store', 1, 'clean cloths'), ('1.1', 'pair', 1, 'the guest may eat upstairs')],
 'Canal03': [('0.1', 'store', 2, 'meal in lidded baskets')], 'Canal02': [('0.0', 'shelf', 2, 'books by the shelf, in no order', 'papers'), ('0.0', 'pair', 1, 'a buyer reads before paying', 'papers')], 'Canal27.1': [('1.0', 'pair', 1, 'a patient and a visitor')], 'Canal23': [('0.2', 'store', 1, 'dry clothes')], 'Canal18': [('1.0', 'store', 1, 'crab baskets'), ('0.0', 'store', 1, 'nets')],
 'Canal28': [('1.1', 'store', 1, 'Keelo\'s boats, from when Keelo was small')], 'TwoLanterns': [('1.1b', 'store', 1, 'winter blankets'), ('0.1b', 'pair', 1, 'a guest can eat out of sight'), ('0.1', 'store', 1, 'clean clothes in several sizes')], 'TwoLanternsReturn1': [('1.1', 'store', 1, 'spare bedding'), ('1.1', 'pair', 1, 'the elder and whoever is visiting')],
 'NineReturn1.1': [('2.0', 'store', 2, 'things lodgers left')], 'ResinShop': [('1.0', 'stall', 1, 'cakes of resin a buyer may smell and touch', 'for sale'), ('0.1', 'store', 1, 'clothes that do not smell of resin'), ('1.0', 'wait', 1, 'the sick sit while it is mixed')], 'Riana.1': [('1.0', 'wait', 2, 'late comers'), ('1.0', 'shelf', 1, 'cups for forty', 'kitchen')], 'Riana': [('0.0', 'pair', 1, 'two readers, or one with a large book', 'papers')],
}


def mids(p):
    """Spots on the open floor: midway between the room's middle and each lamp and fixture, the far ones first."""
    x = [q for q in p.here if q['role'] in ('light', 'bench', 'waiting bench', 'dresser', 'stores', 'desk', 'hearth', 'altar', 'counter')]; n = p.h.s % max(len(x), 1); x = x[n:]+x[:n]
    return [{'middle': [p.zone, q['id']], 'faces': f} for f in p.h.long(None)[:2] for q in x]+[{'middle': p.zone, 'faces': f} for f in 'ns']


def lies(p, i, kind, why): p.goods(i, kind, p.folk, 'some', why) if kind else None
def board(p, why, on=None, piece=('work table', 'small table'), n=4, puts=None):
    from furnishing import seats
    i = p.add('table', list(piece), 'table', puts or mids(p), why, user=p.folk); seats(p, i, n); lies(p, i, on, why); return i
def pair(p, why, on=None): return board(p, why, on, ('small table',), 2, mids(p)+p.cards(at=(.3, .7, .1, .9)))
def dine(p, why, on=None):
    from furnishing import seats
    a = p.add('table', 'work table', 'table', mids(p), why, user=p.folk); b = p.add('table', 'work table', 'table', [{'at': a, 'side': s, 'gap': .0} for s in ('left', 'right')], 'set end to end with the other', user=p.folk)
    for t in (a, b): seats(p, t, 4, sides=('front', 'back')); lies(p, t, on, 'dishes for the next dinner')
def desk(p, why, on='papers'):
    from furnishing import seats
    i = p.add('desk', 'small table', 'table', p.cards(at=(.3, .7, .5, .1, .9)), why, user=p.folk); seats(p, i, 1, sides=('front', 'left', 'right')); lies(p, i, on, why)
def shelf(p, why, on=None): i = p.add('shelf', ['long shelf', 'open shelf'], 'store', p.cards(at=(.25, .75, .5, .1, .9)), why); lies(p, i, on, why)
def rack(p, why, on='arms'):
    p.add('arms', 'weapon rack', 'store', p.cards(at=(.5, .3, .7, .15, .85)), why)
    i = p.add('rack', 'long shelf', 'store', p.cards(at=(.25, .75, .5, .1, .9)), why); lies(p, i, on, why)
def lamp(p, why, on=None): p.add('lamp', 'candle stand', 'light', p.cards(at=(.12, .88, .35, .65, .5)), why)
def guard(p, why, on=None): p.add('mail', ['armour stand', 'shield stand'], 'store', p.cards(at=(.2, .8, .5, .35, .65, .1, .9)), why)
def wait(p, why, on=None): p.add('wait', 'back bench', 'seat', p.cards(at=(.2, .8, .5, .35, .65, .1, .9)), why, user='whoever comes')
def pew(p, why, on=None): p.add('pew', 'back bench', 'seat', [w for w in mids(p)], why, user='worshippers')
def mat(p, why, on=None): p.add('mat', 'rush rug', 'dressing', mids(p), why)
def offer(p, why, on='offerings'): i = p.add('table', 'small table', 'table', p.cards(at=(.5, .3, .7, .15, .85)), why); lies(p, i, on, why)
def store(p, why, on=None): k = p.h.turn([(LB, WB), (CR, LB), (WB, WJ), (CR, WB)]); a = p.add('kept', k[0], 'store', p.cards(at=(.08, .92, .3, .7, .5)), why); p.add('kept', k[1], 'store', [{'at': a, 'side': s, 'gap': .05, 'faces': 'same'} for s in ('left', 'right')], 'beside it, the same')
def cask(p, why, on=None): a = p.add('cask', B, 'container', p.cards(at=(.06, .94, .3, .7, .5)), why, owner=p.folk, contents='food', lock=0); p.add('cask', B, 'container', [{'at': a, 'side': s, 'gap': .04, 'faces': 'same'} for s in ('left', 'right')], 'the next one', owner=p.folk, contents='food', lock=0)
def jars(p, why, on=None): a = p.add('jar', TJ, 'store', p.cards(at=(.05, .95, .35, .65)), why); [p.add('jar', k, 'store', [{'at': a, 'side': s, 'gap': .04, 'faces': 'same'} for s in S], 'the smaller one, for pouring') for k, S in ((WJ, ('left', 'right')), (TJ, ('right', 'left')))]
def kit(p, why, on=None): p.add('kit', 'household chest', 'container', p.cards(at=(.2, .8, .5, .05, .95)), why, owner=p.folk, contents='clothes', lock=1)
def pile(p, why, on=None):
    K = p.h.stack(p, dict(extent=[2, 1, 1], role='stack')); a = p.add('stack', K[0][0], 'store' if K[0][0] != B else 'container', mids(p)+p.cards(at=(.2, .8)), f'{K[0][1]}: {why}', **(dict(owner=p.folk, contents='stock', lock=0) if K[0][0] == B else {}))
    for (k, what), s in zip(K[1:], ('left', 'right', 'back')): p.add('stack', k, 'store' if k != B else 'container', [{'at': a, 'side': s, 'gap': g, 'faces': 'same'} for g in (.04, .12)], what, **(dict(owner=p.folk, contents='stock', lock=0) if k == B else {}))
def stall(p, why, on='for sale'):
    i = p.add('stall', 'work table', 'table', mids(p), why, user='a trader'); p.goods(i, on, 'a trader', 'full', p.h.pitch(p)); p.add('store', CR, 'store', [{'at': i, 'side': s, 'gap': .1} for s in ('left', 'right')], 'behind the stall')


def more(p):
    for k, kind, n, why, *on in MORE.get(p.rec['shell'], ()):
        if k == p.key:
            for _ in range(n): globals()[kind](p, why, *on)
    fill(p, next(r for r in p.rec['rooms'] if r['id'] == p.room))


def ledge(p, why, on='household'): i = p.add('ledge', 'wall shelf', 'store', p.cards('hung', (.5, .2, .8, .35, .65, .05, .95), height=1.4)+p.cards('hung', (.5, .2, .8), height=1.7), why); p.goods(i, on, p.folk, 'some', 'small things in daily use')
def hang(p, why, on=None):
    """Something of their own on a bare wall."""
    k = p.h.turn(['woven panel', 'flat basket'] if p.hand not in ('reed', 'mixed') else ['flat basket', 'woven star', 'woven panel', 'flat basket', 'feather hanging']); a = p.add('sign', k, 'dressing', [q for v in ((1.5, 1.35) if k == 'woven panel' else (1.7, 1.9)) for q in p.cards('hung', (.5, .25, .75, .1, .9, .4, .6), height=v)], why)
def herbs(p, why, on=None):
    q = next((q for q in p.here if q['role'] in ('hearth', 'open hearth', 'table', 'counter', 'dresser')), None); p.add('dry', p.h.turn(['drying elves ear', 'drying frost mirriam', 'hanging basket']), 'dressing', [{'over': q['id'] if q else p.zone, 'where': w} for w in ([.2, .5], [.8, .5], [.5, .8], [.5, .2], [.5, .5])], why)


def press(p, why, on=None): p.add('press', 'wardrobe' if p.hand != 'reed' else 'scroll chest', 'store', p.cards(at=(.1, .9, .5, .3, .7)), why)
def wash(p, why, on=None): p.add('wash', 'washstand', 'store', p.cards(at=(.05, .95, .3, .7)), why)
def smoke(p, why, on=None):
    if p.hand in ('reed', 'mixed') and p.rec['shell'] not in ('Canal01', 'Canal02Return1'): p.add('fish', 'drying rack', 'store', [{'at': q['id'], 'side': s, 'gap': g, 'faces': 'same'} for q in p.here if q['role'] in ('hearth', 'open hearth') for g in (.3, .6) for s in ('left', 'right')]+p.cards(at=(.2, .8, .5)), why)
    else: store(p, 'food for the week')


# what else a room of each use has, in turn, until it is as full as its size asks
REST = dict(
    bed=[('press', 'their good clothes'), ('wash', 'filled from the canal each morning'), ('ledge', 'over the bed, for what is wanted at night'), ('store', 'clothes for the other season'), ('hang', 'brought from the last house'), ('mat', 'warm underfoot'), ('jars', 'water for the night'), ('kit', 'spare bedding')],
    fire=[('herbs', 'dries in the warmth'), ('smoke', 'fish and eels, smoked over days'), ('store', 'food for the week'), ('ledge', 'within reach of the cook'), ('cask', 'water, carried in each morning'), ('hang', 'the best one, used at feasts'), ('jars', 'oil and pickled greens')],
    any=[('store', 'kept here because it is dry'), ('ledge', 'put down here and never moved'), ('hang', 'to cover a bare wall'), ('jars', 'kept cool against the stone'), ('wait', 'somewhere to sit down'), ('cask', 'filled when the boats come')])


def fill(p, r):
    """A room is as full as its size asks: about a thing to 3 square metres in a small room, to 5 in a hall."""
    want = r['area']/(2.2 if r['area'] < 45 else 3. if r['area'] < 90 else 5.)+2; have = sum(e['room'] == p.room and e['alts'] is not None for e in p.rows); roles = {q['role'] for q in p.here}
    if roles & {'cell', 'confiscation store', 'evidence and stolen goods', 'strongroom'}: return
    if not any(e['room'] == p.room and e['alts'] is None for e in p.rows): ledge(p, 'the one shelf of the room')
    L = REST['bed' if p.sleepers else 'fire' if roles & {'hearth', 'open hearth'} else 'any']; n = p.h.s % len(L)
    for i in range(16):
        if have >= want: break
        kind, why = L[(n+i) % len(L)]; globals()[kind](p, why if i < len(L) else 'the same again, by the other wall'); have = sum(e['room'] == p.room and e['alts'] is not None for e in p.rows)

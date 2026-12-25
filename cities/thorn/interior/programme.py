"""Who uses every interior of Thorn, what each room is for, and what makes each building its own.

LOOKS     colours and finishes, by name.
HOUSE     one row a building: what it is for, who built it, who holds it, how many sleep there, its look,
          its own wall (signs.py), and the rooms whose use is not plain household use.
A step is one thing with a place: a fixture that is built (fit), or a stretch of wall or floor kept free and
marked for the furnishing (docs/rooms-for-furnishing.md). Sizes are that page's.
Holders and trades are read from authority/assignments.json and the design notes named in README.md; a private
house whose holder nobody has settled says so.
"""
import math
import numpy as np
import fittings as F_
import signs
import people
import uses

F_.KIT.update({k: (None, None, v[2], v[3], bool(v[4])) for k, v in signs.SIGNS.items()})


# ------------------------------------------------------------------------------------------- one step
def S(use, role, w=None, where='any', fit=None, d=None, h=None, clear=None, note='', tall=None): return dict(use=use, role=role, w=w, where=where, fit=fit, d=d, h=h, clear=clear, note=note, tall=tall)
def M(use, role, w, d, h=.8, note='', kind=None, gap=.6): return dict(use=use, role=role, mid=(w, d), h=h, kind=kind, note=note, gap=gap)

def ROWS(use, role, w, d, note='', most=2, first=2.7, step=1.75, aisle=1.2, to='shrine', shift=0.): return dict(to=to, shift=shift, use=use, role=role, rows=(w, d), h=.9, note=note, most=most, first=first, step=step, aisle=aisle)

def BED(where='far', note=''): return S('sleep', 'berth', 2.1, where, d=.95, h=1.3, clear=.95, note=note)
def CHEST(where='party', note='', use='keep'): return S(use, 'chest', 1.2, where, d=.6, h=1.3, clear=.8, note=note)
def DRESSER(where='back', use='store', note=''): return S(use, 'dresser', 1.4, where, d=.5, h=2.05, clear=.95, tall=True, note=note)
def SHELF(where='back', use='store', note=''): return S(use, 'wall shelf', 1.5, where, d=.35, h=2.0, clear=.4, tall=True, note=note)
def BENCHWORK(use='cook', where='back', note='', w=1.6): return S(use, 'kitchen bench' if use == 'cook' else use+' bench', w, where, d=.65, h=1.0, clear=.95, note=note)
def STORES(where='corner', note='barrels, sacks and crates', w=1.5): return S('store', 'stores', w, where, d=.8, h=1.5, clear=.6, note=note)
def PEGS(note='wet clothes'): return S('enter', 'pegs', 1.0, 'near', d=.15, h=1.9, clear=.5, note=note)
def DESK(where='light', use='write', note=''): return S(use, 'desk', 1.4, where, d=.7, h=1.9, clear=.8, note=note)
def BARE(w=2.4, where='party', note='kept bare'): return S('sit', 'bare wall', w, where, d=.4, h=2., clear=.4, tall=True, note=note)
TABLE = M('eat', 'table', 1.6, .9, note='stools on both long sides')
SMALL = M('eat', 'table', 1.2, .8, note='two stools')
HEARTH = S('cook', 'hearth', where='face', fit='hearth')
OVEN = S('bake', 'oven', where='back', fit='oven')
FIRE = M('cook', 'open hearth', 1.7, 1.3, kind='firepit', gap=.75)
WASH = S('wash', 'basin', fit='basin')
SEAT = S('sit', 'bench', 1.6, 'light', 'bench')
ANCESTORS = S('pray', 'ancestor niche', where='face', fit='niche', note='the household\'s ancestor things')
def COUNTER(w=2.4, use='sell', where='face', off=.95, note=''): return dict(S(use, 'counter', w, where, 'counter', note=note), off=off)
def CAGE(role, w=2.6, d=2.2, use='keep', note='', inside=()): return dict(use=use, role=role, cage=(w, d), h=2.4, note=note, inside=inside)

HALL = [HEARTH, TABLE, BENCHWORK(), DRESSER(), STORES(), PEGS(), WASH, SEAT]
SNUG = [HEARTH, SMALL, BENCHWORK(), SHELF(), PEGS()]
BEDS = [BED(note='the couple'), ANCESTORS, BED('party', 'a child or a parent'), CHEST(note='clothes'), DESK(), SEAT]
BEDROOM = [BED(), CHEST(note='clothes'), SEAT, SHELF()]
LOFT = [BED(note='lodger or eldest child'), STORES(), CHEST(), SHELF()]
WORKROOM = [BENCHWORK('work', 'light'), STORES(), SHELF(), M('work', 'work floor', 1.6, 1.2, note='kept clear to work on')]
PARLOUR = [M('eat', 'table', 1.6, .9), SEAT, DRESSER(), BARE(note='a hanging goes here'), CHEST()]
HUT = [FIRE, BED(note='sleeping mat or bed'), DRESSER(), STORES(note='baskets and nets'), SEAT, BENCHWORK(), BED('party')]
HUTBACK = [BED(), BED('party'), STORES(), CHEST(), S('work', 'drying place', 1.5, 'light', d=.5, h=2., clear=.6)]
HUTLET = [FIRE, BED(), STORES(), CHEST()]
SHOP = [COUNTER(), DRESSER('back', 'sell'), DRESSER('back', 'sell'), STORES(), SEAT]
STORE = [STORES(w=2.0), STORES(w=2.0), STORES(), M('store', 'stack', 2.0, 1.4, 1.6, 'sacks or bales, walked round'), SHELF()]

# ------------------------------------------------------------------------------------------- looks
W = dict(white=(1., .97, .92), cream=(.95, .88, .74), sand=(.90, .74, .52), ochre=(.90, .63, .35), rose=(.88, .60, .46), rust=(.66, .33, .20), sage=(.62, .70, .50), blue=(.52, .64, .76), slate=(.42, .47, .50), umber=(.56, .42, .30), wine=(.46, .19, .16), teal=(.27, .48, .44), smoke=(.62, .57, .50), indigo=(.27, .31, .50))
def L(up, low=None, line=1.35, gilt=False, **k):
    q = dict(tint=np.array(W[up]), **k)
    if low: q.update(wash=np.array(W[low])/np.array(W[up]), line=line, gilt=gilt)
    return q


def H(use, by, holder, sleeps, look, sign=None, **rooms): return dict(use=use, by=by, holder=holder, sleeps=sleeps, look=look, sign=sign or {}, rooms={k.replace('_', '.').lstrip('r'): v for k, v in rooms.items()})
DUN, SAX, IMP, VEL, TSO, MIX = 'Dunmer', 'Saxhleel', 'Imperial', 'Dunmer (Velothi)', 'Saxhleel of old Tsonac', 'Dunmer and Saxhleel dock families'
OPEN = 'a household not yet named'

HOUSE = {
 # ------------------------------------------------ public rooms and trade
 'ThornPalace': H('the public house of the Vicecanons and field-owners: reception, council dinners, the field claims and equal rooms for a Vicecanon, the steward and guests', DUN, 'the Vicecanons and the field-owning families together', 4, L('white', 'wine', 1.7, True, field='lime', floor='dressed', border='inlay', court='wine'), {'0.0': ('channels', 6.)},
    r0_0=[S('receive', 'receiving bench', 3.2, 'face', 'counter', note='three places side by side, none higher than the others'), S('guard', 'guard post', 1.0, 'near', d=.9, h=2., clear=.6), S('guard', 'guard post', 1.0, 'near', d=.9, h=2., clear=.6), COUNTER(2.6, 'write', 'any', 1.0, 'petitions are taken here'), S('sit', 'waiting bench', 2.6, 'light', 'bench'), S('sit', 'waiting bench', 2.6, 'light', 'bench'), DRESSER('back', 'write', 'land records'), M('sit', 'open floor for receptions', 3.4, 2.4, note='kept empty'), dict(ROWS('sit', 'pew', 1.6, .66, 'the council and the public sit facing each other', first=.55, to='open floor for receptions'), ring=True), S('wash', 'basin', None, 'near', 'basin')],
    r0_1=[HEARTH, M('eat', 'dining table', 3.6, 1.2, note='seats eight; the captain of Fort Thornmoth dines here some evenings'), S('sit', 'bench', 2.6, 'light', 'bench'), S('sit', 'bench', 2.6, 'light', 'bench'), DRESSER('back', 'store', 'the good dishes'), DRESSER('back', 'store'), BENCHWORK(note='dishes are laid out here'), BARE(3.)],
    r0_2=[HEARTH, BED(note='a Vicecanon'), CHEST(), DESK(), SEAT], r0_2b=[M('write', 'map table', 2.4, 1.3, note='field maps are unrolled and claims marked'), DRESSER('back', 'write', 'claims'), DRESSER('back', 'write', 'claims'), SHELF('back', 'write', 'rolled maps'), DESK(), SEAT, BARE(3., note='the great field map hangs here')], r0_2c=[BED(note='a guest'), BED('party', 'a guest'), CHEST(), CHEST(), SEAT, DESK(), HEARTH], r0_2d=[BED(note='the steward'), BED('party', 'the factor'), DESK(), DESK(), CHEST(), CHEST(), SEAT, HEARTH]),
 'Vicecanons': H('the Vicecanons\' office: hearings, the log of land and water, evidence', DUN, 'the Vicecanons', 0, L('cream', 'umber', 1.5, floor='dressed'), {'1.0': ('board', 1.5), '0.0': ('ledge', 1.5)},
    r1_0=[S('judge', 'factor\'s bench', 2.4, 'face', 'counter', note='both claimants see each other and the factor'), S('sit', 'claimant bench', 1.6, 'light', 'bench'), S('sit', 'claimant bench', 1.6, 'party', 'bench'), M('judge', 'open floor between claimants', 1.8, 1.4), DRESSER('back', 'write', 'the log is handed over here'), DESK('light', note='the clerk')],
    r0_0=[CAGE('evidence and stolen goods', 2.4, 2., note='locked; stolen goods chest and evidence', inside=(CHEST('any', 'stolen goods'),)), DESK('light', note='the clerk of the log'), DRESSER('back', 'write'), SEAT]),
 'Riana': H('a reading room and, next door, a hall let for meetings', DUN, 'its keeper is not named', 1, L('white', 'sage', 1.1, floor='redtile'), {'0.0': ('rest', 1.8), '1.0': ('rest', 1.8)},
    r0_0=[SHELF('back', 'write', 'books'), DRESSER('back', 'write', 'books'), S('sit', 'bench', 1.3, 'light', 'bench'), DESK()], r1_0=[M('sit', 'reading table', 1.8, .9, note='stools on both long sides'), S('sit', 'bench', 1.3, 'light', 'bench'), DRESSER('back', 'write', 'books'), BED(note='the keeper, behind a hanging'), CHEST()]),
 'SaintRoris': H('the shrine of Saint Roris', VEL, 'the Temple', 0, dict(tint=(.98, .95, .9), floor='dressed', border='teal'), {},
    r0_0=[S('pray', 'altar', None, 'face', 'altar', note='the devotion point; its front stays open'), S('sit', 'kneeling bench', 1.8, 'light', 'bench'), S('sit', 'kneeling bench', 1.8, 'light', 'bench'), S('pray', 'offerings', 1.2, 'any', d=.5, h=1., clear=.8), S('wash', 'basin', None, 'near', 'basin')]),
 'SaintRorisReturn1': H('the shrine\'s priests: refectory, vestry, the healer\'s room and the dormitory', VEL, 'the Temple', 6, L('smoke', floor='dressed'), {'0.0': ('oilpans', 1.6), '0.0b': ('discs', 2.6), '0.0c': ('ledge', 2.)},
    r0_0=[HEARTH, M('eat', 'refectory table', 3.0, .9), SEAT, SEAT, BENCHWORK(), DRESSER(), WASH], r0_0b=[DESK(), DRESSER('back', 'write'), DRESSER('back', 'pray', 'vestments'), SEAT, BARE(3.), M('pray', 'robing floor', 2., 1.6, 2., 'kept clear')],
    r0_0c=[S('heal', 'berth', 2.1, 'far', d=.95, h=1.3, clear=.95, note='the sick'), S('heal', 'berth', 2.1, 'party', d=.95, h=1.3, clear=.95), S('heal', 'berth', 2.1, 'any', d=.95, h=1.3, clear=.95), WASH, DRESSER('back', 'heal'), M('heal', 'healer\'s table', 1.7, .9), SEAT],
    r0_0d=[HEARTH, BED(), BED(), BED('party'), BED('party'), BED('any'), CHEST(), CHEST(), ANCESTORS, SEAT]),
 'ConclaveOne': H('the enchanter and spell trader under the small dome', VEL, 'the Conclave\'s enchanter', 0, dict(tint=(.85, .9, 1.), floor='redtile', border='teal'), {'0.0': ('radial', 2.7)},
    r0_0=[COUNTER(2., 'sell', 'far', .95, 'scrolls and gems'), S('work', 'enchanting table', 1.8, 'any', d=1.2, h=2., clear=1.2, note='pale wall behind shows the work'), S('sell', 'roll rack', 1.6, 'back', d=.45, h=2.65, clear=.9, tall=True, note='scrolls by school, the dear ones high'), DRESSER('back', 'sell'), BED('far', 'the enchanter, behind a hanging'), CHEST()]),
 'Votives': H('lamp oil and offerings for the shrines', VEL, 'the seller is not named', 1, L('smoke', 'blue', 1.2, floor='dressed'), {'0.0': ('oilpans', 1.6)}, r0_0=[COUNTER(2., 'sell', 'face', .95, 'lamp oil and offerings'), SHELF('back', 'sell'), DRESSER('back', 'sell'), BED('far', 'the seller, behind a hanging'), CHEST(), STORES(note='oil jars')]),
 'Nine': H('the chapel of the Nine', IMP, 'the Nine\'s remaining priest', 0, dict(tint=(1., .98, .94), wash=(.50, .60, .74), line=3.3, gilt=True, field='lime', foot=('dressed', (.62, .64, .68)), arch='round', floor='redtile', border=None, ceil='painted'), {},
    r0_0=[S('pray', 'altar', None, 'face', 'altar9', note='the altar; its front stays open'), *[S('pray', 'shrine', None, 'any', 'niche9') for _ in range(5)], dict(ROWS('sit', 'pew', 1.6, .66, 'benches face the altar', most=3, first=3.4, step=1.5, aisle=1.4, to='altar'), along=True), S('pray', 'candle bank', 1.2, 'any', d=.5, h=1.2, clear=.8, note='one for each who still comes, and many for those who do not'), S('wash', 'basin', None, 'near', 'basin')], r1_0=[HEARTH, BED(note='the priest'), DESK(), DRESSER('back', 'write'), CHEST(), TABLE, STORES()]),
 'NineReturn1': H('lodgings let by the chapel', IMP, 'the Nine\'s remaining priest', 4, dict(field='lime', tint=W['cream'], arch='round'), {'0.0': ('backrest', 1.7)}, r0_0=[HEARTH, COUNTER(1.8, 'sell', 'any', .95, 'bread, broth and small beer'), SHELF(), M('eat', 'table', 1.6, .9, note='stools on both long sides'), DRESSER(), STORES(), WASH, SEAT]),
 'OldKeep': H('the watch of Thorn: the desk, the bounty book, the sergeant above', IMP, 'the Vicecanons\' watch', 2, dict(), {'0.0': ('pegs', 2.0)},
    r0_0=[COUNTER(3., 'guard', 'face', 1.0, 'bounties are paid here'), S('sit', 'petition bench', 2., 'light', 'bench'), HEARTH, M('eat', 'guards\' table', 1.8, .9), DRESSER('back', 'guard', 'bounty records'), CHEST(use='guard', note='seized weapons'), S('guard', 'guard post', 1., 'near', d=.9, h=2., clear=.6)], r0_1=[DESK(note='the sergeant'), CHEST(), DRESSER('back', 'write')], r0_2=[BED(note='the sergeant'), CHEST(), SEAT, HEARTH, DESK()], r0_3=[S('guard', 'lookout', 1.2, 'light', d=.9, h=2., clear=.6), S('guard', 'arms rack', 2., 'back', d=.5, h=2., clear=.9, tall=True), STORES(note='signal oil and rope'), SEAT], r1_0=[S('guard', 'arms rack', 1.8, 'back', d=.5, h=2., clear=.9, tall=True), PEGS('capes and lanterns'), S('sit', 'bench', 1.6, 'light', 'bench')], r1_1=[STORES(w=2.), STORES(), CHEST(use='guard', note='lost and found')]),
 'OldKeepReturn1': H('the watch\'s barracks and arms room', IMP, 'the Vicecanons\' watch', 10, dict(field='lime', tint=W['smoke'], arch='round'), {'1.1': ('pegs', 2.4), '0.1b': ('pegs', 1.8)},
    r0_0=[HEARTH, M('eat', 'mess table', 2.6, .9), BENCHWORK(), DRESSER(), WASH], r0_0b=[S('guard', 'arms rack', 2., 'back', d=.5, h=2., clear=.9, tall=True), S('guard', 'arms rack', 2., 'party', d=.5, h=2., clear=.9, tall=True), S('forge', 'grindstone', 1.9, 'light', d=1.8, h=1.2, clear=.9), S('forge', 'armour workbench', 1.1, 'any', d=2.25, h=1.8, clear=.95), CHEST(use='guard')], r1_0=[M('guard', 'drill floor', 2.6, 2.4, 2., 'kept clear'), S('sit', 'bench', 2., 'light', 'bench'), S('guard', 'arms rack', 2., 'back', d=.5, h=2., clear=.9, tall=True)],
    **{k: [S('sleep', 'watch bunk', None, 'far', 'tiers'), S('sleep', 'watch bunk', None, 'party', 'tiers'), CHEST(), CHEST()] for k in ('r0_1', 'r0_1b', 'r1_1', 'r1_1b', 'r2_1')}),
 'WestForge': H('the west forge, with the smith\'s and Huzei\'s rooms above', IMP, 'the smith, with Huzei', 2, dict(floor='dressed', border=None), {'0.0': ('pegs', 1.6)},
    r1_0=[S('forge', 'forge', None, 'back', 'forge'), M('forge', 'anvil', 1.2, .8, .9, 'room to swing on every side', gap=.8), S('forge', 'quench trough', 1.4, 'any', d=.6, h=.8, clear=.8), S('forge', 'grindstone', 1.9, 'light', d=1.8, h=1.2, clear=.9), S('forge', 'armour workbench', 1.1, 'any', d=2.25, h=1.8, clear=.95), STORES(note='charcoal and bar iron')], r0_0=[COUNTER(1.8, 'sell', 'face', .95, 'finished work'), DRESSER('back', 'sell'), CHEST()], r0_1=[HEARTH, SMALL, CHEST(), SHELF()], r0_2=[BED(note='the smith'), BED('any', 'Huzei'), CHEST(), SEAT]),
 'TollClerk': H('the clerk\'s office: papers received, copied and kept', IMP, 'the clerk', 1, dict(field='lime', tint=W['sand'], arch='round'), {'1.0': ('board', 1.8)},
    r1_0=[COUNTER(3., 'write', 'face', 1.0, 'documents are received here'), S('sit', 'waiting bench', 2., 'light', 'bench'), DRESSER('back', 'write'), DRESSER('back', 'write'), DESK(), CHEST(note='private papers')]),
 'TollClerkReturn1': H('the paper store and the copyists', IMP, 'the clerk', 0, dict(arch='round'), {'0.0': ('battens', 2.4)}, r0_0=[DESK(), DESK(), DRESSER('back', 'write'), DRESSER('party', 'write'), HEARTH], r1_0=STORE),
 'ResinShop': H('the resin seller: shop, still-room and home', VEL, 'the apothecary', 2, L('sage', floor='redtile'), {'1.0': ('slips', 1.8)},
    r1_0=[COUNTER(2.2, 'sell', 'face', .95, 'the seller stands behind'), DRESSER('back', 'sell', 'jars'), SHELF('back', 'sell'), S('heal', 'alchemy table', 1.7, 'any', d=1., h=1.9, clear=1., note='the still; its window side stays free'), SEAT], r2_0=[STORES(w=1.2)], r2_1=[SHELF()], r0_0=[HEARTH, SMALL], r0_1=[BED(), CHEST()]),
 'ResinShopReturn1': H('the drying loft and the resin store', VEL, 'the apothecary', 0, L('smoke', floor='deck'), {'1.0': ('battens', 2.2)}, r0_0=[STORES(), SHELF(), STORES()], r1_0=[M('work', 'drying racks', 2., 1., 2., 'air on all sides'), M('work', 'sorting table', 1.8, .9), STORES(w=2.), SHELF(), SEAT]),
 'GuildGranary': H('the grain store in the old Mages Guild hall', DUN, 'the grain factors', 0, L('cream', 'umber', 1.2), {'2.0': ('slats', 2.6)},
    r2_0=[S('store', 'grain bin', 2.2, 'back', 'bins'), S('store', 'grain bin', 2.2, 'party', 'bins'), S('store', 'grain bin', 2.2, 'any', 'bins'), M('store', 'sack stack', 1.8, 1.2, 1.5)], r0_0=[COUNTER(1.4, 'sell', 'any', .95, 'the tally; grain by the sack'), SHELF('back', 'write', 'tally books')], r1_0=[S('store', 'grain bin', 2.2, 'back', 'bins'), STORES()]),
 'Cardruhn': H('House Cardruhn\'s household rooms and shipping desk', DUN, 'House Cardruhn', 2, L('rose', 'wine', 1.45, True), {'1.0': ('pins', 1.4)}, r0_0=[HEARTH, BED(), BED('party'), CHEST(), ANCESTORS], r1_0=[COUNTER(2., 'sell', 'face', .95, 'the shipping desk'), CHEST(note='shipping strongbox, lid free'), DRESSER('back', 'keep'), DESK(), SEAT]),
 'TearFactors': H('lodging for visiting traders of Tear: a common room and a room let whole', DUN, 'the factors of Tear', 3, L('sand', 'rust', 1.6, floor='redtile'), {'0.0': ('pegs', 1.4), '1.0': ('lining', 2.)}, r0_0=[HEARTH, SMALL, COUNTER(1.4, 'sell', 'near', .95, 'the lodging\'s keeper'), BED(note='the keeper')], r1_0=[BED(), CHEST(note='travelling case'), BED('party'), CHEST(note='travelling case'), DESK(), SEAT]),
 'Ulvarys': H('the Ulvarys counting-house and warehouse on the ship quay', MIX, 'the Ulvarys factor', 1, L('sand', 'umber', 1.7, floor='deck', border=None), {'0.0': ('battens', 4.), '0.1': ('board', 1.8)},
    r0_0=[CAGE('factor\'s partition', 4.0, 3.2, 'write', 'the factor\'s desk; the letter chest stands here, apart from the cash strongbox', (DESK('any', note='seal and ledgers'), CHEST('any', 'the letter chest'))), COUNTER(3., 'sell', 'near', 1.0, 'goods are weighed in and out'), *[M('store', 'stack', 2.4, 1.6, 2.2, 'bales to head height; gaps between stacks hide a person', gap=.62) for _ in range(5)], STORES(w=2.4), STORES(w=2.4), STORES(w=2.), S('guard', 'hiding spot', 1., 'corner', d=.9, h=2., clear=.5, note='out of both patrols\' sight; leads to the loft stair')],
    r0_1=[CAGE('strongroom', 3., 2.6, 'keep', 'the strongbox of 400 gold, an Expert lock at night', (CHEST('any', 'the cash strongbox'),)), HEARTH, DESK(note='the clerks'), DESK(), BED(note='the factor'), BED('light', 'Kavos-Jee, within call'), DRESSER('back', 'write'), STORES(w=2.), STORES(w=2.), M('store', 'stack', 2., 1.4, 1.8), S('guard', 'quiet way out', 1., 'light', d=.9, h=2., clear=.5, note='the escape by the roof hatch or window')],
    r1_0=[S('sell', 'receiving counter', 2.4, 'face', 'counter'), STORES(w=2.4, note='goods just landed'), STORES(w=2.), M('store', 'stack', 2., 1.4, 1.8, 'crates')], r2_0=[SMALL, CHEST('any'), SEAT, PEGS('oiled capes')]),
 'MerchantHall': H('the brokers\' hall under the amber gable', MIX, 'its tenant is not settled', 0, L('white', 'teal', 1.3, True), {'0.0': ('discs', 3.6), '0.1': ('frame', 2.4)},
    r0_0=[COUNTER(3.4, 'sell', 'face', 1.1, 'samples are shown'), M('sell', 'brokers\' table', 2.2, 1.1), M('sell', 'brokers\' table', 2.2, 1.1), S('sit', 'bench', 2.4, 'light', 'bench'), S('sit', 'bench', 2.4, 'light', 'bench'), DRESSER('back', 'sell'), HEARTH, STORES()], r0_1=[M('sell', 'private table', 1.8, 1.), DESK(), DESK(), DRESSER('back', 'write'), S('sit', 'bench', 2.4, 'light', 'bench'), CHEST()]),
 'StoneMarket': H('the public balance in the old Tsonac stone hall', TSO, 'the town', 0, dict(), {'0.0': ('wave', 5.)},
    r0_0=[M('sell', 'public balance', 2.8, 2.8, 2.6, 'the beam swings over the plinth; keep the ring free', 'balance', 1.2), COUNTER(3., 'sell', 'face', 1.1, 'the weigher\'s counter'), *[S('sell', 'pitch', 2.2, 'any', d=1.2, h=2., clear=1., note='a stall') for _ in range(2)], S('sit', 'bench', 2.8, 'light', 'bench'), S('sit', 'bench', 2.8, 'light', 'bench'), S('guard', 'guard post', 1., 'near', d=.9, h=2., clear=.6)]),
 'DockTavern': H('the dock tavern: bar, hearth a visitor may cook at, a room to let and the innkeeper\'s own', MIX, 'the innkeeper', 4, dict(floor='deck', border=None, foot=('boards', (.8, .75, .72)), field='lime', tint=W['ochre'], arch='rect'), {'1.0': ('pegs', 2.4), '1.1b': ('lining', 2.2)},
    r1_0=[COUNTER(3.2, 'sell', 'face', 1.0, 'the bar; the server walks behind'), DRESSER('back', 'sell', 'cups and bottles'), HEARTH, SMALL, SMALL, S('sit', 'bench', 2., 'light', 'bench')], r0_0=[HEARTH, TABLE, SMALL, BENCHWORK(), STORES(note='kegs'), S('sit', 'bench', 2., 'light', 'bench'), S('sit', 'quiet corner', 1.2, 'corner', d=.9, h=2., clear=.6, note='where a purse-cutter watches the bar')], r1_1=[BED(note='let'), CHEST(), SEAT], r1_1b=[BED(note='the innkeeper'), CHEST(note='the takings'), SEAT]),
 'HideStore': H('the hide store on the quay', MIX, 'the hide factor', 1, dict(field='lime', tint=W['smoke'], foot=('boards', (1., .92, .85)), beamtint=(.95, .9, .85)), {'0.0b': ('battens', 3.), '0.1b': ('battens', 2.2)}, r0_0=[COUNTER(2., 'sell', 'face', .95), M('store', 'hide stack', 1.8, 1.2, 1.2), STORES()], r0_0b=[M('work', 'drying racks', 2.2, .9, 2., 'air on all sides'), S('work', 'drying rack', 2., 'party', d=.6, h=2., clear=.8), STORES(), WASH], r0_1=[BED(note='the keeper'), CHEST(), DESK()], r0_1c=STORE[:2], r0_1b=[M('store', 'hide stack', 1.8, 1.2, 1.2), STORES(), STORES()]),
 'SaltriceQueen': H('the trading ship Saltrice Queen: hold, crew, and the master\'s cabin', MIX, 'the master of the ship', 4, dict(tint=(1.05, .96, .84), foot=('boards', (.80, .70, .58)), knee=.9, posts=(.20, .17), beamtint=(.9, .8, .7)), {},
    r0_0=[M('fight', 'open hold floor', 3.4, 3., 2.2, 'room for five people to fight', gap=.4), M('keep', 'carved stone', 1.4, 1.1, 1.6, 'one large carved stone, lashed down', gap=.6), S('keep', 'strongbox', 1.2, 'far', d=.6, h=1.3, clear=.8), STORES(w=2., note='barrels'), STORES(w=2., note='saltrice sacks'), STORES('party', 'barrels', 2.), S('keep', 'shelf', 1.2, 'any', d=.4, h=1.9, clear=.8, note='the satchel lies here')],
    r0_0b=[S('sleep', 'watch bunk', None, 'far', 'tiers'), BED('party', 'a sailor\'s hammock or cot'), CHEST(note='sea chests'), STORES(w=1.2, note='rope and canvas')],
    r0_1=[DESK('light', note='charts and the log'), BED(note='the master'), CHEST(note='the master\'s chest')], r0_1b=[PEGS('oiled capes'), S('eat', 'mess bench', 1.6, 'light', 'bench')]),
 'TwoLanterns': H('Llaros Seloth\'s house, known by its two lanterns', DUN, 'Llaros Seloth', 3, L('umber', 'indigo', 1.5, floor='redtile'), {'0.0': ('board', 1.6)},
    r0_0=[HEARTH, COUNTER(1.8, 'sell', 'any', .95, 'rope, cord and wax'), TABLE, S('work', 'repair bench', 1.7, 'light', d=.65, h=1., clear=.95, note='cord and tools; nothing here shows what the house is'), S('cook', 'great pot', 1., 'any', d=.95, h=1.1, clear=.7, note='too large for the people who live here'), DRESSER(), BARE(1.6, note='clean wall where a bedfold rests'), PEGS()], r0_1=[S('sleep', 'berth', 2.1, 'far', d=.95, h=1.3, clear=.95, note='the member\'s bed'), CHEST(note='the member\'s chest'), SHELF(), SEAT], r0_2=[BED(note='Llaros Seloth'), CHEST(), DESK(), SEAT], r1_0=HALL, r1_1=BEDS),
 'TwoLanternsReturn1': H('the back house: a plain household before a private turn', DUN, 'Llaros Seloth', 5, L('smoke', 'umber', 1.2), {'1.0': ('lining', 2.2)}),
 # ------------------------------------------------ the fort
 'MothBarracks': H('the garrison\'s barracks: eight watch bunks and one for a guest', IMP, 'the Archwardens', 9, dict(), {'0.1': ('pegs', 1.8)}, r0_0=[S('sleep', 'watch bunk', None, 'far', 'tiers'), S('sleep', 'watch bunk', None, 'party', 'tiers'), HEARTH, SMALL, CHEST()], r0_1=[S('sleep', 'watch bunk', None, 'far', 'tiers'), S('sleep', 'watch bunk', None, 'party', 'tiers'), CHEST(), CHEST()], r1_0=[BED(note='the guest'), CHEST(), M('eat', 'mess table', 2., .9), BENCHWORK(), S('guard', 'arms rack', 1.8, 'back', d=.5, h=2., clear=.9, tall=True)]),
 'MothCaptain': H('the captain\'s quarters', IMP, 'the captain of the Archwardens', 1, dict(field='lime', tint=W['cream'], arch='round'), {'1.0': ('board', 1.2)}, r0_0=[DESK(note='orders'), DRESSER('back', 'write'), HEARTH, S('sit', 'bench', 1.6, 'light', 'bench')], r1_0=[M('guard', 'drill floor', 2.4, 2., 2., 'kept clear: the captain teaches here'), CHEST(note='the pay chest'), S('eat', 'table', 1.2, 'any', d=.8, h=1.9, clear=.8), S('guard', 'shield rest', 1.2, 'party', d=.3, h=2., clear=.8, tall=True)], r1_1=[BED(note='the captain'), CHEST(), DESK(), SEAT]),
 'MothArms': H('the quartermaster\'s armoury', IMP, 'the quartermaster of the Archwardens', 1, dict(foot=('dressed', (.8, .8, .82)), tint=(1.1, 1.06, 1.)), {'1.0': ('battens', 1.8)}, r0_0=[COUNTER(2.4, 'sell', 'face', .95, 'arms are issued and sold'), S('guard', 'arms rack', 1.8, 'back', d=.5, h=2., clear=.9, tall=True), CHEST()], r1_0=[S('guard', 'arms rack', 1.8, 'back', d=.5, h=2., clear=.9, tall=True), HEARTH, S('work', 'grindstone', 1.9, 'light', d=1.8, h=1.2, clear=.9)], r1_1=[BED(note='the quartermaster'), CHEST(), DESK(), SHELF()]),
 'MothBond': H('the lock-up: two cells, evidence, and the confiscation store', IMP, 'the Archwardens', 1, dict(foot=('dressed', (.45, .47, .5)), knee=1.1), {'0.1': ('battens', 1.8)}, r0_0=[CAGE('cell', 2.4, 2.2, 'hold', 'a prisoner\'s bed', (S('sleep', 'berth', 2.1, 'any', d=.8, h=1.3, clear=.3),)), CAGE('cell', 2.4, 2.2, 'hold', 'a prisoner\'s bed', (S('sleep', 'berth', 2.1, 'any', d=.8, h=1.3, clear=.3),)), DESK('any', 'guard', 'the gaoler')], r0_1=[CAGE('confiscation store', 2.6, 2.2, 'keep', 'seized moon sugar, locked'), CHEST(use='keep', note='evidence'), CHEST(use='keep', note='prisoners\' gear'), DESK(note='the bond clerk')], r1_0=[HEARTH, SMALL, BED(note='the gaoler'), CHEST(), DRESSER()]),
 # ------------------------------------------------ homes: their holders are open
 'Canal01': H("the office of the timber yard, and the broker's store behind it", SAX, OPEN, 2, dict(foot=('boards', (.6, .5, .44)), beamtint=(.8, .72, .66)), {'0.0': ('pegs', 1.4), '1.0': ('slats', 2.)}, r0_0=[HEARTH, COUNTER(2., 'sell', 'any', .95, 'timber is ordered here'), S('work', 'timber rack', 2.2, 'back', d=.75, h=2.05, clear=.8, note='sawn stock by the length, and three logs not yet sawn'), M('work', 'measuring bench', 2.1, .75, 1.1, note='every length is laid along the notched edge before it is priced'), DRESSER('back', 'sell'), SEAT, PEGS()], r1_0=[DESK(note='Jeer-Moza'), CHEST('far', 'the yard\'s takings'), M('store', 'stack', 1.8, 1.2, 1.4, 'worked stone'), STORES(note='staves'), SHELF('back', 'write', 'rolled maps')], r1_1=[BED(note='whoever minds the yard at night'), CHEST(note='clothes'), SMALL, SHELF(), PEGS()]),
 'Canal01Return1': H('the practice hall on the barrack walk, with bunks for hired hands', SAX, OPEN, 5, dict(field='lime', tint=W['smoke'], foot=('boards', (.9, .8, .7))), {'1.0': ('ledge', 1.6)}, r0_0=[M('guard', 'drill floor', 2.6, 2.4, 2., 'kept clear'), HEARTH, S('guard', 'straw post', 1.2, 'party', d=.9, h=2.4, clear=1.), S('guard', 'straw post', 1.2, 'any', d=.9, h=2.4, clear=1.), S('sit', 'bench', 2., 'light', 'bench'), WASH], r0_0b=[S('guard', 'arms rack', 2., 'back', d=.5, h=2., clear=.9, tall=True), S('work', 'kit mender station', 1.5, 'light', d=0.7, h=1.9, clear=.8, note='straps and shields'), STORES(note='padded'), CHEST('any', 'the hall\'s takings'), SEAT], r1_0=[HEARTH, S('sleep', 'watch bunk', None, 'far', 'tiers'), S('sleep', 'watch bunk', None, 'party', 'tiers'), M('eat', 'mess table', 2.2, .9), DRESSER(), PEGS(), WASH], r1_1=[BED(note='a hired hand'), BED('party', 'a hired hand'), CHEST(), SHELF(), PEGS('a hired hand\'s things')], r1_1b=[BED(note='Dezhal'), CHEST(note='clothes'), SHELF()]),
 'Canal02': H('a bookshop on the fort road', DUN, OPEN, 3, L('cream', 'sand', 1.5), {'0.0': ('backrest', 1.7), '0.1b': ('chevron', .6)}, r0_0=[HEARTH, COUNTER(2.2, 'sell', 'face', .95, 'books are bought and sold here'), M('sit', 'reading table', 1.8, .9, note='stools on both long sides'), DRESSER('back', 'write', 'books'), DRESSER('back', 'write', 'books'), DRESSER('party', 'write', 'family books'), SHELF('back', 'write', 'old maps'), SEAT, PEGS()], r0_1=[DESK(note='Tedryn Dravel'), CHEST('far', 'private papers'), DRESSER('back', 'write', 'family books'), BED('party', 'Tedryn Dravel, on the nights he reads late'), SHELF('back', 'write', 'books')], r0_1b=[DRESSER('back', 'write', 'books'), CHEST('any', 'letters'), STORES(note='papers'), ANCESTORS, SEAT]),
 'Canal02Return1': H('outfitters and meeting room of the crews that go down into old ruins', DUN, OPEN, 4, L('sand', 'teal', 1.25), {'0.0': ('discs', 1.8)}, r0_0=[HEARTH, COUNTER(2.2, 'sell', 'any', .95, 'rope, lamps and picks'), M('write', 'map table', 2.4, 1.3, note='maps of the ways down'), DRESSER('back', 'sell'), S('work', 'digger station', 1.7, 'light', d=0.8, h=1.9, clear=.8, note='finds are cleaned here'), STORES(note='rope'), SEAT], r1_0=[S('work', 'locksmith station', 1.5, 'light', d=0.7, h=1.9, clear=.8, note='locks to practise on'), M('work', 'work floor', 1.6, 1.2, note='kept clear to work on'), CHEST('any'), STORES(note='rope'), SHELF()], r1_0b=[STORES(w=2., note='picks'), M('store', 'stack', 1.8, 1.2, 1.4, 'crates'), STORES(note='oil'), SHELF()], r1_1=[BED(note='a crew between two trips'), BED('party', 'a crew between two trips'), CHEST(), PEGS('wet coats'), WASH], r1_1b=[BED(note='a crew between two trips'), BED('party', 'a crew between two trips'), CHEST(), SHELF()]),
 'Canal03': H('the bakehouse and flour shop of the old mill', DUN, OPEN, 4, L('white', 'blue', 1.15, floor='deck'), {'1.0': ('slips', 1.3)}, r1_0=[HEARTH, OVEN, COUNTER(2., 'sell', 'any', .95, 'bread and flour'), BENCHWORK(note='dough is shaped here'), S('work', 'meal sifter station', 1.5, 'light', d=0.8, h=1.9, clear=.8, note='flour from the old mill'), DRESSER('back', 'sell'), STORES(note='flour'), SEAT], r0_0=[STORES(note='saltrice', w=2.), SEAT, SHELF()], r0_1=[M('store', 'sack stack', 1.6, 1.1, 1.4), STORES(note='saltrice'), SHELF()], r0_2=[BED(note='whoever lights the oven'), CHEST(), PEGS()], r2_0=[STORES(note='flour'), SHELF()]),
 'Canal03Return1': H("the salt store and hide counter of the quay's factor", DUN, OPEN, 4, L('rose', floor='redtile'), {'0.0': ('pegs', 2.)}, r0_0=[HEARTH, COUNTER(2.2, 'sell', 'face', .95, 'hides and meat are weighed here'), M('store', 'hide stack', 1.8, 1.2, 1.2), S('work', 'salt packer station', 1.8, 'light', d=0.8, h=1.9, clear=.8, note='jars and scoops'), DRESSER('back', 'sell'), STORES(note='salt'), SEAT], r1_0=[STORES(w=2., note='salt'), STORES(w=2., note='salt'), M('store', 'stack', 2., 1.4, 1.6, 'jars of salt'), DESK(note='the salt book'), S('work', 'drying rack', 1.8, 'any', d=.8, h=2., clear=.8), SEAT], r0_1=[BED(note='a salt packer'), BED('party', 'a salt packer'), SMALL, CHEST(), PEGS()], r0_1b=[STORES(note='winter'), SHELF()]),
 'Canal04': H('a two-room tower house over the Nine\'s way, and its neighbour', DUN, OPEN, 5, L('cream', 'ochre', 1.4, True), {'0.0': ('chevron', .6), '1.0': ('ledge', 1.6)}),
 'Canal04Return1': H('the wash-house: its counter, the laundry above it, and two rooms let to people who keep to themselves', DUN, OPEN, 8, L('sage', 'umber', 1.3), {'1.0': ('screenvent', 1.6), '2.0': ('wave', 1.8), '0.0': ('discs', 1.6)}, r0_0=[HEARTH, COUNTER(1.6, 'sell', 'any', .95, 'bundles are left and fetched here'), S('work', 'laundry station', 1.6, 'light', d=0.8, h=1.9, clear=.8, note='tubs'), CHEST('any', 'lost things'), PEGS('coats nobody has fetched')], r1_0=[HEARTH, COUNTER(2., 'sell', 'any', .95, 'clothes nobody came back for'), S('work', 'laundry station', 1.6, 'light', d=0.8, h=1.9, clear=.8, note='tubs'), S('work', 'cloth rack', 1.2, 'any', d=.8, h=1.8, clear=.8), S('work', 'drying rail', 1.8, 'any', d=.5, h=2., clear=.6), DRESSER('back', 'sell'), WASH, SEAT], r1_1=[S('work', 'drying rail', 1.8, 'light', d=.5, h=2., clear=.6), S('work', 'cloth rack', 1.2, 'any', d=.8, h=1.8, clear=.8), S('work', 'cloth mender station', 1.5, 'light', d=0.7, h=1.9, clear=.8, note=''), STORES(w=2., note='linen'), STORES(note='linen'), M('work', 'work floor', 1.8, 1.4, note='sheets are folded here'), SEAT], r1_2=[BED(note='a laundry hand'), CHEST(), SHELF(), PEGS()], r1_2b=[STORES(note='linen'), SHELF()], r2_0=[HEARTH, BED(note='Mehz-Ra\'s brother'), S('work', 'digger station', 1.7, 'light', d=0.8, h=1.9, clear=.8, note='finds are cleaned here'), TABLE, CHEST('far', 'pay from two trips'), SHELF('back', 'write', 'old maps'), DRESSER(), STORES(note='rope'), ANCESTORS, PEGS('a coat for wet stone')], r3_0=[S('keep', 'chest', 1.1, 'any', d=.58, h=1., clear=.55, note='private papers'), S('write', 'desk', 1., 'any', d=.6, h=1.9, clear=.7, note='two lists of the same crates'), HEARTH, S('store', 'wall shelf', .8, 'any', d=.3, h=2., clear=.4, tall=True, note='labels'), PEGS()]),
 'Canal05': H('a dock home on the lower pass', SAX, OPEN, 2, dict(foot=('reeds', (1, .95, .85)), knee=.7), {'0.0': ('backrest', 1.7)}),
 'Canal05Return1': H('a home at the reed end', SAX, OPEN, 3, dict(field='weave', foot=('boards', (.85, .7, .6))), {'0.0': ('lining', 2.)}),
 'Canal06': H('a tall timber home on the salt steps', SAX, OPEN, 4, dict(field='lime', tint=W['ochre'], foot=('boards', (.7, .5, .4))), {'1.0': ('ledge', 2.)}),
 'Canal07': H('an old Imperial house by the forge', IMP, OPEN, 3, dict(field='lime', tint=W['rose'], arch='round'), {'0.0': ('pins', 1.1)}, r1_0=[HEARTH, BED(note='Vexu'), BED('party', 'Shalku'), SEAT, PEGS()], r1_1=[S('work', 'kit mender station', 1.3, 'any', d=0.7, h=1.9, clear=.7, note='watch kit, mended off duty'), CHEST(note='gate money, more than a watchman is paid'), STORES(w=1.4), SHELF(), SEAT]),
 'Canal08': H('a shop for iron, tools and cloth, with the dealer\'s home above', DUN, OPEN, 3, L('ochre', 'wine', 1.2), {'0.0': ('wave', 2.4)}, r0_0=[COUNTER(2., 'sell', 'any', .95, 'iron, tools and cloth'), S('work', 'cloth rack', 1.2, 'any', d=.8, h=1.8, clear=.8), DRESSER('back', 'sell'), DRESSER('party', 'sell'), M('store', 'stack', 1.8, 1.2, 1.3, 'bar iron'), STORES(note='charcoal'), SEAT], r0_1=[HEARTH, BED(note='the couple'), TABLE, BENCHWORK(), CHEST(), BED('party', 'a child or a parent'), SHELF(), ANCESTORS], r0_1b=[HEARTH, TABLE, BENCHWORK(), SHELF(), PEGS()]),
 'Canal08Return1': H('a dye shop on the dock lane, with the dyer\'s home above', DUN, OPEN, 4, L('cream', 'slate', 1.0), {'0.0': ('vents', 1.6)}, r0_0=[M('work', 'dyer station', 2.4, 1.2, .9, 'three vats in a row'), COUNTER(1.8, 'sell', 'any', .95, 'cloth is left and fetched here'), S('work', 'drying rail', 1.8, 'any', d=.5, h=2., clear=.6), DRESSER('back', 'sell'), STORES(note='madder, indigo and salt'), WASH], r0_1=[HEARTH, BED(note='the couple'), TABLE, BENCHWORK(), CHEST(), BED('party', 'a child or a parent'), SHELF(), ANCESTORS]),
 'Canal09': H('a craftsman\'s home on the salt court', MIX, OPEN, 2, L('sage', 'umber', 1.2), {'1.0': ('board', 1.6)}),
 'Canal10': H('a herb and seed shop with a drying room above', MIX, OPEN, 3, L('white', 'indigo', 1.2), {'1.0': ('chevron', .6)}, r0_0=[COUNTER(1.6, 'sell', 'any', .95, 'herbs and seed'), SHELF('back', 'sell'), STORES(w=1.2, note='seed')], r1_0=[HEARTH, S('work', 'herb seller station', 1.0, 'any', d=0.6, h=1.9, clear=.8, note='')], r1_1=[S('work', 'drying rack', 1.2, 'light', d=.7, h=2., clear=.7, note='herbs, a week from ready'), SHELF(), STORES(w=1.2, note='seed')], r1_2=[BED(note='Paalu, when the rain comes in at night'), DESK(note='the seed book'), SEAT]),
 'Canal11': H("a landlady's house: she lets the floor above by the night", DUN, OPEN, 5, dict(tint=(.98, .92, .8)), {'0.0': ('ledge', 1.8), '1.0': ('discs', 1.8)}, r0_0=[HEARTH, BED(note='Hloris Dravel'), BED('party', 'Tedryn Dravel'), DESK(note='Hloris Dravel'), TABLE, BENCHWORK(), CHEST(), DRESSER(), ANCESTORS, SHELF('back', 'write', 'family books'), SEAT, PEGS()], r1_0=[HEARTH, BED(note='a paying guest'), BED('party', 'a paying guest'), CHEST(note='clothes'), TABLE, BENCHWORK(), DRESSER(), WASH, PEGS('a guest\'s cloak')]),
 'Canal12': H('a stone house high on the upper pass', DUN, OPEN, 5, dict(tint=(.86, .9, .98), band=('mould', .3)), {'1.0': ('wave', 2.6)}),
 'Canal13': H('a bead and button shop, and over it a room with its own door', DUN, OPEN, 3, L('umber', 'slate', 1.3), {'0.0': ('slips', 1.4)}, r0_0=[HEARTH, COUNTER(1.6, 'sell', 'any', .95, 'beads, buttons and shell'), S('work', 'bead stringer station', 1.3, 'light', d=0.7, h=1.9, clear=.8, note=''), DRESSER('back', 'sell'), SEAT], r1_0=[HEARTH, S('work', 'scales station', 1.4, 'light', d=0.7, h=1.9, clear=.8, note=''), CHEST('far', 'the ring\'s takings'), M('store', 'stack', 1.4, 1., 1.2, 'crates'), BED('party', 'whoever stays with the goods'), SHELF()]),
 'Canal14': H("the hall of the saltrice gangs: a common pot, a board of day work, the foreman's rooms above", SAX, OPEN, 5, dict(), {'0.0': ('lining', 2.5), '1.0': ('cradle', 1.6)}, r1_0=[HEARTH, M('eat', 'mess table', 1.6, .9), BENCHWORK(), DRESSER(), PEGS(), WASH, SEAT], r0_0=[COUNTER(1.8, 'sell', 'any', .95, 'cut saltrice is weighed and paid for'), S('work', 'day board station', 1.6, 'light', d=0.8, h=1.9, clear=.8, note=''), SEAT, STORES(note='saltrice')], r0_0b=[M('eat', 'mess table', 2.6, .9, note='the gangs eat here in the rains'), STORES(w=2., note='saltrice'), S('sit', 'bench', 2., 'light', 'bench'), STORES(), SHELF(), PEGS('wading clothes')], r1_1=[BED(note='Stands-To-Noon'), BED('party', 'Jaseen-Lu'), CHEST(note='the gangs\' pay'), SMALL, SHELF(), STORES(w=1.2), PEGS('straw hats'), SEAT]),
 'Canal15': H('a fisher\'s house at the reed end', SAX, OPEN, 3, dict(tint=(.8, .82, .72), foot=('boards', (.8, .75, .7)), knee=.7), {'0.0': ('cradle', 1.6)}),
 'Canal16': H('a reed house in the mill alley', SAX, OPEN, 3, dict(tint=(1., .86, .66)), {'0.0': ('frame', 1.8)}),
 'Canal17': H('a wide drying-lane house', SAX, OPEN, 4, dict(field='reeds', tint=(.95, .9, .8), foot=('weave', (.7, .6, .5)), knee=.9), {'0.0': ('pegs', 2.)}),
 'Canal18': H('a cluster of small reed homes at the dock steps', SAX, OPEN, 5, dict(tint=(.78, .72, .66), foot=('reeds', (.8, .75, .7))), {'2.0': ('slats', 2.2), '3.0': ('lining', 2.)}),
 'Canal19': H('a showroom for glazed ware, and over it a locked pattern room', DUN, OPEN, 3, L('cream', 'blue', 1.62), {'0.0': ('discs', 2.)}, r0_0=[HEARTH, COUNTER(2., 'sell', 'any', .95, 'glazed ware'), DRESSER('back', 'sell'), DRESSER('back', 'sell'), DRESSER('party', 'sell'), S('work', 'tile painter station', 1.5, 'light', d=0.7, h=1.9, clear=.8, note='blue glaze'), M('store', 'stack', 1.6, 1.2, 1.4, 'pots in straw'), SEAT], r1_0=[HEARTH, DESK(note='patterns and dye'), CHEST('far', 'Bralsa Hlerith\'s takings'), DRESSER('back', 'write', 'pattern books'), SHELF('back', 'write', 'rolled maps'), SEAT]),
 'Canal20': H("a hide workshop on the arrival lane, with Skuleez's rooms above", SAX, OPEN, 3, dict(L('sand', 'rust', 1.5), field='lime', foot=('boards', (.7, .6, .5))), {'0.0': ('slats', 1.8)}, r0_0=[HEARTH, S('work', 'tanning rack', 1.6, 'any', d=1.3, h=2.2, clear=.8, note='for anybody with a hide'), COUNTER(1.4, 'sell', 'any', .95, 'leather and strips'), PEGS('aprons')], r1_0=[M('work', 'hide scraper station', 1.4, .7, 1.9, 'beam and pegs'), SMALL, BENCHWORK(), DRESSER()], r1_1=[BED(note='Skuleez'), CHEST(), WASH, TABLE, SHELF(), PEGS(), SEAT]),
 'Canal21': H('a small round-cornered house in the shrine court', VEL, OPEN, 2, L('blue', floor='redtile'), {'1.0': ('cups', 1.3)}),
 'Canal22': H('a teaching room beside the Hearing, and over it a locked room for papers', DUN, OPEN, 2, L('smoke', 'wine', .95, True), {}, r0_0=[HEARTH, S('write', 'desk', 1., 'any', d=.6, h=1.9, clear=.7, note='Quen-Sulei'), S('sit', 'bench', 1.3, 'any', 'bench'), SHELF('back', 'write', 'books')], r1_0=[HEARTH, DESK(note='Cuts-Her-Own-Row'), CHEST('far', 'evidence'), DRESSER('back', 'write', 'claims'), SHELF('back', 'write', 'rolled maps')]),
 'Canal23': H('a boatman\'s home by the weigh yard', SAX, OPEN, 3, dict(under=True, foot=('boards', (.55, .6, .6)), beamtint=(.8, .8, .78)), {'0.0': ('cradle', 1.5)}),
 'Canal24': H('a dock home open to the arrival quay', SAX, OPEN, 3, dict(field='weave', tint=(.9, .85, .75), foot=('boards', (.75, .6, .5))), {'0.0b': ('screenvent', 1.5)}),
 'Canal24Return1': H('a basket maker\'s home on the arrival quay', SAX, OPEN, 3, dict(field='lime', tint=W['sage'], foot=('boards', (.8, .7, .6))), {'0.0': ('pegs', 2.2)}, r0_0=[HEARTH, COUNTER(1.8, 'sell', 'any', .95, 'baskets sold, reed and straw bought'), S('work', 'basket maker station', 1.5, 'light', d=0.7, h=1.9, clear=.8, note=''), SHELF(), DRESSER(), TABLE, STORES(note='reed'), WASH, SEAT]),
 'Canal25': H('a house with a small shop under the west gallery', DUN, OPEN, 4, L('ochre', 'umber', 1.0), {'0.0': ('frame', 1.8)}, r0_0=[COUNTER(2., 'sell', 'face', .95), DRESSER('back', 'sell'), STORES(), SEAT], r0_0b=HALL),
 'Canal25Return1': H('a house for sale from the steward', DUN, OPEN, 4, L('sand', 'sage', 1.5), {'0.0': ('ledge', 1.8)}, r0_0b=[BED(note='whoever buys the house'), S('heal', 'alchemy table', 1.7, 'any', d=1., h=1.9, clear=1., note='left by the last owner'), CHEST(), DRESSER(), M('work', 'work floor', 1.8, 1.4, note='room for a bench'), DESK(note='whoever buys the house'), CHEST('any'), SEAT]),
 'Canal25Return2': H("the night watch's lamp room, and over it a room that is paid for and not used", DUN, OPEN, 2, L('white', 'rust', 1.1), {'0.0': ('cups', 1.7), '1.0': ('wave', 2.2)}, r0_0=[HEARTH, COUNTER(2., 'sell', 'any', .95, 'lamps are signed for here'), S('work', 'lamp trimmer station', 1.5, 'light', d=0.7, h=1.9, clear=.8, note=''), STORES(w=2., note='oil'), DRESSER('back', 'sell'), TABLE, BED('far', 'Nuleesh, by day'), STORES(note='oil'), PEGS('night cloaks'), SEAT], r1_0=[HEARTH, BED(note='made up and never slept in'), DESK(note='a buyer from Tsonac'), CHEST('far', 'pay for a stone'), DRESSER('back', 'write', 'books'), CHEST('any', 'private papers'), SEAT, BARE(note='a hanging goes here')]),
 'Canal26': H('a weaver\'s house on the gable row', MIX, OPEN, 5, L('rose', 'umber', 1.1), {'0.0': ('frame', 2.), '1.0': ('lining', 2.)}, r0_0=[HEARTH, COUNTER(2., 'sell', 'any', .95, 'cloth by the arm'), SHELF(), DRESSER(), SEAT, PEGS('hoods and wraps')], r0_0b=[M('weave', 'loom', 1.8, 1.4, 1.9, 'light from one side'), STORES(note='yarn'), SHELF()], r1_0=[M('weave', 'loom', 1.8, 1.4, 1.9), BED(note='the apprentice'), CHEST(), STORES()]),
 'Canal27': H('the sick-house of the saltrice gangs', DUN, OPEN, 2, dict(tint=(.95, .82, .66)), {'0.0': ('discs', 2.4), '1.0': ('backrest', 1.8)}, r0_0=[HEARTH, COUNTER(1.4, 'sell', 'any', .95, 'medicine and bandages'), SHELF('back', 'heal'), S('heal', 'berth', 2.1, 'far', d=.95, h=1.3, clear=.95, note='the sick'), S('heal', 'berth', 2.1, 'party', d=.95, h=1.3, clear=.95, note='the sick'), S('heal', 'berth', 2.1, 'any', d=.95, h=1.3, clear=.95, note='the sick'), M('heal', 'healer\'s table', 1.7, .9), DRESSER('back', 'heal'), WASH, SEAT, STORES(note='linen')], r1_0=[HEARTH, S('heal', 'berth', 2.1, 'far', d=.95, h=1.3, clear=.95, note='the sick'), S('heal', 'berth', 2.1, 'party', d=.95, h=1.3, clear=.95, note='the sick'), S('heal', 'berth', 2.1, 'any', d=.95, h=1.3, clear=.95, note='the sick'), S('heal', 'berth', 2.1, 'any', d=.95, h=1.3, clear=.95, note='the sick'), TABLE, CHEST('any', 'medicine'), DRESSER('back', 'heal'), WASH, SEAT, PEGS('a patient\'s things')]),
 'Canal28': H("a boat builder's yard shop, with the family above", SAX, OPEN, 5, dict(foot=('boards', (.8, .68, .55)), field='boards', tint=(.86, .8, .74)), {'0.0': ('pegs', 1.8), '1.0': ('slats', 2.)}, r0_0=[COUNTER(2., 'sell', 'any', .95, 'nails, pitch and tools'), S('work', 'boat builder station', 2.0, 'light', d=0.8, h=1.9, clear=.8, note='planks and adze'), M('store', 'stack', 2., 1.2, 1.2, 'planks'), STORES(note='pitch'), SEAT]),
 'Canal16Stilt': H('a stilt home over the canal: an eel catcher', SAX, OPEN, 2, dict(tint=(1., .92, .78)), {'0.0': ('cradle', 1.4)}, r0_0=[FIRE, COUNTER(1.2, 'sell', 'any', .95, 'eel, smoked or fresh'), BED(), BED('party'), STORES(note='eel pots'), SHELF()]),
 'Canal17Stilt': H('a stilt home over the canal: a mat weaver', SAX, OPEN, 1, dict(tint=(.76, .8, .66), field='reeds'), {'0.0': ('lining', 1.7)}, r0_0=[M('weave', 'loom', 1.8, 1.2, 1.6, 'light from one side'), S('cook', 'hearth', None, 'back', 'oven'), COUNTER(1.2, 'sell', 'any', .95, 'mats by the roll'), BED(), SHELF(), CHEST()]),
 'Canal18Stilt': H('a stilt home over the canal: an old couple', SAX, OPEN, 2, dict(foot=('weave', (.62, .5, .4)), knee=.8), {'0.0': ('pegs', 1.4)}, r0_0=[BED(), BED('any'), M('cook', 'open hearth', 1.7, 1.3, kind='firepit', gap=.7), SEAT, SHELF()]),
 'Canal23Stilt': H('a stilt home over the canal: a ferry hand', SAX, OPEN, 1, dict(field='boards', tint=(.9, .8, .7), foot=('boards', (.7, .6, .5))), {'0.0': ('ledge', 1.4)}, r0_0=[S('work', 'boat tackle', 1.8, 'light', d=.7, h=2., clear=.8), FIRE, BED(), STORES(), SMALL]),
}


# The work done in each home, by who lives there in skyrim-argonia's people (uses.py names them). (what, wide, deep, note)
TRADE = dict(Canal04=('seed sorter', 1.5, .7, 'this year\'s seed'), Canal05=('digger', 1.6, .7, 'finds are cleaned here'), Canal05Return1=('lost property', 1.5, .7, ''), Canal06=('grain sampler', 1.8, .8, ''), Canal07=('kit mender', 1.5, .7, 'straps and buckles'), Canal08Return1=('dyer', 1.8, .8, 'vats'),
             Canal12=('field papers', 1.4, .7, ''), Canal15=('fishmonger', 1.7, .7, ''), Canal16=('reed splitter', 1.7, .8, ''), Canal17=('cloth dryer', 2., .8, 'racks'), Canal18=('fish smoker', 1.6, .8, ''), Canal20=('hide scraper', 1.8, .8, 'beam and pegs'), Canal21=('candle maker', 1.4, .6, ''), Canal23=('net mender', 1.7, .7, ''), Canal24=('boat tackle maker', 1.8, .8, ''), Canal24Return1=('basket maker', 1.7, 1., ''))


for _b, _q in HOUSE.items():          # whose each house is, from the one table of uses
    if _q['holder'] == OPEN: _q['holder'] = '; '.join(dict.fromkeys(u['who'] for k, u in uses.USES.items() if k.split('.')[0] == _b))


def key(r): return r.id.split('.', 1)[1]
def house(c): return HOUSE[c.rooms[0].building]


def recipe(c, r):
    """A room's own row, or what a room of its size and place in a household is for."""
    Q = house(c); k = key(r)
    if k in Q['rooms']: return Q['rooms'][k]
    door = lambda x: any(h.kind == 'door' for y in x.holes for h in y); own = [x for x in c.rooms if key(x) not in Q['rooms'] and x.building == r.building]; ground = [x for x in own if door(x)] or own; big = r.poly.area; tr = TRADE.get(r.building); reed = r.style == 'reed'
    if r.building in ('Canal18', 'Canal01Return1') and door(r): ground = [r]          # several households: every door is a home of its own
    main = max(ground, key=lambda x: x.poly.area) is r; upper = any(x.level > 0 for x in own); side = [x for x in own if x.level == 0 and x is not max(ground, key=lambda y: y.poly.area)]
    work = [S('work', tr[0]+' station', tr[1], 'light', d=tr[2], h=1.9, clear=.8, note=tr[3])] if tr else []
    if main:
        alone = len(ground) == 1 and not upper and (not side or r.building in ('Canal18', 'Canal01Return1'))
        if reed: out = list(HUT if big > 32 else HUTLET)
        elif alone: out = [HEARTH, BED(note='the couple' if big > 22 else ''), SMALL, CHEST(), SHELF(), PEGS()] if big < 30 else [HEARTH, BED(note='the couple'), TABLE, BENCHWORK(), CHEST(), BED('party', 'a child or a parent'), DRESSER(), ANCESTORS, STORES()]
        else: out = list(HALL if big > 34 else SNUG)
        return out[:2]+work+out[2:] if not side and big > 15 else out
    if r.level == 0:
        first = side[0] is r; day = [WORKROOM, PARLOUR, STORE][sum(map(ord, r.id)) % 3]
        out = day if upper or not (first or len(side) == 1) else HUTBACK if reed else bedroom(c, r)
        return work+list(out) if first and big > 12 else list(out)
    if reed: return HUTBACK
    return bedroom(c, r)


BEDROOMS = [
    lambda big: [BED(note='the couple'), ANCESTORS, CHEST(note='clothes'), DESK(), SEAT]+([BED('party', 'a small child')] if big else []),
    lambda big: [BED('party', 'a child'), BED('far', 'a child'), CHEST('any', 'clothes and toys'), SHELF()]+([M('work', 'play floor', 1.8, 1.4, note='kept clear')] if big else []),
    lambda big: [BED(note='a lodger'), DESK(), SHELF(), PEGS('a lodger\'s things')]+([SMALL, CHEST()] if big else []),
    lambda big: [BED(note='an elder'), SEAT, ANCESTORS, CHEST('any', 'an old marriage chest')]+([BARE(1.8, note='a hanging goes here'), DRESSER()] if big else []),
    lambda big: [S('work', 'spinning', 1.4, 'light', d=.8, h=1.6, clear=.8), BED(note='the eldest daughter or son'), CHEST(), PEGS()]+([STORES(note='wool and thread')] if big else []),
    lambda big: [STORES(), BED(note='a servant or apprentice'), STORES('party', 'winter stores'), SHELF()]+([M('store', 'stack', 1.6, 1.2, 1.3, 'sacks')] if big else [])]
SHADE = ['white', 'sand', 'rose', 'sage', 'smoke', 'ochre', 'blue', 'cream', 'umber', 'slate']


def place(c, r):
    """Which of a building's rooms this is, counting every interior of the building."""
    ids = sorted({x.id for y in _cells() for x in y.rooms if x.building == r.building}); return ids.index(r.id)


def _cells():
    import plan
    return plan.cells().values()


def bedroom(c, r):
    """Bedrooms of one building take turns, starting at a different one in each building."""
    n = sum(map(ord, r.building))+place(c, r); return BEDROOMS[n % len(BEDROOMS)](r.poly.area > 21)


# What sets one stone-built home apart from the next beyond its colours: its painted band, its ceiling, its floor.
VARY = {
 'Canal11': dict(field='lime', tint=(1., .95, .84), band=('bluetile', .34), ceil='vault', rib='voussoir', cornice='mould', floor='redtile', border=None),
 'Canal12': dict(L('cream', 'indigo', 1.55, True), field='lime', band=('mould', .3), ceil='painted', cornice='carved', floor='flag'),
 'Canal27': dict(L('sand', 'rust', 1.45), field='lime', band=('strap', .16), ceil='beams', rib='beam', cornice='carved', floor='redtile', border=None),
 'Canal03': dict(band=('strap', .15), ceil='beams', cornice='carved'), 'Canal03Return1': dict(band=('bluetile', .3), border=None), 'Canal04': dict(band=('inlay', .26)), 'Canal04Return1': dict(band=('carved', .24), ceil='beams', cornice='strap'),
 'Canal08': dict(band=('teal', .22), floor='redtile', border='teal'), 'Canal08Return1': dict(band=('strap', .15), floor='redtile', border=None), 'Canal09': dict(band=('teal', .2), ceil='beams', cornice='strap'), 'Canal13': dict(band=('inlay', .26), tint=np.array((.80, .64, .47))),
 'Canal19': dict(band=('carved', .24), floor='paving', border='inlay'), 'Canal22': dict(band=('wine', .3), floor='redtile', border=None), 'Canal25': dict(band=('mould', .24), ceil='beams', cornice='carved'), 'Canal25Return1': dict(band=('inlay', .26), floor='paving', border='teal'),
 'Canal25Return2': dict(band=('strap', .15), ceil='painted', cornice='wine', floor='redtile', border=None), 'Canal18': dict(ceil='beams', cornice='lash'), 'Cardruhn': dict(band=('wine', .3), border='bluetile')}


def look(c, r):
    q = {k: v for k, v in house(c)['look'].items()}; n = place(c, r); q.update(VARY.get(r.id.split('.')[0], {}))
    if r.level and q.get('line') and r.level > 1: q = {k: v for k, v in q.items() if k not in ('line', 'wash', 'gilt')}
    if r.building == 'StoneMarket': r.style = 'tsonac'
    if n and r.building not in F_.PUBLIC and r.building not in ('SaintRoris', 'ConclaveOne', 'Votives', 'MerchantHall', 'Ulvarys'):      # a second room is never the first again: another shade, another line, or none
        base = sum(map(ord, r.building))
        if r.style in ('dres', 'tile'):
            up, low = SHADE[(base+3*n) % 10], SHADE[(base+7*n+4) % 10]; q['tint'] = np.array(W[up])
            if n % 3 != 2 and up != low: q.update(wash=np.array(W[low])/np.array(W[up]), line=[1.05, 1.6, 1.3, 1.8][n % 4], gilt=n % 4 == 1)
            else: [q.pop(k, None) for k in ('wash', 'line', 'gilt')]
        elif r.style == 'timber' and q.get('field') == 'lime' and n % 2:          # plaster between timbers: another wash, with or without a low band
            up, low = SHADE[(base+3*n) % 10], SHADE[(base+7*n+4) % 10]; q['tint'] = np.array(W[up])
            if n % 4 == 1 and up != low: q.update(wash=np.array(W[low])/np.array(W[up]), line=1.55, gilt=False)
            else: [q.pop(k, None) for k in ('wash', 'line', 'gilt')]
        elif r.style in ('timber', 'reed'):
            t = np.array(q.get('tint', (1., 1., 1.))); q['tint'] = t*np.array([(1., .93, .84), (.86, .92, .84), (1.05, 1., .92), (.88, .8, .74)][n % 4]); q['knee'] = [.55, 1.15, .85, 1.35][n % 4]
        elif q.get('field') == 'lime' or r.style == 'imperial': q['tint'] = np.array(W[SHADE[(base+3*n) % 10]]); q['field'] = 'lime' if n % 3 else q.get('field', 'rubble')
    q.update(CLOSE.get(r.id, {})); return q


# Where a way beside a stair or a rail is only as wide as a person, the wall there has no stone foot to stand in it. No painted line is laid on woven mats.
CLOSE = {'Canal05Return1.0.0': dict(lip=True), 'Canal05Return1.0.1': dict(line=None, gilt=False), 'Canal06.0.1': dict(out=0.), 'ResinShop.2.0': dict(parapet=.07), 'ResinShop.2.1': dict(out=0., band=None)}


QUAY = dict(DockTavern=1, MothBond=1, SaltriceQueen=1, HideStore=2, MerchantHall=5, ThornPalace=3, Vicecanons=3, TearFactors=3, OldKeep=1, Nine=3, WestForge=1)
def woods(building):
    """Which woods a house is built of (palette.WOODS): grey over the water, dark in the halls, the rest in turn."""
    return QUAY[building] if building in QUAY else 2 if 'Stilt' in building else sum(map(ord, building)) % 5


def finish(c):
    Q = house(c)
    try: _finish(c, Q)
    finally: people.settle(c, c.rooms[0].building, Q['by'])


def _finish(c, Q):
    for r in c.rooms:
        base = list(recipe(c, r)); sg = Q['sign'].get(key(r))
        if sg: n, w = sg; k = min(1+bool(base and base[0].get('fit') in ('hearth', 'altar', 'dais', 'forge')), len(base)); base.insert(k, S('sit' if n in ('backrest', 'rest') else 'look', 'own wall', w, 'showy', n))
        c.pieces = dict(c.pieces); keep = snapshot(c, r); best = None; order = base
        F = F_.Floor(r); F_.piers(c, r); restore(c, r, keep); wide = []
        for w in (.6, .45, .34, .27):              # the widest walk the empty room allows, then narrower where furniture needs it
            F.wide = w
            if F.joined(): wide.append(w)
        for w in wide or [.27]:
            order = base
            for turn in range(3):                   # what would not fit is tried again before the rest
                restore(c, r, keep); missed = fill(c, r, order, w); cost = sum(3 if q.get('fit') or q['use'] in ('cook', 'sleep', 'sell') else 1 for q in missed)+dict(zip((.6, .45, .34, .27), (0, .9, 2.5, 4.)))[w]
                if best is None or cost < best[0]: best = (cost, order, w); full = not missed
                if not missed: break
                order = missed+[q for q in order if not any(q is z for z in missed)]
            if full: break
        restore(c, r, keep); missed = fill(c, r, best[1], best[2])
        F_.springs(c, r); F_.lights(c, r, r.F, max(1, round(r.poly.area/(17 if sum(x.poly.area for x in c.rooms) < 420 else 36)))); r.missed = [q['role'] for q in missed]
        if not r.F.joined(): c.fault.append(r.id+' has no clear route')


def snapshot(c, r): return {k: len(getattr(c, k)) for k in ('refs', 'reserves', 'lights', 'fires', 'notes')}, [list(x) for x in r.claims], set(c.pieces)
def restore(c, r, keep):
    n, claims, pieces = keep
    for k, v in n.items(): del getattr(c, k)[v:]
    r.claims[:] = [list(x) for x in claims]
    for k in set(c.pieces)-pieces: del c.pieces[k]


def fill(c, r, steps, wide=.27):
    F = F_.Floor(r); F.wide = wide; r.F = F; F_.piers(c, r); missed = []
    for q in steps:
        if not (F_.middle if 'mid' in q else F_.rows if 'rows' in q else F_.cage if 'cage' in q else F_.put)(c, r, F, q): missed.append(q)
    return missed

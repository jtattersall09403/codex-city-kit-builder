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

F_.KIT.update({k: (None, None, v[2], v[3], bool(v[4])) for k, v in signs.SIGNS.items()})


# ------------------------------------------------------------------------------------------- one step
def S(use, role, w=None, where='any', fit=None, d=None, h=None, clear=None, note='', tall=None): return dict(use=use, role=role, w=w, where=where, fit=fit, d=d, h=h, clear=clear, note=note, tall=tall)
def M(use, role, w, d, h=.8, note='', kind=None, gap=.6): return dict(use=use, role=role, mid=(w, d), h=h, kind=kind, note=note, gap=gap)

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
W = dict(white=(1., .97, .92), cream=(.95, .88, .74), sand=(.90, .74, .52), ochre=(.88, .56, .26), rose=(.88, .60, .46), rust=(.66, .33, .20), sage=(.62, .70, .50), blue=(.52, .64, .76), slate=(.42, .47, .50), umber=(.56, .42, .30), wine=(.46, .19, .16), teal=(.27, .48, .44), smoke=(.62, .57, .50), indigo=(.27, .31, .50))
def L(up, low=None, line=1.35, gilt=False, **k):
    q = dict(tint=np.array(W[up]), **k)
    if low: q.update(wash=np.array(W[low])/np.array(W[up]), line=line, gilt=gilt)
    return q


def H(use, by, holder, sleeps, look, sign=None, **rooms): return dict(use=use, by=by, holder=holder, sleeps=sleeps, look=look, sign=sign or {}, rooms={k.replace('_', '.').lstrip('r'): v for k, v in rooms.items()})
DUN, SAX, IMP, VEL, TSO, MIX = 'Dunmer', 'Saxhleel', 'Imperial', 'Dunmer (Velothi)', 'Saxhleel of old Tsonac', 'Dunmer and Saxhleel dock families'
OPEN = 'a household not yet named'

HOUSE = {
 # ------------------------------------------------ public rooms and trade
 'ThornPalace': H('the seat of Thorn: reception, records and the ruler\'s household', DUN, 'the Vicecanons and field-owners who hold Thorn', 4, L('cream', 'wine', 1.7, True, floor='dressed', border='inlay'), {'0.0': ('channels', 6.)},
    r0_0=[S('rule', 'seat of audience', 3.2, 'face', 'dais', d=2.2, clear=2., note='the ruler\'s seat, seen from the door'), S('guard', 'guard post', 1.0, 'near', d=.9, h=2., clear=.6), S('guard', 'guard post', 1.0, 'near', d=.9, h=2., clear=.6), COUNTER(3.2, 'write', 'any', 1.0, 'the clerks\' counter for petitions'), S('sit', 'waiting bench', 2.6, 'light', 'bench'), S('sit', 'waiting bench', 2.6, 'light', 'bench'), DRESSER('back', 'write', 'land records'), DRESSER('back', 'write', 'land records'), M('sit', 'open floor for hearings', 4., 3., note='kept empty'), BARE(3.)],
    r0_1=[HEARTH, M('eat', 'long table', 4., 1.2, note='council and guests'), S('sit', 'bench', 2.6, 'light', 'bench'), S('sit', 'bench', 2.6, 'light', 'bench'), DESK(), DESK(), DRESSER('back', 'write'), S('guard', 'guard post', 1., 'near', d=.9, h=2., clear=.6), BARE(3.)],
    r0_2=[HEARTH, BED(note='the ruler'), CHEST(), DESK(), DRESSER(), SEAT, ANCESTORS], r0_2b=[HEARTH, M('eat', 'table', 2.4, 1.1), SEAT, SEAT, DRESSER(), BARE(3.)], r0_2c=[BED(note='guest'), CHEST(), SEAT, DESK()], r0_2d=[BED(note='steward'), BED('party', 'steward\'s kin'), DESK(), CHEST(), SHELF()]),
 'Vicecanons': H('the Vicecanons\' office: hearings, the log of land and water, evidence', DUN, 'the Vicecanons', 1, L('cream', 'umber', 1.5, floor='dressed'), {'1.0': ('board', 1.5)},
    r1_0=[S('judge', 'factor\'s bench', 2.4, 'face', 'counter', note='both claimants see each other and the factor'), S('sit', 'claimant bench', 1.6, 'light', 'bench'), S('sit', 'claimant bench', 1.6, 'party', 'bench'), M('judge', 'open floor between claimants', 1.8, 1.4), DRESSER('back', 'write', 'the log is handed over here')],
    r1_1=[CAGE('evidence and stolen goods', 2.3, 1.9, note='locked; stolen goods chest and evidence'), DESK('light', note='the clerk'), DRESSER('back', 'write'), CHEST()], r1_2=[BED(note='the clerk on duty'), CHEST(), DESK(), SHELF()], r0_0=[DESK('light', note='the clerk of the log'), DRESSER('back', 'write'), SEAT], r0_1=[DRESSER('back', 'write'), DRESSER('party', 'write'), DESK()], r0_2=[SHELF('back', 'write'), STORES(), CHEST()]),
 'Riana': H('a public reading hall over one narrow stair', DUN, 'its keeper is not named', 1, L('white', 'sage', 1.1, floor='redtile'), {'0.0': ('rest', 1.8), '0.1': ('rest', 1.8)},
    r0_0=[SHELF('back', 'write', 'books'), S('sit', 'bench', 1.3, 'light', 'bench')], r0_1=[SHELF('back', 'write', 'books'), DRESSER('back', 'write', 'books'), S('sit', 'bench', 1.3, 'light', 'bench')], r1_0=[BED(note='the keeper'), CHEST(), HEARTH, DESK()]),
 'SaintRoris': H('the shrine of Saint Roris', VEL, 'the Temple', 0, dict(tint=(.98, .95, .9), floor='dressed', border='teal'), {},
    r0_0=[S('pray', 'altar', None, 'face', 'altar', note='the devotion point; its front stays open'), S('sit', 'kneeling bench', 1.8, 'light', 'bench'), S('sit', 'kneeling bench', 1.8, 'light', 'bench'), S('pray', 'offerings', 1.2, 'any', d=.5, h=1., clear=.8), S('wash', 'basin', None, 'near', 'basin')]),
 'SaintRorisReturn1': H('the shrine\'s priests: vestry, lamps, dormitory and the healer\'s room', VEL, 'the Temple', 6, L('smoke', floor='dressed'), {'2.0': ('oilpans', 1.6), '1.0b': ('discs', 2.2)},
    r2_0=[HEARTH, M('eat', 'refectory table', 2.6, .9), SEAT, BENCHWORK(), DRESSER(), WASH], r0_0=[STORES(), STORES(), DRESSER(), CHEST()], r1_0=[S('heal', 'berth', 2.1, 'far', d=.95, h=1.3, clear=.95, note='the sick'), S('heal', 'berth', 2.1, 'party', d=.95, h=1.3, clear=.95), WASH, DRESSER('back', 'heal'), SEAT], r1_0b=[DESK(), DRESSER('back', 'write'), SEAT, BARE()]),
 'ConclaveOne': H('the enchanter and spell trader under the small dome', VEL, 'the Conclave\'s enchanter', 0, dict(tint=(.85, .9, 1.), floor='redtile', border='teal'), {'0.0': ('radial', 2.7)},
    r0_0=[COUNTER(2., 'sell', 'far', .95, 'scrolls and gems'), S('work', 'enchanting table', 1.8, 'any', d=1.2, h=2., clear=1.2, note='pale wall behind shows the work'), S('sit', 'bench', 1.6, 'light', 'bench'), DRESSER('back', 'sell'), CHEST()]),
 'Votives': H('lamp oil and offerings for the shrines', VEL, 'the seller is not named', 1, L('smoke', 'blue', 1.2, floor='dressed'), {'0.0': ('oilpans', 1.3)}, r0_0=[S('sell', 'counter', 1.4, 'any', 'counter'), SHELF('back', 'sell')], r0_1=[BED(), CHEST()]),
 'Nine': H('the chapel of the Nine', IMP, 'the Nine\'s remaining priest', 0, dict(tint=(1., .98, .94), wash=(.50, .60, .74), line=3.3, gilt=True, field='lime', foot=('dressed', (.62, .64, .68)), arch='round', floor='redtile', border=None, ceil='painted'), {},
    r0_0=[S('pray', 'shrine', None, 'face', 'niche9'), *[S('pray', 'shrine', None, 'any', 'niche9') for _ in range(5)], *[M('sit', 'pew', 2.2, .5, .9, 'benches face the first shrine', gap=.45) for _ in range(4)], S('wash', 'basin', None, 'near', 'basin')], r1_0=[HEARTH, BED(note='the priest'), DESK(), DRESSER('back', 'write'), CHEST(), TABLE, STORES()]),
 'NineReturn1': H('lodgings let by the chapel', IMP, 'the Nine\'s remaining priest', 4, dict(field='lime', tint=W['cream'], arch='round'), {'0.0': ('backrest', 1.7)}),
 'OldKeep': H('the watch of Thorn: the desk, the bounty book, the sergeant above', IMP, 'the Vicecanons\' watch', 2, dict(), {'0.0': ('pegs', 2.0)},
    r0_0=[COUNTER(3., 'guard', 'face', 1.0, 'bounties are paid here'), S('sit', 'petition bench', 2., 'light', 'bench'), HEARTH, M('eat', 'guards\' table', 1.8, .9), DRESSER('back', 'guard', 'bounty records'), CHEST(use='guard', note='seized weapons'), S('guard', 'guard post', 1., 'near', d=.9, h=2., clear=.6)], r0_1=[DESK(note='the sergeant'), CHEST(), DRESSER('back', 'write')], r0_2=[BED(note='the sergeant'), CHEST(), SEAT]),
 'OldKeepReturn1': H('the watch\'s barracks and arms room', IMP, 'the Vicecanons\' watch', 10, dict(field='lime', tint=W['smoke'], arch='round'), {'1.1': ('pegs', 2.4), '0.1b': ('pegs', 1.8)},
    r0_0=[HEARTH, M('eat', 'mess table', 2.6, .9), BENCHWORK(), DRESSER(), WASH], r0_0b=[S('guard', 'arms rack', 2., 'back', d=.5, h=2., clear=.9, tall=True), S('guard', 'arms rack', 2., 'party', d=.5, h=2., clear=.9, tall=True), CHEST(use='guard')], r1_0=[M('guard', 'drill floor', 2.6, 2.4, 2., 'kept clear'), S('sit', 'bench', 2., 'light', 'bench'), S('guard', 'arms rack', 2., 'back', d=.5, h=2., clear=.9, tall=True)],
    **{k: [S('sleep', 'watch bunk', None, 'far', 'tiers'), S('sleep', 'watch bunk', None, 'party', 'tiers'), CHEST(), CHEST()] for k in ('r0_1', 'r0_1b', 'r1_1', 'r1_1b', 'r2_1')}),
 'WestForge': H('the west forge, with the smith\'s and Huzei\'s rooms above', IMP, 'the smith, with Huzei', 2, dict(floor='dressed', border=None), {'0.0': ('pegs', 1.6)},
    r1_0=[S('forge', 'forge', None, 'back', 'forge'), M('forge', 'anvil', 1.2, .8, .9, 'room to swing on every side', gap=.8), S('forge', 'quench trough', 1.4, 'any', d=.6, h=.8, clear=.8), S('forge', 'grindstone', 1.2, 'light', d=.8, h=1.2, clear=.9), STORES(note='charcoal and bar iron')], r0_0=[COUNTER(1.8, 'sell', 'face', .95, 'finished work'), DRESSER('back', 'sell'), CHEST()], r0_1=[HEARTH, SMALL, BENCHWORK(), BED(note='Huzei')], r0_2=[BED(note='the smith'), CHEST(), SEAT, SHELF()]),
 'TollClerk': H('the clerk\'s office: papers received, copied and kept', IMP, 'the clerk', 1, dict(field='lime', tint=W['sand'], arch='round'), {'1.0': ('board', 1.8)},
    r1_0=[COUNTER(3., 'write', 'face', 1.0, 'documents are received here'), S('sit', 'waiting bench', 2., 'light', 'bench'), DRESSER('back', 'write'), DRESSER('back', 'write'), DESK(), CHEST(note='private papers')]),
 'TollClerkReturn1': H('the paper store and the copyists', IMP, 'the clerk', 0, dict(arch='round'), {'0.0': ('battens', 2.4)}, r0_0=[DESK(), DESK(), DRESSER('back', 'write'), DRESSER('party', 'write'), HEARTH], r1_0=STORE),
 'ResinShop': H('the resin seller: shop, still-room and home', VEL, 'the apothecary', 2, L('sage', floor='redtile'), {'1.0': ('slips', 1.8)},
    r1_0=[COUNTER(2.2, 'sell', 'face', .95, 'the seller stands behind'), DRESSER('back', 'sell', 'jars'), SHELF('back', 'sell'), S('heal', 'alchemy table', 1.7, 'any', d=1., h=1.9, clear=1., note='the still; its window side stays free'), SEAT], r2_0=[STORES(w=1.2)], r2_1=[SHELF()], r0_0=[HEARTH, SMALL], r0_1=[BED(), CHEST()]),
 'ResinShopReturn1': H('the drying loft and the resin store', VEL, 'the apothecary', 0, L('smoke', floor='deck'), {'1.0': ('battens', 2.2)}, r0_0=[STORES(), SHELF(), STORES()], r1_0=[M('work', 'drying racks', 2., 1., 2., 'air on all sides'), M('work', 'sorting table', 1.8, .9), STORES(w=2.), SHELF(), SEAT]),
 'GuildGranary': H('the grain store in the old Mages Guild hall', DUN, 'the grain factors', 0, L('cream', 'umber', 1.2), {'2.0': ('slats', 2.6)},
    r2_0=[S('store', 'grain bin', 2.2, 'back', 'bins'), S('store', 'grain bin', 2.2, 'party', 'bins'), S('store', 'grain bin', 2.2, 'any', 'bins'), M('store', 'sack stack', 1.8, 1.2, 1.5)], r0_0=[DESK(note='the tally'), STORES()], r1_0=[S('store', 'grain bin', 2.2, 'back', 'bins'), STORES()]),
 'Cardruhn': H('House Cardruhn\'s household rooms and shipping desk', DUN, 'House Cardruhn', 2, L('rose', 'wine', 1.45, True), {'1.0': ('pins', 1.4)}, r0_0=[HEARTH, BED(), BED('party'), CHEST(), ANCESTORS], r1_0=[COUNTER(2., 'sell', 'face', .95, 'the shipping desk'), CHEST(note='shipping strongbox, lid free'), DRESSER('back', 'keep'), DESK(), SEAT]),
 'TearFactors': H('lodging for visiting traders of Tear', DUN, 'the factors of Tear', 4, L('sand', 'rust', 1.6, floor='redtile'), {'1.1': ('pegs', 1.4)}, r1_0=[COUNTER(1.6, 'sell', 'face', .95), SHELF()], r0_0=[HEARTH, SMALL, STORES()], r0_1=[BED(), CHEST(note='travelling case')], r0_2=[BED(), CHEST()], r1_1=[BED(), CHEST(note='travelling case'), SEAT]),
 'Ulvarys': H('the Ulvarys counting-house and warehouse on the ship quay', MIX, 'the Ulvarys factor', 1, L('sand', 'umber', 1.7, floor='deck', border=None), {'0.0': ('battens', 4.), '0.1': ('board', 1.8)},
    r0_0=[CAGE('factor\'s partition', 4.0, 3.2, 'write', 'the factor\'s desk; the letter chest stands here, apart from the cash strongbox', (DESK('any', note='seal and ledgers'), CHEST('any', 'the letter chest'))), COUNTER(3., 'sell', 'near', 1.0, 'goods are weighed in and out'), *[M('store', 'stack', 2.4, 1.6, 2.2, 'bales to head height; gaps between stacks hide a person', gap=.62) for _ in range(5)], STORES(w=2.4), STORES(w=2.4), STORES(w=2.), S('guard', 'hiding spot', 1., 'corner', d=.9, h=2., clear=.5, note='out of both patrols\' sight; leads to the loft stair')],
    r0_1=[CAGE('strongroom', 3., 2.6, 'keep', 'the strongbox of 400 gold, an Expert lock at night', (CHEST('any', 'the cash strongbox'),)), HEARTH, DESK(note='the clerks'), DESK(), BED(note='the watchman'), DRESSER('back', 'write'), STORES(w=2.), STORES(w=2.), M('store', 'stack', 2., 1.4, 1.8), S('guard', 'quiet way out', 1., 'light', d=.9, h=2., clear=.5, note='the escape by the roof hatch or window')]),
 'MerchantHall': H('the brokers\' hall under the amber gable', MIX, 'its tenant is not settled', 0, L('white', 'teal', 1.3, True), {'0.0': ('discs', 3.6), '0.1': ('frame', 2.4)},
    r0_0=[COUNTER(3.4, 'sell', 'face', 1.1, 'samples are shown'), M('sell', 'brokers\' table', 2.2, 1.1), M('sell', 'brokers\' table', 2.2, 1.1), S('sit', 'bench', 2.4, 'light', 'bench'), S('sit', 'bench', 2.4, 'light', 'bench'), DRESSER('back', 'sell'), HEARTH, STORES()], r0_1=[M('sell', 'private table', 1.8, 1.), DESK(), DESK(), DRESSER('back', 'write'), S('sit', 'bench', 2.4, 'light', 'bench'), CHEST()]),
 'StoneMarket': H('the public balance in the old Tsonac stone hall', TSO, 'the town', 0, dict(), {'0.0': ('wave', 5.)},
    r0_0=[M('sell', 'public balance', 2.8, 2.8, 2.6, 'the beam swings over the plinth; keep the ring free', 'balance', 1.2), COUNTER(3., 'sell', 'face', 1.1, 'the weigher\'s counter'), *[S('sell', 'pitch', 2.4, 'any', d=1.4, h=2., clear=1.2, note='a stall') for _ in range(5)], S('sit', 'bench', 2.8, 'light', 'bench'), S('sit', 'bench', 2.8, 'light', 'bench'), S('guard', 'guard post', 1., 'near', d=.9, h=2., clear=.6)]),
 'DockTavern': H('the dock tavern, with rooms to let', MIX, 'the innkeeper', 4, dict(floor='deck', border=None, foot=('boards', (.8, .75, .72)), field='lime', tint=W['ochre'], arch='rect'), {'1.0': ('pegs', 2.4), '1.1b': ('mats', 2.2)},
    r1_0=[COUNTER(3.2, 'sell', 'face', 1.0, 'the bar; the server walks behind'), DRESSER('back', 'sell', 'cups and bottles'), HEARTH, SMALL, SMALL, S('sit', 'bench', 2., 'light', 'bench')], r0_0=[HEARTH, TABLE, SMALL, BENCHWORK(), STORES(note='kegs'), S('sit', 'bench', 2., 'light', 'bench'), S('sit', 'quiet corner', 1.2, 'corner', d=.9, h=2., clear=.6, note='where a purse-cutter watches the bar')], r1_1=[BED(note='let'), CHEST(), SEAT], r1_1b=[BED(note='let'), CHEST(), SEAT]),
 'HideStore': H('the hide store on the quay', MIX, 'the hide factor', 1, dict(field='lime', tint=W['smoke'], foot=('boards', (1., .92, .85)), beamtint=(.95, .9, .85)), {'0.0b': ('battens', 3.), '0.1b': ('battens', 2.2)}, r0_0=[COUNTER(2., 'sell', 'face', .95), M('store', 'hide stack', 1.8, 1.2, 1.2), STORES()], r0_0b=[M('work', 'drying racks', 2.2, .9, 2., 'air on all sides'), S('work', 'drying rack', 2., 'party', d=.6, h=2., clear=.8), STORES(), WASH], r0_1=[BED(note='the keeper'), CHEST(), DESK()], r0_1c=STORE[:2], r0_1b=[M('store', 'hide stack', 1.8, 1.2, 1.2), STORES(), STORES()]),
 'TwoLanterns': H('Llaros Seloth\'s house, known by its two lanterns', DUN, 'Llaros Seloth', 3, L('umber', 'indigo', 1.5, floor='redtile'), {'0.0': ('board', 1.6)},
    r0_0=[HEARTH, TABLE, S('work', 'repair bench', 1.7, 'light', d=.65, h=1., clear=.95, note='cord and tools; nothing here shows what the house is'), DRESSER(), BARE(1.6, note='clean wall where a bedfold rests'), PEGS()], r0_1=[S('sleep', 'berth', 2.1, 'far', d=.95, h=1.3, clear=.95, note='the member\'s bed'), CHEST(note='the member\'s chest'), SHELF(), SEAT], r0_2=[BED(note='Llaros Seloth'), CHEST(), DESK(), SEAT], r1_0=HALL, r1_1=BEDS),
 'TwoLanternsReturn1': H('the back house: a plain household before a private turn', DUN, 'Llaros Seloth', 5, L('smoke', 'umber', 1.2), {'1.0': ('mats', 2.2)}),
 # ------------------------------------------------ the fort
 'MothBarracks': H('the garrison\'s barracks: eight watch bunks and one for a guest', IMP, 'the Archwardens', 9, dict(), {'0.1': ('pegs', 1.8)}, r0_0=[S('sleep', 'watch bunk', None, 'far', 'tiers'), S('sleep', 'watch bunk', None, 'party', 'tiers'), HEARTH, SMALL, CHEST()], r0_1=[S('sleep', 'watch bunk', None, 'far', 'tiers'), S('sleep', 'watch bunk', None, 'party', 'tiers'), CHEST(), CHEST()], r1_0=[BED(note='the guest'), CHEST(), M('eat', 'mess table', 2., .9), BENCHWORK(), S('guard', 'arms rack', 1.8, 'back', d=.5, h=2., clear=.9, tall=True)]),
 'MothCaptain': H('the captain\'s quarters', IMP, 'the captain of the Archwardens', 1, dict(field='lime', tint=W['cream'], arch='round'), {'1.0': ('board', 1.2)}, r0_0=[DESK(note='orders'), DRESSER('back', 'write'), HEARTH, S('sit', 'bench', 1.6, 'light', 'bench')], r1_0=[M('eat', 'table', 1.6, .9), CHEST(note='the pay chest'), S('guard', 'shield rest', 1.2, 'party', d=.3, h=2., clear=.8, tall=True)], r1_1=[BED(note='the captain'), CHEST(), DESK(), SEAT]),
 'MothArms': H('the quartermaster\'s armoury', IMP, 'the quartermaster of the Archwardens', 1, dict(foot=('dressed', (.5, .52, .56))), {'1.0': ('battens', 1.8)}, r0_0=[COUNTER(2.4, 'sell', 'face', .95, 'arms are issued and sold'), S('guard', 'arms rack', 1.8, 'back', d=.5, h=2., clear=.9, tall=True), CHEST()], r1_0=[S('guard', 'arms rack', 1.8, 'back', d=.5, h=2., clear=.9, tall=True), S('guard', 'arms rack', 1.8, 'party', d=.5, h=2., clear=.9, tall=True), S('work', 'grindstone', 1.2, 'light', d=.8, h=1.2, clear=.9)], r1_1=[BED(note='the quartermaster'), CHEST(), DESK(), SHELF()]),
 'MothBond': H('the lock-up: two cells, evidence, and the confiscation store', IMP, 'the Archwardens', 1, dict(foot=('dressed', (.45, .47, .5)), knee=1.1), {'0.1': ('battens', 1.8)}, r0_0=[CAGE('cell', 2.4, 2.2, 'hold', 'a prisoner\'s bed', (S('sleep', 'berth', 2.1, 'any', d=.8, h=1.3, clear=.3),)), CAGE('cell', 2.4, 2.2, 'hold', 'a prisoner\'s bed', (S('sleep', 'berth', 2.1, 'any', d=.8, h=1.3, clear=.3),)), DESK('any', 'guard', 'the gaoler')], r0_1=[CAGE('confiscation store', 2.6, 2.2, 'keep', 'seized moon sugar, locked'), CHEST(use='keep', note='evidence'), CHEST(use='keep', note='prisoners\' gear'), DESK(note='the bond clerk')], r1_0=[HEARTH, SMALL, BED(note='the gaoler'), CHEST(), DRESSER()]),
 # ------------------------------------------------ homes: their holders are open
 'Canal01': H('a home by the wagon yard', SAX, OPEN, 2, dict(foot=('boards', (.6, .5, .44)), beamtint=(.8, .72, .66)), {'0.0': ('pegs', 1.4), '1.0': ('slats', 2.)}),
 'Canal01Return1': H('three small homes joined along the barrack walk', SAX, OPEN, 5, dict(field='lime', tint=W['smoke'], foot=('boards', (.9, .8, .7))), {'1.0': ('ledge', 1.6)}),
 'Canal02': H('a house on the fort road', DUN, OPEN, 3, L('cream', 'sand', 1.5), {'0.0': ('backrest', 1.7), '0.1b': ('chevron', .6)}),
 'Canal02Return1': H('a house on the west post corner', DUN, OPEN, 4, L('sand', 'teal', 1.25), {'0.0': ('discs', 1.8)}),
 'Canal03': H('a tall narrow house by the old mill', DUN, OPEN, 4, L('white', 'blue', 1.15, floor='deck'), {'1.0': ('slips', 1.3)}),
 'Canal03Return1': H('a house on the salt court turn', DUN, OPEN, 4, L('rose', floor='redtile'), {'0.0': ('pegs', 2.)}),
 'Canal04': H('a two-room tower house over the Nine\'s way, and its neighbour', DUN, OPEN, 5, L('cream', 'ochre', 1.4, True), {'0.0': ('chevron', .6), '1.0': ('ledge', 1.6)}),
 'Canal04Return1': H('a row of homes behind a pierced screen', DUN, OPEN, 8, L('sage', 'umber', 1.3), {'1.0': ('screenvent', 1.6), '2.0': ('wave', 2.4), '0.0': ('discs', 1.6)}),
 'Canal05': H('a dock home on the lower pass', SAX, OPEN, 2, dict(foot=('reeds', (1, .95, .85)), knee=.7), {'0.0': ('backrest', 1.7)}),
 'Canal05Return1': H('a home at the reed end', SAX, OPEN, 3, dict(field='weave', foot=('boards', (.85, .7, .6))), {'0.0': ('mats', 2.)}),
 'Canal06': H('a tall timber home on the salt steps', SAX, OPEN, 4, dict(field='lime', tint=W['ochre'], foot=('boards', (.7, .5, .4))), {'1.0': ('ledge', 2.)}),
 'Canal07': H('an old Imperial house by the forge', IMP, OPEN, 3, dict(field='lime', tint=W['rose'], arch='round'), {'0.0': ('pins', 1.1)}),
 'Canal08': H('a house over the market', DUN, OPEN, 3, L('ochre', 'wine', 1.2), {'0.0': ('wave', 2.4)}),
 'Canal08Return1': H('a house on the dock lane behind the market', DUN, OPEN, 4, L('cream', 'slate', 1.0), {'0.0': ('vents', 1.6)}),
 'Canal09': H('a craftsman\'s home on the salt court', MIX, OPEN, 2, L('sage', 'umber', 1.2), {'1.0': ('board', 1.6)}),
 'Canal10': H('a very small tall house by the cistern', MIX, OPEN, 3, L('white', 'indigo', 1.2), {'1.0': ('chevron', .6)}),
 'Canal11': H('a stone house between two stairs', DUN, OPEN, 5, dict(tint=(.98, .92, .8)), {'0.0': ('ledge', 1.8), '1.0': ('discs', 1.8)}),
 'Canal12': H('a stone house high on the upper pass', DUN, OPEN, 5, dict(tint=(.86, .9, .98), band=('mould', .3)), {'1.0': ('wave', 2.6)}),
 'Canal13': H('a narrow house by the east court', DUN, OPEN, 3, L('umber', 'slate', 1.3), {'0.0': ('slips', 1.4)}),
 'Canal14': H('a reed house with an open hearth', SAX, OPEN, 5, dict(), {'0.0': ('mats', 2.5), '1.0': ('cradle', 1.6)}),
 'Canal15': H('a fisher\'s house at the reed end', SAX, OPEN, 3, dict(tint=(.8, .82, .72), foot=('boards', (.8, .75, .7)), knee=.7), {'0.0': ('cradle', 1.6)}),
 'Canal16': H('a reed house in the mill alley', SAX, OPEN, 3, dict(tint=(1., .86, .66)), {'0.0': ('frame', 1.8)}),
 'Canal17': H('a wide drying-lane house', SAX, OPEN, 4, dict(field='reeds', tint=(.95, .9, .8), foot=('weave', (.7, .6, .5)), knee=.9), {'0.0': ('pegs', 2.)}),
 'Canal18': H('a cluster of small reed homes at the dock steps', SAX, OPEN, 5, dict(tint=(.78, .72, .66), foot=('reeds', (.8, .75, .7))), {'2.0': ('slats', 2.2), '3.0': ('mats', 2.)}),
 'Canal19': H('a tall house by the blue arcade', DUN, OPEN, 3, L('cream', 'blue', 1.62), {'0.0': ('discs', 2.)}),
 'Canal20': H('a hide worker\'s home on the arrival lane', SAX, OPEN, 3, dict(field='lime', tint=W['rust'], foot=('boards', (.7, .6, .5))), {'0.0': ('slats', 1.8)}),
 'Canal21': H('a small round-cornered house in the shrine court', VEL, OPEN, 2, L('blue', floor='redtile'), {'1.0': ('cups', 1.3)}),
 'Canal22': H('two tiny homes at the hearing recess', DUN, OPEN, 2, L('smoke', 'wine', .95, True), {}),
 'Canal23': H('a boatman\'s home by the weigh yard', SAX, OPEN, 3, dict(foot=('boards', (.55, .6, .6)), beamtint=(.8, .8, .78)), {'0.0': ('cradle', 1.5)}),
 'Canal24': H('a dock home open to the arrival quay', SAX, OPEN, 3, dict(field='weave', tint=(.9, .85, .75), foot=('boards', (.75, .6, .5))), {'0.0b': ('screenvent', 1.5)}),
 'Canal24Return1': H('a basket maker\'s home on the arrival quay', SAX, OPEN, 3, dict(field='lime', tint=W['sage'], foot=('boards', (.8, .7, .6))), {'0.0': ('pegs', 2.2)}),
 'Canal25': H('a house with a small shop under the west gallery', DUN, OPEN, 4, L('ochre', 'umber', 1.0), {'0.0': ('frame', 1.8)}, r0_0=[COUNTER(2., 'sell', 'face', .95), DRESSER('back', 'sell'), STORES(), SEAT], r0_0b=HALL),
 'Canal25Return1': H('a house with its stair at the turn', DUN, OPEN, 4, L('sand', 'sage', 1.5), {'0.0': ('ledge', 1.8)}),
 'Canal25Return2': H('two single homes on the upper pass', DUN, OPEN, 2, L('white', 'rust', 1.1), {'0.0': ('cups', 1.7), '1.0': ('wave', 2.2)}),
 'Canal26': H('a weaver\'s house on the gable row', MIX, OPEN, 5, L('rose', 'umber', 1.1), {'0.0': ('frame', 2.), '1.0': ('mats', 2.)}, r0_0=[HEARTH, TABLE, BENCHWORK(), DRESSER(), PEGS()], r0_0b=[M('weave', 'loom', 1.8, 1.4, 1.9, 'light from one side'), STORES(note='yarn'), SHELF()], r1_0=[M('weave', 'loom', 1.8, 1.4, 1.9), BED(note='the apprentice'), CHEST(), STORES()]),
 'Canal27': H('two single stone rooms on the west steps', DUN, OPEN, 2, dict(tint=(.95, .82, .66)), {'0.0': ('discs', 2.4), '1.0': ('backrest', 1.8)}),
 'Canal28': H('a boat builder\'s home on the punt lane', SAX, OPEN, 5, dict(foot=('boards', (.8, .68, .55)), field='boards', tint=(.86, .8, .74)), {'0.0': ('pegs', 1.8), '1.0': ('slats', 2.)}),
 'Canal16Stilt': H('a stilt home over the canal', SAX, OPEN, 2, dict(tint=(1., .92, .78)), {'0.0': ('cradle', 1.4)}, r0_0=HUTLET), 'Canal17Stilt': H('a stilt home over the canal', SAX, OPEN, 2, dict(tint=(.76, .8, .66), field='reeds'), {'0.0': ('mats', 1.7)}, r0_0=HUTLET),
 'Canal18Stilt': H('a stilt home over the canal', SAX, OPEN, 2, dict(foot=('weave', (.62, .5, .4)), knee=.8), {'0.0': ('pegs', 1.4)}, r0_0=HUTLET), 'Canal23Stilt': H('a stilt home over the canal', SAX, OPEN, 2, dict(tint=(.9, .7, .5), foot=('boards', (.7, .6, .5))), {'0.0': ('ledge', 1.4)}, r0_0=HUTLET),
}


def key(r): return r.id.split('.', 1)[1]
def house(c): return HOUSE[c.rooms[0].building]


def recipe(c, r):
    Q = house(c); k = key(r)
    if k in Q['rooms']: return Q['rooms'][k]
    first = any(h.kind == 'door' for x in r.holes for h in x); big = r.poly.area
    if r.style == 'reed': return HUT if big > 32 else HUTLET if first or big < 26 else HUTBACK
    if first or (r.level == 0 and r is c.rooms[0]): return HALL if big > 34 else [HEARTH, SMALL, BED(), CHEST()] if len(c.rooms) == 1 else SNUG
    if r.level == 0: return [WORKROOM, PARLOUR, STORE][sum(map(ord, r.id)) % 3]
    return LOFT if r.level > 1 or big < 20 else BEDS if big > 33 else BEDROOM


def look(c, r):
    q = {k: v for k, v in house(c)['look'].items()}
    if r.level and q.get('line') and r.level > 1: q = {k: v for k, v in q.items() if k not in ('line', 'wash', 'gilt')}
    if r.building == 'StoneMarket': r.style = 'tsonac'
    return q


def finish(c):
    Q = house(c)
    for r in c.rooms:
        F = F_.Floor(r); r.F = F; F_.piers(c, r); missed = []; steps = list(recipe(c, r)); sg = Q['sign'].get(key(r))
        if sg: n, w = sg; k = min(1+bool(steps and steps[0].get('fit') in ('hearth', 'altar', 'dais', 'forge')), len(steps)); steps.insert(k, S('sit' if n in ('backrest', 'rest') else 'look', 'own wall', w, 'showy', n))
        for q in steps:
            if 'mid' in q: ok = F_.middle(c, r, F, q)
            elif 'cage' in q: ok = F_.cage(c, r, F, q)
            else: ok = F_.put(c, r, F, q)
            if not ok: missed.append(q['role'])
        F_.springs(c, r); F_.lights(c, r, F, max(1, round(r.poly.area/(24 if sum(x.poly.area for x in c.rooms) < 420 else 34)))); r.missed = missed
        if not F.joined(): c.fault.append(r.id+' has no clear route')

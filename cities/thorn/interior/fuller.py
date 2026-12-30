"""Brings a settled room to the middle figure of its kind (docs/rooms-for-furnishing.md, "How full a room is") with further working parts of the life
already lived in it: a second place to work, somewhere to keep, sit or eat. It only adds. A wall ornament or a jar may give way to a piece that says more.

    python fuller.py                every room short of its middle
    python fuller.py Canal05 ...    those

The emptiest part of the house comes first. A part is taken once in a room and never blocks a way, a bed, a seat or a work place: each thing is tried by
the check's own rules, and the whole room is asked again at the end. At the middle it stops."""
import json
import re
import sys
import time
from itertools import combinations_with_replacement as pick
import numpy as np
from shapely import prepare as prep, union_all
from shapely.geometry import LineString, Point, Polygon, box
from shapely.affinity import rotate, translate
import full
import furnishing as F
import own

GIVES = ('kept', 'jar', 'cask', 'sign', 'wood', 'tray', 'ledge', 'wall', 'fish')          # what only fills a wall
FREE = ('floor', 'guard post', 'gate', 'quiet way', 'hiding', 'lookout', 'pitch', 'cell', 'devotion', 'open hearth')          # spots kept clear: the word is in the role
STILL = dict.fromkeys(('MothArms', 'MothBarracks', 'MothBond', 'MothCaptain'), 'the rooms of Fort Thornmoth: their own session has them')          # no other room is left short, whatever it is used for
WALLS_ONLY = {'MothCaptain'}          # clear floor for two
# word: the piece in a (Dres, marsh, watch, hall) house
WORD = {'larder': ('dres pantry', 'reed cupboard', 'watch press', 'dres pantry'), 'press': ('thorn wardrobe', 'reed cupboard', 'watch press', 'thorn wardrobe'), 'long': ('dres long table', 'reed long table', 'watch long table', 'hall long table'), 'bench table': ('dres work table', 'reed work table', 'watch work table', 'hall work table'),
        'small': ('dres small table', 'reed small table', 'watch small table', 'hall small table'), 'round': ('dres round table', 'reed round table', 'watch small table', 'hall round table'), 'tall shelf': ('dres dresser', 'reed shelf', 'watch open shelf', 'dres lattice shelf'), 'low shelf': ('dres sideboard', 'reed long shelf', 'watch shelf', 'dres sideboard'),
        'settle': ('dres settle', 'watch settle', 'watch settle', 'hall settle'), 'day bed': ('dres day bed', 'watch settle', 'watch settle', 'dres day bed'), 'chest': ('dres carved chest', 'reed painted chest', 'watch locker', 'hall chest'), 'desk': ('dres desk', 'reed small table', 'watch small table', 'dres desk'),
        'seat': ('dres stool', 'reed stool', 'watch stool', 'hall chair'), 'bench': ('dres bench', 'watch bench', 'watch bench', 'dres bench'), 'papers': ('dres lattice shelf', 'reed shelf', 'watch open shelf', 'dres lattice shelf')}
W_, M_, B_ = 'wall', 'middle', 'both'
# life: [(word or piece, where, role, seats, (goods, amount), the reasons to choose from)]
LIFE = dict(
    sleep=[('press', W_, 'store', 0, None, ('cloaks for the wet months and the good clothes', 'clothes of the whole house, the damp kept out with cedar', 'bedding by day')), ('day bed', W_, 'seat', 0, None, ('where the last one up sits', 'for whoever is ill, near the others', 'an hour lying down after the midday meal')),
           ('small', W_, 'table', 1, ('household', 'some'), ('sewing is done here while there is light', 'letters are written here when the house is quiet')), ('thorn screen', W_, 'store', 0, None, ('folded back by day', 'put round the bed when there are guests')), ('chest', W_, 'container', 0, None, ('winter blankets', 'what belonged to a parent')),
           ('thorn washstand', W_, 'store', 0, None, ('water is brought up at night for the morning',)), ('low shelf', W_, 'store', 0, ('household', 'some'), ('linen below, small things above', 'folded clothes, one shelf for each')), ('bench table', W_, 'table', 1, ('household', 'some'), ('cloth is cut and mended here', 'washing is folded here')), ('tall shelf', W_, 'store', 0, ('household', 'some'), ('what each of them calls their own',)), ('round', M_, 'table', 2, ('household', 'few'), ('two can sit up late here',))],
    cook=[('larder', W_, 'store', 0, ('kitchen', 'some'), ('food that has to breathe, behind doors the rats cannot open', 'bread, greens and the week\'s fish')), ('thorn cook table', B_, 'table', 0, ('kitchen', 'some'), ('dough at the stone end, fish at the other', 'everything for the pot is cut here')), ('thorn cask cradle', W_, 'store', 0, None, ('water in two and rice wine in the third', 'pickling brine, small beer and oil')),
          ('thorn rice bin', W_, 'store', 0, None, ('a season of rice, bought when it was cheap', 'saltrice for the house, both lids off to air')), ('thorn drying rack', W_, 'store', 0, None, ('washing that dries by the fire',)), ('low shelf', W_, 'store', 0, ('kitchen', 'some'), ('bowls below and what is in use on top', 'pots by size, the biggest at the bottom')), ('tall shelf', W_, 'store', 0, ('kitchen', 'some'), ('plates for more people than live here', 'jars with the names on them'))],
    eat=[('round', M_, 'table', 3, ('kitchen', 'some'), ('the evening meal and the talk after it', 'whoever is in eats together')), ('settle', W_, 'seat', 0, None, ('for whoever has eaten', 'a visitor is asked to sit here')), ('low shelf', W_, 'store', 0, ('kitchen', 'some'), ('the dishes that come out for guests', 'cups, plates and the good jug')), ('day bed', W_, 'seat', 0, None, ('the oldest one\'s place after a meal',)),
         ('small', W_, 'table', 1, ('household', 'some'), ('a game is left standing here for days', 'mending, and the lamp for it')), ('tall shelf', W_, 'store', 0, ('household', 'some'), ('things the family keeps and does not use',)), ('thorn screen', W_, 'store', 0, None, ('keeps the draught off the table',)), ('chest', W_, 'container', 0, None, ('table linen', 'the household\'s tools and spare lamps')), ('long', M_, 'table', 2, ('kitchen', 'some'), ('the whole house and its guests sit down together',)), ('press', W_, 'store', 0, None, ('wet cloaks by the way in',)), ('bench table', W_, 'table', 1, ('household', 'some'), ('the children learn their letters here', 'nets are mended here in the evening'))],
    study=[('desk', W_, 'table', 1, ('papers', 'some'), ('accounts are written up here in the evening', 'copies are made at this one')), ('dres bookcase', W_, 'store', 0, None, ('read, lent out and written in',)), ('dres roll rack', W_, 'store', 0, None, ('old rolls, tied by the year',)), ('dres narrow bookcase', W_, 'store', 0, None, ('the ones in use this year',)),
           ('papers', W_, 'store', 0, ('papers', 'some'), ('what is waiting for an answer',)), ('thorn map table', M_, 'table', 0, None, ('the big sheets are opened out here',)), ('settle', W_, 'seat', 0, None, ('for whoever is waiting to be read to', 'a place to read lying back')), ('thorn coffer', W_, 'store', 0, None, ('seals, wax and what is signed',))],
    work=[('thorn work bench', B_, 'table', 1, ('tools', 'some'), ('repairs, and anything that needs the vice', 'the second pair of hands works here')), ('low shelf', W_, 'store', 0, ('tools', 'some'), ('finished work, waiting to be fetched', 'tools below, work begun on top')), ('thorn vat', W_, 'store', 0, None, ('what is worked wet soaks here first', 'soaking, two days to a batch')), ('thorn store rack', W_, 'store', 0, ('tools', 'some'), ('what the work is made from', 'orders, one board to each customer')),
          ('dres drawer shelf', W_, 'store', 0, ('tools', 'some'), ('small parts, sorted by the drawer',)), ('bench table', B_, 'table', 1, ('tools', 'some'), ('the fine work, near the light', 'work is laid out and counted here')), ('thorn drying rack', W_, 'store', 0, None, ('what was wet this morning',)), ('thorn sack pile', W_, 'store', 0, None, ('this month\'s stuff to work with',)), ('thorn long crate', W_, 'store', 0, ('tools', 'few'), ('packed work, ready for the boat',))],
    store=[('thorn store rack', W_, 'store', 0, ('household', 'full'), ('what is asked for most often', 'odd lots, each on its own board')), ('thorn bales', B_, 'store', 0, None, ('cloth and reed, pressed for the boat', 'came last week and not opened yet')), ('thorn cask cradle', W_, 'store', 0, None, ('oil below, wine above', 'brine, tar and lamp oil')), ('thorn sack pile', B_, 'store', 0, None, ('saltrice, stacked off the wet floor', 'meal and beans')),
           ('thorn rice bin', W_, 'store', 0, None, ('loose rice, sold by the scoop', 'seed rice for the spring')), ('thorn long crate', B_, 'store', 0, ('tools', 'few'), ('long goods: poles, rolled mats and oars', 'tiles in straw')), ('bench table', B_, 'table', 1, ('papers', 'some'), ('goods are counted here, in and out', 'weights are checked before anything is signed for')), ('low shelf', W_, 'store', 0, ('household', 'some'), ('broken lots and samples',)), ('thorn coffer', W_, 'store', 0, None, ('the day\'s receipts',)), ('chest', W_, 'container', 0, None, ('what is too small to leave lying',))],
    sell=[('low shelf', W_, 'store', 0, ('for sale', 'some'), ('goods a buyer may pick up', 'the week\'s best, at the height of a hand')), ('tall shelf', W_, 'store', 0, ('for sale', 'some'), ('dearer things, higher up',)), ('settle', W_, 'seat', 0, None, ('for a buyer who is thinking about it', 'whoever came along with the buyer sits here')), ('bench table', B_, 'table', 0, ('for sale', 'some'), ('new goods are laid out here first', 'things a buyer wants to turn over')),
          ('thorn store rack', W_, 'store', 0, ('for sale', 'some'), ('bigger goods, sold by the piece',)), ('dres drawer shelf', W_, 'store', 0, ('for sale', 'some'), ('small wares, a drawer for each',)), ('thorn cask cradle', W_, 'store', 0, None, ('sold by the jug: bring your own',)), ('thorn long crate', W_, 'store', 0, ('for sale', 'few'), ('just in, lid off',)), ('thorn rice bin', W_, 'store', 0, None, ('rice by the scoop',)), ('thorn bales', W_, 'store', 0, None, ('sold by the bale, to the trade',)), ('small', M_, 'table', 2, ('papers', 'few'), ('prices are talked over sitting down',))],
    guard=[('press', W_, 'store', 0, None, ('spare cloaks and boots, all one size', 'wet gear goes in here, against orders')), ('long', M_, 'table', 4, ('kitchen', 'some'), ('the turn that comes off eats here',)), ('thorn arms rack', W_, 'store', 0, None, ('counted at each change of the watch',)), ('low shelf', W_, 'store', 0, ('tools', 'some'), ('lamps, oil and rope for the night round',)), ('settle', W_, 'seat', 0, None, ('boots are pulled on here', 'whoever is called next waits here')),
           ('small', W_, 'table', 1, ('papers', 'some'), ('the watch book is written up here',)), ('tall shelf', W_, 'store', 0, ('papers', 'some'), ('the books of other years',)), ('chest', W_, 'container', 0, None, ('kit nobody has claimed',)), ('thorn store rack', W_, 'store', 0, ('tools', 'some'), ('ropes, hooks and wet-weather gear',)), ('thorn cask cradle', W_, 'store', 0, None, ('water for a week, in case the gate is shut',)), ('thorn work bench', B_, 'table', 1, ('tools', 'some'), ('straps and buckles are mended here',))],
    bunk=[('press', W_, 'store', 0, None, ('one cupboard between four', 'cloaks and the bedding that is spare')), ('low shelf', W_, 'store', 0, ('household', 'some'), ('a board for each sleeper',)), ('settle', W_, 'seat', 0, None, ('where boots come off',)), ('chest', W_, 'container', 0, None, ('kept locked, the key with whoever is oldest',)), ('small', B_, 'table', 2, ('household', 'some'), ('cards and dice, after the lamp should be out',)), ('thorn drying rack', W_, 'store', 0, None, ('wet clothes from the day\'s work',)), ('long', M_, 'table', 4, ('kitchen', 'some'), ('everyone eats at once or not at all',)), ('thorn washstand', W_, 'store', 0, None, ('one basin for all of them',))],
    temple=[('settle', W_, 'seat', 0, None, ('for the old, who cannot stand through it', 'people sit here when nothing is being said')), ('thorn candle bank', W_, 'store', 0, None, ('a candle for whoever is away',)), ('low shelf', W_, 'store', 0, ('offerings', 'some'), ('gifts wait here until they are given out',)), ('press', W_, 'store', 0, None, ('robes and altar cloths',)), ('papers', W_, 'store', 0, ('papers', 'some'), ('the names of the dead, by the year',)), ('small', W_, 'table', 0, ('offerings', 'some'), ('what was brought today',)), ('thorn coffer', W_, 'store', 0, None, ('alms, counted every tenth day',)), ('chest', W_, 'container', 0, None, ('lamp oil and clean cloths',)), ('thorn screen', W_, 'store', 0, None, ('for whoever wants to pray unseen',))],
    hear=[('long', M_, 'table', 4, ('papers', 'some'), ('claims are laid side by side and read aloud', 'the paddies\' counts are gone through here')), ('settle', W_, 'seat', 0, None, ('for those whose turn has not come', 'families wait together')), ('papers', W_, 'store', 0, ('papers', 'some'), ('judgments, a shelf to a quarter',)), ('low shelf', W_, 'store', 0, ('papers', 'some'), ('seals, blank sheets and the day\'s lists',)), ('dres roll rack', W_, 'store', 0, None, ('boundary rolls, oldest at the top',)), ('desk', B_, 'table', 1, ('papers', 'some'), ('a clerk takes the names here',)),
          ('dres bookcase', W_, 'store', 0, None, ('the law as it was, and as it is',)), ('round', M_, 'table', 4, ('papers', 'few'), ('a quarrel is talked down here before it is heard',)), ('day bed', W_, 'seat', 0, None, ('for whoever has come a long way',)), ('chest', W_, 'container', 0, None, ('deeds nobody has come back for',)), ('thorn map table', M_, 'table', 0, None, ('the paddies, drawn to the last dyke',)), ('dres narrow bookcase', W_, 'store', 0, None, ('names of all who have sat here',))])
LIFE['tavern'] = [('round', M_, 'table', 3, ('kitchen', 'some'), ('the table everybody wants', 'dice, and nobody asks whose')), ('settle', W_, 'seat', 0, None, ('for those who drink and say nothing', 'the pilots\' corner')), ('thorn cask cradle', W_, 'store', 0, None, ('the house brew, tapped this week', 'jeel-sa, rice wine and small beer')), ('long', M_, 'table', 4, ('kitchen', 'some'), ('boat crews sit down together',)), ('low shelf', W_, 'store', 0, ('kitchen', 'full'), ('cups, and the bottles that are not for everybody',)), ('small', B_, 'table', 2, ('kitchen', 'some'), ('two can talk here and not be heard',)),
                  ('larder', W_, 'store', 0, ('kitchen', 'some'), ('what the kitchen sends out',)), ('day bed', W_, 'seat', 0, None, ('slept on more often than sat on',)), ('tall shelf', W_, 'store', 0, ('kitchen', 'some'), ('plates and the regulars\' own cups',)), ('thorn sack pile', W_, 'store', 0, None, ('rice for the pot',))]
# a room still short when its own list is through: slighter things for the places left between doors and windows
_dom = [('bench', W_, 'seat', 0, None, ('boots come off here', 'baskets are set down here on the way in')), ('thorn coffer', W_, 'store', 0, None, ('the papers of the house and what was saved', 'lamp wicks, wax and thread')), ('loom', W_, 'station', 0, None, ('cloth for the house is woven here in the wet months',)), ('dres strapped chest', W_, 'container', 0, None, ('sea chest of whoever last came home', 'winter things and spare sails')), ('dres drawer shelf', W_, 'store', 0, ('household', 'some'), ('thread, nails and medicine, each in its drawer',)),
        ('thorn sack pile', W_, 'store', 0, None, ('rice bought together with the neighbours',)), ('thorn long crate', W_, 'store', 0, ('tools', 'few'), ('nets and lines, dry until they are wanted',)), ('desk', W_, 'table', 1, ('papers', 'some'), ('the rent book is kept here',)), ('thorn washstand', W_, 'store', 0, None, ('hands are washed before the meal',)), ('dres narrow bookcase', W_, 'store', 0, None, ('the few books of the house, read many times',)), ('thorn rice bin', W_, 'store', 0, None, ('rice enough to see the wet months out',)), ('day bed', W_, 'seat', 0, None, ('a guest sleeps here',))]
_trade = [('bench', W_, 'seat', 0, None, ('for whoever is waiting', 'the noon meal is eaten here')), ('thorn coffer', W_, 'store', 0, None, ('the takings, until they are counted',)), ('watch locker', W_, 'store', 0, None, ('coats and dry shoes',)), ('desk', W_, 'table', 1, ('papers', 'some'), ('what comes in and goes out is written down here',)), ('thorn washstand', W_, 'store', 0, None, ('hands first, then the goods',)), ('press', W_, 'store', 0, None, ('aprons, and what must stay dry',)), ('thorn timber rack', W_, 'store', 0, None, ('poles and boards for mending',)), ('tall shelf', W_, 'store', 0, ('tools', 'some'), ('jars, twine and spare handles',)), ('thorn sack pile', W_, 'store', 0, None, ('not yet entered in the book',)), ('small', B_, 'table', 1, ('papers', 'few'), ('labels are written here',))]
MORE = {k: _dom for k in ('home', 'rich house', 'bunkhouse', 'inn')}
TRADE = {'loom': ('home', 'weav', 'cloth'), 'thorn timber rack': ('store', 'works', 'timber', 'repair', 'boat'), 'thorn vat': ('tann', 'hide', 'dye', 'laundry', 'reed', 'wash', 'basket', 'cloth', 'glue'), 'thorn drying rack': ('laundry', 'cloth', 'dye', 'wash', 'fish', 'weav', 'net', 'home')}          # only where such work is done


# what one house has that no other has, room by room, and where it goes if a wall is given: it goes in first, and in such a house nothing of the general lists comes twice
EMPTY = ('Canal25Return1',)          # nobody lives in it: it gets what is written for it and nothing of anybody's day
HOUSE = {
 'Canal25Return1': {'0.0': [('reed cupboard', W_, 'store', 0, ('kitchen', 'few'), ('built in with the kitchen, so it is sold with the house',)), ('stack of crates', W_, 'store', 0, None, ("boxed up by the steward's men and never sent for",))],
                    '0.0b': [('thorn kick wheel', W_, 'store', 0, None, ("the pot mender's wheel: the stone is too heavy to carry down to a boat",), *({'against': 'wall-0.0b-5', 'along': a} for a in (.533, .5, .56, .6))), ('thorn sheeted settle', W_, 'store', 0, None, ('the good settle, covered against the dust',)), ('thorn sheeted table', B_, 'store', 0, None, ('what was on the shelves is boxed on the table, under one sheet',)), ('thorn store rack', W_, 'store', 0, ('household', 'few'), ('mended pots stood here to dry',)), ("potter's tool board", W_, 'dressing', 0, None, ('he took the tools and left the board',), *({'hung': w, 'along': a, 'height': 1.7} for w in ('wall-0.0b-5', 'wall-0.0b-1', 'wall-0.0b-2') for a in (.31, .5, .2, .4, .6, .7, .1, .8, .9))), ('thorn vat', W_, 'store', 0, None, ('clay was soaked in it, and it has dried out',)), ('thorn work bench', W_, 'table', 0, ('tools', 'few'), ('the mending bench, pinned to the floor',))]},
 'Canal23': {'1.0': [('rope coils on a rail', W_, 'dressing', 0, None, ('lines of three lengths, dry for the next boat',), *({'hung': w, 'along': a, 'height': 1.75} for w in ('wall-1.0-2', 'wall-1.0-4', 'wall-1.0-1') for a in (.3, .5, .4, .2, .6, .7, .8, .1, .9))), ('net and snare rail', W_, 'dressing', 0, None, ('one net is out at the river, and this is the other',), *({'hung': w, 'along': a, 'height': 1.75} for w in ('wall-1.0-4', 'wall-1.0-2', 'wall-1.0-1') for a in (.3, .5, .4, .2, .6, .7, .8, .1, .9))), ('stack of small casks', W_, 'store', 0, None, ('empty and stopped tight: they lift what is too heavy to carry up',), *({'against': 'net-mender-station-1-wall', 'along': a} for a in (1., .9, .8, .5))), ('reed painted chest', W_, 'store', 0, None, ('sailcloth, cut small for patches',))],
             '0.0': [('stack of crates', W_, 'store', 0, None, ("this week's finds, not opened yet",)), ('thorn washstand', W_, 'store', 0, None, ('hands and faces are washed here before anybody goes up',), *({'middle': 'zone:0.0', 'faces': 'wall-0.0-3', 'shift': [x, y]} for x, y in ((-.818, -3.082), (-.75, -3.), (-.7, -2.95)))), ('wide jar', W_, 'store', 0, None, ('eels in salt, for the days nobody goes down',), *({'against': w, 'along': a} for w in ('wall-0.0-4', 'wall-0.0-1', 'wall-0.0-3') for a in (0.8, 0.75, 0.7, 0.65, 0.9, 0.6, 0.55, 0.95, 0.85, 0.5, 0.3, 0.2, 0.1))), ('lidded basket', W_, 'store', 0, None, ('dry clothes for whoever comes in wet',))],
             '0.1': [('thorn coffer', W_, 'store', 0, None, ('small things from the wreck, each in its own cloth',), {'against': 'wall-0.1-6', 'along': .5}, {'against': 'wall-0.1-6', 'along': .3}, {'against': 'wall-0.1-6', 'along': .7}), ('tall jar', W_, 'store', 0, None, ('sand, for scouring brass',), *({'against': w, 'along': a} for w in ('wall-0.1-3', 'wall-0.1-5', 'wall-0.1-2') for a in (0.62, 0.6, 0.66, 0.7, 0.55, 0.75, 0.45, 0.4, 0.9, 0.1))), ('thorn wreck timbers', B_, 'store', 0, None, ('from a ship that went down before Ozi was hatched',)), ('thorn long crate', W_, 'store', 0, None, ("brass from the wreck, to be cleaned for Nakuma's shop",)), ('thorn drying rack', W_, 'store', 0, None, ('wet things from the last dive',)), ('thorn work bench', B_, 'table', 1, ('tools', 'some'), ('river mud is scraped off here before anything is priced',)), ('reed shelf', W_, 'store', 0, ('household', 'some'), ('found on the river bed and not for sale',))],
             '0.2': [('reed long shelf', W_, 'store', 0, ('household', 'some'), ("Ozi's own finds, in the order she found them",)), ('tall jar', W_, 'store', 0, None, ('water for the night',)), ('thorn coffer', W_, 'store', 0, None, ('what the three of them would take if the house burned',))],
             '1.1': [('reed shelf', W_, 'store', 0, ('household', 'some'), ('books off a ship, dried page by page',)), ('lidded basket', W_, 'store', 0, None, ('sheets, kept clean for whoever is hurt',)), ('thorn washstand', W_, 'store', 0, None, ('clean water, for a cut or a morning',))]},
}


def lives(k, roles, area):
    """What goes on in a part of the house, the first thing first."""
    has = lambda *w: any(x in q for q in roles for x in w); kind = full.kind(k); L = []
    if has('watch bunk') or kind == 'bunkhouse' and has('berth'): L.append('bunk')
    if has('altar', 'shrine', 'kneeling'): L.append('temple')
    if kind == 'inn' and not has('berth'): L.append('tavern')
    if has('counter') and kind != 'inn': L.append('sell')
    if has('arms rack', 'guard', 'drill', 'cell', 'strongroom', 'practice', 'kit mender', 'shield rest', 'lookout'): L.append('guard')
    if has('claimant', 'petition', 'council', 'map table', 'receptions') or kind == 'hall' and not has('berth', 'hearth', 'kitchen'): L.append('hear')
    if has('station', 'work bench', 'loom', 'forge', 'anvil', 'tanning', 'spinning', 'repair', 'workbench', 'drying', 'hide stack', 'healer', 'alchemy'): L.append('work')
    if has('berth') and 'bunk' not in L: L.append('sleep')
    if has('hearth', 'kitchen', 'oven', 'great pot'): L.append('cook')
    if has('desk', 'roll rack', 'reading') or kind == 'books and learning': L.append('study')
    if has('stores', 'stack', 'grain', 'crate', 'confiscation', 'timber') and kind not in ('home', 'rich house', 'bunkhouse', 'hall', 'books and learning', 'temple'): L.append('store')
    if has('table', 'mess', 'dining') and not set(L) & {'tavern', 'hear', 'guard', 'work'}: L.append('eat')
    more = {'home': 'eat', 'rich house': 'eat', 'general store': 'store', 'store or works': 'store', 'guard room': 'guard', 'temple': 'temple', 'inn': 'tavern', 'bunkhouse': 'bunk', 'books and learning': 'study', 'smith': 'work', 'apothecary': 'work', 'hall': 'hear'}[kind]
    return L+[more] if more not in L and not (more == 'store' and L == ['sleep']) else L


def rect(q, grow=0.): w, d, _ = q['extent']; x, y, _, a = q['position']; return translate(rotate(box(-w/2, -d/2, w/2, d/2), a, (0, 0), True), x, y).buffer(grow)


class Fill:
    def __init__(self, k, anew=True):
        self.k = k; self.path = F.ROOMS/f'furnish/{k}.json'; self.rec, self.f = json.loads((F.ROOMS/f'{k}.json').read_text()), json.loads(self.path.read_text()); self.S = F.C.read_solids(F.ROOMS/f'solids/{k}.json'); self.P = F.C.table()['pieces']
        F.Floors.keep.clear(); F.Room.keep.clear(); self.world = F.World(np.load(F.WORK/k/'shell.npy'), self.S); self.f['things'] = [r for r in self.f['things'] if not anew or not r['id'].startswith('part-') and not str((r.get('put') or {}).get('on', '')).startswith('part-') and not str((r.get('put') or {}).get('at', '')).startswith('part-')]
        self.wide = 0; self.astray(); self.base = self.faults(self.f['things']); self.floors = F.C.Floors.last; self.lay(self.f['things']); self.W = full.walls(self.rec, self.world); self.plan = F.Plan(self.rec); self.hand = own.hand(self.rec); self.seed = sum(ord(c)*(i+1) for i, c in enumerate(k)); self.n = 0
        self.keepfree = [(rect(q, .12), q['position'][2]) for q in self.rec['reserves'] if not q.get('built') and any(w in q['role'] for w in FREE)]; self.fronts = [(rect(q, .85 if 'counter' in q['role'] or 'altar' in q['role'] else .6), q['position'][2]) for q in self.rec['reserves'] if q.get('built') and ('counter' in q['role'] or 'hearth' in q['role'] or 'altar' in q['role'] or 'shrine' in q['role'] or 'oven' in q['role'])]
        self.zones = {r['id'].split('.', 1)[1]: r for r in self.rec['rooms']}; self.roles = {z: {q['role'] for q in self.rec['reserves'] if q['room'] == r['id']} for z, r in self.zones.items()}; self.mine = []; self.went = []; self.failed = set(); self.said = {r.get('why', '').split(' Here:')[0].rstrip('.') for r in self.f['things']}

    def astray(self):
        """A thing that no longer comes to the place it was written at (it stood behind the wall it names) is set down there anew if it can be, or goes."""
        rows = self.f['things']; room = F.Room(self.rec, self.world, self.P); off = set()
        for r in rows:
            if 'pose' not in r: continue
            try: p = room.put(r).pose; far = np.hypot(p[0]-r['pose'][0], p[1]-r['pose'][1]) > .03
            except F.U.Unput: far = True
            if far and not r.get('must'): off.add(r['id'])
        while more := {q['id'] for q in rows if q['id'] not in off and any((q.get('put') or {}).get(a) in off for a in ('on', 'at', 'beside', 'over', 'in'))}: off |= more
        if not off: return
        rest = [q for q in rows if q['id'] not in off]; base = len(self.faults(rest)); self.moved = []
        for q in [q for q in rows if q['id'] in off]:
            have = {x['id'] for x in rest}; on = [(q.get('put') or {}).get(a) for a in ('on', 'at', 'beside', 'over', 'in')]
            if any(o in off and o not in have for o in on if isinstance(o, str)): continue
            new = {a: b for a, b in q.items() if a != 'pose'}
            if len(self.faults(rest+[new])) > base: continue
            if 'piece' in q: room = F.Room(self.rec, self.world, self.P); [room.put(x) for x in rest if 'piece' in x and x['id'] in on]; q = dict(new, pose=[round(float(v), 4) for v in room.put(new).pose], **({'form': q['form']} if 'form' in q else {}))
            rest.append(q); self.moved.append(q['id'])
        self.f['things'] = rest

    def faults(self, rows):
        real = F.C.Boxes, F.C.Drawn; F.C.Boxes = F.C.Drawn = lambda *a: self.world
        try: return [tuple(x) if isinstance(x, (list, tuple)) else x for x in F.keep_rows(self.k, dict(self.f, things=rows), self.rec, self.S)]
        finally: F.C.Boxes, F.C.Drawn = real

    def lay(self, rows):
        from furnish.reach import Used
        self.fit = F.Fit(self.rec, self.world, self.P); self.fit.sat = F.sat(rows)
        for r in rows:
            try: t = F.C.Laid(self.fit.room.put(r))
            except F.U.Unput: continue
            self.fit.L[r['id']] = t; self.fit.body[r['id']] = self.fit.bodies(t, t.t.on)
        for i, b in self.fit.body.items():          # what was shut before is not the newcomer's fault
            if b:
                ok = [self.fit.open(q, z, (i, self.fit.L[i].t.on)) for q, z in b]
                if not (any(ok) if 'enter' in self.fit.L[i].t.piece else all(ok)): self.fit.body[i] = None
        self.reach = Used(self.rec, self.S); self.ask = self.reach.asked(list(self.fit.room.things.values())); self.out = set(self.reach.lost(self.ask, list(self.fit.room.things.values()))); lost, now = self.floors.lost(self.solid()); self.shut = set(lost); self.fine = {i for i, b in self.fit.body.items() if b and self.come(i, now)}

    def come(self, i, now):
        """Whether whoever uses it still can: a free spot beside it that is joined to the rest of the floor."""
        b = self.fit.body.get(i); t = self.fit.L[i]
        if not b: return True
        ok = [self.fit.open(q, z, (i, t.t.on)) and self.floors.reaches(now, [*q.centroid.coords[0], z], .45) for q, z in b]; return any(ok) if 'enter' in t.t.piece else all(ok)

    def solid(self): return [t for t in self.fit.L.values() if not t.flat and t.lo < t.t.pose[2]+1.9]
    def stands(self): return [(t.plan, t.lo) for t in self.fit.L.values() if t.t.piece['kind'] not in ('rug', 'hung', 'over', 'small') and t.t.on is None]
    def now(self): return full.rooms(self.rec, self.world, self.stands(), self.W)
    def drop(self, ids): return [(d, i, d.pop(i)) for i in ids for d in (self.fit.L, self.fit.room.things, self.fit.body) if i in d]
    def back(self, was): [d.__setitem__(i, v) for d, i, v in was]

    def bad(self, t, row, r):
        """What the check does not ask and a person sees."""
        z = r['floor']; g = Polygon(r['outline']).buffer(.06)
        if deep(self.world, t.t.piece, t.t.pose) > .03: return 'in the stone'
        if row['put'].get('hung') is None and abs(t.lo-z) > .3 or not g.contains(t.plan.centroid) or t.plan.difference(g).area > .05*t.plan.area: return 'another room'
        if any(abs(f-z) < .6 and q.intersects(t.plan) for q, f in self.keepfree+self.fronts): return 'kept clear'
        if row['role'] != 'seat' and any(abs(u['at'][2]-z) < .6 and t.plan.distance(Point(u['at'][:2])) < .40 for u in self.rec['uses']): return 'where somebody stands'
        if t.hi-t.lo > 1.15 and any(abs(w['position'][2]-z) < .6 and rect(dict(position=w['position'], extent=[w['extent'][0], 1.2, 2.])).intersection(t.plan).area > .3*t.plan.area for w in self.rec['walls'] if w['use'].startswith('own-wall') and w.get('piece')): return 'before what the house has made of its wall'
        if any(min(t.hi, z1)-max(t.lo, z0) > .2 and t.plan.intersects(LineString([(x0, y0), (x1, y1)]).buffer(.35, cap_style='flat')) for x0, y0, x1, y1, z0, z1 in self.fit.panes()): return 'before a window'
        lost, now = self.floors.lost(self.solid())
        if set(lost)-self.shut: return 'shuts a way'
        if row['id'] in self.fit.body and self.fit.body[row['id']] and not self.come(row['id'], now): return 'nobody can walk to it'
        if any(not self.come(i, now) for i in self.fine if i in self.fit.body): return 'shuts a seat or a work place'
        if set(self.reach.lost(self.ask, list(self.fit.room.things.values())))-self.out: return 'shuts somebody out'
        if row['role'] == 'seat' and self.reach.lost([t.t], list(self.fit.room.things.values())): return 'nobody can sit down'

    def one(self, row, r):
        """The row in its place, and what gave way to it; or None."""
        alls = {q['id']: q for q in self.f['things']}; gone = set(); was = []
        while True:
            t, why = self.fit.tries(row)
            if t:
                if not self.bad(t, row, r): return sorted(gone)
                self.drop([row['id']]); break
            m = re.match(r'(?:goes into|stands where) (\S+)', why or '')
            if not m or m[1] not in alls or not m[1].startswith(GIVES) or alls[m[1]].get('must') or len(gone) > 3: break
            new = {m[1]}
            while more := {i for i, q in alls.items() if i not in new and any((q.get('put') or {}).get(a) in new for a in ('on', 'in', 'at', 'beside'))}: new |= more
            if any(not i.startswith((*GIVES, 'goods')) for i in new): break
            gone |= new; was += self.drop(new)
        self.back(was); return None

    def walls_of(self, r, p):
        """The free lengths of every wall of the part that take the piece, first as they are and then as if what only fills a wall were away. Nothing tall is stood before what a house has made of its own wall."""
        out = [], []; w, deep = p['size'][0]+.03, p['size'][1]+.04; W = [q for q in self.rec['walls'] if q['room'] == r['id'] and not (p['size'][2] > 1.15 and q['use'].startswith('own-wall'))]; n = (self.n+self.seed) % max(len(W), 1)
        for q in W[n:]+W[:n]:
            try: d, spot, half = self.fit.room._side({'against': q['use']}, 'against')
            except F.U.Unput: continue
            d = self.fit.room.true(d, spot, half); t = np.array([d[1], -d[0]]); x0, x1 = self.fit.room.run(d, spot, half, F.U.rungs(.06, max(p['size'][2]-.02, .1))); c = np.asarray(spot[:2], float); edge = .6          # a kept wall is asked from an arm's length before it
            if x0+x1 < w: continue
            near = []; built = [('built', q_, 0, 9) for m, q_, f in full.built(self.rec) if m == r['id']]
            for i, o, _, _ in built+[(i, o.plan, 0, 0) for i, o in self.fit.L.items() if not (o.flat or o.lo > r['floor']+p['size'][2] or o.hi < r['floor']+.05)]:
                g = np.array(o.envelope.exterior.coords if o.geom_type != 'Polygon' else o.exterior.coords)-c
                if (g@d).max() < edge-deep-.35 or (g@d).min() > edge+.6: continue
                near.append(((g@t).min(), (g@t).max(), i.startswith(GIVES)))
            for k in (0, 1):
                at = -x0
                for lo, hi, _ in sorted([e for e in near if not (k and e[2])])+[(x1, x1, 0)]:
                    if lo-at >= w: L = x0+x1-w; out[k].extend({'against': q['use'], 'along': round(float(np.clip((u+x0)/max(L, .01), 0, 1)), 3)} for u in dict.fromkeys(round(v, 2) for v in (at+.01, lo-w, (at+lo-w)/2)))
                    at = max(at, hi)
        seen = set(); return [q for q in out[0]+out[1] if not (tuple(q.values()) in seen or seen.add(tuple(q.values())))]

    def middles(self, r, piece):
        """Open floor for a piece with room to walk round it, the widest first, named by the middle of three things."""
        z = 'zone:'+r['id'].split('.', 1)[1]; names = [z]+[q['id'] for q in self.rec['reserves'] if q['room'] == r['id'] and q['id'] in self.fit.room.parts]; at = {}
        for n in names:
            try: at[n] = np.array(self.fit.room.spot(n)[0][:2])
            except Exception: pass
        some = [z]
        while len(some) < min(14, len(at)): some.append(max((n for n in at if n not in some), key=lambda n: min(np.hypot(*(at[n]-at[o])) for o in some)))
        g = Polygon(r['outline']).buffer(0)-union_all([t.plan for t in self.fit.L.values() if not t.flat and abs(t.t.pose[2]-r['floor']) < .6]+[q for q, f in self.keepfree+self.fronts if abs(f-r['floor']) < .6]+[p for n, p, f in full.built(self.rec) if n == r['id']]); need = min(piece['size'][:2])/2+.42; C = {}
        for c in pick(some, 3):
            p = np.mean([at[n] for n in c], 0); d = g.exterior.distance(Point(p)) if g.geom_type == 'Polygon' else g.boundary.distance(Point(p))
            if d > need and g.contains(Point(p)): C[tuple(np.round(p, 1))] = (d, list(c))
        out = []
        for q, (d, c) in sorted(C.items(), key=lambda q: -q[1][0]):          # spots a stride apart, not nine of one
            if all(np.hypot(q[0]-a[0], q[1]-a[1]) > .55 for a, _ in out): out.append((q, c))
        return [{'middle': c, 'faces': f} for _, c in out[:14] for f in ('se' if piece['size'][0] > piece['size'][1]*1.2 else 's')]

    def free(self, r, p, snug, step=.1):
        """Floor that is free for the piece, found first from what is drawn: level under it, open to its height, nothing standing there. Its back is turned to a wall of the part; the snuggest places come first, or the most open."""
        g = Polygon(r['outline']); z = r['floor']; h = p['size'][2]; x0, y0, x1, y1 = g.bounds; X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step)); q = np.column_stack((X.ravel(), Y.ravel())); at = np.column_stack((q, np.full(len(q), z+.2)))
        ok = (np.abs(self.world.cast(at, [0, 0, -1])-.2) < .035) & (self.world.cast(at, [0, 0, 1.]) > h-.17) & ~self.world.inside(at)
        for t in np.arange(.5, h, .3): ok &= ~self.world.inside(np.column_stack((q, np.full(len(q), z+t))))
        G = union_all([box(x-step/2-1e-3, y-step/2-1e-3, x+step/2+1e-3, y+step/2+1e-3) for x, y in q[ok]]).buffer(.02).intersection(g.buffer(-.02))-union_all([t.plan.buffer(.02) for t in self.fit.L.values() if not t.flat and t.lo < z+h and t.hi > z+.05]+[a for a, f in self.keepfree+self.fronts if abs(f-z) < .6]+[w for w, f in zip(self.fit.ways, self.fit.z) if abs(f-z) < .6]); w, d = p['size'][0]/2, p['size'][1]/2; out = []; done = []
        c = np.array(self.fit.room.spot('zone:'+r['id'].split('.', 1)[1])[0][:2]); prep(G)
        for wall in (v for v in self.rec['walls'] if v['room'] == r['id'] and v['use'].startswith('wall-') and v['use'][5:6].isdigit()):
            n = np.asarray(self.fit.room._side({'against': wall['use']}, 'against')[0]); t = np.array([n[1], -n[0]])
            if any(abs(n@m) > .999 and n@m > 0 for m in done): continue
            done.append(n); R = lambda o: Polygon([o+t*i*w+n*j*d for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            for o in q[ok]:
                if not G.contains(R(o)): continue
                for _ in range(6):
                    if not G.contains(R(o+n*.02)): break
                    o = o+n*.02
                back = np.mean([not G.covers(Point(o+t*u*w*.9+n*(d+.12))) for u in (-1, -.5, 0, .5, 1)]); ends = np.mean([not G.covers(Point(o+t*s*(w+.15)+n*v*d*.6)) for s in (-1, 1) for v in (-1, 0, 1)]); front = np.mean([G.covers(Point(o+t*u*w*.8-n*(d+.45))) for u in (-1, 0, 1)])
                if snug and (back < .75 or front < .6): continue
                out.append((-(back+.5*ends) if snug else -G.boundary.distance(Point(o)), o, wall['use']))
        got = []
        for v, o, a in sorted(out, key=lambda e: e[0]):          # a stride apart
            if all(np.hypot(*(o-b)) > .45 for b, _ in got): got.append((o, a))
            if len(got) > 13: break
        return [dict(middle='zone:'+r['id'].split('.', 1)[1], faces=a, shift=[round(float(v), 3) for v in o-c]) for o, a in got]

    def name(self): self.n += 1; ids = {q['id'] for q in self.f['things']}; return next(i for i in (f'part-{chr(97+j//26)}{chr(97+j % 26)}' for j in range(676)) if i not in ids)

    def add(self, z, part):
        word, how, role, seats, goods, whys, *at = part; r = self.zones[z]; h = {'dres': 0, 'reed': 1, 'watch': 2, 'hall': 3}.get(self.hand, (self.seed+list(self.zones).index(z)) % 2); piece = WORD[word][h] if word in WORD else word; p = self.P[piece]; why = [w for w in whys if w not in self.said]
        if not why: why = [whys[0]]
        i = self.name(); row = dict(id=i, piece=piece, role=role, put=None, why=why[(self.seed+self.n) % len(why)], **({'user': self.plan.h.folk} if role == 'seat' or seats else {}), **(dict(owner=self.plan.h.folk, contents='household', lock=0) if role == 'container' else {})); big = r['area'] > 40; puts = []
        if how != W_ and self.k not in WALLS_ONLY and r['area'] > 14: puts = self.middles(r, p)
        if how == B_: puts = puts+self.walls_of(r, p) if big else self.walls_of(r, p)+puts
        elif how == W_: puts = self.walls_of(r, p)
        if self.k in HOUSE: puts = puts+self.free(r, p, how == W_)
        for put in at or puts:
            row['put'] = put; gone = self.one(row, r)
            if gone is None: continue
            new = [dict(row, pose=[round(float(v), 4) for v in self.fit.room.things[i].pose], form=p['form'])]; self.f['things'] = [q for q in self.f['things'] if q['id'] not in gone]+new; self.went += gone
            if role == 'seat': self.ask.append(self.fit.room.things[i])
            self.fine.add(i)
            if goods: self.f['things'].append(dict(id=i.replace('part', 'goods-part'), role='goods', put={'on': i}, goods=goods[0], owner=self.plan.h.folk, amount=goods[1], why=row['why']))
            self.sit(i, piece, seats, 'middle' in put, r, h); self.said.add(row['why']); return new[0]
        return None

    def sit(self, on, piece, n, open_, r, h):
        """Seats at a table: along both sides where it stands free, before it where it has a wall behind."""
        if not n: return
        w = self.P[piece]['size'][0]; long = w > 1.9; seat = WORD['bench' if long and h != 3 else 'seat'][h]; sides = ('front', 'back')*(open_)+('front',)*(not open_); S = [(s, x) for x in ((.0,) if w < 1.3 or n < 3 and not long else (-w/4, w/4)) for s in sides]; S += [('left', 0.), ('right', 0.)] if open_ and not long else []; got = 0
        if long and h != 3: S = [(s, 0.) for s in sides]; n = 2
        for s, x in S:
            if got >= n: break
            i = self.name(); row = dict(id=i, piece=seat, role='seat', put={'at': on, 'side': s, **({'slide': round(x, 2)} if x else {})}, why='drawn up to the table', user=self.plan.h.folk)
            self.fit.sat.add(on); b = self.fit.body.get(on); t, why = self.fit.tries(row)
            if t and not self.bad(t, row, r): got += 1; self.fit.body[on] = None; self.fine.add(i); self.ask.append(self.fit.room.things[i]); self.f['things'].append(dict(row, pose=[round(float(v), 4) for v in t.t.pose], form=self.P[seat]['form']))
            elif t: self.drop([i])

    def had(self, z, part):
        """How many of it this pass has already put into the house."""
        return sum(q['id'].startswith('part-') and part[0] in (q.get('piece'), q.get('word')) for q in self.f['things'])+sum(q['id'].startswith('part-') and q.get('piece') in WORD.get(part[0], ()) for q in self.f['things'])

    def fits(self, z, part, used):
        word, how, *_ = part; q = self.roles[z]; r = self.zones[z]
        if self.k in HOUSE and self.had(z, part): return False
        if word in TRADE and not any(w in x for x in q | {full.kind(self.k), str(self.f.get('about', '')).lower()} for w in TRADE[word]): return False
        if word == 'thorn screen' and self.hand in ('reed', 'watch'): return False
        if word in ('dres drawer shelf', 'dres bookcase', 'dres narrow bookcase', 'dres roll rack') and self.hand == 'reed' and full.kind(self.k) != 'books and learning': return False
        h = {'dres': 0, 'reed': 1, 'watch': 2, 'hall': 3}.get(self.hand, (self.seed+list(self.zones).index(z)) % 2); piece = WORD[word][h] if word in WORD else word; there = sum(q.get('piece') == piece and q['id'] in used.get(z, ()) for q in self.f['things']); bulk = piece in ('thorn bales', 'thorn sack pile', 'thorn store rack', 'thorn cask cradle') and full.kind(self.k) in ('store or works', 'general store')
        if self.had(z, part) >= (4 if bulk else 2 if len(self.zones) < 4 else 3)+2*(self.wide > 1) and self.zones[z]['area'] < 150: return False
        return there < 1+(self.wide > 1)+int(r['area']//(28 if bulk else 45))

    def run(self, patience=400):
        a, _, b, _ = full.MIDDLE[full.kind(self.k)]; t0 = time.time(); R = self.now(); first = full.share(R); held = 0
        for z, parts in HOUSE.get(self.k, {}).items():
            for p in parts:
                if not any(q.get('why') == p[5][0] for q in self.f['things']) and self.add(z, p) is None: print(f'   {self.k}.{z}: no place for {p[0]}', flush=True)
        while time.time()-t0 < patience and self.k not in EMPTY:
            R = self.now(); f, w = full.share(R)
            if f >= a-.002 and w >= b-.002 or f > a*1.3: break
            where = {z: {i for i, t in self.fit.L.items() if abs(t.lo-r['floor']) < .7 and Polygon(r['outline']).buffer(.05).contains(t.plan.centroid)} for z, r in self.zones.items()}
            need = lambda z: max(0, a-R[z][1]/R[z][0])*R[z][0]*(f < a)*2/max(a, .1)+max(0, b-R[z][3]/max(R[z][2], .1))*R[z][2]*(w < b); order = sorted((z for z in R if R[z][0] > 3 and R[z][1]/R[z][0] < a*1.8), key=lambda z: -need(z)); got = None
            for z in order:
                parts = [p for q in zip(*[(LIFE[l]+[None]*14)[:14] for l in lives(self.k, self.roles[z], R[z][0])]) for p in q if p]+(MORE.get(full.kind(self.k), _trade) if self.wide else []); seen = set(); L = []
                for j, p in enumerate(parts):
                    if (z, p[0], p[1]) in self.failed or p[0] in seen or not self.fits(z, p, where): continue
                    seen.add(p[0]); s = self.P[WORD[p[0]][0] if p[0] in WORD else p[0]]['size']; area, wide = s[0]*s[1]+.2*p[3], (s[0]+.4)*(p[1] != M_)
                    if f >= a and (p[1] == M_ or s[1] > .75): continue          # the floor is there: only what stands along a wall
                    L.append((-(area/(a*R[z][0]+1)*(f < a)*2.2+wide/(b*R[z][2]+1)*(w < b))+.045*j+.16*self.had(z, p), j, p))
                for _, _, p in sorted(L, key=lambda q: q[:2]):
                    got = self.add(z, p)
                    if got: break
                    self.failed.add((z, p[0], p[1]))
                if got: break
            if not got:
                low = full.MIDDLE[full.kind(self.k)]
                if self.wide > 1 or self.wide and (f > low[1]+.01 and w > low[3]+.01) or f >= a*.96 and w >= b*.96: break
                self.wide += 1; self.failed = {q for q in self.failed if self.wide < 2}          # under the barest tenth: a second of a thing may stand in a part of the house
        self.mend()
        if any('dark at night' in str(x) for x in self.faults(self.f['things'])):          # what gave way held a lamp
            import dress
            self.lay(self.f['things']); self.f['things'], _ = dress.enrich(self.fit, self.plan, self.rec, self.f['things'], self.f['left_free'], self.reach, light=True)
            for q in self.f['things']:
                if 'piece' in q and 'pose' not in q: q.update(pose=[round(float(v), 4) for v in self.fit.room.things[q['id']].pose], form=self.P[q['piece']]['form'])
        return first, full.share(self.now())

    def mend(self):
        """The whole room is asked again: what of these brought a fault goes, the last first."""
        less = lambda rows, gone: [q for q in rows if q['id'] not in gone and (q.get('put') or {}).get('on') not in gone and (q.get('put') or {}).get('at') not in gone]
        for _ in range(12):
            bad = [x for x in self.faults(self.f['things']) if x not in self.base and 'it is bare' not in str(x)]; mine = [q['id'] for q in self.f['things'] if q['id'].startswith('part-') and (q['put'].get('at') or '')[:4] != 'part']
            if not bad or not mine: return
            hit = next((i for x in bad for i in [x[0], *re.findall(r'part-[a-z]+', str(x))] if str(i).startswith('part-')), None)
            if hit is None:
                hit = next((i for i in mine[::-1] if len([x for x in self.faults(less(self.f['things'], {i})) if x not in self.base and 'it is bare' not in str(x)]) < len(bad)), mine[-1])
            self.f['things'] = less(self.f['things'], {hit}); self.lay(self.f['things'])


def clear(k):
    """What stands before a window, or into a way through, goes to another place along the same room's walls, or out; then what hangs behind a tall thing is hung elsewhere."""
    if k in STILL: return k, [], [], [], [], []
    G = Fill(k, False); moved = []; out = []
    for i in [i for i, t in G.fit.L.items() if (G.fit.bars(t) or G.fit.across(t)) and t.t.piece['size'][0] > .45 and not i.startswith('flank')]:
        row = next(q for q in G.f['things'] if q['id'] == i); r = next(r for r in G.rec['rooms'] if abs(r['floor']-G.fit.L[i].lo) < .7 and Polygon(r['outline']).buffer(.2).contains(G.fit.L[i].plan.centroid)); on = [q for q in G.f['things'] if (q.get('put') or {}).get('on') == i]
        if 'piece' not in row or any('piece' in q for q in on) or any((q.get('put') or {}).get('at') == i for q in G.f['things']): continue
        was = G.drop([i]); keep = {a: b for a, b in row.items() if a != 'pose'}
        for put in [] if 'at' in (row.get('put') or {}) else G.walls_of(r, G.P[row['piece']]):
            keep['put'] = put
            if G.one(keep, r) == []: row.clear(); row.update(keep, pose=[round(float(v), 4) for v in G.fit.room.things[i].pose]); moved.append(i); break
        else:
            if row.get('must') or 'at' in (row.get('put') or {}): G.back(was); continue          # what the house must have stays where it stands
            G.f['things'] = [q for q in G.f['things'] if q['id'] != i and q not in on]; out.append(i)
    if moved or out: G.path.write_text(F.text(G.f))
    return k, moved, out, *F.rehang(k)[1:]


def deep(W, piece, pose):
    """How far a piece goes into what is drawn of the room: a wall's foot, a pier, a parapet. Cast from the middle of each outline to its corners at its foot, half its height and its head: a corbel or a cornice meets only the head."""
    from furnish.put import Thing
    t = Thing({'id': ''}, piece, pose); most = 0.
    for lo, hi, O in t.layers():
        for o in O:
            o = np.asarray(o); c = o.mean(0); v = o-c; L = np.hypot(*v.T); 
            for z in {(lo+hi)/2, max(lo+.05, hi-.04)} | ({lo+.12} if hi-lo > .5 else set()):
                for d, l in zip(v, L):
                    if l > .02: most = max(most, l-float(W.cast(np.array([[*c, z]]), np.r_[d/l, 0])[0]))
    return most


def nudge(k):
    """What stands in the drawn stone goes clear of it: a little along or off its wall, else to another place in the room, and out if the house can do without it."""
    if k in STILL: return k, [], [], []
    G = Fill(k, False); rows = G.f['things']; moved, out, left = [], [], []; LEAST = .03; of = lambda r: (r.get('put') or {})
    def laid(rows, only=None):
        room = F.Room(G.rec, G.world, G.P); d = {}
        for r in (r for r in rows if 'piece' in r):
            try: t = room.put(r)
            except F.U.Unput: d[r['id']] = 9.; continue
            if t.piece['kind'] not in ('rug', 'over') and (only is None or r['id'] in only): d[r['id']] = deep(G.world, t.piece, t.pose)
        return d, room
    def with_(i, rows):
        s = {i}
        while m := {q['id'] for q in rows if q['id'] not in s and any(of(q).get(a) in s for a in ('on', 'in', 'at', 'beside', 'over'))}: s |= m
        return s
    now, _ = laid(rows); base = len(G.faults(rows))
    for i in sorted((i for i, v in now.items() if v > LEAST), key=lambda i: -now[i]):
        row = next((q for q in rows if q['id'] == i), None)
        if row is None or laid(rows)[0].get(i, 0) <= LEAST: continue
        now = laid(rows)[0]; w = of(row); s = with_(i, rows); S = (0, .05, -.05, .1, -.1, .15, -.15, .2, -.2, .25, -.25, .3, -.3); alts = []
        if 'fills' in w: alts = sorted((dict(w, slide=a, back=b) for a in S for b in S), key=lambda q: abs(q['slide'])+abs(q['back']))
        elif 'against' in w or 'corner' in w: alts = [dict(w, off=round(w.get('off', 0)+a, 2)) for a in (.04, .08, .12, .16, .2, .26)]
        elif 'at' in w: alts = [dict(w, slide=round(w.get('slide', 0)+a, 2)) for a in S[1:]]
        elif 'hung' in w: al = w.get('along', .5); alts = [dict(w, along=round(al+a, 3)) for a in S[1:]+(.4, -.4, .5, -.5) if isinstance(al, (int, float)) and 0 <= al+a <= 1]+[dict(w, height=round(w.get('height', 1.6)+a, 2)) for a in (.1, .2, -.1, -.2, .3)]
        r = next((r for r in G.rec['rooms'] if i in G.fit.L and abs(r['floor']-G.fit.L[i].lo) < .7 and Polygon(r['outline']).buffer(.2).contains(G.fit.L[i].plan.centroid)), None)
        if r and 'against' in w or r and 'middle' in w: alts += G.walls_of(r, G.P[row['piece']])[:24]
        asked = 0
        for put in alts:
            if asked > 14: break
            new = [dict(q, put={a: b for a, b in put.items() if b != 0 or a not in ('slide', 'back', 'off')}) if q['id'] == i else q for q in rows]; new = [{a: b for a, b in q.items() if a != 'pose'} if q['id'] in s else q for q in new]; d, room = laid(new, s)
            if d.get(i, 9) > LEAST or any(d.get(x, 0) > max(LEAST, now.get(x, 0)) for x in s): continue
            asked += 1
            if len(G.faults(new)) > base: continue
            rows = [dict(q, pose=[round(float(v), 4) for v in room.things[q['id']].pose]) if q['id'] in s and q['id'] in room.things and 'piece' in q else q for q in new]; rows = [{**{a: q[a] for a in q if a not in ('pose', 'form')}, 'pose': q['pose'], **({'form': q['form']} if 'form' in q else {})} if q['id'] in s and 'pose' in q else q for q in rows]; moved.append(i); break
        if i not in moved:
            less = [q for q in rows if q['id'] not in s]
            if not any(q.get('must') for q in rows if q['id'] in s) and len(G.faults(less)) <= base: rows = less; out.append(i)
            else: left.append((i, row['piece'], round(now[i], 2)))
        G.f['things'] = rows; G.lay(rows)
    if moved or out: G.path.write_text(F.text(G.f))
    return k, moved, out, left


def heal(k):
    """After the building itself has changed: what has a fault is set down elsewhere, or goes if the house can do without it; a wall left blank is hung."""
    if k in STILL and k.startswith('Moth'): return k, [], [], []
    G = Fill(k, False); of = lambda q: q.get('put') or {}; out, moved, stuck, level = [], [], set(), 0
    def poses(rows):
        room = F.Room(G.rec, G.world, G.P); T = {}
        for q in rows:
            if 'piece' in q:
                try: T[q['id']] = [round(float(v), 4) for v in room.put(q).pose]
                except F.U.Unput: pass
        return [dict(q, pose=T[q['id']]) if q['id'] in T else q for q in rows]
    def less(rows, i):
        s = {i}
        while m := {q['id'] for q in rows if q['id'] not in s and any(of(q).get(a) in s for a in ('on', 'in', 'at', 'beside', 'over'))}: s |= m
        return [q for q in rows if q['id'] not in s], [q for q in rows if q['id'] in s]
    rows = G.f['things']
    for _ in range(40):
        bad = [x for x in G.faults(rows) if 'blank for' not in str(x[1])]; ids = {q['id']: q for q in rows}
        if not bad: break
        said = [i for x in bad for i in [x[0], *re.findall(r'[a-z]+-[a-z]+', str(x[1]))] if i in ids and i not in stuck]; c = [i for i in dict.fromkeys(said) if not any(q.get('must') for q in less(rows, i)[1])]
        if c:
            n = {i: len([x for x in G.faults(less(rows, i)[0]) if 'blank for' not in str(x[1])]) for i in c[:10]}; b = min(n, key=lambda i: (n[i], not i.startswith(GIVES)))
            if n[b] < len(bad) or n[b] == len(bad) and level < 6: level += n[b] == len(bad); rows, went = less(rows, b); out += went; continue          # one narrow way may be made by several things together
        m = next((i for i in dict.fromkeys(said) if ids[i].get('must') and 'piece' in ids[i] and not {'on', 'hung'} & set(of(ids[i]))), None)
        if m is None: break
        rest, s = less(rows, m); G.f['things'] = rest; G.lay(rest); row = next(q for q in s if q['id'] == m); home = next((r for r in G.rec['rooms'] if 'pose' in row and abs(r['floor']-row['pose'][2]) < .7 and Polygon(r['outline']).buffer(.2).contains(Point(row['pose'][:2]))), None); got = None
        for r in sorted(G.rec['rooms'], key=lambda r: r is not home):
            for put in G.walls_of(r, G.P[row['piece']])[:40]:
                new = rest+[dict(q, put=put) if q['id'] == m else q for q in [{a: b for a, b in q.items() if a != 'pose'} for q in s]]; f = [x for x in G.faults(new) if 'blank for' not in str(x[1])]
                if len(f) < len(bad) and not any(x[0] in {q['id'] for q in s} for x in f): got = new; break
            if got: break
        if got: rows = got; moved.append(m)
        else: stuck.add(m)
    rows = poses(rows); G.f['things'] = rows; G.lay(rows); back = []
    for q in out:
        if 'piece' not in q or q['id'].startswith('part-') or {'on', 'at', 'in', 'beside', 'over', 'hung'} & set(of(q)): continue
        q = {a: b for a, b in q.items() if a != 'pose'}
        for r, put in ((r, put) for r in G.rec['rooms'] for put in G.walls_of(r, G.P[q['piece']])[:10]):
            q['put'] = put
            if G.one(q, r) == []: rows.append(dict(q, pose=[round(float(v), 4) for v in G.fit.room.things[q['id']].pose])); back.append(q['id']); break
    for x in [x for x in G.faults(rows) if 'blank for' in str(x[1])]:
        zone = x[0][5:]; side = re.match(r'its (\w) wall', x[1])[1]; r = G.zones[zone]; had = {q['id'] for q in rows}
        for piece, why, h, al in ((p, y, h, a) for p, y in (('thorn hanging', 'keeps the damp of that wall off the room'), ('reed woven panel', 'keeps the draught off that wall'), ('dres pegs', 'coats of whoever is in'), ('reed wall shelf', 'kept up out of the wet'), ('reed star', 'made by a child of the house')) for h in (1.5, 1.7, 1.3) for a in (.5, .35, .65, .2, .8, .1, .9)):
            row = dict(id=next(f'sign-z{i}' for i in range(20) if f'sign-z{i}' not in had), piece=piece, role='dressing', why=why, put={'hung': side, 'in': 'zone:'+zone, 'along': al, 'height': h})
            try: ok = bool(G.fit.tries(row)[0])
            except F.U.Unput: ok = False
            if ok: rows.append(dict(row, pose=[round(float(v), 4) for v in G.fit.room.things[row['id']].pose])); moved.append(row['id']); break
    G.f['things'] = rows; G.path.write_text(F.text(G.f)); return k, moved, [q['id'] for q in out if q['id'] not in back], F.keep(k)[1]


def more(k): return put(k, False)          # what stands stays: only what is wanting is added


def put(k, anew=True):
    import told
    if k in STILL: return k, None, None, 0, [], [], 0.
    t = time.time(); G = Fill(k, anew); a, b = G.run(); n = sum(q['id'].startswith('part-') and 'piece' in q for q in G.f['things']); told.tell(k, [q for q in G.f['things'] if q['id'].startswith('goods-part')]) if False else None
    G.path.write_text(F.text(G.f)); return k, a, b, n, G.went, F.keep(k)[1], time.time()-t


if __name__ == '__main__':
    from multiprocessing import Pool
    ks = sys.argv[1:] or sorted(p.stem for p in full.ROOMS.glob('*.json'))
    with Pool(4) as p:
        if '--nudge' in ks or '--heal' in ks:
            for r in p.imap_unordered(nudge if '--nudge' in ks else heal, [k for k in ks if k[:2] != '--'] or sorted(q.stem for q in full.ROOMS.glob('*.json')), chunksize=1):
                if any(r[1:]): print(*r, flush=True)
            sys.exit()
        if '--clear' in ks:
            for r in p.imap_unordered(clear, [k for k in ks if k != '--clear'] or sorted(q.stem for q in full.ROOMS.glob('*.json')), chunksize=1):
                if any(r[1:]): print(*r, flush=True)
            sys.exit()
        for k, a, b, n, went, faults, s in p.imap_unordered(more if '--more' in ks else put, [k for k in ks if k != '--more'], chunksize=1):
            if a: m = full.MIDDLE[full.kind(k)]; print(f"{k:18s} {full.kind(k):18s} floor {a[0]:4.0%} -> {b[0]:4.0%} of {m[0]:.0%}  walls {a[1]:4.0%} -> {b[1]:4.0%} of {m[2]:.0%}  {n} in, {len(went)} gave way, {s:.0f} s", *[f'\n   {i}: {w}' for i, w in faults], flush=True)

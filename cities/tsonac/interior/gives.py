"""python cities/tsonac/interior/gives.py   What each building gives the player, and why. Writes cities/tsonac/GIVES.md; export.py puts the same rows in each room.json as `gives`.

Kinds are the ids of skyrim-argonia's newworld/sources/research/give_kinds.json. `pNN` is a row of its newworld/places/tsonac/promises.jsonl, `need` one of its programme's needs.
No person is new: the one named already lives in Tsonac. new=1 marks a give that is this table's decision, not yet in the people's records.
"""
from pathlib import Path

ROWS = {}


def b(name, who, before, now, open_, lock, gives, why, made=''):
    """gives: (kind, words, new)."""
    ROWS[name] = dict(who=who, before=before, use=now, open=open_, lock=lock, gives=[dict(kind=k, what=w, new=bool(n)) for k, w, n in gives], why=why, made=made)


DAY, ALL = '8 to 18', 'always'
b('Xanmeer', 'the council of elders', 'council hall', 'council hall', ALL, 'none; the way down is locked', [('communion', 'Stone Skin, for the deed in the old foundations', 0), ('treasure', 'what lies in the ivory hall behind the broken wall', 1)], 'p03, p18, p19; need council-hall, old-foundations')
b('TreeMindersHall', 'Akeeta-Sul, Tsixa-Neel', 'teaching hall', 'teaching hall', ALL, 'none', [('trainer', 'Alteration, from Akeeta-Sul', 0), ('trader-spells', 'spell tomes, from Tsixa-Neel', 0)], 'p06, p15')
b('ListeningRoom', "the tree-minder's students", 'quiet room for dreams', "the students' room, with their enchanting table", ALL, 'none', [('arcane-enchanter', 'no other stands in the city', 1), ('skill-book', 'Alteration, on the teaching shelf', 1)], 'need dream-visitors; p15: the pupil deals in spells next door', 'a clear floor for the held enchanting table')
b('DreamLodgings', 'visitors: Pel-Jeen, Ushka-Leen', "visitors' beds", 'guest house of the Hist', ALL, 'none', [('free-bed', 'whoever comes to hear a dream may sleep here', 1)], 'p23; need dream-visitors: beds for visitors')
b('ElderEast', 'Oxu-Meela, Tikka-Lo', 'home', 'home of the judge, with her papers room', 'no', 'Expert', [('treasure', 'the one locked chest of stolen goods', 0)], 'p49; need stolen-goods')
b('ElderWest', 'Nindu-Sei, Xaleeth-Kur', 'home', "the weaver's shop in the front rooms, the elder's home behind", DAY, 'Adept at night', [('trader-clothier', 'clothes and robes, from Nindu-Sei', 1)], 'p48: weaver of door mats, who already works in this house', 'her loom and a counter by the way in')
b('HighWatch', 'Zeem-Kolai, Luxal-Dei', 'watch shelter', "the watch's hall", ALL, 'none', [('trainer', 'Block, from Captain Zeem-Kolai', 1)], 'p59: captain, who leads the four spears; need west-gate', 'a practice post')
b('LowWatch', 'Teela-Zuhl, Xocli', 'watch shelter', "guard room and the watch's arms store", ALL, 'none; the chest Adept', [('treasure', "the watch's locked chest of arms", 1), ('skill-book', 'Block', 1)], 'p21; need watch-beds, thorn-gate', 'an arms rack')
b('MasonWest', 'Tzalak-Ru, Hleetz', 'home with a bench', "masons' workshop, with the family's rooms above", DAY, 'Adept at night', [('grindstone', 'the chisels are sharpened on it, and a visitor may use it', 1), ('skill-book', 'Smithing', 1)], 'p51, p63; the kit built its bench open to the square', 'a clear floor for the held grindstone')
b('MasonEast', 'Skeel-Ixta, Ruxan-Tel', 'home', 'home', 'no', 'Adept', [('treasure', "the family's locked chest", 1), ('skill-book', 'Smithing or its like, of the trade', 1)], 'p46; need rival-masons')
b('QuarryHouse', 'Kosh-Ameel, Weixul, Dathul, Ixtee-Zar', "crew's sleeping house", "the quarry crew's lodge", DAY, 'Novice at night', [('follower', 'Weixul, who sets wedges, can be hired', 1)], 'p61, p69; need quarry-crew')
b('QuarryBunks', 'Neem-Ota, Rexu, Wuleen, Okeezh, Shuvi-Tak', "porters' beds", "porters' bunks, where Rexu buys what should not be seen", '19 to 7', 'Novice by day', [('fence', 'Rexu, in the evening', 1)], 'p47: he carries stone on the quay stair, past every cargo', 'a locked box under his bunk')
b('GamMeeshHouse', 'Gam-Meesh, Ilxa-Mei', 'home', 'home', 'no', 'Adept', [('skill-book', 'Smithing', 1), ('treasure', "the smith's locked chest", 1)], 'p53; his trade and teaching stay at the forge (p12)')
b('CookRow', 'Seetha-Lu', 'shared kitchens', "shared kitchens and the cook's counter", DAY, 'none', [('oven', 'free to use', 1), ('cooking-pot', 'free to use', 1), ('trader-innkeeper', 'hot food, from Seetha-Lu', 1)], 'p60: cook of the market, who already works here')
b('HuntersHouse', 'Ajum-Wei, Tee-Zahkul, Nal-Ushei', 'home', "the hunters' lodge", DAY, 'Novice at night', [('trainer', 'Archery, from Ajum-Wei', 1), ('tanning-rack', 'outside its door', 0)], 'p58: leader of the hunters; p13', 'a target of plaited reed')
b('SmokeHouse', 'Tee-Zahkul', 'smoking and hides', 'smokehouse that sells at its door', DAY, 'Novice at night', [('trader-hunter', 'hides, meat and pelts, from Tee-Zahkul', 1)], 'p66: hunter and hide-scraper, who already works here', 'a counter by the way in')
b('CartStore', 'Goh-Tzamei', 'store', "the caravan's store", 'no', 'Adept', [('treasure', "the three dead guards' arms, in one locked chest", 1)], 'p30, p67; need caravan')
b('Wheelwright', 'Bol-Teeth', 'workshop', "wheelwright's shop, bows and arrows also", DAY, 'Adept at night', [('trader-fletcher', 'bows and arrows of the same hardwood, from Bol-Teeth', 1)], 'p41; the city sells hardwood and no one else in it sells a bow', 'staves and a bow on the bench')
b('CaravanHouse', 'Drexal-Tei, Goh-Tzamei, Seetha-Lu, Meen-Ka', "owners' house", "the caravan's office, with rooms behind", DAY, 'Expert on the strongbox', [('gold-hoard', "the caravan's strongbox", 1)], 'p30, p40; need caravan: their ledger desk', 'a strongbox in sight of the ledger desk')
b('QuayHouse', 'Haj-Tulei; Dralas Venothi and Tirasu Nerethi lodge', 'inn', 'inn', ALL, 'none', [('trader-innkeeper', 'food and drink, from Haj-Tulei', 0), ('inn-room', 'one room to let', 0), ('cooking-pot', 'on the hearth', 0)], 'p16, p26')
b('RaftStore', 'Meesh-Ralai, Uta-Xeel', 'pole and rope loft', "river store, where the raft-master and the worm's caller sleep", 'no', 'Novice', [('treasure', 'what the river brought down, in a locked chest', 1)], 'p10, p43, p70; both stand outside day and night, so the house is empty')
b('CarversYard', 'Tuxa-Leel, Iskeel-Va', "carvers' shop", "carvers' shop", DAY, 'Adept at night', [('trader-general', 'from Tuxa-Leel', 0), ('trader-jeweller', 'amulets, from Iskeel-Va', 1)], 'p11, p64: polisher of amulets; need general-trade')
b('CarversHomes', 'Nodeex, Zalaan, Iskeel-Va, Tuxa-Leel', 'two homes', 'two homes', 'no', 'Adept', [('skill-book', 'Smithing or its like, of the trade', 1), ('treasure', "the shop's takings, locked", 1)], 'p25, p38, p62')
b('SapSeller', 'Meekta-Xol, Huzt-Nakal', 'apothecary', 'apothecary', DAY, 'Adept at night', [('trader-apothecary', 'from Meekta-Xol', 0), ('alchemy-lab', 'on the customers\' side', 0)], 'p14; need apothecary')
b('ApothecaryStores', 'Huzt-Nakal, Wuleen', 'workrooms', 'resin workrooms and store', 'no', 'Adept', [('treasure', 'finished potions and rare ingredients on locked shelves', 1), ('skill-book', 'Alchemy', 1)], 'p65; need apothecary')
b('FruitReturn', 'Veelah-Mai', 'fruit store', 'covered fruit shop', DAY, 'Novice at night', [('trader-innkeeper', 'fruit and drink, from Veelah-Mai', 0)], 'p34: fruit seller of the arcade')
b('MarketHomes', 'Veelah-Mai, Jootl, Peexu-Rai', 'two homes', 'two homes', 'no', 'Novice', [('treasure', "Peexu-Rai's takings from the cloth stall, locked", 1)], 'p34, p35')
HOMES = ('ElderEast', 'MasonEast', 'GamMeeshHouse', 'CarversHomes', 'MarketHomes')


def table():
    n = len(ROWS)
    day = sum(r['open'] in (DAY, ALL) for r in ROWS.values())
    changed = [k for k, r in ROWS.items() if r['before'] != r['use']]
    head = f"""# What each building of Tsonac gives the player

Made by `python cities/tsonac/interior/gives.py`; change it there. The same rows are in each `room.json` under `gives`.

{n} buildings. {len(HOMES)} are homes and nothing else ({len(HOMES) / n:.0%}; Skyrim's cities have about a fifth). {day} can be walked into by day ({day / n:.0%}; Skyrim's settlements about 60%). Every one of the {n} gives something. The use changes in {len(changed)}. No person is new, and no wall, door or window moves.

A give in *italics* is decided here and is not yet in the people, stock or station records of skyrim-argonia.

| Building | Who has it | Use before | Use now | Open | Lock | What the player gets | Made for it | From |
|---|---|---|---|---|---|---|---|---|
"""
    give = lambda q: ('*{}*: {}' if q['new'] else '{}: {}').format(q['kind'], q['what'])
    return head + ''.join(f"| {k} | {r['who']} | {r['before']} | {r['use'] if r['use'] != r['before'] else 'the same'} | {r['open']} | {r['lock']} | {'; '.join(map(give, r['gives']))} | {r['made']} | {r['why']} |\n" for k, r in ROWS.items())


if __name__ == '__main__':
    (Path(__file__).resolve().parents[1] / 'GIVES.md').write_text(table())
    print(table()[:900])

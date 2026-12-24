"""python cities/tsonac/interior/gives.py   What each building gives the player, and why. Writes cities/tsonac/GIVES.md; export.py puts the same rows in each room.json as `gives`.

Kinds are the ids of skyrim-argonia's newworld/sources/research/give_kinds.json. `pNN` is a row of its newworld/places/tsonac/promises.jsonl, `need` one of its programme's needs.
No person is new: the one named already lives in Tsonac. new=1 marks a give that is this table's decision, not yet in the people's records.
"""
from pathlib import Path

ROWS = {}


def b(name, who, before, now, open_, lock, gives, why, made=''):
    """gives: (kind, words, new, where): `where` names the things, built tops or marked parts of the room where a visitor finds it."""
    ROWS[name] = dict(who=who, before=before, use=now, open=open_, lock=lock, gives=[dict(kind=k, what=w, new=bool(n), at=at.split(', ')) for k, w, n, at in gives], why=why, made=made)


DAY, ALL = '8 to 18', 'always'
b('Xanmeer', 'the council of elders', 'council hall', 'council hall', ALL, 'none; the way down is locked', [('communion', 'Stone Skin, for the deed in the old foundations', 0, 'cut-root'), ('treasure', "the city's locked treasury chest, the hardest lock in Tsonac", 1, 'seal'), ('knowledge', 'the council says what it would pay to have the caravan road open again', 1, 'speak')], 'p03, p18, p19; need council-hall, old-foundations')
b('TreeMindersHall', 'Akeeta-Sul, Tsixa-Neel', 'teaching hall', 'teaching hall', ALL, 'none', [('trainer', 'Alteration, from Akeeta-Sul', 0, 'teaching-mat'), ('trader-spells', 'spell tomes, from Tsixa-Neel', 0, 'spell-shelf, counter-1'), ('treasure', "the pupil's locked chest", 1, 'pupil-chest')], 'p06, p15', "the pupil's chest")
b('ListeningRoom', "the tree-minder's students", 'quiet room for dreams', "the students' room, with their enchanting table", ALL, 'none; the chest Adept', [('arcane-enchanter', 'no other stands in the city', 1, 'enchanting-floor'), ('skill-book', 'Alteration, among the dreams', 1, 'files'), ('treasure', 'a locked chest of gifts left for the Hist', 1, 'gifts'), ('knowledge', 'the listeners tell what the Hist has dreamed: water running over stone in the dark, since the cut was made under the mound', 1, 'listening-floor')], 'need dream-visitors; p15: the pupil deals in spells next door; p18: the cut', 'a clear floor for the held enchanting table; a chest')
b('DreamLodgings', 'visitors: Pel-Jeen, Ushka-Leen', "visitors' beds", 'guest house of the Hist', ALL, 'none', [('free-bed', "a bed for a stranger who has come to hear the Hist's dreams", 1, 'stranger-bed')], 'p23; need dream-visitors: beds for visitors', "a fourth bed, the stranger's")
b('ElderEast', 'Oxu-Meela, Tikka-Lo', 'home', 'home of the judge, with her papers room', 'no', 'Expert', [('treasure', 'the one locked chest of stolen goods', 0, 'claims'), ('treasure', "Oxu-Meela's own locked chest", 1, 'clothes')], 'p49; need stolen-goods')
b('ElderWest', 'Nindu-Sei, Xaleeth-Kur', 'home', "the weaver's shop in the front rooms, the elder's home behind", DAY, 'Adept at night', [('trader-clothier', 'clothes and robes, from Nindu-Sei', 1, 'waiting'), ('treasure', 'the locked chest of toll money Xaleeth-Kur pays the wardens', 1, 'chest'), ('knowledge', "what the wardens' toll is now, and how a trader gets past it", 1, 'elder-seat')], 'p48: weaver of door mats, who already works in this house; p50', 'her loom, and clothes for sale on the ledge')
b('HighWatch', 'Zeem-Kolai, Luxal-Dei', 'watch shelter', "the watch's hall", ALL, 'none; the chest Adept', [('trainer', 'Block, from Captain Zeem-Kolai', 1, 'fit:sparpost'), ('treasure', "the watch's locked arms chest", 1, 'kit')], 'p59: captain, who leads the four spears; need west-gate', 'a practice post')
b('LowWatch', 'Teela-Zuhl, Xocli', 'watch shelter', 'guard room and store of what was seized', ALL, 'none; the chest Adept', [('treasure', 'a locked chest of goods taken off the rafts', 1, 'seized'), ('skill-book', 'Block', 1, 'shelf-goods')], 'p21; need watch-beds, thorn-gate', 'a book on the shelf')
b('MasonWest', 'Tzalak-Ru, Hleetz', 'home with a bench', "masons' workshop, with the family's rooms above", DAY, 'Adept at night', [('grindstone', 'the chisels are sharpened on it, and a visitor may use it', 1, 'grindstone'), ('treasure', "Tzalak-Ru's locked chest", 1, 'deeds'), ('knowledge', 'his drawings show where his cutters went in under the mound', 1, 'measuring-bench')], 'p51, p63, p18; the kit built its bench open to the square', 'the held grindstone')
b('MasonEast', 'Skeel-Ixta, Ruxan-Tel', 'home', "home and mason's office", 'no', 'Adept', [('treasure', 'a locked chest from the sale of dressed stone', 1, 'contracts'), ('skill-book', 'Smithing or its like, of the trade', 1, 'quote'), ('knowledge', 'Ruxan-Tel says where the north seam lies, which he found and lost', 1, 'survey-slab')], 'p46; need rival-masons')
b('QuarryHouse', 'Kosh-Ameel, Weixul, Dathul, Ixtee-Zar', "crew's sleeping house", "the quarry crew's lodge", DAY, 'Novice at night', [('follower', 'Weixul, who sets wedges, can be hired', 1, 'table'), ('treasure', "the quarrymen's locked chest of shared pay", 1, 'crew-chest')], 'p61, p69; need quarry-crew')
b('QuarryBunks', 'Neem-Ota, Rexu, Wuleen, Okeezh, Shuvi-Tak', "porters' beds", "porters' bunks, where Rexu buys what should not be seen", '19 to 7', 'Novice by day', [('fence', 'Rexu, in the evening', 1, 'rexu-box'), ('free-bed', 'a bunk left empty since a cutter went home', 1, 'spare-bed')], 'p47: he carries stone on the quay stair, past every cargo', "Rexu's locked box")
b('GamMeeshHouse', 'Gam-Meesh, Ilxa-Mei', 'home', 'home', 'no', 'Adept', [('treasure', "the smith's locked chest", 1, 'clothes'), ('skill-book', 'Smithing', 1, 'cups')], 'p53; his trade and teaching stay at the forge (p12)')
b('CookRow', 'Seetha-Lu', 'shared kitchens', "shared kitchens and the cook's counter", DAY, 'none', [('trader-innkeeper', 'hot food, from Seetha-Lu', 1, 'counter-1'), ('cooking-pot', 'anybody may cook at it', 1, 'pot'), ('oven', 'free to use', 1, 'cook')], 'p60: cook of the market, who already works here', 'a counter; a fire with a pot for anybody')
b('HuntersHouse', 'Ajum-Wei, Tee-Zahkul, Nal-Ushei', 'home', "the hunters' lodge", DAY, 'Novice at night', [('trainer', 'Archery, from Ajum-Wei', 1, 'fit:butt'), ('skill-book', 'Archery, among the bows', 1, 'book-shelf'), ('treasure', "the hunters' locked chest of pelts and money", 1, 'skins')], 'p58: leader of the hunters; p13: the tanning rack stands outside its door', 'a target of plaited reed; a shelf for the book')
b('SmokeHouse', 'Tee-Zahkul', 'smoking and hides', 'smokehouse that sells at its door', DAY, 'Novice at night', [('trader-hunter', 'hides, pelts and smoked meat, from Tee-Zahkul, who buys them too', 1, 'counter-1'), ('tanning-rack', 'a rack to work hides at', 1, 'frame'), ('treasure', 'a small locked chest', 1, 'cured')], 'p66: hunter and hide-scraper, who already works here', 'a counter by the way in')
b('CartStore', 'Goh-Tzamei', 'store', "the caravan's store", 'no', 'Adept', [('treasure', "the three dead guards' arms and the goods they were to carry, locked up", 1, 'tack')], 'p30, p67; need caravan')
b('Wheelwright', 'Bol-Teeth', 'workshop', "wheelwright's shop, bows and shields also", DAY, 'Adept at night', [('trader-fletcher', 'bows, arrows and wooden shields of the same hardwood, from Bol-Teeth', 1, 'counter-1, ledge-2')], 'p41; the city sells hardwood and no one else in it sells a bow', 'a counter; a bench under the window for the bows')
b('CaravanHouse', 'Drexal-Tei, Goh-Tzamei, Seetha-Lu, Meen-Ka', "owners' house", "the caravan's office, with rooms behind", DAY, 'none by day; the strongbox Expert', [('gold-hoard', "the caravan's locked strongbox, the best on the quay", 1, 'strongbox'), ('knowledge', 'Drexal-Tei says where the road is cut and what became of the last cart', 1, 'ledger-desk')], 'p30, p40; need caravan: their ledger desk')
b('QuayHouse', 'Haj-Tulei; Dralas Venothi and Tirasu Nerethi lodge', 'inn', 'inn', ALL, 'none', [('trader-innkeeper', 'food and drink, from Haj-Tulei', 0, 'counter-1'), ('inn-room', 'one room to let', 0, 'sleep 3'), ('cooking-pot', 'on the hearth', 0, 'hearth-pot')], 'p16, p26')
b('RaftStore', 'Meesh-Ralai, Uta-Xeel', 'pole and rope loft', "river store, where the raft-master and the worm's caller sleep", 'no', 'Novice', [('treasure', "the raft crew's locked chest of fares", 1, 'fares')], 'p10, p43, p70; both stand outside day and night, so the house is empty')
b('CarversYard', 'Tuxa-Leel, Iskeel-Va', "carvers' shop", "carvers' shop", DAY, 'Adept at night', [('trader-general', 'from Tuxa-Leel', 0, 'counter-1'), ('trader-jeweller', 'amulets and rings, from Iskeel-Va', 1, 'on-show'), ('treasure', 'a locked chest of finished rings', 1, 'strongbox')], 'p11, p64: polisher of amulets; need general-trade')
b('CarversHomes', 'Nodeex, Zalaan, Iskeel-Va, Tuxa-Leel', 'two homes', 'two homes', 'no', 'Adept', [('treasure', "the carvers' locked chest, with their best amulets", 1, 'chest-e'), ('skill-book', 'Smithing or its like, of the trade', 1, 'shelf-w-goods')], 'p25, p38, p62')
b('SapSeller', 'Meekta-Xol, Huzt-Nakal', 'apothecary', 'apothecary', DAY, 'Adept at night', [('trader-apothecary', 'from Meekta-Xol', 0, 'counter-1'), ('alchemy-lab', "on the customers' side", 0, 'alchemy'), ('treasure', 'her locked chest', 1, 'trade-chest')], 'p14; need apothecary')
b('ApothecaryStores', 'Huzt-Nakal, Wuleen', 'workrooms', 'resin workrooms and store', 'no', 'Adept', [('treasure', 'a locked chest of clear resin, the dearest in the store', 1, 'stock'), ('skill-book', 'Alchemy', 1, 'jars')], 'p65; need apothecary')
b('FruitReturn', 'Veelah-Mai', 'fruit store', 'covered fruit shop', DAY, 'Novice at night', [('trader-innkeeper', 'gourds, yams, sugar cane and leaves, from Veelah-Mai', 0, 'sorting')], 'p34: fruit seller of the arcade')
b('MarketHomes', 'Veelah-Mai, Jootl, Peexu-Rai', 'two homes', 'two homes', 'no', 'Novice', [('treasure', "a stall-keeper's takings, locked", 1, 'chest-w')], 'p34, p35')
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


def prove(name, rec, things):
    """What is wanting for the gives of a room to be there, in words. `things` are the rows of its furnishing."""
    T, out = {q['id']: q for q in things}, []
    parts = {q['use'] for q in rec['uses']} | {q['id'] for q in rec['reserves']} | {q['id'] for q in rec.get('states', [])}
    made = {'fit:' + q['mesh'].removeprefix('ARGTsoIn').lower().split('soot')[0].rstrip('0123456789') for q in rec['refs']}
    goods = {q['put']['on'] for q in things if q['role'] == 'goods' and 'on' in q['put']}
    for g in ROWS[name]['gives']:
        k, at = g['kind'], g['at']
        lost = [a for a in at if a not in T and a not in parts and a not in made]
        if lost:
            out.append(f'{k}: nothing called {lost}')
            continue
        q = T.get(at[0], {})
        if k in ('treasure', 'gold-hoard', 'fence') and not (q.get('role') == 'container' and q.get('lock', 0) > 0):
            out.append(f'{k}: {at[0]} is no locked chest')
        if k.startswith('trader') and not goods & set(at) and not any(T.get(a, {}).get('goods') == 'for sale' for a in at):
            out.append(f'{k}: no goods on {at}')
        if k == 'skill-book' and at[0] not in goods and 'book' not in q.get('why', ''):
            out.append(f'{k}: no book at {at[0]}')
        if k == 'free-bed' and not any(b.get('role') == 'bed' and b['put'].get('fills') == at[0] and 'stranger' in b['user'] for b in things):
            out.append(f'{k}: {at[0]} has no bed made up for a stranger')
    return out


if __name__ == '__main__':
    (Path(__file__).resolve().parents[1] / 'GIVES.md').write_text(table())
    print(table()[:900])

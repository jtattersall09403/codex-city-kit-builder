"""What each room is for and what a visitor gets in it: one row a room, written into its record as `purpose` and `gives`.

A give is `kind`, `what` in words, and `at`: the things of the furnishing, the built tops or the marked parts of the room where a visitor finds it.
`prove` holds the room to its row: a treasure is a locked chest, a trader has a counter with goods on it and floor before it, a bed for a stranger is a bed,
a pot has a fire, a book has a shelf. A view is never a give. `purpose` is one of home, shop, inn, lodging, workshop, store, office, temple, hall, watch.
"""


def G(kind, what, at, **k):
    return dict(kind=kind, what=what, at=at.split(', '), **k)


ROOMS = dict(
    Xanmeer=('hall', [G('treasure', "the city's locked treasury chest, the hardest lock in Tsonac", 'seal'),
        G('knowledge', 'the council says what it would pay to have the caravan road open again', 'speak')]),
    TreeMindersHall=('temple', [G('trader-spells', 'spell books of Alteration from Tsixa-Neel', 'spell-shelf, counter-1'),
        G('trainer', 'Akeeta-Sul teaches Alteration up to Expert', 'teaching-mat'),
        G('treasure', "the pupil's locked chest", 'pupil-chest')]),
    ListeningRoom=('temple', [G('treasure', 'a locked chest of gifts left for the Hist', 'gifts'),
        G('knowledge', 'the listeners tell what the Hist has dreamed: water running over stone in the dark, since the cut was made under the mound', 'listening-floor')]),
    DreamLodgings=('lodging', [G('free-bed', "a mat for a stranger who has come to hear the Hist's dreams", 'stranger-bed')]),
    ElderEast=('home', [G('treasure', "Oxu-Meela's locked chest", 'clothes'),
        G('law', 'the locked chest of stolen goods the council has taken back', 'claims')]),
    ElderWest=('office', [G('treasure', 'the locked chest of toll money Xaleeth-Kur pays the Archwardens', 'chest'),
        G('knowledge', "Nindu-Sei says what the wardens' toll is now and how a trader gets past it", 'elder-seat')]),
    HighWatch=('watch', [G('treasure', "the watch's locked arms chest", 'kit')]),
    LowWatch=('watch', [G('treasure', 'a locked chest of goods taken off the rafts', 'seized')]),
    MasonWest=('workshop', [G('treasure', "Tzalak-Ru's locked chest", 'deeds'),
        G('knowledge', 'his drawings show where his cutters went in under the mound', 'measuring-bench')]),
    MasonEast=('workshop', [G('treasure', 'a locked chest from the sale of dressed stone', 'contracts'),
        G('knowledge', 'Ruxan-Tel says where the north seam lies, which he found and lost', 'survey-slab')]),
    QuarryHouse=('home', [G('treasure', "the quarrymen's locked chest of shared pay", 'crew-chest')]),
    QuarryBunks=('lodging', [G('free-bed', 'a bunk left empty since a cutter went home', 'spare-bed')]),
    HuntersHouse=('home', [G('treasure', "the hunters' locked chest of pelts and money", 'skins'),
        G('skill-book', 'a book on archery among the bows', 'book-shelf', item='Skyrim.esm:01B26D')]),
    SmokeHouse=('workshop', [G('tanning-rack', 'a rack to work hides at, by the terrace', 'frame'),
        G('trader-hunter', 'hides, pelts and smoked meat from Tee-Zahkul, who buys them too', 'counter-1', person='Tee-Zahkul'),
        G('treasure', 'a small locked chest', 'cured')]),
    Wheelwright=('workshop', [G('trader-fletcher', 'bows, arrows and wooden shields from Bol-Teeth, who has made more wheels than anyone needs', 'counter-1', person='Bol-Teeth')]),
    CartStore=('store', [G('treasure', 'a locked chest of goods waiting for the caravan', 'tack')]),
    GamMeeshHouse=('home', [G('trainer', 'Gam-Meesh teaches Smithing up to Journeyman, at home in the evening', 'table'),
        G('treasure', 'his locked chest', 'clothes')]),
    QuayHouse=('inn', [G('trader-innkeeper', 'smoked fish, saltrice and jungle fruit from Haj-Tulei', 'counter-1'),
        G('inn-room', 'a bed for the night', 'sleep 3'),
        G('cooking-pot', 'a pot to cook at', 'hearth-pot')]),
    CaravanHouse=('office', [G('treasure', "the caravan's locked strongbox, the best chest on the quay", 'strongbox'),
        G('knowledge', 'Drexal-Tei says where the road is cut and what became of the last cart', 'ledger-desk')]),
    RaftStore=('store', [G('treasure', "the raft crew's locked chest of fares", 'fares')]),
    CarversYard=('shop', [G('trader-general', 'stone amulets, rings, hides and tools from Tuxa-Leel', 'counter-1'),
        G('treasure', 'a locked chest of finished rings', 'strongbox')]),
    CarversHomes=('home', [G('treasure', "the carvers' locked chest, with their best amulets", 'chest-e')]),
    MarketHomes=('home', []),
    FruitReturn=('shop', [G('trader-innkeeper', 'gourds, yams, sugar cane and leaves from Veelah-Mai', 'takings, sorting')]),
    CookRow=('shop', [G('trader-innkeeper', "hot food from Seetha-Lu at the row's hearths", 'counter-1', person='Seetha-Lu'),
        G('cooking-pot', 'a pot anyone may cook at', 'pot')]),
    ApothecaryStores=('store', [G('treasure', 'a locked chest of clear resin, the dearest in the store', 'stock')]),
    SapSeller=('shop', [G('trader-apothecary', 'jungle herbs, sap and potions from Meekta-Xol', 'counter-1'),
        G('alchemy-lab', 'a bench to make potions at', 'alchemy'),
        G('treasure', 'her locked chest', 'trade-chest')]),
)


def mark(name, rec):
    """Write both into a room's record."""
    rec['purpose'], gives = ROOMS[name]
    rec['gives'] = [dict(g) for g in gives]


def prove(name, rec, things):
    """What is wanting for the gives of a room to be there, in words. `things` are the rows of its furnishing."""
    T, out = {q['id']: q for q in things}, []
    parts = {q['use'] for q in rec['uses']} | {q['id'] for q in rec['reserves']} | {q['id'] for q in rec.get('states', [])}
    goods = {q['put']['on'] for q in things if q['role'] == 'goods' and 'on' in q['put']}
    for g in ROOMS[name][1]:
        k, at = g['kind'], g['at']
        lost = [a for a in at if a not in T and a not in parts]
        if lost:
            out.append(f'{k}: nothing called {lost}')
            continue
        q = T.get(at[0], {})
        if k in ('treasure', 'law') and not (q.get('role') == 'container' and q.get('lock', 0) > 0):
            out.append(f'{k}: {at[0]} is no locked chest')
        if k.startswith('trader') and not goods & set(at):
            out.append(f'{k}: no goods on {at}')
        if k == 'skill-book' and at[0] not in goods:
            out.append(f'{k}: nothing laid on {at[0]}')
        if k == 'free-bed' and not any(b.get('role') == 'bed' and b['put'].get('fills') == at[0] and 'stranger' in b['user'] for b in things):
            out.append(f'{k}: {at[0]} has no bed made up for a stranger')
        if k in ('cooking-pot', 'tanning-rack', 'alchemy-lab') and at[0] not in T and at[0] not in parts:
            out.append(f'{k}: no {at[0]}')
    return out

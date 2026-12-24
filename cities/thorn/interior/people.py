"""Who lives in each building and whose each bed is, from cities/thorn/programme.json. Programme rows are read, not copied.

LIVES     the people who live in a building now. Who built it is programme.HOUSE's `by`; the two differ often.
WHO       the beds of a building's first interior, in the order they are placed: a programme person's id, or words.
SERVES    needs that belong to some rooms of a building only; every other room serves what its building serves.
"""
import json
from functools import lru_cache
from pathlib import Path

DUN, SAX, MIX = 'Dunmer', 'Saxhleel', 'Saxhleel and Dunmer'
LIVES = {b: DUN for b in ('Canal02', 'Canal08', 'Canal11', 'Canal19', 'Canal21', 'Canal22', 'TwoLanterns', 'TwoLanternsReturn1', 'Cardruhn', 'ConclaveOne', 'ResinShop', 'SaintRoris', 'SaintRorisReturn1', 'Canal25', 'TearFactors', 'Votives')}
LIVES |= {b: MIX for b in ('Canal08Return1', 'Canal24', 'Canal26', 'Canal27', 'OldKeep', 'OldKeepReturn1', 'ThornPalace', 'Ulvarys', 'DockTavern', 'HideStore', 'SaltriceQueen', 'MerchantHall', 'NineReturn1')}
SAID = {'Canal12': 'a family of field-owners', 'Canal04': 'a family of field-owners', 'Canal23': 'two divers and a child of the house', 'Canal23Stilt': 'the purse-cutter, known to the lane as a ferry hand', 
        'Canal16': 'hands of the saltrice gang', 'Canal17': 'hands of the saltrice gang', 'Canal25': 'a dealer in old Velothi things', 'Canal21': 'an old woman who prays at the shrine court', 'Canal24': 'Faldren Othril, the ferryman, and a dock family', 'HideStore': 'the hide factor; a buyer of stolen goods sleeps above'}
WHO = {'Canal05': ['Mehz-Ra'], 'Canal05Return1': ['Tumbles-In'], 'Canal06': ['Ruxeel Peeza and Teel-Asha'], 'Canal07': ['Vexu and Shalku'], 'Canal08': ['Nerile Vedas'], 'Canal09': ['Weighs-Twice'], 'Canal15': ['Hixu-Tal', 'Tuleema'], 'Canal16Stilt': ['Setzu', 'Marassa'], 'Canal17Stilt': ['Slow-Rain'], 'Canal18': ['Mudreen'], 'Canal18Stilt': ['Old Tarreth', 'Sheelith'], 'Canal20': ['Skuleez'], 'Canal24Return1': ['Asheema'],
       'TwoLanterns': ['a guest of the house', 'a guest of the house', 'llaros'], 'Canal24': ['boatman'], 'ConclaveOne': ['enchanter'], 'DockTavern': ['innkeeper'], 'Canal23Stilt': ['purse-cutter'], 'HideStore': ['fence'], 'ThornPalace': ['vicecanons', 'a guest', 'a guest', 'the steward', 'factor'], 'Canal12': ['Galyn and Shaleen Threeth', 'a guest'], 'Canal12.1': ['Cuts-Her-Own-Row and Paalu', 'a guest'], 'Canal04': ['field-owners']*4,
       'Canal25': ['relic-dealer'], 'Canal21': ['grandmother'], 'Canal23': ['divers', 'divers'], 'Canal14': ['gang']*3, 'Canal16': ['gang']*3, 'Canal17': ['gang']*4, 'SaltriceQueen': ['ship-crew']*3+['the master of the ship'], 'Ulvarys': ['ulvarys-factor']*3, 'WestForge': ['smith', 'huzei'], 'ResinShop': ['resin-seller'],
       'Cardruhn': ['ervyn'], 'OldKeep': ['watch'], 'OldKeepReturn1': ['watch']*20, 'OldKeepReturn1.1': ['watch']*20, 'SaintRorisReturn1': [None, None, None, 'priests', 'priests', 'priests', 'a pilgrim', 'a pilgrim'], 'MothBarracks': ['fort-garrison']*8, 'MothCaptain': ['fort-garrison'], 'MothArms': ['fort-garrison']}
SERVES = {'Ulvarys': {}, 'Vicecanons': {'1.0': ['vicecanons-hall', 'factor-teaches'], '0.0': ['stolen-goods']}, 'ThornPalace': {}, 'Canal25': {'0.0': ['buyers', 'homes']}, 'HideStore': {'0.0': ['tanner', 'buyers'], '0.0b': ['tanner'], '0.1': ['quay-fence']}, 'MothBarracks': {'0.0': ['fort-services']}, 'SaltriceQueen': {k: ['saltrice-queen'] for k in (None, '0.0', '0.0b', '0.1', '0.1b')}}


@lru_cache(None)
def table(): return json.loads((Path(__file__).resolve().parent.parent/'programme.json').read_text())


def lives(b, by): return LIVES.get(b, SAX if b.startswith('Canal') or b in ('WestForge', 'GuildGranary', 'StoneMarket', 'Vicecanons', 'Riana') or b.startswith('Moth') else by)


def serves(b, k=None):
    own = SERVES.get(b, {}).get(k)
    if own is not None: return own
    s = [n['id'] for n in table()['needs'] if b in n['where']]
    return s or (['homes'] if b.startswith('Canal') else [])


def person(i):
    """What a bed note says of a programme person, and their id."""
    p = next((p for p in table()['people'] if p['id'] == i), None)
    if not p: return i, None
    n = p['name']; return (p['role'].split(';')[0] if n.startswith('not yet') else n), p['id']


def settle(c, b, by):
    """Name every bed, and make the household's shrine fit who lives there now."""
    who = lives(b, by); L = list(WHO.get(c.id, [])); n = 0
    for q in c.reserves:
        if q['role'] == 'ancestor niche' and who != DUN: q['note'] = 'a niche the old Dunmer builders left: a sprig from the Hist and small charms stand in it' if who == SAX else 'ancestor things and a sprig from the Hist, side by side'; q['role'] = 'household niche'
        if q['role'] in ('berth', 'watch bunk') and q['use'] != 'hold':
            for _ in range(2 if q['role'] == 'watch bunk' else 1):
                if n < len(L) and L[n]:
                    name, i = person(L[n]); q['note'] = name
                    if i: q['who'] = i
                n += 1

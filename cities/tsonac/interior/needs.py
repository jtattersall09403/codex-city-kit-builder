"""Which needs of `cities/tsonac/programme.json` each room meets, and whose each bed is, by the ids written there.

NEEDS: room -> need -> the parts of the room (its `uses` and reserve ids) that meet it.
BEDS: room -> the sleeper of each bed, in the order the room lists its beds. A name with a star is a household the programme leaves unnamed.
"""
NEEDS = dict(
    Xanmeer={'council-hall': ['sit', 'speak', 'petition', 'debating-floor', 'petition-stand'], 'old-foundations': ['store', 'work', 'pray', 'stone-dressing', 'masons-cut', 'masons-gate']},
    ElderEast={'stolen-goods': ['keep']},
    CaravanHouse={'caravan': ['write', 'store', 'eat', 'sleep', 'sleep 2', 'sleep 3', 'sleep 4', 'sit', 'ledger-desk', 'mourning-room']},
    CartStore={'caravan': ['store', 'work']},
    TreeMindersHall={'tree-minders-hall': ['teach', 'sell', 'write', 'keep', 'sleep', 'sleep 2', 'teaching-mat', 'behind-counter']},
    ListeningRoom={'tree-minders-hall': ['listening-floor'], 'dream-visitors': ['sit', 'sit 2', 'listening-floor']},
    DreamLodgings={'dream-visitors': ['sleep', 'sleep 2', 'sleep 3', 'eat', 'store']},
    QuayHouse={'inn': ['sell', 'cook', 'eat', 'sleep', 'sleep 2', 'sleep 3', 'sleep 4', 'behind-counter', 'hearth-pot', 'store 3']},
    CarversYard={'general-trade': ['sell', 'store', 'clear-floor'], 'stone-landing': ['clear-floor']},
    SapSeller={'apothecary': ['sell', 'craft', 'sleep', 'sleep 2', 'behind-counter']},
    ApothecaryStores={'apothecary': ['craft', 'store', 'draining-board']},
    HuntersHouse={'tanning': ['work', 'fleshing-stand']},
    SmokeHouse={'tanning': ['work', 'turning-side']},
    RaftStore={'raft-boarding': ['store', 'store 2', 'sleep'], 'root-landing': ['sleep 2']},
    LowWatch={'thorn-gate': ['guard'], 'watch-beds': ['sleep', 'sleep 2']},
    HighWatch={'west-gate': ['store'], 'watch-beds': ['sleep', 'sleep 2', 'sleep 3', 'sleep 4']},
    FruitReturn={'market': ['work', 'store']},
    MasonWest={'rival-masons': ['work', 'eat', 'measuring-bench']},
    MasonEast={'rival-masons': ['work', 'eat', 'survey-slab']},
)
BEDS = dict(
    TreeMindersHall=['akeeta-sul', 'pupil'], DreamLodgings=[*['*dream-visitor'] * 3, '*a stranger'], ElderWest=['elders', '*kin of the elder'], ElderEast=['elders', 'elders'],
    HighWatch=['watch'] * 4, LowWatch=['watch', 'watch'], MasonWest=['masons', 'masons'], MasonEast=['masons', '*children of the masons'], QuarryHouse=['quarry-crew'] * 4,
    QuarryBunks=[*['quarry-crew'] * 4, '*lodger'], GamMeeshHouse=['gam-meesh', '*kin of Gam-Meesh'], HuntersHouse=['hunters'] * 3, Wheelwright=['wheelwright'],
    RaftStore=['raft-master', 'worm-caller'], CaravanHouse=['caravan-owners', 'caravan-owners', 'guard-widow', 'guard-widow'],
    QuayHouse=['thorn-buyers', 'thorn-buyers', '*the visitor who rents it', 'innkeeper'], SapSeller=['sap-seller', '*kin of the sap-seller'],
    CarversHomes=['carver', *['*carver household'] * 3], MarketHomes=['stall-keepers', 'stall-keepers', '*children of the stall keepers'],
)


def mark(name, rec):
    """Write both into a room's record: `serves` on the room, its parts and its reserves, `sleeper` on its beds."""
    need = NEEDS.get(name, {})
    parts = {}
    for n, ids in need.items():
        for i in ids:
            parts.setdefault(i, []).append(n)
    known = set()
    for key, rows in (('use', rec['uses']), ('id', rec['reserves']), ('id', rec['gates']), ('id', rec.get('states', []))):
        for q in rows:
            known.add(q[key])
            if q[key] in parts:
                q['serves'] = parts[q[key]]
    rec['serves'] = sorted(need)
    beds = [q for q in rec['reserves'] if q['role'] == 'berth']
    who = BEDS.get(name, [])
    assert len(beds) == len(who), f'{name}: {len(beds)} beds, {len(who)} sleepers'
    assert parts.keys() <= known, f'{name}: no such part as {sorted(parts.keys() - known)}'
    for q, w in zip(beds, who):
        q['sleeper'] = w

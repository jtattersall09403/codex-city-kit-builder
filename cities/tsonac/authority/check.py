"""Audit the Tsonac function schedule, current district and optional game data."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[2] / 'tools'
SOLVER_KEYS = ('fills', 'walls', 'at', 'on', 'from', 'hung')
SERVICE_HOSTS = ('Quay CarversYard Forge Forge Forge Forge Forge HuntersHouse SapSeller SapSeller '
                 'TreeMindersHall TreeMindersHall Forge QuayHouse QuayHouse QuayHouse HistSquare '
                 'TreeMindersHall RootLanding').split()
KINDS = ('boat-stop trader-general trader-blacksmith forge anvil grindstone armour-workbench '
         'tanning-rack trader-apothecary alchemy-lab trader-spells trainer trainer trader-innkeeper '
         'inn-room cooking-pot shrine-blessing communion rootworm-stop').split()
NATIVE = {3:'forge', 4:'forge', 5:'grind', 6:'armour', 7:'tan', 9:'alchemy', 14:'bed',
          15:'pot', 16:'blessing'}
KEYWORDS = {'forge':'CraftingSmithingForge', 'grind':'CraftingSmithingSharpeningWheel',
            'armour':'CraftingSmithingArmorTable', 'alchemy':'WICraftingAlchemy',
            'tan':'CraftingTanningRack', 'pot':'CraftingCookpot'}


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def load(file):
    return json.loads((HERE / file).read_text(encoding='utf-8'))


def metadata(game):
    """Fingerprint only local rows. Re-review new claimants and changes in promises."""
    db = game / 'newworld/story/data/db'

    def rows(path):
        return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

    def fingerprint(records):
        lines = sorted(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in records)
        return hashlib.sha256('\n'.join(lines).encode()).hexdigest()

    result = {}
    for table in ('place', 'place_law', 'place_influence', 'place_state', 'household', 'person',
                  'place_give', 'give_delivery', 'travel_route'):
        selected = [r for r in rows(db / (table + '.jsonl')) if 'tsonac' in r.values()]
        result[table] = fingerprint(selected)
    local = game / 'newworld/places/tsonac'
    result['promises'] = fingerprint(rows(local / 'promises.jsonl'))
    result['runner'] = fingerprint([load(local / 'runner.json')])
    art = load(game / 'newworld/sources/art/faction-banners.json')
    result['banner'] = fingerprint([r for r in art['pieces'] if r['id'] == 'sisei-xul'])
    return result


def dry_request(p, f):
    """Exercise Thorn's real manifest validator with fake frame and reservation names in memory."""
    by_id = {h['id']: h for h in p['hosts']}
    spaces = {}
    for r in f['requests']:
        h = by_id[r['host']]
        outside = h['kind'] == 'space' or r['zone'] in ('arcade', 'terrace')
        key = 'exterior' if outside else 'test_' + h['id']
        space = spaces.setdefault(key, dict(things=[]))
        if outside:
            space['box'] = [0, 0, 1, 1]  # schema probe only
        space['things'].append(dict(id=r['id'], asset=r['asset'], owner=h['operator'],
                                    why=r['why'], fills='test_'+r['id'], users=['front']))
    doc = dict(schema=1, place='tsonac', scope='schema probe only', assets=f['assets'], spaces=spaces)
    # The adapter checks supported fields against the game-side to_thing function.
    # Here emulate only the projection, with no game imports or record selection.
    solver = SimpleNamespace(RELATIONS=SOLVER_KEYS,
                            to_thing=lambda d: {k:d[k] for k in ('id','base','fills','users')})
    runpy.run_path(str(TOOLS / 'finish_items.py'))['validate'](doc, 'tsonac', solver)
    return doc


def check(p, f, district, game=None):
    require(p['place'] == 'tsonac' and p['law'] == 'native' and p['jail'] is False, 'law')
    hosts = {x['id']:x for x in p['hosts']}
    require(len(hosts) == len(p['hosts']), 'duplicate host')
    for kind in ('space', 'plot'):
        ids = {h['id'] for h in hosts.values() if h['kind'] == kind}
        require(ids == set(district[kind+'s']), f'reconcile {kind} {ids ^ set(district[kind+"s"])}')
    for h in hosts.values():
        require(h['kind'] in ('space','plot') and all(h[k] for k in
                ('operator','occupants','fixed','test','access','studies')),h['id'])
        require('title' in h and 'crime_owner' in h, 'explicit rights')
        if h.get('parent'):
            require(h['parent'] in hosts and not hosts[h['parent']].get('parent'), 'subordinate host')
    require(Counter(a['host'] for a in f['additional_surveys']) == Counter(hosts.keys()), 'survey coverage')
    require({i['id'] for i in p['promises']} == {f'p{i:02}' for i in range(1,33)}
            and len(p['promises']) == 32, 'promise IDs')
    for r in p['promises'] + p['stages']:
        require(r['hosts'] and set(r['hosts']) <= hosts.keys(), 'unregistered target')
    require(len(p['services']) == 19, 'service count')
    for i,s in enumerate(p['services']):
        require((s['seq'], s['give_kind_id'],s['count'],s['host']) == (i,KINDS[i],1,SERVICE_HOSTS[i]),
                f'service {i}')
        require(s['zone'] and s['actor'] and s['verify'], 'service fields')
    require({(r['host'],r['peer'],r['mode'],r['fare'],r['hours']) for r in p['routes']} ==
            {('Quay','thorn','boat',15,1), ('RootLanding','helstrom','rootworm',25,1)}, 'travel')
    b = p['faction_banner']
    require((b['host'], b['operator'], b['socket'], b['count'], b['edid'], b['key'], b['bind']) ==
            ('TreeMindersHall','The Sisei-Xul','entry',1,'ArgoniaBannerSiseiXul',
             'ArgoniaOwn.esp:00D015',False) and hosts[b['host']]['operator']==b['operator'], 'banner')
    signs = {'Xanmeer': ['XanmeerBanner01']*2, 'TreeMindersHall':['ArgoniaSignDiscSpells'],
             'Forge':['ArgoniaSignDiscSmith'], 'HuntersHouse':['00GV_Banner01'],
             'SapSeller':['ArgoniaSignDiscSap', 'pending-reed-sap'],
             'LowerMarket':['ALPAClutterFlagLine01', 'ArgoniaSignDiscTrader'],
             'QuayHouse':['ArgoniaSignDiscLodge'], 'CarversYard':['ArgoniaSignDiscTrader'],
             'ThornCauseway':['00GV_ArgonianTotem01'], 'WestWay':['00GV_ArgonianTotem01']}
    require(all(type(s['count']) is int and s['count'] in (1,2) for s in p['signs']), 'sign count')
    require(Counter((s['host'],s['mark']) for s in p['signs'] for _ in range(s['count'])) ==
            Counter((h,m) for h,marks in signs.items() for m in marks), 'sign policy')
    require(Counter(x['source'] for x in p['stages']) ==
            Counter(['MN07','Sisei-Xul 4','Sisei-Xul 6','Communion','Cardruhn 6',
                     'Cardruhn ending','Chainbreakers 6']), 'stage coverage')
    require(p['resident_exclusions']==['toh-reel-ka','xeech-leel'] and
            p['branch_members']==['Akeeta-Sul','Gam-Meesh'] and p['talkers_required']==6, 'runner')
    require(len(p['routes'])==2,'travel count')
    require(Counter((v['role'],v['supplier'],v['stock']) for v in p['vegetation']) ==
            Counter([('sleeping-hist','integration','owned'),('general-flora','integration','owned'),
                     ('fitted-growth','kit','conditional')]), 'plant scope')
    require(len({r['id'] for r in f['requests']}) == len(f['requests']), 'duplicate fixture')
    require(Counter((i,r['asset'],r['host']) for r in f['requests'] for i in r['seq']) ==
            Counter((i,k,SERVICE_HOSTS[i]) for i,k in NATIVE.items()), 'native functions')
    for alias, keyword in KEYWORDS.items():
        require(f['assets'][alias]['keyword'] == keyword,'craft keyword')
    require([r['seq'] for r in f['requests'] if r['id']=='rent'] == [[14]], 'rent')
    require(all(r['host'] in hosts and r['zone'] and r['why'] and r['asset'] in f['assets']
                for r in f['requests']), 'request fields')
    require({'QuayHouse','TreeMindersHall','ElderWest','ElderEast','MasonWest','MasonEast',
             'GamMeeshHouse','HuntersHouse','SapSeller','CaravanHouse','QuarryHouse',
             'QuarryBunks','CarversHomes','MarketHomes','DreamLodgings'} <=
            {r['host'] for r in f['requests'] if r['asset']=='bed' and not r['seq']}, 'resident sleep')
    require(all(x['status']=='open' for x in p['services']+p['promises']), 'requirements only')
    dry_request(p, f)
    if game is not None:
        now, recorded = metadata(game.resolve()), load('source-check.json')
        require(now == recorded, 'review drift '+str([k for k in now if now[k]!=recorded.get(k)]))
    return dict(hosts=len(hosts), services=len(p['services']), promises=len(p['promises']),
                requests=len(f['requests']), game_checked=bool(game), measured=0, bound=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path)
    args = parser.parse_args()
    print(json.dumps(check(load('programme.json'),load('furnishing.json'),
                           load('../blocks/district.json'),args.game)))

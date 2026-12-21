"""Check the Thorn ownership draft. Pass the path to a game checkout to check source drift."""
from pathlib import Path
from collections import Counter
from argparse import ArgumentParser
import ast
import json

HERE = Path(__file__).resolve().parent
CITY, FORT = 'thorn', 'fort-thornmoth'
MARKS = {'MothCaptain': ('archwardens', 'The Archwardens'),
         'WatchYard': ('archwardens', 'The Archwardens'),
         'CardruhnStall': ('house-cardruhn', 'House Cardruhn')}


def draft_ids():
    # Read the authored parcel keys without triggering a build or importing geometry.
    tree = ast.parse((HERE.parent / 'blocks/blueprint.py').read_text())
    runs, = [ast.literal_eval(n.value) for n in tree.body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'RUNS'
                                                for t in n.targets)]
    for *_, ids in runs:
        for key in ids:
            yield CITY, key
    for key in ('MothArms', 'MothCaptain', 'MothBarracks', 'MothBond'):
        yield FORT, key


def check(data, game=None):
    sites = data['sites']
    records = {r['id']: r for r in data['records']}
    assert len(records) == len(data['records']), 'duplicate authority ID'
    assert Counter(draft_ids()) == Counter((r['site'], r['id']) for r in records.values()
                                           if r['kind'] == 'building'), 'reconcile building list'
    services = Counter((r['site'], s['seq']) for r in records.values() for s in r['services'])
    assert services == Counter((site, i) for site, size in ((CITY, 21), (FORT, 6))
                               for i in range(size)), 'missing or duplicate service'
    assert records['Fields']['services'][0]['count'] == 6
    assert Counter(b['target'] for b in data['banners']) == Counter(list(MARKS))
    for b in data['banners']:
        r = records[b['target']]
        assert r['site'] == b['site'] and r['operator'] == b['made_for']
        assert MARKS[b['target']] == (b['id'], b['made_for']) and b['condition']
    if game:
        def table(key):
            path = game / f'newworld/story/data/db/{key}.jsonl'
            return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]

        live = {(r['place_id'], r['seq']): (r['give_kind_id'], r['count'])
                for r in table('place_give') if r['place_id'] in sites}
        assert live == {(r['site'], s['seq']): (s['give_kind_id'], s['count'])
                        for r in records.values() for s in r['services']}, 'service changes'
        holders = {r['id']: r['held_by'] for r in table('place') if r['id'] in sites}
        laws = {r['place_id']: r['law_id'] for r in table('place_law')}
        for key, site in sites.items():
            assert (holders[key], laws[key]) == (site['held_by'], site['law'])
        for name in ('place_influence', 'place_state', 'household', 'person'):
            assert not any(r.get('place_id') in sites for r in table(name)), f'reconcile new {name}'
        art = json.loads((game / 'newworld/sources/art/faction-banners.json').read_text())
        for b in data['banners']:
            source, = [v for v in art['pieces'] if v['id'] == b['id']]
            assert all(b[k] == source[k] for k in ('edid', 'key', 'shown_name', 'made_for'))
            assert b['site'] in source['where']
    print(f"{sum(1 for _ in draft_ids())} buildings, {len(services)} services, "
          f"{len(data['banners'])} conditional marks. Game source comparison: {bool(game)}")


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('game', nargs='?', type=Path)
    check(json.loads((HERE / 'assignments.json').read_text()), p.parse_args().game)

"""Tsonac routing and read-only inspection of registered workshop batches.

No geometry selection, room generation, native form lookup or studio edits.
"""
import argparse
from collections import defaultdict
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
CITY, ROOT = HERE.parents[1], HERE.parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
import finish_items as items
from finish_items import require
from check_container_stock import form, unique


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def read(path):
    return json.loads(Path(path).read_text())


authority = module('tsonac_schedule', CITY / 'authority/check.py')
PROGRAMME = authority.load('programme.json')
FURNISHING = authority.load('furnishing.json')
REQUESTS = {r['id']: r for r in FURNISHING['requests']}
# Only review targets. These use the local fixed briefs as reserve names.
TOPS = {
    'ElderEast': ('writing ledge',),
    'MasonEast': ('facing counter', 'survey surface'),
    'SapSeller': ('lit counter',),
    'QuayHouse': ('service counter',),
    'CaravanHouse': ('ledger desk',),
    'Forge': ('cold sales ledge',),
}


def survey():
    district = read(CITY / 'blocks/district.json')
    scope = authority.check(PROGRAMME, FURNISHING, district)
    hosts = {h['id']: h for h in PROGRAMME['hosts']}
    groups = defaultdict(list)
    for key, row in REQUESTS.items():
        spec = FURNISHING['assets'][row['asset']]
        groups[spec['type'] + '/' + spec['use']].append(key)
    require(set(groups) == {'CONT/open', 'ACTI/activate', 'FURN/craft', 'FURN/sit', 'FURN/sleep'},
            'review new use families')
    require(groups['CONT/open'] == ['crew-chest'], 'review expanded container obligations')
    fixed = []
    for host, roles in TOPS.items():
        for role in roles:
            require(role in hosts[host]['fixed'].lower(), 'recheck fixed brief ' + host)
            fixed.append(dict(host=host, role=role, studies=hosts[host]['studies'],
                              fixture=None, room=None, pose=None, ownerForm=None, actualForm=None))
    forge = read(HERE.parent / 'forge/trial/report.json')
    pilot = forge['provisional']
    require(not pilot['bound'] and not pilot['measured'] and pilot['request'] == 'forge-and-anvil'
            and pilot['asset'] == FURNISHING['assets']['forge'], 'review new station evidence')
    point = next(r for r in forge['sockets'] if r[0] == 'forge')[1:]
    require(point == pilot['slots']['station']['position'], 'changed station socket')
    lamp = read(HERE.parent / 'stock-audit/inventory.json')['probes']['WallLamp']
    require([r[0] for r in lamp['sockets']] == ['wall', 'light'], 'lamp contract changed')
    covered = {n for row in REQUESTS.values() for n in row['seq']}
    interior = [k for kind in ('CONT/open','FURN/sit','FURN/sleep') for k in groups[kind]
                if hosts[REQUESTS[k]['host']]['kind'] == 'plot']
    separate = [k for k in REQUESTS if k not in interior]
    return dict(place='tsonac', scope=scope, registration=read(CITY / 'plan.json')['worldRegistration'],
                authority=items.digest([PROGRAMME, FURNISHING]), eligibleSupports=fixed,
                nativeRequests=groups,
                interiorUseAuditCandidates=interior,
                separateUseReview=separate,
                servicesOutsidePlacement=[
                    dict(seq=s['seq'], host=s['host'], function=s['give_kind_id'])
                    for s in PROGRAMME['services'] if s['seq'] not in covered],
                container=dict(host='QuarryHouse', request='crew-chest', sourceBase=None,
                               owner=None, lock=None, inventory=None, stockCopy=None),
                futureLooseSurvey=[r['host'] for r in FURNISHING['additional_surveys']],
                fixtureTrials=dict(forge=dict(localMetresYaw=point, floorOnly=True,
                    reservedFor=pilot['request'], roomPose=None),
                    light=dict(stock='WallLamp', localMillimetresYaw=lamp['sockets'][1][1:],
                               emitter=None, roomPose=None)),
                vegetation=PROGRAMME['vegetation'], signs=PROGRAMME['signs'],
                factionBanner=PROGRAMME['faction_banner'], approvedItemPoses=0)


def native(doc, register, layout):
    """Check a declared batch against a separately reviewed, whole-space register."""
    items.validate(doc, 'tsonac', layout)
    require(set(register) == set(doc['spaces']), 'incomplete registered batch')
    seen = set()
    for room, batch in doc['spaces'].items():
        required = register[room]
        require(required and set(required) == {t['id'] for t in batch['things']},
                room + ' incomplete room')
        for t in batch['things']:
            key = t['id']
            require(key in REQUESTS and key not in seen, 'invalid or repeated native request ' + key)
            seen.add(key)
            req, record = REQUESTS[key], required[key]
            asset = req['asset']
            require(record['host'] == req['host'] and t['asset'] == asset and
                    doc['assets'][asset] == FURNISHING['assets'][asset], key + ' changed function')
            require(t['owner'] == record['owner'] and t.get('users') == record['users'] and
                    bool(t['users']), key + ' custody or use mismatch')
            require(t.get('fills') and t['fills'] == record['role'] and
                    t['fills'] not in TOPS.get(req['host'], ()), key + ' wrong reserve')
    require(set(doc['assets']) == {REQUESTS[k]['asset'] for k in seen}, 'unused native alias')
    return sorted(seen)


def fixed(room_dir, bundle, surfaces, layout):
    """Compile all selected tops in one room. The game must verify the live import."""
    request, handoffs = bundle['request'], bundle['handoffs']
    require(request['place'] == 'tsonac' and request['room'] != 'exterior', 'expected Tsonac room')
    require(set(handoffs) == set(bundle['register']), 'missing fixed allocation')
    for key, fixture in handoffs.items():
        record = bundle['register'][key]
        role = record['role']
        require(record['room'] == request['room'] and role in TOPS.get(record['host'], ()),
                key + ' unapproved support role')
        require(fixture['id'] == key and key not in REQUESTS and
                fixture['purpose'] == role and fixture['additionalUseConfirmed'] is True and
                [r['role'] for r in fixture['fulfills']] == [role], key + ' trial or wrong reserve')
        require(fixture['pose'] == record['pose'] and fixture['user'] == record['user']
                and fixture['sourceAtlas'] == record['sourceAtlas'], key + ' changed pose or origin')
    proofs = surfaces.inspect_batch(room_dir, request, handoffs, bundle['readback'])
    manifest, audit = surfaces.compile_batch(proofs, request, bundle['locks'])
    items.validate(manifest, 'tsonac', layout)
    for group in request['supports']:
        for thing in group['things']:
            require(thing['id'] not in REQUESTS, 'native id reused as a loose object')
    if 'solved' in bundle:
        surfaces.check_batch(proofs, audit, bundle['solved'])
    return manifest, audit


def check_stock(bundle, layout):
    """Follow the native crew chest through one active REFR into its stock copy."""
    doc, review, plan = (bundle[k] for k in ('manifest', 'review', 'plan'))
    key = 'crew-chest'
    require(key in native(doc, bundle['register'], layout), 'missing crew chest')
    require(review['place'] == plan['place_id'] == 'tsonac' and review['source'] == items.digest(doc),
            'stale or foreign receipt')
    room = next(k for k, r in bundle['register'].items() if key in r)
    batch = unique(review['spaces'], 'space', room)
    request = unique(doc['spaces'][room]['things'], 'id', key)
    rid = layout.ref_id(room+'#kit-tsonac-'+room, key)
    target = unique(batch['bindings'], 'id', key)
    require(target == dict(request, ref=rid) and unique(batch['bindings'], 'ref', rid) is target,
            'changed stable binding')
    source = form(review['assets'][request['asset']]['base'])
    obligation = bundle['obligation']
    require(source == form(obligation['source']) and request['owner'] == obligation['owner'],
            'unreviewed donor or custody')
    ref = unique(plan['refs'], 'id', rid)
    require(ref['space'] == room and ref['kind'] == 'container' and not ref.get('src')
            and not ref.get('removed') and not ref.get('disabled') and not ref.get('enable_parent')
            and 'initially_disabled' not in (ref.get('flags') or []), 'inactive or wrong reference')
    require(ref.get('owner') == form(obligation['ownerForm']) and ref.get('lock') == obligation['lock'],
            'wrong owner form or lock')
    fk, base = form(ref['fk']), form(ref['base'])
    for field, expected in [('fk', fk), ('base', base)]:
        require(sum(str(r.get(field, '')).lower() == expected.lower() for r in plan['refs']) == 1,
                'shared stock reference or base')
    copies = plan['stock']['containers']
    copy = unique(copies, 'ref', fk)
    require(unique(copies, 'fk', base) is copy and copy['row'] is True and
            ref['stock_base_from'] == copy['from'] == source and
            len({k.lower() for k in (source, fk, base)}) == 3, 'wrong stock chain')

    def inventory(rows):
        require(isinstance(rows, list), 'unresolved inventory')
        result = {}
        for row in rows:
            name, count = form(row['item']).lower(), row['count']
            require(name not in result and type(count) is int and count > 0, 'duplicate or invalid stock')
            result[name] = count
        return result

    require(inventory(obligation['items']) == inventory(copy['items']), 'changed stock')
    return rid


def usable(case, layout, checks):
    """Reconcile a kit_usable report with its own room's approved policy and stable IDs."""
    doc, room, policy = case['manifest'], case['room'], case['policy']
    native(doc, case['register'], layout)
    report, review, plan = case['report'], case['review'], case['plan']
    require(room == report['room'] and room != 'exterior' and
            plan['place_id'] == review['place'] == 'tsonac' and review['source'] == items.digest(doc),
            'foreign or stale native audit')
    require(review['status'] == 'geometry only, review before use', 'unknown placement receipt')
    fixtures = {t['id']:t for t in doc['spaces'][room]['things']
                if doc['assets'][t['asset']]['type'] in ('CONT','FURN')}
    require(fixtures and set(fixtures) == set(policy) == set(report['fixtures']), 'incomplete native policy')
    require(set(fixtures) <= set(survey()['interiorUseAuditCandidates']), 'separate use review required')
    batch = unique(review['spaces'], 'space', room)
    for key, t in fixtures.items():
        spec = doc['assets'][t['asset']]
        approved, actual = policy[key], report['fixtures'][key]
        rid = layout.ref_id(room+'#kit-tsonac-'+room, key)
        require(unique(batch['bindings'], 'id', key) == dict(t,ref=rid), 'wrong staged binding')
        ref = unique(plan['refs'], 'id', rid)
        donor = checks.form(review['assets'][t['asset']]['base'])
        expected_kind = 'container' if spec['type'] == 'CONT' else 'furniture'
        require(checks.active(ref) and ref['kind'] == expected_kind and not ref.get('src') and
                ref['space'] == room and actual['ref'] == rid and
                actual['placedForm'] == checks.form(ref['fk']) and actual['donor'] == donor and
                actual['ownerForm'] == checks.form(approved['ownerForm']) == ref['owner'] and
                type(approved['persistent']) is bool and actual['persistent'] is approved['persistent']
                and bool(ref.get('persistent')) is approved['persistent'], 'native reference changed')
        require(actual['screen'] == 'clear' and all(actual[k] == 'outstanding'
                for k in ('nativeRefReadback','fullMotion','runtime')), 'unexpected audit scope')
        if spec['type'] == 'CONT':
            content = approved['contents']
            require(isinstance(content, dict) and approved['reset'] == actual['reset'] == 'never'
                    and approved['front'] == t['front'] and approved['motion'] == 'lid'
                    and actual['nativeBaseRead'] is True and actual['stockBase'] == ref['base']
                    and actual['contents'] == content and actual['lock'] == checks.lock(approved['lock']),
                    'stock policy differs from native receipt')
            check_stock(dict(case, obligation=dict(owner=t['owner'], source=donor,
                        ownerForm=approved['ownerForm'], lock=ref.get('lock'),
                        items=[dict(item=k,count=n) for k,n in content.items()])), layout)
            require(checks.lock(ref.get('lock')) == actual['lock'], 'wrong stock lock')
        else:
            require(spec['use'] in ('sleep','sit') and actual['enabledMarkerFlags'] == 'unverified'
                    and actual['markers'] == approved['markers'] and ref['base'] == donor and
                    len(set(actual['markers'])) == len(actual['markers']) == spec['places']
                    and all(type(i) is int and i >= 0 for i in actual['markers']), 'wrong use or markers')
    return sorted(fixtures)


def game_modules(game):
    folder = Path(game) / 'tools/places'
    return (module('layout', folder/'layout.py'), module('kit_surfaces', folder/'kit_surfaces.py'),
            module('kit_usable', folder/'kit_usable.py'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path)
    parser.add_argument('--batch', type=Path)
    args = parser.parse_args()
    report = survey()
    if not args.batch:
        require(read(HERE/'routing.json') == report, 'review the changed schedule or trials')
        print('Survey only', report['scope'])
        return
    if not args.game:
        parser.error('--batch requires the game checkout with kit_surfaces')
    case = read(args.batch)
    layout, surfaces, checks = game_modules(args.game)
    if case['kind'] == 'fixed':
        manifest, _ = fixed(args.batch.parent / case['roomDir'], case, surfaces, layout)
        print('Checked support relations', len(manifest['spaces'][case['request']['room']]['things']))
    elif case['kind'] == 'native':
        print('Checked native requests', len(native(case['manifest'], case['register'], layout)))
    elif case['kind'] == 'usable':
        print('Matched native audit records', len(usable(case, layout, checks)))
    elif case['kind'] == 'stock':
        check_stock(case, layout)
        print('Checked stock chain')
    else:
        raise ValueError('Unknown handoff')
    print('Read only. Live scene, winning records and runtime checks remain separate.')


if __name__ == '__main__':
    main()

"""Run from a checkout. Only --record writes, and only to inventory.json."""
import argparse
import json
import os
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
CITY, ROOT = HERE.parents[1], HERE.parents[3]
sys.path[:0] = [str(ROOT / d) for d in (
    'kits/core', 'kits/materials', 'kits/blackwood', 'kits/thornmarsh',
    'targets/skyrim-se', 'review')]
os.environ.update(CITY_SITE=str(ROOT / 'cities/gideon'), KEEP_BURIED='1')
from fabric import Fabric
import clearance
import cranelift, dres_bay, fittings, graincourt, homestead, lining
import shopfloor, smithy, thorn_rooms, tsonac_bay, twyllbek

META = json.loads((ROOT / 'kits/materials/scales.json').read_text())
PLAN = smithy.plan['Smithy']
W, D, _ = smithy.dimensions(PLAN)
FX, FY = PLAN['flue']
# Fixed seeds. Some are registered keys, others isolate part of a larger assembly.
SAMPLES = {
    'Market': (tsonac_bay.porch,),
    'Jaw': (tsonac_bay.mask,),
    'OldArc4': (twyllbek.remnant, 4, 0),
    'OldNiche': (graincourt.burned_arch,),
    'Lancet': (dres_bay._lancet, 0, .92, .577, 1.914, .72, .111),
    'Vault': (lining.barrel, 0, 2.1, 1.1, 1., .23, .52, ['ivory'] * 12),
    'Door': (thorn_rooms.dres_reveal, 'D'),
    'Window': (thorn_rooms.dres_reveal, 'W'),
    'Arm': (fittings.blade_arm,),
    'WallLamp': (fittings.lamp,),
    'QuenchHood': (graincourt.forge_back,),
    'Fireback': (smithy.hood, FY - (2.7 - D), -FX - W + 1.148),
    'Tools': (smithy.hook_rail, -.9, .9, 0),
    'HideRail': (graincourt.rack,),
    'Sales': (homestead.counter, [(0, 1.6, 1.)], False),
    'Kitchen': (shopfloor.hearth,),
    'Oven': (homestead.hearth, .42, 0, 1, True),
    'Cargo': (cranelift.plinth,),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def mm(x):
    return np.rint(np.asarray(x, dtype=float) * 1000).astype(int).tolist()


def probe(name, f, xyz):
    """Through prisms and a provisional appliance. Move each until the visible stock is hit."""
    if name == 'Market':
        p, shift, size = [0, 1.2, 0], [.3, 0, 0], [3.2, 2.4, 2.7]
    elif name == 'Door':
        p, shift, size = [0, .16, 0], [.15, 0, 0], [1.5, .7, 2.3]
    else:
        p = next(s[1:4] for s in f.sockets if s[0] == 'forge')
        size = next(r['extent'] for r in smithy.reserves(PLAN) if r['role'] == 'Forge')
        shift = [0, .223, 0]
    require(all(np.allclose(np.reshape(h[6:], (3, 3)), np.eye(3)) for h in f.hulls),
            name + ' needs oriented hull test')
    def contacts(pos):
        box = dict(position=[*pos, 0], extent=size)
        centre, r, _ = clearance.box(box)
        mask = clearance.triangles(xyz.reshape(-1, 3, 3) - centre, r - clearance.EPS)
        hits = sum(clearance.pair(box, dict(position=[h[0], h[1], h[2]-h[5]/2, 0],
                                            extent=h[3:6])) > clearance.EPS for h in f.hulls)
        return dict(faces=int(mask.sum()), boxes=hits)
    centred, shifted = contacts(p), contacts(np.add(p, shift))
    require(not any(centred.values()) and shifted['faces'] > 0, name + ' prism response')
    return dict(base=mm(p), size=mm(size), centred=centred, shift=mm(shift), shifted=shifted)


def measure(name, fn, *args):
    record = {'source': fn.__module__ + '.' + fn.__name__}
    for lod, label in enumerate(('near', 'mid')):
        f = Fabric(name, lod=lod, profile='game')
        fn(f, *args)
        groups = f.pack(META, detail='assembly')
        require(groups and all(len(v) and len(v) % 3 == 0 and v.shape[1] == 8
                               and np.isfinite(v).all() for v in groups.values()), name)
        xyz = np.vstack(list(groups.values()))[:, :3].astype(float)
        lo, hi = xyz.min(0), xyz.max(0)
        require((hi > lo).all(), name + ' empty axis')
        record[label] = dict(size=mm(hi - lo), low=mm(lo), tris=len(xyz) // 3, materials=len(groups))
        if name in ('Market', 'Door', 'QuenchHood'):
            record[label]['probe'] = probe(name, f, xyz)
        if not lod:
            hulls, sockets = f.hulls, f.sockets
            require(all(len(b) == 15 and min(b[3:6]) > 0 and np.isfinite(b).all()
                        for b in hulls), name + ' invalid collision box')
            record['boxes'] = len(hulls)
            if sockets:
                record['sockets'] = [[key, *mm(p[:3]), round(p[3], 6)] for key, *p in sockets]
        else:
            require(f.hulls == hulls and f.sockets == sockets, name + ' switched attachment or collision')
    return record


def commission(stock):
    programme, furnishing = [json.loads((CITY / 'authority' / (key + '.json')).read_text())
                             for key in ('programme', 'furnishing')]
    hosts = {h['id'] for h in programme['hosts']}
    p19 = next(p for p in programme['promises'] if p['id'] == 'p19')
    require(p19['hosts'] == ['Xanmeer'] and all(k in p19['intent'] for k in ('Ayleid', 'Velothi')),
            'heritage allocation changed')
    banner = programme['faction_banner']
    require(banner['host'] == 'TreeMindersHall' and not banner['bind'], 'recheck hall mount')
    arm = stock['Arm']
    bolts = [s[1:4] for s in arm['sockets'] if s[0] == 'through-bolt']
    require(len(bolts) == 4 and all(y == 0 for x, y, z in bolts), 'arm anchorage changed')
    signs = {s['host']: s['mark'] for s in programme['signs']
             if s['mark'].startswith('ArgoniaSignDisc') and s['count'] == 1}
    require(len(signs) == 6 and signs.keys() <= hosts, 'disc commission changed')
    repeats = {lod: len(signs) * arm[lod]['tris'] for lod in ('near', 'mid')}
    service = {s['seq']: s for s in programme['services']}
    craft = {}
    for req in furnishing['requests']:
        if furnishing['assets'][req['asset']]['use'] != 'craft':
            continue
        require(req['host'] in hosts and all(service[i]['host'] == req['host']
                and service[i]['binding'] == req['asset'] for i in req['seq']), req['id'])
        craft[req['id']] = [req['host'], req['asset'], req['seq']]
    require(len(craft) == 8 and sorted(i for _, _, ids in craft.values() for i in ids)
            == [3, 4, 5, 6, 7, 9, 15], 'redo craft survey')
    estimates = {r['role']: mm(r['extent']) for r in smithy.reserves(PLAN)
                 if r['role'] in ('Forge', 'Wheel', 'Armour') and 'provisional' in r['fit']}
    require(len(estimates) == 3, 'recheck Gideon assumptions')
    return dict(disc_hosts=signs, six_arms_only_tris=repeats, craft_requests=craft,
                provisional_gideon_extents_mm=estimates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', action='store_true', help='refresh measured inventory')
    args = parser.parse_args()
    stock = {key: measure(key, *spec) for key, spec in SAMPLES.items()}
    result = dict(units='XYZ mm, socket yaw radians', cost='game assembly, buried faces retained',
                  **commission(stock), probes=stock)
    path = HERE / 'inventory.json'
    if args.record:
        # One line per sample for reviewable changes.
        rows = [json.dumps(k) + ': ' + json.dumps(v) for k, v in result.items() if k != 'probes']
        rows.append('"probes": {\n    ' + ',\n    '.join(
            json.dumps(k) + ': ' + json.dumps(v) for k, v in stock.items()) + '\n  }')
        path.write_text('{\n  ' + ',\n  '.join(rows) + '\n}\n')
    readme = (HERE / 'README.md').read_text()
    for name, entry in stock.items():
        size = ' × '.join(map(str, entry['near']['size']))
        costs = f"{entry['near']['tris']} / {entry['mid']['tris']}"
        require(f'| {name} | {size} | {costs} |' in readme, name + ' table needs updating')
    saved = json.loads(path.read_text())
    require(saved == result, 'source or schedule changed, review the inventory before re-recording')
    print(f'{len(stock)} components × two cuts, matching boxes and sockets, 3 prism pairs per cut, 6 sign hosts, 8 craft requests')


if __name__ == '__main__':
    main()

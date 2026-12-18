"""Offline planning costs from a site_export transfer, per independent space.

    python tools/site_costs.py Trial site --data /path/to/Data > costs.json

Read the original atlas metadata to split texture paths by level. Use pack
hashes and the production reader separately for delivery verification.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
import re

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/materials'))
import finish
from sse_readback import texture


def costs(report, source, data=None):
    index = {}
    shapes = {}
    assets = {}
    def measure(refs, level):
        count = Counter(r['mesh'] + ('_lod_0' if level else '') for r in refs)
        missing = {stem: n for stem, n in count.items() if stem not in shapes}
        if missing and not level:
            raise ValueError('Missing near stock')
        active = {k: shapes[k] for k in count if k not in missing}
        def placed(key):
            return sum(m[key]*count[k] for k, m in active.items())
        paths = set().union(*(assets[k] for k in active))
        if data:
            for path in sorted(paths):
                if path not in index:
                    index[path] = texture(data/path)['mipBytes']
        def peak(key):
            return sorted(((m[key]*count[k], m['piece'], count[k]) for k,m in active.items()),
                          reverse=True)[:4]
        return dict(placements=sum(count.values()), missing=missing, uniqueModels=len(active),
                    modelBytes=sum(m['bytes'] for m in active.values()),
                    placedShapes=placed('shapes'), triangles=placed('triangles'),
                    collisionTriangles=placed('collisionTriangles'), texturePaths=len(paths),
                    fullMipBytes=sum(sum(index[p]) for p in paths) if data else None,
                    afterTopMipBytes=sum(sum(index[p][1:]) for p in paths) if data else None,
                    largestShapeTotals=peak('shapes'), largestTriangleTotals=peak('triangles'))
    def levels(rows):
        def textures(suffix):
            return set().union(*(assets.get(r['mesh']+suffix, ()) for r in rows))
        a, b = textures(''), textures('_lod_0')
        return dict(near=measure(rows, 0), distant=measure(rows, 1),
                    distantOnlyPaths=sorted(b-a), nearOnlyPaths=sorted(a-b))
    site = json.loads((source/'survey/site.json').read_bytes())
    if site['sourceSHA256'] != report['sourceSHA256']:
        raise ValueError('Site plan differs from transfer')
    for key in ('fabrication', 'finishes'):
        if key in report and report[key] != site.get(key, {}):
            raise ValueError('Site '+key+' differs from transfer')
    hashes = {}
    scopes = {}
    pivots = defaultdict(list)
    for group in report['cells']:
        shell = group['shell']
        if shell is not None and not re.fullmatch('[A-Za-z0-9_-]+', shell):
            raise ValueError('Unsafe room name')
        root = source if not shell else source/'rooms'/shell
        payload = (root/'atlas/city.json').read_bytes()
        hashes[shell or 'exterior'] = sha256(payload).hexdigest()
        if not shell and hashes['exterior'] != site['geometrySHA256']['city.json']:
            raise ValueError('Atlas placement or stock metadata changed')
        if shell and json.loads((root/'room.json').read_bytes())['revision'] != group['revision']:
            raise ValueError('Room revision changed')
        pieces = json.loads(payload)['pieces']
        bundle = set()
        for name, model in group['models'].items():
            if name in shapes:
                raise ValueError('Duplicate model name across spaces')
            # A packed exterior lists the material spans of each merged mesh itself.
            spans = model.get('spans') or pieces[model['piece']][str(model['lod'])]
            if (sum(n//3 for _, _, n in spans) != model['triangles'] or
                sum((n+59999)//60000 for _, _, n in spans) != model['shapes']):
                raise ValueError('Different packed geometry '+name)
            if any(not re.fullmatch('[A-Za-z0-9_-]+', m) for m, _, _ in spans):
                raise ValueError('Unsafe material key')
            assets[name] = {'textures/Argonia/Gideon/'+finish.substrate(m)+suffix
                            for m, _, _ in spans for suffix in ('.dds', '_n.dds')}
            shapes[name] = model
            bundle.update(assets[name])
        if bundle != set(group['textures']):
            raise ValueError('Material set changed')
        for ref in group['refs']:
            if ref['mesh'] not in group['models']:
                raise ValueError('Missing near stock '+ref['mesh'])
        scopes[shell or 'exterior'] = levels(group['refs'])
        if not shell:
            for ref in group['refs']:
                pivots[tuple(ref['cell'])].append(ref)
    return dict(namespace=report['namespace'], atlasIndices=hashes, groups=scopes,
                fabrication=report.get('fabrication'), finishes=report.get('finishes'),
                exteriorCells=[dict(cell=xy, **levels(pivots[xy])) for xy in sorted(pivots)],
                allUniqueTextures=len(set().union(*assets.values())),
                unionFullMipBytes=sum(map(sum,index.values())) if data else None,
                notes=['Exterior cell rows use origin ownership. A cell excludes overlapping neighbours.',
                       'Each space and each model level is independent. No frustum, shadows or light state.',
                       'Largest totals list placed cost, piece, copies. Shared textures overlap.',
                       'Texture sizes use the supplied DDS headers only. Residency and frame times unknown.'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('transfer', type=Path)
    parser.add_argument('site', type=Path)
    parser.add_argument('--data', type=Path)
    opts = parser.parse_args()
    report = json.loads((opts.transfer/'transfer.json').read_bytes())
    print(json.dumps(costs(report, opts.site, opts.data), indent=2))

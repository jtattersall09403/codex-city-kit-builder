"""Pack and read back the folded trial using real fixtures, in a disposable site.

Run from the workshop checkout with the same environment as corner_cost.py.
Stdout holds the receipt. No project data is installed.
"""
from collections import Counter
from contextlib import chdir, redirect_stdout
from pathlib import Path
import json
import os
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
import corner_cost
import merchant_corner as street
import export
import pack
import packcheck
import roomkit
import site_export
import sse_readback


def write_nifs(folder):
    # packcheck and sse_readback use the stock library folder for the
    # temporary meshes. Reservation identities use the Thorn namespace.
    env = dict(os.environ, MESH_OUT=str(pack.mesh_folder('gideon')))
    subprocess.run([sys.executable, export.__file__, '--namespace', 'thorn'],
                   cwd=folder, env=env, stdout=sys.stderr, check=True)


def inspect(site, lights, expected, collision):
    """Check every emitted shape, including singletons and cut paving."""
    _, positions = sse_readback.lamps([dict(id=i, pos=r['position'], radius=r['radiusUnits'])
                                       for i,r in enumerate(lights)])
    result = {}
    for tier, suffix in [('near',''), ('distant','_lod_0')]:
        counts = Counter()
        reach = {k: Counter() for k in ('sphere','box','vertex')}
        warnings = []
        for row, ref in site.refs.items():
            path = site.root/(ref['mesh']+suffix+'.nif')
            parts, tris, _ = packcheck.decode(path)
            counts['collision'] += len(tris)
            counts['triangles'] += sum(len(p)//3 for p in parts.values())
            local = sse_readback.local_lights(positions, ref)
            for shape in sse_readback.shapes(path.read_bytes()):
                counts['shapes'] += 1
                hits = dict(zip(reach, sse_readback.overlap(shape, *local), strict=True))
                for method, indices in hits.items():
                    reach[method][len(indices)] += 1
                if any(len(indices)>4 for indices in hits.values()):
                    warnings.append(dict(row=row, mesh=ref['mesh'], shape=shape['index'],
                                         material=shape['mat'], lights={k:list(map(int,v)) for k,v in hits.items()}))
        if (counts['shapes'] != expected[tier+'Shapes'] or
                counts['triangles'] != expected[tier+'Triangles'] or
                counts['collision'] != (collision if not suffix else 0)):
            raise ValueError(('Unexpected decoded counts', tier, counts))
        result[tier] = dict(counts, lightHistograms=reach,
                            overFour={k:sum(c for n,c in v.items() if n>4) for k,v in reach.items()},
                            warnings=warnings)
    return result


def verify_hosts(site, packed, lights):
    """Reconcile each point with a persisted, independent packed socket."""
    groups = roomkit.read(packed.path/'survey/groups.json')
    index = {g[0]:j for j,g in enumerate(groups) if len(g)==1}
    roles = {'TilePass':'light', 'CourtEntry':'light', 'Landing':'brazier'}
    expected = []
    for row, host in enumerate(site.rows):
        if host[0] not in roles:
            continue
        j = index[row]
        if host != packed.rows[j] or site.refs[row] != packed.refs[j]:
            raise ValueError(('Fitting host moved',row))
        for role, pose in packed.sockets(j):
            if role == roles[host[0]]:
                expected.append((row, j, pose[:3]*pack.UNIT))
    if len(lights)!=12 or len(expected)!=12:
        raise ValueError('Expected eight lanterns and four braziers')
    errors = []
    for proposal,(i,j,point) in zip(lights,expected,strict=True):
        if (proposal['row'],proposal['piece']) != (i,site.rows[i][0]):
            raise ValueError(('Stale fixture',proposal))
        errors.append(float(np.max(np.abs(point-proposal['position']))))
    if max(errors)>.005001:
        raise ValueError(('Emitter moved',errors))
    return dict(maxPositionErrorUnits=max(errors), sourceToPackedRows=sorted(set((i,j) for i,j,_ in expected)))


def audit(root):
    if not __debug__:
        raise ValueError('Enable writer assertions')
    os.environ.update(KIT_PROFILE='game', KIT_LEAFCARDS='0', SOILING='0',
                      NIF_WRITER=str(export.writer.resolve()))
    receipt = roomkit.read(street.OUT/'return'/'corner.json')
    lib, rows = street.section(folded=True)
    _, counts = roomkit.bake(root, lib, rows, roomkit.read(street.MATS/'index.json'), interior=False)
    hashes = {p: corner_cost.digest(root/'atlas'/p) for p in site_export.FILES}
    if rows != receipt['layout'] or counts != receipt['trianglesNearFar']:
        raise ValueError('Rebuild the folded sample')
    views = {}
    for name in ('corner.jpg','turn.jpg'):
        view = receipt[name]
        if view['atlas'] != hashes['city.json'] or view['mesh'] != hashes['city0.bin']:
            raise ValueError(('Mesh or layout differs from render', name))
        views[name] = view['view']
    (root/'survey').mkdir()
    (root/'Review').mkdir()
    (root/'survey/views.json').write_text(json.dumps(views))
    rules = corner_cost.fitted_rules(pack.policy(street.HERE/'pack.json'))
    write_nifs(root)
    target = root/'packed'
    with chdir(root), redirect_stdout(sys.stderr):
        report = pack.stage(target, [0,0], rules, namespace='thorn',
                            meshes=pack.mesh_folder('gideon'), exporter=write_nifs)
    original = packcheck.Site(root)
    combined = packcheck.Site(target)
    lights = roomkit.read(target/'Review/lamps.json')['lamps']
    hosts = verify_hosts(original,combined,lights)
    collision = receipt['tests']['collision']['triangles']
    decoded = {k:inspect(site,lights,report[k],collision) for k,site in
               [('modular',original), ('packed',combined)]}
    for tier in ('near', 'distant'):
        if decoded['packed'][tier]['overFour']['box']:
            raise ValueError(('More than four fittings reach a packed shape',tier))
    if not report['objectLod']['staged'].get('files'):
        raise ValueError('Missing world LOD candidates')
    return dict(scope='Temporary clean folded street at origin. All 12 proposed fixtures on. Light lists index fixtures from zero. Sphere overlaps include empty space. Vertex and box hits bracket geometry. No neighbours, DDS, shader, runtime lighting or game installation.',
                hashes=hashes, writer=corner_cost.digest(export.writer),
                fixtures=lights, carriers=hosts, decoded=decoded,
                gridCuts={k:report['lights'][k] for k in ('cuts','cutShapes','midCuts','midCutShapes')},
                readback=report['readback'], cameras=report['cameras'],
                lod=report['objectLod']['staged'])


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        report = audit(Path(tmp))
    print(json.dumps(report,indent=1,allow_nan=False))

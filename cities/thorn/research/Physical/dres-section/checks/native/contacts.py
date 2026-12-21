"""Read back a second native build and replay the structural witnesses.

From a prepared site, pass the same --room and --writer as the main check,
--proof path to its native JSON, and --out a new file. Density uses decoded
UV area per physical area. It excludes image compression and shader effects.
"""
import argparse
from pathlib import Path
import sys
import json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ledges
import shoulders
import seam

check = shoulders.check


def density(parts):
    result = {}
    for name, corners in parts.items():
        xyz = corners['xyz'].astype(float).reshape(-1,3,3)/70
        uv = corners['uv'].astype(float).reshape(-1,3,2)
        a = np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)/2
        tex = abs(check.area2(uv))/2
        check.require((tex>0).all(), 'collapsed UV chart')
        good = a>0
        rho = np.sqrt(tex[good]/a[good])
        order = np.argsort(rho)
        weights = np.cumsum(a[good][order])
        q = rho[order][np.searchsorted(weights, weights[-1]*np.array([.05,.5,.95]))]
        result[name] = dict(triangles=len(a), degenerate=int((~good).sum()),
                            areaM2=round(float(a.sum()),5),
                            tileDensityPerM=q.round(6).tolist(),
                            texelsPerMAt2048=(q*2048).round(1).tolist())
    return result


def run(room_path, writer, proof):
    ref = check.nav.read(proof)
    room,city = check.read(room_path)
    check.require(ref['writer']==check.digest(writer), 'wrong writer')
    check.require(ref['revision']==room['revision'], 'stale room atlas')
    check.require(ref['room']==check.digest(room_path/'room.json'), 'stale room plan')
    with check.TemporaryDirectory() as d:
        temp = Path(d)
        native,streams = check.decode(room_path, city, temp, writer)
        check.require(native==ref['native'], 'native export changed on replay')
        costs = {}
        for path in sorted(temp.glob('*.nif')):
            parts,_,_ = check.packcheck.decode(path)
            costs[path.name] = dict(sha256=check.digest(path),materials=density(parts))
    scans = {}
    for name, tri in streams.items():
        collision = name.endswith('Collision')
        check.require(check.sha256(tri.tobytes()).hexdigest()==ref['scans'][name]['sha256'],
                      'reconstructed stream changed')
        scans[name] = dict(ledges=ledges.measure(tri,city,room['shell']),
                           shoulders=shoulders.measure(tri,name,city,3.076),
                           exposedEdges=seam.test(tri,collision))
    files = [Path(__file__),*[Path(m.__file__) for m in (check,ledges,shoulders,seam)]]
    return dict(scripts={p.name:check.digest(p) for p in files},proof=check.digest(proof),
                revision=room['revision'],costs=costs,scans=scans)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ('room','writer','proof','out'):
        cli.add_argument('--'+flag,type=Path,required=True)
    args = cli.parse_args()
    check.require(__debug__,'assertions must stay enabled')
    result = run(args.room,args.writer,args.proof)
    with args.out.open('x') as dest:
        json.dump(result,dest,indent=1,allow_nan=False)
        dest.write('\n')

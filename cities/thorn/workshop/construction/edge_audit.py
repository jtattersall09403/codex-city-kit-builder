"""Classify the packed edge warnings counted by grain.measure.

From the checkout run python cities/thorn/workshop/construction/edge_audit.py work/Thorn --out edges.json.
Use a built site and a fresh output path. This is a topology diagnostic only.
"""
from collections import Counter, defaultdict
import argparse
import hashlib
from itertools import groupby
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np


def classify(vertices, sizes):
    """Yield one witness per weld with >2 surviving faces, in material order.

    Match grain.cpp's nearest 10 micrometre grid with ties away from zero.
    Use the first position even when that face subsequently collapses.
    """
    pos = np.asarray(vertices, dtype=np.float64).reshape(-1,3)
    if sum(sizes) != len(pos) or any(n%3 for n in sizes):
        raise ValueError('Invalid triangle ranges')
    grid = np.copysign(np.floor(np.abs(pos)*100000.+.5),pos).astype('i4')
    _,first,index = np.unique(np.ascontiguousarray(grid).view('V12').ravel(),return_index=True,return_inverse=True)
    ids = index.reshape(-1,3)
    welded = pos[first]
    a,b,c = welded[ids].transpose(1,0,2)
    keep = np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5 >= 1.e-14
    valid = np.flatnonzero(keep)
    tri = ids[keep]
    u = tri.ravel()
    v = np.roll(tri,-1,axis=1).ravel()
    opposite = np.roll(tri,-2,axis=1).ravel()
    key = (np.minimum(u,v).astype('int64') << 32) | np.maximum(u,v)
    order = key.argsort(kind='stable')
    _,offset,count = np.unique(key[order],return_index=True,return_counts=True)
    stops = np.cumsum(sizes)//3
    for i in np.flatnonzero(count>2):
        e = order[offset[i]:offset[i]+count[i]]
        positive = u[e]<v[e]
        forward = Counter(opposite[e][positive].tolist())
        reverse = Counter(opposite[e][~positive].tolist())
        raw = valid[e//3]
        mats = np.searchsorted(stops,raw,side='right')
        ends = np.column_stack((3*raw+e%3,3*raw+(e+1)%3))
        ends[~positive] = ends[~positive,::-1]
        xyz = pos[ends]
        if np.any(xyz!=xyz[0]):
            kind = 'weldedEndpoints'
        elif max((*forward.values(),*reverse.values()))>1:
            kind = 'repeatedWinding'
        elif forward==reverse:
            kind = 'opposedPairs'
        elif forward & reverse:
            kind = 'partialPair'
        elif positive.sum()*2==len(e):
            kind = 'balancedFan'
        else:
            kind = 'unbalancedFan'
        yield int(mats[0]),kind,dict(faces=raw.tolist(),uses=len(e),
                materials=mats.tolist(),endpoints=xyz[0].round(7).tolist(),
                lengthMM=round(float(np.linalg.norm(xyz[0,0]-xyz[0,1]))*1000,4))


def duplicates(vertices, sizes, warnings):
    """Exact XYZ and winding, independent of UV and normals. Count each
    repeated face once, even when it shares three overused edges.
    """
    faces = sorted({j for _,kind,w in warnings if kind=='repeatedWinding' for j in w['faces']})
    buckets = defaultdict(list)
    xyz = vertices.reshape(-1,3,3)
    for j in faces:
        loop = tuple(map(tuple,xyz[j].tolist()))
        buckets[min(loop,loop[1:]+loop[:1],loop[2:]+loop[:2])].append(j)
    stops = np.cumsum(sizes)//3
    return [(group,np.searchsorted(stops,group,side='right').tolist())
            for group in buckets.values() if len(group)>1]


def inspect(root):
    import grain
    atlas = root/'atlas'
    counts = Counter()
    areas = defaultdict(Counter)
    names = defaultdict(Counter)
    lengths = defaultdict(Counter)
    examples = {}
    sources = {}
    duplicate_sets = defaultdict(Counter)
    face_counts = Counter()
    face_examples = {}
    by_use = Counter()
    total = 0
    for level in (0,1):
        rows, refs = grain.measure(level,atlas,atlas/'rooms',False,())
        cache = {}
        for scope,scope_rows in groupby(rows,key=lambda r:r['scope']):
            ref = refs[scope]
            path = Path(ref['atlas'])
            layout = (path/'city.json').read_bytes()
            buf = np.memmap(path/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
            hashes = [ref['layoutSHA256'],ref['streamSHA256']]
            if [hashlib.sha256(v).hexdigest() for v in (layout,buf)] != hashes:
                raise RuntimeError(('Changed survey',scope))
            sources.setdefault(scope,{})[str(level)] = hashes
            pieces = json.loads(layout)['pieces']
            def identity(r):
                return r['piece'],r['sx'],r['sy'],r['sz'],r['geometrySHA256']
            for (piece,x,y,z,rev),group in groupby(scope_rows,key=identity):
                expected = [r['nonManifoldEdges'] for r in group]
                total += sum(expected)
                if not any(expected):
                    continue
                batches = pieces[piece][str(level)]
                if rev not in cache:
                    p = np.concatenate([buf[offset//32:offset//32+n,:3] for _,offset,n in batches])
                    p *= (x,y,z)
                    sizes = [n for _,_,n in batches]
                    warnings = list(classify(p,sizes))
                    cache[rev] = warnings,duplicates(p,sizes,warnings)
                tracked = [0]*len(batches)
                region = ('fort rooms' if scope.startswith('HomeThorn_Moth') else 'other rooms')
                if scope=='Exterior':
                    region = ('fort exterior' if piece.startswith(('Moth','TmFort','TmMoth','TmGaol','Watch'))
                              else 'other or shared exterior')
                label = f'{region} / {("near","far")[level]}'
                warnings,repeat = cache[rev]
                for faces,owners in repeat:
                    mats = [batches[j][0] for j in owners]
                    family = ' + '.join(sorted(set(mats)))
                    duplicate_sets[label][family] += 1
                    face_counts['sets'] += 1
                    face_counts['additionalTriangles'] += len(faces)-1
                    face_counts['mixedMaterials'] += int(len(set(mats))>1)
                    face_examples.setdefault(label+' / '+family,dict(scope=scope,piece=piece,
                        faces=faces,materials=mats,scale=[x,y,z]))
                for owner,kind,witness in warnings:
                    tracked[owner] += 1
                    mat = batches[owner][0]
                    counts[kind] += 1
                    by_use[witness['uses']] += 1
                    names[kind][piece+' / '+mat] += 1
                    areas[label][kind] += 1
                    length = witness['lengthMM']
                    lengths[kind]['over40mm' if length>40 else 'to40mm'] += 1
                    tag = label+' / '+kind
                    if tag not in examples or length>examples[tag]['lengthMM']:
                        examples[tag] = dict(scope=scope,piece=piece,level=level,scale=[x,y,z],
                            **{**witness,'materials':[batches[m][0] for m in witness['materials']]})
                if expected!=tracked:
                    raise ValueError(('grain disagreement',scope,piece,level,expected,tracked))
    if sum(counts.values())!=total:
        raise ValueError('Edge count mismatch')
    return dict(grainTotal=total,counts=counts,areas=areas,facesPerEdge=by_use,
                duplicates=dict(totals=face_counts,byMaterial=duplicate_sets,firstCases=face_examples),
                mostFrequent={k:v.most_common(12) for k,v in names.items()},
                longestPerGroup=examples,lengths=lengths,sources=sources,
                script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site',type=Path)
    parser.add_argument('--out',required=True,type=Path)
    args = parser.parse_args()
    root = args.site.resolve()
    sys.dont_write_bytecode = True
    sys.path.insert(0,str(root/'src'))
    with TemporaryDirectory() as tmp:
        os.environ['KIT_BINARY_CACHE'] = tmp
        report = inspect(root)
    with args.out.open('x') as file:
        json.dump(report,file,sort_keys=True,indent=1,allow_nan=False)
        file.write('\n')
    print(report['grainTotal'],report['counts'])

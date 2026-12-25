"""Match the four exterior and interior window masks. Run from work/Thorn."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import numpy as np
sys.path.insert(0,str(Path.cwd()/'../../cities/thorn/workshop/export'))
import dres_workbay_check as wb
import triangle_gap

check = wb.checks


def panels(room,city,cut):
    offsets = [0]
    for row in city['layout']:
        groups = city['pieces'][row[0]][cut]
        step = offsets[-1]
        mats = {}
        for name,_,n in groups:
            mats[name] = room[step:step+n//3]
            step += n//3
        offsets.append(step)
        yield row,mats


def first(mats,origins,d):
    scene = check.nav.EmbreeScene()
    names = []
    keep = []
    for k,t in mats.items():
        names.append(k)
        keep.append(check.nav.TriangleMesh(scene,np.ascontiguousarray(t,'f')))
    h = scene.run(np.ascontiguousarray(origins,'f'), np.tile(d,(len(origins),1)).astype('f'),output=1)
    check.require((h['geomID']>=0).all(),'open window')
    return np.array(names)[h['geomID']],h['tfar']


def runs(mask, axis):
    lo = np.flatnonzero(mask & ~np.r_[False,mask[:-1]])
    hi = np.flatnonzero(mask & ~np.r_[mask[1:],False])
    return [[round(float(axis[i]),4),round(float(axis[j]),4)] for i,j in zip(lo,hi)]


def compare(room,city,ext,exterior,cut):
    _,inside = next(panels(room,city,cut))
    entry, = [r for r in exterior['layout'] if r[0]=='TmDresEntry']
    horizontal = np.linspace(-.50,.50,501)
    vertical = np.linspace(1.08,2.38,651)
    mask = np.array([[u,0.,z] for z in np.linspace(1.08,2.38,66)
                    for u in np.linspace(-.51,.51,103)])
    scan = np.vstack([mask,[[u,0.,1.79] for u in horizontal],
                      [[.09,0.,z] for z in vertical],[[0.,0.,1.73]]])
    n,m = len(mask),len(horizontal)
    shutter = np.array([[s*x,-.5,z] for s in (-1,1) for z in np.linspace(1.15,2.31,7)
                        for x in np.linspace(.78,1.26,21)])
    out = {}
    for i,(row,outer) in enumerate(panels(ext,exterior,cut)):
        if row[0] not in ('TmDresLight','TmDresSolid'):
            continue
        N = check.nav.frame(row[4])
        A = check.nav.frame(row[4]-entry[4])
        c = check.nav.frame(-entry[4]) @ np.subtract(row[1:4],entry[1:4])+[0,-3.2,0]
        fields = {}
        out[str(i)] = fields
        if row[0]=='TmDresSolid':
            check.require(not {'amber','quarry','cedar'}&set(outer),'false external window')
            fields.update(role='solid')
            continue
        cedar = wb.trace(outer['cedar'], shutter@N.T+row[1:4],np.tile(N[:,1],(len(shutter),1)))
        fields.update(role='window',shutterSamplesPerSide=len(shutter)//2,
                      fixedCedarHits=[int(np.isfinite(v).sum()) for v in np.split(cedar,2)])
        src,sd = first(outer,(scan-[0,.5,0])@N.T+row[1:4],N[:,1])
        dst,dd = first(inside,(scan+[0,.51,0])@A.T+c,-A[:,1])
        # A pane hit from one side can still miss on the opposite side.
        a,b = src[:n]=='quarry',dst[:n]=='amber'
        fields.update(maskSamples=n,exteriorClear=int(a.sum()),interiorClear=int(b.sum()),
                      bothClear=int((a&b).sum()),changed=int((a!=b).sum()),
                      exteriorFirstAtAxis=str(src[-1]),interiorFirstAtAxis=str(dst[-1]),
                      insideSetbackM=check.span(.51-dd[:n][b]),outsideSetbackM=check.span(sd[:n][a]-.5))
        for where,h in [('outside',src),('inside',dst)]:
            fields[where] = dict(postsM=runs(h[n:n+m]=='oak',horizontal),
                                 railsM=runs(h[n+m:-1]=='oak',vertical))
    return out


def main(folder, walls, proof, writer):
    ref = check.nav.read(proof)
    city = check.nav.read(folder/'atlas/city.json')
    ext = check.nav.read(walls/'atlas/city.json')
    external = check.source_meshes(walls,ext)
    check.require(ref['fitted']==check.nav.digest([folder/'atlas'/n for n in
                  ('city.json','city0.bin','city1.bin')]), 'stale room')
    check.require(ref['wallAtlas']==check.nav.digest([walls/'atlas'/n for n in
                  ('city.json','city0.bin','city1.bin')]), 'stale exterior')
    with TemporaryDirectory() as root:
        receipt, meshes = check.decode(folder,city,Path(root),writer)
        check.require(ref['native']==receipt,'NIF replay mismatch')
    results = {}
    for name,t in meshes.items():
        collision = name.endswith('Collision')
        cut = '1' if name.endswith('Mid') else '0'
        n = receipt[wb.STOCK+('Mid' if cut=='1' else 'Near')]['collisionTriangles' if collision else 'triangles']
        counter = t[-n:]
        shell = t[:-n]
        # Worktop and blind sill have disjoint plan extents. Check true
        # closest distance above floor rather than assuming vertical overlap.
        lo,hi = counter.min((0,1)),counter.max((0,1))
        near = shell[(shell.max(1)[:,2]>.035)&((shell.max(1)>lo-.2)&(shell.min(1)<hi+.2)).all(1)]
        check.require(not check.clearance.triangles(near-(lo+hi)/2,(hi-lo)/2).any(),'counter prism occupied')
        gap = triangle_gap.closest(counter,near)
        r = results[name]=dict(nonfloorGap=gap)
        if not collision:
            r['panels'] = compare(shell,city,external[name.replace('native','source')],ext,cut)
    return dict(script=check.digest(Path(__file__)),proof=check.digest(proof),results=results)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ('fitted','walls','proof','writer','out'):
        cli.add_argument('--'+arg, type=Path, required=True)
    a = cli.parse_args()
    out = main(a.fitted,a.walls,a.proof,a.writer)
    with a.out.open('x') as dest:
        json.dump(out,dest,indent=1,allow_nan=False)
        dest.write('\n')

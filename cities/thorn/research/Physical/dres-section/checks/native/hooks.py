"""Check actual madder returns in the source and independently decoded NIF.

Run from the prepared site with the same arguments as contacts.py.
The 500 bed probes follow the original run centres. Additional 2D sections
test the four mitres, first join and full route through each ornament.
"""
from pathlib import Path
import argparse
import json
import sys
import numpy as np
from shapely import LineString, Point, box
from shapely.ops import polygonize, unary_union
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import shoulders
check = shoulders.check

LINE = np.array([[.016,1.115],[.083,1.115],[.083,1.161],
                 [.139,1.161],[.139,1.089],[.099,1.089]])
ROUTE = LineString([(0,1.115),*LINE[:-1],(.110,1.089)])


def frames():
    for side,count in enumerate((3,2,3,2)):
        inward = np.array(((0,1),(-1,0),(0,-1),(1,0))[side])
        along = inward[::-1]*[1,-1]
        for i,c in enumerate(3.2*(np.arange(count)-(count-1)/2)):
            for sign in (-1,1):
                p = along*(c+sign*1.354)-inward*(3.2 if count==3 else 4.8)
                yield f'{side}/{i}/{sign}', np.r_[p,0], np.array([np.r_[-sign*along,0],
                        np.r_[inward,0],[0,0,1]])


def stats(values):
    return np.percentile(values,[0,50,100]).round(6).tolist()


def rays(parts):
    scenes = {}
    for k,v in parts.items():
        scene = check.nav.EmbreeScene()
        scenes[k] = scene, check.nav.TriangleMesh(scene, np.ascontiguousarray(v,'f'))
    origins,dirs = [],[]
    centres,indices,locations = [],[],[]
    for key,p,axes in frames():
        # The continuous centre path includes the upright, exact bends
        # and exposed terminal. Keep the original 500 probes separate.
        route = np.asarray(ROUTE.coords)
        for i,(a,b) in enumerate(zip(route,route[1:])):
            n = int(round(np.linalg.norm(b-a)*2000))
            for u,z in np.linspace(a,b,n+1)[int(i>0):]:
                centres.append(p+u*axes[0]+z*axes[2])
                indices.append(axes[1])
                locations.append([key,i,float(u),float(z)])
        for a,b in zip(LINE,LINE[1:]):
            for u,z in np.linspace(a,b,7)[1:-1]:
                origins.append(p+u*axes[0]+z*axes[2])
                dirs.append(axes[1])
    O,D = np.array(origins,'f'),np.array(dirs,'f')
    def trace(name,o,d):
        hits = scenes[name][0].run(o,d,output=1)
        check.require((hits['tfar']<.2).all(), 'missing face '+name)
        return hits['tfar'].astype(float)
    lime = .2-trace('ochre',O+D*.2,-D)
    back = trace('madder',O,D)
    front = .2-trace('madder',O+D*.2,-D)
    check.require(len(lime)==500,'bed sample count changed')
    P,V = np.array(centres,'f'),np.array(indices,'f')
    crest = .2-trace('madder',P+.2*V,-V)
    bed = .2-trace('ochre',P+.2*V,-V)
    profile = dict(count=len(crest), pitchMm=.5, projectionMm=stats(crest*1000),
                   revealMm=stats((crest-bed)*1000), buried=int((crest<=bed).sum()),
                   shallowest=locations[int(crest.argmin())],
                   under138mm=int((crest<.138).sum()))
    return dict(centrePath=profile, raysPerFace=len(lime),embedMm=stats((lime-back)*1000),
                revealMm=stats((front-lime)*1000), poorlySeated=int((lime-back<.00025).sum()),
                buried=int((front<=lime).sum()))


def section(tri,depth,*,upright=False):
    # Intersect each triangle with the selected depth, independently
    # for the upright and the hook. Round matched endpoints to 1 nm.
    lines = []
    for t in tri:
        end = np.roll(t,-1,axis=0)
        select = (t[:,1]<depth)!=(end[:,1]<depth)
        if not select.any():
            continue
        p = t[select]
        v = end[select]-p
        q = p+v*((depth-p[:,1])/v[:,1])[:,None]
        lines.append(LineString(q[:,[0,2]].round(9)))
    if upright:
        # Corner caps can be removed by burial. Cut only across the join,
        # requiring both side walls. Discard any region touching an X limit.
        crop = box(-.020,1.097,.020,1.133)
        edges = unary_union([crop.boundary,*lines])
        inside = [r for r in polygonize(edges) if r.covers(Point(0,1.115))
                  and r.bounds[0]>-.01999 and r.bounds[2]<.01999]
        return unary_union(inside)
    return unary_union(list(polygonize(lines)))


def geometry(tri):
    out = {}
    for depth in (.136,.137,.138):
        joins,clearances,errors=[],[],[]
        turns = 0
        for key,p,A in frames():
            local = (tri.astype(float)-p)@A.T
            lo,hi = local.min(1),local.max(1)
            active = (lo<[.17,.165,1.180]).all(1)&(hi>[-.019,.09,1.07]).all(1)
            hook = (lo[:,2]>1.07)&(hi[:,2]<1.18)
            a = section(local[active&hook],depth)
            upright = (lo[:,0]>-.027)&(hi[:,0]<.027)&(lo[:,2]>1.)&(hi[:,2]<2.76)
            b = section(local[upright],depth,upright=True)
            joint = a.intersection(b)
            combined = a.union(b)
            joins.append(joint.area*1e6)
            covers = combined.covers(ROUTE)
            clearances.append(ROUTE.distance(combined.boundary)*1000 if covers else 0.)
            mitres = sum(a.covers(Point(q).buffer(.002)) for q in LINE[1:-1])
            turns += mitres
            if not covers or mitres!=4 or joint.is_empty or joint.area==0:
                errors.append(dict(location=key, turns=mitres, supported=covers,
                                   uprightOverlapMM2=joins[-1]))
        out[str(depth)] = dict(joins=len(joins),turns=turns,errors=errors,
                               overlapMM2=stats(joins), minimumInsetMm=stats(clearances))
    return out


def run(folder,writer,proof):
    room,city = check.read(folder)
    ref = check.nav.read(proof)
    check.require(room['revision']==ref['revision'] and check.digest(writer)==ref['writer'],
                  'receipt does not match candidate')
    report = dict(script=check.digest(Path(__file__)),proof=check.digest(proof),
                  revision=room['revision'],streams={})
    with check.TemporaryDirectory() as temp:
        temp = Path(temp)
        native,_ = check.decode(folder,city,temp,writer)
        check.require(native==ref['native'], 'native export changed')
        for level,name in enumerate(('Near','Mid')):
            src = np.memmap(folder/'atlas'/f'city{level}.bin','<f4','r').reshape(-1,8)
            path = temp/('ARGGid'+room['shell']+('_lod_0' if level else '')+'.nif')
            parts,*_ = check.packcheck.decode(path)
            decoded = {k:parts[k]['xyz'].reshape(-1,3,3)/70 for k in ('ochre','madder')}
            raw = {k:src[i//32:i//32+n,:3].reshape(-1,3,3)
                   for k,i,n in city['pieces'][room['shell']][str(level)] if k in decoded}
            for srcname,data in [('source',raw),('native',decoded)]:
                report['streams'][srcname+name] = dict(bed=rays(data),sections=geometry(data['madder']))
    return report


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ('room','writer','proof','out'):
        cli.add_argument('--'+flag,type=Path,required=True)
    args = cli.parse_args()
    report = run(args.room,args.writer,args.proof)
    with args.out.open('x') as dest:
        json.dump(report,dest,indent=1,allow_nan=False)
        dest.write('\n')
    for k,s in report['streams'].items():
        print(k,s['bed'],[len(v['errors']) for v in s['sections'].values()])

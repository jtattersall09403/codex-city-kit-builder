"""Identify remaining single-use builders, then test explicit role removal in game geometry.

python -B review/stock_roles.py Review/refit.json --catalog survey/catalogue.json --game --strict

All paths except the trial file are optional. The inventory consumes the registry and current
trial arguments. --game adds the Blackwood role probes. A changed profile can invalidate
a role without changing its number of uses. Neither a count nor a test of one substitution
can establish a globally minimal set.
"""
import argparse
from collections import Counter, defaultdict
import functools
import hashlib
import inspect
import json
import os
from pathlib import Path
import sys

import numpy as np


def builder(fn):
    """Identify the underlying constructor, preserving distinct wrappers when uncertain."""
    if isinstance(fn, functools.partial):
        return builder(fn.func)
    if inspect.ismethod(fn):
        return builder(fn.__func__)
    if not inspect.isfunction(fn):
        raise TypeError(f'unknown constructor {fn!r}')
    mod = fn.__module__
    scope = inspect.getclosurevars(fn)
    if mod == 'weathering' and 'make' in scope.nonlocals:
        return builder(scope.nonlocals['make'])
    if mod == 'ground_fittings' and 'build' in scope.nonlocals:
        return builder(scope.nonlocals['build'])
    if mod == 'keep_parts' and fn.__name__ == 'unmarked':
        return builder(scope.globals['portal'])
    if mod == 'streets' and fn.__name__ == 'roof':
        return builder(scope.globals['hip'])
    name = f'{mod}.{fn.__qualname__}'
    if fn.__name__ == '<lambda>':
        targets = [v for v in scope.globals.values() if inspect.isfunction(v)]
        if len(targets) == 1:
            return builder(targets[0])
        name += f'@{fn.__code__.co_firstlineno}/' + ','.join(fn.__code__.co_names)
    return name


def roster(path, catalog=None, city=None):
    import compose, settlement
    trials = json.loads(path.read_bytes())['trials']
    lib = settlement.registry([])
    counts, uses = Counter(), Counter()
    names = defaultdict(set)
    rows_by_key = {}
    groups = defaultdict(set)
    for number, t in enumerate(trials):
        for mod in ('backing','twyllbek','returns','reedcourt','terrace_row','processional'):
            getattr(compose, mod).variants.clear()
        rows = compose.compile_plan({'site':[dict(id='trial',recipe=t['recipe'],parameters=t['args'])]})
        if len(rows) != t['placements']:
            raise ValueError(f'stale trial {number}')
        lib.update(compose.variants(rows, lib))
        current = Counter(r[0] for r in rows)
        counts.update(current)
        uses.update(current.keys())
        for key in current:
            groups[builder(lib[key])].add(key)
            rows_by_key.setdefault(key, rows)
            names[key].add(t['recipe'])
    if sum(map(len,groups.values())) != len(counts):
        raise ValueError('one key resolves to different builders across trials')
    single = sorted(k for b,ks in groups.items() if sum(counts[k] for k in ks)==1 for k in ks)
    out = dict(trials=len(trials), reportSHA256=hashlib.sha256(path.read_bytes()).hexdigest(),
               placements=sum(counts.values()), keys=len(counts), builders=len(groups),
               singlePlacementKeys=sum(v==1 for v in counts.values()),
               singleTrialKeys=sum(v==1 for v in uses.values()), singleBuilderKeys=single,
               basis='Constructor identity including known partial and direct adapters. Counts exclude trial rotations. Distinct parameter sets can have different performance and occupancy.',
               families={b:{k:dict(placements=counts[k],trials=uses[k],recipes=sorted(names[k]))
                            for k in sorted(keys)} for b,keys in sorted(groups.items())})
    if catalog:
        archived = set(json.loads(catalog.read_bytes()))
        out['historical'] = dict(count=len(archived),untested=sorted(archived-set(counts)),
                                 singlePlacement=sorted(k for k in archived if counts[k]==1),
                                 singleTrial=sorted(k for k in archived if uses[k]==1))
    if city:
        installed = Counter(row[0] for row in json.loads(city.read_bytes())['layout'])
        out['installed'] = {k:installed[k] for k in sorted(set(single)|set(out.get('historical',{}).get('untested',[])))}
    return out, lib, rows_by_key


REASONS = {
    'Dado':'Bearing and height datum for the treasury. Removing it leaves the chest above ground.',
    'Strongbox':'Interaction and approach points at the front of the customs counter. Treat its physical game reference as a separate dependency.',
    'DucalSteps':'Supports the raised variant of the ruined pedestal. The unstepped recipe lowers the base.',
    'Thatch':'Open shelter using the shared round roof. The enclosed dwelling blocks the lateral passage.',
    'Stair':'Six central treads to the council apron. The temple flight needs a deeper bed.',
    'Pronaos':'Broad eight-tread entrance plus columned roof. A single central stair leaves both flanks and porch uncovered.',
    'Gable':'Paired pediments on the council. A hip also covers the core, but changes the end silhouette.',
}


def profiles(lib, rows, meta, lod):
    from fabric import Fabric, frame
    from stock_reuse import boxes, hits
    geom, proxy, sockets, costs = {}, {}, {}, {}
    needed = set(REASONS) | {'DucalBase','Trestle','Saxhleel','Apron','Plinth','Hip3x3'}
    for k in sorted(needed):
        f = Fabric(k,lod,profile='game')
        lib[k](f)
        packed = f.pack(meta)
        v = np.concatenate(list(packed.values()))[:,:3]
        geom[k] = v
        proxy[k] = boxes(f.hulls) if f.hulls else np.empty((0,3))
        sockets[k] = f.sockets
        costs[k] = dict(triangles=len(v)//3,materials=len(packed),hulls=len(f.hulls),
                        vertexSHA256=hashlib.sha256(v.astype('<f4').tobytes()).hexdigest())
    def points(trial, key, xyz):
        r = next(r for r in rows[trial] if r[0]==key)
        return np.asarray(xyz) @ (frame(r[4]) @ np.diag(r[6:])).T + r[1:4]
    def scene(trial, keys, model=geom):
        return np.vstack([model[k] @ (frame(a) @ np.diag(scale)).T+[x,y,z]
                          for k,x,y,z,a,_,*scale in rows[trial] if k in keys])
    def scan(v,x,y,z,direction=-1,reach=20):
        x,y,z = np.broadcast_arrays(x,y,z)
        return z+direction*hits(v,np.stack((x,y,z),axis=-1),2,direction,reach)
    def summary(q):
        live = q[np.isfinite(q)]
        bounds = [round(float(f(live))*1000,3) for f in (np.min,np.median,np.max)] if live.size else []
        return dict(samples=q.size,miss=int(q.size-live.size),minMedianMaxMM=bounds)
    def count(q):
        return int(np.count_nonzero(np.isfinite(q)))
    alerts, result = [], {}
    for low,high,dx,dy in [('Dado','Strongbox',.369,.203),('DucalSteps','DucalBase',.432,.432)]:
        x,y = np.meshgrid(np.linspace(-dx,dx,19),np.linspace(-dy,dy,17))
        bed = scan(scene(low,[low]),x,y,1)
        underside = scan(scene(low,[high]),x,y,-.42,1)
        gap = underside-bed
        result[low] = dict(separation=summary(gap),groundGapIfDeleted=summary(underside),
                           supported=int((gap<=0).sum()),opposed=count(gap))
        if int((gap<=0).sum()) <= gap.size/2 or np.nanmin(underside)<=0:
            alerts.append(low)
    def socket(k,tag):
        return points(k,k,next(s[1:4] for s in sockets[k] if s[0]==tag))
    seat = socket('Dado','storage')
    error = np.linalg.norm(seat-points('Strongbox','Strongbox',[0,0,0]))
    start = socket('Strongbox','approach')
    target = socket('Strongbox','activate')
    result['Strongbox'] = dict(snapErrorMM=float(error*1000),approach=start.tolist(),activate=target.tolist(),
                               socketsLost=[s[0] for s in sockets['Strongbox']])
    if error>1e-6 or abs(start[2])>1e-6 or target[2]<=start[2]:
        alerts.append('Strongbox')

    # Compare the two round modes at the same platform. Probe inside the post footprint.
    grid = np.linspace(-.141,.141,25)
    x,y = np.meshgrid(grid,grid)
    disk = np.hypot(x,y)<.141
    foot = np.stack((x[disk],y[disk]-3.411),axis=1)
    bearing = {}
    for key in ('Thatch','Saxhleel'):
        angles = np.arange(int(key=='Saxhleel'),12)*np.pi/6
        xy = np.array([foot@[[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]] for a in angles])
        top = scan(geom['Trestle'],*xy.transpose(2,0,1),.063,-1,.153)
        bottom = scan(geom[key],*xy.transpose(2,0,1),-.095,1,.153)
        bearing[key] = ((bottom<=top).mean(axis=1)).round(4).tolist()
        if min(bearing[key])<=.5:
            alerts.append(key)
    y,z = np.meshgrid(np.linspace(-2.8,2.8,89),np.linspace(.28,1.84,23))
    origin = np.stack((y*0,y,z),axis=-1)
    lateral = {key:count(hits(proxy[key],origin,0,1,4.8)) for key in bearing}
    result['Thatch'] = dict(bearingFractions=bearing, lateralSamples=y.size,
                            blockedByCollision=lateral)
    if lateral['Thatch']>=lateral['Saxhleel']:
        alerts.append('Thatch enclosure')

    # Stair runs in the actual recipes, including the apron or projecting plinth.
    for key,centres in [('Stair',-7.43+np.arange(-2.5,3)*.36),
                        ('Pronaos',-7.48-3.185+np.arange(8)*.35)]:
        y = np.r_[centres,np.linspace(centres[-1]+.24,-4.86,61)]
        x = np.full_like(y,.233)
        keys = {key,'Apron','Plinth'}
        def sample(v):
            return scan(v,x,y,1.6,-1,1.81)
        top = sample(scene(key,keys))
        col = sample(scene(key,keys,proxy))
        deleted = sample(scene(key,keys-{key}))
        n = len(centres)
        result[key] = dict(treadMM=(top[:n]*1000).round(2).tolist(),
                           landing=summary(top[n:]),proxyDelta=summary(top-col),
                           treadsRemainingIfDeleted=count(deleted[:n]))
        if count(top-col)!=len(top) or count(deleted[:n]) or np.min(np.diff(top[:n]))<=0:
            alerts.append(key)
    x,y = np.meshgrid(np.linspace(-4.1,4.1,55),np.linspace(-7.8,-5.6,25))
    result['Pronaos']['roofSamples'] = x.size
    result['Pronaos']['overhead'] = count(scan(scene('Pronaos',['Pronaos']),x,y,3,1))
    result['Pronaos']['withStair'] = count(scan(scene('Stair',['Stair']),x,y,3,1))
    if not result['Pronaos']['overhead'] or result['Pronaos']['withStair']:
        alerts.append('Pronaos canopy')
    x,y = np.meshgrid(np.linspace(-4.45,4.45,43),np.linspace(-4.45,4.45,43))
    cover = {k:count(scan(geom[k],x,y,5)) for k in ('Gable','Hip3x3')}
    x,z = np.meshgrid(np.linspace(-5.2,5.2,211),np.linspace(.05,3.5,123))
    origin = np.stack((x,x*0-6,z),axis=-1)
    def end(k):
        return np.isfinite(hits(geom[k],origin,1,1,2))
    delta = int(np.sum(end('Gable') != end('Hip3x3')))
    result['Gable'] = dict(coreSamples=43*43,covered=cover,frontSamples=x.size,
                           changedIfHip=delta)
    if cover['Gable']<43*43 or not delta:
        alerts.append('Gable')
    return dict(lod=lod, stock=costs, checks=result, alerts=alerts)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('refit',type=Path)
    cli.add_argument('--catalog',type=Path)
    cli.add_argument('--city',type=Path,help='optional installed atlas for independent counts')
    cli.add_argument('--game',action='store_true')
    cli.add_argument('--strict',action='store_true',help='fail on failed probes or an unreviewed single-use builder')
    cli.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args = cli.parse_args()
    if args.strict and not args.game:
        cli.error('--strict requires --game')
    for folder in ('src','kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se','targets/skyrim-argonia'):
        sys.path.append(str(args.root/folder))
    os.environ.update(KIT_PROFILE='game',KIT_LEAFCARDS='0',SURFACE_DETAIL='assembly')
    data,lib,rows = roster(args.refit,args.catalog,args.city)
    if args.game:
        meta = args.root/'kits/materials/scales.json'
        if (args.root/'src/compose.py').exists() or not meta.exists():
            meta = args.root/'materials/index.json'
        data['retention'] = {k:REASONS[k] for k in data['singleBuilderKeys'] if k in REASONS}
        data['unreviewed'] = sorted(set(data['singleBuilderKeys'])-set(REASONS))
        data['profiles'] = [profiles(lib,rows,json.loads(meta.read_bytes()),i) for i in (0,1)]
        data['alerts'] = data['unreviewed'] + [v for p in data['profiles'] for v in p['alerts']]
    print(json.dumps(data,indent=1,allow_nan=False))
    if args.strict and data['alerts']:
        sys.exit(1)


if __name__=='__main__':
    main()

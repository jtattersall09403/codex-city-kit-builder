"""Replay recorded fit trials in a new process with no city source directory.

python -B review/stock_reuse.py Review/refit.json --catalog survey/catalogue.json --game
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
import os
from pathlib import Path
import sys

import numpy as np


def read(p):
    return json.loads(p.read_bytes())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def audit(refit, catalog=None, *, scales=None):
    import compose, settlement
    record = read(refit)
    seen = Counter()
    uses = Counter()
    alternate = Counter()
    recipes = Counter()
    roles = defaultdict(set)
    missing = defaultdict(set)
    fixed = settlement.registry([])
    builders = {}
    alternates = {}
    repeated = {}
    keyed = []
    bearing_cases = []
    for trial in record['trials']:
        name = trial['recipe']
        recipes[name] += 1
        for module in ('backing', 'twyllbek', 'returns', 'reedcourt', 'terrace_row', 'processional'):
            getattr(compose, module).variants.clear()
        spec = dict(site=[dict(recipe=name, parameters=trial['args'],id='trial')])
        rows = compose.compile_plan(spec)
        if len(rows) != trial['placements']:
            raise ValueError((name, 'stale trial count', trial['placements'], len(rows)))
        if name in ('market-walk','market-row','portico','watchwalk','promenade'):
            bearing_cases.append(spec['site'][0])
        counts = Counter(row[0] for row in rows)
        seen.update(counts)
        uses.update(counts.keys())
        for key in counts:
            roles[key].add(name)
            try:
                fitted = compose.variants([[key]], {}).get(key)
            except (KeyError,ValueError):
                fitted = None
            if callable(fitted):
                alternate[key] += 1
                alternates[key] = fitted
            if callable(fixed.get(key, fitted)):
                builders[key] = fixed.get(key, fitted)
            else:
                missing[name].add(key)
        if name == 'repeat':
            repeated[rows[0][0]] = trial['args']['pitch']
        if name in ('market-walk','market-row') or name == 'repeat' and rows[0][0] in ('Causeway','Terrace'):
            keyed.append(spec['site'][0])

    redundant = sorted(k for k in seen if k in fixed and alternate[k] == uses[k])
    all_missing = set().union(*missing.values())
    dormers = {k for fitted in record.get('fitted',[]) for k in fitted}
    result = dict(reportSHA256=sha(refit), trials=sum(recipes.values()), recipes=len(recipes),
                  untestedRecipes=sorted(set(compose.recipes) - set(recipes)), placements=sum(seen.values()),
                  distinct=len(seen), missing={k:sorted(v) for k,v in missing.items()},
                  omittedPlacements=sum(seen[k] for k in all_missing), fixed=len(fixed),
                  unexercisedFixed=sorted(set(fixed)-set(seen)-dormers),
                  fittedOnly=len(set(alternates)-set(fixed)), possibleAlternatePaths=redundant,
                  singleRecipe=sum(len(r)==1 for r in roles.values()))
    if catalog:
        names = set(read(catalog))
        result['catalogue'] = dict(sha256=sha(catalog), keys=len(names), unused=sorted(names-set(seen)),
                                   outside=len(set(seen)-names),
                                   singleRecipe=sum(len(roles[k])==1 for k in names),
                                   singleTrial=sorted(k for k in names if uses[k]==1),
                                   singlePose=sorted(k for k in names if seen[k]==1))
    if scales and not missing:
        meta=read(scales)
        import records,heraldry
        prior = {}
        records.install(prior,lambda *placement:None)
        legacy = {key:prior[key] for key in ('WritFrame','SessionBell')}
        legacy['MarkTopal'] = heraldry.topal_factor
        controls = {k:alternates[k] for k in redundant}
        controls.update(legacy)
        scopes = set(controls) | set(repeated) | {'ProcessionRunoff','MarketL','MarketR','MarketWalk','MarketStall'}
        targets = set(repeated) | {'QuayRespond','MarketR'}
        scopes.update(targets)
        measured = {}
        models = [{},{}]
        for key in sorted(scopes & builders.keys()):
            modes=[]
            for lod in (0,1):
                x = pack(key,builders[key],lod,meta,models[lod] if key in targets else None)
                if key in controls and x != pack(key,controls[key],lod,meta):
                    raise ValueError((key,lod,'unequal constructor output'))
                modes.append(x)
            measured[key]=modes
        result['packed'] = dict(keys=len(measured),equalModes=2*len(controls),
                                levels=['near','far'], signsAndBell=sorted(legacy),
                                collision='Raw hull record only. No Havok conversion.',
                                limit='Same ordered local bytes at the last tested parameters. No saving of installed references.',
                                repeated=repeated, costs=measured)
        result['contacts']=contacts(keyed,measured)
        result['structuralSupports']=terminal_supports(bearing_cases)
        shells=[closure(m,repeated) for m in models]
        result['repeat']=dict(near=shells[0],far=shells[1],
            probes='Local metres, paired stock. Wall and rail through-rays along +Y. Road samples down to -0.19 with a 10 m follow-up. 161 transverse stations in declared windows. Widths are consecutive miss counts times sample pitch across ±12 mm. Collision means raw boxes. No converted shape or runtime assertion.',
            controls='Arch repeats require a terminal support from their host. Orders and lancets are deliberately spaced. Terrace collision can end short of the crown along the full run. Near Ropewalk has intentional plank drainage.',
            alerts=review_gaps(shells))
    return result


def pack(key, builder, lod, meta, models=None):
    from fabric import Fabric
    f=Fabric(key,lod,profile='game')
    builder(f)
    mesh=f.pack(meta)
    identity=hashlib.sha256(json.dumps([f.sockets,f.hulls],allow_nan=False).encode())
    for material,part in mesh.items():
        identity.update(material.encode()+b'\0')
        identity.update(len(part).to_bytes(8,'little'))
        identity.update(part.astype('<f4',copy=False).tobytes())
    points=np.concatenate(list(mesh.values()))[:,:3]
    if models is not None:
        models[key]=points.copy(),boxes(f.hulls)
    return dict(hash=identity.hexdigest(),tri=sum(len(v)//3 for v in mesh.values()),
                chunks=sum((len(v)+59999)//60000 for v in mesh.values()),
                hulls=len(f.hulls),sockets=f.sockets,min=points.min(axis=0).astype('f8').round(6).tolist(),
                max=points.max(axis=0).astype('f8').round(6).tolist())


def contacts(articles, measured):
    import compose
    from fabric import frame
    stats=defaultdict(list)
    def at(r,p):
        return frame(r[4])@(np.asarray(p)*r[6:9])+r[1:4]
    def pos(r,tag,lod):
        return [at(r,v[:3]) for name,*v in measured[r[0]][lod]['sockets'] if name==tag]
    for article in articles:
        for angle in (0,17,90,156,274):
            rows=compose.compile_plan(dict(site=[dict(article,pose=[130,-141,4.37,angle])]))
            for lod in (0,1):
                if article['recipe']=='repeat':
                    for a,b in zip(rows,rows[1:]):
                        if a[0]=='Terrace':
                            links=[(pos(a,'right',lod)[0],pos(b,'left',lod)[0])]
                        else:
                            links=[(x,y) for x in pos(a,'path',lod) for y in pos(b,'path',lod)]
                        stats[a[0]].append(min(math.dist(x,y) for x,y in links))
                else:
                    drains=[r for r in rows if r[0]=='RainRail']
                    for r in rows:
                        if r[0]!='MarketWalk':continue
                        p=pos(r,'gutter',lod)[0]
                        match=min(drains,key=lambda d:math.dist(d[1:4],p))
                        stats['gutter'].append(math.dist(match[1:4],p))
                        drains.remove(match)
                    if drains:raise ValueError('Unpaired drain')
    for key,values in stats.items():
        if max(values)>1e-5:raise ValueError((key,max(values),'socket separation'))
    return {key:dict(matches=len(values),maxMetres=max(values)) for key,values in stats.items()}


# Endpoint probes for actual packed seams, in local metres.
# Cases are measured windows inside the expected bearing or walking surface.
# Coordinates are across the seam, not samples through decorative extremities.
def hits(vertices,origin,axis,sign,reach):
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,np.ascontiguousarray(vertices.reshape(-1,3,3),dtype='f'))
    rays=np.zeros_like(origin,dtype='f')
    rays[...,axis]=sign
    result=scene.run(np.ascontiguousarray(origin.reshape(-1,3),dtype='f'),
                     rays.reshape(-1,3),output=1)
    t=result['tfar']
    return np.where((result['geomID']>=0)&(t<=reach),t,np.nan).reshape(origin.shape[:-1])


def boxes(hulls):
    from itertools import product
    points=np.array(list(product((-.5,.5),repeat=3)))
    faces=[]
    for v in hulls:
        p=(points*v[3:6])@np.array(v[6:]).reshape(3,3).T+v[:3]
        for a,b,c,d in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
            faces.extend(p[[a,b,c,a,c,d]])
    return np.array(faces)


def miss_width(mask):
    # Longest consecutive miss per scan line, reported as a count.
    worst=0
    for line in mask:
        limits=np.flatnonzero(np.diff(np.r_[0,line,0]))
        if len(limits):worst=max(worst,max(limits[1::2]-limits[::2]))
    return int(worst)


def closure(mesh,pitches):
    def xyz(k):return mesh[k][0]
    def block(k):return mesh[k][1]
    stats={}
    def seam(key,labels,windows,*,road=False,joint=None,proxy=True):
        # At X = pitch/2 for walls or Y = pitch/2 for decking. Loggia starts at X=0.
        p=np.asarray(pitches[key])
        station=p.max()/2 if joint is None else joint
        step=.00005 if key in ('Rail','Viaduct','Ropewalk') else .00025
        count=round(.012/step)
        across=station+np.arange(-count,count+1)*step
        for tag,(low,high) in zip(labels,windows):
            tangent=np.linspace(low,high,161)
            s,t=np.meshgrid(across,tangent)
            o=np.stack((t,s,0*s+.12) if road else (s,0*s-3,t),axis=-1)
            for name,separate in [('render',xyz(key)),('collision',block(key) if proxy else None)]:
                if separate is None:continue
                pair=np.vstack((separate,separate+p))
                q=hits(pair,o,2 if road else 1,-1 if road else 1,.31 if road else 6)
                lost=np.isnan(q)
                r=dict(window=[low,high],stepMM=step*1000,rays=q.size,missed=int(lost.sum()),lines=int(lost.any(1).sum()),
                       maxOpenMM=round(miss_width(lost)*step*1000,3))
                if lost.any() and road:
                    deeper=hits(pair,o,2,-1,10)
                    missing=np.isnan(deeper)
                    r.update(through=int(missing.sum()),throughMM=round(miss_width(missing)*step*1000,3))
                if lost.any():
                    inside=o[:,[0,-1],:].copy()
                    inside[...,1 if road else 0]=station+np.array([-.07,.07])
                    check=hits(pair,inside,2 if road else 1,-1 if road else 1,.31 if road else 6.)
                    r['uncoveredOnBothFlanks']=int((lost.any(1)&np.isnan(check).all(1)).sum())
                if lost.any():
                    a,b=np.argwhere(lost)[len(np.argwhere(lost))//2]
                    r['exampleOrigin']=o[a,b].round(6).tolist()
                stats.setdefault(key,{}).setdefault(tag,{})[name]=r

    seam('Causeway',['deck'],[(-2.31,2.31)],road=True)
    seam('Walk',['planks'],[(-1.50,1.50)],road=True)
    seam('Ropewalk',['planks'],[(-1.50,1.50)],road=True)
    seam('Viaduct',['deck'],[(-2.44,2.44)],road=True)
    seam('Ruin',['wall'],[(.16,4.78)])
    seam('ReedSide',['wicker'],[(.52,2.30)])
    seam('Rail',['sill','coping'],[(.03,.15),(.913,1.012)])
    seam('Terrace',['backing','coping'],[(-5.81,-.27),(-.128,.012)])
    seam('Loggia',['spandrel'],[(2.56,3.49)],joint=3.2,proxy=False)
    seam('Colonnade',['spandrel'],[(2.27,3.35)],proxy=False)
    def supports(key,k,position,scale=1.):
        # Sample the right springer over its bearing, at offsets inboard from the right jamb.
        right,rise=(3.2,2.48) if key=='Loggia' else (1.6,2.121)
        x,y=np.meshgrid(np.linspace(-.196,-.087,29),np.linspace(-.18,.18,39))
        o=np.stack((x+right,y,0*x+rise-.2),axis=-1)
        u=hits(xyz(key),o,2,1,.32)
        o[...,2]+= .4
        bed=xyz(k)*[1,1,scale]+position
        d=hits(bed,o,2,-1,.32)
        contact=u+d-.4
        finite=contact[np.isfinite(contact)]
        r=dict(samples=x.size,upperMiss=int(np.isnan(u).sum()),lowerMiss=int(np.isnan(d).sum()),
               separated=int((finite>0).sum()))
        if len(finite):r['gapMM']=[round(float(finite.min()*1000),3),round(float(finite.max()*1000),3)]
        stats[key].setdefault('rightBearing',{})[k]=r
    supports('Loggia','Loggia',[3.2,0,0])
    supports('Loggia','QuayRespond',[3.2,0,0])
    supports('Colonnade','Colonnade',[3.2,0,0])
    supports('Colonnade','Order',[1.6,0,0],2.214/3.4)
    supports('Colonnade','MarketR',[0,2.374,.088])
    # Compare any open board joint with the interior drainage spacing of that
    # very same packed cut. A far surrogate usually has no interior openings.
    w,y=np.meshgrid(np.linspace(-1.5,1.5,31),np.arange(-1.9,1.9,.00025),indexing='ij')
    samples=hits(xyz('Ropewalk'),np.stack((w,y,0*w+.12),axis=-1),2,-1,.31)
    openings=[]
    for line in np.isnan(samples):
        a=np.flatnonzero(np.diff(np.r_[0,line,0]))
        openings.extend((a[1::2]-a[::2])*.25)
    stats['Ropewalk']['internalDrainage']=dict(gaps=len(openings),maxMM=float(max(openings,default=0)),
              medianMM=float(np.median(openings)) if openings else 0.)
    for key,centres in [('Order',[0]),('Twyllbek',[-1.97,1.97])]:
        # Separate bearings at ground level. They do not join across the full pitch.
        v=xyz(key)
        clear=float(pitches[key][0]-np.ptp(v[:,0]))
        r=dict(spaceMM=round(clear*1000,3),supports=[])
        for x in centres:
            a,b=np.meshgrid(np.linspace(-.18,.18,19),np.linspace(-.18,.18,19))
            o=np.stack((x+a,b,0*a-1),axis=-1)
            row=dict(axis=x)
            for name,m in [('render',v),('collision',block(key))]:
                hit=hits(m,o,2,1,1.1)
                row[name]=dict(rays=hit.size,missed=int(np.isnan(hit).sum()),
                               undersideMM=[round((float(fun(hit))-1)*1000,3)for fun in (np.nanmin,np.nanmax)])
            r['supports'].append(row)
        stats[key]=r
    return stats


def review_gaps(shells):
    out=[]
    for lod,shell in enumerate(shells):
        for key,rows in shell.items():
            for tag,item in rows.items():
                if tag=='rightBearing':
                    for support,score in item.items():
                        if any(score[k] for k in ('lowerMiss','upperMiss','separated')):
                            out.append([lod,key,tag,support])
                elif tag=='supports':
                    for r in item:
                        if r['render']['missed'] or r['collision']['missed']:
                            out.append([lod,key,tag,r['axis']])
                elif tag not in ('spaceMM','internalDrainage'):
                    for stream,score in item.items():
                        if not score['missed']:continue
                        if (key,tag,stream)==('Terrace','coping','collision') and score['lines']==score['uncoveredOnBothFlanks']:
                            continue
                        if key=='Ropewalk' and not lod and stream=='render' and score['maxOpenMM']<=rows['internalDrainage']['maxMM']:
                            continue
                        out.append([lod,key,tag,stream])
    return out


def terminal_supports(cases):
    """Resolve each full assembly arm against the support footprints sampled by closure()."""
    from compose import compile_plan
    from fabric import frame
    table=Counter()
    for item in cases:
        for angle in (0,17,90,156,274):
            rows=compile_plan(dict(site=[dict(item,pose=[130,-141,4.37,angle])]))
            for a in rows:
                if a[0] not in ('Loggia','Colonnade'):continue
                right=3.2 if a[0]=='Loggia' else 1.6
                where=frame(a[4])@[right,0,0]+a[1:4]
                candidates=[]
                for b in rows:
                    if not np.allclose(b[6:8],[1,1]) or abs(b[4]-a[4])>1e-5:continue
                    offset=(0,0,0)
                    if a[0]=='Loggia':
                        if b[0] not in ('Loggia','QuayRespond'):continue
                    elif b[0]=='Colonnade':offset=(-1.6,0,0)
                    elif b[0]=='MarketR':offset=(1.6,-2.374,-.088)
                    elif b[0]!='Order':continue
                    height=2.214/3.4 if b[0]=='Order' else 1.
                    if abs(height-b[8])>1e-5:continue
                    if np.linalg.norm(frame(b[4])@offset+b[1:4]-where)<1e-5:candidates.append(b[0])
                if len(candidates)!=1:raise ValueError((item['recipe'],a,'missing or duplicate bearing',candidates))
                table[a[0]+' to '+candidates[0]]+=1
    return dict(table)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('refit',type=Path)
    cli.add_argument('--catalog',type=Path)
    cli.add_argument('--game',action='store_true')
    cli.add_argument('--strict',action='store_true',help='also fail on unexpected measured seams or bearing gaps')
    cli.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args=cli.parse_args()
    if args.strict and not args.game:cli.error('--strict requires --game')
    for folder in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se','targets/skyrim-argonia'):
        sys.path.append(str(args.root/folder))
    os.environ.update(KIT_PROFILE='game',KIT_LEAFCARDS='0',SURFACE_DETAIL='assembly')
    scales=args.root/'kits/materials/scales.json'
    if not scales.exists():scales=args.root/'materials/index.json'
    report=audit(args.refit,args.catalog,scales=scales if args.game else None)
    print(json.dumps(report,indent=1))
    if report['missing'] or report['untestedRecipes'] or (args.strict and report['repeat']['alerts']):sys.exit(1)

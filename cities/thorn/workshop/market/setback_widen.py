"""Search translated court furniture and entry arch on the joined L1 sample.
The original rill, local sample stairs and paths are retained for movement
checks; long-range sightline screens omit mock grade and relief. No district
or source kit is modified. Run from the repository root as landing_review.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
import json
from hashlib import sha256
import math
import numpy as np
import shapely as sh
from shapely.affinity import translate
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

import setback_fit as fit
import fold_fit as fold
import landing_review as landing
import clearance, headroom, roomcheck, cistern_court
from fabric import frame
from merchant_corner import roomkit, MATS, EYE

OUT=fit.ROOT/'research/Physical/merchant/landing'
OFFSETS=np.arange(-.75,.7501,.05).round(2)
HEIGHTS=[1.60,1.65,1.70]
MODES=('render','collision')
# This is the physical lower court cohort. The vulnerable planter and entry
# pot are independently movable, both seats and the other pot stay with basin.
GROUPS=('entry','entryPot','cistern','westPot')
SAMPLE_ONLY=('Runoff','ThroughFlags','Flight','Landing')


def group(r):
    n,x,y,*_=r
    if n=='CourtEntry':return 'entry'
    if n=='Planter':
        if (x,y)==(-1.26,-15.69):return 'entryPot'
        if (x,y)==(5.97,-8.62):return 'westPot'
        if (x,y)==(10.83,-8.18):return 'cistern'
    if n in ('TsonacCistern','TsonacSeat'): return 'cistern'
    if n in SAMPLE_ONLY:return 'surface'
    return 'fixed'


def scene(t):
    s=EmbreeScene();return s,TriangleMesh(s,np.ascontiguousarray(t,'f'))


def mask(t,a,b):
    if not len(t):return sh.GeometryCollection()
    keep=(t[:,:,2].max(1)>a)&(t[:,:,2].min(1)<b)
    polys=sh.polygons(t[keep,:,:2]);polys=polys[sh.area(polys)>1e-9]
    return sh.union_all(polys)


def load(root):
    lib,rows,end=landing.construction(joined=True)
    city,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    atlas=root/'atlas'
    meshes={g:{} for g in ('fixed','surface',*GROUPS)}
    for g,m in product(meshes,MODES):
        layout=[r for r in city['layout'] if group(r)==g]
        meshes[g][m]=roomcheck.geometry(atlas,dict(city,layout=layout),m)
    low={g:sh.union_all([mask(t,.05,1.829) for t in v.values()]) for g,v in meshes.items() if g!='surface'}
    bounds={g:sh.union_all([mask(t,-1e6,1e6) for t in v.values()]) for g,v in meshes.items() if g!='surface'}
    return city,counts,meshes,low,bounds


def rays():
    e=np.asarray(landing.EAST['eye']);_,M,p,_=fold.frame(e);deck=float(fold.terrain(*e))
    old=json.loads(fit.RETURN.read_text())
    d={}
    for k,t,w,z in [('stair',fold.lower,1.,[2.575]),('tower',old['frontTower'][:2],1.5,[30.,30.5,31.])]:
        eyes,ends=fit.all_points(e,M[0],OFFSETS,HEIGHTS,t,np.linspace(-w,w,13),z)
        start=np.repeat(eyes,len(ends),axis=0);dest=np.tile(ends,(len(eyes),1));v=dest-start
        o=np.c_[(start[:,:2]-e)@M.T+fold.eye,start[:,2]-deck].astype('f')
        local=np.c_[v[:,:2]@M.T,v[:,2]].astype('f')
        pts=start[:,None,:]+v[:,None,:]*np.linspace(0,1,501)[None,:,None]
        gaps=(pts[:,:,2]-fold.terrain(pts[:,:,0],pts[:,:,1])).min(1)
        d[k]=dict(eyes=eyes,ends=ends,origin=o,direction=local,terrain=gaps.reshape(len(OFFSETS),-1),
                  targetXYZ=[ends.min(0).tolist(),ends.max(0).tolist()])
    return d,M,p


def hit(s,rs,dx,dy):
    record={}
    for k,r in rs.items():
        hit=s.run(r['origin']-np.array([dx,dy,0.],'f'),r['direction'],output=1)
        record[k]=((hit['geomID']>=0)&(hit['tfar']<1)).reshape(len(OFFSETS),-1)
    return record


def state(scenes,rs,xy):
    return {m:hit(scenes[m][0],rs,*xy) for m in MODES}


def bad_offsets(hits):
    return np.logical_or.reduce([h.any(1) for m in hits.values() for h in m.values()])


def gaps(x):
    i=np.flatnonzero(~x);parts=np.split(i,np.flatnonzero(np.diff(i)>1)+1)
    return max(parts,key=len)


def receipt(i):
    return dict(span_m=0 if len(i)<2 else fit.rounded(OFFSETS[i[-1]]-OFFSETS[i[0]]),
        endpoints_m=None if not len(i) else fold.xy(OFFSETS[i[[0,-1]]]),samples=len(i))


def validate_candidate(g,delta,polys,low,fixed,world):
    q=translate(polys[g],*delta); ground=translate(low[g],*delta)
    w=world(q)
    if w.bounds[1]<=-115 or not fold.CITY.covers(w) or not fold.terrain.land.covers(w) or not fold.hard.disjoint(w):return None
    # Both triangle streams projected only over pedestrian height. Require
    # 0.08m separation from unrelated fixed obstacles.
    if ground.distance(fixed)<.08:return None
    return q,ground


def positions(g):
    # Shift the arch across its existing threshold only. Keep basin near its
    # old place and preserve the two seats and the east pot as one group.
    r={'entry':(np.arange(-1.4,.81,.1),[0.]),
       'entryPot':(np.arange(-1.2,1.21,.2),np.arange(-.8,1.21,.2)),
       'cistern':(np.arange(-1.2,1.81,.1),np.arange(-1.2,1.21,.2)),
       'westPot':(np.arange(-1.2,1.81,.15),np.arange(-1.2,1.21,.15))}
    return sorted([tuple(np.round(v,4)) for v in product(*r[g])],key=lambda a:(np.linalg.norm(a),a))


def choose(meshes,low,polys,rs,M,p):
    import shapely.affinity
    def world(poly):return shapely.affinity.affine_transform(poly,[*M.T.ravel(),*p(0,0)])
    scenes={g:{k:scene(t) for k,t in v.items()} for g,v in meshes.items() if g!='surface'}
    base={g:state(s,rs,(0,0)) for g,s in scenes.items()}
    terr=np.logical_or.reduce([(r['terrain']<=0).any(1) for r in rs.values()]);frozen=bad_offsets(base['fixed'])|terr
    control=receipt(gaps(frozen|np.logical_or.reduce([bad_offsets(base[g]) for g in GROUPS])))
    print('actual baseline',control,'fixed',receipt(gaps(frozen)),flush=True)
    print('per group', {g:receipt(gaps(bad_offsets(h))) for g,h in base.items()},flush=True)
    options={}
    for g in GROUPS:
        options[g]=[]
        for a in positions(g):
            q=validate_candidate(g,a,polys,low,low['fixed'],world)
            if q is None:continue
            h=state(scenes[g],rs,a);b=bad_offsets(h)
            options[g].append(dict(a=a,q=q[0],foot=q[1],b=b,h=h,cost=float(np.linalg.norm(a))))
        print(g,len(options[g]),'best',max((receipt(gaps(o['b']))['span_m'] for o in options[g]),default=None),flush=True)
    # Find longest shared contiguous interval centred near the existing eye.
    # Iterate widest first; each candidate's mask gives exact interval test.
    # Use branch-and-bound minimum translation subject to pairwise 8cm gap.
    best=None
    for n in range(len(OFFSETS),2,-1):
        wins=[]
        for i in range(len(OFFSETS)-n+1):
            j=i+n
            if frozen[i:j].any() or not(i<=len(OFFSETS)//2<j):continue
            xs={g:[o for o in options[g] if not o['b'][i:j].any()] for g in GROUPS}
            if any(not x for x in xs.values()):continue
            order=sorted(xs,key=lambda g:len(xs[g])); limit=[math.inf]
            winner=[]
            def recurse(chosen,cost):
                if len(chosen)==len(order):
                    limit[0]=cost;winner[:]=[(g,o) for g,o in chosen.items()];return
                g=order[len(chosen)]
                for o in xs[g]:
                    if cost+o['cost']>limit[0]+1e-9:break
                    if any(o['foot'].distance(v['foot'])<.08 for v in chosen.values()):continue
                    recurse(dict(chosen,**{g:o}),cost+o['cost'])
            recurse({},0.)
            if winner:wins.append((limit[0],i,j,dict(winner)))
        if wins:
            best=min(wins,key=lambda a:(a[0],abs((a[1]+a[2]-1)/2-len(OFFSETS)//2),a[1]));break
    if best is None: raise ValueError('No translated candidate preserving clear centre')
    cost,i,j,selected=best
    points=np.arange(i,j); print('winner',receipt(points),{g:o['a'] for g,o in selected.items()},flush=True)
    return dict(control=control,baseline=base,options={k:len(v) for k,v in options.items()},frozen=frozen,
                selected=selected,points=points,world=world,cost=cost)


def people(city,selected):
    pts={};angles={}
    for row in city['layout']:
        name,x,y,z,a,*_=row
        if name not in ('TsonacCistern','TsonacSeat'):continue
        for role,u,v,w,b in city['pieces'][name]['sockets']:
            p=frame(a)@[u,v,w]+[x,y,z]
            if role=='water-out':p=np.array([x,y,z])+frame(a+b)@[0,-2.94,0]
            elif role!='seat-access':continue
            p=p+[*selected['cistern']['a'],0.]
            key=role+str(len(pts));pts[key]=p.tolist();angles[key]=a+b
    assert len(pts)==4
    return pts,angles


def actor_boxes(pts,angles):
    from itertools import product
    cube=np.array(list(product([-1.,1.],repeat=3)))
    faces=np.array([[a,b,c] for a,b,c,d in [(0,2,6,4),(1,5,7,3),(0,4,5,1),(0,1,3,2),(4,6,7,5),(2,3,7,6)] for a,b,c in [(a,b,c),(c,d,a)]])
    return np.concatenate([((cube*[.467,.467,.918])@frame(angles[k]).T+np.asarray(p)+[0,0,.946])[faces] for k,p in pts.items()]).astype('f')


def route_proof(root,city,meshes,selected):
    pts,angles=people(city,selected)
    # Test every user with the same clear volume as the original court. Then
    # add four conservative occupied body boxes and prove public through-route
    # still works independently. Actual seat animations and native bindings
    # remain game-side checks. The temporary mock ascent is omitted from targets.
    body=actor_boxes(pts,angles)
    stations={'arrival':EYE[:2]+[0.],'hall':[0,-.92,0],'shop':[-7.08,-4.8,0],
              'underpass':[12.8,1.6,0],'landingCourt':[12.8,-3.25,0],
              'shopsFoot':landing.p(-4.8,-6.,-landing.RISE),
              'shopsHead':landing.p(-4.8,-1.65,0)}
    for i,x in enumerate((-6.4,0,6.4)):
        stations['door'+str(i+1)]=landing.p(x,-.75,0)
        stations['inside'+str(i+1)]=landing.p(x,1.5,0)
    token,driver=roomcheck.recast(root)
    route={}
    for m in MODES:
        # Open the three shutter leaves for access proof, as landing_review.
        # The original fixed cohort holds both body and leaves, so remove the
        # latter by regenerating exactly that cohort from the same baked stock.
        fixed=roomcheck.geometry(root/'atlas',dict(city,layout=[r for r in city['layout'] if group(r)=='fixed' and r[0]!='Shutter']),m)
        tri=np.concatenate([fixed,*[v[m]+np.array([*selected[g]['a'],0.],'f') if g in selected else v[m] for g,v in meshes.items() if g!='fixed']])
        blocked={k:int(clearance.triangles((tri-np.asarray(p)-[0,0,.946])@frame(angles[k]),np.array([.467,.467,.918])).sum()) for k,p in pts.items()}
        check=roomcheck.validate(tri,driver,4,dict(stations,**pts),{},'MerchantWiden')
        combined=np.concatenate([tri,body])
        occupied=roomcheck.validate(combined,driver,4,stations,{},'MerchantWidenOccupied')
        # Two independent walking lines offset by the kit's 0.52m SIDE prove
        # 1.95m of used passage width through the translated entrance aperture.
        entrance={k:[[EYE[0]+off,EYE[1],0.],[EYE[0]+off,-13.,0.]] for k,off in [('left',-headroom.SIDE),('right',headroom.SIDE)]}
        twin=roomcheck.direct(combined,entrance)
        route[m]=dict(userBoxIntersections=blocked,clearWithUsers=check['ok'],issuesWithUsers=check['issues'],
                      clearWithOccupiedUsers=occupied['ok'],issuesWithOccupiedUsers=occupied['issues'],
                      emptyRoutes={k:{m:r[m] for m in ('reached','length','error')} for k,r in check.get('routes',{}).items()},
                      occupiedRoutes={k:{m:r[m] for m in ('reached','length','error')} for k,r in occupied.get('routes',{}).items()},
                      spans=[check['spans'],occupied['spans']],entranceTwinTracks=twin)
        print(m,blocked,check['issues'],occupied['issues'],flush=True)
    return dict(scope='Standing boxes 0.934m × 0.934m × 1.836m. Recast and swept actor geometry with fixed sample paving, doors opened, each user reachable and main ways with all four body boxes simultaneously present. Mock final city slopes not represented.',recast=token,users=pts,userYaw=angles,stations=stations,streams=route)


def measure_setbacks(prior,used,low,tow,chosen):
    caps={'Canal26','Canal27','Canal11','Vicecanons'};setbacks={}
    for name in sorted(caps):
        prev=prior['setbacks'][name];base=prev['floorDatum_m'];roof=prev['lowerCap_m'];high=prev['upperCap_m']
        residual=fold.lots[name].difference(used)
        firstLower=residual.difference(low.buffer(.15)).difference(fit.envelope(tow['eyes'][chosen],tow['ends'],roof))
        first=fit.clear_rays(firstLower,roof,tow['eyes'][chosen],tow['ends'])
        # The exact segment check found a tiny wedge, with 106.7mm clearance
        # in Canal26 under the original 150mm requirement. Keep a recorded
        # second 55mm conservative envelope allowance, verify the actual cap.
        safety=.055 if first['violations'] else 0.
        intermediate=residual.difference(low.buffer(.15)).difference(fit.envelope(tow['eyes'][chosen],tow['ends'],roof+safety))
        second=fit.clear_rays(intermediate,roof,tow['eyes'][chosen],tow['ends'])
        # Rays on the side of a clipped hull can touch its boundary. Remove
        # that tangency with a separate five-millimetre horizontal allowance.
        extra=.005 if second['violations'] else 0.
        def limit(cap):
            shape=fit.envelope(tow['eyes'][chosen],tow['ends'],cap+safety)
            return shape.buffer(extra) if extra else shape
        lower=residual.difference(low.buffer(.15)).difference(limit(roof))
        upper=lower.difference(limit(high))
        lr=fit.make_rectangles(lower);ur=fit.make_rectangles(upper)
        setbacks[name]=dict(priorLowerArea_m2=prev['lowerEnvelopeArea_m2'],lowerArea_m2=fit.rounded(lower.area),
                           priorUpperArea_m2=prev['upperEnvelopeArea_m2'],upperArea_m2=fit.rounded(upper.area),
                           lowerRectangle=fit.dimensions(lr),upperRectangle=fit.dimensions(ur),
                           originalLowerTest=first,additionalEnvelopeAllowance_m=safety,
                           intermediateLowerTest=second,horizontalAllowance_m=extra,
                           towerLower=fit.clear_rays(lower,roof,tow['eyes'][chosen],tow['ends']),
                           towerUpper=None if ur is None else fit.clear_rays(ur,high,tow['eyes'][chosen],tow['ends'],bottom=roof),
                           remainingStairGap_m=fit.rounded(lower.distance(low)))
    return setbacks


def results(choice,rs,polys,city,root,counts):
    selected=choice['selected'];world=choice['world'];ids=choice['points']
    prior=json.loads((OUT/'setback.json').read_text())
    from shapely.geometry import mapping,shape
    bounds={g:world(o['q']) for g,o in selected.items()}
    exact=sh.union_all([world(polys['fixed']),*bounds.values()])
    used=exact.union(shape(prior['activeMass']))
    # Prior broad apron and rectangular envelopes stay reserved; their legacy
    # margins are retained conservatively until the city ground is reauthored.
    actual={k:fit.rounded(g.distance(exact)) for k,g in fold.protect.items()}
    candidate={g:dict(delta=fold.xy(o['a']),worldBounds=fold.xy(bounds[g].bounds),
                  otherMinGroundGap_m=fit.rounded(min(o['foot'].distance(v['foot']) for h,v in selected.items() if h!=g))) for g,o in selected.items()}
    # Preserve the previous lower and upper room cap hypotheses, calculate
    # the exact ray envelopes again across the enlarged span.
    st,tow=rs['stair'],rs['tower']
    chosen=np.concatenate([np.arange(i*len(HEIGHTS),(i+1)*len(HEIGHTS)) for i in ids])
    low=fit.envelope(st['eyes'][chosen],st['ends'],0.)
    setbacks=measure_setbacks(prior,used,low,tow,chosen)
    ledger={};names=set(prior['displacedUses'])|set(fold.overlaps(used,fold.lots))|set(fold.overlaps(used,fold.spaces))
    for k in sorted(names):
        plot=fold.lots[k] if k in fold.lots else fold.spaces[k];prev=prior['displacedUses'].get(k)
        left=plot.difference(used)
        ledger[k]=dict(**fit.plot_receipt(plot,used),
                       retainedIntent=prev['proposedRetention'] if prev is not None else 'Additional footprint overlap. Retain original programme and access; inspect this neighbour during the next allocation.',
                       largestRect=fit.dimensions(fit.make_rectangles(left)),verifiedPlacement=False)
        if k in fold.spaces: ledger[k]['residualClearComponents_m2']=sorted([fit.rounded(t.area) for t in sh.get_parts(left.buffer(-.9)) if t.area>1e-5],reverse=True)
    freed=fold.lots['MerchantHall'].difference(used).difference(fold.hard.buffer(.52));pavilion=fit.make_rectangles(freed)
    # Preserve the actual local rill and quantify the relationship of low
    # basin group to it. Its final exterior grade and exact drain join await authoring.
    run=cistern_court.Run();x,y=run.xy(np.arange(0,run.length,.05),0.)
    channel=sh.LineString(np.column_stack([x,y])).buffer(.14)
    water={}
    for g,o in selected.items():
        # Projection above .05m gives objects crossing the open wet throat;
        # record exact measurement for old and new shapes in both streams.
        water[g]=dict(beforeOverlap_m2=fit.rounded(polys[g].intersection(channel).area),afterOverlap_m2=fit.rounded(o['q'].intersection(channel).area),
                     afterGap_m=fit.rounded(o['q'].distance(channel)))
    views={}
    for k,r in rs.items():
        views[k]=dict(targetWorldXYZ=r['targetXYZ'],selectedRaysEachStream=int(r['terrain'][ids].size),terrainMin_m=fit.rounded(r['terrain'][ids].min()),
                      baselineBlocks={g:{m:int(h[m][k].sum()) for m in MODES} for g,h in choice['baseline'].items()},
                      selectedBlocks={g:{m:int(o['h'][m][k][ids].sum()) for m in MODES} for g,o in selected.items()},
                      fixedBlocks={m:int(choice['baseline']['fixed'][m][k][ids].sum()) for m in MODES})
    inputs=[fit.RETURN,landing.OUT/'lamps/east.json',OUT/'views.json',OUT/'setback.json']
    refs={str(p.resolve().relative_to(Path.cwd())):sha256(p.read_bytes()).hexdigest() for p in inputs}
    refs.update({str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in [root/'atlas/city.json',root/'atlas/city0.bin',root/'atlas/city1.bin']})
    return dict(scope='Planning trial using actual joined eastern shop backs, link and court triangle streams from the current local sample. No district changes. Long-range rays omit temporary sample paving, local ascent and relief; real terrain sampled at 501 fractions. Only finite bands tested, with baseline raw-grade foot height. Exterior surfaces and native actors in real district remain unbuilt.',
                hashes=refs,trianglesNearFar=counts,eye=landing.EAST['eye'],eyeHeights_m=HEIGHTS,spacing_m=.05,offsets_m=fold.xy(OFFSETS),
                control=choice['control'],fixedLimit=receipt(gaps(choice['frozen'])),selected=receipt(ids),candidateTotalTranslation_m=fit.rounded(choice['cost']),
                localPlacementChanges=candidate,candidatesPerGroup=choice['options'],views=views,
                protectedGaps_m=actual,planMass=mapping(used),stairBand=mapping(low),towerBandAt26_2=mapping(fit.envelope(tow['eyes'][chosen],tow['ends'],26.2)),
                setbacks=setbacks,uses=ledger,pavilionOption=fit.dimensions(pavilion),rill=water,
                next='Bake the translated court as a fresh atlas instead of moving measured triangles and repeat the proven open-door, occupied-user and twin-track entrance tests. Verify ordinary-daylight close and entrance views against the approved MerchantHall study, re-run pack/light socket readback at changed coordinates, model the surviving Vicecanons lower mass and upper room on the real grade, author drain and threshold joins, preserve each affected use. Wider tower/stair bands remain conditional on those measured surrounding masses.',
                open=['The nearby upper room and full palace centre are unbuilt. A crown band at z30–31 is the tested target, not the entire palace.', 'No district access, excavation or foundations proved. The local rill remains separate from the cistern; final water feed and drainage require authored joins.', 'The eye interval is sampled; actual head-height walk across finished ground remains unproved.', 'Ground coverage uses conservative legacy envelopes; check and allocate each displaced use after reauthoring court.'])


def main():
    rs,M,p=rays()
    with TemporaryDirectory() as tmp:
        root=Path(tmp);city,counts,meshes,low,polys=load(root)
        choice=choose(meshes,low,polys,rs,M,p)
        report=results(choice,rs,polys,city,root,counts)
        (OUT/'widen.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
        print('Wider envelope and use ledger written; testing pedestrian space',flush=True)
        report['routes']=route_proof(root,city,meshes,choice['selected'])
        (OUT/'widen.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
        print('done',flush=True)


if __name__=='__main__':main()

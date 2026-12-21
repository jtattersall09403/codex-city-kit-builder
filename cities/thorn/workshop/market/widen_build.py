"""Fresh atlas proof of the selected measured widening. Optional local sample.
No district edits. Run from root in the landing_review environment with
--out /tmp/<unique directory>. Use --full for full-size views, --weathered
for the reviewed optional flag bond and --pack for offline Skyrim readback.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import argparse
import json
import numpy as np

import landing_review as landing
import setback_widen as widen
import roomcheck
import headroom
import clearance
from fabric import frame
from merchant_corner import EYE, VIEWS, roomkit, MATS, thorn_lens

RECEIPT = widen.OUT/'widen.json'
SOURCES = (
    'cities/thorn/workshop/market/landing_review.py',
    'cities/thorn/workshop/market/setback_widen.py',
    'cities/thorn/workshop/market/merchant_corner.py',
    'cities/thorn/workshop/market/merchant_row.py',
    'kits/thornmarsh/factor_back.py',
    'kits/thornmarsh/factor_landing.py',
    'kits/thornmarsh/factor_link.py',
    'kits/thornmarsh/market_cistern.py',
    'kits/thornmarsh/cistern_court.py',
    'kits/thornmarsh/court_arch.py',
    'kits/thornmarsh/house.py',
    'kits/thornmarsh/market_flags.py',
    'cities/thorn/pack.json',
    'cities/thorn/blocks/district.json',
    'cities/thorn/research/Physical/merchant/lamps/east.json',
    str(RECEIPT),
)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def source_hashes():
    return {str(p):digest(p) if Path(p).is_file() else None for p in [*SOURCES,Path(__file__).resolve().relative_to(Path.cwd())]}


def construction(*,weathered=False):
    lib, rows, endpoints = landing.construction(joined=True)
    if weathered:
        import market_flags
        lib['Runoff']=market_flags.court
    recipe=json.loads(RECEIPT.read_text())
    shifts={g:r['delta'] for g,r in recipe['localPlacementChanges'].items()}
    changed=[]
    tallies={}
    for i,r in enumerate(rows):
        g=widen.group(r)
        if g not in shifts:
            continue
        before=list(r)
        delta=np.asarray(shifts[g],dtype=float)
        r[1:3]=(np.asarray(r[1:3])+delta).tolist()
        changed.append(dict(index=i,group=g,before=before,after=list(r)))
        tallies[g]=tallies.get(g,0)+1
    assert tallies=={'entry':1,'entryPot':1,'cistern':4,'westPot':1}, tallies
    return lib,rows,endpoints,recipe,changed


def checks(root,city,recipe):
    atlas=root/'atlas'
    # Use exact station datums and socket positions from the previous receipt.
    # Recompute the latter from the newly baked model to detect lost sockets.
    pts,angles=widen.people(city,{'cistern':{'a':(0,0)}})
    for k,p in pts.items():
        np.testing.assert_allclose(p,recipe['routes']['users'][k],rtol=0,atol=1e-6)
        np.testing.assert_allclose(angles[k],recipe['routes']['userYaw'][k],rtol=0,atol=1e-6)
    stations=recipe['routes']['stations']
    assert len(stations)==13 and len(pts)==4
    bodies=widen.actor_boxes(pts,angles)
    token,driver=roomcheck.recast(root)
    raysets,_,_=widen.rays()
    lo,hi=recipe['selected']['endpoints_m']
    keep=(widen.OFFSETS>=lo-1e-8)&(widen.OFFSETS<=hi+1e-8)
    assert int(keep.sum())==recipe['selected']['samples']
    opened=dict(city,layout=[r for r in city['layout'] if r[0]!='Shutter'])
    longRange=dict(city,layout=[r for r in city['layout'] if r[0] not in widen.SAMPLE_ONLY])
    report={}
    for mode in widen.MODES:
        tri=roomcheck.geometry(atlas,opened,mode)
        sight=roomcheck.geometry(atlas,longRange,mode)
        rayHits=widen.hit(widen.scene(sight)[0],raysets,0.,0.)
        finite={k:dict(rays=int(v[keep].size),blocked=int(v[keep].sum()),terrainMinimum_m=round(float(raysets[k]['terrain'][keep].min()),4)) for k,v in rayHits.items()}
        # Actual clear volumes; every standing user must be reachable.
        userBlocks={k:int(clearance.triangles((tri-np.asarray(p)-[0,0,.946])@frame(angles[k]),np.array([.467,.467,.918])).sum()) for k,p in pts.items()}
        unoccupied=roomcheck.validate(tri,driver,4,dict(stations,**pts),{},'MerchantWidenFresh')
        occupiedTri=np.concatenate([tri,bodies])
        occupied=roomcheck.validate(occupiedTri,driver,4,stations,{},'MerchantWidenFreshOccupied')
        entrance={k:[[EYE[0]+off,EYE[1],0.],[EYE[0]+off,-13.,0.]] for k,off in [('left',-headroom.SIDE),('right',headroom.SIDE)]}
        twin=roomcheck.direct(occupiedTri,entrance)
        report[mode]=dict(triangles=len(tri),finiteSight=finite,userBoxHits=userBlocks,
                          unoccupied=dict(ok=unoccupied['ok'],issues=unoccupied['issues'],spans=unoccupied['spans'],routeCount=len(unoccupied['routes'])),
                          occupied=dict(ok=occupied['ok'],issues=occupied['issues'],spans=occupied['spans'],routeCount=len(occupied['routes'])),
                          entranceTwinTracks=twin)
        print(mode,finite,userBlocks,unoccupied['issues'],occupied['issues'],{k:(v['clear'],v['supported']) for k,v in twin.items()},flush=True)
    return dict(eastFit=landing.fit_actual(atlas,city),scope='Fresh baked joined street. Long-range finite rays omit temporary grade/ascent geometry; full local physical triangles used for route and person clearances. Doors open for public access. Four occupied standing proxy volumes. No engine or district approval.',recast=token,stations=stations,users=pts,userYaw=angles,streams=report)


def capture(root,out,full):
    atlas=root/'atlas'
    # The original entrance and an untouched camera displaced across the
    # newly available eye interval. Same lens, target, lighting and weather.
    eye,aim,lens=VIEWS['corner']
    held=[[eye[0]+.75,eye[1],eye[2]],aim,lens]
    views={'street':VIEWS['corner'],'held':held,
           'back':[landing.p(-16,19,14.2),landing.p(1.,3.,2.9),31],
           'water':[[9.9,-16.,1.36],[8.6,-10.2,1.49],30],
           'apron':[landing.p(-4.8,-6.05,1.65-landing.RISE),landing.p(.5,-1.1,.85),34],
           'gable':[[4.8,-11.3,3.2],[0,.4,6.2],29]}
    result={}
    variants=(('street',0,True),('street',0,False),('street',1,False),('held',0,True),('held',0,False),
              ('back',0,True),('back',0,False),('back',1,False))
    if full:
        variants+=tuple((v,0,g) for v in ('water','apron','gable') for g in (True,False))
    else:
        views={k:v for k,v in views.items() if k in ('street','back','held')}
    for name,level,grey in variants:
        dest=out/(name+('-mid' if level else '-grey' if grey else '')+'.jpg')
        pic,meta=thorn_lens.render(atlas,views[name],1120 if full else 760,level,grey,MATS,6 if full else 3,26.,soiled=True,sun_direction=(.39,-.74,.88))
        if meta['missing']:raise ValueError(meta['missing'])
        pic.save(dest,quality=89,optimize=True)
        result[dest.name]=dict(meta,image=digest(dest))
        print(dest.name,meta['covered'],flush=True)
    return dict(cameras=views,files=result)


def build(root,out,full,weathered=False,pack=False):
    sources=source_hashes()
    lib,rows,endpoints,recipe,changed=construction(weathered=weathered)
    city,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    atlas=root/'atlas'
    report=dict(scope='Optional, temporary Level 1 physical sample translating exact selected court pieces. No new grading, district commitment or NIF transfer.',
                weatheredFlagBond=weathered,sourceHashes=sources,atlasHashes={name:digest(atlas/name) for name in ['city.json','city0.bin','city1.bin']},
                changed=changed,layout=rows,trianglesNearFar=counts)
    report['checks']=checks(root,city,recipe)
    (out/'report.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    report['views']=capture(root,out,full)
    for name,meta in report['views']['files'].items():
        assert meta['atlas']==report['atlasHashes']['city.json']
        level=1 if '-mid' in name else 0
        assert meta['mesh']==report['atlasHashes'][f'city{level}.bin']
    report['sourceStable']=sources==source_hashes()
    if not report['sourceStable']:
        report['currentSourceHashes']=source_hashes()
    report['open']=['Temporary court and local ascent retained; the actual city grades, terrain bearings, room caps and drainage joins remain unbuilt.',
                    'Widened study must be visually inspected using the twelve correspondences and held-back street view, including near/mid comparison.',
                    'Actual in-game light influence, pack performance and final district traversal remain unverified.']
    if pack:
        try:
            readback=landing.pack_sample(root,city,report['views']['cameras'],report['views']['files'])
            (out/'packed.json').write_text(json.dumps(readback,indent=1,allow_nan=False)+'\n')
            report['packed']=dict(file='packed.json',sha256=digest(out/'packed.json'),reportedFailure=readback.get('error'))
        except Exception as err:
            report['packed']=dict(reportedFailure=str(err),exception=type(err).__name__)
            (out/'report.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
            raise
    (out/'report.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    if not report['sourceStable']:raise ValueError('Source changed during bake; see report.')
    for s in report['checks']['streams'].values():
        if (any(q['blocked'] for q in s['finiteSight'].values()) or any(s['userBoxHits'].values()) or
            not s['unoccupied']['ok'] or not s['occupied']['ok'] or
            any(not q['clear'] or not q['supported'] for q in s['entranceTwinTracks'].values())):
            raise ValueError('Failed physical proof; see report.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--full',action='store_true')
    parser.add_argument('--weathered',action='store_true')
    parser.add_argument('--pack',action='store_true')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        build(Path(tmp),args.out,args.full,args.weathered,args.pack)

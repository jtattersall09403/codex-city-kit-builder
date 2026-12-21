"""Compose the stepped shops and access with the existing physical court.

This remains a Level 1 sample. It keeps the old mock ascent and deck so
that the exact neighbour contacts and any conflicts can be inspected.
"""
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,json,math
import numpy as np
from merchant_corner import section,roomkit,thorn_lens,MATS,OUT,VIEWS
from corner_detail import probe
from factor_back import back
from factor_landing import landing,measures
from factor_link import link
from corner_matches import pairs,sha
import roomcheck,headroom
from fabric import frame

HERE=OUT/'landing'
EAST=roomkit.read(OUT/'lamps'/'east.json')
YAW=math.radians(EAST['localYaw_deg'])
MIDDLE=np.asarray(EAST['localMiddle'])
D=np.asarray(EAST['depthByBay_m'])
RISE=round(EAST['deck_m']-EAST['groundAtDoors_m'][0],4)


def xy(x,y):
    return frame(YAW)[:2,:2]@[x,y]+MIDDLE


def p(x,y,z):
    return [*xy(x,y),z]


def construction(*,joined=True):
    lib,rows=section(folded=True)
    angle=math.radians(EAST['turnDelta_deg'])
    c,s=np.cos(angle),np.sin(angle)
    for row in rows:
        if row[0] in ('Factor','Shutter'):
            row[1:3]=(np.subtract(row[1:3],[18.5,-9.6])@[[c,s],[-s,c]]+MIDDLE).tolist()
            row[4]+=angle
    for i,x in enumerate((-6.4,0,6.4)):
        name='FactorBack'+str(i+1)
        lib[name]=partial(back,depth=float(D[i]),left=float(D[i-1]) if i else None,
                         right=float(D[i+1]) if i+1<len(D) else None)
        rows.append([name,*p(x,0,0),YAW,'Dres merchants',1,1,1])
    lib['FactorLanding']=partial(landing,depths=tuple(D),rise=RISE,apron=2.1,stair_x=-4.8,guard=False)
    rows.append(['FactorLanding',*p(0,0,0),YAW,'Dres merchants',1,1,1])
    endpoints=None
    if joined:
        # Reach the blank party pier between the middle and southern shops.
        # The ends key into the arch's solid pier and the battered Factor core.
        a=np.array([17.33,.52]); b=xy(3.2,.83)
        d=b-a
        length=float(np.linalg.norm(d))
        t=float(np.arctan2(d[1],d[0]))
        lib['FactorLink']=partial(link,length=length)
        rows.append(['FactorLink',*(a+b)/2,0,t,'Dres merchants',1,1,1])
        endpoints=[a.tolist(),b.tolist()]
    return lib,rows,endpoints


def ground_hit(tri,xy,z):
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
    origin=np.column_stack([xy,np.full(len(xy),z)]).astype('f')
    hit=scene.run(origin,np.repeat([[0,0,-1]],len(origin),axis=0).astype('f'),output=1)
    return np.where(hit['geomID']>=0,z-hit['tfar'],np.nan)


def fit_actual(atlas,city):
    # Union each projected triangle from the actual near and collision
    # streams. A convex hull across a stepped plinth would falsely
    # occupy the empty triangle between its stair and rear wall.
    import shapely as sh
    from shapely.affinity import affine_transform
    import fold_fit as fold
    _,rot,origin,_=fold.frame(EAST['eye'])
    groups={}
    for r in city['layout']:
        k=r[0]
        if k not in ('Factor','Shutter','FactorLanding','FactorLink') and not k.startswith('FactorBack'):
            continue
        source=dict(city,layout=[r])
        coords=[]
        for mode in ('render','collision'):
            tri=roomcheck.geometry(atlas,source,mode)
            q=tri[:,:,:2]
            polygons=sh.polygons(q)
            good=sh.area(polygons)>1.e-9
            coords.append(sh.union_all(polygons[good]))
        poly=sh.union_all(coords)
        full=affine_transform(poly,[*rot.T.ravel(),*origin(0,0)])
        groups.setdefault(k,[]).append(full)
    out={}
    def limits(poly):
        return dict(bounds=[round(float(v),4) for v in poly.bounds],
                    insideCity=bool(fold.CITY.covers(poly)),insideLand=bool(fold.terrain.land.covers(poly)),
                    southClear=round(float(poly.bounds[1]+115),4),
                    hardClear=round(float(poly.distance(fold.hard)),4),
                    hardOverlap={k:round(float(poly.intersection(g).area),4) for k,g in fold.protect.items()
                                 if poly.intersects(g)},
                    lowerSightGap=round(float(poly.distance(sh.LineString([EAST['eye'],fold.lower]))),4))
    for k,value in groups.items():
        out[k]=limits(sh.union_all(value))
    poly=sh.union_all([q for v in groups.values() for q in v])
    return dict(scope='Union of actual near and collision triangle projections. Includes intentional end bearings. Exact grade and full city use allocation still required.',pieces=out,combined=limits(poly),
                plots=fold.overlaps(poly,fold.lots),spaces=fold.overlaps(poly,fold.spaces))


def measure(root,city,endpoints):
    atlas=root/'atlas'
    opened=dict(city,layout=[r for r in city['layout'] if r[0]!='Shutter'])
    m=measures(tuple(D),RISE,2.1,-4.8)
    stations={'arrival':p(-4.8,-6.0,-RISE),'head':p(-4.8,-1.65,0)}
    for i,x in enumerate((-6.4,0,6.4)):
        stations['door'+str(i+1)]=p(x,-.75,0)
        stations['inside'+str(i+1)]=p(x,1.5,0)
    stations['court']=[12.8,-3.25,0]
    # Downhill treads, including the actual lower pad. Shoot down from
    # below the overhanging shop roofs so sidewalk errors aren't hidden.
    tread_y=[-2.1-(i+.5)*m['pitch'] for i in range(m['count'])]
    points=[xy(-4.8,y) for y in tread_y]+[xy(-4.8,-6)]
    expected=[-m['riseEach']*(i+1) for i in range(m['count'])]+[-RISE]
    token,driver=roomcheck.recast(root)
    result=dict(scope='Full folded street sample with the three backs, plinth, stairs and party-pier link. Original trial paving retained; any blocked connection is a recorded failure. No district or terrain mesh approval.',stair=m,
                targets=stations,endpoints=endpoints,recast=token,fit=fit_actual(atlas,city),streams={})
    for mode in ('render','collision'):
        tri=roomcheck.geometry(atlas,opened,mode)
        closed=roomcheck.geometry(atlas,city,mode)
        heights=ground_hit(tri,points,.07)
        doors=[]
        for i,x in enumerate((-6.4,0,6.4)):
            start,stop=np.asarray([p(x,-.75,0),p(x,1.5,0)])
            doors.append(dict(openClear=not bool(headroom.test(tri,start,stop,bottom=.055)),
                closedBlocks=bool(headroom.test(closed,start,stop,bottom=.055))))
        walk=roomcheck.validate(tri,driver,4,stations,{},'MerchantLanding')
        result['streams'][mode]=dict(triangles=len(tri),expectedTreads=expected,
            treadHeight=[None if not np.isfinite(h) else round(float(h),4) for h in heights],
            maxTreadError=round(float(np.nanmax(abs(heights-expected))),4),
            doors=doors,**{k:walk[k] for k in ('ok','issues','spans','direct','corridors') if k in walk})
        print(mode,result['streams'][mode]['treadHeight'],doors,walk['issues'],flush=True)
    return result


def capture(root,views,out,preview=False):
    atlas=root/'atlas'
    report={}
    for name,pose in views.items():
        report[name+'Probe']=probe(atlas,pose,0)
        variants=[(0,False)] if preview else [(0,True),(0,False)]+([(1,False)] if name in ('street','back') else [])
        for level,grey in variants:
            key=name+('-mid' if level else '-grey' if grey else '')+'.jpg'
            pic,meta=thorn_lens.render(atlas,pose,760 if preview else 1120,level,grey,MATS,
                3 if preview else 6,26.,soiled=True,sun_direction=(.39,-.74,.88))
            if meta['missing']:raise ValueError(meta['missing'])
            pic.save(out/key,quality=89,optimize=True)
            report[key]=dict(meta,image=thorn_lens.digest(out/key))
            print(key,meta['covered'],meta['reverse'],flush=True)
    return report


def pack_sample(root,city,views,metadata):
    """Use the existing full NIF transfer and independent lamp readback."""
    from contextlib import chdir,redirect_stdout
    import sys
    import pack,packcheck,corner_cost,site_export,export
    import fitted_readback as reader
    policy=corner_cost.fitted_rules(pack.policy(HERE.parents[3]/'pack.json'))
    hashes={name:corner_cost.digest(root/'atlas'/name) for name in site_export.FILES}
    for name,pose in views.items():
        shot=metadata[name+'.jpg']
        if shot['atlas']!=hashes['city.json'] or shot['mesh']!=hashes['city0.bin']:
            raise ValueError('Capture mismatch: '+name)
    (root/'survey').mkdir(); (root/'Review').mkdir()
    (root/'survey/views.json').write_text(json.dumps(views))
    reader.write_nifs(root)
    target=root/'packed'
    with chdir(root), redirect_stdout(sys.stderr):
        try:
            report=pack.stage(target,[0,0],policy,namespace='thorn',
                meshes=pack.mesh_folder('gideon'),exporter=reader.write_nifs)
        except SystemExit as error:
            return dict(scope='Gate failure, not a packed export',error=str(error),hashes=hashes,
                        plan=roomkit.read(root/'Review/pack.json'))
    lights=roomkit.read(target/'Review/lamps.json')['lamps']
    original,combined=packcheck.Site(root),packcheck.Site(target)
    hosts=reader.verify_hosts(original,combined,lights)
    collision=len(roomcheck.geometry(root/'atlas',city,'collision'))
    decoded={k:reader.inspect(site,lights,report[k],collision) for k,site in
             [('modular',original),('packed',combined)]}
    return dict(scope='Temporary clean joined street. Twelve actual lights on. Offline NIF proof only.',
                hashes=hashes,writer=corner_cost.digest(export.writer),fixtures=lights,carriers=hosts,
                decoded=decoded,readback=report['readback'],cameras=report['cameras'],
                lod=report['objectLod']['staged'],
                gridCuts={k:report['lights'][k] for k in ('cuts','cutShapes','midCuts','midCutShapes')})

def build(root,out,preview=False,joined=True,pack=False):
    lib,rows,endpoints=construction(joined=joined)
    city,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    report=dict(trianglesNearFar=counts,layout=rows,sourceHashes={str(path.relative_to(Path.cwd())):sha(path) for path in (Path.cwd()/'kits/thornmarsh/factor_back.py',Path.cwd()/'kits/thornmarsh/factor_link.py',Path.cwd()/'kits/thornmarsh/factor_landing.py',Path(__file__).resolve())})
    if not preview:report['checks']=measure(root,city,endpoints)
    views=dict(street=VIEWS['corner'],foot=[p(-4.8,-7.8,1.65-RISE),p(-4.8,0,2.05),32],
               back=[p(-16,19,14.2),p(1.,3.,2.9),31],
               apron=[p(-4.8,-6.05,1.65-RISE),p(.5,-1.1,.85),34])
    report.update(capture(root,views,out,preview))
    (out/'views.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    if pack:
        exported=pack_sample(root,city,views,report)
        (out/'packed.json').write_text(json.dumps(exported,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--preview',type=Path)
    ap.add_argument('--without-link',action='store_true')
    ap.add_argument('--pack',action='store_true')
    args=ap.parse_args()
    if args.preview:args.preview.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        build(Path(tmp),args.preview or HERE,bool(args.preview),not args.without_link,args.pack)

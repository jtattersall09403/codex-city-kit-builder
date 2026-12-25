"""Physical three-height inert shelf proof in two existing room atlases.

Never alter or claim the superseded room design. Copy exactly, append a fixed
STAT in a separate selected, measured wall bay; preserve all native reserves.
"""
import argparse,hashlib,json,math,shutil
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,Point,LineString
import roomkit,roomcheck,clearance,thorn_rooms
from fabric import frame
from fixed_counter_trial import geometry,scene,down,transform
from cistern_probe import hits,digest
import dres_ledger_shelf as stock
from functools import partial

MATS=Path('work/Thorn/materials')
ROOMS=Path('work/Thorn/atlas/rooms')
def polygon(w,d,pose,expand=0):
    return Polygon(transform([[-w/2-expand,-d/2-expand],[w/2+expand,-d/2-expand],[w/2+expand,d/2+expand],[-w/2-expand,d/2+expand]],pose))

def surface_points(surface):
    a,b=np.array(surface['polygons'][0]).min(0),np.array(surface['polygons'][0]).max(0)
    return np.array([[x,y] for x in np.linspace(a[0],b[0],17) for y in np.linspace(a[1],b[1],9)])

def candidates(folder,record,model,key,level,preferred):
    a=folder/'atlas';w=stock.SIZES[key];d=stock.DEPTH
    tris={l:geometry(a,model,l) for l in ('0','1','collision')}
    scenes={k:scene(t) for k,t in tris.items()}
    bounds={k:(t.min(1),t.max(1)) for k,t in tris.items()}
    def near_box(t,k,c,R,r):
        # exact transformed SAT follows a cheap conservative world AABB
        a=abs(R)@r;lo,hi=bounds[k];mask=((lo<=c+a)&(hi>=c-a)).all(1)
        return clearance.triangles((t[mask]-c)@R,r).any()
    bound=np.concatenate([tris['0'].min(axis=(0,1))[None],tris['0'].max(axis=(0,1))[None]])
    protected=[Point(p[:2]).buffer(.50) for p in [record['arrival'],*record['checks'].values()] if abs(p[2]-level)<.25]
    protected.extend(LineString([a[:2],b[:2]]).buffer(.50) for line in record['routes'].values() for a,b in zip(line[:-1],line[1:]) if abs(a[2]-level)<.25 and abs(b[2]-level)<.25)
    poses=[]
    # Use real room bounds only for search ranges, verify actual surfaces.
    for ax in (0,1):
        for s in (-1,1):
            angle=-s*math.pi/2 if ax==0 else (0 if s>0 else math.pi)
            wall=bound[1 if s>0 else 0,ax]-s*.17
            for inset in np.arange(-.10,.92,.06):
                for along in np.arange(bound[0,1-ax]+1.1,bound[1,1-ax]-1.05,.32):
                    p=[0.,0.,level,angle];p[ax]=float(wall-s*(d/2+inset));p[1-ax]=float(along);poses.append(p)
    poses.sort(key=lambda p:np.linalg.norm(np.array(p[:2])-preferred))
    sample_feet=np.array([[x,y] for x in np.linspace(-w/2+.05,w/2-.05,9) for y in np.linspace(-.16,.16,5)])
    from collections import Counter
    refusals=Counter()
    for pose in poses:
        P=polygon(w,d,pose,.02)
        user=transform([[0,-.76]],pose)[0];Up=polygon(.916,.916,[*user,pose[2],pose[3]],.02)
        preexisting=[polygon(r['extent'][0],r['extent'][1],r['position']) for r in record['reserves'] if abs(r['position'][2]-level)<.20]
        if any(P.intersects(p) for p in protected):refusals['protected route or station']+=1;continue
        if any(P.intersects(p) or Up.intersects(p) for p in preexisting):refusals['reserve']+=1;continue
        # User must be able to use the front, and no shell or route may be buried.
        if any(near_box(t,k,np.array(pose[:3])+[0,0,1.08],frame(pose[3]),np.array([w/2+.012,d/2+.016,1.035])) for k,t in tris.items()):refusals['shell or user box']+=1;continue
        if any(near_box(t,k,np.array([*user,level+.95]),np.eye(3),np.array([.458,.458,.91])) for k,t in tris.items()):refusals['shell or user box']+=1;continue
        # The whole back should have actual wall material behind it. The
        # nearest surface is checked at three heights and five x positions.
        sample=np.array([[x,d/2+.018,z] for x in np.linspace(-w/2+.06,w/2-.06,5) for z in (.38,1.03,1.77)])
        s=scenes['0'][0];P0=sample@frame(pose[3]).T+pose[:3]
        back=hits(s,P0,frame(pose[3])@[0,1,0])
        if np.any(back>.22) or not np.isfinite(back).all() or back.min()<.002 or back.max()-back.min()>.10:refusals['backing']+=1;continue
        try:floors={k:down(v[0],transform(sample_feet,pose),level+.10) for k,v in scenes.items()}
        except ValueError:refusals['floor missing']+=1;continue
        floor=np.concatenate(list(floors.values()))
        if abs(floor.mean()-level)>.04 or floor.max()-floor.min()>.024:refusals['floor grade']+=1;continue
        # Seats and users have independent support datums. The actual walking
        # surface in the user box can stand higher than the shelf feet.
        user_xy=np.array([[user[0]+x,user[1]+y] for x in np.linspace(-.46,.46,13) for y in np.linspace(-.46,.46,13)])
        try: uf={k:down(v[0],user_xy,level+.10) for k,v in scenes.items()}
        except ValueError:refusals['user floor missing']+=1;continue
        ufa=np.concatenate(list(uf.values()))
        if ufa.max()-ufa.min()>.025:refusals['user floor grade']+=1;continue
        pose[2]=float(floor.max())
        return pose,dict(userFloorMin=float(ufa.min()),userFloorMax=float(ufa.max()),userFloorRays=len(ufa),backingMin=float(back.min()),backingMax=float(back.max()),backingRays=len(back),
                         floorMin=float(floor.min()),floorMax=float(floor.max()),floorRays=len(floor)),floors
    raise ValueError(('no measured shelf wall bay',record['shell'],level,refusals))

def run_one(out,host,key,level,preferred):
    orig=ROOMS/host;folder=out/host
    from paving_freshness import audit
    base=audit(orig)
    if not base['clear']:raise ValueError(('stale or inconsistent room floor',base))
    roomkit.write(out/(host+'-base.json'),base)
    shutil.copytree(orig,folder)
    a=folder/'atlas';record=roomkit.read(folder/'room.json');model=roomkit.read(a/'city.json')
    roomold=json.loads(json.dumps(record));modelold=json.loads(json.dumps(model))
    pose,wall,floors=candidates(folder,record,model,key,level,np.array(preferred))
    print(host,pose,wall,flush=True)
    # Bake one exact named stock; preserve existing geometry and programme.
    isolated=out/(host+'-stock')
    item,counts=roomkit.bake(isolated,stock.makers(),[[key,0,0,0,0,host,1,1,1]],roomkit.read(MATS/'index.json'))
    piece=item['pieces'][key]
    for mode in ('0','1'):
        p=a/('city'+mode+'.bin');off=p.stat().st_size
        for row in piece[mode]:row[1]+=off
        with p.open('ab') as output,(isolated/'atlas'/('city'+mode+'.bin')).open('rb') as inp:shutil.copyfileobj(inp,output)
    model['surfaces'].update(item['surfaces']);model['pieces'][key]=piece
    model['layout'].append([key,*pose,host,1,1,1]);roomkit.write(a/'city.json',model)
    assert model['layout'][:-1]==modelold['layout']
    assert all(model['pieces'][k]==v for k,v in modelold['pieces'].items())
    user=transform([[0,-.76]],pose)[0]
    access=[float(user[0]),float(user[1]),wall['userFloorMax']+.001,pose[3]+math.pi]
    tag='trial ledger shelf access'
    record['checks'][tag]=access[:3];record['reserves'].append(dict(role=tag,position=access,extent=[.916,.916,1.846]))
    itemproof=dict(id=key+'-1',purpose='provisional fixed ledger shelf trial, additional use; no confirmed placement',
                    pose=pose,owner=None if 'Riana' in host else 'House Ulvarys',ownerForm=None,actualForm=None,
                    geometry='STAT',fulfills=[],additionalUseConfirmed=False,surfaces=stock.surfaces(key),user=access,
                    sourceAtlas=digest(orig/'atlas/city.json'),userFacingRoomXYZ=(frame(pose[3])@np.array([0,1,0])).tolist(),
                    userPositionConvention='standing capsule; face +Y in stock local frame',
                    nativeRecordStatus='Unbound; separately generated static, no native interaction.')
    nfloor={k:dict(min=float(v.min()),max=float(v.max()),samples=len(v)) for k,v in floors.items()}
    measured={}
    single=dict(model,layout=[model['layout'][-1]])
    w=stock.SIZES[key]
    feet=np.array([[x,y] for x in np.linspace(-w/2+.05,w/2-.05,9) for y in np.linspace(-.16,.16,5)])
    for mode in ('0','1','collision'):
        tri=geometry(a,single,mode);S,pin=scene(tri)
        T,pin2=scene(geometry(a,model,mode))
        local=(tri-pose[:3])@frame(pose[3])
        q=np.c_[transform(feet,pose),np.full(len(feet),pose[2]-.05)]
        fh=hits(S,q,[0.,0.,1.])+pose[2]-.05
        gap=float(fh.max()-nfloor[mode]['min'])
        assert np.isfinite(fh).all() and gap<.016,(mode,gap)
        top_errors=[];ns=0
        for surf in itemproof['surfaces']:
            z=pose[2]+surf['supportZ'];xy=transform(surface_points(surf),pose);n=len(xy);ns+=n
            support=down(S,xy,z+.028)
            err=float(abs(support-z).max());top_errors.append(err)
            assert err<.0015,(mode,surf['id'],err)
            surf.setdefault('topRayRanges',{})[mode]=dict(topSamples=n,maxTopDelta=err)
            q=np.c_[xy,np.full(n,z+.006)]
            above=hits(T,q,[0.,0.,1.])+.006
            assert np.isfinite(above).all() and above.min()>.31,(mode,surf['id'],above.min())
            surf.setdefault('overheadRayRanges',{})[mode]=dict(samples=n,minClearHeight=float(above.min()),maxClearHeight=float(above.max()))
        measured[mode]=dict(triangles=len(tri),bounds=[local.min(axis=(0,1)).tolist(),local.max(axis=(0,1)).tolist()],
                             topSamples=ns,maxTopDelta=max(top_errors),footSamples=len(feet),maxPossibleFootGap=gap)
    for surf in itemproof['surfaces']:
        surf['clearHeightMetres']=min(x['minClearHeight'] for x in surf['overheadRayRanges'].values())
        surf['roomPolygons']=[(np.asarray(p)@frame(pose[3]).T+pose[:3]).tolist() for p in surf['polygons']]
        surf['roomSupportZ']=pose[2]+surf['supportZ']
    record.setdefault('fixedFurnishings',[]).append(itemproof)
    record['triangles']=[a+b for a,b in zip(record['triangles'],counts)]
    record['boxes']+=len(piece['hulls']);record['revision']=roomcheck.digest([a/n for n in ('city.json','city0.bin','city1.bin')])
    assert all(r in record['reserves'] for r in roomold['reserves'])
    assert record['routes']==roomold['routes'] and record['lights']==roomold['lights']
    record['enclosure']=roomkit.enclosure(folder,record,model)
    record['visibility']=thorn_rooms.visibility(folder,model,record) if 'Ulvarys' in host else record.get('visibility')
    roomkit.write(folder/'room.json',record)
    c=clearance.inspect(out,record,.003);roomkit.write(folder/'clearance.json',c)
    assert c['status']=='clear',c['blocked']
    itemproof['measurements']=dict(floors=nfloor,assembled=measured,clearance=c['status'],wall=wall)
    # Same camera geometry for both visual streams. Add user-height view and close reverse.
    def world(local):return (frame(pose[3])@np.array(local)+pose[:3]).tolist()
    record['views'].update(LedgerShelf=[world([-.56,-2.80,1.43]),world([0,-.13,1.08]),26],
                           ShelfJoints=[world([.67,-1.20,1.2]),world([0,-.16,.88]),26],
                           ShelfCrown=[world([.38,-1.68,1.70]),world([0,-.16,1.72]),34],
                           ShelfBase=[world([-.38,-1.55,.74]),world([0,-.16,.29]),34])
    roomkit.write(folder/'room.json',record)
    print(key,[x['clearHeightMetres'] for x in itemproof['surfaces']],measured,flush=True)
    return record

def run(out):
    out.mkdir(exist_ok=False,parents=True)
    primary=run_one(out,'HomeThorn_Ulvarys','DresLedgerShelfCompact',.017,[7.1,2.1])
    alt=run_one(out,'HomeThorn_Riana','DresLedgerShelfCompact',.017,[4.1,2.1])
    jobs={r['shell']:r for r in (primary,alt)}
    roomkit.write(out/'index.json',jobs)
    rc=roomcheck.run(out,out/'Review/roomcheck',force=True)
    assert rc['clear']==len(jobs),rc
    thorn_rooms.occupied(out,jobs)
    print('two actual room contexts and all old user reservations retained')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--rooms',type=Path,required=True);a=p.parse_args();ROOMS=a.rooms.resolve();run(a.out.resolve())

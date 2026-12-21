"""Append permanent inert counter samples to immutable measured rooms and audit them.

Use actual current room atlas; no modification of the source room. The alternate
Ulvarys ledger nook is a physical trial of a rotated narrower repeat; it does not
install an additional quest use or alter the letter/strongbox roles.
"""
from pathlib import Path
import argparse, hashlib, json, math, shutil, tempfile
from copy import deepcopy

import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import roomcheck, roomkit, clearance, housing, thorn_rooms
from fabric import frame
import dres_fittings as stock

def read(p):
    return json.loads(p.read_text())
def write(p,obj):
    roomkit.write(p,obj)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def geometry(atlas,model,level):
    if level=='collision':return roomcheck.geometry(atlas,model,'collision')
    data=np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    arrays=[]
    for key,x,y,z,a,host,*scale in model['layout']:
        R=frame(a)*np.asarray(scale)
        for mat,off,n in model['pieces'][key][str(level)]:
            p=data[off//32:off//32+n,:3]@R.T+[x,y,z]
            arrays.append(p.reshape(-1,3,3))
    return np.ascontiguousarray(np.concatenate(arrays),dtype='f')

def scene(tri):
    s=EmbreeScene();keep=TriangleMesh(s,np.ascontiguousarray(tri,dtype='f'))
    return s,keep

def down(s,xy,z):
    o=np.column_stack((xy,np.full(len(xy),z))).astype('f')
    d=np.tile(np.array([[0,0,-1]],dtype='f'),(len(o),1))
    hit=s.run(np.ascontiguousarray(o),d,output=1)
    if (hit['geomID']<0).any():
        raise ValueError('No supporting surface under actual sample')
    return z-hit['tfar']

def transform(xy,pose):
    return np.asarray(xy)@frame(pose[3])[:2,:2].T+pose[:2]

def local_grids(key):
    w,d,h=stock.SIZES[key]
    feet=np.array([[s*(w/2-.235)+dx,.012+dy] for s in (-1,1)
                   for dx in np.linspace(-.15,.15,7)
                   for dy in np.linspace(-(d-.15)/2+.04,(d-.15)/2-.04,6)])
    p=stock.surface(key)['polygons'];tops=[]
    for poly in p:
        a,b=np.array(poly).min(0),np.array(poly).max(0)
        tops.extend([[x,y] for x in np.linspace(a[0],b[0],11) for y in np.linspace(a[1],b[1],5)])
    return feet,np.array(tops)

def trial(root,old,meta,host,stockkey,pose,fulfilled):
    name='HomeThorn_'+host;source=old/name;folder=root/name
    shutil.copytree(source,folder)
    atlas=folder/'atlas';model=read(atlas/'city.json')
    record=read(folder/'room.json')
    baseline=deepcopy(record)
    base=deepcopy(model)
    dims=stock.SIZES[stockkey];w,d,h=dims
    feet,tops=local_grids(stockkey)
    floorpoints=transform(feet,pose)
    basez=pose[2]
    floors={}
    for mode in ('0','collision','1'):
        sc,pin=scene(geometry(atlas,base,mode))
        f=down(sc,floorpoints,basez+.095)
        floors[mode]=dict(min=float(f.min()),max=float(f.max()),samples=len(f))
    # The lower foot is deliberately sunk by 12 mm into the measured floor.
    # Seat to the highest base among visual and collision, keeping the actual
    # max and min discrepancy small enough to avoid buried or hovering feet.
    pose[2]=max(x['max'] for x in floors.values())
    assert max(x['max'] for x in floors.values())-min(x['min'] for x in floors.values())<=.028
    domestic=host=='Canal25'
    if domestic:
        assert stockkey==stock.LEDGER and fulfilled is None
        assert record['programme']['trade']=='home' and record['programme']['tradition']=='dres'
        assert record['revision']==roomcheck.digest([atlas/n for n in ('city.json','city0.bin','city1.bin')])
        # Lower the sunk foot to the collision floor as well as the visual tile.
        pose[2]=min(pose[2],floors['collision']['min']+.012)
    # Old room mesh must be clear above the base. A compact conservative
    # object bounding box witnesses any hidden collision, floor excluded.
    for mode in ('0','collision','1'):
        t=geometry(atlas,base,mode);local=(t-pose[:3])@frame(pose[3])
        c=np.array([0,0,.51]);r=np.array([w/2+.009,d/2+.009,.489])
        if clearance.triangles(local-c,r).any():
            raise ValueError(('Object conflicts with old shell',host,mode))
    # Bake through the workshop atlas writer, then append the stock streams
    # at the actual byte offsets. Preserve every existing piece and placement.
    with tempfile.TemporaryDirectory() as td:
        st=Path(td)
        fixture,counts=roomkit.bake(st,stock.makers(),
                    [[stockkey,0,0,0,0,host,1,1,1]],meta)
        piece=deepcopy(fixture['pieces'][stockkey])
        for level in ('0','1'):
            p=atlas/f'city{level}.bin';off=p.stat().st_size
            for row in piece[level]:row[1]+=off
            with p.open('ab') as out,(st/'atlas'/f'city{level}.bin').open('rb') as src:
                shutil.copyfileobj(src,out)
        model['surfaces'].update(fixture['surfaces'])
        model['pieces'][stockkey]=piece
    model['layout'].append([stockkey,*pose,host,1,1,1])
    assert model['layout'][:-1]==base['layout']
    assert all(model['pieces'][key]==value for key,value in base['pieces'].items())
    write(atlas/'city.json',model)
    # Record the precise fulfilled static reserve and a distinct physical
    # use approach. Future authored native records remain unchanged.
    if fulfilled:
        matches=[r for r in record['reserves'] if r['role']==fulfilled]
        assert len(matches)==1
        record['reserves'].remove(matches[0])
    else:matches=[]
    actorxy=transform([[0,-d/2-.504]],pose)[0]
    actorlabel='counter reading edge access' if fulfilled else 'trial loft ledger access'
    access=[float(actorxy[0]),float(actorxy[1]),pose[2],pose[3]+math.pi]
    if not domestic:
        record['reserves'].append(dict(role=actorlabel,position=access,extent=[.916,.916,1.846]))
        record['checks'][actorlabel]=access[:3]
    permanent=dict(id=stockkey+'-1',purpose=fulfilled or 'alternate provisional ledger review nook',
                   pose=pose,owner='House Ulvarys' if host=='Ulvarys' else None,
                   ownerForm=None,actualForm=None,geometry='STAT',fulfills=matches,
                   additionalUseConfirmed=bool(fulfilled),surface=stock.surface(stockkey),user=access,
                   sourceAtlas=sha(source/'atlas/city.json'),
                   userFacingRoomXYZ=(frame(pose[3])@np.array([0,1,0])).tolist(),
                   userPositionConvention='standing capsule; face +Y in stock local frame',
                   nativeRecordStatus='Unbound: integration to create a STAT; no FURN/CONT semantics.')
    if domestic:
        # Test the standing space without assigning a household, actor or use.
        permanent.update(purpose='provisional domestic writing surface',user=None)
        for key in ('userFacingRoomXYZ','userPositionConvention'):
            del permanent[key]
        probe=dict(position=access,extent=[.916,.916,1.846])
        assert all(clearance.pair(probe,r)<=0 for r in clearance.reservations(record))
        permanent['approachProbe']=dict(**probe,clearStreams=[])
    permanent['surface']['roomPolygons']=[(np.asarray(p)@frame(pose[3]).T+pose[:3]).tolist()
                                            for p in permanent['surface']['polygons']]
    permanent['surface']['roomSupportZ']=pose[2]+h
    record.setdefault('fixedFurnishings',[]).append(permanent)
    record['triangles']=[a+b for a,b in zip(record['triangles'],counts)]
    record['boxes']+=len(piece['hulls'])
    record['revision']=roomcheck.digest([atlas/n for n in ('city.json','city0.bin','city1.bin')])
    assert record['transform']==baseline['transform']
    assert record['routes']==baseline['routes']
    assert record['lights']==baseline['lights']
    assert all(r in record['reserves'] for r in baseline['reserves'] if r not in matches)
    # Verify real assembled support top and feet on both render streams and
    # collision. Record sampled floor contact separately from bounding boxes.
    measured={}
    for level in ('0','1','collision'):
        # Isolate just stock in the same local frame; take actual cast bounds.
        single=dict(model,layout=[model['layout'][-1]])
        t=geometry(atlas,single,level)
        local=(t-pose[:3])@frame(pose[3]);extent=local.reshape(-1,3)
        lower=extent.min(0);upper=extent.max(0)
        if level!='collision':
            # Slight bead projection; actual footprint still fits the reserve.
            assert np.all(np.abs(lower[:2])<=[w/2+.013,d/2+.013])
            assert np.all(upper[:2]<=[w/2+.013,d/2+.013])
        sf,pin=scene(t)
        z=down(sf,transform(tops,pose),pose[2]+1.2)
        topdelta=np.max(np.abs(z-pose[2]-h))
        assert topdelta<=.0015,(level,topdelta)
        # Upward query through grounded pier samples. The first hit on
        # fixture foot should be strictly at or below the old supporting floor.
        q=np.column_stack((floorpoints,np.full(len(feet),pose[2]-.05))).astype('f')
        direct=np.tile(np.array([[0,0,1]],dtype='f'),(len(feet),1))
        hit=sf.run(np.ascontiguousarray(q),direct,output=1)
        assert (hit['geomID']>=0).all()
        foot_z=pose[2]-.05+hit['tfar']
        worst=float(foot_z.max()-floors[level]['min'])
        assert worst<=.015,(level,worst)
        measured[level]=dict(triangles=len(t),bounds=[lower.tolist(),upper.tolist()],
                             topSamples=len(z),maxTopDelta=float(topdelta),
                             footSamples=len(foot_z),maxPossibleFootGap=worst)
    # Clearance above support polygons from actual full assembled meshes.
    above={}
    q=np.column_stack((transform(tops,pose),np.full(len(tops),pose[2]+h+.006))).astype('f')
    for mode in ('0','1','collision'):
        assembled=geometry(atlas,model,mode)
        if domestic:
            c,r,R=clearance.box(probe)
            floor=np.array([0,0,.0015])
            assert not clearance.triangles((assembled-c)@R-floor,r-floor).any(),mode
            permanent['approachProbe']['clearStreams'].append(mode)
        sc,pin=scene(assembled)
        direct=np.tile(np.array([[0,0,1]],dtype='f'),(len(q),1))
        hit=sc.run(np.ascontiguousarray(q),direct,output=1)
        assert (hit['geomID']>=0).all()
        space=hit['tfar']+.006
        assert space.min()>=.65,(host,mode,space.min())
        above[mode]=dict(samples=len(q),minClearHeight=float(space.min()),maxClearHeight=float(space.max()))
    permanent['surface']['clearHeightMetres']=min(v['minClearHeight'] for v in above.values())
    permanent['surface']['overheadRayRanges']=above
    record['enclosure']=roomkit.enclosure(folder,record,model)
    if host=='Ulvarys':
        record['visibility']=thorn_rooms.visibility(folder,model,record)
    write(folder/'room.json',record)
    clear=clearance.inspect(root,record,.003)
    write(folder/'clearance.json',clear)
    assert clear['status']=='clear',clear['blocked']
    permanent['measurements']=dict(floors=floors,assembled=measured,clearance=clear['status'])
    write(folder/'room.json',record)
    return record

def run(old,materials,root):
    root.mkdir(exist_ok=False,parents=True)
    meta=read(materials/'index.json')
    r=trial(root,old,meta,'Riana',stock.READING,[-3.2,-3.91,.017,math.pi],'reading desk')
    u=trial(root,old,meta,'Ulvarys',stock.LEDGER,[7.12,-3.2,3.409,-math.pi/2],None)
    jobs={'Riana':r,'Ulvarys':u}
    write(root/'index.json',jobs)
    rc=roomcheck.run(root,root/'Review/roomcheck',force=True)
    assert rc['clear']==len(jobs),rc
    thorn_rooms.occupied(root,jobs)
    print('Both fixed stocks clear; occupied room, all original reserves and use stations tested.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline',type=Path);p.add_argument('materials',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--canal25',action='store_true',help='isolated domestic trial against the east recess')
    q=p.parse_args()
    if q.canal25:
        q.output.mkdir(exist_ok=False,parents=True)
        job=trial(q.output,q.baseline,read(q.materials/'scales.json'),'Canal25',
                  stock.LEDGER,[4.04,-1.6,0,-math.pi/2],None)
        jobs={'Canal25':job}
        write(q.output/'index.json',jobs)
        rc=roomcheck.run(q.output,q.output/'Review/roomcheck',force=True)
        assert rc['clear']==1,rc
        thorn_rooms.occupied(q.output,jobs)
    else:
        run(q.baseline,q.materials,q.output)

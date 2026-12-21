"""Independent ray audit of actual assembled room geometry, not generator hull declarations."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, math, os
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from fabric import Fabric, frame
import homestead, roomcheck, leaf_transfer


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def old_default(meta,source):
    spec=importlib.util.spec_from_file_location('original_homestead',source)
    old=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    result={}
    # Exercise a rank-2 glazed bay, shutter/guard and door in both cuts.
    # The whole geometry buffer, sockets, and hulls must be byte-identical.
    with leaf_transfer.construction(meta) as material:
        for lod in (0,1):
            for c in ('W','G','D'):
                f1,f2=Fabric('OriginalGideon',lod),Fabric('OriginalGideon',lod)
                old.bay(f1,c,'ochre',rank=2,brace=True)
                homestead.bay(f2,c,'ochre',rank=2,brace=True)
                a,b=f1.pack(material),f2.pack(material)
                assert list(a)==list(b) and all(np.array_equal(a[k],b[k]) for k in a)
                assert f1.hulls==f2.hulls and f1.sockets==f2.sockets
                result[f'{c}:{lod}']=dict(triangles=sum(len(v)//3 for v in a.values()),bytesIdentical=True)
        for lod in (0,1):
            for m in ('clay','flags'):
                f1,f2=Fabric('OriginalGideonFloor',lod),Fabric('OriginalGideonFloor',lod)
                old.paving(f1,3.2,1.6,m)
                homestead.paving(f2,3.2,1.6,m)
                a,b=f1.pack(material),f2.pack(material)
                assert list(a)==list(b) and all(np.array_equal(a[k],b[k]) for k in a)
                assert f1.hulls==f2.hulls and f1.sockets==f2.sockets
                result[f'floor-{m}:{lod}']=dict(triangles=sum(len(v)//3 for v in a.values()),bytesIdentical=True)
    return result

def geom(atlas,model,stage):
    if stage=='collision':
        return roomcheck.geometry(atlas,model,'collision')
    level=int(stage)
    src=np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    out=[]
    for k,x,y,z,a,g,*scale in model['layout']:
        f=frame(a);ss=np.asarray(scale)
        for _,i,n in model['pieces'][k][str(level)]:
            out.append((src[i//32:i//32+n,:3]@(f*ss).T+[x,y,z]).reshape(-1,3,3))
    return np.ascontiguousarray(np.concatenate(out),dtype='f')

def scene(atlas,model,stage):
    tri=geom(atlas,model,stage)
    s=EmbreeScene();t=TriangleMesh(s,tri)
    return s,t

def hit(s,ori,rot,xyz,direction):
    p=np.ascontiguousarray(np.asarray(xyz)@rot.T+ori,dtype='f')
    d=np.ascontiguousarray(np.tile(np.asarray(direction)@rot.T,(len(p),1)),dtype='f')
    h=s.run(p,d,output=1)
    return h['tfar'],h['geomID']>=0

def gaps(samples,step):
    bad=np.flatnonzero(samples)
    if not len(bad):return 0
    return max(len(chunk)*step for chunk in np.split(bad,np.flatnonzero(np.diff(bad)>1)+1))

def paving_materials(atlas,model,W,D):
    """Compare actual exported floor stream rays at matching metre datums."""
    grid=np.array([[(i+.25)*.4-W,(j+.5)*.4-D,.055]
                   for i in range(round(W*2/.4)) for j in range(round(D*2/.4))],dtype='f')
    results=[]
    for level in (0,1):
        src=np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
        s,pins,mats=EmbreeScene(),[],[]
        for key,x,y,z,a,g,*scale in model['layout']:
            for mat,i,n in model['pieces'][key][str(level)]:
                xyz=src[i//32:i//32+n,:3]@(frame(a)*scale).T+[x,y,z]
                pins.append(TriangleMesh(s,np.ascontiguousarray(xyz.reshape(-1,3,3),dtype='f')))
                mats.append(mat)
        out=s.run(grid,np.tile(np.array([0,0,-1],dtype='f'),(len(grid),1)),output=1)
        assert (out['geomID']>=0).all()
        results.append((np.array(mats)[out['geomID']],out['tfar']))
    a,b=results
    floor=np.isin(a[0],('fired','smoked'))&np.isin(b[0],('fired','smoked'))
    return dict(probes=len(grid),floorBoth=int(floor.sum()),matched=int((a[0][floor]==b[0][floor]).sum()),
           near={str(m):int(n) for m,n in zip(*np.unique(a[0],return_counts=True))},
           mid={str(m):int(n) for m,n in zip(*np.unique(b[0],return_counts=True))},
           maxHeightDelta=float(np.max(np.abs(a[1][floor]-b[1][floor]))))


def run(host,SITE,TRIAL):
    folder=TRIAL/f'HomeThorn_{host}'
    source=SITE/'atlas/rooms'/folder.name
    atlas=folder/'atlas'
    model=json.loads((atlas/'city.json').read_text())
    before=json.loads((source/'atlas/city.json').read_text())
    room=json.loads((folder/'room.json').read_text())
    old=json.loads((source/'room.json').read_text())
    key=folder.name
    assert room['transform']==old['transform']
    seating={}
    assert len(room['reserves'])==len(old['reserves'])
    for a,b in zip(room['reserves'],old['reserves']):
        assert a['role']==b['role'] and a['extent']==b['extent']
        assert a['position'][:2]+a['position'][3:]==b['position'][:2]+b['position'][3:]
        delta=a['position'][2]-b['position'][2]
        assert abs(delta)<.003
        seating[a['role']]=delta
    assert room['lights']==old['lights']
    sockets=model['pieces'][key]['sockets']
    previous=before['pieces'][key]['sockets']
    assert len(sockets)==len(previous)
    for a,b in zip(sockets,previous):
        if a!=b:
            assert a[0].startswith('reserve-') and a[:3]+a[4:]==b[:3]+b[4:]
            assert abs(a[3]-b[3])<.003
    masks=room['programme']['walls'];W=len(masks[0][0])*1.6;D=len(masks[0][1])*1.6
    before_tri,after_tri=old['triangles'],room['triangles']
    r=dict(trianglesBefore=before_tri,trianglesAfter=after_tri,hullsBefore=len(before['pieces'][key]['hulls']),hullsAfter=len(model['pieces'][key]['hulls']),unchangedDoor=True,unchangedReservePlan=True,seatingChangesMetres=seating,unchangedLights=True,unchangedStructuralSockets=True,stages={},hashes={p.name:sha(p) for p in atlas.glob('city*')})
    for stage in ('0','1','collision'):
        s,pin=scene(atlas,model,stage);rows=[]
        for level,edges in enumerate(masks):
            for side,mask in enumerate(edges):
                rot=frame(side*math.pi/2)
                for i,c in enumerate(mask):
                    local=np.array([(i-(len(mask)-1)/2)*3.2,-(W if side%2 else D),level*homestead.H])
                    ori=rot@local
                    door=c=='D'
                    if c not in ('D','W'):continue
                    spring=2.49 if door else 2.655
                    centre=(.861 if door else .704)+.095
                    for sign in (-1,1):
                        x=sign*centre
                        dz=.004
                        zs=np.arange(.025,spring-.009,dz)
                        pts=np.column_stack((np.full(len(zs),x),np.full(len(zs),.49),zs))
                        t,valid=hit(s,ori,rot,pts,(0,-1,0))
                        front=.49-t
                        bad=~valid|(front<.165)
                        # Raw visual gaps between beveled blocks are expected.
                        error=gaps(bad,dz)
                        # A valid rear stair can pass in front of a pilaster;
                        # these local probes start inside the narrow wall band.
                        feet=np.array([[x,.212,.025],[x-.042,.212,.025],[x+.042,.212,.025]])
                        ft,ok=hit(s,ori,rot,feet,(0,0,-1))
                        # A jamb begins flush at floor level, and the paving
                        # supports the same footprint.
                        # Separate nearby exposed floor witness.
                        floorpts=np.array([[x,.31,.055],[x-.042,.31,.055],[x+.042,.31,.055]])
                        floor,okfloor=hit(s,ori,rot,floorpts,(0,0,-1))
                        floorz=.055-floor[okfloor]
                        # Springers bear on impost, checked through both cuts.
                        if stage!='collision':
                            archz=np.arange(spring-.012,spring+.045,.003)
                            ax=sign*((.861 if door else .704)+.06)
                            archpts=np.column_stack((np.full(len(archz),ax),np.full(len(archz),.49),archz))
                            at,av=hit(s,ori,rot,archpts,(0,-1,0))
                            archgap=gaps(~av|(.49-at<.146),.003)
                        else:archgap=None
                        rows.append(dict(level=level,side=side,bay=i,opening=c,sign=sign,
                                minimumProjection=float(np.min(front[valid])),maxJointGapMetres=error,
                                baseDistance=[float(v) for v in ft[ok]],adjacentFloorZ=floorz.tolist(),archSpringGap=archgap,misses=int((~valid).sum())))
        # Maximum run can identify previously hidden joints; retain all.
        r['stages'][stage]=dict(jambs=len(rows),worstGap=max(row['maxJointGapMetres'] for row in rows),maxBaseDistance=max(max(row['baseDistance'],default=0) for row in rows),emptyBase=sum(not row['baseDistance'] for row in rows),maxArchGap=max((row['archSpringGap'] or 0 for row in rows)),misses=sum(row['misses'] for row in rows),examples=rows)
    r["floorCorrespondence"]=paving_materials(atlas,model,W,D)
    for stage, measured in r['stages'].items():
        assert measured['emptyBase'] == measured['misses'] == 0, (key,stage,measured)
        assert measured['worstGap'] <= .012 and measured['maxArchGap'] <= .012
        assert measured['maxBaseDistance'] <= .029
    floor=r["floorCorrespondence"]
    assert floor['matched'] == floor['floorBoth'] and floor['maxHeightDelta'] <= .001
    return r

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('site',type=Path,help='Original measured site before arch repair')
    p.add_argument('trial',type=Path,help='Trial room-set directory')
    p.add_argument('--original-homestead',type=Path,required=True)
    args=p.parse_args()
    report={'defaultGideon':old_default(json.loads((args.site/'materials/index.json').read_text()),args.original_homestead),
            'originalHomesteadSHA256':sha(args.original_homestead),
            'rooms':{host:run(host,args.site,args.trial) for host in ('Riana','Ulvarys','Canal25')}}
    print(json.dumps(report,indent=1))

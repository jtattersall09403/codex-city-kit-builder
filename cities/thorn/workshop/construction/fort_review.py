"""L1-01 isolated fort masonry fixture. Run from workshop root.
Baseline and revised source import selected explicitly on PYTHONPATH.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys,json,argparse,hashlib,os
os.environ.setdefault("KIT_PROFILE","game")
os.environ.setdefault("SOIL_PLAN","cities/thorn/soil.json")
import numpy as np
import watchfort
import roomkit,thorn_lens,roomcheck
from fabric import frame
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

MATS=Path('work/Thorn/materials')
META=roomkit.read(MATS/'index.json')
VIEWS={
 'street':[[-1,-24,1.7],[5.8,0,4.5],33.],
 'slit':[[16.1,-6.45,5.45],[16.1,-2.08,5.45],48.],
 'reverse':[[18.6,12.2,2.25],[14.5,0,4.32],37.],
 'alternate':[[.8,-13.5,1.67],[1.,0,3.5],36.],
 'distant':[[-20,-82,3.7],[5.8,0,4.5],48.],
}

def ground(f):
    f.box('setts',3,0,-.16,32,20,.3,.008,True)

def fixtures(alternate=False):
    lib,rows={},[]
    watchfort.assemble(lib,lambda *r:None)
    lib['MothReviewGround']=ground
    def row(k,x,y=0,z=0,a=0):
        rows.append([k,x,y,z,a,'Drill pavement' if k=='MothReviewGround' else 'Gatehouse',1,1,1])
    row('MothReviewGround',0)
    if alternate:
        row('MothWater',0)
        row('MothReturn',5.75)
        row('MothTower',9.5,a=np.pi/2)
    else:
        row('MothWatch',0)
        row('MothBay',8)
        row('MothBay',12)
        row('MothTower',16.1)
    return lib,rows

def mesh_scene(tri):
    s=EmbreeScene(); m=TriangleMesh(s,np.ascontiguousarray(tri,dtype='f'));return s,m

def read_cut(atlas,model,key,level):
    data=np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    return np.concatenate([data[i//32:i//32+n,:3].reshape(-1,3,3) for _,i,n in model['pieces'][key][str(level)]])

def physical(atlas,model,alternate,expect_recess):
    gate='MothWater' if alternate else 'MothWatch'
    report={'gate':gate,'independent':{}}
    for level in (0,1):
        a=read_cut(atlas,model,gate,level)
        row=next(r for r in model['layout'] if r[0]==gate)
        # Whole aperture tested by a broad band of straight through rays;
        # real triangle stream at actual settled datum, independent from API.
        x=np.linspace(-1.97 if alternate else -3.28,1.97 if alternate else 3.28,43)
        z=np.linspace(.12,2.42 if alternate else 3.55,29)
        X,Z=np.meshgrid(x,z);p=np.column_stack((X.ravel(),np.full(X.size,-7),Z.ravel())).astype('f')
        directions=np.tile([0,1,0],(len(p),1)).astype('f')
        c=roomcheck.geometry(atlas,dict(model,layout=[row]),'collision')
        r={}
        for mode,tri in (('render',a),('collision',c)):
            s,h=mesh_scene(tri)
            hit=s.run(p,directions,output=1)
            blocked=(hit['geomID']>=0)&(hit['tfar']<14)
            r[mode]=dict(rays=len(p),blocked=int(blocked.sum()),bounds=[tri.min((0,1)).tolist(),tri.max((0,1)).tolist()],triangles=len(tri))
            assert not blocked.any(),(gate,level,mode,int(blocked.sum()))
        # At actual join, prove common solid region through the overlapping
        # base/masonry, independent of top merlon visual forms.
        tower=read_cut(atlas,model,'MothTower',level)
        row=next(r for r in model['layout'] if r[0]=='MothTower')
        tw=tower@frame(row[4]).T+np.asarray(row[1:4])
        panels=[v for v in model['layout'] if v[0] in ('MothBay','MothReturn')]
        panel=panels[-1]
        pa=read_cut(atlas,model,panel[0],level)@frame(panel[4]).T+np.asarray(panel[1:4])
        bearing=-float(tw.min((0,1))[0]-pa.max((0,1))[0])
        assert bearing>0
        # Four faces with centre and off-centre probes into arrow slits.
        xs=np.linspace(-.065,.065,5);zs=np.linspace(5.0,5.89,7)
        X,Z=np.meshgrid(xs,zs); P=np.column_stack((X.ravel(),np.full(X.size,-2.7),Z.ravel())).astype('f')
        probe={}
        for name,aa in [('south',0),('east',np.pi/2),('north',np.pi),('west',-np.pi/2)]:
            M=frame(aa); pp=(P@M.T).astype('f');V=(np.tile([0,1,0],(len(pp),1))@M.T).astype('f')
            s,h=mesh_scene(tower)
            rr=s.run(pp,V,output=1)
            assert np.all(rr['geomID']>=0)
            probe[name]=[round(float(rr['tfar'].min()),5),round(float(rr['tfar'].max()),5)]
        r['towerSlitDepthFromProbe_m']=probe
        r['towerTriangles']=len(tower);r['baseOverlap_m']=bearing;r['towerBounds_m']=[tower.min((0,1)).tolist(),tower.max((0,1)).tolist()]
        row=next(r for r in model['layout'] if r[0]=='MothTower')
        ct=roomcheck.geometry(atlas,dict(model,layout=[row]),'collision')
        ct_local=(ct-np.asarray(row[1:4]))@frame(row[4])
        r['towerCollisionTriangles']=len(ct)
        r['towerCollisionSlitDepthFromProbe_m']={}
        r['towerFlankDepthFromProbe_m']={}
        # A recess remains sheltered by surrounding real masonry and its
        # collision fill. Measure each face using the exact same probes.
        for name,aa in [('south',0),('east',np.pi/2),('north',np.pi),('west',-np.pi/2)]:
            M=frame(aa); pp=(P@M.T).astype('f');V=(np.tile([0,1,0],(len(pp),1))@M.T).astype('f')
            s,h=mesh_scene(ct_local)
            rr=s.run(pp,V,output=1)
            assert np.all(rr['geomID']>=0)
            depths=[round(float(rr['tfar'].min()),5),round(float(rr['tfar'].max()),5)]
            r['towerCollisionSlitDepthFromProbe_m'][name]=depths
            if expect_recess:
                assert depths[0]>.9,(level,name,depths)
                assert probe[name][0]>.9,(level,name,probe[name])
            flank=np.array([[x,-2.7,z] for x in [-.22,.22] for z in [5.05,5.45,5.85]],dtype='f')
            s,h=mesh_scene(tower)
            rr=s.run((flank@M.T).astype('f'),(np.tile([0,1,0],(len(flank),1))@M.T).astype('f'),output=1)
            assert np.all(rr['geomID']>=0)
            assert rr['tfar'].max()<.72
            r['towerFlankDepthFromProbe_m'][name]=[round(float(rr['tfar'].min()),5),round(float(rr['tfar'].max()),5)]
        # In the actual 40m fort, panel ends at x=18 relative to this
        # corner centre x=20. Measure joining horizontal section at
        # x=17.955, not fixture's wider shot gap, and check both independent
        # meshes across 17 elevations and 9 points through 0.8m of depth.
        p=np.array([[17.955,y,z] for y in np.linspace(-.4,.4,9) for z in np.linspace(.1,4,17)],dtype='f')
        along=np.tile([0,0,1],(len(p),1)).astype('f')
        for key,tri in [('render',tower),('collision',ct_local)]:
            s,h=mesh_scene(tri+np.array([20.,0.,0.],dtype='f'))
            rr=s.run(p,along,output=1)
            assert np.all(rr['geomID']>=0),('tower upper bearing',key)
            rr=s.run(p,-along,output=1)
            assert np.all(rr['geomID']>=0),('tower lower bearing',key)
        # Panel at centre 16m; postern return centre 16.25m. Exact overlap
        # with tower core is 90mm before bevel, not a bounding-box estimate.
        for key,tri in [('render',read_cut(atlas,model,panel[0],level)),('collision',roomcheck.geometry(atlas,dict(model,layout=[panel]),'collision')-np.asarray(panel[1:4]))]:
            s,h=mesh_scene(tri+np.array([16.25 if alternate else 16.,0.,0.],dtype='f'))
            rr=s.run(p,along,output=1)
            assert np.all(rr['geomID']>=0),('panel upper bearing',key)
            rr=s.run(p,-along,output=1)
            assert np.all(rr['geomID']>=0),('panel lower bearing',key)
        r['actualCornerSection']={'samplePoints':len(p),'keyedX':17.955,'nominalOverlap_m':.09,
            'upDownBothMeshes':True,'panelCentre':16.25 if alternate else 16.}
        report['independent'][str(level)]=r
    return report

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def render(out,baseline=False,proof_only=False):
    out.mkdir(parents=True,exist_ok=True)
    doc=dict(scope='Fort physical stock representative gate tower panel family, and alternate narrower foot postern, rotated tower and return; no site or grade claim.',
             source=digest(Path(watchfort.__file__)),profile=os.environ['KIT_PROFILE'],views={},proof={})
    for alternate in (False,True):
        lib,rows=fixtures(alternate)
        with TemporaryDirectory() as tmp:
            path=Path(tmp);city,counts=roomkit.bake(path,lib,rows,META,interior=False)
            a=path/'atlas'
            doc['proof']['postern' if alternate else 'watch']=dict(counts=counts,**physical(a,city,alternate,not baseline))
            if proof_only:continue
            views=['alternate'] if alternate else (['street','slit'] if baseline else ['street','slit','reverse','distant'])
            for key in views:
                for label,level,grey in [('near',0,False),('grey',0,True),('mid',1,False)] if key in ('street','alternate','distant') else [('near',0,False),('grey',0,True)]:
                    w=1160 if key=='street' else 950
                    im,rec=thorn_lens.render(a,VIEWS[key],w,level,grey,MATS,3,20.,soiled=not grey,sun_direction=(.39,-.74,.88))
                    name=key+'-'+label+'.jpg';file=out/name
                    im.save(file,quality=94,subsampling=0)
                    rec['imageSha256']=digest(file);doc['views'][name]=rec
                    print(name,counts,flush=True)
    (out/'receipt.json').write_text(json.dumps(doc,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--baseline',action='store_true')
    p.add_argument('--proof-only',action='store_true')
    args=p.parse_args();render(args.out,args.baseline,args.proof_only)

"""Measure rig-relative wall seating and reserve projections from native cuts."""
from read_furniture import cast,span,digest,packcheck,np,json,Path
import sys,itertools
def run(atlas,native):
    m=json.loads((atlas/'city.json').read_bytes())
    receipt=json.loads((native/'readback.json').read_bytes())
    assert all(digest(atlas/k)==v for k,v in receipt['atlas'].items())
    def decode(name,lod):
        rec=receipt['pieces'][name]['native'][lod]
        path=native/'meshes'/rec['mesh']
        assert digest(path)==rec['sha256']
        geom,col,_=packcheck.decode(path)
        return {k:v['xyz'].reshape(-1,3,3).astype(float)/70 for k,v in geom.items()},col.astype(float)/70
    report=dict(script=digest(__file__),readback=digest(native/'readback.json'),positions={},overlaps=[])
    hosts=[r[1] for r in m['layout'] if r[0]=='Stand']
    boxes={}
    for name,x,y,z,angle,_,sx,sy,sz in m['layout']:
        if name=='Stand':continue
        assert angle in [0,np.pi] and sx==sy==sz==1
        flip=-1 if angle else 1
        hx=min(hosts,key=lambda u:abs(u-x))
        r=receipt['pieces'][name]
        low,high=np.asarray(r.get('support',r)['fullBoundsMetres'])*[flip,flip,1]+[x,y,z]
        low,high=np.minimum(low,high),np.maximum(low,high)
        boxes[name]=(low,high)
        point=report['positions'][name]=dict(worldBoundsMetres=[low.tolist(),high.tolist()],
            reserveDepthMM=float(-low[1]*1000),gapToNominalWallMM=float(-high[1]*1000),minFloorZMM=float(low[2]*1000))
        if 'support' in r:continue
        pins=[s[1:4] for s in r['sockets'] if s[0]=='wall-pin']
        if name=='DresTallyMat': pins=[[s*.485,0,.63] for s in [-1,1]]
        assert pins and y==0
        for lod in ('0','1'):
            host,coll=decode('Stand',lod)
            data,_=decode(name,lod)
            materials={k:v[:,:,[0,2,1]]*[flip,1,flip] for k,v in data.items()}
            penetration={k:float(1000*v[:,:,2].max()) for k,v in materials.items() if v[:,:,2].max()>0}
            mode=point[lod]=dict(insetIntoNominalWallMM=penetration,pins=[])
            for px,py,pz in pins:
                assert py==0
                radius=.025 if name=='DresTallyMat' else .008
                xz=np.array([[flip*px,pz]]+[[flip*px+r*np.cos(a),pz+r*np.sin(a)] for r in (radius/2,radius) for a in np.arange(32)*np.pi/16])
                nf,nb=cast(materials['bronze'],xz,0)
                controls={'visible':host['dreslime']}
                if len(coll):controls['collision']=coll
                probe=dict(localXZ=[px,pz],radiusMM=radius*1000,samples=len(xz),frontMM=span(1000*nf),backMM=span(1000*nb))
                for tag,t in controls.items():
                    _,wall=cast(t[:,:,[0,2,1]],xz+[x-hx,z],-.03)
                    ok=np.isfinite(wall)&np.isfinite(nf)&np.isfinite(nb)&(nf<wall-.00025)&(nb>wall+.00025)
                    probe[tag]=dict(seated=int(ok.sum()),wallYMM=span(1000*wall),biteMM=span((nb-wall)*1000))
                mode['pins'].append(probe)
            print(name,lod,penetration,{k:sum(q[k]['seated'] for q in mode['pins']) for k in controls},'of',len(pins)*65)
    for a,b in itertools.combinations(boxes,2):
        u,v=boxes[a];s,t=boxes[b]
        overlap=np.minimum(v,t)-np.maximum(u,s)
        if np.all(overlap>0):report['overlaps'].append([a,b,overlap.tolist()])
    (native/'walls.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    return report
if __name__=='__main__':
    assert __debug__
    run(*map(Path,sys.argv[1:]))

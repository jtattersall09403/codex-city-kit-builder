"""Replayed actual flank-bearing, clearance, collision and modular proofs."""
from pathlib import Path
from functools import partial
from math import pi
import argparse,json,hashlib
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import headroom,roomcheck,clearance
from fabric import Fabric
from test_factor_landing import streams,downcast
from test_velothi_crown import EXAMPLES
import test_velothi_crown as previous
from velothi_crown import pavilion as plain,_outer,_openings
from velothi_flank import pavilion,dimensions,profile,PROFILE,relief
from velothi_review import META,ledge
import shapely as sh

def rays(tri,p,v):
    o=np.ascontiguousarray(p,'f')
    s=EmbreeScene();h=TriangleMesh(s,np.ascontiguousarray(tri,'f'))
    hits=s.run(o,np.ascontiguousarray(v,'f'),output=1)
    return np.where(hits['geomID']>=0,hits['tfar'],np.inf)

def radial(v):
    v=np.array(v,float);r=np.linalg.norm(v[:,:2],axis=1)
    n=np.column_stack((v[:,:2]/r[:,None],np.zeros(len(v))))
    return r,n

def verify():
    # Existing shell's four scale proof repeats with actual decorated geometry.
    previous.pavilion=pavilion
    result={'shell':previous.proof(META),'flank':{}}
    for key,(r,h,c) in EXAMPLES.items():
        d=dimensions(r,h,c);rec={}
        stock=partial(pavilion,radius=r,shaft=h,cap=c,steps=True)
        before=streams(partial(plain,radius=r,shaft=h,cap=c,steps=True),key=key,meta=META)
        after=streams(stock,key=key,meta=META)
        assert np.array_equal(before['collision'],after['collision'])
        for lod,mode in enumerate(('near','mid')):
            # Read actual triangles of the separately emitted panel.
            # They use the same generator, material metadata and keys.
            f=Fabric(key,lod,profile='game')
            for s in (-1,1):relief(f,d,s)
            tri=np.concatenate(list(f.pack(META).values()))[:,:3].reshape(-1,3,3)
            p=np.unique(tri.reshape(-1,3),axis=0)
            rr,n=radial(p)
            theoretical=_outer(d,p[:,2])
            back=rr<theoretical-.026
            q=p[back]+n[back]*.22
            hit=rays(before[mode],q,-n[back])
            assert np.isfinite(hit).all()
            embed=.22-hit
            if min(embed)<.004:raise ValueError((key,mode,'panel back not seated',float(min(embed))))
            # The independent shell ray reaches the newly sculpted
            # relief at every regular interior chart point.
            details=[]
            for s in (-1,1):
                a,rad,chart=profile(d,s)
                pz=chart(np.array([[x,z] for x in np.linspace(-.31,.31,7)
                    for z in np.linspace(1.14,1.78,8)]))
                q=np.array([[( _outer(d,z)+.2)*np.cos(t),(_outer(d,z)+.2)*np.sin(t),z] for t,z in pz])
                n=radial(q)[1]
                old=rays(before[mode],q,-n);new=rays(after[mode],q,-n)
                delta=old-new
                assert np.isfinite(delta).all() and min(delta)>0.001,(key,mode,s,float(min(delta)))
                details.append({'side':s,'surfaceRays':len(delta),'minAddedProjection_m':float(min(delta)),'maxAddedProjection_m':float(max(delta))})
            # No raised surface exceeds the existing plinth envelope.
            assert max(rr)<r
            rec[mode]={'addedStreamTriangles':len(after[mode])-len(before[mode]),
                'isolatedTriangles':len(tri),'backVertices':int(sum(back)),
                'minBackFabricPenetration_m':float(min(embed)), 'maxPanelRadius_m':float(max(rr)),
                'plinthRadius_m':r,'surface':details}
        rec['exactCollisionTrianglesUnchanged']=len(after['collision'])
        rec['ratio']=len(after['mid'])/len(after['near'])
        # Native-use altar reserve plus actor stance; placeholder ledge
        # physically supports the offered base, with no claimed activation.
        y=.85 if r<2.5 else 1.3
        stand=y-.275-.55
        supports=streams(ledge,key='VelothiLedge',meta=META)
        rec['altar']={'ledgeCentre_m':[0,y,0],'userCentre_m':[0,stand,0],'nativeActivation':'unbound'}
        for mode in ('near','mid','collision'):
            support=supports[mode]+[0,y,0]
            tri=np.concatenate([after[mode],support])
            for x in [-.12,0.,.12]:
                a=np.array([x,-r+.16,0.]);b=np.array([x,stand,0.])
                assert headroom.test(tri,a,b,bottom=.09) is None,(key,mode,'altar route',x)
            # Box includes only above-foot occupied volume.
            centre=np.array([0,stand,.94]);sized=np.array([.45,.45,.91])
            assert not clearance.triangles(tri-centre,sized).any(),(key,mode,'stand box')
            q=np.array([[x,y+dy,1.] for x in np.linspace(-.27,.27,5) for dy in np.linspace(-.17,.17,5)])
            top=downcast(support,q)
            assert np.isfinite(top).all() and max(abs(top-.785))<.021,(key,mode,'altar top')
            rec['altar'][mode]={'unobstructedRoutes':3,'actorBox_m':[.9,.9,1.82],'bearingRays':len(top),'maxTopError_m':float(max(abs(top-.785)))}
        result['flank'][key]=rec
    return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.write_text(json.dumps(verify(),indent=1)+'\n')

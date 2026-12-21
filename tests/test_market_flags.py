"""Opt-in pavement repair: partition, support and LOD proof from actual mesh."""
from pathlib import Path
import json
import sys
import unittest

import numpy as np
import shapely as sh

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','tests'):
    sys.path.insert(0,str(ROOT/folder))
from fabric import Fabric
import cistern_court,market_flags
from test_factor_landing import CUBE,FACES,downcast
META=json.loads((ROOT/'kits/materials/scales.json').read_bytes())

def polygons(f):
    return [sh.Polygon(p[:,:2]) for m in ('flags','wash','setts','wet','earth')
            for p,_,_ in f.faces[m] if np.allclose(p[:,2],0)]

def measure_headers(path):
    """Recover the central dark joints in each row of the native flag atlas."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter1d
    from scipy.signal import find_peaks
    import hashlib
    image=np.asarray(Image.open(path).convert('RGB')).mean(2)
    n=len(image)
    measured=[]
    for j in range(7):
        a,b=int((j+.23)*n/7),int((j+.77)*n/7)
        value=np.median(image[a:b],0)
        h=gaussian_filter1d(value,.025*n,mode='wrap')-gaussian_filter1d(value,.003*n,mode='wrap')
        peak,_=find_peaks(np.tile(h,3),distance=.13*n)
        peak=peak[(peak>=n)&(peak<2*n)]-n
        strongest=sorted(sorted(peak,key=lambda k:h[k],reverse=True)[:5])
        if len(strongest)!=5:raise AssertionError(('Missing flag joints',j,strongest))
        measured.append(np.asarray(strongest)*2/n)
    delta=float(np.max(abs(np.array(measured)-market_flags.FLAG_HEADERS)))
    assert delta<.003,('Flag source changed; regenerate tabulated joints',delta)
    return dict(imageSha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                repeat_m=2,rows=7,heads=5,measured_m=np.array(measured).tolist(),maxHeaderError_m=delta)


def proof(meta=META):
    details={}
    for lod in (0,1):
        a,b=[Fabric('Runoff',lod,profile='game') for _ in range(2)]
        cistern_court.court(a);market_flags.court(b)
        pa,pb=polygons(a),polygons(b)
        ua,ub=map(sh.union_all,(pa,pb))
        assert a.hulls==b.hulls and a.sockets==b.sockets
        overlap=sum(p.area for p in pb)-ub.area
        missing=ua.symmetric_difference(ub).area
        assert overlap<1e-6 and missing<1e-6, (overlap,missing)
        qa,qb=[i.pack(meta) for i in (a,b)]
        assert np.max(abs(qa['flags'][:,6:]-qa['flags'][:,:2]/2))<1e-5,'Flag UV chart changed'
        ta,tb=[np.concatenate(list(m.values()))[:,:3].reshape(-1,3,3) for m in (qa,qb)]
        # The proof grid samples the exact outer flag field, avoids the
        # intentionally depressed channel and all boundary points.
        xy=np.mgrid[-23.9:24:.13,-19.9:0:.13].reshape(2,-1).T
        xy=xy[sh.contains_xy(ua,*xy.T)]
        xy=xy[sh.distance(sh.points(xy),ua.boundary)>.012]
        pts=np.column_stack([xy,np.ones(len(xy))])
        za,zb=downcast(ta,pts),downcast(tb,pts)
        assert np.isfinite(za).all() and np.isfinite(zb).all()
        delta=max(abs(za-zb))
        assert delta<.002, delta
        # Collision is the exact same solid. Check all the repaired stations
        # against it and require no new support or thresholds.
        c=np.concatenate([(CUBE*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[FACES]
                          for h in b.hulls])
        zc=downcast(c,pts)
        err=max(abs(zc-zb))
        assert err<.011, err
        # Read actual packed top triangles too. Numerical tolerance bounds
        # float32 quantisation and rejects overlapping or missing beds.
        packed=[]
        for meshes in (qa,qb):
            xyz=np.concatenate([meshes[k][:,:3].reshape(-1,3,3)
                                for k in ('flags','wash','setts','wet','earth') if k in meshes])
            top=xyz[np.max(abs(xyz[:,:,2]),axis=1)<1e-8]
            poly=sh.polygons(top[:,:,:2])
            poly=poly[sh.area(poly)>1e-10]
            union=sh.union_all(poly)
            packed.append((union,float(sh.area(poly).sum()-union.area)))
        packed_missing=packed[0][0].symmetric_difference(packed[1][0]).area
        assert packed_missing<1e-4 and packed[1][1]<1e-4,(packed_missing,packed[1][1])
        areas={}
        for k in ('flags','wash','setts','wet','earth'):
            polys=[sh.Polygon(p[:,:2]) for p,_,_ in b.faces[k] if np.allclose(p[:,2],0)]
            areas[k]=float(sum(p.area for p in polys))
        details[str(lod)]=dict(baseTriangles=len(ta),repairTriangles=len(tb),extraTriangles=len(tb)-len(ta),
            baseArea_m2=float(ua.area),changedMaterialsArea_m2=areas,missingArea_m2=float(missing),
            overlappingArea_m2=float(overlap),packedMissing_m2=float(packed_missing),
            packedOverlap_m2=float(packed[1][1]),rays=len(pts),maxDelta_m=float(delta),
            maxCollisionDelta_m=float(err),hulls=len(b.hulls),sockets=b.sockets)
    return details


class MarketFlags(unittest.TestCase):
    def test_partition_and_grade(self):
        result=proof()
        self.assertLess(result['0']['extraTriangles'],2000)
        self.assertLess(result['1']['extraTriangles'],2000)
        for level in result.values():
            self.assertGreater(level['changedMaterialsArea_m2']['wash'],60)
            self.assertGreater(level['changedMaterialsArea_m2']['wet'],4)
            self.assertGreater(level['changedMaterialsArea_m2']['setts'],6)



def coupon():
    """Regenerate the local view and numeric receipt from prepared Thorn."""
    import hashlib
    import os
    from tempfile import TemporaryDirectory
    from PIL import Image,ImageDraw
    import roomkit,thorn_lens
    os.chdir(ROOT)
    os.environ['KIT_PROFILE']='game'
    os.environ['SOIL_PLAN']=str(ROOT/'cities/thorn/soil.json')
    mats=Path('work/Thorn/materials')
    out=Path('cities/thorn/research/Physical/merchant/landing')
    meta=roomkit.read(mats/'index.json')
    view=[[.85,-18.5,1.65],[3.5,-15.0,.05],35.]
    doc=dict(scope='Opt-in market Runoff paving bond-aligned repair. Actual physical atlas, isolated court coupon. No assembled street re-review or grade.',inputStudy='study.jpg',view=view,
        source={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
            (Path('kits/thornmarsh/market_flags.py'),Path('kits/thornmarsh/cistern_court.py'),Path('tests/test_market_flags.py'))},
        headerMeasurement=measure_headers(mats/'flags.png'),proof=proof(meta),renderLimit='Ordinary daylight diffuse shading and normal maps from thorn_lens; no specular or water reflections. Wetness and relief map assignment are actual, but SSE visual and runtime checks outstanding.')
    canvas=Image.new('RGB',(1280,1008),(22,22,22))
    draw=ImageDraw.Draw(canvas)
    # Reuse the already inspected historical same-lens repair view.
    # The left panels are the original free-cut repair, not concept art.
    previous=out/'flags.jpg'
    with Image.open(previous) as old:
        if old.size!=(1280,1008):raise ValueError('Unexpected historical coupon format')
        for row,lod in enumerate((0,1)):
            canvas.paste(old.crop((640,row*504+24,1280,row*504+504)),(0,row*504+24))
            draw.text((12,row*504+5),f'Previous cut | {"near" if lod==0 else "forced mid"}',fill='white')
    doc['previousComparison']={'path':previous.name,
        'sha256':hashlib.sha256(previous.read_bytes()).hexdigest(),
        'receipt':'flags.json','receiptSha256':hashlib.sha256((out/'flags.json').read_bytes()).hexdigest()}
    with TemporaryDirectory() as temp:
        directory=Path(temp)
        _,counts=roomkit.bake(directory,{'Runoff':market_flags.court},[['Runoff',0,0,0,0,'Street surfaces',1,1,1]],meta,interior=False)
        doc['BondRepaired']={'counts':counts,'views':[]}
        for row,lod in enumerate((0,1)):
            img,report=thorn_lens.render(directory/'atlas',view,640,lod,False,mats,3,26.,soiled=True,sun_direction=(.39,-.74,.88))
            canvas.paste(img,(640,row*504+24))
            draw.text((652,row*504+5),f'Bond aligned | {"near" if lod==0 else "forced mid"}',fill='white')
            doc['BondRepaired']['views'].append(report)
    path=out/'flags-bond.jpg';canvas.save(path,quality=91,subsampling=0)
    doc['comparison']={'path':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    (out/'flags-bond.json').write_text(json.dumps(doc,indent=1)+'\n')
    return doc['proof']


if __name__=='__main__':
    if '--coupon' in sys.argv:print(json.dumps(coupon(),indent=1))
    else:unittest.main()


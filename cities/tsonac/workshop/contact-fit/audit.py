"""Compare collision profiles on the same packed and decoded visual surfaces."""
import argparse
import copy
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/d) for d in ('budget','patina','returns')]
import readback
import probe
import fit
import contact_fit
import export
import locale_bindings
import packcheck
from probe import KEY, Fabric, geometry, trial, roomkit


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def attribute(near,collision,pose):
    eye,aim,lens=pose
    camera=readback.mesh_lens
    rays=camera.camera(eye,aim,lens,880,660)
    eye=np.asarray(eye,'f')
    _,n,a,_,_=camera.shoot(near,eye,rays)
    _,c,b,_,hit=camera.shoot(collision,eye,rays)
    use=(n>c+.10)&a&b
    hull=hit['primID'][use]//12
    values,counts=np.unique(hull,return_counts=True)
    report={str(i):int(count) for i,count in zip(values,counts)}
    # Signed lead projected onto the normal of the first collision face.
    # A large distance along a grazing ray need not be a large surface offset.
    alignment=abs(np.sum(camera.unit(hit['Ng'][use])*rays[use],axis=1))
    perpendicular=(n[use]-c[use])*alignment
    return dict(byBox=report,medianNormalMm=round(float(np.median(perpendicular)*1000),3))


def head(near,collision):
    x,y=np.meshgrid(np.arange(-.91,.91,.005),np.arange(-.35,.35,.005))
    z=[probe.sample(m,x.ravel(),y.ravel(),1.6,1) for m in (near,collision)]
    gap=(z[0]-z[1])*1000
    return dict(count=int(x.size),meanAbsMm=round(float(np.mean(abs(gap))),3),
                earlyMm=round(float(gap.max()),3),lateMm=round(float(-gap.min()),3),
                p95AbsMm=round(float(np.percentile(abs(gap),95)),3))


def market(atlas,body):
    # Use the actual 3.60 m sales passage. Only replace the head and
    # pier boxes. Preserve the coordinates of every other placed item.
    model=dict(pieces={},layout=fit.layout())
    for key,build in fit.LIB.items():
        f=Fabric(key,1,profile='game')
        build(f)
        model['pieces'][key]={'hulls':f.hulls}
    scene=fit.contact.pieces(atlas,model,None)
    scene[KEY]=body
    return dict(contacts=fit.contact.contacts(scene,True),route=fit.contact.route(scene,True))


def diagnostics(folder,model,packed,decoded,*,fitted):
    atlas=folder/'atlas'
    result={}
    for label,cut in (('packed',packed),('SSE',decoded)):
        body=cut['collision']
        measurements=readback.probe(body)
        measurements['head']=head(cut['near'],body)
        measurements['market']=market(atlas,body)
        measurements['cameras']={}
        for key,pose in trial.VIEWS.items():
            camera=readback.first_hits(cut,pose)['collision']
            if key in ('main','underside'):
                camera.update(attribute(cut['near'],body,pose))
            measurements['cameras'][key]=camera
        result[label]=measurements
    # Negative controls target missing solids that a simple clearance
    # check would allow. Exercise the same physical acceptance routines.
    if fitted:
        bad=copy.deepcopy(model)
        bad['pieces'][KEY]['hulls'].pop(2)
        try:
            trial.bearing_rays(geometry(atlas,bad,'collision'))
        except ValueError as error:
            if error.args[0][0]!='Light leaks':
                raise
            result['removedShaftMisses']=error.args[0][1]
        else:
            raise ValueError('Missing shaft went undetected')
        bad=copy.deepcopy(model)
        bad['pieces'][KEY]['hulls'].pop(19)
        without=geometry(atlas,bad,'collision')
        error=head(packed['near'],without)['lateMm']
        if error<100:
            raise ValueError('Missing centre strip went undetected')
        result['removedStripLateMm']=error
    return result


def measure(folder,materials,*,fitted):
    folder.mkdir()
    probe.soil(folder)
    os.environ['SOIL_STRENGTH']='1.42'
    for cached in (export.model_data,export.source,export.local_bounds,export.soil_recipe):
        cached.cache_clear()
    build=contact_fit.fitted(probe.fixture) if fitted else probe.fixture
    model,counts=roomkit.bake(folder,{KEY:build},[[KEY,0,0,0,0,'Tsonac',1,1,1]],
                             roomkit.read(materials/'index.json'),interior=False)
    atlas=folder/'atlas'
    info=model['pieces'][KEY]
    sse=trial.transfer(folder,model)
    packed={'collision':geometry(atlas,model,'collision')}
    decoded={}
    metadata={}
    for d,key in enumerate(('near','mid')):
        path=folder/(sse[d]['stem']+'.nif')
        stream=atlas/f'city{d}.bin'
        packed[key]=np.fromfile(stream,'<f4').reshape(-1,3,8)[:,:,:3]
        data,hulls,layers=packcheck.decode(path)
        decoded[key]=np.concatenate([v['xyz'] for v in data.values()]).reshape(-1,3,3)/70
        if d==0:
            drift=float(readback.site_export.error(info['hulls'],hulls,np.ones(3)))*1000/70
            if set(layers)!={1} or drift>.002:
                raise ValueError((drift,set(layers)))
            decoded['collision']=hulls/70
        rebound=locale_bindings.bind(path,'tsonac',('freestone','patina'))
        metadata[key]=dict(packed=digest(stream),mesh=digest(path),bound=sha256(rebound).hexdigest(),
                           corners=sha256(b''.join(v.tobytes() for v in data.values())).hexdigest(),
                           triangles=counts[d],bytes=path.stat().st_size,shapes=sse[d]['shapes'])
    return dict(boxes=len(info['hulls']),cornerErrorMm=round(drift,6),
                sockets=info['sockets'],cuts=metadata,
                checks=diagnostics(folder,model,packed,decoded,fitted=fitted))


def verify(before,after,previous):
    if before['sockets']!=after['sockets']:
        raise ValueError('Moved socket')
    for label in ('near','mid'):
        a,b=before['cuts'][label],after['cuts'][label]
        if a['mesh']!=previous['cuts'][label]['sha256']:
            raise ValueError('Stale baseline '+label)
        if a['packed']!=b['packed'] or a['corners']!=b['corners']:
            raise ValueError('Changed visuals '+label)
    for label in ('packed','SSE'):
        base=before['checks'][label]
        result=after['checks'][label]
        for camera,a in base['cameras'].items():
            b=result['cameras'][camera]
            for key in ('ahead100mm','behind100mm','common'):
                if label=='SSE' and a[key]!=previous['depth'][camera]['collision'][key]:
                    raise ValueError('Changed reference '+camera)
            if b['ahead100mm']+b['behind100mm']>=a['ahead100mm']+a['behind100mm']:
                raise ValueError(('Depth regression',camera))
            if b['onlyNear']+b['onlyOther']>=a['onlyNear']+a['onlyOther']:
                raise ValueError(('Silhouette regression',camera))
        if result['head']['meanAbsMm']>=base['head']['meanAbsMm'] or result['head']['lateMm']>15:
            raise ValueError('Headroom regression')


def main(materials):
    original=HERE.parent/'budget/weathered.json'
    paths=[Path(__file__),Path(contact_fit.__file__),Path(probe.__file__),
           Path(probe.surface.__file__),Path(probe.stone.__file__),Path(fit.wall.__file__),
           Path(fit.__file__),Path(fit.contact.__file__),Path(readback.__file__),
           materials/'index.json',original,export.writer]
    with TemporaryDirectory() as tmp:
        before=measure(Path(tmp)/'before',materials,fitted=False)
        after=measure(Path(tmp)/'after',materials,fitted=True)
        verify(before,after,json.loads(original.read_bytes()))
    return dict(before=before,after=after,inputs={p.name:digest(p) for p in paths})


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('materials',type=Path)
    cli.add_argument('report',type=Path)
    args=cli.parse_args()
    roomkit.write(args.report,main(args.materials.resolve()))

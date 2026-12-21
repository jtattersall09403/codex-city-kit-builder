"""Standalone West Way threshold. Rebuild one size per process."""
import argparse
from functools import partial
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'returns'))
from fit import overlay, probe, roomkit, thorn_lens as lens
import contact
from clearance import triangles
import high_gate as gate

spec=spec_from_file_location('stock_checks',HERE.parent/'undercroft/trial.py')
stock=module_from_spec(spec)
spec.loader.exec_module(stock)

VIEWS={'main':([.41,-7.982,1.69],[0,0,2.058],41.),
       'up':([-2.12,7.85,1.97],[0,.955,1.49],32.),
       'bed':([.27,-2.21,1.37],[1.46,-.18,3.23],34.),
       'down':([-.357,-.85,2.35],[.03,2.04,-.324],24.),
       'small':([4.57,-7.31,4.23],[0,1.2,1.412],38.)}
SMALL=gate.Fit(span=4.62,rises=4,going=.342,rise=.156,shoulder=2.51)


def parts(fit):
    layout=[['WatchHead',0,0,fit.bed,0,'Tsonac',1,1,1],
            ['WatchWalk',0,0,0,0,'Tsonac',1,1,1]]
    lib={'WatchHead':partial(gate.head,fit=fit),'WatchWalk':partial(gate.walk,fit=fit)}
    for name,side in [('WatchLeft',-1),('WatchRight',1)]:
        layout.append([name,side*fit.centre,0,0,0,'Tsonac',1,1,1])
        lib[name]=partial(gate.shoulder,fit=fit,hand=side)
    return layout,lib


def bearings(fit,mesh):
    piers=np.concatenate([mesh[k] for k in ('WatchLeft','WatchRight')])
    x,y=contact.grid(np.linspace(-.317,.317,31),np.linspace(-.32,.32,29))
    x=np.r_[x-fit.centre,x+fit.centre]
    y=np.tile(y,2)
    report={}
    for name,lo,hi,z in [('foot',mesh['WatchWalk'],piers,0),
                         ('beam',piers,mesh['WatchHead'],fit.bed)]:
        bed=np.column_stack([x,y,x*0+z])
        overlap=contact.first(lo,bed+[0,0,.41],2,-1)-contact.first(hi,bed-[0,0,.41],2,1)
        if min(overlap)<=.001 or max(overlap)>.025:
            raise ValueError((name,contact.bounds(overlap)))
        report[name]=dict(samples=len(overlap),overlapMM=contact.bounds(overlap))
    # Sample through both stacks along the full load line.
    x,y=contact.grid(np.r_[np.array([-.21,0,.21])-fit.centre,
                          np.array([-.21,0,.21])+fit.centre],
                     np.arange(.003,fit.bed+.91,.001))
    contact.first(np.concatenate(list(mesh.values())),np.column_stack([x,x*0-2,y]),1,1)
    report['stackRays']=len(x)
    return report


def route(fit,parts):
    mesh=np.concatenate(list(parts.values()))
    def prism(x,y,z,w,d,h):
        return int(triangles(mesh-[x,y,z+h/2],np.array([w,d,h])/2).sum())
    clear=[]
    centres=[]
    for start,end,z in fit.treads():
        y=(start+end)/2
        clear.append(prism(0,y,z+.018,1.8,end-start-.036,2.334))
        centres.append(y)
    controls=[prism(fit.centre-.495,0,.018,1.8,.85,2.334),
              prism(0,0,1.01,1.8,.85,2.334),
              prism(0,.917,-.096,1.8,.12,2.334)]
    if any(clear) or not all(controls):
        raise ValueError(('prism',clear,controls))
    x,y=contact.grid(np.linspace(-.9,.9,31),np.linspace(-.356,.356,25))
    p=np.column_stack([x,y,x*0+1])
    head=contact.first(mesh,p,2,1)-contact.first(mesh,p,2,-1)
    if min(head)<fit.bed-.04:
        raise ValueError(('headroom',min(head)))
    x,y=contact.grid([-.87,-.31,0,.37,.89],centres)
    tread=contact.first(mesh,np.column_stack([x,y,x*0+1]),2,-1).reshape(-1,5)
    steps=-np.diff(tread,axis=0)
    if np.max(abs(steps-fit.rise))>.022:
        raise ValueError(('tread',steps))
    x,y=contact.grid([-.85,-.23,.23,.85],np.arange(-1.386,fit.toe+1.59,.01))
    floor=contact.first(mesh,np.column_stack([x,y,x*0+1]),2,-1).reshape(-1,4)
    maximum=float(abs(np.diff(floor,axis=0)).max())
    if maximum>.19:
        raise ValueError(('route spike',maximum))
    return dict(clear=clear,controls=controls,headroomMM=contact.bounds(head),
                headRays=len(head),treadCentresMM=contact.bounds(steps),floorRays=len(x),
                maxDeltaMM=round(maximum*1000,3))


def measure(fit,batch):
    return dict(contacts=bearings(fit,batch),route=route(fit,batch))


def transfer(fit,folder,model,mats):
    import packcheck,locale_bindings,hashlib
    data={}
    streams={k:{} for k in ('near','mid','collision')}
    for key,x,y,z,*_ in model['layout']:
        info=model['pieces'][key]
        data[key]={}
        for cut,label in enumerate(('near','mid')):
            row=stock.transfer(folder,info,key,cut,mats)
            source=folder/(row['stem']+'.nif')
            bound=locale_bindings.bind(source,'tsonac',('freestone','patina'))
            row['boundSHA256']=hashlib.sha256(bound).hexdigest()
            data[key][label]=row
            parts,hulls,layers=packcheck.decode(source)
            streams[label][key]=np.concatenate([v['xyz'] for v in parts.values()]).reshape(-1,3,3)/70+[x,y,z]
            if not cut:
                streams['collision'][key]=hulls/70+[x,y,z]
    return dict(items=data,checks={level:measure(fit,mesh) for level,mesh in streams.items()})


def run(folder,maps,patina,dest,small,preview):
    fit=SMALL if small else gate.Fit()
    layout,lib=parts(fit)
    probe.soil(folder)
    os.environ['SOIL_STRENGTH']='1.42'
    # Only the head gets the vertical joint stains. Its underside is
    # local z=0. Omit the whole-bay pier sources on this separate piece.
    recipe=probe.surface.runoff(fit.span,.862,0,seed=41)
    recipe['plumes']=recipe['plumes'][:-2]
    (folder/'soil-sources.json').write_text(json.dumps(dict(sources=dict(WatchHead=recipe))))
    mats,meta=overlay(maps,patina,folder)
    city,counts=roomkit.bake(folder,lib,layout,meta,interior=False)
    atlas=folder/'atlas'
    report=dict(fit=vars(fit),layout=layout,triangles=counts,renders={},checks={},pieces={})
    for name,info in city['pieces'].items():
        report['pieces'][name]=dict(boxes=len(info['hulls']),sockets=info['sockets'],
                           triangles=[sum(n//3 for _,_,n in info[d]) for d in ('0','1')])
    for label,cut in [('near',0),('mid',1),('collision',None)]:
        report['checks'][label]=measure(fit,contact.pieces(atlas,city,cut))
    print(counts,flush=True)
    if not preview and os.getenv('NIF_WRITER'):
        # Density of both pigments comes from the verified freestone map.
        for name in ('malachite.png','ironred.png'):
            if not (mats/name).exists():
                (mats/name).symlink_to(mats/'freestone.png')
        report['SSE']=transfer(fit,folder,city,mats)
        print('SSE reopened',flush=True)
    report['sources']={p.name:lens.digest(p) for p in (Path(__file__),Path(gate.__file__),
         Path(probe.stone.__file__),Path(probe.surface.__file__),Path(contact.__file__),
         Path(stock.__file__),folder/'soil.json',folder/'soil-sources.json',mats/'index.json')}
    keys=['small'] if small else ['near','grey','mid','bed','up','up-grey','up-mid','down']
    for key in keys:
        pose=key.split('-')[0]
        cut=key.split('-')[-1]
        if preview and cut in ('grey','mid'):continue
        view=VIEWS.get(pose,VIEWS['main'])
        grey=cut=='grey'
        pic,log=lens.render(atlas,view,620 if preview else 880,int(cut=='mid'),grey,mats,
                            3 if preview else 7,10,soiled=not grey,
                            sun_direction=(-.78,.58 if pose in ('up','down') else -.72,.52))
        image=dest/(key+'.jpg')
        pic.save(image,quality=89 if key in ('near','grey','mid') else 85,optimize=True,subsampling=0)
        print(key,log['reverse'],log['covered'],log['missing'],flush=True)
        if log['missing'] or log['reverse']>.001*log['covered']:
            raise ValueError('Check '+key)
        report['renders'][key]=dict(log,image=lens.digest(image))
    roomkit.write(dest/('small.json' if small else 'report.json'),report)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('maps',type=Path)
    parser.add_argument('patina',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--small',action='store_true')
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=args.out) as tmp:
        run(Path(tmp).resolve(),args.maps,args.patina,args.out,args.small,args.preview)

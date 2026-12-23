"""Rebuild the weathered beam and compare two Tsonac deposit strengths."""
import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'stone'))
import trial
from trial import KEY, ROOT, Fabric, roomkit, thorn_lens, triangles, geometry, stone, Loss, variant
import surface

VIEWS={'front':trial.VIEWS['main'],
       'detail':([2.12,-4.58,1.08],[0,-.34,2.64],44.),
       'underside':([.93,-1.79,.98],[.13,-.02,2.63],31.),
       'rake':([-2.78,-1.58,1.95],[-1.23,-.18,2.27],38.)}


def dressed(f):
    for side in (-1,1):
        with f.at(side*1.38,0,0):
            stone.pier(f,seed=11+side,reveal=-side,weathered=True)
    with f.at(0,0,2.418):
        stone.cornice(f,weathered=True)


fixture=variant(KEY,dressed,[
    Loss('patina',(.99,-.499,3.361),(0,1,-1),(.119,.084,.093),.036,.054,1),
    Loss('patina',(-1.57,-.507,3.187),(0,1,1),(.095,.068,.087),.031,.052,4),
    Loss('patina',(-1.728,-.337,1.338),(1,1,0),(.077,.08,.104),.036,.051,2),
    Loss('ironred',(.28,-.453,2.818),(0,1,1),(.065,.051,.073),.021,.039,9),
])

def soil(folder):
    recipe=folder/'soil.json'
    recipe.write_bytes((ROOT/'cities/thorn/soil.json').read_bytes())
    sources={KEY:surface.runoff(3.6,.75,2.418)}
    (folder/'soil-sources.json').write_text(json.dumps(dict(sources=sources)))
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(recipe),SOIL_FORCE='tsonac')


def sample(mesh,x,y,z,sign):
    scene=trial.EmbreeScene()
    hold=trial.TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    origins=np.column_stack([x,y,np.full(len(x),z)]).astype('f')
    directions=np.zeros_like(origins)
    directions[:,2]=sign
    hit=scene.run(origins,directions,output=1)
    if np.any(hit['geomID']<0):
        raise ValueError('Missing bearing or underside')
    return z+sign*hit['tfar']


def seats(detail,meta,mesh):
    # Independently pack the two objects so rays reach their hidden beds.
    x,y=np.meshgrid(np.linspace(-.3,.3,31),np.linspace(-.29,.29,29))
    x=np.r_[x.ravel()-1.38,x.ravel()+1.38]
    y=np.tile(y.ravel(),2)
    heights=[]
    for sign in (-1,1):
        f=Fabric(KEY,detail,profile='game')
        if sign<0:
            for side in (-1,1):
                with f.at(side*1.38,0,0):
                    stone.pier(f,seed=11+side,reveal=-side,weathered=True)
        else:
            with f.at(0,0,2.418):
                stone.cornice(f,weathered=True)
        pieces=np.concatenate(list(f.pack(meta).values()))[:,:3].reshape(-1,3,3)
        heights.append(sample(pieces,x,y,2.42-sign*.50,sign))
    overlap=1000*(heights[0]-heights[1])
    if overlap.min()<=0 or overlap.max()>20:
        raise ValueError(('Invalid pad overlap',overlap.min(),overlap.max()))
    x=np.linspace(-.62,.62,125)
    z=[sample(mesh,x,np.full_like(x,y),2.,1) for y in (-.084,0,.084)]
    score=1000*(z[1]-(z[0]+z[2])*.5)
    if np.median(score)<18:
        raise ValueError(('Missing score',np.median(score)))
    def stats(data):
        return np.percentile(data,[0,50,100]).round(3).tolist()
    return dict(samples=len(overlap),overlapMm=stats(overlap),
                scoreSamples=len(score),scoreDepthMm=stats(score))


def build(folder,materials,dest,preview):
    soil(folder)
    meta=roomkit.read(materials/'index.json')
    city,counts=roomkit.bake(folder,{KEY:fixture},[[KEY,0,0,0,0,'Tsonac',1,1,1]],meta,interior=False)
    atlas=folder/'atlas'
    info=city['pieces'][KEY]
    report=dict(profile='game',triangles=counts,collisionBoxes=len(info['hulls']),
                sockets=info['sockets'],cuts={},renders={})
    report['materials']={p.name:thorn_lens.digest(p) for p in sorted(materials.glob('*.png'))
                         if p.stem.split('_')[0] in {'freestone','patina','basalt'}}
    print('Cost',counts,flush=True)
    for name,d in [('near',0),('mid',1),('collision',None)]:
        mesh=geometry(atlas,city,'collision') if d is None else np.fromfile(
            atlas/f'city{d}.bin','<f4').reshape(-1,3,8)[:,:,:3]
        contacts=[int(triangles(mesh-centre,np.array([.90,.80,1.165])).sum())
                  for centre in ([0,0,1.166],[.38,0,1.166],[0,0,1.416])]
        if contacts[0] or not all(contacts[1:]):
            raise ValueError((name,contacts))
        report['cuts'][name]=dict(triangles=len(mesh),throughRays=trial.bearing_rays(mesh),
                                  clearanceAndControls=contacts)
        if d is not None and not preview:
            report['cuts'][name].update(seats(d,meta,mesh))
    if not preview:
        master=Fabric(KEY,profile='source')
        fixture(master)
        parts=master.pack(meta,detail='master')
        report['masterTriangles']=sum(len(v)//3 for v in parts.values())
        # Measure the medians of the two native mineral charts.
        import finish
        from PIL import Image
        for d,name in enumerate(('near','mid')):
            rows=np.fromfile(atlas/f'city{d}.bin','<f4').reshape(-1,8)
            rates={}
            for m,offset,n in info[str(d)]:
                with Image.open(materials/(finish.substrate(m)+'.png')) as source:
                    rates[m]=trial.density(rows[offset//32:offset//32+n],source.width)
            report['cuts'][name]['medianTexelsPerMetre']=rates
    for condition,strength in [('damp',1.42),('sheltered',.48)]:
        os.environ['SOIL_STRENGTH']=str(strength)
        if not preview and os.getenv('NIF_WRITER'):
            report.setdefault('SSE',{})[condition]=trial.transfer(folder,city)
        poses=['detail','underside','front','rake'] if condition=='damp' else ['detail']
        for key in poses:
            modes=[('near',0,False)]
            if not preview and key!='rake' and condition=='damp':
                modes.extend([('grey',0,True),('mid',1,False)])
            for label,level,grey in modes:
                name=key+'-'+(label if condition=='damp' else condition)
                sun=(-.93,-.23,.33) if key=='rake' else (.74,-.62,.39)
                pic,log=thorn_lens.render(atlas,VIEWS[key],780 if preview else 880,level,grey,
                                         materials,4 if preview else 7,10,soiled=not grey,sun_direction=sun)
                if log['missing'] or log['reverse']>.01*log['covered']:
                    raise ValueError(log)
                out=dest/(name+'.jpg')
                pic.save(out,quality=91,optimize=True,subsampling=0)
                report['renders'][name]=dict(log,image=thorn_lens.digest(out))
                print(name,log['reverse'],flush=True)
    (dest/'report.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--bake',type=Path,help='Create a standalone native material directory here')
    args=parser.parse_args()
    if args.bake:
        surface.bake(args.bake,args.materials)
        args.materials=args.bake/'materials'
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        build(Path(tmp),args.materials,args.out,args.preview)
